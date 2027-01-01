#!/usr/bin/env python3
"""Baut die Kompetenzmatrix in kompetenzen.html (zwischen <!-- MATRIX:ANFANG … --> und <!-- MATRIX:ENDE -->).

Zwei Teile: Grundlagenfach und Schwerpunktfach. Gepflegt wird die Zuordnung in
scripts/kompetenzen_g<n>.py und _s<n>.py (Regeln: scripts/kompetenzen_daten.py). Der
Wortlaut der Kompetenzen kommt aus dem Block .rlp-kompetenzen der Themenseite und
steht darum nirgends ein zweites Mal. Gleiche Bauart wie in Physik; dort ohne Faecher,
dafuer mit Vorauswahl des Einheitentrainers.

  python3 scripts/build-kompetenzen.py            schreiben
  python3 scripts/build-kompetenzen.py --check    nur pruefen (so ruft der Pre-Flight es auf)
  python3 scripts/build-kompetenzen.py --nur g4 VORSCHAU.html
                                                  nur eine Datendatei pruefen und als Vorschau schreiben (die Seite
                                                  bleibt unberuehrt; mit laufendem Server auf Port 8911 zu oeffnen)
Exit 0 = aktuell, 1 = veraltet, 2 = Fehler: toter Link, fehlendes Material, Zahl der
Kompetenzen stimmt nicht mit der Themenseite ueberein.
"""
import html
import importlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from kompetenzen_daten import FAECHER  # noqa: E402

SEITE = os.path.join(ROOT, 'kompetenzen.html')
ANFANG = '<!-- MATRIX:ANFANG — generiert von scripts/build-kompetenzen.py, nicht von Hand ändern -->'
ENDE = '<!-- MATRIX:ENDE -->'
AUSWAHL_A, AUSWAHL_E = '<!-- AUSWAHL:ANFANG — generiert -->', '<!-- AUSWAHL:ENDE -->'
LERNEN = [('praesentation', 'Präsentation'), ('themenseite', 'Themenseite'),
          ('leitprogramm', 'Leitprogramm'), ('clips', 'Clips')]
STAND = ['noch nicht', 'mit Hilfe', 'meistens', 'sicher']
STUFEN = ['Verstehen', 'Anwenden', 'Übertragen']
KURZ = {'g': 'GF', 's': 'SP'}
fehler, verweise, vorhanden = [], [], set()
_text = {}


def lesen(rel):
    if rel not in _text:
        p = os.path.join(ROOT, rel)
        _text[rel] = open(p, encoding='utf-8').read() if os.path.isfile(p) else None
    return _text[rel]


def pruefen(ziel, wo):
    rel, _, anker = ziel.partition('#')
    t = lesen(rel)
    if t is None:
        fehler.append(f'{wo}: {rel} gibt es nicht')
    elif anker.startswith(('thema=', 'bereich=', 'teil=')):      # Vorwahl eines Trainers oder Themas einer Praesentation
        werte = anker.partition('=')[2].split(',')
        if rel.startswith('praesentationen/'):
            n = len(re.findall(r'^(?:folie|aufgaben)\(', t, re.M))
            if n and not (werte[0].isdigit() and 1 <= int(werte[0]) <= n):
                fehler.append(f'{wo}: {rel} hat kein Thema {werte[0]} (1 bis {n})')
        else:
            for w in werte:
                if not re.search(rf"""(?:\b{w}\s*:\s*[{{\[]|['"]{w}['"])""", t):
                    fehler.append(f'{wo}: {rel} kennt kein Thema «{w}»')
    elif anker and f'id="{anker}"' not in t:
        fehler.append(f'{wo}: {ziel} — Anker gibt es nicht')


def link(text, ziel, wo):
    pruefen(ziel, wo)
    rel = ziel.partition('#')[0]
    # Seiten mit eigenem Aussehen ohne Menue oeffnen wie ueberall in neuem Fenster
    if rel.startswith(('praesentationen/', 'werkzeuge/', 'simulationen/')) and 'nav.js"' not in (lesen(rel) or 'nav.js"'):
        return (f'<a href="{ziel}" target="_blank" rel="noopener" '
                f'title="öffnet in neuem Fenster">{html.escape(text)}&nbsp;<span aria-hidden="true">↗</span></a>')
    return f'<a href="{ziel}">{html.escape(text)}</a>'


def liste(links, wo):
    return ' · '.join(link(t, z, wo) for t, z in links)


