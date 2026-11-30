#!/usr/bin/env node
// Selbsttest des Kongruenztrainers (werkzeuge/kongruenztrainer.html).
//   node scripts/verify_kongruenztrainer.js      # Pre-Flight
// 1. Kern (Block zwischen KERN:ANFANG und KERN:ENDE) in node:vm, je Erzeuger 1500 Aufgaben mit festem Startwert.
//    python3 konstruiert jedes Dreieck auf einem anderen Weg aus Koordinaten (Kreise schneiden, Strahlen schneiden,
//    Kreis und Strahl schneiden), zählt die Lösungen und misst ihre Seiten und Winkel nach. Verglichen werden Anzahl,
//    jede Lösung (passt sie zu den gegebenen Stücken, stimmt sie mit dem Kern überein) und der Wert der ersten Rechnung.
// 2. In JS: Fall aus der Lage = Fall, den der Erzeuger bauen wollte; jede Antwort ausser der richtigen hat einen Grund;
//    Formeln setzt mathjax-full; kein Text mit undefined, NaN oder Dezimalkomma.
// 3. Seite in jsdom: zwei Runden je Thema durchspielen (fehlerfrei, dann mit Fehlgriffen und «Nächster Schritt»).
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const nm = p => require(require.resolve(p, { paths: [wurzel] }));
const html = fs.readFileSync(path.join(wurzel, 'werkzeuge', 'kongruenztrainer.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity|\[object/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 90));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 90));
};
let seed = 20261130;
const zufall = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const ctx = { Math: Object.create(Math) };
ctx.Math.random = zufall;
vm.createContext(ctx);
vm.runInContext(kern + '\n;globalThis.K = { ERZ, THEMEN, FAELLE, ANZAHL, SAETZE, FEHLER, fallVon, loese, anzahl, erklaerung, beschreibung, bewerte, satzOk, rechnung, umbenennen, stueckTex };', ctx);
const K = ctx.K;

let texOk = null;
try {
  const { mathjax } = nm('mathjax-full/js/mathjax.js'), { TeX } = nm('mathjax-full/js/input/tex.js'), { SVG } = nm('mathjax-full/js/output/svg.js');
  const { liteAdaptor } = nm('mathjax-full/js/adaptors/liteAdaptor.js'), { RegisterHTMLHandler } = nm('mathjax-full/js/handlers/html.js');
  const { AllPackages } = nm('mathjax-full/js/input/tex/AllPackages.js');
  const ad = liteAdaptor(); RegisterHTMLHandler(ad);
  const doc = mathjax.document('', { InputJax: new TeX({ packages: AllPackages }), OutputJax: new SVG({ fontCache: 'none' }) });
  const gesehen = new Set();
  texOk = (tex, wo) => {
    if (gesehen.has(tex) || gesehen.size > 20000) return; gesehen.add(tex);
    const out = ad.outerHTML(doc.convert(tex, { display: false }));
    if (out.includes('data-mjx-error') || out.includes('merror')) melde('MathJax-Fehler', wo + ': ' + tex);
  };
} catch (e) { console.log('[Hinweis] mathjax-full fehlt, Formeln ungeprüft'); }
const texIn = (s, wo) => { kaputt(s.replace(/\\quad|\\,/g, ''), wo); if (texOk) for (const m of s.matchAll(/\\\(([\s\S]*?)\\\)/g)) texOk(m[1], wo); };

const ZIEL = { SSS0: 'SSS', WSW0: 'WSW', WWS0: 'WWS', sSW2: 'sSW', sSW1: 'sSW', sSW0: 'sSW', WWW0: 'WWW' };
const faelle = [];
for (const art of Object.keys(K.ERZ)) for (let n = 0; n < 1500; n++) {
  const geg = K.umbenennen(K.ERZ[art]()), f = K.fallVon(geg), L = K.loese(geg), a = { geg, fall: f, anzahl: K.anzahl(geg), loes: L };
  if (f !== (ZIEL[art] || art)) melde('Fall stimmt nicht mit dem Erzeuger überein', art + ' → ' + f);
  texIn(K.erklaerung(geg), art); texIn(K.beschreibung(geg), art); geg.forEach(g => texOk && texOk(K.stueckTex(g), art));
  for (const v of K.FAELLE) { const e = K.bewerte(a, 'fall', v); if ((v === f) !== (e.st === 'ok')) melde('Fall falsch bewertet', art + ' ' + v); if (e.grund) texIn(e.grund, art); }
  for (const v of Object.keys(K.ANZAHL)) { const e = K.bewerte(a, 'anzahl', v); if ((v === String(a.anzahl)) !== (e.st === 'ok')) melde('Anzahl falsch bewertet', art + ' ' + v); }
  let r = null;
  if (a.anzahl !== 0 && a.anzahl !== 'unendlich') {
    if (!K.satzOk(f).length) melde('kein passender Satz', art);
    for (const v of Object.keys(K.SAETZE)) { const e = K.bewerte(a, 'satz', v); if (e.st !== 'ok') texIn(e.grund, art + ' Satz'); }
    r = K.satzOk(f).map(v => { const x = K.rechnung(geg, v); x.zeilen.forEach(z => { kaputt(z.replace(/\\quad|\\,/g, ''), art); texOk && texOk(z, art + ' Rechnung'); }); return { satz: v, name: x.name, wert: x.wert, wert2: x.wert2 }; });
  }
  if (n < 500) faelle.push({ art, fall: f, geg, anzahl: a.anzahl, loes: L === 'unendlich' ? null : L, rechnung: r });
}

const py = String.raw`
import json, math, sys
d = json.load(sys.stdin)
F = []
R = math.radians
def dist(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])
def winkel(S, A, B):
    u = (A[0] - S[0], A[1] - S[1]); v = (B[0] - S[0], B[1] - S[1])
    return math.degrees(math.acos(max(-1, min(1, (u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v))))))
def kreis_kreis(M1, r1, M2, r2):
    dd = dist(M1, M2)
    if dd >= r1 + r2 - 1e-12 or dd <= abs(r1 - r2) + 1e-12: return []
    a = (r1 * r1 - r2 * r2 + dd * dd) / (2 * dd); h = math.sqrt(r1 * r1 - a * a)
    ex = ((M2[0] - M1[0]) / dd, (M2[1] - M1[1]) / dd)
    return [(M1[0] + a * ex[0] - h * ex[1], M1[1] + a * ex[1] + h * ex[0])]   # nur die obere Lösung (Spiegelbild ist kongruent)
def strahl_strahl(P, gp, Q, gq):
    # P + t(cos gp, sin gp) = Q + u(cos gq, sin gq), t, u > 0
    a, b, c, e = math.cos(R(gp)), -math.cos(R(gq)), math.sin(R(gp)), -math.sin(R(gq))
    det = a * e - b * c
    if abs(det) < 1e-12: return []
    t = ((Q[0] - P[0]) * e - b * (Q[1] - P[1])) / det; u = (a * (Q[1] - P[1]) - c * (Q[0] - P[0])) / det
    return [(P[0] + t * a, P[1] + t * c)] if t > 1e-9 and u > 1e-9 else []
def kreis_strahl(M, r, g):
    # Strahl vom Ursprung unter g, Kreis um M mit Radius r: t^2 - 2 t (M·e) + |M|^2 - r^2 = 0
    e = (math.cos(R(g)), math.sin(R(g))); p = M[0] * e[0] + M[1] * e[1]; q = M[0] ** 2 + M[1] ** 2 - r * r
    D = p * p - q
    if D < -1e-9: return []
    if abs(D) <= 1e-9: ts = [p]
    else: ts = [p - math.sqrt(D), p + math.sqrt(D)]
    return [(t * e[0], t * e[1]) for t in ts if t > 1e-9]
def messen(E):
    # E[i] = Ecke i; Seite i liegt Ecke i gegenüber
    s = [dist(E[1], E[2]), dist(E[0], E[2]), dist(E[0], E[1])]
    w = [winkel(E[i], E[(i + 1) % 3], E[(i + 2) % 3]) for i in range(3)]
    return s, w
def konstruiere(geg):
    s = {g['i']: g['wert'] for g in geg if g['art'] == 's'}; w = {g['i']: g['wert'] for g in geg if g['art'] == 'w'}
    if len(w) == 3: return 'unendlich' if abs(sum(w.values()) - 180) < 1e-9 else []
    if len(s) == 3:   # Ecke 0 im Ursprung, Ecke 1 auf der x-Achse (Seite c = s[2]), Ecke 2 aus zwei Kreisen
        E0, E1 = (0.0, 0.0), (s[2], 0.0)
        return [[E0, E1, P] for P in kreis_kreis(E0, s[1], E1, s[0])]
    if len(s) == 2:
        k = list(w)[0]
        i, j = [x for x in range(3) if x != k] if k not in s else (k, [x for x in s if x != k][0])
        if k not in s:   # SWS: Winkel k zwischen den Seiten i und j
            E = [None] * 3; E[k] = (0.0, 0.0); E[j] = (s[i], 0.0); E[i] = (s[j] * math.cos(R(w[k])), s[j] * math.sin(R(w[k])))
            return [E]
        # Seite k gegenüber dem Winkel k, Seite j liegt an Ecke k: Ecke m auf der x-Achse im Abstand s[j], Ecke j auf dem Strahl
        m = 3 - k - j; out = []
        for P in kreis_strahl((s[j], 0.0), s[k], w[k]):
            E = [None] * 3; E[k] = (0.0, 0.0); E[m] = (s[j], 0.0); E[j] = P; out.append(E)
        return out
    i = list(s)[0]; ws = list(w)
    if i not in w:   # WSW: Seite i zwischen den Ecken j und k mit den Winkeln w[j], w[k]
        j, k = ws; E = [None] * 3; E[j] = (0.0, 0.0); E[k] = (s[i], 0.0)
        out = []
        for P in strahl_strahl(E[j], w[j], E[k], 180 - w[k]): E[i] = P; out.append(E)
        return out
    # WWS: Winkel i gegenüber Seite i, zweiter Winkel j. Umkreis: Sehne s[i] mit Peripheriewinkel w[i]; Ecke j fest, Ecke k auf dem Strahl unter w[j]
    j = [x for x in ws if x != i][0]; k = 3 - i - j
    if w[i] + w[j] >= 180 - 1e-9: return []
    # Ecke j im Ursprung, Ecke k auf der x-Achse in unbekanntem Abstand t, Ecke i auf dem Strahl unter w[j]:
    # Winkel bei k ist 180 - w[i] - w[j]; Seite i (von j nach k) wird durch Strahlen festgelegt und dann skaliert.
    E = [None] * 3; E[j] = (0.0, 0.0); E[k] = (1.0, 0.0)
    P = strahl_strahl(E[j], w[j], E[k], 180 - (180 - w[i] - w[j]))
    if not P: return []
    E[i] = P[0]; f = s[i] / dist(E[j], E[k])
    return [[(p[0] * f, p[1] * f) for p in E]]
for c in d:
    K = konstruiere(c['geg'])
    if K == 'unendlich':
        if c['anzahl'] != 'unendlich': F.append(['Anzahl falsch', c['art'] + ': python unendlich, JS ' + str(c['anzahl'])])
        continue
    if len(K) != (0 if c['anzahl'] == 'unendlich' else c['anzahl']): F.append(['Anzahl falsch', '%s: python %d, JS %s' % (c['art'], len(K), c['anzahl'])]); continue
    gem = [messen(E) for E in K]
    for s, w in gem:   # passt die Konstruktion zu den gegebenen Stücken?
        for g in c['geg']:
            ist = (s if g['art'] == 's' else w)[g['i']]
            if abs(ist - g['wert']) > 1e-6: F.append(['Konstruktion passt nicht zu den Stücken', c['art']]); break
    for L in c['loes']:
        if not any(all(abs(L['s'][i] - s[i]) < 1e-6 and abs(L['w'][i] - w[i]) < 1e-6 for i in range(3)) for s, w in gem):
            F.append(['Lösung des Kerns weicht von der Konstruktion ab', c['art'] + ' ' + str([round(x, 3) for x in L['s']]) + ' / ' + str([[round(x, 3) for x in s] for s, w in gem])])
    for r in c['rechnung'] or []:
        art, i = r['name'][0], int(r['name'][1])
        werte = sorted(x[0 if art == 's' else 1][i] for x in gem)
        if not any(abs(r['wert'] - v) < 1e-6 for v in werte): F.append(['Erste Rechnung falsch', '%s %s: %s statt %s' % (c['art'], r['name'], r['wert'], werte)])
        if r.get('wert2') is not None and not any(abs(r['wert2'] - v) < 1e-6 for v in werte): F.append(['Zweite Lösung der Rechnung falsch', c['art']])
json.dump(F, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(faelle), encoding: 'utf8', maxBuffer: 1 << 28 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);

let ui = 'übersprungen (jsdom fehlt)';
try {
  const { JSDOM, VirtualConsole } = nm('jsdom');
  const vc = new VirtualConsole();
  vc.on('jsdomError', e => melde('Laufzeitfehler (Seite)', String(e.message || e).split('\n')[0]));
  const dom = new JSDOM(html.replace(/<script src="[^"]*"><\/script>/g, '').replace("<script>buildNav({ id: 'werkzeuge' });</script>", ''), {
    runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(w) { w.matchMedia = () => ({ matches: true, addEventListener() {}, removeEventListener() {} }); w.trNachUnten = () => {}; w.Math.random = zufall; },
  });
  const w = dom.window, d = w.document, warte = () => new Promise(res => setTimeout(res, 0));
  (async () => {
    w.dispatchEvent(new w.Event('load')); await warte(); await warte();
    let gespielt = 0, bilder = 0;
    for (const thema of Object.keys(K.THEMEN)) {
      w.location.hash = '';
      w.eval('themen = new Set(["' + thema + '"])');
      for (const mitFehlern of [false, true]) {
        d.getElementById('ko-neu').click(); await warte(); await warte();
        for (let aufg = 0; aufg < 10; aufg++) {
          for (let schutz = 0; schutz < 20 && !w.eval('fertig'); schutz++) {
            const A = w.eval('A'), sch = A.schritte[w.eval('k')];
            if (mitFehlern && aufg % 4 === 3) { d.getElementById('ko-naechster').click(); await warte(); continue; }
            const richtig = sch === 'fall' ? A.fall : sch === 'anzahl' ? String(A.anzahl) : w.eval('satzOk(A.fall)[0]');
            const alle = [...d.querySelectorAll('#ko-optionen .tr-wahl')].map(b => b.dataset.v);
            const v = mitFehlern && !w.eval('fehlSchritt') ? alle.find(x => x !== richtig && !(sch === 'satz' && w.eval('satzOk(A.fall)').includes(x))) : richtig;
            d.querySelector('#ko-optionen [data-v="' + v + '"]').click();
            await warte(); await warte();
            if (/undefined|NaN/.test(d.getElementById('ko-flaeche').textContent + d.getElementById('ko-rueck').textContent)) melde('Text kaputt (Seite)', A.art);
          }
          if (!w.eval('fertig')) { melde('Aufgabe lässt sich nicht abschliessen', w.eval('A').art); break; }
          if (!d.querySelector('#ko-skizze svg')) melde('keine Skizze', w.eval('A').art);
          if (d.querySelector('#ko-weg .tr-bild svg')) bilder++;
          if (/NaN/.test(d.getElementById('ko-weg').innerHTML)) melde('Bild mit NaN', w.eval('A').art);
          gespielt++;
          d.getElementById('ko-weiter').click(); await warte(); await warte();
        }
        if (d.getElementById('ko-bilanz').hidden) melde('Bilanz erscheint nicht', thema);
      }
    }
    ui = gespielt + ' Aufgaben in der Seite gespielt, ' + bilder + ' Lösungsbilder';
    fertigMelden();
  })().catch(e => { melde('Ausnahme beim Durchspielen', e.message); fertigMelden(); });
} catch (e) { fertigMelden(); }

function fertigMelden() {
  console.log(`Kongruenztrainer: ${faelle.length} Aufgaben in python3 konstruiert · ${ui}`);
  if (!befunde.size) { console.log('alles in Ordnung'); process.exit(0); }
  for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
  process.exit(1);
}
