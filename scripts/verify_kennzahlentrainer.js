#!/usr/bin/env node
// Selbsttest des Kennzahlentrainers (werkzeuge/kennzahlentrainer.html).
//   node scripts/verify_kennzahlentrainer.js      # Pre-Flight
// 1. Kern (Block zwischen KERN:ANFANG und KERN:ENDE) in node:vm, je Thema 600 Aufgaben mit festem Startwert, dazu
//    Eigene Daten an Zufallslisten. python3 rechnet alles auf einem anderen Weg nach: Mittelwert und Median mit dem Modul
//    statistics, Quartile als Median der unteren/oberen Hälfte über Indizes, Häufigkeiten durch Zählen, Ausreisser über
//    die Grenzen. Aussagen zum Boxplot werden in den Daten nachgezählt (Anteil bis zu einem Wert, zwischen zwei Werten).
// 2. In JS: die Lösung wird angenommen (auch mit Komma oder Einheit), jeder Denkfehler-Wert wird erkannt und ist nicht die
//    Lösung, ein anderer Wert ist «falsch»; alle Formeln setzt mathjax-full; kein Text mit undefined, NaN, Dezimalkomma.
// 3. Seite in jsdom: zwei Runden durchspielen (fehlerfrei, dann mit Fehlgriffen und «Nächster Schritt»), Eigene Daten.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const nm = p => require(require.resolve(p, { paths: [wurzel] }));
const html = fs.readFileSync(path.join(wurzel, 'werkzeuge', 'kennzahlentrainer.html'), 'utf8');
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
vm.runInContext(kern + '\n;globalThis.K = { THEMEN, FEHLER, aufgabe, pruefe, zahl, kennzahlen, liesDaten };', ctx);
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
const ohneTrenner = s => s.replace(/,\\ |,\s/g, ' ').replace(/\\quad|\\,/g, '');
const textIn = (s, wo) => { kaputt(ohneTrenner(s), wo); if (texOk) for (const m of s.matchAll(/\\\(([\s\S]*?)\\\)/g)) texOk(m[1], wo); };
const istTex = z => !/\\\(/.test(z) && !/\.$/.test(z);

const faelle = [];
for (const th of Object.keys(K.THEMEN)) for (let n = 0; n < 600; n++) {
  const a = K.aufgabe([th]), wo = a.art;
  textIn(a.auftrag, wo);
  for (const s of a.schritte) {
    for (const z of s.weg) { if (istTex(z)) { kaputt(ohneTrenner(z), wo); texOk && texOk(z, wo); } else textIn(z, wo); }
    if (s.typ === 'wahl') { textIn(s.frage, wo); textIn(s.grund, wo); if (!s.optionen.some(o => o[0] === s.ok)) melde('Lösung nicht unter den Antworten', wo); continue; }
    if (!K.FEHLER[th === 'boxplot' ? 'boxplot' : s.id]) melde('Schritt ohne Eintrag in FEHLER', wo + ' ' + s.id);
    texOk && texOk(s.name, wo);
    const ein = K.zahl(s.wert, s.tol ? 1 : 2);
    for (const e of [ein, ein.replace('.', ','), ' ' + ein + ' ' + (s.einheit || '')]) if (K.pruefe(s, e).art !== 'ok') melde('Lösung abgelehnt', wo + ' ' + s.id + ' «' + e + '»');
    if (K.pruefe(s, String(s.wert + 13)).art === 'ok') melde('falscher Wert angenommen', wo);
    if (K.pruefe(s, '').art !== 'leer' || K.pruefe(s, 'abc').art !== 'leer') melde('leere Eingabe nicht erkannt', wo);
    for (const [v, t] of s.falle) {
      textIn(t, wo + ' Denkfehler');
      if (Math.abs(v - s.wert) <= (s.tol || 0) + 1e-9) melde('Denkfehler-Wert = Lösung', wo + ' ' + s.id + ' ' + v);
      if (K.pruefe(s, K.zahl(v, 2)).art !== 'falle') melde('Denkfehler nicht erkannt', wo + ' ' + s.id + ' ' + v);
    }
  }
  faelle.push({ art: a.art, thema: th, daten: a.daten, vergleich: a.vergleich, v: a.v, oben: a.oben, mit: a.mitAusreisser,
    schritte: a.schritte.map(s => ({ id: s.id, typ: s.typ, wert: s.wert, ok: s.ok, tol: s.tol || 0, pruef: s.pruef })) });
}
// Eigene Daten: Einlesen und Kennzahlen
const eigene = [];
for (let n = 0; n < 300; n++) {
  const len = 4 + Math.floor(zufall() * 40), werte = Array.from({ length: len }, () => Math.round(zufall() * 2000) / 10 - 20);
  const r = K.liesDaten(werte.join(n % 3 === 0 ? ', ' : n % 3 === 1 ? ' ' : ';'));
  if (r.fehler || r.zahlen.length !== len || r.zahlen.some((x, i) => Math.abs(x - werte[i]) > 1e-9)) { melde('Eigene Daten falsch eingelesen', werte.join(' ')); continue; }
  const k = K.kennzahlen(r.zahlen);
  eigene.push({ daten: werte, k: [k.q0, k.q1, k.q2, k.q3, k.q4, k.m] });
}
if (!K.liesDaten('1, 2, x, 4').fehler || !K.liesDaten('1 2 3').fehler || !K.liesDaten('').fehler) melde('Eigene Daten: Fehleingabe nicht erkannt', '');
// Dezimalkomma neben anderen Trennern wird nachgefragt, nicht still als zwei Werte gelesen
for (const e of ['12 7 9,5 14', '12; 7; 9,5; 14', '12, 7, 9,5, 14']) if (!K.liesDaten(e).fehler) melde('Eigene Daten: Dezimalkomma nicht erkannt', e);
if (K.liesDaten('1,2,3,4').fehler || K.liesDaten('5 5 5 5').fehler) melde('Eigene Daten: gültige Eingabe abgelehnt', '');

const py = String.raw`
import json, math, statistics as st, sys
d = json.load(sys.stdin)
F = []
def quartile(a):
    s = sorted(a); n = len(s)
    lower = [s[i] for i in range(n) if i < n // 2]
    upper = [s[i] for i in range(n) if i >= n - n // 2]
    return s[0], st.median(lower), st.median(s), st.median(upper), s[-1]
nah = lambda x, y, t=1e-9: abs(x - y) <= t
for f in d['faelle']:
    a, art, S = f['daten'], f['art'], {s['id']: s for s in f['schritte']}
    q0, q1, q2, q3, q4 = quartile(a); n = len(a); qd = q3 - q1
    if f['thema'] == 'mitte':
        if not nah(S['m']['wert'], st.mean(a)): F.append(['Mittelwert falsch', art])
        if abs(st.mean(a) * 100 - round(st.mean(a) * 100)) > 1e-6: F.append(['Mittelwert mit mehr als zwei Dezimalen', str(st.mean(a))])
        if not nah(S['med']['wert'], st.median(a)): F.append(['Median falsch', art])
    elif f['thema'] == 'quartile':
        for k, v in (('q2', q2), ('q1', q1), ('q3', q3), ('qd', qd)):
            if not nah(S[k]['wert'], v): F.append(['Quartil falsch', '%s %s: %s statt %s' % (art, k, S[k]['wert'], v)])
    elif f['thema'] == 'haeufigkeit':
        v, vg = f['v'], f['vergleich']
        h = sum(1 for x in a if (x == v if vg == 'gleich' else x >= v if vg == 'mindestens' else x <= v))
        if S['h']['wert'] != h: F.append(['absolute Häufigkeit falsch', art])
        if abs(S['p']['wert'] - h / n * 100) > 0.05 + 1e-9: F.append(['relative Häufigkeit falsch', '%s: %s statt %.3f' % (art, S['p']['wert'], h / n * 100)])
    elif f['thema'] == 'ausreisser':
        og, ug = q3 + 1.5 * qd, q1 - 1.5 * qd
        rand = q4 if f['oben'] else q0
        ist = rand > og if f['oben'] else rand < ug
        anderer = q0 < ug if f['oben'] else q4 > og
        if not nah(S['qd']['wert'], qd) or not nah(S['g']['wert'], og if f['oben'] else ug): F.append(['Grenze falsch', art])
        if ist != f['mit'] or anderer: F.append(['Ausreisser falsch beurteilt', art])
        if S['aus']['ok'] != ('ja' if ist else 'nein'): F.append(['Antwort Ausreisser falsch', art])
        if S['lage']['ok'] != ('median' if ist else 'beide'): F.append(['Antwort Lagemass falsch', art])
        if not ist and abs(st.mean(a) - q2) > 0.08 * (q4 - q0) + 1e-9: F.append(['ohne Ausreisser, aber schief', art])
        if ist and (st.mean(a) - q2 if f['oben'] else q2 - st.mean(a)) < 0.5: F.append(['Ausreisser zieht den Mittelwert nicht zu seiner Seite', art])
    elif f['thema'] == 'boxplot':
        for s in f['schritte']:
            p, wahr = s['pruef'], s['ok'] == 'wahr'
            if p is None: F.append(['Aussage ohne Prüfdaten', art]); continue
            if p[0] == 'bis':
                anteil = 100 * sum(1 for x in a if x <= p[1]) / n
                if wahr and abs(anteil - p[2]) > 15: F.append(['wahre Aussage passt nicht zu den Daten', 'bis %s: %.1f %% statt etwa %d %%' % (p[1], anteil, p[2])])
                if not wahr and abs(anteil - p[2]) < 10: F.append(['falsche Aussage stimmt in den Daten', 'bis %s: %.1f %% gegen %d %%' % (p[1], anteil, p[2])])
            elif p[0] == 'zwischen':
                anteil = 100 * sum(1 for x in a if p[1] <= x <= p[2]) / n
                if wahr and abs(anteil - 50) > 15: F.append(['wahre Aussage passt nicht zu den Daten', 'zwischen: %.1f %%' % anteil])
                if not wahr and anteil > 42: F.append(['falsche Aussage stimmt in den Daten', 'zwischen: %.1f %%' % anteil])
            elif p[0] == 'vergleich':
                # «Im längeren Teil liegen mehr Werte» muss in den Daten falsch sein, mit und ohne Grenzwerte gezählt
                c1 = sum(1 for x in a if p[1] <= x <= p[2]); c2 = sum(1 for x in a if p[3] <= x <= p[4])
                i1 = sum(1 for x in a if p[1] < x < p[2]); i2 = sum(1 for x in a if p[3] < x < p[4])
                if wahr or c1 > c2 or i1 > i2: F.append(['Vergleich der Boxteile passt nicht zu den Daten', '%d gegen %d (ohne Grenzen %d gegen %d) bei n = %d' % (c1, c2, i1, i2, n)])
                if not (p[2] - p[1] > p[4] - p[3]): F.append(['Vergleich: genannter Teil ist nicht der längere', str(p)])
            elif p[0] == 'wert':
                soll = {'R': q4 - q0, 'QD': qd, 'med': q2}[p[1]]
                if nah(p[2], soll) != wahr: F.append(['Aussage zum Wert falsch beurteilt', '%s %s (soll %s)' % (p[1], p[2], soll)])
for e in d['eigene']:
    q = quartile(e['daten']) + (st.mean(e['daten']),)
    if any(abs(x - y) > 1e-9 for x, y in zip(q, e['k'])): F.append(['Eigene Daten: Kennzahlen falsch', str(e['daten'][:6])])
json.dump(F, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify({ faelle, eigene }), encoding: 'utf8', maxBuffer: 1 << 28 });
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
        for (let schutz = 0; schutz < 30 && !w.eval('fertig'); schutz++) {
          const A = w.eval('A'), s = A.schritte[w.eval('k')];
          if (mitFehlern && aufg % 4 === 3) { d.getElementById('kz-naechster').click(); await warte(); continue; }
          if (s.typ === 'wahl') {
            const falsch = s.optionen.find(o => o[0] !== s.ok)[0];
            d.querySelector('#kz-optionen [data-v="' + (mitFehlern ? falsch : s.ok) + '"]').click();
          } else {
            d.getElementById('kz-wert').value = mitFehlern && !w.eval('fehlWert') ? String(s.wert + 13) : K.zahl(s.wert, s.tol ? 1 : 2);
            d.getElementById('kz-pruefen').click();
          }
          await warte(); await warte();
          if (/undefined|NaN/.test(d.getElementById('kz-flaeche').textContent + d.getElementById('kz-rueck').textContent)) melde('Text kaputt (Seite)', A.art);
        }
        if (!w.eval('fertig')) { melde('Aufgabe lässt sich nicht abschliessen', w.eval('A').art); break; }
        gespielt++;
        d.getElementById('kz-weiter').click(); await warte(); await warte();
      }
      if (d.getElementById('kz-bilanz').hidden) melde('Bilanz erscheint nicht', String(mitFehlern));
      if (mitFehlern && !/geklemmt/.test(d.getElementById('kz-bilanz').textContent)) melde('Bilanz ohne Fehler-Liste', '');
      d.getElementById('kz-neu').click(); await warte(); await warte();
    }
    // Eigene Daten
    d.getElementById('kz-eigen-knopf').click(); await warte();
    if (d.getElementById('kz-eigen').hidden) melde('Eigene Daten öffnen nicht', '');
    d.getElementById('kz-daten').value = '12, 7, 9.5, 14, 8, 11, 40';
    d.getElementById('kz-auswerten').click(); await warte(); await warte();
    const t = d.getElementById('kz-e-weg').textContent;
    if (!/Ausreisser/.test(t) || !d.querySelector('#kz-e-bild svg') || /NaN|undefined/.test(t)) melde('Eigene Daten: Auswertung fehlt', t.slice(0, 80));
    d.getElementById('kz-daten').value = '1, 2';
    d.getElementById('kz-auswerten').click(); await warte();
    if (!/mindestens 4/.test(d.getElementById('kz-e-rueck').textContent)) melde('Eigene Daten: Fehlermeldung fehlt', '');
    ui = gespielt + ' Aufgaben in der Seite gespielt, Eigene Daten ausgewertet';
    fertigMelden();
  })().catch(e => { melde('Ausnahme beim Durchspielen', e.message); fertigMelden(); });
} catch (e) { fertigMelden(); }

function fertigMelden() {
  console.log(`Kennzahlentrainer: ${faelle.length} Aufgaben und ${eigene.length} eigene Datenreihen in python3 nachgerechnet · ${ui}`);
  if (!befunde.size) { console.log('alles in Ordnung'); process.exit(0); }
  for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
  process.exit(1);
}
