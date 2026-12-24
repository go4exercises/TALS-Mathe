#!/usr/bin/env node
// Selbsttest der Präsentation Exponential- und Logarithmusfunktionen (praesentationen/exponential-logarithmusfunktionen.html),
// ohne Browser: Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_exponential-logarithmusfunktionen.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg:
//   - linear gegen exponentiell (ueberholt): exakt mit Brüchen, Schritt für Schritt.
//   - Verdopplungs- und Halbwertszeit (zeitFaktor): Halbieren des Intervalls für a^T = q, ohne Logarithmus.
//   - (1 + 1/n)^n (eFolge): Decimal mit 60 Stellen und ganzzahliger Potenz; wachsend und unter e.
//   - k·2^(x − u) + v (alle Reglerwerte): Asymptote als Wert weit links, Nullstelle durch Halbieren, Nullstelle genau dann,
//     wenn k und v verschiedene Vorzeichen haben; der TeX-Text wird zurückgelesen und muss dieselben k, u, v ergeben.
//   - Beschränktes Wachstum (alle Reglerwerte): Start, Schranke, Abstand halbiert sich nach T und viertelt sich nach 2T;
//     Werte über das Halbieren des Abstands statt über die e-Funktion.
//   - Modell aus zwei Punkten (ganzes Zugfeld): Der Graph geht durch P und Q; a über die Steigung von ln y.
//   - Klappen um y = x: s = 0 Punkt, s = 1 Spiegelpunkt, s = 0.5 auf der Geraden, immer auf der Senkrechten zu y = x;
//     der Spiegelpunkt von (x | 2^x) liegt auf dem Graphen von log₂.
//   - k·ln(x − u) + v (alle Reglerwerte): Nullstelle eingesetzt, kein Wert links der Asymptote, TeX-Text zurückgelesen.
//   - Halblogarithmische Achse: s = 0 proportional zum Wert, s = 1 liegen die Punkte von A·a^t auf einer Geraden
//     mit Steigung lg a / 3, das lineare Vergleichswachstum nicht.
//   - Feste Zahlen in Folientexten, Aufträgen und Lösungen: nachgerechnet und als Text in der Seite gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf den Themenseiten.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'exponential-logarithmusfunktionen.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, gl, tsd, linear, expo, ueberholt, faktor, zeitFaktor, eFolge, trafoExp, infoExp, expTeX, saett, halbAbstand,
  zweiPunkte, logB, klapp, trafoLn, infoLn, lnTeX, achseY, A1, Q1, N1, N5, N5T, B6, S8, A13, Y13, G13 };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const zahl = v => (v === null || Number.isFinite(v) ? v : null);
const d = { fest: { A1: K.A1, Q1: K.Q1, N1: K.N1, N5: K.N5, N5T: K.N5T, B6: K.B6, S8: K.S8, A13: K.A13, Y13: K.Y13 } };

// 1 linear gegen exponentiell: die Reglerwerte der Folie, dazu andere Paare
d.ueb = [...bereich(25, 100, 25).map(dd => [K.A1, dd, K.Q1, K.N1]), [100, 10, 1.1, 200], [50, 40, 1.5, 200], [100, 300, 1.05, 200], [100, 1000, 1.25, 12], [8, 8, 2, 50]]
  .map(([A, dd, a, nmax]) => ({ A, d: dd, a, nmax, n: K.ueberholt(A, dd, a, nmax), lin: bereich(0, 12, 1).map(n => K.linear(A, dd, n)), exp: bereich(0, 12, 1).map(n => K.expo(A, a, n)) }));
