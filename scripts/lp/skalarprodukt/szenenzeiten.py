"""Gibt je Clip die Sekunden aus, an denen pruef-clip.mjs schauen soll: kurz vor jedem Szenenende (alles steht).

  python3 scripts/lp/skalarprodukt/szenenzeiten.py <name>       # z. B. schatten → «22.1 47.3 …»
Mit --mitte zusätzlich die Szenenmitte (Bewegungen unterwegs).
"""
import json
import os
import sys

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
sys.path.insert(0, R + 'scripts')
import importlib.util
spec = importlib.util.spec_from_file_location('bc', R + 'scripts/build-clips.py')
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)
name = [a for a in sys.argv[1:] if not a.startswith('--')][0]
d = json.load(open(R + 'clips/s4-3b-lp-' + name + '.json'))
plan, gesamt = bc.szenen_planen(d)
aus = []
for p in plan:
    a, e = p['start'], p['start'] + p['dauer']
    if '--mitte' in sys.argv:
        aus.append('%.1f' % ((a + e) / 2))
    aus.append('%.1f' % (e - 0.25))
print(' '.join(aus))
