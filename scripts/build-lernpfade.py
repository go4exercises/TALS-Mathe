#!/usr/bin/env python3
r"""Baut die Lernpfade (lernpfade/*.html): Übungsaufgaben zu einem Teilgebiet in vier Stufen, mit Resultat und Lösungsweg.

Gepflegt werden die Datendateien scripts/lernpfad_<fach><lg>_<nr>.py (Felder: Kopf von lernpfad_s1_3.py). Die Seite ist
ganz generiert; nur die Blöcke SEO und FUSS schreibt build-seo.py, sie werden übernommen. Der Wortlaut der Kompetenzen kommt
aus der Themenseite, die Links «Lernen», «Automatisieren», «Verknüpfen» aus der Kompetenzmatrix (kompetenzen_<…>.py):
Ein neuer Clip oder Trainer steht so an beiden Orten.

  python3 scripts/build-lernpfade.py            schreiben (danach build-seo.py und build-suchindex.py)
  python3 scripts/build-lernpfade.py --check    nur prüfen (so ruft der Pre-Flight es auf)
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

PFADE = ['s1_3']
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
.lpf-anleitung p:last-child { margin-bottom: 0; }
.lpf-tafel { display: table !important; width: 100%; border-collapse: collapse; background: var(--weiss); border: 1px solid var(--linie); margin: 16px 0 6px; font-size: 0.9rem; }
.lpf-tafel th, .lpf-tafel td { padding: 8px 10px; border-bottom: 1px solid var(--linie); text-align: center; vertical-align: top; }
.lpf-tafel thead th { background: var(--lila-hell); color: var(--lila); font-weight: 700; }
.lpf-tafel th:first-child { text-align: left; font-weight: 600; }
.lpf-tafel small { display: block; color: var(--tinte-2); font-weight: 400; }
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
.lpf-res { grid-column: 2; color: var(--gruen); font-weight: 600; }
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
.lpf-schritt mjx-container[display="true"] { margin: 7px 0 !important; text-align: left !important; }
.lpf-fazit { font-weight: 600; color: var(--gruen); }
.lpf-rechner { display: inline-block; font-size: 0.92rem; }
.lpf-rechner code { background: var(--weiss); overflow-wrap: anywhere; }
.lpf-nb { white-space: nowrap; }
.lpf-bild { display: block; width: 100%; max-width: 620px; margin: 8px 0; }
@media (max-width: 600px) {
  .lpf-tafel { font-size: 0.8rem; } .lpf-tafel th, .lpf-tafel td { padding: 6px 4px; }
  .lpf-nachlesen { margin-left: 0; flex-basis: 100%; }
}
@media print { .lpf-knoepfe, .toc-wrap { display: none; } .lpf-aufg { break-inside: avoid; box-shadow: none; } }
'''

SKRIPT = '''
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
    return km.binden(t).replace('class="km-nb"', 'class="lpf-nb"')


def zahl(n, wort):
    return f'{n} {wort if n != 1 else wort[:-1]}'                # Aufgaben/Aufgabe, Teilaufgaben/Teilaufgabe


def rechnerzeile(m):
    return (f'<span class="lpf-rechner">Rechner: <code>{html.escape(m.group(1))}</code> zeigt '
            f'<code>{html.escape(m.group(2))}</code></span>')


def laenge(tex):
    """Grobe Breite in Zeichen: Befehle zählen wie ein Zeichen, Klammern der Schreibweise gar nicht."""
    s = re.sub(r'\\(?:left|right|[,;!()\[\]])', '', tex)
    return len(re.sub(r'[{}^_]', '', re.sub(r'\\[a-zA-Z]+', 'x', s)))


def steht_da(t):
    """Endet der Lösungsweg schon sichtbar beim Resultat? Sonst hängt aufgabe() es an, der Weg soll für sich stehen."""
    glied = lambda f: [x.strip() for x in re.split(r'=|\\approx|\\iff', f)]
    soll = [glied(f)[-1] for f in re.findall(r'\\\((.*?)\\\)', t['resultat'])]
    ist = {x for a, b in re.findall(r'\\\((.*?)\\\)|\\\[(.*?)\\\]', t['loesung'], re.S) for x in glied(a or b)}
    return t['resultat'].startswith('\\(') and len(soll) < 3 and all(x in ist for x in soll)


def aufgabe(a, nr, modul, ziele, ohm):
    wo = f"{modul.SEITE['datei']} {a['id']}"
    stufe = dict((s, k) for s, _, k in STUFEN)[a['stufe']]
    if 'niveau' in a:
        if a['niveau'] not in NIVEAU:
            fehler.append(f'{wo}: niveau «{a["niveau"]}»')
        stufe += ' · ' + a['niveau']
    lesen = ''
    if a.get('lernen'):
        text, ziel = modul.LERNEN[a['lernen']]
        if ziel.partition('#')[0] not in ziele:
            fehler.append(f'{wo}: {ziel} gehört zu keiner Seite, die in der Kompetenzmatrix unter «Lernen» steht')
        lesen = f'<span class="lpf-nachlesen">Nachlesen: {link(text, ziel, wo)}</span>'
    lang = max(max(laenge(t['text']), laenge(t['resultat'])) for t in a['teile']) > 30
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
                  f'<div class="lpf-res lpf-zu" hidden><div class="lpf-formeln">{binden(t["resultat"])}</div></div></div>')
        loesung = re.sub(r'\[\[(.*?)\|(.*?)\]\]', rechnerzeile, binden(t['loesung']))
        if not steht_da(t):
            loesung += f'<div class="lpf-fazit">Resultat: {binden(t["resultat"])}</div>'
        weg += f'\n    <div class="lpf-schritt"><span class="lpf-bst">{b})</span><div class="lpf-formeln">{loesung}</div></div>'
    return f'''
<article class="block block-aufg lpf-aufg" id="aufg-{a['id']}" aria-labelledby="t-{a['id']}">
  <div class="lpf-kopf"><span class="lpf-nr">{nr}</span><h4 id="t-{a['id']}">{a['titel']}</h4>
    <span class="lpf-marke">{stufe}</span><span class="lpf-marke">{a['kompetenz']}</span>{'<abbr class="lpf-marke" title="ohne Hilfsmittel">oHm</abbr>' if a['id'] in ohm else ''}</div>
  <p>{binden(a['auftrag'])}</p>{a.get('bild', '')}{wahl}
  <div class="lpf-teile{' lpf-lang' if lang else ''}">{teile}
  </div>
  <div class="lpf-knoepfe"><button type="button" class="lpf-knopf" data-zeigt=".lpf-res" aria-expanded="false" aria-describedby="t-{a['id']}">Resultat</button><button type="button" class="lpf-knopf" data-zeigt=".lpf-weg" aria-expanded="false" aria-describedby="t-{a['id']}">Ganzer Lösungsweg</button>{lesen}</div>
  <div class="lpf-weg lpf-zu" hidden>{weg}
  </div>
</article>'''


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

    # oHm: nur, wo der Lehrplan die Kompetenz «auch ohne Hilfsmittel» verlangt und die Aufgabe keinen Rechner braucht
    ohm_ids = {k for k, w in zip(ids, worte) if 'auch ohne Hilfsmittel' in w}
    ohm = {a['id'] for a in AUFG if not a['rechner'] and set(a['kompetenz'].split(', ')) <= ohm_ids}

    def stufe_html(s, name, k):
        auswahl = [a for a in AUFG if a['stufe'] == s and (k is None or a['kompetenz'] == ids[k])]
        ziele = [z.partition('#')[0] for komp in tg['kompetenzen'] for links in komp['lernen'].values() for _, z in links or []]
        minuten = modul.ZEIT[s] if k is None else modul.ZEIT[s][k]
        n = sum(len(a['teile']) for a in auswahl)
        frei = ' · freiwillig' if s == 'zusatz' else ''
        angabe = f"{zahl(len(auswahl), 'Aufgaben')}, {zahl(n, 'Teilaufgaben')} · etwa {minuten} Minuten{frei}"
        block = ''.join(aufgabe(a, nummern[a['id']], modul, ziele, ohm) for a in auswahl)
        return (f'\n<h3 class="lpf-stufe" id="{s}{"" if k is None else "-" + str(k + 1)}">{name} <small>{angabe}</small></h3>{block}'
                if k is not None else f'\n<p class="lpf-wortlaut">{angabe}</p>{block}'), n, minuten

    # Abschnitte je Kompetenz
    koerper, zeilen = '', ''
    for k, (nr, wort) in enumerate(zip(ids, worte)):
        komp, wo = tg['kompetenzen'][k], f'{datei} {nr}'
        teile = {s: stufe_html(s, name, k) for s, name, _ in STUFEN[:3]}
        lernen = [f'{name}: {", ".join(link(t, z, wo) for t, z in komp["lernen"][art])}'
                  for art, name in LERNEN if komp['lernen'].get(art)]
        alternativ = [link(t, z, wo) for t, z in komp['automatisieren'] if not z.startswith('leitprogramme/')] if isinstance(komp['automatisieren'], list) else []
        koerper += (f'\n\n<h2 id="k{k + 1}">{nr} {S["kurz"][k]}</h2>\n<p class="lpf-wortlaut"><strong>Kompetenz:</strong> {binden(wort)}</p>'
                    + kasten('Lernen', lernen) + teile['kern'][0]
                    + (kasten('Lieber mit einem Werkzeug üben?', alternativ) if alternativ else '')
                    + teile['vertiefung'][0] + teile['zusatz'][0]
                    + kasten('Verknüpfen', [link(t, z, wo) for t, z in komp['verknuepfen']]))
        zeilen += (f'\n    <tr><th scope="row"><a href="#k{k + 1}">{nr} {S["kurz"][k]}</a></th>'
                   + ''.join(f'<td><a href="#{s}-{k + 1}">{teile[s][1]}</a><small>{teile[s][2]} min</small></td>' for s, _, _ in STUFEN[:3]) + '</tr>')
    anw, n_anw, min_anw = stufe_html('anwendung', 'Anwendungsaufgaben', None)
    zeilen += (f'\n    <tr><th scope="row"><a href="#anwendungen">Anwendungsaufgaben</a></th>'
               f'<td colspan="3"><a href="#anwendungen">{n_anw}</a><small>{min_anw} min</small></td></tr>')
    pruef = ' · '.join(link(nr, f'kompetenzen.html#k-{fach}{nr.replace(".", "-")}', datei) for nr in ids)
    n_alle = sum(len(a['teile']) for a in AUFG)
    if f"{len(AUFG)} Aufgaben mit {n_alle} Teilaufgaben" not in S['lead']:
        fehler.append(f'{datei}: Zahlen im Lead stimmen nicht ({len(AUFG)} Aufgaben, {n_alle} Teilaufgaben)')
    fachname = dict((f, n) for f, n, _ in km.FAECHER)[fach]
    vor = ' · '.join(link(*v, datei) for v in S['vorlink'])
    praes = tg['kompetenzen'][0]['lernen']['praesentation'][0][1].partition('#')[0]
    themenseite = tg['seite'] if isinstance(tg['seite'], str) else tg['seite'][0]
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
<style>{STIL}</style>
</head>
<body>
<div id="nav-root"></div>
<div class="page-wrap">
<main class="content">

<div class="page-titel">
  <div class="pt-bereich">{fachname} · Teilgebiet {S['nr']} · Üben</div>
  <h1 class="pt-h1">Lernpfad {S['titel']}</h1>
</div>

<p class="lead">{S['lead']}</p>

<h2 id="anleitung">So arbeitest du</h2>
<div class="lpf-anleitung">
  <p>Löse zuerst die <strong>Kernaufgaben</strong>, in jeder Aufgabe von a) an. Vergleiche mit «Resultat». Stimmt etwas nicht, suche den Fehler zuerst selbst und öffne dann «Ganzer Lösungsweg». Bei «Richtig oder falsch» und beim Zuordnen tippst du die Antwort an und siehst sofort, ob sie stimmt.</p>
  <p>Danach folgen <strong>Vertiefung</strong> und <strong>Anwendungsaufgaben</strong>. Die Kern- und Vertiefungsaufgaben solltest du alle sicher können. Der <strong>Zusatz</strong> ist freiwillig. Diese vier Stufen ordnen die Aufgaben. Sie sind eine andere Einteilung als Verstehen, Anwenden und Übertragen in der <a href="../kompetenzen.html#{tid}">Kompetenzmatrix</a>.</p>
  <p><strong>oHm</strong> heisst «ohne Hilfsmittel»: Diese Aufgaben löst du ohne Taschenrechner und ohne Formelsammlung, so verlangt es der Lehrplan. Bei den übrigen Aufgaben ist beides erlaubt, ausser der Auftrag sagt etwas anderes.</p>
  <p><strong>Vorwissen:</strong> {binden(S['vorwissen'])} Unsicher? {vor}</p>
  <p><strong>Neu im Thema?</strong> Beginne mit der {link('Präsentation', praes, datei)}. Bei jeder Aufgabe steht unter «Nachlesen» das passende Thema daraus. Die Präsentation braucht einen grossen Bildschirm, am Handy hilft die <a href="../{themenseite}">Themenseite</a>.</p>
</div>
<table class="lpf-tafel">
  <thead><tr><th scope="col">Teilaufgaben</th><th scope="col">Kern</th><th scope="col">Vertiefung</th><th scope="col">Zusatz</th></tr></thead>
  <tbody>{zeilen}
  </tbody>
</table>{koerper}

<h2 id="anwendungen">Anwendungsaufgaben</h2>
<p>{S['anwendung']}</p>{anw}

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


def zwischen(s, marken):
    m = re.search(re.escape(marken[0]) + r'.*?' + re.escape(marken[1]), s, re.S)
    return m.group(0) if m else None


def main(argv):
    veraltet = False
    for pfad in PFADE:
        modul = importlib.import_module('lernpfad_' + pfad)
        ziel = os.path.join(ROOT, modul.SEITE['datei'])
        neu = seite(modul)
        if fehler:
            print('FEHLER in den Lernpfaden:', *dict.fromkeys(fehler), sep='\n  ')
            return 2
        alt = open(ziel, encoding='utf-8').read() if os.path.isfile(ziel) else ''
        for marken in (SEO, FUSS):                               # gehören build-seo.py
            behalten = zwischen(alt, marken)
            if behalten:
                neu = neu.replace(zwischen(neu, marken), behalten)
        if neu == alt:
            print(f"{modul.SEITE['datei']} aktuell.")
        elif '--check' in argv:
            veraltet = True
            print(f"{modul.SEITE['datei']} VERALTET — python3 scripts/build-lernpfade.py")
        else:
            os.makedirs(os.path.dirname(ziel), exist_ok=True)
            open(ziel, 'w', encoding='utf-8').write(neu)
            print(f"{modul.SEITE['datei']} geschrieben.")
    return 1 if veraltet else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
