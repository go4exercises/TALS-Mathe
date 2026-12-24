#!/usr/bin/env node
// Selbsttest der Präsentation «Gleichungen: Typ erkennen, Weg wählen» (praesentationen/gleichungen-strategie.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_gleichungen-strategie.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg (exakt mit Brüchen, wo es geht):
//   - 1 Aussageform: beide Seiten und Wahrheitswert an jeder Reglerstelle aus eigenen Definitionen; L = alle Treffer auf dem Raster.
//   - 2 Umformen: die Gleichung 2x + 3 = 9 als Paar linearer Terme, Operationen der Reihe nach angewandt; ohne Fehler bleibt x = 3,
//     mit m = 0 gibt es keine Schnittstelle; der TeX-Text der linken Seite wird zurückgelesen.
//   - 3 Wurzelgleichung √x = x − c (alle Reglerwerte): über u = √x und u² − u − c = 0 statt über das Quadrieren; u ≥ 0 echt, u < 0 Schein.
//   - 4 Dividieren und Multiplizieren (alle p): Lösungen durch Einsetzen auf dem Raster der halben Zahlen, D beachtet; L aus dem Text zurückgelesen.
//   - 5 Typ: eigener Erkenner am Klartext der Gleichung; Lösungen aus eigenen Definitionen durch Abtasten und Halbieren.
//   - 6 Strategien (alle Reglerwerte): Lösungen durch Halbieren auf monotonen Stücken; L aus dem Text zurückgerechnet (Wurzeln, Logarithmen).
//   - 7 Probe: der TeX-Text jeder eingesetzten Seite wird ausgerechnet und muss den angezeigten Wert geben; L aus eigenen Definitionen.
//   - 8 Tabelle: x = Start + i·Step exakt, Zeile des Vorzeichenwechsels, Anzeigezeilen, Einkreisen; die Lösung (Newton) liegt dazwischen.
//   - 9 Parameter (alle k): lineare Fälle mit Brüchen aus der Ausgangsgleichung, quadratisch mit der Lösungsformel; sortierte Form aus dem Text.
//   - Feste Zahlen in Aufträgen und Lösungen: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf den Themenseiten.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'gleichungen-strategie.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, linTeX, xm, pxTeX, menge, nullstellen, schnittstellen, G1, einsetzen, umformen, wurzelgl, divGl, mulGl, text4,
  TYP, B5, R6, strategie, G7, mengeL, tabelle, wechsel, tabZeile, TAB_KOPF, einkreisenVZ, naeher, F8, G8, D8, START8, param, paramText, T9 };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity|\[object/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 90));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 90));
  if (/-0(?![.\d])/.test(t.replace(/\{[^{}]*\}/g, m => m))) melde('Minus null', wo + ': ' + t.slice(0, 90));
  if (/\d\.\d{4,}/.test(t)) melde('zu viele Nachkommastellen', wo + ': ' + t.slice(0, 90));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const nz = v => (Number.isFinite(v) ? v : null);
const d = {};

// 1 Aussageform
d.g1 = K.G1.map((g, i) => ({ i, L: g.L, luecke: g.luecke, werte: bereich(-3, 6, 0.5).map(x => { const E = K.einsetzen(g, x); return { x, def: E.def, l: nz(E.l), r: nz(E.r), wahr: !!E.wahr }; }) }));
// 2 Umformen
d.umf = [];
for (const c of bereich(-6, 6, 1)) for (const m of bereich(-2, 2, 0.25)) for (const e of [0, 3]) {
  const U = K.umformen(c, m, e), tex = K.linTeX(U.la, U.lb); kaputt(tex, `Umformen c=${c} m=${m}`);
  d.umf.push({ c, m, e, ...U, tex });
}
// 3 Wurzelgleichung
d.wurzel = bereich(-1, 6, 0.25).map(c => ({ c, K: K.wurzelgl(c), xm: K.xm(c) }));
d.wurzel.forEach(w => kaputt(w.xm, 'x − c'));
// 4 Dividieren, Multiplizieren
d.term = bereich(-3, 3, 0.5).map(p => { const t0 = K.text4(0, p), t1 = K.text4(1, p); [...t0, ...t1].forEach((t, i) => kaputt(t, `Thema 4, p=${p}, Text ${i}`));
  return { p, div: K.divGl(p), mul: K.mulGl(p), t0, t1, px: K.pxTeX(p) }; });
// 5 Typ
d.typ = K.TYP;
d.b5 = K.B5.map(b => { kaputt(b.tex, 'Beispiel ' + b.txt); return { txt: b.txt, typ: b.typ, L: b.L, rest: b.L.map(x => b.l(x) - b.r(x)) }; });
// 6 Strategien
d.strat = [];
K.R6.forEach((R, v) => { for (const c of bereich(R.min, R.max, R.step)) { const G = K.strategie(v, c);
  [G.gl, ...G.text, ...G.kette.box.flatMap(b => b.t), ...G.kette.vor, ...G.kette.rueck].forEach((t, i) => kaputt(t, `Strategie ${v}, c=${c}, Text ${i}`));
  if (G.kette.box.some(b => b.t.length !== b.ab.length) || G.kette.vor.length !== G.kette.box.length - 1) melde('Kette: Zeilen und Schritte passen nicht', `v=${v} c=${c}`);
  if (R.val < R.min || R.val > R.max) melde('Startwert des Reglers ausserhalb', v);
  d.strat.push({ v, c, L: G.L, text: G.text, gl: G.gl, rest: G.L.map(x => G.l(x) - G.r(x)), kasten: G.kette.box.map(b => b.t) }); } });
