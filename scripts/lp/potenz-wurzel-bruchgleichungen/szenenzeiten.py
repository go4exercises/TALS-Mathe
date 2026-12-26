"""Nennt für jeden Clip des Leitprogramms Prüfzeitpunkte: je Szene die Mitte und kurz vor dem Ende
(für .claude/tools/pruef-clip.mjs).   python3 scripts/lp/potenz-wurzel-bruchgleichungen/szenenzeiten.py [clip]"""
import importlib.util, json, os, sys, glob
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')) + '/'
spec = importlib.util.spec_from_file_location('bc', R + 'scripts/build-clips.py'); bc = importlib.util.module_from_spec(spec); spec.loader.exec_module(bc)
for f in sorted(glob.glob(R + 'clips/s2-2a-lp-*.json')):
    name = os.path.basename(f)[:-5]
    if len(sys.argv) > 1 and sys.argv[1] not in name:
        continue
    plan, _ = bc.szenen_planen(json.load(open(f)))
    z = []
    for p in plan:
        a, b = p['start'], p['start'] + p['dauer']
        z += [round((a + b) / 2, 1), round(b - 0.4, 1)]
    print(name, ' '.join(str(t) for t in z))
