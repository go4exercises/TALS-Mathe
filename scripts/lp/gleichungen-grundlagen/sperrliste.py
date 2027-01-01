"""Gleicht die Sperrliste der Übungen (SPERRE in seite.js) maschinell mit den festen Aufgaben ab (HOWTO §15).

  python3 scripts/lp/gleichungen-grundlagen/sperrliste.py               # prüfen: Exit 1, wenn ein Schlüssel fehlt
  python3 scripts/lp/gleichungen-grundlagen/sperrliste.py --schreiben   # den Block SPERRE-AUTO in seite.js neu schreiben
  python3 scripts/lp/gleichungen-grundlagen/sperrliste.py --schreiben --neu   # dasselbe, alte Schlüssel verwerfen

Liest alle Gleichungen in LaTeX aus Seite (seite.py, seite.js ohne den Übungsblock), Clips (clips.py), Gesamttest
und Bewertungspaket (*.tex) sowie der Themenseite samt ihren Clips und bildet dieselben Schlüssel wie die Übungstypen:
  li|a|b|c|d  a·x + b = c·x + d (Seiten sortiert)      dv|n|b|c  x/n + b = c      qu|p|q  x² + p·x + q = 0
  wu|a|b      √(x + a) = b           br|a|p|b  a/(x − p) = b
Jeder gefundene Schlüssel muss in SPERRE stehen. Sachaufgaben (re, sw, un, sy) haben keine Formel im Text und
stehen von Hand in der Liste; das Skript zählt sie nur. Was der Leser nicht erkennt (Klammern, Brüche mit Term),
kann keine Zufallsübung treffen: Die Typen erzeugen nur die fünf Formen oben.
"""
import glob
import json
import os
import re
import sys
from fractions import Fraction as F

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
js = open(HIER + 'seite.js').read()
SPERRE = set(re.findall(r"'((?:li|dv|qu|wu|br|re|sw|un|sy)\|[^']+)'", js[js.index('var SPERRE'):js.index('function gesperrt')]))
quellen = {
    'seite.py': open(HIER + 'seite.py').read(),
    'seite.js (Simulationen)': js[:js.index('/* ---------- Übungen mit Rückmeldung')],
    'clips.py': open(HIER + 'clips.py').read(),
    'gesamttest.tex': open(R + 'downloads/leitprogramme/gleichungen-grundlagen/gesamttest.tex').read(),
    'bewertungspaket.tex': open(R + 'downloads/leitprogramme/gleichungen-grundlagen/bewertungspaket.tex').read(),
    'Themenseite': open(R + 'grundlagen/g2-1-grundlagen.html').read(),
    'Clips der Themenseite': '\n'.join(json.dumps(json.load(open(f)).get('szenen'), ensure_ascii=False)
                                      for f in sorted(glob.glob(R + 'clips/g2-1-*.json')) if '-lp-' not in f),
}
V = 'xtnb'


