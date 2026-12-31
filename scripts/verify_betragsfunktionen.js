#!/usr/bin/env node
// Selbsttest der Präsentation Betragsfunktionen (praesentationen/betragsfunktionen.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_betragsfunktionen.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg (exakt mit Brüchen):
//   - Das V a·|x − u| + v (alle Reglerwerte von Folie 4): Betrag als max(t, −t); der TeX-Text von vTeX wird zurückgelesen;
//     Nullstellen durch Lösen der beiden Geradengleichungen mit Probe der Seite; die Äste (vStueck) an Stützstellen.
//   - Betrag eines linearen Terms (Beispiele von Folie 5 und ein Gitter): Fallgrenze und Fälle aus dem TeX-Text zurückgelesen,
//     an Stützstellen muss genau ein Fall gelten und den Betrag liefern.
//   - Umklappen (Folie 6): Knickstellen durch Abtasten und Halbieren der Vorzeichenwechsel, Scheitel aus Symmetrie und
//     Extremwert, der Text (negativ wo, Scheitel landet wo) gegen die Vorzeichen in den Intervallmitten.
//   - Betragsgleichung |x − m| = r (alle Reglerwerte von Folie 7): Absuchen eines Viertelgitters, Probe durch Einsetzen.
//   - Waagrechte am W, |x² − 4| = c (alle Reglerwerte von Folie 8): Anzahl aus Vorzeichenwechseln und Berührstellen,
//     Probe durch Einsetzen, Lösungsmenge mit Wurzeln aus dem Text zurückgerechnet.
//   - Betragsungleichung (alle Reglerwerte und alle vier Zeichen von Folie 9): Zugehörigkeit jeder Gitterzahl direkt aus der
//     Ungleichung, verglichen mit den Intervallen der Zeichnung und mit der zurückgelesenen Mengenschreibweise.
//   - Toleranz (alle Reglerwerte von Folie 10): mit exakten Dezimalbrüchen.
//   - Summe zweier Beträge (alle Reglerwerte von Folie 11): Boden, Äste und die verzweigte Vorschrift an Stützstellen.
//   - Feste Zahlen in Aufträgen, Lösungen und Schritten: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf den Themenseiten.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'betragsfunktionen.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { kl, ease, z, zk, klam, rund, gz, horner, polyTeX, menge, diffTeX, faelleTeX, vf, vTeX, vNull, vStueck, B5, stueck,
  stueckTeX, U6, knicke, scheitel, klapp, klappText, bgl, ANZ, bglText, K8, wgl, wText, REL, ungl, unglTeX, unglText, SOLL, tol, tolText,
  wanne, wanneStueck, wanneTeX };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity|-0(?![.\d])/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const unendl = I => I.map(q => ({ ...q, a: q.a === -Infinity ? '-inf' : q.a, b: q.b === Infinity ? 'inf' : q.b }));   // JSON kennt kein Infinity
const PROBE = [-7.25, -3, -0.5, 0, 1.75, 2, 6.5];
const d = {};

// 1 bis 3 Zahlen und Differenzen als Text
d.zahl = bereich(-7, 7, 0.25).map(x => ({ x, z: K.z(x), zk: K.zk(x), klam: K.klam(K.z(x)), diff: K.diffTeX(x), gz: K.gz(x / 3) }));
d.zahl.forEach(o => kaputt(o.z + o.zk + o.klam + o.diff + o.gz, 'Zahl ' + o.x));
// 4 Das V: alle Reglerwerte
d.v = [];
for (const a of bereich(-3, 3, 0.5)) for (const u of bereich(-4, 4, 1)) for (const v of bereich(-3, 3, 1)) {
  const o = { a, u, v, tex: K.vTeX(a, u, v), bunt: K.vTeX(a, u, v, { a: 'ca', u: 'cb', v: 'ch' }), nul: K.vNull(a, u, v), st: K.vStueck(a, u, v), wert: PROBE.map(x => K.vf(a, u, v, x)) };
  kaputt(o.tex + o.bunt, 'V ' + [a, u, v]);
  if (o.nul && o.nul.some(x => !Number.isFinite(x) || Object.is(x, -0))) melde('V: Nullstelle keine Zahl', [a, u, v] + '');
  d.v.push(o);
}
// 5 Betrag eines linearen Terms: die vier Beispiele und ein Gitter
d.b5 = K.B5.map(B => ({ m: B.m, q: B.q, t: B.t, tt: B.tt, S: K.stueck(B.m, B.q), tex: K.stueckTeX(B.m, B.q, B.tt), tex0: K.stueckTeX(B.m, B.q) }));
for (const m of [-3, -2, -1, -0.5, 0.5, 1, 2, 4]) for (const q of bereich(-6, 6, 1)) d.b5.push({ m, q, S: K.stueck(m, q), tex: K.stueckTeX(m, q), tex0: K.stueckTeX(m, q) });
d.b5.forEach(o => kaputt(o.tex + o.tex0, 'Fälle ' + [o.m, o.q]));
// 6 Umklappen: die drei Beispiele und weitere
d.u6 = [...K.U6, [-1, 0, 4], [1, -2, -3], [2, 4], [-1, 3], [1, 2, 1], [-1, 0, -2], [0.5, 1, -4]].map(c => {
  const o = { c, kn: K.knicke(c), text: K.klappText(c), tex: K.polyTeX(c) };
  if (c.length === 3) o.sch = K.scheitel(c);
  kaputt(o.text + o.tex, 'Umklappen ' + c);
  return o; });