def wortlaut(tg):
    """`seite` darf eine Liste sein: 2.2 hat im Grundlagenfach zwei Seiten mit je einer eigenen Kompetenz."""
    texte = []
    for seite in [tg['seite']] if isinstance(tg['seite'], str) else tg['seite']:
        m = re.search(r'<div class="rlp-kompetenzen">.*?<ul>(.*?)</ul>', lesen(seite) or '', re.S)
        texte += [' '.join(x.split()) for x in re.findall(r'<li>(.*?)</li>', m.group(1), re.S)] if m else []
    return texte


def verbindung(k, wo):
    """Stufe 3 braucht oft eine zweite Kompetenz: verbindet=[('s3.1-4', 'Extremwertaufgaben')] nennt sie."""
    teile = []
    for kid, name in k.get('verbindet', []):
        m = re.fullmatch(r'([gs])([\d.]+[a-z]?)-(\d)', kid)
        if not m:
            fehler.append(f'{wo}: verbindet «{kid}» — erwartet wird z. B. s3.1-4')
            continue
        verweise.append((wo, kid))
        teile.append(f'<a href="#k-{kid.replace(".", "-")}">{KURZ[m.group(1)]}&nbsp;{m.group(2)}-{m.group(3)}</a> {html.escape(name)}')
    return f'<p class="km-verbindet">Verbindet mit {", ".join(teile)}</p>' if teile else ''


def schritte(k, wo):
    """Naechster Schritt je Einschaetzung: 0 Lernen, 1 Ueben, 2 Automatisieren, 3 Verknuepfen."""
    lernen = k['lernen']
    if not (lernen.get('leitprogramm') and lernen.get('clips')):
        return []                                    # die Luecke meldet zeile()
    auto, ver = k['automatisieren'], k['verknuepfen']
    return [
        'Lernen: ' + link('Leitprogramm, ' + lernen['leitprogramm'][0][0], lernen['leitprogramm'][0][1], wo)
        + ' oder ' + link('Clip «' + lernen['clips'][0][0] + '»', lernen['clips'][0][1], wo),
        'Üben: ' + liste(k.get('lernpfad') or k['uebergang'], wo) + ', danach die Prüfaufgabe der Stufe 2',
        ('Automatisieren: ' + liste(auto, wo)) if isinstance(auto, list)
        else 'Prüfaufgabe der Stufe 2 ohne Hilfe lösen',
        'Verknüpfen: ' + liste(ver, wo) + ', dazu die Prüfaufgabe der Stufe 3']


def tid(fach, tg):
    return f"tg-{fach}{tg['nr'].replace('.', '-')}"


def zeile(fach, tg, i, text, k):
    nr = f"{tg['nr']}-{i}"
    kid = f"k-{fach}{nr.replace('.', '-')}"
    vorhanden.add(fach + nr)
    zellen = []
    for art, name in LERNEN:
        if art == 'praesentation' and k['lernen'].get(art, '') is None:
            continue                                 # ausdruecklich: zu diesem Thema gibt es keine
        if not k['lernen'].get(art):
            fehler.append(f'{nr}: kein Material unter «{name}»')
            continue
        zellen.append(f'<div class="km-art"><span class="km-was">{name}</span> {liste(k["lernen"][art], nr)}</div>')
    ueben = (''.join(f'<div class="km-art">{link(t, z, nr)}</div>' for t, z in k['lernpfad']) if k.get('lernpfad')
             else '<div class="km-art km-leer">Lernpfad folgt</div>')
    auto = k['automatisieren']
    auto = (''.join(f'<div class="km-art">{link(t, z, nr)}</div>' for t, z in auto) if isinstance(auto, list)
            else f'<div class="km-art km-leer">{html.escape(auto)}</div>')
    if not k['verknuepfen']:
        fehler.append(f'{nr}: kein Material unter «Verknüpfen»')
    ver = ''.join(f'<div class="km-art">{link(t, z, nr)}</div>' for t, z in k['verknuepfen'])
    stand = ''.join(
        f'<label class="km-wahl"><input type="radio" name="{kid}" value="{s}">'
        f'<span class="km-kreis km-kreis-{s}" aria-hidden="true"></span><span>{n}</span></label>'
        for s, n in enumerate(STAND))
    naechst = ''.join(f'<span data-schritt="{s}" hidden>{t}</span>' for s, t in enumerate(schritte(k, nr)))
    if len(k['stufen']) != 3:
        fehler.append(f'{nr}: {len(k["stufen"])} Stufen statt 3')
    stufen = ''
    for s, stufe in enumerate(k['stufen']):
        kann, aufgabe, loesung = map(binden, stufe)
        block = re.search(r'<(?:svg|div|p|ol|ul)\b', aufgabe)          # Bild, Tabelle, Liste nicht in den Absatz
        schnitt = block.start() if block else len(aufgabe)
        aufgabe = f'<p>{aufgabe[:schnitt]}</p>{aufgabe[schnitt:]}'
        if '$' in kann + aufgabe + loesung or 'ß' in kann + aufgabe + loesung:
            fehler.append(f'{nr} Stufe {s + 1}: «$» oder «ß» im Text')
        stufen += (f'\n        <div class="km-stufe"><div class="km-stufe-kopf">{s + 1} · {STUFEN[s]}</div>'
                   f'<p class="km-kann">{kann}</p>{verbindung(k, nr) if s == 2 else ""}{aufgabe}'
                   f'<details class="km-loesung"><summary>Lösung</summary><div>{loesung}</div></details></div>')
    return f'''
  <tbody class="km-komp" id="{kid}" data-nr="{fach}{nr}">
    <tr class="km-matrix">
      <th scope="row" data-spalte="Kompetenz"><span class="km-nr">{nr}</span> {text}</th>
      <td data-spalte="Lernen">{''.join(zellen)}</td>
      <td data-spalte="Üben">{ueben}</td>
      <td data-spalte="Automatisieren">{auto}</td>
      <td data-spalte="Verknüpfen">{ver}</td>
      <td data-spalte="Mein Stand"><fieldset class="km-stand"><legend class="km-sr">Mein Stand bei {nr}</legend>{stand}</fieldset></td>
    </tr>
    <tr class="km-mehr">
      <td colspan="6">
        <p class="km-schritt" aria-live="polite" hidden><strong>Nächster Schritt</strong> {naechst}</p>
        <details class="km-stufen"><summary>Drei Stufen mit Prüfaufgaben</summary>
        <div class="km-stufen-raster">{stufen}
        </div></details>
      </td>
    </tr>
  </tbody>'''


