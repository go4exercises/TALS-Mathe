#!/usr/bin/env python3
"""Bereitet die Teilvertonung vor, wenn sich der Sprechertext einzelner Szenen geändert hat.

    python3 scripts/lp/logarithmen/teilton.py <name> <ordner mit dem alten Drehbuch>
    python3 scripts/build-clip-ton.py s1-3-lp-<name> --szenen <ausgegebene Nummern>

Warum: `clips.py` gibt einer Szene mit neuem Text keine `dauer` mehr, `build-clip-ton.py --szenen` verlangt aber,
dass Drehbuch und bisherige Spur zusammenpassen. Dieses Skript trägt den geänderten Szenen die ALTE Dauer ein
(aus dem alten Drehbuch, nach Szenenname) — so schneidet die Teilvertonung genau das alte Stück heraus. Eine
ganz neue Szene bekommt 3 s Stille in der Spur. Die übrigen Szenen behalten ihren Ton unverändert.
Vorher das alte Drehbuch wegkopieren (vor dem Lauf von `clips.py`)."""
import importlib.util
import json
import os
import sys

import numpy as np
import soundfile as sf

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
spec = importlib.util.spec_from_file_location('bc', R + 'scripts/build-clips.py')
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)
name, alt_ordner = sys.argv[1], sys.argv[2]
pfad, mp3 = R + 'clips/s1-3-lp-%s.json' % name, R + 'clips/ton/s1-3-lp-%s.mp3' % name
dreh = json.load(open(pfad, encoding='utf-8'))
alt = json.load(open(os.path.join(alt_ordner, 's1-3-lp-%s.json' % name), encoding='utf-8'))
planA, gesamtA = bc.szenen_planen(alt)
spur, rate = sf.read(mp3, dtype='float32')
if spur.ndim > 1:
    spur = spur.mean(1)
if abs(len(spur) / rate - gesamtA) > 0.05:
    sys.exit('alte Spur %.2f s passt nicht zum alten Drehbuch %.2f s' % (len(spur) / rate, gesamtA))
altS = {q['name']: (q, p) for q, p in zip(alt['szenen'], planA)}
neu, stuecke = [], []
for i, q in enumerate(dreh['szenen']):
    if q['name'] in altS:
        o, p = altS[q['name']]
        if o['sprecher'] != q['sprecher']:
            neu.append(i + 1)
            q['dauer'] = o['dauer']
        a0 = int(round(p['start'] * rate))
        stuecke.append(spur[a0:a0 + int(round(p['dauer'] * rate))])
    else:
        neu.append(i + 1)
        q['dauer'] = 3.0
        stuecke.append(np.zeros(3 * rate, dtype='float32'))
json.dump(dreh, open(pfad, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
plan, gesamt = bc.szenen_planen(dreh)
aus = np.zeros(int(round(gesamt * rate)) + rate, dtype='float32')
for p, st in zip(plan, stuecke):
    ab = int(round(p['start'] * rate))
    aus[ab:ab + len(st)] += st
sf.write(mp3, aus[:int(round(gesamt * rate))], rate, format='MP3', compression_level=0.5)
print(','.join(map(str, neu)))