d.u6n = K.U6.length;
d.klapp = []; for (const y of [-4, -1.5, 0, 2.5]) for (const t of [0, 0.25, 0.5, 1]) d.klapp.push({ y, t, w: K.klapp(y, t) });
// 7 Betragsgleichung: alle Reglerwerte
d.bgl = [];
for (const m of bereich(-3, 3, 0.5)) for (const r of bereich(-1, 5, 0.5)) {
  const T = K.bglText(m, r), o = { m, r, x: K.bgl(m, r), anz: T.anz, L: T.L, zeilen: T.zeilen };
  kaputt(o.anz + o.L + o.zeilen.join(' '), 'Betragsgleichung ' + [m, r]);
  d.bgl.push(o);
}
// 8 Waagrechte am W: alle Reglerwerte
d.k8 = K.K8;
d.w = bereich(-1, 7, 0.5).map(c => { const T = K.wText(K.K8, c), o = { c, x: K.wgl(K.K8, c).x, n: T.n, anz: T.anz, L: T.L, zeilen: T.zeilen, xt: T.x };
  kaputt(o.anz + o.L + o.zeilen.join(' '), 'Waagrechte ' + c); return o; });
// 9 Betragsungleichung: alle Reglerwerte, alle vier Zeichen
d.ungl = [];
for (const m of bereich(-3, 3, 0.5)) for (const r of bereich(-1, 5, 0.5)) for (const rel of [0, 1, 2, 3]) {
  const T = K.unglText(m, r, rel), o = { m, r, rel, I: unendl(K.ungl(m, r, rel)), L: T.L, t: T.t, kopf: T.kopf };
  kaputt(o.L + o.t + o.kopf, 'Ungleichung ' + [m, r, rel]);
  d.ungl.push(o);
}
// 10 Toleranz: alle Reglerwerte; die Zahlen gehen als Text an python3 (exakte Dezimalbrüche)
d.soll = K.SOLL; d.tol = [];
for (const t of bereich(0.1, 0.5, 0.05)) for (const x of bereich(39.3, 40.7, 0.05)) {
  const T = K.tol(K.SOLL, t, x), X = K.tolText(K.SOLL, t, x), o = { t: String(t), x: String(x), T, ungl: X.ungl, band: X.band, probe: X.probe, ok: X.ok };
  kaputt(o.ungl + o.band + o.probe, 'Toleranz ' + [t, x]);
  d.tol.push(o);
}
// 11 Summe zweier Beträge: alle Reglerwerte
d.wanne = [];
for (const a of bereich(-5, 5, 0.5)) for (const b of bereich(-5, 5, 0.5)) {
  const o = { a, b, S: K.wanneStueck(a, b), tex: K.wanneTeX(a, b), wert: PROBE.map(x => K.wanne(a, b, x)) };
  kaputt(o.tex, 'Wanne ' + [a, b]);
  d.wanne.push(o);
}
d.probe = PROBE;
d.html = html;

// Anker der Rücklinks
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
def Q(x): return x if isinstance(x, Fr) else Fr(str(x))
def betrag(t): return max(t, -t)          # der Betrag ohne abs: die grössere von Zahl und Gegenzahl
def nah(p, q, e=1e-9): return abs(float(p) - float(q)) < e
PROBE = [Q(x) for x in d['probe']]
GITTER = [Fr(i, 4) for i in range(-48, 49)]
NUM = r'-?\d+(?:\.\d+)?'

def linear(s):
    # «-2x + 6», «4 - 2x», «0.5x + 1», «-x - 4», «5» → (Steigung, Achsenabschnitt)
    t = s.replace(' ', ''); m = q = Fr(0); pos = 0
    for g in re.finditer(r'([+-]?)(\d+(?:\.\d+)?)?(x)?', t):
        if g.group(0) == '': continue
        if g.start() != pos: return None
        pos = g.end()
        if g.group(2) is None and g.group(3) is None: return None
        w = Fr(g.group(2)) if g.group(2) else Fr(1)
        if g.group(1) == '-': w = -w
        if g.group(3): m += w
        else: q += w
    return (m, q) if pos == len(t) else None

def faelle(tex):
    # \begin{cases} Term & \text{für } Bedingung \\ … \end{cases} → [(Term, Bedingung als Funktion von x)]
    g = re.fullmatch(r'\\begin\{cases\} (.*) \\end\{cases\}', tex)
    if not g: return None
    out = []
    for zeile in g.group(1).split(' \\\\ '):
        h = re.fullmatch(r'(.*) & \\text\{für \} (.*)', zeile)
        if not h: return None
        term, bed = linear(h.group(1)), h.group(2)
        k = re.fullmatch(r'x \\(lt|leq|gt|geq) (' + NUM + ')', bed)
        k2 = re.fullmatch(r'(' + NUM + r') \\leq x \\leq (' + NUM + ')', bed)
        if term is None or not (k or k2): return None
        if k:
            g0 = Fr(k.group(2)); art = k.group(1)
            f = {'lt': lambda x, g0=g0: x < g0, 'leq': lambda x, g0=g0: x <= g0, 'gt': lambda x, g0=g0: x > g0, 'geq': lambda x, g0=g0: x >= g0}[art]
        else:
            lo, hi = Fr(k2.group(1)), Fr(k2.group(2)); f = lambda x, lo=lo, hi=hi: lo <= x <= hi
        out.append((term, f))
    return out
def faellewert(Z, x):
    w = [t[0] * x + t[1] for t, f in Z if f(x)]
    return w[0] if len(w) == 1 else None

