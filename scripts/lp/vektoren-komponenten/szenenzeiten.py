"""Nennt für jeden Clip des Leitprogramms Prüfzeitpunkte: je Szene die Mitte und kurz vor dem Ende
(für .claude/tools/pruef-clip.mjs).   python3 scripts/lp/vektoren-komponenten/szenenzeiten.py [clip]"""
import importlib.util, json, os, sys, glob
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
spec = importlib.util.spec_from_file_location('bc', R + 'scripts/build-clips.py'); bc = importlib.util.module_from_spec(spec); spec.loader.exec_module(bc)
for f in sorted(glob.glob(R + 'clips/s4-3a-lp-*.json')):
    name = os.path.basename(f)[:-5]
    if len(sys.argv) > 1 and sys.argv[1] not in name:
        continue
    d = json.load(open(f))
    plan, _ = bc.szenen_planen(d)
    z = []
    for p, sz in zip(plan, d['szenen']):
        a, b = p['start'], p['start'] + p['dauer']
        # Die «Mitte» nicht in eine Einblendung legen: Ein Element, das gerade hereingleitet, liegt noch nicht an seinem
        # Platz — pruef-clip.mjs meldet dann zwei deckungsgleiche Formelstufen (stufen() in clips.py) als Überlappung.
        ein = []
        def sammle(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == 'ein' and isinstance(v, (int, float)):
                        ein.append(v)
                    else:
                        sammle(v)
            elif isinstance(o, list):
                for v in o:
                    sammle(v)
        sammle(sz.get('elemente', []))
        m = p['dauer'] / 2
        frei = [m + q for q in (0, .3, -.3, .6, -.6, .9, -.9, 1.2, -1.2, 1.5, -1.5, 2, -2) if all(not (e - 0.1 < m + q < e + 1.1) for e in ein)]
        z += [round(a + (frei[0] if frei else m), 1), round(b - 0.4, 1)]
    print(name, ' '.join(str(t) for t in z))