def teilgebiet(fach, tg):
    """Titel als h2 mit id: Daran schneidet build-suchindex.py, so ist jedes Teilgebiet einzeln zu finden."""
    texte = wortlaut(tg)
    if len(texte) != len(tg['kompetenzen']):
        fehler.append(f"{tg['nr']}: Themenseite hat {len(texte)} Kompetenzen, die Datendatei {len(tg['kompetenzen'])}")
    zeilen = ''.join(zeile(fach, tg, i, t, k) for i, (t, k) in enumerate(zip(texte, tg['kompetenzen']), 1))
    zusatz = ('\n<p class="km-zusatz">Ergänzung für TALS: Dieses Teilgebiet geht über den Lehrplan (RLP-BM 2030) hinaus.</p>'
              if tg.get('ergaenzung') else '')
    return f'''
<section class="km-tg" id="{tid(fach, tg)}" aria-labelledby="h-{tid(fach, tg)}">
<h2 id="h-{tid(fach, tg)}"><span class="km-sr">{dict((f, n) for f, n, _ in FAECHER)[fach]} </span>{tg['nr']} {tg['titel']}</h2>{zusatz}
<table class="km-tabelle">
  <thead><tr>
    <th scope="col">Kompetenz <small>{'Ergänzung dieses Lehrmittels' if zusatz else 'Wortlaut des Lehrplans'}</small></th>
    <th scope="col">Lernen <small>Stoff erarbeiten</small></th>
    <th scope="col">Üben <small>Aufgaben lösen</small></th>
    <th scope="col">Automatisieren <small>sicher und schnell werden</small></th>
    <th scope="col">Verknüpfen <small>Zusammenhänge erkunden</small></th>
    <th scope="col">Mein Stand <small>so gut kann ich es</small></th>
  </tr></thead>{zeilen}
</table>
</section>'''


def binden(t):
    """Klammer oder Satzzeichen bleibt bei seiner Formel (MathJax-SVG laesst sonst davor und danach umbrechen)."""
    return re.sub(r'(?<!\\)(\(?)(\\\(.*?\\\))([).,;:?!]*)',
                  lambda m: f'<span class="km-nb">{m.group(0)}</span>' if m.group(1) or m.group(3) else m.group(0), t)


def fach_id(fach):
    return {'g': 'glf', 's': 'spf'}[fach]