# 1 bis 3 Zahlen als Text
for o in d['zahl']:
    x = Q(o['x'])
    if Fr(o['z']) != x or o['zk'] != o['z'].replace('-', '−'): F('Zahl als Text', o)
    if o['klam'] != (('(%s)' % o['z']) if x < 0 else o['z']): F('negative Zahl ohne Klammer', o)
    g = re.fullmatch(r'x(?: ([+-]) (' + NUM + '))?', o['diff'])
    if not g or (Fr(0) if g.group(1) is None else (Fr(g.group(2)) if g.group(1) == '-' else -Fr(g.group(2)))) != x: F('x − m als Text', o)
    g = re.fullmatch(r'(= |\\approx )(' + NUM + ')', o['gz']); w = x / 3
    if not g or abs(Fr(g.group(2)) - w) > Fr(1, 200) or (g.group(1) == '= ') != (w * 100 == int(w * 100)): F('gerundete Zahl', o)

# 4 Das V
def vlesen(tex):
    if re.fullmatch(NUM, tex): return (Fr(0), Fr(0), Fr(tex))
    g = re.fullmatch(r'(-|(' + NUM + r')\\,)?\|x(?: ([+-]) (\d+(?:\.\d+)?))?\|(?: ([+-]) (\d+(?:\.\d+)?))?', tex)
    if not g: return None
    a = Fr(1) if g.group(1) is None else Fr(-1) if g.group(1) == '-' else Fr(g.group(2))
    u = Fr(0) if g.group(3) is None else (Fr(g.group(4)) if g.group(3) == '-' else -Fr(g.group(4)))
    v = Fr(0) if g.group(5) is None else (Fr(g.group(6)) if g.group(5) == '+' else -Fr(g.group(6)))
    return (a, u, v)
for o in d['v']:
    a, u, v = Q(o['a']), Q(o['u']), Q(o['v']); wo = 'a=%s u=%s v=%s' % (a, u, v)
    f = lambda x: a * betrag(x - u) + v
    if any(not nah(w, f(x)) for w, x in zip(o['wert'], PROBE)): F('V: Funktionswert', wo)
    L = vlesen(o['tex'])
    if L is None or any(L[0] * betrag(x - L[1]) + L[2] != f(x) for x in PROBE): F('V: Term als Text', wo + ' ' + o['tex'])
    ohne = re.sub(r'\\c[abh]\{([^}]*)\}', r'\1', o['bunt'])
    if ohne != o['tex']: F('V: farbiger Term weicht ab', wo + ' ' + o['bunt'])
    # Nullstellen: rechts a(x − u) + v = 0, links −a(x − u) + v = 0, je mit Probe der Seite
    if a == 0: soll = None if v == 0 else []
    else:
        s = set()
        xr = u - v / a
        if xr >= u: s.add(xr)
        xl = u + v / a
        if xl < u: s.add(xl)
        soll = sorted(s)
    ist = o['nul']
    if (soll is None) != (ist is None) or (soll is not None and (len(soll) != len(ist) or any(not nah(p, q) for p, q in zip(soll, sorted(ist))))): F('V: Nullstellen', wo + ' %s' % ist)
    st = o['st']
    for x in PROBE:
        g = st['re'] if x >= Q(st['g']) else st['li']
        if not nah(Q(g[0]) * x + Q(g[1]), f(x)): F('V: Ast als Gerade', wo); break

# 5 Betrag eines linearen Terms
for o in d['b5']:
    m, q = Q(o['m']), Q(o['q']); wo = 'm=%s q=%s' % (m, q)
    g0 = -q / m
    if not nah(o['S']['g'], g0): F('Fallgrenze', wo)
    if m * g0 + q != 0: F('Fallgrenze ist keine Nullstelle des Arguments', wo)
    stellen = PROBE + [g0, g0 - Fr(1, 8), g0 + Fr(1, 8)]
    for name in ('tex', 'tex0'):
        Z = faelle(o[name])
        if Z is None or len(Z) != 2: F('Fälle nicht lesbar', wo + ' ' + o[name]); continue
        for x in stellen:
            if faellewert(Z, x) != betrag(m * x + q): F('Fälle: falscher Wert oder Lücke', wo + ' x=%s %s' % (x, o[name])); break
        # erster Fall = Argument selbst (Betragsstriche fallen weg), zweiter = Gegenterm
        if Z[0][0] != (m, q) or Z[1][0] != (-m, -q): F('Fälle: Reihenfolge', wo)
    if 'tt' in o:
        if linear(o['tt']) != (m, q): F('Beispiel 5: TeX passt nicht zu m, q', wo + ' ' + o['tt'])
        if o['t'].replace('−', '-').strip('|').replace(' ', '') != o['tt'].replace(' ', ''): F('Beispiel 5: Knopf und TeX verschieden', o['t'])
    for seite, c in (('pos', o['S']['pos']['c']), ('neg', o['S']['neg']['c'])):
        for x in stellen:
            arg = m * x + q
            if (arg > 0 and seite == 'pos' or arg < 0 and seite == 'neg') and Q(c[0]) * x + Q(c[1]) != betrag(arg): F('stueck: Term der Seite', wo); break

# 6 Umklappen
def wert(c, x):
    s = Fr(0)
    for k in c: s = s * x + Q(k)
    return s