// 7 Probe
d.g7 = K.G7.map((g, i) => ({ i, L: g.L, rest: g.rest || null, tex: g.tex, ml: K.mengeL(g.L), werte: bereich(-2, 6, 0.5).map(x => { const E = K.einsetzen(g, x), le = g.le(x), re = g.re(x); kaputt(le + re, 'Probe ' + i);
  return { x, l: E.l, r: E.r, wahr: E.wahr, le, re }; }) }));
// 8 Tabelle
d.tab = [];
for (const step of [1, 0.1, 0.01]) for (const start of [-5, -4, -3, -2.9, -2.87, -1, 0, 0.5, 2, 2.4, 2.44, 3]) {
  const T = K.tabelle(K.D8, start, step), i = K.wechsel(T), zeilen = T.map(q => K.tabZeile(q.x, q.y));
  zeilen.forEach(t => { if (/\.\d{7,}|e|NaN|,/.test(t)) melde('Tabellenzeile mit Gleitkommarest', t); });
  T.forEach(q => { if (String(q.x).length > 6) melde('Tabelle: x nicht sauber gerundet', q.x); });
  d.tab.push({ start, step, x: T.map(q => q.x), y: T.map(q => q.y), i, zeilen });
}
d.kreis = K.START8.map(start => { const E = K.einkreisenVZ(K.D8, start); return { start, E, nah: E.length ? K.naeher(E[E.length - 1]) : null }; });
d.kreisAuf = K.einkreisenVZ(K.D8, 0);
d.tabKopf = K.TAB_KOPF;
d.schnitt8 = K.schnittstellen(K.F8, K.G8, -5, 4);
// 9 Parameter
d.param = [];
for (const v of [0, 1, 2]) for (const k of bereich(-3, 5, 0.25)) { const P = K.param(v, k), T = K.paramText(v, k); [T.gl, T.form, T.schluss].forEach(t => kaputt(t, `Parameter ${v}, k=${k}`));
  d.param.push({ v, k, fall: P.fall, L: P.L, li: P.li || null, re: P.re || null, a: P.a ?? null, b: P.b ?? null, u: P.u ?? null, ...T }); }
K.T9.flat().forEach((t, i) => kaputt(t, 'T9 ' + i));
d.html = html;