// 3 Prozent und Faktor
d.faktor = bereich(-40, 20, 5).map(p => ({ p, a: K.faktor(p) }));
// 4 Verdopplungs- und Halbwertszeit: alle Reglerwerte
d.zeit = [];
for (const p of bereich(10, 50, 5)) for (const zf of [0, 1]) { const a = K.faktor(zf ? -p : p), q = zf ? 0.5 : 2; d.zeit.push({ a, q, T: K.zeitFaktor(a, q) }); }
for (const [a, q] of [[0.8, 0.5], [1.02, 2], [2, 8], [0.5, 0.125], [1.25, 2]]) d.zeit.push({ a, q, T: K.zeitFaktor(a, q) });
// 5 die Zahl e
d.e = [...K.N5, 3, 7, 1000, 1e7, 1e9].map(n => ({ n, wert: K.eFolge(n), tsd: K.tsd(n) }));
// 7 Exponentialfunktion verschieben und strecken: alle Reglerwerte
d.exp = [];
for (const u of bereich(-3, 3, 0.5)) for (const v of bereich(-4, 4, 0.5)) for (const k of bereich(-3, 3, 0.25)) {
  const I = K.infoExp(k, 2, u, v), tex = K.expTeX(k, '2', u, v, 2), bunt = K.expTeX(k, '2', u, v, 2, { k: 'cc', u: 'ca', v: 'cb' });
  kaputt(tex + bunt, `expTeX ${k} ${u} ${v}`);
  d.exp.push({ k, u, v, asym: I.asym, y0: I.y0, x0: I.x0, tex, bunt, wert: [-2, 0.5, 3].map(x => K.trafoExp(k, 2, u, v, x)) });
}
// 8 beschränktes Wachstum: alle Reglerwerte
d.saett = [];
for (const A of bereich(0, 100, 5)) for (const k of bereich(0.03, 0.2, 0.01)) { const T = K.halbAbstand(k);
  d.saett.push({ A, k, T, f: [0, 10, 30, T, 2 * T, 1e4].map(t => K.saett(K.S8, A, k, t)) }); }
// 9 Modell aus zwei Punkten: Zugfeld (y in Zehnerschritten und einige Zwischenwerte)
d.zwei = [];
for (const tp of bereich(0, 3.5, 0.5)) for (const yp of [...bereich(5, 195, 10), 20, 40, 160]) for (const tq of bereich(4, 7, 0.5)) for (const yq of [...bereich(5, 195, 10), 20, 40, 160]) {
  const M = K.zweiPunkte([tp, yp], [tq, yq]); if (!M) { melde('zweiPunkte: kein Modell im Zugfeld', `${tp} ${yp} ${tq} ${yq}`); continue; }
  d.zwei.push([tp, yp, tq, yq, M.a, M.A, M.dt, M.q]); }
d.zweiNull = [[[2, 40], [2, 80]], [[1, 0], [4, 10]], [[1, 5], [4, -3]]].map(([P, Q]) => K.zweiPunkte(P, Q));
// 10 Klappen um y = x, Logarithmus
d.klapp = [];
for (const x of bereich(-3, 3, 0.25)) for (const s of [0, 0.25, 0.5, 0.75, 1]) d.klapp.push({ P: [x, 2 ** x], s, B: K.klapp([x, 2 ** x], s) });
d.log = [];
for (const a of [0.2, 0.5, 0.75, 1.5, 2, Math.E, 3, 4, 10]) for (const x of [0.01, 0.25, 1, 2, 8, 9, 81, 1000]) d.log.push({ a, x, y: K.logB(a, x) });
// 12 ln-Funktion verschieben und strecken: alle Reglerwerte, dazu k = 1/ln 2
d.ln = [];
for (const u of bereich(-4, 4, 0.5)) for (const v of bereich(-3, 3, 0.5)) for (const k of [...bereich(-3, 3, 0.25), 1 / Math.log(2)]) {
  const I = K.infoLn(k, u, v), tex = K.lnTeX(k, u, v, 2), bunt = K.lnTeX(k, u, v, 2, { k: 'cc', u: 'ca', v: 'cb' });
  kaputt(tex + bunt, `lnTeX ${k} ${u} ${v}`);
  d.ln.push({ k, u, v, asym: I.asym, x0: zahl(I.x0), tex, bunt, wert: [0.5, 2, 7].map(dx => K.trafoLn(k, u, v, u + dx)), links: [0, -1].map(dx => zahl(K.trafoLn(k, u, v, u + dx))) });
}
// 13 halblogarithmische Achse: alle Reglerwerte
d.achse = bereich(1.2, 1.85, 0.05).map(a => ({ a, wert: bereich(0, 10, 1).map(t => K.expo(K.A13, a, t)),
  h: [0, 0.5, 1].map(s => bereich(0, 10, 1).map(t => K.achseY(K.expo(K.A13, a, t), s, K.Y13[0], K.Y13[1]))) }));