for nr, o in enumerate(d['u6']):
    c = o['c']; wo = str(c)
    # Vorzeichenwechsel durch Abtasten und Halbieren
    xs = [Fr(i, 16) - Fr(1, 32) for i in range(-320, 321)]; W = []
    for p, q in zip(xs, xs[1:]):
        if wert(c, p) * wert(c, q) < 0:
            lo, hi = p, q
            for _ in range(50):
                mi = (lo + hi) / 2
                if wert(c, lo) * wert(c, mi) <= 0: hi = mi
                else: lo = mi
            W.append(float(lo))
    if len(W) != len(o['kn']) or any(abs(p - q) > 1e-7 for p, q in zip(W, o['kn'])): F('Umklappen: Knickstellen', wo + ' %s statt %s' % (o['kn'], W))
    if 'sch' in o:
        sx, sy = Q(o['sch'][0]), Q(o['sch'][1]); h = Fr(3, 7)
        if wert(c, sx) != sy or wert(c, sx + h) != wert(c, sx - h) or (wert(c, sx + h) > sy) != (Q(c[0]) > 0): F('Umklappen: Scheitel', wo)
    t = o['text']; mitten = [Fr(i, 8) + Fr(1, 16) for i in range(-80, 80)]
    g1 = re.search(r'negativ für \\\((' + NUM + r') \\lt x \\lt (' + NUM + r')\\\)', t)
    g2 = re.search(r'negativ für \\\(x \\(lt|gt) (' + NUM + r')\\\): Dieser', t)
    g3 = re.search(r'negativ für \\\(x \\lt (' + NUM + r')\\\) und für \\\(x \\gt (' + NUM + r')\\\)', t)
    if g1: neg = lambda x: Fr(g1.group(1)) < x < Fr(g1.group(2))
    elif g2: neg = (lambda x: x < Fr(g2.group(2))) if g2.group(1) == 'lt' else (lambda x: x > Fr(g2.group(2)))
    elif g3: neg = lambda x: x < Fr(g3.group(1)) or x > Fr(g3.group(2))
    elif 'nirgends negativ' in t: neg = lambda x: False
    elif 'überall negativ' in t: neg = lambda x: True
    else: neg = None
    if neg is None: F('Umklappen: Text nicht lesbar', wo + ' ' + t)
    elif any((wert(c, x) < 0) != neg(x) for x in mitten): F('Umklappen: Text nennt den falschen Bereich', wo + ' ' + t)
    g = re.search(r'Scheitel \\\(\((' + NUM + r') \\mid (' + NUM + r')\)\\\) landet bei \\\(\((' + NUM + r') \\mid (' + NUM + r')\)\\\)', t)
    if g1 and (not g or (Fr(g.group(1)), Fr(g.group(2))) != (Q(o['sch'][0]), Q(o['sch'][1])) or Fr(g.group(3)) != Fr(g.group(1)) or Fr(g.group(4)) != betrag(wert(c, Fr(g.group(1))))): F('Umklappen: Scheitel im Text', wo + ' ' + t)
if d['u6n'] != 3 or [o['c'] for o in d['u6'][:3]] != [[1, -2], [1, 0, -4], [1, 0, 1]]: F('Umklappen: andere Beispiele als geprüft', '')
for o in d['klapp']:
    y, t = Q(o['y']), Q(o['t'])
    if not nah(o['w'], (1 - t) * y + t * betrag(y)): F('Umklappen: Zwischenbild', o)

# 7 Betragsgleichung
WORT = ['keine Lösung', 'eine Lösung', 'zwei Lösungen', 'drei Lösungen', 'vier Lösungen']
def mengelesen(t):
    if t == r'\{\,\}': return []
    g = re.fullmatch(r'\\\{(.*)\\\}', t)
    return None if not g else g.group(1).split(r';\ ')
for o in d['bgl']:
    m, r = Q(o['m']), Q(o['r']); wo = 'm=%s r=%s' % (m, r)
    soll = [x for x in GITTER if betrag(x - m) == r]
    if [Q(x) for x in o['x']] != soll: F('Betragsgleichung: Lösungen', wo + ' %s' % o['x'])
    if o['anz'] != WORT[len(soll)]: F('Betragsgleichung: Anzahl im Text', wo + ' ' + o['anz'])
    L = mengelesen(o['L'])
    if L is None or [Fr(x) for x in L] != soll: F('Betragsgleichung: Lösungsmenge im Text', wo + ' ' + o['L'])
    also = sorted(Fr(x) for z in o['zeilen'] for x in re.findall(r'also \\\(x = (' + NUM + r')\\\)', z))
    if also != soll: F('Betragsgleichung: Rechenweg', wo + ' %s' % o['zeilen'])
    for z in o['zeilen']:
        g = re.search(r'\\\((x(?: [+-] ' + NUM + r')?) = (' + NUM + r')\\\), also \\\(x = (' + NUM + r')\\\)', z)
        if g:
            lin = linear(g.group(1))
            if lin[0] * Fr(g.group(3)) + lin[1] != Fr(g.group(2)) or betrag(Fr(g.group(2))) != r: F('Betragsgleichung: Fallzeile stimmt nicht', wo + ' ' + z)

