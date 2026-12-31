#!/usr/bin/env python3
r"""Baut die Lernpfade (lernpfade/*.html): Übungsaufgaben zu einem Teilgebiet in vier Stufen, mit Resultat und Lösungsweg.

Gepflegt werden die Datendateien scripts/lernpfad_<fach><lg>_<nr>.py (Felder: Kopf von lernpfad_s1_3.py). Die Seite ist
ganz generiert; nur die Blöcke SEO und FUSS schreibt build-seo.py, sie werden übernommen. Der Wortlaut der Kompetenzen kommt
aus der Themenseite, die Links «Lernen», «Automatisieren», «Verknüpfen» aus der Kompetenzmatrix (kompetenzen_<…>.py):
Ein neuer Clip oder Trainer steht so an beiden Orten.

  python3 scripts/build-lernpfade.py            schreiben (danach build-seo.py und build-suchindex.py)
  python3 scripts/build-lernpfade.py --check    nur prüfen (so ruft der Pre-Flight es auf)
  python3 scripts/build-lernpfade.py --nur s1_2 eine Datei bauen, auch wenn sie noch nicht in lernpfade_liste.py steht
Welche Lernpfade es gibt, steht in lernpfade_liste.py. Die Übersicht lernpfade.html entsteht aus derselben Liste.
Exit 0 = aktuell, 1 = veraltet, 2 = Fehler (toter Link, Aufgabe ohne Kompetenz, …). Rechnen: scripts/verify_lernpfade.py
"""
import html
import importlib
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
_spec = importlib.util.spec_from_file_location('build_kompetenzen', os.path.join(ROOT, 'scripts', 'build-kompetenzen.py'))
km = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(km)                                     # Links prüfen, Wortlaut lesen, Formeln binden: derselbe Code

from lernpfade_liste import PFADE  # noqa: E402

STUFEN = [('kern', 'Kernaufgaben', 'Kern'), ('vertiefung', 'Vertiefung', 'Vertiefung'),
          ('zusatz', 'Zusatz', 'Zusatz'), ('anwendung', 'Anwendungsaufgaben', 'Anwendung')]
RICHTIG_FALSCH = ['Richtig', 'Falsch']
NIVEAU = ['einfach', 'mittel', 'anspruchsvoll']
# Das Leitprogramm führt selbst durch Theorie und Aufgaben und fehlt hier absichtlich (Auftraggeber, 30.12.2026)
LERNEN = [('praesentation', 'Präsentation'), ('themenseite', 'Themenseite')]
SEO = ('<!-- SEO:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->', '<!-- SEO:ENDE -->')
FUSS = ('<!-- FUSS:ANFANG — generiert von scripts/build-seo.py, nicht von Hand ändern -->', '<!-- FUSS:ENDE -->')
fehler = km.fehler

