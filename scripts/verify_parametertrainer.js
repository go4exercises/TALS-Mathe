#!/usr/bin/env node
// Selbsttest des Parametertrainers (werkzeuge/parametertrainer.html).
//   node scripts/verify_parametertrainer.js      # Pre-Flight
// 1. Kern (Block zwischen KERN:ANFANG und KERN:ENDE) in node:vm, je Thema 1500 Aufgaben mit festem Startwert.
//    Beim Sonderfall löst python3 die lineare Gleichung für A(k) = 0 selbst und vergleicht mit der richtigen Auswahl.
//    python3 rechnet auf einem anderen Weg nach (Fraction): Gleichsetzen aus Parabel und Gerade, D(k) als Polynom,
//    die Grenzwerte als Nullstellen von D(k), und die Anzahl Lösungen über den Scheitel (Vorzeichen von a und f(xS))
//    statt über D — an drei Stellen jedes offenen Bereichs und an jedem Grenzwert. Die richtige Antwort muss genau die
//    Werte treffen, für die die gefragte Anzahl gilt; jede falsche Auswahl muss davon abweichen. Wird D(k) nie null,
//    zählt python3 die Lösungen über den Scheitel an 38 Stellen: überall 0 (D immer negativ) oder überall 2 (immer
//    positiv); beide Fälle müssen je mindestens fünfmal vorkommen.
// 2. In JS: Grenzwerte in gleichwertigen Schreibweisen angenommen (Reihenfolge, ±, «k =», Dezimalbruch), Denkfehler
//    erkannt und nie gleich der Lösung; alle Formeln setzt mathjax-full; kein Text mit undefined, NaN oder Dezimalkomma.
// 3. Seite in jsdom: zwei Runden durchspielen (fehlerfrei, dann mit Fehlgriffen und «Nächster Schritt»).
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const nm = p => require(require.resolve(p, { paths: [wurzel] }));
const html = fs.readFileSync(path.join(wurzel, 'werkzeuge', 'parametertrainer.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity|\[object/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 90));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 90));
};
let seed = 20261207;
const zufall = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const ctx = { Math: Object.create(Math) };
ctx.Math.random = zufall;
vm.createContext(ctx);
vm.runInContext(kern + '\n;globalThis.K = { THEMEN, aufgabe, bedText, aufgabeTex, pruefeGrenze, grenzWeg, mengeTex, BED, BED_ACHSE, FEHLER, qTex, qText, Q, qNeg, polyTex };', ctx);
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
    if (gesehen.has(tex) || gesehen.size > 30000) return; gesehen.add(tex);
    const out = ad.outerHTML(doc.convert(tex, { display: false }));
    if (out.includes('data-mjx-error') || out.includes('merror')) melde('MathJax-Fehler', wo + ': ' + tex);
  };
} catch (e) { console.log('[Hinweis] mathjax-full fehlt, Formeln ungeprüft'); }
const texIn = (s, wo) => { kaputt(s, wo); if (texOk) for (const m of s.matchAll(/\\\(([\s\S]*?)\\\)/g)) texOk(m[1], wo); };
const tex = (s, wo) => { kaputt(s.replace(/\\quad|\\,/g, ''), wo); texOk && texOk(s, wo); };
for (const t of Object.values(K.BED).concat(Object.values(K.BED_ACHSE))) texIn(t, 'Bedingung');
for (const [, [t]] of Object.entries(K.FEHLER)) texIn(t, 'Bilanz');