def zahl(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else str(float(v))


def linear(s):
    """'5x - 7', '140 + 45t', '6 \\cdot x + 10' → (Faktor, Zahl, Variable) oder None."""
    s = s.replace('\\cdot', '').replace('·', '').replace('−', '-').replace(' ', '')
    if not s or not re.fullmatch(r'[0-9.+\-' + V + r']+', s):
        return None
    m, q, var = F(0), F(0), None
    for vz, z, v in re.findall(r'([+\-]?)(\d+(?:\.\d+)?)?([' + V + r'])?', s):
        if not z and not v:
            continue
        w = F(z) if z else F(1)
        if vz == '-':
            w = -w
        if v:
            if var not in (None, v):
                return None
            var, m = v, m + w
        else:
            q += w
    if ''.join(vz + (z or '') + (v or '') for vz, z, v in re.findall(r'([+\-]?)(\d+(?:\.\d+)?)?([' + V + r'])?', s)) != s:
        return None
    return m, q, var


def li(a, b, c, d):
    """Schlüssel einer linearen Gleichung, unabhängig von der Seite (wie liSchl in seite.js): «2x + 8 = 5x − 7» ist
    dieselbe Aufgabe wie «5x − 7 = 2x + 8» (Prüfung N1)."""
    l, r = '%s|%s' % (zahl(a), zahl(b)), '%s|%s' % (zahl(c), zahl(d))
    return 'li|' + (l + '|' + r if l < r else r + '|' + l)


def schluessel(text):
    text = text.replace('\\\\', '\\')
    gef = set()
    for l, r in re.findall(r'([0-9a-z.+\-−· ]*(?:\\cdot[0-9a-z.+\-−· ]*)*)\s*=\s*([0-9a-z.+\-−· ]*(?:\\cdot[0-9a-z.+\-−· ]*)*)', text):
        a, b = linear(l.strip()), linear(r.strip())
        if a and b and (a[2] or b[2]) and not (a[2] and b[2] and a[2] != b[2]) and (a[0] != 0 or b[0] != 0):
            if a[0] == 0 and b[0] != 0 and b[1] == 0 and b[0] == 1:
                continue                                    # «15 = n»: nur das Ergebnis
            if a[0] == 1 and a[1] == 0 and b[0] == 0:
                gef.add(li(1, 0, 0, b[1]))                  # x = 3 (als Ausgangsgleichung möglich)
                continue
            gef.add(li(a[0], a[1], b[0], b[1]))
    for vz, a, b in re.findall(r'\\sqrt\{x\s*([+\-])\s*(\d+)\}\s*=\s*(-?\d+)', text):
        gef.add('wu|%d|%s' % (int(a) * (-1 if vz == '-' else 1), b))
    for a, vz, p_, b in re.findall(r'\\[dt]?frac\{(\d+)\}\{x\s*([+\-])\s*(\d+)\}\s*=\s*(-?\d+)\b(?!\s*[+\-]\s*x)', text):
        gef.add('br|%s|%d|%s' % (a, int(p_) * (1 if vz == '-' else -1), b))
    for n_, vz, b, c in re.findall(r'\\[dt]?frac\{x\}\{(\d+)\}\s*(?:([+\-])\s*(\d+))?\s*=\s*(-?\d+)', text):
        gef.add('dv|%s|%d|%s' % (n_, int(b or 0) * (-1 if vz == '-' else 1), c))
    for rest, r in re.findall(r'x\^2((?:\s*[+\-]\s*\d*x?)*)\s*=\s*(-?\d+)\b', text):
        p_, q = 0, -int(r)
        for vz, z, x in re.findall(r'([+\-])\s*(\d*)(x?)', rest):
            w = int(z or 1) * (-1 if vz == '-' else 1)
            if x:
                p_ += w
            else:
                q += w
        gef.add('qu|%d|%d' % (p_, q))
    return gef


if '--schreiben' in sys.argv:
    alle = set()
    for text in quellen.values():
        alle |= schluessel(text)
    a, b = js.index('/* SPERRE-AUTO:ANFANG'), js.index('/* SPERRE-AUTO:ENDE */')
    if '--neu' not in sys.argv:                                               # --neu: Block leeren und nur aus den Quellen füllen
        alle |= set(re.findall(r"'((?:li|dv|qu|wu|br)\|[^']+)'", js[a:b]))    # was schon gesperrt ist, bleibt es
    ks = sorted(alle)
    block = js[a:js.index('*/', a) + 2] + '\n' + '\n'.join(
        '      ' + ', '.join("'%s'" % k for k in ks[i:i + 8]) + ',' for i in range(0, len(ks), 8)) + '\n      '
    open(HIER + 'seite.js', 'w').write(js[:a] + block + js[b:])
    print('SPERRE-AUTO neu geschrieben: %d Schlüssel. Jetzt seite.py und pruefe.mjs.' % len(ks))
    raise SystemExit(0)

fehlt = {}
gesamt = set()
for name, text in quellen.items():
    k = schluessel(text)
    gesamt |= k
    for s in sorted(k - SPERRE):
        fehlt.setdefault(s, []).append(name)
print('Sperrliste: %d Einträge; aus den Quellen gelesen: %d Schlüssel (%s)' % (
    len(SPERRE), len(gesamt), ', '.join('%s %d' % (a, sum(1 for s in gesamt if s.startswith(a))) for a in ('li', 'dv', 'qu', 'wu', 'br'))))
print('Von Hand geführt (Sachaufgaben): ' + ', '.join('%s %d' % (a, sum(1 for s in SPERRE if s.startswith(a))) for a in ('re', 'sw', 'un', 'sy')))
for s, wo in sorted(fehlt.items()):
    print('  FEHLT  %-22s %s' % (s, ', '.join(wo)))
print('SPERRLISTE VOLLSTÄNDIG' if not fehlt else '%d SCHLÜSSEL FEHLEN' % len(fehlt))
raise SystemExit(1 if fehlt else 0)