STIL = '''
.lpf-anleitung { background: var(--weiss); border: 1px solid var(--linie); border-radius: 10px; padding: 14px 18px; margin: 16px 0; }
.lpf-anleitung > :last-child { margin-bottom: 0; }
.lpf-anleitung > summary { display: flex; align-items: center; cursor: pointer; list-style: none; }
.lpf-anleitung > summary::-webkit-details-marker { display: none; }
.lpf-anleitung > summary::after { content: '▸'; margin-left: auto; color: var(--lila); transition: transform 0.15s ease; }
.lpf-anleitung[open] > summary::after { transform: rotate(90deg); }
.lpf-anleitung > summary:focus-visible { outline: 3px solid var(--blau-rand); outline-offset: 4px; }
.content .lpf-anleitung h2 { margin: 0; padding: 0; border: 0; font-size: 1.15rem; } .lpf-anleitung[open] > summary { margin-bottom: 10px; }
.lpf-tafel:not([hidden]) { display: table !important; }
.lpf-tafel { width: 100%; border-collapse: collapse; background: var(--weiss); border: 1px solid var(--linie); margin: 16px 0 6px; font-size: 0.9rem; }
.lpf-tafel th, .lpf-tafel td { padding: 8px 10px; border-bottom: 1px solid var(--linie); text-align: center; vertical-align: top; }
.lpf-tafel thead th { background: var(--lila-hell); color: var(--lila); font-weight: 700; }
.lpf-tafel th:first-child { text-align: left; font-weight: 600; }
.lpf-tafel small { display: block; white-space: nowrap; color: var(--tinte-2); font-weight: 400; }
.lpf-wortlaut { color: var(--tinte-2); font-size: 0.95rem; }
.lpf-links { background: var(--weiss); border-left: 4px solid var(--blau-rand); border-radius: 6px; padding: 8px 14px; margin: 10px 0 16px; font-size: 0.92rem; }
.lpf-links b { color: var(--blau); margin-right: 4px; }
.content h3.lpf-stufe { margin-top: 30px; }
.lpf-stufe small { font-family: var(--sans); font-weight: 400; font-size: 0.85rem; color: var(--tinte-2); margin-left: 6px; }
.lpf-aufg.block { background: var(--weiss); box-shadow: var(--s); scroll-margin-top: 66px; font-size: 1rem; }
.lpf-kopf { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 10px; margin-bottom: 8px; }
.lpf-kopf h4 { margin: 0; font-size: 1.05rem; flex: 1 1 200px; color: var(--tinte); }
.lpf-nr { font-family: var(--mono); font-size: 0.82rem; font-weight: 700; background: var(--orange); color: #fff; border-radius: 5px; padding: 2px 8px; }
.lpf-marke { font-size: 0.78rem; border: 1px solid var(--linie); border-radius: 12px; padding: 1px 9px; color: var(--tinte-2); white-space: nowrap; }
abbr.lpf-marke { text-decoration: none; cursor: help; border-color: var(--gruen-rand); color: var(--gruen); font-weight: 600; }
.lpf-teile { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 12px 22px; margin: 10px 0 14px; padding: 0; }
.lpf-teile.lpf-lang { grid-template-columns: minmax(0, 1fr); }
.lpf-teil { display: grid; grid-template-columns: 24px minmax(0, 1fr); align-items: baseline; min-width: 0; }
.lpf-bst { font-weight: 700; color: var(--orange); }
.lpf-text, .lpf-res { min-width: 0; overflow-x: auto; overflow-y: hidden; padding: 2px 0; }
.lpf-res { grid-column: 2; color: var(--gruen); font-weight: 600; padding-top: 6px; }
.lpf-res[hidden], .lpf-weg[hidden] { display: none; }
.content ul.lpf-auswahl:not([hidden]) { display: flex; flex-wrap: wrap; gap: 8px; list-style: none; margin: 8px 0 14px; padding: 0; }
.content .lpf-auswahl li { margin: 0; padding: 0; }
.lpf-wahl, .lpf-platz { font: 600 0.92rem var(--sans); min-height: 40px; padding: 4px 13px; border: 1.5px solid var(--orange-rand); border-radius: 8px; background: var(--orange-hell); color: var(--tinte); cursor: pointer; }
.lpf-platz { border-style: dashed; background: var(--weiss); color: var(--tinte-2); }
.lpf-platz[aria-expanded="true"] { border-color: var(--orange); color: var(--orange); }
.lpf-wahl:hover, .lpf-platz:hover { border-color: var(--orange); }
.lpf-wahl:focus-visible, .lpf-platz:focus-visible { outline: 3px solid var(--blau-rand); outline-offset: 2px; }
.lpf-wahl[aria-disabled="true"], .lpf-platz[aria-disabled="true"] { cursor: default; opacity: 0.55; }
.lpf-wahl.lpf-ja, .lpf-platz.lpf-ja { border: 1.5px solid var(--gruen); background: var(--gruen-hell); color: var(--gruen); opacity: 1; }
.lpf-wahl.lpf-nein { border-color: var(--rot); background: var(--rot-hell); color: var(--rot); opacity: 1; }
.lpf-ja::after { content: ' ✓'; } .lpf-nein::after { content: ' ✗'; }
.lpf-antwort, .lpf-teil .lpf-wahlfeld { grid-column: 2; }
.lpf-antwort { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 6px 0 2px; }
.lpf-stand { font-size: 0.92rem; color: var(--tinte-2); }
.content p.lpf-stand { margin: 0 0 8px; min-height: 1.5em; }
.lpf-knoepfe { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px; }
.lpf-knopf { font: 600 0.9rem var(--sans); min-height: 40px; padding: 6px 15px; border-radius: 8px; border: 1.5px solid var(--gruen); background: var(--weiss); color: var(--gruen); cursor: pointer; }
.lpf-knopf:hover { background: var(--gruen-hell); }
.lpf-knopf[aria-expanded="true"] { background: var(--gruen); color: #fff; }
.lpf-knopf:focus-visible { outline: 3px solid var(--blau-rand); outline-offset: 2px; }
.lpf-nachlesen { font-size: 0.86rem; color: var(--tinte-2); margin-left: auto; }
.lpf-weg { background: var(--gruen-hell); border-radius: 8px; padding: 6px 14px; margin-top: 12px; }
.lpf-schritt { display: grid; grid-template-columns: 24px minmax(0, 1fr); align-items: baseline; padding: 8px 0; border-bottom: 1px solid var(--gruen-rand); }
.lpf-schritt:last-child { border-bottom: none; }
.lpf-schritt > div { min-width: 0; overflow-x: auto; overflow-y: hidden; }
.lpf-schritt .lpf-bst { color: var(--gruen); }
.lpf-schritt mjx-container[display="true"] { margin: 7px 0 !important; padding-bottom: 1px; text-align: left !important; }
.lpf-schritt mjx-container[display="true"]:has([data-mml-node="mtable"]) { margin: 12px 0 !important; }
.lpf-fazit { font-weight: 600; color: var(--gruen); }
.lpf-rechner { display: inline-block; font-size: 0.92rem; }
.lpf-rechner code { background: var(--weiss); overflow-wrap: anywhere; }
.lpf-nb { white-space: nowrap; }
.lpf-karo { display: none; }
.lpf-bild { display: block; width: 100%; max-width: 620px; margin: 8px 0; }
.lpf-leiste { display: flex; gap: 8px; margin: 12px 0 6px; }
.lpf-leiste select, .lpf-druck { font: 600 0.9rem var(--sans); min-height: 40px; min-width: 0; border: 1.5px solid var(--lila); border-radius: 8px; background: var(--weiss); color: var(--lila); cursor: pointer; }
.lpf-leiste select { padding: 4px 8px; } .lpf-druck { padding: 4px 14px; white-space: nowrap; } .lpf-druck b { display: none; font-weight: 600; }
.lpf-leiste select:hover, .lpf-druck:hover { background: var(--lila-hell); }
.lpf-leiste select:focus-visible, .lpf-druck:focus-visible { outline: 3px solid var(--blau-rand); outline-offset: 2px; }
.lpf-druckkopf, .lpf-tafel[hidden], .lpf-abschnitt[hidden] { display: none !important; }
.lpf-gruppe[hidden], .lpf-leer > :not(h2) { display: none; }
.lpf-leer::after { content: 'Auf diesem Niveau gibt es hier keine Aufgaben.'; color: var(--tinte-2); }
@media (max-width: 600px) {
  .lpf-tafel { font-size: 0.8rem; } .lpf-tafel th, .lpf-tafel td { padding: 6px 4px; }
  .lpf-nachlesen { margin-left: 0; flex-basis: 100%; }
  .lpf-leiste { gap: 6px; } .lpf-leiste select, .lpf-druck { font-size: 0.82rem; padding: 4px 6px; } .lpf-leiste select { flex: 1 1 auto; } .lpf-druck span { display: none; } .lpf-druck b { display: inline; }
}
@media (max-width: 345px) { .lpf-leiste select, .lpf-druck { font-size: 0.7rem; padding: 4px 3px; } }
@media (min-width: 601px) { .lpf-tafel small { display: inline; margin-left: 8px; } .lpf-tafel th, .lpf-tafel td { padding: 5px 10px; } }
@page { size: A4; margin: 14mm 15mm 16mm; @bottom-right { content: counter(page) ' / ' counter(pages); font: 9pt sans-serif; } }
@media print {
  #nav-root, .lpf-knoepfe, .lpf-leiste, .toc-wrap { display: none !important; }
  .lpf-aufg.block { box-shadow: none; } mjx-container svg g { stroke: none; }   /* sonst druckt der Rand der Breite 0 die Formeln fett */
  /* Aufgabenblatt (Knopf «Aufgabenblatt drucken»): gewählte Ansicht ohne Lösungen, unter jeder Aufgabe Platz (--platz) */
  body.lpf-blatt { background: #fff; font-size: 10.5pt; }
  .lpf-blatt .site-footer, .lpf-blatt .content > :not(.lpf-abschnitt):not(.lpf-druckkopf), .lpf-blatt .lpf-leer,
  .lpf-blatt .lpf-abschnitt > p, .lpf-blatt .lpf-wortlaut, .lpf-blatt .lpf-links, .lpf-blatt .lpf-stufe small, .lpf-blatt .lpf-res, .lpf-blatt .lpf-weg,
  .lpf-blatt .lpf-stand { display: none !important; }
  .lpf-blatt .lpf-karo { display: block; width: 100%; margin: 3mm 0 0; border: 0.6px solid #b9b4a8; border-width: 0 0.6px 0.6px 0; }
  .lpf-blatt > div:has(> .content), .lpf-blatt .content { display: block; max-width: none; width: auto; margin: 0; padding: 0; }
  .lpf-blatt .lpf-druckkopf { display: flex !important; flex-wrap: wrap; justify-content: space-between; gap: 2mm 8mm; border-bottom: 1.5px solid var(--tinte); padding-bottom: 3mm; }
  .lpf-druckkopf strong { font: 700 17pt var(--serif); } .lpf-druckkopf div { flex-basis: 100%; font-size: 8.3pt; }
  .lpf-blatt .content h2 { font-size: 14pt; margin: 7mm 0 2mm; } .lpf-blatt .content h3.lpf-stufe { font-size: 12pt; margin: 4mm 0 2mm; }
  .lpf-blatt h2, .lpf-blatt h3 { break-after: avoid; }
  /* Die ganze Aufgabe am Stück, danach der Platz: die ersten 45 mm bleiben bei der Aufgabe, der Rest darf auf die nächste Seite laufen */
  .lpf-blatt .lpf-frage { break-inside: avoid; padding-bottom: min(var(--platz), 45mm); }
  .lpf-blatt .lpf-aufg::after { content: ''; display: block; height: max(0mm, var(--platz) - 45mm); }
  .lpf-blatt .lpf-aufg.block { border: 0; border-top: 1px solid var(--linie); border-radius: 0; margin: 0; padding: 4mm 0 0; font-size: 10.5pt; }
  .lpf-blatt .lpf-nr { background: none; color: var(--tinte); border: 1px solid var(--tinte); } .lpf-blatt .lpf-bst { color: var(--tinte); }
  .lpf-blatt .lpf-teile { grid-template-columns: repeat(auto-fill, minmax(52mm, 1fr)); gap: 2.5mm 6mm; margin: 2mm 0 0; }
  .lpf-blatt .lpf-lang:not(:has(.lpf-platz)) { grid-template-columns: minmax(0, 1fr); }
  .lpf-blatt .lpf-text { overflow: visible; } .lpf-blatt .lpf-antwort { gap: 7mm; }
  .lpf-blatt .lpf-wahl { border: 0; background: none; color: var(--tinte); opacity: 1; padding: 0; min-height: 0; font-weight: 400; }
  .lpf-blatt .lpf-wahl::after, .lpf-blatt .lpf-platz::after { content: none; }
  /* Zuordnen: die Auswahl steht einmal über den Teilaufgaben, bei jeder Teilaufgabe eine leere Linie */
  .lpf-blatt .content ul.lpf-auswahl { display: flex; gap: 2mm 3mm; margin: 2mm 0 3mm; }
  .lpf-blatt .lpf-auswahl .lpf-wahl { border: 1px solid var(--linie); border-radius: 1.5mm; padding: 0.8mm 2.5mm; }
  .lpf-blatt .lpf-platz { border: 0; border-bottom: 1px solid var(--tinte); border-radius: 0; background: none; color: transparent; width: 60mm; height: 6mm; min-height: 0; padding: 0; overflow: hidden; opacity: 1; }
  .lpf-blatt abbr.lpf-marke { color: var(--tinte); border-color: var(--tinte); }
  .lpf-blatt .lpf-antwort .lpf-wahl::before { content: ''; display: inline-block; width: 3.4mm; height: 3.4mm; border: 1px solid var(--tinte); margin-right: 2mm; vertical-align: -0.5mm; }
}
'''

