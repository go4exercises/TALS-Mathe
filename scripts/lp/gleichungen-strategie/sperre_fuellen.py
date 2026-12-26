"""Füllt die Sperrliste SPERRE in seite.js aus der Ausgabe von pruefe_sperre.mjs nach.

  python3 scripts/lp/gleichungen-strategie/sperre_fuellen.py [Würfe = 20000]

Ablauf: seite.py bauen → pruefe_sperre.mjs → gemeldete Schlüssel zwischen SPERRE-AUTO:ANFANG und SPERRE-AUTO:ENDE
anhängen (ohne Doppelte) → seite.py → von vorn, bis pruefe_sperre.mjs keinen Treffer mehr meldet. Die Liste wächst
nur; wer eine feste Aufgabe streicht, leert sie von Hand (zwischen den beiden Marken) und lässt dieses Skript neu
laufen. Meldet pruefe_sperre.mjs etwas anderes als Treffer (zwei gleiche feste Aufgaben, zu wenig Vielfalt), bricht
das Skript ab: Das lässt sich nicht mit der Sperrliste beheben."""
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
N = sys.argv[1] if len(sys.argv) > 1 else '20000'
A, E = '/* SPERRE-AUTO:ANFANG', '/* SPERRE-AUTO:ENDE */'

for runde in range(1, 9):
    subprocess.run(['python3', HIER + 'seite.py'], check=True, capture_output=True, cwd=R)
    r = subprocess.run(['node', HIER + 'pruefe_sperre.mjs', N], capture_output=True, text=True, cwd=R)
    print('Runde %d: %s' % (runde, r.stdout.strip().splitlines()[-1]))
    if r.returncode == 0:
        break
    m = re.search(r'Für SPERRE: (.*)', r.stdout)
    if not m:
        print(r.stdout)
        sys.exit('pruefe_sperre.mjs meldet ein Problem, das die Sperrliste nicht behebt.')
    neu = re.findall(r"'([^']+)'", m.group(1))
    js = open(HIER + 'seite.js', encoding='utf-8').read()
    a = js.index('\n', js.index(A)) + 1
    e = js.index(E)
    alt = re.findall(r"'([^']+)'", js[a:e])
    alle = alt + [s for s in neu if s not in alt]
    zeilen = ['      ' + ', '.join("'%s'" % s for s in alle[i:i + 8]) + ',\n' for i in range(0, len(alle), 8)]
    js = js[:a] + ''.join(zeilen) + '      ' + js[e:]
    open(HIER + 'seite.js', 'w', encoding='utf-8').write(js)
else:
    sys.exit('Nach acht Runden noch Treffer — von Hand nachsehen.')
