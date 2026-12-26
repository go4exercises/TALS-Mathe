"""Vergleicht an jedem festen Datensatz des Leitprogramms die beiden Quartil-Verfahren.

  python3 scripts/lp/masszahlen/pruef-quartile.py

«Hand» = Median der Hälften (Themenseite g4-3: bei ungeradem n ohne den Median) — danach rechnet das Leitprogramm.
«INKL» = QUARTILE.INKL der Tabellenkalkulation (lineare Interpolation am Platz 1 + (n − 1) · p), gegengerechnet
mit statistics.quantiles(method='inclusive'). Listen: jede Strichpunkt-Liste (ab vier Zahlen) aus der gebauten
Seite, den beiden .tex und feste-listen.json. Die Ausgabe steht im README."""
import html
import json
import os
import re
import statistics as st

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
HIER = os.path.dirname(os.path.abspath(__file__))


def hand(l):
    s = sorted(l)
    h = len(s) // 2
    return st.median(s[:h]), st.median(s[len(s) - h:])


def inkl(l):
    q = st.quantiles(l, n=4, method='inclusive')
    return q[0], q[2]


listen = {}


def sammle(text, woher):
    text = html.unescape(re.sub(r'<[^>]+>', ' ', text))
    text = re.sub(r'\\quad|\\[ ,;]|[$]', ' ', text)
    for m in re.finditer(r'-?\d+(?:\.\d+)?(?:\s*;\s*-?\d+(?:\.\d+)?){3,}', text):
        l = tuple(float(x) for x in re.split(r'\s*;\s*', m.group(0).strip()))
        listen.setdefault(tuple(sorted(l)), woher)


sammle(open(os.path.join(W, 'leitprogramme', 'masszahlen.html'), encoding='utf-8').read(), 'Seite')
for n in ('gesamttest.tex', 'bewertungspaket.tex'):
    sammle(open(os.path.join(W, 'downloads', 'leitprogramme', 'masszahlen', n), encoding='utf-8').read(), n)
fl = json.load(open(os.path.join(HIER, 'feste-listen.json'), encoding='utf-8'))
for e in (fl.values() if isinstance(fl, dict) else fl):
    l = e if isinstance(e, list) and e and not isinstance(e[0], (list, dict)) else (e.get('werte') if isinstance(e, dict) else None)
    if l and len(l) >= 4:
        listen.setdefault(tuple(sorted(float(x) for x in l)), 'Clips')

gleich = versch = 0
for l, woher in sorted(listen.items(), key=lambda kv: (len(kv[0]), kv[0])):
    a, b = hand(l), inkl(l)
    ok = all(abs(x - y) < 1e-9 for x, y in zip(a, b))
    gleich += ok
    versch += not ok
    print('%-7s n=%-3d %-62s Hand %g / %g   INKL %g / %g' % ('gleich' if ok else 'ANDERS', len(l),
          '; '.join('%g' % v for v in l)[:60], a[0], a[1], b[0], b[1]), ' [%s]' % woher)
print('%d Listen: %d gleich, %d verschieden' % (gleich + versch, gleich, versch))