SKRIPT = '''
// Ansicht: Filter nach Niveau, Ordnung nach Teilkapitel oder Kompetenz. Die Aufgaben wandern, Nummern und Antworten bleiben.
const lpfAufgaben = [...document.querySelectorAll('.lpf-aufg[data-komp]')];   // Anwendungen stehen in beiden Ordnungen am Schluss
const lpfNiveau = document.getElementById('lpf-niveau'), lpfOrdnung = document.getElementById('lpf-ordnung');
function lpfFilter(niveau) {
  lpfNiveau.value = niveau;
  document.querySelectorAll('.lpf-gruppe').forEach(g => { g.hidden = niveau !== 'alle' && g.dataset.niveau !== niveau; });
  document.querySelectorAll('.lpf-abschnitt').forEach(a => a.classList.toggle('lpf-leer', !a.querySelector('.lpf-gruppe:not([hidden])')));
}
function lpfOrdne(sicht) {
  lpfOrdnung.value = sicht;
  document.querySelectorAll('.lpf-tafel, .lpf-abschnitt[data-sicht]').forEach(e => {
    e.hidden = e.dataset.sicht !== sicht;
    const h = e.querySelector(':scope > h2');                  // ohne id fehlt der Titel im Inhaltsverzeichnis
    if (h && e.hidden) h.removeAttribute('id'); else if (h) h.id = h.dataset.anker;
  });
  lpfAufgaben.forEach(a => document.querySelector('.lpf-gruppe[data-fach="' + a.dataset[sicht] + '"]').append(a));
  buildToC();
}
// Führt ein Link zu etwas Ausgeblendetem, stellt sich die Ansicht darauf ein
function lpfZeige(id) {
  const ziel = id && (document.getElementById(id) || document.querySelector('[data-anker="' + CSS.escape(id) + '"]'));
  if (!ziel) return null;
  const anleitung = ziel.closest('details'), zu = ziel.closest('.lpf-abschnitt[hidden]');
  if (anleitung) anleitung.open = true;
  if (zu) lpfOrdne(zu.dataset.sicht);
  if (ziel.closest('.lpf-gruppe[hidden], .lpf-leer')) lpfFilter('alle');
  return ziel;
}
lpfNiveau.addEventListener('change', () => lpfFilter(lpfNiveau.value));
lpfOrdnung.addEventListener('change', () => lpfOrdne(lpfOrdnung.value));
document.addEventListener('click', e => { const l = e.target.closest('a[href^="#"]'); if (l) lpfZeige(l.hash.slice(1)); }, true);
document.addEventListener('DOMContentLoaded', () => {
  const zu = document.querySelector('.lpf-abschnitt[hidden] [data-anker="' + CSS.escape(location.hash.slice(1)) + '"]');
  if (zu) lpfZeige(zu.dataset.anker).scrollIntoView();
});
let lpfOrte = [];                                             // Auswahlen zum Zuordnen: im Druck über den Teilaufgaben, danach zurück
document.querySelector('.lpf-druck').addEventListener('click', () => {
  const an = wahl => wahl.selectedOptions[0].dataset.name;
  document.querySelector('.lpf-ansicht').textContent = 'Niveau: ' + an(lpfNiveau) + ' · geordnet nach ' + an(lpfOrdnung);
  lpfOrte = [...document.querySelectorAll('.lpf-wahlfeld')].map(f => [f, f.previousElementSibling]);
  lpfOrte.forEach(([f]) => f.closest('.lpf-aufg').querySelector('.lpf-teile').before(f));
  document.body.classList.add('lpf-blatt');
  window.print();
});
window.addEventListener('afterprint', () => {
  document.body.classList.remove('lpf-blatt');
  lpfOrte.forEach(([f, davor]) => davor.after(f));
  lpfOrte = [];
});
// Resultat und Lösungsweg getrennt; Formeln werden erst beim ersten Öffnen gesetzt
document.querySelectorAll('.lpf-knopf').forEach(k => k.addEventListener('click', () => {
  const aufgabe = k.closest('.lpf-aufg'), auf = k.getAttribute('aria-expanded') !== 'true';
  const felder = [...aufgabe.querySelectorAll(k.dataset.zeigt)];
  k.setAttribute('aria-expanded', auf);
  felder.forEach(f => { f.hidden = !auf; });
  if (!auf || k.dataset.gesetzt) return;
  k.dataset.gesetzt = '1';
  const setzen = () => MathJax.typesetPromise(felder.flatMap(f => [...f.querySelectorAll('.lpf-formeln')]));
  if (window.MathJax && MathJax.startup && MathJax.startup.promise) MathJax.startup.promise.then(setzen);
}));

// Richtig/Falsch: ein Versuch je Aussage, die Antwort bleibt stehen
document.querySelectorAll('.lpf-antwort .lpf-wahl').forEach(k => k.addEventListener('click', () => {
  if (k.getAttribute('aria-disabled')) return;
  const feld = k.parentElement, ja = k.dataset.wert === feld.dataset.richtig;
  k.classList.add(ja ? 'lpf-ja' : 'lpf-nein');
  feld.querySelectorAll('.lpf-wahl').forEach(x => x.setAttribute('aria-disabled', 'true'));
  feld.querySelector('.lpf-stand').textContent = ja ? 'Stimmt.' : 'Stimmt nicht. Warum, steht im Lösungsweg.';
}));

// Zuordnen: Die Auswahl steht in der offenen Teilaufgabe und rückt nach jeder richtigen Antwort weiter
document.querySelectorAll('.lpf-wahlfeld').forEach(feld => {
  const teile = [...feld.closest('.lpf-aufg').querySelectorAll('.lpf-teil')], stand = feld.querySelector('.lpf-stand');
  const wahlen = [...feld.querySelectorAll('.lpf-wahl')], daneben = teile.map(() => new Set()), fertig = new Set();
  const platz = i => teile[i].querySelector('.lpf-platz');
  let offen = 0;
  const oeffne = i => {
    offen = i;
    teile.forEach((t, j) => platz(j).setAttribute('aria-expanded', j === i));
    teile[i].querySelector('.lpf-antwort').after(feld);
    wahlen.forEach(k => {
      const weg = daneben[i].has(k.dataset.wert);
      k.classList.toggle('lpf-nein', weg);
      if (weg) k.setAttribute('aria-disabled', 'true'); else k.removeAttribute('aria-disabled');
    });
  };
  teile.forEach((t, i) => platz(i).addEventListener('click', () => { if (!fertig.has(i)) { oeffne(i); stand.textContent = ''; } }));
  wahlen.forEach(k => k.addEventListener('click', () => {
    if (k.getAttribute('aria-disabled')) return;
    const p = platz(offen), bst = 'abcdefghij'[offen];
    if (k.dataset.wert !== p.parentElement.dataset.richtig) {
      daneben[offen].add(k.dataset.wert);
      oeffne(offen);
      k.focus({ preventScroll: true });
      stand.textContent = 'Das passt nicht zu ' + bst + '). Versuch es nochmals.';
      return;
    }
    p.innerHTML = k.innerHTML;
    p.classList.add('lpf-ja');
    p.setAttribute('aria-disabled', 'true');
    p.removeAttribute('aria-label');
    fertig.add(offen);
    const naechste = teile.findIndex((t, j) => !fertig.has(j));
    if (naechste >= 0) {
      oeffne(naechste);
      wahlen[0].focus({ preventScroll: true });
      stand.textContent = bst + ') stimmt. Weiter mit ' + 'abcdefghij'[naechste] + ').';
    } else {
      p.setAttribute('aria-expanded', 'false');
      feld.querySelector('ul').hidden = true;
      teile[0].parentElement.after(feld);
      stand.textContent = 'Alles zugeordnet, ' + daneben.filter(d => !d.size).length + ' von ' + teile.length + ' im ersten Versuch.';
    }
  }));
  oeffne(0);
});
'''