// Anker der Rücklinks, Anzahl der Aufträge und Lösungen
{ const ts = /const TS=(\{[^\n]*\});/.exec(html), sto = /const STOFF=(\[[^\n]*\]);/.exec(html);
  if (!ts || !sto) melde('TS oder STOFF nicht gefunden', '');
  else { const TS = vm.runInNewContext('(' + ts[1] + ')'), STOFF = vm.runInNewContext(sto[1]), themen = (html.match(/^folie\(/gm) || []).length;
    if (STOFF.length !== themen) melde('STOFF hat nicht so viele Einträge wie Themen', STOFF.length + ' statt ' + themen);
    for (const name of ['AUF', 'LOE']) { const m = new RegExp('const ' + name + '=(\\[[\\s\\S]*?\\]);').exec(html), L = m ? vm.runInNewContext(m[1]) : [];
      if (L.length !== themen) melde(name + ' hat nicht so viele Einträge wie Themen', L.length + ' statt ' + themen);
      L.forEach((s, i) => kaputt(s, name + ' ' + (i + 1))); }
    STOFF.forEach(([k, anker], i) => { const datei = path.join(wurzel, TS[k][0] + '.html');
      if (!fs.existsSync(datei)) return melde('Rücklink: Themenseite fehlt', TS[k][0]);
      if (!fs.readFileSync(datei, 'utf8').includes(`id="${anker}"`)) melde('Rücklink: Anker gibt es nicht', `Thema ${i + 1}: ${TS[k][0]}.html#${anker}`); }); } }

const py = String.raw`
import json, math, re, sys
from fractions import Fraction as Fr
d = json.load(sys.stdin)
fehler = []
def F(art, info): fehler.append([art, str(info)[:150]])
def Q(v): return Fr(str(v))
def nah(a, b, tol=1e-6): return abs(a - b) <= tol * max(1, abs(b))
def gleich(A, B, tol=1e-6): return len(A) == len(B) and all(nah(a, b, tol) for a, b in zip(sorted(A), sorted(B)))
def halb(f, a, b):
    fa = f(a)
    for _ in range(200):
        m = (a + b) / 2; fm = f(m)
        if fa * fm <= 0: b = m
        else: a, fa = m, fm
    return (a + b) / 2
def abtasten(f, a, b, n=4000):   # Nullstellen mit Vorzeichenwechsel
    R = []; xs = [a + (b - a) * i / n for i in range(n + 1)]
    for p, q in zip(xs, xs[1:]):
        try: fp, fq = f(p), f(q)
        except (ValueError, ZeroDivisionError): continue
        if fp == 0: R.append(p)
        elif fp * fq < 0: R.append(halb(f, p, q))
    if f(b) == 0: R.append(b)
    return R
def liesMenge(t):   # Elemente der letzten Menge L = \{…\} bzw. L \approx \{…\} im Text als TeX-Stücke
    m = re.findall(r'L (?:=|\\approx) \\\{(.*?)\\\}(?:\\\)|$)', t)
    if not m: return None
    s = m[-1]
    return [] if s.strip() == '\\,' else [e.strip() for e in s.split(';\\ ')]
def texWert(s):   # einfacher Rechenausdruck in TeX → Zahl
    s = s.replace('\\,', '').replace('\\cdot', '*')
    s = re.sub(r'\\sqrt\[3\]\{([^{}]*)\}', r'cbrt(\1)', s)
    s = re.sub(r'\\sqrt\{([^{}]*)\}', r'math.sqrt(\1)', s)
    s = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
    s = s.replace('^2', '**2')
    cbrt = lambda v: math.copysign(abs(v) ** (1 / 3), v)
    return eval(s, {'math': math, 'cbrt': cbrt})

# 1 Aussageform
SEITEN1 = [(lambda x: 2 * x + 3, lambda x: Fr(9), []), (lambda x: x * x, lambda x: x + 6, []), (lambda x: Fr(12) / (x - 2), lambda x: Fr(4), [Fr(2)])]
for g in d['g1']:
    l, r, lu = SEITEN1[g['i']]; treffer = []
    if [Q(v) for v in g['luecke']] != lu: F('Thema 1: Definitionslücke', g['i'])
    for w in g['werte']:
        x = Q(w['x'])
        if x in lu:
            if w['def']: F('Thema 1: Lücke nicht erkannt', w)
            continue
        if not w['def'] or not nah(w['l'], float(l(x)), 1e-9) or not nah(w['r'], float(r(x)), 1e-9): F('Thema 1: Wert einer Seite falsch', w)
        if w['wahr'] != (l(x) == r(x)): F('Thema 1: Wahrheitswert falsch', w)
        if l(x) == r(x): treffer.append(x)
    if sorted(Q(v) for v in g['L']) != treffer: F('Thema 1: L stimmt nicht mit den Treffern auf dem Raster überein', '%s: %s' % (g['i'], g['L']))

# 2 Umformen: (a, b) steht für a·x + b
def liesLin(s):
    s = s.replace(' ', ''); m = re.fullmatch(r'(?:(-?\d*\.?\d*)x)?([+-]?\d+\.?\d*)?', s)
    if not m: return None
    a = m.group(1); a = Fr(0) if a is None else Fr(1) if a == '' else Fr(-1) if a == '-' else Fr(a)
    return a, Fr(m.group(2) or 0)
for u in d['umf']:
    c, m, e = Q(u['c']), Q(u['m']), Q(u['e'])
    L, R = (Fr(2), Fr(3)), (Fr(0), Fr(9))
    L, R = (L[0], L[1] + c), (R[0], R[1] + c)
    L, R = (L[0] * m, L[1] * m), (R[0] * m, R[1] * m)
    L = (L[0], L[1] - e)
    wo = 'c=%s m=%s e=%s' % (u['c'], u['m'], u['e'])
    if not nah(u['la'], float(L[0]), 1e-12) or not nah(u['lb'], float(L[1]), 1e-12) or not nah(u['rb'], float(R[1]), 1e-12): F('Thema 2: umgeformte Gleichung falsch', wo)
    if L[0] == 0:
        if u['xs'] is not None: F('Thema 2: Schnittstelle trotz m = 0', wo)
    else:
        xs = (R[1] - L[1]) / L[0]
        if u['xs'] is None or not nah(u['xs'], float(xs), 1e-12): F('Thema 2: Schnittstelle falsch', wo)
        if e == 0 and xs != 3: F('Thema 2: Äquivalenzumformung ändert die Lösung', wo)
        if e != 0 and xs == 3: F('Thema 2: einseitige Umformung lässt die Lösung stehen', wo)
    t = liesLin(u['tex'])
    if t is None or t != L: F('Thema 2: linTeX ergibt nicht die linke Seite', wo + ': ' + u['tex'])

# 3 Wurzelgleichung über u = √x: u² − u − c = 0
for w in d['wurzel']:
    c = Q(w['c']); D = 1 + 4 * c; echt, schein = [], []
    if D >= 0:
        for u in sorted(set([(1 - math.sqrt(D)) / 2, (1 + math.sqrt(D)) / 2])):
            (echt if u >= -1e-12 else schein).append(u * u)
    ie = [k['x'] for k in w['K'] if k['echt']]; isch = [k['x'] for k in w['K'] if not k['echt']]
    if not gleich(ie, echt) or not gleich(isch, schein): F('Thema 3: Kandidaten falsch', 'c=%s: echt %s statt %s, Schein %s statt %s' % (w['c'], ie, echt, isch, schein))
    for k in w['K']:
        if not nah(k['l'], math.sqrt(k['x']), 1e-9) or not nah(k['r'], k['x'] - float(c), 1e-9): F('Thema 3: Probe falsch', w['c'])
        if k['echt'] != (abs(k['l'] - k['r']) < 1e-9): F('Thema 3: echt/Schein passt nicht zur Probe', w['c'])
        if abs(k['x'] - (k['x'] - float(c)) ** 2) > 1e-9: F('Thema 3: Kandidat erfüllt die quadrierte Gleichung nicht', w['c'])
    soll = 'x' if c == 0 else 'x %s %s' % ('+' if c < 0 else '-', ('%g' % abs(float(c))))
    if w['xm'] != soll: F('Thema 3: Text x − c', w['xm'])

# 4 Dividieren, Multiplizieren: Einsetzen auf dem Raster der halben Zahlen
RASTER = [Fr(i, 2) for i in range(-8, 9)]
for t in d['term']:
    p = Q(t['p'])
    L = [x for x in RASTER if x * x == p * x]
    nach = [x for x in RASTER if x == p]
    if [Q(v) for v in t['div']['L']] != L or [Q(v) for v in t['div']['nach']] != nach or [Q(v) for v in t['div']['verloren']] != [x for x in L if x not in nach]:
        F('Thema 4: Dividieren falsch', t['p'])
    Lm = [x for x in RASTER if x != p and x * x / (x - p) == 1 / (x - p)]
    kand = [x for x in RASTER if x * x == 1]
    if [Q(v) for v in t['mul']['L']] != Lm or [Q(v) for v in t['mul']['kand']] != kand or [Q(v) for v in t['mul']['schein']] != [x for x in kand if x not in Lm]:
        F('Thema 4: Multiplizieren falsch', t['p'])
    for texte, soll in ((t['t0'], L), (t['t1'], Lm)):
        m = liesMenge(texte[2])
        if m is None or [Fr(e) for e in m] != soll: F('Thema 4: L im Text falsch', '%s: %s' % (t['p'], texte[2]))
    if ('>verloren<' in t['t0'][1]) != (len(L) > len(nach)): F('Thema 4: Text «verloren» passt nicht', t['p'])
    if ('Scheinlösung' in t['t1'][2]) != (len(kand) > len(Lm)): F('Thema 4: Text «Scheinlösung» passt nicht', t['p'])
    if float(p) != 0 and ('x = %g\\' % float(p)) not in t['t0'][1]: F('Thema 4: Text nach dem Dividieren', t['t0'][1])

# 5 Typ: eigener Erkenner am Klartext, Lösungen aus eigenen Definitionen
def typ(s):
    if re.search(r': \(.*x', s): return 0
    if '√' in s: return 1
    if 'ˣ' in s: return 2
    if 'lg' in s: return 3
    if '|' in s: return 4
    if s.endswith(') = 0') and '(' in s: return 5
    if re.fullmatch(r'x[²³⁴⁵⁶] = \d+', s): return 6
    if 'x²' in s: return 7
    return 8
SEITEN5 = {'4(x − 1) = x + 8': lambda x: 4 * (x - 1) - (x + 8), 'x² − 2x − 8 = 0': lambda x: x * x - 2 * x - 8, 'x⁴ = 16': lambda x: x ** 4 - 16,
  '√(3x + 4) = 5': lambda x: math.sqrt(3 * x + 4) - 5, '10 : (x − 1) = 2': lambda x: 10 / (x - 1) - 2, '3 · 2ˣ = 48': lambda x: 3 * 2 ** x - 48,
  'lg(x + 20) = 2': lambda x: math.log10(x + 20) - 2, '|x − 3| = 5': lambda x: abs(x - 3) - 5, 'x(x − 4)(x + 1) = 0': lambda x: x * (x - 4) * (x + 1),
  '4ˣ − 6 · 2ˣ + 8 = 0': lambda x: 4 ** x - 6 * 2 ** x + 8}
if len(d['typ']) != 9 or len(d['b5']) != len(SEITEN5): F('Thema 5: Anzahl Typen oder Beispiele', '')
if sorted(set(b['typ'] for b in d['b5'])) != list(range(9)): F('Thema 5: nicht jeder Typ hat ein Beispiel', '')
for b in d['b5']:
    if b['txt'] not in SEITEN5: F('Thema 5: Beispiel ist dem Test unbekannt', b['txt']); continue
    if typ(b['txt']) != b['typ']: F('Thema 5: Typ falsch', '%s: %s statt %s' % (b['txt'], b['typ'], typ(b['txt'])))
    f = SEITEN5[b['txt']]
    def g(x, f=f):
        try: return f(x)
        except (ValueError, ZeroDivisionError, OverflowError): return float('nan')
    soll = [x for x in abtasten(lambda x: g(x) if g(x) == g(x) else 1.0, -19.37, 120.13, 60000) if abs(g(x)) < 1e-6]
    if not gleich(b['L'], soll): F('Thema 5: Lösungen falsch', '%s: %s statt %s' % (b['txt'], b['L'], soll))
    if any(abs(v) > 1e-9 for v in b['rest']): F('Thema 5: Lösung erfüllt die Gleichung nicht', b['txt'])

# 6 Strategien
for s in d['strat']:
    v, c = s['v'], s['c']; wo = 'Strategie %s, c = %s' % (v, c)
    if v == 0: soll = [halb(lambda x: 2 * (x - 1) ** 3 - c, -5, 9)]
    elif v == 1:   # x³ − c·x: zwischen den Stellen, an denen die Steigung null wird, monoton
        f = lambda x: x ** 3 - c * x
        if c <= 0: soll = [halb(f, -5, 5)]
        else:
            k = math.sqrt(c / 3); soll = [halb(f, -6, -k), halb(f, -k, k), halb(f, k, 6)]
    else:          # 4ˣ − 6·2ˣ + c: fällt bis 2ˣ = 3, steigt danach
        f = lambda x: 4 ** x - 6 * 2 ** x + c; m = math.log2(3)
        soll = [] if c > 9 else [m] if c == 9 else ([halb(f, -60, m)] if c > 0 else []) + [halb(f, m, 6)]
    if not gleich(s['L'], soll, 1e-7): F('Thema 6: Lösungen falsch', wo + ': %s statt %s' % (s['L'], soll))
    if any(abs(r) > 1e-6 for r in s['rest']): F('Thema 6: Lösung erfüllt die Gleichung nicht', wo)
    m = liesMenge(s['text'][2])
    if m is None: F('Thema 6: keine Lösungsmenge im Text', wo + ': ' + s['text'][2]); continue
    try: werte = [texWert(e) for e in m]
    except Exception as ex: F('Thema 6: Lösungsmenge nicht lesbar', wo + ': %s' % m); continue
    if not gleich(werte, soll, 6e-3): F('Thema 6: Lösungsmenge im Text falsch', wo + ': %s statt %s' % (m, soll))
    if ('\\approx \\{' in s['text'][2]) != any(abs(a - b) > 1e-9 for a, b in zip(sorted(werte), sorted(soll))): F('Thema 6: «ungefähr» vor der Menge passt nicht', wo + ': ' + s['text'][2])
    zahl = re.search(r'\\cc\{(-?[\d.]+)\}', s['gl'])
    if not zahl or abs(float(zahl.group(1))) != abs(c): F('Thema 6: Gleichung nennt nicht den Reglerwert', wo + ': ' + s['gl'])
    if v == 2 and ('- \\cc' in s['gl']) != (c < 0): F('Thema 6: Vorzeichen in der Gleichung', wo)
    if v == 1:     # Produkt im Text hat dieselben Nullstellen
        pr = re.search(r'.*\\\((x[^=]*?) = 0\\\)\.$', s['text'][1])
        if not pr: F('Thema 6: Produkt nicht gefunden', s['text'][1])
        else:
            e = pr.group(1).replace('\\,', '*').replace('\\cdot', '*').replace(')(', ')*(').replace('^2', '**2')
            if any(abs(eval(e, {'x': x}) - (x ** 3 - c * x)) > 1e-9 for x in (-2.5, 0.5, 3)): F('Thema 6: Produkt ist nicht x³ − c·x', wo + ': ' + pr.group(1))
    if v == 0 and '= %g\\' % (c / 2) not in s['text'][1]: F('Thema 6: Zwischenschritt :2 falsch', wo)

# 7 Probe: den Text der eingesetzten Seite ausrechnen
SEITEN7 = [(lambda x: x / 2 + 1, lambda x: 7 - x), (lambda x: x * x, lambda x: x + 2), (lambda x: 2 * (x + 1), lambda x: 2 * x - 1), (lambda x: 3 * (x - 1), lambda x: 3 * x - 3)]
for g in d['g7']:
    l, r = SEITEN7[g['i']]; treffer = []
    for w in g['werte']:
        x = Q(w['x'])
        if not nah(w['l'], float(l(x)), 1e-12) or not nah(w['r'], float(r(x)), 1e-12): F('Thema 7: Wert einer Seite falsch', w)
        if not nah(texWert(w['le']), float(l(x)), 1e-9) or not nah(texWert(w['re']), float(r(x)), 1e-9): F('Thema 7: eingesetzter Term rechnet anders', '%s | %s' % (w['le'], w['re']))
        if w['wahr'] != (l(x) == r(x)): F('Thema 7: Wahrheitswert falsch', w)
        if l(x) == r(x): treffer.append(x)
    alle = all(l(Fr(n, 7)) == r(Fr(n, 7)) for n in range(-50, 51))
    if alle != (g['L'] == 'alle'): F('Thema 7: «alle» falsch', g['i'])
    if not alle and sorted(Q(v) for v in g['L']) != treffer: F('Thema 7: L falsch', g['i'])
    if g['ml'] != ('\\mathbb{R}' if alle else '\\{\\,\\}' if not treffer else '\\{%s\\}' % ';\\ '.join(str(t) for t in treffer)): F('Thema 7: Schreibweise von L', g['ml'])
    if g['rest']:   # Aussage ohne x: Differenz beider Seiten ist konstant
        a, b = [Fr(v) for v in g['rest'].split(' = ')]
        if any(l(Fr(n)) - r(Fr(n)) != a - b for n in range(-3, 4)): F('Thema 7: Aussage ohne x falsch', g['rest'])
    if not alle and not treffer and not g['rest']: F('Thema 7: Aussage ohne x fehlt', g['i'])

# 8 Tabelle: x exakt, Vorzeichenwechsel, Anzeige, Einkreisen
def dez(v): return Fr(repr(v) if not isinstance(v, int) else v)
f8 = lambda x: 2 ** float(x) - float(x) - 3
def wechsel(Y):
    for i in range(len(Y) - 1):
        if Y[i] == 0 or Y[i] * Y[i + 1] < 0: return i
    return -1
for t in d['tab']:
    X = [dez(t['start']) + i * dez(t['step']) for i in range(21)]; Y = [f8(x) for x in X]; wo = 'Start %s Step %s' % (t['start'], t['step'])
    if len(t['x']) != 21 or any(dez(a) != b for a, b in zip(t['x'], X)): F('Tabelle: x-Werte falsch', wo)
    if any(abs(a - b) > 1e-9 * max(1, abs(b)) for a, b in zip(t['y'], Y)): F('Tabelle: Funktionswerte falsch', wo)
    if wechsel(Y) != t['i']: F('Tabelle: Zeile des Vorzeichenwechsels falsch', wo + ': %s statt %s' % (t['i'], wechsel(Y)))
    for s, x, y in zip(t['zeilen'], X, Y):
        tl = s.split()
        if (abs(y) < 1000 and len(s) != len(d['tabKopf'])) or len(tl) != 2 or Fr(tl[0]) != x or abs(float(tl[1]) - y) > 5e-6 + 1e-9 or ('.' in tl[1] and len(tl[1].split('.')[-1]) > 5):
            F('Tabelle: Anzeigezeile falsch', repr(s) + ' für x = %s' % float(x))
def newton(x):
    for _ in range(80): x -= (2 ** x - x - 3) / (2 ** x * math.log(2) - 1)
    return x
wurzeln = sorted([newton(-3.0), newton(3.0)])
if not gleich(d['schnitt8'], wurzeln): F('Thema 8: Schnittstellen falsch', d['schnitt8'])
for k, w in zip(d['kreis'], wurzeln):
    E = k['E']
    if [e['step'] for e in E] != [1, 0.1, 0.01]: F('Einkreisen: nicht drei Stufen', k['start']); continue
    start = dez(k['start'])
    for e in E:
        st_ = dez(e['step']); X = [start + i * st_ for i in range(21)]; Y = [f8(x) for x in X]; i = wechsel(Y)
        if dez(e['start']) != start or i != e['i'] or dez(e['lo']) != X[i] or dez(e['hi']) != X[i + 1] or abs(e['ylo'] - Y[i]) > 1e-9 or abs(e['yhi'] - Y[i + 1]) > 1e-9: F('Einkreisen: Stufe falsch', 'Start %s Step %s' % (k['start'], e['step']))
        if not (float(X[i]) < w < float(X[i + 1])): F('Einkreisen: Lösung liegt nicht zwischen den Nachbarzeilen', 'Start %s Step %s' % (k['start'], e['step']))
        start = X[i]
    if abs(k['nah'] - w) > 0.01 or k['nah'] != min((E[-1]['lo'], E[-1]['hi']), key=lambda q: abs(f8(q))): F('Einkreisen: Näherung falsch', k['nah'])

# 9 Parameter
for p in d['param']:
    k = Q(p['k']); v = p['v']; wo = 'Beispiel %s, k = %s' % (v, p['k'])
    if v < 2:
        li, re_ = ((k, Fr(-2)), (Fr(1), k)) if v == 0 else ((k, Fr(3)), (Fr(1), 3 * k))
        if [Q(q) for q in p['li']] != list(li) or [Q(q) for q in p['re']] != list(re_): F('Thema 9: Geraden falsch', wo)
        a, b = li[0] - re_[0], re_[1] - li[1]
        fall = 'eine' if a != 0 else 'keine' if b != 0 else 'alle'
        if p['fall'] != fall or Q(p['a']) != a or Q(p['b']) != b: F('Thema 9: Fall oder sortierte Form falsch', wo)
        if fall == 'eine' and (len(p['L']) != 1 or not nah(p['L'][0], float(b / a), 1e-12)): F('Thema 9: Lösung falsch', wo)
        if fall == 'keine' and p['L'] != []: F('Thema 9: L sollte leer sein', wo)
        if fall == 'alle' and p['L'] != 'alle': F('Thema 9: L sollte R sein', wo)
        m = re.fullmatch(r'\(?(-?[\d.]+)\)? \\cdot x = (-?[\d.]+)', p['form'])
        if not m or Fr(m.group(1)) != a or Fr(m.group(2)) != b: F('Thema 9: sortierte Form im Text falsch', wo + ': ' + p['form'])
        if fall == 'eine':
            mm = liesMenge(p['schluss'])
            if mm is None or abs(float(mm[0]) - float(b / a)) > 5.1e-3 or ('L \\approx' in p['schluss']) != (float(mm[0]) != float(b / a)): F('Thema 9: Lösungsmenge im Text falsch', wo + ': ' + p['schluss'])
        elif ('\\{\\,\\}' in p['schluss']) != (fall == 'keine') or ('\\mathbb{R}' in p['schluss']) != (fall == 'alle'): F('Thema 9: Schluss passt nicht zum Fall', wo)
    else:
        D = 4 + 4 * k   # Lösungsformel für x² − 2x − k = 0
        soll = [] if D < 0 else [1.0] if D == 0 else [(2 - math.sqrt(D)) / 2, (2 + math.sqrt(D)) / 2]
        if not gleich(p['L'], soll, 1e-12) or p['fall'] != ['keine', 'eine', 'zwei'][len(soll)]: F('Thema 9: quadratisch falsch', wo)
        if any(abs(x * x - 2 * x - float(k)) > 1e-9 for x in p['L']): F('Thema 9: Lösung erfüllt die Gleichung nicht', wo)
        if p['form'] != '(x - 1)^2 = %g' % float(k + 1): F('Thema 9: ergänzte Form im Text falsch', wo + ': ' + p['form'])
        mm = liesMenge(p['schluss'])
        if mm is None or not gleich([float(e) for e in mm], soll, 5.1e-3): F('Thema 9: Lösungsmenge im Text falsch', wo + ': ' + p['schluss'])
    zahl = re.search(r'\\cc\{\(?(-?[\d.]+)\)?\}', p['gl'])
    if not zahl or Fr(zahl.group(1)) != k: F('Thema 9: Gleichung nennt nicht den Parameterwert', wo + ': ' + p['gl'])

# Feste Zahlen in Aufträgen und Lösungen: nachrechnen, dann den Wortlaut in der Seite suchen
h = d['html']
def steht(text, wozu):
    if text not in h: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
def ganz(f, a=-30, b=30): return [x for x in range(a, b + 1) if f(Fr(x)) == 0]
def M(L): return '\\\\{%s\\\\}' % ';\\\\ '.join(str(x) for x in L)
l1 = ganz(lambda x: x * x - x - 6)
steht('Also \\\\(L = %s\\\\). Bei \\\\(x = -3\\\\) steht links \\\\(%d\\\\), rechts \\\\(%d\\\\)' % (M(l1), (-3) ** 2, -3 + 6), 'Lösung 1')
steht('\\\\(x = %d\\\\): \\\\(%d = %d\\\\). \\\\(x = %d\\\\): \\\\(%d = %d\\\\).' % (l1[0], l1[0] ** 2, l1[0] + 6, l1[1], l1[1] ** 2, l1[1] + 6), 'Lösung 1')
steht('Löse \\\\(4x - 5 = 7\\\\)', 'Auftrag 2')
steht('Beidseitig \\\\(+5\\\\): \\\\(4x = %d\\\\)' % (7 + 5), 'Lösung 2'); steht('Beidseitig \\\\(:4\\\\): \\\\(x = %d\\\\)' % ((7 + 5) // 4), 'Lösung 2')
if ganz(lambda x: 4 * x - 5 - 7) != [3]: F('Lösung 2', '')
steht('Löse \\\\(\\\\sqrt{x} = x - 6\\\\)', 'Auftrag 3')
k3 = ganz(lambda x: x * x - 13 * x + 36)
if any(x - (x - 6) ** 2 != -(x * x - 13 * x + 36) for x in range(-5, 6)): F('Lösung 3: quadrierte Gleichung', '')
echt3 = [x for x in k3 if math.isqrt(x) ** 2 == x and math.isqrt(x) == x - 6]
steht('\\\\(x^2 - 13x + 36 = 0\\\\) mit \\\\(x = %d\\\\) oder \\\\(x = %d\\\\)' % tuple(k3), 'Lösung 3')
steht('\\\\(\\\\sqrt{%d} = %d\\\\), aber \\\\(%d - 6 = %d\\\\): Scheinlösung. \\\\(\\\\sqrt{%d} = %d = %d - 6\\\\). \\\\(L = %s\\\\)' % (k3[0], math.isqrt(k3[0]), k3[0], k3[0] - 6, k3[1], math.isqrt(k3[1]), k3[1], M(echt3)), 'Lösung 3')
l4 = ganz(lambda x: x * x - 3 * x); l4b = [x for x in ganz(lambda x: x * x - 4) if x != 2]
steht('\\\\(x\\\\,(x - 3) = 0\\\\), \\\\(L = %s\\\\)' % M(l4), 'Lösung 4'); steht('aber \\\\(2 \\\\notin D\\\\). \\\\(L = %s\\\\)' % M(l4b), 'Lösung 4')
steht('\\\\dfrac{x^2}{x - 2} = \\\\dfrac{4}{x - 2}', 'Auftrag 4')
l6a = ganz(lambda x: 3 * (x + 2) ** 2 - 75); l6b = ganz(lambda x: x ** 3 - 16 * x); l6c = ganz(lambda x: x ** 4 - 10 * x * x + 9)
steht('\\\\((x + 2)^2 = %d\\\\), \\\\(x + 2 = \\\\pm %d\\\\), \\\\(L = %s\\\\)' % (75 // 3, math.isqrt(75 // 3), M(l6a)), 'Lösung 6')
steht('\\\\(x\\\\,(x - 4)(x + 4) = 0\\\\), \\\\(L = %s\\\\)' % M(l6b), 'Lösung 6')
u6 = ganz(lambda u: u * u - 10 * u + 9)
steht('\\\\(u = %d\\\\) oder \\\\(u = %d\\\\), \\\\(L = %s\\\\)' % (u6[0], u6[1], M(l6c)), 'Lösung 6')
steht('\\\\(3\\\\,(x + 2)^2 = 75\\\\), \\\\(\\\\ x^3 = 16x\\\\) und \\\\(\\\\ x^4 - 10x^2 + 9 = 0\\\\)', 'Auftrag 6')
steht('\\\\(4x - 4 = 4x + 2\\\\) führt auf \\\\(%d = %d\\\\)' % (-4, 2), 'Lösung 7'); steht('\\\\(6x - 2 = 6x - 2\\\\)', 'Lösung 7')
if any(4 * (x - 1) != 4 * x - 4 or 2 * (3 * x - 1) != 6 * x - 2 for x in range(-3, 4)): F('Lösung 7: ausmultipliziert', '')
ka = d['kreisAuf']
steht('Step \\\\(1\\\\): Wechsel zwischen \\\\(%g\\\\) und \\\\(%g\\\\). Start \\\\(%g\\\\), Step \\\\(0.1\\\\): zwischen \\\\(%g\\\\) und \\\\(%g\\\\). Start \\\\(%g\\\\), Step \\\\(0.01\\\\): zwischen \\\\(%g\\\\) und \\\\(%g\\\\). Also \\\\(x \\\\approx %.2f\\\\)'
      % (ka[0]['lo'], ka[0]['hi'], ka[1]['start'], ka[1]['lo'], ka[1]['hi'], ka[2]['start'], ka[2]['lo'], ka[2]['hi'], wurzeln[1]), 'Lösung 8')
steht('Beginne mit Start \\\\(%g\\\\), Step \\\\(1\\\\)' % ka[0]['start'], 'Auftrag 8')
# Lösung 9: k·x + 4 = 2x + k
for kk in (Fr(-3), Fr(0), Fr(5), Fr(7, 2)):
    x = (kk - 4) / (kk - 2)
    if kk * x + 4 != 2 * x + kk: F('Lösung 9: Formel falsch', kk)
steht('\\\\((k - 2)\\\\,x = k - 4\\\\). Für \\\\(k = 2\\\\) steht da \\\\(0 \\\\cdot x = %d\\\\)' % (2 - 4), 'Lösung 9')
steht('\\\\(x = \\\\dfrac{k - 4}{k - 2}\\\\)', 'Lösung 9'); steht('\\\\(kx + 4 = 2x + k\\\\)', 'Auftrag 9')
# Feste Texte auf den Folien
steht('\\\\(y = 2x + 3\\\\), <b class="cb">rechts</b> \\\\(y = 9\\\\)', 'Folie 2')
steht('Für \\\\(c = 2\\\\) schneiden sich die Graphen <b>einmal</b>', 'Folie 3')
steht('\\\\(L = \\\\{4\\\\}\\\\) oder \\\\(L = \\\\{-1;\\\\ 2\\\\}\\\\)', 'Folie 7')
steht('\\\\(2^x = x + 3\\\\)', 'Folie 8')
# T9: Formeln der Fallunterscheidung an Zahlen
for kk in (Fr(-2), Fr(0), Fr(3), Fr(9, 4)):
    x = (kk + 2) / (kk - 1)
    if kk * x - 2 != x + kk: F('Folie 9: Formel A falsch', kk)
    if kk * 3 + 3 != 3 + 3 * kk: F('Folie 9: Lösung B falsch', kk)
steht('\\\\(x = \\\\frac{k + 2}{k - 1}\\\\)', 'Folie 9'); steht('\\\\(0 \\\\cdot x = 3\\\\)', 'Folie 9'); steht('\\\\((k - 1)\\\\,x = 3\\\\,(k - 1)\\\\)', 'Folie 9')
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Gleichungen (Strategie): ${d.g1.reduce((s, g) => s + g.werte.length, 0)} Einsetzungen, ${d.umf.length} Umformungen, ${d.wurzel.length} Wurzelgleichungen, ${d.term.length * 2} Termumformungen, ` +
  `${d.b5.length} Typen-Beispiele, ${d.strat.length} Strategie-Gleichungen, ${d.g7.reduce((s, g) => s + g.werte.length, 0)} Proben, ${d.tab.length} Wertetabellen, ${d.param.length} Parameterwerte · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
