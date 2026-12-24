"""Stellt die Szenendauern der vertonten Clips g1-1-lp-* nach, OHNE neu zu sprechen.

Warum: build-clip-ton.py misst die Dauer einer Szene beim Vertonen — mit den damals geschätzten Ankern. Nach
wortzeiten.py liegen die Einblendungen anders (meist früher), die Dauer bleibt: Am Szenenende steht dann
sekundenlang Stille (Prüfung 24.12.2026, Clips N1), oder eine spät gelegte Einblendung hat zu wenig Nachlauf.

  python3 scripts/lp/arithmetik-grundlagen/dauern.py [--schreiben] [clip …]

Je Szene: nötig = max(letzte Einblendung + Nachlauf 2.6 s, letzte Einblendung oder Bewegung im Bild + 1.5 s,
Ende des letzten Worts + 1.1 s, 3 s). Gekürzt wird nur in Einführungsclips und nur, wenn mehr als 1 s gewonnen
wird; verlängert wird überall, wo es nötig ist. Geschnitten wird in der Stille vor den letzten 0.3 s der Szene
(dort kann schon der Anlaut der nächsten Szene liegen); das Stück muss still sein, sonst Abbruch. Die Tonspur
wird wie in build-clip-ton.py als MP3 geschrieben, die neue `dauer` ins Drehbuch. Danach clips.py (übernimmt
die Dauer) und build-clips.py je Clip. Ohne --schreiben nur die Tabelle.
"""
import importlib.util
import json
import os
import sys

import numpy as np
import soundfile as sf

HIER = os.path.dirname(os.path.abspath(__file__)) + '/'
R = os.path.abspath(os.path.join(HIER, '..', '..', '..')) + '/'
NAMEN = ['einfuehrung-hauptoperation', 'kontrolle-hauptoperation', 'einfuehrung-strukturbaum', 'kontrolle-strukturbaum',
         'einfuehrung-termwert', 'kontrolle-termwert', 'einfuehrung-rechengesetze', 'kontrolle-rechengesetze']
spec = importlib.util.spec_from_file_location('bc', R + 'scripts/build-clips.py')
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)
WZ = json.load(open(HIER + 'wortzeiten.json'))
schreiben = '--schreiben' in sys.argv
namen = [a for a in sys.argv[1:] if not a.startswith('--')] or NAMEN


def zeiten(o, tief=0, aus=None):
    """Alle Zeitpunkte einer Szene: (Zeit, oberste Ebene?)."""
    aus = [] if aus is None else aus
    if isinstance(o, dict):
        for k in ('ein',):
            if isinstance(o.get(k), (int, float)):
                aus.append((o[k], tief <= 1))
        for st in o.get('bewegung') or []:
            if isinstance(st, list) and st and isinstance(st[0], (int, float)):
                aus.append((st[0], False))
        for v in o.values():
            zeiten(v, tief + 1, aus)
    elif isinstance(o, list):
        for v in o:
            zeiten(v, tief, aus)
    return aus


for name in namen:
    pfad = R + 'clips/g1-1-lp-' + name + '.json'
    mp3 = R + 'clips/ton/g1-1-lp-' + name + '.mp3'
    dreh = json.load(open(pfad))
    spur, rate = sf.read(mp3, dtype='float32')
    if spur.ndim > 1:
        spur = spur.mean(1)
    plan, gesamt = bc.szenen_planen(dreh)
    if abs(len(spur) / rate - gesamt) > 0.05:
        sys.exit('%s: Spur %.2f s, Drehbuch %.2f s — passt nicht zusammen.' % (name, len(spur) / rate, gesamt))
    teile, geaendert = [], False
    for p, s in zip(plan, dreh['szenen']):
        alt = p['dauer']
        a0 = int(round(p['start'] * rate))
        stueck = spur[a0:a0 + int(round(alt * rate))]
        eintrag = WZ.get(name, {}).get(s['name'])
        if not eintrag or eintrag.get('sprecher') != s.get('sprecher'):
            print('  %-28s %-30s %6.2f  (keine Wortzeiten zum Text — bleibt)' % (name, s['name'], alt))
            teile.append(stueck)
            continue
        ton = max([w[2] for w in eintrag['woerter'] if w[1] < alt - 0.5] or [0])
        z = zeiten(s['elemente'])
        bild = max([t + 2.6 for t, oben in z if oben] + [t + 1.5 for t, oben in z if not oben] + [3.0])
        neu = round(max(bild, ton + 1.1), 2)
        kuerzen = name.startswith('einfuehrung') and alt - neu > 1.0
        if not kuerzen and bild <= alt + 0.05:      # verlängert wird nur, wenn das Bild es braucht
            teile.append(stueck)
            continue
        schnitt = len(stueck) - int(round(0.3 * rate))
        if neu < alt:
            weg = int(round((alt - neu) * rate))
            raus = stueck[schnitt - weg:schnitt]
            laut = float(np.sqrt((raus ** 2).mean()))
            if laut > 0.004:
                sys.exit('%s / %s: das Stück, das wegfiele, ist nicht still (RMS %.4f).' % (name, s['name'], laut))
            stueck = np.concatenate([stueck[:schnitt - weg], stueck[schnitt:]])
        else:
            stueck = np.concatenate([stueck[:schnitt], np.zeros(int(round((neu - alt) * rate)), dtype='float32'), stueck[schnitt:]])
        print('  %-28s %-30s %6.2f → %6.2f  (Ton bis %.2f, letzte Einblendung %.2f)' % (
            name, s['name'], alt, neu, ton, max([t for t, _ in z] or [0])))
        s['dauer'] = neu
        teile.append(stueck)
        geaendert = True
    if geaendert and schreiben:
        neu_spur = np.concatenate(teile)
        _, gesamt = bc.szenen_planen(dreh)
        soll = int(round(gesamt * rate))
        neu_spur = neu_spur[:soll] if len(neu_spur) >= soll else np.concatenate([neu_spur, np.zeros(soll - len(neu_spur), dtype='float32')])
        sf.write(mp3, neu_spur, rate, format='MP3', compression_level=0.5)
        json.dump(dreh, open(pfad, 'w'), ensure_ascii=False, indent=1)
        print('  geschrieben: %s, %.1f s' % (name, gesamt))