def link(text, ziel, wo):
    """Wie in der Kompetenzmatrix, aber aus dem Unterordner heraus."""
    return km.link(text, ziel, wo).replace('href="', 'href="../', 1)


def binden(t):
    # Semikolon in Mengen, Intervallen und Aufzählungen: mit schmalem Abstand wie im Styleguide §2.7, sonst kleben die Zahlen aneinander
    t = re.sub(r'\\\(.*?\\\)|\\\[.*?\\\]', lambda m: re.sub(r'(?<!\\);(?! *\\[,;! ])(?=\s)', r';\\,', m[0]), t, flags=re.S)
    t = km.binden(t).replace('class="km-nb"', 'class="lpf-nb"')
    t = re.sub(r'\\\);(</span>)? (?=(?:<span class="lpf-nb">)?\\\()', r'\\);\1&ensp;', t)     # Aufzählung aus einzelnen Formeln
    # «x-Achse»: nach der Formel (ein SVG) dürfte die Zeile sonst vor dem Bindestrich brechen
    return re.sub(r'(?<!\\)(\\\((?:(?!\\\)).)*\\\))(-[A-ZÄÖÜa-zäöü]+)', r'<span class="lpf-nb">\1\2</span>', t)


def zahl(n, wort):
    return f'{n} {wort if n != 1 else wort[:-1]}'                # Aufgaben/Aufgabe, Teilaufgaben/Teilaufgabe


def rechnerzeile(m):
    return (f'<span class="lpf-rechner">Rechner: <code>{html.escape(m.group(1))}</code> zeigt '
            f'<code>{html.escape(m.group(2))}</code></span>')


def laenge(tex):
    """Grobe Breite in Zeichen: Befehle zählen wie ein Zeichen, Klammern der Schreibweise gar nicht. Beim Gleichungssystem zählt die längste Zeile."""
    if 'display:inline-grid' in tex:
        zeilen = re.findall(r'<span style="white-space:nowrap">(.*?)</span>', tex)
        return max(map(laenge, zeilen), default=0) + 7
    tex = re.sub(r'<[^>]*>', '', tex)
    s = re.sub(r'\\(?:left|right|[,;!()\[\]])', '', tex)
    return len(re.sub(r'[{}^_]', '', re.sub(r'\\[a-zA-Z]+', 'x', s)))


def resultat_html(r):
    """Brüche mit Buchstaben gross setzen, wenn das Resultat nur aus einer Formel besteht: klein sind sie schlecht lesbar."""
    m = re.fullmatch(r'\\\((.*)\\\)', r)
    if m and '\\(' not in m[1] and 'displaystyle' not in m[1] and any(
            re.search('[a-z]', re.sub(r'\\[a-zA-Z]+', '', z + n)) for z, n in re.findall(r'(?<!\^\{)(?<!_\{)\\frac\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}', m[1])):
        return binden(f'\\(\\displaystyle {m[1]}\\)')
    return binden(r)


