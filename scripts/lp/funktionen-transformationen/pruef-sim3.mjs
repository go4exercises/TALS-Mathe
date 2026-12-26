// Gegenprobe Simulation 3 (und Stichprobe Simulation 2): Über ALLE Reglerstellungen wird die gezeichnete Kurve
// (Punkte des Pfads, zurück in Datenkoordinaten) gegen die ANGEZEIGTE Gleichung geprüft; die Gleichung wertet
// python3 unabhängig aus (Text der Formelzeile -> Python-Ausdruck).
//   node scripts/lp/funktionen-transformationen/pruef-sim3.mjs [http://localhost:8958]     Exit 1 bei Befund
import { chromium } from 'playwright';
import { spawnSync } from 'node:child_process';
const basis = process.argv[2] || 'http://localhost:8958';
const b = await chromium.launch(); const page = await b.newPage({ viewport: { width: 1280, height: 900 } });
await page.goto(basis + '/leitprogramme/funktionen-transformationen.html'); await page.waitForTimeout(3000);
const daten = await page.evaluate(() => {
  const aus = [];
  function lauf(id, mitSchalter) {
    const fig = document.getElementById(id), R = {}; fig.querySelectorAll('input[type=range]').forEach(i => R[i.dataset.p] = i);
    const sch = fig.querySelector('.sim-schalter input:not(.hilfs)'), svg = fig.querySelector(':scope > svg') || fig.querySelector('svg[viewBox]');
    const W = 300, H = 300, x0 = -7.5, x1 = 7.5, y0 = -7.5, y1 = 7.5;
    const setz = (k, v) => { R[k].value = v; R[k].dispatchEvent(new Event('input', { bubbles: true })); };
    const rng = k => { const a = []; for (let v = +R[k].min; v <= +R[k].max + 1e-9; v += +R[k].step || 1) a.push(v); return a; };
    for (const k of rng('k')) for (const a of (R.a ? rng('a') : [null])) for (const u of rng('u')) for (const v of rng('v')) for (const s of (mitSchalter ? [false, true] : [false])) {
      setz('k', k); if (a !== null) setz('a', a); setz('u', u); setz('v', v);
      if (mitSchalter && sch.checked !== s) { sch.checked = s; sch.dispatchEvent(new Event('change', { bubbles: true })); }
      const pts = [];
      svg.querySelectorAll('path.kurve').forEach(p => { if (/hilfslinie|zielkurve/.test(p.getAttribute('class'))) return;
        const m = p.getAttribute('d').match(/-?\d+(\.\d+)? -?\d+(\.\d+)?/g) || [];
        for (let i = 0; i < m.length; i += 7) { const [X, Y] = m[i].split(' ').map(Number); if (Y > 3 && Y < H - 3) pts.push([x0 + X / W * (x1 - x0), y1 - Y / H * (y1 - y0)]); } });
      aus.push({ id, k, a, u, v, s, formel: fig.querySelector('[data-rolle="formel"]').innerText.replace(/\s+/g, ' '), sup: [...fig.querySelectorAll('[data-rolle="formel"] sup')].map(e => e.innerText), pts });
    }
  }
  lauf('sim3', true); lauf('sim2', false);
  return aus;
});
await b.close();
const py = `
import json,sys,re
from math import sqrt,log2
D=json.load(sys.stdin); bad=0; n=0; leer=0
def ausdruck(t,sup):
    t=t.replace('y = ','',1).replace('−','-').replace('·','*').replace(' ','')
    if sup: t=t.replace('2'+sup[0].replace('−','-').replace(' ',''),'2**('+sup[0].replace('−','-').replace(' ','')+')',1)
    t=t.replace('²','**2').replace('³','**3').replace('√x','sqrt(x)').replace('√(','sqrt(').replace('log₂(','log2(')
    t=re.sub(r'(?<![\\w)])(\\d+(\\.\\d+)?)\\*\\(',r'\\1*(',t)
    return t
for d in D:
    e=ausdruck(d['formel'],d['sup'])
    if not d['pts']: leer+=1
    for x,y in d['pts']:
        n+=1
        try: w=eval(e,{'sqrt':sqrt,'log2':log2,'x':x})
        except Exception as ex: w=None
        steil=None
        if w is not None:
            try: steil=abs(eval(e,{'sqrt':sqrt,'log2':log2,'x':x+0.03})-eval(e,{'sqrt':sqrt,'log2':log2,'x':x-0.03}))
            except Exception: steil=5
        if w is None or abs(w-y)>0.06+(steil or 0):
            bad+=1
            if bad<=8: print('[FEHLER]',d['id'],d['k'],d['a'],d['u'],d['v'],d['s'],d['formel'],'->',e,'x=%.3f gezeichnet %.3f, Gleichung %s'%(x,y,w))
print('%d Reglerstellungen, %d Kurvenpunkte, %d ohne sichtbare Kurve, %d Abweichungen'%(len(D),n,leer,bad))
print('GEZEICHNETE KURVE = ANGEZEIGTE GLEICHUNG' if not bad else 'BEFUNDE'); sys.exit(1 if bad else 0)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(daten), encoding: 'utf8', maxBuffer: 1 << 28 });
console.log(r.stdout + r.stderr); process.exit(r.status);
