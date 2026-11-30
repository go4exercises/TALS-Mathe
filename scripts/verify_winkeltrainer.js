#!/usr/bin/env node
// Selbsttest des Winkeltrainers (werkzeuge/winkeltrainer.html).
//   node scripts/verify_winkeltrainer.js      # Pre-Flight
// 1. Kern (Block zwischen KERN:ANFANG und KERN:ENDE) in node:vm, je Erzeuger 1500 Aufgaben mit festem Startwert.
//    python3 misst in jeder Figur jeden Winkel aus den Koordinaten nach (Skalarprodukt) und vergleicht ihn mit dem
//    Wert der Aufgabe; Winkelsumme im n-Eck aus den gezeichneten Ecken, n aus dem gemessenen Innenwinkel, beim
//    Tangentenviereck Berührung jeder Seite und die gesuchte Seite aus der Zeichnung (Massstab).
// 2. In JS: Lösung wird angenommen (auch mit Komma, Grad-Zeichen), jeder Denkfehler-Wert wird erkannt und ist nicht
//    die Lösung, ein anderer Wert ist «falsch»; jede passende Begründung ist ok, jede andere hat einen Grund; jede Regel
//    kommt als Lösung vor. Alle Formeln setzt mathjax-full; kein Text mit undefined, NaN oder Dezimalkomma.
// 3. Seite in jsdom: zwei Runden durchspielen (einmal fehlerfrei, einmal mit Fehlgriffen und «Nächster Schritt»).
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const nm = p => require(require.resolve(p, { paths: [wurzel] }));
const html = fs.readFileSync(path.join(wurzel, 'werkzeuge', 'winkeltrainer.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity|\[object/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 90));
  if (/\d,\d/.test(t.replace(/\\\(.*?\\\)/g, m => m.replace(/\\quad|,\s*\\quad/g, '')))) melde('Dezimalkomma', wo + ': ' + t.slice(0, 90));
};
let seed = 20261130;
const zufall = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const ctx = { Math: Object.create(Math) };
ctx.Math.random = zufall;
vm.createContext(ctx);
vm.runInContext(kern + '\n;globalThis.K = { ERZEUGER, THEMEN, REGELN, FEHLER, aufgabe, pruefe, bewerte, zahl };', ctx);
const K = ctx.K;

// TeX setzen
let texOk = null;
try {
  const { mathjax } = nm('mathjax-full/js/mathjax.js'), { TeX } = nm('mathjax-full/js/input/tex.js'), { SVG } = nm('mathjax-full/js/output/svg.js');
  const { liteAdaptor } = nm('mathjax-full/js/adaptors/liteAdaptor.js'), { RegisterHTMLHandler } = nm('mathjax-full/js/handlers/html.js');
  const { AllPackages } = nm('mathjax-full/js/input/tex/AllPackages.js');
  const ad = liteAdaptor(); RegisterHTMLHandler(ad);
  const doc = mathjax.document('', { InputJax: new TeX({ packages: AllPackages }), OutputJax: new SVG({ fontCache: 'none' }) });
  const gesehen = new Set();
  texOk = (tex, wo) => {
    if (gesehen.has(tex)) return; gesehen.add(tex);
    const out = ad.outerHTML(doc.convert(tex, { display: false }));
    if (out.includes('data-mjx-error') || out.includes('merror')) melde('MathJax-Fehler', wo + ': ' + tex);
  };
} catch (e) { console.log('[Hinweis] mathjax-full fehlt, Formeln ungeprüft'); }
const texIn = (s, wo) => { kaputt(s, wo); if (texOk) for (const m of s.matchAll(/\\\(([\s\S]*?)\\\)/g)) texOk(m[1], wo); };
for (const [r, R] of Object.entries(K.REGELN)) { texIn(R.label, 'Regel ' + r); texIn(R.lage, 'Regel ' + r); }

const faelle = [], alsLoesung = new Set();
for (const [th, liste] of Object.entries(K.ERZEUGER)) for (const erz of new Set(liste)) for (let n = 0; n < 1500; n++) {
  const a = K.aufgabe([th]);
  if (a.thema !== th) continue;
  const wo = a.art;
  texIn(a.auftrag, wo);
  for (const s of a.schritte) {
    texOk && texOk(s.tex, wo); kaputt(s.tex, wo);
    for (const r of s.ok) { alsLoesung.add(r); if (!a.regeln.includes(r)) melde('Lösung nicht unter den Begründungen', wo + ' ' + r); }
    for (const r of a.regeln) {
      const e = K.bewerte(s, r);
      if (s.ok.includes(r) !== (e.st === 'ok')) melde('Begründung falsch bewertet', wo + ' ' + r);
      if (e.st !== 'ok') { if (!e.grund) melde('Fehlgriff ohne Grund', wo + ' ' + r); else texIn(e.grund, wo + ' Grund'); }
    }
    for (const ein of [K.zahl(s.wert), K.zahl(s.wert).replace('.', ','), K.zahl(s.wert) + '°', ' ' + K.zahl(s.wert) + ' ']) {
      if (K.pruefe(s, ein).art !== 'ok') melde('Lösung abgelehnt', wo + ' ' + s.name + ' «' + ein + '»');
    }
    if (K.pruefe(s, String(s.wert + 7)).art === 'ok') melde('falscher Wert angenommen', wo);
    for (const [v, t] of s.falle) {
      texIn(t, wo + ' Denkfehler');
      if (Math.abs(v - s.wert) < 0.06) melde('Denkfehler-Wert = Lösung', wo + ' ' + v);
      if (K.pruefe(s, K.zahl(v)).art !== 'falle') melde('Denkfehler nicht erkannt', wo + ' ' + v);
    }
  }
  if (n < 400 || wo === 'tangenten') faelle.push({ art: wo, fig: a.fig, schritte: a.schritte.map(s => ({ id: s.id, wert: s.wert })) });
}
for (const r of Object.keys(K.REGELN)) if (!alsLoesung.has(r)) melde('Regel kommt nie als Lösung vor', r);
for (const r of Object.keys(K.REGELN)) if (!K.FEHLER[r]) melde('Regel ohne Eintrag in FEHLER', r);

const py = String.raw`
import json, math, sys
d = json.load(sys.stdin)
F = []
def winkel(S, A, B):
    u = (A[0] - S[0], A[1] - S[1]); v = (B[0] - S[0], B[1] - S[1])
    c = (u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))
for f in d:
    fig, art = f['fig'], f['art']
    gemessen = {}
    for w in fig.get('winkel', []):
        m = winkel(w['s'], w['a'], w['b']); gemessen[w['id']] = m
        if w['wert'] is None or abs(m - w['wert']) > 1e-6: F.append(['Winkel in der Figur stimmt nicht', '%s %s: gezeichnet %.4f, Wert %s' % (art, w['name'], m, w['wert'])])
    for s in f['schritte']:
        if s['id'] in gemessen:
            if abs(gemessen[s['id']] - s['wert']) > 1e-6: F.append(['Lösung passt nicht zur Figur', '%s %s' % (art, s['id'])])
        elif art == 'nsumme':
            E = [p for p, q, k in fig['seg'] if k == 'd']; n = len(E)
            summe = sum(winkel(E[i], E[i - 1], E[(i + 1) % n]) for i in range(n))
            if abs(summe - s['wert']) > 1e-6: F.append(['Winkelsumme n-Eck', '%d: %.3f statt %s' % (n, summe, s['wert'])])
        elif art == 'nrueck':
            w = gemessen['g']; n = 360 / (180 - w)
            if abs(n - s['wert']) > 1e-6: F.append(['n aus dem Innenwinkel', '%.3f statt %s' % (n, s['wert'])])
        elif art == 'tangenten':
            (m, R) = fig['kreise'][0][0], fig['kreise'][0][1]
            E = [p for p, q, k in fig['seg']]
            for i in range(4):
                P, Q = E[i], E[(i + 1) % 4]
                dist = abs((Q[0] - P[0]) * (m[1] - P[1]) - (Q[1] - P[1]) * (m[0] - P[0])) / math.hypot(Q[0] - P[0], Q[1] - P[1])
                if abs(dist - R) > 1e-9: F.append(['Tangentenviereck: Seite berührt den Kreis nicht', str(i)]); break
            L = fig['laengen']; k = fig['massstab']
            gez = [math.hypot(E[(i + 1) % 4][0] - E[i][0], E[(i + 1) % 4][1] - E[i][1]) * k for i in range(4)]
            if abs(L[0] + L[2] - L[1] - L[3]) > 1e-9: F.append(['Tangentenviereck: a + c != b + d', str(L)])
            if max(abs(L[i] - gez[i]) for i in range(4)) > 0.2: F.append(['Tangentenviereck: Seite weicht von der Zeichnung ab', str(L) + ' / ' + str([round(g, 2) for g in gez])])
        else: F.append(['Schritt ohne Gegenrechnung', art + ' ' + s['id']])
json.dump(F, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(faelle), encoding: 'utf8', maxBuffer: 1 << 28 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);

// 3. Oberfläche in jsdom
let ui = 'übersprungen (jsdom fehlt)';
try {
  const { JSDOM, VirtualConsole } = nm('jsdom');
  const vc = new VirtualConsole();
  vc.on('jsdomError', e => melde('Laufzeitfehler (Seite)', String(e.message || e).split('\n')[0]));
  const dom = new JSDOM(html.replace(/<script src="[^"]*"><\/script>/g, '').replace("<script>buildNav({ id: 'werkzeuge' });</script>", ''), {
    runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc,
    beforeParse(w) {
      w.matchMedia = () => ({ matches: true, addEventListener() {}, removeEventListener() {} });
      w.trNachUnten = () => {}; w.trHoehe = () => {};
      w.Math.random = zufall;
    },
  });
  const w = dom.window, d = w.document, warte = () => new Promise(res => setTimeout(res, 0));
  (async () => {
    w.dispatchEvent(new w.Event('load'));
    await warte(); await warte();
    let gespielt = 0;
    for (const mitFehlern of [false, true]) {
      for (let aufg = 0; aufg < 10; aufg++) {
        for (let schutz = 0; schutz < 40 && !w.eval('fertig'); schutz++) {
          const A = w.eval('A'), k = w.eval('k'), s = A.schritte[k], phase = w.eval('phase');
          if (mitFehlern && schutz === 0 && aufg % 3 === 2) { d.getElementById('wi-naechster').click(); await warte(); continue; }
          if (phase === 'regel') {
            const falsch = A.regeln.find(r => !s.ok.includes(r) && !(s.um && s.um[r]));
            const r = mitFehlern && falsch && !w.eval('fehlRegel') ? falsch : s.ok[0];
            d.querySelector('#wi-optionen [data-r="' + r + '"]').click();
          } else {
            d.getElementById('wi-wert').value = mitFehlern && !w.eval('fehlWert') ? String(s.wert + 11) : K.zahl(s.wert);
            d.getElementById('wi-pruefen').click();
          }
          await warte(); await warte();
          if (/undefined|NaN/.test(d.getElementById('wi-flaeche').textContent + d.getElementById('wi-rueck').textContent)) melde('Text kaputt (Seite)', A.art);
        }
        if (!w.eval('fertig')) { melde('Aufgabe lässt sich nicht abschliessen', w.eval('A').art); break; }
        if (!d.querySelector('#wi-figur svg')) melde('keine Figur', w.eval('A').art);
        gespielt++;
        d.getElementById('wi-weiter').click(); await warte(); await warte();
      }
      if (d.getElementById('wi-bilanz').hidden) melde('Bilanz erscheint nicht', String(mitFehlern));
      if (mitFehlern && !/geklemmt/.test(d.getElementById('wi-bilanz').textContent)) melde('Bilanz ohne Fehler-Liste', '');
      d.getElementById('wi-neu').click(); await warte(); await warte();
    }
    ui = gespielt + ' Aufgaben in der Seite gespielt';
    fertigMelden();
  })().catch(e => { melde('Ausnahme beim Durchspielen', e.message); fertigMelden(); });
} catch (e) { fertigMelden(); }

function fertigMelden() {
  console.log(`Winkeltrainer: ${faelle.length} Figuren in python3 nachgemessen · ${ui}`);
  if (!befunde.size) { console.log('alles in Ordnung'); process.exit(0); }
  for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
  process.exit(1);
}