def steht_da(t):
    """Endet der Lösungsweg schon sichtbar beim Resultat? Sonst hängt aufgabe() es an, der Weg soll für sich stehen."""
    if '<svg' in t['resultat'] and '<svg' not in t['loesung']:
        return False                                             # die Zeichnung gehört auch in den Lösungsweg
    glied = lambda f: [x.strip() for x in re.split(r'=|\\approx|\\iff', f.replace('\\displaystyle', ''))]
    soll = [glied(f)[-1] for f in re.findall(r'\\\((.*?)\\\)', t['resultat'])]
    ist = {x for a, b in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', t['loesung'], re.S) for x in glied(a or b)}
    return t['resultat'].startswith('\\(') and len(soll) < 3 and all(x in ist for x in soll)


def platz(a, t):
    """Millimeter zum Lösen auf dem gedruckten Aufgabenblatt, geschätzt aus der Länge des Lösungswegs."""
    if 'auswahl' in a:
        return 3                                                 # die Antwort steht auf der Linie
    if t['resultat'] in RICHTIG_FALSCH:
        return 10                                                # eine Zeile Begründung
    if 'platz' in t:
        return t['platz']                                        # zum Beispiel 0, wenn auf das Karofeld gezeichnet wird
    text = re.sub(r'\\begin\{pmatrix\}.*?\\end\{pmatrix\}', 'Vektor', re.sub(r'<[^>]*>', '', t['loesung']), flags=re.S)
    return min(60, 6 + 8 * len(re.findall(r'\\\[', text)) + len(text) // 18)


def platz_ganz(a, lang):
    """Platz unter der ganzen Aufgabe. Kurze Teilaufgaben (in Spalten) löst man auch auf Papier nebeneinander; über einer halben Seite
    entstünden leere Seiten."""
    fest = sum(t['platz'] for t in a['teile'] if 'platz' in t)
    frei = sum(platz(a, t) for t in a['teile'] if 'platz' not in t)
    return fest + min(130, round(frei * (1 if lang else 0.7)))


def karofeld(hoehe, kennung):
    """Karopapier (5 mm) zum Zeichnen, nur auf dem gedruckten Aufgabenblatt; hoehe in Millimetern."""
    return (f'<svg class="lpf-karo" style="height:{hoehe}mm" aria-hidden="true"><defs><pattern id="karo-{kennung}" width="5mm" height="5mm" patternUnits="userSpaceOnUse">'
            f'<path d="M0 0H20M0 0V20" stroke="#b9b4a8" stroke-width="0.6" fill="none"/></pattern></defs><rect width="100%" height="100%" fill="url(#karo-{kennung})"/></svg>')


def aufgabe(a, nr, modul, ziele, ohm):
    wo = f"{modul.SEITE['datei']} {a['id']}"
    stufe = dict((s, k) for s, _, k in STUFEN)[a['stufe']]
    if 'niveau' in a:
        if a['niveau'] not in NIVEAU:
            fehler.append(f'{wo}: niveau «{a["niveau"]}»')
        stufe += ' · ' + a['niveau']
    lesen = ''
    if a.get('lernen'):
        text, ziel = lernen(modul)[a['lernen']]
        if ziel.partition('#')[0] not in ziele:
            fehler.append(f'{wo}: {ziel} gehört zu keiner Seite, die in der Kompetenzmatrix unter «Lernen» steht')
        lesen = f'<span class="lpf-nachlesen">Nachlesen: {link(text, ziel, wo)}</span>'
    lang = a.get('lang') or max(max(laenge(t['text']), laenge(t['resultat'])) for t in a['teile']) > 30
    # Anklickbar: Zuordnen (eine gemeinsame Auswahl, das Skript setzt sie in die offene Teilaufgabe) und Richtig/Falsch
    wahl, rf = '', all(t['resultat'] in RICHTIG_FALSCH for t in a['teile'])
    if 'auswahl' in a:
        lang = True
        wahl = ''.join(f'<li><button type="button" class="lpf-wahl" data-wert="{i}">{binden(w)}</button></li>' for i, w in enumerate(a['auswahl']))
        wahl = f'\n  <div class="lpf-wahlfeld"><ul class="lpf-auswahl" aria-label="Auswahl">{wahl}</ul><p class="lpf-stand" role="status"></p></div>'

    def antwort(b, t):
        if 'auswahl' in a:
            return (f'<div class="lpf-antwort" data-richtig="{a["auswahl"].index(t["resultat"])}">'
                    f'<button type="button" class="lpf-platz" aria-expanded="false" aria-label="Antwort zu {b}) wählen">wählen</button></div>')
        if rf:
            knoepfe = ''.join(f'<button type="button" class="lpf-wahl" data-wert="{i}">{w}</button>' for i, w in enumerate(RICHTIG_FALSCH))
            return (f'<div class="lpf-antwort" role="group" aria-label="Antwort zu {b})" data-richtig="{RICHTIG_FALSCH.index(t["resultat"])}">'
                    f'{knoepfe}<span class="lpf-stand" role="status"></span></div>')
        return ''
    teile = weg = ''
    for b, t in zip('abcdefghij', a['teile']):
        teile += (f'\n    <div class="lpf-teil"><span class="lpf-bst">{b})</span><div class="lpf-text">{binden(t["text"])}</div>{antwort(b, t)}'
                  f'<div class="lpf-res lpf-zu" hidden><div class="lpf-formeln">{resultat_html(t["resultat"])}</div></div></div>')
        loesung = re.sub(r'\[\[(.*?)\|(.*?)\]\]', rechnerzeile, binden(t['loesung']))
        if not steht_da(t):
            loesung += f'<div class="lpf-fazit">Resultat: {resultat_html(t["resultat"])}</div>'
        weg += f'\n    <div class="lpf-schritt"><span class="lpf-bst">{b})</span><div class="lpf-formeln">{loesung}</div></div>'
    # In welche Behälter die Aufgabe je Ordnung gehört; Anwendungen bleiben am Schluss
    orte = '' if a['stufe'] == 'anwendung' else f' data-komp="{behaelter("k" + a["kompetenz"].rpartition("-")[2], a["stufe"])}" data-teil="{behaelter(thema(a), a["stufe"])}"'
    return f'''
<article class="block block-aufg lpf-aufg" id="aufg-{a['id']}"{orte} style="--platz:{platz_ganz(a, lang)}mm" aria-labelledby="t-{a['id']}">
  <div class="lpf-frage"><div class="lpf-kopf"><span class="lpf-nr">{nr}</span><h4 id="t-{a['id']}">{a['titel']}</h4>
    <span class="lpf-marke">{stufe}</span><span class="lpf-marke">{a['kompetenz']}</span>{'<abbr class="lpf-marke" title="ohne Hilfsmittel">oHm</abbr>' if a['id'] in ohm else ''}</div>
  <p>{binden(a['auftrag'])}</p>{a.get('bild', '')}{karofeld(a['karo'], a['id']) if 'karo' in a else ''}{wahl}
  <div class="lpf-teile{' lpf-lang' if lang else ''}">{teile}
  </div></div>
  <div class="lpf-knoepfe"><button type="button" class="lpf-knopf" data-zeigt=".lpf-res" aria-expanded="false" aria-describedby="t-{a['id']}">Resultat</button><button type="button" class="lpf-knopf" data-zeigt=".lpf-weg" aria-expanded="false" aria-describedby="t-{a['id']}">Ganzer Lösungsweg</button>{lesen}</div>
  <div class="lpf-weg lpf-zu" hidden>{weg}
  </div>
</article>'''


def seitenname(modul, ziel):
    """«Themenseite»; mit Nummer, wenn sie zu einem anderen Teilgebiet gehört: «Themenseite 1.1»."""
    if ziel.startswith('grundlagen/g2-modellieren'):
        return 'Themenseite Modellieren'
    m = re.match(r'\w+/[gs](\d)-(\d[a-d]?)-', ziel)
    nr = f'{m[1]}.{m[2]}' if m else ''
    return 'Themenseite' + (f' {nr}' if nr and nr != modul.SEITE['nr'] else '')


def folienwort(ziel):
    """«Thema 3» oder «Folie 3», so wie die Präsentation ihre Folien selbst zählt (Anzeige «Folie 3 / 18»)."""
    datei, _, n = ziel.partition('#thema=')
    text = km.lesen(datei) or ''
    return ('Thema ' if re.search(r"^folie\([\w\[\]']+,'", text, re.M) and 'Folie ${' not in text else 'Folie ') + n


def lernen(modul):
    """LERNEN der Datendatei; fehlt es, führt «Nachlesen» zu den Stellen aus SEITE['themen']. Der Text nennt keinen Titel: Er könnte
    die Methode verraten."""
    if hasattr(modul, 'LERNEN'):
        return modul.LERNEN
    return {f'p{n}': (f'Präsentation, {folienwort(ziel)}' if ziel.startswith('praesentationen/') else 'Abschnitt auf der ' + seitenname(modul, ziel), ziel)
            for n, (_, ziel) in enumerate(modul.SEITE['themen'], 1)}


def teilkapitel(modul, praes):
    """[(Titel, Art, Linktext, Ziel)]: aus SEITE['themen'], sonst die Themen der Präsentation."""
    if 'themen' in modul.SEITE:
        return [(titel, 'Präsentation', folienwort(ziel), ziel) if ziel.startswith('praesentationen/') else (titel, seitenname(modul, ziel), titel, ziel)
                for titel, ziel in modul.SEITE['themen']]
    titel = re.findall(r"^folie\([\w\[\]']+,'([^']*)'", km.lesen(praes) or '', re.M)
    return [(t, 'Präsentation', f'Thema {n}', f'{praes}#thema={n}') for n, t in enumerate(titel, 1)]


def thema(a):
    """Teilkapitel der Aufgabe = Thema, auf das «Nachlesen» führt: t3."""
    return 't' + a['lernen'][1:]


def behaelter(gruppe, stufe):
    """Schlüssel des Behälters, in den eine Aufgabe gehört: k1-kern, t3-zusatz."""
    return f'{gruppe}-{stufe}'


def kasten(titel, gruppen):
    return f'\n<div class="lpf-links"><b>{titel}</b> {" · ".join(gruppen)}</div>'


def seite(modul):
    """(Dateiname, Inhalt ohne SEO- und FUSS-Block)"""
    S, AUFG = modul.SEITE, modul.AUFGABEN
    datei, fach = S['datei'], S['matrix'][0]
    tg = next(t for t in importlib.import_module('kompetenzen_' + S['matrix']).TEIL if t['nr'] == S['nr'])
    worte, tid = km.wortlaut(tg), km.tid(fach, tg)
    ids = [f"{S['nr']}-{i}" for i in range(1, len(worte) + 1)]
    for a in AUFG:
        for k in a['kompetenz'].split(', '):
            if k not in ids or (a['stufe'] != 'anwendung' and ', ' in a['kompetenz']):
                fehler.append(f"{datei} {a['id']}: Kompetenz «{a['kompetenz']}»")
    nummern, zaehler = {}, {}
    for a in AUFG:
        zaehler[a['stufe']] = zaehler.get(a['stufe'], 0) + 1
        nummern[a['id']] = a['stufe'][0].upper() + str(zaehler[a['stufe']])

    # oHm: nur, wo der Lehrplan es verlangt («auch ohne», «mit und ohne Hilfsmittel», «in einfachen Fällen ohne») und die Aufgabe
    # keinen Rechner braucht
    ohm_ids = {k for k, w in zip(ids, worte) if re.search(r'ohne Hilfsmittel|Fällen ohne', w)}
    ohm = {a['id'] for a in AUFG if not a['rechner'] and set(a['kompetenz'].split(', ')) <= ohm_ids}

    ziele = [z.partition('#')[0] for komp in tg['kompetenzen'] for links in komp['lernen'].values() for _, z in links or []]
    teile_je = {}                                                # Teilaufgaben je Stufe und Kompetenz, um die Richtzeit zu verteilen
    for a in AUFG:
        schluessel = (a['stufe'], a['kompetenz'])
        teile_je[schluessel] = teile_je.get(schluessel, 0) + len(a['teile'])

    def minuten(auswahl):
        return round(sum(modul.ZEIT[a['stufe']][ids.index(a['kompetenz'])] * len(a['teile']) / teile_je[a['stufe'], a['kompetenz']] for a in auswahl))

    def stufe_html(s, name, gruppe, auswahl, voll):
        """(HTML, Teilaufgaben, Minuten); voll=False lässt den Behälter leer, das Skript füllt ihn beim Umstellen."""
        if not auswahl:
            return '', 0, 0
        n, zeit = sum(len(a['teile']) for a in auswahl), minuten(auswahl) if gruppe else modul.ZEIT[s]
        frei = ' · freiwillig' if s == 'zusatz' else ''
        angabe = f"{zahl(len(auswahl), 'Aufgaben')}, {zahl(n, 'Teilaufgaben')} · etwa {zeit} Minuten{frei}"
        kopf = f'<h3 class="lpf-stufe" id="{behaelter(gruppe, s)}">{name} <small>{angabe}</small></h3>' if gruppe else f'<p class="lpf-wortlaut">{angabe}</p>'
        block = ''.join(aufgabe(a, nummern[a['id']], modul, ziele, ohm) for a in auswahl) if voll else ''
        return f'\n<div class="lpf-gruppe" data-niveau="{s}" data-fach="{behaelter(gruppe, s)}">\n{kopf}{block}\n</div>', n, zeit

    def zeile(anker, titel, gruppe, teile):
        return (f'\n    <tr><th scope="row"><a href="#{anker}">{titel}</a></th>'
                + ''.join(f'<td><a href="#{behaelter(gruppe, s)}">{teile[s][1]}</a><small>{teile[s][2]} min</small></td>' if teile[s][1] else '<td>–</td>'
                          for s, _, _ in STUFEN[:3]) + '</tr>')

    # Ordnung nach Kompetenz: hier stehen die Aufgaben im HTML
    koerper, zeilen_k, zeilen_t = '', '', ''
    for k, (nr, wort) in enumerate(zip(ids, worte)):
        komp, wo, g = tg['kompetenzen'][k], f'{datei} {nr}', f'k{k + 1}'
        teile = {s: stufe_html(s, name, g, [a for a in AUFG if a['stufe'] == s and a['kompetenz'] == nr], True) for s, name, _ in STUFEN[:3]}
        lernen = [f'{name}: {", ".join(link(t, z, wo) for t, z in komp["lernen"][art])}'
                  for art, name in LERNEN if komp['lernen'].get(art)]
        alternativ = [link(t, z, wo) for t, z in komp['automatisieren'] if not z.startswith('leitprogramme/')] if isinstance(komp['automatisieren'], list) else []
        koerper += (f'\n\n<div class="lpf-abschnitt" data-sicht="komp">\n<h2 id="{g}" data-anker="{g}">{nr} {S["kurz"][k]}</h2>'
                    f'\n<p class="lpf-wortlaut"><strong>Kompetenz:</strong> {binden(wort)}</p>'
                    + kasten('Lernen', lernen) + teile['kern'][0]
                    + (kasten('Lieber mit einem Werkzeug üben?', alternativ) if alternativ else '')
                    + teile['vertiefung'][0] + teile['zusatz'][0]
                    + kasten('Verknüpfen', [link(t, z, wo) for t, z in komp['verknuepfen']]) + '\n</div>')
        zeilen_k += zeile(g, f'{nr} {S["kurz"][k]}', g, teile)
    # Ordnung nach Teilkapitel (= Themen der Präsentation oder Abschnitte der Themenseite): leere Behälter, die das Skript beim Umstellen füllt
    praes = next((z.partition('#')[0] for _, z in tg['kompetenzen'][0]['lernen']['praesentation'] or []), None)
    if not praes and 'themen' not in S:
        fehler.append(f"{datei}: keine Präsentation, also braucht SEITE das Feld themen")
        return ''
    themen = teilkapitel(modul, praes)
    teilwort = 'Teil' if 'themen' in S else 'Thema'          # eigene Zählung: Sie folgt nicht den Themen der Präsentation
    for n, (titel, art, linktext, ziel) in enumerate(themen, 1):
        g = f't{n}'
        da = [a for a in AUFG if a['stufe'] != 'anwendung' and thema(a) == g]
        if not da:
            continue
        teile = {s: stufe_html(s, name, g, [a for a in da if a['stufe'] == s], False) for s, name, _ in STUFEN[:3]}
        koerper += (f'\n\n<div class="lpf-abschnitt" data-sicht="teil" hidden>\n<h2 data-anker="thema-{n}">{teilwort} {n}: {titel}</h2>'
                    + kasten('Lernen', [f'{art}: ' + link(linktext, ziel, datei)])
                    + ''.join(x[0] for x in teile.values()) + '\n</div>')
        zeilen_t += zeile(f'thema-{n}', f'{teilwort} {n}: {titel}', g, teile)
    fremd = {thema(a) for a in AUFG} - {f't{n}' for n in range(1, len(themen) + 1)}
    if fremd:
        fehler.append(f'{datei}: Es gibt kein Thema {", ".join(sorted(fremd))}')
    anw, n_anw, min_anw = stufe_html('anwendung', 'Anwendungsaufgaben', '', [a for a in AUFG if a['stufe'] == 'anwendung'], True)
    zeile_anw = (f'\n    <tr><th scope="row"><a href="#anwendungen">Anwendungsaufgaben</a></th>'
                 f'<td colspan="3"><a href="#anwendungen">{n_anw}</a><small>{min_anw} min</small></td></tr>')
    tafeln = ''.join(f'''
<table class="lpf-tafel" data-sicht="{sicht}"{zu}>
  <thead><tr><th scope="col">Teilaufgaben</th><th scope="col">Kern</th><th scope="col">Vertiefung</th><th scope="col">Zusatz</th></tr></thead>
  <tbody>{zeilen}{zeile_anw}
  </tbody>
</table>''' for sicht, zu, zeilen in (('komp', '', zeilen_k), ('teil', ' hidden', zeilen_t)))
    filter_ = ''.join(f'<option value="{s}" data-name="{k}">{"Alle Niveaus" if s == "alle" else k} ({n})</option>'
                      for s, k, n in [('alle', 'Alle', len(AUFG))] + [(s, k, zaehler[s]) for s, _, k in STUFEN if s in zaehler])
    pruef = ' · '.join(link(nr, f'kompetenzen.html#k-{fach}{nr.replace(".", "-")}', datei) for nr in ids)
    n_alle = sum(len(a['teile']) for a in AUFG)
    if f"{len(AUFG)} Aufgaben mit {n_alle} Teilaufgaben" not in S['lead']:
        fehler.append(f'{datei}: Zahlen im Lead stimmen nicht ({len(AUFG)} Aufgaben, {n_alle} Teilaufgaben)')
    fachname = dict((f, n) for f, n, _ in km.FAECHER)[fach]
    vor = ' · '.join(link(*v, datei) for v in S['vorlink'])
    themenseite = tg['seite'] if isinstance(tg['seite'], str) else tg['seite'][0]
    if 'einstieg' in S or not praes:                             # ohne Präsentation oder mit mehreren: Links aus dem Feld einstieg
        neu = 'Beginne mit ' + ' und '.join(link(*v, datei) for v in S['einstieg']) + '. Unter «Nachlesen» führt jede Aufgabe zur passenden Stelle.'
        if praes:
            neu += f' Die Präsentation braucht einen grossen Bildschirm, am Handy hilft die <a href="../{themenseite}">Themenseite</a>.'
    else:
        neu = (f'Beginne mit der {link("Präsentation", praes, datei)}. Bei jeder Aufgabe steht unter «Nachlesen» das passende Thema daraus. '
               f'Die Präsentation braucht einen grossen Bildschirm, am Handy hilft die <a href="../{themenseite}">Themenseite</a>.')
    # Bereichsfarbe: Schwerpunktfach violett, Grundlagenfach blau
    stil = STIL if fach == 's' else STIL.replace('--lila', '--blau')
    return f'''<!DOCTYPE html>
<html lang="de-CH">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Lernpfad {S['nr']} {S['titel']} — Mathe begreifbar</title>
{SEO[0]}
{SEO[1]}
<link rel="stylesheet" href="../schriften.css">
<link rel="stylesheet" href="../style.css">
<!-- Diese Seite ist generiert: scripts/build-lernpfade.py aus scripts/{modul.__name__}.py. Nicht von Hand ändern. -->
<script>
MathJax = {{
  tex: {{ inlineMath:[['\\\\(','\\\\)']], displayMath:[['\\\\[','\\\\]']], packages:{{'[+]':['boldsymbol']}} }},
  svg: {{ fontCache:'global', scale:1.05 }},
  loader: {{ load:['[tex]/boldsymbol'] }},
  // Resultate und Lösungswege setzt das Seitenskript beim ersten Öffnen
  options: {{ skipHtmlTags:['script','noscript','style','textarea','code'], ignoreHtmlClass:'lpf-zu' }}
}};
</script>
<script src="../vendor/mathjax/tex-svg.js"></script>
<style>{stil}</style>
</head>
<body>
<div id="nav-root"></div>
<div class="page-wrap">
<main class="content">

<div class="page-titel">
  <div class="pt-bereich">{fachname} · Teilgebiet {S['nr']} · Üben</div>
  <h1 class="pt-h1">Lernpfad {S['nr']} {S['titel']}</h1>
</div>

<p class="lead">{S['lead']}</p>

<details class="lpf-anleitung">
  <summary><h2 id="anleitung">So arbeitest du</h2></summary>
  <p>Löse zuerst die <strong>Kernaufgaben</strong>, in jeder Aufgabe von a) an. Vergleiche mit «Resultat». Stimmt etwas nicht, suche den Fehler zuerst selbst und öffne dann «Ganzer Lösungsweg». Bei «Richtig oder falsch» und beim Zuordnen tippst du die Antwort an und siehst sofort, ob sie stimmt.</p>
  <p>Danach folgen <strong>Vertiefung</strong> und <strong>Anwendungsaufgaben</strong>. Die Kern- und Vertiefungsaufgaben solltest du alle sicher können. Der <strong>Zusatz</strong> ist freiwillig. Unter der Übersicht wählst du, welche Aufgaben du siehst und wie sie geordnet sind. Diese Auswahl kannst du auch als Aufgabenblatt drucken, ohne Lösungen und mit Platz zum Lösen. Für ein PDF wählst du im Druckfenster «Als PDF speichern».</p>
  <p>Die Niveaus ordnen die Aufgaben. Sie sind eine andere Einteilung als Verstehen, Anwenden und Übertragen in der <a href="../kompetenzen.html#{tid}">Kompetenzmatrix</a>.</p>
  <p>{'''<strong>oHm</strong> heisst «ohne Hilfsmittel»: Diese Aufgaben löst du ohne Taschenrechner und ohne Formelsammlung, so verlangt es der Lehrplan. Bei den übrigen Aufgaben ist beides erlaubt, ausser der Auftrag sagt etwas anderes.''' if ohm else 'Taschenrechner und Formelsammlung sind erlaubt, ausser der Auftrag sagt etwas anderes.'}</p>
  <p><strong>Vorwissen:</strong> {binden(S['vorwissen'])} Unsicher? {vor}</p>
  <p><strong>Neu im Thema?</strong> {neu}</p>
</details>{tafeln}
<div class="lpf-leiste">
  <select id="lpf-niveau" aria-label="Niveau" autocomplete="off">{filter_}</select>
  <select id="lpf-ordnung" aria-label="Aufgaben ordnen" autocomplete="off"><option value="komp" data-name="Kompetenz">Nach Kompetenz</option><option value="teil" data-name="Teilkapitel">Nach Teilkapitel</option></select>
  <button type="button" class="lpf-druck" aria-label="Aufgabenblatt drucken"><span>Aufgabenblatt drucken</span><b>Drucken</b></button>
</div>
<div class="lpf-druckkopf"><strong>Lernpfad {S['nr']} {S['titel']}</strong><span>Name: ______________________ &nbsp; Datum: ____________</span><div><span class="lpf-ansicht"></span>{' · oHm: ohne Hilfsmittel lösen' if ohm else ''} · Lösungen: mathe.begreifbar.ch/{datei}</div></div>{koerper}

<div class="lpf-abschnitt">
<h2 id="anwendungen" data-anker="anwendungen">Anwendungsaufgaben</h2>
<p>{S['anwendung']}</p>{anw}
</div>

<h2 id="schluss">Sitzt es?</h2>
<p>Löse in der Kompetenzmatrix die Prüfaufgaben zu {pruef} und schätze deinen Stand neu ein.</p>

</main>
<aside class="toc-wrap"><div id="toc"></div></aside>
</div>
{FUSS[0]}
{FUSS[1]}
<script src="../nav.js"></script>
<script src="../suche.js"></script>
<script>
buildNav({{ bereich:'{'schwerpunkt' if fach == 's' else 'grundlagen'}', id:'{S['nav']}', kapitelNr:'{S['nr']}', kapitelTitel:'{S['titel']}' }});
{SKRIPT}</script>
</body>
</html>
'''


STIL_UEBERSICHT = '''
/* Kacheln wie auf leitprogramme.html: die Kachel führt zum Lernpfad, die Pille zur Themenseite */
.lp-fach { margin: 22px 0 4px; } .lp-fach.lp-gl { color: var(--blau); } .lp-fach.lp-sp { color: var(--lila); }
.lp-bereich { margin: 12px 0 6px; font-family: var(--serif); font-weight: 600; color: var(--tinte); }
.lp-nr { font-family: var(--mono); font-size: 0.66rem; font-weight: 700; padding: 2px 7px; border-radius: 4px; vertical-align: 1px; }
.lp-gl .lp-nr { background: var(--blau-hell); color: var(--blau); } .lp-sp .lp-nr { background: var(--lila-hell); color: var(--lila); }
.lp-kacheln { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 8px; }
.karte-lp { position: relative; display: flex; flex-direction: column; justify-content: center; gap: 2px; min-width: 0; min-height: 56px;
  background: var(--weiss); border: 1px solid var(--linie); border-radius: 8px; padding: 9px 9px 9px 15px; overflow: hidden;
  transition: transform 0.15s, box-shadow 0.15s, border-color 0.15s; }
.karte-lp::before { content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: var(--blau); }
.lp-sp .karte-lp::before { background: var(--lila); }
.karte-lp:hover, .karte-lp:focus-within { transform: translateY(-2px); box-shadow: var(--sl); border-color: var(--blau-rand); }
.karte-lp > .karte { position: absolute; inset: 0; z-index: 0; border-radius: 8px; }
.lp-zeile { position: relative; z-index: 1; pointer-events: none; display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
.lp-zeile .k-tit { font-family: var(--serif); font-size: 0.95rem; font-weight: 600; color: var(--tinte); line-height: 1.25; }
.lp-menge { position: relative; z-index: 1; pointer-events: none; font-size: 0.82rem; color: var(--tinte-2); }
.ts-link { pointer-events: auto; flex-shrink: 0; font-family: var(--mono); font-size: 0.66rem; font-weight: 700; letter-spacing: 0.3px; border-radius: 3px; padding: 1px 6px; text-decoration: none; border: 1px solid; }
.lp-gl .ts-link { color: var(--blau); background: var(--blau-hell); border-color: var(--blau-rand); }
.lp-sp .ts-link { color: var(--lila); background: var(--lila-hell); border-color: var(--lila-rand); }
.lp-gl .ts-link:hover, .lp-gl .ts-link:focus-visible { background: var(--blau); color: var(--weiss); }
.lp-sp .ts-link:hover, .lp-sp .ts-link:focus-visible { background: var(--lila); color: var(--weiss); }
'''
BEREICHE = {'g': {'1': 'Arithmetik/Algebra', '2': 'Gleichungen, Ungleichungen und Gleichungssysteme', '3': 'Funktionen', '4': 'Datenanalyse', '5': 'Geometrie'},
            's': {'1': 'Arithmetik/Algebra', '2': 'Gleichungen', '3': 'Funktionen', '4': 'Geometrie'}}


def uebersicht():
    """lernpfade.html: eine Kachel je fertigem Lernpfad, nach Fach und Lerngebiet."""
    bloecke = ''
    for fach, titel, klasse in (('g', 'Grundlagenfach', 'lp-gl'), ('s', 'Schwerpunktfach', 'lp-sp')):
        module = [importlib.import_module('lernpfad_' + p) for p in PFADE if p[0] == fach]
        if not module:
            continue
        bloecke += f'\n<h2 class="lp-fach {klasse}">{titel}</h2>\n<div class="{klasse}">'
        for lg, bereich in BEREICHE[fach].items():
            da = [m for m in module if m.SEITE['nr'][0] == lg]
            if not da:
                continue
            bloecke += f'\n<p class="lp-bereich"><span class="lp-nr">{lg}</span> {bereich}</p>\n<div class="lp-kacheln">'
            for m in da:
                S, teile = m.SEITE, sum(len(a['teile']) for a in m.AUFGABEN)
                tg = next(t for t in importlib.import_module('kompetenzen_' + S['matrix']).TEIL if t['nr'] == S['nr'])
                ts = tg['seite'] if isinstance(tg['seite'], str) else tg['seite'][0]
                bloecke += (f'\n  <div class="karte-lp">\n    <a href="{S["datei"]}" class="karte" aria-label="Lernpfad {S["nr"]} {S["titel"]}"></a>'
                            f'\n    <div class="lp-zeile"><span class="k-tit">{S["nr"]} {S["titel"]}</span><a href="{ts}" class="ts-link" title="Themenseite {S["nr"]} {S["titel"]}">{fach}{S["nr"]}</a></div>'
                            f'\n    <div class="lp-menge">{len(m.AUFGABEN)} Aufgaben mit {teile} Teilaufgaben</div>\n  </div>')
            bloecke += '\n</div>'
        bloecke += '\n</div>'
    return f'''<!DOCTYPE html>
<html lang="de-CH">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Lernpfade — Mathe begreifbar</title>
{SEO[0]}
{SEO[1]}
<link rel="stylesheet" href="schriften.css">
<link rel="stylesheet" href="style.css">
<!-- Diese Seite ist generiert: scripts/build-lernpfade.py aus scripts/lernpfade_liste.py. Nicht von Hand ändern. -->
<style>{STIL_UEBERSICHT}</style>
</head>
<body>
<div id="nav-root"></div>
<div class="page-wrap">
  <main class="content">
    <div class="page-titel">
      <div class="pt-bereich">ÜB · Nachschlagen</div>
      <h1 class="pt-h1">Lernpfade</h1>
      <p class="pt-untertitel">Ein Lernpfad ist die Aufgabensammlung zu einem Teilgebiet: Kernaufgaben, Vertiefung, freiwilliger Zusatz und Anwendungen. Zu jeder Aufgabe gibt es das Resultat und den ganzen Lösungsweg. Du wählst Niveau und Reihenfolge und kannst die Auswahl als Aufgabenblatt drucken.</p>
    </div>
{bloecke}

  </main>
</div>
{FUSS[0]}
{FUSS[1]}
<script src="nav.js"></script>
<script>buildNav({{ id: 'lernpfade' }});</script>
</body>
</html>
'''


def zwischen(s, marken):
    m = re.search(re.escape(marken[0]) + r'.*?' + re.escape(marken[1]), s, re.S)
    return m.group(0) if m else None


def main(argv):
    veraltet = False
    auftraege = [(m.SEITE['datei'], lambda m=m: seite(m)) for m in (
        importlib.import_module('lernpfad_' + p) for p in ([argv[argv.index('--nur') + 1]] if '--nur' in argv else PFADE))]
    if '--nur' not in argv:
        auftraege.append(('lernpfade.html', uebersicht))
    for datei, bauen in auftraege:
        ziel = os.path.join(ROOT, datei)
        neu = bauen()
        if fehler:
            print('FEHLER in den Lernpfaden:', *dict.fromkeys(fehler), sep='\n  ')
            return 2
        alt = open(ziel, encoding='utf-8').read() if os.path.isfile(ziel) else ''
        for marken in (SEO, FUSS):                               # gehören build-seo.py
            behalten = zwischen(alt, marken)
            if behalten:
                neu = neu.replace(zwischen(neu, marken), behalten)
        if neu == alt:
            print(f"{datei} aktuell.")
        elif '--check' in argv:
            veraltet = True
            print(f"{datei} VERALTET — python3 scripts/build-lernpfade.py")
        else:
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            open(ziel, 'w', encoding='utf-8').write(neu)
            print(f"{datei} geschrieben.")
    return 1 if veraltet else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