def auswahl(faecher):
    """Oben die zwei Faecher, darunter je Fach seine Teilgebiete: echte Links, das Seitenskript zeigt das Gewaehlte."""
    h = '\n<nav class="km-auswahl" id="matrix" aria-label="Fach und Teilgebiet wählen">\n  <div class="km-faecher">'
    for f, name, _ in FAECHER:
        h += f'<a class="km-fach-wahl km-{f}" href="#{fach_id(f)}" data-fach="{f}">{name} <small></small></a>'
    h += '</div>'
    for f, name, gebiete in faecher:
        h += (f'\n  <div class="km-teile km-{f}" data-fach="{f}">'
              f'<a class="km-tg-wahl" href="#{fach_id(f)}" data-tg="">Alle Teilgebiete <small></small></a>')
        for gebiet, teil in gebiete:
            h += f'\n    <div class="km-gruppe"><span class="km-gruppe-titel">{gebiet}</span>'
            for tg in teil:
                h += (f'<a class="km-tg-wahl" href="#{tid(f, tg)}" data-tg="{tid(f, tg)}">'
                      f'<b>{tg["nr"]}</b> {tg["titel"]} <small></small></a>')
            h += '</div>'
        h += '</div>'
    return h + '\n</nav>\n'


def laden(nur=None):
    """[(Kuerzel, Name, [(Lerngebiet, [Teilgebiete])])] aus den Datendateien; nur='g4' laedt eine einzige."""
    return [(f, name, [(gebiet, [tg for m in module if nur in (None, m) for tg in importlib.import_module('kompetenzen_' + m).TEIL])
                       for gebiet, module in gebiete]) for f, name, gebiete in FAECHER]


def vorschau(nur, ziel):
    teile = [''.join(teilgebiet(f, tg) for _, teil in gebiete for tg in teil) for f, _, gebiete in laden(nur)]
    if not any(teile):
        fehler.append(f'«{nur}» steht nicht in FAECHER')
    if fehler:
        print(f'FEHLER in kompetenzen_{nur}.py:', *dict.fromkeys(fehler), sep='\n  ')
        return 2
    seite = open(SEITE, encoding='utf-8').read()
    kopf = seite.split('<body>')[0].replace('<head>', '<head>\n<base href="http://localhost:8911/">', 1)
    koerper = ''.join(f'<section class="km-{f}">{t}</section>' for (f, _, _), t in zip(FAECHER, teile) if t)
    koerper = koerper.replace('<details', '<details open')
    open(ziel, 'w', encoding='utf-8').write(
        kopf.replace("ignoreHtmlClass:'km-stufen-raster'", '') + f'<body><div><main class="content">{koerper}</main></div></body></html>')
    print(f'kompetenzen_{nur}.py in Ordnung, Vorschau: {ziel}')
    return 0


def main(argv):
    if '--nur' in argv:
        return vorschau(*argv[argv.index('--nur') + 1:][:2])
    faecher = laden()
    matrix = ''.join(
        f'\n<section class="km-fach km-{f}" id="fach-{f}" data-fach="{f}">\n<h2>{name}</h2>'
        + ''.join(teilgebiet(f, tg) for _, teil in gebiete for tg in teil) + '\n</section>'
        for f, name, gebiete in faecher)
    fehler.extend(f'{wo}: verbindet {kid} gibt es nicht' for wo, kid in verweise if kid not in vorhanden)
    alt = open(SEITE, encoding='utf-8').read()
    if alt.count(ANFANG) != 1 or alt.count(ENDE) != 1:
        fehler.append('kompetenzen.html: MATRIX-Marken fehlen oder stehen doppelt')
    if fehler:
        print('FEHLER in der Kompetenzmatrix:', *dict.fromkeys(fehler), sep='\n  ')
        return 2
    a, rest = alt.split(ANFANG)
    neu = a + ANFANG + matrix + '\n' + ENDE + rest.split(ENDE)[1]
    if neu.count(AUSWAHL_A) != 1 or neu.count(AUSWAHL_E) != 1:
        print('FEHLER: kompetenzen.html: AUSWAHL-Marken fehlen oder stehen doppelt')
        return 2
    neu = neu.split(AUSWAHL_A)[0] + AUSWAHL_A + auswahl(faecher) + AUSWAHL_E + neu.split(AUSWAHL_E)[1]
    alle = [tg for _, _, gebiete in faecher for _, teil in gebiete for tg in teil]
    n = sum(len(tg['kompetenzen']) for tg in alle)
    if neu == alt:
        print(f'Kompetenzmatrix aktuell ({n} Kompetenzen, {len(alle)} Teilgebiet(e)).')
        return 0
    if '--check' in argv:
        print('Kompetenzmatrix VERALTET — python3 scripts/build-kompetenzen.py')
        return 1
    open(SEITE, 'w', encoding='utf-8').write(neu)
    print(f'Kompetenzmatrix geschrieben ({n} Kompetenzen, {len(alle)} Teilgebiet(e)).')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