# 8 Waagrechte am W
k8 = Q(d['k8'])
if k8 != 4: F('Folie 8: anderes W als geprüft', k8)
def g8(x, c): return abs(x * x - float(k8)) - c
for o in d['w']:
    c = Q(o['c']); cf = float(c); wo = 'c=%s' % c
    # Anzahl: Vorzeichenwechsel beim Abtasten, dazu Berührstellen (x = 0 bei c = k, die Knicke bei c = 0)
    xs = [i / 1000 + 0.00037 for i in range(-6000, 6000)]
    n = sum(1 for p, q in zip(xs, xs[1:]) if g8(p, cf) * g8(q, cf) < 0)
    if c == 0: n = 2
    if c == k8: n += 1
    if n != len(o['x']) or n != o['n'] or o['anz'] != WORT[n]: F('Waagrechte: Anzahl Lösungen', wo + ' %s, gezählt %d' % (o['x'], n))
    if any(abs(g8(x, cf)) > 1e-9 for x in o['x']) or sorted(o['x']) != o['x'] or len(set(round(x, 9) for x in o['x'])) != len(o['x']) or o['x'] != o['xt']: F('Waagrechte: Probe', wo + ' %s' % o['x'])
    L = mengelesen(o['L']); zahlen = None
    if L is not None:
        zahlen = []
        for e in L:
            g = re.fullmatch(r'(-?)(?:\\sqrt\{(' + NUM + r')\}|(\d+(?:\.\d+)?))', e)
            if not g: zahlen = None; break
            w = math.sqrt(float(g.group(2))) if g.group(2) else float(g.group(3))
            if g.group(2) and math.sqrt(float(g.group(2))) == int(math.sqrt(float(g.group(2)))): zahlen = None; break      # Wurzel, die aufgeht, gehört ausgerechnet
            zahlen.append(-w if g.group(1) else w)
    if zahlen is None or len(zahlen) != len(o['x']) or any(abs(p - q) > 1e-9 for p, q in zip(zahlen, o['x'])): F('Waagrechte: Lösungsmenge im Text', wo + ' ' + o['L'])
    for zl in o['zeilen']:
        g = re.match(r'\\\(x\^2 - (' + NUM + r') = (' + NUM + r')\\\), also \\\(x\^2 = (' + NUM + r')\\\): (.*)', zl)
        if not g:
            if not (c < 0 and 'nie negativ' in zl): F('Waagrechte: Zeile nicht lesbar', wo + ' ' + zl)
            continue
        rhs = Fr(g.group(3))
        if Fr(g.group(1)) != k8 or betrag(Fr(g.group(2))) != c or rhs != k8 + Fr(g.group(2)): F('Waagrechte: Fallzeile', wo + ' ' + zl)
        rest = g.group(4)
        if (rhs < 0) != ('keine Lösung' in rest): F('Waagrechte: Fall ohne Lösung', wo + ' ' + zl)
        a = re.search(r'\\approx \\pm (' + NUM + ')', rest)
        if a and abs(float(a.group(1)) - math.sqrt(float(rhs))) > 0.005: F('Waagrechte: Näherung', wo + ' ' + zl)
        e = re.search(r'x = \\pm (\d+(?:\.\d+)?)\\\)', rest)
        if e and Fr(e.group(1)) ** 2 != rhs: F('Waagrechte: Wurzel', wo + ' ' + zl)

# 9 Betragsungleichung
def wahr(x, m, r, rel): a = betrag(x - m); return [a < r, a <= r, a > r, a >= r][rel]
def drin(I, x):
    for q in I:
        lo = None if q['a'] == '-inf' else Q(q['a']); hi = None if q['b'] == 'inf' else Q(q['b'])
        if (lo is None or x > lo or (x == lo and q['za'])) and (hi is None or x < hi or (x == hi and q['zb'])): return True
    return False
def unglesen(t):
    if t == r'L = \{\,\}': return lambda x: False
    if t == r'L = \mathbb{R}': return lambda x: True
    g = re.fullmatch(r'L = \\\{(' + NUM + r')\\\}', t)
    if g: return lambda x: x == Fr(g.group(1))
    g = re.fullmatch(r'L = ([\[\]])\{(' + NUM + r')\};\\ \{(' + NUM + r')\}([\[\]])', t)
    if g:
        lo, hi = Fr(g.group(2)), Fr(g.group(3)); zl, zr = g.group(1) == '[', g.group(4) == ']'
        return lambda x: (x > lo or (zl and x == lo)) and (x < hi or (zr and x == hi))
    g = re.fullmatch(r'L = \\\{x \\mid x \\(lt|leq) (' + NUM + r') \\ \\vee\\ x \\(gt|geq) (' + NUM + r')\\\}', t)
    if g:
        lo, hi = Fr(g.group(2)), Fr(g.group(4))
        return lambda x: (x < lo or (g.group(1) == 'leq' and x == lo)) or (x > hi or (g.group(3) == 'geq' and x == hi))
    return None
for o in d['ungl']:
    m, r, rel = Q(o['m']), Q(o['r']), o['rel']; wo = 'm=%s r=%s rel=%d' % (m, r, rel)
    f = unglesen(o['L'])
    if f is None: F('Ungleichung: Menge nicht lesbar', wo + ' ' + o['L']); continue
    for x in GITTER:
        w = wahr(x, m, r, rel)
        if drin(o['I'], x) != w: F('Ungleichung: Intervalle der Zeichnung', wo + ' x=%s' % x); break
        if f(x) != w: F('Ungleichung: Mengenschreibweise', wo + ' x=%s %s' % (x, o['L'])); break
    g = re.fullmatch(r'Grenzen: \\\((' + NUM + ') - (' + NUM + ') = (' + NUM + r')\\\) und \\\((' + NUM + r') \+ (' + NUM + ') = (' + NUM + r')\\\)', o['t'])
    if r > 0 and (not g or Fr(g.group(1)) != m or Fr(g.group(2)) != r or Fr(g.group(3)) != m - r or Fr(g.group(6)) != m + r): F('Ungleichung: Grenzen im Text', wo + ' ' + o['t'])
    if r <= 0:
        alle = all(wahr(x, m, r, rel) for x in GITTER); keine = not any(wahr(x, m, r, rel) for x in GITTER)
        if ('keine Lösung' in o['t']) != keine or (o['t'].rstrip('.').endswith('alle \\(x\\)')) != alle: F('Ungleichung: Text zum Sonderfall', wo + ' ' + o['t'])
    k = re.fullmatch(r'\\\(\|(x(?: [+-] \\ca\{' + NUM[2:] + r'\})?)\| \\(lt|leq|gt|geq) \\cb\{(' + NUM + r')\}\\\)', o['kopf'])
    if not k or linear(re.sub(r'\\ca\{([^}]*)\}', r'\1', k.group(1))) != (1, -m) or ['lt', 'leq', 'gt', 'geq'].index(k.group(2)) != rel or Fr(k.group(3)) != r: F('Ungleichung: Kopfzeile', wo + ' ' + o['kopf'])

