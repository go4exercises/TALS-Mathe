"""Füllt die Sperrlisten SPERRE_T und SPERRE_Z in seite.js aus der Ausgabe von pruefe_sperre.mjs nach.

  python3 scripts/lp/terme-strukturen/sperre_fuellen.py [Würfe = 20000]

Ablauf: seite.py bauen → pruefe_sperre.mjs → gemeldete Treffer anhängen (Variablen auf x, y umbenannt, ohne
Doppelte) → seite.py → von vorn, bis pruefe_sperre.mjs nichts mehr meldet. Die Listen wachsen nur; wer eine feste
Aufgabe streicht, leert sie von Hand (zwischen den Marken /*SPERRE_T*/ bzw. /*SPERRE_Z*/ und der Klammer) und lässt
dieses Skript neu laufen."""
import os
import re
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
N = sys.argv[1] if len(sys.argv) > 1 else '20000'


def xy(t):
    b = []
    for c in re.findall('[a-z]', t):
        if c not in b:
            b.append(c)
    return re.sub('[a-z]', lambda m: 'xy'[b.index(m.group())] if len(b) <= 2 else m.group(), t)


def kanon(t):
    s = re.sub(r'[\s()]', '', t)
    return re.sub(r'(\d+)([+*])(\d+)', lambda m: '%d%s%d' % (min(int(m.group(1)), int(m.group(3))), m.group(2), max(int(m.group(1)), int(m.group(3)))), s)


for runde in range(1, 9):
    subprocess.run(['python3', HIER + 'seite.py'], check=True, capture_output=True, cwd=R)
    r = subprocess.run(['node', HIER + 'pruefe_sperre.mjs', N], capture_output=True, text=True, cwd=R)
    schluss = r.stdout.strip().splitlines()[-1]
    print('Runde %d: %s' % (runde, schluss))
    if r.returncode == 0:
        break
    js = open(HIER + 'seite.js', encoding='utf-8').read()
    for marke, fn in (('SPERRE_T', xy), ('SPERRE_Z', kanon)):
        m = re.search(r'Für %s: (.*)' % marke, r.stdout)
        if not m:
            continue
        neu = re.findall(r"'([^']+)'", m.group(1))
        mm = re.search(r"var %s = \[/\*%s\*/(.*?)\];" % (marke, marke), js)
        alt = re.findall(r"'([^']+)'", mm.group(1))
        alle = list(alt)
        for t in neu:
            t = fn(t) if marke == 'SPERRE_T' else t
            if (fn(t) if marke == 'SPERRE_Z' else t) not in [(fn(a) if marke == 'SPERRE_Z' else a) for a in alle]:
                alle.append(t)
        js = js[:mm.start()] + "var %s = [/*%s*/ %s];" % (marke, marke, ', '.join("'%s'" % t for t in alle)) + js[mm.end():]
    open(HIER + 'seite.js', 'w', encoding='utf-8').write(js)
else:
    sys.exit('Nach acht Runden noch Treffer — von Hand nachsehen.')
