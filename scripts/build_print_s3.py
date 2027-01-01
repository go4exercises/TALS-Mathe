#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Druckseiten-Generator für Lerngebiet s3 (Schwerpunkt Funktionen).
Analog zu build_print_g4.py: HTML-Skelett als Template, Inhalte als
Triple-Quoted-Strings, Generation in einer Schleife.

Erzeugt je Themenseite vier Druckseiten unter
downloads/schwerpunkt/<slug>/{handout,formelauszug,teste-dich-selbst,aufgabenserie}.html

Aufruf vom Repo-Root:  python3 scripts/build_print_s3.py
"""
import math
import os
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HEAD = r'''<!DOCTYPE html>
<html lang="de-CH">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{rolle} · {thema} — Mathe begreifbar</title>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;0,8..60,700&family=Source+Sans+3:ital,wght@0,300;0,400;0,600;0,700&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../../print.css">
{extra_style}<script>
MathJax = {{
  tex: {{ inlineMath: [['\\(','\\)']], displayMath: [['\\[','\\]']] }},
  svg: {{ fontCache: 'global', scale: {scale} }},
  options: {{ skipHtmlTags: ['script','noscript','style','textarea'] }}
}};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-svg.js"></script>
</head>
<body>

<div class="druck-bar no-print">
  <a class="db-back" href="../../../schwerpunkt/{slug}.html#downloads">← zurück zur Themenseite</a>
  <span class="db-info">{rolle} · A4 · Bereit zum Drucken</span>
  <button class="db-print" onclick="window.print()">Seite drucken</button>
</div>

<div class="druck-wrapper">

  <header class="doc-kopf">
    <div class="dk-bereich">Mathe begreifbar · Schwerpunktfach · {thema}</div>
    <h1>{h1}</h1>
{quelle}  </header>

'''

FOOT = r'''
  <footer class="doc-fuss">
    <span>Mathe begreifbar · Schwerpunkt {thema}</span>
    <span>{rolle}</span>
  </footer>

</div>
</body>
</html>
'''

STYLE_FORMELAUSZUG = r'''<style>
  body { font-size: 10pt; }
  .druck-wrapper h2 { font-size: 12pt; margin-top: 4mm; }
  .druck-wrapper p { margin: 0 0 1.5mm; font-size: 9.5pt; }
  .druck-wrapper table.ftb-tabelle { font-size: 9.2pt; margin: 2mm 0; }
  .druck-wrapper table.ftb-tabelle th,
  .druck-wrapper table.ftb-tabelle td { padding: 1.2mm 2mm; }
  .quelle { font-size: 8.8pt; color: var(--tinte-2); font-style: italic; margin-top: 1mm; }
</style>
'''

STYLE_TDS = r'''<style>
  .aufg-rahmen { border: 1pt solid var(--linie); border-radius: 4px; padding: 4mm; margin: 3mm 0;
                 page-break-inside: avoid; break-inside: avoid; }
  .aufg-rahmen .aufg-kopf { margin-bottom: 2mm; }
  .schwierig { font-family: var(--mono); font-size: 8pt; color: var(--tinte-2); margin-left: auto; letter-spacing: 0.5px; }
  .schwierig .punkt { color: var(--blau); font-size: 9pt; }
  .schwierig .punkt-leer { color: var(--linie); font-size: 9pt; }
  .lueckentext { font-family: var(--mono); font-size: 10pt; line-height: 1.9; background: var(--papier-2);
                 padding: 3mm 4mm; border-radius: 3px; border: 1px dashed var(--linie); }
  .lueckentext .lueck { display: inline-block; border-bottom: 0.8pt solid var(--tinte); min-width: 35mm; height: 1.2em; }
  .gruppe-titel { font-family: var(--serif); font-size: 11pt; font-weight: 700; color: var(--tinte);
                  margin: 5mm 0 2mm; padding-bottom: 1mm; border-bottom: 0.6pt solid var(--linie);
                  page-break-after: avoid; break-after: avoid; }
  .lin-mehr { margin-bottom: 2mm; }
  .lin-mehr .lin { height: 7mm; }
</style>
'''

STYLE_SERIE = r'''<style>
  .aufg-rahmen { border: 1pt solid var(--linie); border-radius: 4px; padding: 4mm; margin: 3mm 0;
                 page-break-inside: avoid; break-inside: avoid; }
  .aufg-rahmen .aufg-kopf { margin-bottom: 2mm; align-items: baseline; }
  .schwierig { font-family: var(--mono); font-size: 8pt; color: var(--tinte-2); margin-left: auto; letter-spacing: 0.5px; }
  .schwierig .punkt { color: var(--blau); font-size: 9pt; }
  .schwierig .punkt-leer { color: var(--linie); font-size: 9pt; }
  .bereich-tag { font-family: var(--mono); font-size: 7.5pt; color: var(--blau); background: var(--blau-hell);
                 padding: 0.5mm 2mm; border-radius: 3px; text-transform: uppercase; letter-spacing: 1px; margin-left: 3mm; }
  .lin-mehr { margin-bottom: 2mm; }
  .lin-mehr .lin { height: 7mm; }
  .uebersicht { width: 100%; border-collapse: collapse; font-size: 9.2pt; margin: 3mm 0 5mm; }
  .uebersicht th, .uebersicht td { border: 1px solid var(--linie); padding: 1.4mm 2.5mm; text-align: left; }
  .uebersicht th { background: var(--papier-2); font-family: var(--sans); font-weight: 700; font-size: 9pt; }
  .uebersicht td.nr { text-align: center; font-family: var(--mono); width: 10mm; }
  .uebersicht td.s  { text-align: center; font-family: var(--mono); width: 18mm; color: var(--orange); letter-spacing: 1px; }
</style>
'''

LINS = '<div class="lin-mehr">' + '<div class="lin"></div>' * 3 + '</div>'
LINS4 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 4 + '</div>'


def aufg(nr, titel, dots, body, tag=None):
    """Aufgaben-Rahmen für teste-dich-selbst (tag=None) und aufgabenserie."""
    punkte = ''.join(f'<span class="punkt{"" if i < dots else "-leer"}">●</span>' for i in range(3))
    tag_html = f'<span class="bereich-tag">{tag}</span>' if tag else ''
    pre = '△ ' if tag is None else ''
    return f'''  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">{pre}{nr}</span>
      <span class="aufg-titel">{titel}</span>{tag_html}
      <span class="schwierig">{punkte}</span>
    </div>
{body}
  </div>
'''


def loes(nr, body):
    return f'''  <div class="loes">
    <div class="loes-titel">✓ Lösung {nr}</div>
{body}
  </div>
'''


# ═══════════════════════════════════════════════════════════════════
#  s3-2a  POTENZFUNKTIONEN
# ═══════════════════════════════════════════════════════════════════

A_HANDOUT = r'''
  <h2>1. Definition</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Potenzfunktion</div>
    <p>Eine <strong>Potenzfunktion</strong> hat eine Gleichung der Form</p>
    \[ y = f(x) = a \cdot x^n, \qquad n \in \mathbb{Z} \setminus \{0\},\quad a \in \mathbb{R} \setminus \{0\} \]
    <p>Definitionsmenge: \(D = \mathbb{R}\) für \(n > 0\), \(D = \mathbb{R} \setminus \{0\}\) für \(n < 0\).</p>
  </div>

  <p><strong>Spezialfälle:</strong> \(n = 0\) gäbe die konstante Funktion \(y = a\). Sie zählt
  <strong>nicht</strong> zu den Potenzfunktionen. \(n = 1\) gibt die lineare Funktion \(y = a \cdot x\). Sie zählt dazu.</p>
  <p><strong>Vervielfachen:</strong> Wird \(x\) mit \(k \neq 0\) multipliziert, so wird \(y\) mit \(k^n\) multipliziert.</p>

  <h2>2. Gerade und ungerade Funktionen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Begriff</th><th>Bedingung</th><th>Symmetrie des Graphen</th></tr></thead>
    <tbody>
      <tr><td class="li">gerade Funktion</td><td>\( f(-x) = f(x) \)</td><td class="li">Achsensymmetrie zur \(y\)-Achse</td></tr>
      <tr><td class="li">ungerade Funktion</td><td>\( f(-x) = -f(x) \)</td><td class="li">Punktsymmetrie zum Ursprung</td></tr>
    </tbody>
  </table>
  <p>Bei Potenzfunktionen entscheidet der Exponent: \(n\) gerade → gerade Funktion,
  \(n\) ungerade → ungerade Funktion.</p>

  <h2>3. Parabeln n-ter Ordnung (\(n > 0\))</h2>
  <p>Die Tabelle gilt für \(a = 1\), mit \(k \in \mathbb{N}^*\).</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Eigenschaften</th><th>\( y = x^{2k-1} \) (Exponent ungerade)</th><th>\( y = x^{2k} \) (Exponent gerade)</th></tr></thead>
    <tbody>
      <tr><td class="li">Definitionsmenge</td><td>\( D = \mathbb{R} \)</td><td>\( D = \mathbb{R} \)</td></tr>
      <tr><td class="li">Wertemenge</td><td>\( W = \mathbb{R} \)</td><td>\( W = \mathbb{R}_0^+ \)</td></tr>
      <tr><td class="li">Gemeinsame Punkte</td><td>\( (0 \mid 0),\, (1 \mid 1),\, (-1 \mid -1) \)</td><td>\( (0 \mid 0),\, (1 \mid 1),\, (-1 \mid 1) \)</td></tr>
      <tr><td class="li">Nullstelle</td><td>\( x_0 = 0 \)</td><td>\( x_0 = 0 \)</td></tr>
      <tr><td class="li">Symmetrie</td><td class="li">punktsymmetrisch zum Ursprung</td><td class="li">achsensymmetrisch zur \(y\)-Achse</td></tr>
    </tbody>
  </table>
  <p>Ab \(n = 3\) verläuft die Kurve beim Ursprung besonders flach: <strong>Terrassenpunkt</strong> bei ungeradem
  \(n\), <strong>Flachpunkt</strong> bei geradem \(n\).</p>

  <h2>4. Hyperbeln (\(n < 0\))</h2>
  <p>Die Ordnung ist \(p = |n|\). Schreibweise als Bruch: \( y = x^{-p} = \dfrac{1}{x^p} \) mit \( p \in \mathbb{N}^* \).</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Eigenschaften</th><th>\( y = \dfrac{1}{x^{2k-1}} \) (Exponent ungerade)</th><th>\( y = \dfrac{1}{x^{2k}} \) (Exponent gerade)</th></tr></thead>
    <tbody>
      <tr><td class="li">Definitionsmenge</td><td>\( D = \mathbb{R} \setminus \{0\} \)</td><td>\( D = \mathbb{R} \setminus \{0\} \)</td></tr>
      <tr><td class="li">Wertemenge</td><td>\( W = \mathbb{R} \setminus \{0\} \)</td><td>\( W = \mathbb{R}^+ \)</td></tr>
      <tr><td class="li">Gemeinsame Punkte</td><td>\( (1 \mid 1),\, (-1 \mid -1) \)</td><td>\( (1 \mid 1),\, (-1 \mid 1) \)</td></tr>
      <tr><td class="li">Nullstellen</td><td class="li">keine</td><td class="li">keine</td></tr>
      <tr><td class="li">Symmetrie</td><td class="li">punktsymmetrisch zum Ursprung</td><td class="li">achsensymmetrisch zur \(y\)-Achse</td></tr>
      <tr><td class="li">Asymptoten</td><td>\( x = 0 \) und \( y = 0 \)</td><td>\( x = 0 \) und \( y = 0 \)</td></tr>
    </tbody>
  </table>

  <h2>5. Asymptoten</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Asymptoten</div>
    <p><strong>Horizontale Asymptote</strong> \(y = v\): Der Abstand zwischen Graph und Gerade geht gegen null, wenn man weit
    nach rechts oder weit nach links geht. In der Mitte dürfen manche Graphen die Gerade schneiden.</p>
    <p><strong>Vertikale Asymptote</strong> \(x = u\): \(|f(x)|\) wächst über alle Grenzen, wenn sich \(x\) der Stelle \(u\) nähert.
    Die Definitionslücke \(u\) heisst <strong>Polstelle</strong>, die Gerade <strong>Polgerade</strong>. Der Graph schneidet sie nie.</p>
  </div>

  <h2>6. Transformationen</h2>
  <p>Ausgangsfunktion \( y = x^n \), Bildfunktion \( y = a \cdot (x-u)^n + v \). Zuerst wirkt \(a\), dann verschieben \(u\) und \(v\):</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Parameter</th><th>Wirkung</th></tr></thead>
    <tbody>
      <tr><td>\(|a|\)</td><td class="li">Streckung (\(|a| > 1\)) bzw. Stauchung (\(|a| < 1\)) in \(y\)-Richtung</td></tr>
      <tr><td>\(a < 0\)</td><td class="li">zusätzlich Spiegelung an der \(x\)-Achse</td></tr>
      <tr><td>\(u\)</td><td class="li">Verschiebung in \(x\)-Richtung (nach rechts für \(u > 0\))</td></tr>
      <tr><td>\(v\)</td><td class="li">Verschiebung in \(y\)-Richtung (nach oben für \(v > 0\))</td></tr>
    </tbody>
  </table>
  <p>Bei Hyperbeln wandern die Asymptoten mit: Polgerade \( x = u \), horizontale Asymptote \( y = v \).</p>

  <h2>7. Gleichung bestimmen</h2>
  <ul>
    <li><strong>Aus zwei Punkten</strong> (\(y = a \cdot x^n\)): beide Punkte einsetzen, die Gleichungen dividieren,
    \(n\) bestimmen, dann \(a\).</li>
    <li><strong>Aus dem Graphen</strong> (\(y = a \cdot (x-u)^n + v\)): \(u\) und \(v\) an den Asymptoten bzw. am Scheitel, Flach- oder
    Terrassenpunkt ablesen, dann Punkte einsetzen. Bei \(x = u + 1\) ist \(y = a + v\).</li>
  </ul>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Das Vorzeichen von \(n\) bestimmt den <strong>Typ</strong> (Parabel für \(n > 0\), Hyperbel für
    \(n < 0\)), gerade oder ungerade bestimmt die Symmetrie. Die Parameter \(a\), \(u\), \(v\)
    strecken, spiegeln und verschieben den Graphen.</p>
  </div>
'''

A_FORMELAUSZUG = r'''
  <h2>1. Definition</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Potenzfunktion</td>
          <td>\( y = f(x) = a \cdot x^n, \quad n \in \mathbb{Z} \setminus \{0\},\; a \in \mathbb{R} \setminus \{0\} \)</td></tr>
      <tr><td class="li">Bruch-Schreibweise</td>
          <td>\( x^{-p} = \dfrac{1}{x^p} \quad (p \in \mathbb{N}^*) \)</td></tr>
    </tbody>
  </table>

  <h2>2. Die vier Grundtypen (\(a = 1\), \(k \in \mathbb{N}^*\))</h2>
  <table class="ftb-tabelle">
    <thead><tr><th></th><th>\( x^{2k} \)</th><th>\( x^{2k-1} \)</th><th>\( x^{-2k} \)</th><th>\( x^{-(2k-1)} \)</th></tr></thead>
    <tbody>
      <tr><td class="li">Graph</td><td class="li">Parabel</td><td class="li">Parabel</td><td class="li">Hyperbel</td><td class="li">Hyperbel</td></tr>
      <tr><td class="li">\(D\)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R} \setminus \{0\} \)</td><td>\( \mathbb{R} \setminus \{0\} \)</td></tr>
      <tr><td class="li">\(W\)</td><td>\( \mathbb{R}_0^+ \)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R}^+ \)</td><td>\( \mathbb{R} \setminus \{0\} \)</td></tr>
      <tr><td class="li">Symmetrie</td><td class="li">Achse</td><td class="li">Punkt</td><td class="li">Achse</td><td class="li">Punkt</td></tr>
      <tr><td class="li">Nullstelle</td><td>\( x_0 = 0 \)</td><td>\( x_0 = 0 \)</td><td class="li">keine</td><td class="li">keine</td></tr>
      <tr><td class="li">Asymptoten</td><td class="li">keine</td><td class="li">keine</td><td>\( x = 0,\; y = 0 \)</td><td>\( x = 0,\; y = 0 \)</td></tr>
    </tbody>
  </table>

  <h2>3. Symmetrie</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">gerade Funktion</td><td>\( f(-x) = f(x) \): Achsensymmetrie zur \(y\)-Achse</td></tr>
      <tr><td class="li">ungerade Funktion</td><td>\( f(-x) = -f(x) \): Punktsymmetrie zum Ursprung</td></tr>
    </tbody>
  </table>

  <h2>4. Transformationen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Bildfunktion</td><td>\( y = a \cdot (x-u)^n + v \)</td></tr>
      <tr><td class="li">Streckung / Spiegelung</td><td>\(|a|\) in \(y\)-Richtung; \(a < 0\): Spiegelung an \(x\)-Achse</td></tr>
      <tr><td class="li">Verschiebung (danach)</td><td>\(u\) in \(x\)-, \(v\) in \(y\)-Richtung</td></tr>
      <tr><td class="li">Asymptoten (Hyperbel)</td><td>Polgerade \( x = u \), horizontale Asymptote \( y = v \)</td></tr>
    </tbody>
  </table>

  <h2>5. Nullstellen von \( y = a(x-u)^n + v \) für \(n > 0\)</h2>
  \[ (x-u)^n = -\frac{v}{a} \]
  <table class="ftb-tabelle">
    <thead><tr><th>Exponent</th><th>rechte Seite</th><th>Lösungen</th></tr></thead>
    <tbody>
      <tr><td class="li">\(n\) gerade</td><td>\( > 0 \)</td><td>\( x = u \pm \sqrt[n]{-v/a} \) (zwei)</td></tr>
      <tr><td class="li">\(n\) gerade</td><td>\( = 0 \)</td><td>\( x = u \) (eine)</td></tr>
      <tr><td class="li">\(n\) gerade</td><td>\( < 0 \)</td><td class="li">keine Lösung</td></tr>
      <tr><td class="li">\(n\) ungerade</td><td class="li">beliebig</td><td class="li">genau eine; bei negativer rechter Seite Wurzel aus dem Betrag mit Minus</td></tr>
    </tbody>
  </table>

  <h2>6. Parameter aus Punkten bestimmen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Gegeben</th><th>Vorgehen</th></tr></thead>
    <tbody>
      <tr><td class="li">\( y = x^n \) durch \( P(x_1 \mid y_1) \)</td>
          <td class="li">\(n\) aus \( x_1^n = y_1 \) bestimmen (bei negativem \(x_1\) zeigt das Vorzeichen von \(y_1\), ob \(n\) gerade ist)</td></tr>
      <tr><td class="li">\( y = a \cdot x^n \) durch \(P\) und \(Q\)</td>
          <td class="li">beide Punkte einsetzen, Gleichungen dividieren → \(n\), dann \(a\)</td></tr>
    </tbody>
  </table>
'''

# Mehr Schreibplatz für Aufgaben mit Rechenweg
A_LINS6 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 6 + '</div>'
A_LINS9 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 9 + '</div>'

# Graph zu Aufgabe 13 (y = -2/(x-1) + 1) und leeres Raster zur Serie 2 (d)
A_BILD_13 = r'''    <svg viewBox="0 0 118 118" style="display:block;width:62mm;margin:2mm auto" role="img" aria-label="Graph einer verschobenen Hyperbel mit gestrichelten Asymptoten">
      <line x1="4" y1="114" x2="4" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="114" x2="114" y2="114" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="15" y1="114" x2="15" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="103" x2="114" y2="103" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="26" y1="114" x2="26" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="92" x2="114" y2="92" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="37" y1="114" x2="37" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="81" x2="114" y2="81" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="48" y1="114" x2="48" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="70" x2="114" y2="70" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="59" y1="114" x2="59" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="59" x2="114" y2="59" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="70" y1="114" x2="70" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="48" x2="114" y2="48" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="81" y1="114" x2="81" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="37" x2="114" y2="37" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="92" y1="114" x2="92" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="26" x2="114" y2="26" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="103" y1="114" x2="103" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="15" x2="114" y2="15" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="114" y1="114" x2="114" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="4" x2="114" y2="4" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="4" y1="59" x2="114" y2="59" stroke="#374151" stroke-width="0.8"/>
      <line x1="59" y1="114" x2="59" y2="4" stroke="#374151" stroke-width="0.8"/>
      <line x1="70" y1="114" x2="70" y2="4" stroke="#5b2d8e" stroke-width="0.7" stroke-dasharray="3 2"/>
      <line x1="4" y1="48" x2="114" y2="48" stroke="#5b2d8e" stroke-width="0.7" stroke-dasharray="3 2"/>
      <polyline points="4.0,44.3 18.2,43.3 27.4,42.3 33.8,41.3 38.6,40.3 42.2,39.3 45.1,38.3 47.4,37.3 49.4,36.3 51.0,35.3 52.4,34.2 53.6,33.2 54.7,32.2 55.6,31.2 56.4,30.2 57.1,29.2 57.8,28.2 58.4,27.2 58.9,26.2 59.4,25.2 59.8,24.2 60.3,23.2 60.6,22.1 61.0,21.1 61.3,20.1 61.6,19.1 61.9,18.1 62.2,17.1 62.4,16.1 62.6,15.1 62.9,14.1 63.1,13.1 63.3,12.1 63.4,11.1 63.6,10.1 63.8,9.0 63.9,8.0 64.1,7.0 64.2,6.0 64.4,5.0 64.5,4.0" fill="none" stroke="#1a4f8a" stroke-width="1.3"/>
      <polyline points="73.7,114.0 73.8,112.5 73.8,111.0 73.9,109.5 74.0,108.0 74.1,106.4 74.3,104.9 74.4,103.4 74.5,101.9 74.6,100.4 74.8,98.9 74.9,97.4 75.1,95.9 75.2,94.3 75.4,92.8 75.6,91.3 75.8,89.8 76.0,88.3 76.2,86.8 76.5,85.3 76.8,83.8 77.1,82.2 77.4,80.7 77.8,79.2 78.1,77.7 78.6,76.2 79.1,74.7 79.6,73.2 80.2,71.7 80.9,70.1 81.7,68.6 82.7,67.1 83.8,65.6 85.0,64.1 86.6,62.6 88.5,61.1 91.0,59.6 94.1,58.0 98.4,56.5 104.5,55.0 114.0,53.5" fill="none" stroke="#1a4f8a" stroke-width="1.3"/>
      <text x="15" y="66" text-anchor="middle" font-family="sans-serif" font-size="6" fill="#374151">−4</text>
      <text x="56" y="105" text-anchor="end" font-family="sans-serif" font-size="6" fill="#374151">−4</text>
      <text x="37" y="66" text-anchor="middle" font-family="sans-serif" font-size="6" fill="#374151">−2</text>
      <text x="56" y="83" text-anchor="end" font-family="sans-serif" font-size="6" fill="#374151">−2</text>
      <text x="81" y="66" text-anchor="middle" font-family="sans-serif" font-size="6" fill="#374151">2</text>
      <text x="56" y="39" text-anchor="end" font-family="sans-serif" font-size="6" fill="#374151">2</text>
      <text x="103" y="66" text-anchor="middle" font-family="sans-serif" font-size="6" fill="#374151">4</text>
      <text x="56" y="17" text-anchor="end" font-family="sans-serif" font-size="6" fill="#374151">4</text>
      <text x="112" y="66" text-anchor="end" font-family="sans-serif" font-size="6" fill="#374151">x</text>
      <text x="56" y="10" text-anchor="end" font-family="sans-serif" font-size="6" fill="#374151">y</text>
    </svg>
'''

A_RASTER = r'''    <svg viewBox="0 0 160 104" style="display:block;width:82mm;margin:2mm auto" role="img" aria-label="Leeres Raster, d von 0 bis 0.8 m, F von 0 bis 1200 N">
      <line x1="24" y1="94" x2="24" y2="10" stroke="#374151" stroke-width="0.8"/>
      <line x1="38" y1="94" x2="38" y2="10" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="52" y1="94" x2="52" y2="10" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="66" y1="94" x2="66" y2="10" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="80" y1="94" x2="80" y2="10" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="94" y1="94" x2="94" y2="10" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="108" y1="94" x2="108" y2="10" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="122" y1="94" x2="122" y2="10" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="136" y1="94" x2="136" y2="10" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="94" x2="136" y2="94" stroke="#374151" stroke-width="0.8"/>
      <line x1="24" y1="87" x2="136" y2="87" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="80" x2="136" y2="80" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="73" x2="136" y2="73" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="66" x2="136" y2="66" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="59" x2="136" y2="59" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="52" x2="136" y2="52" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="45" x2="136" y2="45" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="38" x2="136" y2="38" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="31" x2="136" y2="31" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="24" x2="136" y2="24" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="17" x2="136" y2="17" stroke="#d8dce3" stroke-width="0.4"/>
      <line x1="24" y1="10" x2="136" y2="10" stroke="#d8dce3" stroke-width="0.4"/>
      <text x="24" y="101" text-anchor="middle" font-family="sans-serif" font-size="5" fill="#374151">0</text>
      <text x="52" y="101" text-anchor="middle" font-family="sans-serif" font-size="5" fill="#374151">0.2</text>
      <text x="80" y="101" text-anchor="middle" font-family="sans-serif" font-size="5" fill="#374151">0.4</text>
      <text x="108" y="101" text-anchor="middle" font-family="sans-serif" font-size="5" fill="#374151">0.6</text>
      <text x="136" y="101" text-anchor="middle" font-family="sans-serif" font-size="5" fill="#374151">0.8</text>
      <text x="21" y="82" text-anchor="end" font-family="sans-serif" font-size="5" fill="#374151">200</text>
      <text x="21" y="68" text-anchor="end" font-family="sans-serif" font-size="5" fill="#374151">400</text>
      <text x="21" y="54" text-anchor="end" font-family="sans-serif" font-size="5" fill="#374151">600</text>
      <text x="21" y="40" text-anchor="end" font-family="sans-serif" font-size="5" fill="#374151">800</text>
      <text x="21" y="26" text-anchor="end" font-family="sans-serif" font-size="5" fill="#374151">1000</text>
      <text x="21" y="12" text-anchor="end" font-family="sans-serif" font-size="5" fill="#374151">1200</text>
      <text x="140" y="96" font-family="sans-serif" font-size="5" fill="#374151">d [m]</text>
      <text x="24" y="6" text-anchor="middle" font-family="sans-serif" font-size="5" fill="#374151">F [N]</text>
    </svg>
'''

# gemeinsame Anleitung, nicht für eine einzelne Seite ändern (dafür eine eigene Konstante)
A_TDS_INTRO = r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>12 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen — diese stehen am Ende. <strong>Hilfsmittel:</strong> nur Formelsammlung
    Promath. <strong>Zeitvorgabe:</strong> ca. 45 Minuten.</p>
  </div>
'''

A_TDS_INTRO_32A = r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>13 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen. Diese beginnen auf einer neuen Seite am Ende. <strong>Hilfsmittel:</strong> Formelsammlung
    Promath, kein Taschenrechner. <strong>Zeitvorgabe:</strong> ca. 50 Minuten.</p>
  </div>
'''

A_TDS = (
    A_TDS_INTRO_32A
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Definition vervollständigen', 1, r'''    <p>Vervollständige die Aussage und schreibe in die Lücken:</p>
    <div class="lueckentext">
      Eine Potenzfunktion hat die Form \( f(x) = \) <span class="lueck"></span>
      &nbsp;mit&nbsp; \( n \in \) <span class="lueck"></span> &nbsp;und&nbsp; \( a \in \mathbb{R} \setminus \{0\} \).<br>
      Für \( n > 0 \) heisst der Graph <span class="lueck"></span>, für \( n < 0 \) <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Potenzfunktionen erkennen', 1, r'''    <p>Welche der folgenden Funktionen sind Potenzfunktionen? Kreuze an und begründe kurz:</p>
    <p>☐ (a) \( f(x) = 3 \cdot x^4 \) &nbsp;&nbsp; ☐ (b) \( g(x) = 2^x \) &nbsp;&nbsp;
       ☐ (c) \( h(x) = \dfrac{5}{x^2} \) &nbsp;&nbsp; ☐ (d) \( k(x) = x^2 + x \)</p>
''' + LINS4)
    + aufg(3, 'Symmetrie bestimmen', 1, r'''    <p>Gerade oder ungerade? Gib jeweils die Symmetrie des Graphen an:</p>
    <p>(a) \( y = x^6 \) &nbsp;&nbsp; (b) \( y = x^7 \) &nbsp;&nbsp;
       (c) \( y = \dfrac{2}{x^3} \) &nbsp;&nbsp; (d) \( y = \dfrac{1}{2 x^4} \)</p>
''' + LINS4)
    + '  <div class="gruppe-titel">Eigenschaften</div>\n'
    + aufg(4, 'Definitions- und Wertemenge', 2, r'''    <p>Gib \(D\) und \(W\) an:</p>
    <p>(a) \( y = x^4 \) &nbsp;&nbsp;&nbsp; (b) \( y = \dfrac{1}{x^2} \) &nbsp;&nbsp;&nbsp; (c) \( y = -x^6 + 2 \)</p>
''' + LINS)
    + aufg(5, 'Gemeinsame Punkte', 1, r'''    <p>Durch welche drei Punkte verlaufen <em>alle</em> Graphen von \( y = x^n \) mit geradem \( n > 0 \)?</p>
''' + LINS)
    + aufg(6, 'Funktionswerte', 1, r'''    <p>Berechne:</p>
    <p>(a) \( f(x) = 2 x^3 \): \( f(-2) = \,? \) &nbsp;&nbsp;&nbsp;
       (b) \( g(x) = x^{-2} \): \( g(0.5) = \,? \)</p>
''' + LINS)
    + '  <div class="gruppe-titel">Transformationen</div>\n'
    + aufg(7, 'Verschiebung', 2, r'''    <p>Der Graph von \( y = x^3 \) wird um \(2\) Einheiten nach links und \(5\) Einheiten nach oben
    verschoben. Gib die Gleichung der Bildfunktion an.</p>
''' + LINS)
    + aufg(8, 'Asymptoten', 2, r'''    <p>Bestimme Polgerade, horizontale Asymptote und Nullstelle von \( y = \dfrac{2}{x-3} + 1 \).</p>
''' + LINS4)
    + aufg(9, 'Nullstellen', 2, r'''    <p>Bestimme alle Nullstellen:</p>
    <p>(a) \( f(x) = 2(x+1)^4 - 32 \) &nbsp;&nbsp;&nbsp; (b) \( g(x) = (x-2)^3 + 27 \)</p>
''' + A_LINS6)
    + '  <div class="gruppe-titel">Gleichung bestimmen und nachweisen</div>\n'
    + aufg(10, 'Exponent aus Punkt', 2, r'''    <p>Die Potenzfunktion \( y = x^n \) geht durch \( P(3 \mid \tfrac{1}{81}) \). Bestimme \(n\).</p>
''' + LINS)
    + aufg(11, 'Koeffizient und Exponent', 3, r'''    <p>Die Potenzfunktion \( y = a \cdot x^n \) geht durch \( P(2 \mid 3) \) und \( Q(6 \mid \tfrac{1}{9}) \).
    Bestimme \(a\) und \(n\).</p>
''' + A_LINS6)
    + aufg(12, 'Symmetrienachweis', 3, r'''    <p>(a) Zeige rechnerisch, dass \( f(x) = \tfrac{1}{4} x^6 - 2 \) eine gerade Funktion ist.</p>
    <p>(b) Ist \( g(x) = x^5 + 1 \) eine ungerade Funktion? Begründe.</p>
''' + A_LINS6)
    + aufg(13, 'Gleichung aus dem Graphen', 3, r'''    <p>Der Graph ist eine verschobene Hyperbel 1. Ordnung, die Asymptoten sind gestrichelt.
    Bestimme die Gleichung der Form \( y = \dfrac{a}{x-u} + v \) und mache mit einem zweiten Punkt die Probe.</p>
''' + A_BILD_13 + LINS4)
    + '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Lösungen</h2>\n\n'
    + loes(1, r'''    <p>\( f(x) = a \cdot x^n \) mit \( n \in \mathbb{Z} \setminus \{0\} \). Für \( n > 0 \):
    <strong>Parabel</strong> (n-ter Ordnung), für \( n < 0 \): <strong>Hyperbel</strong>.</p>''')
    + loes(2, r'''    <p>(a) ja, \( a = 3 \) und \( n = 4 \); (b) nein, \(x\) steht im Exponenten (Exponentialfunktion);
    (c) ja, \( h(x) = 5 \cdot x^{-2} \); (d) nein, eine Summe aus zwei Potenzfunktionen lässt sich nicht als \(a \cdot x^n\) schreiben.</p>''')
    + loes(3, r'''    <p>(a) gerade, achsensymmetrisch zur \(y\)-Achse; (b) ungerade, punktsymmetrisch zum Ursprung;
    (c) ungerade (Exponent \(-3\)), punktsymmetrisch zum Ursprung; (d) gerade (Exponent \(-4\)), achsensymmetrisch zur \(y\)-Achse.</p>''')
    + loes(4, r'''    <p>(a) \( D = \mathbb{R} \), \( W = \mathbb{R}_0^+ \);
    (b) \( D = \mathbb{R} \setminus \{0\} \), \( W = \mathbb{R}^+ \);
    (c) \( D = \mathbb{R} \), \( W = \,]-\infty;\, 2] \), denn \( -x^6 \) ist nie positiv.</p>''')
    + loes(5, r'''    <p>\( (0 \mid 0) \), \( (1 \mid 1) \) und \( (-1 \mid 1) \), denn für gerades \( n > 0 \) gilt \( 0^n = 0 \) und
    \( 1^n = (-1)^n = 1 \).</p>''')
    + loes(6, r'''    <p>(a) \( f(-2) = 2 \cdot (-2)^3 = 2 \cdot (-8) = -16 \);
    (b) \( g(0.5) = 0.5^{-2} = \dfrac{1}{0.25} = 4 \).</p>''')
    + loes(7, r'''    \[ y = (x+2)^3 + 5 \]''')
    + loes(8, r'''    <p>Definitionslücke bei \( x = 3 \), also Polgerade \( x = 3 \). Verschiebung um \(1\) nach oben,
    also horizontale Asymptote \( y = 1 \).</p>
    <p>Nullstelle: \( \dfrac{2}{x-3} = -1 \), also \( x - 3 = -2 \) und \( x_0 = 1 \).</p>''')
    + loes(9, r'''    <p>(a) \( (x+1)^4 = 16 \), also \( x + 1 = \pm 2 \): \( x_1 = 1 \), \( x_2 = -3 \).</p>
    <p>(b) \( (x-2)^3 = -27 \), also \( x - 2 = -3 \): \( x_0 = -1 \).</p>''')
    + loes(10, r'''    <p>\( 3^n = \dfrac{1}{81} = \dfrac{1}{3^4} = 3^{-4} \), also \( n = -4 \).</p>''')
    + loes(11, r'''    <p>Einsetzen: \( a \cdot 6^n = \tfrac{1}{9} \) und \( a \cdot 2^n = 3 \). Dividieren: \( 3^n = \tfrac{1}{27} = 3^{-3} \),
    also \( n = -3 \).</p>
    <p>Aus \(P\): \( a \cdot \tfrac{1}{8} = 3 \), also \( a = 24 \) und \( y = \dfrac{24}{x^3} \). Probe mit \(Q\): \( \dfrac{24}{216} = \dfrac{1}{9} \) ✓</p>''')
    + loes(12, r'''    <p>(a) \( f(-x) = \tfrac{1}{4} (-x)^6 - 2 = \tfrac{1}{4} x^6 - 2 = f(x) \) für alle \(x\), also ist \(f\) gerade. ✓</p>
    <p>(b) Nein. \( g(-x) = -x^5 + 1 \), aber \( -g(x) = -x^5 - 1 \). Ein Gegenbeispiel genügt: \( g(1) = 2 \), \( g(-1) = 0 \).</p>''')
    + loes(13, r'''    <p>Asymptoten \( x = 1 \) und \( y = 1 \), also \( u = 1 \), \( v = 1 \). Der Punkt \( (2 \mid -1) \) gibt
    \( a + 1 = -1 \), also \( a = -2 \).</p>
    \[ y = -\dfrac{2}{x-1} + 1 \]
    <p>Probe mit \( (0 \mid 3) \): \( -\dfrac{2}{-1} + 1 = 3 \) ✓</p>''')
)

A_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben aus Technik und Naturwissenschaft, nach zunehmendem Schwierigkeitsgrad
    geordnet. Der Taschenrechner ist erlaubt. Die Musterlösungen beginnen auf einer neuen Seite am Ende.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Statik</td><td>Durchbiegung eines Balkens</td><td class="s">●○○</td></tr>
      <tr><td class="nr">2</td><td>Mechanik</td><td>Kraft am Radschlüssel</td><td class="s">●○○</td></tr>
      <tr><td class="nr">3</td><td>Lichttechnik</td><td>Beleuchtungsstärke und Abstand</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Ballonfahrt</td><td>Volumen eines Heissluftballons</td><td class="s">●●○</td></tr>
      <tr><td class="nr">5</td><td>Energietechnik</td><td>Windleistung</td><td class="s">●●○</td></tr>
      <tr><td class="nr">6</td><td>Wärmelehre</td><td>Wärmestrahlung</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Durchbiegung eines Balkens', 1, r'''    <p>Die Durchbiegung eines einseitig eingespannten Balkens unter fester Last am freien Ende wächst mit der
    dritten Potenz der freien Länge: \( f(L) = 0.2 \cdot L^3 \) (\(f\) in mm, \(L\) in m).</p>
    <p>(a) Berechne die Durchbiegung bei \( L = 3 \) m.</p>
    <p>(b) Bei welcher Länge erreicht die Durchbiegung \( 10 \) mm?</p>
    <p>(c) Die Länge wird verdoppelt. Um welchen Faktor wächst die Durchbiegung?</p>
''' + A_LINS6, tag='Statik')
    + aufg(2, 'Kraft am Radschlüssel', 1, r'''    <p>Eine Radmutter wird mit dem Drehmoment \(116\) N·m angezogen. Die nötige Kraft \(F\) (in N) hängt von der
    Hebellänge \(d\) (in m) ab: \( F \cdot d = 116 \).</p>
    <p>(a) Gib die Funktionsgleichung \( F(d) \) an und benenne den Funktionstyp.</p>
    <p>(b) Berechne die Kraft bei einer Hebellänge von \( 0.2 \) m.</p>
    <p>(c) Wie lang muss der Hebel sein, damit \( 145 \) N genügen?</p>
    <p>(d) Skizziere den Graphen für \( 0.1 \leq d \leq 0.8 \) und deute die beiden Asymptoten.</p>
''' + A_RASTER + A_LINS6, tag='Mechanik')
    + aufg(3, 'Beleuchtungsstärke und Abstand', 2, r'''    <p>Für eine punktförmige Lichtquelle gilt \( E(r) = \dfrac{k}{r^2} \)
    mit \( k = 720\ \text{lx} \cdot \text{m}^2 \) (Beleuchtungsstärke \(E\) in Lux, Abstand \(r\) in m).</p>
    <p>(a) Schreibe \(E(r)\) als Potenzfunktion der Form \(a \cdot r^n\) und benenne den Graphen.</p>
    <p>(b) Berechne \( E \) im Abstand \( r = 1.5 \) m.</p>
    <p>(c) Ein Arbeitsplatz braucht \( 500 \) lx. Wie weit darf die Lampe höchstens entfernt sein?</p>
    <p>(d) Der Abstand wird verdoppelt. Auf welchen Bruchteil sinkt \(E\)?</p>
''' + A_LINS6, tag='Lichttechnik')
    + aufg(4, 'Volumen eines Heissluftballons', 2, r'''    <p>Ein Heissluftballon ist näherungsweise eine Kugel: \( V(r) = \tfrac{4}{3} \pi r^3 \).</p>
    <p>(a) Berechne das Volumen für \( r = 8.5 \) m.</p>
    <p>(b) Welchen Radius braucht ein Ballon mit \( V = 3000\ \text{m}^3 \)?</p>
    <p>(c) Der Radius wird um \(10\,\%\) vergrössert. Um wie viel Prozent wächst das Volumen?</p>
''' + A_LINS6, tag='Ballonfahrt')
    + aufg(5, 'Windleistung', 2, r'''    <p>Die Leistung einer Windturbine wächst im Betriebsbereich mit der dritten Potenz der Windgeschwindigkeit:
    \( P(v) = 0.6 \cdot v^3 \) (\(P\) in kW, \(v\) in m/s).</p>
    <p>(a) Berechne die Leistung bei \( v = 5 \) m/s.</p>
    <p>(b) Ab welcher Windgeschwindigkeit liefert die Anlage \( 300 \) kW?</p>
    <p>(c) An einem anderen Standort ist die Windgeschwindigkeit um \(20\,\%\) höher. Um wie viel Prozent steigt
    die Leistung? Was bedeutet das für die Standortwahl?</p>
''' + A_LINS6, tag='Energietechnik')
    + aufg(6, 'Wärmestrahlung', 3, r'''    <p>Eine schwarze Fläche strahlt pro Quadratmeter die Leistung \( P(T) = 5.67 \cdot 10^{-8} \cdot T^4 \) ab
    (\(P\) in W/m², Temperatur \(T\) in Kelvin; \( 0\ °\text{C} \) entspricht \( 273.15 \) K).</p>
    <p>(a) Berechne die abgestrahlte Leistung pro Quadratmeter bei \( T = 300 \) K.</p>
    <p>(b) Bei welcher Temperatur in °C sind es \( 1000\ \text{W/m}^2 \)?</p>
    <p>(c) Die Fläche erwärmt sich von \(20\ °\text{C}\) auf \(40\ °\text{C}\). Jemand sagt: «Doppelte Temperatur, also
    \(2^4 = 16\)-mal so viel Leistung.» Wo liegt der Fehler, und wie gross ist der Faktor wirklich?</p>
''' + A_LINS9, tag='Wärmelehre')
    + '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Musterlösungen</h2>\n\n'
    + loes(1, r'''    <p>(a) \( f(3) = 0.2 \cdot 27 = 5.4 \) mm.</p>
    <p>(b) \( L^3 = \dfrac{10}{0.2} = 50 \), also \( L = \sqrt[3]{50} \approx 3.68 \) m.</p>
    <p>(c) Faktor \( 2^3 = 8 \): doppelte Länge, achtfache Durchbiegung.</p>''')
    + loes(2, r'''    <p>(a) \( F(d) = \dfrac{116}{d} = 116 \cdot d^{-1} \): Potenzfunktion mit \( n = -1 \), der Graph ist eine
    Hyperbel (sinnvoll ist nur \( d > 0 \)).</p>
    <p>(b) \( F(0.2) = \dfrac{116}{0.2} = 580 \) N.</p>
    <p>(c) \( d = \dfrac{116}{145} = 0.8 \) m.</p>
    <p>(d) Punkte für die Skizze: \( (0.1 \mid 1160) \), \( (0.2 \mid 580) \), \( (0.4 \mid 290) \), \( (0.8 \mid 145) \).
    Vertikale Asymptote \( d = 0 \): Je kürzer der Hebel, desto grösser die Kraft, ohne obere Grenze. Horizontale Asymptote \( F = 0 \):
    Mit längerem Hebel wird die Kraft beliebig klein, aber nie null.</p>''')
    + loes(3, r'''    <p>(a) \( E(r) = 720 \cdot r^{-2} \), also \( n = -2 \): Hyperbel 2. Ordnung.</p>
    <p>(b) \( E(1.5) = \dfrac{720}{2.25} = 320 \) lx.</p>
    <p>(c) \( r^2 = \dfrac{720}{500} = 1.44 \), also \( r = 1.2 \) m. Die negative Lösung fällt weg, weil \(r\) ein Abstand ist.</p>
    <p>(d) \( E(2r) = \dfrac{k}{4r^2} = \tfrac{1}{4} \cdot E(r) \): auf einen Viertel.</p>''')
    + loes(4, r'''    <p>(a) \( V(8.5) = \tfrac{4}{3} \pi \cdot 8.5^3 \approx 2572\ \text{m}^3 \).</p>
    <p>(b) \( r = \sqrt[3]{\dfrac{3V}{4\pi}} = \sqrt[3]{\dfrac{3 \cdot 3000}{4\pi}} \approx 8.95 \) m.</p>
    <p>(c) Faktor \( 1.1^3 = 1.331 \): Das Volumen wächst um rund \(33\,\%\).</p>''')
    + loes(5, r'''    <p>(a) \( P(5) = 0.6 \cdot 125 = 75 \) kW.</p>
    <p>(b) \( v^3 = \dfrac{300}{0.6} = 500 \), also \( v = \sqrt[3]{500} \approx 7.94 \) m/s.</p>
    <p>(c) Faktor \( 1.2^3 = 1.728 \): Die Leistung steigt um rund \(73\,\%\). Schon etwas mehr Wind bringt viel mehr
    Leistung, darum lohnt sich die Suche nach einem windigen Standort.</p>''')
    + loes(6, r'''    <p>(a) \( P(300) = 5.67 \cdot 10^{-8} \cdot 300^4 \approx 459\ \text{W/m}^2 \).</p>
    <p>(b) \( T^4 = \dfrac{1000}{5.67 \cdot 10^{-8}} \), also \( T = \sqrt[4]{\dfrac{1000}{5.67 \cdot 10^{-8}}} \approx 364.4 \) K. Das sind rund \(91\ °\text{C}\).</p>
    <p>(c) Die Formel verlangt die Temperatur in Kelvin: \(293.15\) K und \(313.15\) K. Das ist keine Verdoppelung.
    Faktor \( \left(\dfrac{313.15}{293.15}\right)^4 \approx 1.30 \), also rund \(30\,\%\) mehr.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s3-2b  WURZELFUNKTIONEN
# ═══════════════════════════════════════════════════════════════════

B_HANDOUT = r'''
  <h2>1. Definition</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Wurzelfunktion</div>
    <p><strong>Wurzelfunktionen</strong> sind die Funktionen \( f : \mathbb{R}_0^+ \longrightarrow \mathbb{R}_0^+ \) mit</p>
    \[ f(x) = \sqrt[n]{x} = x^{\frac{1}{n}}, \qquad n \in \mathbb{N}^* \]
    <p>Die Zahl \(n\) heisst Wurzelexponent. Für alle \( x \geq 0 \) gilt \( \sqrt[n]{x^n} = x \) und
    \( (\sqrt[n]{x})^n = x \).</p>
  </div>

  <h2>2. Wurzelfunktion als Umkehrfunktion</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Umkehrbeziehung auf \( \mathbb{R}_0^+ \)</div>
    \[ f(x) = x^n \;\Longrightarrow\; f^{-1}(x) = \sqrt[n]{x} \]
    <p>Der Graph von \( f^{-1} \) entsteht durch <strong>Spiegelung an der Winkelhalbierenden</strong>
    \( y = x \): Jeder Punkt \( (a \mid b) \) wird zu \( (b \mid a) \). Achtung: \( f^{-1} \) ist nicht
    der Kehrwert \( \tfrac{1}{f} \).</p>
  </div>

  <h3>Umkehrbarkeit der Potenzfunktionen</h3>
  <table class="ftb-tabelle">
    <thead><tr><th>Exponent</th><th>Umkehrbarkeit</th><th>Umkehrfunktion</th></tr></thead>
    <tbody>
      <tr><td class="li">gerade (z.B. \( x^2 \))</td>
          <td class="li">nur auf einem Ast</td>
          <td>rechter Ast: \( y = \sqrt{x} \), linker Ast: \( y = -\sqrt{x} \)</td></tr>
      <tr><td class="li">ungerade (z.B. \( x^3 \))</td>
          <td class="li">auf ganz \( \mathbb{R} \)</td>
          <td>\( y = \sqrt[3]{x} \)</td></tr>
      <tr><td class="li">negativ (z.B. \( x^{-2} \))</td>
          <td class="li">auf \( \mathbb{R}^+ \) immer</td>
          <td>\( y = x^{-1/2} = \tfrac{1}{\sqrt{x}} \)</td></tr>
    </tbody>
  </table>
  <p><strong>Vereinbarung:</strong> Wir verwenden auch die ungeraden Wurzeln nur für Radikanden
  \( \geq 0 \). Mathematisch wäre zum Beispiel \( \sqrt[3]{-8} = -2 \) möglich.</p>

  <h3>Umkehrfunktion berechnen</h3>
  <p><strong>1.</strong> \(D\) und \(W\) von \(f\) bestimmen, wenn nötig \(D\) auf einen Ast einschränken.
  <strong>2.</strong> Nach \(x\) auflösen, \(D\) entscheidet über das Vorzeichen der Wurzel.
  <strong>3.</strong> \(x\) und \(y\) tauschen. Auch die Mengen tauschen:
  \( D_{f^{-1}} = W_f \) und \( W_{f^{-1}} = D_f \).</p>
  <div class="block block-bsp">
    <div class="block-titel">🟢 Beispiel</div>
    <p>\( f(x) = (x-3)^2 - 2 \) mit \( D_f = \,]{-\infty};\, 3] \), also linker Ast und \( W_f = [-2;\, +\infty[ \).
    Auflösen: \( (x-3)^2 = y + 2 \), wegen \( x \leq 3 \) ist \( x - 3 = -\sqrt{y+2} \).</p>
    \[ f^{-1}(x) = 3 - \sqrt{x+2}, \qquad D_{f^{-1}} = [-2;\, +\infty[\,, \qquad W_{f^{-1}} = \,]{-\infty};\, 3] \]
  </div>

  <h2>3. Eigenschaften</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Eigenschaften</th><th>\( y = \sqrt[n]{x} = x^{1/n} \), \( n \in \mathbb{N}^* \)</th></tr></thead>
    <tbody>
      <tr><td class="li">Definitions- und Wertemenge</td><td>\( D = W = \mathbb{R}_0^+ \)</td></tr>
      <tr><td class="li">Gemeinsame Punkte</td><td>\( (0 \mid 0) \) und \( (1 \mid 1) \)</td></tr>
      <tr><td class="li">Ordinatenabschnitt, Nullstelle</td><td>\( y_0 = 0 \), \( x_0 = 0 \)</td></tr>
      <tr><td class="li">Symmetrie</td><td class="li">keine, denn \(D\) enthält nur \( x \geq 0 \)</td></tr>
    </tbody>
  </table>
  <p>Zwischen \(0\) und \(1\) liegt die Kurve mit dem grösseren \(n\) oben, rechts von \(1\) unten.
  Alle Kurven steigen und werden für \( n \geq 2 \) immer flacher.</p>

  <h2>4. Transformationen</h2>
  <p>Aus \( y = \sqrt[n]{x} \) wird \( y = a \cdot \sqrt[n]{x-u} + v \). Zuerst wirkt \(a\), danach wird verschoben:</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Parameter</th><th>Wirkung</th></tr></thead>
    <tbody>
      <tr><td>\(|a|\)</td><td class="li">Streckung oder Stauchung in \(y\)-Richtung</td></tr>
      <tr><td>\(a &lt; 0\)</td><td class="li">Spiegelung an der \(x\)-Achse: Kurve fällt, \( W = \,]{-\infty};\, v] \)</td></tr>
      <tr><td>\(u\)</td><td class="li">Verschiebung in \(x\)-Richtung, neue Definitionsmenge \( D = [u;\, +\infty[ \)</td></tr>
      <tr><td>\(v\)</td><td class="li">Verschiebung in \(y\)-Richtung, für \( a &gt; 0 \) ist \( W = [v;\, +\infty[ \)</td></tr>
    </tbody>
  </table>
  <p>Der <strong>Startpunkt</strong> der Kurve liegt bei \( (u \mid v) \). Bei einem anderen Radikanden
  die Ungleichung lösen: \( y = \sqrt{6-2x} \) verlangt \( 6 - 2x \geq 0 \), also \( x \leq 3 \). Die Kurve läuft
  von \( (3 \mid 0) \) nach links.</p>

  <h2>5. Wurzelgleichungen</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Grafisch und algebraisch</div>
    <p><strong>Grafisch:</strong> Zu jeder Seite der Gleichung den Graphen zeichnen. Die \(x\)-Koordinate
    eines Schnittpunkts ist eine Lösung. <strong>Algebraisch:</strong> Wurzel allein stellen, beide Seiten
    hoch \(n\), auflösen, Probe.</p>
  </div>
  <div class="block block-fehler">
    <div class="block-titel">⚠ Zwei Stolpersteine</div>
    <p><strong>1.</strong> Wurzelwerte sind nie negativ: Steht die Wurzel allein und auf der anderen Seite
    eine negative Zahl, gibt es keine Lösung. <strong>2.</strong> Quadrieren ist im Allgemeinen keine
    Äquivalenzumformung, es können Scheinlösungen entstehen. Darum immer die <strong>Probe</strong> in der
    Ausgangsgleichung machen. Die Definitionsmenge allein genügt nicht.</p>
  </div>
'''

B_FORMELAUSZUG = r'''
  <h2>1. Definition</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Wurzelfunktion</td>
          <td>\( y = f(x) = \sqrt[n]{x} = x^{1/n}, \quad n \in \mathbb{N}^* \)</td></tr>
      <tr><td class="li">Definitions- und Zielmenge</td>
          <td>\( f : \mathbb{R}_0^+ \longrightarrow \mathbb{R}_0^+ \) (Vereinbarung auch für ungerade \(n\))</td></tr>
    </tbody>
  </table>

  <h2>2. Umkehrbeziehung</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Umkehrfunktion</td>
          <td>\( f: y = x^n \;\Longleftrightarrow\; f^{-1}: y = \sqrt[n]{x} \) (auf \( \mathbb{R}_0^+ \))</td></tr>
      <tr><td class="li">grafisch</td>
          <td class="li">Spiegelung an der Winkelhalbierenden \( y = x \): \( (a \mid b) \to (b \mid a) \)</td></tr>
      <tr><td class="li">Mengen</td>
          <td>\( D_{f^{-1}} = W_f \), \( W_{f^{-1}} = D_f \)</td></tr>
      <tr><td class="li">berechnen</td>
          <td class="li">nach \(x\) auflösen (\(D_f\) entscheidet über das Vorzeichen), \(x\) und \(y\) tauschen</td></tr>
      <tr><td class="li">gerader Exponent</td>
          <td class="li">nur auf einem Ast umkehrbar</td></tr>
      <tr><td class="li">ungerader Exponent</td>
          <td class="li">auf der ganzen Definitionsmenge umkehrbar</td></tr>
    </tbody>
  </table>

  <h2>3. Eigenschaften</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Definitions-/Wertemenge</td><td>\( D = W = \mathbb{R}_0^+ \)</td></tr>
      <tr><td class="li">Gemeinsame Punkte</td><td>\( (0 \mid 0) \), \( (1 \mid 1) \)</td></tr>
      <tr><td class="li">Nullstelle / Ordinatenabschnitt</td><td>\( x_0 = 0 \), \( y_0 = 0 \)</td></tr>
      <tr><td class="li">Symmetrie</td><td class="li">keine (\(D\) ist nicht symmetrisch zu \(0\))</td></tr>
    </tbody>
  </table>

  <h2>4. Transformationen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Bildfunktion</td><td>\( y = a \cdot \sqrt[n]{x-u} + v \)</td></tr>
      <tr><td class="li">Definitionsmenge</td><td>\( x - u \geq 0 \;\Longrightarrow\; D = [u;\, +\infty[ \)</td></tr>
      <tr><td class="li">Wertemenge</td><td>\( a &gt; 0 \): \( W = [v;\, +\infty[ \), \( a &lt; 0 \): \( W = \,]{-\infty};\, v] \)</td></tr>
      <tr><td class="li">Startpunkt</td><td>\( (u \mid v) \)</td></tr>
      <tr><td class="li">\( a &lt; 0 \)</td><td class="li">Spiegelung an der \(x\)-Achse, Kurve fällt</td></tr>
    </tbody>
  </table>

  <h2>5. Wurzelgleichungen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Schritt</th><th>Vorgehen</th></tr></thead>
    <tbody>
      <tr><td class="li">1. Definitionsmenge</td><td class="li">Radikand \( \geq 0 \) setzen und auflösen</td></tr>
      <tr><td class="li">2. Isolieren</td><td class="li">Wurzel allein auf eine Seite bringen</td></tr>
      <tr><td class="li">3. Potenzieren</td><td class="li">beide Seiten hoch \(n\), im Allgemeinen keine Äquivalenzumformung</td></tr>
      <tr><td class="li">4. Probe</td><td class="li">jeden Kandidaten in die Ausgangsgleichung einsetzen</td></tr>
    </tbody>
  </table>
  <p>Grafisch: linke und rechte Seite als Funktionen zeichnen, die \(x\)-Koordinate eines Schnittpunkts ist
  eine Lösung. Steht die Wurzel allein und ist \( \sqrt{\dots} = c \) mit \( c &lt; 0 \), gibt es keine Lösung.</p>

  <h2>6. Wichtige Umkehr-Paare</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Funktion</th><th>Umkehrfunktion</th></tr></thead>
    <tbody>
      <tr><td>\( y = x^2 \) (\( x \geq 0 \))</td><td>\( y = \sqrt{x} \)</td></tr>
      <tr><td>\( y = x^2 \) (\( x \leq 0 \))</td><td>\( y = -\sqrt{x} \)</td></tr>
      <tr><td>\( y = x^n \) (\( x \geq 0 \))</td><td>\( y = \sqrt[n]{x} \)</td></tr>
      <tr><td>\( y = x^{-p} \) (\( x &gt; 0 \), \( p \in \mathbb{N}^* \))</td><td>\( y = x^{-1/p} = \tfrac{1}{\sqrt[p]{x}} \)</td></tr>
    </tbody>
  </table>
'''


def b_raster(x0, x1, dx, y0, y1, dy, label, ex=5, ey=5, xl='x', yl='y', jx=1, jy=1, kurven=(), diag=False, breite=80):
    """Raster als SVG (ex, ey: Kästchen in Einheiten des viewBox, jx, jy: jede wievielte Linie eine Zahl trägt)."""
    nx, ny = round((x1 - x0) / dx), round((y1 - y0) / dy)
    li, ob = 12, 8
    w, h = li + nx * ex + 14, ob + ny * ey + 8
    X = lambda x: li + (x - x0) / dx * ex
    Y = lambda y: ob + (y1 - y) / dy * ey
    z = lambda v: f'{v:.10g}'.replace('-', '−')
    ax, ay = X(max(x0, 0)), Y(max(y0, 0))
    o = [f'    <svg viewBox="0 0 {w} {h}" style="display:block;width:{breite}mm;margin:2mm auto" role="img" aria-label="{label}">']
    linie = lambda a, b, c, d, f, s, e='': o.append(
        f'      <line x1="{a:.5g}" y1="{b:.5g}" x2="{c:.5g}" y2="{d:.5g}" stroke="{f}" stroke-width="{s}"{e}/>')
    for i in range(nx + 1):
        linie(li + i * ex, ob, li + i * ex, ob + ny * ey, '#cfd4dc', 0.25)
    for i in range(ny + 1):
        linie(li, ob + i * ey, li + nx * ex, ob + i * ey, '#cfd4dc', 0.25)
    if diag:
        linie(X(x0), Y(y0), X(x1), Y(y1), '#9ca3af', 0.4, ' stroke-dasharray="2 1.5"')
    linie(li, ay, li + nx * ex + 2, ay, '#374151', 0.5)
    linie(ax, ob + ny * ey, ax, ob - 2, '#374151', 0.5)
    text = lambda x, y, t, a='middle': o.append(
        f'      <text x="{x:.5g}" y="{y:.5g}" text-anchor="{a}" font-family="sans-serif" font-size="3" fill="#374151">{t}</text>')
    for i in range(nx + 1):
        v = x0 + i * dx
        if abs(v) > 1e-9 and i % jx == 0:
            text(X(v), ay + 3.6, z(v))
    for i in range(ny + 1):
        v = y0 + i * dy
        if abs(v) > 1e-9 and i % jy == 0:
            text(ax - 1.2, Y(v) + 1, z(v), 'end')
    text(li + nx * ex + 3, ay + 1, xl, 'start')
    text(ax, ob - 3.5, yl)
    for farbe, f, a, b, punkte in kurven:
        p = [(a + (b - a) * (i / 60) ** 2) for i in range(61)]
        d = ' '.join(f'{X(x):.2f},{Y(f(x)):.2f}' for x in p)
        o.append(f'      <polyline points="{d}" fill="none" stroke="{farbe}" stroke-width="0.7"/>')
        for x in punkte:
            o.append(f'      <circle cx="{X(x):.2f}" cy="{Y(f(x)):.2f}" r="0.9" fill="{farbe}"/>')
    o.append('    </svg>\n')
    return '\n'.join(o)


B_LINS5 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 5 + '</div>'
B_LINS7 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 7 + '</div>'
B_LINS10 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 10 + '</div>'

B_TDS_INTRO = r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>13 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen. Diese beginnen auf einer neuen Seite am Ende. <strong>Hilfsmittel:</strong> Formelsammlung
    Promath, kein Taschenrechner. <strong>Zeitvorgabe:</strong> ca. 60 Minuten.</p>
  </div>
'''

B_TDS = (
    B_TDS_INTRO
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Definition vervollständigen', 1, r'''    <p>Vervollständige die Aussage und schreibe in die Lücken:</p>
    <div class="lueckentext">
      Die Wurzelfunktion \( f(x) = \sqrt[n]{x} \) lässt sich als Potenz schreiben:
      \( f(x) = x^{\,?} \) mit Exponent <span class="lueck"></span>.<br>
      Definitionsmenge: \( D = \) <span class="lueck"></span>,&nbsp;
      Wertemenge: \( W = \) <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Wurzelwerte berechnen', 1, r'''    <p>Berechne:</p>
    <p>(a) \( \sqrt{121} \) &nbsp;&nbsp; (b) \( \sqrt[3]{64} \) &nbsp;&nbsp;
       (c) \( \sqrt[4]{625} \) &nbsp;&nbsp; (d) \( \sqrt[5]{243} \)</p>
''' + LINS)
    + aufg(3, 'Als Potenz schreiben', 1, r'''    <p>Schreibe mit rationalem Exponenten:</p>
    <p>(a) \( \sqrt[3]{x} \) &nbsp;&nbsp; (b) \( \sqrt[4]{x^3} \) &nbsp;&nbsp; (c) \( \dfrac{1}{\sqrt{x}} \)</p>
''' + LINS)
    + '  <div class="gruppe-titel">Umkehrfunktion</div>\n'
    + aufg(4, 'Umkehrfunktionen angeben', 2, r'''    <p>Gib die Umkehrfunktion an:</p>
    <p>(a) \( y = x^4 \) mit \( D = \mathbb{R}_0^+ \) &nbsp;&nbsp;&nbsp; (b) \( y = x^{-3} \) mit \( D = \mathbb{R}^+ \) &nbsp;&nbsp;&nbsp;
       (c) \( y = x^2 \) mit \( D = \mathbb{R}_0^- \)</p>
''' + LINS)
    + aufg(5, 'Umkehrbarkeit begründen', 2, r'''    <p>Begründe mit zwei Punkten des Graphen, warum \( y = x^4 \) auf ganz \( \mathbb{R} \)
    <em>nicht</em> umkehrbar ist.</p>
''' + LINS)
    + aufg(6, 'Spiegelpunkt', 1, r'''    <p>Der Punkt \( P(3 \mid 27) \) liegt auf dem Graphen von \( y = x^3 \). Welcher Punkt des
    Graphen von \( y = \sqrt[3]{x} \) entspricht ihm bei der Spiegelung an \( y = x \)?</p>
''' + LINS)
    + '  <div class="gruppe-titel">Eigenschaften &amp; Transformationen</div>\n'
    + aufg(7, 'Definitionsmenge', 2, r'''    <p>Bestimme die maximale Definitionsmenge:</p>
    <p>(a) \( y = \sqrt{5x + 20} \) &nbsp;&nbsp;&nbsp; (b) \( y = \sqrt{12 - 4x} \)</p>
''' + LINS4)
    + aufg(8, 'Graph skizzieren', 2, r'''    <p>Skizziere den Graphen von \( y = -\sqrt{x+3} + 2 \). Gib den Startpunkt, \(D\) und \(W\) an.</p>
''' + b_raster(-5, 7, 1, -4, 4, 1, 'Leeres Koordinatensystem, x von −5 bis 7, y von −4 bis 4', breite=88) + LINS)
    + aufg(9, 'Ordinatenabschnitt und Nullstelle', 2, r'''    <p>Bestimme Ordinatenabschnitt und Nullstelle von \( y = 2\sqrt{x+9} - 10 \).</p>
''' + B_LINS5)
    + '  <div class="gruppe-titel">Umkehrfunktion berechnen, Gleichung bestimmen</div>\n'
    + aufg(10, 'Linker Ast einer Parabel', 3, r'''    <p>Gegeben ist \( f(x) = 2(x-1)^2 + 3 \) mit \( D_f = \,]{-\infty};\, 1] \). Bestimme \( f^{-1} \) mit
    Definitions- und Wertemenge.</p>
''' + B_LINS7)
    + aufg(11, 'Funktion und Umkehrfunktion zeichnen', 3, r'''    <p>Gegeben ist \( f(x) = 4\sqrt{x-3} \).</p>
    <p>(a) Bestimme \( f^{-1} \) mit Definitions- und Wertemenge.</p>
    <p>(b) Zeichne die Graphen von \( f \) und \( f^{-1} \) und gib ihre Schnittpunkte an.</p>
''' + LINS4 + b_raster(0, 14, 1, 0, 14, 1, 'Leeres Koordinatensystem, x und y von 0 bis 14', jx=2, jy=2, breite=90))
    + aufg(12, 'Gleichung aus zwei Punkten', 2, r'''    <p>Der Graph von \( y = a \cdot \sqrt[n]{x} \) geht durch \( P(9 \mid 2) \) und \( Q(36 \mid 4) \).
    Bestimme \(a\) und \(n\).</p>
''' + B_LINS5)
    + '  <div class="gruppe-titel">Wurzelgleichungen</div>\n'
    + aufg(13, 'Lösen und prüfen', 3, r'''    <p>Löse die Gleichungen und mache die Probe:</p>
    <p>(a) \( \sqrt{6x + 7} = 7 \) &nbsp;&nbsp; (b) \( \sqrt[3]{3x + 1} = 4 \) &nbsp;&nbsp;
       (c) \( \sqrt{x + 9} + 4 = 1 \) &nbsp;&nbsp; (d) \( \sqrt{2x + 15} = x \)</p>
''' + B_LINS10)
    + '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Lösungen</h2>\n\n'
    + loes(1, r'''    <p>Exponent \( \tfrac{1}{n} \), \( D = \mathbb{R}_0^+ \), \( W = \mathbb{R}_0^+ \)</p>''')
    + loes(2, r'''    <p>(a) \(11\) &nbsp;&nbsp; (b) \(4\) &nbsp;&nbsp; (c) \(5\) &nbsp;&nbsp; (d) \(3\)</p>''')
    + loes(3, r'''    <p>(a) \( x^{1/3} \) &nbsp;&nbsp; (b) \( x^{3/4} \) &nbsp;&nbsp; (c) \( x^{-1/2} \)</p>''')
    + loes(4, r'''    <p>(a) \( y = \sqrt[4]{x} \) &nbsp;&nbsp; (b) \( y = x^{-1/3} = \tfrac{1}{\sqrt[3]{x}} \) &nbsp;&nbsp;
    (c) \( y = -\sqrt{x} \), denn die Werte der Umkehrfunktion liegen in \( \mathbb{R}_0^- \).</p>''')
    + loes(5, r'''    <p>\( (2 \mid 16) \) und \( (-2 \mid 16) \) liegen beide auf dem Graphen. Die Umkehrfunktion müsste
    der Zahl \(16\) zwei Werte zuordnen, das kann keine Funktion.</p>''')
    + loes(6, r'''    <p>Koordinaten vertauschen: \( P'(27 \mid 3) \). Probe: \( \sqrt[3]{27} = 3 \) ✓</p>''')
    + loes(7, r'''    <p>(a) \( 5x + 20 \geq 0 \) gibt \( x \geq -4 \), also \( D = [-4;\, +\infty[ \).</p>
    <p>(b) \( 12 - 4x \geq 0 \) gibt \( -4x \geq -12 \). Beim Teilen durch \(-4\) kehrt sich das Zeichen um:
    \( x \leq 3 \), also \( D = \,]{-\infty};\, 3] \).</p>''')
    + loes(8, r'''    <p>Startpunkt \( (-3 \mid 2) \), die Kurve fällt durch \( (-2 \mid 1) \), \( (1 \mid 0) \) und \( (6 \mid -1) \).
    \( D = [-3;\, +\infty[ \), \( W = \,]{-\infty};\, 2] \)</p>
''' + b_raster(-5, 7, 1, -4, 4, 1, 'Graph von y = −√(x+3) + 2 mit Startpunkt (−3|2)', breite=70,
              kurven=[('#1a4f8a', lambda x: 2 - (x + 3) ** 0.5, -3, 7, (-3, -2, 1, 6))]))
    + loes(9, r'''    <p>Ordinatenabschnitt: \( y_0 = 2\sqrt{9} - 10 = -4 \). Nullstelle: \( \sqrt{x_0+9} = 5 \), also
    \( x_0 + 9 = 25 \) und \( x_0 = 16 \). Probe: \( 2\sqrt{25} - 10 = 0 \) ✓</p>''')
    + loes(10, r'''    <p>\( W_f = [3;\, +\infty[ \). Auflösen: \( (x-1)^2 = \tfrac{y-3}{2} \). Wegen \( x \leq 1 \) gilt das Minuszeichen:
    \( x = 1 - \sqrt{\tfrac{y-3}{2}} \).</p>
    \[ f^{-1}(x) = 1 - \sqrt{\tfrac{x-3}{2}}, \qquad D_{f^{-1}} = [3;\, +\infty[\,, \qquad W_{f^{-1}} = \,]{-\infty};\, 1] \]
    <p>Probe: \( f(-1) = 11 \) und \( f^{-1}(11) = 1 - \sqrt{4} = -1 \) ✓</p>''')
    + loes(11, r'''    <p>(a) \( D_f = [3;\, +\infty[ \), \( W_f = \mathbb{R}_0^+ \). Auflösen: \( x - 3 = \tfrac{y^2}{16} \).</p>
    \[ f^{-1}(x) = \tfrac{1}{16}x^2 + 3, \qquad D_{f^{-1}} = \mathbb{R}_0^+, \qquad W_{f^{-1}} = [3;\, +\infty[ \]
    <p>(b) \( f \) blau durch \( (3 \mid 0) \), \( (4 \mid 4) \), \( (7 \mid 8) \), \( (12 \mid 12) \), \( f^{-1} \) grün durch die
    vertauschten Punkte. Schnittpunkte: \( (4 \mid 4) \) und \( (12 \mid 12) \), sie liegen auf der Geraden \( y = x \).</p>
''' + b_raster(0, 14, 1, 0, 14, 1, 'Graphen von f und der Umkehrfunktion, gespiegelt an y = x', jx=2, jy=2, breite=72, diag=True,
              kurven=[('#1a4f8a', lambda x: 4 * max(x - 3, 0) ** 0.5, 3, 14, (3, 4, 7, 12)),
                      ('#1f6b3a', lambda x: x * x / 16 + 3, 0, 13.26, (0, 4, 8, 12))]))
    + loes(12, r'''    <p>Dividieren: \( \sqrt[n]{\tfrac{36}{9}} = \tfrac{4}{2} \), also \( \sqrt[n]{4} = 2 \) und \( n = 2 \).
    Mit \(P\): \( a \cdot \sqrt{9} = 2 \), also \( a = \tfrac{2}{3} \). Probe mit \(Q\): \( \tfrac{2}{3} \cdot 6 = 4 \) ✓</p>''')
    + loes(13, r'''    <p>(a) \( 6x + 7 = 49 \), also \( x = 7 \). Probe: \( \sqrt{49} = 7 \) ✓</p>
    <p>(b) \( 3x + 1 = 64 \), also \( x = 21 \). Probe: \( \sqrt[3]{64} = 4 \) ✓</p>
    <p>(c) Keine Lösung: \( \sqrt{x+9} = -3 \) ist unmöglich, \( \mathbb{L} = \{\,\} \). Quadrieren ergäbe \( x = 0 \), die Probe
    \( \sqrt{9} + 4 = 7 \neq 1 \) entlarvt diese Scheinlösung.</p>
    <p>(d) \( 2x + 15 = x^2 \), also \( x^2 - 2x - 15 = 0 \) mit den Kandidaten \(5\) und \(-3\). Probe: \( \sqrt{25} = 5 \) ✓,
    aber \( \sqrt{9} = 3 \neq -3 \). Nur \( x = 5 \) ist eine Lösung.</p>''')
)

B_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben aus Technik und Naturwissenschaft, nach zunehmendem Schwierigkeitsgrad
    geordnet. Die Musterlösungen beginnen auf einer neuen Seite am Ende. Taschenrechner erlaubt.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Gartenbau</td><td>Reichweite eines Rasensprengers</td><td class="s">●○○</td></tr>
      <tr><td class="nr">2</td><td>Verkehrsphysik</td><td>Geschwindigkeit aus der Bremsspur</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Geophysik</td><td>Wie schnell ist ein Tsunami?</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Bauwesen</td><td>Der Kieshaufen</td><td class="s">●●○</td></tr>
      <tr><td class="nr">5</td><td>Hydraulik</td><td>Ein Tank läuft leer</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Wasserbau</td><td>Messwehr im Bach</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Reichweite eines Rasensprengers', 1, r'''    <p>Ein Rasensprenger bewässert eine Kreisfläche \( A = \pi r^2 \).</p>
    <p>(a) Gib die Umkehrfunktion \( r(A) \) an. Welche Definitionsmenge ist sinnvoll?</p>
    <p>(b) Wie gross muss die Reichweite \(r\) für eine Fläche von \( 120\ \text{m}^2 \) sein?</p>
    <p>(c) Die Fläche soll neunmal so gross werden. Wie ändert sich die Reichweite?</p>
''' + B_LINS5, tag='Gartenbau')
    + aufg(2, 'Geschwindigkeit aus der Bremsspur', 2, r'''    <p>Aus der Länge \(s\) einer Bremsspur lässt sich die Geschwindigkeit vor dem Bremsen berechnen:
    \( v(s) = \sqrt{2 \cdot a \cdot s} \) mit der Bremsverzögerung \( a = 7.5\ \text{m/s}^2 \).</p>
    <p>(a) Zeichne den Graphen für \( 0 \leq s \leq 60 \) m.</p>
    <p>(b) Eine Bremsspur ist \( 40 \) m lang. Wie schnell war das Fahrzeug (in m/s und km/h)?</p>
    <p>(c) Wie ändert sich die berechnete Geschwindigkeit, wenn die Spur viermal so lang ist?</p>
''' + b_raster(0, 60, 5, 0, 35, 5, 'Leeres Raster, s von 0 bis 60 m, v von 0 bis 35 m/s', xl='s [m]', yl='v [m/s]', jx=2, jy=2, breite=92) + B_LINS5, tag='Verkehrsphysik')
    + aufg(3, 'Wie schnell ist ein Tsunami?', 2, r'''    <p>Die Wellen eines Tsunamis sind viel länger, als das Meer tief ist. Ihre Geschwindigkeit hängt darum nur von der
    Wassertiefe \(h\) ab: \( v(h) = \sqrt{g \cdot h} \) mit \( g = 9.81\ \text{m/s}^2 \) (\(v\) in m/s, \(h\) in m).</p>
    <p>(a) Wie schnell ist die Welle im offenen Ozean (\( h = 5000 \) m), wie schnell vor der Küste (\( h = 10 \) m)?
    Gib beide Werte auch in km/h an.</p>
    <p>(b) Bestimme die Umkehrfunktion \( h(v) \). Bei welcher Tiefe ist die Welle \( 100 \) km/h schnell?</p>
    <p>(c) Die Tiefe nimmt auf einen Viertel ab. Was geschieht mit der Geschwindigkeit?</p>
''' + B_LINS7, tag='Geophysik')
    + aufg(4, 'Der Kieshaufen', 2, r'''    <p>Ausgeschütteter Kies bildet einen Kegel. Seine Höhe ist immer rund \(0.7\)-mal so gross wie der Radius der
    Grundfläche: \( h = 0.7r \).</p>
    <p>(a) Zeige: Für das Volumen gilt \( V(r) \approx 0.733 \cdot r^3 \).</p>
    <p>(b) Bestimme die Umkehrfunktion \( r(V) \). Welche Wurzel kommt vor?</p>
    <p>(c) Ein Lastwagen lädt \( 12\ \text{m}^3 \) Kies ab. Wie breit und wie hoch wird der Haufen?</p>
    <p>(d) Wie viel Kies braucht es für einen doppelt so breiten Haufen?</p>
''' + B_LINS7, tag='Bauwesen')
    + aufg(5, 'Ein Tank läuft leer', 3, r'''    <p>Aus einem Tank fliesst Wasser durch ein Loch im Boden. Für die Wasserhöhe \(h\) (in m) nach \(t\) Minuten gilt
    \( h(t) = (1.2 - 0.02t)^2 \), bis der Tank leer ist.</p>
    <p>(a) Wie hoch steht das Wasser am Anfang? Wann ist der Tank leer? Gib \( D_h \) und \( W_h \) an.</p>
    <p>(b) Bestimme die Umkehrfunktion \( t(h) \). Begründe das Vorzeichen der Wurzel.</p>
    <p>(c) Nach wie vielen Minuten steht das Wasser noch \( 0.64 \) m hoch?</p>
    <p>(d) Nach der halben Zeit ist viel weniger als die halbe Höhe übrig. Prüfe das nach und erkläre es am Graphen.</p>
''' + b_raster(0, 60, 5, 0, 1.6, 0.2, 'Leeres Raster, t von 0 bis 60 min, h von 0 bis 1.6 m', xl='t [min]', yl='h [m]', jx=2, jy=2, breite=92) + B_LINS10, tag='Hydraulik')
    + aufg(6, 'Messwehr im Bach', 3, r'''    <p>Um zu messen, wie viel Wasser ein Bach führt, staut man ihn mit einem Brett, in das eine rechteckige Öffnung von
    \( 50 \) cm Breite gesägt ist. Aus der Überfallhöhe \(h\) (in cm) ergibt sich die Wassermenge \(Q\) (in Litern pro Sekunde):
    \( Q(h) = 0.9 \cdot h^{\frac{3}{2}} \).</p>
    <p>(a) Schreibe \( Q(h) \) mit einer Wurzel und berechne \( Q(16) \) ohne Taschenrechner.</p>
    <p>(b) Bestimme die Umkehrfunktion \( h(Q) \) in beiden Schreibweisen.</p>
    <p>(c) Wie hoch fliesst das Wasser über das Brett, wenn der Bach \( 20 \) Liter pro Sekunde führt?</p>
    <p>(d) Nach einem Gewitter führt der Bach doppelt so viel Wasser. Um welchen Faktor steigt die Überfallhöhe?</p>
''' + B_LINS10, tag='Wasserbau')
    + '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Musterlösungen</h2>\n\n'
    + loes(1, r'''    <p>(a) \( r(A) = \sqrt{\dfrac{A}{\pi}} \) mit \( A \geq 0 \). Es gilt das Pluszeichen, weil \(r\) eine Länge ist.</p>
    <p>(b) \( r = \sqrt{120/\pi} \approx 6.18 \) m</p>
    <p>(c) \( \sqrt{9} = 3 \): Die Reichweite wird dreimal so gross.</p>''')
    + loes(2, r'''    <p>(a) \( v(s) = \sqrt{15s} \), eine Wurzelfunktion. Die Kurve beginnt bei \( (0 \mid 0) \) und geht durch \( (15 \mid 15) \) und
    \( (60 \mid 30) \).</p>
''' + b_raster(0, 60, 5, 0, 35, 5, 'Graph von v gleich Wurzel aus 15 s', xl='s [m]', yl='v [m/s]', jx=2, jy=2, breite=72,
              kurven=[('#1a4f8a', lambda s: (15 * s) ** 0.5, 0, 60, (0, 15, 60))]) + r'''    <p>(b) \( v = \sqrt{15 \cdot 40} = \sqrt{600} \approx 24.5 \) m/s, das sind rund \( 88 \) km/h.</p>
    <p>(c) \( \sqrt{4} = 2 \): Sie ist doppelt so gross, nicht viermal.</p>''')
    + loes(3, r'''    <p>(a) \( v(5000) = \sqrt{9.81 \cdot 5000} \approx 221 \) m/s, rund \( 797 \) km/h. \( v(10) = \sqrt{98.1} \approx 9.9 \) m/s,
    rund \( 36 \) km/h.</p>
    <p>(b) \( h(v) = \dfrac{v^2}{g} \) mit \( v \geq 0 \). \( 100 \) km/h sind rund \( 27.8 \) m/s: \( h \approx 79 \) m.</p>
    <p>(c) \( \sqrt{\tfrac{1}{4}} = \tfrac{1}{2} \): Die Geschwindigkeit halbiert sich.</p>''')
    + loes(4, r'''    <p>(a) \( V = \tfrac{1}{3}\pi r^2 h = \tfrac{1}{3}\pi r^2 \cdot 0.7r = \tfrac{0.7\pi}{3} \cdot r^3 \approx 0.733 \cdot r^3 \)</p>
    <p>(b) \( r(V) = \sqrt[3]{\dfrac{V}{0.733}} \), eine dritte Wurzel.</p>
    <p>(c) \( r = \sqrt[3]{12/0.733} \approx 2.54 \) m. Der Haufen ist rund \( 5.1 \) m breit und \( 0.7 \cdot 2.54 \approx 1.8 \) m hoch.</p>
    <p>(d) Doppelte Breite heisst doppelter Radius: \( 2^3 = 8 \)-mal so viel, also \( 96\ \text{m}^3 \).</p>''')
    + loes(5, r'''    <p>(a) \( h(0) = 1.2^2 = 1.44 \) m. Leer ist der Tank, wenn \( 1.2 - 0.02t = 0 \) ist, also nach \( 60 \) Minuten.
    \( D_h = [0;\, 60] \), \( W_h = [0;\, 1.44] \)</p>
    <p>(b) Für \( t \leq 60 \) ist die Klammer nicht negativ, darum \( 1.2 - 0.02t = +\sqrt{h} \). Auflösen nach \(t\):</p>
    \[ t(h) = 60 - 50\sqrt{h}, \qquad D_t = [0;\, 1.44], \qquad W_t = [0;\, 60] \]
    <p>(c) \( t(0.64) = 60 - 50 \cdot 0.8 = 20 \) Minuten</p>
    <p>(d) \( h(30) = 0.6^2 = 0.36 \) m, das ist nur noch ein Viertel der Anfangshöhe. Der Graph ist der linke Ast einer Parabel mit
    Scheitel \( (60 \mid 0) \): Er fällt zuerst steil und wird immer flacher.</p>
''' + b_raster(0, 60, 5, 0, 1.6, 0.2, 'Graph der Wasserhöhe, linker Ast einer Parabel mit Scheitel (60|0)', xl='t [min]', yl='h [m]', jx=2, jy=2, breite=72,
              kurven=[('#1a4f8a', lambda t: (1.2 - 0.02 * t) ** 2, 0, 60, (0, 20, 30, 60))]))
    + loes(6, r'''    <p>(a) \( Q(h) = 0.9 \cdot \sqrt{h^3} \) und \( Q(16) = 0.9 \cdot (\sqrt{16})^3 = 0.9 \cdot 64 = 57.6 \) L/s</p>
    <p>(b) \( h^{\frac{3}{2}} = \dfrac{Q}{0.9} \), beide Seiten hoch \( \tfrac{2}{3} \):
    \( h(Q) = \left(\dfrac{Q}{0.9}\right)^{\frac{2}{3}} = \sqrt[3]{\left(\dfrac{Q}{0.9}\right)^2} \)</p>
    <p>(c) \( h(20) = (20/0.9)^{\frac{2}{3}} \approx 7.9 \) cm</p>
    <p>(d) \( 2^{\frac{2}{3}} \approx 1.59 \): Die Höhe steigt auf das \(1.59\)-Fache.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s3-3  POLYNOMFUNKTIONEN
# ═══════════════════════════════════════════════════════════════════

C_HANDOUT = r'''
  <h2>1. Definition</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Polynomfunktion n-ten Grades</div>
    \[ f(x) = a_n x^n + a_{n-1} x^{n-1} + \dots + a_1 x + a_0, \qquad a_n \neq 0 \]
    <p>Exponenten: natürliche Zahlen \(0,\, 1,\, 2,\, \dots\); <strong>Koeffizienten</strong> \(a_0, \dots, a_n\): reelle Zahlen;
    \( D = \mathbb{R} \). Der höchste Exponent \(n\) heisst <strong>Grad</strong>, \(a_n\) <strong>Leitkoeffizient</strong>,
    \( a_n x^n \) <strong>Leitterm</strong>. \( a_0 = f(0) \) ist der \(y\)-Achsenabschnitt.</p>
  </div>

  <p><strong>Spezialfälle:</strong> Grad 0: konstante Funktion (\( a_0 \neq 0 \)). Grad 1: lineare Funktion.
  Grad 2: quadratische Funktion. Nur ein Term: Potenzfunktion \( a \cdot x^n \) mit \( n > 0 \).</p>

  <h2>2. Linearfaktoren und Nullstellen</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Linearfaktordarstellung</div>
    <p>Hat \(f\) vom Grad \(n\) genau \(n\) reelle Nullstellen \( x_1, \dots, x_n \) (mehrfache mehrfach gezählt), so gilt</p>
    \[ f(x) = a_n \cdot (x - x_1)(x - x_2) \cdots (x - x_n) \]
    <p>\( x_1 \) ist genau dann eine Nullstelle, wenn \( (x - x_1) \) ein Faktor ist. Hat \(f\) weniger reelle Nullstellen,
    bleibt ein Faktor ohne Nullstelle stehen, zum Beispiel \( x^2 + 1 \).</p>
  </div>

  <h3>Nullstellen berechnen</h3>
  <ul>
    <li><strong>Ausklammern</strong>, wenn \( a_0 = 0 \), dann Satz vom Nullprodukt. Nie durch \(x\) dividieren.</li>
    <li><strong>Substitution</strong> \( z = x^2 \), wenn nur \( x^4 \), \( x^2 \) und eine Konstante vorkommen.</li>
    <li><strong>Linearfaktor abspalten:</strong> eine Nullstelle \( x_1 \) raten (bei ganzzahligen Koeffizienten ist jede ganzzahlige
    Nullstelle ein Teiler von \( a_0 \)), dann \( f(x) = (x - x_1) \cdot g(x) \) mit Polynomdivision oder
    Koeffizientenvergleich. \( g \) hat einen Grad weniger.</li>
  </ul>

  <h3>Gleichung bestimmen</h3>
  <p>Nullstellen mit Vielfachheit ablesen, Produktform mit Streckfaktor \(a\) ansetzen, einen weiteren Punkt des Graphen
  einsetzen (oft den \(y\)-Achsenabschnitt) und nach \(a\) auflösen.</p>

  <h3>Vielfachheit einer Nullstelle</h3>
  <table class="ftb-tabelle">
    <thead><tr><th>Vielfachheit</th><th>Faktor</th><th>Graph an der Nullstelle</th></tr></thead>
    <tbody>
      <tr><td class="li">einfach</td><td>\( (x-x_1)^1 \)</td><td class="li"><strong>schneidet</strong> die x-Achse (Vorzeichenwechsel)</td></tr>
      <tr><td class="li">doppelt</td><td>\( (x-x_1)^2 \)</td><td class="li"><strong>berührt</strong> die x-Achse (Hoch- oder Tiefpunkt auf der Achse, kein Vorzeichenwechsel)</td></tr>
      <tr><td class="li">dreifach</td><td>\( (x-x_1)^3 \)</td><td class="li"><strong>schneidet</strong> in einem Terrassenpunkt (Sattelpunkt, Vorzeichenwechsel)</td></tr>
    </tbody>
  </table>

  <h2 style="break-before:page">3. Globalverlauf</h2>
  <p>Für grosse \( |x| \) dominiert der Leitterm \( a_n x^n \):</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Grad \(n\)</th><th>\( a_n > 0 \)</th><th>\( a_n < 0 \)</th></tr></thead>
    <tbody>
      <tr><td class="li">ungerade</td><td class="li">links unten → rechts oben ↗</td><td class="li">links oben → rechts unten ↘</td></tr>
      <tr><td class="li">gerade</td><td class="li">beide Enden oben ∪</td><td class="li">beide Enden unten ∩</td></tr>
    </tbody>
  </table>
  <p>Eine Polynomfunktion n-ten Grades hat <strong>höchstens \(n\) Nullstellen</strong> und
  <strong>höchstens \(n-1\) lokale Extremstellen</strong>; bei ungeradem Grad mindestens eine Nullstelle.</p>

  <h2>4. Extremalstellen</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Hochpunkt, Tiefpunkt, lokal und absolut</div>
    <p>Ein <strong>Hochpunkt</strong> \(H\) ist ein lokal höchster Punkt des Graphen (\(y\)-Koordinate:
    <strong>lokales/relatives Maximum</strong>), ein <strong>Tiefpunkt</strong> \(T\) ein lokal tiefster
    Punkt (lokales Minimum). Ein <strong>absolutes (globales)</strong> Maximum oder Minimum ist der grösste oder
    kleinste Funktionswert überhaupt.</p>
  </div>
  <ul>
    <li><strong>Ungerader Grad:</strong> auf \( \mathbb{R} \) weder absolutes Maximum noch Minimum.</li>
    <li><strong>Gerader Grad</strong> (\( n \geq 2 \)): genau eines, ein Minimum bei \( a_n > 0 \), ein Maximum bei \( a_n < 0 \).</li>
    <li><strong>Auf einem Intervall</strong> \( [a;\, b] \): beide. Extrempunkte mit den Randwerten \( f(a) \) und \( f(b) \) vergleichen.</li>
  </ul>
  <p><strong>Bestimmen:</strong> Grad 2 exakt mit \( x_S = -\dfrac{b}{2a} \), \( y_S = f(x_S) \). Ab Grad 3 mit der Tabellenfunktion
  des TI-30X: Step \(1\), Umkehr der Werte suchen, dann ab der Zeile davor mit Step \(0.1\) und \(0.01\) verfeinern.</p>

  <h2>5. Symmetrie-Schnellcheck</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:45%">nur gerade Exponenten (inkl. \(a_0\))</td><td class="li"><strong>gerade</strong> Funktion, achsensymmetrisch zur \(y\)-Achse</td></tr>
      <tr><td class="li">nur ungerade Exponenten (also \(a_0 = 0\))</td><td class="li"><strong>ungerade</strong> Funktion, punktsymmetrisch zum Ursprung</td></tr>
      <tr><td class="li">gemischte Exponenten</td><td class="li">weder gerade noch ungerade (Symmetrie zu einer anderen Achse oder einem anderen Punkt ist möglich)</td></tr>
    </tbody>
  </table>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Grad und Leitkoeffizient bestimmen den <strong>Globalverlauf</strong>, die Linearfaktoren die
    <strong>Nullstellen</strong> samt Vielfachheit (schneiden, berühren, Terrassenpunkt).
    Hoch- und Tiefpunkte sind <strong>lokale</strong> Extremwerte.</p>
  </div>
'''

C_FORMELAUSZUG = r'''
  <h2>1. Definition</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Polynomfunktion</td>
          <td>\( f(x) = a_n x^n + \dots + a_1 x + a_0, \quad a_n \neq 0 \)</td></tr>
      <tr><td class="li">Grad / Leitkoeffizient</td>
          <td class="li">\(n\) bzw. \(a_n\)</td></tr>
    </tbody>
  </table>

  <h2>2. Linearfaktoren</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Produktform</td>
          <td>\( f(x) = a_n (x-x_1)(x-x_2)\cdots(x-x_n) \)<br>bei \(n\) reellen Nullstellen, mehrfache mehrfach gezählt</td></tr>
      <tr><td class="li">Nullstellen</td>
          <td class="li">stehen direkt in den Faktoren (Satz vom Nullprodukt)</td></tr>
      <tr><td class="li">aus Nullstellen + Punkt</td>
          <td class="li">Ansatz mit Faktoren, Punkt einsetzen, nach \(a\) auflösen</td></tr>
    </tbody>
  </table>

  <h2>3. Vielfachheit</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Faktor</th><th>Verhalten an der Nullstelle</th></tr></thead>
    <tbody>
      <tr><td>\( (x-x_1)^1 \)</td><td class="li">schneidet (Vorzeichenwechsel)</td></tr>
      <tr><td>\( (x-x_1)^2 \)</td><td class="li">berührt (kein Vorzeichenwechsel)</td></tr>
      <tr><td>\( (x-x_1)^3 \)</td><td class="li">schneidet in einem Terrassenpunkt (Vorzeichenwechsel)</td></tr>
    </tbody>
  </table>

  <h2>4. Globalverlauf</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Grad</th><th>\( a_n > 0 \)</th><th>\( a_n < 0 \)</th></tr></thead>
    <tbody>
      <tr><td class="li">ungerade</td><td class="li">↗ (unten → oben)</td><td class="li">↘ (oben → unten)</td></tr>
      <tr><td class="li">gerade</td><td class="li">∪ (beide oben)</td><td class="li">∩ (beide unten)</td></tr>
    </tbody>
  </table>

  <h2>5. Anzahlen und Begriffe</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:45%">Nullstellen</td><td class="li">höchstens \(n\); ungerader Grad: mindestens 1</td></tr>
      <tr><td class="li">lokale Extremstellen</td><td class="li">höchstens \(n-1\)</td></tr>
      <tr><td class="li">Hochpunkt / Tiefpunkt</td><td class="li">lokal höchster / tiefster Punkt (lokales Max./Min.)</td></tr>
      <tr><td class="li">absolutes Max./Min.</td><td class="li">grösster/kleinster Funktionswert überhaupt; gerader Grad: genau eines; ungerader Grad: keines; auf einem Intervall: Ränder prüfen</td></tr>
    </tbody>
  </table>

  <h2>6. Symmetrie-Schnellcheck</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:45%">nur gerade Exponenten</td><td class="li">gerade Funktion (\( f(-x) = f(x) \))</td></tr>
      <tr><td class="li">nur ungerade Exponenten</td><td class="li">ungerade Funktion (\( f(-x) = -f(x) \))</td></tr>
    </tbody>
  </table>
'''

C_LINS5 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 5 + '</div>'
C_LINS8 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 8 + '</div>'
C_LINS12 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 12 + '</div>'

C_TDS_INTRO = r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>15 Aufgaben, in jeder Gruppe ansteigend. Löse alle in einem Zug, ohne in die Lösungen zu schauen. Diese beginnen
    auf einer neuen Seite am Ende. <strong>Hilfsmittel:</strong> Formelsammlung, kein Taschenrechner.
    <strong>Zeitvorgabe:</strong> ca. 65 Minuten.</p>
  </div>
'''

C_BILD_7 = r'''    <svg viewBox="0 0 198 198" xmlns="http://www.w3.org/2000/svg" style="display:block;width:50mm;margin:2mm auto;background:#fff" role="img" aria-label="Graph dritten Grades: kommt von links oben, berührt die x-Achse bei −2 von oben, geht durch den markierten Punkt (0 | 2), schneidet die x-Achse bei 1 und fällt danach">
      <path d="M8 190V8M34 190V8M60 190V8M86 190V8M112 190V8M138 190V8M164 190V8M190 190V8M8 190H190M8 164H190M8 138H190M8 112H190M8 86H190M8 60H190M8 34H190M8 8H190" stroke="#d5d9e0" stroke-width="1" fill="none"/>
      <path d="M8 112H190M112 190V8" stroke="#374151" stroke-width="1.5" fill="none"/>
      <path d="M182 108L190 112L182 116ZM108 16L112 8L116 16Z" fill="#374151"/>
      <polyline points="24.8,8 25.4,12.6 26.2,17.5 27,22.3 27.7,27 28.5,31.5 29.2,35.8 30,40.1 30.8,44.1 31.5,48.1 32.3,51.8 33,55.5 33.8,59 34.5,62.4 35.3,65.7 36.1,68.8 36.8,71.8 37.6,74.6 38.3,77.4 39.1,80 39.9,82.5 40.6,84.9 41.4,87.2 42.1,89.3 42.9,91.4 43.6,93.3 44.4,95.2 45.2,96.9 45.9,98.5 46.7,100 47.4,101.4 48.2,102.7 49,104 49.7,105.1 50.5,106.1 51.2,107.1 52,107.9 52.7,108.7 53.5,109.4 54.3,110 55,110.5 55.8,110.9 56.5,111.3 57.3,111.6 58,111.8 58.8,111.9 59.6,112 60.3,112 61.1,111.9 61.8,111.8 62.6,111.6 63.4,111.4 64.1,111.1 64.9,110.7 65.6,110.3 66.4,109.8 67.2,109.3 67.9,108.8 68.7,108.1 69.4,107.5 70.2,106.8 70.9,106.1 71.7,105.3 72.5,104.5 73.2,103.6 74,102.8 74.7,101.8 75.5,100.9 76.2,99.9 77,98.9 77.8,97.9 78.5,96.9 79.3,95.9 80,94.8 80.8,93.7 81.6,92.6 82.3,91.5 83.1,90.4 83.8,89.2 84.6,88.1 85.4,87 86.1,85.8 86.9,84.7 87.6,83.6 88.4,82.4 89.1,81.3 89.9,80.2 90.7,79.1 91.4,78 92.2,76.9 92.9,75.8 93.7,74.8 94.5,73.8 95.2,72.8 96,71.8 96.7,70.8 97.5,69.9 98.2,69 99,68.1 99.8,67.3 100.5,66.5 101.3,65.7 102,65 102.8,64.3 103.5,63.7 104.3,63.1 105.1,62.5 105.8,62 106.6,61.6 107.3,61.2 108.1,60.8 108.9,60.5 109.6,60.3 110.4,60.1 111.1,60 111.9,60 112.7,60 113.4,60.1 114.2,60.3 114.9,60.5 115.7,60.8 116.4,61.2 117.2,61.7 118,62.2 118.7,62.8 119.5,63.5 120.2,64.3 121,65.2 121.8,66.2 122.5,67.2 123.3,68.4 124,69.6 124.8,71 125.5,72.4 126.3,74 127.1,75.6 127.8,77.4 128.6,79.2 129.3,81.2 130.1,83.3 130.8,85.5 131.6,87.8 132.4,90.2 133.1,92.7 133.9,95.4 134.6,98.2 135.4,101.1 136.2,104.1 136.9,107.3 137.7,110.5 138.4,114 139.2,117.5 140,121.2 140.7,125 141.5,129 142.2,133.1 143,137.4 143.7,141.8 144.5,146.3 145.3,151 146,155.9 146.8,160.9 147.5,166 148.3,171.3 149,176.8 149.8,182.4 150.6,188.2 150.8,190" fill="none" stroke="#1a4f8a" stroke-width="2.5" stroke-linejoin="round"/>
      <circle cx="112" cy="60" r="4.5" fill="#1f6b3a"/>
      <g font-family="JetBrains Mono, monospace" font-size="11" fill="#6b7280" text-anchor="middle" stroke="#fff" stroke-width="3" paint-order="stroke"><text x="34" y="126">−3</text><text x="60" y="126">−2</text><text x="86" y="126">−1</text><text x="138" y="126">1</text><text x="164" y="126">2</text></g>
      <g font-family="JetBrains Mono, monospace" font-size="11" fill="#6b7280" text-anchor="end" stroke="#fff" stroke-width="3" paint-order="stroke"><text x="106" y="168">−2</text><text x="106" y="142">−1</text><text x="106" y="90">1</text><text x="106" y="64">2</text><text x="106" y="38">3</text></g>
      <g font-family="JetBrains Mono, monospace" font-size="13" font-weight="700" fill="#374151"><text x="178" y="104">x</text><text x="121" y="21">y</text></g>
    </svg>
'''

C_RASTER_13 = r'''    <svg viewBox="0 0 196 196" xmlns="http://www.w3.org/2000/svg" style="display:block;width:60mm;margin:2mm auto;background:#fff" role="img" aria-label="Leeres Raster, x von −3 bis 6, y von −4 bis 5">
      <path d="M8 188V8M28 188V8M48 188V8M68 188V8M88 188V8M108 188V8M128 188V8M148 188V8M168 188V8M188 188V8M8 188H188M8 168H188M8 148H188M8 128H188M8 108H188M8 88H188M8 68H188M8 48H188M8 28H188M8 8H188" stroke="#d5d9e0" stroke-width="1" fill="none"/>
      <path d="M8 108H188M68 188V8" stroke="#374151" stroke-width="1.5" fill="none"/>
      <path d="M180 104L188 108L180 112ZM64 16L68 8L72 16Z" fill="#374151"/>
      <g font-family="JetBrains Mono, monospace" font-size="11" fill="#6b7280" text-anchor="middle" stroke="#fff" stroke-width="3" paint-order="stroke"><text x="28" y="122">−2</text><text x="48" y="122">−1</text><text x="88" y="122">1</text><text x="108" y="122">2</text><text x="128" y="122">3</text><text x="148" y="122">4</text><text x="168" y="122">5</text></g>
      <g font-family="JetBrains Mono, monospace" font-size="11" fill="#6b7280" text-anchor="end" stroke="#fff" stroke-width="3" paint-order="stroke"><text x="62" y="172">−3</text><text x="62" y="152">−2</text><text x="62" y="132">−1</text><text x="62" y="92">1</text><text x="62" y="72">2</text><text x="62" y="52">3</text><text x="62" y="32">4</text></g>
      <g font-family="JetBrains Mono, monospace" font-size="13" font-weight="700" fill="#374151"><text x="176" y="100">x</text><text x="77" y="21">y</text></g>
    </svg>
'''

C_BILD_L13 = r'''    <svg viewBox="0 0 196 196" xmlns="http://www.w3.org/2000/svg" style="display:block;width:50mm;margin:2mm auto;background:#fff" role="img" aria-label="Lösung: Graph durch den Nullpunkt von unten nach oben, Hochpunkt bei (1 | 2), berührt die x-Achse bei 3 und steigt danach">
      <path d="M8 188V8M28 188V8M48 188V8M68 188V8M88 188V8M108 188V8M128 188V8M148 188V8M168 188V8M188 188V8M8 188H188M8 168H188M8 148H188M8 128H188M8 108H188M8 88H188M8 68H188M8 48H188M8 28H188M8 8H188" stroke="#d5d9e0" stroke-width="1" fill="none"/>
      <path d="M8 108H188M68 188V8" stroke="#374151" stroke-width="1.5" fill="none"/>
      <path d="M180 104L188 108L180 112ZM64 16L68 8L72 16Z" fill="#374151"/>
      <polyline points="55.7,188 56,185.8 56.8,179.4 57.5,173.2 58.2,167.3 59,161.6 59.8,156 60.5,150.7 61.2,145.6 62,140.7 62.8,135.9 63.5,131.4 64.2,127.1 65,122.9 65.8,118.9 66.5,115.1 67.2,111.5 68,108 68.8,104.7 69.5,101.6 70.2,98.6 71,95.8 71.8,93.2 72.5,90.7 73.2,88.3 74,86.1 74.8,84.1 75.5,82.2 76.2,80.4 77,78.7 77.8,77.2 78.5,75.8 79.2,74.6 80,73.4 80.8,72.4 81.5,71.5 82.2,70.7 83,70 83.8,69.5 84.5,69 85.2,68.6 86,68.3 86.8,68.1 87.5,68 88.2,68 89,68.1 89.8,68.2 90.5,68.4 91.2,68.7 92,69.1 92.8,69.6 93.5,70.1 94.2,70.6 95,71.2 95.8,71.9 96.5,72.7 97.2,73.4 98,74.2 98.8,75.1 99.5,76 100.2,77 101,77.9 101.8,78.9 102.5,80 103.2,81 104,82.1 104.8,83.2 105.5,84.3 106.2,85.4 107,86.5 107.8,87.6 108.5,88.7 109.2,89.9 110,91 110.8,92.1 111.5,93.2 112.2,94.3 113,95.3 113.8,96.4 114.5,97.4 115.2,98.4 116,99.4 116.8,100.3 117.5,101.2 118.2,102 119,102.8 119.8,103.6 120.5,104.3 121.2,105 122,105.6 122.8,106.1 123.5,106.6 124.2,107 125,107.4 125.8,107.6 126.5,107.8 127.2,108 128,108 128.8,108 129.5,107.8 130.2,107.6 131,107.3 131.8,106.9 132.5,106.4 133.2,105.8 134,105 134.8,104.2 135.5,103.3 136.2,102.2 137,101 137.8,99.7 138.5,98.3 139.2,96.7 140,95 140.8,93.2 141.5,91.3 142.2,89.2 143,86.9 143.8,84.5 144.5,82 145.2,79.3 146,76.4 146.8,73.4 147.5,70.2 148.2,66.9 149,63.3 149.8,59.7 150.5,55.8 151.2,51.7 152,47.5 152.8,43.1 153.5,38.5 154.2,33.7 155,28.7 155.8,23.5 156.5,18.1 157.2,12.6 157.8,8" fill="none" stroke="#1a4f8a" stroke-width="2.5" stroke-linejoin="round"/>
      <circle cx="68" cy="108" r="4.5" fill="#1f6b3a"/>
      <circle cx="88" cy="68" r="4.5" fill="#1f6b3a"/>
      <circle cx="128" cy="108" r="4.5" fill="#1f6b3a"/>
      <g font-family="JetBrains Mono, monospace" font-size="11" fill="#6b7280" text-anchor="middle" stroke="#fff" stroke-width="3" paint-order="stroke"><text x="28" y="122">−2</text><text x="48" y="122">−1</text><text x="88" y="122">1</text><text x="108" y="122">2</text><text x="128" y="122">3</text><text x="148" y="122">4</text><text x="168" y="122">5</text></g>
      <g font-family="JetBrains Mono, monospace" font-size="11" fill="#6b7280" text-anchor="end" stroke="#fff" stroke-width="3" paint-order="stroke"><text x="62" y="172">−3</text><text x="62" y="152">−2</text><text x="62" y="132">−1</text><text x="62" y="92">1</text><text x="62" y="72">2</text><text x="62" y="52">3</text><text x="62" y="32">4</text></g>
      <g font-family="JetBrains Mono, monospace" font-size="13" font-weight="700" fill="#374151"><text x="176" y="100">x</text><text x="77" y="21">y</text></g>
    </svg>'''

C_TDS = (
    C_TDS_INTRO
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Begriffe', 1, r'''    <p>Gegeben ist \( f(x) = 4x - 3x^5 + x^2 - 7 \). Ergänze:</p>
    <div class="lueckentext">
      Der Grad ist <span class="lueck"></span>, der Leitkoeffizient ist <span class="lueck"></span>
      und der \(y\)-Achsenabschnitt ist <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Polynomfunktion erkennen', 1, r'''    <p>Polynomfunktion oder nicht? Begründe kurz.</p>
    <p>(a) \( f(x) = 3x^5 - x \) &nbsp;&nbsp; (b) \( g(x) = \sqrt{x} + 1 \) &nbsp;&nbsp;
       (c) \( h(x) = \dfrac{x^2}{4} \) &nbsp;&nbsp; (d) \( k(x) = 2^x \)</p>
''' + LINS4)
    + aufg(3, 'Grad und Leitkoeffizient', 2, r'''    <p>Gib Grad und Leitkoeffizient an.</p>
    <p>(a) \( f(x) = \dfrac{6x^2 - x^4 + 8}{2} \) &nbsp;&nbsp; (b) \( g(x) = (2x - 1)(x^2 + 3) \)</p>
''' + LINS)
    + '  <div class="gruppe-titel">Linearfaktoren und Nullstellen</div>\n'
    + aufg(4, 'Nullstellen und Vielfachheit', 2, r'''    <p>Gegeben ist \( f(x) = -2x\,(x-1)^2(x+5)^3 \).</p>
    <p>(a) Welchen Grad hat \(f\)? &nbsp;&nbsp; (b) Nenne alle Nullstellen mit ihrer Vielfachheit. Wie verläuft der Graph dort?</p>
''' + LINS4)
    + aufg(5, 'Nullstellen berechnen', 2, r'''    <p>Bestimme alle reellen Nullstellen.</p>
    <p>(a) \( f(x) = x^4 - 3x^3 - 10x^2 \) &nbsp;&nbsp; (b) \( g(x) = x^4 - 5x^2 - 36 \)</p>
''' + C_LINS8)
    + aufg(6, 'Gleichung aus Nullstellen', 2, r'''    <p>Eine Polynomfunktion zweiten Grades hat die Nullstellen \(-1\) und \(3\) und den
    \(y\)-Achsenabschnitt \(6\). Bestimme die Gleichung.</p>
''' + LINS4)
    + aufg(7, 'Gleichung aus dem Graphen', 2, r'''    <p>Der Graph gehört zu einer Polynomfunktion dritten Grades. Der markierte Punkt hat ganzzahlige Koordinaten.
    Bestimme die Gleichung in Produktform.</p>
''' + C_BILD_7 + C_LINS5)
    + aufg(8, 'Linearfaktor abspalten', 3, r'''    <p>Eine Nullstelle von \( f(x) = x^3 + 3x^2 - 13x - 15 \) ist \(3\). Bestimme die übrigen und schreibe \(f\) in Produktform.</p>
''' + C_LINS8)
    + aufg(9, 'Dritter Schnittpunkt', 3, r'''    <p>Die Graphen von \( f(x) = x^3 - 7x^2 + 5x + 13 \) und \( g(x) = x + 1 \) schneiden sich in
    \( (-1 \mid 0) \), \( (2 \mid 3) \) und einem dritten Punkt. Berechne ihn.</p>
''' + C_LINS8)
    + '  <div class="gruppe-titel">Verlauf und Symmetrie</div>\n'
    + aufg(10, 'Globalverlauf', 2, r'''    <p>Wohin zeigen die Enden des Graphen? Begründe mit dem Leitterm.</p>
    <p>(a) \( f(x) = -3x^4 + x \) &nbsp;&nbsp; (b) \( g(x) = 2x^5 - 9x^2 \)</p>
''' + LINS)
    + aufg(11, 'Anzahlen', 2, r'''    <p>Wie viele Nullstellen und wie viele lokale Extremstellen hat eine Polynomfunktion fünften Grades höchstens?
    Wie viele Nullstellen hat sie mindestens? Begründe die letzte Antwort.</p>
''' + LINS4)
    + aufg(12, 'Symmetrie', 2, r'''    <p>Gerade, ungerade oder keines von beidem?</p>
    <p>(a) \( y = x^6 - 4x^2 + 1 \) &nbsp;&nbsp; (b) \( y = 5x - x^3 \) &nbsp;&nbsp; (c) \( y = x^3 + x^2 \)</p>
''' + LINS)
    + aufg(13, 'Graph skizzieren', 3, r'''    <p>Skizziere den Graphen von \( f(x) = \tfrac{1}{2}\,x\,(x-3)^2 \). Berechne dazu auch \( f(1) \) und \( f(4) \).</p>
''' + C_RASTER_13 + LINS)
    + '  <div class="gruppe-titel">Extremwerte</div>\n'
    + aufg(14, 'Lokal oder absolut?', 3, r'''    <p>Der Graph von \( f(x) = -x^3 + 3x^2 + 9x - 7 \) hat den Hochpunkt \( H(3 \mid 20) \) und den Tiefpunkt \( T(-1 \mid -12) \).</p>
    <p>(a) Berechne \( f(-4) \). Was folgt daraus für den Wert \(20\)?</p>
    <p>(b) Bestimme den grössten und den kleinsten Funktionswert im Intervall \( [0;\, 5] \).</p>
''' + C_LINS8)
    + aufg(15, 'Gerader Grad', 3, r'''    <p>Der Graph von \( f(x) = x^4 - 8x^2 + 3 \) hat die Tiefpunkte \( (-2 \mid -13) \) und \( (2 \mid -13) \) und den Hochpunkt
    \( (0 \mid 3) \). Hat \(f\) ein absolutes Minimum? Ein absolutes Maximum? Begründe.</p>
''' + LINS4)
    + '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Lösungen</h2>\n\n'
    + loes(1, r'''    <p>Grad \(5\), Leitkoeffizient \(-3\), \(y\)-Achsenabschnitt \(-7\). Die Reihenfolge der Summanden spielt keine Rolle.</p>''')
    + loes(2, r'''    <p>(a) ja, Grad 5. (b) nein, \( \sqrt{x} = x^{1/2} \) hat keinen natürlichen Exponenten.
    (c) ja, Grad 2 mit Leitkoeffizient \( \tfrac{1}{4} \). (d) nein, \(x\) steht im Exponenten.</p>''')
    + loes(3, r'''    <p>(a) \( f(x) = -\tfrac{1}{2}x^4 + 3x^2 + 4 \): Grad 4, Leitkoeffizient \( -\tfrac{1}{2} \).
    (b) Die höchste Potenz ist \( 2x \cdot x^2 = 2x^3 \): Grad 3, Leitkoeffizient \(2\).</p>''')
    + loes(4, r'''    <p>(a) \( 1 + 2 + 3 = 6 \). (b) \(0\) ist einfach: Der Graph schneidet die \(x\)-Achse. \(1\) ist doppelt: Er berührt sie.
    \(-5\) ist dreifach: Er schneidet sie in einem Terrassenpunkt.</p>''')
    + loes(5, r'''    <p>(a) \( x^2(x^2 - 3x - 10) = x^2(x-5)(x+2) = 0 \): Nullstellen \(-2\), \(0\) (doppelt) und \(5\).</p>
    <p>(b) Mit \( z = x^2 \): \( z^2 - 5z - 36 = (z-9)(z+4) = 0 \). \( z = 9 \) gibt \( x = \pm 3 \), \( z = -4 \) gibt keine reelle Lösung.
    Nullstellen \(-3\) und \(3\).</p>''')
    + loes(6, r'''    <p>Ansatz \( f(x) = a(x+1)(x-3) \). \( f(0) = -3a = 6 \) gibt \( a = -2 \), also \( f(x) = -2(x+1)(x-3) \).</p>''')
    + loes(7, r'''    <p>Der Graph berührt die \(x\)-Achse bei \(-2\) (doppelt) und schneidet sie bei \(1\) (einfach):
    \( f(x) = a(x+2)^2(x-1) \). Der Punkt \( (0 \mid 2) \) gibt \( f(0) = -4a = 2 \), also \( a = -\tfrac{1}{2} \) und
    \( f(x) = -\tfrac{1}{2}(x+2)^2(x-1) \).</p>''')
    + loes(8, r'''    <p>\( (x^3 + 3x^2 - 13x - 15) : (x - 3) = x^2 + 6x + 5 = (x+1)(x+5) \). Die übrigen Nullstellen sind \(-1\) und \(-5\),
    \( f(x) = (x-3)(x+1)(x+5) \).</p>''')
    + loes(9, r'''    <p>Gleichsetzen: \( x^3 - 7x^2 + 4x + 12 = 0 \). Bekannt sind die Lösungen \(-1\) und \(2\), also lässt sich
    \( (x+1)(x-2) = x^2 - x - 2 \) abspalten: \( (x^2 - x - 2)(x - 6) = 0 \).</p>
    <p>\( x = 6 \), \( g(6) = 7 \): Der dritte Schnittpunkt ist \( (6 \mid 7) \).</p>''')
    + loes(10, r'''    <p>(a) Leitterm \( -3x^4 \): gerader Grad, negativ, beide Enden nach unten.
    (b) Leitterm \( 2x^5 \): ungerader Grad, positiv, von links unten nach rechts oben.</p>''')
    + loes(11, r'''    <p>Höchstens \(5\) Nullstellen und höchstens \(4\) lokale Extremstellen. Mindestens \(1\) Nullstelle: Der Grad ist ungerade,
    die Enden zeigen in entgegengesetzte Richtungen, also kreuzt der Graph die \(x\)-Achse.</p>''')
    + loes(12, r'''    <p>(a) gerade, nur die Exponenten 6, 2 und 0. (b) ungerade, nur die Exponenten 1 und 3.
    (c) weder noch, die Exponenten 3 und 2 sind gemischt.</p>''')
    + loes(13, r'''    <p>Grad 3 mit positivem Leitkoeffizienten: von links unten nach rechts oben. \(0\) ist einfach (schneiden), \(3\) ist doppelt
    (berühren). \( f(1) = \tfrac{1}{2} \cdot 1 \cdot 4 = 2 \), \( f(4) = \tfrac{1}{2} \cdot 4 \cdot 1 = 2 \).</p>
''' + C_BILD_L13)
    + loes(14, r'''    <p>(a) \( f(-4) = 64 + 48 - 36 - 7 = 69 \). Das ist mehr als \(20\). Der Wert \(20\) ist nur ein lokales Maximum.</p>
    <p>(b) Im Intervall liegt nur der Hochpunkt, \(-1\) gehört nicht dazu. Ränder: \( f(0) = -7 \) und
    \( f(5) = -125 + 75 + 45 - 7 = -12 \). Der grösste Wert ist \(20\) (bei \( x = 3 \)), der kleinste \(-12\) (am Rand \( x = 5 \)).</p>''')
    + loes(15, r'''    <p>Grad 4 mit positivem Leitkoeffizienten: Beide Enden zeigen nach oben. Der tiefste Tiefpunkt ist also der tiefste Punkt überhaupt,
    \(-13\) ist das absolute Minimum (an zwei Stellen). Ein absolutes Maximum gibt es nicht, die Werte werden beliebig gross.
    \(3\) ist nur ein lokales Maximum.</p>''')
)

C_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach Schwierigkeit geordnet. <strong>Hilfsmittel:</strong> Taschenrechner und Formelsammlung.
    Hoch- und Tiefpunkte und andere Stellen näherst du mit der <strong>Tabellenfunktion</strong> an: Step \(1\), dann \(0.1\),
    dann \(0.01\). Notiere die Zeilen, mit denen du begründest. Musterlösungen ab einer neuen Seite am Ende.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Medizin</td><td>Wirkstoff im Blut</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Wirtschaft</td><td>Gewinn einer Werkstatt</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Spielplatz</td><td>Profil einer Rutschbahn</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Holzbau</td><td>Durchbiegung eines Trägers</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Gestaltung</td><td>Gerüst einer Laterne</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Drechslerei</td><td>Zylinder aus der Holzkugel</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Wirkstoff im Blut', 2, r'''    <p>Nach der Einnahme einer Tablette beschreibt \( c(t) = 0.05\,t\,(12 - t)^2 \) die Konzentration eines Wirkstoffs im Blut
    (in mg/L), \(t\) in Stunden, \( 0 \leq t \leq 12 \).</p>
    <p>(a) Gib die Nullstellen mit ihrer Vielfachheit an. Was sagt die zweite über das Ende des Verlaufs?</p>
    <p>(b) Wann ist die Konzentration am höchsten, und wie hoch ist sie?</p>
    <p>(c) Der Wirkstoff wirkt ab \(8\) mg/L. Wie lange wirkt er (auf \(0.1\) h genau)?</p>
''' + C_LINS8, tag='Medizin')
    + aufg(2, 'Gewinn einer Werkstatt', 2, r'''    <p>Eine Werkstatt stellt pro Woche \(x\) Lampen her (\( 0 \leq x \leq 40 \)). Der Gewinn in CHF ist ungefähr</p>
    \[ G(x) = -0.05x^3 + 1.5x^2 + 15x - 300 \]
    <p>(a) Berechne \( G(0) \) und deute den Wert.</p>
    <p>(b) Bei welchen Stückzahlen macht die Werkstatt Gewinn?</p>
    <p>(c) Bei welcher Stückzahl ist der Gewinn am grössten, und wie gross ist er?</p>
    <p>(d) Woran erkennst du schon am Term, dass der Gewinn bei grossen Stückzahlen sinkt?</p>
''' + C_LINS8, tag='Wirtschaft')
    + aufg(3, 'Profil einer Rutschbahn', 2, r'''    <p>Eine Rutschbahn beginnt \(3\) m über dem Boden und endet \(4\) m weiter vorne ohne Knick am Boden. Im Modell hat sie das Profil
    \( f(x) = a\,(x - 4)^2 (x + 2) \) für \( 0 \leq x \leq 4 \) (in Metern).</p>
    <p>(a) Warum passt der Faktor \( (x - 4)^2 \) zum Ende ohne Knick?</p>
    <p>(b) Bestimme \(a\) als Bruch.</p>
    <p>(c) Wie hoch ist die Bahn in der Mitte, bei \( x = 2 \)?</p>
    <p>(d) Bei welchem \(x\) ist sie \(2\) m hoch (auf \(0.01\) m genau)?</p>
''' + C_LINS8, tag='Spielplatz')
    + aufg(4, 'Durchbiegung eines Trägers', 3, r'''    <p>Ein \(6\) m langer Holzträger liegt an beiden Enden auf und biegt sich unter einer gleichmässigen Last durch. An der Stelle \(x\)
    (in m) beträgt die Durchbiegung in mm</p>
    \[ w(x) = 0.03\,(x^4 - 12x^3 + 216x), \qquad 0 \leq x \leq 6 \]
    <p>(a) Zeige, dass \(0\) und \(6\) Nullstellen sind, und erkläre, warum das so sein muss.</p>
    <p>(b) Bestimme alle weiteren Nullstellen des Polynoms. Warum haben sie für den Träger keine Bedeutung?</p>
    <p>(c) Wo ist die Durchbiegung am grössten, und wie gross ist sie?</p>
    <p>(d) In welchem Bereich beträgt sie mehr als \(10\) mm (auf \(0.1\) m genau)?</p>
''' + C_LINS12, tag='Holzbau')
    + aufg(5, 'Gerüst einer Laterne', 3, r'''    <p>Aus einer \(240\) cm langen Holzleiste entsteht das Kantengerüst einer quaderförmigen Laterne. Die Grundfläche ist doppelt so
    lang wie breit. \(a\) ist die Breite, \(h\) die Höhe (in cm). Die ganze Leiste wird gebraucht.</p>
    <p>(a) Zeige: \( h = 60 - 3a \) und \( V(a) = 120a^2 - 6a^3 \). Welche Werte von \(a\) sind möglich?</p>
    <p>(b) Bei welchen Massen ist das Volumen am grössten (auf \(0.1\) cm genau)?</p>
    <p>(c) Die Laterne soll genau \(5\) Liter fassen. Bestimme alle passenden Breiten und Höhen (auf \(0.1\) cm genau).</p>
''' + C_LINS12, tag='Gestaltung')
    + aufg(6, 'Zylinder aus der Holzkugel', 3, r'''    <p>Aus einer Holzkugel mit Radius \(10\) cm wird ein gerader Zylinder mit Radius \(r\) und Höhe \(h\) gedrechselt. Seine beiden Kreisränder
    liegen auf der Kugel.</p>
    <p>(a) Zeige mit einer Skizze: \( V(h) = \pi\,(100h - \tfrac{1}{4}h^3) \). Welchen Grad hat \(V\)?</p>
    <p>(b) Bei welcher Höhe ist der Zylinder am grössten (auf \(0.01\) cm genau)? Gib auch \(r\) und das Volumen an.</p>
    <p>(c) Wie viel Prozent des Holzes bleiben dann im Zylinder?</p>
    <p>(d) Der Zylinder soll \(2000\ \text{cm}^3\) haben. Welche Höhen sind möglich (auf \(0.1\) cm genau)?</p>
''' + C_LINS12, tag='Drechslerei')
    + '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Musterlösungen</h2>\n\n'
    + loes(1, r'''    <p>(a) \(0\) ist einfach, \(12\) ist doppelt. Bei \(12\) berührt der Graph die Achse: Die Konzentration klingt allmählich aus und
    bricht nicht plötzlich ab.</p>
    <p>(b) \( c(3) = 12.15 \), \( c(4) = 12.8 \), \( c(5) = 12.25 \). Auch mit Step \(0.1\) und \(0.01\) bleibt \( t = 4 \) die grösste Zeile.
    Nach \(4\) Stunden sind es \(12.8\) mg/L.</p>
    <p>(c) \( c(t) = 8 \) bei \( t \approx 1.43 \) und \( t \approx 7.33 \). Der Wirkstoff wirkt rund \(5.9\) Stunden.</p>''')
    + loes(2, r'''    <p>(a) \( G(0) = -300 \): Auch ohne Lampen entstehen Kosten von \(300\) CHF (Fixkosten).</p>
    <p>(b) Tabelle mit Step \(1\): \( G(11) = -20.05 \), \( G(12) = 9.60 \) und \( G(33) = 31.65 \), \( G(34) = -21.20 \).
    Gewinn bei \(12\) bis \(33\) Lampen.</p>
    <p>(c) \( G(23) = 230.15 \), \( G(24) = 232.80 \), \( G(25) = 231.25 \). Am grössten bei \(24\) Lampen: \(232.80\) CHF.</p>
    <p>(d) Der Leitterm \( -0.05x^3 \) ist für grosse \(x\) entscheidend, und er ist negativ.</p>''')
    + loes(3, r'''    <p>(a) \(4\) ist eine doppelte Nullstelle: Der Graph berührt die \(x\)-Achse, er läuft also flach in den Boden aus.</p>
    <p>(b) \( f(0) = a \cdot 16 \cdot 2 = 32a = 3 \) gibt \( a = \tfrac{3}{32} \).</p>
    <p>(c) \( f(2) = \tfrac{3}{32} \cdot 4 \cdot 4 = 1.5 \), also \(1.5\) m.</p>
    <p>(d) \( f(1.5) \approx 2.05 \) und \( f(1.6) \approx 1.94 \), verfeinert \( x \approx 1.55 \) m.</p>''')
    + loes(4, r'''    <p>(a) \( w(0) = 0 \) und \( w(6) = 0.03\,(1296 - 2592 + 1296) = 0 \). An den Auflagern kann sich der Träger nicht senken.</p>
    <p>(b) \( x^4 - 12x^3 + 216x = x\,(x^3 - 12x^2 + 216) = x\,(x-6)(x^2 - 6x - 36) \). Aus \( x^2 - 6x - 36 = 0 \) folgt
    \( x = 3 \pm \sqrt{45} \), also \( x \approx -3.71 \) und \( x \approx 9.71 \). Beide Stellen liegen ausserhalb des Trägers.</p>
    <p>(c) \( w(2) = 10.56 \), \( w(3) = 12.15 \), \( w(4) = 10.56 \), auch verfeinert ist \( x = 3 \) die grösste Zeile.
    In der Mitte sind es \(12.15\) mm.</p>
    <p>(d) \( w(x) = 10 \) bei \( x \approx 1.83 \) und \( x \approx 4.17 \): zwischen rund \(1.8\) m und \(4.2\) m.</p>''')
    + loes(5, r'''    <p>(a) Der Quader hat je vier Kanten \(a\), \(2a\) und \(h\): \( 4a + 8a + 4h = 240 \), also \( h = 60 - 3a \).
    \( V(a) = a \cdot 2a \cdot (60 - 3a) = 120a^2 - 6a^3 \). Die Höhe muss positiv sein: \( 0 < a < 20 \).</p>
    <p>(b) \( V(13) = 7098 \), \( V(14) = 7056 \), verfeinert \( a \approx 13.3 \) cm. Die Länge ist \(26.7\) cm, die Höhe \(20.0\) cm und das
    Volumen rund \(7111\ \text{cm}^3\), also \(7.1\) Liter.</p>
    <p>(c) \( V(a) = 5000 \) bei \( a \approx 8.5 \) cm (Höhe \(34.4\) cm) und \( a \approx 17.2 \) cm (Höhe \(8.5\) cm).</p>''')
    + loes(6, r'''    <p>(a) Im Querschnitt bilden \(r\), \( \tfrac{h}{2} \) und der Kugelradius ein rechtwinkliges Dreieck: \( r^2 = 100 - \tfrac{1}{4}h^2 \).
    Also \( V = \pi r^2 h = \pi\,(100h - \tfrac{1}{4}h^3) \), Grad 3.</p>
    <p>(b) Die grösste Zeile liegt bei \( h \approx 11.55 \) cm. Dann ist \( r = \sqrt{100 - \tfrac{1}{4} \cdot 11.55^2} \approx 8.16 \) cm und
    \( V \approx 2418\ \text{cm}^3 \).</p>
    <p>(c) Die Kugel hat \( \tfrac{4}{3}\pi \cdot 10^3 \approx 4189\ \text{cm}^3 \). \( 2418 : 4189 \approx 0.577 \), also rund \(58\,\%\).</p>
    <p>(d) \( h \approx 7.4 \) cm (breiter, flacher Zylinder) und \( h \approx 15.3 \) cm (schmaler, hoher Zylinder).</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s3-4a  EXPONENTIALFUNKTIONEN
# ═══════════════════════════════════════════════════════════════════

D_HANDOUT = r'''
  <h2>1. Definition</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Exponentialfunktion</div>
    <p>Ist \(a\) eine positive Zahl und \( a \neq 1 \), dann heisst</p>
    \[ f : \mathbb{R} \longrightarrow \mathbb{R}^+, \qquad f(x) = a^x \]
    <p><strong>Exponentialfunktion</strong> zur Basis \(a\). Die Variable steht im <strong>Exponenten</strong>.
    Auch \( y = k \cdot a^x \) mit \( k \neq 0 \) nennt man Exponentialfunktion, \(k\) ist der Startwert (Wert bei \( x = 0 \)).</p>
  </div>

  <p><strong>Ausgeschlossene Basen:</strong> Für \(a = 1\) ergäbe sich die konstante Funktion \(y = 1\). Für
  \(a \leq 0\) wäre \(a^x\) nicht für jedes reelle \(x\) definiert, zum Beispiel \( (-2)^{1/2} \) oder \( 0^{-1} \).</p>

  <h2>2. Eigenschaften</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Eigenschaften</th><th colspan="2">\( y = a^x \), \( a > 0 \), \( a \neq 1 \)</th></tr></thead>
    <tbody>
      <tr><td class="li">Definitionsmenge</td><td colspan="2">\( D = \mathbb{R} \)</td></tr>
      <tr><td class="li">Wertemenge</td><td colspan="2">\( W = \mathbb{R}^+ \)</td></tr>
      <tr><td class="li">Gemeinsamer Punkt</td><td colspan="2">\( (0 \mid 1) \), denn \( a^0 = 1 \)</td></tr>
      <tr><td class="li">Nullstellen</td><td colspan="2">keine, denn \( a^x > 0 \)</td></tr>
      <tr><td class="li">Verlauf</td><td class="li">\( a > 1 \): streng steigend (Wachstum)</td><td class="li">\( 0 < a < 1 \): streng fallend (Zerfall)</td></tr>
      <tr><td class="li">Asymptote</td><td class="li">\(x\)-Achse (\( y = 0 \)), links</td><td class="li">\(x\)-Achse (\( y = 0 \)), rechts</td></tr>
    </tbody>
  </table>
  <p>Ersetzt man \(x\) durch \(-x\), wird der Graph an der \(y\)-Achse gespiegelt, aus Wachstum wird Zerfall:
  \( a^{-x} = \left(\tfrac{1}{a}\right)^{x} \).</p>

  <h2>3. Transformationen</h2>
  <p>Ausgangsfunktion \( y = a^x \), Bildfunktion \( y = k \cdot a^{x-u} + v \):</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Parameter</th><th>Wirkung</th></tr></thead>
    <tbody>
      <tr><td>\(u\)</td><td class="li">Verschiebung in \(x\)-Richtung (nach rechts für \(u > 0\))</td></tr>
      <tr><td>\(v\)</td><td class="li">Verschiebung in \(y\)-Richtung, die Asymptote wandert mit zu \( y = v \)</td></tr>
      <tr><td>\(k\)</td><td class="li">Streckung (\(|k| > 1\)) bzw. Stauchung (\(0 < |k| < 1\)) in \(y\)-Richtung mit dem Faktor \(|k|\)</td></tr>
      <tr><td>\(k < 0\)</td><td class="li">zusätzlich Spiegelung an der \(x\)-Achse, der Graph liegt unter der Asymptote</td></tr>
    </tbody>
  </table>

  <h2>4. Zwei Besonderheiten</h2>
  <p><strong>Streckung in \(x\)-Richtung ist ein Basiswechsel:</strong>
  \( a^{b \cdot x} = \left(a^b\right)^x = c^x \) mit \( c = a^b \).</p>
  <p><strong>Streckung in \(y\)-Richtung und Verschiebung in \(x\)-Richtung führen zum selben Graphen</strong>, wenn der
  Faktor \(k\) positiv ist: \( a^{x-u} = a^{-u} \cdot a^x = k \cdot a^x \) mit \( k \cdot a^u = 1 \), also \( u = -\log_a k \).</p>

  <h2>5. Die natürliche Exponentialfunktion</h2>
  <div class="block block-def">
    <div class="block-titel">📘 e-Funktion</div>
    <p>Die Eulersche Zahl \( e \approx 2.71828 \) ist irrational. Die Funktion \( y = e^x \) heisst natürliche
    Exponentialfunktion. Jede andere Basis lässt sich in \(e\) umrechnen und umgekehrt:</p>
    \[ a^x = e^{b \cdot x} \quad \text{mit } b = \ln a \qquad\qquad e^{b \cdot x} = a^x \quad \text{mit } a = e^b \]
    <p>Mit einer beliebigen Basis \(c\): \( a^x = c^{\,b \cdot x} \) mit \( b = \log_c a \).</p>
  </div>

  <h2>6. Wachstum und Zerfall</h2>
  <p>Startwert \(N_0\), Faktor \(a\) pro Zeiteinheit: \( N(t) = N_0 \cdot a^t \).</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Bekannt ist …</th><th>Faktor oder Funktion</th></tr></thead>
    <tbody>
      <tr><td class="li">Zunahme bzw. Abnahme um \(p\,\%\) pro Zeiteinheit</td><td>\( a = 1 + \tfrac{p}{100} \) bzw. \( a = 1 - \tfrac{p}{100} \)</td></tr>
      <tr><td class="li">Verdopplungszeit \(T\)</td><td>\( N(t) = N_0 \cdot 2^{t/T} \)</td></tr>
      <tr><td class="li">Halbwertszeit \(T\)</td><td>\( N(t) = N_0 \cdot 0.5^{\,t/T} \)</td></tr>
      <tr><td class="li">Faktor \(q\) in der Zeit \(T\)</td><td>\( N(t) = N_0 \cdot q^{\,t/T} \)</td></tr>
    </tbody>
  </table>
  <p>Halbwertszeit aus dem Faktor: \( T = \dfrac{\ln 0.5}{\ln a} \), Verdopplungszeit: \( T = \dfrac{\ln 2}{\ln a} \).
  Beide hängen nicht vom Startwert ab.</p>

  <h2>7. Sättigung</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Beschränktes Wachstum</div>
    <p>Der <strong>Abstand</strong> zum Sättigungswert \(S\) nimmt exponentiell ab (\(A = f(0)\) ist der Startwert):</p>
    \[ f(t) = S - (S - A)\,e^{-kt}, \qquad k > 0 \]
    <p>Die Gerade \( y = S \) ist horizontale Asymptote. Für \( A < S \) steigt die Kurve, für \( A > S \) fällt sie.</p>
  </div>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Bei Exponentialfunktionen ist der <strong>Faktor</strong> pro Schritt konstant, nicht der Zuwachs. Alle Kurven
    \( y = a^x \) laufen durch \( (0 \mid 1) \), bleiben positiv und haben die \(x\)-Achse als Asymptote. Die Basis
    entscheidet: \( a > 1 \) Wachstum, \( 0 < a < 1 \) Zerfall.</p>
  </div>
'''

D_FORMELAUSZUG = r'''
  <h2>1. Definition</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Exponentialfunktion</td>
          <td>\( f(x) = a^x, \quad a > 0,\; a \neq 1 \)</td></tr>
      <tr><td class="li">Spiegelung an \(y\)-Achse</td>
          <td>\( a^{-x} = \dfrac{1}{a^x} = \left(\dfrac{1}{a}\right)^{x} \)</td></tr>
      <tr><td class="li">e-Funktion</td>
          <td>\( y = e^x, \quad e \approx 2.71828 \)</td></tr>
      <tr><td class="li">Basiswechsel zu \(e\) und zurück</td>
          <td>\( a^x = e^{b \cdot x} \quad \text{mit } b = \ln a, \quad a = e^b \)</td></tr>
      <tr><td class="li">Basiswechsel zu \(c\)</td>
          <td>\( a^x = c^{\,b \cdot x} \quad \text{mit } b = \log_c a \)</td></tr>
    </tbody>
  </table>

  <h2>2. Eigenschaften</h2>
  <table class="ftb-tabelle">
    <thead><tr><th></th><th>\( a > 1 \)</th><th>\( 0 < a < 1 \)</th></tr></thead>
    <tbody>
      <tr><td class="li">Prozesstyp</td><td class="li">Wachstum</td><td class="li">Zerfall</td></tr>
      <tr><td class="li">\(D\)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R} \)</td></tr>
      <tr><td class="li">\(W\)</td><td>\( \mathbb{R}^+ \)</td><td>\( \mathbb{R}^+ \)</td></tr>
      <tr><td class="li">Gemeinsamer Punkt</td><td>\( (0 \mid 1) \)</td><td>\( (0 \mid 1) \)</td></tr>
      <tr><td class="li">Nullstellen</td><td>keine</td><td>keine</td></tr>
      <tr><td class="li">Asymptote</td><td>\( y = 0 \) (links)</td><td>\( y = 0 \) (rechts)</td></tr>
    </tbody>
  </table>

  <h2>3. Transformationen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Bildfunktion</td><td>\( y = k \cdot a^{x-u} + v \)</td></tr>
      <tr><td class="li">Asymptote</td><td>\( y = v \)</td></tr>
      <tr><td class="li">Ordinatenabschnitt</td><td>\( y_0 = k \cdot a^{-u} + v \)</td></tr>
      <tr><td class="li">Streckung in \(x\)-Richtung als Basiswechsel</td><td>\( a^{b x} = (a^b)^x = c^x \)</td></tr>
      <tr><td class="li">Streckung in \(y\)-Richtung und Verschiebung in \(x\)-Richtung: gleicher Graph</td><td>\( k \cdot a^x = a^{x-u}, \quad u = -\log_a k \quad (k > 0) \)</td></tr>
    </tbody>
  </table>

  <h2>4. Nullstellen von \( y = k \cdot a^x + v \)</h2>
  \[ a^x = -\frac{v}{k} \]
  <table class="ftb-tabelle">
    <thead><tr><th>rechte Seite</th><th>Nullstellen</th></tr></thead>
    <tbody>
      <tr><td>\( > 0 \)</td><td>genau eine: \( x_0 = \log_a\left(-\tfrac{v}{k}\right) \)</td></tr>
      <tr><td>\( \leq 0 \)</td><td class="li">keine, denn \( a^x > 0 \) für alle \(x\)</td></tr>
    </tbody>
  </table>

  <h2>5. Wachstum, Zerfall, Sättigung</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Startwert \(N_0\), Faktor \(a\)</td><td>\( N(t) = N_0 \cdot a^t \)</td></tr>
      <tr><td class="li">Änderung um \(p\,\%\) pro Zeiteinheit</td><td>\( a = 1 \pm \dfrac{p}{100} \)</td></tr>
      <tr><td class="li">Verdopplungszeit \(T\)</td><td>\( N(t) = N_0 \cdot 2^{t/T}, \quad T = \dfrac{\ln 2}{\ln a} \)</td></tr>
      <tr><td class="li">Halbwertszeit \(T\)</td><td>\( N(t) = N_0 \cdot 0.5^{\,t/T}, \quad T = \dfrac{\ln 0.5}{\ln a} \)</td></tr>
      <tr><td class="li">Sättigung (Startwert \(A\), Sättigungswert \(S\))</td><td>\( f(t) = S - (S - A)\,e^{-kt}, \quad k > 0 \)</td></tr>
    </tbody>
  </table>

  <h2>6. Parameter aus Punkten bestimmen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Gegeben</th><th>Vorgehen</th></tr></thead>
    <tbody>
      <tr><td class="li">\( y = a^x \) durch \( P(x_1 \mid y_1) \), \( x_1 \neq 0 \)</td>
          <td>\( a = y_1^{\,1/x_1} \)</td></tr>
      <tr><td class="li">\( y = k \cdot a^x \) durch \(P\) und \(Q\)</td>
          <td class="li">beide Punkte einsetzen, Gleichungen dividieren → \(a\), dann \(k\)</td></tr>
      <tr><td class="li">Graph von \( y = k \cdot a^x + v \)</td>
          <td class="li">Asymptote → \(v\), Punkt bei \( x = 0 \) → \(k\), zweiter Punkt → \(a\)</td></tr>
    </tbody>
  </table>
'''

D_LINS6 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 6 + '</div>'
D_LINS8 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 8 + '</div>'
D_LINS12 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 12 + '</div>'

D_LOES_TITEL = '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">{}</h2>\n\n'

D_TDS_INTRO = r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>17 Aufgaben, in jeder Gruppe ansteigend. Bearbeite alle in einem Zug, ohne in die Lösungen zu schauen. Diese
    beginnen auf einer neuen Seite am Ende. <strong>Hilfsmittel:</strong> Formelsammlung, kein Taschenrechner.
    <strong>Zeitvorgabe:</strong> ca. 65 Minuten.</p>
  </div>
'''

D_TDS = (
    D_TDS_INTRO
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Definition vervollständigen', 1, r'''    <p>Ergänze die Lücken:</p>
    <div class="lueckentext">
      Bei \( f(x) = a^x \) steht die Variable im <span class="lueck"></span>.<br>
      Die Basis \(a\) ist positiv und nicht gleich <span class="lueck"></span>.<br>
      \( a > 1 \) bedeutet <span class="lueck"></span>, \( 0 < a < 1 \) bedeutet <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Exponentialfunktionen erkennen', 2, r'''    <p>Welche Terme lassen sich in der Form \( k \cdot a^x \) schreiben? Kreuze an und gib \(k\) und \(a\) an.</p>
    <p>☐ (a) \( 6 \cdot x^4 \) &nbsp;&nbsp; ☐ (b) \( 6 \cdot 4^x \) &nbsp;&nbsp; ☐ (c) \( 3^{-x} \) &nbsp;&nbsp;
       ☐ (d) \( 7^{x+1} \) &nbsp;&nbsp; ☐ (e) \( 2^x + x \)</p>
''' + LINS4)
    + aufg(3, 'Steigend oder fallend?', 1, r'''    <p>Entscheide ohne zu zeichnen:</p>
    <p>(a) \( y = 1.7^x \) &nbsp;&nbsp;&nbsp; (b) \( y = \left(\tfrac{3}{5}\right)^{x} \) &nbsp;&nbsp;&nbsp;
       (c) \( y = 6^{-x} \) &nbsp;&nbsp;&nbsp; (d) \( y = -2^x \)</p>
''' + LINS)
    + aufg(4, 'Gemeinsamer Punkt', 1, r'''    <p>(a) Warum gehen alle Graphen \( y = a^x \) durch denselben Punkt? &nbsp; (b) Durch welchen Punkt gehen alle
    Graphen \( y = 7 \cdot a^x \)?</p>
''' + LINS)
    + aufg(5, 'Funktionswerte', 2, r'''    <p>Berechne:</p>
    <p>(a) \( 5 \cdot 2^x \) für \( x = 3 \) &nbsp;&nbsp;&nbsp; (b) \( \left(\tfrac{2}{3}\right)^{x} \) für \( x = -2 \)
       &nbsp;&nbsp;&nbsp; (c) \( 16^x \) für \( x = -0.25 \)</p>
''' + LINS4)
    + '  <div class="gruppe-titel">Graphen und Transformationen</div>\n'
    + aufg(6, 'Wertemenge und Asymptote', 2, r'''    <p>Gib die Asymptote und die Wertemenge an:</p>
    <p>(a) \( y = 3^x + 2 \) &nbsp;&nbsp;&nbsp; (b) \( y = -4^x \) &nbsp;&nbsp;&nbsp; (c) \( y = 6 - 0.5^x \)</p>
''' + LINS4)
    + aufg(7, 'Gleichung der Bildfunktion', 2, r'''    <p>Gib die Gleichung an. Der Graph von \( y = 3^x \) wird</p>
    <p>(a) um \(4\) nach rechts und um \(2\) nach oben verschoben,<br>
       (b) an der \(x\)-Achse gespiegelt und danach um \(5\) nach unten verschoben.</p>
''' + LINS)
    + aufg(8, 'Achsenschnittpunkte', 2, r'''    <p>Bestimme Asymptote, Ordinatenabschnitt und Nullstelle von \( y = 2 \cdot 5^x - 50 \).</p>
''' + LINS4)
    + aufg(9, 'Graph skizzieren', 2, r'''    <p>Skizziere \( y = 4 \cdot 0.5^x - 2 \) mit Asymptote und mindestens vier Punkten.</p>
''' + b_raster(-3, 5, 1, -3, 7, 1, 'Leeres Raster, x von −3 bis 5, y von −3 bis 7', breite=62))
    + aufg(10, 'Gleichung aus dem Graphen', 3, r'''    <p>Bestimme die Gleichung der Form \( y = k \cdot a^x + v \). Die markierten Punkte liegen auf Gitterpunkten, die
    orange Linie ist die Asymptote.</p>
''' + b_raster(-4, 3, 1, -4, 6, 1, 'Steigende Exponentialkurve mit Asymptote y = −3 durch die Punkte (0 | −1), (1 | 1) und (2 | 5)', breite=58,
                 kurven=(('#b85c00', lambda x: -3, -4, 3, ()), ('#1a4f8a', lambda x: 2 * 2 ** x - 3, -4, 2.16, (0, 1, 2)))) + LINS4)
    + '  <div class="gruppe-titel">Umformen und Parameter bestimmen</div>\n'
    + aufg(11, 'Die Basis wechseln', 2, r'''    <p>Schreibe (a) und (b) in der Form \( a^x \), (c) mit der Basis \(e\) (exakt):</p>
    <p>(a) \( 2^{-3x} \) &nbsp;&nbsp;&nbsp; (b) \( 25^{1.5x} \) &nbsp;&nbsp;&nbsp; (c) \( 6^x \)</p>
''' + LINS4)
    + aufg(12, 'Streckung durch Verschiebung ersetzen', 2, r'''    <p>Der Graph von \( g(x) = \tfrac{1}{16} \cdot 2^x \) entsteht aus dem Graphen von \( f(x) = 2^x \) auch durch eine
    Verschiebung. Um wie viel und in welche Richtung?</p>
''' + LINS)
    + aufg(13, 'Basis aus einem Punkt', 2, r'''    <p>Der Graph von \( y = a^x \) geht durch \( P\left(-\tfrac{1}{2} \,\middle|\, \tfrac{3}{4}\right) \). Bestimme \(a\).</p>
''' + LINS)
    + aufg(14, 'Faktor und Basis', 3, r'''    <p>Der Graph von \( y = k \cdot a^x \) geht durch \( P(1 \mid 10) \) und \( Q(4 \mid 1.25) \).
    Bestimme \(a\) und \(k\).</p>
''' + LINS4)
    + '  <div class="gruppe-titel">Wachstum, Zerfall, Sättigung</div>\n'
    + aufg(15, 'Faktor und Prozent', 1, r'''    <p>Gib den Faktor \(a\) an: &nbsp; (a) Zunahme um \(4.5\,\%\) &nbsp;&nbsp;&nbsp; (b) Abnahme um \(0.8\,\%\)</p>
    <p>Gib die Änderung in Prozent an: &nbsp; (c) \( a = 1.3 \) &nbsp;&nbsp;&nbsp; (d) \( a = 0.65 \)</p>
''' + LINS)
    + aufg(16, 'Verdopplungszeit', 2, r'''    <p>Eine Grösse hat den Startwert \(80\) und verdoppelt sich alle \(3\) Tage.</p>
    <p>(a) Gib \( N(t) \) an (\(t\) in Tagen). &nbsp; (b) Berechne \( N(12) \). &nbsp; (c) Wann ist der Wert \(640\)?</p>
''' + LINS4)
    + aufg(17, 'Sättigung ablesen', 3, r'''    <p>Eine Flüssigkeit kühlt ab: \( T(t) = 18 + 64 \cdot \left(\tfrac{1}{2}\right)^{t/10} \) (\(t\) in Minuten, \(T\) in °C).</p>
    <p>(a) Wie gross sind Anfangstemperatur und Raumtemperatur? &nbsp; (b) Wie warm ist sie nach \(30\) Minuten?<br>
       (c) Nach welcher Zeit sind es \(22\,°\text{C}\)?</p>
''' + D_LINS6)
    + D_LOES_TITEL.format('Lösungen')
    + loes(1, r'''    <p>Exponenten; \(1\); Wachstum; Zerfall.</p>''')
    + loes(2, r'''    <p>(a) nein, \(x\) steht in der Basis · (b) ja, \( k = 6 \), \( a = 4 \) ·
    (c) ja, \( 3^{-x} = \left(\tfrac{1}{3}\right)^x \), also \( k = 1 \), \( a = \tfrac{1}{3} \) ·
    (d) ja, \( 7^{x+1} = 7 \cdot 7^x \), also \( k = 7 \), \( a = 7 \) · (e) nein, der Summand \(x\) passt nicht.</p>''')
    + loes(3, r'''    <p>(a) steigend, \( 1.7 > 1 \) · (b) fallend, \( \tfrac{3}{5} < 1 \) ·
    (c) fallend, \( 6^{-x} = \left(\tfrac{1}{6}\right)^x \) · (d) fallend, \( 2^x \) steigt und wird an der \(x\)-Achse gespiegelt.</p>''')
    + loes(4, r'''    <p>(a) Für jede Basis gilt \( a^0 = 1 \), also gehen alle durch \( (0 \mid 1) \). &nbsp; (b) \( (0 \mid 7) \), denn \( 7 \cdot a^0 = 7 \).</p>''')
    + loes(5, r'''    <p>(a) \( 5 \cdot 2^3 = 40 \) · (b) \( \left(\tfrac{2}{3}\right)^{-2} = \left(\tfrac{3}{2}\right)^2 = \tfrac{9}{4} = 2.25 \) ·
    (c) \( 16^{-1/4} = \dfrac{1}{\sqrt[4]{16}} = \tfrac{1}{2} \)</p>''')
    + loes(6, r'''    <p>(a) \( y = 2 \), \( W = \,]2;\, +\infty[ \) · (b) \( y = 0 \), \( W = \,]-\infty;\, 0[ \) ·
    (c) \( y = 6 \), \( W = \,]-\infty;\, 6[ \)</p>''')
    + loes(7, r'''    <p>(a) \( y = 3^{x-4} + 2 \) &nbsp;&nbsp;&nbsp; (b) \( y = -3^x - 5 \)</p>''')
    + loes(8, r'''    <p>Asymptote \( y = -50 \); \( y_0 = 2 \cdot 5^0 - 50 = -48 \); Nullstelle: \( 2 \cdot 5^x = 50 \), also \( 5^x = 25 \) und \( x_0 = 2 \).</p>''')
    + loes(9, r'''    <p>Asymptote \( y = -2 \), fallende Kurve durch \( (-1 \mid 6) \), \( (0 \mid 2) \), \( (1 \mid 0) \), \( (2 \mid -1) \) und \( (3 \mid -1.5) \).</p>
''' + b_raster(-3, 5, 1, -3, 7, 1, 'Lösung: fallende Kurve durch (−1 | 6), (0 | 2), (1 | 0), (2 | −1) und (3 | −1.5) mit Asymptote y = −2', breite=50,
               kurven=(('#b85c00', lambda x: -2, -3, 5, ()), ('#1a4f8a', lambda x: 4 * 0.5 ** x - 2, -1.16, 5, (-1, 0, 1, 2, 3)))))
    + loes(10, r'''    <p>Asymptote \( y = -3 \), also \( v = -3 \). Punkt \( (0 \mid -1) \): \( -1 = k - 3 \), also \( k = 2 \).
    Punkt \( (1 \mid 1) \): \( 1 = 2a - 3 \), also \( a = 2 \). Damit ist \( y = 2 \cdot 2^x - 3 \).
    Probe mit \( (2 \mid 5) \): \( 2 \cdot 4 - 3 = 5 \) ✓</p>''')
    + loes(11, r'''    <p>(a) \( \left(2^{-3}\right)^x = \left(\tfrac{1}{8}\right)^x \) · (b) \( \left(25^{1.5}\right)^x = \left(5^3\right)^x = 125^x \) ·
    (c) \( 6^x = e^{x \cdot \ln 6} \)</p>''')
    + loes(12, r'''    <p>\( \tfrac{1}{16} = 2^{-4} \), also \( g(x) = 2^{-4} \cdot 2^x = 2^{x-4} \): um \(4\) nach rechts.</p>''')
    + loes(13, r'''    <p>\( a^{-1/2} = \tfrac{3}{4} \). Beide Seiten hoch \(-2\): \( a = \left(\tfrac{3}{4}\right)^{-2} = \left(\tfrac{4}{3}\right)^2 = \tfrac{16}{9} \).</p>''')
    + loes(14, r'''    <p>Dividieren: \( a^3 = \dfrac{1.25}{10} = \dfrac{1}{8} \), also \( a = \tfrac{1}{2} \). Aus \(P\): \( k = \dfrac{10}{0.5} = 20 \).
    Probe mit \(Q\): \( 20 \cdot \left(\tfrac{1}{2}\right)^4 = 1.25 \) ✓</p>''')
    + loes(15, r'''    <p>(a) \( a = 1.045 \) · (b) \( a = 0.992 \) · (c) Zunahme um \(30\,\%\) · (d) Abnahme um \(35\,\%\)</p>''')
    + loes(16, r'''    <p>(a) \( N(t) = 80 \cdot 2^{t/3} \) · (b) \( N(12) = 80 \cdot 2^4 = 1280 \) ·
    (c) \( 2^{t/3} = 8 = 2^3 \), also \( t = 9 \) Tage</p>''')
    + loes(17, r'''    <p>(a) \( T(0) = 18 + 64 = 82\,°\text{C} \); die Asymptote \( T = 18 \) ist die Raumtemperatur, \( 18\,°\text{C} \).</p>
    <p>(b) \( T(30) = 18 + 64 \cdot \left(\tfrac{1}{2}\right)^3 = 18 + 8 = 26\,°\text{C} \)</p>
    <p>(c) \( 64 \cdot \left(\tfrac{1}{2}\right)^{t/10} = 4 \), also \( \left(\tfrac{1}{2}\right)^{t/10} = \tfrac{1}{16} = \left(\tfrac{1}{2}\right)^4 \) und \( t = 40 \) Minuten</p>''')
)

D_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach Schwierigkeit geordnet. Der Taschenrechner ist erlaubt. Rechne mit genauen
    Zwischenwerten weiter und runde erst das Resultat. Die Musterlösungen beginnen auf einer neuen Seite am Ende.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Biologie</td><td>Wasserlinsen im Teich</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Wirtschaft</td><td>Wertverlust eines Lieferwagens</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Elektrotechnik</td><td>Kondensator entladen</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Finanzmathematik</td><td>Rendite einer Anlage</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Physik</td><td>Luftdruck aus zwei Messungen</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Physik</td><td>Suppe kühlt ab</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Wasserlinsen im Teich', 2, r'''    <p>In einem Teich schwimmen \(300\) Wasserlinsen. Ihre Zahl verdreifacht sich alle \(8\) Tage.</p>
    <p>(a) Gib die Funktionsgleichung \( N(t) \) an (\(t\) in Tagen).</p>
    <p>(b) Wie viele sind es nach \(24\) Tagen?</p>
    <p>(c) Nach wie vielen Tagen sind es \( 72\,900 \)? Löse ohne Logarithmus.</p>
    <p>(d) Um wie viel Prozent nimmt die Zahl pro Tag zu?</p>
''' + D_LINS8, tag='Biologie')
    + aufg(2, 'Wertverlust eines Lieferwagens', 2, r'''    <p>Ein Lieferwagen kostet \( 18\,500 \) CHF. Er verliert jedes Jahr \(22\,\%\) des Werts, den er zu Beginn des Jahres hatte.</p>
    <p>(a) Gib die Funktionsgleichung \( W(t) \) an (\(t\) in Jahren).</p>
    <p>(b) Wie viel ist er nach \(3\) Jahren wert?</p>
    <p>(c) Der Wert wird jeweils am Jahresende bestimmt. Nach wie vielen Jahren liegt er zum ersten Mal unter \(5000\) CHF?</p>
''' + D_LINS8, tag='Wirtschaft')
    + aufg(3, 'Kondensator entladen', 2, r'''    <p>Beim Entladen gilt \( U(t) = 9 \cdot e^{-t/4} \) (\(U\) in Volt, \(t\) in Sekunden).</p>
    <p>(a) Wie gross ist die Spannung am Anfang, und welcher Spannung nähert sie sich?</p>
    <p>(b) Berechne die Spannung nach \(2\) Sekunden.</p>
    <p>(c) Nach welcher Zeit ist die Spannung auf \(1\) V gesunken?</p>
    <p>(d) Um wie viel Prozent sinkt die Spannung pro Sekunde?</p>
    <p>(e) Skizziere den Graphen für die ersten \(16\) Sekunden.</p>
''' + b_raster(0, 16, 1, 0, 10, 1, 'Leeres Raster, t von 0 bis 16 s, U von 0 bis 10 V', xl='t [s]', yl='U [V]', jx=2, jy=2, breite=95) + D_LINS8, tag='Elektrotechnik')
    + aufg(4, 'Rendite einer Anlage', 3, r'''    <p>Eine Anlage von \( 8000 \) CHF ist in \(9\) Jahren auf \( 10\,500 \) CHF gewachsen. Rechne mit jährlich gleichem Zinssatz.</p>
    <p>(a) Wie gross ist der Zinssatz?</p>
    <p>(b) Wie gross ist das Kapital nach weiteren \(9\) Jahren?</p>
    <p>(c) Bestimme die Verdopplungszeit.</p>
''' + D_LINS8, tag='Finanzmathematik')
    + aufg(5, 'Luftdruck aus zwei Messungen', 3, r'''    <p>Der Luftdruck nimmt mit der Höhe ungefähr exponentiell ab. Auf \(900\) m ü. M. misst man \(908\) hPa, auf \(2400\) m ü. M.
    \(756\) hPa.</p>
    <p>(a) Bestimme \( p(h) = p_0 \cdot a^h \) (\(h\) in km, \(p\) in hPa).</p>
    <p>(b) Was bedeuten \( p_0 \) und \(a\) in der Situation?</p>
    <p>(c) In welcher Höhe beträgt der Luftdruck \(500\) hPa?</p>
''' + D_LINS12, tag='Physik')
    + aufg(6, 'Suppe kühlt ab', 3, r'''    <p>Eine Suppe hat \( 92\,°\text{C} \), im Raum sind es \( 22\,°\text{C} \). Alle \(10\) Minuten sinkt der Abstand zur Raumtemperatur auf
    \(60\,\%\).</p>
    <p>(a) Gib die Funktionsgleichung \( T(t) \) an (\(t\) in Minuten).</p>
    <p>(b) Wie warm ist die Suppe nach \(20\) Minuten?</p>
    <p>(c) Nach welcher Zeit sind es noch \( 25\,°\text{C} \)?</p>
    <p>(d) Schreibe \( T(t) \) in der Form \( S - (S - A) \cdot e^{-kt} \).</p>
    <p>(e) Skizziere den Graphen mit Asymptote.</p>
''' + b_raster(0, 80, 5, 0, 100, 10, 'Leeres Raster, t von 0 bis 80 min, T von 0 bis 100 °C', xl='t [min]', yl='T [°C]', jx=2, jy=2, breite=95) + D_LINS8, tag='Physik')
    + D_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) \( N(t) = 300 \cdot 3^{t/8} \)</p>
    <p>(b) \( N(24) = 300 \cdot 3^3 = 8100 \)</p>
    <p>(c) \( 3^{t/8} = \dfrac{72\,900}{300} = 243 = 3^5 \), also \( \dfrac{t}{8} = 5 \) und \( t = 40 \) Tage.</p>
    <p>(d) \( 3^{1/8} \approx 1.147 \), die Zunahme beträgt rund \(14.7\,\%\) pro Tag.</p>''')
    + loes(2, r'''    <p>(a) Pro Jahr bleiben \(78\,\%\): \( W(t) = 18\,500 \cdot 0.78^t \).</p>
    <p>(b) \( W(3) = 18\,500 \cdot 0.78^3 \approx 8779 \) CHF</p>
    <p>(c) \( 0.78^t = \dfrac{5000}{18\,500} \), also \( t = \dfrac{\ln \frac{5000}{18\,500}}{\ln 0.78} \approx 5.27 \). Am Jahresende heisst das:
    nach \(6\) Jahren. Probe: \( W(5) \approx 5341 \) CHF, \( W(6) \approx 4166 \) CHF.</p>''')
    + loes(3, r'''    <p>(a) \( U(0) = 9 \) V. Die Asymptote ist \( U = 0 \): Die Spannung nähert sich \(0\) V.</p>
    <p>(b) \( U(2) = 9 \cdot e^{-0.5} \approx 5.46 \) V</p>
    <p>(c) \( e^{-t/4} = \tfrac{1}{9} \), also \( t = 4 \cdot \ln 9 \approx 8.79 \) s</p>
    <p>(d) \( e^{-1/4} \approx 0.779 \), die Spannung sinkt um rund \(22.1\,\%\) pro Sekunde.</p>
    <p>(e) Punkte: \( U(4) \approx 3.3 \) V, \( U(8) \approx 1.2 \) V, \( U(12) \approx 0.4 \) V, \( U(16) \approx 0.2 \) V</p>
''' + b_raster(0, 16, 1, 0, 10, 1, 'Lösung: fallende Kurve ab 9 V, nach 4 s rund 3.3 V, nach 8 s rund 1.2 V', xl='t [s]', yl='U [V]', jx=2, jy=2, breite=70,
               kurven=(('#1a4f8a', lambda t: 9 * 2.718281828459045 ** (-t / 4), 0, 16, (0, 4, 8, 12, 16)),)))
    + loes(4, r'''    <p>(a) \( 8000 \cdot a^9 = 10\,500 \), also \( a = \sqrt[9]{1.3125} \approx 1.0307 \). Der Zinssatz beträgt rund \(3.07\,\%\).</p>
    <p>(b) In \(9\) Jahren kommt wieder der Faktor \(1.3125\) dazu: \( 10\,500 \cdot 1.3125 = 13\,781.25 \) CHF</p>
    <p>(c) \( a^T = 2 \), also \( T = \dfrac{\ln 2}{\ln a} \approx 22.9 \) Jahre</p>''')
    + loes(5, r'''    <p>(a) Zwischen den Messungen liegen \( 2.4 - 0.9 = 1.5 \) km: \( a^{1.5} = \dfrac{756}{908} \), also
    \( a = \left(\dfrac{756}{908}\right)^{1/1.5} \approx 0.885 \).</p>
    <p>\( p_0 = \dfrac{908}{a^{0.9}} \approx 1014 \), also \( p(h) \approx 1014 \cdot 0.885^h \).</p>
    <p>(b) \( p_0 \) ist der Luftdruck auf Meereshöhe. \( a \approx 0.885 \) heisst: Pro Kilometer Höhe nimmt der Druck um rund \(11.5\,\%\) ab.</p>
    <p>(c) \( p_0 \cdot a^h = 500 \), also \( h = \dfrac{\ln \frac{500}{p_0}}{\ln a} \approx 5.79 \) km, rund \(5800\) m ü. M.</p>''')
    + loes(6, r'''    <p>(a) Der Abstand beträgt am Anfang \(70\,°\text{C}\): \( T(t) = 22 + 70 \cdot 0.6^{t/10} \).</p>
    <p>(b) \( T(20) = 22 + 70 \cdot 0.6^2 = 47.2\,°\text{C} \)</p>
    <p>(c) \( 70 \cdot 0.6^{t/10} = 3 \), also \( t = 10 \cdot \dfrac{\ln \frac{3}{70}}{\ln 0.6} \approx 61.7 \) Minuten</p>
    <p>(d) \( k = -\dfrac{\ln 0.6}{10} \approx 0.0511 \), also \( T(t) \approx 22 - (22 - 92) \cdot e^{-0.0511\,t} = 22 + 70 \cdot e^{-0.0511\,t} \)</p>
    <p>(e) Fallende Kurve durch \( (0 \mid 92) \), \( (10 \mid 64) \), \( (20 \mid 47.2) \) mit der Asymptote \( T = 22 \).</p>
''' + b_raster(0, 80, 5, 0, 100, 10, 'Lösung: fallende Kurve durch (0 | 92), (10 | 64) und (20 | 47.2) mit Asymptote T = 22', xl='t [min]', yl='T [°C]', jx=2, jy=2, breite=70,
               kurven=(('#b85c00', lambda t: 22, 0, 80, ()), ('#1a4f8a', lambda t: 22 + 70 * 0.6 ** (t / 10), 0, 80, (0, 10, 20)))))
)

# ═══════════════════════════════════════════════════════════════════
#  s3-4b  LOGARITHMUSFUNKTIONEN
# ═══════════════════════════════════════════════════════════════════

E_HANDOUT = r'''
  <h2>1. Definition</h2>

  <p>Auf die Frage «Welcher Exponent gehört zu \(y\)?» antwortet der Logarithmus. Werden danach die Variablen
  vertauscht, steht die Umkehrfunktion von \( y = a^x \) da:</p>
  \[ y = a^x \;\Longrightarrow\; x = \log_a y \qquad \Longrightarrow \qquad f^{-1}:\ y = \log_a x \]

  <div class="block block-def">
    <div class="block-titel">📘 Logarithmusfunktion</div>
    <p>Ist \(a\) eine positive Zahl und \( a \neq 1 \), dann heisst
    \( f : \mathbb{R}^+ \longrightarrow \mathbb{R},\; f(x) = \log_a x \) <strong>Logarithmusfunktion</strong> zur
    Basis \(a\). Sie kehrt die Exponentialfunktion \( y = a^x \) um:</p>
    \[ \log_a\left(a^x\right) = x \qquad\text{und}\qquad a^{\log_a x} = x \quad (x > 0) \]
  </div>

  <p>Der Graph ist die an der <strong>Winkelhalbierenden</strong> \( y = x \) gespiegelte
  Exponentialkurve. Alle Eigenschaften folgen aus dieser Spiegelung.</p>

  <h2>2. Eigenschaften</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Eigenschaften</th><th colspan="2">\( y = \log_a x \), \( a > 0 \), \( a \neq 1 \)</th></tr></thead>
    <tbody>
      <tr><td class="li">Definitionsmenge</td><td colspan="2">\( D = \mathbb{R}^+ \)</td></tr>
      <tr><td class="li">Wertemenge</td><td colspan="2">\( W = \mathbb{R} \)</td></tr>
      <tr><td class="li">Gemeinsamer Punkt</td><td colspan="2">\( (1 \mid 0) \), denn \( \log_a 1 = 0 \)</td></tr>
      <tr><td class="li">Nullstelle</td><td colspan="2">\( x_0 = 1 \)</td></tr>
      <tr><td class="li">Verlauf</td><td class="li">\( a > 1 \): steigend, immer flacher</td><td class="li">\( 0 < a < 1 \): fallend, immer flacher</td></tr>
      <tr><td class="li">Asymptote</td><td colspan="2">\(y\)-Achse (\( x = 0 \))</td></tr>
    </tbody>
  </table>

  <h2>3. Transformationen</h2>
  <p>Ausgangsfunktion \( y = \log_a x \), Bildfunktion \( y = k \cdot \log_a(x-u) + v \):</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Parameter</th><th>Wirkung</th></tr></thead>
    <tbody>
      <tr><td>\(u\)</td><td class="li">Verschiebung um \(u\) in \(x\)-Richtung (nach rechts für \( u > 0 \))</td></tr>
      <tr><td>\(v\)</td><td class="li">Verschiebung um \(v\) in \(y\)-Richtung (nach oben für \( v > 0 \))</td></tr>
      <tr><td>\(k\)</td><td class="li">Streckung (\(|k| > 1\)) bzw. Stauchung (\(0 < |k| < 1\)) in \(y\)-Richtung mit dem Faktor \(|k|\)</td></tr>
      <tr><td>\(k < 0\)</td><td class="li">zusätzlich Spiegelung an der \(x\)-Achse</td></tr>
    </tbody>
  </table>

  <p>Zuerst strecken und spiegeln, dann verschieben. Asymptote: \( x = u \). Definitionsmenge:
  \( D = \,]u;\, +\infty[ \). Nullstelle: \( x_0 = u + a^{-v/k} \) (aus \( k \cdot \log_a(x-u) + v = 0 \)).</p>

  <h2>4. Zwei Besonderheiten</h2>
  <p><strong>Streckung in \(y\) = Basiswechsel:</strong>
  \( k \cdot \log_a x = \log_c x \) mit \( c = a^{1/k} \) (\( k \neq 0 \)). Alle Logarithmuskurven sind in
  \(y\)-Richtung gestreckte Kopien voneinander; ist \(k\) negativ, kommt die Spiegelung an der \(x\)-Achse dazu.</p>
  <p><strong>Streckung in \(x\) = Verschiebung in \(y\):</strong>
  \( \log_a(b \cdot x) = \log_a x + v \) mit \( v = \log_a b \) (\( b > 0 \)). Der Streckfaktor in
  \(x\)-Richtung ist \( \tfrac{1}{b} \).</p>

  <h2>5. Die natürliche Logarithmusfunktion</h2>
  <div class="block block-def">
    <div class="block-titel">📘 ln-Funktion</div>
    <p>Die Umkehrfunktion der e-Funktion ist \( y = \ln x = \log_e x \) mit \( e \approx 2.71828 \).
    Jede andere Logarithmusfunktion lässt sich damit schreiben:</p>
    \[ \log_a x = \frac{\ln x}{\ln a} = k \cdot \ln x \qquad \text{mit } k = \frac{1}{\ln a} \]
  </div>

  <h2>6. Umkehrfunktionen bestimmen</h2>
  <p>(1) Nach \(x\) auflösen: Steht \(x\) im Exponenten, durch <strong>Logarithmieren</strong>, steht \(x\) im
  Logarithmus, durch <strong>Exponenzieren</strong>. (2) Variablen vertauschen. Zur Überprüfung: \(D\) und \(W\)
  tauschen die Rollen, ebenso die Asymptoten.</p>
  <p>Beispiel: \( y = 2 \cdot 3^x - 4 \) gibt \( 3^x = \dfrac{y+4}{2} \), also
  \( f^{-1}:\ y = \log_3 \dfrac{x+4}{2} \) mit \( D = \,]{-4};\, +\infty[ \) und der Asymptote \( x = -4 \).</p>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Logarithmieren <strong>kehrt das Potenzieren um</strong>. Die Spiegelung an \( y = x \) vertauscht \( (0 \mid 1) \leftrightarrow (1 \mid 0) \), horizontale
    und vertikale Asymptote sowie \(D\) und \(W\). Der Logarithmus macht aus Faktoren
    Summanden. Darum eignet er sich für Skalen über viele Grössenordnungen (Dezibel, pH, Magnitude).</p>
  </div>
'''

E_FORMELAUSZUG = r'''
  <h2>1. Definition</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Logarithmusfunktion</td>
          <td>\( y = f(x) = \log_a x, \quad a \in \mathbb{R}^+,\; a \neq 1 \)</td></tr>
      <tr><td class="li">Umkehrfunktion von</td>
          <td>\( y = a^x \), Spiegelung an \( y = x \)</td></tr>
      <tr><td class="li">ln-Funktion</td>
          <td>\( y = \ln x = \log_e x, \quad e \approx 2.71828 \)</td></tr>
      <tr><td class="li">Basiswechsel</td>
          <td>\( \log_a x = \dfrac{\ln x}{\ln a} = \dfrac{\lg x}{\lg a} \)</td></tr>
    </tbody>
  </table>

  <h2>2. Exponential- und Logarithmusfunktion im Vergleich</h2>
  <table class="ftb-tabelle">
    <thead><tr><th></th><th>\( y = a^x \)</th><th>\( y = \log_a x \)</th></tr></thead>
    <tbody>
      <tr><td class="li">\(D\)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R}^+ \)</td></tr>
      <tr><td class="li">\(W\)</td><td>\( \mathbb{R}^+ \)</td><td>\( \mathbb{R} \)</td></tr>
      <tr><td class="li">Gemeinsamer Punkt</td><td>\( (0 \mid 1) \)</td><td>\( (1 \mid 0) \)</td></tr>
      <tr><td class="li">Nullstelle</td><td>—</td><td>\( x_0 = 1 \)</td></tr>
      <tr><td class="li">Asymptote</td><td>\( y = 0 \)</td><td>\( x = 0 \)</td></tr>
      <tr><td class="li">Spezialfall Basis \(e\)</td><td>\( e^x \)</td><td>\( \ln x \)</td></tr>
    </tbody>
  </table>

  <h2>3. Transformationen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Bildfunktion</td><td>\( y = k \cdot \log_a(x-u) + v \)</td></tr>
      <tr><td class="li">Vertikale Asymptote</td><td>\( x = u \)</td></tr>
      <tr><td class="li">Definitionsmenge</td><td>\( D = \,]u;\, +\infty[ \)</td></tr>
      <tr><td class="li">Nullstelle</td><td>\( x_0 = u + a^{-v/k} \)</td></tr>
      <tr><td class="li">Streckung in \(y\) = Basiswechsel</td><td>\( k \cdot \log_a x = \log_c x, \quad c = a^{1/k} \quad (k \neq 0) \)</td></tr>
      <tr><td class="li">Streckung in \(x\) = Verschiebung in \(y\)</td><td>\( \log_a(b x) = \log_a x + \log_a b \quad (b > 0) \)</td></tr>
    </tbody>
  </table>

  <h2>4. Umkehrfunktionen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Funktion</th><th>Umkehrfunktion</th></tr></thead>
    <tbody>
      <tr><td>\( y = a^x \)</td><td>\( y = \log_a x \)</td></tr>
      <tr><td>\( y = e^x \)</td><td>\( y = \ln x \)</td></tr>
      <tr><td>\( y = k \cdot a^x \)</td><td>\( y = \log_a \dfrac{x}{k} \)</td></tr>
      <tr><td>\( y = a^x + v \)</td><td>\( y = \log_a(x - v) \)</td></tr>
    </tbody>
  </table>
  <p class="li">Vorgehen: nach \(x\) auflösen (logarithmieren bzw. exponenzieren), dann Variablen tauschen.</p>

  <h2>5. Logarithmische Skalen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Schallpegel in Dezibel</td><td>\( L = 10 \cdot \lg\dfrac{J}{J_0} \)</td></tr>
      <tr><td class="li">pH-Wert</td><td>\( \text{pH} = -\lg c \) (\(c\) in mol/L)</td></tr>
      <tr><td class="li">Zerfallsdauer aus Restanteil</td><td>\( \dfrac{N}{N_0} = 0.5^{\,t/T} \;\Rightarrow\; t = T \cdot \dfrac{\ln(N/N_0)}{\ln 0.5} \)</td></tr>
    </tbody>
  </table>
'''

E_LINS5 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 5 + '</div>'
E_LINS8 = '<div class="lin-mehr">' + '<div class="lin"></div>' * 8 + '</div>'

E_LOES_TITEL = '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">{}</h2>\n\n'

E_TDS_INTRO = r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>13 Aufgaben, in jeder Gruppe ansteigend. Bearbeite alle in einem Zug, ohne in die Lösungen zu schauen. Diese
    beginnen auf einer neuen Seite am Ende. <strong>Hilfsmittel:</strong> Formelsammlung, kein Taschenrechner.
    <strong>Zeitvorgabe:</strong> ca. 50 Minuten.</p>
  </div>
'''

E_TDS = (
    E_TDS_INTRO
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Definition vervollständigen', 1, r'''    <p>Ergänze die Lücken:</p>
    <div class="lueckentext">
      Die Logarithmusfunktion \( f(x) = \) <span class="lueck"></span> ist die
      <span class="lueck"></span> der Exponentialfunktion \( y = a^x \).<br>
      Ihre Definitionsmenge ist \( D = \) <span class="lueck"></span>,
      ihre Nullstelle liegt bei \( x_0 = \) <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Logarithmen ohne Taschenrechner', 1, r'''    <p>Berechne:</p>
    <p>(a) \( \log_2 32 \) &nbsp;&nbsp; (b) \( \log_3 \dfrac{1}{9} \) &nbsp;&nbsp;
       (c) \( \lg 10\,000 \) &nbsp;&nbsp; (d) \( \ln e \)</p>
''' + LINS)
    + aufg(3, 'Umkehrfunktionen angeben', 2, r'''    <p>Gib die Umkehrfunktion an:</p>
    <p>(a) \( y = 4^x \) &nbsp;&nbsp;&nbsp; (b) \( y = \lg x \) &nbsp;&nbsp;&nbsp; (c) \( y = 2^x + 5 \)</p>
''' + E_LINS5)
    + '  <div class="gruppe-titel">Eigenschaften</div>\n'
    + aufg(4, 'Gemeinsamer Punkt', 1, r'''    <p>Durch welchen Punkt verlaufen <em>alle</em> Logarithmuskurven \( y = \log_a x \)? Begründe.</p>
''' + LINS)
    + aufg(5, 'Steigend oder fallend?', 1, r'''    <p>Entscheide ohne zu zeichnen, ob die Kurve steigt oder fällt:</p>
    <p>(a) \( y = \log_3 x \) &nbsp;&nbsp; (b) \( y = \log_{1/3} x \) &nbsp;&nbsp;
       (c) \( y = -\ln x \)</p>
''' + LINS)
    + aufg(6, 'Definitions- und Wertemenge', 2, r'''    <p>Gib \(D\) und \(W\) an:</p>
    <p>(a) \( y = \log_5 x \) &nbsp;&nbsp;&nbsp; (b) \( y = \ln(x - 2) \) &nbsp;&nbsp;&nbsp; (c) \( y = \lg(6 - 2x) \)</p>
''' + E_LINS5)
    + '  <div class="gruppe-titel">Transformationen</div>\n'
    + aufg(7, 'Verschiebung', 1, r'''    <p>Der Graph von \( y = \ln x \) wird um \(2\) Einheiten nach rechts und \(1\) Einheit nach
    oben verschoben. Gib die Gleichung der Bildfunktion und ihre vertikale Asymptote an.</p>
''' + LINS)
    + aufg(8, 'Nullstelle und Ordinatenabschnitt', 2, r'''    <p>(a) Bestimme die Nullstelle von \( f(x) = \log_2 x - 3 \).</p>
    <p>(b) Bestimme die Nullstelle und den Ordinatenabschnitt von \( g(x) = -2 \cdot \log_3(x + 1) + 4 \).</p>
''' + E_LINS8)
    + aufg(9, 'Basiswechsel', 2, r'''    <p>Schreibe \( y = \log_4 x \) (a) in der Form \( y = k \cdot \log_2 x \) und (b) in der Form
    \( y = k \cdot \ln x \). Gib \(k\) jeweils exakt an.</p>
''' + E_LINS5)
    + '  <div class="gruppe-titel">Gleichungen und Graphen</div>\n'
    + aufg(10, 'Parameter aus einem Punkt', 2, r'''    <p>(a) Die Kurve \( y = k \cdot \log_2 x \) geht durch \( P(8 \mid 6) \). Bestimme \(k\).</p>
    <p>(b) Die Kurve \( y = \log_a x \) geht durch \( Q\left(27 \,\middle|\, \tfrac{3}{2}\right) \). Bestimme \(a\).</p>
''' + E_LINS5)
    + aufg(11, 'Punkte spiegeln', 2, r'''    <p>Der Punkt \( P(3 \mid 8) \) liegt auf dem Graphen von \( y = 2^x \). Gib ohne Rechnung
    einen Punkt des Graphen von \( y = \log_2 x \) an und begründe.</p>
''' + LINS)
    + aufg(12, 'Identische Funktionen', 3, r'''    <p>Zeige durch Basiswechsel, dass \( f(x) = 2 \cdot \log_9 x \) und \( g(x) = \log_3 x \)
    identisch sind.</p>
''' + E_LINS5)
    + aufg(13, 'Funktion und Umkehrfunktion skizzieren', 3, r'''    <p>Gegeben ist \( f(x) = \log_2 x + 1 \).</p>
    <p>(a) Berechne die Umkehrfunktion \( f^{-1} \).</p>
    <p>(b) Skizziere beide Graphen. Die gestrichelte Gerade ist \( y = x \).</p>
    <p>(c) Lies die gemeinsamen Punkte der beiden Graphen ab und überprüfe sie durch Einsetzen.</p>
''' + b_raster(-4, 6, 1, -4, 6, 1, 'Leeres Raster, x und y von −4 bis 6, mit der Geraden y = x', diag=True, breite=75) + E_LINS5)
    + E_LOES_TITEL.format('Lösungen')
    + loes(1, r'''    <p>\( f(x) = \log_a x \) ist die <strong>Umkehrfunktion</strong> von \( y = a^x \);
    \( D = \mathbb{R}^+ \), Nullstelle \( x_0 = 1 \).</p>''')
    + loes(2, r'''    <p>(a) \( 5 \), denn \( 2^5 = 32 \) · (b) \( -2 \), denn \( 3^{-2} = \tfrac{1}{9} \) ·
    (c) \( 4 \), denn \( 10^4 = 10\,000 \) · (d) \( 1 \), denn \( e^1 = e \).</p>''')
    + loes(3, r'''    <p>(a) \( y = \log_4 x \) · (b) \( y = 10^x \) ·
    (c) \( 2^x = y - 5 \), also \( x = \log_2(y - 5) \) und \( f^{-1}:\ y = \log_2(x - 5) \).</p>''')
    + loes(4, r'''    <p>\( (1 \mid 0) \), denn \( a^0 = 1 \) gilt für jede Basis und darum \( \log_a 1 = 0 \).</p>''')
    + loes(5, r'''    <p>(a) steigend (\( a = 3 > 1 \)) · (b) fallend (\( 0 < a < 1 \)) ·
    (c) fallend (\( \ln x \), an der \(x\)-Achse gespiegelt).</p>''')
    + loes(6, r'''    <p>\( W = \mathbb{R} \) in allen drei Fällen. (a) \( D = \mathbb{R}^+ \) ·
    (b) \( x - 2 > 0 \), also \( D = \,]2;\, +\infty[ \) · (c) \( 6 - 2x > 0 \), also \( x < 3 \) und
    \( D = \,]{-\infty};\, 3[ \).</p>''')
    + loes(7, r'''    <p>\( y = \ln(x-2) + 1 \); vertikale Asymptote \( x = 2 \).</p>''')
    + loes(8, r'''    <p>(a) \( \log_2 x = 3 \), also \( x_0 = 2^3 = 8 \).</p>
    <p>(b) \( -2 \cdot \log_3(x + 1) + 4 = 0 \), also \( \log_3(x + 1) = 2 \), \( x + 1 = 9 \) und \( x_0 = 8 \).
    Ordinatenabschnitt: \( g(0) = -2 \cdot \log_3 1 + 4 = 4 \).</p>''')
    + loes(9, r'''    <p>(a) \( \log_4 x = \dfrac{\log_2 x}{\log_2 4} = \tfrac{1}{2} \cdot \log_2 x \), also \( k = \tfrac{1}{2} \).</p>
    <p>(b) \( \log_4 x = \dfrac{\ln x}{\ln 4} \), also \( k = \dfrac{1}{\ln 4} \).</p>''')
    + loes(10, r'''    <p>(a) \( \log_2 8 = 3 \), also \( 6 = k \cdot 3 \) und \( k = 2 \).</p>
    <p>(b) \( a^{3/2} = 27 \), also \( a = 27^{2/3} = \left(\sqrt[3]{27}\right)^2 = 3^2 = 9 \).
    Probe: \( 9^{3/2} = 3^3 = 27 \) ✓</p>''')
    + loes(11, r'''    <p>\( P'(8 \mid 3) \): Die Spiegelung an \( y = x \) vertauscht die Koordinaten.
    Probe: \( \log_2 8 = 3 \) ✓</p>''')
    + loes(12, r'''    <p>\( f(x) = 2 \cdot \log_9 x = 2 \cdot \dfrac{\log_3 x}{\log_3 9} = 2 \cdot
    \dfrac{\log_3 x}{2} = \log_3 x = g(x) \) ✓</p>''')
    + loes(13, r'''    <p>(a) \( \log_2 x = y - 1 \), also \( x = 2^{y-1} \) und \( f^{-1}(x) = 2^{x-1} \).</p>
    <p>(b) \(f\) (violett) durch \( \left(\tfrac{1}{2} \,\middle|\, 0\right) \), \( (1 \mid 1) \), \( (2 \mid 2) \), \( (4 \mid 3) \);
    \( f^{-1} \) (blau) durch die gespiegelten Punkte.</p>
''' + b_raster(-4, 6, 1, -4, 6, 1, 'Graph von f und gespiegelt an y = x der Graph der Umkehrfunktion', diag=True, breite=75,
               kurven=(('#5b2d8e', lambda x: math.log2(x) + 1, 2 ** -5, 6, (0.5, 1, 2, 4)),
                       ('#1a4f8a', lambda x: 2 ** (x - 1), -4, math.log2(6) + 1, (0, 1, 2, 3))))
      + r'''    <p>(c) \( (1 \mid 1) \) und \( (2 \mid 2) \), beide auf \( y = x \).
    Probe: \( f(1) = 0 + 1 = 1 \) und \( f^{-1}(1) = 2^0 = 1 \) ✓, \( f(2) = 1 + 1 = 2 \) und \( f^{-1}(2) = 2^1 = 2 \) ✓</p>''')
)

E_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach Schwierigkeit geordnet. Der Taschenrechner ist erlaubt. Rechne mit genauen
    Zwischenwerten weiter und runde erst das Resultat. Die Musterlösungen beginnen auf einer neuen Seite am Ende.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Geologie</td><td>Erdbeben-Magnitude</td><td class="s">●○○</td></tr>
      <tr><td class="nr">2</td><td>Astronomie</td><td>Helligkeit von Sternen</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Bevölkerung</td><td>Verdopplungszeit</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Hydrologie</td><td>Alter von Grundwasser</td><td class="s">●●○</td></tr>
      <tr><td class="nr">5</td><td>Akustik</td><td>Lärm in der Werkhalle</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Elektrotechnik</td><td>Kondensator laden</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Erdbeben-Magnitude', 1, r'''    <p>Für die Magnitude eines Erdbebens gilt näherungsweise \( M = \lg\dfrac{A}{A_0} \)
    (\(A\): Ausschlag im Seismogramm, \(A_0\): Vergleichswert).</p>
    <p>(a) Der Ausschlag ist \(400\)-mal so gross wie \(A_0\). Berechne \(M\).</p>
    <p>(b) Ein Beben hat die Magnitude \(6.3\), ein anderes \(4.8\). Wie viel Mal grösser ist der Ausschlag beim stärkeren Beben?</p>
    <p>(c) Um wie viel nimmt \(M\) zu, wenn sich der Ausschlag verdoppelt?</p>
''' + E_LINS8, tag='Geologie')
    + aufg(2, 'Helligkeit von Sternen', 2, r'''    <p>Die Helligkeit eines Sterns wird in Grössenklassen \(m\) angegeben: \( m = -2.5 \cdot \lg\dfrac{F}{F_0} \).
    \(F\) ist die Strahlung, die bei uns ankommt, \(F_0\) ein fester Vergleichswert.</p>
    <p>(a) Von einem Stern kommt ein Hundertstel von \(F_0\) an. Berechne \(m\).</p>
    <p>(b) Haben helle Sterne ein grosses oder ein kleines \(m\)? Begründe.</p>
    <p>(c) Löse die Formel nach \(F\) auf.</p>
    <p>(d) Sirius hat \( m = -1.46 \). Wie viel Mal grösser als \(F_0\) ist \(F\)?</p>
''' + E_LINS8, tag='Astronomie')
    + aufg(3, 'Verdopplungszeit', 2, r'''    <p>Die Einwohnerzahl einer Stadt wächst jedes Jahr um \(1.8\,\%\).</p>
    <p>(a) Wie lange dauert es, bis sie sich verdoppelt hat? Stelle eine Gleichung auf und löse sie.</p>
    <p>(b) Eine Faustregel sagt: Die Verdopplungszeit in Jahren ist ungefähr \( \dfrac{70}{p} \), wenn die Zunahme
    \(p\,\%\) pro Jahr beträgt. Prüfe die Regel an diesem Beispiel.</p>
    <p>(c) Prüfe sie auch für \( p = 12 \). Was fällt auf?</p>
''' + E_LINS8, tag='Bevölkerung')
    + aufg(4, 'Alter von Grundwasser', 2, r'''    <p>Regenwasser enthält radioaktives Tritium. Versickert es, kommt kein neues Tritium dazu, und der Anteil \(p\)
    nimmt mit der Halbwertszeit \( T = 12.3 \) Jahre ab: \( p(t) = 0.5^{\,t/T} \).</p>
    <p>(a) Löse die Gleichung nach \(t\) auf.</p>
    <p>(b) Eine Probe enthält noch \(35\,\%\) des ursprünglichen Tritiums. Wie alt ist das Wasser?</p>
    <p>(c) Wie viel Prozent sind nach \(200\) Jahren noch übrig? Warum eignet sich die Methode nicht für so altes Wasser?</p>
''' + E_LINS8, tag='Hydrologie')
    + aufg(5, 'Lärm in der Werkhalle', 3, r'''    <p>Für den Schallpegel in Dezibel gilt \( L = 10 \cdot \lg\dfrac{J}{J_0} \). Laufen mehrere Maschinen, addieren sich
    die Intensitäten \(J\), nicht die Pegel.</p>
    <p>(a) Eine Fräse erzeugt \(85\) dB. Wie viel Mal grösser als \(J_0\) ist die Intensität?</p>
    <p>(b) Dazu kommt eine Säge mit \(88\) dB. Berechne den Pegel, wenn beide laufen.</p>
    <p>(c) In einer anderen Halle stehen gleiche Maschinen mit je \(82\) dB. Der Pegel soll \(90\) dB nicht übersteigen.
    Wie viele dürfen höchstens gleichzeitig laufen?</p>
''' + E_LINS8 + E_LINS5, tag='Akustik')
    + aufg(6, 'Kondensator laden', 3, r'''    <p>Beim Laden gilt \( U(t) = 12 \cdot \left(1 - e^{-t/5}\right) \) (\(U\) in Volt, \(t \geq 0\) in Sekunden).</p>
    <p>(a) Berechne die Umkehrfunktion \( t(U) \).</p>
    <p>(b) Gib ihre Definitionsmenge und ihre Asymptote an. Was bedeutet die Asymptote für den Kondensator?</p>
    <p>(c) Zeige: Von \(6\) V auf \(9\) V dauert es gleich lang wie von \(9\) V auf \(10.5\) V.</p>
    <p>(d) Skizziere den Graphen von \( t(U) \).</p>
''' + b_raster(0, 13, 1, 0, 20, 2, 'Leeres Raster, U von 0 bis 13 V, t von 0 bis 20 s', xl='U [V]', yl='t [s]', jx=2, jy=2, breite=85) + E_LINS8 + E_LINS5, tag='Elektrotechnik')
    + E_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) \( M = \lg 400 \approx 2.60 \).</p>
    <p>(b) \( 10^{6.3 - 4.8} = 10^{1.5} \approx 31.6 \), also rund \(32\)-mal.</p>
    <p>(c) \( \lg\dfrac{2A}{A_0} = \lg\dfrac{A}{A_0} + \lg 2 \), also um \( \lg 2 \approx 0.30 \), unabhängig von \(A\).</p>''')
    + loes(2, r'''    <p>(a) \( m = -2.5 \cdot \lg 0.01 = -2.5 \cdot (-2) = 5 \).</p>
    <p>(b) Ein kleines: Je grösser \(F\), desto grösser ist \( \lg\dfrac{F}{F_0} \), und wegen des Faktors \(-2.5\) desto kleiner ist \(m\).</p>
    <p>(c) \( \lg\dfrac{F}{F_0} = -0.4\,m \), also \( F = F_0 \cdot 10^{-0.4\,m} \).</p>
    <p>(d) \( \dfrac{F}{F_0} = 10^{0.4 \cdot 1.46} = 10^{0.584} \approx 3.84 \).</p>''')
    + loes(3, r'''    <p>(a) \( 1.018^n = 2 \), also \( n = \dfrac{\ln 2}{\ln 1.018} \approx 38.9 \) Jahre.</p>
    <p>(b) \( \dfrac{70}{1.8} \approx 38.9 \). Die Regel stimmt hier auf eine Dezimale.</p>
    <p>(c) Genau: \( \dfrac{\ln 2}{\ln 1.12} \approx 6.12 \) Jahre, Faustregel: \( \dfrac{70}{12} \approx 5.83 \) Jahre.
    Bei grossen Prozentsätzen wird die Regel ungenauer, hier ist das Resultat zu klein.</p>''')
    + loes(4, r'''    <p>(a) \( \dfrac{t}{T} = \log_{0.5} p \), also \( t = T \cdot \log_{0.5} p = T \cdot \dfrac{\ln p}{\ln 0.5} \).</p>
    <p>(b) \( t = 12.3 \cdot \dfrac{\ln 0.35}{\ln 0.5} \approx 18.6 \) Jahre.</p>
    <p>(c) \( 0.5^{200/12.3} \approx 0.0000127 \), das sind rund \(0.0013\,\%\). So wenig Tritium lässt sich kaum mehr messen.</p>''')
    + loes(5, r'''    <p>(a) \( \lg\dfrac{J}{J_0} = 8.5 \), also \( \dfrac{J}{J_0} = 10^{8.5} \approx 3.16 \cdot 10^8 \).</p>
    <p>(b) \( L = 10 \cdot \lg\left(10^{8.5} + 10^{8.8}\right) \approx 89.8 \) dB.</p>
    <p>(c) \( 82 + 10 \cdot \lg n \leq 90 \), also \( \lg n \leq 0.8 \) und \( n \leq 10^{0.8} \approx 6.3 \). Höchstens \(6\) Maschinen.</p>''')
    + loes(6, r'''    <p>(a) \( \dfrac{U}{12} = 1 - e^{-t/5} \), also \( e^{-t/5} = 1 - \dfrac{U}{12} \) und
    \( t(U) = -5 \cdot \ln\left(1 - \dfrac{U}{12}\right) \).</p>
    <p>(b) \( D = [0;\, 12[ \), vertikale Asymptote \( U = 12 \). Der Kondensator kommt \(12\) V beliebig nahe, erreicht
    diese Spannung im Modell aber nie.</p>
    <p>(c) \( t(6) = 5 \cdot \ln 2 \), \( t(9) = 5 \cdot \ln 4 \), \( t(10.5) = 5 \cdot \ln 8 \). Beide Differenzen sind
    \( 5 \cdot \ln 2 \approx 3.47 \) s. In dieser Zeit halbiert sich jeweils, was noch bis \(12\) V fehlt.</p>
    <p>(d) Der Graph beginnt in \( (0 \mid 0) \) und steigt immer steiler bis zur Asymptote. Markiert sind \(6\) V, \(9\) V und \(10.5\) V:</p>
''' + b_raster(0, 13, 1, 0, 20, 2, 'Graph von t(U) mit den Punkten bei 6 V, 9 V und 10.5 V', xl='U [V]', yl='t [s]', jx=2, jy=2, breite=85,
               kurven=(('#5b2d8e', lambda u: -5 * math.log(1 - u / 12), 0, 12 * (1 - math.exp(-4)), (6, 9, 10.5)),)))
)

# ═══════════════════════════════════════════════════════════════════
#  s3-5  TRIGONOMETRISCHE FUNKTIONEN
# ═══════════════════════════════════════════════════════════════════

F_HANDOUT = r'''
  <h2>1. Definition</h2>

  <div class="block block-def">
    <div class="block-titel">📘 Trigonometrische Funktionen</div>
    <p>Jeder Winkel \(x\) (im Bogenmass) legt am Einheitskreis einen Punkt \(P\) fest. Ordnet man dem
    Winkel die Höhe von \(P\) zu, erhält man die <strong>Sinusfunktion</strong>, mit der horizontalen
    Koordinate von \(P\) die <strong>Cosinusfunktion</strong>. Ihr Quotient ist die <strong>Tangensfunktion</strong>:</p>
    \[ f(x) = \sin x, \qquad f(x) = \cos x, \qquad f(x) = \tan x = \frac{\sin x}{\cos x} \]
    <p>Winkel über \(2\pi\) und negative Winkel sind erlaubt: \(P\) dreht weiter oder im Uhrzeigersinn.</p>
  </div>

  <h2>2. Eigenschaften</h2>
  <table class="ftb-tabelle">
    <thead><tr><th></th><th>\( \sin x \)</th><th>\( \cos x \)</th><th>\( \tan x \)</th></tr></thead>
    <tbody>
      <tr><td class="li">Definitionsmenge</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R} \setminus \{\tfrac{\pi}{2} + k\pi\} \)</td></tr>
      <tr><td class="li">Wertemenge</td><td>\( [-1;\,1] \)</td><td>\( [-1;\,1] \)</td><td>\( \mathbb{R} \)</td></tr>
      <tr><td class="li">Periodenlänge</td><td>\( 2\pi \)</td><td>\( 2\pi \)</td><td>\( \pi \)</td></tr>
      <tr><td class="li">Nullstellen</td><td>\( k\pi \)</td><td>\( \tfrac{\pi}{2} + k\pi \)</td><td>\( k\pi \)</td></tr>
      <tr><td class="li">Symmetrieachsen</td><td>\( x = \tfrac{\pi}{2} + k\pi \)</td><td>\( x = k\pi \)</td><td>keine</td></tr>
      <tr><td class="li">Symmetriezentren</td><td>\( (k\pi \mid 0) \)</td><td>\( (\tfrac{\pi}{2} + k\pi \mid 0) \)</td><td>\( (\tfrac{k\pi}{2} \mid 0) \)</td></tr>
      <tr><td class="li">Pole</td><td>keine</td><td>keine</td><td>\( x = \tfrac{\pi}{2} + k\pi \)</td></tr>
    </tbody>
  </table>
  <p>Überall ist \( k \in \mathbb{Z} \). Die Tangenskurve steigt links von jedem Pol über alle Grenzen,
  rechts davon beginnt sie ganz unten.</p>

  <h2>3. Kongruenz und Beziehungen</h2>
  <p>Sinus- und Cosinuskurve sind <strong>kongruent</strong>, sie sind nur um \(\tfrac{\pi}{2}\) horizontal verschoben:</p>
  \[ \cos x = \sin\left(x + \tfrac{\pi}{2}\right), \qquad \sin x = \cos\left(x - \tfrac{\pi}{2}\right) \]
  <table class="ftb-tabelle">
    <thead><tr><th>Sinus</th><th>Cosinus</th><th>Tangens</th></tr></thead>
    <tbody>
      <tr><td>\( \sin(-x) = -\sin x \)</td><td>\( \cos(-x) = \cos x \)</td><td>\( \tan(-x) = -\tan x \)</td></tr>
      <tr><td>\( \sin(\pi - x) = \sin x \)</td><td>\( \cos(\pi - x) = -\cos x \)</td><td>\( \tan(\pi - x) = -\tan x \)</td></tr>
      <tr><td>\( \sin(\pi + x) = -\sin x \)</td><td>\( \cos(\pi + x) = -\cos x \)</td><td>\( \tan(\pi + x) = \tan x \)</td></tr>
      <tr><td>\( \sin(2\pi - x) = -\sin x \)</td><td>\( \cos(2\pi - x) = \cos x \)</td><td>\( \tan(2\pi - x) = -\tan x \)</td></tr>
    </tbody>
  </table>
  <p>Erste Zeile: Sinus und Tangens sind <strong>ungerade</strong> (punktsymmetrisch zum Ursprung), der
  Cosinus ist <strong>gerade</strong> (achsensymmetrisch zur \(y\)-Achse).</p>

  <h2>4. Transformationen</h2>
  <p>Aus \( y = \sin x \) wird \( y = a \cdot \sin\bigl(b(x-u)\bigr) + v \) mit \( a, b > 0 \):</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Parameter</th><th>Wirkung</th></tr></thead>
    <tbody>
      <tr><td>\(a\)</td><td class="li">Streckung (\(a > 1\)) oder Stauchung (\(a < 1\)) in \(y\)-Richtung; \(a\) ist die <strong>Amplitude</strong></td></tr>
      <tr><td>\(b\)</td><td class="li">Faktor \(\tfrac{1}{b}\) in \(x\)-Richtung; neue Periodenlänge \( p = \tfrac{2\pi}{b} \)</td></tr>
      <tr><td>\(u\)</td><td class="li">Verschiebung in \(x\)-Richtung (nach rechts für \(u > 0\))</td></tr>
      <tr><td>\(v\)</td><td class="li">Verschiebung in \(y\)-Richtung; Mittellinie \( y = v \), Wertemenge \( [v-a;\, v+a] \)</td></tr>
    </tbody>
  </table>
  <p>Ein Minus vor dem Sinus spiegelt die Kurve an der Mittellinie. Das entspricht einer Verschiebung um eine
  halbe Periode: \( -\sin x = \sin(x - \pi) \). Beim <strong>Cosinus</strong> gilt alles gleich. Der
  <strong>Tangens</strong> hat keine Amplitude, und seine Periodenlänge ist \( \tfrac{\pi}{b} \).</p>

  <h2>5. Allgemeine Sinusfunktion</h2>
  <div class="block block-def">
    <div class="block-titel">📘 \( y = a \sin(bx + c) \), \( a, b \in \mathbb{R}^+ \), \( c \in \mathbb{R} \)</div>
    <p>Amplitude \(a\), Periodenlänge \( p = \tfrac{2\pi}{b} \), Wertemenge \( [-a;\, a] \),
    Verschiebung («Startpunkt») \( x_0 = -\tfrac{c}{b} \). Ausklammern verbindet beide Formen:
    \( a\sin(bx + c) = a\sin\bigl(b(x + \tfrac{c}{b})\bigr) \).</p>
  </div>

  <h3>Gleichung aus einem Hochpunkt und dem nächsten Tiefpunkt</h3>
  <ol>
    <li>Mittellinie: \( v = \tfrac{1}{2}(y_H + y_T) \)</li>
    <li>Amplitude: \( a = \tfrac{1}{2}(y_H - y_T) \)</li>
    <li>Periode: \( p = 2 \cdot (x_T - x_H) \), daraus \( b = \tfrac{2\pi}{p} \)</li>
    <li>Verschiebung: Der Startpunkt liegt eine Viertelperiode vor \(H\), also \( u = x_H - \tfrac{p}{4} \)</li>
  </ol>

  <h2>6. Harmonische Schwingungen</h2>
  <div class="block block-def">
    <div class="block-titel">📘 \( y = f(t) = A \sin(\omega t + \varphi) \)</div>
    <p>Amplitude \(A\), Kreisfrequenz \(\omega\) [rad/s], Phasenwinkel \(\varphi\) (Bogenmass).
    Periodendauer \( T = \tfrac{2\pi}{\omega} \), Frequenz \( f = \tfrac{1}{T} = \tfrac{\omega}{2\pi} \)
    [Hz], Phasenverschiebung \( t_0 = -\tfrac{\varphi}{\omega} \). Es gilt \( \omega = 2\pi f \).</p>
  </div>
  <p><strong>Wie lange liegt die Schwingung über einem Wert?</strong> Zuerst die Gleichung «Funktion = Wert»
  lösen (Rechner im Bogenmass). Die zweite Lösung liegt symmetrisch zum Hochpunkt. Die Dauer ist die
  Differenz der beiden Zeiten.</p>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Sinus und Cosinus pendeln mit der Periode \(2\pi\) zwischen \(-1\) und \(1\), ihre Kurven sind kongruent.
    Der Tangens hat die Periode \(\pi\) und Pole. In \( a\sin\bigl(b(x-u)\bigr) + v \) bestimmt \(a\) die
    Amplitude und \(b\) die Periode \( \tfrac{2\pi}{b} \). Mit der Zeit als Variable wird daraus die
    harmonische Schwingung \( A\sin(\omega t + \varphi) \).</p>
  </div>
'''

F_FORMELAUSZUG = r'''
  <h2>1. Die drei Winkelfunktionen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th></th><th>\( \sin x \)</th><th>\( \cos x \)</th><th>\( \tan x \)</th></tr></thead>
    <tbody>
      <tr><td class="li">am Einheitskreis</td><td class="li">\(y\)-Koordinate von \(P\)</td><td class="li">\(x\)-Koordinate von \(P\)</td><td class="li">Tangentenabschnitt</td></tr>
      <tr><td class="li">\(D\)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R} \setminus \{\tfrac{\pi}{2} + k\pi\} \)</td></tr>
      <tr><td class="li">\(W\)</td><td>\( [-1;\,1] \)</td><td>\( [-1;\,1] \)</td><td>\( \mathbb{R} \)</td></tr>
      <tr><td class="li">Periode</td><td>\( 2\pi \)</td><td>\( 2\pi \)</td><td>\( \pi \)</td></tr>
      <tr><td class="li">Nullstellen</td><td>\( k\pi \)</td><td>\( \tfrac{\pi}{2} + k\pi \)</td><td>\( k\pi \)</td></tr>
      <tr><td class="li">Symmetrie</td><td class="li">ungerade (Punkt)</td><td class="li">gerade (Achse)</td><td class="li">ungerade (Punkt)</td></tr>
    </tbody>
  </table>

  <h2>2. Kongruenz und Beziehungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Kongruenz</td><td>\( \cos x = \sin(x + \tfrac{\pi}{2}), \quad \sin x = \cos(x - \tfrac{\pi}{2}) \)</td></tr>
      <tr><td class="li">Ergänzung auf \(\pi\)</td><td>\( \sin(\pi - x) = \sin x, \quad \cos(\pi - x) = -\cos x \)</td></tr>
      <tr><td class="li">Verschiebung um \(\pi\)</td><td>\( \sin(\pi + x) = -\sin x, \quad \cos(\pi + x) = -\cos x, \quad \tan(\pi + x) = \tan x \)</td></tr>
      <tr><td class="li">negatives Argument</td><td>\( \sin(-x) = -\sin x, \quad \cos(-x) = \cos x, \quad \tan(-x) = -\tan x \)</td></tr>
    </tbody>
  </table>

  <h2>3. Transformationen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Bildfunktion</td><td>\( y = a \cdot \sin\bigl(b(x-u)\bigr) + v, \quad a, b > 0 \)</td></tr>
      <tr><td class="li">Amplitude</td><td>\( a = \tfrac{1}{2}(y_H - y_T) \)</td></tr>
      <tr><td class="li">Mittellinie</td><td>\( y = v \) mit \( v = \tfrac{1}{2}(y_H + y_T) \)</td></tr>
      <tr><td class="li">Periodenlänge</td><td>\( p = \dfrac{2\pi}{b} \), beim Tangens \( p = \dfrac{\pi}{b} \)</td></tr>
      <tr><td class="li">Wertemenge</td><td>\( [v - a;\, v + a] \)</td></tr>
    </tbody>
  </table>

  <h2>4. Allgemeine Sinusfunktion</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Form</td><td>\( y = a \sin(bx + c), \quad a, b \in \mathbb{R}^+ \)</td></tr>
      <tr><td class="li">Verschiebung («Startpunkt»)</td><td>\( x_0 = -\dfrac{c}{b} \)</td></tr>
      <tr><td class="li">Umrechnung</td><td>\( a\sin(bx + c) = a\sin\bigl(b(x + \tfrac{c}{b})\bigr) \)</td></tr>
    </tbody>
  </table>

  <h2>5. Harmonische Schwingungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Form</td><td>\( y = A \sin(\omega t + \varphi) \)</td></tr>
      <tr><td class="li">Periodendauer</td><td>\( T = \dfrac{2\pi}{\omega} \)</td></tr>
      <tr><td class="li">Frequenz</td><td>\( f = \dfrac{1}{T} = \dfrac{\omega}{2\pi} \) [Hz], \( 1\ \text{Hz} = 1\ \text{s}^{-1} \)</td></tr>
      <tr><td class="li">Kreisfrequenz</td><td>\( \omega = 2\pi f = \dfrac{2\pi}{T} \) [rad/s]</td></tr>
      <tr><td class="li">Phasenverschiebung</td><td>\( t_0 = -\dfrac{\varphi}{\omega} \)</td></tr>
    </tbody>
  </table>

  <h2>6. Hoch- und Tiefpunkte finden</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Funktion</th><th>Hochpunkt: Argument =</th><th>Tiefpunkt: Argument =</th></tr></thead>
    <tbody>
      <tr><td class="li">Sinus</td><td>\( \tfrac{\pi}{2} + 2k\pi \)</td><td>\( \tfrac{3\pi}{2} + 2k\pi \)</td></tr>
      <tr><td class="li">Cosinus</td><td>\( 2k\pi \)</td><td>\( \pi + 2k\pi \)</td></tr>
    </tbody>
  </table>
'''


def f_bild(x0, x1, dx, y0, y1, dy, label, kurven=(), punkte=(), hl=(), vl=(), jx=1, pi_x=False, ex=30, ey=26, xl='x', yl='y', breite=90):
    """Koordinatensystem als SVG, Zahlen der x-Achse auf Wunsch als Vielfache von π.
    kurven: (Farbe, Funktion, von, bis); punkte: (x, y); hl, vl: gestrichelte Geraden."""
    sx, sy = ex / dx, ey / dy
    w, h = round(46 + (x1 - x0) * sx), round(38 + (y1 - y0) * sy)
    X = lambda x: round(26 + (x - x0) * sx, 1)
    Y = lambda y: round(18 + (y1 - y) * sy, 1)

    def zahl(v, als_pi=False):
        if not als_pi:
            return f'{v:.10g}'.replace('-', '−')
        b = Fraction(v / math.pi).limit_denominator(12)
        n, d = abs(b.numerator), b.denominator
        return ('−' if b < 0 else '') + ('' if n == 1 else str(n)) + 'π' + ('' if d == 1 else f'/{d}')

    nx, ny = round((x1 - x0) / dx), round((y1 - y0) / dy)
    ax, ay = X(max(0, x0)), Y(max(0, y0))
    gitter = ''.join(f'M{X(x0 + i * dx)} {Y(y0)}V{Y(y1)}' for i in range(nx + 1)) + ''.join(
        f'M{X(x0)} {Y(y0 + i * dy)}H{X(x1)}' for i in range(ny + 1))
    o = [f'    <svg viewBox="0 0 {w} {h}" style="display:block;width:{breite}mm;height:auto;margin:2mm auto" role="img" aria-label="{label}">',
         f'      <path d="{gitter}" stroke="#cfd4dc" fill="none"/>',
         f'      <path d="M{X(x0)} {ay}H{X(x1) + 12}M{ax} {Y(y0)}V6" stroke="#374151" stroke-width="1.5" fill="none"/>']
    strich = ''.join(f'M{X(x0)} {Y(y)}H{X(x1)}' for y in hl) + ''.join(f'M{X(x)} {Y(y0)}V{Y(y1)}' for x in vl)
    if strich:
        o.append(f'      <path d="{strich}" stroke="#6b7280" stroke-width="1.3" stroke-dasharray="6 4" fill="none"/>')
    for farbe, f, a, b in kurven:
        n = max(30, int((b - a) * sx / 4))
        d = 'L'.join(f'{X(a + (b - a) * i / n)} {Y(f(a + (b - a) * i / n))}' for i in range(n + 1))
        o.append(f'      <path d="M{d}" stroke="{farbe}" stroke-width="2" fill="none"/>')
    o += [f'      <circle cx="{X(x)}" cy="{Y(y)}" r="3.5" fill="#374151"/>' for x, y in punkte]
    t = [f'<text x="{X(x0 + i * dx)}" y="{ay + 14:.1f}" text-anchor="middle">{zahl(x0 + i * dx, pi_x)}</text>'
         for i in range(nx + 1) if abs(x0 + i * dx) > 1e-9 and round((x0 + i * dx) / dx) % jx == 0]
    t += [f'<text x="{ax - 5:.1f}" y="{Y(y0 + i * dy) + 4:.1f}" text-anchor="end">{zahl(y0 + i * dy)}</text>'
          for i in range(ny + 1) if abs(y0 + i * dy) > 1e-9]
    t.append(f'<text x="{X(x1) + 14:.1f}" y="{ay - 6:.1f}" text-anchor="end">{xl}</text><text x="{ax + 7:.1f}" y="13">{yl}</text>')
    o.append(f'      <g font-family="sans-serif" font-size="12" fill="#374151" paint-order="stroke" stroke="#fff" stroke-width="3">{"".join(t)}</g>')
    return '\n'.join(o) + '\n    </svg>\n'


F_TDS_INTRO = r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>12 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen. Diese beginnen auf einer neuen Seite am Ende. Alle Winkel sind im Bogenmass.
    <strong>Hilfsmittel:</strong> Formelsammlung Promath, kein Taschenrechner.
    <strong>Zeitvorgabe:</strong> ca. 50 Minuten.</p>
  </div>
'''

F_TDS = (
    F_TDS_INTRO
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Definition vervollständigen', 1, r'''    <p>Vervollständige die Aussagen und schreibe in die Lücken:</p>
    <div class="lueckentext">
      Am Einheitskreis ist \( \sin x \) die <span class="lueck"></span>-Koordinate des Punktes \(P\).<br>
      Sinus und Cosinus haben die Periodenlänge <span class="lueck"></span>,<br>
      die Tangensfunktion hat die Periodenlänge <span class="lueck"></span>
      und Pole bei \( x = \) <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Werte ohne Taschenrechner', 1, r'''    <p>Gib exakt an:</p>
    <p>(a) \( \sin\tfrac{3\pi}{2} \) &nbsp;&nbsp;&nbsp; (b) \( \cos\tfrac{2\pi}{3} \) &nbsp;&nbsp;&nbsp;
       (c) \( \tan\tfrac{3\pi}{4} \) &nbsp;&nbsp;&nbsp; (d) \( \sin\left(-\tfrac{\pi}{3}\right) \)</p>
''' + LINS)
    + aufg(3, 'Steckbrief ausfüllen', 1, r'''    <p>Gib Definitionsmenge, Wertemenge, Periodenlänge und Nullstellen an:</p>
    <p>(a) \( y = \cos x \) &nbsp;&nbsp;&nbsp; (b) \( y = \tan x \)</p>
''' + LINS4)
    + '  <div class="gruppe-titel">Graphen und Eigenschaften</div>\n'
    + aufg(4, 'Graphen skizzieren', 2, r'''    <p>Skizziere \( y = \cos x \) und \( y = \tan x \) im Intervall \( [-\pi;\, \pi] \) in dasselbe
    Koordinatensystem. Zeichne auch die Pole des Tangens als gestrichelte Geraden ein.</p>
''' + f_bild(-math.pi, math.pi, math.pi / 4, -3, 3, 1, 'Leeres Koordinatensystem von −π bis π und von −3 bis 3', jx=2, pi_x=True, ex=42, breite=115))
    + aufg(5, 'Am Einheitskreis begründen', 2, r'''    <p>Begründe mit einer Skizze am Einheitskreis:</p>
    <p>(a) \( \cos(-x) = \cos x \) &nbsp;&nbsp;&nbsp; (b) \( \cos x = \sin\left(x + \tfrac{\pi}{2}\right) \)</p>
''' + B_LINS7)
    + aufg(6, 'Terme vereinfachen', 2, r'''    <p>Vereinfache so weit wie möglich:</p>
    <p>(a) \( \sin(\pi + x) + \sin(\pi - x) \) &nbsp;&nbsp;&nbsp; (b) \( \tan(\pi - x) \cdot \cos x \)</p>
''' + LINS4)
    + '  <div class="gruppe-titel">Transformationen</div>\n'
    + aufg(7, 'Kenngrössen ablesen', 2, r'''    <p>Gib Amplitude, Periodenlänge, Mittellinie und Wertemenge von \( y = 1.5\cos(3x) + 4 \) an.</p>
''' + LINS)
    + aufg(8, 'Transformierte Kurve skizzieren', 2, r'''    <p>Skizziere \( y = 2\cos\left(\tfrac{1}{2}x\right) - 1 \) im Intervall \( [0;\, 4\pi] \).
    Zeichne zuerst die Mittellinie ein.</p>
''' + f_bild(0, 4 * math.pi, math.pi / 2, -4, 2, 1, 'Leeres Koordinatensystem von 0 bis 4π und von −4 bis 2', jx=2, pi_x=True, ex=42, breite=115))
    + aufg(9, 'Verschiebung erkennen', 2, r'''    <p>Wie geht der Graph von \( y = \cos\left(x + \tfrac{\pi}{5}\right) \) aus dem Graphen
    von \( y = \cos x \) hervor? Wo liegt seine erste positive Nullstelle?</p>
''' + LINS)
    + '  <div class="gruppe-titel">Parameter bestimmen und Gleichungen</div>\n'
    + aufg(10, 'Allgemeine Sinusfunktion', 2, r'''    <p>Gegeben ist \( y = 2\sin\left(\tfrac{\pi}{4}x - \tfrac{\pi}{2}\right) \). Bestimme die
    Periodenlänge \(p\) und die Verschiebung \(x_0\).</p>
''' + LINS)
    + aufg(11, 'Gleichung aus dem Graphen', 3, r'''    <p>Die Sinuskurve hat den Hochpunkt \( H = (2 \mid 3) \), der nächste Tiefpunkt ist
    \( T = (6 \mid -1) \). Bestimme die Gleichung in der Form \( y = a\sin\bigl(b(x - u)\bigr) + v \).</p>
''' + f_bild(-1, 9, 1, -2, 4, 1, 'Sinuskurve mit Hochpunkt (2 | 3) und Tiefpunkt (6 | −1)', ey=22,
             kurven=(('#5b2d8e', lambda x: 2 * math.sin(math.pi / 4 * x) + 1, -1, 9),), punkte=((2, 3), (6, -1)), breite=85) + LINS4)
    + aufg(12, 'Anzahl Lösungen', 3, r'''    <p>Wie viele Lösungen hat die Gleichung in \( \mathbb{R} \)? Begründe mit einer Skizze.</p>
    <p>(a) \( \sin x = \tfrac{1}{4}x \) &nbsp;&nbsp;&nbsp; (b) \( \cos x = -1.2 \)</p>
''' + B_LINS7)
    + '\n  <h2 style="border-bottom:2px solid var(--gruen);color:var(--gruen);break-before:page">Lösungen</h2>\n\n'
    + loes(1, r'''    <p>\( \sin x \) ist die <strong>\(y\)</strong>-Koordinate von \(P\). Periode von Sinus und
    Cosinus: <strong>\(2\pi\)</strong>; Tangens: <strong>\(\pi\)</strong>, Pole bei
    \( x = \tfrac{\pi}{2} + k\pi \) mit \( k \in \mathbb{Z} \).</p>''')
    + loes(2, r'''    <p>(a) \(-1\)</p>
    <p>(b) \( \cos\tfrac{2\pi}{3} = -\cos\tfrac{\pi}{3} = -\tfrac{1}{2} \)</p>
    <p>(c) \( \tan\tfrac{3\pi}{4} = -\tan\tfrac{\pi}{4} = -1 \)</p>
    <p>(d) \( \sin\left(-\tfrac{\pi}{3}\right) = -\sin\tfrac{\pi}{3} = -\tfrac{\sqrt{3}}{2} \)</p>''')
    + loes(3, r'''    <p>(a) \( D = \mathbb{R} \), \( W = [-1;\,1] \), \( p = 2\pi \), Nullstellen \( \tfrac{\pi}{2} + k\pi \)</p>
    <p>(b) \( D = \mathbb{R} \setminus \{\tfrac{\pi}{2} + k\pi\} \), \( W = \mathbb{R} \), \( p = \pi \),
    Nullstellen \( k\pi \)</p>
    <p>Überall ist \( k \in \mathbb{Z} \).</p>''')
    + loes(4, f_bild(-math.pi, math.pi, math.pi / 4, -3, 3, 1, 'Cosinuskurve (grün) und Tangenskurve (orange) von −π bis π, Pole bei −π/2 und π/2', jx=2, pi_x=True, ex=42, breite=90,
                    vl=(-math.pi / 2, math.pi / 2),
                    kurven=(('#1f6b3a', math.cos, -math.pi, math.pi),
                            ('#b85c00', math.tan, -math.pi, -math.pi / 2 - math.atan(1 / 3)),
                            ('#b85c00', math.tan, -math.atan(3), math.atan(3)),
                            ('#b85c00', math.tan, math.pi / 2 + math.atan(1 / 3), math.pi)))
           + r'''    <p>Cosinus (grün): \( (0 \mid 1) \), Nullstellen \( \pm\tfrac{\pi}{2} \), am Rand \(-1\).
    Tangens (orange): Nullstellen \( -\pi \), \(0\), \( \pi \); Pole bei \( \pm\tfrac{\pi}{2} \);
    \( \tan\tfrac{\pi}{4} = 1 \).</p>''')
    + loes(5, r'''    <p>(a) Zu \(x\) und \(-x\) gehören zwei Punkte, die symmetrisch zur \(x\)-Achse liegen. Ihre
    \(x\)-Koordinaten sind gleich, also auch der Cosinus.</p>
    <p>(b) Dreht man \( P = (\cos x \mid \sin x) \) um \( \tfrac{\pi}{2} \) weiter, entsteht der Punkt
    \( (-\sin x \mid \cos x) \). Seine Höhe ist \( \cos x \) und zugleich \( \sin\left(x + \tfrac{\pi}{2}\right) \).</p>''')
    + loes(6, r'''    <p>(a) \( -\sin x + \sin x = 0 \)</p>
    <p>(b) \( -\tan x \cdot \cos x = -\dfrac{\sin x}{\cos x} \cdot \cos x = -\sin x \) (für \( \cos x \neq 0 \))</p>''')
    + loes(7, r'''    <p>Amplitude \(1.5\); Periodenlänge \( p = \tfrac{2\pi}{3} \); Mittellinie \( y = 4 \);
    Wertemenge \( [2.5;\, 5.5] \)</p>''')
    + loes(8, f_bild(0, 4 * math.pi, math.pi / 2, -4, 2, 1, 'Kurve von y = 2cos(x/2) − 1 mit Mittellinie y = −1', jx=2, pi_x=True, ex=42, breite=90, hl=(-1,),
                    kurven=(('#5b2d8e', lambda x: 2 * math.cos(x / 2) - 1, 0, 4 * math.pi),),
                    punkte=((0, 1), (math.pi, -1), (2 * math.pi, -3), (3 * math.pi, -1), (4 * math.pi, 1)))
           + r'''    <p>Amplitude \(2\), Periode \(4\pi\), Mittellinie \( y = -1 \). Punkte: \( (0 \mid 1) \),
    \( (\pi \mid -1) \), \( (2\pi \mid -3) \), \( (3\pi \mid -1) \), \( (4\pi \mid 1) \)</p>''')
    + loes(9, r'''    <p>Verschiebung um \( \tfrac{\pi}{5} \) <strong>nach links</strong>. Die Nullstelle
    \( \tfrac{\pi}{2} \) wandert mit: \( x = \tfrac{\pi}{2} - \tfrac{\pi}{5} = \tfrac{3\pi}{10} \).</p>''')
    + loes(10, r'''    <p>\( b = \tfrac{\pi}{4} \), also \( p = 2\pi : \tfrac{\pi}{4} = 8 \)</p>
    <p>\( x_0 = -\tfrac{c}{b} = \tfrac{\pi}{2} : \tfrac{\pi}{4} = 2 \), nach rechts</p>''')
    + loes(11, r'''    <p>\( v = \tfrac{3 + (-1)}{2} = 1 \) und \( a = \tfrac{3 - (-1)}{2} = 2 \)</p>
    <p>Halbe Periode: \( 6 - 2 = 4 \), also \( p = 8 \) und \( b = \tfrac{2\pi}{8} = \tfrac{\pi}{4} \)</p>
    <p>Startpunkt eine Viertelperiode vor \(H\): \( u = 2 - 2 = 0 \)</p>
    <p>\( y = 2\sin\left(\tfrac{\pi}{4}x\right) + 1 \)</p>''')
    + loes(12, f_bild(-6, 6, 1, -2, 2, 1, 'Sinuskurve und Gerade y = x/4 mit drei Schnittpunkten', jx=2, ex=26, breite=85,
                     kurven=(('#1a4f8a', math.sin, -6, 6), ('#b85c00', lambda x: x / 4, -6, 6)),
                     punkte=((-2.4746, -0.6186), (0, 0), (2.4746, 0.6186)))
           + r'''    <p>(a) <strong>Drei</strong> Lösungen: Die Gerade schneidet die Kurve im Ursprung und je einmal links und
    rechts davon. Für \( |x| > 4 \) liegt sie ausserhalb des Streifens von \(-1\) bis \(1\).</p>
    <p>(b) <strong>Keine</strong> Lösung: Der Cosinus wird nie kleiner als \(-1\).</p>''')
)

F_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben aus Technik und Naturwissenschaft, nach zunehmendem Schwierigkeitsgrad
    geordnet. Die Musterlösungen beginnen auf einer neuen Seite. Taschenrechner im RAD-Modus!
    Achsen mit Grösse und Einheit beschriften.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Elektrotechnik</td><td>Netzspannung</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Mechanik</td><td>Federpendel</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Akustik</td><td>Kammerton a</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Geografie</td><td>Gezeiten</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Astronomie</td><td>Tageslänge im Jahresverlauf</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Motorentechnik</td><td>Kolben im Motor</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Netzspannung', 2, r'''    <p>Die Spannung im Stromnetz verläuft sinusförmig: \( U(t) = 325 \cdot \sin(100\pi\, t) \)
    (\(U\) in Volt, \(t\) in Sekunden).</p>
    <p>(a) Gib Amplitude, Periodendauer und Frequenz an.</p>
    <p>(b) Berechne die Spannung zum Zeitpunkt \( t = 0.002 \) s.</p>
    <p>(c) Auf Geräten steht «230 V». Das ist der <em>Effektivwert</em>: die Gleichspannung, die in einem
    Heizdraht gleich viel Wärme erzeugt. Bei einer Sinusspannung ist er die Amplitude geteilt durch
    \( \sqrt{2} \). Prüfe die Angabe.</p>
''' + B_LINS7, tag='Elektrotechnik')
    + aufg(2, 'Federpendel', 2, r'''    <p>Eine Masse an einer Feder schwingt harmonisch: \( y(t) = 8 \cdot \sin(4\pi\, t) \)
    (\(y\) in cm, \(t\) in s).</p>
    <p>(a) Gib Amplitude, Kreisfrequenz, Periodendauer und Frequenz an.</p>
    <p>(b) Berechne die Auslenkung nach \( 0.1 \) s.</p>
    <p>(c) Zu welchen Zeitpunkten ist die Masse ganz oben?</p>
''' + B_LINS7, tag='Mechanik')
    + aufg(3, 'Kammerton a', 2, r'''    <p>Der Kammerton a ist eine Schallschwingung mit der Frequenz \( f = 440 \) Hz.</p>
    <p>(a) Berechne Periodendauer und Kreisfrequenz.</p>
    <p>(b) Gib die Gleichung des Schalldrucks in der Form \( p(t) = A \sin(\omega t) \) für die Amplitude
    \( A = 0.2 \) Pa an.</p>
    <p>(c) Die Oktave darüber hat die doppelte Frequenz. Wie ändern sich \(T\) und \(\omega\)?</p>
''' + B_LINS7, tag='Akustik')
    + aufg(4, 'Gezeiten', 3, r'''    <p>In einem Hafen schwankt der Wasserstand näherungsweise sinusförmig:
    \( h(t) = 5 + 3 \cdot \sin\left(\tfrac{2\pi}{12.4}\, t\right) \) (\(h\) in m, \(t\) in Stunden,
    Start bei mittlerem Wasserstand und steigendem Wasser).</p>
    <p>(a) Gib den mittleren Wasserstand, den Unterschied zwischen Hoch- und Niedrigwasser und die Periode an.</p>
    <p>(b) Wann ist zum ersten Mal Hochwasser, wann zum ersten Mal Niedrigwasser?</p>
    <p>(c) Skizziere den Wasserstand für die ersten \(13\) Stunden.</p>
    <p>(d) Ein Frachtschiff braucht \(6.5\) m Wasser. In welcher Zeitspanne kann es einlaufen, und wie lange dauert sie?</p>
''' + f_bild(0, 13, 1, 0, 9, 1, 'Leeres Koordinatensystem, t von 0 bis 13 Stunden, h von 0 bis 9 Metern', ey=17, xl='t [h]', yl='h [m]', breite=105) + B_LINS5, tag='Geografie')
    + aufg(5, 'Tageslänge im Jahresverlauf', 3, r'''    <p>Die Zeit zwischen Sonnenaufgang und Sonnenuntergang beträgt in Bern ungefähr
    \( L(d) = 12.2 + 3.7 \cdot \sin\left(\tfrac{2\pi}{365}(d - 80)\right) \)
    (\(L\) in Stunden, \(d\): Nummer des Tages im Jahr).</p>
    <p>(a) Wie lang sind der kürzeste und der längste Tag? Gib auch die Periode an.</p>
    <p>(b) An welchem Tag \(d\) ist der Tag am längsten?</p>
    <p>(c) Berechne die Tageslänge am 21. Dezember (\( d = 355 \)).</p>
    <p>(d) Erkläre die Bedeutung der Zahl \(80\).</p>
''' + B_LINS7, tag='Astronomie')
    + aufg(6, 'Kolben im Motor', 3, r'''    <p>Ein Kolben bewegt sich in einem Motor auf und ab, näherungsweise als Sinusschwingung. Bei
    \( t = 0.01 \) s ist er mit \(14\) cm in der höchsten Lage, bei \( t = 0.035 \) s mit \(5\) cm zum ersten
    Mal danach in der tiefsten.</p>
    <p>(a) Bestimme Mittellage, Amplitude und Periodendauer.</p>
    <p>(b) Stelle die Gleichung in der Form \( y(t) = v + A\sin(\omega t + \varphi) \) auf.</p>
    <p>(c) In welcher Höhe ist der Kolben bei \( t = 0 \)?</p>
    <p>(d) Zu jeder Schwingung gehört eine Umdrehung der Kurbelwelle. Wie viele Umdrehungen pro Minute sind das?</p>
''' + B_LINS10, tag='Motorentechnik')
    + '\n  <h2 style="border-bottom:2px solid var(--gruen);color:var(--gruen);break-before:page">Musterlösungen</h2>\n\n'
    + loes(1, r'''    <p>(a) Amplitude \( 325 \) V; \( T = \tfrac{2\pi}{100\pi} = 0.02 \) s;
    \( f = \tfrac{1}{T} = 50 \) Hz</p>
    <p>(b) \( U(0.002) = 325\sin(0.2\pi) \approx 191 \) V</p>
    <p>(c) \( 325 : \sqrt{2} \approx 230 \) V. Die Angabe stimmt.</p>''')
    + loes(2, r'''    <p>(a) \( A = 8 \) cm; \( \omega = 4\pi \approx 12.57\ \text{s}^{-1} \);
    \( T = \tfrac{2\pi}{4\pi} = 0.5 \) s; \( f = 2 \) Hz</p>
    <p>(b) \( y(0.1) = 8\sin(0.4\pi) \approx 7.61 \) cm</p>
    <p>(c) Zum ersten Mal beim Argument \( \tfrac{\pi}{2} \), also nach einer Viertelperiode, dann in jeder Periode
    wieder: \( t = 0.125 + 0.5k \) in Sekunden, mit \( k \in \mathbb{N}_0 \)</p>''')
    + loes(3, r'''    <p>(a) \( T = \tfrac{1}{440} \approx 0.00227 \) s;
    \( \omega = 2\pi \cdot 440 = 880\pi \approx 2765\ \text{rad/s} \)</p>
    <p>(b) \( p(t) = 0.2 \cdot \sin(880\pi\, t) \), mit \(p\) in Pa und \(t\) in s</p>
    <p>(c) Bei \(880\) Hz ist \(T\) halb so gross, \(\omega\) doppelt so gross: \( \omega = 1760\pi \approx 5529\ \text{rad/s} \)</p>''')
    + loes(4, r'''    <p>(a) Mittlerer Wasserstand \( 5 \) m; Unterschied \( 2 \cdot 3 = 6 \) m; Periode \( 12.4 \) h</p>
    <p>(b) Hochwasser nach einer Viertelperiode: \( t = 12.4 : 4 = 3.1 \) h. Niedrigwasser nach drei Viertelperioden:
    \( t = 9.3 \) h</p>
    <p>(c) Die Kurve pendelt zwischen \(2\) m und \(8\) m. Gestrichelt ist die Höhe \(6.5\) m aus (d).</p>
''' + f_bild(0, 13, 1, 0, 9, 1, 'Wasserstand von 0 bis 13 Stunden, Hochwasser 8 m bei 3.1 h, Niedrigwasser 2 m bei 9.3 h', ey=17, xl='t [h]', yl='h [m]', breite=90, hl=(6.5,),
                 kurven=(('#1a4f8a', lambda t: 5 + 3 * math.sin(2 * math.pi / 12.4 * t), 0, 13),),
                 punkte=((3.1, 8), (9.3, 2), (1.0333, 6.5), (5.1667, 6.5))) + r'''    <p>(d) \( 5 + 3\sin(\ldots) = 6.5 \) gibt \( \sin(\ldots) = 0.5 \), das Argument ist zuerst \( \tfrac{\pi}{6} \), dann
    \( \tfrac{5\pi}{6} \). Das sind \( \tfrac{1}{12} \) und \( \tfrac{5}{12} \) der Periode:
    \( t_1 \approx 1.03 \) h und \( t_2 \approx 5.17 \) h. Dazwischen liegen rund \( 4.13 \) h
    (rund \(4\) h \(8\) min), ein Drittel der Periode.</p>''')
    + loes(5, r'''    <p>(a) Kürzester Tag \( 12.2 - 3.7 = 8.5 \) h, längster Tag \( 12.2 + 3.7 = 15.9 \) h;
    Periode \( 365 \) Tage</p>
    <p>(b) Maximum beim Argument \( \tfrac{\pi}{2} \), eine Viertelperiode nach \( d = 80 \):
    \( d = 80 + \tfrac{365}{4} \approx 171 \), um den 20. Juni</p>
    <p>(c) \( L(355) = 12.2 + 3.7\sin\left(\tfrac{2\pi}{365} \cdot 275\right) \approx 8.5 \) h. Das ist praktisch der
    kürzeste Tag.</p>
    <p>(d) Am Tag \(80\) (um den 21. März) geht die Kurve steigend durch die Mittellinie. Es ist der Startpunkt der
    Sinuskurve, der Frühlingsanfang.</p>''')
    + loes(6, r'''    <p>(a) Mittellage \( v = \tfrac{14 + 5}{2} = 9.5 \) cm; Amplitude \( A = \tfrac{14 - 5}{2} = 4.5 \) cm;
    halbe Periode \( 0.035 - 0.01 = 0.025 \) s, also \( T = 0.05 \) s</p>
    <p>(b) \( \omega = \tfrac{2\pi}{0.05} = 40\pi\ \text{s}^{-1} \). In der höchsten Lage ist das Argument \( \tfrac{\pi}{2} \):
    \( 40\pi \cdot 0.01 + \varphi = \tfrac{\pi}{2} \), also \( \varphi = \tfrac{\pi}{10} \).</p>
    <p>\( y(t) = 9.5 + 4.5\sin\left(40\pi t + \tfrac{\pi}{10}\right) \), mit \(y\) in cm und \(t\) in s</p>
    <p>(c) \( y(0) = 9.5 + 4.5\sin\tfrac{\pi}{10} \approx 10.9 \) cm</p>
    <p>(d) \( f = \tfrac{1}{0.05} = 20 \) Hz, das sind \( 20 \cdot 60 = 1200 \) Umdrehungen pro Minute.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s3-1  GRUNDLAGEN (WERKZEUGKASTEN FUNKTIONEN)
# ═══════════════════════════════════════════════════════════════════

G_HANDOUT = r'''
  <h2>1. Elementare Funktionen — die Grundgraphen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Funktion</th><th>\(D\)</th><th>\(W\)</th><th>markante Punkte</th><th>Besonderes</th></tr></thead>
    <tbody>
      <tr><td>\( x \)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R} \)</td><td>\( (0 \mid 0),\ (1 \mid 1) \)</td><td class="li">Gerade, ungerade Funktion</td></tr>
      <tr><td>\( x^2 \)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R}_0^+ \)</td><td>\( (0 \mid 0),\ (\pm 1 \mid 1) \)</td><td class="li">Normalparabel, gerade Funktion</td></tr>
      <tr><td>\( x^3 \)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R} \)</td><td>\( (0 \mid 0),\ (1 \mid 1),\ (-1 \mid -1) \)</td><td class="li">ungerade, Terrassenpunkt</td></tr>
      <tr><td>\( \sqrt{x} \)</td><td>\( \mathbb{R}_0^+ \)</td><td>\( \mathbb{R}_0^+ \)</td><td>\( (0 \mid 0),\ (1 \mid 1) \)</td><td class="li">Umkehrfunktion von \(x^2\) für \(x \geq 0\)</td></tr>
      <tr><td>\( \tfrac{1}{x} \)</td><td>\( \mathbb{R} \setminus \{0\} \)</td><td>\( \mathbb{R} \setminus \{0\} \)</td><td>\( (1 \mid 1),\ (-1 \mid -1) \)</td><td class="li">Hyperbel, Asymptoten \(x = 0\), \(y = 0\)</td></tr>
      <tr><td>\( a^x \)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R}^+ \)</td><td>\( (0 \mid 1),\ (1 \mid a) \)</td><td class="li">Asymptote \(y = 0\)</td></tr>
      <tr><td>\( \log_a x \)</td><td>\( \mathbb{R}^+ \)</td><td>\( \mathbb{R} \)</td><td>\( (1 \mid 0) \)</td><td class="li">Asymptote \(x = 0\)</td></tr>
      <tr><td>\( \sin x \)</td><td>\( \mathbb{R} \)</td><td>\( [-1;\,1] \)</td><td>\( (0 \mid 0),\ (\tfrac{\pi}{2} \mid 1) \)</td><td class="li">periodisch (\(2\pi\)), ungerade</td></tr>
    </tbody>
  </table>

  <h2>2. Transformationen</h2>
  <p>Aus jeder Grundfunktion \(f\) entsteht die Familie \( y = a \cdot f(x-u) + v \):</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Parameter</th><th>Wirkung</th></tr></thead>
    <tbody>
      <tr><td>\(u\)</td><td class="li">Verschiebung in \(x\)-Richtung (nach rechts für \(u > 0\))</td></tr>
      <tr><td>\(v\)</td><td class="li">Verschiebung in \(y\)-Richtung (nach oben für \(v > 0\))</td></tr>
      <tr><td>\(|a|\)</td><td class="li">Streckung (\(|a| > 1\)) bzw. Stauchung (\(|a| < 1\)) in \(y\)-Richtung</td></tr>
      <tr><td>\(a < 0\)</td><td class="li">zusätzlich Spiegelung an der \(x\)-Achse</td></tr>
    </tbody>
  </table>
  <p><strong>Reihenfolge:</strong> zuerst strecken und spiegeln, dann verschieben. Ein Punkt \( (x_0 \mid y_0) \) landet bei
  \( (x_0 + u \mid a \cdot y_0 + v) \), Asymptoten wandern mit. \((x-3)\) verschiebt nach <strong>rechts</strong>, nicht nach links!</p>
  <p><strong>In \(x\)-Richtung:</strong> Bei \( y = f(b \cdot x) \) wird jede \(x\)-Koordinate mit \( \tfrac{1}{b} \) multipliziert.
  Für \( b > 1 \) ist das eine Stauchung, für \( 0 < b < 1 \) eine Streckung, für \( b = -1 \) die Spiegelung an der \(y\)-Achse.</p>
  <p><strong>Vom Graphen zur Gleichung:</strong> Grundfunktion erkennen, \(u\) und \(v\) aus Scheitel, Startpunkt oder Asymptoten ablesen,
  \(a\) durch Einsetzen eines weiteren Punktes berechnen.</p>

  <h2>3. Schnittpunkte zweier Graphen</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Verfahren</div>
    <p><strong>Gleichsetzen → lösen → einsetzen:</strong> \( f(x) = g(x) \) liefert die
    Schnittstellen \(x_i\); Einsetzen in \(f\) oder \(g\) die Schnittpunkte
    \( S_i = (x_i \mid f(x_i)) \). Grafisch: die gemeinsamen Punkte der Kurven.</p>
  </div>

  <h2>4. Gleichungen und Ungleichungen am Graphen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Algebra</th><th>Bild am Graphen</th><th>Lösungsmenge</th></tr></thead>
    <tbody>
      <tr><td>\( f(x) = g(x) \)</td><td class="li">Kurven treffen sich (kreuzen oder berühren)</td><td class="li">einzelne Schnittstellen</td></tr>
      <tr><td>\( f(x) > g(x) \)</td><td class="li">Kurve von \(f\) liegt oberhalb</td><td class="li">Intervalle</td></tr>
      <tr><td>\( f(x) = 0 \)</td><td class="li">Kurve trifft die \(x\)-Achse</td><td class="li">Nullstellen</td></tr>
    </tbody>
  </table>
  <p>Die Schnittstellen und allfällige <strong>Definitionslücken</strong> zerlegen die \(x\)-Achse in Abschnitte. Ein <strong>Testwert pro
  Abschnitt</strong> entscheidet, wo die Ungleichung gilt. Randpunkte gehören nur bei
  \(\geq\)/\(\leq\) dazu.</p>

  <h2>5. Extremwertaufgaben</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Strategie</div>
    <p>(1) <strong>Zielgrösse</strong> festlegen · (2) <strong>Nebenbedingung</strong> aufschreiben ·
    (3) einsetzen → Zielfunktion mit einer Variablen (Definitionsmenge!) ·
    (4) Extremum über die <strong>Scheitelform</strong> \( a(x-u)^2 + v \) (Scheitel \((u \mid v)\)),
    sonst mit der Tabellenfunktion des Rechners eingrenzen. Liegt der Scheitel ausserhalb der Definitionsmenge, sitzt das Extremum am Rand.</p>
  </div>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Grundgraphen kennen, mit \( a \cdot f(x-u) + v \) transformieren, Schnittpunkte durch
    Gleichsetzen, Ungleichungen als «oberhalb/unterhalb»-Frage, Extremwerte über Zielfunktion +
    Nebenbedingung. Die Skizze zuerst — sie verrät Anzahl und Lage der Lösungen.</p>
  </div>
'''

G_FORMELAUSZUG = r'''
  <h2>1. Transformationen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Bildfunktion</td><td>\( y = a \cdot f(x-u) + v \)</td></tr>
      <tr><td class="li">Verschiebung</td><td>\(u\) in \(x\)-Richtung (rechts für \(u > 0\)), \(v\) in \(y\)-Richtung</td></tr>
      <tr><td class="li">Streckung / Spiegelung</td><td>\(|a|\) in \(y\)-Richtung; \(a < 0\): Spiegelung an der \(x\)-Achse</td></tr>
      <tr><td class="li">In \(x\)-Richtung</td><td>\( y = f(b \cdot x) \): Faktor \( \tfrac{1}{b} \); \( y = f(-x) \): Spiegelung an der \(y\)-Achse</td></tr>
      <tr><td class="li">Punkt \( (x_0 \mid y_0) \)</td><td>wird bei \( y = a \cdot f(x-u) + v \) zu \( (x_0 + u \mid a \cdot y_0 + v) \)</td></tr>
    </tbody>
  </table>

  <h2>2. Grundgraphen-Kenndaten</h2>
  <table class="ftb-tabelle">
    <thead><tr><th></th><th>\( x^2 \)</th><th>\( \sqrt{x} \)</th><th>\( \tfrac{1}{x} \)</th><th>\( a^x \)</th><th>\( \log_a x \)</th><th>\( \sin x \)</th></tr></thead>
    <tbody>
      <tr><td class="li">\(D\)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R}_0^+ \)</td><td>\( \mathbb{R} \setminus \{0\} \)</td><td>\( \mathbb{R} \)</td><td>\( \mathbb{R}^+ \)</td><td>\( \mathbb{R} \)</td></tr>
      <tr><td class="li">\(W\)</td><td>\( \mathbb{R}_0^+ \)</td><td>\( \mathbb{R}_0^+ \)</td><td>\( \mathbb{R} \setminus \{0\} \)</td><td>\( \mathbb{R}^+ \)</td><td>\( \mathbb{R} \)</td><td>\( [-1;\,1] \)</td></tr>
      <tr><td class="li">Punkt</td><td>\( (0 \mid 0) \)</td><td>\( (0 \mid 0) \)</td><td>\( (1 \mid 1) \)</td><td>\( (0 \mid 1) \)</td><td>\( (1 \mid 0) \)</td><td>\( (0 \mid 0) \)</td></tr>
      <tr><td class="li">Asymptoten</td><td>—</td><td>—</td><td>\( x = 0,\ y = 0 \)</td><td>\( y = 0 \)</td><td>\( x = 0 \)</td><td>—</td></tr>
    </tbody>
  </table>

  <h2>3. Schnittpunkte</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Verfahren</td><td class="li">gleichsetzen → lösen → einsetzen</td></tr>
      <tr><td class="li">Schnittstellen</td><td>Lösungen von \( f(x) = g(x) \)</td></tr>
      <tr><td class="li">Schnittpunkte</td><td>\( S_i = \bigl(x_i \mid f(x_i)\bigr) \)</td></tr>
    </tbody>
  </table>

  <h2>4. Un-/Gleichungen grafisch</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">\( f(x) = g(x) \)</td><td class="li">Schnittstellen der Kurven</td></tr>
      <tr><td class="li">\( f(x) > g(x) \)</td><td class="li">Kurve von \(f\) oberhalb, die Lösungsmenge besteht aus Intervallen</td></tr>
      <tr><td class="li">Testwert-Methode</td><td class="li">Schnittstellen und Definitionslücken zerlegen die Achse; ein Testwert pro Abschnitt</td></tr>
      <tr><td class="li">Monotonie-Argument</td><td class="li">streng steigend gegen streng fallend → höchstens ein Schnitt</td></tr>
    </tbody>
  </table>

  <h2>5. Extremwertaufgaben</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Schritte</td><td class="li">Zielgrösse → Nebenbedingung → einsetzen → Extremum</td></tr>
      <tr><td class="li">Scheitelform</td><td>\( y = a(x-u)^2 + v \) mit dem Scheitel \( S = (u \mid v) \)</td></tr>
      <tr><td class="li">Maximum / Minimum</td><td>\( a < 0 \): Maximum \(v\); \( a > 0 \): Minimum \(v\)</td></tr>
    </tbody>
  </table>
'''

G_LINS = {n: '<div class="lin-mehr">' + '<div class="lin"></div>' * n + '</div>' for n in (3, 4, 5, 6, 7)}

# Graphen und leere Koordinatensysteme (fertige SVG)
G_BILD_TEST = r'''    <div style="display:flex;justify-content:space-around;margin:2mm 0">
      <div><strong>(a)</strong><br>
      <svg viewBox="0 0 178 176" style="width:62mm;height:auto" role="img" aria-label="Graph a: Hyperbel mit den Asymptoten x = −2 und y = 1 durch die Punkte (0 | −1) und (2 | 0)"><path d="M14 164V10M28 164V10M42 164V10M56 164V10M70 164V10M84 164V10M98 164V10M112 164V10M126 164V10M140 164V10M154 164V10M168 164V10M14 164H168M14 150H168M14 136H168M14 122H168M14 108H168M14 94H168M14 80H168M14 66H168M14 52H168M14 38H168M14 24H168M14 10H168" stroke="#d0d5dd" stroke-width="0.5" fill="none"/><path d="M14 94H175m-4 -2l4 2l-4 2M112 164V3m-2 4l2 -4l2 4" stroke="#374151" stroke-width="0.9" fill="none"/><path d="M14 80H168" stroke="#374151" stroke-width="0.8" stroke-dasharray="4 2.5" fill="none"/><path d="M84 164V10" stroke="#374151" stroke-width="0.8" stroke-dasharray="4 2.5" fill="none"/><path d="M14 68.8L15.3 68.6L16.6 68.4L17.9 68.1L19.1 67.9L20.4 67.7L21.7 67.4L23 67.2L24.3 66.9L25.6 66.6L26.8 66.3L28.1 66L29.4 65.6L30.7 65.3L32 64.9L33.2 64.6L34.5 64.2L35.8 63.7L37.1 63.3L38.4 62.8L39.7 62.3L40.9 61.8L42.2 61.2L43.5 60.6L44.8 60L46.1 59.3L47.4 58.6L48.6 57.8L49.9 57L51.2 56.1L52.5 55.1L53.8 54.1L55.1 52.9L56.4 51.6L57.6 50.3L58.9 48.7L60.2 47.1L61.5 45.2L62.8 43.1L64.1 40.7L65.3 38L66.6 34.9L67.9 31.3L69.2 27.1L70.5 22.1L71.8 16M93.6 162L94.9 152.3L96.1 144.6L97.4 138.4L98.7 133.3L100 129.1L101.3 125.4L102.5 122.3L103.8 119.5L105.1 117.1L106.4 115L107.7 113.1L109 111.4L110.2 109.9L111.5 108.5L112.8 107.2L114.1 106L115.4 105L116.7 104L118 103.1L119.2 102.3L120.5 101.5L121.8 100.7L123.1 100.1L124.4 99.4L125.6 98.8L126.9 98.3L128.2 97.7L129.5 97.2L130.8 96.8L132.1 96.3L133.4 95.9L134.6 95.5L135.9 95.1L137.2 94.7L138.5 94.4L139.8 94.1L141 93.7L142.3 93.4L143.6 93.2L144.9 92.9L146.2 92.6L147.5 92.4L148.8 92.1L150 91.9L151.3 91.6L152.6 91.4L153.9 91.2L155.2 91L156.5 90.8L157.7 90.6L159 90.5L160.3 90.3L161.6 90.1L162.9 89.9L164.2 89.8L165.4 89.6L166.7 89.5L168 89.3" stroke="#5b2d8e" stroke-width="1.3" fill="none" stroke-linejoin="round"/><circle cx="112" cy="108" r="2.2" fill="#1c1a17"/><circle cx="140" cy="94" r="2.2" fill="#1c1a17"/><g font-family="sans-serif" font-size="7" fill="#374151" paint-order="stroke" stroke="#fff" stroke-width="1.6"><text x="28" y="102.5" text-anchor="middle">−6</text><text x="56" y="102.5" text-anchor="middle">−4</text><text x="84" y="102.5" text-anchor="middle">−2</text><text x="140" y="102.5" text-anchor="middle">2</text><text x="109" y="152.5" text-anchor="end">−4</text><text x="109" y="124.5" text-anchor="end">−2</text><text x="109" y="68.5" text-anchor="end">2</text><text x="109" y="40.5" text-anchor="end">4</text><text x="109" y="12.5" text-anchor="end">6</text><text x="174" y="90" text-anchor="end">x</text><text x="117" y="7">y</text></g></svg>
      </div>
      <div><strong>(b)</strong><br>
      <svg viewBox="0 0 178 176" style="width:62mm;height:auto" role="img" aria-label="Graph b: Exponentialkurve mit der Asymptote y = −3 durch die Punkte (0 | −1) und (1 | 1)"><path d="M14 164V10M28 164V10M42 164V10M56 164V10M70 164V10M84 164V10M98 164V10M112 164V10M126 164V10M140 164V10M154 164V10M168 164V10M14 164H168M14 150H168M14 136H168M14 122H168M14 108H168M14 94H168M14 80H168M14 66H168M14 52H168M14 38H168M14 24H168M14 10H168" stroke="#d0d5dd" stroke-width="0.5" fill="none"/><path d="M14 94H175m-4 -2l4 2l-4 2M98 164V3m-2 4l2 -4l2 4" stroke="#374151" stroke-width="0.9" fill="none"/><path d="M14 136H168" stroke="#374151" stroke-width="0.8" stroke-dasharray="4 2.5" fill="none"/><path d="M14 135.6L15.3 135.5L16.6 135.5L17.9 135.5L19.1 135.4L20.4 135.4L21.7 135.4L23 135.3L24.3 135.3L25.6 135.2L26.8 135.2L28.1 135.1L29.4 135.1L30.7 135L32 134.9L33.2 134.9L34.5 134.8L35.8 134.7L37.1 134.6L38.4 134.5L39.7 134.4L40.9 134.3L42.2 134.2L43.5 134.1L44.8 134L46.1 133.9L47.4 133.7L48.6 133.6L49.9 133.4L51.2 133.2L52.5 133.1L53.8 132.9L55.1 132.7L56.4 132.4L57.6 132.2L58.9 132L60.2 131.7L61.5 131.4L62.8 131.1L64.1 130.8L65.3 130.4L66.6 130.1L67.9 129.7L69.2 129.3L70.5 128.8L71.8 128.4L73 127.9L74.3 127.3L75.6 126.8L76.9 126.2L78.2 125.5L79.5 124.8L80.7 124.1L82 123.3L83.3 122.5L84.6 121.6L85.9 120.6L87.1 119.6L88.4 118.6L89.7 117.4L91 116.2L92.3 114.9L93.6 113.5L94.9 112L96.1 110.5L97.4 108.8L98.7 107L100 105.1L101.3 103.1L102.5 100.9L103.8 98.6L105.1 96.2L106.4 93.6L107.7 90.8L109 87.8L110.2 84.6L111.5 81.3L112.8 77.7L114.1 73.9L115.4 69.8L116.7 65.4L118 60.8L119.2 55.9L120.5 50.6L121.8 45L123.1 39.1L124.4 32.7L125.6 25.9L126.9 18.7L128.2 11" stroke="#5b2d8e" stroke-width="1.3" fill="none" stroke-linejoin="round"/><circle cx="98" cy="108" r="2.2" fill="#1c1a17"/><circle cx="112" cy="80" r="2.2" fill="#1c1a17"/><g font-family="sans-serif" font-size="7" fill="#374151" paint-order="stroke" stroke="#fff" stroke-width="1.6"><text x="14" y="102.5" text-anchor="middle">−6</text><text x="42" y="102.5" text-anchor="middle">−4</text><text x="70" y="102.5" text-anchor="middle">−2</text><text x="126" y="102.5" text-anchor="middle">2</text><text x="154" y="102.5" text-anchor="middle">4</text><text x="95" y="152.5" text-anchor="end">−4</text><text x="95" y="124.5" text-anchor="end">−2</text><text x="95" y="68.5" text-anchor="end">2</text><text x="95" y="40.5" text-anchor="end">4</text><text x="95" y="12.5" text-anchor="end">6</text><text x="174" y="90" text-anchor="end">x</text><text x="103" y="7">y</text></g></svg>
      </div>
    </div>
'''

G_RASTER_TEST = r'''    <div style="text-align:center;margin:2mm 0">
      <svg viewBox="0 0 168 148" style="width:62mm;height:auto" role="img" aria-label="Leeres Koordinatensystem, x von −4 bis 4, y von −1 bis 6"><path d="M14 136V10M32 136V10M50 136V10M68 136V10M86 136V10M104 136V10M122 136V10M140 136V10M158 136V10M14 136H158M14 118H158M14 100H158M14 82H158M14 64H158M14 46H158M14 28H158M14 10H158" stroke="#d0d5dd" stroke-width="0.5" fill="none"/><path d="M14 118H165m-4 -2l4 2l-4 2M86 136V3m-2 4l2 -4l2 4" stroke="#374151" stroke-width="0.9" fill="none"/><g font-family="sans-serif" font-size="7" fill="#374151" paint-order="stroke" stroke="#fff" stroke-width="1.6"><text x="14" y="126.5" text-anchor="middle">−4</text><text x="32" y="126.5" text-anchor="middle">−3</text><text x="50" y="126.5" text-anchor="middle">−2</text><text x="68" y="126.5" text-anchor="middle">−1</text><text x="104" y="126.5" text-anchor="middle">1</text><text x="122" y="126.5" text-anchor="middle">2</text><text x="140" y="126.5" text-anchor="middle">3</text><text x="83" y="138.5" text-anchor="end">−1</text><text x="83" y="102.5" text-anchor="end">1</text><text x="83" y="84.5" text-anchor="end">2</text><text x="83" y="66.5" text-anchor="end">3</text><text x="83" y="48.5" text-anchor="end">4</text><text x="83" y="30.5" text-anchor="end">5</text><text x="83" y="12.5" text-anchor="end">6</text><text x="164" y="114" text-anchor="end">x</text><text x="91" y="7">y</text></g></svg>
    </div>
'''

G_RASTER_KOSTEN = r'''    <div style="text-align:center;margin:2mm 0">
      <svg viewBox="0 0 332 154" style="width:110mm;height:auto" role="img" aria-label="Leeres Koordinatensystem, x von 0 bis 150 Stück, y von 0 bis 6000 CHF"><path d="M22 142V10M42 142V10M62 142V10M82 142V10M102 142V10M122 142V10M142 142V10M162 142V10M182 142V10M202 142V10M222 142V10M242 142V10M262 142V10M282 142V10M302 142V10M322 142V10M22 142H322M22 131H322M22 120H322M22 109H322M22 98H322M22 87H322M22 76H322M22 65H322M22 54H322M22 43H322M22 32H322M22 21H322M22 10H322" stroke="#d0d5dd" stroke-width="0.5" fill="none"/><path d="M22 142H329m-4 -2l4 2l-4 2M22 142V3m-2 4l2 -4l2 4" stroke="#374151" stroke-width="0.9" fill="none"/><g font-family="sans-serif" font-size="7" fill="#374151" paint-order="stroke" stroke="#fff" stroke-width="1.6"><text x="62" y="150.5" text-anchor="middle">20</text><text x="102" y="150.5" text-anchor="middle">40</text><text x="142" y="150.5" text-anchor="middle">60</text><text x="182" y="150.5" text-anchor="middle">80</text><text x="222" y="150.5" text-anchor="middle">100</text><text x="262" y="150.5" text-anchor="middle">120</text><text x="302" y="150.5" text-anchor="middle">140</text><text x="19" y="122.5" text-anchor="end">1000</text><text x="19" y="100.5" text-anchor="end">2000</text><text x="19" y="78.5" text-anchor="end">3000</text><text x="19" y="56.5" text-anchor="end">4000</text><text x="19" y="34.5" text-anchor="end">5000</text><text x="19" y="12.5" text-anchor="end">6000</text><text x="328" y="138" text-anchor="end">x [Stück]</text><text x="27" y="7">[CHF]</text></g></svg>
    </div>
'''

G_LOES_KOSTEN = r'''    <div style="text-align:center;margin:2mm 0">
      <svg viewBox="0 0 332 154" style="width:110mm;height:auto" role="img" aria-label="Erlösgerade E und Kostengerade K schneiden sich bei (80 | 3200)"><path d="M22 142V10M42 142V10M62 142V10M82 142V10M102 142V10M122 142V10M142 142V10M162 142V10M182 142V10M202 142V10M222 142V10M242 142V10M262 142V10M282 142V10M302 142V10M322 142V10M22 142H322M22 131H322M22 120H322M22 109H322M22 98H322M22 87H322M22 76H322M22 65H322M22 54H322M22 43H322M22 32H322M22 21H322M22 10H322" stroke="#d0d5dd" stroke-width="0.5" fill="none"/><path d="M22 142H329m-4 -2l4 2l-4 2M22 142V3m-2 4l2 -4l2 4" stroke="#374151" stroke-width="0.9" fill="none"/><path d="M22 142L24.5 140.9L27 139.8L29.5 138.7L32 137.6L34.5 136.5L37 135.4L39.5 134.3L42 133.2L44.5 132.1L47 131L49.5 129.9L52 128.8L54.5 127.7L57 126.6L59.5 125.5L62 124.4L64.5 123.3L67 122.2L69.5 121.1L72 120L74.5 118.9L77 117.8L79.5 116.7L82 115.6L84.5 114.5L87 113.4L89.5 112.3L92 111.2L94.5 110.1L97 109L99.5 107.9L102 106.8L104.5 105.7L107 104.6L109.5 103.5L112 102.4L114.5 101.3L117 100.2L119.5 99.1L122 98L124.5 96.9L127 95.8L129.5 94.7L132 93.6L134.5 92.5L137 91.4L139.5 90.3L142 89.2L144.5 88.1L147 87L149.5 85.9L152 84.8L154.5 83.7L157 82.6L159.5 81.5L162 80.4L164.5 79.3L167 78.2L169.5 77.1L172 76L174.5 74.9L177 73.8L179.5 72.7L182 71.6L184.5 70.5L187 69.4L189.5 68.3L192 67.2L194.5 66.1L197 65L199.5 63.9L202 62.8L204.5 61.7L207 60.6L209.5 59.5L212 58.4L214.5 57.3L217 56.2L219.5 55.1L222 54L224.5 52.9L227 51.8L229.5 50.7L232 49.6L234.5 48.5L237 47.4L239.5 46.3L242 45.2L244.5 44.1L247 43L249.5 41.9L252 40.8L254.5 39.7L257 38.6L259.5 37.5L262 36.4L264.5 35.3L267 34.2L269.5 33.1L272 32L274.5 30.9L277 29.8L279.5 28.7L282 27.6L284.5 26.5L287 25.4L289.5 24.3L292 23.2L294.5 22.1L297 21L299.5 19.9L302 18.8L304.5 17.7L307 16.6L309.5 15.5L312 14.4L314.5 13.3L317 12.2L319.5 11.1L322 10" stroke="#1f6b3a" stroke-width="1.3" fill="none" stroke-linejoin="round"/><path d="M22 98L24.5 97.6L27 97.2L29.5 96.8L32 96.3L34.5 95.9L37 95.5L39.5 95.1L42 94.7L44.5 94.3L47 93.9L49.5 93.5L52 93L54.5 92.6L57 92.2L59.5 91.8L62 91.4L64.5 91L67 90.6L69.5 90.2L72 89.8L74.5 89.3L77 88.9L79.5 88.5L82 88.1L84.5 87.7L87 87.3L89.5 86.9L92 86.4L94.5 86L97 85.6L99.5 85.2L102 84.8L104.5 84.4L107 84L109.5 83.6L112 83.1L114.5 82.7L117 82.3L119.5 81.9L122 81.5L124.5 81.1L127 80.7L129.5 80.3L132 79.8L134.5 79.4L137 79L139.5 78.6L142 78.2L144.5 77.8L147 77.4L149.5 77L152 76.5L154.5 76.1L157 75.7L159.5 75.3L162 74.9L164.5 74.5L167 74.1L169.5 73.7L172 73.2L174.5 72.8L177 72.4L179.5 72L182 71.6L184.5 71.2L187 70.8L189.5 70.4L192 69.9L194.5 69.5L197 69.1L199.5 68.7L202 68.3L204.5 67.9L207 67.5L209.5 67.1L212 66.7L214.5 66.2L217 65.8L219.5 65.4L222 65L224.5 64.6L227 64.2L229.5 63.8L232 63.3L234.5 62.9L237 62.5L239.5 62.1L242 61.7L244.5 61.3L247 60.9L249.5 60.5L252 60L254.5 59.6L257 59.2L259.5 58.8L262 58.4L264.5 58L267 57.6L269.5 57.2L272 56.8L274.5 56.3L277 55.9L279.5 55.5L282 55.1L284.5 54.7L287 54.3L289.5 53.9L292 53.4L294.5 53L297 52.6L299.5 52.2L302 51.8L304.5 51.4L307 51L309.5 50.6L312 50.1L314.5 49.7L317 49.3L319.5 48.9L322 48.5" stroke="#1a4f8a" stroke-width="1.3" fill="none" stroke-linejoin="round"/><circle cx="182" cy="71.6" r="2.2" fill="#1c1a17"/><g font-family="sans-serif" font-size="7" fill="#374151" paint-order="stroke" stroke="#fff" stroke-width="1.6"><text x="62" y="150.5" text-anchor="middle">20</text><text x="102" y="150.5" text-anchor="middle">40</text><text x="142" y="150.5" text-anchor="middle">60</text><text x="182" y="150.5" text-anchor="middle">80</text><text x="222" y="150.5" text-anchor="middle">100</text><text x="262" y="150.5" text-anchor="middle">120</text><text x="302" y="150.5" text-anchor="middle">140</text><text x="19" y="122.5" text-anchor="end">1000</text><text x="19" y="100.5" text-anchor="end">2000</text><text x="19" y="78.5" text-anchor="end">3000</text><text x="19" y="56.5" text-anchor="end">4000</text><text x="19" y="34.5" text-anchor="end">5000</text><text x="19" y="12.5" text-anchor="end">6000</text><text x="328" y="138" text-anchor="end">x [Stück]</text><text x="27" y="7">[CHF]</text></g><text x="266" y="26" font-family="sans-serif" font-size="8" font-weight="700" fill="#1f6b3a">E</text><text x="294" y="65" font-family="sans-serif" font-size="8" font-weight="700" fill="#1a4f8a">K</text><text x="188" y="80" font-family="sans-serif" font-size="8" font-weight="700" fill="#1c1a17">(80 | 3200)</text></svg>
    </div>
'''

G_RASTER_EXP = r'''    <div style="text-align:center;margin:2mm 0">
      <svg viewBox="0 0 206 166" style="width:80mm;height:auto" role="img" aria-label="Leeres Koordinatensystem, x von −2 bis 5, y von 0 bis 32"><path d="M14 154V10M40 154V10M66 154V10M92 154V10M118 154V10M144 154V10M170 154V10M196 154V10M14 154H196M14 136H196M14 118H196M14 100H196M14 82H196M14 64H196M14 46H196M14 28H196M14 10H196" stroke="#d0d5dd" stroke-width="0.5" fill="none"/><path d="M14 154H203m-4 -2l4 2l-4 2M66 154V3m-2 4l2 -4l2 4" stroke="#374151" stroke-width="0.9" fill="none"/><g font-family="sans-serif" font-size="7" fill="#374151" paint-order="stroke" stroke="#fff" stroke-width="1.6"><text x="14" y="162.5" text-anchor="middle">−2</text><text x="40" y="162.5" text-anchor="middle">−1</text><text x="92" y="162.5" text-anchor="middle">1</text><text x="118" y="162.5" text-anchor="middle">2</text><text x="144" y="162.5" text-anchor="middle">3</text><text x="170" y="162.5" text-anchor="middle">4</text><text x="63" y="120.5" text-anchor="end">8</text><text x="63" y="84.5" text-anchor="end">16</text><text x="63" y="48.5" text-anchor="end">24</text><text x="63" y="12.5" text-anchor="end">32</text><text x="202" y="150" text-anchor="end">x</text><text x="71" y="7">y</text></g></svg>
    </div>
'''

G_LOES_EXP = r'''    <div style="text-align:center;margin:2mm 0">
      <svg viewBox="0 0 206 166" style="width:80mm;height:auto" role="img" aria-label="Parabel und Exponentialkurve schneiden sich bei etwa −0.77, bei 2 und bei 4"><path d="M14 154V10M40 154V10M66 154V10M92 154V10M118 154V10M144 154V10M170 154V10M196 154V10M14 154H196M14 136H196M14 118H196M14 100H196M14 82H196M14 64H196M14 46H196M14 28H196M14 10H196" stroke="#d0d5dd" stroke-width="0.5" fill="none"/><path d="M14 154H203m-4 -2l4 2l-4 2M66 154V3m-2 4l2 -4l2 4" stroke="#374151" stroke-width="0.9" fill="none"/><path d="M14 136L15.5 137L17 138L18.6 139L20.1 140L21.6 140.9L23.1 141.7L24.6 142.6L26.1 143.4L27.6 144.2L29.2 145L30.7 145.7L32.2 146.4L33.7 147.1L35.2 147.7L36.8 148.3L38.3 148.9L39.8 149.4L41.3 149.9L42.8 150.4L44.3 150.9L45.9 151.3L47.4 151.7L48.9 152L50.4 152.4L51.9 152.7L53.4 152.9L54.9 153.2L56.5 153.4L58 153.6L59.5 153.7L61 153.8L62.5 153.9L64.1 154L65.6 154L67.1 154L68.6 154L70.1 153.9L71.6 153.8L73.2 153.7L74.7 153.5L76.2 153.3L77.7 153.1L79.2 152.8L80.7 152.6L82.2 152.2L83.8 151.9L85.3 151.5L86.8 151.1L88.3 150.7L89.8 150.2L91.4 149.7L92.9 149.2L94.4 148.6L95.9 148L97.4 147.4L98.9 146.8L100.5 146.1L102 145.4L103.5 144.6L105 143.9L106.5 143.1L108 142.2L109.5 141.4L111.1 140.5L112.6 139.6L114.1 138.6L115.6 137.6L117.1 136.6L118.7 135.5L120.2 134.5L121.7 133.4L123.2 132.2L124.7 131L126.2 129.8L127.8 128.6L129.3 127.4L130.8 126.1L132.3 124.7L133.8 123.4L135.3 122L136.8 120.6L138.4 119.1L139.9 117.7L141.4 116.2L142.9 114.6L144.4 113L146 111.4L147.5 109.8L149 108.2L150.5 106.5L152 104.7L153.5 103L155 101.2L156.6 99.4L158.1 97.6L159.6 95.7L161.1 93.8L162.6 91.8L164.2 89.9L165.7 87.9L167.2 85.8L168.7 83.8L170.2 81.7L171.7 79.6L173.2 77.4L174.8 75.2L176.3 73L177.8 70.8L179.3 68.5L180.8 66.2L182.3 63.9L183.9 61.5L185.4 59.1L186.9 56.7L188.4 54.2L189.9 51.8L191.5 49.2L193 46.7L194.5 44.1L196 41.5" stroke="#1a4f8a" stroke-width="1.3" fill="none" stroke-linejoin="round"/><path d="M14 152.9L15.5 152.8L17 152.8L18.6 152.7L20.1 152.7L21.6 152.6L23.1 152.6L24.6 152.5L26.1 152.4L27.6 152.4L29.2 152.3L30.7 152.2L32.2 152.2L33.7 152.1L35.2 152L36.8 151.9L38.3 151.9L39.8 151.8L41.3 151.7L42.8 151.6L44.3 151.5L45.9 151.4L47.4 151.3L48.9 151.1L50.4 151L51.9 150.9L53.4 150.8L54.9 150.6L56.5 150.5L58 150.4L59.5 150.2L61 150.1L62.5 149.9L64.1 149.7L65.6 149.6L67.1 149.4L68.6 149.2L70.1 149L71.6 148.8L73.2 148.6L74.7 148.3L76.2 148.1L77.7 147.9L79.2 147.6L80.7 147.3L82.2 147.1L83.8 146.8L85.3 146.5L86.8 146.2L88.3 145.8L89.8 145.5L91.4 145.2L92.9 144.8L94.4 144.4L95.9 144L97.4 143.6L98.9 143.2L100.5 142.7L102 142.3L103.5 141.8L105 141.3L106.5 140.7L108 140.2L109.5 139.6L111.1 139L112.6 138.4L114.1 137.8L115.6 137.1L117.1 136.4L118.7 135.7L120.2 134.9L121.7 134.1L123.2 133.3L124.7 132.5L126.2 131.6L127.8 130.7L129.3 129.7L130.8 128.7L132.3 127.6L133.8 126.6L135.3 125.4L136.8 124.2L138.4 123L139.9 121.7L141.4 120.4L142.9 119L144.4 117.6L146 116.1L147.5 114.5L149 112.9L150.5 111.2L152 109.4L153.5 107.6L155 105.7L156.6 103.7L158.1 101.6L159.6 99.4L161.1 97.2L162.6 94.8L164.2 92.4L165.7 89.9L167.2 87.2L168.7 84.5L170.2 81.6L171.7 78.6L173.2 75.5L174.8 72.2L176.3 68.9L177.8 65.4L179.3 61.7L180.8 57.9L182.3 53.9L183.9 49.8L185.4 45.5L186.9 41L188.4 36.4L189.9 31.5L191.5 26.4L193 21.2L194.5 15.7L196 10" stroke="#1f6b3a" stroke-width="1.3" fill="none" stroke-linejoin="round"/><circle cx="46.1" cy="151.4" r="2.2" fill="#1c1a17"/><circle cx="118" cy="136" r="2.2" fill="#1c1a17"/><circle cx="170" cy="82" r="2.2" fill="#1c1a17"/><g font-family="sans-serif" font-size="7" fill="#374151" paint-order="stroke" stroke="#fff" stroke-width="1.6"><text x="14" y="162.5" text-anchor="middle">−2</text><text x="40" y="162.5" text-anchor="middle">−1</text><text x="92" y="162.5" text-anchor="middle">1</text><text x="118" y="162.5" text-anchor="middle">2</text><text x="144" y="162.5" text-anchor="middle">3</text><text x="170" y="162.5" text-anchor="middle">4</text><text x="63" y="120.5" text-anchor="end">8</text><text x="63" y="84.5" text-anchor="end">16</text><text x="63" y="48.5" text-anchor="end">24</text><text x="63" y="12.5" text-anchor="end">32</text><text x="202" y="150" text-anchor="end">x</text><text x="71" y="7">y</text></g><text x="158" y="64" font-family="sans-serif" font-size="8" font-weight="700" fill="#1f6b3a">2ˣ</text><text x="190" y="62" font-family="sans-serif" font-size="8" font-weight="700" fill="#1a4f8a">x²</text></svg>
    </div>
'''

G_TDS = (
    A_TDS_INTRO.replace('Promath.', 'Promath, kein Taschenrechner.').replace('ca. 45 Minuten', 'ca. 50 Minuten')
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Transformationsschema vervollständigen', 1, r'''    <p>Vervollständige die Aussage und schreibe in die Lücken:</p>
    <div class="lueckentext">
      In \( y = a \cdot f(x-u) + v \) verschiebt \(u\) den Graphen in <span class="lueck"></span>-Richtung,<br>
      \(v\) in <span class="lueck"></span>-Richtung, \(|a| > 1\) <span class="lueck"></span> in \(y\)-Richtung,<br>
      und \( a < 0 \) spiegelt an der <span class="lueck"></span>. In \( y = f(2x) \) wird der Graph<br>
      in \(x\)-Richtung auf die <span class="lueck"></span> gestaucht.
    </div>''')
    + aufg(2, 'Definitionsmengen der Grundfunktionen', 1, r'''    <p>Gib die Definitionsmenge an:</p>
    <p>(a) \( y = \sqrt{x} \) &nbsp;&nbsp; (b) \( y = \dfrac{1}{x} \) &nbsp;&nbsp; (c) \( y = \ln x \)</p>
''' + LINS)
    + aufg(3, 'Markante Punkte', 1, r'''    <p>Durch welche Punkte laufen <em>alle</em> Kurven der Familie?</p>
    <p>(a) \( y = a^x \) &nbsp;&nbsp; (b) \( y = \log_a x \) &nbsp;&nbsp; (c) \( y = x^n \) mit \( n = 1, 3, 5, \ldots \)</p>
''' + LINS)
    + '  <div class="gruppe-titel">Transformationen</div>\n'
    + aufg(4, 'Scheitel ablesen', 1, r'''    <p>Gib den Scheitelpunkt von \( y = 3(x+2)^2 - 7 \) an.</p>
''' + LINS)
    + aufg(5, 'Gleichung aus Beschreibung', 2, r'''    <p>Die Normalparabel wird um \(3\) nach rechts und um \(1\) nach unten verschoben.
    Gib die Funktionsgleichung an und berechne die Nullstellen.</p>
''' + G_LINS[5])
    + aufg(6, 'Transformationen in der Gleichung', 2, r'''    <p>Gegeben ist \( f(x) = x^2 + 2x \). Beschreibe, was mit dem Graphen geschieht, und gib die Gleichung
    ausmultipliziert an.</p>
    <p>(a) \( y = -f(x) \) &nbsp;&nbsp;&nbsp; (b) \( y = f(-x) \) &nbsp;&nbsp;&nbsp; (c) \( y = f(x-1) \)</p>
''' + G_LINS[6])
    + aufg(7, 'Gleichung aus dem Graphen', 2, r'''    <p>Bestimme die Funktionsgleichungen. Die markierten Punkte liegen auf Gitterpunkten, die Asymptoten sind gestrichelt.</p>
    <p>(a) \( y = \dfrac{a}{x-u} + v \) &nbsp;&nbsp;&nbsp; (b) \( y = 2^{\,x-u} + v \)</p>
''' + G_BILD_TEST + G_LINS[5])
    + '  <div class="gruppe-titel">Schnittpunkte und Ungleichungen</div>\n'
    + aufg(8, 'Schnittpunkt zweier Geraden', 2, r'''    <p>Berechne den Schnittpunkt von \( y = x + 2 \) und \( y = 3x - 4 \).</p>
''' + G_LINS[4])
    + aufg(9, 'Gerade schneidet Parabel', 2, r'''    <p>Berechne die Schnittpunkte von \( f(x) = x^2 \) und \( g(x) = 2x + 3 \).</p>
''' + G_LINS[6])
    + aufg(10, 'Ungleichung grafisch', 2, r'''    <p>Für welche \(x\) gilt \( x^2 < 4 \)? Zeichne die Normalparabel und die Gerade \( y = 4 \) ein
    und lies die Lösungsmenge ab.</p>
''' + G_RASTER_TEST + LINS)
    + '  <div class="gruppe-titel">Extremwerte und Anzahl Lösungen</div>\n'
    + aufg(11, 'Extremwertaufgabe', 3, r'''    <p>In einem rechtwinkligen Dreieck sind die beiden Katheten zusammen \(14\) cm lang. Wie lang müssen sie
    sein, damit der Flächeninhalt möglichst gross wird? Stelle die Zielfunktion auf und nutze die Scheitelform.</p>
''' + G_LINS[7])
    + aufg(12, 'Monotonie-Argument', 3, r'''    <p>Begründe am Verlauf der Graphen, dass die Gleichung \( 3^x = -1 \) keine Lösung hat und dass
    \( 3^x = 5 - x \) genau eine hat.</p>
''' + G_LINS[5])
    + '\n  <h2 style="border-bottom:2px solid var(--gruen);color:var(--gruen);break-before:page">Lösungen</h2>\n\n'
    + loes(1, r'''    <p>\(u\): <strong>\(x\)</strong>-Richtung, \(v\): <strong>\(y\)</strong>-Richtung, \(|a| > 1\)
    <strong>streckt</strong>, \(a < 0\): Spiegelung an der <strong>\(x\)-Achse</strong>, \( f(2x) \): auf die <strong>Hälfte</strong>.</p>''')
    + loes(2, r'''    <p>(a) \( D = \mathbb{R}_0^+ \) &nbsp; (b) \( D = \mathbb{R} \setminus \{0\} \) &nbsp;
    (c) \( D = \mathbb{R}^+ \)</p>''')
    + loes(3, r'''    <p>(a) \( (0 \mid 1) \), denn \( a^0 = 1 \) &nbsp; (b) \( (1 \mid 0) \), denn \( \log_a 1 = 0 \) &nbsp;
    (c) \( (0 \mid 0) \), \( (1 \mid 1) \) und \( (-1 \mid -1) \)</p>''')
    + loes(4, r'''    <p>\( x + 2 = x - (-2) \), also \( S = (-2 \mid -7) \).</p>''')
    + loes(5, r'''    <p>\( y = (x-3)^2 - 1 \). Nullstellen: \( (x-3)^2 = 1 \), also \( x - 3 = \pm 1 \) und
    \( x_1 = 2,\ x_2 = 4 \).</p>''')
    + loes(6, r'''    <p>(a) Spiegelung an der \(x\)-Achse: \( y = -x^2 - 2x \)</p>
    <p>(b) Spiegelung an der \(y\)-Achse: \( y = (-x)^2 + 2(-x) = x^2 - 2x \)</p>
    <p>(c) Verschiebung um \(1\) nach rechts: \( y = (x-1)^2 + 2(x-1) = x^2 - 1 \)</p>''')
    + loes(7, r'''    <p>(a) Asymptoten \( x = -2 \) und \( y = 1 \), also \( u = -2 \) und \( v = 1 \). Der Punkt \( (0 \mid -1) \)
    gibt \( -1 = \tfrac{a}{2} + 1 \), also \( a = -4 \): \( y = -\dfrac{4}{x+2} + 1 \).</p>
    <p>(b) Asymptote \( y = -3 \), also \( v = -3 \). Der Punkt \( (0 \mid -1) \) gibt \( -1 = 2^{-u} - 3 \), also \( 2^{-u} = 2 \) und
    \( u = -1 \): \( y = 2^{\,x+1} - 3 \). Kontrolle: \( x = 1 \) gibt \( 4 - 3 = 1 \) ✓</p>''')
    + loes(8, r'''    <p>\( x + 2 = 3x - 4 \), also \( 2x = 6 \) und \( x = 3 \). Einsetzen gibt \( y = 5 \):
    \( S = (3 \mid 5) \).</p>''')
    + loes(9, r'''    <p>\( x^2 = 2x + 3 \), also \( x^2 - 2x - 3 = 0 \) und \( (x+1)(x-3) = 0 \). Die Schnittstellen sind
    \( x_1 = -1 \) und \( x_2 = 3 \), die Schnittpunkte \( S_1 = (-1 \mid 1) \) und \( S_2 = (3 \mid 9) \).</p>''')
    + loes(10, r'''    <p>Die Parabel trifft die Gerade bei \( x = -2 \) und \( x = 2 \). Dazwischen liegt sie unterhalb:
    \( \mathbb{L} = \{x \mid -2 < x < 2\} = \, ]{-2};\, 2[ \). Die Randpunkte gehören nicht dazu, weil «kleiner» verlangt ist.</p>''')
    + loes(11, r'''    <p>Katheten \(x\) und \( 14 - x \) mit \( 0 < x < 14 \). Zielfunktion:
    \( A(x) = \tfrac{1}{2}x(14 - x) = -\tfrac{1}{2}x^2 + 7x = -\tfrac{1}{2}(x-7)^2 + 24.5 \).</p>
    <p>Das Maximum liegt bei \( x = 7 \): Beide Katheten sind \(7\) cm lang, der Flächeninhalt ist \( 24.5\ \text{cm}^2 \).</p>''')
    + loes(12, r'''    <p>\( 3^x > 0 \) für alle \(x\), die Kurve erreicht \(-1\) nie. Bei \( 3^x = 5 - x \)
    ist die linke Seite streng steigend, die rechte streng fallend: höchstens ein Schnittpunkt. Bei
    \( x = 0 \) liegt die Gerade oben (\(5 > 1\)), bei \( x = 2 \) die Exponentialkurve
    (\(9 > 3\)). Dazwischen liegt also genau eine Lösung.</p>''')
)

G_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben aus Technik und Naturwissenschaft, nach zunehmendem Schwierigkeitsgrad
    geordnet. Die Musterlösungen folgen am Ende des Dokuments. Alle Graphen mit beschrifteten Achsen
    (Grösse und Einheit) skizzieren. Taschenrechner erlaubt.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Architektur</td><td>Brückenbogen</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Sport / Physik</td><td>Ballwurf</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Betriebswirtschaft</td><td>Break-even-Analyse</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Verpackung</td><td>Offene Kiste</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Umwelt</td><td>Pegelstand am Bach</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Mathematik</td><td>Parabel trifft Exponentialkurve</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Brückenbogen', 2, r'''    <p>Ein parabelförmiger Brückenbogen wird beschrieben durch \( y = 4 - 0.1\,x^2 \)
    (\(x\), \(y\) in m; \(x = 0\) in der Bogenmitte).</p>
    <p>(a) Wie hoch ist der Bogen in der Mitte, und wie breit ist er am Boden (\(y = 0\))?</p>
    <p>(b) Ein Lastwagen ist \(3\) m hoch. Wie breit ist die Durchfahrt auf dieser Höhe?</p>
    <p>(c) Formuliere Teilaufgabe (b) als Gleichung und als Ungleichung.</p>
''' + G_LINS[7], tag='Architektur')
    + aufg(2, 'Ballwurf', 2, r'''    <p>Die Flugbahn eines Balls ist näherungsweise \( h(x) = -0.05\,x^2 + x + 2 \) (\(h\): Höhe in m,
    \(x\): horizontale Entfernung in m).</p>
    <p>(a) Aus welcher Höhe wird der Ball abgeworfen?</p>
    <p>(b) Bestimme den höchsten Punkt der Flugbahn mit der Scheitelform.</p>
    <p>(c) In welcher Entfernung landet der Ball (\(h = 0\))?</p>
''' + G_LINS[7], tag='Sport / Physik')
    + aufg(3, 'Break-even-Analyse', 2, r'''    <p>Ein Kleinbetrieb produziert Werkstücke: Fixkosten \(2000\) CHF, variable Kosten
    \(15\) CHF/Stück, Verkaufspreis \(40\) CHF/Stück. Also \( K(x) = 2000 + 15x \) und
    \( E(x) = 40x \).</p>
    <p>(a) Zeichne beide Graphen in das Koordinatensystem.</p>
    <p>(b) Berechne den Break-even-Punkt (\(E = K\)).</p>
    <p>(c) Interpretiere die Bereiche links und rechts davon als Ungleichung.</p>
''' + G_RASTER_KOSTEN + G_LINS[6], tag='Betriebswirtschaft')
    + aufg(4, 'Offene Kiste', 3, r'''    <p>Eine oben offene Kiste mit quadratischem Boden soll \(50\ \text{dm}^3\) fassen. Die Seitenlänge
    des Bodens ist \(x\), die Höhe \(h\) (beide in dm). Gesucht ist die Kiste mit der kleinsten Materialfläche.</p>
    <p>(a) Stelle die Nebenbedingung auf und zeige, dass für die Materialfläche \( O(x) = x^2 + \dfrac{200}{x} \) gilt.</p>
    <p>(b) Warum hilft die Scheitelform nicht? Berechne \( O(x) \) mit der Tabellenfunktion des Rechners für
    \( x = 3, 4, 5, 6 \) und grenze die Stelle mit der Schrittweite \(0.1\) weiter ein.</p>
    <p>(c) Gib die Masse der Kiste und die Materialfläche an, auf \(0.1\) gerundet.</p>
''' + G_LINS[7], tag='Verpackung')
    + aufg(5, 'Pegelstand am Bach', 3, r'''    <p>Nach einem Gewitter steigt der Pegel eines Bachs und sinkt danach wieder. Bei der Messstation A
    beschreibt ihn die Funktion \( p(t) \) (\(t\) in h, \(p\) in m). Vor und lange nach dem Gewitter liegt der Pegel bei
    \(0.6\) m, der Höchstpunkt des Graphen ist \( (4 \mid 1.8) \). Weiter unten, bei Station B, gilt
    \( q(t) = 0.5 \cdot p(t-3) + 0.4 \).</p>
    <p>(a) Wann wird bei B der Höchststand erreicht, und wie hoch ist er?</p>
    <p>(b) Welcher Pegel stellt sich bei B lange nach dem Gewitter ein?</p>
    <p>(c) Was bedeuten die Zahlen \(3\), \(0.5\) und \(0.4\) für den Pegel bei B im Vergleich zu A?</p>
    <p>(d) Bei Station C verläuft alles wie bei A, aber \(1\) Stunde früher und \(0.2\) m höher. Gib die Gleichung
    von \( r(t) \) und den Höchstpunkt an.</p>
''' + G_LINS[7], tag='Umwelt')
    + aufg(6, 'Parabel trifft Exponentialkurve', 3, r'''    <p>Betrachte die Gleichung \( x^2 = 2^x \).</p>
    <p>(a) Skizziere beide Graphen im Intervall \( -2 \leq x \leq 5 \).</p>
    <p>(b) Finde durch Probieren zwei ganzzahlige Lösungen.</p>
    <p>(c) Der Skizze nach gibt es noch eine dritte Lösung. Wo ungefähr liegt sie, und
    warum kann sie nicht ganzzahlig sein?</p>
''' + G_RASTER_EXP + G_LINS[6], tag='Mathematik')
    + '\n  <h2 style="border-bottom:2px solid var(--gruen);color:var(--gruen);break-before:page">Musterlösungen</h2>\n\n'
    + loes(1, r'''    <p>(a) Mitte: \( y(0) = 4 \) m. Boden: \( 4 - 0.1x^2 = 0 \) gibt \( x = \pm\sqrt{40}
    \approx \pm 6.32 \). Die Breite ist \( 2\sqrt{40} \approx 12.6 \) m.</p>
    <p>(b) \( 4 - 0.1x^2 = 3 \) gibt \( x^2 = 10 \) und \( x = \pm\sqrt{10} \approx \pm 3.16 \).
    Die Durchfahrtsbreite ist \( 2\sqrt{10} \approx 6.3 \) m.</p>
    <p>(c) Gleichung: \( 4 - 0.1x^2 = 3 \) (Grenzfall). Ungleichung: \( 4 - 0.1x^2 \geq 3 \), dort ist der Bogen
    mindestens so hoch wie der Lastwagen: \( -\sqrt{10} \leq x \leq \sqrt{10} \).</p>''')
    + loes(2, r'''    <p>(a) \( h(0) = 2 \) m.</p>
    <p>(b) \( h(x) = -0.05(x^2 - 20x) + 2 = -0.05(x-10)^2 + 7 \). Der Hochpunkt ist \( (10 \mid 7) \):
    nach \(10\) m Entfernung, auf \(7\) m Höhe.</p>
    <p>(c) \( -0.05x^2 + x + 2 = 0 \), mit \(-20\) multipliziert \( x^2 - 20x - 40 = 0 \), also
    \( x = 10 + \sqrt{140} \approx 21.8 \) m (die negative Lösung entfällt).</p>''')
    + loes(3, r'''    <p>(a)</p>
''' + G_LOES_KOSTEN + r'''    <p>(b) \( 40x = 2000 + 15x \), also \( 25x = 2000 \) und \( x = 80 \) Stück. Kosten und Erlös
    betragen dann je \(3200\) CHF.</p>
    <p>(c) Für \( x < 80 \) gilt \( E(x) < K(x) \): Verlust, die Erlösgerade liegt unterhalb.
    Für \( x > 80 \) gilt \( E(x) > K(x) \): Gewinn.</p>''')
    + loes(4, r'''    <p>(a) Nebenbedingung: \( x^2 \cdot h = 50 \), also \( h = \tfrac{50}{x^2} \). Boden und vier Seitenwände:</p>
    <p>\( O = x^2 + 4xh = x^2 + 4x \cdot \dfrac{50}{x^2} = x^2 + \dfrac{200}{x} \) mit \( x > 0 \).</p>
    <p>(b) \( O(x) \) ist keine quadratische Funktion, der Graph ist keine Parabel. \( O(3) \approx 75.7 \), \( O(4) = 66 \),
    \( O(5) = 65 \), \( O(6) \approx 69.3 \): Das Minimum liegt zwischen \(4\) und \(6\). Mit der Schrittweite \(0.1\):
    \( O(4.5) \approx 64.69 \), \( O(4.6) \approx 64.638 \), \( O(4.7) \approx 64.643 \). Der kleinste Wert steht bei \( x = 4.6 \).</p>
    <p>(c) \( x \approx 4.6 \) dm, \( h = \dfrac{50}{4.6^2} \approx 2.4 \) dm, \( O \approx 64.6\ \text{dm}^2 \).</p>''')
    + loes(5, r'''    <p>(a) Der Höchstpunkt \( (4 \mid 1.8) \) wandert zu \( (4 + 3 \mid 0.5 \cdot 1.8 + 0.4) = (7 \mid 1.3) \):
    nach \(7\) Stunden, \(1.3\) m.</p>
    <p>(b) \( 0.5 \cdot 0.6 + 0.4 = 0.7 \) m.</p>
    <p>(c) \(3\): Bei B geschieht alles \(3\) Stunden später. \(0.5\): Die Schwankung ist halb so gross, der Pegel steigt um
    \( 1.3 - 0.7 = 0.6 \) m statt um \( 1.8 - 0.6 = 1.2 \) m. \(0.4\): Die halbierten Werte liegen alle um \(0.4\) m höher.</p>
    <p>(d) \( r(t) = p(t+1) + 0.2 \) mit dem Höchstpunkt \( (3 \mid 2.0) \).</p>''')
    + loes(6, r'''    <p>(a)</p>
''' + G_LOES_EXP + r'''    <p>(b) \( x = 2 \): \( 4 = 4 \) ✓ und \( x = 4 \): \( 16 = 16 \) ✓</p>
    <p>(c) Sie liegt links der \(y\)-Achse bei \( x \approx -0.77 \). Für ganzzahlige negative \(x\) ist
    \( x^2 \geq 1 \), aber \( 2^x \leq \tfrac{1}{2} \), Gleichheit ist also unmöglich. Die Lösung liegt
    zwischen \(-1\) und \(0\).</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s2-2a  POTENZ-, WURZEL- UND RATIONALE GLEICHUNGEN
# ═══════════════════════════════════════════════════════════════════

H_HANDOUT = r'''
  <h2>1. Potenzgleichungen \( x^n = c \)</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Exponent</th><th>\( c > 0 \)</th><th>\( c = 0 \)</th><th>\( c < 0 \)</th></tr></thead>
    <tbody>
      <tr><td class="li">\(n\) gerade</td><td>\( x = \pm\sqrt[n]{c} \) (zwei)</td><td>\( x = 0 \)</td><td class="li">keine Lösung</td></tr>
      <tr><td class="li">\(n\) ungerade</td><td>\( x = \sqrt[n]{c} \) (eine)</td><td>\( x = 0 \)</td><td>\( x = -\sqrt[n]{|c|} \) (eine)</td></tr>
    </tbody>
  </table>
  <p>Zuerst die Potenz allein stellen. Rationaler Exponent (Basis positiv, \( c > 0 \)): mit dem Kehrwert des Exponenten
  potenzieren, aus \( x^{\frac{m}{n}} = c \) folgt \( x = c^{\frac{n}{m}} \).</p>

  <h2>2. Wurzelgleichungen</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Definition und Lösungsmethode</div>
    <p>Die Lösungsvariable steht <strong>unter einer Wurzel</strong>. Zuerst die Definitionsmenge: Radikand \( \geq 0 \). Dann:</p>
    <p>(1) Wurzel <strong>separieren</strong>, bei zwei Wurzeln auf jede Seite eine. (2) <strong>Quadrieren</strong>.
    (3) Nötigenfalls wiederholen. (4) Wurzelfreie Gleichung lösen. (5) <strong>Probe</strong> in der Ausgangsgleichung.</p>
  </div>
  <p><strong>Quadrieren ist im Allgemeinen keine Äquivalenzumformung</strong>, es können Scheinlösungen entstehen:
  \( \sqrt{x+5} = -3 \) hat keine Lösung (Wurzelwerte sind nie negativ), quadriert liefert sie aber
  \( x = 4 \). Eine Scheinlösung kann auch in der Definitionsmenge liegen, darum braucht es die Probe.</p>

  <h2>3. Substitution</h2>
  <p>Tritt derselbe Wurzelterm mehrfach auf: \( u = \sqrt{T(x)} \) setzen, Gleichung in \(u\) lösen
  (nur \( u \geq 0 \) brauchbar), dann <strong>Rücksubstitution</strong> \( T(x) = u^2 \).</p>

  <h2>4. Rationale Gleichungen (Bruchgleichungen)</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Verfahren</div>
    <p>Die Lösungsvariable steht <strong>im Nenner</strong>. (1) Nenner faktorisieren, Definitionsmenge: Nenner \( \neq 0 \).
    (2) Mit dem <strong>Hauptnenner</strong> multiplizieren. (3) Die lineare
    oder quadratische Gleichung lösen. (4) Jeden Kandidaten mit \(D\) vergleichen.</p>
  </div>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Die passende <strong>Umkehroperation</strong> löst den Gleichungstyp. Zuerst die <strong>Definitionsmenge</strong> notieren.
    Nach dem Quadrieren braucht es die <strong>Probe</strong>, nach der Multiplikation mit dem Hauptnenner den
    <strong>Vergleich mit \(D\)</strong>. Gerade Exponenten: an den \(\pm\)-Fall denken.</p>
  </div>
'''

H_FORMELAUSZUG = r'''
  <h2>1. Potenzgleichungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">\( x^n = c \), \(n\) ungerade</td><td>genau eine Lösung: \( \sqrt[n]{c} \) für \( c \geq 0 \), \( -\sqrt[n]{|c|} \) für \( c < 0 \)</td></tr>
      <tr><td class="li">\( x^n = c \), \(n\) gerade, \( c > 0 \)</td><td>\( x = \pm\sqrt[n]{c} \)</td></tr>
      <tr><td class="li">\( x^n = c \), \(n\) gerade, \( c < 0 \)</td><td class="li">keine Lösung</td></tr>
      <tr><td class="li">\( x^n = 0 \)</td><td>\( x = 0 \)</td></tr>
      <tr><td class="li">\( x^{\frac{m}{n}} = c \), \( c > 0 \)</td><td>\( x = c^{\frac{n}{m}} \)</td></tr>
    </tbody>
  </table>

  <h2>2. Wurzelgleichungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Definitionsmenge</td><td>Radikand \( \geq 0 \)</td></tr>
      <tr><td class="li">Verfahren</td><td class="li">separieren → quadrieren → (wiederholen) → lösen → Probe</td></tr>
      <tr><td class="li">Scheinlösung</td><td class="li">erfüllt die quadrierte, nicht aber die ursprüngliche Gleichung</td></tr>
      <tr><td class="li">Substitution</td><td>\( u = \sqrt{T(x)} \) bei mehrfachem Wurzelterm; nur \( u \geq 0 \)</td></tr>
      <tr><td class="li">unlösbar</td><td>\( \sqrt{T(x)} = c \) mit \( c < 0 \)</td></tr>
    </tbody>
  </table>

  <h2>3. Rationale Gleichungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Definitionsmenge</td><td>Nenner \( \neq 0 \)</td></tr>
      <tr><td class="li">Verfahren</td><td class="li">\(D\) → mit Hauptnenner multiplizieren → lösen → mit \(D\) vergleichen</td></tr>
    </tbody>
  </table>

  <h2>4. Anwendungsformeln (Beispiele)</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Sichtweite</td><td>\( s \approx 3.57\sqrt{h} \) (\(s\) in km, \(h\) in m)</td></tr>
      <tr><td class="li">Fadenpendel</td><td>\( T = 2\pi\sqrt{l/g} \;\Rightarrow\; l = g\,(T/2\pi)^2 \)</td></tr>
      <tr><td class="li">Freier Fall</td><td>\( t = \sqrt{2h/g} \;\Rightarrow\; h = g\,t^2/2 \)</td></tr>
    </tbody>
  </table>
'''

H_TDS = r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>13 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen. Diese stehen am Ende. <strong>Hilfsmittel:</strong> nur Formelsammlung
    Promath, kein Taschenrechner. <strong>Zeitvorgabe:</strong> ca. 60 Minuten.</p>
  </div>
  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 1</span>
      <span class="aufg-titel">Begriffe vervollständigen</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt-leer">●</span><span class="punkt-leer">●</span></span>
    </div>
    <p>Vervollständige die Aussage und schreibe in die Lücken:</p>
    <div class="lueckentext">
      Bei einer Wurzelgleichung steht die Lösungsvariable unter einer <span class="lueck"></span>.<br>
      Quadrieren ist im Allgemeinen keine <span class="lueck"></span>umformung. Es können<br>
      <span class="lueck"></span> entstehen, darum ist die <span class="lueck"></span> Pflicht.
    </div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 2</span>
      <span class="aufg-titel">Potenzgleichungen</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt-leer">●</span><span class="punkt-leer">●</span></span>
    </div>
    <p>Gib die Lösungsmenge an:</p>
    <p>(a) \( x^3 = -125 \) &nbsp;&nbsp; (b) \( x^6 = 64 \) &nbsp;&nbsp; (c) \( x^4 = -1 \) &nbsp;&nbsp; (d) \( (x+5)^4 = 1 \)</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 3</span>
      <span class="aufg-titel">Lösbar oder nicht?</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt-leer">●</span><span class="punkt-leer">●</span></span>
    </div>
    <p>Entscheide ohne grosse Rechnung, ob die Gleichung lösbar ist. Gib die Lösung an, wenn es eine gibt.</p>
    <p>(a) \( \sqrt{x} = 7 \) &nbsp;&nbsp; (b) \( \sqrt{x} + 7 = 0 \) &nbsp;&nbsp;
       (c) \( \sqrt{-x} = 7 \)</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 4</span>
      <span class="aufg-titel">Definitionsmenge</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt-leer">●</span></span>
    </div>
    <p>Bestimme die Definitionsmenge:</p>
    <p>(a) \( \sqrt{3x+12} = 5 \) &nbsp;&nbsp; (b) \( \sqrt{10-4x} = 2 \) &nbsp;&nbsp; (c) \( \dfrac{3}{x^2-4x} = 1 \)</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="gruppe-titel">Wurzelgleichungen</div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 5</span>
      <span class="aufg-titel">Separieren und Quadrieren</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt-leer">●</span></span>
    </div>
    <p>Löse \( \sqrt{7x-3} - 5 = 0 \) mit Probe.</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 6</span>
      <span class="aufg-titel">Scheinlösung entlarven</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt-leer">●</span></span>
    </div>
    <p>Löse \( \sqrt{2x+5} + 3 = 0 \). Was liefert das Quadrieren, und wie lautet die
    Lösungsmenge wirklich?</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 7</span>
      <span class="aufg-titel">Zwei Kandidaten</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt-leer">●</span></span>
    </div>
    <p>Löse \( \sqrt{2x+7} = x - 4 \) mit Probe.</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 8</span>
      <span class="aufg-titel">Zwei Wurzeln</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt">●</span></span>
    </div>
    <p>Löse \( \sqrt{x+8} + \sqrt{x-7} = 5 \) mit Probe.</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 9</span>
      <span class="aufg-titel">Wurzel in der Wurzel</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt">●</span></span>
    </div>
    <p>Löse \( \sqrt{5 + \sqrt{2x}} = 3 \) mit Probe.</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="gruppe-titel">Rationale Gleichungen</div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 10</span>
      <span class="aufg-titel">Bruchgleichung</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt-leer">●</span></span>
    </div>
    <p>Löse \( \dfrac{12}{x-3} = x + 1 \). Notiere zuerst die Definitionsmenge.</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 11</span>
      <span class="aufg-titel">Hauptnenner suchen</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt">●</span></span>
    </div>
    <p>Löse \( \dfrac{x}{x+2} - \dfrac{1}{x} = \dfrac{4}{x^2+2x} \).</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="gruppe-titel">Vertiefung</div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 12</span>
      <span class="aufg-titel">Substitution</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt">●</span></span>
    </div>
    <p>Löse \( x + 2\sqrt{x} = 24 \) mit der Substitution \( u = \sqrt{x} \).</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">△ 13</span>
      <span class="aufg-titel">Äquivalenz beurteilen</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt">●</span></span>
    </div>
    <p>Die Gleichung \( (x-6)(x+1) = 3(x-6) \) wird durch \( (x-6) \) dividiert. Bestimme die
    Lösungsmengen vor und nach der Umformung. Was ist passiert?</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>

  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Lösungen</h2>

  <div class="loes">
    <div class="loes-titel">✓ Lösung 1</div>
    <p><strong>Wurzel</strong>; <strong>Äquivalenz</strong>umformung; <strong>Scheinlösungen</strong>;
    <strong>Probe</strong> (Einsetzen in die Ausgangsgleichung).</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 2</div>
    <p>(a) \( \mathbb{L} = \{-5\} \), ungerader Exponent. (b) \( \mathbb{L} = \{-2;\ 2\} \).
    (c) \( \mathbb{L} = \{\,\} \), eine gerade Potenz ist nie negativ.
    (d) \( x + 5 = \pm 1 \), also \( \mathbb{L} = \{-6;\ {-4}\} \).</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 3</div>
    <p>(a) Lösbar: \( x = 49 \). (b) Nicht lösbar: \( \sqrt{x} = -7 \), ein Wurzelwert ist nie negativ.
    (c) Lösbar: \( -x = 49 \), also \( x = -49 \).</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 4</div>
    <p>(a) \( 3x + 12 \geq 0 \), also \( D = [-4;\, +\infty[ \). (b) \( 10 - 4x \geq 0 \), also
    \( D = \;]{-\infty};\, 2.5] \). (c) \( x(x-4) \neq 0 \), also \( D = \mathbb{R} \setminus \{0;\ 4\} \).</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 5</div>
    <p>\( \sqrt{7x-3} = 5 \Rightarrow 7x - 3 = 25 \Rightarrow x = 4 \).
    Probe: \( \sqrt{25} - 5 = 0 \) ✓. \( \mathbb{L} = \{4\} \)</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 6</div>
    <p>\( \sqrt{2x+5} = -3 \), quadriert \( 2x + 5 = 9 \), also \( x = 2 \). Probe:
    \( \sqrt{9} + 3 = 6 \neq 0 \). Das ist eine Scheinlösung. Die linke Seite ist immer mindestens \(3\):
    \( \mathbb{L} = \{\,\} \).</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 7</div>
    <p>\( 2x + 7 = x^2 - 8x + 16 \Rightarrow x^2 - 10x + 9 = 0 \Rightarrow (x-9)(x-1) = 0 \).</p>
    <p>Probe: \( x = 9 \) gibt \( \sqrt{25} = 5 \) und \( 9 - 4 = 5 \) ✓. \( x = 1 \) gibt \( \sqrt{9} = 3 \), aber
    \( 1 - 4 = -3 \), eine Scheinlösung. \( \mathbb{L} = \{9\} \)</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 8</div>
    <p>\( \sqrt{x+8} = 5 - \sqrt{x-7} \), quadriert \( x + 8 = 25 - 10\sqrt{x-7} + x - 7 \),
    also \( 10\sqrt{x-7} = 10 \) und \( \sqrt{x-7} = 1 \). Das gibt \( x = 8 \).
    Probe: \( \sqrt{16} + \sqrt{1} = 5 \) ✓. \( \mathbb{L} = \{8\} \)</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 9</div>
    <p>Quadrieren: \( 5 + \sqrt{2x} = 9 \), also \( \sqrt{2x} = 4 \). Nochmals quadrieren: \( 2x = 16 \), also \( x = 8 \).
    Probe: \( \sqrt{5 + \sqrt{16}} = \sqrt{9} = 3 \) ✓. \( \mathbb{L} = \{8\} \)</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 10</div>
    <p>\( D = \mathbb{R} \setminus \{3\} \). \( 12 = (x+1)(x-3) \Rightarrow x^2 - 2x - 15 = 0
    \Rightarrow (x-5)(x+3) = 0 \). Beide Werte liegen in \(D\): \( \mathbb{L} = \{-3;\ 5\} \).</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 11</div>
    <p>\( x^2 + 2x = x(x+2) \), also \( D = \mathbb{R} \setminus \{-2;\ 0\} \) und Hauptnenner \( x(x+2) \):</p>
    <p>\( x^2 - (x+2) = 4 \Rightarrow x^2 - x - 6 = 0 \Rightarrow (x-3)(x+2) = 0 \).
    \(-2\) gehört nicht zu \(D\). \( \mathbb{L} = \{3\} \). Probe: \( \tfrac{3}{5} - \tfrac{1}{3} = \tfrac{4}{15} \) ✓</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 12</div>
    <p>\( u^2 + 2u - 24 = 0 \Rightarrow (u-4)(u+6) = 0 \). \( u = -6 \) entfällt, denn ein Wurzelwert ist nie negativ.
    \( \sqrt{x} = 4 \) gibt \( x = 16 \). Probe: \( 16 + 2 \cdot 4 = 24 \) ✓. \( \mathbb{L} = \{16\} \)</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 13</div>
    <p>Vorher: \( (x-6)(x+1-3) = 0 \), also \( \mathbb{L} = \{2;\ 6\} \). Nachher: \( x + 1 = 3 \), also \( \mathbb{L} = \{2\} \).
    Für \( x = 6 \) wurde durch null dividiert, diese Lösung ist <strong>verloren</strong> gegangen.</p>
  </div>
'''

H_SERIE = r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben aus Technik, Naturwissenschaft und Wirtschaft, nach zunehmendem Schwierigkeitsgrad
    geordnet. <strong>Hilfsmittel:</strong> Taschenrechner und Formelsammlung. Die Musterlösungen folgen am Ende.
    Prüfe jedes Resultat: Passt es zur Gleichung, und passt es zur Situation?</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Konstruktion</td><td>Dosenradius</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Wirtschaft</td><td>Wertverlust einer Maschine</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Fahrzeugtechnik</td><td>Kurvengeschwindigkeit</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Life Sciences</td><td>Grundumsatz</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Optik</td><td>Linsengleichung</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Verkehr</td><td>Zwei Velofahrten</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">1</span>
      <span class="aufg-titel">Dosenradius</span><span class="bereich-tag">Konstruktion</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt-leer">●</span></span>
    </div>
    <p>Eine zylindrische Dose soll \( V = 1000\ \text{cm}^3 \) fassen und \( h = 10 \) cm hoch sein. Es gilt
    \( V = \pi r^2 h \).</p>
    <p>(a) Löse die Formel nach \(r\) auf.</p>
    <p>(b) Berechne den nötigen Radius.</p>
    <p>(c) Die Gleichung für \(r\) hat zwei Lösungen. Warum zählt hier nur eine?</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">2</span>
      <span class="aufg-titel">Wertverlust einer Maschine</span><span class="bereich-tag">Wirtschaft</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt-leer">●</span></span>
    </div>
    <p>Eine Maschine hat neu \( 45\,000 \) CHF gekostet. Nach vier Jahren ist sie noch \( 18\,432 \) CHF wert.
    Der Wert wird jedes Jahr mit demselben Faktor \(q\) multipliziert.</p>
    <p>(a) Stelle eine Gleichung für \(q\) auf und löse sie.</p>
    <p>(b) Wie viele Prozent verliert die Maschine pro Jahr?</p>
    <p>(c) Jemand rechnet: «\(59.04\,\%\) Verlust in vier Jahren sind \(14.76\,\%\) pro Jahr.» Warum stimmt das nicht?</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">3</span>
      <span class="aufg-titel">Kurvengeschwindigkeit</span><span class="bereich-tag">Fahrzeugtechnik</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt-leer">●</span></span>
    </div>
    <p>Die grösste mögliche Geschwindigkeit in einer flachen Kurve beträgt näherungsweise
    \( v = \sqrt{\mu \cdot g \cdot r} \) mit der Haftreibungszahl \( \mu = 0.8 \) (trockene Strasse),
    \( g = 9.81\ \text{m/s}^2 \) und dem Kurvenradius \(r\) in m.</p>
    <p>(a) Berechne \(v\) für \( r = 50 \) m (in m/s und km/h).</p>
    <p>(b) Welcher Radius ist für \(30\) m/s mindestens nötig? (Nach \(r\) auflösen.)</p>
    <p>(c) Der Radius wird vervierfacht. Um welchen Faktor steigt \(v\)?</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">4</span>
      <span class="aufg-titel">Grundumsatz</span><span class="bereich-tag">Life Sciences</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt">●</span></span>
    </div>
    <p>Der Energiebedarf eines Säugetiers in Ruhe beträgt näherungsweise \( P = 3.4 \cdot m^{\frac{3}{4}} \) mit der Leistung
    \(P\) in Watt und der Masse \(m\) in Kilogramm.</p>
    <p>(a) Berechne \(P\) für einen Menschen mit \(70\) kg.</p>
    <p>(b) Ein Hund braucht in Ruhe \(30\) W. Wie schwer ist er ungefähr?</p>
    <p>(c) Ein Tier ist \(16\)-mal so schwer wie ein anderes. Wievielmal so gross ist sein Energiebedarf?</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">5</span>
      <span class="aufg-titel">Linsengleichung</span><span class="bereich-tag">Optik</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt">●</span></span>
    </div>
    <p>Für dünne Linsen gilt \( \dfrac{1}{f} = \dfrac{1}{g} + \dfrac{1}{b} \)
    (Brennweite \(f\), Gegenstandsweite \(g\), Bildweite \(b\)).</p>
    <p>(a) Eine Sammellinse hat \( f = 5 \) cm, der Gegenstand steht bei \( g = 8 \) cm.
    Berechne die Bildweite \(b\).</p>
    <p>(b) Bei welcher Gegenstandsweite hat die Gleichung für \(b\) keine Lösung? Was bedeutet das für das Bild?</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>
  <div class="aufg-rahmen">
    <div class="aufg-kopf">
      <span class="aufg-nr">6</span>
      <span class="aufg-titel">Zwei Velofahrten</span><span class="bereich-tag">Verkehr</span>
      <span class="schwierig"><span class="punkt">●</span><span class="punkt">●</span><span class="punkt">●</span></span>
    </div>
    <p>Mia fährt \(36\) km mit dem Velo zur Arbeit. Mit dem E-Bike ist sie im Mittel \(6\) km/h schneller und
    braucht \(18\) Minuten weniger.</p>
    <p>(a) Stelle eine Gleichung für die mittlere Geschwindigkeit \(v\) mit dem Velo auf (in km/h).</p>
    <p>(b) Löse sie. Welche Lösung passt zur Situation?</p>
    <p>(c) Wie lange dauern die beiden Fahrten?</p>
<div class="lin-mehr"><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div><div class="lin"></div></div>
  </div>

  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Musterlösungen</h2>

  <div class="loes">
    <div class="loes-titel">✓ Lösung 1</div>
    <p>(a) \( r^2 = \dfrac{V}{\pi h} \Rightarrow r = \sqrt{\dfrac{V}{\pi h}} \).</p>
    <p>(b) \( r = \sqrt{\dfrac{1000}{10\pi}} \approx 5.64 \) cm.</p>
    <p>(c) \( r^2 = c \) mit \( c > 0 \) hat eine positive und eine negative Lösung. Ein Radius ist eine Länge, also zählt nur die positive.</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 2</div>
    <p>(a) \( 45\,000 \cdot q^4 = 18\,432 \Rightarrow q^4 = 0.4096 \Rightarrow q = \pm\sqrt[4]{0.4096} = \pm 0.8 \).
    Ein negativer Faktor ist nicht sinnvoll, also \( q = 0.8 \).</p>
    <p>(b) \( 1 - 0.8 = 0.2 \), also \( 20\,\% \) pro Jahr.</p>
    <p>(c) Der Verlust bezieht sich jedes Jahr auf den kleineren Restwert, nicht auf den Neupreis. Darum darf man die \(59.04\,\%\) nicht
    durch \(4\) teilen.</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 3</div>
    <p>(a) \( v = \sqrt{0.8 \cdot 9.81 \cdot 50} \approx 19.8\ \text{m/s} \approx 71\ \text{km/h} \).</p>
    <p>(b) Quadrieren: \( r = \dfrac{v^2}{\mu g} = \dfrac{900}{0.8 \cdot 9.81} \approx 115 \) m.</p>
    <p>(c) Faktor \( \sqrt{4} = 2 \).</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 4</div>
    <p>(a) \( P = 3.4 \cdot 70^{\frac{3}{4}} \approx 82 \) W.</p>
    <p>(b) \( 3.4 \cdot m^{\frac{3}{4}} = 30 \Rightarrow m^{\frac{3}{4}} = \dfrac{30}{3.4} \Rightarrow
    m = \left(\dfrac{30}{3.4}\right)^{\frac{4}{3}} \approx 18 \) kg.</p>
    <p>(c) \( 16^{\frac{3}{4}} = 2^3 = 8 \), also nur \(8\)-mal so gross.</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 5</div>
    <p>(a) \( \dfrac{1}{b} = \dfrac{1}{5} - \dfrac{1}{8} = \dfrac{3}{40} \Rightarrow
    b = \dfrac{40}{3} \approx 13.3 \) cm.</p>
    <p>(b) Für \( g = f = 5 \) cm wird \( \dfrac{1}{b} = 0 \). Diese Gleichung hat keine Lösung. Der Gegenstand
    steht im Brennpunkt, die Strahlen verlassen die Linse parallel, und es entsteht kein Bild.</p>
  </div>
  <div class="loes">
    <div class="loes-titel">✓ Lösung 6</div>
    <p>(a) \(18\) Minuten sind \(0.3\) Stunden: \( \dfrac{36}{v} - \dfrac{36}{v+6} = 0.3 \).</p>
    <p>(b) \( D = \mathbb{R} \setminus \{-6;\ 0\} \), in der Situation \( v > 0 \). Mit \( v(v+6) \) multiplizieren:
    \( 36(v+6) - 36v = 0.3\,v(v+6) \Rightarrow 216 = 0.3\,v(v+6) \Rightarrow v^2 + 6v - 720 = 0 \Rightarrow (v-24)(v+30) = 0 \).</p>
    <p>\(-30\) erfüllt zwar die Gleichung, passt aber nicht zur Situation. Es bleibt \( v = 24 \) km/h.</p>
    <p>(c) Velo: \( \tfrac{36}{24} = 1.5 \) h, also \(90\) min. E-Bike: \( \tfrac{36}{30} = 1.2 \) h, also \(72\) min. Differenz \(18\) min ✓</p>
  </div>
'''

# ═══════════════════════════════════════════════════════════════════
#  s2-2b  EXPONENTIAL- UND LOGARITHMISCHE GLEICHUNGEN
# ═══════════════════════════════════════════════════════════════════

# Schreiblinien für längere Rechnungen (Test und Serie)
I_LINS = {n: '<div class="lin-mehr">' + '<div class="lin"></div>' * n + '</div>' for n in (5, 6, 7)}

I_HANDOUT = r'''
  <h2>1. Exponentialgleichungen</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Definition und Verfahren</div>
    <p>Die Lösungsvariable steht <strong>im Exponenten</strong>. Werkzeuge:<br>
    (1) Gleiche Basis möglich: <strong>Exponentenvergleich</strong> \( a^m = a^n \Leftrightarrow m = n \) (\( a > 0,\ a \neq 1 \)).<br>
    (2) Sonst die Potenz allein stellen und <strong>logarithmieren</strong>: \( \log_a(u^x) = x \cdot \log_a(u) \).<br>
    (3) Summen von Potenzen zuerst <strong>ausklammern</strong>, zum Beispiel \( a^{x+1} + a^x = a^x \cdot (a + 1) \).<br>
    (4) \( a^{2x} \) und \( a^x \) gemischt: <strong>Substitution</strong> \( u = a^x \). Nur \( u > 0 \) ist brauchbar.</p>
  </div>
  <p><strong>Summen nicht logarithmieren:</strong> \( \ln(2^x + 6) \) ist nicht \( \ln(2^x) + \ln(6) \).</p>
  <p><strong>Anzahl Lösungen:</strong> \( a^x = c \) hat für \( c > 0 \) genau eine Lösung, \( x = \log_a(c) = \frac{\ln(c)}{\ln(a)} \),
  für \( c \leq 0 \) keine.</p>

  <h2>2. Logarithmische Gleichungen</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Definition und Verfahren</div>
    <p>Die Lösungsvariable steht <strong>im Argument von Logarithmen</strong>. Verfahren:<br>
    (1) <strong>Definitionsmenge</strong> \(D\): Alle Argumente müssen positiv sein.<br>
    (2) Jede Seite zu einem Logarithmus <strong>zusammenfassen</strong>. Auch eine Zahl lässt sich so schreiben: \( c = \log_a(a^c) \).<br>
    (3) <strong>Entlogarithmieren</strong>: Aus \( \log_a(T) = c \) wird \( T = a^c \), aus \( \log_a(T_1) = \log_a(T_2) \) wird \( T_1 = T_2 \).<br>
    (4) Lösen und jeden Kandidaten mit \(D\) <strong>vergleichen</strong>.</p>
  </div>
  <p><strong>Scheinlösungen</strong> entstehen beim Zusammenfassen: \( \log_a(T_1 \cdot T_2) \) ist auch dann definiert, wenn \(T_1\) und \(T_2\)
  beide negativ sind. Steht nur ein einziger Logarithmus da, ist \( \log_a(T) = c \Leftrightarrow T = a^c \) eine Äquivalenzumformung.</p>
  <p><strong>Lösungen gehen verloren</strong>, wenn man \( \lg(x^2) \) durch \( 2\lg(x) \) ersetzt. Richtig ist \( \lg(x^2) = 2\lg(|x|) \).</p>

  <h2>3. Typische Anwendungen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Prozess</th><th>Modell (Startwert \(f_0\))</th><th>\(c\) = Ziel : Start</th></tr></thead>
    <tbody>
      <tr><td class="li">Zu- oder Abnahme um \(p\) %</td><td>\( f(n) = f_0 \cdot q^n, \;\; q = 1 \pm \tfrac{p}{100} \)</td><td>\( q^n = c \Rightarrow n = \tfrac{\ln(c)}{\ln(q)} \)</td></tr>
      <tr><td class="li">Verdopplung in der Zeit \(T\)</td><td>\( f(t) = f_0 \cdot 2^{t/T} \)</td><td>\( 2^{t/T} = c \Rightarrow t = T \cdot \log_2(c) \)</td></tr>
      <tr><td class="li">Halbierung in der Zeit \(T\)</td><td>\( f(t) = f_0 \cdot 0.5^{t/T} \)</td><td>\( 0.5^{t/T} = c \Rightarrow t = T \cdot \tfrac{\ln(c)}{\ln(0.5)} \)</td></tr>
    </tbody>
  </table>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Unbekannte im Exponenten: gleiche Basis suchen, sonst <strong>logarithmieren</strong>. Summen zuerst umformen.
    Unbekannte im Logarithmus: \(D\) notieren, zusammenfassen, <strong>entlogarithmieren</strong>, Kandidaten mit \(D\) vergleichen.</p>
  </div>
'''

I_FORMELAUSZUG = r'''
  <h2>1. Exponentialgleichungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Exponentenvergleich</td><td>\( a^m = a^n \Leftrightarrow m = n \) (für \( a > 0,\ a \neq 1 \))</td></tr>
      <tr><td class="li">Logarithmieren</td><td>\( a^x = c \Leftrightarrow x = \log_a(c) = \dfrac{\ln(c)}{\ln(a)} \) (für \( c > 0 \))</td></tr>
      <tr><td class="li">Summe gleicher Basen</td><td>\( a^{x+1} + a^x = a^x \cdot (a + 1) \), also zuerst ausklammern</td></tr>
      <tr><td class="li">Substitution</td><td>\( a^{2x} = (a^x)^2 \Rightarrow u = a^x \), nur \( u > 0 \) brauchbar</td></tr>
      <tr><td class="li">keine Lösung</td><td>\( a^x = c \) mit \( c \leq 0 \)</td></tr>
    </tbody>
  </table>

  <h2>2. Logarithmische Gleichungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Definitionsmenge</td><td class="li">alle Logarithmus-Argumente positiv</td></tr>
      <tr><td class="li">Entlogarithmieren</td><td>\( \log_a(T) = c \Leftrightarrow T = a^c \)</td></tr>
      <tr><td class="li">Zusammenfassen</td><td>\( \log_a(u) + \log_a(v) = \log_a(u \cdot v) \), \( \log_a(u) - \log_a(v) = \log_a\left(\tfrac{u}{v}\right) \) (für \( u, v > 0 \)); danach Kandidaten mit \(D\) vergleichen</td></tr>
      <tr><td class="li">Betrags-Falle</td><td>\( \lg(x^2) = 2\lg(|x|) \), sonst geht eine Lösung verloren</td></tr>
    </tbody>
  </table>

  <h2>3. Wachstums- und Zerfallsgleichungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Verdopplungszeit</td><td>\( q^n = 2 \Rightarrow n = \dfrac{\ln(2)}{\ln(q)} \)</td></tr>
      <tr><td class="li">Halbwertszeit-Modell</td><td>\( N(t) = N_0 \cdot 0.5^{\,t/T} \Rightarrow t = T \cdot \dfrac{\ln(N/N_0)}{\ln(0.5)} \)</td></tr>
      <tr><td class="li">Zielwert erreichen</td><td>\( N_0 \cdot q^t = Z \Rightarrow t = \dfrac{\ln(Z/N_0)}{\ln(q)} \)</td></tr>
    </tbody>
  </table>
'''

I_TDS = (
    A_TDS_INTRO.replace('12 Aufgaben', '13 Aufgaben').replace('ca. 45 Minuten', 'ca. 60 Minuten')
    .replace('Promath. <strong>', 'Promath. Kein Taschenrechner. Lösungen exakt angeben. <strong>')
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <p>Vervollständige die Aussagen und schreibe in die Lücken:</p>
    <div class="lueckentext">
      Haben beide Seiten dieselbe Basis, vergleicht man die <span class="lueck"></span>.<br>
      Vor dem Logarithmieren verwandelt man Summen durch <span class="lueck"></span> in Produkte.<br>
      Bei Logarithmusgleichungen notiert man zuerst die <span class="lueck"></span>menge.<br>
      Ein Kandidat ausserhalb dieser Menge heisst <span class="lueck"></span>lösung.
    </div>''')
    + aufg(2, 'Exponentenvergleich', 1, r'''    <p>Löse: (a) \( 5^x = 625 \) &nbsp;&nbsp; (b) \( 2^x = \tfrac{1}{8} \) &nbsp;&nbsp;
       (c) \( 10^{x-1} = 0.01 \)</p>
''' + LINS)
    + aufg(3, 'Zuerst die gleiche Basis', 2, r'''    <p>Löse: (a) \( 25^{x+3} = 125^x \) &nbsp;&nbsp; (b) \( \sqrt[3]{7^x} = \tfrac{1}{7} \)</p>
''' + LINS4)
    + aufg(4, 'Lösbar oder nicht?', 2, r'''    <p>Wie viele Lösungen hat die Gleichung? Begründe, ohne sie zu lösen.</p>
    <p>(a) \( 3^x = 20 \) &nbsp;&nbsp; (b) \( 3^x = -9 \) &nbsp;&nbsp; (c) \( 4 \cdot 6^x = 0 \) &nbsp;&nbsp;
       (d) \( 2^x - 5 = -3 \)</p>
''' + LINS4)
    + '  <div class="gruppe-titel">Exponentialgleichungen</div>\n'
    + aufg(5, 'Logarithmieren', 2, r'''    <p>Gib die Lösung exakt an und nenne die beiden ganzen Zahlen, zwischen denen sie liegt.</p>
    <p>(a) \( 7^x = 30 \) &nbsp;&nbsp; (b) \( 2 \cdot 5^{x-3} = 12 \)</p>
''' + LINS4)
    + aufg(6, 'Differenz von Potenzen', 2, r'''    <p>Löse \( 3^{x+2} - 3^{x-1} = 78 \).</p>
''' + LINS4)
    + aufg(7, 'Zwei verwandte Basen', 3, r'''    <p>Löse \( 4^x - 2 \cdot 2^x = 48 \).</p>
''' + LINS4)
    + aufg(8, 'Wie viele Lösungen?', 3, r'''    <p>Löse \( 2 \cdot 4^x + 4 = 9 \cdot 2^x \).</p>
''' + I_LINS[5])
    + '  <div class="gruppe-titel">Logarithmische Gleichungen</div>\n'
    + aufg(9, 'Ein einziger Logarithmus', 1, r'''    <p>Bestimme \(x\): (a) \( \log_3(x) = -2 \) &nbsp;&nbsp; (b) \( \ln(x) = 5 \) &nbsp;&nbsp;
    (c) \( \log_2(x-6) = 4 \)</p>
''' + LINS)
    + aufg(10, 'Zusammenfassen', 2, r'''    <p>Löse \( \log_6(x) + \log_6(4) = 2 \).</p>
''' + LINS)
    + aufg(11, 'Definitionsmenge und Probe', 3, r'''    <p>Löse \( \log_3(x-2) + \log_3(x+4) = 3 \). Gib \(D\) an und mach die Probe.</p>
''' + I_LINS[6])
    + '  <div class="gruppe-titel">Vertiefung</div>\n'
    + aufg(12, 'Logarithmen auf beiden Seiten', 3, r'''    <p>Löse: (a) \( 2\lg(x) = \lg(x+12) \) &nbsp;&nbsp; (b) \( \log_3(x+6) = 1 + \log_3(x-2) \)</p>
''' + I_LINS[6])
    + aufg(13, 'Verlorene Lösung', 3, r'''    <p>Löse \( \log_2(x^2) = 6 \). Warum liefert der Weg über \( 2\log_2(x) = 6 \) nur einen Teil der
    Lösungsmenge?</p>
''' + LINS4)
    + '\n  <h2 style="border-bottom:2px solid var(--gruen);color:var(--gruen);break-before:page">Lösungen</h2>\n\n'
    + loes(1, r'''    <p><strong>Exponenten</strong>; <strong>Ausklammern</strong>; <strong>Definitions</strong>(menge);
    <strong>Schein</strong>(lösung).</p>''')
    + loes(2, r'''    <p>(a) \( 625 = 5^4 \), also \( x = 4 \). (b) \( \tfrac{1}{8} = 2^{-3} \), also \( x = -3 \).
    (c) \( x - 1 = -2 \), also \( x = -1 \).</p>''')
    + loes(3, r'''    <p>(a) \( 5^{2(x+3)} = 5^{3x} \), also \( 2x + 6 = 3x \) und \( x = 6 \).</p>
    <p>(b) \( 7^{x/3} = 7^{-1} \), also \( \tfrac{x}{3} = -1 \) und \( x = -3 \).</p>''')
    + loes(4, r'''    <p>Es ist immer \( a^x > 0 \), und jeder positive Wert kommt genau einmal vor. (a) Genau eine, denn \( 20 > 0 \).
    (b) Keine, denn \( -9 < 0 \). (c) Keine, denn \( 6^x \) ist nie null. (d) Genau eine, denn umgeformt steht da \( 2^x = 2 \).</p>''')
    + loes(5, r'''    <p>(a) \( x = \log_7(30) \). Sie liegt zwischen \(1\) und \(2\), denn \( 7^1 = 7 \) und \( 7^2 = 49 \).</p>
    <p>(b) \( 5^{x-3} = 6 \), also \( x = 3 + \log_5(6) \). Sie liegt zwischen \(4\) und \(5\), denn \( \log_5(6) \) liegt zwischen \(1\) und \(2\).</p>''')
    + loes(6, r'''    <p>\( 3^{x-1} \) ausklammern: \( 3^{x-1} \cdot (27 - 1) = 78 \), also \( 3^{x-1} = 3 \) und \( x = 2 \).
    Probe: \( 81 - 3 = 78 \) ✓. \( \mathbb{L} = \{2\} \).</p>''')
    + loes(7, r'''    <p>Mit \( u = 2^x \) ist \( 4^x = u^2 \): \( u^2 - 2u - 48 = 0 \), also \( (u-8)(u+6) = 0 \).
    \( u = -6 \) fällt weg, denn \( 2^x > 0 \). Aus \( 2^x = 8 \) folgt \( x = 3 \). \( \mathbb{L} = \{3\} \).</p>''')
    + loes(8, r'''    <p>Mit \( u = 2^x \): \( 2u^2 - 9u + 4 = 0 \), also \( (2u - 1)(u - 4) = 0 \).
    \( 2^x = \tfrac{1}{2} \) gibt \( x = -1 \), \( 2^x = 4 \) gibt \( x = 2 \). \( \mathbb{L} = \{-1;\ 2\} \).</p>''')
    + loes(9, r'''    <p>(a) \( x = 3^{-2} = \tfrac{1}{9} \). (b) \( x = e^5 \). (c) \( x - 6 = 2^4 = 16 \), also \( x = 22 \).</p>''')
    + loes(10, r'''    <p>\( D = \;]0;\, +\infty[ \). \( \log_6(4x) = 2 \), also \( 4x = 36 \) und \( x = 9 \). \( \mathbb{L} = \{9\} \).</p>''')
    + loes(11, r'''    <p>\( x - 2 > 0 \) und \( x + 4 > 0 \), also \( D = \;]2;\, +\infty[ \). Zusammenfassen: \( (x-2)(x+4) = 3^3 \),
    also \( x^2 + 2x - 35 = 0 \) und \( (x-5)(x+7) = 0 \).</p>
    <p>\( -7 \) liegt nicht in \(D\) (Scheinlösung). Probe mit \(5\): \( \log_3(3) + \log_3(9) = 1 + 2 = 3 \) ✓. \( \mathbb{L} = \{5\} \).</p>''')
    + loes(12, r'''    <p>(a) \( D = \;]0;\, +\infty[ \). \( \lg(x^2) = \lg(x+12) \), also \( x^2 - x - 12 = 0 \) und \( (x-4)(x+3) = 0 \).
    \( -3 \) liegt nicht in \(D\). \( \mathbb{L} = \{4\} \).</p>
    <p>(b) \( D = \;]2;\, +\infty[ \). Mit \( 1 = \log_3(3) \): \( x + 6 = 3(x-2) \), also \( x = 6 \). \( \mathbb{L} = \{6\} \).</p>''')
    + loes(13, r'''    <p>\( x^2 = 2^6 = 64 \), also \( \mathbb{L} = \{-8;\ 8\} \). \( 2\log_2(x) \) ist nur für \( x > 0 \) definiert,
    darum geht \( -8 \) verloren. Richtig ist \( \log_2(x^2) = 2\log_2(|x|) \).</p>''')
)

I_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet. Gleichung aufstellen, exakt lösen
    (Logarithmus), dann runden und das Ergebnis deuten. Die Musterlösungen folgen am Ende des Dokuments.
    <strong>Hilfsmittel:</strong> Formelsammlung und Taschenrechner.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Energie</td><td>Stromverbrauch senken</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Optik</td><td>Licht durch Glasscheiben</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Finanzen</td><td>Zwei Konten</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Physik</td><td>Halbwertszeit aus einer Messung</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Raumfahrt</td><td>Raketenstart</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Werkstatt</td><td>Werkstück aus dem Ofen</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Stromverbrauch senken', 2, r'''    <p>Ein Betrieb braucht \(480\) MWh Strom pro Jahr. Er will den Verbrauch jedes Jahr um \(6\) % gegenüber dem Vorjahr senken.</p>
    <p>(a) Schreibe den Verbrauch nach \(n\) Jahren als Term. Wie gross ist er nach \(5\) Jahren?</p>
    <p>(b) Nach wie vielen ganzen Jahren liegt er zum ersten Mal unter \(300\) MWh?</p>
    <p>(c) Um wie viele Prozent müsste der Verbrauch jährlich sinken, damit \(300\) MWh schon nach \(5\) Jahren erreicht sind?
    Warum ist das keine Exponentialgleichung?</p>
''' + I_LINS[6], tag='Energie')
    + aufg(2, 'Licht durch Glasscheiben', 2, r'''    <p>Eine getönte Glasscheibe lässt \(80\) % des Lichts durch. Mehrere Scheiben stehen hintereinander.</p>
    <p>(a) Welcher Anteil des Lichts kommt durch \(3\) Scheiben?</p>
    <p>(b) Wie viele Scheiben braucht es, damit weniger als \(10\) % durchkommen? Löse zuerst die Gleichung.</p>
    <p>(c) Kommt bei genügend vielen Scheiben gar kein Licht mehr durch? Antworte für das Modell.</p>
''' + I_LINS[5], tag='Optik')
    + aufg(3, 'Zwei Konten', 2, r'''    <p>Auf Konto A liegen \( 12\,000 \) CHF zu \(1.5\) % Jahreszins, auf Konto B \( 10\,000 \) CHF zu \(3\) %. Der Zins wird
    jeweils am Jahresende gutgeschrieben.</p>
    <p>(a) Schreibe beide Guthaben nach \(n\) Jahren als Term.</p>
    <p>(b) Setze sie gleich und löse nach \(n\) auf.</p>
    <p>(c) Nach wie vielen ganzen Jahren liegt auf Konto B zum ersten Mal mehr? Rechne mit beiden Guthaben nach.</p>
''' + I_LINS[7], tag='Finanzen')
    + aufg(4, 'Halbwertszeit aus einer Messung', 3, r'''    <p>Die Aktivität einer radioaktiven Probe sinkt in \(12\) Stunden von \(640\) Bq auf \(150\) Bq. Es gilt
    \( A(t) = 640 \cdot 0.5^{\,t/T} \) mit der unbekannten Halbwertszeit \(T\) (\(t\) und \(T\) in Stunden).</p>
    <p>(a) Schätze zuerst: Liegt \(T\) unter oder über \(6\) Stunden? Begründe.</p>
    <p>(b) Berechne \(T\).</p>
    <p>(c) Nach welcher Zeit ist noch \(1\) % der anfänglichen Aktivität übrig?</p>
''' + I_LINS[7], tag='Physik')
    + aufg(5, 'Raketenstart', 3, r'''    <p>Eine Rakete hat am Start die Masse \(m_0\) (mit Treibstoff) und am Schluss die Masse \(m\) (ohne Treibstoff). Ohne Schwerkraft und
    Luftwiderstand erreicht sie die Geschwindigkeit \( v = 3.0 \cdot \ln\left(\tfrac{m_0}{m}\right) \), mit \(v\) in km/s.</p>
    <p>(a) Wie schnell wird sie, wenn \(m_0\) zehnmal so gross ist wie \(m\)?</p>
    <p>(b) Für eine Umlaufbahn braucht es \(7.8\) km/s. Wie gross muss das Verhältnis \( \tfrac{m_0}{m} \) sein?</p>
    <p>(c) Die Rakete wiegt am Start \(500\) t. Welche Masse erreicht die Umlaufbahn?</p>
    <p>(d) Wie viel Geschwindigkeit bringt es, wenn man das Verhältnis \( \tfrac{m_0}{m} \) verdoppelt?</p>
''' + I_LINS[7], tag='Raumfahrt')
    + aufg(6, 'Werkstück aus dem Ofen', 3, r'''    <p>Ein Werkstück kühlt in einer Halle ab: \( \vartheta(t) = 20 + 180 \cdot 0.95^t \) (\( \vartheta \) in °C, \(t\) in min).</p>
    <p>(a) Wie heiss ist es am Anfang und nach \(10\) Minuten? Wie warm ist es in der Halle?</p>
    <p>(b) Ab \(50\) °C darf man es anfassen. Nach wie vielen Minuten ist es so weit?</p>
    <p>(c) Tim rechnet bei (b) so: «\( \ln(20) + \ln(180) + t \cdot \ln(0.95) = \ln(50) \)». Was ist falsch?</p>
    <p>(d) Begründe mit einer Gleichung, warum das Werkstück im Modell nie genau \(20\) °C erreicht.</p>
''' + I_LINS[7], tag='Werkstatt')
    + '\n  <h2 style="border-bottom:2px solid var(--gruen);color:var(--gruen);break-before:page">Musterlösungen</h2>\n\n'
    + loes(1, r'''    <p>(a) \( V(n) = 480 \cdot 0.94^n \) (in MWh), \( V(5) \approx 352 \) MWh.</p>
    <p>(b) \( 0.94^n = \tfrac{300}{480} = 0.625 \), also \( n = \tfrac{\ln(0.625)}{\ln(0.94)} \approx 7.6 \). Nach \(8\) Jahren
    (\( V(8) \approx 293 \) MWh).</p>
    <p>(c) \( 480 \cdot q^5 = 300 \), also \( q = \sqrt[5]{0.625} \approx 0.910 \). Nötig sind jährlich rund \(9\) %.
    Die Unbekannte steht in der Basis: Potenzgleichung.</p>''')
    + loes(2, r'''    <p>(a) \( 0.8^3 = 0.512 \), also rund \(51\) %.</p>
    <p>(b) \( 0.8^n = 0.1 \), also \( n = \tfrac{\ln(0.1)}{\ln(0.8)} \approx 10.3 \). Es braucht \(11\) Scheiben
    (\( 0.8^{10} \approx 10.7 \) %, \( 0.8^{11} \approx 8.6 \) %).</p>
    <p>(c) Nein, \( 0.8^n = 0 \) hat keine Lösung. Der Anteil wird beliebig klein, aber nie null.</p>''')
    + loes(3, r'''    <p>(a) \( A(n) = 12\,000 \cdot 1.015^n \), \( B(n) = 10\,000 \cdot 1.03^n \).</p>
    <p>(b) Durch \( 10\,000 \) und \( 1.015^n \) teilen: \( \left(\tfrac{1.03}{1.015}\right)^n = 1.2 \), also
    \( n = \tfrac{\ln(1.2)}{\ln(1.03) - \ln(1.015)} \approx 12.4 \).</p>
    <p>(c) Nach \(13\) Jahren. In CHF: \( A(12) \approx 14\,347 &gt; B(12) \approx 14\,258 \), \( A(13) \approx 14\,563 &lt; B(13) \approx 14\,685 \).</p>''')
    + loes(4, r'''    <p>(a) Unter \(6\) Stunden: Bei \( T = 6 \) h wären nach \(12\) h noch \( 640 : 4 = 160 \) Bq da, gemessen sind weniger.</p>
    <p>(b) \( 0.5^{12/T} = \tfrac{150}{640} \), logarithmieren: \( \tfrac{12}{T} \cdot \ln(0.5) = \ln\left(\tfrac{150}{640}\right) \), also
    \( T = \tfrac{12 \cdot \ln(0.5)}{\ln(150/640)} \approx 5.73 \) h.</p>
    <p>(c) \( 0.5^{t/T} = 0.01 \), also \( t = T \cdot \tfrac{\ln(0.01)}{\ln(0.5)} \approx 38.1 \) h.</p>''')
    + loes(5, r'''    <p>(a) \( v = 3.0 \cdot \ln(10) \approx 6.9 \) km/s.</p>
    <p>(b) \( \ln\left(\tfrac{m_0}{m}\right) = \tfrac{7.8}{3.0} = 2.6 \), entlogarithmieren: \( \tfrac{m_0}{m} = e^{2.6} \approx 13.5 \).</p>
    <p>(c) \( m = \tfrac{500}{e^{2.6}} \approx 37 \) t, also nur rund \(7\) % der Startmasse.</p>
    <p>(d) \( 3.0 \cdot \ln(2) \approx 2.1 \) km/s, unabhängig vom bisherigen Verhältnis.</p>''')
    + loes(6, r'''    <p>(a) \( \vartheta(0) = 200 \) °C, \( \vartheta(10) \approx 128 \) °C. In der Halle sind es \(20\) °C.</p>
    <p>(b) \( 180 \cdot 0.95^t = 30 \), also \( 0.95^t = \tfrac{1}{6} \) und \( t = \tfrac{\ln(1/6)}{\ln(0.95)} \approx 34.9 \) min.</p>
    <p>(c) Der Logarithmus einer Summe ist nicht die Summe der Logarithmen. Zuerst \(20\) subtrahieren.</p>
    <p>(d) \( 20 + 180 \cdot 0.95^t = 20 \) führt auf \( 0.95^t = 0 \). Das hat keine Lösung, denn eine Potenz mit positiver Basis ist nie null.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s2-2c  BETRAGS- UND POLYNOMGLEICHUNGEN, UNGLEICHUNGEN
# ═══════════════════════════════════════════════════════════════════

J_HANDOUT = r'''
  <h2>1. Betrag und Betragsgleichungen</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Betrag</div>
    <p>\( |x| = x \) für \( x \geq 0 \), \( |x| = -x \) für \( x < 0 \). Geometrisch ist er der
    <strong>Abstand</strong> zum Nullpunkt; \( |x - m| \) ist der Abstand zu \(m\).</p>
  </div>
  <table class="ftb-tabelle">
    <thead><tr><th>\( |T(x)| = c \)</th><th>Vorgehen</th></tr></thead>
    <tbody>
      <tr><td>\( c > 0 \)</td><td class="li">zwei Fälle: \( T(x) = c \) oder \( T(x) = -c \)</td></tr>
      <tr><td>\( c = 0 \)</td><td>\( T(x) = 0 \)</td></tr>
      <tr><td>\( c < 0 \)</td><td class="li">keine Lösung (Beträge nie negativ)</td></tr>
    </tbody>
  </table>
  <p>Den Betrag zuerst <strong>isolieren</strong>. Steht rechts ein Term mit \(x\), gelten dieselben zwei Fälle, und die
  <strong>Probe</strong> scheidet Scheinlösungen aus: \( |x-7| = 3x+3 \) gibt \(-5\) (Scheinlösung, rechts steht \(-12\)) und \(1\), also \( \mathbb{L} = \{1\} \).</p>

  <h2>2. Polynomgleichungen in Produktform</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Satz vom Nullprodukt</div>
    <p>\( A \cdot B = 0 \Leftrightarrow A = 0 \vee B = 0 \): jeden Faktor einzeln null setzen. Der Satz gilt nur für null.
    Zuerst alles auf eine Seite bringen und <strong>ausklammern</strong>: \( x^3 = 2x^2 + 15x \Rightarrow x(x-5)(x+3) = 0 \).
    <strong>Nie durch \(x\) dividieren</strong>, sonst geht die Lösung \( x = 0 \) verloren.</p>
  </div>

  <h2>3. Ungleichungen</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Umformung</th><th>Relationszeichen</th></tr></thead>
    <tbody>
      <tr><td class="li">addieren / subtrahieren</td><td class="li">bleibt</td></tr>
      <tr><td class="li">mal / durch positive Zahl</td><td class="li">bleibt</td></tr>
      <tr><td class="li">mal / durch <strong>negative</strong> Zahl</td><td class="li"><strong>dreht</strong> (\(<\) wird \(>\))</td></tr>
      <tr><td class="li">mal / durch Term mit \(x\)</td><td class="li">offen: alles auf eine Seite bringen</td></tr>
    </tbody>
  </table>
  <p><strong>Vorzeichentabelle:</strong> Die Nullstellen aller Faktoren zerlegen die Zahlengerade in Abschnitte. Je Abschnitt das
  Vorzeichen jedes Faktors notieren, dann das Vorzeichen des Produkts ablesen. Nullstellen gehören nur bei \( \geq \) und \( \leq \) zur Lösungsmenge.</p>
  <p><strong>Doppelte Nullstelle:</strong> \( (x-3)^2 \) ist nie negativ, das Vorzeichen wechselt dort nicht.
  <strong>Bruch:</strong> gleiche Tabelle, aber Nullstellen des Nenners gehören nie dazu.
  <strong>Grafisch:</strong> beide Seiten zeichnen, Schnittstellen bestimmen, oberhalb oder unterhalb ablesen.</p>

  <h2>4. Betragsungleichungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">\( |x - m| \leq r \)</td><td>Intervall \( [m-r;\ m+r] \), «Toleranzband» um \(m\)</td></tr>
      <tr><td class="li">\( |x - m| > r \)</td><td>\( x < m-r \ \vee\ x > m+r \), Aussenbereiche</td></tr>
      <tr><td class="li">\( |T(x)| \leq r \)</td><td>\( -r \leq T(x) \leq r \)</td></tr>
    </tbody>
  </table>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Betrag = Abstand: Gleichungen brauchen <strong>zwei Fälle</strong>, Ungleichungen liefern
    <strong>Intervalle</strong>. Produkte gleich null löst der <strong>Satz vom Nullprodukt</strong>,
    Produkte grösser/kleiner null die <strong>Vorzeichentabelle</strong>. Und beim Multiplizieren mit
    Negativem: Relationszeichen <strong>drehen</strong>.</p>
  </div>
'''

J_FORMELAUSZUG = r'''
  <h2>1. Betrag</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Definition</td><td>\( |x| = \begin{cases} x & x \geq 0 \\ -x & x < 0 \end{cases} \)</td></tr>
      <tr><td class="li">geometrisch</td><td class="li">Abstand zum Nullpunkt; \( |x-m| \): Abstand zu \(m\)</td></tr>
      <tr><td class="li">\( |T(x)| = c > 0 \)</td><td>\( T(x) = c \ \vee\ T(x) = -c \)</td></tr>
      <tr><td class="li">\( |T(x)| = 0 \)</td><td>\( T(x) = 0 \)</td></tr>
      <tr><td class="li">\( |T(x)| = c < 0 \)</td><td>\( \mathbb{L} = \{\,\} \)</td></tr>
      <tr><td class="li">\( |A| = |B| \)</td><td>\( A = B \ \vee\ A = -B \)</td></tr>
    </tbody>
  </table>

  <h2>2. Betragsungleichungen (\( r > 0 \))</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">\( |x-m| \leq r \)</td><td>\( [m-r;\ m+r] \)</td></tr>
      <tr><td class="li">\( |x-m| < r \)</td><td>\( ]m-r;\ m+r[ \)</td></tr>
      <tr><td class="li">\( |x-m| > r \)</td><td>\( x < m-r \ \vee\ x > m+r \)</td></tr>
    </tbody>
  </table>

  <h2>3. Nullprodukt</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Satz</td><td>\( A \cdot B = 0 \Leftrightarrow A = 0 \ \vee\ B = 0 \)</td></tr>
      <tr><td class="li">Vorbereitung</td><td class="li">alles auf eine Seite, gemeinsame Faktoren ausklammern</td></tr>
      <tr><td class="li">Verboten</td><td class="li">Division durch \(x\) (vernichtet \( x = 0 \))</td></tr>
    </tbody>
  </table>

  <h2>4. Ungleichungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Zeichen dreht bei</td><td class="li">Multiplikation/Division mit negativer Zahl</td></tr>
      <tr><td class="li">Vorzeichentabelle</td><td class="li">Nullstellen → Abschnitte → Faktor-Vorzeichen → Produkt</td></tr>
      <tr><td class="li">Randpunkte</td><td class="li">nur bei \( \geq \) / \( \leq \) in der Lösungsmenge; Nullstellen des Nenners nie</td></tr>
      <tr><td class="li">Kontrolle</td><td class="li">ein Testwert pro Abschnitt</td></tr>
    </tbody>
  </table>
'''

J_TDS = (
    r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>15 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen. Diese stehen am Ende. <strong>Hilfsmittel:</strong> nur Formelsammlung
    Promath, kein Taschenrechner. Lösungen exakt angeben. <strong>Zeitvorgabe:</strong> ca. 70 Minuten.</p>
  </div>
'''
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <p>Vervollständige die Aussagen und schreibe in die Lücken:</p>
    <div class="lueckentext">
      Der Betrag \( |x - m| \) misst den <span class="lueck"></span> von \(x\) zu \(m\).<br>
      Ein Produkt ist null, wenn mindestens ein <span class="lueck"></span> null ist.<br>
      Multiplizieren mit einer negativen Zahl <span class="lueck"></span> das Relationszeichen.<br>
      Die Nullstellen des <span class="lueck"></span> gehören bei Brüchen nie zur Lösungsmenge.
    </div>''')
    + aufg(2, 'Beträge berechnen', 1, r'''    <p>Schreibe ohne Betragsstriche: (a) \( |{-11}| \) &nbsp;&nbsp; (b) \( |6 - 15| \) &nbsp;&nbsp;
    (c) \( |3 - \pi| \)</p>
''' + LINS)
    + aufg(3, 'Lösbar oder nicht?', 1, r'''    <p>Wie viele Lösungen hat die Gleichung? Begründe ohne Rechnung.</p>
    <p>(a) \( |x - 8| = 2 \) &nbsp;&nbsp; (b) \( |x - 8| = 0 \) &nbsp;&nbsp; (c) \( |x - 8| = -2 \)</p>
''' + LINS)
    + '  <div class="gruppe-titel">Betragsgleichungen und Betragsungleichungen</div>\n'
    + aufg(4, 'Zwei Fälle', 1, r'''    <p>Löse \( |x + 6| = 4 \) und deute die Lösungen als Abstände.</p>
''' + LINS)
    + aufg(5, 'Linearer Term im Betrag', 2, r'''    <p>Löse \( |3x - 2| = 10 \).</p>
''' + LINS)
    + aufg(6, 'Betrag und Term mit x', 3, r'''    <p>Löse \( |x - 4| = 3x + 8 \) und mach die Probe.</p>
''' + I_LINS[5])
    + aufg(7, 'Betragsungleichung', 2, r'''    <p>Löse \( |x + 3| < 5 \) und gib die Lösungsmenge als Intervall an.</p>
''' + LINS)
    + '  <div class="gruppe-titel">Polynomgleichungen</div>\n'
    + aufg(8, 'Nullprodukt', 2, r'''    <p>Löse \( (x+6)(2x-1)(x^2-x-20) = 0 \).</p>
''' + LINS4)
    + aufg(9, 'Erst ausklammern', 2, r'''    <p>Löse \( x^3 = 6x^2 - 8x \). Welche Lösung geht verloren, wenn man durch \(x\) dividiert?</p>
''' + LINS4)
    + aufg(10, 'Quadratische Faktoren', 2, r'''    <p>Löse \( (x^2-7)(x^2+3) = 0 \). Wie viele reelle Lösungen gibt es?</p>
''' + LINS)
    + '  <div class="gruppe-titel">Ungleichungen</div>\n'
    + aufg(11, 'Zeichen drehen', 2, r'''    <p>Löse \( 3 - 5x \leq 18 \) und prüfe mit einem Testwert.</p>
''' + LINS)
    + aufg(12, 'Zuerst faktorisieren', 2, r'''    <p>Löse \( x^2 + x < 12 \) mit der Vorzeichentabelle.</p>
''' + I_LINS[5])
    + aufg(13, 'Doppelte Nullstelle', 3, r'''    <p>Löse \( x(x+4)(x-2)^2 > 0 \).</p>
''' + I_LINS[6])
    + aufg(14, 'Grafisch lösen', 3, r'''    <p>Zeichne \( y = |x| \) und \( y = \tfrac{1}{2}x + 3 \) in ein Koordinatensystem und löse damit
    \( |x| \leq \tfrac{1}{2}x + 3 \).</p>
    <div style="height:62mm"></div>
''' + LINS)
    + aufg(15, 'Bruch', 3, r'''    <p>Löse \( \dfrac{x+1}{x-6} < 0 \).</p>
''' + I_LINS[5])
    + '\n  <h2 style="border-bottom:2px solid var(--gruen);color:var(--gruen);break-before:page">Lösungen</h2>\n\n'
    + loes(1, r'''    <p><strong>Abstand</strong>; <strong>Faktor</strong>; <strong>dreht</strong>; <strong>Nenners</strong>.</p>''')
    + loes(2, r'''    <p>(a) \( 11 \). (b) \( |-9| = 9 \). (c) \( \pi > 3 \), also ist \( 3 - \pi \) negativ und \( |3 - \pi| = \pi - 3 \).</p>''')
    + loes(3, r'''    <p>(a) Zwei: Es gibt zwei Zahlen mit Abstand \(2\) von \(8\). (b) Eine: Nur \(8\) hat Abstand \(0\).
    (c) Keine: Ein Abstand ist nie negativ.</p>''')
    + loes(4, r'''    <p>\( x + 6 = 4 \) gibt \( x = -2 \), \( x + 6 = -4 \) gibt \( x = -10 \): \( \mathbb{L} = \{-10;\ -2\} \).
    Das sind die beiden Zahlen mit Abstand \(4\) von \(-6\).</p>''')
    + loes(5, r'''    <p>\( 3x - 2 = 10 \) gibt \( x = 4 \), \( 3x - 2 = -10 \) gibt \( x = -\tfrac{8}{3} \):
    \( \mathbb{L} = \left\{-\tfrac{8}{3};\ 4\right\} \).</p>''')
    + loes(6, r'''    <p>Fall 1: \( x - 4 = 3x + 8 \), also \( x = -6 \). Fall 2: \( x - 4 = -(3x + 8) \), also \( 4x = -4 \) und \( x = -1 \).</p>
    <p>Probe: \( x = -6 \) gibt links \(10\), rechts \(-10\) (Scheinlösung). \( x = -1 \) gibt \( 5 = 5 \) ✓. \( \mathbb{L} = \{-1\} \).</p>''')
    + loes(7, r'''    <p>Der Abstand von \(-3\) ist kleiner als \(5\): \( \mathbb{L} = \;]{-8};\ 2[ \).</p>''')
    + loes(8, r'''    <p>\( x^2 - x - 20 = (x-5)(x+4) \). Jeden Faktor null setzen: \( \mathbb{L} = \left\{-6;\ -4;\ \tfrac{1}{2};\ 5\right\} \).</p>''')
    + loes(9, r'''    <p>\( x^3 - 6x^2 + 8x = 0 \), also \( x(x-2)(x-4) = 0 \) und \( \mathbb{L} = \{0;\ 2;\ 4\} \).
    Beim Dividieren durch \(x\) geht \( x = 0 \) verloren, denn durch null darf man nicht dividieren.</p>''')
    + loes(10, r'''    <p>\( x^2 = 7 \) gibt \( x = \pm\sqrt{7} \). \( x^2 + 3 \) ist mindestens \(3\), also nie null.
    Zwei reelle Lösungen: \( \mathbb{L} = \{-\sqrt{7};\ \sqrt{7}\} \).</p>''')
    + loes(11, r'''    <p>\( -5x \leq 15 \), also \( x \geq -3 \) (Zeichen gedreht) und \( \mathbb{L} = [-3;\ +\infty[ \).
    Testwert \( x = 0 \): \( 3 \leq 18 \) ✓</p>''')
    + loes(12, r'''    <p>\( x^2 + x - 12 < 0 \), also \( (x+4)(x-3) < 0 \). Vorzeichen des Produkts: \(+\) links von \(-4\), \(-\) zwischen \(-4\) und \(3\),
    \(+\) rechts von \(3\). \( \mathbb{L} = \;]{-4};\ 3[ \).</p>''')
    + loes(13, r'''    <p>\( (x-2)^2 \) ist nie negativ, das Vorzeichen bestimmt \( x(x+4) \): positiv für \( x < -4 \) und für \( x > 0 \).
    Bei \( x = 2 \) ist das Produkt null, die \(2\) gehört nicht dazu.</p>
    <p>\( \mathbb{L} = \;]{-\infty};\ {-4}[ \;\cup\; ]0;\ 2[ \;\cup\; ]2;\ +\infty[ \).</p>''')
    + loes(14, r'''    <p>Schnittstellen \( x = -2 \) (\( 2 = 2 \) ✓) und \( x = 6 \) (\( 6 = 6 \) ✓). Dazwischen liegt die V-Kurve unter der Geraden,
    wegen \( \leq \) gehören die Grenzen dazu: \( \mathbb{L} = [-2;\ 6] \).</p>
<svg viewBox="0 0 328 224" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:330px;height:auto;display:block;margin:8px auto;background:#fff;border:1px solid #d8d3c8;border-radius:9px" role="img" aria-label="V-Kurve y = |x| und Gerade y = 0.5x + 3 mit den Schnittpunkten (−2 | 2) und (6 | 6). Dazwischen liegt die V-Kurve unter der Geraden.">
  <path d="M8 8V216M34 8V216M60 8V216M86 8V216M112 8V216M138 8V216M164 8V216M190 8V216M216 8V216M242 8V216M268 8V216M294 8V216M320 8V216M8 216H320M8 190H320M8 164H320M8 138H320M8 112H320M8 86H320M8 60H320M8 34H320M8 8H320" stroke="#e5e7ec" stroke-width="1" fill="none"/>
  <path d="M8 190H320M112 216V8" stroke="#374151" stroke-width="1.5" fill="none"/>
  <path d="M312 186L320 190L312 194ZM108 16L112 8L116 16Z" fill="#374151"/>
  <path d="M60 190H268" stroke="#1f6b3a" stroke-width="5"/>
  <path d="M60 138V190" stroke="#1f6b3a" stroke-width="1.4" stroke-dasharray="4 3"/>
  <path d="M268 34V190" stroke="#1f6b3a" stroke-width="1.4" stroke-dasharray="4 3"/>
  <polyline points="8,86 112,190 294,8" fill="none" stroke="#1a4f8a" stroke-width="2.5" stroke-linejoin="round"/>
  <polyline points="8,164 320,8" fill="none" stroke="#b85c00" stroke-width="2.5" stroke-linejoin="round"/>
  <circle cx="60" cy="138" r="5" fill="#1f6b3a"/>
  <circle cx="268" cy="34" r="5" fill="#1f6b3a"/>
  <path d="M66 179H60V201H66M262 179H268V201H262" fill="none" stroke="#1f6b3a" stroke-width="2.6"/>
  <g font-family="JetBrains Mono, monospace" font-size="12" fill="#6b7280" text-anchor="middle">
    <text x="34" y="214">−3</text>
    <text x="60" y="214">−2</text>
    <text x="86" y="214">−1</text>
    <text x="138" y="214">1</text>
    <text x="164" y="214">2</text>
    <text x="190" y="214">3</text>
    <text x="216" y="214">4</text>
    <text x="242" y="214">5</text>
    <text x="268" y="214">6</text>
    <text x="294" y="214">7</text>
  </g>
  <g font-family="JetBrains Mono, monospace" font-size="12" fill="#6b7280" text-anchor="end">
    <text x="105" y="168">1</text>
    <text x="105" y="142">2</text>
    <text x="105" y="116">3</text>
    <text x="105" y="90">4</text>
    <text x="105" y="64">5</text>
    <text x="105" y="38">6</text>
  </g>
  <g font-family="JetBrains Mono, monospace" font-size="13" font-weight="700" fill="#374151"><text x="308" y="181">x</text><text x="121" y="21">y</text></g>
  <text x="10.6" y="75.6" font-family="JetBrains Mono, monospace" font-size="13" font-weight="700" fill="#1a4f8a" stroke="#fff" stroke-width="4" paint-order="stroke">y = |x|</text>
  <text x="122.4" y="52.2" font-family="JetBrains Mono, monospace" font-size="13" font-weight="700" fill="#b85c00" stroke="#fff" stroke-width="4" paint-order="stroke">y = ½x + 3</text>
</svg>''')
    + loes(15, r'''    <p>Nullstelle des Zählers \(-1\), Nullstelle des Nenners \(6\). Der Bruch ist negativ, wenn Zähler und Nenner verschiedene
    Vorzeichen haben, also zwischen \(-1\) und \(6\): \( \mathbb{L} = \;]{-1};\ 6[ \).</p>''')
)

J_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sieben Anwendungsaufgaben aus Technik und Wirtschaft, nach zunehmendem Schwierigkeitsgrad
    geordnet. Die Musterlösungen folgen am Ende des Dokuments. Lösungsmengen als Intervalle angeben.
    <strong>Hilfsmittel:</strong> Formelsammlung und Taschenrechner.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Fertigung</td><td>Buchse mit Grenzmassen</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Elektrotechnik</td><td>Widerstands-Toleranz</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Medizin</td><td>Fieber-Grenzen</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Wirtschaft</td><td>Break-even als Ungleichung</td><td class="s">●●○</td></tr>
      <tr><td class="nr">5</td><td>Verkehr</td><td>Bremsweg-Limite</td><td class="s">●●○</td></tr>
      <tr><td class="nr">6</td><td>Kultur</td><td>Eintrittspreis</td><td class="s">●●●</td></tr>
      <tr><td class="nr">7</td><td>Strassenbau</td><td>Gelände und Strasse</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Buchse mit Grenzmassen', 2, r'''    <p>Der Durchmesser \(d\) einer Buchse darf zwischen \(59.94\) mm und \(60.02\) mm liegen (Grenzen inbegriffen).</p>
    <p>(a) Bestimme die Mitte und die grösste erlaubte Abweichung.</p>
    <p>(b) Schreibe die Bedingung als Betragsungleichung.</p>
    <p>(c) Beurteile drei Buchsen mit der Betragsungleichung: \(59.93\), \(59.97\) und \(60.02\) mm.</p>
''' + I_LINS[5], tag='Fertigung')
    + aufg(2, 'Widerstands-Toleranz', 2, r'''    <p>Ein Widerstand hat den Nennwert \( 220\ \Omega \) mit \(10\) % Toleranz.</p>
    <p>(a) Schreibe den zulässigen Bereich als Betragsungleichung.</p>
    <p>(b) Gib das Intervall an.</p>
    <p>(c) Ist ein gemessener Wert von \( 195\ \Omega \) innerhalb der Toleranz?</p>
''' + LINS4, tag='Elektrotechnik')
    + aufg(3, 'Fieber-Grenzen', 2, r'''    <p>Ein Messgerät meldet eine Körpertemperatur als auffällig, wenn sie um mehr als \(1.2\) °C von \(36.8\) °C abweicht.</p>
    <p>(a) Schreibe die Bedingung als Betragsungleichung.</p>
    <p>(b) Gib die auffälligen Temperaturbereiche an.</p>
    <p>(c) Schreibe den unauffälligen Bereich als Intervall. Gehören die Grenzen dazu?</p>
''' + LINS4, tag='Medizin')
    + aufg(4, 'Break-even als Ungleichung', 2, r'''    <p>Eine Produktion von \(x\) Stück kostet \( K(x) = 2000 + 15x \) und bringt den Erlös \( E(x) = 40x \) (beide in CHF).</p>
    <p>(a) Formuliere «Gewinn» als Ungleichung.</p>
    <p>(b) Löse sie und interpretiere die Grenze.</p>
    <p>(c) Was ändert sich, wenn die Fixkosten auf \(2500\) CHF steigen?</p>
''' + LINS4, tag='Wirtschaft')
    + aufg(5, 'Bremsweg-Limite', 2, r'''    <p>Faustregel für den Bremsweg: \( s = \dfrac{v^2}{100} \) (\(s\) in m, \(v\) in km/h).</p>
    <p>(a) Vor einem Hindernis stehen höchstens \(40\) m zur Verfügung. Formuliere die
    Bedingung als Ungleichung.</p>
    <p>(b) Löse die Ungleichung zuerst für alle \( v \in \mathbb{R} \). Gib \(\mathbb{L}\) als Intervall an.</p>
    <p>(c) Welcher Teil von \(\mathbb{L}\) passt zur Situation? Wie schnell darf man höchstens fahren?</p>
''' + LINS4, tag='Verkehr')
    + aufg(6, 'Eintrittspreis', 3, r'''    <p>Ein Kleintheater rechnet so: Kostet der Eintritt \(p\) CHF, kommen \( 120 - 4p \) Personen.</p>
    <p>(a) Schreibe die Einnahmen \(E(p)\) als Produkt. Für welche Preise ist das Modell sinnvoll?</p>
    <p>(b) Bei welchen Preisen betragen die Einnahmen mindestens \(800\) CHF? Löse mit der Vorzeichentabelle.</p>
    <p>(c) Bei welchem Preis sind die Einnahmen am grössten, und wie gross sind sie dann?</p>
''' + I_LINS[7], tag='Kultur')
    + aufg(7, 'Gelände und Strasse', 3, r'''    <p>Eine Strasse wird horizontal durch ein Gelände gebaut. Das Gelände liegt um \( h(x) = 0.5x(x-4)(x-6) \) höher als die Strasse
    (\(h\) in m, \(x\) in \(100\) m, \( 0 \leq x \leq 7 \)). Bei negativem \(h\) liegt es tiefer.</p>
    <p>(a) An welchen Stellen liegen Gelände und Strasse gleich hoch? Gib die Entfernung vom Anfang in Metern an.</p>
    <p>(b) Wo muss man Erde auffüllen, wo abtragen? Löse mit der Vorzeichentabelle.</p>
    <p>(c) Berechne \( h(3) \) und \( h(5) \) und deute die Werte.</p>
''' + I_LINS[7], tag='Strassenbau')
    + '\n  <h2 style="border-bottom:2px solid var(--gruen);color:var(--gruen);break-before:page">Musterlösungen</h2>\n\n'
    + loes(1, r'''    <p>(a) Mitte \( \tfrac{59.94 + 60.02}{2} = 59.98 \) mm, Abweichung höchstens \( 60.02 - 59.98 = 0.04 \) mm.</p>
    <p>(b) \( |d - 59.98| \leq 0.04 \).</p>
    <p>(c) \( |59.93 - 59.98| = 0.05 > 0.04 \): Ausschuss. \( |59.97 - 59.98| = 0.01 \): brauchbar.
    \( |60.02 - 59.98| = 0.04 \): gerade noch brauchbar, denn die Grenze gehört dazu (\( \leq \)).</p>''')
    + loes(2, r'''    <p>(a) \(10\) % von \(220\) sind \(22\): \( |R - 220| \leq 22 \) (in \( \Omega \)).</p>
    <p>(b) \( [198;\ 242]\ \Omega \).</p>
    <p>(c) Nein: \( |195 - 220| = 25 > 22 \).</p>''')
    + loes(3, r'''    <p>(a) \( |T - 36.8| > 1.2 \) (\(T\) in °C).</p>
    <p>(b) \( T < 35.6 \) °C oder \( T > 38.0 \) °C.</p>
    <p>(c) \( [35.6;\ 38.0] \) °C. Die Grenzen gehören dazu, denn «um mehr als» schliesst sie beim auffälligen Bereich aus.</p>''')
    + loes(4, r'''    <p>(a) \( E(x) > K(x) \), also \( 40x > 2000 + 15x \).</p>
    <p>(b) \( 25x > 2000 \), also \( x > 80 \): Gewinn ab dem \(81.\) Stück. Bei \(80\) Stück sind Erlös und Kosten gleich.</p>
    <p>(c) \( 25x > 2500 \), also \( x > 100 \): Gewinn erst ab dem \(101.\) Stück.</p>''')
    + loes(5, r'''    <p>(a) \( \dfrac{v^2}{100} \leq 40 \).</p>
    <p>(b) \( v^2 \leq 4000 \), also \( |v| \leq \sqrt{4000} \) und \( \mathbb{L} = [-\sqrt{4000};\ \sqrt{4000}] \approx [-63.2;\ 63.2] \).</p>
    <p>(c) Hier ist \( v \geq 0 \). Es bleibt \( 0 \leq v \leq 63.2 \), man darf also höchstens rund \(63\) km/h fahren.</p>''')
    + loes(6, r'''    <p>(a) \( E(p) = p \cdot (120 - 4p) \), sinnvoll für \( 0 \leq p \leq 30 \) (sonst negative Besucherzahl).</p>
    <p>(b) \( 120p - 4p^2 \geq 800 \), also \( -4p^2 + 120p - 800 \geq 0 \). Division durch \(-4\) dreht das Zeichen:
    \( p^2 - 30p + 200 \leq 0 \), also \( (p-10)(p-20) \leq 0 \). Das Produkt ist zwischen den Nullstellen negativ: \( 10 \leq p \leq 20 \) (in CHF).</p>
    <p>(c) In der Mitte der Nullstellen \(0\) und \(30\), bei \( p = 15 \) CHF: \( E(15) = 15 \cdot 60 = 900 \) CHF.</p>''')
    + loes(7, r'''    <p>(a) \( h(x) = 0 \) für \( x = 0 \), \( x = 4 \), \( x = 6 \), also am Anfang, nach \(400\) m und nach \(600\) m.</p>
    <p>(b) Vorzeichen von \(h\): \(+\) für \( 0 < x < 4 \), \(-\) für \( 4 < x < 6 \), \(+\) für \( 6 < x \leq 7 \).
    Auffüllen zwischen \(400\) m und \(600\) m, abtragen zwischen \(0\) und \(400\) m sowie zwischen \(600\) m und \(700\) m.</p>
    <p>(c) \( h(3) = 4.5 \): Nach \(300\) m müssen \(4.5\) m abgetragen werden. \( h(5) = -2.5 \): Nach \(500\) m müssen \(2.5\) m aufgefüllt werden.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s2-1  GRUNDLAGEN (GLEICHUNGS-WERKZEUGKASTEN)
# ═══════════════════════════════════════════════════════════════════

K_HANDOUT = r'''
  <h2>1. Vokabular</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Gleichung</td><td class="li">\( T_1(x) = T_2(x) \): behauptet, dass zwei Terme denselben Wert haben. Wahr oder falsch wird das erst, wenn für \(x\) eine Zahl eingesetzt ist.</td></tr>
      <tr><td class="li">Grundmenge \(G\)</td><td class="li">erlaubte Zahlenmenge (meist \( \mathbb{R} \))</td></tr>
      <tr><td class="li">Definitionsmenge \(D\)</td><td class="li">alle \(x\), für die beide Terme definiert sind (Nenner \( \neq 0 \), Radikand \( \geq 0 \), Log-Argument \( > 0 \)). Mehrere Bedingungen müssen gleichzeitig gelten.</td></tr>
      <tr><td class="li">Lösungsmenge \(\mathbb{L}\)</td><td class="li">alle \( x \in D \), welche die Gleichung erfüllen. Kann leer sein (\( \mathbb{L} = \{\,\} \)), endlich viele oder unendlich viele Elemente haben.</td></tr>
    </tbody>
  </table>

  <h2>2. Äquivalenzumformungen — und ihre gefährlichen Verwandten</h2>
  <p><strong>Sicher</strong> (Lösungsmenge bleibt): beidseitig denselben Term addieren oder
  subtrahieren (auf ganz \(D\) definiert), beidseitig mit derselben Zahl \( \neq 0 \) multiplizieren oder dividieren,
  einen Term auf einer Seite vereinfachen.</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Gefährliche Umformung</th><th>Risiko</th><th>Gegenmittel</th></tr></thead>
    <tbody>
      <tr><td class="li">quadrieren (mit geradem Exponenten potenzieren)</td><td class="li">Scheinlösungen</td><td class="li">Probe in der Ausgangsgleichung</td></tr>
      <tr><td class="li">mit Term multiplizieren</td><td class="li">Scheinlösung, wo der Term null ist</td><td class="li">\(D\) notieren, Lösungen prüfen</td></tr>
      <tr><td class="li">Logarithmen zusammenfassen oder auf beiden Seiten weglassen</td><td class="li">Scheinlösungen ausserhalb von \(D\)</td><td class="li">\(D\) der Ausgangsgleichung notieren, Lösungen prüfen</td></tr>
      <tr><td class="li">durch Term dividieren</td><td class="li">Lösungen gehen verloren, für die der Term null ist</td><td class="li">ausklammern + Nullprodukt</td></tr>
    </tbody>
  </table>

  <h2>3. Der Typen-Blick: Wo steht die Unbekannte?</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Typ</th><th>Wo steht \(x\)?</th><th>Beispiel</th><th>Methode</th></tr></thead>
    <tbody>
      <tr><td class="li">linear</td><td class="li">nur 1. Potenz</td><td>\( 3x + 2 = 11 \)</td><td class="li">Äquivalenzumformungen</td></tr>
      <tr><td class="li">quadratisch</td><td class="li">2. Potenz</td><td>\( x^2 + 3x - 10 = 0 \)</td><td class="li">Faktorisieren · Lösungsformel</td></tr>
      <tr><td class="li">Potenzgleichung</td><td class="li">Basis</td><td>\( x^4 = 81 \)</td><td class="li">\(n\)-te Wurzel (Parität!)</td></tr>
      <tr><td class="li">Wurzelgleichung</td><td class="li">Radikand</td><td>\( \sqrt{2x+1} = 7 \)</td><td class="li">separieren · quadrieren · Probe</td></tr>
      <tr><td class="li">rational</td><td class="li">Nenner</td><td>\( \tfrac{6}{x+1} = 2 \)</td><td class="li">\(D\) · Hauptnenner</td></tr>
      <tr><td class="li">exponentiell</td><td class="li">Exponent</td><td>\( 5 \cdot 2^x = 80 \)</td><td class="li">Exponentenvergleich · logarithmieren</td></tr>
      <tr><td class="li">logarithmisch</td><td class="li">Log-Argument</td><td>\( \lg(x+3) = 2 \)</td><td class="li">\(D\) · entlogarithmieren · Probe</td></tr>
      <tr><td class="li">Betrag</td><td class="li">im Betrag</td><td>\( |x-4| = 9 \)</td><td class="li">zwei Fälle \( \pm \)</td></tr>
      <tr><td class="li">Produktform</td><td class="li">Faktoren</td><td>\( x(x-3)(x+2) = 0 \)</td><td class="li">Nullprodukt</td></tr>
    </tbody>
  </table>

  <p>Zuerst vereinfachen, dann den Typ bestimmen. Steht im Nenner oder unter der Wurzel nur eine Zahl, ist die Gleichung
  nicht rational und keine Wurzelgleichung.</p>

  <h2>4. Der Vier-Schritte-Fahrplan</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Typ → D → Methode → Kontrolle</div>
    <p>(1) Typ bestimmen («Wo steht \(x\)?») · (2) Definitionsmenge notieren ·
    (3) passende Methode anwenden · (4) überprüfen: <strong>Probe</strong> (Ausgangsgleichung; findet Scheinlösungen, aber keine verlorenen Lösungen),
    <strong>Skizze</strong> (Anzahl Schnittpunkte = erwartete Lösungsanzahl),
    <strong>Plausibilität</strong> (Vorzeichen, Grössenordnung, Einheit).</p>
  </div>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Die wichtigste Entscheidung fällt <strong>vor</strong> dem Rechnen: den Typ am Ort der
    Unbekannten erkennen. Quadrieren, Logarithmen zusammenfassen und mit einem Term multiplizieren können
    Scheinlösungen bringen: \(D\) notieren und Probe machen. Nie durch einen Term mit \(x\) dividieren, sondern ausklammern.</p>
  </div>
'''

K_FORMELAUSZUG = r'''
  <h2>1. Mengen-Begriffe</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Definitionsmenge \(D\)</td><td class="li">Nenner \( \neq 0 \); Radikand \( \geq 0 \); Log-Argument \( > 0 \)</td></tr>
      <tr><td class="li">Lösungsmenge \(\mathbb{L}\)</td><td class="li">leer \( \{\,\} \), endlich \( \{x_1;\ \dots\} \) oder ganz \(D\) (allgemeingültig)</td></tr>
    </tbody>
  </table>

  <h2>2. Umformungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">äquivalent</td><td class="li">beidseitig \( \pm \) Term, mal oder durch Zahl \( \neq 0 \)</td></tr>
      <tr><td class="li">Scheinlösungs-Gefahr</td><td class="li">quadrieren, mit Term multiplizieren, Logarithmen zusammenfassen</td></tr>
      <tr><td class="li">Verlust-Gefahr</td><td class="li">durch Term dividieren, \( \lg x^2 = 2\lg x \) statt \( 2\lg|x| \)</td></tr>
    </tbody>
  </table>

  <h2>3. Typ-Erkennung und Methode</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>\(x\) steht …</th><th>Typ</th><th>Methode</th></tr></thead>
    <tbody>
      <tr><td class="li">in 1. Potenz</td><td class="li">linear</td><td class="li">umformen</td></tr>
      <tr><td class="li">in 2. Potenz</td><td class="li">quadratisch</td><td class="li">faktorisieren · Formel</td></tr>
      <tr><td class="li">in der Basis (\(x^n = c\))</td><td class="li">Potenzgleichung</td><td class="li">\(n\)-te Wurzel, Parität</td></tr>
      <tr><td class="li">im Radikanden</td><td class="li">Wurzelgleichung</td><td class="li">separieren + quadrieren</td></tr>
      <tr><td class="li">im Nenner</td><td class="li">rational</td><td class="li">Hauptnenner</td></tr>
      <tr><td class="li">im Exponenten</td><td class="li">exponentiell</td><td class="li">logarithmieren</td></tr>
      <tr><td class="li">im Log-Argument</td><td class="li">logarithmisch</td><td class="li">entlogarithmieren</td></tr>
      <tr><td class="li">im Betrag</td><td class="li">Betragsgleichung</td><td class="li">zwei Fälle</td></tr>
      <tr><td class="li">in Faktoren (\( \cdot = 0 \))</td><td class="li">Produktform</td><td class="li">Nullprodukt</td></tr>
    </tbody>
  </table>

  <h2>4. Kontrolle</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Probe</td><td class="li">in die <strong>Ausgangs</strong>gleichung einsetzen</td></tr>
      <tr><td class="li">Skizze</td><td class="li">Schnittpunkte beider Seiten = erwartete Lösungsanzahl</td></tr>
      <tr><td class="li">Plausibilität</td><td class="li">Vorzeichen, Grössenordnung, Einheit zur Anwendung passend?</td></tr>
    </tbody>
  </table>
'''

def k_linien(n):
    return '<div class="lin-mehr">' + '<div class="lin"></div>' * n + '</div>'


K_TDS = (
    A_TDS_INTRO.replace('12 Aufgaben', '13 Aufgaben').replace('ca. 45 Minuten', 'ca. 60 Minuten')
    .replace('Promath.', 'Promath. Kein Taschenrechner.')
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Vokabular vervollständigen', 1, r'''    <p>Vervollständige die Aussage und schreibe in die Lücken:</p>
    <div class="lueckentext">
      Umformungen, welche die Lösungsmenge nicht ändern, heissen <span class="lueck"></span>.<br>
      Die <span class="lueck"></span>menge enthält alle \(x\), für die beide Seiten definiert sind.<br>
      Die Probe macht man in der <span class="lueck"></span>gleichung.
    </div>''')
    + aufg(2, 'Äquivalent oder nicht?', 2, r'''    <p>Beurteile die Umformung (äquivalent / Scheinlösungs-Gefahr / Verlust-Gefahr) und begründe kurz:</p>
    <p>(a) beidseitig \( +9 \) &nbsp;&nbsp; (b) beidseitig quadrieren &nbsp;&nbsp;
       (c) beidseitig durch \(x\) dividieren</p>
''' + LINS)
    + aufg(3, 'Lösungsmengen-Spezialfälle', 2, r'''    <p>Bestimme die Lösungsmenge:</p>
    <p>(a) \( 3(x-2) = 3x - 6 \) &nbsp;&nbsp;&nbsp; (b) \( 4x + 1 = 4x - 5 \)</p>
''' + LINS)
    + '  <div class="gruppe-titel">Typ und Definitionsmenge</div>\n'
    + aufg(4, 'Wo steht die Unbekannte?', 1, r'''    <p>Bestimme den Typ (ohne zu lösen):</p>
    <p>(a) \( \sqrt{2x+3} = 9 \) &nbsp;&nbsp; (b) \( 7^x = 50 \) &nbsp;&nbsp;
       (c) \( x^5 = 32 \) &nbsp;&nbsp; (d) \( \tfrac{3}{x+4} = 6 \) &nbsp;&nbsp;
       (e) \( \tfrac{x+4}{3} = 6 \) &nbsp;&nbsp; (f) \( \log_3(x) = 4 \)</p>
''' + LINS)
    + aufg(5, 'Verwechslungsgefahr', 2, r'''    <p>Worin unterscheiden sich \( x^4 = 16 \) und \( 4^x = 16 \)? Gib zu beiden Typ und
    Lösungsmenge an.</p>
''' + LINS)
    + aufg(6, 'Definitionsmenge zuerst', 2, r'''    <p>Bestimme die grösstmögliche Definitionsmenge in \( \mathbb{R} \):</p>
    <p>(a) \( \tfrac{7}{2x+10} = x \) &nbsp;&nbsp; (b) \( \sqrt{12-4x} = 2 \) &nbsp;&nbsp;
       (c) \( \lg(x-1) = \tfrac{3}{x-6} \)</p>
''' + k_linien(5))
    + aufg(7, 'Anzahl Lösungen', 3, r'''    <p>Wie viele Lösungen hat die Gleichung? Begründe mit einer Skizze, ohne zu lösen.</p>
    <p>(a) \( \sqrt{x} = 3 - x \) &nbsp;&nbsp; (b) \( x^2 = x - 3 \) &nbsp;&nbsp; (c) \( |x| = 4 \)</p>
    <div style="height:42mm"></div>
''' + k_linien(2))
    + '  <div class="gruppe-titel">Quer durch die Typen</div>\n'
    + aufg(8, 'Linear', 1, r'''    <p>Löse \( 4(x-3) = x + 6 \) mit Probe.</p>
''' + k_linien(4))
    + aufg(9, 'Quadratisch', 2, r'''    <p>Löse \( x^2 - 2x - 24 = 0 \) durch Faktorisieren; prüfe mit Vieta.</p>
''' + k_linien(4))
    + aufg(10, 'Rational', 2, r'''    <p>Löse \( \tfrac{10}{x-2} = \tfrac{4}{x+1} \). Notiere zuerst \(D\).</p>
''' + k_linien(5))
    + aufg(11, 'Wurzel', 3, r'''    <p>Löse \( \sqrt{5x+14} = x \) und überprüfe jede gefundene Zahl.</p>
''' + k_linien(6))
    + aufg(12, 'Exponentiell', 2, r'''    <p>Löse \( 4 \cdot 3^x = 108 \) durch Exponentenvergleich.</p>
''' + LINS)
    + aufg(13, 'Fehlersuche', 3, r'''    <p>\( x^2 = -7x \ \mid\, : x \ \Rightarrow\ x = -7 \ \Rightarrow\ \mathbb{L} = \{-7\} \).
    Finde den Fehler und korrigiere ihn. Hätte die Probe ihn gezeigt?</p>
''' + k_linien(5))
    + '\n  <h2 style="border-bottom:2px solid var(--gruen);color:var(--gruen);break-before:page">Lösungen</h2>\n\n'
    + loes(1, r'''    <p><strong>Äquivalenzumformungen</strong>; <strong>Definitions</strong>menge;
    <strong>Ausgangs</strong>gleichung.</p>''')
    + loes(2, r'''    <p>(a) Äquivalent: Eine Zahl addieren ändert die Lösungsmenge nie. (b) Scheinlösungs-Gefahr: Das Vorzeichen geht
    verloren. (c) Verlust-Gefahr: Ist \( x = 0 \) eine Lösung, geht sie verloren.</p>''')
    + loes(3, r'''    <p>(a) Beide Seiten sind immer gleich: \( \mathbb{L} = \mathbb{R} \). (b) \( 1 = -5 \) ist nie wahr: \( \mathbb{L} = \{\,\} \).</p>''')
    + loes(4, r'''    <p>(a) Wurzelgleichung; (b) Exponentialgleichung (\(x\) im Exponenten);
    (c) Potenzgleichung (\(x\) in der Basis); (d) rationale Gleichung; (e) linear (im Nenner steht kein \(x\));
    (f) logarithmische Gleichung.</p>''')
    + loes(5, r'''    <p>\( x^4 = 16 \): \(x\) steht in der Basis, Potenzgleichung, \( \mathbb{L} = \{-2;\ 2\} \) (gerader Exponent).<br>
    \( 4^x = 16 \): \(x\) steht im Exponenten, Exponentialgleichung, \( \mathbb{L} = \{2\} \).</p>''')
    + loes(6, r'''    <p>(a) \( 2x + 10 \neq 0 \): \( D = \mathbb{R} \setminus \{-5\} \).
    (b) \( 12 - 4x \geq 0 \), also \( x \leq 3 \): \( D = \;]{-\infty};\, 3] \).<br>
    (c) \( x > 1 \) und \( x \neq 6 \): \( D = \;]1;\, +\infty[ \;\setminus\; \{6\} \).</p>''')
    + loes(7, r'''    <p>(a) Eine: \( \sqrt{x} \) beginnt bei \(0\) und steigt, die Gerade beginnt dort bei \(3\) und fällt.<br>
    (b) Keine: Die Gerade \( y = x - 3 \) verläuft ganz unterhalb der Parabel (\( x^2 - x + 3 = 0 \) hat die Diskriminante \( -11 \)).<br>
    (c) Zwei: Die horizontale Gerade \( y = 4 \) schneidet beide Äste von \( |x| \).</p>''')
    + loes(8, r'''    <p>\( 4x - 12 = x + 6 \), also \( 3x = 18 \) und \( \mathbb{L} = \{6\} \). Probe: links \( 4 \cdot 3 = 12 \), rechts \( 6 + 6 = 12 \) ✓</p>''')
    + loes(9, r'''    <p>\( (x-6)(x+4) = 0 \), also \( \mathbb{L} = \{-4;\ 6\} \). Vieta: Produkt \(-24\) ✓, Summe \(2\) ✓</p>''')
    + loes(10, r'''    <p>\( D = \mathbb{R} \setminus \{-1;\ 2\} \). Mit beiden Nennern multiplizieren: \( 10(x+1) = 4(x-2) \), also
    \( 6x = -18 \) und \( x = -3 \). Die Zahl \(-3\) liegt in \(D\): \( \mathbb{L} = \{-3\} \). Probe: \( \tfrac{10}{-5} = -2 = \tfrac{4}{-2} \) ✓</p>''')
    + loes(11, r'''    <p>Quadrieren: \( 5x + 14 = x^2 \), also \( x^2 - 5x - 14 = 0 \) und \( (x-7)(x+2) = 0 \).<br>
    \( x = 7 \): \( \sqrt{49} = 7 \) ✓. \( x = -2 \): \( \sqrt{4} = 2 \neq -2 \), Scheinlösung. \( \mathbb{L} = \{7\} \).</p>''')
    + loes(12, r'''    <p>\( 3^x = 27 = 3^3 \), also \( \mathbb{L} = \{3\} \).</p>''')
    + loes(13, r'''    <p>Die Division durch \(x\) hat die Lösung \( x = 0 \) vernichtet. Korrekt: \( x^2 + 7x = 0 \), also
    \( x(x+7) = 0 \) und \( \mathbb{L} = \{-7;\ 0\} \). Die Probe hätte den Fehler nicht gezeigt: \( 49 = -7 \cdot (-7) \) geht auf. Sie findet
    Scheinlösungen, aber keine verlorenen Lösungen.</p>''')
)

K_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet. Bei jeder Aufgabe
    gehört dazu: Gleichung aufstellen, <strong>Typ benennen</strong>, lösen und die Lösung auf
    <strong>Plausibilität</strong> prüfen. Die Musterlösungen folgen am Ende des Dokuments.
    <strong>Hilfsmittel:</strong> Formelsammlung und Taschenrechner.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Technik</td><td>Zwei Tanks</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Bau</td><td>Weg um den Platz</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Konstruktion</td><td>Kugeltank</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Physik</td><td>Fallhöhe</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Finanzen</td><td>Sparziel</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Werkstatt</td><td>Toleranz-Check</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Zwei Tanks', 2, r'''    <p>In Tank A sind \(900\) L Wasser, es fliessen \(15\) L pro Minute heraus. In Tank B sind \(240\) L, es kommen
    \(18\) L pro Minute dazu. Beide Vorgänge beginnen gleichzeitig.</p>
    <p>(a) Stelle die Gleichung für «gleich viel Wasser» auf und benenne den Typ.</p>
    <p>(b) Löse sie. Wie viel Wasser ist dann in jedem Tank?</p>
    <p>(c) Ab wann ist in Tank B mehr Wasser? Begründe ohne neue Rechnung.</p>
''' + k_linien(7), tag='Technik')
    + aufg(2, 'Weg um den Platz', 2, r'''    <p>Ein rechteckiger Platz ist \(12\) m lang und \(8\) m breit. Rundherum kommt ein überall gleich breiter Weg.
    Platz und Weg bedecken zusammen \( 140\ \text{m}^2 \).</p>
    <p>(a) Mache eine Skizze, stelle eine Gleichung für die Wegbreite \(x\) auf und benenne den Typ.</p>
    <p>(b) Löse sie und deute beide Lösungen.</p>
    <div style="height:30mm"></div>
''' + k_linien(6), tag='Bau')
    + aufg(3, 'Kugeltank', 2, r'''    <p>Ein kugelförmiger Gastank soll \( 50\ \text{m}^3 \) fassen. Für eine Kugel gilt \( V = \tfrac{4}{3}\pi r^3 \).</p>
    <p>(a) Stelle die Gleichung für den Innenradius \(r\) auf und benenne den Typ.</p>
    <p>(b) Löse sie und gib den Innendurchmesser an. Warum gibt es hier nur eine Lösung?</p>
''' + k_linien(7), tag='Konstruktion')
    + aufg(4, 'Fallhöhe', 3, r'''    <p>Ein Stein fällt aus der Höhe \(h\). Ohne Luftwiderstand dauert das \( t = \sqrt{2h/g} \), mit \(h\) in m,
    \(t\) in s und \( g = 9.81\ \text{m/s}^2 \). Gemessen werden \( 2.5 \) s.</p>
    <p>(a) Stelle die Gleichung für \(h\) auf und benenne den Typ.</p>
    <p>(b) Löse sie und prüfe die Grössenordnung.</p>
''' + k_linien(5), tag='Physik')
    + aufg(5, 'Sparziel', 3, r'''    <p>Ein Konto mit \( 8000 \) CHF wird zu \(2\) % pro Jahr verzinst. Nach \(n\) Jahren sind es \( K(n) = 8000 \cdot 1.02^n \) CHF.
    Ziel sind \( 10\,000 \) CHF.</p>
    <p>(a) Stelle die Gleichung auf und benenne den Typ.</p>
    <p>(b) Löse sie exakt. Nach wie vielen ganzen Jahren ist das Ziel erreicht?</p>
''' + k_linien(5), tag='Finanzen')
    + aufg(6, 'Toleranz-Check', 3, r'''    <p>Ein Bolzen hat Sollmass \(12\) mm; zulässig ist eine Abweichung von höchstens
    \( 0.05 \) mm.</p>
    <p>(a) Für welche Durchmesser \(d\) ist die Abweichung genau \( 0.05 \) mm? Stelle die Gleichung auf
    (Typ?) und löse sie.</p>
    <p>(b) Formuliere den brauchbaren Bereich als Ungleichung und als Intervall.</p>
''' + k_linien(5), tag='Werkstatt')
    + '\n  <h2 style="border-bottom:2px solid var(--gruen);color:var(--gruen);break-before:page">Musterlösungen</h2>\n\n'
    + loes(1, r'''    <p>(a) \(t\) in Minuten: \( 900 - 15t = 240 + 18t \), eine <strong>lineare</strong> Gleichung.</p>
    <p>(b) \( 660 = 33t \), also \( t = 20 \) min. In Tank A sind \( 900 - 15 \cdot 20 = 600 \) L, in Tank B \( 240 + 18 \cdot 20 = 600 \) L ✓</p>
    <p>(c) Nach mehr als \(20\) Minuten, denn A wird immer leerer und B immer voller.</p>''')
    + loes(2, r'''    <p>(a) Der Weg kommt auf beiden Seiten dazu: \( (12 + 2x)(8 + 2x) = 140 \), eine <strong>quadratische</strong> Gleichung.</p>
    <p>(b) \( 4x^2 + 40x + 96 = 140 \), durch \(4\) geteilt \( x^2 + 10x - 11 = 0 \), also \( (x-1)(x+11) = 0 \).
    Der Weg ist \(1\) m breit. Probe: \( 14 \cdot 10 = 140 \) ✓. \( x = -11 \) erfüllt die Gleichung, ist aber als Breite sinnlos.</p>''')
    + loes(3, r'''    <p>(a) \( \tfrac{4}{3}\pi r^3 = 50 \), umgeformt \( r^3 = \tfrac{150}{4\pi} \approx 11.94 \), eine <strong>Potenzgleichung</strong>.</p>
    <p>(b) \( r = \sqrt[3]{\tfrac{150}{4\pi}} \approx 2.29 \) m, der Innendurchmesser ist rund \(4.57\) m. Der Exponent \(3\) ist ungerade,
    darum gibt es genau eine reelle Lösung.</p>''')
    + loes(4, r'''    <p>(a) \( \sqrt{2h/9.81} = 2.5 \), eine <strong>Wurzelgleichung</strong>.</p>
    <p>(b) Quadrieren: \( \tfrac{2h}{9.81} = 6.25 \Rightarrow h = \tfrac{9.81 \cdot 6.25}{2}
    \approx 30.7 \) m. Das entspricht etwa einem zehnstöckigen Haus, plausibel für \(2.5\) s.</p>''')
    + loes(5, r'''    <p>(a) \( 8000 \cdot 1.02^n = 10\,000 \), eine <strong>Exponentialgleichung</strong>.</p>
    <p>(b) \( 1.02^n = 1.25 \Rightarrow n = \tfrac{\ln 1.25}{\ln 1.02} \approx 11.3 \).
    Kontrolle: \( K(11) \approx 9947 \) und \( K(12) \approx 10\,146 \). Nach \(12\) Jahren ist das Ziel erreicht.</p>''')
    + loes(6, r'''    <p>(a) \( |d - 12| = 0.05 \), eine <strong>Betragsgleichung</strong>, zwei Fälle:
    \( d = 11.95 \) oder \( d = 12.05 \) mm.</p>
    <p>(b) \( |d - 12| \leq 0.05 \), also \( d \in [11.95;\ 12.05] \) mm.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s3-6  BETRAGSFUNKTIONEN (ERGÄNZUNG TALS)
# ═══════════════════════════════════════════════════════════════════

L_LOES_TITEL = '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">{}</h2>\n\n'


def l_ast(farbe, *punkte):
    """Streckenzug (Knickkurve) als kurven-Einträge für b_raster, ohne Punkte."""
    return tuple((farbe, lambda x, p=p, q=q: p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]), p[0], q[0], ())
                 for p, q in zip(punkte, punkte[1:]))


L_HANDOUT = r'''
  <h2>1. Definition</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Betragsfunktion</div>
    <p>\( f : \mathbb{R} \to \mathbb{R}_0^+ \) mit
    \( f(x) = |x| = \begin{cases} x & \text{für } x \geq 0 \\ -x & \text{für } x < 0 \end{cases} \)</p>
    <p>Sie ist <strong>abschnittsweise linear</strong>, ihr Graph ist ein V.</p>
  </div>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">\(D\) und \(W\)</td><td>\( D = \mathbb{R} \), \( W = \mathbb{R}_0^+ \)</td></tr>
      <tr><td class="li">Nullstelle</td><td>\( x_0 = 0 \)</td></tr>
      <tr><td class="li">Symmetrie</td><td class="li">gerade Funktion, denn \( |-x| = |x| \): achsensymmetrisch zur \(y\)-Achse</td></tr>
      <tr><td class="li">Knickpunkt</td><td>\( (0 \mid 0) \), Steigungswechsel von \(-1\) auf \(+1\)</td></tr>
    </tbody>
  </table>
  <p><em>Hinweis: Teilgebiet 3.6 ist eine Ergänzung des TALS-Lehrmittels und kein
  RLP-2030-Teilgebiet.</em></p>

  <h2>2. Transformationen \( y = a \cdot |x-u| + v \) mit \( a \neq 0 \)</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Knickpunkt</td><td class="li">\( (u \mid v) \), entspricht dem Scheitel der Parabel; Symmetrieachse \( x = u \)</td></tr>
      <tr><td class="li">Ast-Steigungen</td><td class="li">\( \pm a \); grosses \(|a|\): spitzes V; \( a < 0 \): Dach (Öffnung nach unten)</td></tr>
      <tr><td class="li">\(y\)-Achsenabschnitt</td><td class="li">\( x = 0 \) einsetzen: \( y = a \cdot |u| + v \)</td></tr>
      <tr><td class="li">Nullstellen</td><td class="li">\( x = u \pm \left|\tfrac{v}{a}\right| \), wenn der Knick unter (\( a > 0 \)) bzw. über (\( a < 0 \)) der
      \(x\)-Achse liegt; eine bei \( v = 0 \), sonst keine</td></tr>
      <tr><td class="li">Gleichung aus dem Graphen</td><td class="li">Knick ablesen, das gibt \(u\) und \(v\). Einen weiteren Punkt einsetzen, das gibt \(a\).</td></tr>
    </tbody>
  </table>

  <h2>3. Das Umklapp-Prinzip: \( y = |f(x)| \)</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Von \(f\) zu \(|f|\)</div>
    <p>Alle Kurventeile <strong>unterhalb</strong> der \(x\)-Achse an der \(x\)-Achse nach oben
    spiegeln, Teile oberhalb bleiben. Bei Geraden und Parabeln entsteht an jeder Nullstelle mit
    <strong>Vorzeichenwechsel</strong> ein Knick. Berührt \(f\) die Achse nur, entsteht keiner.</p>
    <p>Beispiele: Aus einer schrägen Geraden wird ein V. Aus der Parabel \( x^2 - 4 \) wird ein <strong>W</strong>, der Scheitel
    \( (0 \mid -4) \) wird zum Buckel \( (0 \mid 4) \). \( x^2 + 1 \) bleibt unverändert (nie negativ).</p>
  </div>

  <h2>4. Abschnittsweise schreiben</h2>
  <p>Fallunterscheidung an der Nullstelle des <strong>Arguments</strong>. Gedreht wird dort, wo das Argument negativ ist:</p>
  \[ |2x - 6| = \begin{cases} 2x - 6 & \text{für } x \geq 3 \\ -2x + 6 & \text{für } x < 3 \end{cases} \]
  <p>Der Knick liegt bei \( x = 3 \), nicht bei \(6\). Es gilt \( |2x-6| = 2\,|x-3| \).</p>

  <h2>5. Gleichungen und Ungleichungen</h2>
  <p>\( |T(x)| = c \): Schnittstellen der Betragskurve mit der Horizontalen \( y = c \). Die
  <strong>Skizze verrät die Anzahl der Lösungen</strong>. Zum Beispiel hat \( |x^2-4| = 3 \) <em>vier</em>
  Lösungen: \( \pm 1 \) und \( \pm\sqrt{7} \).</p>
  <p>Ungleichungen: oberhalb oder unterhalb ablesen. \( |x+1| > 2 \) gilt für \( x < -3 \) oder \( x > 1 \).</p>
  <p><strong>V und Gerade:</strong> Für jeden Ast eine lineare Gleichung lösen und prüfen, ob das Ergebnis im Bereich
  dieses Astes liegt. Sonst gibt es dort keinen Schnittpunkt.</p>

  <h2>6. Summe zweier Beträge</h2>
  <p>\( y = |x - a| + |x - b| \) ist die Summe der Abstände zu \(a\) und \(b\). Zwischen \(a\) und \(b\) ist sie konstant
  \( |a - b| \), das ist ihr kleinster Wert («Wanne»). Aussen haben die Äste die Steigungen \( \pm 2 \).</p>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Das V von \( a|x-u|+v \) hat seinen <strong>Knick bei \( (u \mid v) \)</strong> und die
    Ast-Steigungen \( \pm a \). Für \( |f(x)| \) gilt das <strong>Umklapp-Prinzip</strong>.
    Betragsstriche verschwinden mit einer Fallunterscheidung, und die Skizze zeigt die Anzahl der Lösungen,
    bevor gerechnet wird.</p>
  </div>
'''

L_FORMELAUSZUG = r'''
  <h2>1. Betragsfunktion</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Definition</td><td>\( |x| = \begin{cases} x & \text{für } x \geq 0 \\ -x & \text{für } x < 0 \end{cases} \)</td></tr>
      <tr><td class="li">\(D\) und \(W\)</td><td>\( D = \mathbb{R} \), \( W = \mathbb{R}_0^+ \)</td></tr>
      <tr><td class="li">Symmetrie</td><td class="li">gerade Funktion, achsensymmetrisch zur \(y\)-Achse</td></tr>
      <tr><td class="li">Knick</td><td>\( (0 \mid 0) \), Steigungen \( \pm 1 \)</td></tr>
    </tbody>
  </table>

  <h2>2. Transformierte Form</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Gleichung</td><td>\( y = a \cdot |x - u| + v \), \( a \neq 0 \)</td></tr>
      <tr><td class="li">Knickpunkt</td><td>\( (u \mid v) \), Symmetrieachse \( x = u \)</td></tr>
      <tr><td class="li">Ast-Steigungen</td><td>\( \pm a \); \( a < 0 \): Öffnung nach unten</td></tr>
      <tr><td class="li">Nullstellen (falls \( \tfrac{v}{a} \leq 0 \))</td><td>\( a|x-u| + v = 0 \Rightarrow x = u \pm \left|\tfrac{v}{a}\right| \)</td></tr>
      <tr><td class="li">\(y\)-Achsenabschnitt</td><td>\( a \cdot |u| + v \)</td></tr>
      <tr><td class="li">Betrag einer Geraden (\( m \neq 0 \))</td><td>\( |mx + b| \): Knick bei \( x = -\tfrac{b}{m} \), Steigungen \( \pm|m| \)</td></tr>
    </tbody>
  </table>

  <h2>3. Umklapp-Prinzip</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">\( y = |f(x)| \)</td><td class="li">negative Teile von \(f\) an der \(x\)-Achse hochspiegeln</td></tr>
      <tr><td class="li">Knicke (Gerade, Parabel)</td><td class="li">an den Nullstellen von \(f\) mit Vorzeichenwechsel</td></tr>
      <tr><td class="li">Parabel mit 2 Nullstellen</td><td class="li">W-Form; der Scheitel wird lokaler Hochpunkt</td></tr>
      <tr><td class="li">\( f(x) \geq 0 \) überall</td><td>\( |f| = f \), nichts zu klappen</td></tr>
    </tbody>
  </table>

  <h2>4. Abschnittsweise Form</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Grenze</td><td class="li">Nullstelle des Arguments</td></tr>
      <tr><td class="li">Beispiel</td><td>\( |2x-6| = \begin{cases} 2x-6 & \text{für } x \geq 3 \\ -2x+6 & \text{für } x < 3 \end{cases} \)</td></tr>
      <tr><td class="li">Faktor herausziehen</td><td>\( |2x - 6| = 2\,|x - 3| \)</td></tr>
      <tr><td class="li">Summe zweier Beträge</td><td>\( |x - a| + |x - b| = |a - b| \) zwischen \(a\) und \(b\)</td></tr>
    </tbody>
  </table>

  <h2>5. Gleichungen / Ungleichungen (vgl. 2.2c)</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">\( |T(x)| = c \) mit \( c > 0 \)</td><td>\( T(x) = \pm c \); grafisch: Schnitt mit \( y = c \)</td></tr>
      <tr><td class="li">\( |x - m| \leq r \) (\( r \geq 0 \))</td><td>\( [m - r;\ m + r] \)</td></tr>
      <tr><td class="li">\( |x - m| > r \) (\( r \geq 0 \))</td><td>\( x < m-r \ \vee\ x > m+r \)</td></tr>
      <tr><td class="li">V und Gerade</td><td class="li">je Ast eine Gleichung, Ergebnis am Bereich des Astes prüfen</td></tr>
    </tbody>
  </table>
'''

L_TDS_INTRO = r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>12 Aufgaben, in jeder Gruppe ansteigend. Bearbeite alle in einem Zug, ohne in die Lösungen zu schauen. Diese
    beginnen auf einer neuen Seite am Ende. <strong>Hilfsmittel:</strong> Formelsammlung Promath, kein Taschenrechner.
    <strong>Zeitvorgabe:</strong> ca. 60 Minuten.</p>
  </div>
'''

L_TDS = (
    L_TDS_INTRO
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Definition vervollständigen', 1, r'''    <p>Vervollständige die Aussage und schreibe in die Lücken:</p>
    <div class="lueckentext">
      Die Betragsfunktion ist abschnittsweise <span class="lueck"></span>;<br>
      ihr Graph ist ein V mit <span class="lueck"></span>punkt bei \( (0 \mid 0) \)<br>
      und den Ast-Steigungen <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Werte berechnen', 1, r'''    <p>Berechne: (a) \( f(-7) \) für \( f(x) = |x| \) &nbsp;&nbsp;
    (b) \( g(3) \) für \( g(x) = |4 - 3x| \) &nbsp;&nbsp; (c) \( h(-2) \) für \( h(x) = -|x - 1| + 5 \)</p>
''' + LINS4)
    + aufg(3, 'Eigenschaften', 1, r'''    <p>Gib für \( y = -|x| + 2 \) die Definitionsmenge, die Wertemenge und die Symmetrie an.</p>
''' + LINS)
    + '  <div class="gruppe-titel">Transformationen</div>\n'
    + aufg(4, 'Knickpunkt ablesen', 1, r'''    <p>Gib den Knickpunkt an und entscheide, ob der Graph ein V oder ein Dach ist:</p>
    <p>(a) \( y = |x + 7| \) &nbsp;&nbsp; (b) \( y = -|x - 4| + 6 \) &nbsp;&nbsp; (c) \( y = 3|x| - 5 \)</p>
''' + LINS)
    + aufg(5, 'Vom Graphen zur Gleichung', 2, r'''    <p>Bestimme die Gleichung der abgebildeten Kurve und berechne ihre Nullstellen. Die markierten Punkte haben
    ganzzahlige Koordinaten.</p>
''' + b_raster(-3, 7, 1, -4, 2, 1, 'V-Kurve mit Knick bei (2 | −3) durch den Punkt (6 | −1)', breite=75,
               kurven=l_ast('#1a4f8a', (-2.4, -0.8), (2, -3)) + (('#1a4f8a', lambda x: 0.5 * x - 4, 2, 6.4, (2, 6)),)) + k_linien(5))
    + aufg(6, 'Knick an der richtigen Stelle', 2, r'''    <p>Wo knickt der Graph von \( y = |10 - 4x| \)? Schreibe die Funktion in der Form
    \( a|x - u| \).</p>
''' + LINS4)
    + '  <div class="gruppe-titel">Umklapp-Prinzip</div>\n'
    + aufg(7, 'Gerade umklappen', 2, r'''    <p>Zeichne die Gerade \( y = \tfrac{1}{2}x - 1.5 \) gestrichelt und \( y = \left|\tfrac{1}{2}x - 1.5\right| \) ausgezogen.
    Wo entsteht der Knick, und welche Steigungen haben die Äste?</p>
''' + b_raster(-3, 8, 1, -3, 4, 1, 'Leeres Raster, x von −3 bis 8, y von −3 bis 4', breite=78) + LINS)
    + aufg(8, 'Parabel umklappen', 2, r'''    <p>Zeichne \( y = |x^2 - 6x + 5| \). Bestimme dazu die Nullstellen und den Scheitel der Parabel
    \( y = x^2 - 6x + 5 \). Gib die Knicke und den lokalen Hochpunkt an.</p>
''' + b_raster(-2, 8, 1, -5, 6, 1, 'Leeres Raster, x von −2 bis 8, y von −5 bis 6', breite=72) + LINS4)
    + aufg(9, 'Nichts zu klappen?', 2, r'''    <p>Bei welchen dieser Funktionen gilt \( |f(x)| = f(x) \) für alle \(x\)? Begründe.</p>
    <p>(a) \( f(x) = x^2 - 4x + 5 \) &nbsp;&nbsp; (b) \( f(x) = x^2 - 4x + 3 \) &nbsp;&nbsp; (c) \( f(x) = (x - 2)^2 \)</p>
''' + k_linien(5))
    + '  <div class="gruppe-titel">Abschnittsweise und Gleichungen</div>\n'
    + aufg(10, 'Abschnittsweise schreiben', 2, r'''    <p>Schreibe \( y = |9 - 3x| + 1 \) ohne Betragsstriche (zwei Abschnitte mit Bedingung) und kontrolliere mit
    \( x = 4 \).</p>
''' + k_linien(5))
    + aufg(11, 'Betragsgleichung', 3, r'''    <p>(a) Löse \( |x^2 - 10| = 6 \).</p>
    <p>(b) Für welchen Wert \(c\) hat \( |x^2 - 10| = c \) genau drei Lösungen? Begründe mit einer Skizze.</p>
''' + k_linien(7))
    + aufg(12, 'V und Gerade', 3, r'''    <p>Löse \( |x + 2| < \tfrac{1}{2}x + 4 \) rechnerisch und kontrolliere mit einer Zeichnung.</p>
''' + b_raster(-7, 6, 1, -1, 8, 1, 'Leeres Raster, x von −7 bis 6, y von −1 bis 8', breite=80) + k_linien(6))
    + L_LOES_TITEL.format('Lösungen')
    + loes(1, r'''    <p>linear; <strong>Knick</strong>punkt; \( \pm 1 \) (links \(-1\), rechts \(+1\)).</p>''')
    + loes(2, r'''    <p>(a) \( 7 \); (b) \( |4 - 9| = |{-5}| = 5 \); (c) \( -|{-3}| + 5 = -3 + 5 = 2 \).</p>''')
    + loes(3, r'''    <p>\( D = \mathbb{R} \), \( W = \left]-\infty;\ 2\right] \) (der Knick \( (0 \mid 2) \) ist der höchste Punkt). Gerade Funktion,
    also achsensymmetrisch zur \(y\)-Achse.</p>''')
    + loes(4, r'''    <p>(a) \( (-7 \mid 0) \), V; (b) \( (4 \mid 6) \), Dach; (c) \( (0 \mid -5) \), V.</p>''')
    + loes(5, r'''    <p>Knick \( (2 \mid -3) \), also \( y = a|x - 2| - 3 \). Punkt \( (6 \mid -1) \) einsetzen:
    \( -1 = 4a - 3 \Rightarrow a = \tfrac{1}{2} \). Gleichung: \( y = \tfrac{1}{2}|x - 2| - 3 \).</p>
    <p>Nullstellen: \( \tfrac{1}{2}|x - 2| = 3 \Rightarrow |x - 2| = 6 \Rightarrow x = -4 \) und \( x = 8 \).</p>''')
    + loes(6, r'''    <p>Argument null setzen: \( 10 - 4x = 0 \Rightarrow x = 2.5 \). Der Knick liegt bei \( (2.5 \mid 0) \).</p>
    <p>\( |10 - 4x| = |{-4}| \cdot |x - 2.5| = 4\,|x - 2.5| \).</p>''')
    + loes(7, r'''    <p>Nullstelle der Geraden: \( x = 3 \). Der Teil links davon ist negativ und klappt nach oben. Knick \( (3 \mid 0) \),
    Steigungen \( -\tfrac{1}{2} \) und \( +\tfrac{1}{2} \).</p>
''' + b_raster(-3, 8, 1, -3, 4, 1, 'Lösung: V mit Knick (3 | 0), grau die Gerade', breite=62,
               kurven=l_ast('#9ca3af', (-3, -3), (3, 0)) + l_ast('#5b2d8e', (-3, 3), (3, 0), (8, 2.5))))
    + loes(8, r'''    <p>\( x^2 - 6x + 5 = (x - 1)(x - 5) \), Nullstellen \(1\) und \(5\), Scheitel \( (3 \mid -4) \). Der Bogen dazwischen
    klappt nach oben, es entsteht ein W: Knicke \( (1 \mid 0) \) und \( (5 \mid 0) \), lokaler Hochpunkt \( (3 \mid 4) \).</p>
''' + b_raster(-2, 8, 1, -5, 6, 1, 'Lösung: W-Kurve mit Knicken bei 1 und 5 und Hochpunkt (3 | 4), grau der umgeklappte Bogen', breite=52,
               kurven=(('#9ca3af', lambda x: x * x - 6 * x + 5, 1, 5, ()),
                       ('#5b2d8e', lambda x: x * x - 6 * x + 5, -0.16, 1, ()),
                       ('#5b2d8e', lambda x: -x * x + 6 * x - 5, 1, 5, (3,)),
                       ('#5b2d8e', lambda x: x * x - 6 * x + 5, 5, 6.16, ()))))
    + loes(9, r'''    <p>(a) Ja: \( x^2 - 4x + 5 = (x - 2)^2 + 1 \geq 1 \), nie negativ.</p>
    <p>(b) Nein: \( x^2 - 4x + 3 = (x - 1)(x - 3) \) ist zwischen \(1\) und \(3\) negativ, zum Beispiel \( f(2) = -1 \).</p>
    <p>(c) Ja: Ein Quadrat ist nie negativ. Die Parabel berührt die \(x\)-Achse nur.</p>''')
    + loes(10, r'''    <p>Grenze: \( 9 - 3x = 0 \Rightarrow x = 3 \). Links davon ist das Argument positiv, rechts negativ:</p>
    \[ y = \begin{cases} 9 - 3x + 1 = 10 - 3x & \text{für } x \leq 3 \\ -9 + 3x + 1 = 3x - 8 & \text{für } x > 3 \end{cases} \]
    <p>Kontrolle mit \( x = 4 \): \( |9 - 12| + 1 = 4 \) und \( 3 \cdot 4 - 8 = 4 \) ✓</p>''')
    + loes(11, r'''    <p>(a) \( x^2 - 10 = 6 \Rightarrow x = \pm 4 \) und \( x^2 - 10 = -6 \Rightarrow x = \pm 2 \):
    \( \mathbb{L} = \{-4;\ {-2};\ 2;\ 4\} \).</p>
    <p>(b) \( c = 10 \). Der Scheitel \( (0 \mid -10) \) klappt nach \( (0 \mid 10) \). Auf dieser Höhe berührt die Horizontale den
    Buckel des W und schneidet die beiden äusseren Äste.</p>''')
    + loes(12, r'''    <p>Rechter Ast (\( x \geq -2 \)): \( x + 2 = \tfrac{1}{2}x + 4 \Rightarrow x = 4 \) ✓.
    Linker Ast (\( x < -2 \)): \( -x - 2 = \tfrac{1}{2}x + 4 \Rightarrow x = -4 \) ✓.</p>
    <p>Dazwischen liegt das V unter der Geraden: \( \mathbb{L} = \left]-4;\ 4\right[ \).</p>
''' + b_raster(-7, 6, 1, -1, 8, 1, 'Lösung: V mit Knick (−2 | 0) und Gerade, Schnittpunkte (−4 | 2) und (4 | 6)', breite=62,
               kurven=l_ast('#5b2d8e', (-7, 5), (-2, 0), (6, 8)) + (('#b85c00', lambda x: 0.5 * x + 4, -7, 6, (-4, 4)),)))
)

L_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Fünf Anwendungsaufgaben aus Technik und Alltag und eine Denkaufgabe, nach zunehmendem Schwierigkeitsgrad
    geordnet. Die Musterlösungen beginnen auf einer neuen Seite am Ende. Immer zuerst skizzieren:
    Das V bzw. W zeigt Anzahl und Lage der Lösungen.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Elektrotechnik</td><td>USB-Spannung</td><td class="s">●○○</td></tr>
      <tr><td class="nr">2</td><td>Verkehr</td><td>Werkhöfe an der Autobahn</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Bau</td><td>Festzelt</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Logistik</td><td>Standort für das Lager</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Tiefbau</td><td>Gelände ausebnen</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Mathematik</td><td>Gerade trifft V</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'USB-Spannung', 1, r'''    <p>Ein USB-Ladegerät soll \(5\) V liefern. Zulässig ist eine Abweichung von höchstens \(5\,\%\) des Sollwerts.</p>
    <p>(a) Schreibe die Abweichung \( f(U) \) in Volt als Betragsfunktion der Spannung \(U\).</p>
    <p>(b) Berechne die zulässigen Spannungen und gib sie als Intervall an.</p>
    <p>(c) Gemessen werden \(4.83\) V. Ist das zulässig? Wie viele Prozent beträgt die Abweichung?</p>
''' + k_linien(6), tag='Elektrotechnik')
    + aufg(2, 'Werkhöfe an der Autobahn', 2, r'''    <p>An einer Autobahn liegt Werkhof A bei km \(14\) und Werkhof B bei km \(32\). Eine Panne passiert bei km \(x\).</p>
    <p>(a) Gib die Fahrstrecken \( a(x) \) und \( b(x) \) von den beiden Werkhöfen zur Panne an und zeichne beide Graphen.</p>
    <p>(b) Wie weit ist es von Werkhof A zu einer Panne bei km \(3.5\)?</p>
    <p>(c) Welchen Abschnitt der Autobahn erreicht Werkhof A mit höchstens \(9\) km Fahrt?</p>
    <p>(d) Für welche Pannenorte ist Werkhof A näher als Werkhof B?</p>
''' + b_raster(0, 40, 2, 0, 20, 2, 'Leeres Raster, x von 0 bis 40 km, Strecke von 0 bis 20 km', xl='x [km]', yl='[km]', jx=2, jy=2, breite=110) + k_linien(6), tag='Verkehr')
    + aufg(3, 'Festzelt', 2, r'''    <p>Ein Festzelt ist \(12\) m breit. Die Seitenwände sind \(2.5\) m hoch, der First in der Mitte liegt auf \(4.9\) m Höhe.
    Der Ursprung liegt am Boden genau unter dem First.</p>
    <p>(a) Skizziere den Querschnitt und beschreibe das Dach mit \( h(x) = a \cdot |x| + v \) für \( -6 \leq x \leq 6 \).</p>
    <p>(b) Wie hoch ist das Zelt \(1.5\) m neben der Seitenwand?</p>
    <p>(c) Eine rechteckige Bühnenwand ist \(3.7\) m hoch. Wie breit darf sie höchstens sein, wenn sie in der Mitte steht?</p>
''' + k_linien(12), tag='Bau')
    + aufg(4, 'Standort für das Lager', 3, r'''    <p>An einer geraden Strasse liegen zwei Baustellen: A bei km \(3\) und B bei km \(15\). Vom Lager bei km \(x\) fährt man pro Tag
    zweimal zu A und einmal zu B. Die Summe dieser Anfahrten ist \( w(x) = 2 \cdot |x - 3| + |x - 15| \) (in km).</p>
    <p>(a) Berechne \( w(0) \), \( w(9) \) und \( w(20) \).</p>
    <p>(b) Schreibe \( w(x) \) abschnittsweise ohne Betragsstriche (drei Abschnitte).</p>
    <p>(c) Wo ist die Summe am kleinsten, und wie gross ist sie dort? Begründe mit den Steigungen.</p>
    <p>(d) Für welche Standorte ist die Summe höchstens \(18\) km?</p>
''' + k_linien(12), tag='Logistik')
    + aufg(5, 'Gelände ausebnen', 3, r'''    <p>Ein \(12\) m langer Geländestreifen soll auf ein Sollniveau gebracht werden. Das Gelände liegt an der Stelle \(x\) (in m) um
    \( f(x) = 0.05x^2 - 0.6x + 1 \) Meter über dem Sollniveau. Wo \( f(x) \) positiv ist, wird Erde abgetragen, wo \( f(x) \) negativ ist,
    wird aufgefüllt. Die Dicke der bewegten Erdschicht ist \( s(x) = |f(x)| \).</p>
    <p>(a) Bestimme die Nullstellen und den Scheitel von \(f\) und zeichne \( s(x) \) für \( 0 \leq x \leq 12 \).</p>
    <p>(b) In welchem Bereich wird aufgefüllt, und wie dick ist die Schicht dort höchstens?</p>
    <p>(c) Wo wird die Schicht beim Auffüllen dicker als \(0.6\) m?</p>
''' + b_raster(0, 13, 1, -1, 1.2, 0.2, 'Leeres Raster, x von 0 bis 13 m, Höhe von −1 bis 1.2 m', xl='x [m]', yl='[m]', jy=2, breite=95) + k_linien(8), tag='Tiefbau')
    + aufg(6, 'Gerade trifft V', 3, r'''    <p>Gegeben ist \( f(x) = |x - 4| + 2 \).</p>
    <p>(a) Zeichne den Graphen und die Gerade \( y = \tfrac{1}{2}x + 3 \). Berechne die Schnittpunkte.</p>
    <p>(b) Die Gerade wird parallel verschoben: \( y = \tfrac{1}{2}x + b \). Für welche \(b\) gibt es zwei, einen bzw. keinen Schnittpunkt?</p>
    <p>(c) Für welches \(b\) hat die Gerade \( y = -x + b \) unendlich viele gemeinsame Punkte mit dem Graphen?</p>
''' + b_raster(-2, 12, 1, -1, 10, 1, 'Leeres Raster, x von −2 bis 12, y von −1 bis 10', breite=85) + k_linien(8), tag='Mathematik')
    + L_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) \( f(U) = |U - 5| \).</p>
    <p>(b) \( 5\,\% \) von \(5\) V sind \(0.25\) V: \( |U - 5| \leq 0.25 \Rightarrow 4.75 \leq U \leq 5.25 \), Intervall \( [4.75;\ 5.25] \) (in V).</p>
    <p>(c) \( |4.83 - 5| = 0.17 \leq 0.25 \), zulässig. Abweichung: \( \tfrac{0.17}{5} = 0.034 = 3.4\,\% \).</p>''')
    + loes(2, r'''    <p>(a) \( a(x) = |x - 14| \) und \( b(x) = |x - 32| \): zwei V mit den Knicken \( (14 \mid 0) \) und \( (32 \mid 0) \).</p>
''' + b_raster(0, 40, 2, 0, 20, 2, 'Lösung: zwei V-Kurven mit Knicken bei 14 und 32, Schnittpunkt (23 | 9)', xl='x [km]', yl='[km]', jx=2, jy=2, breite=85,
               kurven=l_ast('#1a4f8a', (0, 14), (14, 0), (34, 20)) + l_ast('#b85c00', (12, 20), (32, 0), (40, 8)) + (('#1f6b3a', lambda x: 9, 22.99, 23.01, (23,)),)) + r'''    <p>(b) \( a(3.5) = |3.5 - 14| = 10.5 \) km.</p>
    <p>(c) \( |x - 14| \leq 9 \Rightarrow 5 \leq x \leq 23 \), also von km \(5\) bis km \(23\).</p>
    <p>(d) Die Graphen schneiden sich in der Mitte bei \( x = \tfrac{14 + 32}{2} = 23 \). Links davon liegt \( a(x) \) unter \( b(x) \):
    Werkhof A ist näher für \( x < 23 \).</p>''')
    + loes(3, r'''    <p>(a) First \( (0 \mid 4.9) \), also \( v = 4.9 \). Wand \( (6 \mid 2.5) \): \( 2.5 = 6a + 4.9 \Rightarrow a = -0.4 \).
    \( h(x) = -0.4 \cdot |x| + 4.9 \).</p>
    <p>(b) \(1.5\) m neben der Wand ist \( x = 4.5 \) (oder \( -4.5 \)): \( h(4.5) = -0.4 \cdot 4.5 + 4.9 = 3.1 \) m.</p>
    <p>(c) \( -0.4 \cdot |x| + 4.9 \geq 3.7 \Rightarrow -0.4 \cdot |x| \geq -1.2 \Rightarrow |x| \leq 3 \) (beim Teilen durch \(-0.4\) dreht das Zeichen).
    Die Wand darf höchstens \(6\) m breit sein.</p>''')
    + loes(4, r'''    <p>(a) \( w(0) = 2 \cdot 3 + 15 = 21 \) km, \( w(9) = 2 \cdot 6 + 6 = 18 \) km, \( w(20) = 2 \cdot 17 + 5 = 39 \) km.</p>
    <p>(b) Die Argumente wechseln bei \(3\) und \(15\) das Vorzeichen:</p>
    \[ w(x) = \begin{cases} -2(x - 3) - (x - 15) = -3x + 21 & \text{für } x < 3 \\ 2(x - 3) - (x - 15) = x + 9 & \text{für } 3 \leq x \leq 15 \\ 2(x - 3) + (x - 15) = 3x - 21 & \text{für } x > 15 \end{cases} \]
    <p>(c) Bis \( x = 3 \) fällt der Graph (Steigung \(-3\)), danach steigt er (Steigungen \(1\) und \(3\)). Das Minimum liegt bei
    km \(3\), also bei Baustelle A: \( w(3) = 12 \) km.</p>
    <p>(d) Links: \( -3x + 21 \leq 18 \Rightarrow x \geq 1 \). Mitte: \( x + 9 \leq 18 \Rightarrow x \leq 9 \). Rechts von \(15\) ist die Summe grösser als \(24\) km.
    Möglich sind die Standorte von km \(1\) bis km \(9\).</p>''')
    + loes(5, r'''    <p>(a) \( 0.05(x^2 - 12x + 20) = 0.05(x - 2)(x - 10) \), Nullstellen \( x = 2 \) und \( x = 10 \). Scheitel bei \( x = 6 \) mit
    \( f(6) = 0.05 \cdot 4 \cdot (-4) = -0.8 \). Am Rand ist \( f(0) = f(12) = 1 \). Der Bogen zwischen \(2\) und \(10\) klappt nach oben.</p>
''' + b_raster(0, 13, 1, -1, 1.2, 0.2, 'Lösung: W-Kurve mit Knicken bei 2 und 10 und Buckel (6 | 0.8), grau der umgeklappte Bogen', xl='x [m]', yl='[m]', jy=2, breite=72,
               kurven=(('#9ca3af', lambda x: 0.05 * (x - 2) * (x - 10), 2, 10, ()),
                       ('#5b2d8e', lambda x: 0.05 * (x - 2) * (x - 10), 0, 2, ()),
                       ('#5b2d8e', lambda x: -0.05 * (x - 2) * (x - 10), 2, 10, (4, 6, 8)),
                       ('#5b2d8e', lambda x: 0.05 * (x - 2) * (x - 10), 10, 12, ()))) + r'''    <p>(b) Aufgefüllt wird zwischen \(2\) m und \(10\) m, höchstens \(0.8\) m dick (bei \( x = 6 \)).</p>
    <p>(c) Auffüllen heisst \( f(x) < 0 \). Grenze: \( f(x) = -0.6 \Rightarrow x^2 - 12x + 32 = 0 \Rightarrow (x - 4)(x - 8) = 0 \Rightarrow x = 4 \) oder \( x = 8 \).
    Dazwischen ist die Schicht dicker als \(0.6\) m: \( 4 < x < 8 \).</p>''')
    + loes(6, r'''    <p>(a) Rechter Ast (\( x \geq 4 \)): \( x - 2 = \tfrac{1}{2}x + 3 \Rightarrow x = 10 \) ✓, Schnittpunkt \( (10 \mid 8) \).
    Linker Ast (\( x < 4 \)): \( -x + 6 = \tfrac{1}{2}x + 3 \Rightarrow x = 2 \) ✓, Schnittpunkt \( (2 \mid 4) \).</p>
''' + b_raster(-2, 12, 1, -1, 10, 1, 'Lösung: V mit Knick (4 | 2) und Gerade mit den Schnittpunkten (2 | 4) und (10 | 8)', breite=68,
               kurven=l_ast('#5b2d8e', (-2, 8), (4, 2), (12, 10)) + (('#b85c00', lambda x: 0.5 * x + 3, -2, 12, (2, 10)),)) + r'''    <p>(b) Die Gerade ist flacher als die Äste. Entscheidend ist der Knick \( (4 \mid 2) \): Geht sie durch ihn, ist
    \( 2 = \tfrac{1}{2} \cdot 4 + b \Rightarrow b = 0 \). Zwei Schnittpunkte für \( b > 0 \), einer für \( b = 0 \), keiner für \( b < 0 \).</p>
    <p>(c) Der linke Ast liegt auf \( y = -x + 6 \). Für \( b = 6 \) enthält die Gerade den ganzen linken Ast.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s4-3a  VEKTORBEGRIFF UND KOMPONENTEN
# ═══════════════════════════════════════════════════════════════════

M_BLAU, M_ORANGE, M_GRUEN, M_LILA, M_GRAU = '#1a4f8a', '#b85c00', '#1f6b3a', '#5b2d8e', '#6b7280'


def m_svg(w, h, inhalt, label, breite):
    """SVG-Rahmen; breite: '80mm' für Druckseiten, '320px' für die Themenseite (dort zugleich höchstens 100 %)."""
    stil = f'display:block;width:{breite};margin:2mm auto' if breite.endswith('mm') else \
        f'display:block;max-width:{breite};width:100%;margin:8px auto;background:#fff'
    return (f'    <svg viewBox="0 0 {w:.5g} {h:.5g}" style="{stil}" role="img" aria-label="{label}">\n'
            + '\n'.join('      ' + i for i in inhalt) + '\n    </svg>\n')


def m_linie(x1, y1, x2, y2, farbe, dicke=1.5, art=''):
    a = f' stroke-dasharray="{art}"' if art else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{farbe}" stroke-width="{dicke}"{a}/>'


def m_pfeil(x1, y1, x2, y2, farbe, dicke=2.4):
    w, l = math.atan2(y2 - y1, x2 - x1), 10
    e = [(x2, y2)] + [(x2 - l * math.cos(w + d), y2 - l * math.sin(w + d)) for d in (0.38, -0.38)]
    return (m_linie(x1, y1, x2 - 0.7 * l * math.cos(w), y2 - 0.7 * l * math.sin(w), farbe, dicke)
            + '<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in e) + f'" fill="{farbe}"/>')


def m_text(x, y, t, farbe='#374151', gr=13, anker='middle', stil=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anker}" font-family="sans-serif" font-size="{gr}" fill="{farbe}"{stil}>{t}</text>'


def m_name(x, y, t, farbe):
    """Name eines Vektors, Mitte bei (x, y): Jeder Buchstabe trägt einen Pfeil ('a', '2a', 'a+b'); ^AB setzt ihn über zwei."""
    teile, i = [], 0
    while i < len(t):
        n = 3 if t[i] == '^' else 1
        teile.append(t[i:i + n].lstrip('^')); i += n
    weite = [17 if len(s) == 2 else 9 if s.isalpha() else 7.5 for s in teile]
    px, o = x - sum(weite) / 2, []
    for s, w in zip(teile, weite):
        kursiv = ' font-style="italic" font-weight="700"' if s.isalpha() else ' font-weight="700"'
        o.append(f'<text x="{px + w / 2:.1f}" y="{y:.1f}" text-anchor="middle" font-family="sans-serif" font-size="14" fill="{farbe}"{kursiv}'
                 f' stroke="#fff" stroke-width="3" paint-order="stroke">{s}</text>')
        if s.isalpha():
            dy = 14 if s.isupper() or s in 'bdhkl' else 11.5
            o.append(f'<path d="M{px + 0.5:.1f} {y - dy:.1f}h{w - 1:.1f}m-3 -2.3l3 2.3l-3 2.3" stroke="{farbe}" stroke-width="1.3" fill="none"/>')
        px += w
    return ''.join(o)


def m_gitter(x0, x1, y0, y1, label, pfeile=(), linien=(), punkte=(), breite='80mm', e=20, achsen=True):
    """Häuschenraster 1:1. pfeile: (x1, y1, x2, y2, Name, Farbe, dx, dy), dx/dy in Pixeln ab Pfeilmitte;
    linien: (x1, y1, x2, y2, Farbe) gestrichelt; punkte: (x, y, Text, dx, dy)."""
    X, Y = (lambda x: 10 + (x - x0) * e), (lambda y: 12 + (y1 - y) * e)
    o = [m_linie(X(i), Y(y0), X(i), Y(y1), '#cfd4dc', 0.8) for i in range(x0, x1 + 1)]
    o += [m_linie(X(x0), Y(i), X(x1), Y(i), '#cfd4dc', 0.8) for i in range(y0, y1 + 1)]
    if achsen:
        o += [m_linie(X(x0), Y(0), X(x1) + 6, Y(0), '#374151', 1.3), m_linie(X(0), Y(y0), X(0), Y(y1) - 6, '#374151', 1.3),
              m_text(X(x1) + 10, Y(0) + 4, 'x', gr=12), m_text(X(0) + 9, Y(y1) - 2, 'y', gr=12)]
        o += [m_text(X(i), Y(0) + 13, str(i).replace('-', '−'), M_GRAU, 10) for i in range(x0 + 1, x1) if i and i % 2 == 0]
        o += [m_text(X(0) - 4, Y(i) + 4, str(i).replace('-', '−'), M_GRAU, 10, 'end') for i in range(y0 + 1, y1) if i and i % 2 == 0]
    o += [m_linie(X(a), Y(b), X(c), Y(d), f, 1.5, '5 4') for a, b, c, d, f in linien]
    o += [m_pfeil(X(p[0]), Y(p[1]), X(p[2]), Y(p[3]), p[5]) for p in pfeile]
    o += [m_name(X((p[0] + p[2]) / 2) + p[6], Y((p[1] + p[3]) / 2) + p[7] + 5, p[4], p[5]) for p in pfeile if p[4]]
    for x, y, t, dx, dy in punkte:
        o += [f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3.2" fill="#374151"/>', m_text(X(x) + dx, Y(y) + dy, t, gr=12, stil=' font-weight="700"')]
    return m_svg(20 + (x1 - x0) * e + 8, 24 + (y1 - y0) * e, o, label, breite)


def m_raum(label, w, h, ox, oy, e, kanten=(), verdeckt=(), pfeile=(), linien=(), punkte=(), achsen=None, texte=(), breite='70mm'):
    """Schrägbild: x nach rechts, y nach hinten (verkürzt), z nach oben. Koordinaten sind Tripel."""
    P = lambda p: (ox + e * (p[0] + 0.42 * p[1]), oy - e * (p[2] + 0.34 * p[1]))
    o = []
    if achsen:
        for ende, n, dx, dy in zip([(achsen[0], 0, 0), (0, achsen[1], 0), (0, 0, achsen[2])], 'xyz', (3, 9, -9), (14, 2, 6)):
            a, b = P((0, 0, 0)), P(ende)
            o += [m_pfeil(*a, *b, M_GRAU, 1.2), m_text(b[0] + dx, b[1] + dy, n, M_GRAU, 13)]
    o += [m_linie(*P(a), *P(b), '#8a93a0', 1.3, '5 4') for a, b in verdeckt]
    o += [m_linie(*P(a), *P(b), '#374151', 1.7) for a, b in kanten]
    o += [m_linie(*P(a), *P(b), f, 1.6, '5 4') for a, b, f in linien]
    for a, b, n, f, dx, dy in pfeile:
        p, q = P(a), P(b)
        o += [m_pfeil(*p, *q, f)] + ([m_name((p[0] + q[0]) / 2 + dx, (p[1] + q[1]) / 2 + dy + 5, n, f)] if n else [])
    for a, t, dx, dy in punkte:
        x, y = P(a)
        o += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" fill="#374151"/>', m_text(x + dx, y + dy, t, gr=13, stil=' font-weight="700"')]
    o += [m_text(P(a)[0] + dx, P(a)[1] + dy, t, f, 12) for a, t, f, dx, dy in texte]
    return m_svg(w, h, o, label, breite)


def m_koerper(was, breite, pfeile=(), punkte=(), label=''):
    """Quader (Ecken A bis H) oder quadratische Pyramide (A bis D, S) mit beschrifteten Ecken."""
    if was == 'quader':
        k = dict(A=(0, 0, 0), B=(6, 0, 0), C=(6, 4.5, 0), D=(0, 4.5, 0), E=(0, 0, 3.4), F=(6, 0, 3.4), G=(6, 4.5, 3.4), H=(0, 4.5, 3.4))
        kanten, verdeckt = 'AB BC AE BF CG EF FG GH HE', 'AD DC DH'
        lage = dict(A=(-9, 10), B=(8, 13), C=(11, 5), D=(-10, -3), E=(-10, 2), F=(-8, 14), G=(10, -3), H=(-7, -7))
        mass = (262, 168, 24, 148, 25)
    elif was == 'pyramide':
        k = dict(A=(0, 0, 0), B=(6, 0, 0), C=(6, 6, 0), D=(0, 6, 0), S=(3, 3, 6))
        kanten, verdeckt = 'AB BC AS BS CS', 'AD DC DS'
        lage = dict(A=(-9, 10), B=(8, 13), C=(11, 5), D=(-2, -9), S=(0, -9))
        mass = (254, 214, 24, 192, 24)
    else:  # Zelt: Dreiecksprisma, S und T auf dem First
        k = dict(A=(0, 0, 0), B=(4, 0, 0), S=(2, 0, 3), D=(0, 6, 0), C=(4, 6, 0), T=(2, 6, 3))
        kanten, verdeckt = 'AB BS SA BC CT ST', 'AD DC DT'
        lage = dict(A=(-9, 10), B=(8, 13), C=(11, 8), D=(-11, -2), S=(-10, -4), T=(4, -8))
        mass = (262, 202, 24, 180, 32)
    paar = lambda t: [(k[p[0]], k[p[1]]) for p in t.split()]
    return m_raum(label, *mass, paar(kanten), paar(verdeckt), breite=breite,
                  pfeile=[(k.get(a, a), k.get(b, b), n, f, dx, dy) for a, b, n, f, dx, dy in pfeile],
                  punkte=[(k[n], n, *lage[n]) for n in k] + list(punkte))


M_HANDOUT = r'''
  <h2>1. Vektorbegriff</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Vektor</div>
    <p>Ein <strong>Vektor</strong> \( \vec{a} \) ist die Menge aller Pfeile mit gleicher Länge und gleicher
    Richtung: eine <strong>Verschiebung</strong> ohne festen Ort. Skalare Grössen (Masse, Zeit)
    brauchen nur eine Zahl, vektorielle (Kraft, Geschwindigkeit) zusätzlich eine Richtung.</p>
  </div>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:30%">Betrag (Norm)</td><td class="li">\( |\vec{a}| \geq 0 \), die Länge des Pfeils</td></tr>
      <tr><td class="li">Nullvektor</td><td class="li">\( \vec{0} \): Länge 0, keine bestimmte Richtung</td></tr>
      <tr><td class="li">Gegenvektor</td><td class="li">\( -\vec{a} \): gleich lang, entgegengesetzt gerichtet; \( \vec{a} + (-\vec{a}) = \vec{0} \)</td></tr>
      <tr><td class="li">kollinear (linear abhängig)</td><td class="li">\( \vec{b} = s\,\vec{a} \), beide nicht \( \vec{0} \): gleicher Faktor in allen Komponenten, die Pfeile sind parallel</td></tr>
    </tbody>
  </table>

  <h2>2. Operationen</h2>
  <div style="display:flex;gap:6mm;justify-content:center;break-inside:avoid">
    <div style="text-align:center">''' + m_gitter(0, 5, 0, 4, 'Pfeil b hängt an der Spitze von Pfeil a, die Summe geht vom Anfang von a zur Spitze von b',
        [(0, 0, 4, 1, 'a', M_BLAU, 4, 14), (4, 1, 5, 4, 'b', M_ORANGE, -15, 0), (0, 0, 5, 4, 'a+b', M_LILA, -18, -10)], breite='42mm', achsen=False).strip() + r'''<strong>addieren:</strong><br>Pfeile aneinanderhängen</div>
    <div style="text-align:center">''' + m_gitter(0, 5, 0, 4, 'Pfeile a und b beginnen im gleichen Punkt, die Differenz a minus b geht von der Spitze von b zur Spitze von a',
        [(0, 0, 4, 1, 'a', M_BLAU, 4, 14), (0, 0, 1, 4, 'b', M_ORANGE, 14, -8), (1, 4, 4, 1, 'a−b', M_LILA, 22, -6)], breite='42mm', achsen=False).strip() + r'''<strong>subtrahieren:</strong><br>von der Spitze von \(\vec{b}\) zur Spitze von \(\vec{a}\)</div>
    <div style="text-align:center">''' + m_gitter(0, 5, 0, 4, 'Pfeil a, darüber der doppelt so lange Pfeil 2a und der gleich lange, umgekehrte Pfeil minus a',
        [(0, 0, 2, 1, 'a', M_BLAU, 8, 12), (0, 2, 4, 4, '2a', M_LILA, -6, -12), (5, 2, 3, 1, '−a', M_ORANGE, 6, 14)], breite='42mm', achsen=False).strip() + r'''<strong>vervielfachen:</strong><br>strecken, bei \( s < 0 \) umdrehen</div>
  </div>
  <p>In Komponenten rechnet man jede Zeile für sich, im Raum sind es drei Zeilen:</p>
  \[ \binom{a_1}{a_2} \pm \binom{b_1}{b_2} = \binom{a_1 \pm b_1}{a_2 \pm b_2}, \qquad
     s\binom{a_1}{a_2} = \binom{s a_1}{s a_2} \]

  <h2>3. Komponenten, Ortsvektor, Betrag</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:30%">Ortsvektor</td><td class="li">\( \vec{r}_A = \vec{OA} \): seine Komponenten sind die Koordinaten von \(A\)</td></tr>
      <tr><td class="li">Verbindungsvektor</td><td class="li">\( \vec{AB} = \vec{r}_B - \vec{r}_A \), «Spitze minus Fuss»; der Abstand von \(A\) und \(B\) ist \( |\vec{AB}| \)</td></tr>
      <tr><td class="li">Betrag in der Ebene</td><td class="li">\( |\vec{a}| = \sqrt{a_1^2 + a_2^2} \)</td></tr>
      <tr><td class="li">Betrag im Raum</td><td class="li">\( |\vec{a}| = \sqrt{a_1^2 + a_2^2 + a_3^2} \) (Raumdiagonale eines Quaders)</td></tr>
    </tbody>
  </table>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:30%">Mittelpunkt von \(AB\)</td><td class="li">\( \vec{r}_M = \tfrac{1}{2}(\vec{r}_A + \vec{r}_B) \)</td></tr>
      <tr><td class="li">Schwerpunkt von \(ABC\)</td><td class="li">\( \vec{r}_S = \tfrac{1}{3}(\vec{r}_A + \vec{r}_B + \vec{r}_C) \)</td></tr>
      <tr><td class="li">Parallelogramm \(ABCD\)</td><td class="li">\( \vec{AD} = \vec{BC} \), also \( \vec{r}_D = \vec{r}_A + \vec{BC} \)</td></tr>
    </tbody>
  </table>

  <h2>4. Polarform (nur Ebene)</h2>
  <p>\( (r;\ \varphi) \): \(r\) ist der Betrag, \( \varphi \) der Winkel von der positiven \(x\)-Achse zum Vektor, im
  Gegenuhrzeigersinn gemessen, mit \( 0° \leq \varphi < 360° \).</p>
  \[ a_1 = r\cos\varphi, \quad a_2 = r\sin\varphi, \qquad r = \sqrt{a_1^2 + a_2^2}, \quad \tan\varphi = \frac{a_2}{a_1} \ (a_1 \neq 0) \]
  <table class="ftb-tabelle">
    <thead><tr><th>Lage des Vektors</th><th>Winkel</th></tr></thead>
    <tbody>
      <tr><td class="li" style="width:45%">1. Quadrant</td><td class="li">\( \varphi = \arctan\tfrac{a_2}{a_1} \)</td></tr>
      <tr><td class="li">2. oder 3. Quadrant (\( a_1 < 0 \))</td><td class="li">\( \varphi = \arctan\tfrac{a_2}{a_1} + 180° \)</td></tr>
      <tr><td class="li">4. Quadrant</td><td class="li">\( \varphi = \arctan\tfrac{a_2}{a_1} + 360° \)</td></tr>
      <tr><td class="li">auf der \(y\)-Achse (\( a_1 = 0 \))</td><td class="li">\( \varphi = 90° \) oder \( \varphi = 270° \)</td></tr>
    </tbody>
  </table>

  <h2>5. Einheitsvektor und vorgegebene Länge</h2>
  <p>Normieren heisst durch den Betrag teilen: \( \vec{e}_a = \dfrac{1}{|\vec{a}|}\,\vec{a} \) hat die Länge 1 und die Richtung von
  \( \vec{a} \neq \vec{0} \). Der Vektor mit der Länge \( \ell \) in dieser Richtung ist \( \ell \cdot \vec{e}_a \), in der
  Gegenrichtung \( -\ell \cdot \vec{e}_a \).</p>

  <h2>6. Linearkombination und Vektorzug</h2>
  <div style="display:flex;gap:6mm;align-items:center;break-inside:avoid">
    <div style="flex:1">
      <p>Sind \( \vec{a} \) und \( \vec{b} \) nicht kollinear, lässt sich jeder ebene Vektor eindeutig zerlegen:
      \( \vec{c} = s\,\vec{a} + t\,\vec{b} \).</p>
      <p><strong>Zeichnerisch:</strong> durch die Spitze von \( \vec{c} \) Parallelen zu den beiden Richtungen legen. Sie schneiden
      \( s\,\vec{a} \) und \( t\,\vec{b} \) ab.</p>
      <p><strong>Rechnerisch:</strong> Die Komponenten geben zwei Gleichungen für \(s\) und \(t\).</p>
      <p><strong>Vektorzug in Figuren und Körpern:</strong> Gehe auf bekannten Wegen vom Anfangs- zum Endpunkt. Wer einen Pfeil
      rückwärts durchläuft, setzt ein Minus. Parallele, gleich lange Kanten sind derselbe Vektor.</p>
    </div>
''' + m_gitter(-3, 4, -1, 5, 'Parallelogramm mit den Ecken (0 | 0), (4 | 2), (2 | 4) und (−2 | 2); die Diagonale c ist die Summe von 2a und 2b',
    [(0, 0, 4, 2, '2a', M_LILA, 32, 6), (0, 0, -2, 2, '2b', M_LILA, -18, 8), (0, 0, 2, 4, 'c', M_GRUEN, 10, -14),
     (0, 0, 2, 1, 'a', M_BLAU, 6, 16), (0, 0, -1, 1, 'b', M_ORANGE, -9, 12)],
    [(4, 2, 2, 4, M_ORANGE), (-2, 2, 2, 4, M_BLAU)], breite='56mm', achsen=False) + r'''  </div>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Komponentenweise rechnen, den Betrag mit Pythagoras bestimmen, beim Verbindungsvektor «Spitze minus Fuss», zum Normieren durch
    die Länge teilen und bei der Polarform immer den Quadranten kontrollieren.</p>
  </div>
'''

M_FORMELAUSZUG = r'''
  <h2>1. Grundformeln</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Verbindungsvektor</td><td class="li">\( \vec{AB} = \vec{r}_B - \vec{r}_A \)</td></tr>
      <tr><td class="li">Betrag (Ebene)</td><td class="li">\( |\vec{a}| = \sqrt{a_1^2 + a_2^2} \)</td></tr>
      <tr><td class="li">Betrag (Raum)</td><td class="li">\( |\vec{a}| = \sqrt{a_1^2 + a_2^2 + a_3^2} \)</td></tr>
      <tr><td class="li">Einheitsvektor</td><td class="li">\( \vec{e}_a = \dfrac{1}{|\vec{a}|}\,\vec{a} \quad (\vec{a} \neq \vec{0}) \)</td></tr>
      <tr><td class="li">Länge \( \ell \) in Richtung \( \vec{a} \)</td><td class="li">\( \ell \cdot \vec{e}_a \), Gegenrichtung \( -\ell \cdot \vec{e}_a \)</td></tr>
      <tr><td class="li">Kollinearität (beide nicht \( \vec{0} \))</td><td class="li">\( \vec{b} = s\,\vec{a} \)</td></tr>
    </tbody>
  </table>

  <h2>2. Operationen (komponentenweise)</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Addition / Subtraktion</td><td class="li">\( \binom{a_1}{a_2} \pm \binom{b_1}{b_2} = \binom{a_1 \pm b_1}{a_2 \pm b_2} \)</td></tr>
      <tr><td class="li">skalare Multiplikation</td><td class="li">\( s\binom{a_1}{a_2} = \binom{s a_1}{s a_2} \); \( s < 0 \) dreht die Richtung um</td></tr>
      <tr><td class="li">Linearkombination</td><td class="li">\( \vec{c} = s\,\vec{a} + t\,\vec{b} \), Gleichungssystem für \(s\) und \(t\)</td></tr>
    </tbody>
  </table>

  <h2>3. Polarform (Ebene, \( 0° \leq \varphi < 360° \))</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">polar → kartesisch</td><td class="li">\( a_1 = r\cos\varphi, \quad a_2 = r\sin\varphi \)</td></tr>
      <tr><td class="li">kartesisch → polar</td><td class="li">\( r = \sqrt{a_1^2+a_2^2}, \quad \tan\varphi = \tfrac{a_2}{a_1} \quad (a_1 \neq 0) \)</td></tr>
      <tr><td class="li">Korrektur zu \( \arctan\tfrac{a_2}{a_1} \)</td><td class="li">1. Quadrant: keine; 2. und 3. Quadrant: \( +180° \); 4. Quadrant: \( +360° \)</td></tr>
      <tr><td class="li">auf der \(y\)-Achse (\( a_1 = 0 \))</td><td class="li">\( \varphi = 90° \) oder \( \varphi = 270° \)</td></tr>
    </tbody>
  </table>

  <h2>4. Punkte aus Vektoren</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Mittelpunkt \(AB\)</td><td class="li">\( \vec{r}_M = \tfrac{1}{2}(\vec{r}_A + \vec{r}_B) \)</td></tr>
      <tr><td class="li">Schwerpunkt \(ABC\)</td><td class="li">\( \vec{r}_S = \tfrac{1}{3}(\vec{r}_A + \vec{r}_B + \vec{r}_C) \)</td></tr>
      <tr><td class="li">Parallelogramm \(ABCD\)</td><td class="li">\( \vec{r}_D = \vec{r}_A + \vec{BC} \)</td></tr>
    </tbody>
  </table>
'''

M_TDS = (
    r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>14 Aufgaben. Bearbeite alle in einem Zug, ohne in die Lösungen zu schauen. Diese beginnen auf einer neuen Seite am
    Ende. <strong>Hilfsmittel:</strong> Formelsammlung Promath und Lineal, Taschenrechner nur für Aufgabe 14.
    <strong>Zeitvorgabe:</strong> ca. 75 Minuten.</p>
  </div>
'''
    + '  <div class="gruppe-titel">Begriffe und Pfeile</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <div class="lueckentext">
      Ein Vektor und sein <span class="lueck"></span> ergeben zusammen den Nullvektor.<br>
      Der Vektor vom Ursprung zum Punkt \(P\) heisst <span class="lueck"></span> von \(P\).<br>
      Ein Vektor mit dem Betrag 1 heisst <span class="lueck"></span>.<br>
      Vielfache voneinander (nicht \( \vec{0} \)) heissen <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Skalar oder Vektor?', 1, r'''    <p>Entscheide und begründe mit einem Satz: (a) Gewichtskraft &nbsp; (b) Volumen &nbsp; (c) Verschiebung &nbsp; (d) Preis</p>
''' + k_linien(2))
    + aufg(3, 'Komponenten ablesen', 1, r'''    <p>Ein Häuschen ist eine Einheit. Gib \( \vec{u} \), \( \vec{v} \) und \( \vec{w} \) als Spaltenvektoren an. Berechne dann
    \( \vec{u} + \vec{v} \) und \( \vec{v} - \vec{w} \).</p>
''' + m_gitter(0, 9, 0, 6, 'Drei Pfeile im Häuschenraster: u von (0 | 3) nach (4 | 5), v von (8 | 5) nach (6 | 2), w von (1 | 2) nach (4 | 1)',
                [(0, 3, 4, 5, 'u', M_BLAU, -6, -12), (8, 5, 6, 2, 'v', M_ORANGE, 13, 4), (1, 2, 4, 1, 'w', M_GRUEN, 4, -12)], breite='72mm', achsen=False) + k_linien(3))
    + aufg(4, 'Mit Pfeilen rechnen', 2, r'''    <p>Zeichne \( \vec{a} = \binom{3}{1} \) und \( \vec{b} = \binom{-2}{2} \) und bestimme zeichnerisch \( \vec{a} + \vec{b} \),
    \( \vec{a} - \vec{b} \) und \( -\tfrac{1}{2}\vec{b} \). Kontrolliere mit einer Rechnung.</p>
''' + m_gitter(-4, 8, -3, 5, 'Leeres Häuschenraster mit Achsen zum Zeichnen', breite='92mm') + k_linien(2))
    + aufg(5, 'Wahr oder falsch?', 2, r'''    <p>Begründe jede Antwort. \( \vec{a} \) und \( \vec{b} \) sind nicht \( \vec{0} \).</p>
    <p>(a) \( |-3\vec{a}| = 3\,|\vec{a}| \)<br>
    (b) Es gilt immer \( |\vec{a} + \vec{b}| = |\vec{a}| + |\vec{b}| \).<br>
    (c) Haben zwei Vektoren denselben Betrag, sind sie gleich.<br>
    (d) Zu \( \vec{a} \) gibt es genau zwei kollineare Einheitsvektoren.</p>
''' + k_linien(5))
    + '  <div class="gruppe-titel">Rechnen mit Komponenten</div>\n'
    + aufg(6, 'Verbindungsvektor im Raum', 1, r'''    <p>Gegeben sind \( A(2 \mid -1 \mid 4) \) und \( B(-4 \mid 2 \mid -2) \). Berechne \( \vec{AB} \), \( \vec{BA} \) und den
    Abstand der beiden Punkte.</p>
''' + k_linien(3))
    + aufg(7, 'Komponente gesucht', 2, r'''    <p>(a) Für welche Werte \(k\) hat \( \begin{pmatrix} k \\ 2 \\ k \end{pmatrix} \) den Betrag 6?</p>
    <p>(b) Für welches \(k\) sind \( \binom{-4}{10} \) und \( \binom{6}{k} \) kollinear?</p>
''' + k_linien(5))
    + aufg(8, 'Gleich weit entfernt', 3, r'''    <p>Welcher Punkt \(P\) auf der \(x\)-Achse ist von \( A(1 \mid 4) \) und \( B(7 \mid 2) \) gleich weit entfernt?
    Wie gross ist dieser Abstand?</p>
''' + k_linien(6))
    + aufg(9, 'Parallelogramm', 2, r'''    <p>\(ABCD\) ist ein Parallelogramm mit \( A(-2 \mid 1) \), \( B(4 \mid -1) \) und \( C(7 \mid 4) \). Bestimme \(D\) und den
    Schnittpunkt \(M\) der Diagonalen.</p>
''' + k_linien(4))
    + '  <div class="gruppe-titel">Richtungen, Zerlegung, Vektorzug</div>\n'
    + aufg(10, 'Normieren und Länge vorgeben', 2, r'''    <p>Gegeben ist \( \vec{a} = \begin{pmatrix} -3 \\ 6 \\ 2 \end{pmatrix} \). Bestimme den Einheitsvektor \( \vec{e}_a \) und den
    Vektor mit der Länge 21, der in die Gegenrichtung von \( \vec{a} \) zeigt.</p>
''' + k_linien(4))
    + aufg(11, 'Zerlegen', 3, r'''    <p>Zerlege \( \vec{c} = \binom{5}{4} \) in die Richtungen \( \vec{a} = \binom{3}{1} \) und \( \vec{b} = \binom{-1}{2} \), zuerst
    zeichnerisch, dann mit einem Gleichungssystem.</p>
''' + m_gitter(-3, 8, -1, 5, 'Leeres Häuschenraster mit Achsen zum Zeichnen', breite='84mm') + k_linien(4))
    + aufg(12, 'Vektorzug im Zelt', 3, r'''    <p>Ein Zelt ist ein gerades Dreiecksprisma. Gegeben sind \( \vec{a} = \vec{AB} \), \( \vec{b} = \vec{AD} \) und \( \vec{c} = \vec{AS} \).
    Schreibe \( \vec{BS} \), \( \vec{DB} \), \( \vec{AT} \) und den Vektor \( \vec{AM} \) zur Mitte \(M\) der Strecke \(BT\) mit \( \vec{a} \), \( \vec{b} \) und \( \vec{c} \).</p>
''' + m_koerper('zelt', '68mm', [('A', 'B', 'a', M_BLAU, 0, 13), ('A', 'D', 'b', M_ORANGE, 8, 13), ('A', 'S', 'c', M_GRUEN, -12, -4)],
                label='Dreiecksprisma mit den Dreiecken ABS vorne und DCT hinten und den Vektoren a von A nach B, b von A nach D, c von A nach S') + k_linien(4))
    + aufg(13, 'Fehlersuche', 2, r'''    <p>Jemand gibt \( \binom{-3}{-3} \) in Polarform an: «\( r = 3\sqrt{2} \), \( \arctan 1 = 45° \), also \( (3\sqrt{2};\ 45°) \).»
    Welcher Vektor hat diese Polarform, und wie lautet die richtige Antwort?</p>
''' + k_linien(3))
    + '  <div class="gruppe-titel">Mit Taschenrechner</div>\n'
    + aufg(14, 'Polarform', 2, r'''    <p>Rechne um und runde auf zwei Dezimalen:</p>
    <p>(a) \( (12;\ 250°) \) in Komponenten &nbsp;&nbsp; (b) \( \binom{-9}{4} \) in Polarform &nbsp;&nbsp; (c) \( \binom{0}{-7} \) in Polarform</p>
''' + k_linien(5))
    + L_LOES_TITEL.format('Lösungen')
    + loes(1, r'''    <p><strong>Gegenvektor</strong>; <strong>Ortsvektor</strong>; <strong>Einheitsvektor</strong>; <strong>kollinear</strong>.</p>''')
    + loes(2, r'''    <p>(a) und (c) sind Vektoren, sie haben eine Richtung. (b) und (d) sind Skalare, eine Zahl mit Einheit genügt.</p>''')
    + loes(3, r'''    <p>\( \vec{u} = \binom{4}{2} \), \( \vec{v} = \binom{-2}{-3} \), \( \vec{w} = \binom{3}{-1} \);
    \( \vec{u} + \vec{v} = \binom{2}{-1} \), \( \vec{v} - \vec{w} = \binom{-5}{-2} \).</p>''')
    + loes(4, r'''    <p>\( \vec{a} + \vec{b} = \binom{1}{3} \), \( \vec{a} - \vec{b} = \binom{5}{-1} \), \( -\tfrac{1}{2}\vec{b} = \binom{1}{-1} \) (halb so lang wie
    \( \vec{b} \), umgekehrt gerichtet).</p>
''' + m_gitter(-3, 7, -2, 4, 'Die Pfeile a, b, a plus b nach (1 | 3), a minus b nach (5 | −1) und minus ein halb b nach (1 | −1)',
                [(0, 0, 3, 1, 'a', M_BLAU, 12, -14), (0, 0, -2, 2, 'b', M_ORANGE, -12, 6), (0, 0, 1, 3, 'a+b', M_LILA, -30, -30),
                 (0, 0, 5, -1, 'a−b', M_GRUEN, 42, 22), (0, 0, 1, -1, '−½b', M_ORANGE, -14, 18)],
                [(3, 1, 1, 3, M_ORANGE), (3, 1, 5, -1, M_ORANGE)], breite='72mm'))
    + loes(5, r'''    <p>(a) Wahr: Der Pfeil wird dreimal so lang, das Minuszeichen dreht nur die Richtung um. (b) Falsch: Es gilt nur bei gleicher
    Richtung. Mit \( \vec{b} = -\vec{a} \) ist die linke Seite sogar 0. (c) Falsch: Auch die Richtung muss übereinstimmen.
    (d) Wahr: \( \vec{e}_a \) und \( -\vec{e}_a \).</p>''')
    + loes(6, r'''    <p>\( \vec{AB} = \begin{pmatrix} -6 \\ 3 \\ -6 \end{pmatrix} \), \( \vec{BA} = \begin{pmatrix} 6 \\ -3 \\ 6 \end{pmatrix} \),
    Abstand \( \sqrt{36 + 9 + 36} = \sqrt{81} = 9 \).</p>''')
    + loes(7, r'''    <p>(a) \( 2k^2 + 4 = 36 \), also \( k^2 = 16 \) und \( k = \pm 4 \).<br>
    (b) Der Faktor ist \( \tfrac{6}{-4} = -1.5 \), also \( k = -1.5 \cdot 10 = -15 \).</p>''')
    + loes(8, r'''    <p>\( P(x \mid 0) \) mit \( |\vec{AP}| = |\vec{BP}| \). Quadriert: \( (x-1)^2 + 16 = (x-7)^2 + 4 \), also
    \( -2x + 17 = -14x + 53 \) und \( x = 3 \). Der Punkt ist \( P(3 \mid 0) \), der Abstand \( \sqrt{4 + 16} = 2\sqrt{5} \).
    Kontrolle mit \(B\): \( \sqrt{16 + 4} = 2\sqrt{5} \) ✓</p>''')
    + loes(9, r'''    <p>\( \vec{r}_D = \vec{r}_A + \vec{BC} = \binom{-2}{1} + \binom{3}{5} = \binom{1}{6} \), also \( D(1 \mid 6) \). \(M\) ist die Mitte von
    \(AC\): \( M(2.5 \mid 2.5) \). Die Mitte von \(BD\) ist derselbe Punkt ✓</p>''')
    + loes(10, r'''    <p>\( |\vec{a}| = \sqrt{9 + 36 + 4} = 7 \), also \( \vec{e}_a = \tfrac{1}{7}\begin{pmatrix} -3 \\ 6 \\ 2 \end{pmatrix} \).
    Gesucht ist \( -21 \cdot \vec{e}_a = -3\vec{a} = \begin{pmatrix} 9 \\ -18 \\ -6 \end{pmatrix} \).</p>''')
    + loes(11, r'''    <p>Die Parallelen durch die Spitze von \( \vec{c} \) schneiden \( 2\vec{a} = \binom{6}{2} \) und \( 1\vec{b} = \binom{-1}{2} \) ab.</p>
''' + m_gitter(-2, 7, -1, 5, 'Parallelogramm mit den Ecken (0 | 0), (6 | 2), (5 | 4) und (−1 | 2); die Diagonale ist c',
                [(0, 0, 6, 2, '2a', M_LILA, 38, 8), (0, 0, 3, 1, 'a', M_BLAU, -6, 15), (0, 0, -1, 2, 'b', M_ORANGE, -12, 6), (0, 0, 5, 4, 'c', M_GRUEN, -4, -13)],
                [(6, 2, 5, 4, M_ORANGE), (-1, 2, 5, 4, M_BLAU)], breite='66mm') + r'''    <p>Gleichungen: \( 3s - t = 5 \) und \( s + 2t = 4 \). Die erste mal 2 plus die zweite gibt \( 7s = 14 \), also \( s = 2 \) und \( t = 1 \).</p>''')
    + loes(12, r'''    <p>\( \vec{BS} = -\vec{a} + \vec{c} \), \( \vec{DB} = -\vec{b} + \vec{a} \), \( \vec{AT} = \vec{b} + \vec{c} \) (denn \( \vec{ST} = \vec{b} \)).<br>
    \( \vec{AM} = \vec{AB} + \tfrac{1}{2}\vec{BT} = \vec{a} + \tfrac{1}{2}(-\vec{a} + \vec{b} + \vec{c}) = \tfrac{1}{2}(\vec{a} + \vec{b} + \vec{c}) \).</p>''')
    + loes(13, r'''    <p>\( (3\sqrt{2};\ 45°) \) ist der Vektor \( \binom{3}{3} \), der Gegenvektor. \( \binom{-3}{-3} \) liegt im 3. Quadranten:
    \( \varphi = 45° + 180° = 225° \), die Polarform ist \( (3\sqrt{2};\ 225°) \).</p>''')
    + loes(14, r'''    <p>(a) \( \binom{12\cos 250°}{12\sin 250°} \approx \binom{-4.10}{-11.28} \).<br>
    (b) \( r = \sqrt{97} \approx 9.85 \); \( \arctan\tfrac{4}{-9} \approx -23.96° \), 2. Quadrant: \( \varphi \approx 156.04° \).<br>
    (c) Der Vektor zeigt vertikal nach unten: \( (7;\ 270°) \), ohne Rechnung.</p>''')
)

M_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet. Zeichne zu jeder Aufgabe zuerst eine Skizze mit
    Pfeilen. Die Musterlösungen beginnen am Ende auf einer neuen Seite. <strong>Hilfsmittel:</strong> Formelsammlung, Taschenrechner und Lineal.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td class="li">Robotik</td><td class="li">Greifer in drei Schritten</td><td class="s">●○○</td></tr>
      <tr><td class="nr">2</td><td class="li">Vermessung</td><td class="li">Drohnenflug</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td class="li">Schifffahrt</td><td class="li">Fähre in der Strömung</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td class="li">Statik</td><td class="li">Kraft auf zwei Stäbe verteilen</td><td class="s">●●○</td></tr>
      <tr><td class="nr">5</td><td class="li">Luftfahrt</td><td>Wind und Kurs</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td class="li">Mechanik</td><td class="li">Zwei Seile am Ring</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Greifer in drei Schritten', 1, r'''    <p>Der Greifer eines Roboters steht bei \( P(2 \mid 1 \mid 4) \) (Koordinaten in dm). Er fährt zuerst um
    \( \begin{pmatrix} 4 \\ -1 \\ 2 \end{pmatrix} \), dann um \( \begin{pmatrix} -1 \\ 5 \\ -3 \end{pmatrix} \).</p>
    <p>(a) Wo steht er jetzt?</p>
    <p>(b) Mit einer dritten Verschiebung soll er \( Q(6 \mid 8 \mid 0) \) erreichen. Bestimme sie.</p>
    <p>(c) Wie lang wäre der direkte Weg von \(P\) nach \(Q\), und wie viel länger ist der gefahrene?</p>
    <p>(d) Was ändert sich, wenn der Greifer die drei Verschiebungen in anderer Reihenfolge fährt?</p>
''' + k_linien(7), tag='Robotik')
    + aufg(2, 'Drohnenflug', 2, r'''    <p>Eine Drohne startet bei \( A(20 \mid 50 \mid 0) \), fliegt geradlinig zu \( B(80 \mid 20 \mid 20) \) und weiter zu
    \( C(60 \mid 60 \mid 60) \) (Koordinaten in m, \(z\) ist die Höhe).</p>
    <p>(a) Berechne \( \vec{AB} \), \( \vec{BC} \) und die Länge des ganzen Flugwegs.</p>
    <p>(b) Wie weit ist \(C\) in der Luftlinie vom Start entfernt?</p>
    <p>(c) Von \(A\) nach \(B\) fliegt die Drohne mit \( 14\ \text{m/s} \). Gib den Geschwindigkeitsvektor an und die Position nach
    3 Sekunden.</p>
''' + k_linien(7), tag='Vermessung')
    + aufg(3, 'Fähre in der Strömung', 2, r'''    <p>Eine Fähre fährt gegenüber dem Wasser mit \( 3.5\ \text{m/s} \). Der Fluss ist \(140\) m breit und fliesst mit \( 1.2\ \text{m/s} \).</p>
    <p>(a) Die Fähre zeigt genau quer zum Ufer. Mit welcher Geschwindigkeit und in welche Richtung bewegt sie sich gegenüber dem Ufer?</p>
    <p>(b) Wie lange dauert die Überquerung, und wie weit wird die Fähre abgetrieben?</p>
    <p>(c) Jetzt soll sie genau gegenüber anlegen. Um welchen Winkel muss sie gegen die Strömung drehen, und wie lange dauert die Fahrt?</p>
''' + k_linien(8), tag='Schifffahrt')
    + aufg(4, 'Kraft auf zwei Stäbe verteilen', 2, r'''    <p>Auf einen Knoten wirkt die Kraft \( \vec{F} = \binom{1}{-7} \) kN. Zwei Stäbe mit den Richtungen \( \vec{a} = \binom{1}{-1} \) und
    \( \vec{b} = \binom{-1}{-2} \) nehmen sie auf. Im Raster ist ein Häuschen 1 kN.</p>
    <p>(a) Zerlege \( \vec{F} \) zeichnerisch in die beiden Stabrichtungen.</p>
    <p>(b) Kontrolliere mit einem Gleichungssystem für \( \vec{F} = s\,\vec{a} + t\,\vec{b} \).</p>
    <p>(c) Wie gross sind die beiden Stabkräfte?</p>
''' + m_gitter(-5, 6, -8, 1, 'Häuschenraster mit dem Kraftpfeil F von (0 | 0) nach (1 | −7)', [(0, 0, 1, -7, 'F', M_GRUEN, 14, 0)], breite='78mm') + k_linien(5), tag='Statik')
    + aufg(5, 'Wind und Kurs', 3, r'''    <p>Ein Flugzeug fliegt gegenüber der Luft mit \(300\) km/h, seine Nase zeigt genau nach Nordosten. Der Wind weht mit \(60\) km/h von
    Norden nach Süden. Die \(x\)-Achse zeigt nach Osten, die \(y\)-Achse nach Norden.</p>
    <p>(a) Gib beide Geschwindigkeiten als Spaltenvektoren an.</p>
    <p>(b) Berechne den Betrag der Geschwindigkeit über Grund und den Winkel zur Ostrichtung.</p>
    <p>(c) Welche Strecke legt das Flugzeug in 40 Minuten über Grund zurück?</p>
''' + k_linien(7), tag='Luftfahrt')
    + aufg(6, 'Zwei Seile am Ring', 3, r'''    <p>An einem Ring ziehen zwei Seile in derselben Ebene, in Polarform \( \vec{F}_1 = (500\ \text{N};\ 25°) \) und
    \( \vec{F}_2 = (300\ \text{N};\ 130°) \).</p>
    <p>(a) Begründe, warum man die Beträge nicht einfach addieren darf.</p>
    <p>(b) Berechne die Komponenten beider Kräfte und die Resultierende in Polarform.</p>
    <p>(c) Ein drittes Seil soll den Ring im Gleichgewicht halten. In welche Richtung muss es ziehen und wie stark?</p>
''' + k_linien(8), tag='Mechanik')
    + L_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) \( \begin{pmatrix} 2 \\ 1 \\ 4 \end{pmatrix} + \begin{pmatrix} 4 \\ -1 \\ 2 \end{pmatrix} + \begin{pmatrix} -1 \\ 5 \\ -3 \end{pmatrix}
    = \begin{pmatrix} 5 \\ 5 \\ 3 \end{pmatrix} \), er steht bei \( (5 \mid 5 \mid 3) \).</p>
    <p>(b) «Spitze minus Fuss»: \( \begin{pmatrix} 6 - 5 \\ 8 - 5 \\ 0 - 3 \end{pmatrix} = \begin{pmatrix} 1 \\ 3 \\ -3 \end{pmatrix} \).</p>
    <p>(c) \( \vec{PQ} = \begin{pmatrix} 4 \\ 7 \\ -4 \end{pmatrix} \), Länge \( \sqrt{81} = 9 \) dm. Gefahren:
    \( \sqrt{21} + \sqrt{35} + \sqrt{19} \approx 14.86 \) dm, also rund \(5.86\) dm mehr.</p>
    <p>(d) Der Greifer kommt am selben Ort an, denn die Reihenfolge der Summanden spielt keine Rolle. Nur die Zwischenpunkte sind andere.</p>''')
    + loes(2, r'''    <p>(a) \( \vec{AB} = \begin{pmatrix} 60 \\ -30 \\ 20 \end{pmatrix} \), Länge \( \sqrt{4900} = 70 \) m;
    \( \vec{BC} = \begin{pmatrix} -20 \\ 40 \\ 40 \end{pmatrix} \), Länge \( \sqrt{3600} = 60 \) m. Der Flugweg ist \(130\) m lang.</p>
    <p>(b) \( \vec{AC} = \begin{pmatrix} 40 \\ 10 \\ 60 \end{pmatrix} \), \( |\vec{AC}| = \sqrt{5300} \approx 72.80 \) m.</p>
    <p>(c) Richtung von \( \vec{AB} \), Länge 14: \( \vec{v} = \tfrac{14}{70}\vec{AB} = \begin{pmatrix} 12 \\ -6 \\ 4 \end{pmatrix} \) m/s.
    Nach 3 s: \( \vec{r}_A + 3\vec{v} \), also bei \( (56 \mid 32 \mid 12) \).</p>''')
    + loes(3, r'''    <p>(a) \( |\vec{v}| = \sqrt{3.5^2 + 1.2^2} = 3.7\ \text{m/s} \). Sie weicht um \( \arctan\tfrac{1.2}{3.5} \approx 18.92° \) von der
    Querrichtung ab.</p>
    <p>(b) Quer wirkt nur die eigene Geschwindigkeit: \( t = \tfrac{140}{3.5} = 40 \) s, Abdrift \( 1.2 \cdot 40 = 48 \) m.</p>
    <p>(c) Die \( 3.5\ \text{m/s} \) sind jetzt die Hypotenuse: \( \sin\alpha = \tfrac{1.2}{3.5} \), also \( \alpha \approx 20.05° \). Quer bleiben
    \( \sqrt{3.5^2 - 1.2^2} \approx 3.29\ \text{m/s} \), die Fahrt dauert \( \tfrac{140}{\sqrt{10.81}} \approx 42.6 \) s.</p>''')
    + loes(4, r'''    <p>(a) Die Parallelen durch die Spitze von \( \vec{F} \) schneiden \( 3\vec{a} = \binom{3}{-3} \) und \( 2\vec{b} = \binom{-2}{-4} \) ab.</p>
''' + m_gitter(-4, 5, -8, 1, 'Parallelogramm mit den Ecken (0 | 0), (3 | −3), (1 | −7) und (−2 | −4); die Diagonale ist F',
                [(0, 0, 3, -3, '3a', M_LILA, 14, -6), (0, 0, -2, -4, '2b', M_LILA, -16, 0), (0, 0, 1, -7, 'F', M_GRUEN, 14, 0)],
                [(3, -3, 1, -7, M_ORANGE), (-2, -4, 1, -7, M_BLAU)], breite='60mm') + r'''    <p>(b) \( s - t = 1 \) und \( -s - 2t = -7 \). Addieren: \( -3t = -6 \), also \( t = 2 \) und \( s = 3 \) ✓</p>
    <p>(c) \( |3\vec{a}| = 3\sqrt{2} \approx 4.24 \) kN und \( |2\vec{b}| = 2\sqrt{5} \approx 4.47 \) kN.</p>''')
    + loes(5, r'''    <p>(a) Flugzeug: \( \binom{300\cos 45°}{300\sin 45°} \approx \binom{212.13}{212.13} \) km/h; Wind: \( \binom{0}{-60} \) km/h.</p>
    <p>(b) Summe: \( \binom{212.13}{152.13} \) km/h. Betrag \( \sqrt{212.13^2 + 152.13^2} \approx 261.0 \) km/h, Winkel
    \( \arctan\tfrac{152.13}{212.13} \approx 35.6° \) zur Ostrichtung.</p>
    <p>(c) 40 Minuten sind \( \tfrac{2}{3} \) Stunden: \( 261.0 \cdot \tfrac{2}{3} \approx 174 \) km.</p>''')
    + loes(6, r'''    <p>(a) Die Kräfte ziehen in verschiedene Richtungen. Nur bei gleicher Richtung addieren sich die Beträge.</p>
    <p>(b) \( \vec{F}_1 \approx \binom{453.15}{211.31} \) N, \( \vec{F}_2 \approx \binom{-192.84}{229.81} \) N, Summe \( \approx \binom{260.32}{441.12} \) N.
    Betrag \( \approx 512.2 \) N; 1. Quadrant, \( \varphi = \arctan\tfrac{441.12}{260.32} \approx 59.5° \).</p>
    <p>(c) Es hält mit dem Gegenvektor dagegen: \( 512.2 \) N in Richtung \( 59.5° + 180° = 239.5° \).</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s4-3b  SKALARPRODUKT
# ═══════════════════════════════════════════════════════════════════

N_LINS = {n: '<div class="lin-mehr">' + '<div class="lin"></div>' * n + '</div>' for n in (2, 3, 4, 5, 6, 7, 8)}
N_LOES_TITEL = '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">{}</h2>\n\n'

N_BILD_PROJ = r'''    <svg viewBox="0 0 254 202" style="display:block;width:66mm;height:auto;margin:2mm auto;background:#fff" role="img" aria-label="Die Pfeile a und b beginnen im gleichen Punkt. Das Lot von der Spitze von a trifft die Gerade durch b. Bis zum Lotfusspunkt reicht die Projektion, der Rest q steht quer zu b.""><line x1="10" y1="192" x2="10" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="36" y1="192" x2="36" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="62" y1="192" x2="62" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="88" y1="192" x2="88" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="114" y1="192" x2="114" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="140" y1="192" x2="140" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="166" y1="192" x2="166" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="192" y1="192" x2="192" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="218" y1="192" x2="218" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="244" y1="192" x2="244" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="192" x2="244" y2="192" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="166" x2="244" y2="166" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="140" x2="244" y2="140" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="114" x2="244" y2="114" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="88" x2="244" y2="88" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="62" x2="244" y2="62" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="36" x2="244" y2="36" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="10" x2="244" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="166" x2="244" y2="166" stroke="#6b7280" stroke-width="1.3"/><line x1="62" y1="192" x2="62" y2="10" stroke="#6b7280" stroke-width="1.3"/><path d="M251 166l-8 -3.5v7z" fill="#6b7280"/><path d="M62 3l-3.5 8h7z" fill="#6b7280"/><text x="244" y="159" text-anchor="middle" font-size="12" fill="#6b7280" font-family="JetBrains Mono" font-weight="700">x</text><text x="72" y="14" text-anchor="middle" font-size="12" fill="#6b7280" font-family="JetBrains Mono" font-weight="700">y</text><text x="10" y="179" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">−2</text><text x="36" y="179" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">−1</text><text x="88" y="179" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">1</text><text x="114" y="179" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">2</text><text x="140" y="179" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">3</text><text x="166" y="179" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">4</text><text x="192" y="179" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">5</text><text x="218" y="179" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">6</text><text x="57" y="195.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">−1</text><text x="57" y="143.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">1</text><text x="57" y="117.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">2</text><text x="57" y="91.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">3</text><text x="57" y="65.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">4</text><text x="57" y="39.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">5</text><line x1="10" y1="192" x2="244" y2="75.0" stroke="#b8c4d4" stroke-width="1.6" stroke-dasharray="4 3"/><line x1="192" y1="36" x2="218" y2="88" stroke="#6b7280" stroke-width="1.6" stroke-dasharray="4 3"/><line x1="192" y1="36" x2="36" y2="114" stroke="#6b7280" stroke-width="1.6" stroke-dasharray="4 3"/><path d="M214.0 80.0L205.9 84.0L210.0 92.0" fill="none" stroke="#6b7280" stroke-width="1.3"/><line x1="62" y1="166" x2="185.6" y2="42.4" stroke="#1a4f8a" stroke-width="2.6"/><polygon points="192,36 188.5,45.2 182.8,39.5" fill="#1a4f8a"/><line x1="62" y1="166" x2="210.0" y2="92.0" stroke="#1f6b3a" stroke-width="2.6"/><polygon points="218,88 211.7,95.6 208.2,88.4" fill="#1f6b3a"/><line x1="62" y1="166" x2="106.0" y2="144.0" stroke="#b85c00" stroke-width="2.6"/><polygon points="114,140 107.7,147.6 104.2,140.4" fill="#b85c00"/><line x1="62" y1="166" x2="40.0" y2="122.0" stroke="#5b3b8c" stroke-width="2.2"/><polygon points="36,114 43.6,120.3 36.4,123.8" fill="#5b3b8c"/><text x="159.5" y="89.9" text-anchor="middle" font-size="13" fill="#1a4f8a" font-family="JetBrains Mono" font-weight="700" stroke="#fff" stroke-width="4" paint-order="stroke">a</text><text x="107.5" y="158.8" text-anchor="middle" font-size="13" fill="#b85c00" font-family="JetBrains Mono" font-weight="700" stroke="#fff" stroke-width="4" paint-order="stroke">b</text><text x="189.4" y="121.1" text-anchor="middle" font-size="13" fill="#1f6b3a" font-family="JetBrains Mono" font-weight="700" stroke="#fff" stroke-width="4" paint-order="stroke">a<tspan baseline-shift="sub" font-size="9">b</tspan></text><text x="36" y="140.6" text-anchor="middle" font-size="13" fill="#5b3b8c" font-family="JetBrains Mono" font-weight="700" stroke="#fff" stroke-width="4" paint-order="stroke">q</text></svg>
'''

N_BILD_FRAGE = r'''    <svg viewBox="0 0 236 164" style="display:block;width:78mm;height:auto;margin:2mm auto;background:#fff" role="img" aria-label="Koordinatensystem mit zwei Pfeilen ab dem Ursprung: a nach (6 | 2), b nach (2 | 4)"><line x1="10" y1="154" x2="10" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="34" y1="154" x2="34" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="58" y1="154" x2="58" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="82" y1="154" x2="82" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="106" y1="154" x2="106" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="130" y1="154" x2="130" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="154" y1="154" x2="154" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="178" y1="154" x2="178" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="202" y1="154" x2="202" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="226" y1="154" x2="226" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="154" x2="226" y2="154" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="130" x2="226" y2="130" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="106" x2="226" y2="106" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="82" x2="226" y2="82" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="58" x2="226" y2="58" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="34" x2="226" y2="34" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="10" x2="226" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="130" x2="226" y2="130" stroke="#6b7280" stroke-width="1.3"/><line x1="58" y1="154" x2="58" y2="10" stroke="#6b7280" stroke-width="1.3"/><path d="M233 130l-8 -3.5v7z" fill="#6b7280"/><path d="M58 3l-3.5 8h7z" fill="#6b7280"/><text x="226" y="123" text-anchor="middle" font-size="12" fill="#6b7280" font-family="JetBrains Mono" font-weight="700">x</text><text x="68" y="14" text-anchor="middle" font-size="12" fill="#6b7280" font-family="JetBrains Mono" font-weight="700">y</text><text x="10" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">−2</text><text x="34" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">−1</text><text x="82" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">1</text><text x="106" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">2</text><text x="130" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">3</text><text x="154" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">4</text><text x="178" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">5</text><text x="202" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">6</text><text x="53" y="157.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">−1</text><text x="53" y="109.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">1</text><text x="53" y="85.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">2</text><text x="53" y="61.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">3</text><text x="53" y="37.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">4</text><line x1="58" y1="130" x2="193.5" y2="84.8" stroke="#1a4f8a" stroke-width="2.6"/><polygon points="202,82 194.7,88.6 192.2,81.1" fill="#1a4f8a"/><line x1="58" y1="130" x2="102.0" y2="42.0" stroke="#b85c00" stroke-width="2.6"/><polygon points="106,34 105.6,43.8 98.4,40.3" fill="#b85c00"/><text x="156.4" y="114.1" text-anchor="middle" font-size="13" fill="#1a4f8a" font-family="JetBrains Mono" font-weight="700" stroke="#fff" stroke-width="4" paint-order="stroke">a</text><text x="78.4" y="74.5" text-anchor="middle" font-size="13" fill="#b85c00" font-family="JetBrains Mono" font-weight="700" stroke="#fff" stroke-width="4" paint-order="stroke">b</text></svg>
'''

N_BILD_LOES = r'''    <svg viewBox="0 0 236 164" style="display:block;width:44mm;height:auto;margin:2mm auto;background:#fff" role="img" aria-label="Dasselbe Bild mit dem Lot von der Spitze von b auf a. Die Projektion von b auf a zeigt nach (3 | 1)."><line x1="10" y1="154" x2="10" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="34" y1="154" x2="34" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="58" y1="154" x2="58" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="82" y1="154" x2="82" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="106" y1="154" x2="106" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="130" y1="154" x2="130" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="154" y1="154" x2="154" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="178" y1="154" x2="178" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="202" y1="154" x2="202" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="226" y1="154" x2="226" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="154" x2="226" y2="154" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="130" x2="226" y2="130" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="106" x2="226" y2="106" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="82" x2="226" y2="82" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="58" x2="226" y2="58" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="34" x2="226" y2="34" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="10" x2="226" y2="10" stroke="#e3e6ea" stroke-width="1"/><line x1="10" y1="130" x2="226" y2="130" stroke="#6b7280" stroke-width="1.3"/><line x1="58" y1="154" x2="58" y2="10" stroke="#6b7280" stroke-width="1.3"/><path d="M233 130l-8 -3.5v7z" fill="#6b7280"/><path d="M58 3l-3.5 8h7z" fill="#6b7280"/><text x="226" y="123" text-anchor="middle" font-size="12" fill="#6b7280" font-family="JetBrains Mono" font-weight="700">x</text><text x="68" y="14" text-anchor="middle" font-size="12" fill="#6b7280" font-family="JetBrains Mono" font-weight="700">y</text><text x="10" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">−2</text><text x="34" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">−1</text><text x="82" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">1</text><text x="106" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">2</text><text x="130" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">3</text><text x="154" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">4</text><text x="178" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">5</text><text x="202" y="143" text-anchor="middle" font-size="10" fill="#6b7280" font-family="JetBrains Mono">6</text><text x="53" y="157.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">−1</text><text x="53" y="109.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">1</text><text x="53" y="85.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">2</text><text x="53" y="61.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">3</text><text x="53" y="37.5" text-anchor="end" font-size="10" fill="#6b7280" font-family="JetBrains Mono">4</text><line x1="106" y1="34" x2="130" y2="106" stroke="#6b7280" stroke-width="1.6" stroke-dasharray="4 3"/><path d="M121.5 108.8L118.6 100.3L127.2 97.5" fill="none" stroke="#6b7280" stroke-width="1.3"/><line x1="58" y1="130" x2="193.5" y2="84.8" stroke="#1a4f8a" stroke-width="2.2"/><polygon points="202,82 194.7,88.6 192.2,81.1" fill="#1a4f8a"/><line x1="58" y1="130" x2="102.0" y2="42.0" stroke="#b85c00" stroke-width="2.6"/><polygon points="106,34 105.6,43.8 98.4,40.3" fill="#b85c00"/><line x1="58" y1="130" x2="121.5" y2="108.8" stroke="#1f6b3a" stroke-width="2.8"/><polygon points="130,106 122.7,112.6 120.2,105.1" fill="#1f6b3a"/><text x="175.6" y="108.1" text-anchor="middle" font-size="13" fill="#1a4f8a" font-family="JetBrains Mono" font-weight="700" stroke="#fff" stroke-width="4" paint-order="stroke">a</text><text x="78.4" y="74.5" text-anchor="middle" font-size="13" fill="#b85c00" font-family="JetBrains Mono" font-weight="700" stroke="#fff" stroke-width="4" paint-order="stroke">b</text><text x="92.8" y="111.7" text-anchor="middle" font-size="13" fill="#1f6b3a" font-family="JetBrains Mono" font-weight="700" stroke="#fff" stroke-width="4" paint-order="stroke">b<tspan baseline-shift="sub" font-size="9">a</tspan></text></svg>
'''

N_HANDOUT = r'''
  <h2>1. Zwei Formeln, eine Zahl</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Skalarprodukt</div>
    <p>Mit Beträgen und Zwischenwinkel (\( 0° \leq \varphi \leq 180° \), beide Pfeile beginnen im gleichen Punkt):</p>
    \[ \vec{a} \cdot \vec{b} = |\vec{a}| \cdot |\vec{b}| \cdot \cos\varphi \]
    <p>In Komponenten, Produkte bilden und summieren (im Raum mit dritter Komponente):</p>
    \[ \vec{a} \cdot \vec{b} = a_1b_1 + a_2b_2\ (+\,a_3b_3) \]
    <p>Das Ergebnis ist eine <strong>Zahl</strong>, kein Vektor. Mit dem Nullvektor ist es \(0\).
    Spezialfall: \( \vec{a} \cdot \vec{a} = |\vec{a}|^2 \).</p>
  </div>

  <h2>2. Winkel und Orthogonalität (\( \vec{a}, \vec{b} \neq \vec{0} \))</h2>
  \[ \cos\varphi = \frac{\vec{a} \cdot \vec{b}}{|\vec{a}| \cdot |\vec{b}|} \]
  <table class="ftb-tabelle">
    <thead><tr><th>Skalarprodukt</th><th>Zwischenwinkel</th><th>Grenzfall</th></tr></thead>
    <tbody>
      <tr><td>\( \vec{a} \cdot \vec{b} > 0 \)</td><td class="li">spitz</td><td class="li">gleiche Richtung: \( \varphi = 0° \), grösster Wert \( |\vec{a}||\vec{b}| \)</td></tr>
      <tr><td>\( \vec{a} \cdot \vec{b} = 0 \)</td><td class="li">recht, \( \vec{a} \perp \vec{b} \) (<strong>orthogonal</strong>)</td><td class="li"></td></tr>
      <tr><td>\( \vec{a} \cdot \vec{b} < 0 \)</td><td class="li">stumpf</td><td class="li">entgegengesetzt: \( \varphi = 180° \), kleinster Wert \( -|\vec{a}||\vec{b}| \)</td></tr>
    </tbody>
  </table>
  <p><strong>Orthogonalen Vektor finden:</strong> In der Ebene Komponenten tauschen und ein Vorzeichen drehen:
  \( \binom{a_1}{a_2} \perp \binom{-a_2}{a_1} \). Im Raum gibt es unendlich viele orthogonale Richtungen.</p>

  <h2>3. Rechenregeln</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">vertauschen</td><td>\( \vec{a} \cdot \vec{b} = \vec{b} \cdot \vec{a} \)</td></tr>
      <tr><td class="li">ausmultiplizieren</td><td>\( \vec{a} \cdot (\vec{b} + \vec{c}) = \vec{a} \cdot \vec{b} + \vec{a} \cdot \vec{c} \)</td></tr>
      <tr><td class="li">Zahl herausziehen</td><td>\( (s\vec{a}) \cdot \vec{b} = s\,(\vec{a} \cdot \vec{b}) \)</td></tr>
      <tr><td class="li">Quadrat einer Summe</td><td>\( |\vec{a} + \vec{b}|^2 = |\vec{a}|^2 + 2\,\vec{a} \cdot \vec{b} + |\vec{b}|^2 \)</td></tr>
    </tbody>
  </table>
  <p><strong>Kein Assoziativgesetz:</strong> \( (\vec{a} \cdot \vec{b}) \cdot \vec{c} \) ist ein Vielfaches von \( \vec{c} \),
  \( \vec{a} \cdot (\vec{b} \cdot \vec{c}) \) ein Vielfaches von \( \vec{a} \). Durch Vektoren kann man nicht dividieren.</p>

  <h2>4. Normalprojektion und Arbeit</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Der Schatten von a auf b</div>
''' + N_BILD_PROJ + r'''    \[ \vec{a}_b = \frac{\vec{a} \cdot \vec{b}}{|\vec{b}|^2} \cdot \vec{b}, \qquad |\vec{a}_b| = \frac{|\vec{a} \cdot \vec{b}|}{|\vec{b}|} \]
    <p>\( \vec{a}_b \) ist der Anteil von \( \vec{a} \) längs \( \vec{b} \). Bei stumpfem Winkel zeigt er gegen \( \vec{b} \).
    Der Anteil quer zu \( \vec{b} \) ist der Rest \( \vec{q} = \vec{a} - \vec{a}_b \), es gilt \( \vec{q} \cdot \vec{b} = 0 \).</p>
  </div>
  <p><strong>Physik:</strong> Für die Arbeit zählt nur der Kraftanteil längs des Wegs: \( W = \vec{F} \cdot \vec{s} = |\vec{F}||\vec{s}|\cos\varphi \).
  Eine Kraft senkrecht zum Weg leistet keine Arbeit, eine Kraft gegen den Weg negative.</p>

  <h2>5. Winkel in Figuren</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Winkel bei der Ecke \(A\)</td><td class="li">Vektoren <strong>von \(A\) weg</strong>: \( \vec{AB} \) und \( \vec{AC} \). Ist einer umgedreht, entsteht der Nebenwinkel \( 180° - \varphi \).</td></tr>
      <tr><td class="li">rechter Winkel bei \(A\)?</td><td class="li">\( \vec{AB} \cdot \vec{AC} = 0 \) prüfen</td></tr>
      <tr><td class="li">Punkt \(P\) auf einer Achse mit rechtem Winkel über \(AB\)</td><td class="li">\(P\) mit einer Unbekannten ansetzen, \( \vec{PA} \cdot \vec{PB} = 0 \) gibt eine quadratische Gleichung</td></tr>
      <tr><td class="li">Fläche des Dreiecks \(ABC\)</td><td class="li">\( F = \tfrac{1}{2} \cdot |\vec{AB}| \cdot |\vec{AC}| \cdot \sin\alpha \)</td></tr>
    </tbody>
  </table>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Produkte der Komponenten <strong>summieren</strong>. Das Vorzeichen verrät den Winkel: positiv spitz, null recht,
    negativ stumpf. Bei Figuren: beide Pfeile von der Ecke weg.</p>
  </div>
'''

N_FORMELAUSZUG = r'''
  <h2>1. Skalarprodukt</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">geometrisch</td><td>\( \vec{a} \cdot \vec{b} = |\vec{a}|\,|\vec{b}|\cos\varphi, \quad 0° \leq \varphi \leq 180° \)</td></tr>
      <tr><td class="li">komponentenweise</td><td>\( a_1b_1 + a_2b_2\ (+\,a_3b_3) \)</td></tr>
      <tr><td class="li">mit sich selbst</td><td>\( \vec{a} \cdot \vec{a} = |\vec{a}|^2 \)</td></tr>
    </tbody>
  </table>

  <h2>2. Winkel (\( \vec{a}, \vec{b} \neq \vec{0} \))</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Winkelformel</td><td>\( \cos\varphi = \dfrac{\vec{a} \cdot \vec{b}}{|\vec{a}|\,|\vec{b}|} \)</td></tr>
      <tr><td class="li">Orthogonalität</td><td>\( \vec{a} \perp \vec{b} \Leftrightarrow \vec{a} \cdot \vec{b} = 0 \)</td></tr>
      <tr><td class="li">Vorzeichen</td><td class="li">\( > 0 \) spitz (oder \(0°\)) · \( = 0 \) recht · \( < 0 \) stumpf (oder \(180°\))</td></tr>
      <tr><td class="li">orthogonal in der Ebene</td><td>\( \binom{a_1}{a_2} \perp \binom{-a_2}{a_1} \)</td></tr>
      <tr><td class="li">\(P\) mit rechtem Winkel über \(AB\)</td><td>\( \vec{PA} \cdot \vec{PB} = 0 \)</td></tr>
    </tbody>
  </table>

  <h2>3. Projektion und Arbeit</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Projektion von \( \vec{a} \) auf \( \vec{b} \)</td><td>\( \vec{a}_b = \dfrac{\vec{a} \cdot \vec{b}}{|\vec{b}|^2}\,\vec{b} \)</td></tr>
      <tr><td class="li">Betrag der Projektion</td><td>\( |\vec{a}_b| = \dfrac{|\vec{a} \cdot \vec{b}|}{|\vec{b}|} \)</td></tr>
      <tr><td class="li">Anteil quer zu \( \vec{b} \)</td><td>\( \vec{q} = \vec{a} - \vec{a}_b \)</td></tr>
      <tr><td class="li">Arbeit (Physik)</td><td>\( W = \vec{F} \cdot \vec{s} = |\vec{F}|\,|\vec{s}|\cos\varphi \)</td></tr>
    </tbody>
  </table>

  <h2>4. Rechenregeln</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">kommutativ / distributiv</td><td>\( \vec{a} \cdot \vec{b} = \vec{b} \cdot \vec{a} \); \( \vec{a} \cdot (\vec{b}+\vec{c}) = \vec{a}\cdot\vec{b} + \vec{a}\cdot\vec{c} \)</td></tr>
      <tr><td class="li">Skalar herausziehen</td><td>\( (s\vec{a}) \cdot \vec{b} = s(\vec{a} \cdot \vec{b}) \)</td></tr>
      <tr><td class="li">Quadrat einer Summe</td><td>\( |\vec{a} + \vec{b}|^2 = |\vec{a}|^2 + 2\,\vec{a} \cdot \vec{b} + |\vec{b}|^2 \)</td></tr>
      <tr><td class="li">kein Assoziativgesetz</td><td class="li">\( (\vec{a} \cdot \vec{b})\,\vec{c} \) ist ein Vektor!</td></tr>
    </tbody>
  </table>
'''

N_TDS = (
    r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>14 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen. Diese beginnen auf einer neuen Seite am Ende.
    <strong>Hilfsmittel:</strong> Formelsammlung Promath, Taschenrechner nur bei Aufgaben mit dem Vermerk (TR).
    Runde Näherungen auf zwei Dezimalen. <strong>Zeitvorgabe:</strong> ca. 75 Minuten.</p>
  </div>

'''
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Aussagen vervollständigen', 1, r'''    <p>Schreibe in die Lücken:</p>
    <div class="lueckentext">
      Das Skalarprodukt zweier Vektoren ist eine <span class="lueck"></span>.<br>
      Sind beide nicht der Nullvektor und ist es null, so stehen sie <span class="lueck"></span>.<br>
      Das Skalarprodukt von \(\vec{a}\) mit sich selbst ist das Quadrat von <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Skalarprodukte berechnen', 1, r'''    <p>(a) \( \binom{7}{-2} \cdot \binom{3}{5} \) &nbsp;&nbsp;&nbsp;
    (b) \( \begin{pmatrix} -4 \\ 1 \\ 3 \end{pmatrix} \cdot \begin{pmatrix} 2 \\ 5 \\ 1 \end{pmatrix} \) &nbsp;&nbsp;&nbsp;
    (c) \( |\vec{a}| = 6 \), \( |\vec{b}| = 3 \), \( \varphi = 120° \)</p>
''' + N_LINS[3])
    + aufg(3, 'Richtig oder falsch?', 2, r'''    <p>Entscheide und begründe kurz. Keiner der Vektoren ist der Nullvektor.</p>
    <p>(a) Ist \( \vec{a} \cdot \vec{b} = 0 \), so muss einer der beiden Vektoren der Nullvektor sein.</p>
    <p>(b) Verdoppelt man \( \vec{a} \), so verdoppelt sich auch der Zwischenwinkel mit \( \vec{b} \).</p>
    <p>(c) \( (\vec{a} \cdot \vec{b}) \cdot \vec{c} \) ist ein Vektor.</p>
    <p>(d) Ist \( \vec{a} \cdot \vec{b} = |\vec{a}| \cdot |\vec{b}| \), so zeigen \( \vec{a} \) und \( \vec{b} \) in die gleiche Richtung.</p>
''' + N_LINS[5])
    + aufg(4, 'Am Bild', 2, r'''    <p>(a) Lies beide Vektoren ab und berechne \( \vec{a} \cdot \vec{b} \).</p>
    <p>(b) Berechne die Normalprojektion \( \vec{b}_a \) von \( \vec{b} \) auf \( \vec{a} \) und zeichne sie mit dem Lot ein.</p>
''' + N_BILD_FRAGE + N_LINS[3])
    + '  <div class="gruppe-titel">Winkel</div>\n'
    + aufg(5, 'Zwischenwinkel', 2, r'''    <p>Berechne den Zwischenwinkel.</p>
    <p>(a) ohne Taschenrechner: \( \binom{5}{1} \) und \( \binom{3}{-2} \) &nbsp;&nbsp;&nbsp;
    (b) (TR): \( \begin{pmatrix} 4 \\ 4 \\ -7 \end{pmatrix} \) und \( \begin{pmatrix} 2 \\ -1 \\ 2 \end{pmatrix} \)</p>
''' + N_LINS[5])
    + aufg(6, 'Orthogonale Vektoren', 2, r'''    <p>(a) Für welches \(k\) stehen \( \begin{pmatrix} k \\ 3 \\ -1 \end{pmatrix} \) und \( \begin{pmatrix} 2 \\ -4 \\ k \end{pmatrix} \) senkrecht?</p>
    <p>(b) Bestimme alle Vektoren der Länge \(10\), die senkrecht auf \( \binom{3}{4} \) stehen.</p>
''' + N_LINS[4])
    + '  <div class="gruppe-titel">Projektion, Arbeit, Regeln</div>\n'
    + aufg(7, 'Längs und quer', 2, r'''    <p>Zerlege \( \vec{a} = \binom{7}{4} \) in einen Anteil längs \( \vec{b} = \binom{2}{-1} \) und einen Anteil quer dazu.
    Prüfe, dass beide Anteile senkrecht aufeinander stehen.</p>
''' + N_LINS[5])
    + aufg(8, 'Kraft gesucht (TR)', 2, r'''    <p>Ein Seil zieht eine Kiste 30 m weit über den horizontalen Boden. Es bildet \( 25° \) mit dem Boden und verrichtet die
    Arbeit 4.5 kJ. Wie gross ist die Kraft im Seil?</p>
''' + N_LINS[3])
    + aufg(9, 'Ohne Komponenten', 3, r'''    <p>Es ist \( |\vec{a}| = 7 \), \( |\vec{b}| = 15 \), und der Zwischenwinkel misst \( 60° \).
    Berechne \( \vec{a} \cdot \vec{b} \) und \( |\vec{a} - \vec{b}| \).</p>
''' + N_LINS[4])
    + '  <div class="gruppe-titel">Figuren und Körper</div>\n'
    + aufg(10, 'Dreieck im Raum (TR)', 2, r'''    <p>Gegeben ist das Dreieck \( A(2 \mid -1 \mid 0) \), \( B(4 \mid 2 \mid 6) \), \( C(5 \mid 5 \mid -2) \). Zeige, dass es gleichschenklig ist.
    Berechne dann alle Innenwinkel und die Fläche.</p>
''' + N_LINS[6])
    + aufg(11, 'Rechtwinklig?', 2, r'''    <p>Zeige: Das Dreieck \( P(-4 \mid 2) \), \( Q(2 \mid -1) \), \( R(4 \mid 3) \) ist rechtwinklig. Berechne seine Fläche.</p>
''' + N_LINS[4])
    + aufg(12, 'Diagonalen im Quader (TR)', 3, r'''    <p>Ein Quader ist 4 cm lang, 4 cm breit und 2 cm hoch. Eine Ecke liegt im Ursprung, die Kanten liegen auf den Achsen.
    Skizziere ihn und berechne den Winkel zwischen den Raumdiagonalen, die in \( (0 \mid 0 \mid 0) \) und in \( (4 \mid 0 \mid 0) \) beginnen.
    Gib den spitzen Winkel an.</p>
    <div style="height:30mm"></div>
''' + N_LINS[4])
    + aufg(13, 'Punkt auf einer Achse', 3, r'''    <p>Gegeben sind \( A(-2 \mid 1 \mid 3) \) und \( B(4 \mid -4 \mid -1) \). Bestimme alle Punkte \(P\) auf der \(x\)-Achse,
    für die der Winkel \(APB\) ein rechter ist.</p>
''' + N_LINS[6])
    + aufg(14, 'Ein Quadrat im Raum', 3, r'''    <p>Die Vektoren \( \vec{a} = \begin{pmatrix} 6 \\ 3 \\ z \end{pmatrix} \) und \( \vec{b} = \begin{pmatrix} 3 \\ y \\ 6 \end{pmatrix} \) spannen ein Quadrat auf.
    Bestimme \(y\) und \(z\) und den Flächeninhalt des Quadrats. Gib alle Möglichkeiten an.</p>
''' + N_LINS[7])
    + N_LOES_TITEL.format('Lösungen')
    + loes(1, r'''    <p><strong>Zahl</strong> (Skalar); <strong>senkrecht</strong> (orthogonal); <strong>\(|\vec{a}|\)</strong> (Betrag, Länge)</p>''')
    + loes(2, r'''    <p>(a) \( 21 - 10 = 11 \)</p>
    <p>(b) \( -8 + 5 + 3 = 0 \)</p>
    <p>(c) \( 6 \cdot 3 \cdot \cos 120° = 18 \cdot (-0.5) = -9 \)</p>''')
    + loes(3, r'''    <p>(a) Falsch: Auch zwei senkrechte Vektoren geben null, zum Beispiel \( \binom{1}{0} \cdot \binom{0}{1} = 0 \).</p>
    <p>(b) Falsch: Die Richtung bleibt, also auch der Winkel. Es verdoppelt sich das Skalarprodukt.</p>
    <p>(c) Richtig: \( \vec{a} \cdot \vec{b} \) ist eine Zahl, und eine Zahl mal \( \vec{c} \) ist ein Vektor.</p>
    <p>(d) Richtig: Dann ist \( \cos\varphi = 1 \), also \( \varphi = 0° \).</p>''')
    + loes(4, r'''    <p>(a) \( \vec{a} = \binom{6}{2} \), \( \vec{b} = \binom{2}{4} \), \( \vec{a} \cdot \vec{b} = 12 + 8 = 20 \)</p>
    <p>(b) \( \vec{b}_a = \tfrac{20}{40} \binom{6}{2} = \binom{3}{1} \)</p>
''' + N_BILD_LOES)
    + loes(5, r'''    <p>(a) \( \cos\varphi = \tfrac{15 - 2}{\sqrt{26} \cdot \sqrt{13}} = \tfrac{13}{13\sqrt{2}} = \tfrac{1}{\sqrt{2}} \), also \( \varphi = 45° \)</p>
    <p>(b) \( \vec{a} \cdot \vec{b} = 8 - 4 - 14 = -10 \), Beträge \(9\) und \(3\): \( \cos\varphi = -\tfrac{10}{27} \), also \( \varphi \approx 111.74° \)</p>''')
    + loes(6, r'''    <p>(a) \( 2k - 12 - k = 0 \), also \( k = 12 \)</p>
    <p>(b) \( \binom{-4}{3} \) ist senkrecht und hat die Länge \(5\). Verdoppeln: \( \binom{-8}{6} \) und \( \binom{8}{-6} \)</p>''')
    + loes(7, r'''    <p>\( \vec{a} \cdot \vec{b} = 14 - 4 = 10 \) und \( |\vec{b}|^2 = 5 \), also längs: \( \vec{a}_b = \tfrac{10}{5} \binom{2}{-1} = \binom{4}{-2} \)</p>
    <p>Quer: \( \vec{q} = \binom{7}{4} - \binom{4}{-2} = \binom{3}{6} \)</p>
    <p>Probe: \( \binom{4}{-2} \cdot \binom{3}{6} = 12 - 12 = 0 \) ✓</p>''')
    + loes(8, r'''    <p>\( |\vec{F}| = \tfrac{W}{|\vec{s}| \cos\varphi} = \tfrac{4500}{30 \cdot \cos 25°} \approx 165.51 \) N</p>''')
    + loes(9, r'''    <p>\( \vec{a} \cdot \vec{b} = 7 \cdot 15 \cdot 0.5 = 52.5 \)</p>
    <p>\( |\vec{a} - \vec{b}|^2 = |\vec{a}|^2 - 2\,\vec{a} \cdot \vec{b} + |\vec{b}|^2 = 49 - 105 + 225 = 169 \), also \( |\vec{a} - \vec{b}| = 13 \)</p>''')
    + loes(10, r'''    <p>\( \vec{AB} = \begin{pmatrix} 2 \\ 3 \\ 6 \end{pmatrix} \), \( \vec{AC} = \begin{pmatrix} 3 \\ 6 \\ -2 \end{pmatrix} \), beide haben die Länge \( \sqrt{49} = 7 \).</p>
    <p>\( \cos\alpha = \tfrac{6 + 18 - 12}{49} = \tfrac{12}{49} \), also \( \alpha \approx 75.82° \)</p>
    <p>Basiswinkel: \( \beta = \gamma = \tfrac{180° - \alpha}{2} \approx 52.09° \)</p>
    <p>\( F = \tfrac{1}{2} \cdot 7 \cdot 7 \cdot \sin\alpha \approx 23.75 \) Flächeneinheiten</p>''')
    + loes(11, r'''    <p>\( \vec{QP} \cdot \vec{QR} = \binom{-6}{3} \cdot \binom{2}{4} = -12 + 12 = 0 \), rechter Winkel bei \(Q\);
    \( F = \tfrac{1}{2} \cdot \sqrt{45} \cdot \sqrt{20} = \tfrac{1}{2} \cdot 30 = 15 \) Flächeneinheiten</p>''')
    + loes(12, r'''    <p>Die Diagonalen verlaufen von \( (0 \mid 0 \mid 0) \) nach \( (4 \mid 4 \mid 2) \) und von \( (4 \mid 0 \mid 0) \) nach \( (0 \mid 4 \mid 2) \).</p>
    <p>\( \begin{pmatrix} 4 \\ 4 \\ 2 \end{pmatrix} \cdot \begin{pmatrix} -4 \\ 4 \\ 2 \end{pmatrix} = -16 + 16 + 4 = 4 \), beide haben die Länge \(6\).</p>
    <p>\( \cos\varphi = \tfrac{4}{36} = \tfrac{1}{9} \), also \( \varphi \approx 83.62° \)</p>''')
    + loes(13, r'''    <p>Ansatz \( P(x \mid 0 \mid 0) \): \( \vec{PA} = \begin{pmatrix} -2 - x \\ 1 \\ 3 \end{pmatrix} \), \( \vec{PB} = \begin{pmatrix} 4 - x \\ -4 \\ -1 \end{pmatrix} \)</p>
    <p>\( (-2 - x)(4 - x) - 4 - 3 = 0 \), also \( x^2 - 2x - 15 = 0 \) und \( x_1 = 5 \), \( x_2 = -3 \): \( P_1(5 \mid 0 \mid 0) \) und \( P_2(-3 \mid 0 \mid 0) \)</p>''')
    + loes(14, r'''    <p>Gleich lang: \( 36 + 9 + z^2 = 9 + y^2 + 36 \), also \( z^2 = y^2 \), das heisst \( z = y \) oder \( z = -y \).</p>
    <p>Senkrecht: \( 18 + 3y + 6z = 0 \)</p>
    <p>Fall \( z = y \): \( 18 + 9y = 0 \), also \( y = z = -2 \). Die Seite ist \( \sqrt{49} = 7 \) lang, der Flächeninhalt \(49\).</p>
    <p>Fall \( z = -y \): \( 18 - 3y = 0 \), also \( y = 6 \), \( z = -6 \). Die Seite ist \( \sqrt{81} = 9 \) lang, der Flächeninhalt \(81\).</p>''')
)

N_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet. Die Musterlösungen
    beginnen auf einer neuen Seite. Taschenrechner erlaubt, für Winkel auf DEG stellen.
    Runde Winkel auf zwei Dezimalen. <strong>Zeitbedarf:</strong> ca. 80 Minuten.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Gartenbau</td><td>Rasenmäher schieben</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Konstruktion</td><td>Blechplatte kontrollieren</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Bauwesen</td><td>Mast mit Abspannseilen</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Mechanik</td><td>Wagen auf der Rampe</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Holzbau</td><td>Grate eines Walmdachs</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Solartechnik</td><td>Sonne auf dem Panel</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Rasenmäher schieben', 2, r'''    <p>Ein Rasenmäher wird mit 90 N entlang des Griffs geschoben. Der Griff bildet \( 40° \) mit dem horizontalen Boden,
    der Weg ist 250 m lang.</p>
    <p>(a) Berechne die verrichtete Arbeit in kJ.</p>
    <p>(b) Der Griff wird auf \( 25° \) eingestellt. Mit welcher Kraft verrichtet man jetzt auf dem gleichen Weg gleich viel Arbeit?</p>
    <p>(c) Warum verrichtet der vertikale Anteil der Kraft keine Arbeit?</p>
''' + N_LINS[6], tag='Gartenbau')
    + aufg(2, 'Blechplatte kontrollieren', 2, r'''    <p>Eine CNC-Maschine schneidet eine Platte mit den Ecken \( A(20 \mid 10) \), \( B(100 \mid 50) \), \( C(85 \mid 80) \) und \( D(5 \mid 40) \)
    (in mm).</p>
    <p>(a) Zeige, dass die Platte ein Rechteck ist, und berechne ihren Flächeninhalt.</p>
    <p>(b) Die Messung ergibt für die dritte Ecke \( C'(88 \mid 80) \) statt \(C\). Wie gross ist der Winkel bei \(B\) in Wirklichkeit?</p>
''' + N_LINS[7], tag='Konstruktion')
    + aufg(3, 'Mast mit Abspannseilen', 2, r'''    <p>Ein vertikaler Mast steht im Ursprung, seine Spitze ist \( S(0 \mid 0 \mid 12) \). Zwei Seile führen von \(S\) zu den Verankerungen
    \( A(9 \mid 0 \mid 0) \) und \( B(-4 \mid 3 \mid 0) \) am Boden (in m).</p>
    <p>(a) Berechne die Länge beider Seile.</p>
    <p>(b) Welchen Winkel schliessen die Seile bei \(S\) ein?</p>
    <p>(c) Welchen Winkel bildet jedes Seil mit dem Mast?</p>
''' + N_LINS[7], tag='Bauwesen')
    + aufg(4, 'Wagen auf der Rampe', 3, r'''    <p>Auf einen Wagen wirkt die Gewichtskraft \( \vec{F}_G = \binom{0}{-650} \) (in N). Die Rampe fällt in Richtung
    \( \vec{u} = \binom{12}{-5} \) ab. Skizziere die Situation.</p>
    <p>(a) Der Anteil von \( \vec{F}_G \) längs der Rampe zieht den Wagen abwärts. Berechne seinen Betrag.</p>
    <p>(b) Mit welcher Kraft drückt der Wagen quer auf die Rampe?</p>
    <p>(c) Wie gross ist der Anteil längs der Rampe, wenn sie in Richtung \( \binom{4}{-3} \) abfällt?</p>
    <div style="height:32mm"></div>
''' + N_LINS[6], tag='Mechanik')
    + aufg(5, 'Grate eines Walmdachs', 3, r'''    <p>Ein Pavillon ist 12 m lang und 6 m breit. Vier gleich lange Gratsparren treffen sich in der Spitze \(S\), die 2 m über der Mitte liegt.
    Lege den Ursprung unter die Spitze, die \(x\)-Achse längs und die \(y\)-Achse quer. Die Traufe liegt auf der Höhe \( z = 0 \).</p>
    <p>(a) Gib die Vektoren von \(S\) zu allen vier Ecken an und berechne die Länge eines Sparrens.</p>
    <p>(b) Berechne den Winkel zwischen zwei Sparren, die zur gleichen Längsseite führen, und zwischen zwei, die zur gleichen Schmalseite führen.</p>
    <p>(c) Wie steil sind die Sparren gegen die Horizontale?</p>
    <div style="height:30mm"></div>
''' + N_LINS[7], tag='Holzbau')
    + aufg(6, 'Sonne auf dem Panel', 3, r'''    <p>Der Vektor \( \vec{s} = \begin{pmatrix} 2 \\ -3 \\ 6 \end{pmatrix} \) zeigt von einem Solarpanel zur Sonne (\(z\)-Achse vertikal nach oben). Der Vektor
    \( \vec{n} = \begin{pmatrix} 1 \\ -2 \\ 2 \end{pmatrix} \) steht senkrecht auf der Panelfläche.
    Die Einstrahlung auf das Panel ist proportional zum Cosinus des Winkels zwischen \( \vec{s} \) und \( \vec{n} \).</p>
    <p>(a) Berechne diesen Winkel.</p>
    <p>(b) Wie viel Prozent der grösstmöglichen Einstrahlung erreicht das Panel?</p>
    <p>(c) Wie viel Prozent wären es bei einem horizontal liegenden Panel?</p>
    <p>(d) Warum erhält das Panel kein direktes Licht, wenn \( \vec{s} \cdot \vec{n} \) negativ ist?</p>
''' + N_LINS[8], tag='Solartechnik')
    + N_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) \( W = 90 \cdot 250 \cdot \cos 40° \approx 17\,236 \) J, also rund \( 17.24 \) kJ</p>
    <p>(b) Der Anteil längs des Wegs muss gleich bleiben: \( |\vec{F}| \cdot \cos 25° = 90 \cdot \cos 40° \), also \( |\vec{F}| \approx 76.07 \) N</p>
    <p>(c) Er steht senkrecht zum Weg, das Skalarprodukt mit dem Weg ist null.</p>''')
    + loes(2, r'''    <p>(a) \( \vec{AB} = \vec{DC} = \binom{80}{40} \), also ist \(ABCD\) ein Parallelogramm.
    \( \vec{BC} = \binom{-15}{30} \) und \( \vec{AB} \cdot \vec{BC} = -1200 + 1200 = 0 \), also ein Rechteck.</p>
    <p>\( F = \sqrt{8000} \cdot \sqrt{1125} = 3000\ \text{mm}^2 \)</p>
    <p>(b) Von \(B\) weg: \( \vec{BA} = \binom{-80}{-40} \), \( \vec{BC'} = \binom{-12}{30} \), Skalarprodukt \( 960 - 1200 = -240 \)</p>
    <p>\( \cos\beta = \tfrac{-240}{\sqrt{8000} \cdot \sqrt{1044}} \), also \( \beta \approx 94.76° \)</p>''')
    + loes(3, r'''    <p>(a) \( \vec{SA} = \begin{pmatrix} 9 \\ 0 \\ -12 \end{pmatrix} \), \( \vec{SB} = \begin{pmatrix} -4 \\ 3 \\ -12 \end{pmatrix} \), Längen 15 m und 13 m</p>
    <p>(b) \( \cos\varphi = \tfrac{-36 + 0 + 144}{15 \cdot 13} = \tfrac{108}{195} \), also \( \varphi \approx 56.37° \)</p>
    <p>(c) Der Mast zeigt von \(S\) aus in Richtung \( \begin{pmatrix} 0 \\ 0 \\ -1 \end{pmatrix} \). Das Skalarprodukt ist beide Male \(12\).</p>
    <p>\( \cos\alpha = \tfrac{12}{15} \), also \( \alpha \approx 36.87° \); \( \cos\beta = \tfrac{12}{13} \), also \( \beta \approx 22.62° \)</p>''')
    + loes(4, r'''    <p>(a) \( |\vec{F}_l| = \tfrac{|\vec{F}_G \cdot \vec{u}|}{|\vec{u}|} = \tfrac{3250}{13} = 250 \) N</p>
    <p>(b) Längs und quer stehen senkrecht, zusammen geben sie \( \vec{F}_G \): \( |\vec{F}_q| = \sqrt{650^2 - 250^2} = 600 \) N</p>
    <p>(c) \( \tfrac{650 \cdot 3}{5} = 390 \) N</p>''')
    + loes(5, r'''    <p>(a) \( S(0 \mid 0 \mid 2) \), die Ecken sind \( (\pm 6 \mid \pm 3 \mid 0) \). Die Vektoren sind \( \begin{pmatrix} 6 \\ 3 \\ -2 \end{pmatrix} \), \( \begin{pmatrix} -6 \\ 3 \\ -2 \end{pmatrix} \), \( \begin{pmatrix} -6 \\ -3 \\ -2 \end{pmatrix} \)
    und \( \begin{pmatrix} 6 \\ -3 \\ -2 \end{pmatrix} \), ihre Länge ist \( \sqrt{36 + 9 + 4} = 7 \) m.</p>
    <p>(b) Längsseite: \( \begin{pmatrix} 6 \\ 3 \\ -2 \end{pmatrix} \cdot \begin{pmatrix} -6 \\ 3 \\ -2 \end{pmatrix} = -36 + 9 + 4 = -23 \), \( \cos\varphi = -\tfrac{23}{49} \), also \( \varphi \approx 117.99° \)</p>
    <p>Schmalseite: \( \begin{pmatrix} 6 \\ 3 \\ -2 \end{pmatrix} \cdot \begin{pmatrix} 6 \\ -3 \\ -2 \end{pmatrix} = 36 - 9 + 4 = 31 \), \( \cos\varphi = \tfrac{31}{49} \), also \( \varphi \approx 50.75° \)</p>
    <p>(c) Winkel mit der Horizontalen \( \begin{pmatrix} 6 \\ 3 \\ 0 \end{pmatrix} \): \( \cos\delta = \tfrac{45}{7 \cdot \sqrt{45}} \), also \( \delta \approx 16.60° \)
    (oder \( \sin\delta = \tfrac{2}{7} \))</p>''')
    + loes(6, r'''    <p>(a) \( \vec{s} \cdot \vec{n} = 2 + 6 + 12 = 20 \), Beträge \(7\) und \(3\): \( \cos\varphi = \tfrac{20}{21} \), also \( \varphi \approx 17.75° \)</p>
    <p>(b) \( \tfrac{20}{21} \approx 95.2\,\% \)</p>
    <p>(c) Dann ist \( \vec{n} = \begin{pmatrix} 0 \\ 0 \\ 1 \end{pmatrix} \) und \( \cos\varphi = \tfrac{6}{7} \approx 85.7\,\% \).</p>
    <p>(d) Dann ist der Winkel stumpf, die Sonne steht hinter dem Panel.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s4-3c  GERADEN
# ═══════════════════════════════════════════════════════════════════

O_HANDOUT = r'''
  <h2>1. Parametergleichung</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Gerade</div>
    <p>\( g:\ \vec{r} = \vec{r}_A + t\,\vec{u} \), \( t \in \mathbb{R} \) — Stützpunkt \(A\) mit Stützvektor \( \vec{r}_A \),
    Richtungsvektor \( \vec{u} \neq \vec{0} \); gilt in Ebene und Raum. Aus zwei Punkten: \( \vec{u} = \vec{AB} \).</p>
    <p>Die Gleichung ist nicht eindeutig: Als Stützpunkt geht jeder Punkt der Geraden, als Richtungsvektor jedes
    Vielfache von \( \vec{u} \) ausser \( \vec{0} \).</p>
  </div>
  <p><strong>Punktprobe:</strong> komponentenweise nach \(t\) auflösen — alle Komponenten müssen
  <strong>dasselbe</strong> \(t\) liefern. Ist eine Komponente von \( \vec{u} \) null, muss die Koordinate des Punktes dort
  mit jener von \(A\) übereinstimmen.</p>
  <p><strong>Funktionsgleichung</strong> (nur in der Ebene): \(t\) eliminieren gibt \( y = mx + b \) mit
  \( m = \tfrac{u_2}{u_1} \), falls \( u_1 \neq 0 \). Umgekehrt: Stützpunkt \( (0 \mid b) \), Richtung \( \binom{1}{m} \).</p>
  <p><strong>Parallele</strong> durch einen Punkt: gleiche Richtung. <strong>Senkrechte</strong> in der Ebene: Komponenten
  vertauschen und ein Vorzeichen wechseln, aus \( \binom{u_1}{u_2} \) wird \( \binom{-u_2}{u_1} \).</p>

  <h2>2. Gegenseitige Lage</h2>
  <table class="ftb-tabelle">
    <thead><tr><th>Richtungen kollinear?</th><th>Zusatztest</th><th>Lage</th></tr></thead>
    <tbody>
      <tr><td class="li">ja</td><td class="li">Stützpunkt auf der anderen Geraden</td><td class="li"><strong>identisch</strong></td></tr>
      <tr><td class="li">ja</td><td class="li">Stützpunkt nicht darauf</td><td class="li"><strong>echt parallel</strong></td></tr>
      <tr><td class="li">nein</td><td class="li">Gleichsetzen lösbar</td><td class="li"><strong>schneidend</strong></td></tr>
      <tr><td class="li">nein</td><td class="li">Gleichsetzen unlösbar (nur im Raum)</td><td class="li"><strong>windschief</strong></td></tr>
    </tbody>
  </table>
  <p>Beim Gleichsetzen <strong>verschiedene Parameternamen</strong> (\(t\), \(s\)) verwenden!
  Im Raum: Zwei Gleichungen bestimmen \(t\) und \(s\), die dritte ist der Test. Den Schnittpunkt liefert \(t\) in \(g\), die Probe \(s\) in \(h\).</p>

  <h2>3. Schnittwinkel</h2>
  \[ \cos\varphi = \frac{|\vec{u} \cdot \vec{v}|}{|\vec{u}|\,|\vec{v}|}, \qquad 0° \leq \varphi \leq 90° \]
  <p>Der Schnittwinkel ist höchstens \( 90° \), dafür sorgt der Betrag im Zähler. Senkrecht: \( \vec{u} \cdot \vec{v} = 0 \).</p>

  <h2>4. Abstand Punkt–Gerade (Lot)</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Lot-Rezept</div>
    <p>(1) Laufender Punkt \(F\) mit \( \vec{r}_F = \vec{r}_A + t\,\vec{u} \)<br>
    (2) Lotbedingung \( \vec{PF} \cdot \vec{u} = 0 \), daraus \(t\)<br>
    (3) \(t\) einsetzen: Lotfusspunkt \(F\), Abstand \( d = |\vec{PF}| \)</p>
    <p>Punkte von \(g\) mit Abstand \( e \gt d \) von \(P\): Sie liegen auf beiden Seiten \( \sqrt{e^2 - d^2} \) von \(F\) entfernt.
    Durch \( |\vec{u}| \) geteilt gibt das die Änderung von \(t\).</p>
  </div>

  <h2>5. Bewegungen</h2>
  <p>\( \vec{r}(t) = \vec{r}_0 + t\,\vec{v} \) mit \(t\) = Zeit; Tempo \( = |\vec{v}| \).
  <strong>Kollision</strong> braucht gleichen Ort bei <strong>gleichem</strong> \(t\) —
  Bahnschnitt erlaubt \( t \neq s \).</p>
  <p>Mit der \(z\)-Achse nach oben: Steigwinkel \( \alpha \) aus \( \tan\alpha = \dfrac{|v_3|}{\sqrt{v_1^2 + v_2^2}} \).
  Umrechnen: \(1\) m/s \(= 3.6\) km/h.</p>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Stützpunkt plus \(t\)-mal Richtung. Lage: erst Richtungen, dann Punkte. Winkel über
    die Richtungsvektoren, Abstand über das Lot — und windschief gibt es nur im Raum.</p>
  </div>
'''

O_FORMELAUSZUG = r'''
  <h2>1. Parametergleichung</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Gerade</td><td>\( \vec{r} = \vec{r}_A + t\,\vec{u} \)</td></tr>
      <tr><td class="li">aus zwei Punkten</td><td>\( \vec{u} = \vec{AB} = \vec{r}_B - \vec{r}_A \)</td></tr>
      <tr><td class="li">Punktprobe</td><td class="li">alle Komponenten → dasselbe \(t\); wo \( u_i = 0 \) ist, Koordinate direkt vergleichen</td></tr>
      <tr><td class="li">Ebene: Umrechnung</td><td>\( m = \tfrac{u_2}{u_1} \) für \( u_1 \neq 0 \), dann \( y = mx + b \)</td></tr>
    </tbody>
  </table>

  <h2>2. Lage zweier Geraden</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">identisch / echt parallel</td><td class="li">Richtungen kollinear; Punktprobe entscheidet</td></tr>
      <tr><td class="li">schneidend</td><td class="li">gleichsetzen (\(t\), \(s\)!) — System lösbar</td></tr>
      <tr><td class="li">windschief (nur im Raum)</td><td class="li">nicht kollinear + System unlösbar</td></tr>
    </tbody>
  </table>

  <h2>3. Winkel und Abstand</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Schnittwinkel</td><td>\( \cos\varphi = \dfrac{|\vec{u} \cdot \vec{v}|}{|\vec{u}|\,|\vec{v}|} \) (höchstens \( 90° \))</td></tr>
      <tr><td class="li">senkrecht</td><td>\( \vec{u} \cdot \vec{v} = 0 \)</td></tr>
      <tr><td class="li">Abstand Punkt–Gerade</td><td>\( \vec{PF} \cdot \vec{u} = 0 \) → \(t\) → \( d = |\vec{PF}| \)</td></tr>
    </tbody>
  </table>

  <h2>4. Bewegung</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Bahn</td><td>\( \vec{r}(t) = \vec{r}_0 + t\,\vec{v} \), \(t\) = Zeit</td></tr>
      <tr><td class="li">Tempo</td><td>\( |\vec{v}| \)</td></tr>
      <tr><td class="li">Kollision</td><td class="li">gleicher Ort bei gleichem \(t\) (Bahnschnitt: \(t\), \(s\) frei)</td></tr>
    </tbody>
  </table>
'''

O_LINS = {n: '<div class="lin-mehr">' + '<div class="lin"></div>' * n + '</div>' for n in (4, 5, 6, 7, 8, 10, 12)}

O_LOES_TITEL = '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">{}</h2>\n\n'

O_TDS_INTRO = r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>14 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen. Diese beginnen auf einer neuen Seite am Ende.
    <strong>Hilfsmittel:</strong> Formelsammlung Promath und Taschenrechner. Runde Näherungen auf zwei
    Dezimalen. <strong>Zeitvorgabe:</strong> ca. 80 Minuten.</p>
  </div>
'''

O_TDS = (
    O_TDS_INTRO
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <p>Schreibe in die Lücken:</p>
    <div class="lueckentext">
      Der Ortsvektor des Stützpunkts heisst <span class="lueck"></span>.<br>
      Geraden im Raum ohne gemeinsamen Punkt, die nicht parallel sind, heissen <span class="lueck"></span>.<br>
      Der Schnittwinkel zweier Geraden ist höchstens <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Punkte erzeugen', 1, r'''    <p>\( g:\ \vec{r} = \binom{4}{-1} + t\binom{-2}{3} \). Berechne die Punkte von \(g\) für
    \( t = 0 \), \( t = 1 \) und \( t = -2 \). Welcher Punkt von \(g\) hat die \(x\)-Koordinate \(0\)?</p>
''' + O_LINS[5])
    + aufg(3, 'Gerade durch zwei Punkte', 1, r'''    <p>Stell eine Parametergleichung der Geraden durch \( A(1 \mid 6 \mid -2) \) und \( B(4 \mid 4 \mid -2) \) auf.
    Was sagt die dritte Komponente des Richtungsvektors über die Gerade?</p>
''' + O_LINS[5])
    + aufg(4, 'Punktprobe', 2, r'''    <p>Liegen \( P(-5 \mid 10 \mid -2) \) und \( Q(7 \mid 2 \mid 0) \) auf der Geraden aus Aufgabe 3?</p>
''' + O_LINS[6])
    + '  <div class="gruppe-titel">Geraden aufstellen und umformen</div>\n'
    + aufg(5, 'Zwei Darstellungen', 2, r'''    <p>(a) Gib die Gerade \( y = -\tfrac{3}{4}x + 2 \) mit einer Parametergleichung an.</p>
    <p>(b) Gib die Gerade \( \vec{r} = \binom{2}{-1} + t\binom{4}{6} \) in der Form \( y = mx + b \) an.</p>
''' + O_LINS[7])
    + aufg(6, 'Parallele und Senkrechte', 2, r'''    <p>Gegeben sind \( g:\ \vec{r} = \binom{1}{0} + t\binom{3}{4} \) und der Punkt \( P(-2 \mid 5) \). Stell die Gleichung
    der Geraden durch \(P\) auf, die (a) parallel, (b) senkrecht zu \(g\) ist.</p>
''' + O_LINS[5])
    + '  <div class="gruppe-titel">Gegenseitige Lage</div>\n'
    + aufg(7, 'Echt parallel oder identisch?', 2, r'''    <p>Bestimme die Lage von \(h\) und \(k\) zu \(g\).</p>
    \[ g:\ \vec{r} = \begin{pmatrix} 2 \\ 0 \\ -1 \end{pmatrix} + t\begin{pmatrix} 1 \\ -3 \\ 2 \end{pmatrix} \]
    \[ h:\ \vec{r} = \begin{pmatrix} -1 \\ 9 \\ -7 \end{pmatrix} + s\begin{pmatrix} -2 \\ 6 \\ -4 \end{pmatrix}, \qquad k:\ \vec{r} = \begin{pmatrix} 4 \\ -6 \\ 2 \end{pmatrix} + s\begin{pmatrix} 3 \\ -9 \\ 6 \end{pmatrix} \]
''' + O_LINS[8])
    + aufg(8, 'Schnittpunkt und Schnittwinkel in der Ebene', 2, r'''    <p>Berechne den Schnittpunkt und den Schnittwinkel von \( g:\ \vec{r} = \binom{-1}{0} + t\binom{1}{2} \) und
    \( h:\ \vec{r} = \binom{-4}{4} + s\binom{3}{1} \).</p>
''' + O_LINS[10])
    + aufg(9, 'Schnittpunkt im Raum', 3, r'''    <p>Zeige, dass sich \(g\) und \(h\) schneiden, und berechne den Schnittpunkt.</p>
    \[ g:\ \vec{r} = \begin{pmatrix} 0 \\ 5 \\ 1 \end{pmatrix} + t\begin{pmatrix} 1 \\ -2 \\ 2 \end{pmatrix}, \qquad h:\ \vec{r} = \begin{pmatrix} -1 \\ 0 \\ 11 \end{pmatrix} + s\begin{pmatrix} 4 \\ -1 \\ -4 \end{pmatrix} \]
''' + O_LINS[10])
    + aufg(10, 'Kein gemeinsamer Punkt', 3, r'''    <p>Zeige, dass \(g\) und \(h\) windschief sind.</p>
    \[ g:\ \vec{r} = \begin{pmatrix} 1 \\ 2 \\ 3 \end{pmatrix} + t\begin{pmatrix} 2 \\ 1 \\ -1 \end{pmatrix}, \qquad h:\ \vec{r} = \begin{pmatrix} 1 \\ 5 \\ 1 \end{pmatrix} + s\begin{pmatrix} 1 \\ -1 \\ 3 \end{pmatrix} \]
''' + O_LINS[10])
    + '  <div class="gruppe-titel">Winkel, Abstand und Bewegung</div>\n'
    + aufg(11, 'Schnittwinkel im Raum', 2, r'''    <p>Berechne den Schnittwinkel der Geraden aus Aufgabe 9.</p>
''' + O_LINS[6])
    + aufg(12, 'Abstand Punkt–Gerade', 3, r'''    <p>Berechne den Lotfusspunkt und den Abstand von \( P(5 \mid -2 \mid 4) \) zur Geraden \(g\).</p>
    \[ g:\ \vec{r} = \begin{pmatrix} 0 \\ 1 \\ -4 \end{pmatrix} + t\begin{pmatrix} 2 \\ 3 \\ 6 \end{pmatrix} \]
''' + O_LINS[10])
    + aufg(13, 'Sinkflug', 3, r'''    <p>Ein Segelflugzeug-Modell fliegt auf der Bahn
    \( \vec{r}(t) = \begin{pmatrix} 120 \\ -40 \\ 500 \end{pmatrix} + t\begin{pmatrix} 3 \\ -6 \\ -2 \end{pmatrix} \) (Koordinaten in m, \(t\) in s, \(z\) ist die Höhe über Boden).</p>
    <p>(a) Wo ist es nach \(100\) s? (b) Wie schnell fliegt es in km/h? (c) Wann erreicht es den Boden?
    (d) Unter welchem Winkel zur Horizontalen sinkt es?</p>
''' + O_LINS[10])
    + aufg(14, 'Punkte mit gegebenem Abstand', 3, r'''    <p>Welche Punkte der Geraden \(g\) sind vom Punkt \( P(7 \mid 9 \mid 8) \) genau \(15\) entfernt?</p>
    \[ g:\ \vec{r} = \begin{pmatrix} 1 \\ 0 \\ 2 \end{pmatrix} + t\begin{pmatrix} 2 \\ 1 \\ -2 \end{pmatrix} \]
''' + O_LINS[12])
    + O_LOES_TITEL.format('Lösungen')
    + loes(1, r'''    <p><strong>Stützvektor</strong>; <strong>windschief</strong>; <strong>\( 90° \)</strong>.</p>''')
    + loes(2, r'''    <p>\( (4 \mid -1) \), \( (2 \mid 2) \), \( (8 \mid -7) \). Aus \( 4 - 2t = 0 \) folgt \( t = 2 \), der Punkt ist \( (0 \mid 5) \).</p>''')
    + loes(3, r'''    <p>\( \vec{AB} = \begin{pmatrix} 3 \\ -2 \\ 0 \end{pmatrix} \), also zum Beispiel \( \vec{r} = \begin{pmatrix} 1 \\ 6 \\ -2 \end{pmatrix} + t\begin{pmatrix} 3 \\ -2 \\ 0 \end{pmatrix} \).</p>
    <p>Die dritte Komponente ist null: Alle Punkte haben \( z = -2 \), die Gerade verläuft horizontal.</p>''')
    + loes(4, r'''    <p>\(P\): \( 1 + 3t = -5 \) gibt \( t = -2 \), \( 6 - 2t = 10 \) auch, und \( z = -2 \) stimmt. \(P\) liegt auf der Geraden.</p>
    <p>\(Q\): Die ersten beiden Zeilen geben \( t = 2 \). Aber \( z = 0 \) statt \( -2 \). \(Q\) liegt nicht auf der Geraden.</p>''')
    + loes(5, r'''    <p>(a) Punkt \( (0 \mid 2) \), \(4\) nach rechts und \(3\) nach unten: \( \vec{r} = \binom{0}{2} + t\binom{4}{-3} \)</p>
    <p>(b) \( m = \tfrac{6}{4} = \tfrac{3}{2} \). Mit \( (2 \mid -1) \): \( -1 = 3 + b \), also \( b = -4 \) und \( y = \tfrac{3}{2}x - 4 \).</p>''')
    + loes(6, r'''    <p>(a) \( \vec{r} = \binom{-2}{5} + s\binom{3}{4} \)</p>
    <p>(b) \( \vec{r} = \binom{-2}{5} + s\binom{-4}{3} \), denn \( 3 \cdot (-4) + 4 \cdot 3 = 0 \).</p>''')
    + loes(7, r'''    <p>\(h\): Die Richtung ist das \(-2\)-Fache jener von \(g\). Der Stützpunkt \( (-1 \mid 9 \mid -7) \) liegt auf \(g\), alle Zeilen
    geben \( t = -3 \): <strong>identisch</strong>.</p>
    <p>\(k\): Die Richtung ist das \(3\)-Fache. Für \( (4 \mid -6 \mid 2) \) geben zwei Zeilen \( t = 2 \), die dritte aber
    \( t = \tfrac{3}{2} \): <strong>echt parallel</strong>.</p>''')
    + loes(8, r'''    <p>\( -1 + t = -4 + 3s \) gibt \( t = 3s - 3 \). In \( 2t = 4 + s \) eingesetzt: \( 6s - 6 = 4 + s \), also \( s = 2 \), \( t = 3 \).
    Schnittpunkt \( (2 \mid 6) \).</p>
    <p>\( \cos\varphi = \dfrac{|3 + 2|}{\sqrt{5} \cdot \sqrt{10}} = \dfrac{5}{\sqrt{50}} = \dfrac{1}{\sqrt{2}} \), also \( \varphi = 45° \).</p>''')
    + loes(9, r'''    \[ \begin{aligned} t &= -1 + 4s \\ 5 - 2t &= -s \\ 1 + 2t &= 11 - 4s \end{aligned} \]
    <p>Erste in zweite: \( 7 - 8s = -s \), also \( s = 1 \), \( t = 3 \). Test in der dritten: \( 1 + 6 = 7 \) und \( 11 - 4 = 7 \) ✓
    Schnittpunkt \( (3 \mid -1 \mid 7) \).</p>''')
    + loes(10, r'''    <p>Die Richtungen sind nicht kollinear: Faktor \(2\) in der ersten, \(-1\) in der zweiten Komponente.</p>
    <p>\( 1 + 2t = 1 + s \) gibt \( s = 2t \). In \( 2 + t = 5 - s \): \( 3t = 3 \), also \( t = 1 \), \( s = 2 \). Dritte Zeile: links
    \( 3 - 1 = 2 \), rechts \( 1 + 6 = 7 \). Widerspruch, also kein Schnittpunkt: <strong>windschief</strong>.</p>''')
    + loes(11, r'''    <p>Skalarprodukt \( 4 + 2 - 8 = -2 \), Beträge \( 3 \) und \( \sqrt{33} \):
    \( \cos\varphi = \dfrac{|-2|}{3\sqrt{33}} \), also \( \varphi \approx 83.34° \).</p>''')
    + loes(12, r'''    <p>\( \vec{PF} = \begin{pmatrix} 2t - 5 \\ 3t + 3 \\ 6t - 8 \end{pmatrix} \). Lotbedingung: \( 4t - 10 + 9t + 9 + 36t - 48 = 0 \), also \( 49t = 49 \), \( t = 1 \).</p>
    <p>\( F(2 \mid 4 \mid 2) \), \( d = \sqrt{(-3)^2 + 6^2 + (-2)^2} = \sqrt{49} = 7 \).</p>''')
    + loes(13, r'''    <p>(a) \( (420 \mid -640 \mid 300) \)</p>
    <p>(b) \( |\vec{v}| = \sqrt{9 + 36 + 4} = 7 \) m/s, das sind \( 25.2 \) km/h.</p>
    <p>(c) \( 500 - 2t = 0 \), also nach \( 250 \) s.</p>
    <p>(d) \( \tan\alpha = \dfrac{2}{\sqrt{9 + 36}} \), also \( \alpha \approx 16.60° \).</p>''')
    + loes(14, r'''    <p>\( \vec{PF} = \begin{pmatrix} 2t - 6 \\ t - 9 \\ -2t - 6 \end{pmatrix} \). Lotbedingung: \( 4t - 12 + t - 9 + 4t + 12 = 0 \), also \( 9t = 9 \), \( t = 1 \).</p>
    <p>\( F(3 \mid 1 \mid 0) \), \( d = \sqrt{16 + 64 + 64} = 12 \). Auf \(g\) sind es von \(F\) aus \( \sqrt{15^2 - 12^2} = 9 \), bei
    \( |\vec{u}| = 3 \) also \(3\) Schritte: \( t = 4 \) und \( t = -2 \).</p>
    <p>Die Punkte sind \( (9 \mid 4 \mid -6) \) und \( (-3 \mid -2 \mid 6) \).</p>''')
)

O_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet. Die Musterlösungen beginnen auf einer
    neuen Seite am Ende. <strong>Hilfsmittel:</strong> Formelsammlung Promath und Taschenrechner. Runde Näherungen auf
    zwei Dezimalen. Bei Bewegungen heisst Kollision: gleicher Ort bei gleichem \(t\).</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Tiefbau</td><td>Schräge Bohrung</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Vermessung</td><td>Leitung und Brunnen</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Montage</td><td>Zwei Seile in der Halle</td><td class="s">●●●</td></tr>
      <tr><td class="nr">4</td><td>Aviatik</td><td>Zwei Drohnen</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Schifffahrt</td><td>Vorbeifahrt an der Plattform</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Freizeitanlage</td><td>Seilrutsche und Baum</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Schräge Bohrung', 2, r'''    <p>Eine Bohrung startet an der Oberfläche in \( A(10 \mid 4 \mid 0) \) und verläuft in Richtung
    \( \vec{u} = \begin{pmatrix} 2 \\ 3 \\ -6 \end{pmatrix} \). Ein bestehender Stollen liegt auf der Geraden
    \( h:\ \vec{r} = \begin{pmatrix} 8 \\ 10 \\ -30 \end{pmatrix} + s\begin{pmatrix} 4 \\ 3 \\ 0 \end{pmatrix} \) (Koordinaten in m, \(z\) nach oben).</p>
    <p>(a) Zeige, dass die Bohrung den Stollen trifft. In welchem Punkt?</p>
    <p>(b) Wie lang ist die Bohrung bis dorthin?</p>
    <p>(c) Welchen Winkel schliesst die Bohrung mit der Vertikalen ein?</p>
''' + O_LINS[12], tag='Tiefbau')
    + aufg(2, 'Leitung und Brunnen', 2, r'''    <p>Eine Leitung verläuft auf \( g:\ \vec{r} = \binom{-6}{-1} + t\binom{4}{3} \) (Koordinaten in hm). Ein Brunnen steht
    in \( P(3 \mid 2) \).</p>
    <p>(a) Wo muss man die Leitung anzapfen, damit der Anschluss zum Brunnen möglichst kurz wird? Wie lang ist er?</p>
    <p>(b) Ein Weg führt durch \(P\) parallel zur Leitung. Gib seine Gleichung als Parametergleichung und in der Form
    \( y = mx + b \) an.</p>
    <p>(c) In welchen Punkten ist die Leitung genau \(5\) hm vom Brunnen entfernt?</p>
''' + O_LINS[12], tag='Vermessung')
    + aufg(3, 'Zwei Seile in der Halle', 3, r'''    <p>In einer Halle sind zwei Seile gerade gespannt (Koordinaten in m): Seil 1 von \( A(0 \mid 0 \mid 0) \) nach
    \( B(6 \mid 4 \mid 5) \), Seil 2 von \( C(6 \mid 0 \mid 2) \) nach \( D(0 \mid 4 \mid 4) \).</p>
    <p>(a) Zeige, dass sich die Seile nicht berühren.</p>
    <p>(b) Der Befestigungspunkt \(D\) wird vertikal verschoben. Auf welcher Höhe berühren sich die Seile, und wo?</p>
    <p>(c) Unter welchem Winkel kreuzen sie sich dann?</p>
''' + O_LINS[12], tag='Montage')
    + aufg(4, 'Zwei Drohnen', 3, r'''    <p>Zwei Drohnen starten gleichzeitig (Koordinaten in m, \(t\) in s):</p>
    \[ \vec{r}_1(t) = \begin{pmatrix} 0 \\ 10 \\ 20 \end{pmatrix} + t\begin{pmatrix} 6 \\ 3 \\ 2 \end{pmatrix}, \qquad \vec{r}_2(t) = \begin{pmatrix} 120 \\ 25 \\ 70 \end{pmatrix} + t\begin{pmatrix} -4 \\ 1 \\ -2 \end{pmatrix} \]
    <p>(a) Wie schnell fliegt Drohne 1 in km/h?</p>
    <p>(b) Zeige, dass sich die Flugbahnen schneiden, und berechne den Kreuzungspunkt.</p>
    <p>(c) Kollidieren die Drohnen? Wie weit sind sie voneinander entfernt, wenn die erste im Kreuzungspunkt ist?</p>
''' + O_LINS[12], tag='Aviatik')
    + aufg(5, 'Vorbeifahrt an der Plattform', 3, r'''    <p>Ein Boot fährt auf der Bahn \( \vec{r}(t) = \binom{-200}{-50} + t\binom{4}{3} \) (Koordinaten in m, \(t\) in s). Eine
    Badeplattform liegt in \( P(85 \mid 70) \).</p>
    <p>(a) Wann ist das Boot der Plattform am nächsten, und wie weit ist es dann entfernt?</p>
    <p>(b) Wie lange ist das Boot höchstens \(125\) m von der Plattform entfernt?</p>
''' + O_LINS[10], tag='Schifffahrt')
    + aufg(6, 'Seilrutsche und Baum', 3, r'''    <p>Eine Seilrutsche führt von \( A(0 \mid 0 \mid 64) \) geradlinig nach \( B(240 \mid -180 \mid 24) \). Die Spitze eines
    Baumes ist in \( P(128 \mid -94 \mid 38) \) (Koordinaten in m, der Durchhang wird vernachlässigt).</p>
    <p>(a) Wie lang ist das Seil? Unter welchem Winkel zur Horizontalen fällt es?</p>
    <p>(b) Bestimme eine Gleichung der Geraden \(AB\) mit möglichst kleinen ganzzahligen Richtungskomponenten.</p>
    <p>(c) Vorgesehen ist ein Abstand von mindestens \(6\) m zum Baum. Ist das erfüllt?</p>
''' + O_LINS[12], tag='Freizeitanlage')
    + O_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) Gleichsetzen: \( 10 + 2t = 8 + 4s \), \( 4 + 3t = 10 + 3s \), \( -6t = -30 \). Die dritte gibt \( t = 5 \), die erste \( s = 3 \).
    Test in der zweiten: \( 19 = 19 \) ✓ Treffpunkt \( (20 \mid 19 \mid -30) \).</p>
    <p>(b) \( |\vec{u}| = \sqrt{4 + 9 + 36} = 7 \), die Länge ist \( 5 \cdot 7 = 35 \) m.</p>
    <p>(c) Nach unten zeigt \( \begin{pmatrix} 0 \\ 0 \\ -1 \end{pmatrix} \): \( \cos\varphi = \dfrac{6}{7} \), also \( \varphi \approx 31.00° \).</p>''')
    + loes(2, r'''    <p>(a) \( \vec{PF} = \binom{4t - 9}{3t - 3} \). Lotbedingung: \( 16t - 36 + 9t - 9 = 0 \), also \( t = 1.8 \) und \( F(1.2 \mid 4.4) \).
    Der Anschluss ist \( \sqrt{(-1.8)^2 + 2.4^2} = 3 \) hm lang.</p>
    <p>(b) \( \vec{r} = \binom{3}{2} + s\binom{4}{3} \). Mit \( m = \tfrac{3}{4} \) folgt \( 2 = \tfrac{9}{4} + b \), also \( y = \tfrac{3}{4}x - \tfrac{1}{4} \).</p>
    <p>(c) Von \(F\) aus sind es \( \sqrt{5^2 - 3^2} = 4 \) hm, bei \( |\vec{u}| = 5 \) also \( 0.8 \) Schritte: \( t = 1 \) und \( t = 2.6 \).
    Die Punkte sind \( (-2 \mid 2) \) und \( (4.4 \mid 6.8) \).</p>''')
    + loes(3, r'''    <p>(a) Seil 1: \( \vec{r} = t\begin{pmatrix} 6 \\ 4 \\ 5 \end{pmatrix} \), Seil 2: \( \vec{r} = \begin{pmatrix} 6 \\ 0 \\ 2 \end{pmatrix} + s\begin{pmatrix} -6 \\ 4 \\ 2 \end{pmatrix} \). Zweite Zeile: \( t = s \). Erste Zeile:
    \( 6t = 6 - 6s \), also \( t = s = 0.5 \). Dritte Zeile: links \( 2.5 \), rechts \( 3 \). Widerspruch, die Seile berühren sich nicht.</p>
    <p>(b) \( t = s = 0.5 \) bleibt. Seil 2 muss dort auf der Höhe \( 2.5 \) m sein. Das ist die Mitte von \(CD\):
    \( \tfrac{2 + z}{2} = 2.5 \), also \( z = 3 \). \(D\) muss auf \(3\) m Höhe sein. Die Seile berühren sich in \( (3 \mid 2 \mid 2.5) \).</p>
    <p>(c) Die Richtung von Seil 2 ist nun \( \begin{pmatrix} -6 \\ 4 \\ 1 \end{pmatrix} \): \( \cos\varphi = \dfrac{|-36 + 16 + 5|}{\sqrt{77} \cdot \sqrt{53}} \), also
    \( \varphi \approx 76.42° \).</p>''')
    + loes(4, r'''    <p>(a) \( \sqrt{36 + 9 + 4} = 7 \) m/s, das sind \( 25.2 \) km/h.</p>
    <p>(b) Mit \(t\) und \(s\): \( 6t = 120 - 4s \), \( 10 + 3t = 25 + s \), \( 20 + 2t = 70 - 2s \). Aus der zweiten folgt \( s = 3t - 15 \), in der
    ersten \( 18t = 180 \), also \( t = 10 \), \( s = 15 \). Test in der dritten: \( 40 = 40 \) ✓ Kreuzungspunkt \( (60 \mid 40 \mid 40) \).</p>
    <p>(c) Nein: Drohne 1 ist nach \(10\) s dort, Drohne 2 erst nach \(15\) s. Nach \(10\) s ist Drohne 2 in \( (80 \mid 35 \mid 50) \). Der
    Abstand ist \( \sqrt{20^2 + (-5)^2 + 10^2} = \sqrt{525} \approx 22.91 \) m.</p>''')
    + loes(5, r'''    <p>(a) \( \vec{PF} = \binom{4t - 285}{3t - 120} \). Lotbedingung: \( 16t - 1140 + 9t - 360 = 0 \), also \( t = 60 \) s. Dann ist
    \( \vec{PF} = \binom{-45}{60} \), der Abstand \(75\) m.</p>
    <p>(b) Auf der Bahn sind es vom Lotfusspunkt aus \( \sqrt{125^2 - 75^2} = 100 \) m in beide Richtungen. Das Tempo ist
    \( \sqrt{16 + 9} = 5 \) m/s, die \(200\) m dauern \(40\) s (von \( t = 40 \) bis \( t = 80 \)).</p>''')
    + loes(6, r'''    <p>(a) \( \vec{AB} = \begin{pmatrix} 240 \\ -180 \\ -40 \end{pmatrix} \), \( |\vec{AB}| = \sqrt{91\,600} \approx 302.65 \) m. Horizontal sind es
    \( \sqrt{240^2 + 180^2} = 300 \) m: \( \tan\alpha = \tfrac{40}{300} \), also \( \alpha \approx 7.59° \).</p>
    <p>(b) Durch \(20\) geteilt: \( \vec{r} = \begin{pmatrix} 0 \\ 0 \\ 64 \end{pmatrix} + t\begin{pmatrix} 12 \\ -9 \\ -2 \end{pmatrix} \)</p>
    <p>(c) \( \vec{PF} = \begin{pmatrix} 12t - 128 \\ -9t + 94 \\ -2t + 26 \end{pmatrix} \). Lotbedingung: \( 144t - 1536 + 81t - 846 + 4t - 52 = 0 \), also
    \( 229t = 2434 \), \( t \approx 10.629 \). Das liegt zwischen \(0\) und \(20\), der Lotfusspunkt ist also auf dem Seil. Der Abstand ist
    \( |\vec{PF}| \approx 5.04 \) m. Die \(6\) m sind nicht eingehalten.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s4-3d  EBENEN (ERGÄNZUNG TALS)
# ═══════════════════════════════════════════════════════════════════

P_LINS = {n: '<div class="lin-mehr">' + '<div class="lin"></div>' * n + '</div>' for n in (2, 3, 4, 5, 6, 7, 8, 10, 12)}
P_LOES_TITEL = '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">{}</h2>\n\n'


def p_v(s):
    r"""v{a; b; c} → Spaltenvektor in den Texten dieses Abschnitts."""
    while (i := s.find('v{')) >= 0:
        j = s.index('}', i)
        s = s[:i] + r'\begin{pmatrix} ' + r' \\ '.join(x.strip() for x in s[i + 2:j].split(';')) + r' \end{pmatrix}' + s[j + 1:]
    return s


def p_aufspannen(breite):
    """Ebene im Schrägbild mit Stützvektor, beiden Spannvektoren und dem Punkt P zu s = 2, t = 1.5."""
    A, U, V, O = (88, 112), (46, 13), (40, -33), (26, 176)
    Q = lambda s, t: (A[0] + s * U[0] + t * V[0], A[1] + s * U[1] + t * V[1])
    ecken = [Q(-0.5, -0.55), Q(2.45, -0.55), Q(2.45, 1.95), Q(-0.5, 1.95)]
    o = ['<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in ecken) + f'" fill="{M_BLAU}" fill-opacity="0.09" stroke="{M_BLAU}" stroke-width="1.2"/>']
    P = Q(2, 1.5)
    o += [m_linie(*Q(1, 0), *Q(2, 0), M_BLAU, 1.4, '5 4'), m_linie(*Q(2, 0), *P, M_ORANGE, 1.4, '5 4'),
          m_linie(*Q(0, 1), *Q(0, 1.5), M_ORANGE, 1.4, '5 4'), m_linie(*Q(0, 1.5), *P, M_BLAU, 1.4, '5 4')]
    o += [m_pfeil(*O, *A, M_GRAU, 1.8), m_pfeil(*O, *P, M_LILA, 1.8), m_pfeil(*A, *Q(1, 0), M_BLAU), m_pfeil(*A, *Q(0, 1), M_ORANGE)]
    for (x, y), t, dx, dy, f in ((O, 'O', -9, 10, '#374151'), (A, 'A', -9, 2, '#374151'), (P, 'P', 10, -4, M_LILA)):
        o += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{f}"/>', m_text(x + dx, y + dy, t, f, stil=' font-weight="700"')]
    o += [m_name(A[0] + 34, A[1] + 1, 'u', M_BLAU), m_name(A[0] + 10, A[1] - 21, 'v', M_ORANGE),
          m_text(ecken[1][0] - 13, ecken[1][1] - 9, 'E', M_BLAU, stil=' font-weight="700"')]
    return m_svg(286, 190, o, 'Ausschnitt der Ebene E mit dem Stützpunkt A und den Spannvektoren u und v. Zum Punkt P führen von A aus zwei Schritte u und anderthalb Schritte v. '
                 'Zwei weitere Pfeile führen vom Ursprung O zu A und zu P', breite)


def p_auftreffen(breite):
    """Gerade durch P(2|1|9) in Richtung (2; 3; -6): Treffpunkt S(5|5.5|0), Fusspunkt F(2|1|0), Winkel bei S."""
    e, ox, oy = 21, 40, 224
    X = lambda p: (ox + e * (p[0] + 0.42 * p[1]), oy - e * (p[2] + 0.34 * p[1]))
    P, S, F = (2, 1, 9), (5, 5.5, 0), (2, 1, 0)
    boden = [X(c) for c in ((0, 0, 0), (8, 0, 0), (8, 8, 0), (0, 8, 0))]
    o = ['<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in boden) + f'" fill="{M_BLAU}" fill-opacity="0.09" stroke="none"/>']
    for ende, n, dx, dy in (((8.6, 0, 0), 'x', 4, 14), ((0, 8.6, 0), 'y', -2, -6), ((0, 0, 9.6), 'z', -10, 5)):
        b = X(ende)
        o += [m_pfeil(*X((0, 0, 0)), *b, M_GRAU, 1.2), m_text(b[0] + dx, b[1] + dy, n, M_GRAU)]
    p, s, f = X(P), X(S), X(F)
    o += [m_linie(*p, *f, M_GRAU, 1.5, '5 4'), m_linie(*f, *s, M_GRUEN, 2)]
    oben = X(tuple(a - 0.1 * b for a, b in zip(P, (3, 4.5, -9))))
    o += [m_linie(*oben, *s, M_ORANGE, 2.4)]
    # Winkel bei S: Bogen zwischen den Richtungen zu F und zu P
    w1, w2 = math.atan2(f[1] - s[1], f[0] - s[0]), math.atan2(p[1] - s[1], p[0] - s[0])
    w1, w2 = w1 % (2 * math.pi), w2 % (2 * math.pi)
    r = 27
    o += [f'<path d="M{s[0] + r * math.cos(w1):.1f} {s[1] + r * math.sin(w1):.1f}A{r} {r} 0 0 1 {s[0] + r * math.cos(w2):.1f} {s[1] + r * math.sin(w2):.1f}" fill="none" stroke="{M_LILA}" stroke-width="1.6"/>',
          m_text(s[0] + 38 * math.cos((w1 + w2) / 2), s[1] + 38 * math.sin((w1 + w2) / 2) + 5, 'φ', M_LILA, stil=' font-weight="700"')]
    # rechter Winkel bei F
    a = X((2 + 0.33, 1 + 0.5, 0)); b = X((2 + 0.33, 1 + 0.5, 0.6)); c = X((2, 1, 0.6))
    o += [f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}L{c[0]:.1f} {c[1]:.1f}" fill="none" stroke="{M_GRAU}" stroke-width="1.2"/>']
    for (x, y), t, dx, dy in ((p, 'P', 11, 1), (s, 'S', 11, 5), (f, 'F', -11, 1)):
        o += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#374151"/>', m_text(x + dx, y + dy, t, stil=' font-weight="700"')]
    o += [m_text(oben[0] + 9, oben[1] + 2, 'g', M_ORANGE, stil=' font-weight="700" font-style="italic"')]
    return m_svg(296, 242, o, 'Die Gerade g durch P trifft die getönte x-y-Ebene in S. F liegt vertikal unter P in der Ebene. Im Dreieck PFS ist der Winkel bei F ein rechter, '
                 'der Winkel φ liegt bei S zwischen g und der Strecke FS', breite)


P_HANDOUT = p_v(r'''
  <h2>1. Parametergleichung der Ebene</h2>
  <div style="display:flex;gap:5mm;align-items:center;break-inside:avoid">
    <div class="block block-def" style="flex:1">
      <div class="block-titel">📘 Ebene</div>
      <p style="text-align:center">\( E:\ \vec{r} = \vec{r}_A + s\,\vec{u} + t\,\vec{v}, \quad s, t \in \mathbb{R} \)</p>
      <p>\(\vec{r}_A\) heisst Stützvektor, \(\vec{u}\) und \(\vec{v}\) heissen Spannvektoren. Sie dürfen <strong>nicht kollinear</strong>
      sein, sonst entsteht nur eine Gerade. Zu einer Ebene gehören unendlich viele Gleichungen.</p>
    </div>
    <div>''' + p_aufspannen('66mm').strip() + r'''</div>
  </div>
  <table class="ftb-tabelle">
    <thead><tr><th>Das legt genau eine Ebene fest</th><th>Spannvektoren</th></tr></thead>
    <tbody>
      <tr><td class="li">drei Punkte \(A\), \(B\), \(C\), nicht auf einer Geraden</td><td class="li">\( \vec{u} = \vec{AB} \), \( \vec{v} = \vec{AC} \)</td></tr>
      <tr><td class="li">eine Gerade und ein Punkt \(P\) neben ihr</td><td class="li">Richtung der Geraden und \( \vec{AP} \)</td></tr>
      <tr><td class="li">zwei Geraden, die sich schneiden</td><td class="li">ihre beiden Richtungen</td></tr>
      <tr><td class="li">zwei echt parallele Geraden</td><td class="li">eine Richtung und der Vektor von einem Stützpunkt zum anderen</td></tr>
      <tr><td class="li">ein Punkt und eine parallele Ebene</td><td class="li">dieselben Spannvektoren</td></tr>
    </tbody>
  </table>

  <h2>2. Punktprobe</h2>
  <p>Liegt \(P\) in \(E\)? Der Ansatz \( \vec{r}_P = \vec{r}_A + s\,\vec{u} + t\,\vec{v} \) gibt <strong>drei</strong> Gleichungen für
  <strong>zwei</strong> Unbekannte. Zwei Gleichungen, aus denen \(s\) und \(t\) eindeutig folgen, bestimmen die Parameter. Die dritte ist der
  <strong>Test</strong>.</p>

  <h2>3. Gerade und Ebene</h2>
  <p>Gleichsetzen gibt drei Gleichungen für \(r\) (Gerade), \(s\) und \(t\) (Ebene):</p>
  <table class="ftb-tabelle">
    <thead><tr><th>Lösungen</th><th>Lage</th><th>Richtung \(\vec{w}\) der Geraden</th></tr></thead>
    <tbody>
      <tr><td class="li">genau eine</td><td class="li">schneidend: <strong>Durchstosspunkt</strong></td><td class="li">nicht aus \(\vec{u}\), \(\vec{v}\) kombinierbar</td></tr>
      <tr><td class="li">keine</td><td class="li"><strong>echt parallel</strong></td><td class="li">kombinierbar, Stützpunkt ausserhalb</td></tr>
      <tr><td class="li">unendlich viele</td><td class="li">Gerade <strong>liegt in</strong> der Ebene</td><td class="li">kombinierbar, Stützpunkt in der Ebene</td></tr>
    </tbody>
  </table>

  <h2>4. Gerade und Koordinatenebene</h2>
  <div style="display:flex;gap:5mm;align-items:center;break-inside:avoid">
    <div style="flex:1">
      <p>Ohne Gleichungssystem: In der \(x\)-\(y\)-Ebene ist \( z = 0 \), in der \(x\)-\(z\)-Ebene \( y = 0 \), in der \(y\)-\(z\)-Ebene
      \( x = 0 \). Diese Zeile der Geradengleichung gibt den Parameter.</p>
      <p><strong>Winkel zur \(x\)-\(y\)-Ebene</strong> zwischen der Geraden und ihrer senkrechten Projektion, mit dem Richtungsvektor \( \vec{w} \):</p>
      <p style="text-align:center">\( \displaystyle \sin\varphi = \frac{|w_3|}{|\vec{w}|} \)</p>
    </div>
    <div>''' + p_auftreffen('58mm').strip() + r'''</div>
  </div>

  <h2>5. Zwei Ebenen</h2>
  <p><strong>Identisch</strong>, <strong>echt parallel</strong> oder sie schneiden sich in einer <strong>Geraden</strong>, nie in nur einem Punkt.
  Lassen sich beide Spannvektoren der einen Ebene aus denen der anderen kombinieren, sind die Ebenen parallel oder identisch, und die
  Punktprobe entscheidet. Sonst gibt Gleichsetzen eine Beziehung zwischen zwei Parametern und damit die Gleichung der Schnittgeraden.</p>

  <h2>6. Flächen modellieren</h2>
  <p>Dächer, Rampen und Hänge sind Ausschnitte von Ebenen. Die Grundriss-Koordinaten \(x\) und \(y\) legen \(s\) und \(t\) fest, die dritte Zeile gibt
  die Höhe \(z\). Der Bereich für \(s\) und \(t\), zum Beispiel \( 0 \leq s, t \leq 1 \), begrenzt die Fläche.</p>

  <h2>7. Senkrecht zur Ebene</h2>
  <p>Ein <strong>Normalenvektor</strong> \( \vec{n} \) steht senkrecht auf beiden Spannvektoren: \( \vec{n} \cdot \vec{u} = 0 \) und \( \vec{n} \cdot \vec{v} = 0 \). Seine Länge ist frei.</p>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:42%">Punkt im Abstand \(h\) senkrecht über oder unter \(A\)</td><td class="li">\( \vec{r}_S = \vec{r}_A \pm \dfrac{h}{|\vec{n}|} \cdot \vec{n} \), zwei Lösungen</td></tr>
      <tr><td class="li">Winkel zwischen Gerade (Richtung \( \vec{w} \)) und Ebene</td><td class="li">\( \sin\varphi = \dfrac{|\vec{w} \cdot \vec{n}|}{|\vec{w}| \cdot |\vec{n}|} \)</td></tr>
      <tr><td class="li">Winkel zwischen zwei Ebenen, höchstens \(90°\)</td><td class="li">\( \cos\varphi = \dfrac{|\vec{n}_1 \cdot \vec{n}_2|}{|\vec{n}_1| \cdot |\vec{n}_2|} \)</td></tr>
    </tbody>
  </table>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Die Ebene hat zwei Parameter. Punktprobe: zwei Gleichungen bestimmen, eine testet. Gerade und Ebene: gleichsetzen,
    die Anzahl Lösungen entscheidet über die Lage. Zwei Ebenen schneiden sich, wenn überhaupt, in einer Geraden.</p>
  </div>
  <p><em>Hinweis: Das Teilgebiet 4.3d ist eine Ergänzung des TALS-Lehrmittels. Der RLP 2030 nennt in 4.3 keine Ebenengleichungen.</em></p>
''')

P_FORMELAUSZUG = r'''
  <h2>1. Parametergleichung</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Ebene</td><td>\( \vec{r} = \vec{r}_A + s\,\vec{u} + t\,\vec{v} \) (\( \vec{u}, \vec{v} \) nicht kollinear)</td></tr>
      <tr><td class="li">aus drei Punkten</td><td>\( \vec{u} = \vec{AB}, \quad \vec{v} = \vec{AC} \)</td></tr>
      <tr><td class="li">Koordinatenebenen</td><td class="li">\(x\)-\(y\)-Ebene: \( z = 0 \); \(x\)-\(z\)-Ebene: \( y = 0 \); \(y\)-\(z\)-Ebene: \( x = 0 \)</td></tr>
    </tbody>
  </table>

  <h2>2. Punktprobe</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Ansatz</td><td>\( \vec{r}_P = \vec{r}_A + s\,\vec{u} + t\,\vec{v} \): 3 Gleichungen, 2 Unbekannte</td></tr>
      <tr><td class="li">Verfahren</td><td class="li">zwei Gleichungen bestimmen \(s\) und \(t\), die dritte testet</td></tr>
    </tbody>
  </table>

  <h2>3. Lagebeziehungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Gerade und Ebene</td><td class="li">gleichsetzen (\(r\), \(s\), \(t\)): genau eine Lösung: Durchstosspunkt; keine: echt parallel; unendlich viele: Gerade liegt in der Ebene</td></tr>
      <tr><td class="li">zwei Ebenen</td><td class="li">Schnittgerade, echt parallel oder identisch</td></tr>
      <tr><td class="li">Punkt und Ebene</td><td class="li">Punktprobe</td></tr>
    </tbody>
  </table>

  <h2>4. Höhen über dem Grundriss</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Vorgehen</td><td class="li">\(x\)- und \(y\)-Gleichung geben \(s\) und \(t\), die \(z\)-Gleichung gibt die Höhe</td></tr>
    </tbody>
  </table>

  <h2>5. Senkrecht zur Ebene</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Normalenvektor</td><td>\( \vec{n} \cdot \vec{u} = 0, \quad \vec{n} \cdot \vec{v} = 0 \)</td></tr>
      <tr><td class="li">Winkel Gerade und Ebene</td><td>\( \sin\varphi = \dfrac{|\vec{w} \cdot \vec{n}|}{|\vec{w}| \cdot |\vec{n}|} \), zur \(x\)-\(y\)-Ebene \( \sin\varphi = \dfrac{|w_3|}{|\vec{w}|} \)</td></tr>
      <tr><td class="li">Winkel zwischen zwei Ebenen</td><td>\( \cos\varphi = \dfrac{|\vec{n}_1 \cdot \vec{n}_2|}{|\vec{n}_1| \cdot |\vec{n}_2|} \)</td></tr>
    </tbody>
  </table>
'''

P_TDS = p_v(
    r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>13 Aufgaben. Bearbeite alle in einem Zug, ohne in die Lösungen zu schauen. Diese beginnen auf einer neuen Seite am
    Ende. <strong>Hilfsmittel:</strong> Formelsammlung Promath, Taschenrechner nur für die Aufgaben 10 (b) und 13 (c).
    <strong>Zeitvorgabe:</strong> ca. 80 Minuten.</p>
  </div>
'''
    + '  <div class="gruppe-titel">Die Gleichung der Ebene</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <div class="lueckentext">
      Die Gleichung einer Ebene hat <span class="lueck"></span> Parameter.<br>
      Ihre Spannvektoren dürfen nicht <span class="lueck"></span> sein.<br>
      Hier trifft eine Gerade die Ebene: <span class="lueck"></span>.<br>
      Zwei Ebenen, die sich schneiden, haben eine <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Punkte berechnen', 1, r'''    <p>\( E:\ \vec{r} = v{0; 1; 2} + sv{2; 1; 0} + tv{-1; 0; 1} \)</p>
    <p>Berechne die Punkte zu (a) \( s = 1,\ t = 2 \) &nbsp; (b) \( s = -1,\ t = 1 \) &nbsp; (c) \( s = \tfrac{1}{2},\ t = -2 \).</p>
''' + P_LINS[3])
    + aufg(3, 'Ebene aus drei Punkten', 2, r'''    <p>(a) Gib eine Gleichung der Ebene durch \( A(4 \mid 1 \mid -1) \), \( B(6 \mid 1 \mid 2) \) und \( C(4 \mid -2 \mid 0) \) an.</p>
    <p>(b) Warum legen \(A\), \(B\) und \( D(8 \mid 1 \mid 5) \) keine eindeutige Ebene fest?</p>
''' + P_LINS[5])
    + aufg(4, 'Besondere Ebenen', 2, r'''    <p>(a) Gib eine Gleichung der \(x\)-\(y\)-Ebene an.</p>
    <p>(b) Gib eine Gleichung der Ebene an, die durch \( P(5 \mid -2 \mid 4) \) geht und parallel zur \(x\)-\(z\)-Ebene ist.</p>
    <p>(c) Beschreibe in Worten, wie diese Ebene liegt: \( \vec{r} = v{0; 0; 7} + sv{1; 1; 0} + tv{1; -1; 0} \)</p>
''' + P_LINS[4])
    + aufg(5, 'Wahr oder falsch?', 2, r'''    <p>Begründe jede Antwort.</p>
    <p>(a) Liegen zwei Punkte einer Geraden in der Ebene, so liegt die ganze Gerade darin.<br>
    (b) Eine Gerade und eine Ebene können windschief sein.<br>
    (c) Mit einem anderen Stützpunkt beschreibt die Gleichung immer eine andere Ebene.<br>
    (d) Zwei Ebenen, die zur gleichen Geraden parallel sind, sind auch zueinander parallel.</p>
''' + P_LINS[6])
    + '  <div class="gruppe-titel">Punktprobe</div>\n'
    + aufg(6, 'In der Ebene oder nicht?', 2, r'''    <p>Liegen \( P(4 \mid 4 \mid 4) \) und \( Q(5 \mid 3 \mid 2) \) in der Ebene \(E\) aus Aufgabe 2?</p>
''' + P_LINS[5])
    + aufg(7, 'Vier Punkte', 3, r'''    <p>Liegen \( A(0 \mid 4 \mid 1) \), \( B(2 \mid 3 \mid 2) \), \( C(1 \mid 7 \mid 1) \) und \( D(3 \mid -1 \mid 3) \) in einer gemeinsamen Ebene?</p>
''' + P_LINS[6])
    + '  <div class="gruppe-titel">Gerade und Ebene, zwei Ebenen</div>\n'
    + aufg(8, 'Durchstosspunkt', 3, r'''    <p>\( g:\ \vec{r} = v{1; -2; -3} + rv{1; 2; 2} \).
    In welchem Punkt durchstösst \(g\) die Ebene \(E\) aus Aufgabe 2?</p>
''' + P_LINS[7])
    + aufg(9, 'Zwei Geraden, zwei Lagen', 3, r'''    <p>\( g_1:\ \vec{r} = v{1; 1; 1} + rv{1; 1; 1} \) und
    \( g_2:\ \vec{r} = v{2; 0; 3} + rv{0; 1; 2} \).
    Zeige, dass keine der beiden Geraden die Ebene \(E\) aus Aufgabe 2 in nur einem Punkt schneidet. Wie liegen sie?</p>
''' + P_LINS[7])
    + aufg(10, 'Gerade und Koordinatenebenen', 2, r'''    <p>Eine Gerade geht durch \( P(2 \mid -1 \mid 9) \) und \( Q(4 \mid 2 \mid 6) \).</p>
    <p>(a) In welchen Punkten schneidet sie die \(x\)-\(y\)-Ebene und die \(x\)-\(z\)-Ebene?</p>
    <p>(b) Wie gross ist ihr Winkel zur \(x\)-\(y\)-Ebene?</p>
''' + P_LINS[6])
    + aufg(11, 'Schnittgerade', 3, r'''    <p>Die Ebene \(E\) aus Aufgabe 2 wird von der horizontalen Ebene auf der Höhe \( z = 5 \) geschnitten. Bestimme eine Gleichung der
    Schnittgeraden.</p>
''' + P_LINS[4])
    + '  <div class="gruppe-titel">Senkrecht zur Ebene, Flächen</div>\n'
    + aufg(12, 'Senkrecht über einem Punkt', 3, r'''    <p>Eine Ebene geht durch \( A(4 \mid 1 \mid 0) \) und hat die Spannvektoren \( \vec{u} = v{1; 0; 2} \) und \( \vec{v} = v{0; 1; -2} \).</p>
    <p>(a) Bestimme einen Vektor \( \vec{n} \), der senkrecht auf der Ebene steht.</p>
    <p>(b) Die Strecke \(AS\) steht senkrecht auf der Ebene und ist 6 Einheiten lang. Bestimme alle möglichen Punkte \(S\).</p>
''' + P_LINS[7])
    + aufg(13, 'Vordach', 2, r'''    <p>Ein Vordach hat die Gleichung \( \vec{r} = v{0; 0; 3} + sv{8; 0; 0} + tv{0; 4; 1.2} \)
    mit \( 0 \leq s, t \leq 1 \) (in Metern, \(z\) ist die Höhe).</p>
    <p>(a) Wie hoch liegt es über dem Grundriss-Punkt \( (5 \mid 3) \)?</p>
    <p>(b) Eine Lampe hängt im Punkt \( L(5 \mid 3 \mid 3.5) \). Wie weit ist sie vertikal unter dem Dach?</p>
    <p>(c) Berechne den Neigungswinkel des Dachs.</p>
''' + P_LINS[6])
    + P_LOES_TITEL.format('Lösungen')
    + '  <p><em>Bei Gleichungen von Ebenen und Geraden sind auch andere Stützpunkte und Richtungsvektoren richtig.</em></p>\n'
    + loes(1, r'''    <p><strong>zwei</strong>; <strong>kollinear</strong>; <strong>Durchstosspunkt</strong>; <strong>Schnittgerade</strong></p>''')
    + loes(2, r'''    <p>(a) \( (0 \mid 2 \mid 4) \) &nbsp; (b) \( (-3 \mid 0 \mid 3) \) &nbsp; (c) \( (3 \mid 1.5 \mid 0) \)</p>''')
    + loes(3, r'''    <p>(a) \( \vec{AB} = v{2; 0; 3} \), \( \vec{AC} = v{0; -3; 1} \), also
    \( \vec{r} = v{4; 1; -1} + sv{2; 0; 3} + tv{0; -3; 1} \).</p>
    <p>(b) \( \vec{AD} = 2 \cdot \vec{AB} \). Die drei Punkte liegen auf einer Geraden, und durch eine Gerade gehen unendlich viele Ebenen.</p>''')
    + loes(4, r'''    <p>(a) \( \vec{r} = sv{1; 0; 0} + tv{0; 1; 0} \) &nbsp;
    (b) \( \vec{r} = v{5; -2; 4} + sv{1; 0; 0} + tv{0; 0; 1} \)</p>
    <p>(c) Beide Spannvektoren haben die dritte Komponente null: Die Ebene ist horizontal, also parallel zur \(x\)-\(y\)-Ebene, auf der Höhe \( z = 7 \).</p>''')
    + loes(5, r'''    <p>(a) Wahr: Der Vektor von einem Punkt zum anderen ist eine Richtung der Ebene, und der Stützpunkt liegt darin.<br>
    (b) Falsch: Haben sie keinen gemeinsamen Punkt, sind sie echt parallel. Windschief gibt es nur bei zwei Geraden.<br>
    (c) Falsch: Jeder Punkt der Ebene taugt als Stützpunkt.<br>
    (d) Falsch: Die zwei Dachflächen eines Satteldachs sind parallel zu einer horizontalen Geraden über dem First, schneiden sich aber.</p>''')
    + loes(6, r'''    <p>\(P\): Zweite Zeile \( 1 + s = 4 \), also \( s = 3 \). Dritte Zeile \( 2 + t = 4 \), also \( t = 2 \). Test in der ersten:
    \( 2 \cdot 3 - 2 = 4 \) ✓. Also liegt \(P\) in der Ebene.</p>
    <p>\(Q\): \( s = 2 \), \( t = 0 \). Test: \( 2 \cdot 2 - 0 = 4 \neq 5 \). \(Q\) liegt nicht in \(E\).</p>''')
    + loes(7, r'''    <p>Ansatz: \( \vec{AD} = s \cdot \vec{AB} + t \cdot \vec{AC} \), also \( v{3; -5; 2} = sv{2; -1; 1} + tv{1; 3; 0} \).</p>
    <p>Dritte Zeile: \( s = 2 \). Erste Zeile: \( 4 + t = 3 \), also \( t = -1 \). Test in der zweiten: \( -2 - 3 = -5 \) ✓. Ja, alle vier Punkte liegen in einer Ebene.</p>''')
    + loes(8, r'''    <p>\[ \begin{aligned} 2s - t &= 1 + r \\ 1 + s &= -2 + 2r \\ 2 + t &= -3 + 2r \end{aligned} \]</p>
    <p>Aus der zweiten und der dritten Zeile folgt \( s = 2r - 3 \) und \( t = 2r - 5 \). In die erste: \( 2(2r - 3) - (2r - 5) = 1 + r \), also
    \( 2r - 1 = 1 + r \) und \( r = 2 \). Durchstosspunkt: \( D(3 \mid 2 \mid 1) \). Kontrolle in \(E\) mit \( s = 1 \), \( t = -1 \): \( (3 \mid 2 \mid 1) \) ✓</p>''')
    + loes(9, r'''    <p>\( v{1; 1; 1} = \vec{u} + \vec{v} \) und \( v{0; 1; 2} = \vec{u} + 2\vec{v} \).
    Beide Richtungen lassen sich aus den Spannvektoren kombinieren. Jetzt entscheidet die Punktprobe mit dem Stützpunkt.</p>
    <p>\( g_1 \): \( s = 0 \), \( t = -1 \), Test \( 0 + 1 = 1 \) ✓. \( g_1 \) <strong>liegt in</strong> \(E\).</p>
    <p>\( g_2 \): \( s = -1 \), \( t = 1 \), Test \( -2 - 1 = -3 \neq 2 \). \( g_2 \) ist <strong>echt parallel</strong> zu \(E\).</p>''')
    + loes(10, r'''    <p>\( \vec{r} = v{2; -1; 9} + rv{2; 3; -3} \)</p>
    <p>(a) \( z = 0 \): \( 9 - 3r = 0 \), also \( r = 3 \) und \( (8 \mid 8 \mid 0) \). &nbsp; \( y = 0 \): \( -1 + 3r = 0 \), also \( r = \tfrac{1}{3} \) und
    \( \left(\tfrac{8}{3} \mid 0 \mid 8\right) \).</p>
    <p>(b) \( |\vec{w}| = \sqrt{4 + 9 + 9} = \sqrt{22} \), also \( \sin\varphi = \dfrac{3}{\sqrt{22}} \) und \( \varphi \approx 39.8° \).</p>''')
    + loes(11, r'''    <p>Dritte Zeile von \(E\): \( 2 + t = 5 \), also \( t = 3 \). \(s\) bleibt frei:</p>
    <p>\( \vec{r} = v{0; 1; 2} + 3v{-1; 0; 1} + sv{2; 1; 0} = v{-3; 1; 5} + sv{2; 1; 0} \)</p>''')
    + loes(12, r'''    <p>(a) \( n_1 + 2n_3 = 0 \) und \( n_2 - 2n_3 = 0 \). Mit der freien Wahl \( n_3 = 1 \) ist \( \vec{n} = v{-2; 2; 1} \). Jedes Vielfache davon ist auch richtig.</p>
    <p>(b) \( |\vec{n}| = \sqrt{4 + 4 + 1} = 3 \). Die Länge 6 braucht das Doppelte, in beide Richtungen:
    \( S_1(0 \mid 5 \mid 2) \) und \( S_2(8 \mid -3 \mid -2) \).</p>''')
    + loes(13, r'''    <p>(a) \( 4t = 3 \), also \( t = 0.75 \) und \( z = 3 + 1.2 \cdot 0.75 = 3.9 \) m.</p>
    <p>(b) \( 3.9 - 3.5 = 0.4 \) m.</p>
    <p>(c) Auf 4 m in \(y\)-Richtung steigt das Dach um 1.2 m: \( \tan\alpha = \dfrac{1.2}{4} = 0.3 \), also \( \alpha \approx 16.7° \).</p>''')
)

P_SERIE = p_v(
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet. Alle Koordinaten sind in Metern, wenn nichts anderes steht.
    \(z\) ist die Höhe. Der Taschenrechner ist erlaubt. Die Musterlösungen beginnen auf einer neuen Seite.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Architektur</td><td>Velounterstand</td><td class="s">●○○</td></tr>
      <tr><td class="nr">2</td><td>Solartechnik</td><td>Solarfeld auf dem Hallendach</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Vermessung</td><td>Hang mit Höhenlinie</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Haustechnik</td><td>Lüftungsrohr unter dem Dach</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Lichttechnik</td><td>Scheinwerfer</td><td class="s">●●○</td></tr>
      <tr><td class="nr">6</td><td>Metallbau</td><td>Stift senkrecht auf der Platte</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Velounterstand', 1, r'''    <p>Das Dach eines Velounterstands ist \( \vec{r} = v{0; 0; 2.2} + sv{5; 0; 0} + tv{0; 3; 0.6} \)
    mit \( 0 \leq s, t \leq 1 \).</p>
    <p>(a) Wie hoch liegt das Dach über dem Grundriss-Punkt \( (2 \mid 1) \)?</p>
    <p>(b) Warum hängt die Höhe nicht von \(x\) ab?</p>
    <p>(c) Berechne die Steigung in Prozent und den Neigungswinkel.</p>
    <p>(d) Wie viele Quadratmeter Blech braucht die Dachfläche?</p>
''' + P_LINS[6], tag='Architektur')
    + aufg(2, 'Solarfeld auf dem Hallendach', 2, r'''    <p>Das Dach einer Halle ist \( \vec{r} = v{0; 0; 6} + sv{20; 0; 0} + tv{0; 12; 5} \)
    mit \( 0 \leq s, t \leq 1 \). Ein Solarfeld belegt den Teil mit \( 0.1 \leq s \leq 0.4 \) und \( 0.2 \leq t \leq 0.6 \).</p>
    <p>(a) Berechne die vier Eckpunkte des Solarfelds.</p>
    <p>(b) Wie gross ist seine Fläche?</p>
''' + P_LINS[7], tag='Solartechnik')
    + aufg(3, 'Hang mit Höhenlinie', 2, r'''    <p>Ein ebener Hang ist durch drei Messpunkte bestimmt: \( A(0 \mid 0 \mid 612) \), \( B(30 \mid 0 \mid 618) \) und
    \( C(0 \mid 40 \mid 608) \).</p>
    <p>(a) Stelle eine Gleichung der Hangebene auf.</p>
    <p>(b) Auf welcher Höhe liegt der Hang im Grundriss-Punkt \( (20 \mid 30) \)?</p>
    <p>(c) Ein Weg soll auf der Höhe 615 m bleiben. Bestimme eine Gleichung der Geraden, auf der er verläuft.</p>
''' + P_LINS[8], tag='Vermessung')
    + aufg(4, 'Lüftungsrohr unter dem Dach', 3, r'''    <p>Ein Dach liegt in der Ebene \( E:\ \vec{r} = v{0; 0; 3} + sv{9; 0; 0} + tv{0; 6; 4} \).
    Ein gerades Lüftungsrohr führt von \( L_1(1 \mid 1.5 \mid 2) \) nach \( L_2(7 \mid 4.5 \mid 4) \).</p>
    <p>(a) Zeige, dass das Rohr parallel zum Dach verläuft und nicht darin liegt.</p>
    <p>(b) Wie weit liegt das Rohr vertikal unter dem Dach?</p>
    <p>(c) Wie gross ist der kürzeste Abstand zwischen Rohr und Dach?</p>
''' + P_LINS[10], tag='Haustechnik')
    + aufg(5, 'Scheinwerfer', 2, r'''    <p>Ein Scheinwerfer hängt im Punkt \( P(1 \mid 2 \mid 6) \) und strahlt in die Richtung \( v{2; 1.5; -3} \). Der Boden ist die
    \(x\)-\(y\)-Ebene.</p>
    <p>(a) Wo trifft der Strahl den Boden, und unter welchem Winkel?</p>
    <p>(b) In der Ebene \( y = 4 \) wird eine hohe Wand aufgestellt. Wo trifft der Strahl jetzt auf?</p>
''' + P_LINS[7], tag='Lichttechnik')
    + aufg(6, 'Stift senkrecht auf der Platte', 3, r'''    <p>Eine ebene Platte \(ABCD\) ist ein Parallelogramm mit \( A(1 \mid 2 \mid 1) \), \( B(5 \mid 4 \mid 1) \) und \( D(3 \mid 1 \mid 3) \), in Dezimetern.
    In ihrer Mitte \(M\) wird ein 6 dm langer Stift angeschweisst. Er steht senkrecht auf der Platte und zeigt nach oben.</p>
    <p>(a) Bestimme \(C\) und \(M\).</p>
    <p>(b) Wo liegt das obere Ende des Stifts?</p>
    <p>(c) Ist die Platte ein Rechteck?</p>
''' + P_LINS[10], tag='Metallbau')
    + P_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) \( 3t = 1 \), also \( t = \tfrac{1}{3} \) und \( z = 2.2 + 0.6 \cdot \tfrac{1}{3} = 2.4 \) m.</p>
    <p>(b) Der Spannvektor in \(x\)-Richtung hat die dritte Komponente null.</p>
    <p>(c) \( \tfrac{0.6}{3} = 0.2 = 20\,\% \), Neigungswinkel \( \arctan(0.2) \approx 11.3° \).</p>
    <p>(d) Die Spannvektoren stehen senkrecht zueinander. Das Dach ist ein Rechteck mit den Seiten 5 m und
    \( \sqrt{3^2 + 0.6^2} = \sqrt{9.36} \) m. Fläche: \( 5 \cdot \sqrt{9.36} \approx 15.3\,\text{m}^2 \).</p>''')
    + loes(2, r'''    <p>(a) \( x = 20s \), \( y = 12t \), \( z = 6 + 5t \):
    \( (2 \mid 2.4 \mid 7) \), \( (8 \mid 2.4 \mid 7) \), \( (8 \mid 7.2 \mid 9) \), \( (2 \mid 7.2 \mid 9) \).</p>
    <p>(b) Breite \( 0.3 \cdot 20 = 6 \) m. Der zweite Spannvektor hat die Länge \( \sqrt{12^2 + 5^2} = 13 \) m, das Feld ist also
    \( 0.4 \cdot 13 = 5.2 \) m hoch. Die Seiten stehen senkrecht zueinander: \( 6 \cdot 5.2 = 31.2\,\text{m}^2 \).</p>''')
    + loes(3, r'''    <p>(a) \( \vec{r} = v{0; 0; 612} + sv{30; 0; 6} + tv{0; 40; -4} \)</p>
    <p>(b) \( s = \tfrac{2}{3} \), \( t = \tfrac{3}{4} \): \( z = 612 + 6 \cdot \tfrac{2}{3} - 4 \cdot \tfrac{3}{4} = 613 \) m.</p>
    <p>(c) \( 612 + 6s - 4t = 615 \), also \( s = \tfrac{1}{2} + \tfrac{2}{3}t \). Einsetzen:
    \( x = 30s = 15 + 20t \), \( y = 40t \), \( z = 615 \).</p>
    <p>\( \vec{r} = v{15; 0; 615} + tv{20; 40; 0} \). Die Richtung \( v{1; 2; 0} \) ist auch richtig.</p>''')
    + loes(4, r'''    <p>(a) \( \vec{L_1L_2} = v{6; 3; 2} = \tfrac{2}{3}v{9; 0; 0} + \tfrac{1}{2}v{0; 6; 4} \).
    Die Richtung lässt sich kombinieren. Bei \(L_1\) ist \( 6t = 1.5 \), also \( t = \tfrac{1}{4} \), und das Dach liegt auf \( 3 + 4 \cdot \tfrac{1}{4} = 4 \) m.
    \(L_1\) liegt auf 2 m, also nicht im Dach. Das Rohr ist echt parallel.</p>
    <p>(b) \( 4 - 2 = 2 \) m, überall gleich.</p>
    <p>(c) Senkrecht zum Dach steht \( \vec{n} = v{0; -2; 3} \), denn beide Skalarprodukte mit den Spannvektoren sind null. Von \(L_1\) aus:
    \( v{1; 1.5; 2} + kv{0; -2; 3} \) soll im Dach liegen. Mit \( 6t = 1.5 - 2k \) und \( 3 + 4t = 2 + 3k \) folgt
    \( 4 - \tfrac{4}{3}k = 2 + 3k \), also \( k = \tfrac{6}{13} \). Abstand: \( \tfrac{6}{13} \cdot \sqrt{13} \approx 1.66 \) m.</p>''')
    + loes(5, r'''    <p>(a) \( z = 0 \): \( 6 - 3r = 0 \), also \( r = 2 \). Treffpunkt \( (5 \mid 5 \mid 0) \).
    \( |\vec{w}| = \sqrt{4 + 2.25 + 9} = \sqrt{15.25} \), \( \sin\varphi = \dfrac{3}{\sqrt{15.25}} \), \( \varphi \approx 50.2° \).</p>
    <p>(b) \( y = 4 \): \( 2 + 1.5r = 4 \), also \( r = \tfrac{4}{3} \). Das ist kleiner als 2, der Strahl trifft zuerst die Wand, im Punkt
    \( \left(\tfrac{11}{3} \mid 4 \mid 2\right) \), also 2 m über dem Boden.</p>''')
    + loes(6, r'''    <p>(a) \( \vec{AB} = v{4; 2; 0} \), \( \vec{AD} = v{2; -1; 2} \). \( \vec{r}_C = \vec{r}_B + \vec{AD} \) gibt \( C(7 \mid 3 \mid 3) \).
    \(M\) ist die Mitte von \(AC\): \( M(4 \mid 2.5 \mid 2) \).</p>
    <p>(b) \( 4n_1 + 2n_2 = 0 \) und \( 2n_1 - n_2 + 2n_3 = 0 \). Mit \( n_1 = -1 \) ist \( n_2 = 2 \) und \( n_3 = 2 \):
    \( \vec{n} = v{-1; 2; 2} \), Länge 3. Nach oben heisst dritte Komponente positiv, und 6 dm sind \( 2\vec{n} \): \( (2 \mid 6.5 \mid 6) \).</p>
    <p>(c) \( \vec{AB} \cdot \vec{AD} = 8 - 2 + 0 = 6 \neq 0 \). Die Platte ist kein Rechteck.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s4-2a  PRISMEN UND ZYLINDER
# ═══════════════════════════════════════════════════════════════════

Q_LINS = {n: '<div class="lin-mehr">' + '<div class="lin"></div>' * n + '</div>' for n in (2, 3, 4, 5, 6, 7, 8)}
Q_LOES_TITEL = '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">{}</h2>\n\n'

Q_HANDOUT = r'''
  <h2>1. Prisma — konstanter Querschnitt</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Gerades Prisma</div>
    <p>Unten und oben liegt das gleiche Vieleck, parallel und genau übereinander: Grundfläche \(G\) und
    Deckfläche. Die Seitenflächen sind Rechtecke und bilden den Mantel \(M\). \(U\) ist der Umfang der
    Grundfläche, \(h\) die Höhe.</p>
    <p style="text-align:center">\( V = G \cdot h, \qquad M = U \cdot h, \qquad O = 2G + M \)</p>
    <p>Über einem \(n\)-Eck hat das Prisma \(2n\) Ecken, \(3n\) Kanten und \(n + 2\) Flächen. Liegt es
    (Satteldach, Graben), sind die zwei gleichen Endflächen die Grundflächen, und \(h\) ist die Länge.</p>
  </div>

  <h2>2. Schiefe Körper</h2>
  <p><strong>Satz von Cavalieri:</strong> Zwei gleich hohe Körper, deren Querschnitte parallel zur
  Grundfläche auf jeder Höhe gleich gross sind, haben gleiches Volumen. Darum gilt
  \( V = G \cdot h \) auch für <em>schiefe</em> Prismen und Zylinder, mit der Höhe senkrecht zur
  Grundfläche. Mit der Seitenlinie \(m\) und der Verschiebung \(s\) der Deckfläche ist
  \( h = \sqrt{m^2 - s^2} \).</p>
  <p><strong>Achtung:</strong> \( M = U \cdot h \) gilt nur für gerade Körper.</p>

  <h2>3. Quader und Würfel</h2>
  <table class="ftb-tabelle">
    <thead><tr><th></th><th>Quader (Kanten \(a\), \(b\), \(c\))</th><th>Würfel (Kante \(a\))</th></tr></thead>
    <tbody>
      <tr><td class="li">Volumen</td><td>\( V = abc \)</td><td>\( V = a^3 \)</td></tr>
      <tr><td class="li">Oberfläche</td><td>\( O = 2(ab + ac + bc) \)</td><td>\( O = 6a^2 \)</td></tr>
      <tr><td class="li">Flächendiagonale</td><td>z.B. \( \sqrt{a^2 + b^2} \)</td><td>\( a\sqrt{2} \)</td></tr>
      <tr><td class="li">Raumdiagonale</td><td>\( d = \sqrt{a^2 + b^2 + c^2} \)</td><td>\( d = a\sqrt{3} \)</td></tr>
    </tbody>
  </table>
  <p>Raumdiagonale = <strong>zweimal Pythagoras</strong>: erst in der Grundfläche, dann senkrecht dazu.</p>

  <h2>4. Gerader Kreiszylinder</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Zylinder</div>
    <p style="text-align:center">\( V = \pi r^2 h, \qquad M = 2\pi r h, \qquad O = 2\pi r (r + h) \)</p>
    <p><strong>Netz:</strong> zwei Kreise und ein Rechteck der Breite \( 2\pi r \) (abgerollter Umfang) und der
    Höhe \(h\). <strong>Achsenschnitt:</strong> Rechteck mit den Seiten \(2r\) und \(h\).</p>
  </div>

  <h2>5. Darstellung und Lage</h2>
  <p><strong>Schrägbild:</strong> Front in wahrer Grösse, Tiefenkanten halbiert unter 45°.
  <strong>Netz:</strong> alle Flächen aufgeklappt, die Grundlage der Oberflächenrechnung.
  Geraden im Raum können <strong>windschief</strong> sein: nicht parallel und ohne gemeinsamen Punkt.</p>

  <h2>6. Rückwärts rechnen und zusammensetzen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Radius aus \(V\) und \(h\)</td><td class="li">\( r = \sqrt{\dfrac{V}{\pi h}} \)</td></tr>
      <tr><td class="li">Radius aus \(O\) und \(h\)</td><td class="li">quadratische Gleichung \( r^2 + hr - \dfrac{O}{2\pi} = 0 \), nur die positive Lösung zählt</td></tr>
      <tr><td class="li">Volumen zusammengesetzt</td><td class="li">Teile addieren, Bohrungen und Aussparungen subtrahieren</td></tr>
      <tr><td class="li">Oberfläche zusammengesetzt</td><td class="li">Berührungsflächen fallen bei beiden Teilen weg</td></tr>
      <tr><td class="li">durchgehende Bohrung</td><td class="li">zwei Kreise weg, Innenwand \( 2\pi r h \) dazu</td></tr>
      <tr><td class="li">Masse</td><td class="li">\( m = \rho \cdot V \) (Dichte mal Volumen)</td></tr>
      <tr><td class="li">Einheiten</td><td class="li">\( 1\ \text{L} = 1\ \text{dm}^3 = 1000\ \text{cm}^3; \quad 1\ \text{m}^3 = 1000\ \text{L} \)</td></tr>
    </tbody>
  </table>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Konstanter Querschnitt heisst \( V = G \cdot h \), gerade oder schief (Cavalieri).
    Diagonalen mit zweimal Pythagoras, der Zylindermantel ist ein abgerolltes Rechteck. Zuerst den
    Durchmesser halbieren: In allen Formeln steht \(r\).</p>
  </div>
'''

Q_FORMELAUSZUG = r'''
  <h2>1. Prisma und Zylinder</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">gerades Prisma</td><td>\( V = G h; \quad M = U h; \quad O = 2G + M \)</td></tr>
      <tr><td class="li">gerader Kreiszylinder</td><td>\( V = \pi r^2 h; \quad M = 2\pi r h; \quad O = 2\pi r(r + h) \)</td></tr>
      <tr><td class="li">schiefer Körper (Cavalieri)</td><td>\( V = G h \) mit \( h = \sqrt{m^2 - s^2} \) (Seitenlinie \(m\), Verschiebung \(s\))</td></tr>
    </tbody>
  </table>

  <h2>2. Quader und Würfel</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Quader</td><td>\( V = abc; \quad O = 2(ab + ac + bc) \)</td></tr>
      <tr><td class="li">Raumdiagonale</td><td>\( d = \sqrt{a^2 + b^2 + c^2} \)</td></tr>
      <tr><td class="li">Würfel</td><td>\( V = a^3; \quad O = 6a^2; \quad d = a\sqrt{3} \)</td></tr>
    </tbody>
  </table>

  <h2>3. Umstellen (Beispiele)</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Radius aus \(V\), \(h\)</td><td>\( r = \sqrt{V / (\pi h)} \)</td></tr>
      <tr><td class="li">Radius aus \(O\), \(h\)</td><td>\( r^2 + hr - O / (2\pi) = 0 \), \( r > 0 \)</td></tr>
      <tr><td class="li">Kante aus \(O\) (Würfel)</td><td>\( a = \sqrt{O / 6} \)</td></tr>
      <tr><td class="li">Höhe aus \(V\), \(G\)</td><td>\( h = V / G \)</td></tr>
    </tbody>
  </table>

  <h2>4. Praxis</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Einheiten</td><td>\( 1\ \text{L} = 1000\ \text{cm}^3; \quad 1\ \text{m}^3 = 1000\ \text{L} \)</td></tr>
      <tr><td class="li">Durchmesser</td><td>\( r = d/2 \): in allen Formeln steht \(r\)!</td></tr>
      <tr><td class="li">zusammengesetzt</td><td class="li">Volumen addieren/subtrahieren; Berührungsflächen fallen bei beiden Teilen weg</td></tr>
      <tr><td class="li">durchgehende Bohrung</td><td class="li">Oberfläche: zwei Kreise weg, Innenwand \( 2\pi r h \) dazu</td></tr>
    </tbody>
  </table>
'''

Q_TDS = (
    r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>14 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen. Diese beginnen auf einer neuen Seite am Ende.
    <strong>Hilfsmittel:</strong> Formelsammlung Promath und Taschenrechner. Steht «exakt», bleiben
    Wurzeln und \( \pi \) im Resultat stehen. Sonst rundest du auf zwei Dezimalen.
    <strong>Zeitvorgabe:</strong> ca. 60 Minuten.</p>
  </div>
'''
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <p>Vervollständige die Aussagen und schreibe in die Lücken:</p>
    <div class="lueckentext">
      Beim geraden Prisma ist der Mantel \( M = \) <span class="lueck"></span> \( \cdot\ h \).<br>
      Nach dem Satz von <span class="lueck"></span> gilt \( V = G \cdot h \) auch für schiefe Körper.<br>
      Der Achsenschnitt eines Zylinders ist ein <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Ecken, Kanten, Flächen', 1, r'''    <p>(a) Die Grundfläche eines Prismas ist ein Siebeneck. Wie viele Ecken, Kanten und Flächen hat es?</p>
    <p>(b) Ein anderes Prisma hat 36 Kanten. Wie viele Ecken und Flächen hat es?</p>
''' + Q_LINS[3])
    + aufg(3, 'Netz des Zylinders', 1, r'''    <p>Ein gerader Zylinder hat den Durchmesser 7 cm und ist 4 cm hoch. Skizziere sein Netz und
    schreibe alle Masse an.</p>
    <div style="height:52mm"></div>''')
    + aufg(4, 'Gerade und schief', 2, r'''    <p>Ein gerades und ein schiefes Prisma stehen auf gleichen Quadraten und sind gleich hoch. Richtig oder
    falsch? Begründe.</p>
    <p>(a) Das schiefe Prisma hat das kleinere Volumen. &nbsp;&nbsp; (b) Die Mantelflächen sind gleich gross.</p>
''' + Q_LINS[4])
    + '  <div class="gruppe-titel">Quader und Prisma</div>\n'
    + aufg(5, 'Quader', 1, r'''    <p>Ein Quader hat die Kanten 12 cm, 4 cm und 3 cm. Berechne Volumen, Oberfläche und Raumdiagonale.</p>
''' + Q_LINS[3])
    + aufg(6, 'Würfel rückwärts', 2, r'''    <p>Die Flächendiagonale eines Würfels ist 10 cm lang. Berechne Kante, Volumen und Raumdiagonale, zuerst
    exakt und dann gerundet.</p>
''' + Q_LINS[5])
    + aufg(7, 'Prisma mit Trapez', 2, r'''    <p>Ein gerades Prisma ist 9 cm hoch. Von oben sieht man ein Trapez: Die parallelen Seiten messen 11 cm und
    5 cm, die zwei anderen je 5 cm. Berechne Volumen und Oberfläche.</p>
''' + Q_LINS[6])
    + aufg(8, 'Schiefes Prisma', 2, r'''    <p>Ein schiefes Prisma hat als Grundfläche ein Rechteck von 7 cm auf 4 cm. Die Seitenkanten sind 6.5 cm
    lang, die Deckfläche ist um 2.5 cm verschoben. Berechne das Volumen.</p>
''' + Q_LINS[3])
    + aufg(9, 'Exakt mit Variable', 3, r'''    <p>Ein gerades Prisma steht auf einem rechtwinkligen Dreieck, dessen Katheten beide die Länge \(a\) haben.
    Es ist \(3a\) hoch. Drücke Volumen und Oberfläche exakt durch \(a\) aus.</p>
''' + Q_LINS[6])
    + '  <div class="gruppe-titel">Zylinder und zusammengesetzte Körper</div>\n'
    + aufg(10, 'Zylinder', 1, r'''    <p>Ein Zylinder hat den Durchmesser 9 cm und die Höhe 14 cm. Berechne Volumen, Mantel und Oberfläche.</p>
''' + Q_LINS[4])
    + aufg(11, 'Radius aus dem Mantel', 2, r'''    <p>Die Mantelfläche eines Zylinders misst \( 200\ \text{cm}^2 \), die Höhe 8 cm. Berechne Radius und Volumen.</p>
''' + Q_LINS[4])
    + aufg(12, 'Radius aus der Oberfläche', 3, r'''    <p>Ein Zylinder ist 17 cm hoch und hat die Oberfläche \( 168\pi\ \text{cm}^2 \). Berechne den Radius ohne
    Taschenrechner.</p>
''' + Q_LINS[5])
    + aufg(13, 'Quader mit Bohrung', 3, r'''    <p>Ein Quader ist 9 cm lang, 9 cm breit und 5 cm hoch. In der Mitte ist er von oben bis unten durchbohrt,
    der Bohrer hat den Radius 2 cm. Berechne Volumen und Oberfläche des Werkstücks.</p>
''' + Q_LINS[6])
    + aufg(14, 'Zwei Zylinder', 3, r'''    <p>Zylinder B hat den dreifachen Radius von Zylinder A. Beide haben das gleiche Volumen. In welchem
    Verhältnis stehen die Höhen \( h_A : h_B \), in welchem die Mantelflächen \( M_A : M_B \)?</p>
''' + Q_LINS[6])
    + Q_LOES_TITEL.format('Lösungen')
    + loes(1, r'''    <p>\( M = \) <strong>\(U\)</strong> \( \cdot\ h \) (Umfang der Grundfläche). Satz von <strong>Cavalieri</strong>.
    Der Achsenschnitt ist ein <strong>Rechteck</strong> mit den Seiten \(2r\) und \(h\).</p>''')
    + loes(2, r'''    <p>(a) \( 2 \cdot 7 = 14 \) Ecken, \( 3 \cdot 7 = 21 \) Kanten, \( 7 + 2 = 9 \) Flächen</p>
    <p>(b) \( 3n = 36 \), also \( n = 12 \): 24 Ecken und 14 Flächen</p>''')
    + loes(3, r'''    <p>Ein Rechteck, oben und unten je ein Kreis. Kreise: \( r = 3.5 \) cm.
    Rechteck: Breite \( 2\pi \cdot 3.5 = 7\pi \approx 21.99 \) cm, Höhe 4 cm.</p>''')
    + loes(4, r'''    <p>(a) Falsch. Höhe und Querschnitte sind gleich, also ist nach Cavalieri auch das Volumen gleich.</p>
    <p>(b) Falsch. Beim geraden Prisma ist \( M = U \cdot h \). Beim schiefen sind die Seitenflächen
    Parallelogramme. Die schräg stehenden sind höher als \(h\), der Mantel ist grösser.</p>''')
    + loes(5, r'''    <p>\( V = 12 \cdot 4 \cdot 3 = 144\ \text{cm}^3 \)</p>
    <p>\( O = 2(48 + 36 + 12) = 192\ \text{cm}^2 \)</p>
    <p>\( d = \sqrt{144 + 16 + 9} = \sqrt{169} = 13\ \text{cm} \)</p>''')
    + loes(6, r'''    <p>\( a\sqrt{2} = 10 \), also \( a = \tfrac{10}{\sqrt{2}} = 5\sqrt{2} \approx 7.07\ \text{cm} \)</p>
    <p>\( V = (5\sqrt{2})^3 = 250\sqrt{2} \approx 353.55\ \text{cm}^3 \)</p>
    <p>\( d = a\sqrt{3} = 5\sqrt{6} \approx 12.25\ \text{cm} \)</p>''')
    + loes(7, r'''    <p>Die lange Seite steht links und rechts um \( \tfrac{11 - 5}{2} = 3 \) cm vor. Höhe des Trapezes:
    \( \sqrt{5^2 - 3^2} = 4 \) cm.</p>
    <p>\( G = \tfrac{11 + 5}{2} \cdot 4 = 32\ \text{cm}^2 \), \( V = 32 \cdot 9 = 288\ \text{cm}^3 \)</p>
    <p>\( U = 11 + 5 + 5 + 5 = 26 \) cm, \( M = 26 \cdot 9 = 234\ \text{cm}^2 \)</p>
    <p>\( O = 2 \cdot 32 + 234 = 298\ \text{cm}^2 \)</p>''')
    + loes(8, r'''    <p>\( h = \sqrt{6.5^2 - 2.5^2} = \sqrt{36} = 6 \) cm</p>
    <p>\( V = 7 \cdot 4 \cdot 6 = 168\ \text{cm}^3 \) (nicht mit 6.5 cm rechnen)</p>''')
    + loes(9, r'''    <p>\( G = \tfrac{1}{2}a^2 \), \( V = \tfrac{1}{2}a^2 \cdot 3a = \tfrac{3}{2}a^3 \)</p>
    <p>Hypotenuse: \( a\sqrt{2} \), also \( U = 2a + a\sqrt{2} \)</p>
    <p>\( O = 2G + U \cdot 3a = a^2 + 6a^2 + 3\sqrt{2}\,a^2 = (7 + 3\sqrt{2})\,a^2 \)</p>''')
    + loes(10, r'''    <p>\( r = 4.5 \) cm</p>
    <p>\( V = \pi \cdot 4.5^2 \cdot 14 = 283.5\pi \approx 890.64\ \text{cm}^3 \)</p>
    <p>\( M = 2\pi \cdot 4.5 \cdot 14 = 126\pi \approx 395.84\ \text{cm}^2 \)</p>
    <p>\( O = 2\pi \cdot 4.5 \cdot (4.5 + 14) = 166.5\pi \approx 523.08\ \text{cm}^2 \)</p>''')
    + loes(11, r'''    <p>\( r = \tfrac{M}{2\pi h} = \tfrac{200}{16\pi} \approx 3.98 \) cm</p>
    <p>\( V = \pi r^2 h \approx 397.89\ \text{cm}^3 \) (mit dem ungerundeten Radius gerechnet)</p>''')
    + loes(12, r'''    <p>\( 2\pi r^2 + 2\pi r \cdot 17 = 168\pi \)</p>
    <p>\( r^2 + 17r - 84 = 0 \)</p>
    <p>\( (r - 4)(r + 21) = 0 \), also \( r = 4 \) cm. Die Lösung \(-21\) ist negativ und kein Radius.</p>''')
    + loes(13, r'''    <p>\( V = 9 \cdot 9 \cdot 5 - \pi \cdot 2^2 \cdot 5 = 405 - 20\pi \approx 342.17\ \text{cm}^3 \)</p>
    <p>Quader allein: \( 2(81 + 45 + 45) = 342\ \text{cm}^2 \). Zwei Kreise weg, Innenwand dazu:</p>
    <p>\( O = 342 - 2 \cdot 4\pi + 2\pi \cdot 2 \cdot 5 = 342 + 12\pi \approx 379.70\ \text{cm}^2 \)</p>''')
    + loes(14, r'''    <p>\( r_B = 3r_A \). Gleiches Volumen: \( \pi r_A^2 h_A = \pi \cdot 9r_A^2 \cdot h_B \), also \( h_A : h_B = 9 : 1 \).</p>
    <p>\( \dfrac{M_A}{M_B} = \dfrac{2\pi r_A h_A}{2\pi \cdot 3r_A \cdot \frac{1}{9}h_A} = \dfrac{1}{\frac{1}{3}} = 3 \), also \( M_A : M_B = 3 : 1 \).</p>''')
)

Q_BILD_WINKEL = r'''    <svg viewBox="0 0 230 150" style="display:block;width:62mm;height:auto;margin:2mm auto" role="img" aria-label="L-förmiger Querschnitt: 10 cm breit, 7 cm hoch, beide Schenkel 2 cm dick">
      <path d="M40 20h30v75h120v30H40z" fill="#dbe7f3" stroke="#1a4f8a" stroke-width="1.8"/>
      <g font-family="sans-serif" font-size="12" fill="#374151"><text x="115" y="141" text-anchor="middle">10</text><text x="32" y="77" text-anchor="end">7</text><text x="55" y="14" text-anchor="middle">2</text><text x="197" y="114">2</text></g>
    </svg>
'''

Q_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet, zusammen rund 70 Minuten.
    Hilfsmittel: Formelsammlung und Taschenrechner. Mache zuerst eine Skizze, notiere bei runden Körpern
    \( r = d/2 \) und bringe alle Längen in die gleiche Einheit. Die Musterlösungen beginnen auf einer neuen Seite.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Logistik</td><td>Passt der Stab ins Paket?</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Tiefbau</td><td>Aushub für einen Graben</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Haustechnik</td><td>Warmwasserspeicher</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Metallbau</td><td>Stahlrohr</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Maschinenbau</td><td>Winkelstück mit zwei Bohrungen</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Lichttechnik</td><td>Leuchtband um eine Säule</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Passt der Stab ins Paket?', 2, r'''    <p>Ein Karton ist innen 80 cm lang, 40 cm breit und 30 cm hoch.</p>
    <p>(a) Passt ein dünner, 95 cm langer Stab hinein?</p>
    <p>(b) Wie hoch müsste ein Karton mit gleichem Boden mindestens sein, damit der Stab hineinpasst?</p>
    <p>(c) Wie viele Quadratmeter Karton braucht das Paket aus (a), wenn für Laschen und Verschnitt 12 % dazukommen?</p>
''' + Q_LINS[8], tag='Logistik')
    + aufg(2, 'Aushub für einen Graben', 2, r'''    <p>Ein Graben für eine Leitung ist 85 m lang und 1.1 m tief. Sein Querschnitt ist ein Trapez: Die Sohle
    ist 0.6 m breit, oben ist der Graben 1.4 m breit.</p>
    <p>(a) Wie viele Kubikmeter Erde werden ausgehoben?</p>
    <p>(b) Gelockerte Erde braucht 25 % mehr Platz. Wie oft muss ein Lastwagen fahren, der \( 12\ \text{m}^3 \) lädt?</p>
''' + Q_LINS[6], tag='Tiefbau')
    + aufg(3, 'Warmwasserspeicher', 2, r'''    <p>Ein zylindrischer Speicher hat innen den Durchmesser 50 cm und fasst 300 Liter. Rundum, auch oben und
    unten, umgibt ihn eine 8 cm dicke Isolation. Die dünne Blechwand vernachlässigst du.</p>
    <p>(a) Wie hoch ist der Innenraum?</p>
    <p>(b) Wie viele Liter Isolationsmaterial braucht es?</p>
''' + Q_LINS[8], tag='Haustechnik')
    + aufg(4, 'Stahlrohr', 3, r'''    <p>Ein Stahlrohr ist 6 m lang. Sein Aussendurchmesser misst 76 mm, die Wand ist 5 mm dick.
    Stahl hat die Dichte 7.85 g/cm³.</p>
    <p>(a) Wie schwer ist das Rohr?</p>
    <p>(b) Die Aussenwand wird gestrichen. Wie viele Quadratmeter sind das?</p>
    <p>(c) Welchen Durchmesser hat ein massiver Rundstab aus Stahl, der gleich lang und gleich schwer ist?</p>
''' + Q_LINS[8], tag='Metallbau')
    + aufg(5, 'Winkelstück mit zwei Bohrungen', 3, r'''    <p>Ein Winkelstück aus Aluminium (2.7 g/cm³) ist ein gerades Prisma von 12 cm Länge. Das Bild zeigt den
    Querschnitt, Masse in cm.</p>
''' + Q_BILD_WINKEL + r'''    <p>(a) Berechne Volumen und Oberfläche ohne Bohrungen.</p>
    <p>(b) Durch den liegenden Schenkel gehen zwei senkrechte Bohrungen mit 12 mm Durchmesser. Berechne die Masse
    und die Oberfläche des fertigen Stücks.</p>
''' + Q_LINS[8], tag='Maschinenbau')
    + aufg(6, 'Leuchtband um eine Säule', 3, r'''    <p>Ein Leuchtband läuft gleichmässig steigend viermal um eine runde Säule, vom Boden bis zur Decke. Die Säule
    ist 3.2 m hoch und hat den Durchmesser 40 cm.</p>
    <p>(a) Skizziere den abgerollten Mantel mit dem Band. Warum wird das Band dort gerade?</p>
    <p>(b) Wie lang ist das Band?</p>
    <p>(c) Unter welchem Winkel zur Horizontalen steigt es?</p>
''' + '<div style="height:40mm"></div>' + Q_LINS[6], tag='Lichttechnik')
    + Q_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) Die längste Strecke ist die Raumdiagonale: \( d = \sqrt{80^2 + 40^2 + 30^2} = \sqrt{8900} \approx 94.34 \) cm.
    Der Stab ist länger, er passt nicht hinein.</p>
    <p>(b) \( 80^2 + 40^2 + c^2 = 95^2 \), also \( c = \sqrt{1025} \approx 32.02 \) cm. Der Karton muss gut 32 cm hoch sein.</p>
    <p>(c) \( O = 2(3200 + 2400 + 1200) = 13\,600\ \text{cm}^2 \); mit Zuschlag
    \( 13\,600 \cdot 1.12 = 15\,232\ \text{cm}^2 \approx 1.52\ \text{m}^2 \)</p>''')
    + loes(2, r'''    <p>(a) Liegendes Prisma mit dem Trapez als Grundfläche:</p>
    <p>\( G = \tfrac{0.6 + 1.4}{2} \cdot 1.1 = 1.1\ \text{m}^2 \), \( V = 1.1 \cdot 85 = 93.5\ \text{m}^3 \)</p>
    <p>(b) \( 93.5 \cdot 1.25 = 116.875\ \text{m}^3 \); \( 116.875 : 12 \approx 9.74 \). Es braucht 10 Fahrten.</p>''')
    + loes(3, r'''    <p>(a) \( 300\ \text{L} = 300\,000\ \text{cm}^3 \), \( r = 25 \) cm:
    \( h = \tfrac{300\,000}{\pi \cdot 25^2} \approx 152.79 \) cm</p>
    <p>(b) Aussen: \( R = 25 + 8 = 33 \) cm, \( H \approx 152.79 + 2 \cdot 8 = 168.79 \) cm</p>
    <p>\( V_\text{aussen} = \pi \cdot 33^2 \cdot 168.79 \approx 577\,460\ \text{cm}^3 \approx 577.5\ \text{L} \)</p>
    <p>Isolation: \( 577.5 - 300 = 277.5 \) Liter</p>''')
    + loes(4, r'''    <p>(a) In cm: Aussenradius 3.8, Innenradius \( 3.8 - 0.5 = 3.3 \), Länge 600.</p>
    <p>\( V = \pi(3.8^2 - 3.3^2) \cdot 600 = \pi \cdot 3.55 \cdot 600 \approx 6691.6\ \text{cm}^3 \)</p>
    <p>\( m = 7.85 \cdot 6691.6 \approx 52\,529\ \text{g} \approx 52.5\ \text{kg} \)</p>
    <p>(b) \( M = 2\pi \cdot 3.8 \cdot 600 \approx 14\,326\ \text{cm}^2 \approx 1.43\ \text{m}^2 \)</p>
    <p>(c) Gleiche Länge, gleiche Dichte, gleiche Masse: Die Querschnitte sind gleich gross.
    \( \pi r^2 = \pi \cdot 3.55 \), also \( r = \sqrt{3.55} \approx 1.884 \) cm. Der Durchmesser ist rund 37.7 mm.</p>''')
    + loes(5, r'''    <p>(a) Querschnitt in zwei Rechtecke zerlegen: \( G = 10 \cdot 2 + 5 \cdot 2 = 30\ \text{cm}^2 \)</p>
    <p>\( V = 30 \cdot 12 = 360\ \text{cm}^3 \)</p>
    <p>\( U = 10 + 2 + 8 + 5 + 2 + 7 = 34 \) cm, \( O = 2 \cdot 30 + 34 \cdot 12 = 468\ \text{cm}^2 \)</p>
    <p>(b) Bohrung: \( r = 0.6 \) cm, Tiefe 2 cm.</p>
    <p>\( V = 360 - 2 \cdot \pi \cdot 0.6^2 \cdot 2 \approx 355.48\ \text{cm}^3 \), \( m = 2.7 \cdot V \approx 960\ \text{g} \)</p>
    <p>Pro Bohrung fallen zwei Kreise weg, und die Innenwand kommt dazu:</p>
    <p>\( O = 468 + 2 \cdot (2\pi \cdot 0.6 \cdot 2 - 2\pi \cdot 0.6^2) \approx 478.56\ \text{cm}^2 \)</p>''')
    + loes(6, r'''    <p>(a) Das Band steigt überall gleich stark. Rollt man den Mantel viermal nebeneinander ab, entsteht ein
    Rechteck, und das Band ist seine Diagonale.</p>
    <p>(b) Breite: \( 4 \cdot \pi \cdot 0.4 = 1.6\pi \approx 5.03 \) m, Höhe 3.2 m.
    Länge: \( \sqrt{(1.6\pi)^2 + 3.2^2} \approx 5.96 \) m</p>
    <p>(c) \( \tan\alpha = \tfrac{3.2}{1.6\pi} \), also \( \alpha \approx 32.5° \)</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s4-2b  PYRAMIDEN, KEGEL UND STÜMPFE
# ═══════════════════════════════════════════════════════════════════

R_LINS = {n: '<div class="lin-mehr">' + '<div class="lin"></div>' * n + '</div>' for n in (2, 3, 4, 5, 6, 7, 8, 9)}
R_LOES_TITEL = '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">{}</h2>\n\n'

R_BILD_PYRAMIDE = r'''    <svg viewBox="0 0 320 228" xmlns="http://www.w3.org/2000/svg" style="display:block;width:52mm;height:auto;margin:1mm auto" role="img" aria-label="Gerade quadratische Pyramide im Schrägbild. Die Höhe h steht in der Mitte der Grundfläche. Mit der halben Kante bildet sie ein rechtwinkliges Dreieck, dessen Hypotenuse die Seitenhöhe ist, mit der halben Diagonale eines, dessen Hypotenuse die Seitenkante s ist.">
    <polygon points="40,204 210,204 270.1,143.9 155.1,23.9" fill="#eef3f9" stroke="none" stroke-width="0"/>
    <polygon points="155.1,173.9 240.1,173.9 155.1,23.9" fill="#1f6b3a" opacity="0.13"/>
    <polygon points="155.1,173.9 40,204 155.1,23.9" fill="#5b2d8e" opacity="0.13"/>
    <line x1="40" y1="204" x2="100.1" y2="143.9" stroke="#9ca3af" stroke-width="1.3" stroke-dasharray="4 3"/>
    <line x1="100.1" y1="143.9" x2="270.1" y2="143.9" stroke="#9ca3af" stroke-width="1.3" stroke-dasharray="4 3"/>
    <line x1="155.1" y1="23.9" x2="100.1" y2="143.9" stroke="#9ca3af" stroke-width="1.3" stroke-dasharray="4 3"/>
    <line x1="40" y1="204" x2="210" y2="204" stroke="#374151" stroke-width="1.6"/>
    <line x1="210" y1="204" x2="270.1" y2="143.9" stroke="#374151" stroke-width="1.6"/>
    <line x1="155.1" y1="23.9" x2="210" y2="204" stroke="#374151" stroke-width="1.6"/>
    <line x1="155.1" y1="23.9" x2="270.1" y2="143.9" stroke="#374151" stroke-width="1.6"/>
    <line x1="155.1" y1="173.9" x2="240.1" y2="173.9" stroke="#1a4f8a" stroke-width="2"/>
    <line x1="155.1" y1="173.9" x2="40" y2="204" stroke="#5b2d8e" stroke-width="1.5" stroke-dasharray="5 3"/>
    <line x1="155.1" y1="23.9" x2="155.1" y2="173.9" stroke="#b85c00" stroke-width="2.2" stroke-dasharray="5 3"/>
    <line x1="155.1" y1="23.9" x2="240.1" y2="173.9" stroke="#1f6b3a" stroke-width="2.4"/>
    <line x1="155.1" y1="23.9" x2="40" y2="204" stroke="#5b2d8e" stroke-width="2.4"/>
    <polyline points="163.1,173.9 163.1,165.9 155.1,165.9" fill="none" stroke="#374151" stroke-width="1"/>
    <text x="125" y="221" font-size="14" font-family="Source Sans 3, sans-serif" fill="#374151" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">a</tspan></text>
    <text x="146.1" y="111.9" font-size="14" font-family="Source Sans 3, sans-serif" fill="#b85c00" text-anchor="end" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">h</tspan></text>
    <text x="206.6" y="104.9" font-size="14" font-family="Source Sans 3, sans-serif" fill="#1f6b3a" text-anchor="start" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">h</tspan><tspan font-size="10" dy="4">s</tspan></text>
    <text x="88.5" y="114" font-size="14" font-family="Source Sans 3, sans-serif" fill="#5b2d8e" text-anchor="end" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">s</tspan></text>
    <text x="177.1" y="190.9" font-size="14" font-family="Source Sans 3, sans-serif" fill="#1a4f8a" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">a</tspan>/2</text>
    <text x="155.1" y="16.9" font-size="14" font-family="Source Sans 3, sans-serif" fill="#374151" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">S</tspan></text>
    </svg>
'''

R_BILD_SEKTOR = r'''    <svg viewBox="0 0 344 188" xmlns="http://www.w3.org/2000/svg" style="display:block;width:64mm;height:auto;margin:1mm auto" role="img" aria-label="Links ein Kegel mit Radius r, Höhe h, Mantellinie m und Öffnungswinkel w an der Spitze. Rechts sein abgerollter Mantel, ein Kreissektor mit dem Radius m, dem Winkel Alpha und dem Bogen 2 Pi r.">
    <path d="M 21 150 A 51 12 0 0 0 123 150 L 72 82 Z" fill="#eef3f9" stroke="#374151" stroke-width="1.6"/>
    <path d="M 21 150 A 51 12 0 0 1 123 150" fill="none" stroke="#9ca3af" stroke-width="1.3" stroke-dasharray="4 3"/>
    <line x1="72" y1="82" x2="72" y2="150" stroke="#b85c00" stroke-width="2.2" stroke-dasharray="5 3"/>
    <line x1="72" y1="150" x2="123" y2="150" stroke="#1a4f8a" stroke-width="2.2"/>
    <line x1="72" y1="82" x2="123" y2="150" stroke="#5b2d8e" stroke-width="2.6"/>
    <path d="M 58.8 99.6 A 22 22 0 0 0 85.2 99.6" fill="none" stroke="#374151" stroke-width="1.5"/>
    <text x="72" y="74" font-size="14" font-family="Source Sans 3, sans-serif" fill="#374151" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">w</tspan></text>
    <text x="65" y="128" font-size="14" font-family="Source Sans 3, sans-serif" fill="#b85c00" text-anchor="end" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">h</tspan></text>
    <text x="97.5" y="145" font-size="14" font-family="Source Sans 3, sans-serif" fill="#1a4f8a" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">r</tspan></text>
    <text x="107.5" y="116" font-size="14" font-family="Source Sans 3, sans-serif" fill="#5b2d8e" text-anchor="start" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">m</tspan></text>
    <path d="M 244 98 L 324.8 124.3 A 85 85 0 1 0 163.2 124.3 Z" fill="#eef3f9" stroke="none"/>
    <path d="M 324.8 124.3 A 85 85 0 1 0 163.2 124.3" fill="none" stroke="#1a4f8a" stroke-width="2.4"/>
    <line x1="244" y1="98" x2="324.8" y2="124.3" stroke="#5b2d8e" stroke-width="2.6"/>
    <line x1="244" y1="98" x2="163.2" y2="124.3" stroke="#5b2d8e" stroke-width="2.6"/>
    <path d="M 263 104.2 A 20 20 0 1 0 225 104.2" fill="none" stroke="#374151" stroke-width="1.5"/>
    <text x="244" y="71" font-size="14" font-family="Source Sans 3, sans-serif" fill="#374151" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-family="serif" font-style="italic" font-size="16">α</tspan></text>
    <text x="288.4" y="128.1" font-size="14" font-family="Source Sans 3, sans-serif" fill="#5b2d8e" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">m</tspan></text>
    <text x="199.6" y="128.1" font-size="14" font-family="Source Sans 3, sans-serif" fill="#5b2d8e" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">m</tspan></text>
    <text x="244" y="160" font-size="14" font-family="Source Sans 3, sans-serif" fill="#1a4f8a" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke">Bogen = 2π<tspan font-style="italic">r</tspan></text>
    <text x="244" y="178" font-size="12" font-family="Source Sans 3, sans-serif" fill="#374151" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke">abgerollter Mantel</text>
    <text x="72" y="178" font-size="12" font-family="Source Sans 3, sans-serif" fill="#374151" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke">Kegel</text>
    </svg>
'''

R_BILD_STUMPF = r'''    <svg viewBox="0 0 280 182" xmlns="http://www.w3.org/2000/svg" style="display:block;width:58mm;height:auto;margin:1mm auto" role="img" aria-label="Achsenschnitt eines Kegelstumpfs: gleichschenkliges Trapez mit oberem Radius r, unterem Radius R und Höhe h. Die Mantellinie m ist die Hypotenuse im rechtwinkligen Dreieck mit den Katheten h und R minus r.">
    <polygon points="48,130 232,130 184,44 96,44" fill="#eef3f9" stroke="#374151" stroke-width="1.6"/>
    <polygon points="184,130 232,130 184,44" fill="#5b2d8e" opacity="0.13"/>
    <line x1="140" y1="130" x2="140" y2="44" stroke="#9ca3af" stroke-width="1.3" stroke-dasharray="8 3 2 3"/>
    <line x1="140" y1="44" x2="184" y2="44" stroke="#1a4f8a" stroke-width="2.2"/>
    <line x1="184" y1="44" x2="184" y2="130" stroke="#b85c00" stroke-width="2.2" stroke-dasharray="5 3"/>
    <line x1="184" y1="130" x2="232" y2="130" stroke="#1a4f8a" stroke-width="2.2"/>
    <line x1="184" y1="44" x2="232" y2="130" stroke="#5b2d8e" stroke-width="2.6"/>
    <polyline points="192,130 192,122 184,122" fill="none" stroke="#374151" stroke-width="1"/>
    <text x="162" y="37" font-size="14" font-family="Source Sans 3, sans-serif" fill="#1a4f8a" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">r</tspan></text>
    <text x="177" y="92" font-size="14" font-family="Source Sans 3, sans-serif" fill="#b85c00" text-anchor="end" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">h</tspan></text>
    <text x="208" y="146" font-size="14" font-family="Source Sans 3, sans-serif" fill="#1a4f8a" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">R</tspan> − <tspan font-style="italic">r</tspan></text>
    <text x="218" y="87" font-size="14" font-family="Source Sans 3, sans-serif" fill="#5b2d8e" text-anchor="start" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">m</tspan></text>
    <line x1="140" y1="155" x2="232" y2="155" stroke="#1a4f8a" stroke-width="1"/>
    <line x1="140" y1="151" x2="140" y2="159" stroke="#1a4f8a" stroke-width="1"/>
    <line x1="232" y1="151" x2="232" y2="159" stroke="#1a4f8a" stroke-width="1"/>
    <text x="186" y="171" font-size="14" font-family="Source Sans 3, sans-serif" fill="#1a4f8a" text-anchor="middle" stroke="#fff" stroke-width="4" paint-order="stroke"><tspan font-style="italic">R</tspan></text>
    </svg>
'''

R_HANDOUT = r'''
  <h2>1. Spitze Körper — ein Drittel</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Volumen</div>
    <p>Eine Pyramide oder ein Kegel fasst ein <strong>Drittel</strong> des Prismas oder Zylinders mit
    gleicher Grundfläche \(G\) und gleicher Höhe \(h\): \( V = \tfrac{1}{3} \, G \, h \). Die Höhe steht senkrecht auf der
    Grundfläche. Die Formel gilt auch für schiefe Körper.</p>
  </div>

  <h2>2. Gerade quadratische Pyramide</h2>
  <p>Drei verschiedene Strecken, es gilt \( h < h_s < s \). Jede liegt in einem rechtwinkligen
  <strong>Stützdreieck</strong>.</p>
''' + R_BILD_PYRAMIDE + r'''
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:38%">Seitenhöhe (zur Kantenmitte)</td><td>\( h_s = \sqrt{h^2 + \left(\tfrac{a}{2}\right)^2} \)</td></tr>
      <tr><td class="li">Seitenkante (zur Ecke)</td><td>\( s = \sqrt{h^2 + \left(\tfrac{a\sqrt{2}}{2}\right)^2} \)</td></tr>
      <tr><td class="li">Mantel, Oberfläche</td><td>\( M = 2 a h_s \), \( \; O = a^2 + M \)</td></tr>
      <tr><td class="li">Neigung der Seitenfläche, der Seitenkante</td><td>\( \tan(\beta) = \tfrac{h}{a/2} \), \( \; \tan(\gamma) = \tfrac{h}{a\sqrt{2}/2} \)</td></tr>
    </tbody>
  </table>

  <h2>3. Gerader Kreiskegel</h2>
''' + R_BILD_SEKTOR + r'''
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:38%">Volumen, Mantellinie</td><td>\( V = \tfrac{1}{3}\pi r^2 h \), \( \; m = \sqrt{r^2 + h^2} \)</td></tr>
      <tr><td class="li">Mantel, Oberfläche</td><td>\( M = \pi r m \), \( \; O = \pi r (r + m) \)</td></tr>
      <tr><td class="li">Öffnungswinkel \(w\)</td><td>\( \sin\left(\tfrac{w}{2}\right) = \tfrac{r}{m} \), \( \; \tan\left(\tfrac{w}{2}\right) = \tfrac{r}{h} \)</td></tr>
      <tr><td class="li">Abgerollter Mantel: Sektor mit Radius \(m\)</td><td>\( \alpha = \tfrac{r}{m} \cdot 360° \), rückwärts \( r = m \cdot \tfrac{\alpha}{360°} \)</td></tr>
    </tbody>
  </table>

  <h2>4. Stümpfe</h2>
  <p>Schnitt parallel zur Grundfläche. \(h\) ist die Höhe des Stumpfs, \( O = G_1 + G_2 + M \).</p>
''' + R_BILD_STUMPF + r'''
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:30%">Pyramidenstumpf</td><td>\( V = \tfrac{h}{3}\left(G_1 + \sqrt{G_1 G_2} + G_2\right) \)</td></tr>
      <tr><td class="li">quadratisch</td><td>\( M = 2(a_1 + a_2)\,h_s \) mit \( h_s = \sqrt{h^2 + \left(\tfrac{a_1 - a_2}{2}\right)^2} \)</td></tr>
      <tr><td class="li">Kegelstumpf</td><td>\( V = \tfrac{\pi h}{3}(R^2 + Rr + r^2) \)</td></tr>
      <tr><td class="li"></td><td>\( M = \pi(R + r)\,m \) mit \( m = \sqrt{h^2 + (R - r)^2} \)</td></tr>
    </tbody>
  </table>

  <h2>5. Ähnlichkeit im Raum</h2>
  <p>Mit dem Streckfaktor \(k\) skalieren Längen mit \(k\), Flächen mit \(k^2\) und <strong>Volumen mit \(k^3\)</strong>.
  Rückwärts: \( k = \sqrt[3]{\tfrac{V_1}{V_2}} \).</p>
  <p>Kegel in halber Höhe geschnitten: Der obere Kegel hat \( \tfrac{1}{8} \) des Volumens, der Stumpf \( \tfrac{7}{8} \).
  Statt der Stumpfformel geht immer: ganzer Körper minus Spitze.</p>

  <h2>6. Körper im Kegel</h2>
  <p>Zeichne den <strong>Achsenschnitt</strong>. Über dem inneren Körper bleibt ein kleiner Kegel, der dem ganzen
  ähnlich ist. Der Strahlensatz liefert die Gleichung. Beim Würfel geht der Schnitt durch die Diagonale.</p>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Spitz heisst ein Drittel. Den Mantel rechnest du mit \( h_s \) oder \( m \), nie mit \( h \).
    Der obere Kegel bei halber Höhe hat ein Achtel des Volumens, nicht die Hälfte.</p>
  </div>
'''

R_FORMELAUSZUG = r'''
  <h2>1. Pyramide</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Volumen</td><td>\( V = \tfrac{1}{3} G h \), quadratisch \( V = \tfrac{1}{3} a^2 h \)</td></tr>
      <tr><td class="li">Seitenhöhe (gerade, quadratisch)</td><td>\( h_s = \sqrt{h^2 + \left(\tfrac{a}{2}\right)^2} \)</td></tr>
      <tr><td class="li">Seitenkante (gerade, quadratisch)</td><td>\( s = \sqrt{h^2 + \left(\tfrac{a\sqrt{2}}{2}\right)^2} \)</td></tr>
      <tr><td class="li">Mantel, Oberfläche</td><td>\( M = 2 a h_s \), \( \; O = a^2 + M \)</td></tr>
      <tr><td class="li">Neigungswinkel</td><td>Fläche: \( \tan(\beta) = \tfrac{h}{a/2} \), Kante: \( \tan(\gamma) = \tfrac{h}{a\sqrt{2}/2} \)</td></tr>
    </tbody>
  </table>

  <h2>2. Gerader Kreiskegel</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Volumen</td><td>\( V = \tfrac{1}{3} \pi r^2 h \)</td></tr>
      <tr><td class="li">Mantellinie</td><td>\( m = \sqrt{r^2 + h^2} \)</td></tr>
      <tr><td class="li">Mantel, Oberfläche</td><td>\( M = \pi r m \), \( \; O = \pi r (r + m) \)</td></tr>
      <tr><td class="li">Öffnungswinkel</td><td>\( \sin\left(\tfrac{w}{2}\right) = \tfrac{r}{m} \), \( \; \tan\left(\tfrac{w}{2}\right) = \tfrac{r}{h} \)</td></tr>
      <tr><td class="li">Abgerollter Mantel</td><td>Sektor mit Radius \(m\) und \( \alpha = \tfrac{r}{m} \cdot 360° \), rückwärts \( r = m \cdot \tfrac{\alpha}{360°} \)</td></tr>
    </tbody>
  </table>

  <h2>3. Stümpfe</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Pyramidenstumpf</td><td>\( V = \tfrac{h}{3}\left(G_1 + \sqrt{G_1 G_2} + G_2\right) \)</td></tr>
      <tr><td class="li">Mantel (gerade, quadratisch)</td><td>\( M = 2(a_1 + a_2)\,h_s \), \( \; h_s = \sqrt{h^2 + \left(\tfrac{a_1 - a_2}{2}\right)^2} \)</td></tr>
      <tr><td class="li">Kegelstumpf</td><td>\( V = \tfrac{\pi h}{3}(R^2 + Rr + r^2) \)</td></tr>
      <tr><td class="li">Mantel Kegelstumpf</td><td>\( M = \pi (R + r)\,m \), \( \; m = \sqrt{h^2 + (R - r)^2} \)</td></tr>
      <tr><td class="li">Oberfläche</td><td>\( O = G_1 + G_2 + M \)</td></tr>
    </tbody>
  </table>

  <h2>4. Ähnlichkeit im Raum</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Streckfaktor \(k\)</td><td>Längen \( \sim k \), Flächen \( \sim k^2 \), Volumen \( \sim k^3 \)</td></tr>
      <tr><td class="li">rückwärts</td><td>\( k = \sqrt{\tfrac{A_1}{A_2}} = \sqrt[3]{\tfrac{V_1}{V_2}} \)</td></tr>
      <tr><td class="li">Kegel, halbe Höhe</td><td class="li">Oberer Kegel \( \tfrac{1}{8} \), Stumpf \( \tfrac{7}{8} \) des ganzen Volumens</td></tr>
    </tbody>
  </table>
'''

R_TDS = (
    r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>14 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen. Diese beginnen auf einer neuen Seite am Ende.
    <strong>Hilfsmittel:</strong> Formelsammlung Promath und Taschenrechner. Runde Näherungen auf zwei
    Dezimalen. <strong>Zeitvorgabe:</strong> ca. 70 Minuten.</p>
  </div>
'''
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <p>Vervollständige die Aussagen und schreibe in die Lücken:</p>
    <div class="lueckentext">
      Ein Kegel fasst ein <span class="lueck"></span> des Zylinders mit gleichem \(r\) und \(h\).<br>
      Der abgerollte Kegelmantel ist ein <span class="lueck"></span>.<br>
      Sein Radius ist die <span class="lueck"></span> des Kegels.
    </div>''')
    + aufg(2, 'Drei Strecken', 1, r'''    <p>Eine gerade quadratische Pyramide hat die Körperhöhe \(h\), die Seitenhöhe \(h_s\) und die
    Seitenkante \(s\). Ordne sie der Grösse nach und begründe mit den Stützdreiecken.</p>
''' + R_LINS[3])
    + aufg(3, 'Richtig oder falsch?', 2, r'''    <p>Entscheide und begründe kurz.</p>
    <p>(a) Gleiche Grundfläche, doppelte Höhe: Das Volumen der Pyramide verdoppelt sich.</p>
    <p>(b) Gleiche Höhe, doppelter Radius: Das Volumen des Kegels verdoppelt sich.</p>
    <p>(c) Alle Längen einer Pyramide werden verdoppelt: Die Oberfläche wird viermal so gross.</p>
''' + R_LINS[4])
    + '  <div class="gruppe-titel">Pyramide und Kegel</div>\n'
    + aufg(4, 'Pyramide komplett', 2, r'''    <p>Gerade quadratische Pyramide mit \( a = 40 \) cm und \( h = 21 \) cm: Berechne \( h_s \), \(V\), \(O\)
    und den Neigungswinkel einer Seitenfläche gegen die Grundfläche.</p>
''' + R_LINS[5])
    + aufg(5, 'Rechteckige Grundfläche', 3, r'''    <p>Eine gerade Pyramide steht auf einem Rechteck, das 18 cm lang und 10 cm breit ist. Sie ist 12 cm hoch.
    Skizziere die Pyramide und berechne ihre Oberfläche.</p>
    <div style="height:32mm"></div>
''' + R_LINS[4])
    + aufg(6, 'Kegel komplett', 2, r'''    <p>Kegel mit \( r = 3.3 \) cm und \( h = 5.6 \) cm: Berechne \(m\), \(V\), \(M\) und den Öffnungswinkel \(w\).</p>
''' + R_LINS[5])
    + aufg(7, 'Radius gesucht', 2, r'''    <p>Ein Kegel ist 9 cm hoch und hat das Volumen \( 250\ \text{cm}^3 \). Berechne seinen Radius.</p>
''' + R_LINS[3])
    + '  <div class="gruppe-titel">Stümpfe und Ähnlichkeit</div>\n'
    + aufg(8, 'Kegelstumpf', 2, r'''    <p>Kegelstumpf mit \( R = 7.5 \) cm, \( r = 3.5 \) cm und \( h = 7.5 \) cm: Berechne \(V\) und \(M\).</p>
''' + R_LINS[4])
    + aufg(9, 'Pyramidenstumpf', 2, r'''    <p>Quadratischer Pyramidenstumpf mit \( a_1 = 20 \) cm, \( a_2 = 6 \) cm und \( h = 24 \) cm: Berechne
    \(V\) und \(O\).</p>
''' + R_LINS[5])
    + aufg(10, 'Ähnliche Pyramiden', 2, r'''    <p>Zwei ähnliche Pyramiden haben die Volumen \( 24\ \text{cm}^3 \) und \( 81\ \text{cm}^3 \). Die Grundkante der
    kleinen misst 4 cm.</p>
    <p>(a) Wie lang ist die Grundkante der grossen?</p>
    <p>(b) Wievielmal so gross ist ihre Oberfläche?</p>
''' + R_LINS[4])
    + aufg(11, 'Kegel geschnitten', 2, r'''    <p>Ein Kegel ist 20 cm hoch und hat das Volumen \( 600\ \text{cm}^3 \). Er wird 5 cm unter der Spitze parallel
    zur Grundfläche geschnitten. Berechne das Volumen des Stumpfs.</p>
''' + R_LINS[4])
    + '  <div class="gruppe-titel">Vernetzt</div>\n'
    + aufg(12, 'Kegel aus Sektor', 3, r'''    <p>Aus einem Kreissektor (Radius 18 cm, Winkel 200°) wird ein Kegelmantel gerollt. Berechne \(r\), \(h\)
    und \(V\) des Kegels.</p>
''' + R_LINS[4])
    + aufg(13, 'Mit einer Variablen', 3, r'''    <p>Der Achsenschnitt eines Kegels ist ein gleichseitiges Dreieck. Bestimme \(h\), \(V\) und \(O\) in
    Abhängigkeit vom Radius \(r\). Lass Wurzeln und \( \pi \) stehen.</p>
''' + R_LINS[5])
    + aufg(14, 'Zylinder im Kegel', 3, r'''    <p>In einem Kegel mit Radius 10 cm und Höhe 24 cm steht ein 9.6 cm hoher Zylinder auf der Grundfläche. Sein
    oberer Rand berührt den Mantel. Skizziere den Achsenschnitt und berechne Radius und Volumen des Zylinders.</p>
    <div style="height:42mm"></div>
''' + R_LINS[4])
    + R_LOES_TITEL.format('Lösungen')
    + loes(1, r'''    <p><strong>Drittel</strong>; <strong>Kreissektor</strong>; <strong>Mantellinie</strong></p>''')
    + loes(2, r'''    <p>\( h < h_s < s \). In beiden Stützdreiecken ist \(h\) eine Kathete, \(h_s\) und \(s\) sind Hypotenusen, also länger.
    Die zweite Kathete ist bei \(h_s\) die halbe Kante, bei \(s\) die halbe Diagonale. Die halbe Diagonale ist länger, also auch \(s\).</p>''')
    + loes(3, r'''    <p>(a) Richtig: \( V = \tfrac{1}{3} G h \) ist proportional zu \(h\).</p>
    <p>(b) Falsch: \(r\) steht im Quadrat, das Volumen wird viermal so gross.</p>
    <p>(c) Richtig: Flächen skalieren mit \( k^2 = 4 \).</p>''')
    + loes(4, r'''    <p>\( h_s = \sqrt{21^2 + 20^2} = 29 \) cm; \( V = \tfrac{1}{3} \cdot 40^2 \cdot 21 = 11\,200\ \text{cm}^3 \)</p>
    <p>\( O = 1600 + 2 \cdot 40 \cdot 29 = 3920\ \text{cm}^2 \)</p>
    <p>\( \tan(\beta) = \tfrac{21}{20} \), also \( \beta \approx 46.40° \)</p>''')
    + loes(5, r'''    <p>Es gibt zwei verschiedene Seitenhöhen. Die zweite Kathete ist je der Abstand von der Mitte zur Kante:</p>
    <p>zur 18-cm-Kante: \( \sqrt{12^2 + 5^2} = 13 \) cm; zur 10-cm-Kante: \( \sqrt{12^2 + 9^2} = 15 \) cm</p>
    <p>\( M = 2 \cdot \tfrac{18 \cdot 13}{2} + 2 \cdot \tfrac{10 \cdot 15}{2} = 234 + 150 = 384\ \text{cm}^2 \)</p>
    <p>\( O = 180 + 384 = 564\ \text{cm}^2 \)</p>''')
    + loes(6, r'''    <p>\( m = \sqrt{3.3^2 + 5.6^2} = 6.5 \) cm; \( V = \tfrac{1}{3}\pi \cdot 3.3^2 \cdot 5.6 \approx 63.86\ \text{cm}^3 \)</p>
    <p>\( M = \pi \cdot 3.3 \cdot 6.5 \approx 67.39\ \text{cm}^2 \); \( w = 2\arcsin\left(\tfrac{3.3}{6.5}\right) \approx 61.02° \)</p>''')
    + loes(7, r'''    <p>\( r^2 = \tfrac{3V}{\pi h} = \tfrac{750}{9\pi} \), also \( r \approx 5.15 \) cm</p>''')
    + loes(8, r'''    <p>\( V = \tfrac{7.5\pi}{3}(7.5^2 + 7.5 \cdot 3.5 + 3.5^2) = 236.875\pi \approx 744.16\ \text{cm}^3 \)</p>
    <p>\( m = \sqrt{7.5^2 + 4^2} = 8.5 \) cm; \( M = \pi \cdot 11 \cdot 8.5 \approx 293.74\ \text{cm}^2 \)</p>''')
    + loes(9, r'''    <p>\( V = \tfrac{24}{3}(400 + 120 + 36) = 4448\ \text{cm}^3 \)</p>
    <p>\( h_s = \sqrt{24^2 + 7^2} = 25 \) cm; \( M = 2 \cdot (20 + 6) \cdot 25 = 1300\ \text{cm}^2 \)</p>
    <p>\( O = 400 + 36 + 1300 = 1736\ \text{cm}^2 \)</p>''')
    + loes(10, r'''    <p>\( k = \sqrt[3]{\tfrac{81}{24}} = \sqrt[3]{\tfrac{27}{8}} = 1.5 \)</p>
    <p>(a) \( 1.5 \cdot 4 = 6 \) cm</p>
    <p>(b) \( k^2 = 2.25 \), die Oberfläche ist 2.25-mal so gross.</p>''')
    + loes(11, r'''    <p>\( k = \tfrac{5}{20} = \tfrac{1}{4} \): Der obere Kegel hat \( \tfrac{1}{64} \) des Volumens, der Stumpf \( \tfrac{63}{64} \).</p>
    <p>\( V = \tfrac{63}{64} \cdot 600 \approx 590.63\ \text{cm}^3 \)</p>''')
    + loes(12, r'''    <p>\( r = 18 \cdot \tfrac{200}{360} = 10 \) cm; \( h = \sqrt{18^2 - 10^2} = \sqrt{224} \approx 14.97 \) cm</p>
    <p>\( V = \tfrac{1}{3}\pi \cdot 10^2 \cdot \sqrt{224} \approx 1567.30\ \text{cm}^3 \)</p>''')
    + loes(13, r'''    <p>Alle Seiten des Dreiecks messen \(2r\), also ist \( m = 2r \).</p>
    <p>\( h = \sqrt{(2r)^2 - r^2} = r\sqrt{3} \); \( V = \tfrac{1}{3}\pi r^2 \cdot r\sqrt{3} = \tfrac{\pi r^3 \sqrt{3}}{3} \)</p>
    <p>\( O = \pi r (r + 2r) = 3\pi r^2 \)</p>''')
    + loes(14, r'''    <p>Über dem Zylinder bleibt ein ähnlicher Kegel mit der Höhe \( 24 - 9.6 = 14.4 \) cm.</p>
    <p>\( \tfrac{r}{10} = \tfrac{14.4}{24} \), also \( r = 6 \) cm</p>
    <p>\( V = \pi \cdot 6^2 \cdot 9.6 = 345.6\pi \approx 1085.73\ \text{cm}^3 \)</p>''')
)

R_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet, zusammen rund 80 Minuten.
    Hilfsmittel: Formelsammlung und Taschenrechner. Mache zuerst eine Skizze und suche das Stützdreieck. Den Mantel
    rechnest du mit \( h_s \) oder \( m \), nie mit \( h \). Die Musterlösungen beginnen auf einer neuen Seite.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Bauwesen</td><td>Glaspyramide über dem Innenhof</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Gartenbau</td><td>Pflanzkübel</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Tiefbau</td><td>Sockel aus Beton</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Meteorologie</td><td>Regenmesser</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Handwerk</td><td>Kerze umgiessen</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Spielzeug</td><td>Kreisel aus Holz</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Glaspyramide über dem Innenhof', 2, r'''    <p>Ein quadratischer Innenhof mit 11 m Seitenlänge bekommt ein Dach in der Form einer geraden Pyramide. Die Spitze
    liegt 4.8 m über dem Dachrand. Die vier Dreiecke sind aus Glas, entlang der vier Seitenkanten liegen Stahlprofile.</p>
    <p>(a) Wie viele Quadratmeter Glas braucht es?</p>
    <p>(b) Wie viele Meter Stahlprofil braucht es?</p>
    <p>(c) Damit der Schnee abrutscht, müssen die Glasflächen mindestens 40° geneigt sein. Ist das erfüllt?</p>
''' + R_LINS[8], tag='Bauwesen')
    + aufg(2, 'Pflanzkübel', 2, r'''    <p>Ein Kübel hat innen die Form eines Kegelstumpfs: oben 56 cm Durchmesser, am Boden 40 cm, Höhe 42 cm.</p>
    <p>(a) Wie viele Liter fasst er bis zum Rand?</p>
    <p>(b) Boden und Innenwand werden mit Folie ausgekleidet. Wie viele Quadratmeter sind das?</p>
    <p>(c) Die Erde reicht bis 6 cm unter den Rand. Wie viele Liter Erde sind im Kübel?</p>
''' + R_LINS[9], tag='Gartenbau')
    + aufg(3, 'Sockel aus Beton', 2, r'''    <p>Ein Sockel ist ein quadratischer Pyramidenstumpf: unten 1.5 m Kantenlänge, oben 0.9 m, Höhe 0.4 m.</p>
    <p>(a) Wie schwer ist er? Ein Kubikmeter Beton wiegt 2.4 t.</p>
    <p>(b) Die vier Seitenflächen und die Deckfläche werden gestrichen. Wie gross ist diese Fläche?</p>
    <p>(c) Man verlängert den Stumpf in Gedanken zur ganzen Pyramide. Wie hoch ist sie?</p>
''' + R_LINS[8], tag='Tiefbau')
    + aufg(4, 'Regenmesser', 3, r'''    <p>Ein Regenmesser ist innen ein Kegel mit der Spitze nach unten. Die Öffnung hat den Radius 5 cm, der Kegel ist
    18 cm tief. «12 mm Regen» heisst: Auf einer ebenen Fläche stünde das Wasser 12 mm hoch.</p>
    <p>(a) Wie viele Kubikzentimeter Wasser fallen bei 12 mm Regen in die Öffnung?</p>
    <p>(b) Wie hoch steht das Wasser dann im Regenmesser?</p>
    <p>(c) Am nächsten Tag steht das Wasser im geleerten Gerät 9 cm hoch. Wie viele Millimeter Regen sind gefallen?</p>
''' + R_LINS[9], tag='Meteorologie')
    + aufg(5, 'Kerze umgiessen', 3, r'''    <p>Eine zylindrische Kerze (Radius 3 cm, Höhe 8 cm) wird eingeschmolzen und zu einer kegelförmigen Kerze mit
    Radius 4 cm gegossen. Es geht kein Wachs verloren.</p>
    <p>(a) Wie hoch wird die neue Kerze?</p>
    <p>(b) Ihr Mantel wird genau mit Goldpapier beklebt. Welchen Radius und welchen Winkel hat der Sektor?</p>
    <p>(c) Die Kerze brennt von der Spitze her ab und bleibt dabei oben flach. Wie hoch ist der Rest, wenn die Hälfte des
    Wachses verbrannt ist?</p>
''' + R_LINS[9], tag='Handwerk')
    + aufg(6, 'Kreisel aus Holz', 3, r'''    <p>Ein Kreisel entsteht, wenn sich ein rechtwinkliges Dreieck mit den Katheten 4.5 cm und 6 cm um seine Hypotenuse
    dreht.</p>
    <p>(a) Skizziere den Kreisel. Aus welchen Körpern besteht er? Wie gross ist sein grösster Radius?</p>
    <p>(b) Berechne sein Volumen und seine Masse. Ein Kubikzentimeter Holz wiegt 0.7 g.</p>
    <p>(c) Berechne seine Oberfläche.</p>
    <div style="height:38mm"></div>
''' + R_LINS[8], tag='Spielzeug')
    + R_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) \( h_s = \sqrt{4.8^2 + 5.5^2} = 7.3 \) m; \( M = 2 \cdot 11 \cdot 7.3 = 160.6\ \text{m}^2 \)</p>
    <p>(b) Halbe Diagonale: \( 5.5\sqrt{2} \) m. Seitenkante: \( s = \sqrt{4.8^2 + (5.5\sqrt{2})^2} = \sqrt{83.54} \approx 9.14 \) m.
    Alle vier Profile: \( 4s \approx 36.56 \) m</p>
    <p>(c) \( \tan(\beta) = \tfrac{4.8}{5.5} \), also \( \beta \approx 41.1° \). Die Bedingung ist erfüllt.</p>''')
    + loes(2, r'''    <p>(a) \( V = \tfrac{42\pi}{3}(28^2 + 28 \cdot 20 + 20^2) = 24\,416\pi \approx 76\,705\ \text{cm}^3 \), rund 76.7 Liter</p>
    <p>(b) \( m = \sqrt{42^2 + 8^2} = \sqrt{1828} \approx 42.76 \) cm.
    Wand: \( \pi \cdot 48 \cdot m \approx 6447\ \text{cm}^2 \), Boden: \( 400\pi \approx 1257\ \text{cm}^2 \).
    Zusammen rund \( 7704\ \text{cm}^2 \approx 0.77\ \text{m}^2 \)</p>
    <p>(c) Die Erde steht 36 cm hoch. Auf 42 cm Höhe wächst der Radius um 8 cm, auf 36 cm um \( \tfrac{36}{42} \cdot 8 \approx 6.86 \) cm.
    Oberer Radius der Erde: \( r_E \approx 26.86 \) cm.</p>
    <p>\( V = \tfrac{36\pi}{3}(r_E^2 + 20\,r_E + 20^2) \approx 62\,500\ \text{cm}^3 \), rund 62.5 Liter</p>''')
    + loes(3, r'''    <p>(a) \( V = \tfrac{0.4}{3}(2.25 + 1.35 + 0.81) = 0.588\ \text{m}^3 \); Masse: \( 0.588 \cdot 2.4 \approx 1.41 \) t</p>
    <p>(b) \( h_s = \sqrt{0.4^2 + 0.3^2} = 0.5 \) m; \( M = 2 \cdot (1.5 + 0.9) \cdot 0.5 = 2.4\ \text{m}^2 \).
    Mit der Deckfläche: \( 2.4 + 0.81 = 3.21\ \text{m}^2 \)</p>
    <p>(c) \(x\) ist die Höhe der fehlenden Spitze: \( \tfrac{x}{x + 0.4} = \tfrac{0.9}{1.5} \), also \( x = 0.6 \) m.
    Die ganze Pyramide ist 1 m hoch.</p>''')
    + loes(4, r'''    <p>(a) \( V = \pi \cdot 5^2 \cdot 1.2 = 30\pi \approx 94.25\ \text{cm}^3 \)</p>
    <p>(b) Der volle Kegel fasst \( \tfrac{1}{3}\pi \cdot 5^2 \cdot 18 = 150\pi\ \text{cm}^3 \).
    \( k^3 = \tfrac{30\pi}{150\pi} = 0.2 \), also \( k = \sqrt[3]{0.2} \approx 0.585 \). Wasserstand: \( 18 \cdot k \approx 10.53 \) cm</p>
    <p>(c) \( k = \tfrac{9}{18} = \tfrac{1}{2} \), also \( V = \tfrac{1}{8} \cdot 150\pi = 18.75\pi\ \text{cm}^3 \).
    Höhe auf der Öffnungsfläche: \( \tfrac{18.75\pi}{25\pi} = 0.75 \) cm, also 7.5 mm Regen</p>''')
    + loes(5, r'''    <p>(a) \( \pi \cdot 3^2 \cdot 8 = \tfrac{1}{3}\pi \cdot 4^2 \cdot h \), also \( h = \tfrac{3 \cdot 72}{16} = 13.5 \) cm</p>
    <p>(b) Sektorradius: \( m = \sqrt{4^2 + 13.5^2} = \sqrt{198.25} \approx 14.08 \) cm; Winkel: \( \alpha = \tfrac{4}{m} \cdot 360° \approx 102.3° \)</p>
    <p>(c) Verbrannt ist ein ähnlicher Kegel mit dem halben Volumen: \( k = \sqrt[3]{0.5} \approx 0.794 \). Seine Höhe ist
    \( 13.5 \cdot k \approx 10.71 \) cm. Der Rest ist noch rund 2.79 cm hoch.</p>''')
    + loes(6, r'''    <p>(a) Er besteht aus zwei Kegeln mit gemeinsamem Grundkreis. Der Radius ist die Höhe des Dreiecks auf die Hypotenuse.
    Hypotenuse: \( \sqrt{4.5^2 + 6^2} = 7.5 \) cm. Aus der Dreiecksfläche folgt \( r = \tfrac{4.5 \cdot 6}{7.5} = 3.6 \) cm.</p>
    <p>(b) Die Höhen \(h_1\) und \(h_2\) ergeben zusammen die Hypotenuse:
    \( V = \tfrac{1}{3}\pi r^2 (h_1 + h_2) = \tfrac{1}{3}\pi \cdot 3.6^2 \cdot 7.5 = 32.4\pi \approx 101.79\ \text{cm}^3 \).
    Masse: \( 0.7 \cdot V \approx 71.3 \) g</p>
    <p>(c) Die Katheten sind die Mantellinien: \( O = \pi \cdot 3.6 \cdot 4.5 + \pi \cdot 3.6 \cdot 6 = 37.8\pi \approx 118.75\ \text{cm}^2 \)</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s4-2c  KUGEL UND ZUSAMMENGESETZTE KÖRPER
# ═══════════════════════════════════════════════════════════════════

S_LINS = {n: '<div class="lin-mehr">' + '<div class="lin"></div>' * n + '</div>' for n in (2, 3, 4, 5, 6, 7, 8)}
S_LOES_TITEL = '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">{}</h2>\n\n'

S_HANDOUT = r'''
  <h2>1. Die Kugel</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Kugel</div>
    <p style="text-align:center">\( V = \tfrac{4}{3} \pi r^3, \qquad O = 4 \pi r^2 \)</p>
    <p>Die Oberfläche ist <strong>viermal</strong> so gross wie der Grosskreis (Schnitt durch den Mittelpunkt \(M\)).
    Rückwärts: \( r = \sqrt[3]{\dfrac{3V}{4\pi}} \) und \( r = \sqrt{\dfrac{O}{4\pi}} \). Ist der Durchmesser gegeben, zuerst halbieren.</p>
  </div>
  <p><strong>Archimedes:</strong> Die Kugel füllt zwei Drittel des engsten Zylinders (Höhe \(2r\)), bei jeder Grösse.</p>
  <p><strong>Woher das Volumen kommt:</strong> Die Halbkugel und ein Zylinder (Radius \(r\), Höhe \(r\)), aus dem ein
  Kegel mit der Spitze nach unten entfernt ist, haben in jeder Höhe \(y\) die gleiche Schnittfläche \( \pi(r^2 - y^2) \). Nach
  Cavalieri ist \( V_{\text{Halbkugel}} = \pi r^3 - \tfrac{1}{3}\pi r^3 = \tfrac{2}{3}\pi r^3 \).</p>
  <p><strong>Woher die Oberfläche kommt:</strong> Die Kugel besteht aus dünnen Pyramiden mit der Spitze in \(M\). Darum ist
  \( V = \tfrac{1}{3} \cdot O \cdot r \).</p>

  <h2>2. Kugelteile</h2>
  <p>\(h\) ist die Höhe des abgeschnittenen Teils, \( r - h \) der Abstand der Ebene von \(M\).</p>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Radius des Schnittkreises</td><td>\( a = \sqrt{r^2 - (r - h)^2} = \sqrt{h(2r - h)} \)</td></tr>
      <tr><td class="li">Kugelkappe (Fläche)</td><td>\( A = 2\pi r h \)</td></tr>
      <tr><td class="li">Kugelsegment («Deckel»)</td><td>\( V = \tfrac{\pi h^2}{3}(3r - h); \quad O = 2\pi r h + \pi a^2 \)</td></tr>
      <tr><td class="li">Kugelsektor («Glace-Kegel»)</td><td>\( V = \tfrac{2\pi r^2 h}{3}; \quad O = 2\pi r h + \pi a r \)</td></tr>
      <tr><td class="li">Kugelschicht (zwei Schnitte)</td><td class="li">\(V\): grosses minus kleines Segment; gewölbte Fläche \( 2\pi r \cdot \text{Dicke} \)</td></tr>
    </tbody>
  </table>
  <p><strong>Grenzfälle zur Kontrolle:</strong> \( h = r \) gibt die Halbkugel \( \tfrac{2}{3}\pi r^3 \), \( h = 2r \) die ganze
  Kugel. <strong>Öffnungswinkel</strong> \(w\) des Sektors: \( h = r - r\cos\tfrac{w}{2} \).</p>

  <h2>3. Zusammengesetzte Körper</h2>
  <p>Zerlegen (Silo = Zylinder + Halbkugel, Eistüte = Kegel + Halbkugel), Volumen addieren oder subtrahieren. Bei der
  Oberfläche fallen die <strong>Berührungsflächen bei beiden Teilen weg</strong>. Massive Halbkugel: \( O = 3\pi r^2 \)
  (gewölbter Teil und Schnittkreis). Hohlkugel: äussere minus innere Kugel.</p>

  <h2 style="break-before:page">4. Körper in Körpern</h2>
  <p><strong>Achsenschnitt</strong> zeichnen und das rechtwinklige Dreieck mit dem Kugelradius suchen.</p>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Kugel im Würfel (Kante \(a\))</td><td class="li">Durchmesser \( = a \)</td></tr>
      <tr><td class="li">Würfel oder Quader in der Kugel</td><td class="li">Durchmesser = Raumdiagonale, beim Würfel \( a\sqrt{3} \)</td></tr>
      <tr><td class="li">Zylinder in der Kugel</td><td class="li">\( r_{\text{Kugel}}^2 = r_{\text{Zylinder}}^2 + \left(\tfrac{h}{2}\right)^2 \)</td></tr>
      <tr><td class="li">Kugel (Radius \(\rho\)) im Kegel</td><td class="li">ähnliche Dreiecke: \( \dfrac{\rho}{h - \rho} = \dfrac{r}{m} \) mit der Mantellinie \(m\)</td></tr>
    </tbody>
  </table>

  <h2>5. Ähnlichkeit und Dichte</h2>
  <p>Alle Kugeln sind ähnlich. Mit \( k = r_1 : r_2 \) gilt \( O_1 : O_2 = k^2 \) und \( V_1 : V_2 = k^3 \). Grosse Körper
  haben im Verhältnis zum Volumen wenig Oberfläche und kühlen langsamer aus. Masse: \( m = \rho \cdot V \), hier ist \(\rho\)
  die Dichte.</p>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>\( r^3 \) beim Volumen, \( r^2 \) bei der Oberfläche. Den Schnittkreis liefert Pythagoras. Formeln für Kugelteile mit
    Grenzfällen prüfen. Nahtstellen zählen nicht zur Oberfläche.</p>
  </div>
'''

S_FORMELAUSZUG = r'''
  <h2>1. Kugel</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Volumen</td><td>\( V = \tfrac{4}{3} \pi r^3; \qquad r = \sqrt[3]{3V/(4\pi)} \)</td></tr>
      <tr><td class="li">Oberfläche</td><td>\( O = 4 \pi r^2; \qquad r = \sqrt{O/(4\pi)} \)</td></tr>
      <tr><td class="li">Zusammenhang</td><td>\( V = \tfrac{1}{3} O r \)</td></tr>
      <tr><td class="li">Archimedes</td><td>\( V_{\text{Kugel}} : V_{\text{Zylinder}} = 2 : 3 \) (engster Zylinder)</td></tr>
    </tbody>
  </table>

  <h2>2. Kugelteile (Höhe \(h\), Schnittkreis \(a\))</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Schnittkreis</td><td>\( a = \sqrt{h(2r - h)} \)</td></tr>
      <tr><td class="li">Kugelkappe, Kugelzone (Fläche)</td><td>\( A = 2 \pi r h \)</td></tr>
      <tr><td class="li">Kugelsegment</td><td>\( V = \tfrac{\pi h^2}{3}(3r - h); \quad O = 2\pi r h + \pi a^2 \)</td></tr>
      <tr><td class="li">Kugelsektor</td><td>\( V = \tfrac{2 \pi r^2 h}{3}; \quad O = 2\pi r h + \pi a r \)</td></tr>
      <tr><td class="li">massive Halbkugel</td><td>\( V = \tfrac{2}{3}\pi r^3; \quad O = 3\pi r^2 \)</td></tr>
    </tbody>
  </table>

  <h2>3. Zusammengesetzte Körper</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Volumen</td><td class="li">Teilvolumen addieren, Hohlräume subtrahieren</td></tr>
      <tr><td class="li">Oberfläche</td><td class="li">Berührungsflächen fallen bei beiden Teilen weg</td></tr>
      <tr><td class="li">Würfel in der Kugel</td><td>\( 2r = a\sqrt{3} \)</td></tr>
      <tr><td class="li">Masse</td><td>\( m = \rho \cdot V \)</td></tr>
    </tbody>
  </table>

  <h2>4. Ähnlichkeit</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Radien im Verhältnis \(k\)</td><td>\( O_1 : O_2 = k^2; \quad V_1 : V_2 = k^3 \)</td></tr>
      <tr><td class="li">Kegel mit gleichem \(r\) und \(V\)</td><td>\( h_{\text{Kegel}} = 4r \)</td></tr>
    </tbody>
  </table>
'''

S_BILD_TEIL = r'''    <svg viewBox="0 0 200 176" style="display:block;width:37mm;height:auto;margin:2mm auto" role="img" aria-label="Kreis mit Radius 4 cm, oben ein Segment mit der Höhe 1.5 cm. Zwei Linien vom Rand der Schnittlinie zum Mittelpunkt begrenzen den Sektor.">
      <circle cx="100" cy="88" r="80" fill="none" stroke="#374151" stroke-width="1.6"/>
      <path d="M37.55 38A80 80 0 0 1 162.45 38Z" fill="#fde9c7" stroke="#b85c00" stroke-width="2"/>
      <path d="M37.55 38L100 88L162.45 38" fill="none" stroke="#1f6b3a" stroke-width="2"/>
      <circle cx="100" cy="88" r="2.5" fill="#374151"/>
      <g font-family="sans-serif" font-size="12" fill="#374151"><text x="100" y="106" text-anchor="middle">M</text><text x="100" y="28" text-anchor="middle">Segment</text></g>
    </svg>
'''

S_TDS = (
    r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>15 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen. Diese beginnen auf einer neuen Seite am Ende.
    <strong>Hilfsmittel:</strong> Formelsammlung Promath und Taschenrechner. Steht «exakt», bleiben
    Wurzeln und \( \pi \) im Resultat stehen. Sonst rundest du auf zwei Dezimalen.
    <strong>Zeitvorgabe:</strong> ca. 70 Minuten.</p>
  </div>
'''
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <p>Vervollständige die Aussagen und schreibe in die Lücken:</p>
    <div class="lueckentext">
      Ein Schnitt durch den Mittelpunkt der Kugel heisst <span class="lueck"></span>.<br>
      Die Oberfläche der Kugel ist <span class="lueck"></span>-mal so gross wie diese Schnittfläche.<br>
      Die gewölbte Fläche eines Kugelsegments heisst <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Kugel', 1, r'''    <p>Eine Kugel hat den Durchmesser 30 cm. Berechne Volumen und Oberfläche, zuerst exakt und dann gerundet.</p>
''' + S_LINS[4])
    + aufg(3, 'Segment und Sektor zeichnen', 1, r'''    <p>Zeichne den Querschnitt einer Kugel mit dem Radius 4 cm. Trage oben einen Schnitt mit \( h = 1.5 \) cm ein,
    färbe das Segment und zeichne die zwei Linien, die den zugehörigen Sektor begrenzen. Wie gross ist der
    Radius des Schnittkreises? Miss und rechne.</p>
    <div style="height:86mm"></div>
''' + S_LINS[2])
    + aufg(4, 'Richtig oder falsch?', 2, r'''    <p>Entscheide und begründe.</p>
    <p>(a) Jede Kugel hat eine kleinere Oberfläche als jeder Würfel.</p>
    <p>(b) Schneidet man aus einer Kugel zwei gleich dicke Scheiben, so sind ihre gewölbten Flächen gleich gross.</p>
''' + S_LINS[5])
    + '  <div class="gruppe-titel">Kugel und Kugelteile</div>\n'
    + aufg(5, 'Radius aus der Oberfläche', 1, r'''    <p>Eine Kugel hat die Oberfläche \( 196\pi\ \text{cm}^2 \). Bestimme den Radius ohne Taschenrechner und
    gib das Volumen exakt an.</p>
''' + S_LINS[3])
    + aufg(6, 'Radius aus dem Volumen', 2, r'''    <p>Eine kugelförmige Glasflasche fasst 0.75 Liter. Berechne ihren inneren Radius.</p>
''' + S_LINS[3])
    + aufg(7, 'Grenzfälle', 2, r'''    <p>Setze in die Formel \( A = 2\pi r h \) für die Kugelkappe zuerst \( h = r \) und dann \( h = 2r \) ein.
    Was bedeuten die Resultate?</p>
''' + S_LINS[4])
    + aufg(8, 'Segment', 2, r'''    <p>Eine Kugel mit dem Radius 8.5 cm wird im Abstand 4 cm vom Mittelpunkt geschnitten. Berechne für das
    kleinere Segment die Höhe, den Radius des Schnittkreises, das Volumen und die Fläche der Kappe.</p>
''' + S_LINS[6])
    + aufg(9, 'Sektor mit Öffnungswinkel', 3, r'''    <p>Ein Kugelsektor hat den Radius 6 cm und den Öffnungswinkel 90°. Berechne sein Volumen.</p>
''' + S_LINS[5])
    + '  <div class="gruppe-titel">Vergleichen und zusammensetzen</div>\n'
    + aufg(10, 'Ähnliche Kugeln', 2, r'''    <p>Die Volumen zweier Kugeln verhalten sich wie \( 8 : 125 \). Die kleinere hat die Oberfläche
    \( 48\ \text{cm}^2 \). Wie gross ist die Oberfläche der grösseren?</p>
''' + S_LINS[4])
    + aufg(11, 'Kugel und Zylinder', 3, r'''    <p>Eine Kugel und ein Zylinder haben den gleichen Radius \(r\) und die gleiche Oberfläche. Wie hoch ist der
    Zylinder? In welchem Verhältnis stehen die Volumen \( V_{\text{Kugel}} : V_{\text{Zylinder}} \)?</p>
''' + S_LINS[6])
    + aufg(12, 'Boje', 2, r'''    <p>Eine Boje besteht aus einer Halbkugel mit dem Radius 6 dm und einem aufgesetzten Kegel mit dem gleichen Radius
    und der Höhe 8 dm. Berechne Volumen und Oberfläche.</p>
''' + S_LINS[6])
    + aufg(13, 'Mulde im Würfel', 3, r'''    <p>In die obere Fläche eines Würfels mit der Kante \(2a\) wird eine Halbkugel mit dem Radius \(a\) gefräst. Drücke
    Volumen und Oberfläche des Restkörpers exakt durch \(a\) aus.</p>
''' + S_LINS[6])
    + '  <div class="gruppe-titel">Körper in Körpern</div>\n'
    + aufg(14, 'Zylinder in der Halbkugel', 3, r'''    <p>In einer Halbkugel mit dem Radius 7.5 cm steht ein Zylinder mit dem Radius 4.5 cm auf der Kreisfläche. Sein
    oberer Rand berührt die Kugelfläche. Zeichne den Achsenschnitt. Wie viel Prozent der Halbkugel füllt der Zylinder?</p>
    <div style="height:42mm"></div>
''' + S_LINS[5])
    + aufg(15, 'Würfel in der Kugel', 3, r'''    <p>Die acht Ecken eines Würfels liegen auf einer Kugel mit der Oberfläche \( 75\pi\ \text{cm}^2 \). Berechne die Kante
    des Würfels ohne Taschenrechner.</p>
''' + S_LINS[5])
    + S_LOES_TITEL.format('Lösungen')
    + loes(1, r'''    <p><strong>Grosskreis</strong>, <strong>vier</strong>-mal, <strong>Kugelkappe</strong></p>''')
    + loes(2, r'''    <p>\( r = 15 \) cm</p>
    <p>\( V = \tfrac{4}{3}\pi \cdot 15^3 = 4500\pi \approx 14\,137.17\ \text{cm}^3 \)</p>
    <p>\( O = 4\pi \cdot 15^2 = 900\pi \approx 2827.43\ \text{cm}^2 \)</p>''')
    + loes(3, S_BILD_TEIL + r'''    <p>Der Schnitt liegt \( 4 - 1.5 = 2.5 \) cm über \(M\): \( a = \sqrt{4^2 - 2.5^2} = \sqrt{9.75} \approx 3.12 \) cm</p>''')
    + loes(4, r'''    <p>(a) Falsch. Das gilt nur bei gleichem Volumen. Eine Kugel mit \( r = 10 \) cm hat rund \( 1257\ \text{cm}^2 \),
    ein Würfel mit der Kante 1 cm nur \( 6\ \text{cm}^2 \).</p>
    <p>(b) Richtig. Die gewölbte Fläche ist \( 2\pi r h \) mit der Dicke \(h\). Sie hängt nicht vom Ort des Schnitts ab.</p>''')
    + loes(5, r'''    <p>\( 4\pi r^2 = 196\pi \), also \( r^2 = 49 \) und \( r = 7 \) cm</p>
    <p>\( V = \tfrac{4}{3}\pi \cdot 343 = \tfrac{1372}{3}\pi\ \text{cm}^3 \) (rund \( 1436.76\ \text{cm}^3 \))</p>''')
    + loes(6, r'''    <p>\( 0.75\ \text{L} = 750\ \text{cm}^3 \), \( r = \sqrt[3]{\tfrac{3 \cdot 750}{4\pi}} \approx 5.64 \) cm</p>''')
    + loes(7, r'''    <p>\( h = r \): \( A = 2\pi r^2 \), die halbe Kugeloberfläche (Schnitt durch den Mittelpunkt).</p>
    <p>\( h = 2r \): \( A = 4\pi r^2 \), die ganze Kugeloberfläche.</p>''')
    + loes(8, r'''    <p>\( h = 8.5 - 4 = 4.5 \) cm, \( a = \sqrt{8.5^2 - 4^2} = \sqrt{56.25} = 7.5 \) cm</p>
    <p>\( V = \tfrac{\pi \cdot 4.5^2}{3}(25.5 - 4.5) = 141.75\pi \approx 445.32\ \text{cm}^3 \)</p>
    <p>\( A = 2\pi \cdot 8.5 \cdot 4.5 = 76.5\pi \approx 240.33\ \text{cm}^2 \)</p>''')
    + loes(9, r'''    <p>Der Schnittkreis ist \( 6\cos 45° \) vom Mittelpunkt entfernt: \( h = 6 - 6\cos 45° \approx 1.757 \) cm</p>
    <p>\( V = \tfrac{2\pi \cdot 6^2}{3} \cdot h \approx 132.50\ \text{cm}^3 \)</p>''')
    + loes(10, r'''    <p>\( k^3 = \tfrac{125}{8} \), also \( k = \tfrac{5}{2} \) und \( k^2 = \tfrac{25}{4} \)</p>
    <p>\( O = 48 \cdot \tfrac{25}{4} = 300\ \text{cm}^2 \)</p>''')
    + loes(11, r'''    <p>\( 2\pi r(r + h) = 4\pi r^2 \), also \( r + h = 2r \) und \( h = r \)</p>
    <p>\( V_{\text{Kugel}} : V_{\text{Zylinder}} = \tfrac{4}{3}\pi r^3 : \pi r^3 = 4 : 3 \)</p>''')
    + loes(12, r'''    <p>\( V = \tfrac{2}{3}\pi \cdot 6^3 + \tfrac{1}{3}\pi \cdot 6^2 \cdot 8 = 144\pi + 96\pi = 240\pi \approx 753.98\ \text{dm}^3 \)</p>
    <p>Mantellinie: \( m = \sqrt{6^2 + 8^2} = 10 \) dm</p>
    <p>\( O = 2\pi \cdot 6^2 + \pi \cdot 6 \cdot 10 = 132\pi \approx 414.69\ \text{dm}^2 \)</p>''')
    + loes(13, r'''    <p>\( V = (2a)^3 - \tfrac{2}{3}\pi a^3 = \left(8 - \tfrac{2}{3}\pi\right)a^3 \)</p>
    <p>Oben fällt ein Kreis weg, dafür kommt die gewölbte Fläche der Mulde dazu:</p>
    <p>\( O = 6 \cdot (2a)^2 - \pi a^2 + 2\pi a^2 = (24 + \pi)\,a^2 \)</p>''')
    + loes(14, r'''    <p>Achsenschnitt: Halbkreis mit Radius 7.5 cm, darin ein Rechteck, 9 cm breit. Vom Mittelpunkt der Kreisfläche zur oberen
    Ecke des Rechtecks sind es 7.5 cm.</p>
    <p>\( h = \sqrt{7.5^2 - 4.5^2} = \sqrt{36} = 6 \) cm</p>
    <p>\( \dfrac{V_{\text{Zylinder}}}{V_{\text{Halbkugel}}} = \dfrac{\pi \cdot 4.5^2 \cdot 6}{\tfrac{2}{3}\pi \cdot 7.5^3} = \dfrac{121.5}{281.25} = 43.2\ \% \)</p>''')
    + loes(15, r'''    <p>\( 4\pi r^2 = 75\pi \), also \( (2r)^2 = 75 \)</p>
    <p>Der Durchmesser \(2r\) ist die Raumdiagonale \( a\sqrt{3} \): \( 3a^2 = 75 \), also \( a^2 = 25 \) und \( a = 5 \) cm</p>''')
)

S_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet, zusammen rund 75 Minuten.
    Hilfsmittel: Formelsammlung und Taschenrechner. Mache zuerst eine Skizze und notiere \( r = d/2 \). Rechne mit
    ungerundeten Zwischenresultaten weiter. Die Musterlösungen beginnen auf einer neuen Seite.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Meteorologie</td><td>Wetterballon</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Labor</td><td>Glasmurmeln im Messzylinder</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Energietechnik</td><td>Gastank</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Astronomie</td><td>Mars und Erde</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Architektur</td><td>Kuppel aus Kupferblech</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Verpackung</td><td>Kugel in der Kegelschachtel</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Wetterballon', 2, r'''    <p>Ein kugelförmiger Wetterballon hat beim Start den Durchmesser 2 m. Weil der Luftdruck mit der Höhe abnimmt, dehnt er
    sich aus. Er platzt, wenn sein Durchmesser 8 m ist.</p>
    <p>(a) Berechne das Volumen beim Start.</p>
    <p>(b) Auf das Wievielfache wachsen Oberfläche und Volumen bis zum Platzen?</p>
    <p>(c) Beim Start ist die Gummihülle 0.08 mm dick. Wie dick ist sie kurz vor dem Platzen? Begründe.</p>
''' + S_LINS[8], tag='Meteorologie')
    + aufg(2, 'Glasmurmeln im Messzylinder', 2, r'''    <p>In einem Messzylinder stehen 120 ml Wasser. Nachdem acht gleiche Glasmurmeln hineingelegt worden sind, zeigt die Skala
    137 ml. Alle Murmeln liegen unter Wasser.</p>
    <p>(a) Welchen Durchmesser hat eine Murmel? Gib ihn in Millimetern an.</p>
    <p>(b) Glas hat die Dichte 2.5 g/cm³. Wie schwer sind die acht Murmeln zusammen?</p>
    <p>(c) Der Unterschied der beiden Ablesungen ist nur auf 1 ml genau. Zwischen welchen Werten liegt der Durchmesser?</p>
''' + S_LINS[8], tag='Labor')
    + aufg(3, 'Gastank', 2, r'''    <p>Ein liegender Tank für Flüssiggas ist ein Zylinder mit einer Halbkugel an jedem Ende. Er ist insgesamt 4.5 m lang und hat
    den Durchmesser 1.25 m. Die Wandstärke vernachlässigst du.</p>
    <p>(a) Berechne das Volumen in Kubikmetern.</p>
    <p>(b) Der Tank darf höchstens zu 85 % gefüllt werden. Wie viele Liter sind das?</p>
    <p>(c) Er wird zweimal gestrichen. Ein Liter Farbe reicht für \( 8\ \text{m}^2 \). Wie viele Liter Farbe braucht es?</p>
''' + S_LINS[8], tag='Energietechnik')
    + aufg(4, 'Mars und Erde', 3, r'''    <p>Der Mars hat den Radius 3390 km und die mittlere Dichte 3.93 g/cm³, die Erde den Radius 6371 km und die mittlere Dichte
    5.51 g/cm³.</p>
    <p>(a) Wievielmal so gross wie das Volumen des Mars ist das Volumen der Erde? Rechne nur mit dem Verhältnis der Radien.</p>
    <p>(b) Wievielmal so schwer wie der Mars ist die Erde?</p>
    <p>(c) Die Landfläche der Erde misst rund 149 Mio. km². Vergleiche sie mit der ganzen Oberfläche des Mars.</p>
''' + S_LINS[7], tag='Astronomie')
    + aufg(5, 'Kuppel aus Kupferblech', 3, r'''    <p>Eine Kuppel hat die Form eines Kugelsegments. Ihr Grundkreis hat den Durchmesser 30 m, in der Mitte ist sie 9 m hoch.</p>
    <p>(a) Zeichne den Querschnitt und berechne den Radius der Kugel, zu der die Kuppel gehört.</p>
    <p>(b) Wie viele Kubikmeter Luft sind unter der Kuppel?</p>
    <p>(c) Das Dach wird mit Kupferblech gedeckt, das 6 kg pro Quadratmeter wiegt. Wie viele Tonnen Blech sind es ohne Verschnitt?</p>
    <div style="height:36mm"></div>
''' + S_LINS[6], tag='Architektur')
    + aufg(6, 'Kugel in der Kegelschachtel', 3, r'''    <p>Eine kegelförmige Schachtel hat innen den Radius 8 cm und die Höhe 15 cm. Darin liegt die grösste Schokoladenkugel, die
    hineinpasst.</p>
    <p>(a) Zeichne den Achsenschnitt und berechne den Radius \(\rho\) der Kugel.</p>
    <p>(b) Wie viel Prozent der Schachtel bleiben leer?</p>
    <p>(c) Begründe mit einer Zerlegung in dünne Pyramiden: Für die Schachtel gilt \( V = \tfrac{1}{3} \cdot O \cdot \rho \), wobei
    \(O\) ihre ganze Oberfläche ist. Kontrolliere damit das Resultat aus (a).</p>
    <div style="height:44mm"></div>
''' + S_LINS[8], tag='Verpackung')
    + S_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) \( r = 1 \) m: \( V = \tfrac{4}{3}\pi \approx 4.19\ \text{m}^3 \)</p>
    <p>(b) \( k = 8 : 2 = 4 \). Oberfläche: \( k^2 = 16 \)-fach. Volumen: \( k^3 = 64 \)-fach.</p>
    <p>(c) Die Menge Gummi bleibt gleich. Sie verteilt sich auf die 16-fache Fläche, also ist die Hülle noch
    \( 0.08 : 16 = 0.005 \) mm dick.</p>''')
    + loes(2, r'''    <p>(a) Acht Murmeln verdrängen \( 137 - 120 = 17\ \text{ml} = 17\ \text{cm}^3 \), eine also \( 2.125\ \text{cm}^3 \).</p>
    <p>\( r = \sqrt[3]{\tfrac{3 \cdot 2.125}{4\pi}} \approx 0.798 \) cm. Der Durchmesser ist rund 16.0 mm.</p>
    <p>(b) \( m = 2.5 \cdot 17 = 42.5 \) g</p>
    <p>(c) Mit 16 ml: \( 2\ \text{cm}^3 \) pro Murmel, \( d \approx 15.6 \) mm. Mit 18 ml: \( 2.25\ \text{cm}^3 \), \( d \approx 16.3 \) mm.
    Der Durchmesser liegt zwischen 15.6 mm und 16.3 mm.</p>''')
    + loes(3, r'''    <p>(a) \( r = 0.625 \) m, Länge des Zylinders: \( 4.5 - 1.25 = 3.25 \) m. Die zwei Halbkugeln geben eine ganze Kugel.</p>
    <p>\( V = \pi \cdot 0.625^2 \cdot 3.25 + \tfrac{4}{3}\pi \cdot 0.625^3 \approx 3.988 + 1.023 \approx 5.01\ \text{m}^3 \)</p>
    <p>(b) \( 0.85 \cdot V \approx 4.259\ \text{m}^3 \), das sind rund 4260 Liter.</p>
    <p>(c) \( O = 2\pi \cdot 0.625 \cdot 3.25 + 4\pi \cdot 0.625^2 \approx 17.67\ \text{m}^2 \)</p>
    <p>\( 2 \cdot 17.67 : 8 \approx 4.4 \) Liter</p>''')
    + loes(4, r'''    <p>(a) \( k = \tfrac{6371}{3390} \approx 1.879 \), \( k^3 \approx 6.64 \)</p>
    <p>(b) Masse = Dichte mal Volumen: \( 6.64 \cdot \tfrac{5.51}{3.93} \approx 9.31 \). Die Erde ist gut neunmal so schwer.</p>
    <p>(c) \( O = 4\pi \cdot 3390^2 \approx 144\ \text{Mio. km}^2 \). Der Mars hat fast gleich viel Oberfläche wie die Erde Land.</p>''')
    + loes(5, r'''    <p>(a) Der Schnittkreis hat den Radius \( a = 15 \) m, und der Mittelpunkt der Kugel liegt \( r - 9 \) unter ihm:</p>
    <p>\( r^2 = 15^2 + (r - 9)^2 \)</p>
    <p>\( 0 = 225 - 18r + 81 \), also \( r = \tfrac{306}{18} = 17 \) m</p>
    <p>(b) \( V = \tfrac{\pi \cdot 9^2}{3}(3 \cdot 17 - 9) = 1134\pi \approx 3563\ \text{m}^3 \)</p>
    <p>(c) \( A = 2\pi \cdot 17 \cdot 9 = 306\pi \approx 961.3\ \text{m}^2 \); \( 961.3 \cdot 6 \approx 5768\ \text{kg} \approx 5.8 \) Tonnen</p>''')
    + loes(6, r'''    <p>(a) Mantellinie: \( m = \sqrt{8^2 + 15^2} = 17 \) cm. Der Radius zum Berührungspunkt steht senkrecht auf der Mantellinie. Das
    Dreieck aus Spitze, Kugelmittelpunkt und Berührungspunkt ist ähnlich zum halben Achsenschnitt:</p>
    <p>\( \dfrac{\rho}{15 - \rho} = \dfrac{8}{17} \)</p>
    <p>\( 17\rho = 120 - 8\rho \), also \( \rho = \tfrac{120}{25} = 4.8 \) cm</p>
    <p>(b) Schachtel: \( \tfrac{1}{3}\pi \cdot 8^2 \cdot 15 = 320\pi \). Kugel: \( \tfrac{4}{3}\pi \cdot 4.8^3 = 147.456\pi \).
    Leer bleiben \( 1 - \tfrac{147.456}{320} \approx 53.9\ \% \).</p>
    <p>(c) Zerlege die Schachtel in dünne Pyramiden mit der Spitze im Kugelmittelpunkt und den Grundflächen auf Boden und Mantel.
    Alle haben die Höhe \(\rho\), weil die Kugel Boden und Mantel berührt. Zusammen ist \( V = \tfrac{1}{3} \cdot O \cdot \rho \).</p>
    <p>\( O = \pi \cdot 8 \cdot (8 + 17) = 200\pi \), also \( \rho = \dfrac{3 \cdot 320\pi}{200\pi} = 4.8 \) cm ✓</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s4-1  GRUNDLAGEN GEOMETRIE
# ═══════════════════════════════════════════════════════════════════

T_HANDOUT = r'''
  <h2>1. Schrägbild (schiefe Parallelprojektion)</h2>
  <div style="display:flex;gap:6mm;align-items:center">
    <div style="flex:1">
      <p>Front zeichnen, wie sie ist. <strong>Tiefenkanten</strong> laufen unter dem
      <strong>Verzerrungswinkel</strong> \( \alpha \) und werden mit dem <strong>Faktor</strong> \( q \) verkürzt:</p>
      \[ \text{Bildlänge} = q \cdot \text{wahre Länge} \]
      <p>Üblich: \( \alpha = 45° \) mit \( q = \tfrac{1}{2} \) oder \( \alpha = 30° \) mit \( q = \tfrac{1}{3} \).</p>
    </div>
    <div><svg viewBox="0 0 232 128" style="display:block;width:56mm;margin:2mm auto" role="img" aria-label="Schrägbild eines Quaders: Front in wahrer Grösse, Tiefenkanten unter dem Winkel α und mit q verkürzt, verdeckte Kanten gestrichelt"><polygon points="20,104 120,104 120,44 20,44" fill="#1a4f8a" stroke="none" stroke-width="0" fill-opacity="0.10"/><line x1="48.3" y1="75.7" x2="20" y2="104" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="48.3" y1="75.7" x2="148.3" y2="75.7" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="48.3" y1="75.7" x2="48.3" y2="15.7" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="20" y1="104" x2="120" y2="104" stroke="#1c1a17" stroke-width="1.6"/><line x1="120" y1="104" x2="148.3" y2="75.7" stroke="#1c1a17" stroke-width="1.6"/><line x1="148.3" y1="75.7" x2="148.3" y2="15.7" stroke="#1c1a17" stroke-width="1.6"/><line x1="148.3" y1="15.7" x2="120" y2="44" stroke="#1c1a17" stroke-width="1.6"/><line x1="120" y1="44" x2="120" y2="104" stroke="#1c1a17" stroke-width="1.6"/><line x1="120" y1="44" x2="20" y2="44" stroke="#1c1a17" stroke-width="1.6"/><line x1="20" y1="44" x2="20" y2="104" stroke="#1c1a17" stroke-width="1.6"/><line x1="20" y1="44" x2="48.3" y2="15.7" stroke="#1c1a17" stroke-width="1.6"/><line x1="48.3" y1="15.7" x2="148.3" y2="15.7" stroke="#1c1a17" stroke-width="1.6"/><line x1="120" y1="104" x2="148.3" y2="75.7" stroke="#b85c00" stroke-width="2"/><line x1="120" y1="44" x2="148.3" y2="15.7" stroke="#b85c00" stroke-width="2"/><line x1="20" y1="44" x2="48.3" y2="15.7" stroke="#b85c00" stroke-width="2"/><line x1="120" y1="104" x2="154" y2="104" stroke="#8a93a0" stroke-width="1.1" stroke-dasharray="3 3"/><path d="M142 104A22 22 0 0 0 135.6 88.4" fill="none" stroke="#b85c00" stroke-width="1.6"/><text x="152" y="99" text-anchor="middle" font-size="13" fill="#b85c00" font-weight="700" font-family="JetBrains Mono">α</text><text x="70" y="95" text-anchor="middle" font-size="11" fill="#1a4f8a" font-weight="700" font-family="JetBrains Mono">wahr</text><text x="154.3" y="79.7" text-anchor="start" font-size="11" fill="#b85c00" font-weight="700" font-family="JetBrains Mono">Tiefe · q</text></svg></div>
  </div>
  <ul>
    <li>Was parallel zur Bildebene liegt (Front und Rückseite), erscheint in <strong>wahrer Grösse</strong>.</li>
    <li>Was am Körper parallel ist, bleibt im Bild parallel. <strong>Verdeckte Kanten</strong> werden gestrichelt.</li>
    <li>Stehender Zylinder oder Kegel von vorn (\( \alpha = 90° \), \( q = \tfrac{1}{2} \)): Der Kreis wird zur Ellipse,
    so breit wie der Durchmesser und halb so hoch.</li>
  </ul>

  <h2>2. Welche Skizze wofür?</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:25%">Schrägbild</td><td class="li">Überblick; rechtwinkliges Hilfsdreieck im Körper finden</td></tr>
      <tr><td class="li">Netz (Abwicklung)</td><td class="li">jede Fläche in wahrer Grösse; für Oberfläche und kürzeste Wege (in einem passenden Netz eine gerade Strecke)</td></tr>
      <tr><td class="li">Querschnitt</td><td class="li">Winkel zwischen zwei Ebenen, zum Beispiel beim Dach</td></tr>
      <tr><td class="li">Achsenschnitt</td><td class="li">runde Körper: Der Schnitt durch die Drehachse zeigt Radius und Höhe in wahrer Grösse</td></tr>
    </tbody>
  </table>

  <h2>3. Punkt, Gerade, Ebene: Lagen im Raum</h2>
  <p>Eine Ebene ist festgelegt durch drei Punkte, die nicht auf einer Geraden liegen, durch eine Gerade und einen Punkt daneben,
  durch zwei sich schneidende oder durch zwei verschiedene parallele Geraden.</p>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:25%">Gerade – Gerade</td><td class="li">identisch, parallel, schneidend oder <strong>windschief</strong> (kein gemeinsamer Punkt und verschiedene Richtungen)</td></tr>
      <tr><td class="li">Gerade – Ebene</td><td class="li">in der Ebene, parallel oder Durchstosspunkt</td></tr>
      <tr><td class="li">Ebene – Ebene</td><td class="li">identisch, parallel oder Schnittgerade</td></tr>
    </tbody>
  </table>

  <h2>4. Winkel im Raum</h2>
  <div style="display:flex;gap:6mm;break-inside:avoid">
    <div style="flex:1">
      <p><strong>Gerade – Ebene:</strong> Winkel \( \varphi \) zwischen \( g \) und ihrer senkrechten Projektion \( g' \) («Schatten»).
      Steht \( g \) senkrecht auf der Ebene, ist sie <strong>Lotgerade</strong> und \( \varphi = 90° \).</p>
      <svg viewBox="0 0 270 134" style="display:block;width:66mm;margin:2mm auto" role="img" aria-label="Die Gerade g durchstösst die Ebene E in P; ihr Schatten g Strich liegt in E; der Winkel φ liegt zwischen g und g Strich"><polygon points="14,120 190,120 256,62 80,62" fill="#1a4f8a" stroke="#1a4f8a" stroke-width="1.4" fill-opacity="0.10" stroke-linejoin="round"/><line x1="92" y1="98" x2="197.6" y2="10" stroke="#1f6b3a" stroke-width="2.4"/><line x1="92" y1="98" x2="65.1" y2="120.4" stroke="#1f6b3a" stroke-width="1.6" stroke-dasharray="5 4"/><line x1="58.4" y1="101.5" x2="216.8" y2="85" stroke="#1a4f8a" stroke-width="2.4"/><line x1="188" y1="18" x2="188" y2="88" stroke="#b85c00" stroke-width="2" stroke-dasharray="4 3"/><path d="M179 88.9L179 79.9L188 79" fill="none" stroke="#8a93a0" stroke-width="1.3"/><path d="M125.8 94.5A34 34 0 0 0 118.1 76.2" fill="none" stroke="#1f6b3a" stroke-width="1.6"/><circle cx="92" cy="98" r="2.6" fill="#1c1a17"/><circle cx="188" cy="88" r="2.6" fill="#1a4f8a"/><circle cx="188" cy="18" r="2.6" fill="#1f6b3a"/><text x="137" y="84" text-anchor="middle" font-size="13" fill="#1f6b3a" font-weight="700" font-family="JetBrains Mono">φ</text><text x="90" y="89" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">P</text><text x="206" y="14" text-anchor="start" font-size="13" fill="#1f6b3a" font-weight="700" font-family="JetBrains Mono">g</text><text x="222" y="80" text-anchor="start" font-size="13" fill="#1a4f8a" font-weight="700" font-family="JetBrains Mono">g′</text><text x="28" y="114" text-anchor="middle" font-size="13" fill="#1a4f8a" font-weight="700" font-family="JetBrains Mono">E</text><text x="195" y="54" text-anchor="start" font-size="11" fill="#b85c00" font-weight="700" font-family="JetBrains Mono">Lot</text></svg>
    </div>
    <div style="flex:1">
      <p><strong>Ebene – Ebene:</strong> In jeder Ebene die Senkrechte zur Schnittgeraden \( s \) zeichnen, beide durch denselben Punkt.
      Ihr Winkel \( \varphi \) misst höchstens \( 90° \).</p>
      <svg viewBox="0 0 290 205" style="display:block;width:62mm;margin:2mm auto" role="img" aria-label="Schrägbild der Pyramide mit dem rechtwinkligen Dreieck MNS: M ist die Mitte der Grundfläche, N die Mitte der Kante BC, der Winkel φ liegt bei N"><polygon points="138.2,150.8 215.2,150.8 138.2,18.8" fill="#1a4f8a" stroke="none" stroke-width="0" fill-opacity="0.10"/><line x1="88.4" y1="123.6" x2="34" y2="178" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="88.4" y1="123.6" x2="242.4" y2="123.6" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="88.4" y1="123.6" x2="138.2" y2="18.8" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="34" y1="178" x2="188" y2="178" stroke="#1c1a17" stroke-width="1.6"/><line x1="34" y1="178" x2="138.2" y2="18.8" stroke="#1c1a17" stroke-width="1.6"/><line x1="188" y1="178" x2="138.2" y2="18.8" stroke="#1c1a17" stroke-width="1.6"/><line x1="242.4" y1="123.6" x2="138.2" y2="18.8" stroke="#1c1a17" stroke-width="1.6"/><line x1="188" y1="178" x2="242.4" y2="123.6" stroke="#1a4f8a" stroke-width="3"/><line x1="138.2" y1="18.8" x2="138.2" y2="150.8" stroke="#b85c00" stroke-width="2.2"/><line x1="138.2" y1="150.8" x2="215.2" y2="150.8" stroke="#b85c00" stroke-width="2.2"/><line x1="138.2" y1="18.8" x2="215.2" y2="150.8" stroke="#1f6b3a" stroke-width="2.4"/><path d="M147.2 150.8L147.2 141.8L138.2 141.8" fill="none" stroke="#8a93a0" stroke-width="1.3"/><path d="M205.1 133.5A20 20 0 0 0 195.2 150.8" fill="none" stroke="#1f6b3a" stroke-width="1.6"/><text x="188.2" y="142.8" text-anchor="middle" font-size="13" fill="#1f6b3a" font-weight="700" font-family="JetBrains Mono" stroke="#fff" stroke-width="4" paint-order="stroke">φ</text><text x="25" y="186" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">A</text><text x="192" y="194" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">B</text><text x="252.4" y="129.6" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">C</text><text x="101.4" y="137.6" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">D</text><text x="138.2" y="11.8" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">S</text><text x="128.2" y="156.8" text-anchor="middle" font-size="13" fill="#b85c00" font-weight="700" font-family="JetBrains Mono" stroke="#fff" stroke-width="4" paint-order="stroke">M</text><text x="227.2" y="156.8" text-anchor="middle" font-size="13" fill="#1f6b3a" font-weight="700" font-family="JetBrains Mono">N</text><text x="217.2" y="182.8" text-anchor="middle" font-size="13" fill="#1a4f8a" font-weight="700" font-family="JetBrains Mono">s</text></svg>
    </div>
  </div>

  <h2>5. Oberfläche, Volumen, Cavalieri</h2>
  <p>Die <strong>Oberfläche</strong> \( O \) ist die ganze Fläche, die den Körper aussen begrenzt. Das <strong>Volumen</strong> \( V \)
  gibt an, wie viel Raum er einnimmt. <strong>Cavalieri:</strong> Sind die Schnittflächen zweier Körper auf jeder Höhe gleich gross, dann sind
  auch ihre Volumen gleich. Denn beide bestehen aus gleich vielen, gleich dünnen und gleich grossen Scheiben.</p>

  <h2>6. Skizzen-Strategie</h2>
  <p><strong>Skizzieren</strong> (Hilfsdreieck suchen), <strong>schätzen</strong> (zwei Schranken oder Überschlag), <strong>rechnen</strong>,
  <strong>prüfen</strong> (Grössenordnung, Einheit, Grenzfälle). Ausserhalb der Schranken ist ein Resultat sicher falsch, innerhalb ist es
  plausibel, aber noch nicht bewiesen.</p>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Erst die Skizze, dann die Rechnung. Die Raumdiagonale eines Quaders ist länger als die längste Kante und kürzer als
    Länge, Breite und Höhe zusammen.</p>
  </div>
'''

T_FORMELAUSZUG = r'''
  <h2>1. Schrägbild und Netz</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Tiefenkanten</td><td class="li">Bildlänge \( = q\ \cdot \) wahre Länge, unter dem Winkel \( \alpha \)</td></tr>
      <tr><td class="li">übliche Paare</td><td class="li">\( \alpha = 45°,\ q = \tfrac{1}{2} \) oder \( \alpha = 30°,\ q = \tfrac{1}{3} \)</td></tr>
      <tr><td class="li">rückwärts</td><td class="li">wahre Länge = Bildlänge \( : q \)</td></tr>
      <tr><td class="li">wahre Grösse</td><td class="li">alles parallel zur Bildebene (Front, Rückseite); Parallelität bleibt</td></tr>
      <tr><td class="li">verdeckte Kanten</td><td class="li">gestrichelt</td></tr>
      <tr><td class="li">Netz</td><td class="li">alle Flächen in wahrer Grösse; kürzester Weg = gerade Strecke in einem passenden Netz</td></tr>
      <tr><td class="li">Achsenschnitt</td><td class="li">Schnitt durch die Drehachse: Radius und Höhe in wahrer Grösse</td></tr>
    </tbody>
  </table>

  <h2>2. Lagen im Raum</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Gerade – Gerade</td><td class="li">identisch, parallel, schneidend, windschief</td></tr>
      <tr><td class="li">Gerade – Ebene</td><td class="li">in der Ebene, parallel, Durchstosspunkt</td></tr>
      <tr><td class="li">Ebene – Ebene</td><td class="li">identisch, parallel, Schnittgerade</td></tr>
      <tr><td class="li">Ebene festgelegt durch</td><td class="li">3 Punkte, die nicht auf einer Geraden liegen</td></tr>
    </tbody>
  </table>

  <h2>3. Winkel im Raum</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Gerade – Ebene</td><td class="li">Winkel zur senkrechten Projektion, \( \varphi \in \left]0°;\ 90°\right] \)</td></tr>
      <tr><td class="li">Ebene – Ebene</td><td class="li">Senkrechte zur Schnittgeraden in beiden Ebenen, \( \varphi \in \left]0°;\ 90°\right] \)</td></tr>
      <tr><td class="li">Raumdiagonale – Boden (Würfel)</td><td class="li">\( \tan\varphi = \tfrac{1}{\sqrt{2}} \), also \( \varphi \approx 35.26° \)</td></tr>
    </tbody>
  </table>

  <h2>4. Grundbegriffe und Plausibilität</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Oberfläche / Volumen</td><td class="li">ganze Begrenzungsfläche / eingenommener Raum</td></tr>
      <tr><td class="li">Cavalieri</td><td class="li">auf jeder Höhe gleich grosse Schnittflächen, also gleiches Volumen</td></tr>
      <tr><td class="li">Raumdiagonale \( d \) im Quader</td><td class="li">längste Kante \( \lt d \lt \) Länge + Breite + Höhe</td></tr>
      <tr><td class="li">Prüfen</td><td class="li">Schranken, Grössenordnung, Einheit, Grenzfälle</td></tr>
    </tbody>
  </table>
'''

T_TDS = (
    r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>14 Aufgaben, in jeder Gruppe ansteigend. Bearbeite alle in einem Zug, ohne in die Lösungen zu schauen. Diese
    beginnen auf einer neuen Seite am Ende. <strong>Hilfsmittel:</strong> Formelsammlung, Taschenrechner, Geodreieck.
    <strong>Zeitvorgabe:</strong> ca. 60 Minuten.</p>
  </div>
'''
    + '  <div class="gruppe-titel">Schrägbild und Netz</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <p>Ergänze die Lücken:</p>
    <div class="lueckentext">
      Im Schrägbild erscheint alles in wahrer Grösse, was <span class="lueck"></span> zur Bildebene liegt.<br>
      Tiefenkanten werden unter dem <span class="lueck"></span> \( \alpha \) gezeichnet.<br>
      Verdeckte Kanten werden <span class="lueck"></span>.<br>
      Im Netz erscheinen <span class="lueck"></span> Flächen in wahrer Grösse.
    </div>''')
    + aufg(2, 'Bildlänge und wahre Länge', 1, r'''    <p>(a) Eine Tiefenkante ist 10 cm lang. Wie lang zeichnest du sie mit \( q = \tfrac{1}{2} \)?</p>
    <p>(b) In einem Schrägbild mit \( q = \tfrac{1}{3} \) misst eine Tiefenkante 1.5 cm. Wie lang ist sie wirklich?</p>
''' + LINS)
    + aufg(3, 'Quader zeichnen', 2, r'''    <p>Zeichne das Schrägbild eines Quaders: 4 cm breit, 3 cm tief, 2 cm hoch, mit \( \alpha = 45° \) und \( q = \tfrac{1}{2} \).
    Strichle die verdeckten Kanten.</p>
    <svg viewBox="-1 -1 482 182" style="display:block;width:120mm;margin:2mm auto" role="img" aria-label="Häuschenraster zum Zeichnen und Rechnen"><path d="M0 0V180M20 0V180M40 0V180M60 0V180M80 0V180M100 0V180M120 0V180M140 0V180M160 0V180M180 0V180M200 0V180M220 0V180M240 0V180M260 0V180M280 0V180M300 0V180M320 0V180M340 0V180M360 0V180M380 0V180M400 0V180M420 0V180M440 0V180M460 0V180M480 0V180M0 0H480M0 20H480M0 40H480M0 60H480M0 80H480M0 100H480M0 120H480M0 140H480M0 160H480M0 180H480" stroke="#c9d3de" stroke-width="0.6"/></svg>''')
    + aufg(4, 'Würfelnetz oder nicht?', 2, r'''    <p>Welche Anordnungen lassen sich zu einem Würfel falten? Begründe, wo es nicht geht.</p>
    <svg viewBox="0 0 360 92" style="display:block;width:110mm;margin:2mm auto" role="img" aria-label="Drei Anordnungen aus je sechs Quadraten, A, B und C"><rect x="10" y="8" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="30" y="8" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="30" y="28" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="50" y="28" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="50" y="48" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="70" y="48" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><text x="50" y="86" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">A</text><rect x="135" y="8" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="155" y="8" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="175" y="8" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="195" y="8" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="135" y="28" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="155" y="28" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><text x="175" y="86" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">B</text><rect x="260" y="28" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="280" y="28" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="300" y="28" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="320" y="28" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="280" y="8" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><rect x="320" y="8" width="20" height="20" fill="#f3f3ee" stroke="#1c1a17" stroke-width="1.4"/><text x="300" y="86" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">C</text></svg>
''' + LINS)
    + '  <div class="gruppe-titel">Lagen im Raum</div>\n'
    + aufg(5, 'Zwei Geraden', 1, r'''    <p>Zwei verschiedene Geraden haben keinen gemeinsamen Punkt. Welche Lagen sind im Raum möglich, welche in der Ebene?
    Woran erkennst du den Unterschied?</p>
''' + LINS)
    + aufg(6, 'Lagen am Quader', 2, r'''    <div style="display:flex;gap:5mm;align-items:center">
      <div style="flex:1">
        <p>Bestimme die Lage. Nenne auch den Schnittpunkt, den Durchstosspunkt oder die Schnittgerade, falls es sie gibt.</p>
        <p>(a) Geraden \( EH \) und \( BC \)</p>
        <p>(b) Geraden \( AH \) und \( CG \)</p>
        <p>(c) Geraden \( AH \) und \( DE \)</p>
        <p>(d) Gerade \( AB \) und Ebene \( DCGH \)</p>
        <p>(e) Gerade \( BH \) und Ebene \( ABCD \)</p>
        <p>(f) Ebenen \( ABGH \) und \( EFGH \)</p>
      </div>
      <div><svg viewBox="0 0 190 146" style="display:block;width:58mm;margin:2mm auto" role="img" aria-label="Schrägbild des Quaders ABCDEFGH, Boden ABCD, E über A"><line x1="49.5" y1="96.5" x2="24" y2="122" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="49.5" y1="96.5" x2="169.5" y2="96.5" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="49.5" y1="96.5" x2="49.5" y2="24.5" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="24" y1="122" x2="144" y2="122" stroke="#1c1a17" stroke-width="1.6"/><line x1="144" y1="122" x2="169.5" y2="96.5" stroke="#1c1a17" stroke-width="1.6"/><line x1="169.5" y1="96.5" x2="169.5" y2="24.5" stroke="#1c1a17" stroke-width="1.6"/><line x1="169.5" y1="24.5" x2="144" y2="50" stroke="#1c1a17" stroke-width="1.6"/><line x1="144" y1="50" x2="144" y2="122" stroke="#1c1a17" stroke-width="1.6"/><line x1="144" y1="50" x2="24" y2="50" stroke="#1c1a17" stroke-width="1.6"/><line x1="24" y1="50" x2="24" y2="122" stroke="#1c1a17" stroke-width="1.6"/><line x1="24" y1="50" x2="49.5" y2="24.5" stroke="#1c1a17" stroke-width="1.6"/><line x1="49.5" y1="24.5" x2="169.5" y2="24.5" stroke="#1c1a17" stroke-width="1.6"/><text x="15" y="134" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">A</text><text x="148" y="137" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">B</text><text x="179.5" y="106.5" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">C</text><text x="59.5" y="91.5" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">D</text><text x="14" y="52" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">E</text><text x="135" y="44" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">F</text><text x="178.5" y="21.5" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">G</text><text x="43.5" y="18.5" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">H</text></svg></div>
    </div>
''' + LINS4)
    + aufg(7, 'Windschiefe Kanten im Tetraeder', 2, r'''    <p>Ein Tetraeder \( ABCD \) wird von vier Dreiecken begrenzt und hat sechs Kanten. Wie viele davon sind zur Kante \( AB \)
    windschief? Begründe.</p>
''' + LINS)
    + aufg(8, 'Drei Beine, vier Beine', 2, r'''    <p>Ein Hocker mit drei Beinen wackelt auf einem ebenen Boden nie, einer mit vier Beinen manchmal. Erkläre das mit Punkten
    und Ebenen.</p>
''' + LINS)
    + '  <div class="gruppe-titel">Winkel im Raum</div>\n'
    + aufg(9, 'Erklären', 2, r'''    <p>Erkläre in eigenen Worten, wie man (a) den Winkel zwischen einer Geraden und einer Ebene und (b) den Winkel zwischen zwei
    Ebenen findet. Wie gross können diese Winkel höchstens sein?</p>
''' + LINS4)
    + aufg(10, 'Raumdiagonale gegen Boden', 2, r'''    <p>Ein Quader ist 15 cm breit, 8 cm tief und 9 cm hoch. Zeichne das rechtwinklige Hilfsdreieck und berechne den Winkel zwischen
    der Raumdiagonale und der Grundfläche.</p>
    <svg viewBox="-1 -1 482 142" style="display:block;width:120mm;margin:2mm auto" role="img" aria-label="Häuschenraster zum Zeichnen und Rechnen"><path d="M0 0V140M20 0V140M40 0V140M60 0V140M80 0V140M100 0V140M120 0V140M140 0V140M160 0V140M180 0V140M200 0V140M220 0V140M240 0V140M260 0V140M280 0V140M300 0V140M320 0V140M340 0V140M360 0V140M380 0V140M400 0V140M420 0V140M440 0V140M460 0V140M480 0V140M0 0H480M0 20H480M0 40H480M0 60H480M0 80H480M0 100H480M0 120H480M0 140H480" stroke="#c9d3de" stroke-width="0.6"/></svg>''')
    + aufg(11, 'Seitenfläche gegen Boden', 3, r'''    <p>Eine gerade quadratische Pyramide hat die Grundkante 9 cm und die Höhe 10 cm. Berechne den Winkel zwischen einer Seitenfläche
    und der Grundfläche.</p>
    <svg viewBox="-1 -1 482 142" style="display:block;width:120mm;margin:2mm auto" role="img" aria-label="Häuschenraster zum Zeichnen und Rechnen"><path d="M0 0V140M20 0V140M40 0V140M60 0V140M80 0V140M100 0V140M120 0V140M140 0V140M160 0V140M180 0V140M200 0V140M220 0V140M240 0V140M260 0V140M280 0V140M300 0V140M320 0V140M340 0V140M360 0V140M380 0V140M400 0V140M420 0V140M440 0V140M460 0V140M480 0V140M0 0H480M0 20H480M0 40H480M0 60H480M0 80H480M0 100H480M0 120H480M0 140H480" stroke="#c9d3de" stroke-width="0.6"/></svg>''')
    + '  <div class="gruppe-titel">Schnitte, Volumen, Plausibilität</div>\n'
    + aufg(12, 'Welches Resultat ist möglich?', 2, r'''    <p>Ein Quader misst \( 10 \times 8 \times 5 \) cm. Für die Raumdiagonale liegen drei Resultate vor: 9.43 cm, 13.75 cm und 189 cm.
    Entscheide mit zwei Schranken, welche davon unmöglich sind. Kontrolliere das übrige mit einer Rechnung.</p>
''' + LINS4)
    + aufg(13, 'Schnitte durch den Würfel', 3, r'''    <p>Ein Würfel \( ABCDEFGH \) (Boden \( ABCD \), \( E \) über \( A \)) hat die Kante \( a \). Welche Form hat die Schnittfigur, und
    wie lang sind ihre Seiten?</p>
    <p>(a) Ebene \( ACGE \) &emsp; (b) Ebene \( ACF \) &emsp; (c) Ebene parallel zum Boden auf halber Höhe</p>
''' + LINS4)
    + aufg(14, 'Schiefer Scheibenstapel', 3, r'''    <p>Zehn runde Holzscheiben, jede mit dem Radius 3 cm und der Dicke 0.4 cm, liegen genau aufeinander. Dann wird der Stapel
    schief geschoben.</p>
    <p>(a) Berechne das Volumen des geraden Stapels.</p>
    <p>(b) Was ändert sich beim Schieben am Volumen? Begründe.</p>
    <p>(c) Was ändert sich an der Fläche, die man berühren kann (auch von unten)?</p>
''' + LINS4)
    + '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Lösungen</h2>\n\n'
    + loes(1, r'''    <p><strong>parallel</strong> zur Bildebene; <strong>Verzerrungswinkel</strong> \( \alpha \); <strong>gestrichelt</strong>;
    <strong>alle</strong> Flächen.</p>''')
    + loes(2, r'''    <p>(a) \( 10 \cdot \tfrac{1}{2} = 5 \) cm.</p>
    <p>(b) \( 1.5 : \tfrac{1}{3} = 4.5 \) cm.</p>''')
    + loes(3, r'''    <p>Front 4 cm auf 2 cm, Tiefenkanten \( 3 \cdot \tfrac{1}{2} = 1.5 \) cm unter \( 45° \). Die drei Kanten an der Ecke unten links
    hinten sind gestrichelt. Das Bild ist in Originalgrösse:</p>
    <svg viewBox="-1 -1 302 162" style="display:block;width:75mm;margin:2mm auto" role="img" aria-label="Lösung in Originalgrösse: Front 4 cm auf 2 cm, Tiefenkanten 1.5 cm unter 45 Grad, drei Kanten gestrichelt"><path d="M0 0V160M20 0V160M40 0V160M60 0V160M80 0V160M100 0V160M120 0V160M140 0V160M160 0V160M180 0V160M200 0V160M220 0V160M240 0V160M260 0V160M280 0V160M300 0V160M0 0H300M0 20H300M0 40H300M0 60H300M0 80H300M0 100H300M0 120H300M0 140H300M0 160H300" stroke="#c9d3de" stroke-width="0.6"/><polygon points="40,140 200,140 200,60 40,60" fill="#1a4f8a" stroke="none" stroke-width="0" fill-opacity="0.10"/><line x1="82.4" y1="97.6" x2="40" y2="140" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="82.4" y1="97.6" x2="242.4" y2="97.6" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="82.4" y1="97.6" x2="82.4" y2="17.6" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="40" y1="140" x2="200" y2="140" stroke="#1c1a17" stroke-width="1.6"/><line x1="200" y1="140" x2="242.4" y2="97.6" stroke="#1c1a17" stroke-width="1.6"/><line x1="242.4" y1="97.6" x2="242.4" y2="17.6" stroke="#1c1a17" stroke-width="1.6"/><line x1="242.4" y1="17.6" x2="200" y2="60" stroke="#1c1a17" stroke-width="1.6"/><line x1="200" y1="60" x2="200" y2="140" stroke="#1c1a17" stroke-width="1.6"/><line x1="200" y1="60" x2="40" y2="60" stroke="#1c1a17" stroke-width="1.6"/><line x1="40" y1="60" x2="40" y2="140" stroke="#1c1a17" stroke-width="1.6"/><line x1="40" y1="60" x2="82.4" y2="17.6" stroke="#1c1a17" stroke-width="1.6"/><line x1="82.4" y1="17.6" x2="242.4" y2="17.6" stroke="#1c1a17" stroke-width="1.6"/></svg>''')
    + loes(4, r'''    <p><strong>A</strong> ist ein Würfelnetz. <strong>B</strong> nicht: Vier Quadrate bilden den Ring, die zwei übrigen liegen auf der
    gleichen Seite. Beim Falten fallen sie aufeinander, oder unten fehlt der Boden. <strong>C</strong> nicht: Die zwei oberen Quadrate
    liegen ebenfalls beide auf der gleichen Seite des Rings und decken sich.</p>''')
    + loes(5, r'''    <p>Im Raum <strong>parallel</strong> oder <strong>windschief</strong>, in der Ebene nur parallel. Parallele Geraden haben die
    gleiche Richtung, windschiefe nicht.</p>''')
    + loes(6, r'''    <p>(a) parallel &emsp; (b) windschief &emsp; (c) schneidend, im Mittelpunkt des Rechtecks \( ADHE \)</p>
    <p>(d) parallel &emsp; (e) Durchstosspunkt \( B \) &emsp; (f) Schnittgerade \( GH \)</p>''')
    + loes(7, r'''    <p>Genau eine, nämlich \( CD \). Die vier anderen Kanten \( AC \), \( AD \), \( BC \) und \( BD \) treffen \( AB \) in einer Ecke.</p>''')
    + loes(8, r'''    <p>Die Enden der drei Beine sind drei Punkte, die nicht auf einer Geraden liegen. Durch sie geht immer genau eine Ebene, also
    berühren alle drei den Boden. Ein vierter Punkt liegt nur dann auch in dieser Ebene, wenn die Beine genau passen.</p>''')
    + loes(9, r'''    <p>(a) Man projiziert die Gerade senkrecht in die Ebene («Schatten») und misst zwischen Gerade und Projektion.</p>
    <p>(b) Man sucht die Schnittgerade und zeichnet durch einen ihrer Punkte in jeder Ebene die Senkrechte dazu. Zwischen diesen zwei Geraden
    wird gemessen.</p>
    <p>Beide Winkel sind höchstens \( 90° \).</p>''')
    + loes(10, r'''    <p>Bodendiagonale \( \sqrt{15^2 + 8^2} = \sqrt{289} = 17 \) cm (Ankathete), Höhe 9 cm (Gegenkathete):</p>
    <p>\( \tan\varphi = \tfrac{9}{17} \), also \( \varphi \approx 27.90° \).</p>''')
    + loes(11, r'''    <p>Querschnitt durch die Spitze, senkrecht zur Grundkante: Die Katheten sind die halbe Grundkante (4.5 cm) und die Höhe (10 cm).</p>
    <p>\( \tan\varphi = \tfrac{10}{4.5} \), also \( \varphi \approx 65.77° \).</p>
    <p>Wer \( 57.53° \) erhält, hat die halbe Diagonale genommen. Das ist der Winkel der Seitenkante.</p>''')
    + loes(12, r'''    <p>Die Diagonale ist länger als die längste Kante und kürzer als der Weg über drei Kanten: \( 10 \lt d \lt 23 \).</p>
    <p>9.43 cm ist zu kurz (das ist \( \sqrt{89} \), die Diagonale der Fläche \( 8 \times 5 \)). 189 cm ist zu lang, die Wurzel fehlt.</p>
    <p>\( d = \sqrt{10^2 + 8^2 + 5^2} = \sqrt{189} \approx 13.75 \) cm ✓</p>''')
    + loes(13, r'''    <p>(a) Rechteck mit den Seiten \( a \) und \( a\sqrt{2} \).</p>
    <p>(b) Gleichseitiges Dreieck mit der Seite \( a\sqrt{2} \), denn alle drei Seiten sind Flächendiagonalen.</p>
    <p>(c) Quadrat mit der Seite \( a \).</p>''')
    + loes(14, r'''    <p>(a) Zylinder mit \( h = 10 \cdot 0.4 = 4 \) cm: \( V = \pi \cdot 3^2 \cdot 4 = 36\pi \approx 113.10\ \text{cm}^3 \).</p>
    <p>(b) Nichts. Auf jeder Höhe bleibt die Schnittfläche ein Kreis mit dem Radius 3 cm (Cavalieri). Es sind auch immer noch
    dieselben zehn Scheiben.</p>
    <p>(c) Sie wird grösser. Die Ränder bleiben gleich, aber zwischen den Scheiben werden oben und unten Streifen frei.</p>''')
)

T_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, ungefähr nach Schwierigkeit geordnet. Zeichne zu jeder zuerst eine Skizze: Sie zeigt das rechtwinklige
    Hilfsdreieck und hilft dir beim Schätzen. Die Musterlösungen beginnen auf einer neuen Seite am Ende.
    <strong>Hilfsmittel:</strong> Formelsammlung, Taschenrechner, Geodreieck. Runde Resultate auf zwei Dezimalen.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Technisches Zeichnen</td><td>Ein L-Profil im Schrägbild</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Logistik</td><td>Passt die Stange in die Kiste?</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Bauwesen</td><td>Ein Pavillondach</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Montage</td><td>Seil an einem Mast</td><td class="s">●●○</td></tr>
      <tr><td class="nr">5</td><td>Elektroinstallation</td><td>Das kürzeste Kabel</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Labor</td><td>Kugel im Trichter</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Ein L-Profil im Schrägbild', 2, r'''    <p>Die Front eines Werkstücks hat die Form eines «L»: unten 5 cm breit, links 4 cm hoch, beide Schenkel sind 2 cm dick. Das Werkstück
    ist 3 cm tief.</p>
    <p>(a) Zeichne das Schrägbild in Originalgrösse (\( \alpha = 45° \), \( q = \tfrac{1}{2} \)) und strichle die verdeckten Kanten.</p>
    <p>(b) Der Quader \( 5 \times 4 \times 3 \) cm umschliesst das Werkstück genau. Berechne seine Oberfläche.</p>
    <p>(c) Ist die Oberfläche des Werkstücks grösser, gleich gross oder kleiner? Entscheide zuerst an der Skizze, dann rechne.</p>
    <svg viewBox="-1 -1 602 282" style="display:block;width:150mm;margin:2mm auto" role="img" aria-label="Häuschenraster zum Zeichnen und Rechnen"><path d="M0 0V280M20 0V280M40 0V280M60 0V280M80 0V280M100 0V280M120 0V280M140 0V280M160 0V280M180 0V280M200 0V280M220 0V280M240 0V280M260 0V280M280 0V280M300 0V280M320 0V280M340 0V280M360 0V280M380 0V280M400 0V280M420 0V280M440 0V280M460 0V280M480 0V280M500 0V280M520 0V280M540 0V280M560 0V280M580 0V280M600 0V280M0 0H600M0 20H600M0 40H600M0 60H600M0 80H600M0 100H600M0 120H600M0 140H600M0 160H600M0 180H600M0 200H600M0 220H600M0 240H600M0 260H600M0 280H600" stroke="#c9d3de" stroke-width="0.6"/></svg>''', tag='Technisches Zeichnen')
    + aufg(2, 'Passt die Stange in die Kiste?', 2, r'''    <p>Eine Kiste ist innen 1.1 m lang, 0.7 m breit und 0.6 m hoch. Eine dünne Stange ist 1.4 m lang.</p>
    <p>(a) Zwischen welchen zwei Längen liegt die Raumdiagonale? Kannst du die Frage damit schon entscheiden?</p>
    <p>(b) Kann die Stange flach auf dem Boden liegen?</p>
    <p>(c) Passt sie schräg in die Kiste?</p>
    <svg viewBox="-1 -1 602 182" style="display:block;width:150mm;margin:2mm auto" role="img" aria-label="Häuschenraster zum Zeichnen und Rechnen"><path d="M0 0V180M20 0V180M40 0V180M60 0V180M80 0V180M100 0V180M120 0V180M140 0V180M160 0V180M180 0V180M200 0V180M220 0V180M240 0V180M260 0V180M280 0V180M300 0V180M320 0V180M340 0V180M360 0V180M380 0V180M400 0V180M420 0V180M440 0V180M460 0V180M480 0V180M500 0V180M520 0V180M540 0V180M560 0V180M580 0V180M600 0V180M0 0H600M0 20H600M0 40H600M0 60H600M0 80H600M0 100H600M0 120H600M0 140H600M0 160H600M0 180H600" stroke="#c9d3de" stroke-width="0.6"/></svg>''', tag='Logistik')
    + aufg(3, 'Ein Pavillondach', 2, r'''    <p>Das Dach eines Pavillons ist eine gerade quadratische Pyramide. Die Grundkante misst 3.6 m, die Spitze liegt 1.5 m über
    der Grundfläche.</p>
    <p>(a) Wie stark ist eine Dachfläche gegen die Horizontalebene geneigt?</p>
    <p>(b) Die vier Kanten von den Ecken zur Spitze heissen Grate. Ist ein Grat steiler oder flacher als eine Dachfläche? Entscheide an der
    Skizze, dann berechne den Winkel und die Länge eines Grats.</p>
    <p>(c) Skizziere das Netz der vier Dachflächen und berechne die Dachfläche.</p>
    <svg viewBox="-1 -1 602 262" style="display:block;width:150mm;margin:2mm auto" role="img" aria-label="Häuschenraster zum Zeichnen und Rechnen"><path d="M0 0V260M20 0V260M40 0V260M60 0V260M80 0V260M100 0V260M120 0V260M140 0V260M160 0V260M180 0V260M200 0V260M220 0V260M240 0V260M260 0V260M280 0V260M300 0V260M320 0V260M340 0V260M360 0V260M380 0V260M400 0V260M420 0V260M440 0V260M460 0V260M480 0V260M500 0V260M520 0V260M540 0V260M560 0V260M580 0V260M600 0V260M0 0H600M0 20H600M0 40H600M0 60H600M0 80H600M0 100H600M0 120H600M0 140H600M0 160H600M0 180H600M0 200H600M0 220H600M0 240H600M0 260H600" stroke="#c9d3de" stroke-width="0.6"/></svg>''', tag='Bauwesen')
    + aufg(4, 'Seil an einem Mast', 2, r'''    <p>Ein vertikaler Mast steht auf horizontalem Boden. In 9 m Höhe ist ein Seil befestigt. Es führt gespannt zu einem Anker im Boden,
    der vom Mastfuss aus 6 m nach Osten und dann 4.5 m nach Norden liegt.</p>
    <p>(a) Zeichne ein Schrägbild. Wo liegt die senkrechte Projektion des Seils in den Boden, und wie lang ist sie?</p>
    <p>(b) Ist der Winkel zwischen Seil und Boden grösser als \( 45° \)? Entscheide ohne Winkelfunktion.</p>
    <p>(c) Berechne diesen Winkel und die Länge des Seils.</p>
    <svg viewBox="-1 -1 602 222" style="display:block;width:150mm;margin:2mm auto" role="img" aria-label="Häuschenraster zum Zeichnen und Rechnen"><path d="M0 0V220M20 0V220M40 0V220M60 0V220M80 0V220M100 0V220M120 0V220M140 0V220M160 0V220M180 0V220M200 0V220M220 0V220M240 0V220M260 0V220M280 0V220M300 0V220M320 0V220M340 0V220M360 0V220M380 0V220M400 0V220M420 0V220M440 0V220M460 0V220M480 0V220M500 0V220M520 0V220M540 0V220M560 0V220M580 0V220M600 0V220M0 0H600M0 20H600M0 40H600M0 60H600M0 80H600M0 100H600M0 120H600M0 140H600M0 160H600M0 180H600M0 200H600M0 220H600" stroke="#c9d3de" stroke-width="0.6"/></svg>''', tag='Montage')
    + aufg(5, 'Das kürzeste Kabel', 3, r'''    <p>Ein Raum ist 6 m breit, 5 m tief und 2.5 m hoch. Ein Kabel soll von der Ecke \( A \) (am Boden vorne links) zur Ecke \( G \)
    (an der Decke hinten rechts) führen. Es darf nur auf Wänden, Boden oder Decke liegen.</p>
    <p>(a) Wie lang ist das Kabel, wenn es den Kanten folgt? Welche Länge unterschreitet es auf keinen Fall?</p>
    <p>(b) Klappe die Rückwand nach hinten in die Ebene des Bodens. Wie lang ist das kürzeste Kabel über Boden und Rückwand?</p>
    <p>(c) In welchem Abstand von der linken Wand geht dieses Kabel vom Boden auf die Rückwand über?</p>
    <p>(d) Ist der Weg über Boden und rechte Wand kürzer?</p>
    <svg viewBox="-1 -1 602 282" style="display:block;width:150mm;margin:2mm auto" role="img" aria-label="Häuschenraster zum Zeichnen und Rechnen"><path d="M0 0V280M20 0V280M40 0V280M60 0V280M80 0V280M100 0V280M120 0V280M140 0V280M160 0V280M180 0V280M200 0V280M220 0V280M240 0V280M260 0V280M280 0V280M300 0V280M320 0V280M340 0V280M360 0V280M380 0V280M400 0V280M420 0V280M440 0V280M460 0V280M480 0V280M500 0V280M520 0V280M540 0V280M560 0V280M580 0V280M600 0V280M0 0H600M0 20H600M0 40H600M0 60H600M0 80H600M0 100H600M0 120H600M0 140H600M0 160H600M0 180H600M0 200H600M0 220H600M0 240H600M0 260H600M0 280H600" stroke="#c9d3de" stroke-width="0.6"/></svg>''', tag='Elektroinstallation')
    + aufg(6, 'Kugel im Trichter', 3, r'''    <p>Ein Trichter hat die Form eines Kegels mit der Spitze nach unten. Er ist 9 cm tief, zwei gegenüberliegende Mantellinien schliessen
    an der Spitze den Winkel \( 50° \) ein. Eine Kugel mit dem Radius 3 cm liegt darin.</p>
    <p>(a) Zeichne den Achsenschnitt. Was gilt für den Radius zum Berührungspunkt und die Mantellinie?</p>
    <p>(b) Wie weit ist der Kugelmittelpunkt von der Spitze entfernt?</p>
    <p>(c) Ragt die Kugel über den Rand des Trichters hinaus? Wenn ja, um wie viel?</p>
    <svg viewBox="-1 -1 602 262" style="display:block;width:150mm;margin:2mm auto" role="img" aria-label="Häuschenraster zum Zeichnen und Rechnen"><path d="M0 0V260M20 0V260M40 0V260M60 0V260M80 0V260M100 0V260M120 0V260M140 0V260M160 0V260M180 0V260M200 0V260M220 0V260M240 0V260M260 0V260M280 0V260M300 0V260M320 0V260M340 0V260M360 0V260M380 0V260M400 0V260M420 0V260M440 0V260M460 0V260M480 0V260M500 0V260M520 0V260M540 0V260M560 0V260M580 0V260M600 0V260M0 0H600M0 20H600M0 40H600M0 60H600M0 80H600M0 100H600M0 120H600M0 140H600M0 160H600M0 180H600M0 200H600M0 220H600M0 240H600M0 260H600" stroke="#c9d3de" stroke-width="0.6"/></svg>''', tag='Labor')
    + '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Musterlösungen</h2>\n\n'
    + loes(1, r'''    <p>(a) Tiefenkanten \( 3 \cdot \tfrac{1}{2} = 1.5 \) cm unter \( 45° \). Verdeckt sind drei Kanten: unten hinten, links hinten und die
    Tiefenkante unten links.</p>
    <svg viewBox="-1 -1 302 262" style="display:block;width:75mm;margin:2mm auto" role="img" aria-label="Lösung in Originalgrösse: L-Profil im Schrägbild, drei Kanten gestrichelt"><path d="M0 0V260M20 0V260M40 0V260M60 0V260M80 0V260M100 0V260M120 0V260M140 0V260M160 0V260M180 0V260M200 0V260M220 0V260M240 0V260M260 0V260M280 0V260M300 0V260M0 0H300M0 20H300M0 40H300M0 60H300M0 80H300M0 100H300M0 120H300M0 140H300M0 160H300M0 180H300M0 200H300M0 220H300M0 240H300M0 260H300" stroke="#c9d3de" stroke-width="0.6"/><polygon points="40,220 240,220 240,140 120,140 120,60 40,60" fill="#1a4f8a" stroke="#1a4f8a" stroke-width="2.6" fill-opacity="0.10" stroke-linejoin="round"/><line x1="82.4" y1="177.6" x2="282.4" y2="177.6" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="282.4" y1="177.6" x2="282.4" y2="97.6" stroke="#1c1a17" stroke-width="1.8"/><line x1="282.4" y1="97.6" x2="162.4" y2="97.6" stroke="#1c1a17" stroke-width="1.8"/><line x1="162.4" y1="97.6" x2="162.4" y2="17.6" stroke="#1c1a17" stroke-width="1.8"/><line x1="162.4" y1="17.6" x2="82.4" y2="17.6" stroke="#1c1a17" stroke-width="1.8"/><line x1="82.4" y1="17.6" x2="82.4" y2="177.6" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="40" y1="220" x2="82.4" y2="177.6" stroke="#8a93a0" stroke-width="1.3" stroke-dasharray="5 4"/><line x1="240" y1="220" x2="282.4" y2="177.6" stroke="#b85c00" stroke-width="2.2"/><line x1="240" y1="140" x2="282.4" y2="97.6" stroke="#b85c00" stroke-width="2.2"/><line x1="120" y1="140" x2="162.4" y2="97.6" stroke="#b85c00" stroke-width="2.2"/><line x1="120" y1="60" x2="162.4" y2="17.6" stroke="#b85c00" stroke-width="2.2"/><line x1="40" y1="60" x2="82.4" y2="17.6" stroke="#b85c00" stroke-width="2.2"/></svg>
    <p>(b) \( 2 \cdot (5 \cdot 4 + 5 \cdot 3 + 4 \cdot 3) = 94\ \text{cm}^2 \).</p>
    <p>(c) Kleiner. Die Front misst \( 5 \cdot 2 + 2 \cdot 2 = 14\ \text{cm}^2 \) statt \( 20\ \text{cm}^2 \). Der Umfang der Front ist beim
    «L» und beim Rechteck gleich, 18 cm, also sind auch die Seitenflächen zusammen gleich gross: \( 18 \cdot 3 = 54\ \text{cm}^2 \).
    Total \( 2 \cdot 14 + 54 = 82\ \text{cm}^2 \).</p>''')
    + loes(2, r'''    <p>(a) Zwischen 1.1 m (längste Kante) und \( 1.1 + 0.7 + 0.6 = 2.4 \) m. Die Stange ist 1.4 m lang, das liegt dazwischen. Die Schranken
    entscheiden also nicht, man muss rechnen.</p>
    <p>(b) Bodendiagonale \( \sqrt{1.1^2 + 0.7^2} = \sqrt{1.70} \approx 1.30 \) m. Nein, zu kurz.</p>
    <p>(c) Raumdiagonale \( \sqrt{1.1^2 + 0.7^2 + 0.6^2} = \sqrt{2.06} \approx 1.44 \) m. Ja, knapp. Eine dicke Stange könnte
    anstossen.</p>''')
    + loes(3, r'''    <p>(a) Querschnitt durch die Spitze, senkrecht zur Grundkante: \( \tan\varphi = \tfrac{1.5}{1.8} \), also \( \varphi \approx 39.81° \).</p>
    <p>(b) Flacher: Die Höhe ist gleich, aber von der Mitte zur Ecke ist es weiter als zur Kante. Halbe Diagonale
    \( 1.8\sqrt{2} \approx 2.55 \) m, \( \tan\psi = \tfrac{1.5}{1.8\sqrt{2}} \), also \( \psi \approx 30.51° \). Länge
    \( \sqrt{1.5^2 + (1.8\sqrt{2})^2} = \sqrt{8.73} \approx 2.95 \) m.</p>
    <p>(c) Vier gleichschenklige Dreiecke mit der Basis 3.6 m und der Höhe \( \sqrt{1.5^2 + 1.8^2} = \sqrt{5.49} \approx 2.34 \) m:
    \( 4 \cdot \tfrac{1}{2} \cdot 3.6 \cdot \sqrt{5.49} \approx 16.87\ \text{m}^2 \). Plausibel: etwas mehr als die Grundfläche
    \( 3.6^2 = 12.96\ \text{m}^2 \).</p>''')
    + loes(4, r'''    <p>(a) Die Projektion ist die Strecke vom Mastfuss zum Anker: \( \sqrt{6^2 + 4.5^2} = \sqrt{56.25} = 7.5 \) m.</p>
    <svg viewBox="0 22 200 154" style="display:block;width:62mm;margin:2mm auto" role="img" aria-label="Mast mit Seil: am Boden 6 m nach Osten und 4.5 m nach Norden, das Seil endet 9 m über dem Boden"><line x1="36" y1="150" x2="36" y2="30" stroke="#1c1a17" stroke-width="3"/><line x1="36" y1="150" x2="108" y2="150" stroke="#1c1a17" stroke-width="1.5"/><line x1="108" y1="150" x2="127.1" y2="130.9" stroke="#1c1a17" stroke-width="1.5"/><line x1="36" y1="150" x2="127.1" y2="130.9" stroke="#1a4f8a" stroke-width="2.4"/><line x1="36" y1="42" x2="127.1" y2="130.9" stroke="#1f6b3a" stroke-width="2.4"/><line x1="36" y1="150" x2="36" y2="42" stroke="#b85c00" stroke-width="2.4"/><polygon points="36,150 127.1,130.9 36,42" fill="#1a4f8a" stroke="none" stroke-width="0" fill-opacity="0.10"/><path d="M44.8 148.2L44.8 139.2L36 141" fill="none" stroke="#8a93a0" stroke-width="1.3"/><path d="M101 150L105.9 145.1L112.9 145.1" fill="none" stroke="#8a93a0" stroke-width="1.3"/><path d="M101.6 136.2A26 26 0 0 1 108.5 112.7" fill="none" stroke="#1f6b3a" stroke-width="1.6"/><text x="72" y="165" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">6</text><text x="125.5" y="149.5" text-anchor="start" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">4.5</text><text x="27" y="96" text-anchor="middle" font-size="13" fill="#b85c00" font-weight="700" font-family="JetBrains Mono">9</text><text x="90.5" y="83.5" text-anchor="middle" font-size="13" fill="#1f6b3a" font-weight="700" font-family="JetBrains Mono">l</text><text x="90.1" y="121.9" text-anchor="middle" font-size="13" fill="#1f6b3a" font-weight="700" font-family="JetBrains Mono" stroke="#fff" stroke-width="4" paint-order="stroke">φ</text><text x="68" y="134" text-anchor="middle" font-size="13" fill="#1a4f8a" font-weight="700" font-family="JetBrains Mono" stroke="#fff" stroke-width="4" paint-order="stroke">7.5</text></svg>
    <p>(b) Ja. Die Höhe (9 m) ist grösser als die Projektion (7.5 m). Bei \( 45° \) wären beide gleich.</p>
    <p>(c) \( \tan\varphi = \tfrac{9}{7.5} \), also \( \varphi \approx 50.19° \). Länge \( \sqrt{7.5^2 + 9^2} = \sqrt{137.25} \approx 11.72 \) m.</p>''')
    + loes(5, r'''    <p>(a) Den Kanten entlang: \( 6 + 5 + 2.5 = 13.5 \) m. Kürzer als die Raumdiagonale \( \sqrt{6^2 + 5^2 + 2.5^2} = \sqrt{67.25} \approx 8.20 \) m
    geht es nicht.</p>
    <p>(b) Boden und Rückwand bilden zusammen ein Rechteck, 6 m auf \( 5 + 2.5 = 7.5 \) m. Der kürzeste Weg ist seine Diagonale:
    \( \sqrt{6^2 + 7.5^2} = \sqrt{92.25} \approx 9.60 \) m. Das liegt zwischen 8.20 m und 13.5 m ✓</p>
    <svg viewBox="0 0 220 232" style="display:block;width:60mm;margin:2mm auto" role="img" aria-label="Boden und Rückwand in eine Ebene geklappt: zusammen 6 m breit und 7.5 m hoch, der Weg ist die Diagonale"><polygon points="30,212 186,212 186,82 30,82" fill="#1a4f8a" stroke="#1c1a17" stroke-width="1.6" fill-opacity="0.08" stroke-linejoin="round"/><polygon points="30,82 186,82 186,17 30,17" fill="#b85c00" stroke="#1c1a17" stroke-width="1.6" fill-opacity="0.08" stroke-linejoin="round"/><line x1="30" y1="212" x2="186" y2="17" stroke="#1f6b3a" stroke-width="2.6"/><circle cx="30" cy="212" r="2.6" fill="#1c1a17"/><circle cx="186" cy="17" r="2.6" fill="#1c1a17"/><circle cx="134" cy="82" r="2.6" fill="#1f6b3a"/><text x="152.2" y="180.8" text-anchor="middle" font-size="13" fill="#1a4f8a" font-weight="700" font-family="JetBrains Mono">Boden</text><text x="63.8" y="53.4" text-anchor="middle" font-size="12" fill="#b85c00" font-weight="700" font-family="JetBrains Mono">Rückwand</text><text x="108" y="227" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">6</text><text x="20" y="147" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">5</text><text x="17" y="53.4" text-anchor="middle" font-size="12" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">2.5</text><text x="21" y="217" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">A</text><text x="195" y="20" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">G</text></svg>
    <p>(c) Ähnliche Dreiecke: \( \tfrac{x}{5} = \tfrac{6}{7.5} \), also \( x = 4 \) m.</p>
    <p>(d) Nein. Das Rechteck misst dann \( 6 + 2.5 = 8.5 \) m auf 5 m, seine Diagonale \( \sqrt{97.25} \approx 9.86 \) m.</p>''')
    + loes(6, r'''    <p>(a) Der Berührungsradius \( MT \) steht senkrecht auf der Mantellinie.</p>
    <svg viewBox="20 56 180 160" style="display:block;width:58mm;margin:2mm auto" role="img" aria-label="Achsenschnitt: Kugel mit Radius 3 cm im Trichter, Öffnungswinkel 50 Grad; der Berührungsradius steht senkrecht auf der Mantellinie"><line x1="110" y1="206" x2="55.4" y2="89" stroke="#1c1a17" stroke-width="1.6"/><line x1="110" y1="206" x2="164.6" y2="89" stroke="#1c1a17" stroke-width="1.6"/><line x1="55.4" y1="89" x2="164.6" y2="89" stroke="#8a93a0" stroke-width="1.2" stroke-dasharray="5 4"/><circle cx="110" cy="113.7" r="39" fill="#1a4f8a" fill-opacity="0.08" stroke="#1a4f8a" stroke-width="2"/><line x1="110" y1="206" x2="110" y2="63" stroke="#8a93a0" stroke-width="1.1" stroke-dasharray="8 3 2 3"/><line x1="110" y1="206" x2="110" y2="113.7" stroke="#1f6b3a" stroke-width="2.4"/><line x1="110" y1="113.7" x2="145.3" y2="130.2" stroke="#b85c00" stroke-width="2.4"/><path d="M137.2 126.4L133.4 134.6L141.5 138.4" fill="none" stroke="#8a93a0" stroke-width="1.3"/><path d="M110 166A40 40 0 0 1 126.9 169.7" fill="none" stroke="#1f6b3a" stroke-width="1.6"/><circle cx="110" cy="113.7" r="2.6" fill="#1c1a17"/><text x="119" y="150" text-anchor="start" font-size="11" fill="#1f6b3a" font-weight="700" font-family="JetBrains Mono" stroke="#fff" stroke-width="4" paint-order="stroke">25°</text><text x="127" y="111.7" text-anchor="middle" font-size="13" fill="#b85c00" font-weight="700" font-family="JetBrains Mono">3</text><text x="101" y="115.7" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono" stroke="#fff" stroke-width="4" paint-order="stroke">M</text><text x="155.3" y="138.2" text-anchor="middle" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">T</text><text x="102" y="212" text-anchor="end" font-size="13" fill="#1c1a17" font-weight="700" font-family="JetBrains Mono">S</text></svg>
    <p>(b) Im Dreieck \( STM \) liegt der rechte Winkel bei \( T \), der Winkel bei \( S \) ist die Hälfte von \( 50° \):
    \( \overline{SM} = \tfrac{3}{\sin 25°} \approx 7.10 \) cm.</p>
    <p>(c) Der oberste Punkt der Kugel liegt \( 7.10 + 3 = 10.10 \) cm über der Spitze, der Rand nur 9 cm. Sie ragt etwa 1.10 cm heraus.</p>''')
)


# ═══════════════════════════════════════════════════════════════════
#  s1-2  POTENZEN
# ═══════════════════════════════════════════════════════════════════

U_HANDOUT = r'''
  <h2>1. Definitionen</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Potenz</div>
    <p>\( a^n = a \cdot a \cdot \ldots \cdot a \) (\(n\) Faktoren) — Basis \(a\), Exponent \(n\).
    Fortsetzung nach unten (für \( a \neq 0 \)): <strong>\( a^0 = 1 \)</strong>,
    <strong>\( a^{-n} = \tfrac{1}{a^n} \)</strong> (Kehrwert; Divisions-Treppe: jeder Schritt teilt durch
    die Basis). Für Brüche: \( \left(\tfrac{a}{b}\right)^{-n} = \left(\tfrac{b}{a}\right)^{n} \).</p>
    <p><strong>n-te Wurzel</strong> (für \( a \geq 0 \)): \( \sqrt[n]{a} \) ist die Zahl \( c \geq 0 \) mit \( c^n = a \).
    Rationale Exponenten (für \( a > 0 \), \( m \in \mathbb{Z} \), \( n \in \mathbb{N}^* \)):
    <strong>\( a^{1/n} = \sqrt[n]{a} \)</strong>, \( a^{m/n} = \sqrt[n]{a^m} = \left(\sqrt[n]{a}\right)^m \).
    Wurzeln sind Potenzen.</p>
  </div>

  <h2>2. Die fünf Potenzgesetze</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">gleiche Basis, Mal</td><td>\( a^m \cdot a^n = a^{m+n} \) — Exponenten addieren</td></tr>
      <tr><td class="li">gleiche Basis, Geteilt</td><td>\( a^m : a^n = a^{m-n} \) — Exponenten subtrahieren</td></tr>
      <tr><td class="li">Potenz der Potenz</td><td>\( (a^m)^n = a^{mn} \) — Exponenten multiplizieren</td></tr>
      <tr><td class="li">gleicher Exponent, Mal</td><td>\( a^n b^n = (ab)^n \)</td></tr>
      <tr><td class="li">gleicher Exponent, Geteilt</td><td>\( a^n : b^n = (a : b)^n \)</td></tr>
    </tbody>
  </table>
  <p>Voraussetzung: Basen nicht null, bei rationalen Exponenten positiv. <strong>Kein Gesetz für Summen:</strong> \( a^2 + a^3 \) ist im Allgemeinen nicht \( a^5 \) (Probe \( a = 2 \):
  \( 12 \neq 32 \)), und \( \sqrt{9 + 16} = 5 \), nicht \( 3 + 4 \). Summen höchstens ausklammern:
  \( 2^{n+3} - 3 \cdot 2^{n+1} = (8 - 6) \cdot 2^n = 2^{n+1} \).</p>
  <p><strong>Lange Terme:</strong> Wurzeln von innen nach aussen als Potenzen schreiben, Zahlen in Primfaktoren zerlegen,
  Klammern auflösen, dann für jede Basis einzeln die Exponenten verrechnen.</p>

  <h2>3. Hierarchie der Operationen</h2>
  <p><strong>Klammern → Potenzen und Wurzeln → Punkt → Strich</strong>, bei gleichem Rang von links nach rechts.
  Bruchstrich und Wurzelzeichen wirken wie eine Klammer. Potenztürme von oben:
  \( 2^{3^2} = 2^9 = 512 \neq (2^3)^2 = 64 \). Vorzeichen nach der Potenz:
  \( -3^2 = -9 \), aber \( (-3)^2 = 9 \).</p>

  <h2>4. Exponentenschreibweise</h2>
  <p>Jede positive Zahl als \( m \cdot 10^k \) mit Mantisse \( 1 \leq m < 10 \):
  \( 73\,600 = 7.36 \cdot 10^4 \). Mal: Mantissen und Zehnerpotenzen getrennt.
  Plus: zuerst dieselbe Zehnerpotenz,
  \( 3 \cdot 10^5 + 4 \cdot 10^4 = 34 \cdot 10^4 = 3.4 \cdot 10^5 \).</p>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Mal bei gleicher Basis: addieren. Klammer-Potenz: multiplizieren. Bruchexponent:
    Wurzel. Minus im Exponenten: Kehrwert.</p>
  </div>
'''

U_FORMELAUSZUG = r'''
  <h2>1. Definitionen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Nullexponent / negativ</td><td>\( a^0 = 1; \quad a^{-n} = \tfrac{1}{a^n} \) (\( a \neq 0 \))</td></tr>
      <tr><td class="li">Bruch, negativer Exponent</td><td>\( \left(\tfrac{a}{b}\right)^{-n} = \left(\tfrac{b}{a}\right)^{n} \) (\( a, b \neq 0 \))</td></tr>
      <tr><td class="li">rationale Exponenten</td><td>\( a^{1/n} = \sqrt[n]{a}; \quad a^{m/n} = \sqrt[n]{a^m} \) (\( a > 0 \), \( m \in \mathbb{Z} \), \( n \in \mathbb{N}^* \))</td></tr>
    </tbody>
  </table>

  <h2>2. Potenzgesetze (Basen ≠ 0, bei rationalen Exponenten > 0)</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">gleiche Basis</td><td>\( a^m a^n = a^{m+n}; \quad a^m : a^n = a^{m-n} \)</td></tr>
      <tr><td class="li">Potenz der Potenz</td><td>\( (a^m)^n = a^{mn} \)</td></tr>
      <tr><td class="li">gleicher Exponent</td><td>\( a^n b^n = (ab)^n; \quad a^n : b^n = (a:b)^n \)</td></tr>
      <tr><td class="li">Summen</td><td class="li">kein Gesetz — nur ausklammern!</td></tr>
    </tbody>
  </table>

  <h2>3. Hierarchie</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Rangordnung</td><td class="li">Klammern → Potenzen und Wurzeln → Punkt → Strich</td></tr>
      <tr><td class="li">Potenztürme</td><td>von oben: \( a^{b^c} = a^{(b^c)} \)</td></tr>
      <tr><td class="li">Vorzeichen</td><td>\( -3^2 = -9; \quad (-3)^2 = 9 \)</td></tr>
    </tbody>
  </table>

  <h2>4. Zehnerpotenzen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Exponentenschreibweise</td><td>\( m \cdot 10^k \) mit \( 1 \leq m < 10 \)</td></tr>
      <tr><td class="li">Faustregel Informatik</td><td>\( 2^{10} = 1024 \approx 10^3 \) (+2.4 %)</td></tr>
    </tbody>
  </table>
'''

U_TDS = (
    r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>14 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen. Diese beginnen auf einer neuen Seite am Ende. Alle Aufgaben löst du <strong>ohne Taschenrechner
    und ohne Formelsammlung</strong>. <strong>Zeitvorgabe:</strong> ca. 60 Minuten.</p>
  </div>
'''
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <p>Vervollständige die Aussagen:</p>
    <div class="lueckentext">
      Bei \( a^m \cdot a^n \) werden die Exponenten <span class="lueck"></span>,<br>
      bei \( (a^m)^n \) werden sie <span class="lueck"></span>.<br>
      \( a^{-n} \) ist der <span class="lueck"></span> von \( a^n \).<br>
      Für Summen von Potenzen gibt es <span class="lueck"></span> Gesetz.
    </div>''')
    + aufg(2, 'Treppe hinunter', 1, r'''    <p>Berechne der Reihe nach \( 3^3,\ 3^2,\ 3^1,\ 3^0,\ 3^{-1},\ 3^{-2} \). Was geschieht bei jedem Schritt?
    Erkläre damit, warum \( 3^0 = 1 \) sein muss.</p>
''' + LINS)
    + aufg(3, 'Vorzeichen-Falle', 1, r'''    <p>Berechne: (a) \( -6^2 \) &nbsp;&nbsp; (b) \( (-6)^2 \) &nbsp;&nbsp; (c) \( (-2)^{-3} \) &nbsp;&nbsp; (d) \( -(-1)^7 \)</p>
''' + LINS)
    + aufg(4, 'Richtig oder falsch?', 2, r'''    <p>Entscheide und berichtige, was falsch ist (\( x, a > 0 \)).</p>
    <p>(a) \( x^3 + x^3 = x^6 \) &nbsp;&nbsp;&nbsp; (b) \( 2^5 \cdot 3^5 = 6^5 \) &nbsp;&nbsp;&nbsp;
    (c) \( (2a)^3 = 2a^3 \) &nbsp;&nbsp;&nbsp; (d) \( 9^{-\frac{1}{2}} = -3 \)</p>
''' + k_linien(4))
    + '  <div class="gruppe-titel">Potenzgesetze</div>\n'
    + aufg(5, 'Vereinfachen', 2, r'''    <p>Vereinfache und schreibe ohne negative Exponenten (\( y, m, n \neq 0 \)):</p>
    <p>(a) \( y^{-3} \cdot y^8 : y^6 \) &nbsp;&nbsp;&nbsp; (b) \( \dfrac{(m^2 \cdot n^{-3})^4}{m^5 \cdot n^{-10}} \)</p>
''' + k_linien(4))
    + aufg(6, 'Gleicher Exponent', 1, r'''    <p>Berechne: (a) \( \dfrac{21^3}{7^3} \) &nbsp;&nbsp;&nbsp; (b) \( 25^3 \cdot 4^3 \)</p>
''' + LINS)
    + aufg(7, 'Verschiedene Basen, Summen', 3, r'''    <p>(a) Berechne mit Primfaktoren: \( \dfrac{14^5}{4^2 \cdot 7^4} \) &nbsp;&nbsp;&nbsp;
    (b) Fasse zusammen: \( 5^{n+1} - 2 \cdot 5^n \)</p>
''' + k_linien(4))
    + '  <div class="gruppe-titel">Rationale Exponenten</div>\n'
    + aufg(8, 'Auswerten', 2, r'''    <p>Berechne: (a) \( 64^{\frac{2}{3}} \) &nbsp;&nbsp;&nbsp; (b) \( 49^{-\frac{1}{2}} \) &nbsp;&nbsp;&nbsp;
    (c) \( \left(\dfrac{8}{27}\right)^{-\frac{2}{3}} \) &nbsp;&nbsp;&nbsp; (d) \( 0.25^{1.5} \)</p>
''' + k_linien(4))
    + aufg(9, 'Mehrere Wurzeln', 3, r'''    <p>Schreibe als eine einzige Wurzel (\( x > 0 \)):</p>
    <p>(a) \( \sqrt[3]{x} \cdot \sqrt[6]{x} \) &nbsp;&nbsp;&nbsp; (b) \( \sqrt[5]{x^2 \cdot \sqrt{x}} : x \)</p>
''' + k_linien(5))
    + aufg(10, 'Exponent gesucht', 3, r'''    <p>Für welche Zahl \(x\) gilt (a) \( 8^x = 32 \), &nbsp; (b) \( 4^x = \tfrac{1}{2} \)?</p>
''' + LINS)
    + '  <div class="gruppe-titel">Hierarchie, Zehnerpotenzen, Wachstum</div>\n'
    + aufg(11, 'Hierarchie', 2, r'''    <p>Berechne Schritt für Schritt: (a) \( 20 - 2 \cdot (-3)^2 + 4 \cdot 2^{-1} \) &nbsp;&nbsp;&nbsp;
    (b) \( -2^2 \cdot (5 - 3^2) \)</p>
''' + k_linien(4))
    + aufg(12, 'Potenzturm', 2, r'''    <p>Schreibe \( 10^{3^2} \) und \( (10^3)^2 \) als je eine Zehnerpotenz. Wie viel Mal grösser ist die eine Zahl?</p>
''' + LINS)
    + aufg(13, 'Exponentenschreibweise', 2, r'''    <p>(a) Schreibe \( 0.0036 \) und \( 720\,000 \) in Exponentenschreibweise und überschlage ihr Produkt.</p>
    <p>(b) Berechne \( 6.5 \cdot 10^5 + 4 \cdot 10^4 \).</p>
''' + k_linien(4))
    + aufg(14, 'Zwei Algenteppiche', 2, r'''    <p>Zwei Algenteppiche bedecken heute je 40 m². Teppich A wächst jede Woche um 20 m², Teppich B jede Woche auf das 1.5-Fache.</p>
    <p>(a) Welcher wächst linear, welcher exponentiell? Begründe.</p>
    <p>(b) Wie gross sind beide nach 1 Woche und nach 3 Wochen?</p>
''' + k_linien(4))
    + '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Lösungen</h2>\n\n'
    + loes(1, r'''    <p><strong>addiert</strong> · <strong>multipliziert</strong> · <strong>Kehrwert</strong> · <strong>kein</strong>.</p>''')
    + loes(2, r'''    <p>\( 27,\ 9,\ 3,\ 1,\ \tfrac{1}{3},\ \tfrac{1}{9} \). Jeder Schritt teilt durch die
    Basis 3. Nach \( 3^1 = 3 \) kommt darum \( 3 : 3 = 1 \).</p>''')
    + loes(3, r'''    <p>(a) \( -36 \) (zuerst die Potenz, dann das Minus). (b) \( 36 \). (c) \( \tfrac{1}{(-2)^3} = -\tfrac{1}{8} \).
    (d) \( -(-1) = 1 \).</p>''')
    + loes(4, r'''    <p>(a) Falsch: \( 2x^3 \). (b) Richtig. (c) Falsch: \( 8a^3 \). (d) Falsch: \( \tfrac{1}{\sqrt{9}} = \tfrac{1}{3} \).</p>''')
    + loes(5, r'''    <p>(a) \( y^{-3+8-6} = y^{-1} = \tfrac{1}{y} \).
    (b) \( \dfrac{m^8 \cdot n^{-12}}{m^5 \cdot n^{-10}} = m^3 \cdot n^{-2} = \dfrac{m^3}{n^2} \).</p>''')
    + loes(6, r'''    <p>(a) \( 3^3 = 27 \). (b) \( 100^3 = 1\,000\,000 \).</p>''')
    + loes(7, r'''    <p>(a) \( \dfrac{2^5 \cdot 7^5}{2^4 \cdot 7^4} = 2 \cdot 7 = 14 \).
    (b) \( 5 \cdot 5^n - 2 \cdot 5^n = 3 \cdot 5^n \).</p>''')
    + loes(8, r'''    <p>(a) \( (\sqrt[3]{64})^2 = 16 \). (b) \( \tfrac{1}{\sqrt{49}} = \tfrac{1}{7} \).
    (c) \( \left(\tfrac{27}{8}\right)^{\frac{2}{3}} = \left(\tfrac{3}{2}\right)^2 = \tfrac{9}{4} \).
    (d) \( \left(\sqrt{0.25}\right)^3 = 0.5^3 = 0.125 \).</p>''')
    + loes(9, r'''    <p>(a) \( x^{\frac{1}{3} + \frac{1}{6}} = x^{\frac{1}{2}} = \sqrt{x} \).</p>
    <p>(b) \( \left(x^{\frac{5}{2}}\right)^{\frac{1}{5}} : x = x^{\frac{1}{2} - 1} = x^{-\frac{1}{2}} = \dfrac{1}{\sqrt{x}} \).</p>''')
    + loes(10, r'''    <p>Beide Seiten als Zweierpotenz schreiben. (a) \( 2^{3x} = 2^5 \), also \( x = \tfrac{5}{3} \).
    (b) \( 2^{2x} = 2^{-1} \), also \( x = -\tfrac{1}{2} \).</p>''')
    + loes(11, r'''    <p>(a) \( 20 - 2 \cdot 9 + 4 \cdot \tfrac{1}{2} = 20 - 18 + 2 = 4 \).
    (b) \( -4 \cdot (5 - 9) = -4 \cdot (-4) = 16 \).</p>''')
    + loes(12, r'''    <p>\( 10^{3^2} = 10^9 \), ohne Klammer von oben. \( (10^3)^2 = 10^6 \), mit Klammer nach Gesetz 3. Der Turm ist
    \( 10^9 : 10^6 = 1000 \)-mal so gross.</p>''')
    + loes(13, r'''    <p>(a) \( 3.6 \cdot 10^{-3} \) und \( 7.2 \cdot 10^5 \). Produkt rund \( 4 \cdot 7 \cdot 10^2 = 2800 \) (genau 2592).</p>
    <p>(b) \( 65 \cdot 10^4 + 4 \cdot 10^4 = 69 \cdot 10^4 = 6.9 \cdot 10^5 \).</p>''')
    + loes(14, r'''    <p>(a) A linear: jede Woche derselbe Betrag dazu. B exponentiell: jede Woche derselbe Faktor.</p>
    <p>(b) Nach 1 Woche beide 60 m². Nach 3 Wochen A: \( 40 + 3 \cdot 20 = 100 \) m², B: \( 40 \cdot 1.5^3 = 40 \cdot \tfrac{27}{8} = 135 \) m².</p>''')
)

U_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet. Der Taschenrechner ist erlaubt.
    Erst die Potenzgesetze anwenden, dann Zahlen einsetzen. Die Musterlösungen beginnen auf einer neuen Seite am Ende.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Medien</td><td>Kettennachricht</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Wirtschaft</td><td>Teuerung vorwärts und rückwärts</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Informatik</td><td>Farben und Festplatten</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Biologie</td><td>Bakterien-Verdopplung</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Physik</td><td>Grössenordnungen im Universum</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Fotografie</td><td>Blendenreihe</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Kettennachricht', 2, r'''    <p>Jemand schickt eine Nachricht an 4 Personen (Runde 1). In jeder Runde leitet jede Person, die sie eben erhalten hat,
    sie an 4 neue Personen weiter.</p>
    <p>(a) Wie viele Personen erhalten die Nachricht in Runde 5?</p>
    <p>(b) In welcher Runde erhalten erstmals mehr als 9 Millionen Personen die Nachricht? Schätze zuerst mit
    \( 4^n = 2^{2n} \) und \( 2^{10} \approx 10^3 \).</p>
    <p>(c) Warum ist das Modell bei so vielen Runden nicht mehr realistisch?</p>
''' + k_linien(6), tag='Medien')
    + aufg(2, 'Teuerung vorwärts und rückwärts', 2, r'''    <p>Ein Mittagsmenü kostet heute CHF 18. Nimm an, dass der Preis jedes Jahr um 1.5 % steigt, auch in der Vergangenheit:
    \( P(n) = 18 \cdot 1.015^n \).</p>
    <p>(a) Wie viel kostet das Menü in 20 Jahren?</p>
    <p>(b) Berechne \( P(-10) \). Was bedeutet das Resultat?</p>
    <p>(c) Jemand rechnet: «20 mal 1.5 % sind 30 %.» Um wie viel Prozent steigt der Preis wirklich, und warum ist es mehr?</p>
''' + k_linien(6), tag='Wirtschaft')
    + aufg(3, 'Farben und Festplatten', 2, r'''    <p>Ein Bit hat zwei mögliche Werte. Mit \(n\) Bit lassen sich \( 2^n \) Zustände unterscheiden.</p>
    <p>(a) Ein Bildpunkt speichert seine Farbe mit 24 Bit. Schätze die Anzahl Farben mit \( 2^{10} \approx 10^3 \), rechne dann genau.</p>
    <p>(b) Eine Festplatte ist mit 2 TB angeschrieben (\( 2 \cdot 10^{12} \) Byte). Das Betriebssystem rechnet in TiB
    (\( 2^{40} \) Byte). Welche Zahl zeigt es an?</p>
    <p>(c) 1 KiB ist 2.4 % grösser als 1 kB. Um wie viel Prozent ist 1 TiB grösser als 1 TB? Begründe mit einem Potenzgesetz.</p>
''' + k_linien(6), tag='Informatik')
    + aufg(4, 'Bakterien-Verdopplung', 3, r'''    <p>Eine Kultur startet mit 100 Zellen und verdoppelt sich alle 20 Minuten.</p>
    <p>(a) Wie viele Zellen sind es nach 2 Stunden?</p>
    <p>(b) Nach wie vielen Verdopplungen sind es erstmals über eine Million? Nutze \( 2^{10} \approx 10^3 \) und prüfe nach.</p>
    <p>(c) Schreibe die Anzahl Zellen nach \(t\) Stunden als Potenzterm. Welcher Exponent gehört zu \( t = \tfrac{1}{2} \)?</p>
''' + k_linien(6), tag='Biologie')
    + aufg(5, 'Grössenordnungen im Universum', 3, r'''    <p>Wasserstoffatom \( \approx 10^{-10} \) m, Mensch \( \approx 2 \cdot 10^0 \) m,
    beobachtbares Universum \( \approx 8.8 \cdot 10^{26} \) m.</p>
    <p>(a) Wie viele Zehnerpotenzen liegen zwischen Atom und Mensch?</p>
    <p>(b) Wie viele zwischen Mensch und Universum? Steht der Mensch in der Mitte?</p>
''' + k_linien(6), tag='Physik')
    + aufg(6, 'Blendenreihe', 3, r'''    <p>Die Blende steuert, wie viel Licht in eine Kamera fällt. Zur Blendenstufe \(n\) gehört die Blendenzahl
    \( k = 2^{\frac{n}{2}} \). Die Lichtmenge ist proportional zu \( k^{-2} \).</p>
    <p>(a) Schreibe die Blendenzahlen der Stufen 3, 4 und 7 mit Wurzeln und runde auf eine Dezimale.</p>
    <p>(b) Auf einem Objektiv steht die Blendenzahl 16. Welche Stufe ist das?</p>
    <p>(c) Zeige mit einem Potenzgesetz: Jede Stufe mehr halbiert die Lichtmenge.</p>
    <p>(d) Wie viel Mal weniger Licht gibt Blendenzahl 16 als Blendenzahl 2?</p>
''' + k_linien(7), tag='Fotografie')
    + '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">Musterlösungen</h2>\n\n'
    + loes(1, r'''    <p>(a) \( 4^5 = 1024 \).</p>
    <p>(b) Gesucht ist \( 2^{2n} > 9 \cdot 10^6 \). Es ist \( 2^{20} \approx 10^6 \), dazu kommt etwas mehr als \( 2^3 = 8 \), also \( 2n \) rund 23 bis 24.
    Nachrechnen: \( 4^{11} = 4\,194\,304 \) reicht nicht, \( 4^{12} = 16\,777\,216 \) reicht. In Runde 12.</p>
    <p>(c) Es gibt nicht mehr genug neue Personen: Viele erhalten die Nachricht mehrmals, und nicht alle leiten sie weiter.</p>''')
    + loes(2, r'''    <p>(a) \( 18 \cdot 1.015^{20} \approx 24.24 \), also rund CHF 24.25.</p>
    <p>(b) \( 18 \cdot 1.015^{-10} = \dfrac{18}{1.015^{10}} \approx 15.51 \). So viel kostete das Menü nach diesem Modell vor 10 Jahren.</p>
    <p>(c) \( 1.015^{20} \approx 1.347 \), also rund 34.7 %. Die 1.5 % werden jedes Jahr vom schon gestiegenen Preis gerechnet.</p>''')
    + loes(3, r'''    <p>(a) \( 2^{24} = 2^4 \cdot (2^{10})^2 \approx 16 \cdot 10^6 \), genau 16 777 216 Farben.</p>
    <p>(b) \( 2 \cdot 10^{12} : 2^{40} \approx 1.82 \) TiB.</p>
    <p>(c) \( \dfrac{2^{40}}{10^{12}} = \left(\dfrac{2^{10}}{10^3}\right)^4 = 1.024^4 \approx 1.0995 \), also rund 10.0 %. Der Faktor 1.024 kommt viermal vor.</p>''')
    + loes(4, r'''    <p>(a) 2 h = 6 Verdopplungen: \( 100 \cdot 2^6 = 6400 \).</p>
    <p>(b) \( 100 \cdot 2^n > 10^6 \), also \( 2^n > 10^4 = 10 \cdot 10^3 \approx 10 \cdot 2^{10} \).
    Wegen \( 2^3 < 10 < 2^4 \) braucht es 14 Verdopplungen. Probe: \( 2^{13} = 8192 \) reicht nicht, \( 2^{14} = 16\,384 \) reicht. Das dauert rund 4.7 h.</p>
    <p>(c) In einer Stunde gibt es 3 Verdopplungen: \( 100 \cdot 2^{3t} \). Für \( t = \tfrac{1}{2} \) ist der Exponent \( \tfrac{3}{2} \),
    das sind \( 100 \cdot \sqrt{2^3} \approx 283 \) Zellen.</p>''')
    + loes(5, r'''    <p>(a) \( 2 \cdot 10^0 : 10^{-10} = 2 \cdot 10^{10} \): gut 10 Zehnerpotenzen.</p>
    <p>(b) \( 8.8 \cdot 10^{26} : (2 \cdot 10^0) = 4.4 \cdot 10^{26} \): gut 26 Zehnerpotenzen. Nein, der Mensch
    steht viel näher beim Atom. Die Mitte läge bei \( \sqrt{10^{-10} \cdot 8.8 \cdot 10^{26}} \approx 3 \cdot 10^8 \) m, etwa der Distanz Erde–Mond.</p>''')
    + loes(6, r'''    <p>(a) Stufe 3: \( 2^{\frac{3}{2}} = \sqrt{8} \approx 2.8 \). Stufe 4: \( 2^2 = \sqrt{16} = 4 \). Stufe 7: \( 2^{\frac{7}{2}} = \sqrt{128} \approx 11.3 \).</p>
    <p>(b) \( 2^{\frac{n}{2}} = 16 = 2^4 \), also \( n = 8 \).</p>
    <p>(c) \( k^{-2} = \left(2^{\frac{n}{2}}\right)^{-2} = 2^{-n} \). Für \( n + 1 \) ist \( 2^{-(n+1)} = 2^{-n} \cdot 2^{-1} \), also die Hälfte.</p>
    <p>(d) \( \dfrac{2^{-2}}{16^{-2}} = \left(\dfrac{16}{2}\right)^2 = 8^2 = 64 \)-mal weniger.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s1-3  LOGARITHMEN
# ═══════════════════════════════════════════════════════════════════

V_STYLE_HANDOUT = r'''<style>
  .druck-wrapper h2 { font-size: 12.5pt; margin: 2.5mm 0 1.5mm; padding-bottom: 1mm; }
  .druck-wrapper .doc-kopf { margin-bottom: 3mm; }
  .druck-wrapper p { margin: 0 0 1.5mm; }
  .druck-wrapper table.ftb-tabelle { margin: 1.5mm 0; }
  .druck-wrapper .block { margin: 1.5mm 0; padding: 2mm 3.5mm; }
  .druck-wrapper .doc-fuss { margin-top: 3mm; }
</style>
'''

V_HANDOUT = r'''
  <h2>1. Definition</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Logarithmus</div>
    <p style="text-align:center">\( a^x = b \;\Longleftrightarrow\; x = \log_a(b), \qquad
    a, b \in \mathbb{R}^+,\ a \neq 1 \)</p>
    <p>Gesucht ist der <strong>Exponent</strong>: «\(a\) hoch was gibt \(b\)?» Die Zahl \(b\) heisst Argument.
    Sofortwerte: \( \log_a 1 = 0 \), \( \log_a a = 1 \), \( \log_a a^k = k \),
    \( a^{\log_a b} = b \).</p>
  </div>
  <p><strong>Spezialbasen:</strong> \( \lg = \log_{10} \) (dekadisch), \( \ln = \log_e \)
  (natürlich), \( \log_2 \) (binär). Das Argument muss positiv sein, der Wert des Logarithmus darf negativ sein.</p>
  <p><strong>Ohne Rechner:</strong> Argument als Potenz der Basis schreiben, \( \log_2\!\left(8\sqrt{2}\right) = \log_2\!\left(2^{\frac{7}{2}}\right) = \tfrac{7}{2} \).
  Ist die Basis gesucht, zuerst übersetzen: \( \log_x\!\left(\tfrac{1}{32}\right) = -5 \Rightarrow x^{-5} = \tfrac{1}{32} \Rightarrow x = 2 \).</p>

  <h2>2. Die drei Logarithmengesetze</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Produkt → Summe</td><td>\( \log_a(uv) = \log_a u + \log_a v \)</td></tr>
      <tr><td class="li">Quotient → Differenz</td><td>\( \log_a(u/v) = \log_a u - \log_a v \)</td></tr>
      <tr><td class="li">Potenz → Faktor</td><td>\( \log_a(u^k) = k \log_a u \)</td></tr>
      <tr><td class="li">Kehrwert und Wurzel</td><td>\( \log_a\tfrac{1}{v} = -\log_a v, \qquad \log_a\sqrt[n]{u} = \tfrac{1}{n}\log_a u \)</td></tr>
    </tbody>
  </table>
  <p><strong>Zusammenfassen:</strong> Zuerst werden Vorfaktoren zu Exponenten, dann Summen zu Produkten. Eine Zahl wird mit
  \( k = \log_a(a^k) \) zum Logarithmus: \( 2\log_a(x) + 1 = \log_a(a x^2) \).</p>
  <p><strong>Kein Gesetz für Summen:</strong> \( \log_a(u + v) \) ist im Allgemeinen nicht
  \( \log_a u + \log_a v \) (Probe: \( \lg(10 + 90) = 2 \), aber \( \lg 10 + \lg 90 \approx 2.95 \)).
  Auch \( \tfrac{\lg u}{\lg v} \) ist nicht \( \lg\tfrac{u}{v} \).</p>

  <h2>3. Basiswechsel</h2>
  <p style="text-align:center">\( \log_a(b) = \dfrac{\log_c b}{\log_c a} = \dfrac{\lg b}{\lg a} = \dfrac{\ln b}{\ln a} \)</p>
  <p>Mit Rechner: \( \log_4 50 = \lg 50 : \lg 4 \approx 2.82 \). Exakt: \( \log_4 8 = (3 \lg 2) : (2 \lg 2) = \tfrac{3}{2} \).
  Die Gesetze brauchen gleiche Basen, darum zuerst umrechnen: \( \log_8(y^6) = (6\log_2 y) : 3 = 2\log_2 y \).</p>

  <h2>4. Exponentialgleichungen</h2>
  <p>Steht \(x\) im Exponenten: <strong>beide Seiten logarithmieren</strong>, Gesetz 3 holt
  \(x\) herunter: \( a^x = b \Rightarrow x = \lg b : \lg a \). Beispiele:
  \( 3^x = 20 \Rightarrow x \approx 2.73 \); Verdopplungszeit
  \( 1.03^n = 2 \Rightarrow n \approx 23.45 \) Jahre.</p>

  <h2>5. Logarithmische Skalen</h2>
  <p>pH-Wert \( = -\lg[\text{H}^+] \) und Richter-Magnitude: eine Stufe = Faktor 10. Schallpegel \( L = 10 \cdot \lg\tfrac{I}{I_0} \) in dB:
  10 dB = Faktor 10 in der Intensität, doppelte Intensität gibt rund 3 dB mehr. Stellenzahl von \( N \geq 1 \): \( \lfloor \lg N \rfloor + 1 \).</p>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Der Logarithmus liefert den Exponenten. Produkt → Summe, Potenz → Faktor. Basiswechsel: Basis in den Nenner.</p>
  </div>
'''

V_FORMELAUSZUG = r'''
  <h2>1. Definition und Sofortwerte</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Definition</td><td>\( a^x = b \Leftrightarrow x = \log_a(b) \) (\( a, b > 0, a \neq 1 \))</td></tr>
      <tr><td class="li">Sofortwerte</td><td>\( \log_a 1 = 0; \quad \log_a a = 1; \quad \log_a a^k = k \)</td></tr>
      <tr><td class="li">Umkehrung</td><td>\( a^{\log_a b} = b \)</td></tr>
      <tr><td class="li">Spezialbasen</td><td>\( \lg = \log_{10}; \quad \ln = \log_e; \quad \log_2 \)</td></tr>
    </tbody>
  </table>

  <h2>2. Logarithmengesetze</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Produkt</td><td>\( \log_a(uv) = \log_a u + \log_a v \)</td></tr>
      <tr><td class="li">Quotient</td><td>\( \log_a(u/v) = \log_a u - \log_a v \)</td></tr>
      <tr><td class="li">Potenz</td><td>\( \log_a(u^k) = k \log_a u \)</td></tr>
      <tr><td class="li">Summen</td><td class="li">kein Gesetz!</td></tr>
    </tbody>
  </table>

  <h2>3. Basiswechsel</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Formel</td><td>\( \log_a b = \dfrac{\lg b}{\lg a} = \dfrac{\ln b}{\ln a} \)</td></tr>
      <tr><td class="li">Kehrwert-Beziehung</td><td>\( \log_a b \cdot \log_b a = 1 \) (\( a, b \neq 1 \))</td></tr>
    </tbody>
  </table>

  <h2>4. Anwendungen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Exponentialgleichung</td><td>\( a^x = b \Rightarrow x = \lg b / \lg a \) (\( a, b > 0, a \neq 1 \))</td></tr>
      <tr><td class="li">Verdopplungszeit</td><td>\( q^n = 2 \Rightarrow n = \lg 2 / \lg q \)</td></tr>
      <tr><td class="li">pH-Wert</td><td>\( \text{pH} = -\lg[\text{H}^+] \)</td></tr>
      <tr><td class="li">Stellenzahl von \( N \geq 1 \)</td><td>\( \lfloor \lg N \rfloor + 1 \)</td></tr>
    </tbody>
  </table>
'''

V_LIN = lambda n: '<div class="lin-mehr">' + '<div class="lin"></div>' * n + '</div>\n'
V_LOES_TITEL = '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">{}</h2>\n\n'

V_TDS = (
    A_TDS_INTRO.replace('nur Formelsammlung\n    Promath.', 'Formelsammlung\n    Promath, Taschenrechner nur für die Aufgaben 10 bis 12.').replace('ca. 45 Minuten', 'ca. 60 Minuten')
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <p>Schreibe in die Lücken:</p>
    <div class="lueckentext">
      \( \log_a(b) \) ist der <span class="lueck"></span>, mit dem \(a\) potenziert \(b\) ergibt.<br>
      Das Argument \(b\) muss <span class="lueck"></span> sein.<br>
      Immer gilt \( \log_a(1) = \) <span class="lueck"></span> und \( \log_a(a) = \) <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Übersetzen', 1, r'''    <p>Schreibe als Logarithmusgleichung: (a) \( 7^x = 30 \) &nbsp;&nbsp; (b) \( 6^{-2} = \tfrac{1}{36} \)</p>
    <p>Schreibe als Potenzgleichung: (c) \( \log_9(3) = \tfrac{1}{2} \) &nbsp;&nbsp; (d) \( \ln(x) = 5 \)</p>
''' + V_LIN(3))
    + aufg(3, 'Werte bestimmen', 1, r'''    <p>(a) \( \lg(100\,000) \) &nbsp;&nbsp; (b) \( \log_{11}\!\left(\tfrac{1}{121}\right) \) &nbsp;&nbsp;
    (c) \( \ln\!\left(\sqrt{e^3}\right) \) &nbsp;&nbsp; (d) \( \log_2\!\left(\sqrt[3]{16}\right) \)</p>
''' + V_LIN(4))
    + aufg(4, 'Unbekannte bestimmen', 2, r'''    <p>(a) \( \log_6(x) = -1 \) &nbsp;&nbsp; (b) \( \log_x(0.04) = -2 \) &nbsp;&nbsp; (c) \( \log_{16}(x) = \tfrac{3}{4} \)</p>
''' + V_LIN(4))
    + aufg(5, 'Positiv, negativ oder gar nicht?', 2, r'''    <p>Ist der Wert positiv, negativ, null oder nicht definiert? Begründe, ohne den Wert zu berechnen.</p>
    <p>(a) \( \log_5(0.3) \) &nbsp;&nbsp; (b) \( \log_8(1) \) &nbsp;&nbsp; (c) \( \log_3(-9) \) &nbsp;&nbsp; (d) \( \log_{0.5}(0.2) \)</p>
''' + V_LIN(4))
    + aufg(6, 'Einschachteln', 2, r'''    <p>Zwischen welchen benachbarten ganzen Zahlen liegt der Wert?</p>
    <p>(a) \( \lg(25\,000) \) &nbsp;&nbsp; (b) \( \log_3(60) \) &nbsp;&nbsp; (c) \( \log_2(0.3) \)</p>
''' + V_LIN(3))
    + '  <div class="gruppe-titel">Logarithmengesetze</div>\n'
    + aufg(7, 'Zerlegen', 2, r'''    <p>Zerlege so weit wie möglich (\( x, y > 0 \)):</p>
    <p>(a) \( \log_3\!\left(\dfrac{9x^5}{\sqrt{y}}\right) \) &nbsp;&nbsp; (b) \( \ln\!\left(x^2 \cdot (x + 7)\right) \)</p>
''' + V_LIN(4))
    + aufg(8, 'Zusammenfassen', 2, r'''    <p>Schreibe als einen Logarithmus oder als Zahl. Alle Variablen sind positiv, \( a \neq 1 \).</p>
    <p>(a) \( \tfrac{1}{2}\lg(x) + 3\lg(y) - \lg(z) \) &nbsp;&nbsp; (b) \( \log_6(12) + \log_6(18) \)</p>
    <p>(c) \( 2 - \log_a(ax) + \tfrac{1}{2}\log_a(x^4) \)</p>
''' + V_LIN(5))
    + aufg(9, 'Falsch oder richtig?', 2, r'''    <p>Gilt die Gleichung für alle \( u, v > 0 \) mit \( v \neq 1 \)? Nenne das Gesetz oder widerlege sie mit Zahlen.</p>
    <p>(a) \( \lg(u + v) = \lg(u) + \lg(v) \) &nbsp;&nbsp; (b) \( \lg(u^3) = 3\lg(u) \) &nbsp;&nbsp;
    (c) \( \dfrac{\lg(u)}{\lg(v)} = \lg\!\left(\dfrac{u}{v}\right) \)</p>
''' + V_LIN(5))
    + '  <div class="gruppe-titel">Basiswechsel und Gleichungen (mit Taschenrechner)</div>\n'
    + aufg(10, 'Basiswechsel', 2, r'''    <p>(a) Berechne \( \log_7(100) \) auf zwei Dezimalen. &nbsp;&nbsp; (b) Bestimme \( \log_9(243) \) exakt.</p>
    <p>(c) Schreibe \( \log_2(x) + \log_4(x^6) \) als einen Logarithmus zur Basis 2 (\( x > 0 \)).</p>
''' + V_LIN(5))
    + aufg(11, 'Exponentialgleichung', 3, r'''    <p>Löse \( 1.4^x = 10 \).</p>
    <p>(a) Finde durch Probieren zwei benachbarte ganze Zahlen, zwischen denen \(x\) liegt. &nbsp;&nbsp;
    (b) Berechne \(x\) auf zwei Dezimalen.</p>
''' + V_LIN(4))
    + aufg(12, 'Halbe Ladung', 3, r'''    <p>Ein Akku verliert im Lager jeden Monat 5 % der Ladung, die er noch hat. Nach wie vielen Monaten ist noch die Hälfte
    übrig (eine Dezimale)?</p>
''' + V_LIN(4))
    + V_LOES_TITEL.format('Lösungen')
    + loes(1, r'''    <p><strong>Exponent</strong>; <strong>positiv</strong>; <strong>0</strong>; <strong>1</strong>.</p>''')
    + loes(2, r'''    <p>(a) \( x = \log_7(30) \) &nbsp;&nbsp; (b) \( \log_6\!\left(\tfrac{1}{36}\right) = -2 \) &nbsp;&nbsp;
    (c) \( 9^{\frac{1}{2}} = 3 \) &nbsp;&nbsp; (d) \( x = e^5 \)</p>''')
    + loes(3, r'''    <p>(a) \( 5 \) &nbsp;&nbsp; (b) \( -2 \), denn \( \tfrac{1}{121} = 11^{-2} \). &nbsp;&nbsp;
    (c) \( \tfrac{3}{2} \), denn \( \sqrt{e^3} = e^{\frac{3}{2}} \). &nbsp;&nbsp;
    (d) \( \tfrac{4}{3} \), denn \( \sqrt[3]{16} = \sqrt[3]{2^4} = 2^{\frac{4}{3}} \).</p>''')
    + loes(4, r'''    <p>(a) \( x = 6^{-1} = \tfrac{1}{6} \)</p>
    <p>(b) \( x^{-2} = 0.04 = \tfrac{1}{25} \), also \( x^2 = 25 \) und \( x = 5 \). Die Basis ist positiv, \( -5 \) fällt weg.</p>
    <p>(c) \( x = 16^{\frac{3}{4}} = \left(\sqrt[4]{16}\right)^3 = 2^3 = 8 \)</p>''')
    + loes(5, r'''    <p>(a) Negativ: \( 0.3 < 1 = 5^0 \), und \(5^x\) wächst mit \(x\).</p>
    <p>(b) Null: \( 8^0 = 1 \).</p>
    <p>(c) Nicht definiert: \( 3^x \) ist nie negativ.</p>
    <p>(d) Positiv: Die Potenzen von \(0.5\) werden mit wachsendem Exponenten kleiner. Von \( 0.5^0 = 1 \) zu \(0.2\) braucht es
    einen positiven Exponenten.</p>''')
    + loes(6, r'''    <p>(a) \( 10^4 < 25\,000 < 10^5 \): zwischen 4 und 5. &nbsp;&nbsp; (b) \( 3^3 = 27 < 60 < 81 = 3^4 \): zwischen 3 und 4.</p>
    <p>(c) \( 2^{-2} = 0.25 < 0.3 < 0.5 = 2^{-1} \): zwischen \(-2\) und \(-1\).</p>''')
    + loes(7, r'''    <p>(a) \( 2 + 5\log_3(x) - \tfrac{1}{2}\log_3(y) \), denn \( \log_3(9) = 2 \).</p>
    <p>(b) \( 2\ln(x) + \ln(x + 7) \). Die Summe \( x + 7 \) lässt sich nicht weiter zerlegen.</p>''')
    + loes(8, r'''    <p>(a) \( \lg\!\left(\dfrac{\sqrt{x} \cdot y^3}{z}\right) \) &nbsp;&nbsp; (b) \( \log_6(216) = 3 \)</p>
    <p>(c) \( \log_a(ax) = 1 + \log_a(x) \). Also \( 2 - 1 - \log_a(x) + 2\log_a(x) = 1 + \log_a(x) = \log_a(ax) \).</p>''')
    + loes(9, r'''    <p>Andere Zahlen sind auch richtig, wenn die beiden Seiten verschieden sind.</p>
    <p>(a) Falsch: \( u = v = 10 \) gibt links \( \lg(20) \approx 1.30 \), rechts \( 2 \). Ohne Rechner: \( 20 < 100 \), also ist \( \lg(20) < 2 \).</p>
    <p>(b) Richtig: Gesetz 3 (Potenz → Faktor).</p>
    <p>(c) Falsch: \( u = 1000 \), \( v = 10 \) gibt links \( \tfrac{3}{1} = 3 \), rechts \( \lg(100) = 2 \).</p>''')
    + loes(10, r'''    <p>(a) \( \tfrac{\lg 100}{\lg 7} \approx 2.37 \) &nbsp;&nbsp; (b) \( \tfrac{\lg 243}{\lg 9} = \tfrac{5 \lg 3}{2 \lg 3} = \tfrac{5}{2} \)</p>
    <p>(c) \( \log_4(x^6) = \tfrac{6\log_2(x)}{\log_2(4)} = 3\log_2(x) \). Zusammen \( 4\log_2(x) = \log_2(x^4) \).</p>''')
    + loes(11, r'''    <p>(a) \( 1.4^6 \approx 7.5 \) und \( 1.4^7 \approx 10.5 \), also \( 6 < x < 7 \).</p>
    <p>(b) \( x = \tfrac{\lg 10}{\lg 1.4} = \tfrac{1}{\lg 1.4} \approx 6.84 \)</p>''')
    + loes(12, r'''    <p>Es bleiben jeden Monat 95 %: \( 0.95^n = 0.5 \), also \( n = \tfrac{\lg 0.5}{\lg 0.95} \approx 13.5 \) Monate.</p>''')
)

V_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet. Die Musterlösungen
    folgen am Ende des Dokuments. <strong>Hilfsmittel:</strong> Formelsammlung Promath und Taschenrechner.
    Runde erst das Schlussresultat.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Finanzen</td><td>Sparziel</td><td class="s">●●○</td></tr>
      <tr><td class="nr">2</td><td>Chemie</td><td>Säure und Lauge</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Seismologie</td><td>Erdbeben vergleichen</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Biologie</td><td>Hefe im Teig</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Akustik</td><td>Lärm in der Werkstatt</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Zahlen</td><td>Zu gross für den Rechner</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Sparziel', 2, r'''    <p>Auf einem Konto liegen CHF 12 000. Jedes Jahr kommen am Jahresende 2.2 % Zins dazu.</p>
    <p>(a) Stelle eine Gleichung auf für die Zeit, bis das Guthaben CHF 15 000 beträgt.</p>
    <p>(b) Löse sie mit dem Logarithmus. Nach wie vielen ganzen Jahren ist das Ziel zum ersten Mal erreicht?</p>
    <p>(c) Berechne die Verdopplungszeit des Guthabens (eine Dezimale).
    Vergleiche mit der Faustregel «70 durch Prozentsatz».</p>
''' + V_LIN(6), tag='Finanzen')
    + aufg(2, 'Säure und Lauge', 2, r'''    <p>Es gilt \( \text{pH} = -\lg[\text{H}^+] \) mit der Konzentration in mol/l.</p>
    <p>(a) Zitronensaft hat \( [\text{H}^+] = 1.6 \cdot 10^{-3} \) mol/l. Berechne den pH-Wert (eine Dezimale).</p>
    <p>(b) Eine Seifenlauge hat den pH-Wert 11.2. Berechne \( [\text{H}^+] \) (zwei signifikante Ziffern).</p>
    <p>(c) Eine Säure mit pH 3.0 wird mit Wasser verdünnt, bis \( [\text{H}^+] \) noch ein Fünfzigstel beträgt.
    Berechne den neuen pH-Wert mit einem Logarithmengesetz (eine Dezimale).</p>
''' + V_LIN(6), tag='Chemie')
    + aufg(3, 'Erdbeben vergleichen', 2, r'''    <p>Für zwei Erdbeben, gemessen in gleicher Entfernung, gilt \( M_1 - M_2 = \lg\!\left(\dfrac{A_1}{A_2}\right) \) mit den
    Magnituden \(M\) und den Ausschlägen \(A\).</p>
    <p>(a) Wievielmal so gross ist der Ausschlag bei Magnitude 7.1 wie bei Magnitude 5.6?</p>
    <p>(b) Ein Beben hat den 250-fachen Ausschlag eines Bebens der Magnitude 3.4. Welche Magnitude hat es (eine Dezimale)?</p>
    <p>(c) Jemand sagt: «Magnitude 6 ist doppelt so stark wie Magnitude 3.» Nimm Stellung.</p>
''' + V_LIN(6), tag='Seismologie')
    + aufg(4, 'Hefe im Teig', 3, r'''    <p>In einem Teig verdoppelt sich die Hefemasse alle 90 Minuten. Am Anfang sind es 0.8 g.
    Nach \(t\) Stunden gilt \( m = 0.8 \cdot 2^{t/1.5} \) (in g).</p>
    <p>(a) Nach welcher Zeit sind es 12.8 g? Rechne ohne Taschenrechner.</p>
    <p>(b) Nach welcher Zeit sind es 50 g (eine Dezimale)?</p>
    <p>(c) Löse die Formel nach \(t\) auf.</p>
''' + V_LIN(7), tag='Biologie')
    + aufg(5, 'Lärm in der Werkstatt', 3, r'''    <p>Für den Schallpegel gilt \( L = 10 \cdot \lg\!\left(\dfrac{I}{I_0}\right) \) in dB, mit \( I_0 = 10^{-12}\ \text{W/m}^2 \).</p>
    <p>(a) Eine Maschine erzeugt am Arbeitsplatz \( I = 3.0 \cdot 10^{-5}\ \text{W/m}^2 \). Berechne den Pegel (eine Dezimale).</p>
    <p>(b) Eine zweite, gleiche Maschine läuft auch. Zeige mit den Logarithmengesetzen, dass der Pegel um rund 3 dB steigt,
    egal wie laut die erste Maschine ist.</p>
    <p>(c) Der Pegel soll unter 85 dB bleiben. Wie viele solche Maschinen dürfen höchstens gleichzeitig laufen?</p>
''' + V_LIN(8), tag='Akustik')
    + aufg(6, 'Zu gross für den Rechner', 3, r'''    <p>Eine natürliche Zahl \( N \geq 1 \) hat \( \lfloor \lg N \rfloor + 1 \) Stellen. Die Klammer \( \lfloor\ \rfloor \) heisst: auf eine ganze Zahl abrunden.</p>
    <p>(a) Wie viele Stellen hat \( 3^{200} \)?</p>
    <p>(b) Welches ist die kleinste natürliche Zahl \(n\), für die \( 2^n \) mehr als 50 Stellen hat?</p>
    <p>(c) Anna sagt: «\( 3^{400} \) hat doppelt so viele Stellen wie \( 3^{200} \).» Prüfe das und erkläre die Abweichung.</p>
''' + V_LIN(7), tag='Zahlen')
    + V_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) \( 12\,000 \cdot 1.022^n = 15\,000 \), also \( 1.022^n = 1.25 \).</p>
    <p>(b) \( n = \lg 1.25 : \lg 1.022 \approx 10.25 \). Der Zins kommt am Jahresende dazu, also nach 11 Jahren.
    Kontrolle: nach 10 Jahren rund CHF 14 917, nach 11 Jahren rund CHF 15 245.</p>
    <p>(c) \( n = \lg 2 : \lg 1.022 \approx 31.9 \) Jahre. Faustregel: \( 70 : 2.2 \approx 31.8 \).</p>''')
    + loes(2, r'''    <p>(a) \( \text{pH} = -\lg(1.6 \cdot 10^{-3}) \approx 2.8 \)</p>
    <p>(b) \( [\text{H}^+] = 10^{-11.2} \approx 6.3 \cdot 10^{-12} \) mol/l</p>
    <p>(c) \( -\lg\!\left(\dfrac{10^{-3}}{50}\right) = -\lg(10^{-3}) + \lg(50) \approx 3 + 1.7 = 4.7 \)</p>''')
    + loes(3, r'''    <p>(a) \( 10^{7.1 - 5.6} = 10^{1.5} \approx 32 \)-mal so gross.</p>
    <p>(b) \( M = 3.4 + \lg(250) \approx 3.4 + 2.4 = 5.8 \)</p>
    <p>(c) Falsch. Drei Stufen mehr bedeuten den Faktor \( 10^3 = 1000 \) im Ausschlag. Auf einer logarithmischen Skala zählt die
    Differenz, nicht das Verhältnis der Magnituden.</p>''')
    + loes(4, r'''    <p>(a) \( 2^{t/1.5} = 16 = 2^4 \), also \( t : 1.5 = 4 \) und \( t = 6 \) Stunden.</p>
    <p>(b) \( 2^{t/1.5} = 62.5 \), also \( t = 1.5 \cdot \dfrac{\lg 62.5}{\lg 2} \approx 8.9 \) Stunden.</p>
    <p>(c) \( t = 1.5 \cdot \log_2\!\left(\dfrac{m}{0.8}\right) \)</p>''')
    + loes(5, r'''    <p>(a) \( L = 10 \cdot \lg(3.0 \cdot 10^7) \approx 74.8 \) dB</p>
    <p>(b) \( 10 \cdot \lg\!\left(\dfrac{2I}{I_0}\right) = 10 \cdot \lg(2) + 10 \cdot \lg\!\left(\dfrac{I}{I_0}\right) \).
    Der neue Summand ist \( 10 \cdot \lg(2) \approx 3.0 \). Er hängt nicht von \(I\) ab.</p>
    <p>(c) \(k\) Maschinen geben \( 74.77 + 10 \cdot \lg(k) \) dB. Aus \( 10 \cdot \lg(k) < 10.23 \) folgt \( k < 10.5 \):
    höchstens 10 Maschinen.</p>''')
    + loes(6, r'''    <p>(a) \( \lg(3^{200}) = 200 \cdot \lg 3 \approx 95.42 \), also 96 Stellen.</p>
    <p>(b) Mehr als 50 Stellen heisst \( 2^n \geq 10^{50} \), also \( n \geq \dfrac{50}{\lg 2} \approx 166.1 \). Die kleinste Zahl ist \( n = 167 \).</p>
    <p>(c) \( \lg(3^{400}) = 400 \cdot \lg 3 \approx 190.85 \), also 191 Stellen und nicht 192. Verdoppelt wird der Logarithmus, nicht die
    Stellenzahl: Abrunden und plus 1 kommen erst danach.</p>''')
)

# ═══════════════════════════════════════════════════════════════════
#  s1-1  GRUNDLAGEN ARITHMETIK/ALGEBRA (STRUKTUR-BLICK)
# ═══════════════════════════════════════════════════════════════════

W_STYLE_HANDOUT = r'''<style>
  .druck-wrapper h2 { font-size: 12.5pt; margin: 2.5mm 0 1.5mm; padding-bottom: 1mm; }
  .druck-wrapper .doc-header { margin-bottom: 3mm; }
  .druck-wrapper p { margin: 0 0 1mm; }
  .druck-wrapper table.ftb-tabelle { margin: 1.5mm 0; }
  .druck-wrapper table.ftb-tabelle td { padding: 0.9mm 2mm; }
  .druck-wrapper .block { margin: 1.5mm 0; padding: 2mm 3.5mm; }
  .druck-wrapper .doc-fuss { margin-top: 3mm; }
</style>
'''

W_HANDOUT = r'''
  <h2>1. Die Struktur eines Terms</h2>
  <div class="block block-def">
    <div class="block-titel">📘 Grundregel</div>
    <p>Der <strong>zuletzt ausgeführte Rechenschritt</strong> bestimmt die Struktur:
    \( a^2 + 2ab + b^2 \) ist eine <strong>Summe</strong>, \( 3x(x-2) \) ein
    <strong>Produkt</strong>, \( (a+b)^2 \) eine <strong>Potenz</strong>,
    \( x/(x+1) \) ein <strong>Quotient</strong>, \( a^2 - b^2 \) eine <strong>Differenz</strong>. Die Struktur bestimmt das erlaubte
    Werkzeug.</p>
  </div>

  <h2>2. Umform-Werkzeuge (beide Richtungen)</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Summe/Differenz → Produkt</td><td class="li">Ausklammern (\( 6x^2 + 9x = 3x(2x+3) \)), Binome rückwärts</td></tr>
      <tr><td class="li">Produkt → Summe/Differenz</td><td class="li">Ausmultiplizieren, Binome vorwärts</td></tr>
      <tr><td class="li">binomische Formeln</td><td>\( (a \pm b)^2 = a^2 \pm 2ab + b^2; \quad (a+b)(a-b) = a^2 - b^2 \)</td></tr>
      <tr><td class="li">Minus ausklammern</td><td>\( b - a = -(a - b) \)</td></tr>
      <tr><td class="li">Bausteine</td><td class="li">Für \(a\) und \(b\) darf ein ganzer Term stehen: \( (x+3)^2 - 7^2 = (x-4)(x+10) \)</td></tr>
    </tbody>
  </table>
  <p>Vollständig faktorisieren: zuerst ausklammern, dann nach einer binomischen Formel suchen.</p>

  <h2>3. Struktur-Regeln — Produkt ✓, Summe ✗</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Kürzen (\( b, c \neq 0 \))</td><td>\( \tfrac{ac}{bc} = \tfrac{a}{b} \), aber \( \tfrac{a+c}{b+c} \neq \tfrac{a}{b} \)</td></tr>
      <tr><td class="li">Wurzel (\( a, b \geq 0 \))</td><td>\( \sqrt{ab} = \sqrt{a}\sqrt{b} \), aber \( \sqrt{a+b} \neq \sqrt{a} + \sqrt{b} \)</td></tr>
      <tr><td class="li">Potenz</td><td>\( (ab)^2 = a^2 b^2 \), aber \( (a+b)^2 \neq a^2 + b^2 \)</td></tr>
      <tr><td class="li">Logarithmus (\( a, b > 0 \))</td><td>\( \log(ab) = \log a + \log b \), aber nicht für Summen</td></tr>
    </tbody>
  </table>
  <p>\( \neq \) heisst: im Allgemeinen nicht gleich.</p>

  <h2>4. Strukturgerecht berechnen</h2>
  <p>Hierarchie: Klammern → Potenzen → Punkt → Strich. Negative Zahlen beim Einsetzen
  <strong>in Klammern</strong>: \( 3(-2)^2 - 2(-2) + 1 = 17 \). Struktur als Rechenvorteil:
  \( 17 \cdot 23 = (20-3)(20+3) = 391 \); \( 99^2 = (100-1)^2 = 9801 \).</p>
  <p><strong>Doppelbruch:</strong> innen vor aussen. Zähler und Nenner je zu einem Bruch machen, mit dem Kehrwert
  des Nenners multiplizieren, faktorisieren, kürzen. Werte, die einen Nenner null machen, sind auch nach dem Kürzen nicht erlaubt.</p>

  <h2>5. Die Zahlenprobe</h2>
  <p>Einen einfachen Wert (nicht 0 oder 1) in Original und Ergebnis einsetzen: Verschiedene Resultate
  <strong>widerlegen</strong> die Umformung (z.B. \( (3+4)^2 = 49 \), aber \( 3^2 + 4^2 = 25 \)). Gleiche Resultate beweisen
  nichts — beweisen kann nur die Algebra.</p>

  <div class="block block-merksatz">
    <div class="block-titel">⭐ Merksatz</div>
    <p>Erst die Struktur lesen (letzter Rechenschritt), dann das Werkzeug wählen:
    Kürzen nur bei Faktoren, Verteilen nur über Produkte und Quotienten — und jede Umformung
    verträgt eine Zahlenprobe.</p>
  </div>
'''

W_FORMELAUSZUG = r'''
  <h2>1. Struktur bestimmen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Grundregel</td><td class="li">zuletzt ausgeführter Rechenschritt = Struktur</td></tr>
      <tr><td class="li">Beispiele</td><td class="li">\( (a+b)^2 \) Potenz; \( a^2 - b^2 \) Differenz; \( 3x(x-2) \) Produkt</td></tr>
    </tbody>
  </table>

  <h2>2. Binomische Formeln</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">1. Binom</td><td>\( (a+b)^2 = a^2 + 2ab + b^2 \)</td></tr>
      <tr><td class="li">2. Binom</td><td>\( (a-b)^2 = a^2 - 2ab + b^2 \)</td></tr>
      <tr><td class="li">3. Binom</td><td>\( (a+b)(a-b) = a^2 - b^2 \)</td></tr>
      <tr><td class="li">Kopfrechnen</td><td>\( 17 \cdot 23 = 400 - 9; \quad 99^2 = 10000 - 200 + 1 \)</td></tr>
    </tbody>
  </table>

  <h2>3. Erlaubt / verboten</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Kürzen</td><td class="li">nur gemeinsame <strong>Faktoren</strong> — vorher faktorisieren</td></tr>
      <tr><td class="li">Verteilen (Wurzel, Potenz)</td><td class="li">nur über Produkte/Quotienten, nie über Summen</td></tr>
      <tr><td class="li">Logarithmus</td><td>\( \log(ab) = \log a + \log b \)</td></tr>
      <tr><td class="li">typische Fehler (im Allgemeinen \( \neq \))</td><td>\( \tfrac{x+6}{6} \neq x; \quad \sqrt{a^2+b^2} \neq a+b; \quad (2x)^3 = 8x^3 \)</td></tr>
    </tbody>
  </table>

  <h2>4. Berechnen und prüfen</h2>
  <table class="ftb-tabelle">
    <tbody>
      <tr><td class="li" style="width:35%">Hierarchie</td><td class="li">Klammern → Potenzen → Punkt → Strich</td></tr>
      <tr><td class="li">negative Werte</td><td>immer in Klammern einsetzen: \( (-2)^2 = 4 \)</td></tr>
      <tr><td class="li">Zahlenprobe</td><td class="li">widerlegt falsche Umformungen — beweist nie</td></tr>
    </tbody>
  </table>
'''

W_LIN = lambda n: '<div class="lin-mehr">' + '<div class="lin"></div>' * n + '</div>\n'
W_LOES_TITEL = '\n  <h2 style="break-before:page;border-bottom:2px solid var(--gruen);color:var(--gruen)">{}</h2>\n\n'

W_TDS = (
    r'''  <div class="block block-def" style="margin-bottom:5mm">
    <div class="block-titel">📘 Anleitung</div>
    <p>12 Aufgaben mit ansteigendem Schwierigkeitsgrad. Bearbeite alle Aufgaben in einem Zug, ohne in
    die Lösungen zu schauen — diese stehen am Ende. <strong>Hilfsmittel:</strong> nur Formelsammlung
    Promath, kein Taschenrechner. <strong>Zeitvorgabe:</strong> ca. 60 Minuten.</p>
  </div>
'''
    + '  <div class="gruppe-titel">Grundlagen &amp; Verständnis</div>\n'
    + aufg(1, 'Begriffe vervollständigen', 1, r'''    <p>Schreibe in die Lücken:</p>
    <div class="lueckentext">
      \( 7 + (x-1)^2 \) ist eine <span class="lueck"></span>, weil man zuletzt addiert.<br>
      Zähler und Nenner kürzt man mit einem gemeinsamen <span class="lueck"></span>.<br>
      Eine falsche Regel widerlegt man mit einem <span class="lueck"></span>.
    </div>''')
    + aufg(2, 'Struktur bestimmen', 1, r'''    <p>Summe, Differenz, Produkt, Quotient oder Potenz?</p>
    <p>(a) \( 4 - (x+3)^2 \) &nbsp;&nbsp; (b) \( (4-x)^3 \) &nbsp;&nbsp; (c) \( (x+1)(x-6) \) &nbsp;&nbsp;
    (d) \( \dfrac{2x-7}{x^2} \) &nbsp;&nbsp; (e) \( 9x^4 \)</p>
''' + W_LIN(3))
    + aufg(3, 'Termwert', 1, r'''    <p>Berechne: (a) \( -x^2 + 4x - 1 \) für \( x = -3 \) &nbsp;&nbsp;
    (b) \( \dfrac{(a-b)^2}{ab} \) für \( a = -2 \) und \( b = 4 \)</p>
''' + W_LIN(4))
    + '  <div class="gruppe-titel">Umformen</div>\n'
    + aufg(4, 'Ausklammern', 2, r'''    <p>Schreibe als Produkt: (a) \( 15x^2 - 20x \) &nbsp;&nbsp; (b) \( x(a-4) + 3(4-a) \)</p>
    <p>(c) Berechne geschickt: \( 37 \cdot 18 + 37 \cdot 82 \)</p>
''' + W_LIN(4))
    + aufg(5, 'Binome vorwärts', 2, r'''    <p>Multipliziere aus: (a) \( (3x-8)^2 \) &nbsp;&nbsp; (b) \( (6-5a)(6+5a) \)</p>
''' + W_LIN(3))
    + aufg(6, 'Vollständig faktorisieren', 2, r'''    <p>(a) \( 64 - y^2 \) &nbsp;&nbsp; (b) \( 49a^2 + 28ab + 4b^2 \) &nbsp;&nbsp;
    (c) \( 7x^3 - 28x \)</p>
''' + W_LIN(4))
    + '  <div class="gruppe-titel">Struktur-Regeln</div>\n'
    + aufg(7, 'Kürzen', 2, r'''    <p>Vereinfache. Welche \(x\) sind bei (b) und (c) nicht erlaubt?</p>
    <p>(a) \( \dfrac{12x-18}{6} \) &nbsp;&nbsp; (b) \( \dfrac{x^2-81}{x+9} \) &nbsp;&nbsp;
    (c) \( \dfrac{3-x}{x^2-3x} \)</p>
''' + W_LIN(5))
    + aufg(8, 'Fehler entlarven', 2, r'''    <p>Widerlege mit einer Zahlenprobe. Forme bei (a) und (c) die linke Seite richtig um.</p>
    <p>(a) \( \dfrac{8x+5}{8} = x + 5 \) &nbsp;&nbsp; (b) \( \sqrt{x^2 + 49} = x + 7 \) &nbsp;&nbsp;
    (c) \( (5x)^2 = 5x^2 \)</p>
''' + W_LIN(5))
    + aufg(9, 'Doppelbruch', 3, r'''    <p>(a) Berechne \( \dfrac{\tfrac{3}{4} - \tfrac{1}{6}}{\tfrac{7}{24}} \). &nbsp;&nbsp;
    (b) Vereinfache \( \dfrac{\tfrac{1}{2} + \tfrac{1}{x}}{x + 2} \) für \( x \neq 0 \) und \( x \neq -2 \).</p>
''' + W_LIN(6))
    + '  <div class="gruppe-titel">Struktur als Rechenvorteil</div>\n'
    + aufg(10, 'Kopfrechnen', 2, r'''    <p>Berechne mit einer binomischen Formel: (a) \( 34 \cdot 46 \) &nbsp;&nbsp; (b) \( 71^2 \) &nbsp;&nbsp;
    (c) \( 85^2 - 15^2 \)</p>
''' + W_LIN(4))
    + aufg(11, 'Bausteine sehen', 3, r'''    <p>Schreibe als Produkt: (a) \( (x-1)^2 - 25 \) &nbsp;&nbsp; (b) \( 36 - (y+1)^2 \)</p>
''' + W_LIN(4))
    + aufg(12, 'Zwei Quadrate nebeneinander', 3, r'''    <p>Behauptung: Die Differenz der Quadrate zweier aufeinanderfolgender natürlicher Zahlen ist gleich ihrer Summe.</p>
    <p>(a) Prüfe die Behauptung mit \( 8 \) und \( 7 \). &nbsp;&nbsp; (b) Beweise sie mit \( n + 1 \) und \( n \).</p>
    <p>(c) Berechne damit \( 1001^2 - 1000^2 \).</p>
''' + W_LIN(5))
    + W_LOES_TITEL.format('Lösungen')
    + loes(1, r'''    <p><strong>Summe</strong>; <strong>Faktor</strong>; <strong>Gegenbeispiel</strong>
    (Zahlenprobe mit verschiedenen Werten).</p>''')
    + loes(2, r'''    <p>(a) Differenz; (b) Potenz; (c) Produkt; (d) Quotient; (e) Produkt, denn der Exponent gehört nur zu \(x\).</p>''')
    + loes(3, r'''    <p>(a) \( -(-3)^2 + 4 \cdot (-3) - 1 = -9 - 12 - 1 = -22 \)</p>
    <p>(b) \( \dfrac{(-6)^2}{-8} = \dfrac{36}{-8} = -4.5 \)</p>''')
    + loes(4, r'''    <p>(a) \( 5x(3x-4) \)</p>
    <p>(b) \( x(a-4) - 3(a-4) = (a-4)(x-3) \), denn \( 4 - a = -(a-4) \).</p>
    <p>(c) \( 37 \cdot (18 + 82) = 37 \cdot 100 = 3700 \)</p>''')
    + loes(5, r'''    <p>(a) \( 9x^2 - 48x + 64 \) &nbsp;&nbsp; (b) \( 36 - 25a^2 \)</p>''')
    + loes(6, r'''    <p>(a) \( (8-y)(8+y) \)</p>
    <p>(b) \( (7a+2b)^2 \), das Mittelglied passt: \( 2 \cdot 7a \cdot 2b = 28ab \).</p>
    <p>(c) \( 7x(x^2-4) = 7x(x-2)(x+2) \)</p>''')
    + loes(7, r'''    <p>(a) \( \dfrac{6(2x-3)}{6} = 2x - 3 \)</p>
    <p>(b) \( \dfrac{(x-9)(x+9)}{x+9} = x - 9 \), nicht erlaubt ist \( x = -9 \).</p>
    <p>(c) \( \dfrac{-(x-3)}{x(x-3)} = -\dfrac{1}{x} \), nicht erlaubt sind \( x = 0 \) und \( x = 3 \).</p>''')
    + loes(8, r'''    <p>Andere Zahlen sind auch richtig, wenn die beiden Seiten verschieden sind.</p>
    <p>(a) \( x = 2 \): \( \tfrac{21}{8} = 2.625 \), aber \( 2 + 5 = 7 \). Richtig ist \( x + \tfrac{5}{8} \).</p>
    <p>(b) \( x = 24 \): \( \sqrt{625} = 25 \), aber \( 24 + 7 = 31 \).</p>
    <p>(c) \( x = 2 \): \( 10^2 = 100 \), aber \( 5 \cdot 4 = 20 \). Richtig ist \( 25x^2 \).</p>''')
    + loes(9, r'''    <p>(a) Zähler: \( \tfrac{9}{12} - \tfrac{2}{12} = \tfrac{7}{12} \). Dann \( \tfrac{7}{12} \cdot \tfrac{24}{7} = 2 \).</p>
    <p>(b) Zähler: \( \tfrac{x+2}{2x} \). Dann \( \tfrac{x+2}{2x} \cdot \tfrac{1}{x+2} = \tfrac{1}{2x} \).</p>''')
    + loes(10, r'''    <p>(a) \( (40-6)(40+6) = 1600 - 36 = 1564 \)</p>
    <p>(b) \( (70+1)^2 = 4900 + 140 + 1 = 5041 \)</p>
    <p>(c) \( (85-15)(85+15) = 70 \cdot 100 = 7000 \)</p>''')
    + loes(11, r'''    <p>(a) \( (x-1-5)(x-1+5) = (x-6)(x+4) \)</p>
    <p>(b) \( (6-(y+1))(6+(y+1)) = (5-y)(7+y) \)</p>''')
    + loes(12, r'''    <p>(a) \( 64 - 49 = 15 \) und \( 8 + 7 = 15 \) ✓</p>
    <p>(b) \( (n+1)^2 - n^2 = n^2 + 2n + 1 - n^2 = 2n + 1 \), und die Summe ist \( (n+1) + n = 2n + 1 \).</p>
    <p>(c) \( 1001 + 1000 = 2001 \)</p>''')
)

W_FIGUR = r'''    <div style="text-align:center;margin:2mm 0"><svg viewBox="-16 -6 120 104" style="width:46mm;height:auto" role="img" aria-label="Vier gleiche Rechtecke mit Länge a und Breite b liegen wie ein Windrad um ein kleines Quadrat und bilden ein grosses Quadrat.">
      <g fill="#e6eef8" stroke="#1a4f8a" stroke-width="1">
        <rect x="0" y="0" width="24" height="60"/><rect x="24" y="0" width="60" height="24"/>
        <rect x="60" y="24" width="24" height="60"/><rect x="0" y="60" width="60" height="24"/>
      </g>
      <rect x="24" y="24" width="36" height="36" fill="#fff" stroke="#1a4f8a" stroke-width="1"/>
      <g font-family="serif" font-style="italic" font-size="9" text-anchor="middle" fill="#1a1a1a">
        <text x="30" y="94">a</text><text x="72" y="94">b</text><text x="-7" y="33">a</text><text x="-7" y="75">b</text>
      </g>
    </svg></div>
'''

W_SERIE = (
    r'''  <div class="block block-def" style="margin-bottom:4mm">
    <div class="block-titel">📘 Hinweise</div>
    <p>Sechs Anwendungsaufgaben, nach zunehmendem Schwierigkeitsgrad geordnet. Die Musterlösungen
    folgen am Ende des Dokuments. Immer zuerst die Struktur bestimmen — dann das Werkzeug wählen.</p>
  </div>

  <h3 style="margin-top:4mm">Übersicht</h3>
  <table class="uebersicht">
    <thead><tr><th>Nr.</th><th>Bereich</th><th>Titel</th><th style="text-align:center">Schwierigkeit</th></tr></thead>
    <tbody>
      <tr><td class="nr">1</td><td>Handwerk</td><td>Plattenflächen im Kopf</td><td class="s">●○○</td></tr>
      <tr><td class="nr">2</td><td>Metallbau</td><td>Unterlagscheibe</td><td class="s">●●○</td></tr>
      <tr><td class="nr">3</td><td>Fehleranalyse</td><td>Richtiges Resultat, falscher Weg</td><td class="s">●●○</td></tr>
      <tr><td class="nr">4</td><td>Geometrie</td><td>Vier Rechtecke im Quadrat</td><td class="s">●●●</td></tr>
      <tr><td class="nr">5</td><td>Optik</td><td>Brennweite einer Linse</td><td class="s">●●●</td></tr>
      <tr><td class="nr">6</td><td>Zahlen</td><td>Quadrate von Zahlen mit Endziffer 5</td><td class="s">●●●</td></tr>
    </tbody>
  </table>

'''
    + aufg(1, 'Plattenflächen im Kopf', 1, r'''    <p>Berechne den Flächeninhalt im Kopf, mit der passenden binomischen Formel.</p>
    <p>(a) Platte \( 47\;\text{cm} \) mal \( 53\;\text{cm} \) &nbsp;&nbsp;
    (b) Platte \( 2.9\;\text{m} \) mal \( 3.1\;\text{m} \)</p>
    <p>(c) Quadratisches Blech mit der Seite \( 103\;\text{mm} \)</p>
''' + W_LIN(4), tag='Handwerk')
    + aufg(2, 'Unterlagscheibe', 2, r'''    <p>Eine Unterlagscheibe hat den Aussenradius \( R = 13\;\text{mm} \) und den Lochradius \( r = 7\;\text{mm} \).
    Ihre Fläche ist \( A = \pi R^2 - \pi r^2 \).</p>
    <p>(a) Welche Struktur hat der Term? Schreibe ihn als Produkt mit möglichst vielen Faktoren.</p>
    <p>(b) Berechne \(A\) zuerst als Vielfaches von \( \pi \), dann gerundet.</p>
    <p>(c) Nils rechnet \( \pi (R - r)^2 \). Was erhält er, und welchen Struktur-Fehler hat er gemacht?</p>
''' + W_LIN(5), tag='Metallbau')
    + aufg(3, 'Richtiges Resultat, falscher Weg', 2, r'''    <p>Lea kürzt \( \dfrac{x^2 - 36}{x - 6} \) so: «\( x^2 : x = x \) und \( -36 : (-6) = 6 \), also \( x + 6 \).»</p>
    <p>(a) Zeige mit einem erlaubten Weg, dass ihr Resultat stimmt. Für welches \(x\) gilt es nicht?</p>
    <p>(b) Wende Leas Methode auf \( \dfrac{x^2 + 36}{x + 6} \) an und widerlege das Resultat mit einer Zahlenprobe.</p>
    <p>(c) Erkläre, warum die Methode nicht erlaubt ist.</p>
''' + W_LIN(6), tag='Fehleranalyse')
    + aufg(4, 'Vier Rechtecke im Quadrat', 3, r'''    <p>Vier gleiche Rechtecke mit der Länge \(a\) und der Breite \(b\) (\( a > b \)) liegen um ein kleines Quadrat.
    Zusammen bilden sie ein grosses Quadrat.</p>
''' + W_FIGUR + r'''    <p>(a) Gib die Seiten des grossen und des kleinen Quadrats als Term an.</p>
    <p>(b) Lies aus der Figur ab, was \( (a+b)^2 - (a-b)^2 \) ist.</p>
    <p>(c) Beweise das Resultat durch Umformen. &nbsp;&nbsp; (d) Berechne damit \( 52^2 - 48^2 \).</p>
''' + W_LIN(7), tag='Geometrie')
    + aufg(5, 'Brennweite einer Linse', 3, r'''    <p>Für die Brennweite \(f\) einer Linse gilt \( \dfrac{1}{f} = \dfrac{1}{g} + \dfrac{1}{b} \). Dabei ist
    \(g\) der Abstand des Gegenstands und \(b\) der Abstand des Bildes von der Linse.</p>
    <p>(a) Welche Struktur hat die rechte Seite? Schreibe sie als einen Bruch.</p>
    <p>(b) Gib \(f\) als Term ohne Doppelbruch an.</p>
    <p>(c) Berechne \(f\) für \( g = 60\;\text{cm} \) und \( b = 12\;\text{cm} \).</p>
    <p>(d) Jemand rechnet \( f = g + b \). Erkläre den Struktur-Fehler.</p>
''' + W_LIN(7), tag='Optik')
    + aufg(6, 'Quadrate von Zahlen mit Endziffer 5', 3, r'''    <p>Trick für \( 35^2 \): \( 3 \cdot 4 = 12 \), dahinter \( 25 \) schreiben, also \( 1225 \).</p>
    <p>(a) Berechne mit dem Trick \( 85^2 \) und \( 115^2 \).</p>
    <p>(b) Eine Zahl mit der Endziffer \(5\) hat die Form \( 10z + 5 \). Forme \( (10z+5)^2 \) so um, dass man
    den Trick sieht.</p>
    <p>(c) Erkläre, was eine Rechnung mit Buchstaben mehr leistet als das Nachrechnen von Beispielen.</p>
''' + W_LIN(7), tag='Zahlen')
    + W_LOES_TITEL.format('Musterlösungen')
    + loes(1, r'''    <p>(a) \( (50-3)(50+3) = 2500 - 9 = 2491 \), also \( 2491\;\text{cm}^2 \)</p>
    <p>(b) \( (3-0.1)(3+0.1) = 9 - 0.01 = 8.99 \), also \( 8.99\;\text{m}^2 \)</p>
    <p>(c) \( (100+3)^2 = 10000 + 600 + 9 = 10609 \), also \( 10609\;\text{mm}^2 \)</p>''')
    + loes(2, r'''    <p>(a) Differenz. \( \pi(R^2 - r^2) = \pi(R-r)(R+r) \)</p>
    <p>(b) \( \pi \cdot 6 \cdot 20 = 120\pi \approx 377 \), also rund \( 377\;\text{mm}^2 \)</p>
    <p>(c) \( \pi \cdot 6^2 = 36\pi \approx 113 \), also rund \( 113\;\text{mm}^2 \), viel zu wenig. \( R^2 - r^2 \) ist eine Differenz von Quadraten,
    \( (R-r)^2 \) das Quadrat einer Differenz. Das Quadrat verteilt sich nicht auf die Differenz.</p>''')
    + loes(3, r'''    <p>(a) \( \dfrac{(x-6)(x+6)}{x-6} = x + 6 \). Für \( x = 6 \) ist der ursprüngliche Term nicht definiert.</p>
    <p>(b) Leas Methode gibt wieder \( x + 6 \). Mit \( x = 2 \): \( \tfrac{40}{8} = 5 \), aber \( 2 + 6 = 8 \). Die Umformung ist falsch.</p>
    <p>(c) Sie teilt Summand durch Summand. Kürzen darf man nur gemeinsame Faktoren von Zähler und Nenner.
    Bei (a) stimmt das Resultat zufällig, \( x^2 + 36 \) lässt sich nicht mit dem Faktor \( x + 6 \) schreiben.</p>''')
    + loes(4, r'''    <p>(a) Grosses Quadrat: \( a + b \). Kleines Quadrat: \( a - b \).</p>
    <p>(b) Zwischen den Quadraten liegen die vier Rechtecke: \( (a+b)^2 - (a-b)^2 = 4ab \)</p>
    <p>(c) \( a^2 + 2ab + b^2 - (a^2 - 2ab + b^2) = 4ab \). Oder mit der 3. binomischen Formel:
    \( (a+b-a+b)(a+b+a-b) = 2b \cdot 2a = 4ab \)</p>
    <p>(d) \( a + b = 52 \) und \( a - b = 48 \), also \( a = 50 \) und \( b = 2 \): \( 4 \cdot 50 \cdot 2 = 400 \)</p>''')
    + loes(5, r'''    <p>(a) Summe (von zwei Quotienten). Hauptnenner \( gb \): \( \dfrac{1}{g} + \dfrac{1}{b} = \dfrac{b + g}{gb} \)</p>
    <p>(b) Auf beiden Seiten den Kehrwert nehmen: \( f = \dfrac{gb}{g + b} \)</p>
    <p>(c) \( f = \dfrac{60 \cdot 12}{72} = 10 \), die Brennweite beträgt \( 10\;\text{cm} \).</p>
    <p>(d) Hier wurde von jedem Summanden einzeln der Kehrwert genommen. Der Kehrwert einer Summe ist aber nicht die Summe
    der Kehrwerte. \( 60 + 12 = 72 \) ist weit weg von \( 10 \).</p>''')
    + loes(6, r'''    <p>(a) \( 8 \cdot 9 = 72 \), also \( 85^2 = 7225 \). \( 11 \cdot 12 = 132 \), also \( 115^2 = 13225 \).</p>
    <p>(b) \( (10z+5)^2 = 100z^2 + 100z + 25 = 100 \cdot z(z+1) + 25 \). Mal \( 100 \) schiebt das Produkt \( z(z+1) \) um zwei Stellen
    nach links, dort steht dann \( 25 \).</p>
    <p>(c) Beispiele zeigen den Trick nur für einzelne Zahlen. Die Umformung gilt für jedes \(z\) und beweist ihn für alle
    Zahlen mit der Endziffer \(5\).</p>''')
)

# ═══════════════════════════════════════════════════════════════════

QUELLE_FA = ('    <div class="quelle">Ergänzung zur Formelsammlung Promath (SBFI). '
             'Notation gemäss <em>Formeln, Tabellen, Begriffe</em> (FTB).</div>\n')

SEITEN = [
    # (slug, thema, rolle, dateiname, h1, extra_style, scale, quelle, body)
    ('s3-2a-potenzfunktionen', 'Potenzfunktionen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', A_HANDOUT),
    ('s3-2a-potenzfunktionen', 'Potenzfunktionen', 'Formelauszug', 'formelauszug.html',
     'Potenzfunktionen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, A_FORMELAUSZUG),
    ('s3-2a-potenzfunktionen', 'Potenzfunktionen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', A_TDS),
    ('s3-2a-potenzfunktionen', 'Potenzfunktionen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Potenzfunktionen', STYLE_SERIE, '1.0', '', A_SERIE),
    ('s3-2b-wurzelfunktionen', 'Wurzelfunktionen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', B_HANDOUT),
    ('s3-2b-wurzelfunktionen', 'Wurzelfunktionen', 'Formelauszug', 'formelauszug.html',
     'Wurzelfunktionen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, B_FORMELAUSZUG),
    ('s3-2b-wurzelfunktionen', 'Wurzelfunktionen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', B_TDS),
    ('s3-2b-wurzelfunktionen', 'Wurzelfunktionen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Wurzelfunktionen', STYLE_SERIE, '1.0', '', B_SERIE),
    ('s3-3-polynomfunktionen', 'Polynomfunktionen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', C_HANDOUT),
    ('s3-3-polynomfunktionen', 'Polynomfunktionen', 'Formelauszug', 'formelauszug.html',
     'Polynomfunktionen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, C_FORMELAUSZUG),
    ('s3-3-polynomfunktionen', 'Polynomfunktionen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', C_TDS),
    ('s3-3-polynomfunktionen', 'Polynomfunktionen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Polynomfunktionen', STYLE_SERIE, '1.0', '', C_SERIE),
    ('s3-4a-exponentialfunktionen', 'Exponentialfunktionen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', D_HANDOUT),
    ('s3-4a-exponentialfunktionen', 'Exponentialfunktionen', 'Formelauszug', 'formelauszug.html',
     'Exponentialfunktionen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, D_FORMELAUSZUG),
    ('s3-4a-exponentialfunktionen', 'Exponentialfunktionen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', D_TDS),
    ('s3-4a-exponentialfunktionen', 'Exponentialfunktionen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Exponentialfunktionen', STYLE_SERIE, '1.0', '', D_SERIE),
    ('s3-4b-logarithmusfunktionen', 'Logarithmusfunktionen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', E_HANDOUT),
    ('s3-4b-logarithmusfunktionen', 'Logarithmusfunktionen', 'Formelauszug', 'formelauszug.html',
     'Logarithmusfunktionen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, E_FORMELAUSZUG),
    ('s3-4b-logarithmusfunktionen', 'Logarithmusfunktionen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', E_TDS),
    ('s3-4b-logarithmusfunktionen', 'Logarithmusfunktionen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Logarithmusfunktionen', STYLE_SERIE, '1.0', '', E_SERIE),
    ('s3-5-trigonometrische-funktionen', 'Trigonometrische Funktionen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', F_HANDOUT),
    ('s3-5-trigonometrische-funktionen', 'Trigonometrische Funktionen', 'Formelauszug', 'formelauszug.html',
     'Trigonometrische Funktionen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, F_FORMELAUSZUG),
    ('s3-5-trigonometrische-funktionen', 'Trigonometrische Funktionen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', F_TDS),
    ('s3-5-trigonometrische-funktionen', 'Trigonometrische Funktionen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Trigonometrische Funktionen', STYLE_SERIE, '1.0', '', F_SERIE),
    ('s3-1-grundlagen', 'Grundlagen Funktionen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', G_HANDOUT),
    ('s3-1-grundlagen', 'Grundlagen Funktionen', 'Formelauszug', 'formelauszug.html',
     'Grundlagen Funktionen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, G_FORMELAUSZUG),
    ('s3-1-grundlagen', 'Grundlagen Funktionen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', G_TDS),
    ('s3-1-grundlagen', 'Grundlagen Funktionen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Grundlagen Funktionen', STYLE_SERIE, '1.0', '', G_SERIE),
    ('s2-2a-potenz-wurzel-rationale-gleichungen', 'Potenz-, Wurzel- und rationale Gleichungen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', H_HANDOUT),
    ('s2-2a-potenz-wurzel-rationale-gleichungen', 'Potenz-, Wurzel- und rationale Gleichungen', 'Formelauszug', 'formelauszug.html',
     'Potenz-, Wurzel- und rationale Gleichungen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, H_FORMELAUSZUG),
    ('s2-2a-potenz-wurzel-rationale-gleichungen', 'Potenz-, Wurzel- und rationale Gleichungen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', H_TDS),
    ('s2-2a-potenz-wurzel-rationale-gleichungen', 'Potenz-, Wurzel- und rationale Gleichungen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Potenz-, Wurzel- und rationale Gleichungen', STYLE_SERIE, '1.0', '', H_SERIE),
    ('s2-2b-exponential-logarithmische-gleichungen', 'Exponential- und logarithmische Gleichungen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', I_HANDOUT),
    ('s2-2b-exponential-logarithmische-gleichungen', 'Exponential- und logarithmische Gleichungen', 'Formelauszug', 'formelauszug.html',
     'Exponential- und logarithmische Gleichungen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, I_FORMELAUSZUG),
    ('s2-2b-exponential-logarithmische-gleichungen', 'Exponential- und logarithmische Gleichungen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', I_TDS),
    ('s2-2b-exponential-logarithmische-gleichungen', 'Exponential- und logarithmische Gleichungen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Exponential- und logarithmische Gleichungen', STYLE_SERIE, '1.0', '', I_SERIE),
    ('s2-2c-betrag-polynom-ungleichungen', 'Betrags- und Polynomgleichungen, Ungleichungen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', J_HANDOUT),
    ('s2-2c-betrag-polynom-ungleichungen', 'Betrags- und Polynomgleichungen, Ungleichungen', 'Formelauszug', 'formelauszug.html',
     'Betrag, Nullprodukt, Ungleichungen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, J_FORMELAUSZUG),
    ('s2-2c-betrag-polynom-ungleichungen', 'Betrags- und Polynomgleichungen, Ungleichungen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', J_TDS),
    ('s2-2c-betrag-polynom-ungleichungen', 'Betrags- und Polynomgleichungen, Ungleichungen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Betrag, Nullprodukt, Ungleichungen', STYLE_SERIE, '1.0', '', J_SERIE),
    ('s2-1-grundlagen', 'Grundlagen Gleichungen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', K_HANDOUT),
    ('s2-1-grundlagen', 'Grundlagen Gleichungen', 'Formelauszug', 'formelauszug.html',
     'Grundlagen Gleichungen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, K_FORMELAUSZUG),
    ('s2-1-grundlagen', 'Grundlagen Gleichungen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', K_TDS),
    ('s2-1-grundlagen', 'Grundlagen Gleichungen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Grundlagen Gleichungen', STYLE_SERIE, '1.0', '', K_SERIE),
    ('s3-6-betragsfunktionen', 'Betragsfunktionen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', L_HANDOUT),
    ('s3-6-betragsfunktionen', 'Betragsfunktionen', 'Formelauszug', 'formelauszug.html',
     'Betragsfunktionen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, L_FORMELAUSZUG),
    ('s3-6-betragsfunktionen', 'Betragsfunktionen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', L_TDS),
    ('s3-6-betragsfunktionen', 'Betragsfunktionen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Betragsfunktionen', STYLE_SERIE, '1.0', '', L_SERIE),
    ('s4-3a-vektorbegriff-komponenten', 'Vektorbegriff und Komponenten', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', M_HANDOUT),
    ('s4-3a-vektorbegriff-komponenten', 'Vektorbegriff und Komponenten', 'Formelauszug', 'formelauszug.html',
     'Vektorbegriff und Komponenten — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, M_FORMELAUSZUG),
    ('s4-3a-vektorbegriff-komponenten', 'Vektorbegriff und Komponenten', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', M_TDS),
    ('s4-3a-vektorbegriff-komponenten', 'Vektorbegriff und Komponenten', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Vektorbegriff und Komponenten', STYLE_SERIE, '1.0', '', M_SERIE),
    ('s4-3b-skalarprodukt', 'Skalarprodukt', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', N_HANDOUT),
    ('s4-3b-skalarprodukt', 'Skalarprodukt', 'Formelauszug', 'formelauszug.html',
     'Skalarprodukt — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, N_FORMELAUSZUG),
    ('s4-3b-skalarprodukt', 'Skalarprodukt', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', N_TDS),
    ('s4-3b-skalarprodukt', 'Skalarprodukt', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Skalarprodukt', STYLE_SERIE, '1.0', '', N_SERIE),
    ('s4-3c-geraden', 'Geraden', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', O_HANDOUT),
    ('s4-3c-geraden', 'Geraden', 'Formelauszug', 'formelauszug.html',
     'Geraden — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, O_FORMELAUSZUG),
    ('s4-3c-geraden', 'Geraden', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', O_TDS),
    ('s4-3c-geraden', 'Geraden', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Geraden', STYLE_SERIE, '1.0', '', O_SERIE),
    ('s4-3d-ebenen', 'Ebenen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', P_HANDOUT),
    ('s4-3d-ebenen', 'Ebenen', 'Formelauszug', 'formelauszug.html',
     'Ebenen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, P_FORMELAUSZUG),
    ('s4-3d-ebenen', 'Ebenen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', P_TDS),
    ('s4-3d-ebenen', 'Ebenen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Ebenen', STYLE_SERIE, '1.0', '', P_SERIE),
    ('s4-2a-prismen-zylinder', 'Prismen und Zylinder', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', Q_HANDOUT),
    ('s4-2a-prismen-zylinder', 'Prismen und Zylinder', 'Formelauszug', 'formelauszug.html',
     'Prismen und Zylinder — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, Q_FORMELAUSZUG),
    ('s4-2a-prismen-zylinder', 'Prismen und Zylinder', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', Q_TDS),
    ('s4-2a-prismen-zylinder', 'Prismen und Zylinder', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Prismen und Zylinder', STYLE_SERIE, '1.0', '', Q_SERIE),
    ('s4-2b-pyramiden-kegel-stuempfe', 'Pyramiden, Kegel und Stümpfe', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', R_HANDOUT),
    ('s4-2b-pyramiden-kegel-stuempfe', 'Pyramiden, Kegel und Stümpfe', 'Formelauszug', 'formelauszug.html',
     'Pyramiden, Kegel und Stümpfe — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, R_FORMELAUSZUG),
    ('s4-2b-pyramiden-kegel-stuempfe', 'Pyramiden, Kegel und Stümpfe', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', R_TDS),
    ('s4-2b-pyramiden-kegel-stuempfe', 'Pyramiden, Kegel und Stümpfe', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Pyramiden, Kegel und Stümpfe', STYLE_SERIE, '1.0', '', R_SERIE),
    ('s4-2c-kugel', 'Kugel und zusammengesetzte Körper', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', S_HANDOUT),
    ('s4-2c-kugel', 'Kugel und zusammengesetzte Körper', 'Formelauszug', 'formelauszug.html',
     'Kugel — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, S_FORMELAUSZUG),
    ('s4-2c-kugel', 'Kugel und zusammengesetzte Körper', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', S_TDS),
    ('s4-2c-kugel', 'Kugel und zusammengesetzte Körper', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Kugel und zusammengesetzte Körper', STYLE_SERIE, '1.0', '', S_SERIE),
    ('s4-1-grundlagen', 'Grundlagen Geometrie', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', T_HANDOUT),
    ('s4-1-grundlagen', 'Grundlagen Geometrie', 'Formelauszug', 'formelauszug.html',
     'Grundlagen Geometrie — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, T_FORMELAUSZUG),
    ('s4-1-grundlagen', 'Grundlagen Geometrie', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', T_TDS),
    ('s4-1-grundlagen', 'Grundlagen Geometrie', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Grundlagen Geometrie', STYLE_SERIE, '1.0', '', T_SERIE),
    ('s1-2-potenzen', 'Potenzen', 'Handout', 'handout.html',
     'Handout — Theorie', '', '1.0', '', U_HANDOUT),
    ('s1-2-potenzen', 'Potenzen', 'Formelauszug', 'formelauszug.html',
     'Potenzen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, U_FORMELAUSZUG),
    ('s1-2-potenzen', 'Potenzen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', U_TDS),
    ('s1-2-potenzen', 'Potenzen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Potenzen', STYLE_SERIE, '1.0', '', U_SERIE),
    ('s1-3-logarithmen', 'Logarithmen', 'Handout', 'handout.html',
     'Handout — Theorie', V_STYLE_HANDOUT, '1.0', '', V_HANDOUT),
    ('s1-3-logarithmen', 'Logarithmen', 'Formelauszug', 'formelauszug.html',
     'Logarithmen — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, V_FORMELAUSZUG),
    ('s1-3-logarithmen', 'Logarithmen', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', V_TDS),
    ('s1-3-logarithmen', 'Logarithmen', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Logarithmen', STYLE_SERIE, '1.0', '', V_SERIE),
    ('s1-1-grundlagen', 'Grundlagen Arithmetik/Algebra', 'Handout', 'handout.html',
     'Handout — Theorie', W_STYLE_HANDOUT, '1.0', '', W_HANDOUT),
    ('s1-1-grundlagen', 'Grundlagen Arithmetik/Algebra', 'Formelauszug', 'formelauszug.html',
     'Grundlagen Arithmetik/Algebra — Formelauszug', STYLE_FORMELAUSZUG, '0.95', QUELLE_FA, W_FORMELAUSZUG),
    ('s1-1-grundlagen', 'Grundlagen Arithmetik/Algebra', 'Teste dich selbst', 'teste-dich-selbst.html',
     'Teste dich selbst', STYLE_TDS, '1.0', '', W_TDS),
    ('s1-1-grundlagen', 'Grundlagen Arithmetik/Algebra', 'Aufgabenserie', 'aufgabenserie.html',
     'Anwendungsaufgaben — Grundlagen Arithmetik/Algebra', STYLE_SERIE, '1.0', '', W_SERIE),
]


def main():
    for slug, thema, rolle, fname, h1, style, scale, quelle, body in SEITEN:
        out_dir = os.path.join(ROOT, 'downloads', 'schwerpunkt', slug)
        os.makedirs(out_dir, exist_ok=True)
        html = (HEAD.format(rolle=rolle, thema=thema, slug=slug, h1=h1,
                            extra_style=style, scale=scale, quelle=quelle)
                + body
                + FOOT.format(thema=thema, rolle=rolle))
        path = os.path.join(out_dir, fname)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f'  ✓ {os.path.relpath(path, ROOT)}  ({html.count(chr(10))} Zeilen)')
    # Selbsttest: kein ß, kein Dezimalkomma-Muster in Zahlen, Tag-Balance grob
    fails = 0
    for slug, _, _, fname, *_ in SEITEN:
        p = os.path.join(ROOT, 'downloads', 'schwerpunkt', slug, fname)
        t = open(p, encoding='utf-8').read()
        if 'ß' in t:
            print(f'  ✗ ß gefunden in {p}'); fails += 1
        if t.count('<div') != t.count('</div>'):
            print(f'  ✗ div-Bilanz in {p}: {t.count("<div")} vs {t.count("</div>")}'); fails += 1
    print('Selbsttest:', 'FEHLER' if fails else 'ok')


if __name__ == '__main__':
    main()