const qJ = q => [q.n, q.d], pJ = p => p.map(qJ);
const faelle = [], stat = {};
for (const th of Object.keys(K.THEMEN)) for (let n = 0; n < 1500; n++) {
  const a = K.aufgabe([th]), wo = th;
  stat[th + ' ' + a.ziel] = (stat[th + ' ' + a.ziel] || 0) + 1;
  tex(K.aufgabeTex(a), wo); texIn(a.frage, wo); K.grenzWeg(a).forEach(z => tex(z, wo + ' Grenzweg'));
  tex(a.loes.ungl, wo); tex(a.loes.int, wo); texIn(K.bedText(a), wo + ' Bedingung');
  for (const t of ['nie', '12345']) { const e = K.pruefeGrenze(a, t); if (e.text) texIn(e.text, wo + ' Grenzfall-Rückmeldung'); }
  for (const [schritt, liste] of Object.entries(a.opt)) {
    if (!liste) continue;
    if (liste.filter(o => o.ok).length !== 1 || !liste[0].ok) melde('nicht genau eine richtige Auswahl', wo + ' ' + schritt);
    if (liste.length < 3) melde('weniger als drei Auswahlen', wo + ' ' + schritt + ' ' + K.aufgabeTex(a));
    if (new Set(liste.map(o => o.tex)).size !== liste.length) melde('Auswahl doppelt', wo + ' ' + schritt);
    for (const o of liste) {
      if (schritt === 'null') texIn(o.tex, wo); else tex(o.tex, wo);
      if (!o.ok) { if (!o.grund) melde('Fehlgriff ohne Grund', wo + ' ' + schritt); else texIn(o.grund, wo + ' ' + schritt); if (!K.FEHLER[o.code]) melde('Code ohne Bilanz-Eintrag', o.code); }
      if (o.weg) texIn(o.weg, wo);
    }
  }
  // Grenzwerte: gleichwertige Eingaben
  const G = a.grenzen, P = a.P;
  const formen = !G.length ? ['keine'] : G.length === 1 ? [K.qText(G[0]), P + ' = ' + K.qText(G[0]), ...(G[0].d === 2 || G[0].d === 4 || G[0].d === 5 ? [String(G[0].n / G[0].d)] : [])]
    : [K.qText(G[0]) + '; ' + K.qText(G[1]), K.qText(G[1]) + ';' + K.qText(G[0]), P + '1 = ' + K.qText(G[0]) + ', ' + P + '2 = ' + K.qText(G[1]), ...(G[0].n === -G[1].n && G[0].d === G[1].d ? ['±' + K.qText(G[1])] : [])];
  for (const f of formen) if (K.pruefeGrenze(a, f).art !== 'ok') melde('Grenzwert abgelehnt', wo + ' «' + f + '» bei ' + G.map(K.qText));
  if (G.length && K.pruefeGrenze(a, 'nie').art === 'ok') melde('«nie null» angenommen', wo);
  if (G.length && K.pruefeGrenze(a, K.qText(G[0]) + '7').art === 'ok') melde('falscher Grenzwert angenommen', wo);
  if (G.length === 2 && K.pruefeGrenze(a, K.qText(G[0])).art !== 'falle') melde('nur ein Wert nicht erkannt', wo);
  for (const t of ['abc', '']) if (K.pruefeGrenze(a, t).art !== 'leer') melde('leere Eingabe falsch behandelt', wo + ' «' + t + '»');
  if (n < 600) faelle.push({ th, P, ziel: a.ziel, A: pJ(a.g.A), B: pJ(a.g.B), C: pJ(a.g.C), D: pJ(a.D), G: G.map(qJ),
    par: a.par || null, ger: a.ger ? { s: pJ(a.ger.s), d: pJ(a.ger.d) } : null,
    Z: a.Z.map(c => (c.art === 'P' ? { art: 'P', k: qJ(c.k) } : { art: 'I', lo: c.lo && qJ(c.lo), hi: c.hi && qJ(c.hi) })),
    opt: a.opt.bed.map(o => ({ ok: !!o.ok, an: o.an })), nullX: a.opt.null ? a.opt.null.map(o => o.x ? qJ(o.x) : null) : null });
}