# 10 Toleranz, exakt
soll = Q(d['soll'])
for o in d['tol']:
    t, x = Fr(o['t']), Fr(o['x']); wo = 't=%s x=%s' % (o['t'], o['x'])
    abw = betrag(x - soll); ok = abw <= t; T = o['T']
    if T['ok'] != ok or o['ok'] != ok or not nah(T['abw'], abw) or not nah(T['lo'], soll - t) or not nah(T['hi'], soll + t): F('Toleranz: Rechnung', wo + ' %s' % T)
    if (soll - t <= x <= soll + t) != ok: F('Toleranz: Band und Betrag widersprechen sich', wo)
    g = re.fullmatch(r'\\\(\[(' + NUM + r');\\ (' + NUM + r')\]\\\)', o['band'])
    if not g or Fr(g.group(1)) != soll - t or Fr(g.group(2)) != soll + t: F('Toleranz: Band im Text', wo + ' ' + o['band'])
    g = re.fullmatch(r'\\\(x = (' + NUM + r')\\\): \\\(\|(' + NUM + ') - (' + NUM + r')\| = (' + NUM + r') \\(leq|gt) (' + NUM + r')\\\)', o['probe'])
    if not g or Fr(g.group(1)) != x or Fr(g.group(2)) != x or Fr(g.group(3)) != soll or Fr(g.group(4)) != abw or (g.group(5) == 'leq') != ok or Fr(g.group(6)) != t: F('Toleranz: Probe im Text', wo + ' ' + o['probe'])
    g = re.fullmatch(r'\\\(\|x - (' + NUM + r')\| \\leq \\cb\{(' + NUM + r')\}\\\)', o['ungl'])
    if not g or Fr(g.group(1)) != soll or Fr(g.group(2)) != t: F('Toleranz: Ungleichung im Text', wo + ' ' + o['ungl'])

# 11 Summe zweier Beträge
for o in d['wanne']:
    a, b = Q(o['a']), Q(o['b']); wo = 'a=%s b=%s' % (a, b); S = o['S']
    f = lambda x: betrag(x - a) + betrag(x - b)
    if any(not nah(w, f(x)) for w, x in zip(o['wert'], PROBE)): F('Wanne: Funktionswert', wo)
    werte = [(f(x), x) for x in GITTER]; kleinst = min(w for w, x in werte); wo_min = [x for w, x in werte if w == kleinst]
    if Q(S['boden']) != kleinst or Q(S['lo']) != min(wo_min) or Q(S['hi']) != max(wo_min) or len(wo_min) != (max(wo_min) - min(wo_min)) * 4 + 1: F('Wanne: Boden', wo + ' %s' % S)
    for x in GITTER:
        if x < Q(S['lo']) and Q(S['li'][0]) * x + Q(S['li'][1]) != f(x) or x > Q(S['hi']) and Q(S['re'][0]) * x + Q(S['re'][1]) != f(x): F('Wanne: Äste', wo); break
    Z = faelle(o['tex'])
    if Z is None or len(Z) != (2 if a == b else 3): F('Wanne: Fälle nicht lesbar', wo + ' ' + o['tex'])
    elif any(faellewert(Z, x) != f(x) for x in GITTER): F('Wanne: verzweigte Vorschrift', wo + ' ' + o['tex'])

# Feste Zahlen in Aufträgen, Lösungen und Schritten: nachrechnen, dann den Wortlaut in der Seite suchen
h = d['html']
def steht(text, wozu):
    if text not in h: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
