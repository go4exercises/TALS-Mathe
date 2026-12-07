#!/usr/bin/env node
// Selbsttest des Zehnerpotenztrainers (werkzeuge/zehnerpotenztrainer.html).
//   node scripts/verify_zehnerpotenztrainer.js      # Pre-Flight
// 1. Kern (Block zwischen KERN:ANFANG und KERN:ENDE) in node:vm, 4000 Aufgaben mit festem Startwert.
//    python3 liest jede Aufgabe aus dem angezeigten Text (Zahlen, Vorsilben, Zahlwörter, Einheiten) und rechnet sie mit
//    Fraction und eigenen Tabellen nach — nicht mit dem Rechenweg des Kerns. Dazu: Mantisse der Lösung zwischen 1 und 10,
//    jeder Denkfehler-Wert verschieden von der Lösung. Flächen und Volumen: höchstens drei Stufen der Längenleiter
//    zwischen den Einheiten, jede Einheit kommt als Ausgangs- und als Zieleinheit vor, beide Richtungen.
// 2. In JS: Die Lösung wird angenommen (auch mit Nullen am Ende und Leerzeichen), dieselbe Zahl mit nicht normierter
//    Mantisse gilt als «Form», ein Komma als Formatfehler, jeder Denkfehler-Wert wird mit seinem Code erkannt, ein anderer
//    Wert ist falsch. Alle Formeln setzt mathjax-full; kein Text mit undefined, NaN oder Dezimalkomma.
// 3. Seite in jsdom: zwei Runden durchspielen (fehlerfrei, dann mit Fehlern und «Nächster Schritt»).
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const nm = p => require(require.resolve(p, { paths: [wurzel] }));
const html = fs.readFileSync(path.join(wurzel, 'werkzeuge', 'zehnerpotenztrainer.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity|\[object/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 90));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 90));
};
let seed = 20261207;
const zufall = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
const ctx = { Math: Object.create(Math), BigInt };
ctx.Math.random = zufall;
vm.createContext(ctx);
vm.runInContext(kern + '\n;globalThis.K = { THEMEN, FEHLER, aufgabe, pruefe, dez, wiss, zehn, gleich, Z };', ctx);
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

const faelle = [], zaehler = {};
for (let n = 0; n < 4000; n++) {
  const th = Object.keys(K.THEMEN)[n % 5], a = K.aufgabe([th]), wo = a.thema + ': ' + (a.ausdruck || a.auftrag).slice(0, 60);
  zaehler[a.thema] = (zaehler[a.thema] || 0) + 1;
  texIn(a.auftrag, wo); if (texOk && a.ausdruck) texOk(a.ausdruck, wo); if (texOk && a.einheit) texOk(a.einheit, wo);
  for (const s of a.weg) { kaputt(s.titel, wo); for (const z of s.zeilen) typeof z === 'string' ? (texOk && texOk(z, wo + ' Weg'), kaputt(z, wo)) : texIn(z.text, wo + ' Weg'); }
  for (const s of a.weg) for (const z of s.zeilen) if (typeof z === 'string') {   // keine leere Umformung «x = x»
    const teile = z.split(' = ');
    for (let i = 1; i < teile.length; i++) if (teile[i].trim() === teile[i - 1].trim()) melde('Wegzeile ohne Umformung', wo + ': ' + z.slice(0, 90));
  }
  if (a.thema === 'sach' && a.loesung.e < 0) melde('Sachaufgabe mit nicht ganzzahliger Anzahl', wo);
  const w = K.wiss(a.loesung), md = K.dez(w.m), loes = K.dez(a.loesung);
  const ein = a.art === 'dez' ? { d: loes } : { m: md, n: String(w.n) };
  if (K.pruefe(a, ein).status !== 'ok') melde('Lösung abgelehnt', wo);
  if (a.art === 'dez') {
    if (K.pruefe(a, { d: loes.replace(/\B(?=(\d{3})+(?!\d))/, ' ') }).status !== 'ok' && !loes.includes('.')) melde('Lösung mit Leerzeichen abgelehnt', wo);
    if (loes.includes('.') && K.pruefe(a, { d: loes.replace('.', ',') }).status !== 'format') melde('Komma nicht als Format gemeldet', wo);
  } else {
    if (K.pruefe(a, { m: md + (md.includes('.') ? '0' : '.0'), n: String(w.n) }).status !== 'ok') melde('Mantisse mit 0 am Ende abgelehnt', wo);
    if (K.pruefe(a, { m: K.dez(K.zehn(w.m, 1)), n: String(w.n - 1) }).status !== 'form') melde('nicht normierte Mantisse nicht als Form gemeldet', wo);
    if (md.includes('.') && K.pruefe(a, { m: md.replace('.', ','), n: String(w.n) }).status !== 'format') melde('Komma nicht als Format gemeldet', wo);
    if (K.pruefe(a, { m: md, n: 'x' }).status !== 'format') melde('Exponent ohne Zahl nicht als Format gemeldet', wo);
  }
  for (const [v, code, text] of a.falle) {
    texIn(text, wo + ' Denkfehler');
    if (K.gleich(v, a.loesung)) melde('Denkfehler-Wert = Lösung', wo);
    if (!K.FEHLER[code]) melde('Code ohne Eintrag in FEHLER', code);
    const wv = K.wiss(v), r = K.pruefe(a, a.art === 'dez' ? { d: K.dez(v) } : { m: K.dez(wv.m), n: String(wv.n) });
    if (r.status !== 'falsch' || r.code !== code) melde('Denkfehler nicht erkannt', wo + ' ' + code + ' → ' + r.status + '/' + r.code);
  }
  const fremd = K.zehn(K.Z(7), w.n + 5);
  if (!K.gleich(fremd, a.loesung) && K.pruefe(a, a.art === 'dez' ? { d: K.dez(fremd) } : { m: '7', n: String(w.n + 5) }).status === 'ok') melde('falscher Wert angenommen', wo);
  if (n < 2500) faelle.push({ thema: a.thema, art: a.art, auftrag: a.auftrag, ausdruck: a.ausdruck, loes, m: md, falle: a.falle.map(f => K.dez(f[0])) });
}

const py = String.raw`
import json, re, sys
from fractions import Fraction as Fr
from decimal import Decimal
d = json.load(sys.stdin)
F = []
VON, NACH, RICHTUNG = set(), set(), set()
def zahl(s): return Fr(Decimal(s.replace('\\,', '').strip()))
def wn(s):
    m = re.fullmatch(r'\s*([\d.]+) \\cdot 10\^\{(-?\d+)\}\s*', s)
    return zahl(m.group(1)) * Fr(10) ** int(m.group(2))
VOR = {'p': -12, 'n': -9, 'µ': -6, 'm': -3, '': 0, 'k': 3, 'M': 6, 'G': 9, 'T': 12}
BASIS = ['Hz', 'm', 'g', 'W', 'F', 'V', 'B']
WORT = {'Tausend': 3, 'Million': 6, 'Millionen': 6, 'Milliarde': 9, 'Milliarden': 9, 'Billion': 12, 'Billionen': 12}
LAENGE = {'mm': Fr(1, 1000), 'cm': Fr(1, 100), 'dm': Fr(1, 10), 'm': Fr(1), 'km': Fr(1000)}
def einheit(tex):
    tex = tex.strip()
    if tex == '\\mu\\text{L}': return LAENGE['mm'] ** 3
    m = re.fullmatch(r'\\text\{(\w+)\}(?:\^(\d))?', tex)
    u, p = m.group(1), int(m.group(2) or 1)
    if u == 'L': return LAENGE['dm'] ** 3
    if u == 'mL': return LAENGE['cm'] ** 3
    return LAENGE[u] ** p
def vorsilbe(tex):   # Faktor gegenüber der Grundeinheit
    tex = tex.strip()
    if tex.startswith('\\mu\\text{'): return Fr(10) ** -6
    u = re.fullmatch(r'\\text\{(\w+)\}', tex).group(1)
    for b in BASIS:
        if u.endswith(b) and u[:-len(b)] in VOR: return Fr(10) ** VOR[u[:-len(b)]]
    raise ValueError(tex)
for c in d:
    th, A, X, soll = c['thema'], c['auftrag'], c['ausdruck'], zahl(c['loes'])
    try:
        if th == 'notation':
            ist = zahl(X) if 'cdot' not in X else wn(X)
        elif th == 'summe':
            op = ' + ' if ' + ' in X else ' - '
            a, b = X.split(op); ist = wn(a) + wn(b) if op == ' + ' else wn(a) - wn(b)
        elif th == 'vorsilben':
            m = re.fullmatch(r'([\d.\\,]+)\\ \\text\{(\w+)\}', X)
            if m: ist = zahl(m.group(1)) * Fr(10) ** WORT[m.group(2)]
            else:
                x, u = X.split('\\,', 1) if X.count('\\,') == 1 else (X[:X.rindex('\\,')], X[X.rindex('\\,') + 2:])
                ziel = re.search(r'in (?:\w+ \()?\\\((.*?)\\\)', A).group(1)
                ist = zahl(x) * vorsilbe(u) / vorsilbe(ziel)
        elif th == 'einheiten':
            i = X.rindex('\\,'); x, u = X[:i], X[i + 2:]
            ziel = re.search(r'in \\\((.*?)\\\)', A).group(1)
            ist = zahl(x) * einheit(u) / einheit(ziel)
            dim = 2 if '^2' in u else 3
            k = 0; q = einheit(u) / einheit(ziel)
            while q >= 10: q /= 10; k += 1
            while q < 1: q *= 10; k -= 1
            if q != 1 or abs(k) > 3 * dim: F.append(['Einheiten mehr als drei Stufen auseinander', u + ' → ' + ziel])
            VON.add(u.strip()); NACH.add(ziel.strip()); RICHTUNG.add(k > 0)
        elif th == 'sach':
            T = re.findall(r'\\\((.*?)\\\)', A)
            if 'Tropfen' in A:
                t = zahl(T[0].split('\\,\\text')[0]); g, u = T[1].rsplit('\\,', 1)
                ist = zahl(g) * einheit(u) / (t * einheit('\\text{mL}'))
            elif 'Licht' in A:
                t, u = T[1].split('\\,'); ist = 3 * Fr(10) ** 8 * zahl(t) * (60 if 'min' in u else 1)
            elif 'Speicher' in A:
                ist = zahl(T[0].split('\\,')[0]) * Fr(10) ** 12 / (zahl(T[1].split('\\,')[0]) * Fr(10) ** 6)
            elif 'Zelle' in A:
                l = zahl(T[0].split('\\,')[0]); s, u = T[1].split('\\,')
                ist = zahl(s) * LAENGE[re.search(r'\{(\w+)\}', u).group(1)] / (l * Fr(1, 10 ** 6))
            else: raise ValueError('Sachaufgabe unbekannt')
    except Exception as e:
        F.append(['Aufgabe nicht lesbar', th + ': ' + (X or A)[:80] + ' (' + str(e) + ')']); continue
    if ist != soll: F.append(['Lösung falsch', '%s: %s → %s statt %s' % (th, (X or A)[:70], c['loes'], ist)])
    if c['art'] == 'wn':
        m = zahl(c['m'])
        if not (1 <= m < 10) or m * 10 ** 0 == 0: F.append(['Mantisse nicht normiert', c['m']])
    for f in c['falle']:
        if zahl(f) == soll: F.append(['Denkfehler = Lösung', th])
if any(c['thema'] == 'einheiten' for c in d):
    ALLE = ['\\text{%s}^%d' % (u, p) for p in (2, 3) for u in ('mm', 'cm', 'dm', 'm')] + ['\\text{km}^2', '\\text{L}', '\\text{mL}', '\\mu\\text{L}']
    for u in ALLE:
        if u not in VON: F.append(['Einheit nie Ausgangseinheit', u])
        if u not in NACH: F.append(['Einheit nie Zieleinheit', u])
    if len(RICHTUNG) < 2: F.append(['Einheiten nur in eine Richtung', str(RICHTUNG)])
json.dump(F, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(faelle), encoding: 'utf8', maxBuffer: 1 << 28 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
for (const th of Object.keys(K.THEMEN)) if (!zaehler[th]) melde('Thema kommt nie vor', th);
const sach = faelle.filter(f => f.thema === 'sach');
for (const w of ['Tropfen', 'Licht', 'Speicher', 'Zelle']) if (!sach.some(f => f.auftrag.includes(w))) melde('Sachaufgabe kommt nie vor', w);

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
  const setze = A => {
    const ws = w.eval('wiss(A.loesung)');
    if (A.art === 'dez') d.getElementById('zp-d').value = w.eval('dez(A.loesung)');
    else { d.getElementById('zp-m').value = w.eval('dez(wiss(A.loesung).m)'); d.getElementById('zp-n').value = String(ws.n); }
  };
  (async () => {
    w.dispatchEvent(new w.Event('load')); await warte(); await warte();
    let gespielt = 0;
    for (const mitFehlern of [false, true]) {
      for (let aufg = 0; aufg < 10; aufg++) {
        const A = w.eval('A');
        if (mitFehlern && aufg % 3 === 2) { for (let i = 0; i < 6 && !w.eval('fertig'); i++) { d.getElementById('zp-schritt').click(); await warte(); } }
        else {
          if (mitFehlern) {   // leer, dann falsch, dann richtig
            d.getElementById('zp-pruefen').click(); await warte();
            if (!/Gib/.test(d.getElementById('zp-rueck').textContent)) melde('leere Eingabe ohne Hinweis', A.thema);
            if (A.art === 'dez') d.getElementById('zp-d').value = '7'; else { d.getElementById('zp-m').value = '7'; d.getElementById('zp-n').value = '40'; }
            d.getElementById('zp-pruefen').click(); await warte(); await warte();
          }
          if (!w.eval('fertig')) { setze(A); d.getElementById('zp-pruefen').click(); await warte(); await warte(); }
        }
        if (!w.eval('fertig')) { melde('Aufgabe lässt sich nicht abschliessen', A.thema); break; }
        if (/undefined|NaN/.test(d.getElementById('zp-flaeche').textContent + d.getElementById('zp-rueck').textContent)) melde('Text kaputt (Seite)', A.thema);
        if (!d.querySelector('#zp-weg .tr-ergebnis')) melde('Lösungsweg fehlt nach dem Abschluss', A.thema);
        gespielt++;
        d.getElementById('zp-weiter').click(); await warte(); await warte();
      }
      if (d.getElementById('zp-bilanz').hidden) melde('Bilanz erscheint nicht', String(mitFehlern));
      if (mitFehlern && !/Fehler/.test(d.getElementById('zp-bilanz').textContent)) melde('Bilanz ohne Fehlerzahl', '');
      d.getElementById('zp-neu').click(); await warte(); await warte();
    }
    ui = gespielt + ' Aufgaben in der Seite gespielt';
    fertigMelden();
  })().catch(e => { melde('Ausnahme beim Durchspielen', e.message); fertigMelden(); });
} catch (e) { fertigMelden(); }

function fertigMelden() {
  console.log(`Zehnerpotenztrainer: ${faelle.length} Aufgaben in python3 nachgerechnet (${Object.entries(zaehler).map(([k, v]) => k + ' ' + v).join(', ')}) · ${ui}`);
  if (!befunde.size) { console.log('alles in Ordnung'); process.exit(0); }
  for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
  process.exit(1);
}