const py = String.raw`
import json, sys
from fractions import Fraction as Fr
d = json.load(sys.stdin)
F = []
NIE = {'positiv': 0, 'negativ': 0}
q = lambda x: Fr(x[0], x[1])
poly = lambda p: [q(x) for x in p]
def wert(p, k): return sum(c * k ** i for i, c in enumerate(p))
def mul(p, r):
    out = [Fr(0)] * (len(p) + len(r) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(r): out[i + j] += a * b
    return out
def add(p, r): return [(p[i] if i < len(p) else 0) + (r[i] if i < len(r) else 0) for i in range(max(len(p), len(r)))]
def norm(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0: p.pop()
    return p
def anzahl(a, b, c):   # über den Scheitel, nicht über D
    if a == 0: return (1 if b != 0 else ('unendlich' if c == 0 else 0))
    xs = -b / (2 * a); fs = a * xs * xs + b * xs + c
    if fs == 0: return 1
    return 2 if (fs < 0) == (a > 0) else 0
for f in d:
    A, B, C = poly(f['A']), poly(f['B']), poly(f['C'])
    if f['par']:   # Gleichsetzen: Parabel minus Gerade
        p, qq = f['par']['p'], f['par']['q']; s, dd = poly(f['ger']['s']), poly(f['ger']['d'])
        if norm(A) != [1] or norm(B) != norm(add([Fr(p)], [-x for x in s])) or norm(C) != norm(add([Fr(qq)], [-x for x in dd])):
            F.append(['Gleichsetzen falsch', f['th']])
    if f['nullX']:   # Sonderfall: k0 aus A(k0) = 0, dann B(k0)·x + C(k0) = 0 selbst lösen
        A_ = norm(A); k0 = -A_[0] / A_[1]
        b0, c0 = wert(B, k0), wert(C, k0)
        if b0 == 0: F.append(['Sonderfall nicht linear', f['th']])
        elif f['nullX'][0] is None or q(f['nullX'][0]) != -c0 / b0: F.append(['Sonderfall: x falsch', f['th'] + ' ' + str(f['nullX'])])
    D = norm(add(mul(B, B), [-4 * x for x in mul(A, C)]))
    if D != norm(poly(f['D'])): F.append(['D(k) falsch', f['th'] + ' ' + str(D)])
    G = [q(x) for x in f['G']]
    for g in G:
        if wert(D, g) != 0: F.append(['Grenzwert ist keine Nullstelle von D', f['th']])
    # Anzahl Nullstellen von D: Grad 1 genau eine, Grad 2 über die Scheitelmethode
    soll = 0 if len(D) == 1 else 1 if len(D) == 2 else anzahl(D[2], D[1], D[0])
    if soll != len(G): F.append(['Anzahl Grenzwerte falsch', '%s: %s statt %d' % (f['th'], [str(g) for g in G], soll)])
    if not G and len(D) > 1:   # D wird nie null: Anzahl über den Scheitel an vielen k, für alle gleich (0 bei D immer negativ, 2 bei immer positiv)
        an = {str(anzahl(wert(A, k), wert(B, k), wert(C, k))) for k in [Fr(j, 4) for j in range(-120, 121, 7)] + [Fr(0), Fr(1000), Fr(-999, 7)]}
        if an == {'0'}: NIE['negativ'] += 1
        elif an == {'2'}: NIE['positiv'] += 1
        else: F.append(['D nie null, aber Anzahl wechselt', f['th'] + ' ' + str(sorted(an))])
        if an == {'0'} and f['ziel'] != 0 and any(o['ok'] and any(o['an']) for o in f['opt']): F.append(['D immer negativ, aber Lösung nicht «für kein k»', f['th']])
    # Stellen: je Zelle drei Proben bzw. der Punkt
    proben = []
    for z in f['Z']:
        if z['art'] == 'P': proben.append([q(z['k'])]); continue
        lo = q(z['lo']) if z['lo'] else None; hi = q(z['hi']) if z['hi'] else None
        if lo is None and hi is None: proben.append([Fr(-7), Fr(0), Fr(11, 3)])
        elif lo is None: proben.append([hi - 1, hi - Fr(1, 1000), hi - 37])
        elif hi is None: proben.append([lo + 1, lo + Fr(1, 1000), lo + 37])
        else: proben.append([lo + (hi - lo) / 1000, (lo + hi) / 2, hi - (hi - lo) / 1000])
    ist = []
    for pr in proben:
        an = [anzahl(wert(A, k), wert(B, k), wert(C, k)) for k in pr]
        if len(set(map(str, an))) != 1: F.append(['Anzahl in einer Zelle nicht konstant', f['th'] + ' ' + str([str(k) for k in pr])])
        ist.append(an[0] == f['ziel'])
    richtig = [o for o in f['opt'] if o['ok']]
    if len(richtig) != 1 or richtig[0]['an'] != ist: F.append(['richtige Antwort trifft die Werte nicht', '%s Ziel %d: %s statt %s' % (f['th'], f['ziel'], richtig and richtig[0]['an'], ist)])
    for o in f['opt']:
        if not o['ok'] and o['an'] == ist: F.append(['falsche Auswahl ist in Wahrheit richtig', f['th']])
for art, n in NIE.items():
    if n < 5: F.append(['zu wenige Aufgaben mit D immer ' + art, '%d nachgerechnet' % n])
json.dump({'F': F, 'NIE': NIE}, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(faelle), encoding: 'utf8', maxBuffer: 1 << 28 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
const pyAus = JSON.parse(r.stdout);
for (const [art, info] of pyAus.F) melde(art, info);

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
    for (const mitFehlern of [false, true]) {
      d.getElementById('pa-neu').click(); await warte(); await warte();
      for (let aufg = 0; aufg < 10; aufg++) {
        for (let schutz = 0; schutz < 30 && !w.eval('fertig'); schutz++) {
          const A = w.eval('A'), sch = A.schritte[w.eval('k')], fs = w.eval('fehlSchritt');
          if (mitFehlern && aufg % 4 === 3 && schutz === 0) { d.getElementById('pa-naechster').click(); await warte(); continue; }
          if (sch === 'grenze') {
            const G = A.grenzen;
            if (mitFehlern && !fs) { d.getElementById('pa-wert').value = '12345'; d.getElementById('pa-pruefen').click(); }
            else if (!G.length) d.getElementById('pa-nie').click();
            else { d.getElementById('pa-wert').value = G.map(K.qText).join('; '); d.getElementById('pa-pruefen').click(); }
          } else {
            const liste = sch === 'bed' ? A.opt.bed : sch === 'D' ? A.opt.D : sch === 'null' ? A.opt.null : A.opt.gleich;
            const i = mitFehlern && !fs ? liste.findIndex(o => !o.ok) : 0;
            d.querySelector('#pa-optionen [data-i="' + i + '"]').click();
          }
          await warte(); await warte();
          if (/undefined|NaN/.test(d.getElementById('pa-flaeche').textContent + d.getElementById('pa-rueck').textContent)) melde('Text kaputt (Seite)', A.thema);
        }
        if (!w.eval('fertig')) { melde('Aufgabe lässt sich nicht abschliessen', w.eval('A').thema); break; }
        if (d.querySelector('#pa-weg .tr-bild svg')) { bilder++; if (/NaN/.test(d.getElementById('pa-weg').innerHTML)) melde('Skizze mit NaN', w.eval('A').thema); }
        gespielt++;
        d.getElementById('pa-weiter').click(); await warte(); await warte();
      }
      if (d.getElementById('pa-bilanz').hidden) melde('Bilanz erscheint nicht', String(mitFehlern));
      if (mitFehlern && !/geklemmt/.test(d.getElementById('pa-bilanz').textContent)) melde('Bilanz ohne Fehler-Liste', '');
    }
    ui = gespielt + ' Aufgaben in der Seite gespielt, ' + bilder + ' Skizzen';
    fertigMelden();
  })().catch(e => { melde('Ausnahme beim Durchspielen', e.message); fertigMelden(); });
} catch (e) { fertigMelden(); }

function fertigMelden() {
  console.log(`Parametertrainer: ${faelle.length} Aufgaben in python3 nachgerechnet (Themen und Ziele: ${Object.keys(stat).length} Kombinationen; D nie null: ${pyAus.NIE.positiv}× immer positiv, ${pyAus.NIE.negativ}× immer negativ) · ${ui}`);
  if (!befunde.size) { console.log('alles in Ordnung'); process.exit(0); }
  for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
  process.exit(1);
}