def g(x): return '%g' % float(x)
# 1
w1 = [('-|{-4}|', -betrag(Fr(-4))), ('|0|', betrag(Fr(0))), ('|3|', betrag(Fr(3))), ('|2 - 6.5| = |{-4.5}|', betrag(2 - Fr('6.5'))), ('|-7|', betrag(Fr(-7)))]
if [w for t, w in w1] != sorted(w for t, w in w1): F('Lösung 1: nicht der Grösse nach', '')
steht('\\\\(%s = %s\\\\), \\\\(%s = %s\\\\), \\\\(%s = %s\\\\), \\\\(%s = %s\\\\), <span class=\\"nw\\">\\\\(%s = %s\\\\).</span>' % tuple(v for t, w in w1 for v in (t, g(w))), 'Lösung 1')
steht('\\\\(|-7|\\\\), \\\\(|3|\\\\), \\\\(-|{-4}|\\\\), \\\\(|0|\\\\) und \\\\(|2 - 6.5|\\\\)', 'Auftrag 1')
steht('Für \\\\(x = -5\\\\) ist \\\\(-x = %d\\\\)' % -(-5), 'Folie 1')
# 2
l2 = [x for x in GITTER if betrag(x - 4) == Fr('2.5')]
steht('den Abstand \\\\(2.5\\\\)', 'Auftrag 2')
steht('\\\\(|x - 4| = 2.5\\\\). Von \\\\(4\\\\) aus \\\\(2.5\\\\) nach links und nach rechts: \\\\(x = %s\\\\) oder \\\\(x = %s\\\\)' % tuple(g(x) for x in l2), 'Lösung 2')
steht('\\\\(|x + 3|\\\\) ist der Abstand zu \\\\(%d\\\\), denn \\\\(x + 3 = x - (-3)\\\\)' % [x for x in GITTER if betrag(x + 3) == 0][0], 'Folie 2')
# 3
l3 = [x for x in GITTER if betrag(x) == 4]
steht('\\\\(f(x) = 4\\\\) für \\\\(x = %d\\\\) und für \\\\(x = %d\\\\)' % tuple(l3), 'Lösung 3')
if min(betrag(x) for x in GITTER) != 0: F('Lösung 3: Wertemenge', '')
steht('springt die Steigung von \\\\(-1\\\\) auf \\\\(+1\\\\)', 'Folie 3')
# 4: Knick (−1 | 2), Punkt (1 | −4)
u4, v4, P = Fr(-1), Fr(2), (Fr(1), Fr(-4)); a4 = (P[1] - v4) / betrag(P[0] - u4)
if a4 >= 0: F('Lösung 4: öffnet nicht nach unten', a4)
steht('Knick \\\\((%d \\\\mid %d)\\\\), öffnet nach unten und geht durch \\\\((%d \\\\mid %d)\\\\)' % (u4, v4, P[0], P[1]), 'Auftrag 4')
steht('\\\\(u = %d\\\\), \\\\(v = %d\\\\). Punkt einsetzen: \\\\(%d = a \\\\cdot |1 + 1| + %d\\\\), also \\\\(a = %d\\\\) und \\\\(y = %d\\\\,|x + 1| + %d\\\\)' % (u4, v4, P[1], v4, a4, a4, v4), 'Lösung 4')
if not (-3 <= a4 <= 3 and a4 * 2 == int(a4 * 2)): F('Lösung 4: a ist am Regler nicht einstellbar', a4)
steht('In \\\\(|x + 3|\\\\) steckt \\\\(u = -3\\\\)', 'Folie 4')
# 5: 3|x + 2| − 1
re5, li5 = (Fr(3), 3 * 2 - 1), (Fr(-3), -3 * 2 - 1)
for x in GITTER:
    if (re5 if x >= -2 else li5)[0] * x + (re5 if x >= -2 else li5)[1] != 3 * betrag(x + 2) - 1: F('Lösung 5: Äste', x); break
steht('\\\\(f(x) = 3\\\\,|x + 2| - 1\\\\)', 'Auftrag 5')
steht('Grenze \\\\(x = -2\\\\). Für \\\\(x \\\\geq -2\\\\): \\\\(3(x + 2) - 1 = %dx + %d\\\\). Für \\\\(x \\\\lt -2\\\\): \\\\(-3(x + 2) - 1 = %dx - %d\\\\). Der linke Ast hat die Steigung \\\\(%d\\\\)' % (re5[0], re5[1], li5[0], -li5[1], li5[0]), 'Lösung 5')
steht('Der Knick von \\\\(|2x - 6|\\\\) liegt bei \\\\(x = %d\\\\), nicht bei \\\\(6\\\\)' % (Fr(6) / 2), 'Folie 5')
if not all(4 - 2 * x < 0 for x in GITTER if x > 2) or any(4 - 2 * x < 0 for x in GITTER if x < 2): F('Folie 5: |4 − 2x| rechts negativ', '')
# 6: |x² − 2x − 3|
p6 = [1, -2, -3]; D6 = Fr(p6[1] ** 2 - 4 * p6[0] * p6[2]); w6 = Fr(math.isqrt(int(D6)))
if w6 * w6 != D6: F('Lösung 6: Diskriminante ist kein Quadrat', D6)
n6 = sorted([(-p6[1] - w6) / 2, (-p6[1] + w6) / 2]); s6 = sum(n6) / 2
steht('\\\\(y = |x^2 - 2x - 3|\\\\)', 'Auftrag 6')
steht('Nullstellen von \\\\(x^2 - 2x - 3\\\\): \\\\(%d\\\\) und \\\\(%d\\\\), dort liegen die Knicke. Der Scheitel \\\\((%d \\\\mid %d)\\\\) klappt nach \\\\((%d \\\\mid %d)\\\\)' % (n6[0], n6[1], s6, wert(p6, s6), s6, betrag(wert(p6, s6))), 'Lösung 6')
# 7
l7 = [x for x in GITTER if betrag(3 * x - 6) == 9]
steht('Löse \\\\(|3x - 6| = 9\\\\) und \\\\(|x + 4| = -2\\\\)', 'Auftrag 7')
steht('\\\\(3x - 6 = 9\\\\) gibt \\\\(x = %d\\\\), \\\\(3x - 6 = -9\\\\) gibt \\\\(x = %d\\\\): \\\\(L = \\\\{%d;\\\\ %d\\\\}\\\\). Die zweite Gleichung hat keine Lösung, \\\\(L = \\\\{\\\\,\\\\}\\\\)' % (l7[1], l7[0], l7[0], l7[1]), 'Lösung 7')
if any(betrag(x + 4) == -2 for x in GITTER): F('Lösung 7: zweite Gleichung', '')
# 8
drei = [o['c'] for o in d['w'] if len(o['x']) == 3]
l8 = [x for x in GITTER if betrag(x * x - 4) == 5]
steht('Nur für \\\\(c = %s\\\\): Die Horizontale berührt den Buckel in \\\\((0 \\\\mid %s)\\\\). Für \\\\(c = 5\\\\): \\\\(x^2 = %d\\\\) gibt \\\\(x = \\\\pm %d\\\\), \\\\(x^2 = %d\\\\) hat keine Lösung. \\\\(L = \\\\{%d;\\\\ %d\\\\}\\\\)'
      % (g(drei[0]) if len(drei) == 1 else '?', g(betrag(Fr(0) - 4)), 4 + 5, l8[1], 4 - 5, l8[0], l8[1]), 'Lösung 8')
