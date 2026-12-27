#!/usr/bin/env python3
"""Schneidet die Stille am Ende der Szenen weg — ohne neuen Ton.

    python3 scripts/lp/skalarprodukt/kuerzen.py [<name> …]      # z. B. verteilen kontrolle-verteilen

Warum: `build-clip-ton.py` legt die Szenendauer aus den Einblendungen fest, wie sie beim Vertonen im Drehbuch
standen — damals geschätzt und später als gesprochen. Seit die Anker auf den gemessenen Wortzeiten liegen, bleibt
am Szenenende Stille (Lehre aus der Prüfung der Leitprogramme GF 1.1–1.4, 24.12.2026). Dieses Skript setzt je Szene

    dauer = max(Sprechende + 0.8, letzte Einblendung + nachlauf, Ende der letzten Bewegung + 0.6, 3.0),

aber nie länger als bisher, und setzt die Spur aus der bisherigen neu zusammen (jede Szene behält ihren Ton, nur
die Szenenstarts rücken vor). Das Sprechende wird an der Spur gemessen. Danach: `build-clips.py` und `seite.py`.
`clips.py` rettet die gekürzten Dauern beim nächsten Lauf (gleicher Sprechertext → gleiche `dauer`).
Reihenfolge: zuerst `clips.py` (Anker), dann dieses Skript — es liest die Einblendungen aus dem Drehbuch.

Mit `--dehnen` wird eine Szene auch verlängert (Stille angehängt), wenn eine Einblendung später liegt als beim
Vertonen: Nach der Prüfung vom 27.12.2026 (Clips M5) rückten Ergebnisse auf ihr gesprochenes Wort, einige damit
näher ans Szenenende als der Nachlauf. Ohne den Schalter bliebe ein solches Ergebnis zu kurz stehen."""
import importlib.util
import json
import os
import sys

import numpy as np
import soundfile as sf

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
NAMEN = ['komponenten', 'kontrolle-komponenten', 'schatten', 'kontrolle-schatten', 'winkel', 'kontrolle-winkel',
         'projektion', 'kontrolle-projektion', 'figuren', 'kontrolle-figuren']
spec = importlib.util.spec_from_file_location('bc', R + 'scripts/build-clips.py')
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)


def zeiten(o, ein, bew):
    """Sammelt alle Einblendzeiten (ein/aus) und Bewegungsstützpunkte unterhalb eines Elements."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('ein', 'aus') and isinstance(v, (int, float)):
                ein.append(v)
            elif k in ('bewegung', 'bahn', 'farbwechsel', 'parameter') and isinstance(v, list):   # 'parameter': hier ergänzt (27.12.2026)
                bew.extend(st[0] for st in v if isinstance(st, list) and st and isinstance(st[0], (int, float)))
            else:
                zeiten(v, ein, bew)
    elif isinstance(o, list):
        for v in o:
            zeiten(v, ein, bew)


DEHNEN = '--dehnen' in sys.argv
for name in [a for a in sys.argv[1:] if not a.startswith('--')] or NAMEN:
    pfad = R + 'clips/s4-3b-lp-' + name + '.json'
    mp3 = R + 'clips/ton/s4-3b-lp-' + name + '.mp3'
    dreh = json.load(open(pfad, encoding='utf-8'))
    spur, rate = sf.read(mp3, dtype='float32')
    if spur.ndim > 1:
        spur = spur.mean(1)
    plan, gesamt = bc.szenen_planen(dreh)
    if abs(len(spur) / rate - gesamt) > 0.05:
        sys.exit('%s: Spur %.2f s, Drehbuch %.2f s — passt nicht zusammen.' % (name, len(spur) / rate, gesamt))
    nachlauf = dreh.get('nachlauf', bc.STD['nachlauf'])
    stuecke, gespart = [], 0.0
    for p, sz in zip(plan, dreh['szenen']):
        a0 = int(round(p['start'] * rate))
        alt = spur[a0:a0 + int(round(p['dauer'] * rate))]
        laut = np.nonzero(np.abs(alt) > 0.02)[0]
        sprechende = (laut[-1] / rate) if len(laut) else 0.0
        ein, bew = [], []
        zeiten(sz.get('elemente', []), ein, bew)
        noetig = max(sprechende + 0.8, max(ein or [0]) + nachlauf, max(bew or [0]) + 0.6, 3.0)
        neu = round(noetig if DEHNEN else min(p['dauer'], noetig), 2)
        if neu > p['dauer'] + 0.05:
            print('  %-24s %-36s %6.2f → %6.2f  (gedehnt: letzte Einblendung %.2f)' % (name, sz['name'], p['dauer'], neu, max(ein or [0])))
            gespart += neu - p['dauer']
            sz['dauer'] = neu
            alt = np.concatenate([alt, np.zeros(int(round(neu * rate)) - len(alt), dtype='float32')])
        elif neu < p['dauer'] - 0.05:
            print('  %-24s %-36s %6.2f → %6.2f  (Sprechende %.2f)' % (name, sz['name'], p['dauer'], neu, sprechende))
            gespart += p['dauer'] - neu
            sz['dauer'] = neu
        else:
            neu = p['dauer']
        stuecke.append(alt[:int(round(neu * rate))])
    if gespart < 0.05:
        print('  %-24s nichts zu kürzen' % name)
        continue
    json.dump(dreh, open(pfad, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    plan2, gesamt2 = bc.szenen_planen(dreh)
    neu_spur = np.zeros(int(round(gesamt2 * rate)) + rate, dtype='float32')
    for p, st in zip(plan2, stuecke):
        ab = int(round(p['start'] * rate))
        neu_spur[ab:ab + len(st)] += st
    sf.write(mp3, neu_spur[:int(round(gesamt2 * rate))], rate, format='MP3', compression_level=0.5)
    print('  %-24s %.1f s → %.1f s' % (name, gesamt, gesamt2))