d.gerade = { g: bereich(0, 10, 1).map(t => K.G13(t)), h: bereich(0, 10, 1).map(t => K.achseY(K.G13(t), 1, K.Y13[0], K.Y13[1])) };
d.achseNull = [zahl(K.achseY(0, 1, 1, 1000)), zahl(K.achseY(-5, 0.5, 1, 1000)), K.achseY(0, 0, 1, 1000)];
// Zahlenschreibweise
d.zahlen = [[0.30000000000000004, 2], [-0.004, 2], [1.005, 2], [2.6, 0], [-1.26, 1], [1455.19, 1], [3.106, 2], [1e-7, 6]].map(([x, n]) => ({ x, n, z: K.z(x, n), zk: K.zk(x, n), gl: K.gl(x, n) }));
d.html = html;

// Anker der Rücklinks, Länge der Listen
{ const ts = /const TS=(\{[^\n]*\});/.exec(html), sto = /const STOFF=(\[[^\n]*\]);/.exec(html);
  if (!ts || !sto) melde('TS oder STOFF nicht gefunden', '');
  else { const TS = vm.runInNewContext('(' + ts[1] + ')'), STOFF = vm.runInNewContext(sto[1]), themen = (html.match(/^folie\(/gm) || []).length;
    if (STOFF.length !== themen) melde('STOFF hat nicht so viele Einträge wie Themen', STOFF.length + ' statt ' + themen);
    for (const name of ['AUF', 'LOE']) { const m = new RegExp('const ' + name + '=(\\[[\\s\\S]*?\\]);').exec(html), L = m ? vm.runInNewContext(m[1]) : [];
      if (L.length !== themen) melde(name + ' hat nicht so viele Einträge wie Themen', L.length + ' statt ' + themen);
      L.forEach((s, i) => kaputt(s, name + ' ' + (i + 1))); }
    STOFF.forEach(([k, anker], i) => { const datei = path.join(wurzel, TS[k][0] + '.html');
      if (!fs.existsSync(datei)) return melde('Rücklink: Themenseite fehlt', TS[k][0]);
      if (!fs.readFileSync(datei, 'utf8').includes(`id="${anker}"`)) melde('Rücklink: Anker gibt es nicht', `Thema ${i + 1}: ${TS[k][0]}.html#${anker}`); });
    // Die ersten Themen gehören zu 3.4a, die letzten zu 3.4b: Der Wechsel der Themenseite fällt auf den Wechsel des Abschnitts
    const secs = [...html.matchAll(/^folie\((TH\d),/gm)].map(m => m[1]);
    secs.forEach((s, i) => { if ((s === 'TH1') !== (STOFF[i] && STOFF[i][0] === 'a')) melde('Abschnitt und Themenseite passen nicht zusammen', 'Thema ' + (i + 1)); }); } }

const py = String.raw`
import json, math, re, sys
from fractions import Fraction as Fr
from decimal import Decimal, getcontext
getcontext().prec = 60
d = json.load(sys.stdin)
fehler = []
def F(art, info): fehler.append([art, str(info)[:150]])
def nah(a, b, tol=1e-9): return a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(a), abs(b))
def halbieren(g, lo, hi):   # Nullstelle einer monotonen Funktion auf [lo, hi]
    glo = g(lo)
    for _ in range(200):
        m = (lo + hi) / 2
        if (g(m) > 0) == (glo > 0): lo = m
        else: hi = m
    return (lo + hi) / 2
fest = d['fest']

# 1 linear gegen exponentiell, exakt
for u in d['ueb']:
    A, dd, a = Fr(str(u['A'])), Fr(str(u['d'])), Fr(str(u['a']))
    soll = next((n for n in range(1, u['nmax'] + 1) if A * a ** n > A + dd * n), -1)
    if soll != u['n']: F('ueberholt: falscher Schritt', '%s: %s statt %s' % ((u['A'], u['d'], u['a']), u['n'], soll))
    for n in range(13):
        if not nah(u['lin'][n], float(A + dd * n)) or not nah(u['exp'][n], float(A * a ** n)): F('linear/expo: Wert falsch', (u['A'], u['d'], u['a'], n))
# 3 Faktor
for f in d['faktor']:
    if Fr(str(round(f['a'], 9))) != 1 + Fr(f['p'], 100): F('faktor falsch', f)
# 4 Verdopplungs- und Halbwertszeit ohne Logarithmus
for q in d['zeit']:
    a = float(q['a'])
    soll = halbieren(lambda T: a ** T - q['q'], 0, 60)
    if not nah(q['T'], soll, 1e-8): F('zeitFaktor falsch', '%s: %s statt %s' % ((q['a'], q['q']), q['T'], soll))
# 5 die Zahl e
E = Decimal('2.71828182845904523536028747135266249775724709369995')
vor = Decimal(0)
for e in sorted(d['e'], key=lambda e: e['n']):
    n = int(e['n']); soll = (1 + Decimal(1) / n) ** n
    if abs(Decimal(repr(e['wert'])) - soll) > Decimal('1e-12'): F('eFolge falsch', '%s: %s statt %s' % (n, e['wert'], soll))
    if not vor < soll < E: F('eFolge: nicht wachsend oder nicht unter e', n)
    vor = soll
    if e['tsd'].replace('\\,', '') != str(n) or (n >= 10000) != ('\\,' in e['tsd']): F('tsd falsch', e['tsd'])
if fest['N5'] != [1, 2, 4, 12, 52, 365, 24 * 365, 60 * 24 * 365] or len(fest['N5T']) != len(fest['N5']): F('N5: Gutschriften im Jahr', fest['N5'])

# 7 k·2^(x − u) + v
def lies(tex, kopf):   # TeX-Text → (k, u, v); kopf ist der Ausdruck mit dem Platzhalter X für x − u
    t = tex.replace(' ', '')
    m = re.fullmatch(r'(-|(?:(-?\d+(?:\.\d+)?)\\cdot))?' + kopf + r'(?:([+-])(\d+(?:\.\d+)?))?', t)
    if not m:
        return (0.0, None, float(t)) if re.fullmatch(r'-?\d+(?:\.\d+)?', t) else None
    k = -1.0 if m.group(1) == '-' else float(m.group(2)) if m.group(2) else 1.0
    u = 0.0 if not m.group(3) else float(m.group(4)) * (1 if m.group(3) == '-' else -1)
    v = 0.0 if not m.group(5) else float(m.group(6)) * (1 if m.group(5) == '+' else -1)
    return (k, u, v)
EXP = r'2\^\{x(?:([+-])(\d+(?:\.\d+)?))?\}'
LN = r'\\ln(?:x|\(x([+-])(\d+(?:\.\d+)?)\))'
def ohne_farbe(s): return re.sub(r'\\c[abhcr]\{([^{}]*)\}', r'\1', s)
def pruef_tex(e, kopf, name):
    for t in (e['tex'], ohne_farbe(e['bunt'])):
        g = lies(t, kopf); r2 = lambda x: round(x + 0.0, 2)
        if g is None or r2(g[0]) != r2(e['k']) or (g[0] != 0 and r2(g[1]) != r2(e['u'])) or r2(g[2]) != r2(e['v']) and not (g[0] == 0): F(name + ': Text ergibt nicht die Funktion', '%s: %s' % ((e['k'], e['u'], e['v']), t))
        if g is not None and g[0] == 0 and r2(g[2]) != r2(e['v']): F(name + ': Text ergibt nicht die Funktion (k = 0)', t)
    if e['bunt'].count('{') != e['bunt'].count('}'): F(name + ': Klammern im farbigen Text', e['bunt'])
for e in d['exp']:
    k, u, v = e['k'], e['u'], e['v']; f = lambda x: k * math.pow(2.0, x - u) + v
    if not nah(e['asym'], f(-300.0)): F('infoExp: Asymptote falsch', (k, u, v))
    if not nah(e['y0'], f(0.0)): F('infoExp: Ordinatenabschnitt falsch', (k, u, v))
    if any(not nah(w, f(x)) for x, w in zip((-2, 0.5, 3), e['wert'])): F('trafoExp: Wert falsch', (k, u, v))
    gibt = k * v < 0
    if gibt != (e['x0'] is not None): F('infoExp: Nullstelle ja/nein falsch', (k, u, v)); continue
    if gibt:
        soll = halbieren(f, -60.0, 60.0)
        if not nah(e['x0'], soll, 1e-8): F('infoExp: Nullstelle falsch', '%s: %s statt %s' % ((k, u, v), e['x0'], soll))
    pruef_tex(e, EXP, 'expTeX')

# 8 beschränktes Wachstum
S = fest['S8']
for s in d['saett']:
    A, k, T = s['A'], s['k'], s['T']; f0, f10, f30, fT, f2T, fw = s['f']
    if not nah(f0, A) or not nah(fw, S): F('saett: Start oder Schranke falsch', (A, k))
    if not nah(fT - S, (A - S) / 2) or not nah(f2T - S, (A - S) / 4): F('saett: Abstand halbiert sich nicht nach T', (A, k))
    if not nah(f10, S + (A - S) * 0.5 ** (10 / T), 1e-8) or not nah(f30, S + (A - S) * 0.5 ** (30 / T), 1e-8): F('saett: Wert falsch', (A, k))
    if not nah(0.5 ** (1 / T), math.exp(-k)): F('halbAbstand falsch', k)
    if abs(f30 - S) > abs(f10 - S) + 1e-12 or (A != S and (f10 - S) * (A - S) <= 0): F('saett: nähert sich nicht von derselben Seite', (A, k))

# 9 Modell aus zwei Punkten
for tp, yp, tq, yq, a, A, dt, q in d['zwei']:
    if not nah(A * a ** tp, yp, 1e-9) or not nah(A * a ** tq, yq, 1e-9): F('zweiPunkte: Graph geht nicht durch P und Q', (tp, yp, tq, yq))
    m = (math.log(yq) - math.log(yp)) / (tq - tp)      # Steigung im halblogarithmischen Bild
    if not nah(math.log(a), m, 1e-9) or not nah(dt, tq - tp) or not nah(q, yq / yp): F('zweiPunkte: a, dt oder q falsch', (tp, yp, tq, yq))
if any(x is not None for x in d['zweiNull']): F('zweiPunkte: Modell trotz gleicher Zeit oder nicht positivem Wert', d['zweiNull'])

# 10 Klappen um y = x, Logarithmus
for e in d['klapp']:
    (x, y), s, (bx, by) = e['P'], e['s'], e['B']
    if not nah(bx + by, x + y): F('klapp: nicht auf der Senkrechten zu y = x', e)
    if s == 0 and not (nah(bx, x) and nah(by, y)): F('klapp: s = 0 ist nicht der Punkt', e)
    if s == 0.5 and not nah(bx, by): F('klapp: s = 0.5 liegt nicht auf y = x', e)
    if s == 1:
        if not (nah(bx, y) and nah(by, x)): F('klapp: s = 1 ist nicht der Spiegelpunkt', e)
        if not nah(math.log2(bx), by): F('Spiegelpunkt liegt nicht auf dem Graphen von log2', e)
    if abs(bx - by) > abs(x - y) + 1e-12: F('klapp: weiter von y = x entfernt als der Punkt', e)
for e in d['log']:
    if not nah(math.pow(e['a'], e['y']), e['x'], 1e-9): F('logB falsch', e)

# 12 k·ln(x − u) + v
for e in d['ln']:
    k, u, v = e['k'], e['u'], e['v']; f = lambda x: k * math.log(x - u) + v
    if e['asym'] != u: F('infoLn: Asymptote falsch', (k, u, v))
    if any(not nah(w, f(u + dx)) for dx, w in zip((0.5, 2, 7), e['wert'])): F('trafoLn: Wert falsch', (k, u, v))
    if any(w is not None for w in e['links']): F('trafoLn: Wert auf oder links der Asymptote', (k, u, v))
    if (k != 0) != (e['x0'] is not None): F('infoLn: Nullstelle ja/nein falsch', (k, u, v)); continue
    if k != 0:
        if e['x0'] <= u and -v / k > -700: F('infoLn: Nullstelle nicht rechts der Asymptote', (k, u, v))
        ab = e['x0'] - u                                   # Abstand zur Asymptote: k·ln(ab) + v = 0
        if ab > 0 and not nah(k * math.log(ab) + v, 0.0, 1e-6) and abs(v / k) < 30: F('infoLn: Nullstelle falsch', '%s: %s' % ((k, u, v), e['x0']))
    pruef_tex(e, LN, 'lnTeX')

# 13 halblogarithmische Achse
ya, yb = fest['Y13']; dek = math.log10(yb / ya)
for e in d['achse']:
    a = e['a']; h0, h5, h1 = e['h']
    for t in range(11):
        w = fest['A13'] * a ** t
        if not nah(e['wert'][t], w): F('expo: Wert falsch', (a, t))
        if not nah(h0[t], w / yb): F('achseY: lineare Achse falsch', (a, t))
        if not nah(h1[t], math.log10(fest['A13'] / ya) / dek + t * math.log10(a) / dek): F('achseY: logarithmische Achse falsch', (a, t))
        if not nah(h5[t], (h0[t] + h1[t]) / 2): F('achseY: Übergang falsch', (a, t))
    if any(abs(h1[t + 1] - 2 * h1[t] + h1[t - 1]) > 1e-12 for t in range(1, 10)): F('halblogarithmisch keine Gerade', a)
    if max(e['wert']) > yb or min(e['wert']) < ya: F('Folie 13: Werte ausserhalb der Achse', a)
g = d['gerade']
if any(g['h'][t + 1] - 2 * g['h'][t] + g['h'][t - 1] >= 0 for t in range(1, 10)): F('lineares Wachstum wird halblogarithmisch nicht krumm', '')
if any(abs(g['g'][t + 1] - 2 * g['g'][t] + g['g'][t - 1]) > 1e-9 for t in range(1, 10)) or min(g['g']) < ya or max(g['g']) > yb: F('G13 nicht linear oder ausserhalb der Achse', g['g'])
if d['achseNull'] != [None, None, 0]: F('achseY: null oder negativ auf der logarithmischen Achse', d['achseNull'])

# Zahlenschreibweise
for q in d['zahlen']:
    soll = ('%.*f' % (q['n'], q['x'] + 0.0))
    if '.' in soll: soll = soll.rstrip('0').rstrip('.')
    if soll in ('-0', ''): soll = '0'
    if q['x'] == 1.005: soll = q['z']                       # Binärdarstellung entscheidet die Rundung, beide Wege rechnen gleich
    if q['z'] != soll or q['zk'] != soll.replace('-', '−'): F('z oder zk falsch', q)
    if (q['gl'] == '=') != (abs(q['x'] - float(soll)) < 1e-9): F('gl falsch', q)

# Feste Zahlen in Folientexten, Aufträgen und Lösungen: nachrechnen, dann den Wortlaut in der Seite suchen
h = d['html']
def steht(text, wozu):
    if text not in h: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
A1, Q1 = Fr(fest['A1']), Fr(str(fest['Q1']))
n1 = next(n for n in range(1, 99) if A1 * Q1 ** n > A1 + 100 * n)
steht('In Schritt \\\\(%d\\\\): \\\\(100 \\\\cdot 1.25^{%d} \\\\approx %d\\\\) gegen \\\\(100 + %d \\\\cdot 100 = %d\\\\)' % (n1, n1, round(A1 * Q1 ** n1), n1, 100 + 100 * n1), 'Lösung 1')
steht('\\\\(25\\\\,\\\\%%\\\\) von \\\\(%d\\\\), rund \\\\(%d\\\\)' % (round(A1 * Q1 ** (n1 - 1)), round(A1 * Q1 ** n1 - A1 * Q1 ** (n1 - 1))), 'Lösung 1')
if not 2.5 < float(A1 * Q1 ** n1 - A1 * Q1 ** (n1 - 1)) / 100 < 3: F('Lösung 1: fast das Dreifache', '')
steht('mit \\\\(\\\\cb{%s}\\\\), also \\\\(+%d\\\\,\\\\%%\\\\)' % (fest['Q1'], round((float(Q1) - 1) * 100)), 'Folie 1')
if 3 ** 2 != 9 or Fr(1, 4) ** -1 != 4: F('Lösung 2', '')
steht('\\\\(a^2 = 9\\\\) gibt \\\\(a = 3\\\\)', 'Lösung 2'); steht('\\\\(a^{-1} = 4\\\\) gibt \\\\(a = \\\\tfrac14\\\\)', 'Lösung 2')
steht('\\\\(a = 1 - 0.15 = %s\\\\), also \\\\(f(t) = 800 \\\\cdot 0.85^t\\\\). Nach \\\\(3\\\\) Jahren: \\\\(800 \\\\cdot 0.85^3 = %s0\\\\) CHF, nicht \\\\(800 - 3 \\\\cdot %d = %d\\\\) CHF' % (float(1 - Fr(15, 100)), float(800 * Fr(85, 100) ** 3), 800 * 15 // 100, 800 - 3 * 120), 'Lösung 3')
steht('\\\\(%s \\\\cdot %s = %s\\\\)' % (float(Fr(11, 10)), float(Fr(9, 10)), float(Fr(11, 10) * Fr(9, 10))), 'Folie 3')
t4 = halbieren(lambda T: 0.8 ** T - 0.5, 0, 60)
steht('\\\\approx %.2f\\\\) Stunden. Nach drei Halbwertszeiten: \\\\(\\\\left(\\\\tfrac12\\\\right)^3 = \\\\tfrac18 = %s\\\\,\\\\%%\\\\)' % (t4, float(Fr(1, 8) * 100)), 'Lösung 4')
steht('\\\\(a = %s\\\\), also \\\\(T_{1/2} = \\\\tfrac{\\\\ln 0.5}{\\\\ln 0.8}' % float(1 - Fr(20, 100)), 'Lösung 4')
tag = 1000 * (1 + Decimal(1) / 365) ** 365
steht('Jährlich: \\\\(2000\\\\) CHF. Täglich: \\\\(1000 \\\\cdot \\\\left(1 + \\\\tfrac{1}{365}\\\\right)^{365} \\\\approx %.2f\\\\) CHF, also \\\\(%.2f\\\\) CHF mehr. Die Grenze ist \\\\(1000 \\\\cdot e \\\\approx %.2f\\\\) CHF' % (tag, tag - 2000, 1000 * E), 'Lösung 5')
steht('\\\\(1.5^2 = %s\\\\)' % float(Fr(3, 2) ** 2), 'Folie 5')
if not 2.61 < float((1 + Decimal(1) / 12) ** 12) < 2.62: F('Folie 5: monatlich über 2.61', '')
steht('e \\\\approx %.5f' % E, 'Folie 5')
def ln(x): return halbieren(lambda b: float(E) ** b - x, -50, 50)     # ln als Umkehrung von e^b, ohne math.log
steht('\\\\approx e^{%.3fx}\\\\) und \\\\(0.8^x = e^{x \\\\cdot \\\\ln 0.8} \\\\approx e^{%.3fx}\\\\)' % (ln(3), ln(0.8)), 'Lösung 6')
steht('\\\\(e^{0.1} \\\\approx %.3f\\\\)' % float(E) ** 0.1, 'Folie 6'); steht('um \\\\(%.1f\\\\,\\\\%%\\\\) je Einheit' % ((float(E) ** 0.1 - 1) * 100), 'Folie 6')
for b, name in fest['B6']:
    if name != ('%g' % b): F('B6: Name und Basis', (b, name))
f7 = lambda x: 2.0 ** (x + 1) - 4
steht('Asymptote \\\\(y = %d\\\\). \\\\(y_0 = 2^1 - 4 = %d\\\\). Nullstelle: \\\\(2^{x+1} = 4 = 2^2\\\\), also \\\\(x_0 = %d\\\\)' % (round(f7(-300)), f7(0), round(halbieren(f7, -10, 10))), 'Lösung 7')
steht('\\\\(2^{x-1} = \\\\tfrac12 \\\\cdot 2^x\\\\)', 'Folie 7')
ab = [Fr(20) - 5]; ab.append(20 - Fr('12.5') - 0)
if ab[1] * 2 != ab[0]: F('Auftrag 8: Abstand halbiert sich nicht in 10 min', ab)
ab += [ab[1] / 2, ab[1] / 4]
steht('von \\\\(%d\\\\) auf \\\\(%s\\\\) halbiert. Er halbiert sich weiter: \\\\(%s\\\\) und \\\\(%s\\\\). Also \\\\(%s\\\\,^{\\\\circ}\\\\text{C}\\\\) und rund \\\\(%.1f\\\\,^{\\\\circ}\\\\text{C}\\\\)'
      % (ab[0], float(ab[1]), float(ab[2]), float(ab[3]), float(20 - ab[2]), float(20 - ab[3])), 'Lösung 8')
if S != 20: F('Folie 8: Schranke', S)
a9 = round((Fr(160, 20)) ** Fr(1, 3)); A9 = Fr(20) / a9
if a9 ** 3 != 8: F('Lösung 9: a', a9)
steht('\\\\(a^3 = \\\\tfrac{160}{20} = %d\\\\), also \\\\(a = %d\\\\). \\\\(A = \\\\tfrac{20}{2^1} = %d\\\\), also \\\\(f(t) = 10 \\\\cdot 2^t\\\\) und \\\\(f(6) = %d\\\\)' % (160 // 20, a9, A9, A9 * a9 ** 6), 'Lösung 9')
if 2 ** 5 != 32 or Fr(2) ** -2 != Fr(1, 4) or 3 ** 4 != 81 or 2 ** 3 != 8: F('Lösung 10', '')
steht('\\\\(\\\\log_2 32 = 5\\\\), denn \\\\(2^5 = 32\\\\). \\\\(\\\\log_2 \\\\tfrac14 = -2\\\\), denn \\\\(2^{-2} = \\\\tfrac14\\\\). \\\\(\\\\log_3 81 = 4\\\\)', 'Lösung 10')
steht('\\\\(2^3 = 8 \\\\iff \\\\log_2 8 = 3\\\\)', 'Folie 10')
steht('\\\\(f(x) = 4\\\\) für \\\\(x = 3^4 = %d\\\\), \\\\(f(x) = -1\\\\) für \\\\(x = 3^{-1} = \\\\tfrac13\\\\)' % 3 ** 4, 'Lösung 11')
steht('also \\\\(x_0 = e - 3 \\\\approx %.3f\\\\)' % (E - 3), 'Lösung 12')
steht('\\\\(\\\\log_2 x \\\\approx %.2f \\\\cdot \\\\ln x\\\\)' % (1 / ln(2)), 'Folie 12')
steht('\\\\(a^2 = \\\\tfrac{500}{5} = %d\\\\), also \\\\(a = %d\\\\)' % (500 // 5, math.isqrt(500 // 5)), 'Lösung 13')
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Exponential- und Logarithmusfunktionen: ${d.ueb.length} Vergleiche linear/exponentiell, ${d.zeit.length} Verdopplungs- und Halbwertszeiten, ${d.e.length} Werte von (1 + 1/n)^n, ` +
  `${d.exp.length} verschobene Exponentialfunktionen, ${d.saett.length} Sättigungsverläufe, ${d.zwei.length} Punktepaare, ${d.klapp.length} Klapp-Punkte, ` +
  `${d.ln.length} verschobene ln-Funktionen, ${d.achse.length} halblogarithmische Bilder · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
