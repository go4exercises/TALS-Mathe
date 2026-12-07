#!/usr/bin/env node
// Selbsttest des Steckbrieftrainers (werkzeuge/steckbrieftrainer.html).
//   node scripts/verify_steckbrieftrainer.js      # Pre-Flight
// 1. Kern (Block zwischen KERN:ANFANG und KERN:ENDE) in node:vm, je Aufgabenart 600 Aufgaben mit festem Startwert.
//    python3 prüft mit Fraction auf einem anderen Weg: Die Lösung wird als Funktion aufgebaut und jede Angabe eingesetzt
//    (Punkte, Nullstellen, Scheitel über -b/(2a), Steigung der gegebenen Geraden aus zwei Funktionswerten; bei «senkrecht»
//    zusätzlich der angezeigte Zwischenschritt: Kehrwert, Vorzeichenwechsel und Kontrolle m · m_h = -1); Schnittpunkte
//    löst python3 selbst mit der Lösungsformel, den grössten Abstand über den Scheitel der Differenz und durch Abtasten.
// 2. In JS: Lösung wird angenommen (Bruch, Dezimalzahl, Komma, vertauschte Schnittpunkte), jeder Denkfehler erkannt und
//    keiner gleich der Lösung, ein anderer Wert ist «falsch», leere Felder sind «leer». mathjax-full setzt jede Formel.
// 3. Seite in jsdom: zwei Runden (fehlerfrei; mit Fehlversuchen und «Nächster Schritt»).
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const nm = p => require(require.resolve(p, { paths: [wurzel] }));
const html = fs.readFileSync(path.join(wurzel, 'werkzeuge', 'steckbrieftrainer.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity|\[object/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 90));
  if (/\d,\d/.test(t.replace(/_\{1,2\}|\\[,;]|,\\;|,\s*\\quad/g, ' '))) melde('Dezimalkomma', wo + ': ' + t.slice(0, 90));
};
let seed = 20261207;
const zufall = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const ctx = { Math: Object.create(Math) };
ctx.Math.random = zufall;
vm.createContext(ctx);
vm.runInContext(kern + '\n;globalThis.K = { THEMEN, FEHLER, VORLAGE, aufgabe, pruefe, lies, qText, qv, Q };', ctx);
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
for (const [v, st] of Object.entries(K.VORLAGE)) st.forEach(x => { if (Array.isArray(x) && texOk) texOk(x[0], 'Vorlage ' + v); });

const fr = q => [q.n, q.d];
const faelle = [];
const dezimal = q => { let d = q.d, k = 0; while (d % 10 === 0 || d % 2 === 0 || d % 5 === 0) { if (d % 2 === 0) d /= 2; else if (d % 5 === 0) d /= 5; else d /= 10; k++; if (d === 1) break; } return d === 1 ? (q.n / q.d).toFixed(Math.max(k, 1)) : null; };
for (const [th, T] of Object.entries(K.THEMEN)) for (const art of new Set(T.arten)) for (let n = 0; n < 600; n++) {
  let a; do a = K.aufgabe([th]); while (a.art !== art);
  const wo = art;
  texIn(a.auftrag, wo); a.schritte.forEach(s => { kaputt(s.titel, wo); s.zeilen.forEach(z => { kaputt(z, wo); texOk && texOk(z, wo); }); });
  texOk && texOk(a.ergebnis, wo);
  const ein = a.loes.map(K.qText);
  if (K.pruefe(a, ein).art !== 'ok') melde('Lösung abgelehnt', wo + ' ' + ein);
  const dez = a.loes.map(q => dezimal(q));
  if (dez.every(x => x !== null)) {
    if (K.pruefe(a, dez).art !== 'ok') melde('Lösung als Dezimalzahl abgelehnt', wo + ' ' + dez);
    if (K.pruefe(a, dez.map(x => x.replace('.', ','))).art !== 'ok') melde('Lösung mit Komma abgelehnt', wo);
  }
  if (a.vorlage === 'schnitt' && K.pruefe(a, [ein[2], ein[3], ein[0], ein[1]]).art !== 'ok') melde('vertauschte Schnittpunkte abgelehnt', wo);
  const falsch = ein.slice(); const i0 = a.loes.findIndex((q, i) => !a.fest[i]); falsch[i0] = K.qText(K.Q(a.loes[i0].n + 7 * a.loes[i0].d, a.loes[i0].d));
  if (K.pruefe(a, falsch).art === 'ok') melde('falscher Wert angenommen', wo);
  const leer = ein.slice(); leer[i0] = ''; if (K.pruefe(a, leer).art !== 'leer') melde('leeres Feld nicht erkannt', wo);
  for (const [w, t] of a.falle) {
    texIn(t, wo + ' Denkfehler');
    if (w.every((q, i) => q.n === a.loes[i].n && q.d === a.loes[i].d)) melde('Denkfehler = Lösung', wo);
    if (K.pruefe(a, w.map(K.qText)).art !== 'falle') melde('Denkfehler nicht erkannt', wo);
  }
  for (const s of ['abc', '1/0', '--2', '1.2.3']) if (K.lies(s) !== null) melde('Unsinn als Zahl gelesen', s);
  // Daten für python: Lösung, gegebene Punkte, gegebene Funktionen als Werte an drei Stellen
  const hw = a.hilfe.map(([nmF, f]) => [nmF, [-1, 0, 1].map(x => fr(f(K.Q(x))))]);
  faelle.push({ art, vorlage: a.vorlage, loes: a.loes.map(fr), fest: Object.fromEntries(Object.entries(a.fest).map(([k, q]) => [k, fr(q)])),
    punkte: a.punkte.map(([p, [x, y]]) => [p, fr(x), fr(y)]), hilfe: hw, auftrag: a.auftrag, weg: a.schritte.map(t => t.zeilen.join(' ')).join(' ') });
}

const py = String.raw`
import json, sys, math
from fractions import Fraction as Fr
d = json.load(sys.stdin)
F = []
q = lambda p: Fr(p[0], p[1])
def fehl(art, info): F.append([art, info])
for c in d:
    art, L = c['art'], [q(x) for x in c['loes']]
    P = {n: (q(x), q(y)) for n, x, y in c['punkte']}
    H = {n: [q(v) for v in w] for n, w in c['hilfe']}   # Werte bei x = -1, 0, 1
    if c['vorlage'] == 'gerade':
        m, b = L; f = lambda x: m * x + b
        for n, (x, y) in P.items():
            if f(x) != y: fehl('Punkt liegt nicht auf der Geraden', '%s %s' % (art, n))
        if art == 'zwei' and len(P) != 2: fehl('zwei Punkte erwartet', art)
        if art in ('parallel', 'senkrecht'):
            hm, hb = H['h'][2] - H['h'][1], H['h'][1]
            if art == 'parallel' and (m != hm or b == hb): fehl('nicht parallel', str(c['loes']))
            if art == 'senkrecht' and m * hm != -1: fehl('nicht senkrecht', str(c['loes']))
            if art == 'senkrecht':
                # angezeigter Zwischenschritt: m_h, Kehrwert, Ergebnis und Kontrolle gegen m * m_h = -1
                import re
                Z = r'(-?(?:\\frac\{\d+\}\{\d+\}|\d+))'
                zahl = lambda t: (lambda g: -g if t.startswith('-') else g)(Fr(*map(int, re.findall(r'\d+', t))) if 'frac' in t else Fr(int(t.lstrip('-'))))
                mz = re.search(r'm_h = ' + Z + r' \\quad\\Rightarrow\\quad \\text\{Kehrwert: \} \{' + Z + r'\} \\text\{Vorzeichen wechseln:\} \\quad m = ' + Z
                               + r' \\text\{Kontrolle: \} m \\cdot m_h = (?:\\left\()?' + Z + r'(?:\\right\))? \\cdot (?:\\left\()?' + Z + r'(?:\\right\))? = -1', c['weg'])
                if not mz: fehl('Zwischenschritt senkrecht fehlt', c['weg'][:160])
                else:
                    zmh, zkw, zm, zk1, zk2 = map(zahl, mz.groups())
                    if zmh != hm: fehl('m_h im Weg falsch', str(zmh))
                    if zkw * zmh != 1: fehl('Kehrwert im Weg falsch', '%s zu %s' % (zkw, zmh))
                    if zm != -zkw or zm != m: fehl('Vorzeichenwechsel im Weg falsch', '%s zu %s' % (zm, zkw))
                    if zm * zmh != -1: fehl('angezeigtes m mal m_h nicht -1', '%s * %s' % (zm, zmh))
                    if (zk1, zk2) != (zm, zmh) or zk1 * zk2 != -1: fehl('Kontrolle im Weg falsch', '%s * %s' % (zk1, zk2))
        if art == 'punkt':
            import re
            mt = re.search(r'm = (-?)(?:\\frac\{(\d+)\}\{(\d+)\}|(\d+))', c['auftrag'])
            mg = Fr(int(mt.group(2)), int(mt.group(3))) if mt.group(2) else Fr(int(mt.group(4)))
            if mt.group(1): mg = -mg
            if mg != m: fehl('Steigung weicht von der Angabe ab', art)
    elif c['vorlage'] in ('scheitel', 'allgemein'):
        if c['vorlage'] == 'scheitel':
            a, u, v = L; A, B, C = a, -2 * a * u, a * u * u + v
        else:
            A, B, C = L
        f = lambda x: A * x * x + B * x + C
        if A == 0: fehl('keine Parabel', art)
        for k, w in c['fest'].items():
            if L[int(k)] != q(w): fehl('fester Wert verändert', art)
        for n, (x, y) in P.items():
            if f(x) != y: fehl('Angabe nicht erfüllt', '%s %s: f(%s) = %s statt %s' % (art, n, x, f(x), y))
        xs = -B / (2 * A)
        if art == 'scheitel' and (xs, f(xs)) != P['S']: fehl('Scheitel falsch', art)
        if art == 'zweiU':
            import re
            mt = re.search(r'Symmetrieachse \\\(x = (-?\d+)\\\)', c['auftrag'])
            if Fr(int(mt.group(1))) != xs: fehl('Symmetrieachse falsch', art)
        if art == 'null' and not ('N_1' in P and 'N_2' in P): fehl('Nullstellen fehlen', art)
    else:
        fw, gw = H['f'], H['g']            # f(-1), f(0), f(1)
        C = fw[1]; A = (fw[0] + fw[2]) / 2 - C; B = (fw[2] - fw[0]) / 2
        bg = gw[1]; mg = gw[2] - gw[1]
        a2, b2, c2 = A, B - mg, C - bg
        D = b2 * b2 - 4 * a2 * c2
        if D <= 0: fehl('keine zwei Schnittpunkte', art); continue
        r = Fr(math.isqrt(D.numerator), math.isqrt(D.denominator))
        if r * r != D: fehl('Diskriminante kein Quadrat', art); continue
        x1, x2 = sorted([(-b2 - r) / (2 * a2), (-b2 + r) / (2 * a2)])
        import re
        md = re.search(r'D = .* = (-?\d+) x_\{1,2\}', c['weg'])
        if not md or Fr(int(md.group(1))) != D: fehl('Diskriminante im Weg falsch', c['weg'][:120])
        if c['vorlage'] == 'abstand':
            mo = re.search(r'd\(x\) = ([fg])\(x\) - ([fg])\(x\)', c['weg'])
            xm = (x1 + x2) / 2
            if not mo or (A * xm * xm + B * xm + C - (mg * xm + bg)) * (1 if mo.group(1) == 'f' else -1) <= 0: fehl('obere Kurve im Weg falsch', c['weg'][:120])
        if c['vorlage'] == 'schnitt':
            soll = [x1, mg * x1 + bg, x2, mg * x2 + bg]
            if L != soll: fehl('Schnittpunkte falsch', '%s statt %s' % ([str(x) for x in L], [str(x) for x in soll]))
        else:
            dfun = lambda x: abs((A * x * x + B * x + C) - (mg * x + bg))
            xm = (x1 + x2) / 2
            if L[0] != xm or L[1] != dfun(xm): fehl('grösster Abstand falsch', '%s statt %s, %s' % ([str(x) for x in L], xm, dfun(xm)))
            n = 400; best = max(float(dfun(x1 + (x2 - x1) * Fr(i, n))) for i in range(n + 1))
            if abs(best - float(L[1])) > 1e-9: fehl('Abtasten findet einen grösseren Abstand', str(best))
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
    let gespielt = 0;
    for (const mitFehlern of [false, true]) {
      for (let aufg = 0; aufg < 10; aufg++) {
        const A = w.eval('A'), felder = [...d.querySelectorAll('#sb-reihe .sb-feld')];
        if (felder.length !== A.loes.length) melde('Felder passen nicht zur Vorlage', A.art);
        if (mitFehlern && aufg % 3 === 1) { for (let k = 0; k < 6 && !w.eval('fertig'); k++) { d.getElementById('sb-naechster').click(); await warte(); } }
        else {
          if (mitFehlern) { felder.forEach((f, i) => { if (f.type === 'text') f.value = K.qText(K.Q(A.loes[i].n + 3 * A.loes[i].d, A.loes[i].d)); }); d.getElementById('sb-pruefen').click(); await warte(); await warte();
            if (!/sb-falsch/.test(d.getElementById('sb-reihe').innerHTML)) melde('falsches Feld nicht markiert', A.art); }
          felder.forEach((f, i) => { if (f.type === 'text') f.value = K.qText(A.loes[i]); });
          d.getElementById('sb-pruefen').click();
        }
        await warte(); await warte();
        if (!w.eval('fertig')) { melde('Aufgabe lässt sich nicht abschliessen', A.art); break; }
        const txt = d.getElementById('sb-flaeche').textContent + d.getElementById('sb-rueck').textContent;
        if (/undefined|NaN/.test(txt) || /NaN/.test(d.getElementById('sb-graph').innerHTML)) melde('Text oder Graph kaputt (Seite)', A.art);
        if (!d.querySelector('#sb-graph svg')) melde('kein Graph', A.art);
        gespielt++;
        d.getElementById('sb-weiter').click(); await warte(); await warte();
      }
      if (d.getElementById('sb-bilanz').hidden) melde('Bilanz erscheint nicht', String(mitFehlern));
      if (mitFehlern && !/geklemmt/.test(d.getElementById('sb-bilanz').textContent)) melde('Bilanz ohne Fehler-Liste', '');
      d.getElementById('sb-neu').click(); await warte(); await warte();
    }
    ui = gespielt + ' Aufgaben in der Seite gespielt';
    fertigMelden();
  })().catch(e => { melde('Ausnahme beim Durchspielen', e.message); fertigMelden(); });
} catch (e) { fertigMelden(); }

function fertigMelden() {
  console.log(`Steckbrieftrainer: ${faelle.length} Aufgaben in python3 nachgerechnet · ${ui}`);
  if (!befunde.size) { console.log('alles in Ordnung'); process.exit(0); }
  for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
  process.exit(1);
}
