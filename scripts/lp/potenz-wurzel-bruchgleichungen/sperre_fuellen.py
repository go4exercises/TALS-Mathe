"""Schreibt die Sperrliste der Zufallsübungen nach seite.js — erzeugt aus feste.py, nicht von Hand.

  python3 scripts/lp/potenz-wurzel-bruchgleichungen/sperre_fuellen.py     (danach seite.py)

Zwischen /* SPERRE:ANFANG */ und /* SPERRE:ENDE */ steht danach `var SPERRE = [ … ];` mit allen Schlüsseln aus FEST
und ZUSATZ, je Zeile mit dem Ort der festen Aufgabe als Kommentar. Den Nachweis führt pruefe_sperre.mjs."""
import os
import re
import sys
HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, HIER)
from feste import FEST, ZUSATZ, FREMD

zeilen, gesehen = [], set()
for ort, l, r, L, schein, key in FEST:
    if key and key not in gesehen:
        gesehen.add(key)
        zeilen.append("      '%s',%s// %s: %s = %s" % (key, ' ' * max(1, 22 - len(key)), ort, l, r))
# Abgeleitete Schlüssel: Dieselbe Gleichung kann in einem zweiten Übungstyp fallen.
#   pi|c|n|a|d (c·x^n + d = …) enthält in der Lösung die Zeile x^n = a      → po|n|a
#   bl|a|p|b|q (a/(x − p) = b/(x − q)) ist auch eine Aufgabe zur Definitionsmenge → bd|0|a|p|b|q
for ort, l, r, L, schein, key in FEST:
    if not key:
        continue
    t = key.split('|')
    ab = 'po|%s|%s' % (t[2], t[3]) if t[0] == 'pi' else 'bd|0|' + '|'.join(t[1:]) if t[0] == 'bl' else None   # bl ist schon in Normalform
    if ab and ab not in gesehen:
        gesehen.add(ab)
        zeilen.append("      '%s',%s// abgeleitet aus %s" % (ab, ' ' * max(1, 22 - len(ab)), ort))
for ort, keys in ZUSATZ + FREMD:
    for key in keys:
        if key not in gesehen:
            gesehen.add(key)
            zeilen.append("      '%s',%s// %s" % (key, ' ' * max(1, 22 - len(key)), ort))
block = '/* SPERRE:ANFANG */\n    var SPERRE = [\n' + '\n'.join(zeilen) + '\n      \'\'\n    ];\n    /* SPERRE:ENDE */'
js = open(HIER + 'seite.js').read()
neu, n = re.subn(r'/\* SPERRE:ANFANG \*/.*?/\* SPERRE:ENDE \*/', lambda _: block, js, flags=re.S)
assert n == 1
open(HIER + 'seite.js', 'w').write(neu)
print(len(gesehen), 'Sperrschlüssel geschrieben')