spr = [d['w'][i]['c'] for i in range(1, len(d['w']) - 1) if not (len(d['w'][i - 1]['x']) == len(d['w'][i]['x']) == len(d['w'][i + 1]['x']))]
steht('Ihre Anzahl springt bei \\\\(c = %s\\\\) und bei \\\\(c = %s\\\\)' % (g(spr[0]), g(spr[-1])) if len(spr) == 2 else '?', 'Folie 8')
steht('Der Buckel ist \\\\(%d\\\\) hoch' % betrag(Fr(0) - 4), 'Folie 8')
# 9
a9 = [x for x in GITTER if not betrag(x - 3) > 2]; b9 = [x for x in GITTER if betrag(2 * x + 4) <= 6]
steht('Löse \\\\(|x - 3| \\\\gt 2\\\\) und \\\\(|2x + 4| \\\\leq 6\\\\)', 'Auftrag 9')
steht('\\\\(L = \\\\{x \\\\mid x \\\\lt %d \\\\ \\\\vee\\\\ x \\\\gt %d\\\\}\\\\). Und \\\\(|2x + 4| = 2\\\\,|x + 2|\\\\), also \\\\(|x + 2| \\\\leq %d\\\\): \\\\(L = [{%d};\\\\ {%d}]\\\\)' % (min(a9), max(a9), Fr(6, 2), min(b9), max(b9)), 'Lösung 9')
if len(a9) != (max(a9) - min(a9)) * 4 + 1 or len(b9) != (max(b9) - min(b9)) * 4 + 1: F('Lösung 9: kein Intervall', '')
if any(4 < x < -2 for x in GITTER): F('Folie 9: Kette', '')
u9 = [o for o in d['ungl'] if o['m'] == 1 and o['r'] == 3 and o['rel'] == 2][0]
steht('\\\\(4 \\\\lt x \\\\lt -2\\\\) erfüllt keine Zahl. Richtig mit «oder»: <span class="nw">\\\\(x \\\\lt %s \\\\ \\\\vee\\\\ x \\\\gt %s\\\\).</span>' % (g(u9['I'][0]['b']), g(u9['I'][1]['a'])), 'Folie 9')
# 10
s10, t10, x10 = Fr('82.5'), Fr('0.15'), Fr('82.33')
steht('Durchmesser \\\\(82.5\\\\text{ mm}\\\\), Toleranz <span class=\\"nw\\">\\\\(\\\\pm 0.15\\\\text{ mm}\\\\).</span>', 'Auftrag 10')
steht('\\\\(|d - 82.5| \\\\leq 0.15\\\\), also \\\\(d\\\\) in \\\\([%s;\\\\ %s]\\\\). \\\\(|82.33 - 82.5| = %s \\\\gt 0.15\\\\): Ausschuss' % (g(s10 - t10), g(s10 + t10), g(betrag(x10 - s10))), 'Lösung 10')
if not betrag(x10 - s10) > t10: F('Lösung 10: kein Ausschuss', '')
steht('soll \\\\(%d\\\\text{ mm}\\\\) lang sein' % soll, 'Folie 10')
steht('\\\\(\\\\pm 0.3\\\\text{ mm}\\\\) heisst: \\\\(%s\\\\text{ mm}\\\\) Spielraum' % g((soll + Fr('0.3')) - (soll - Fr('0.3'))), 'Folie 10')
# 11
f11 = lambda x: betrag(x - 3) + betrag(x - 10); m11 = min(f11(x) for x in GITTER); wo11 = [x for x in GITTER if f11(x) == m11]
steht('Stationen bei \\\\(3\\\\text{ m}\\\\) und bei \\\\(10\\\\text{ m}\\\\)', 'Auftrag 11')
steht('für \\\\(%d \\\\leq x \\\\leq %d\\\\): Dort ist die Summe \\\\(10 - 3 = %d\\\\text{ m}\\\\). Bei \\\\(x = 12\\\\): \\\\(%d + %d = %d\\\\text{ m}\\\\)' % (min(wo11), max(wo11), m11, betrag(Fr(12) - 3), betrag(Fr(12) - 10), f11(Fr(12))), 'Lösung 11')
steht('Äste mit den Steigungen \\\\(%d\\\\) und \\\\(+%d\\\\)' % (f11(Fr(-1)) - f11(Fr(-2)), f11(Fr(12)) - f11(Fr(11))), 'Folie 11')
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Betragsfunktionen: ${d.v.length} V-Funktionen, ${d.b5.length} aufgelöste Beträge, ${d.u6.length} Umklapp-Beispiele, ${d.bgl.length} Betragsgleichungen, ` +
  `${d.w.length} Waagrechte am W, ${d.ungl.length} Betragsungleichungen, ${d.tol.length} Toleranzproben, ${d.wanne.length} Wannen · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
