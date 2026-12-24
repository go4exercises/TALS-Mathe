#!/usr/bin/env node
// Selbsttest der Präsentation Vektorgeometrie (praesentationen/vektorgeometrie.html), ohne Browser:
// Der Block zwischen «KERN:ANFANG» und «KERN:ENDE» wird in node:vm geladen.
//   node scripts/verify_vektorgeometrie.js      # Pre-Flight
// JS liefert, was die Folien zeichnen und anzeigen; python3 prüft es auf einem anderen Weg (exakt mit Brüchen, wo es geht):
//   - Rechenwege als Text (betragTeX, skalarTeX, lin, spalte, punktT): zurückgelesen und nachgerechnet.
//   - Winkel und Schnittwinkel (Skalarprodukt): Cosinussatz aus den drei Seitenlängen des Dreiecks.
//   - Polarform (atan2, arctan mit Korrektur): Winkel aus arccos(a₁/r) mit dem Vorzeichen von a₂; Rückweg r·cos φ, r·sin φ.
//   - Zerlegung c = s·a + t·b (Determinanten): Einsetzen mit Brüchen; kollinear über die Proportion der Komponenten.
//   - Normalprojektion: definierende Eigenschaften (kollinear zu b, Rest senkrecht auf b), Schattenlänge über den Flächeninhalt.
//   - Punktprobe (t je Komponente): Kreuzprodukt von AP und u ist null.
//   - Lotfusspunkt (Lotbedingung): Abstand als Fläche des Parallelogramms durch die Grundseite; F liegt auf g.
//   - Gegenseitige Lage (zwei Komponenten lösen, dritte prüfen): Kreuzprodukt und Spatprodukt, Schnittpunkt mit dem Gauss-Verfahren.
//   - Kleinster Abstand zweier Bewegungen (Scheitel): quadratische Ergänzung mit Brüchen und Abtasten.
//   - Durchstosspunkt (Determinanten): Gauss-Verfahren mit Brüchen, Rang für die Sonderfälle.
//   - Parallelprojektion proj3: Skalarprodukte mit den beiden Bildachsen; diese sind Einheitsvektoren und stehen senkrecht.
//   - Feste Zahlen in Aufträgen, Lösungen und Folientexten: nachgerechnet und als Wortlaut gesucht.
// In JS: Texte ohne undefined, NaN oder Dezimalkomma; die Anker der Rücklinks (STOFF) gibt es auf den Themenseiten.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const html = fs.readFileSync(path.join(wurzel, 'praesentationen', 'vektorgeometrie.html'), 'utf8');
const kern = html.slice(html.indexOf('// ── KERN:ANFANG'), html.indexOf('// ── KERN:ENDE'));
const ctx = {};
vm.createContext(ctx);
vm.runInContext(kern + `\n;globalThis.K = { z, zk, kla, vadd, vsub, vmul, dot, betrag, kreuz, det3, kollinear, spalte, punktT, punktK, glatt, wurzel, ug, wz, betragTeX, skalarTeX, lin,
  winkel, schnittwinkel, polar, kart, zerlege, projektion, gpunkt, punktprobe, lotfuss, lage, abstandT, naechste, durchstoss, epunkt, proj3,
  V1, A2, AD, SU, A5, LK, P7, R8, SP, W10, PR, G12, P13, L14, S15, L16, B17, E18, G19 };`, ctx);
const K = ctx.K;
const befunde = new Map();
const melde = (art, info) => { if (!befunde.has(art)) befunde.set(art, { n: 0, info }); befunde.get(art).n++; };
const kaputt = (t, wo) => {
  if (/undefined|NaN|Infinity|\[object/.test(t)) melde('Text kaputt', wo + ': ' + t.slice(0, 80));
  if (/\d,\d/.test(t)) melde('Dezimalkomma', wo + ': ' + t.slice(0, 80));
  if (/(^|[^\d])-0(?![.\d])/.test(t)) melde('Minus null im Text', wo + ': ' + t.slice(0, 80));
};
const bereich = (a, b, schritt = 1) => Array.from({ length: Math.round((b - a) / schritt) + 1 }, (_, i) => +(a + i * schritt).toFixed(6));
const gitter = (x0, x1, y0, y1) => bereich(x0, x1).flatMap(x => bereich(y0, y1).map(y => [x, y]));
const d = {};

// Rechenwege als Text
d.texte = [];
for (const a of gitter(-5, 5, -4, 4)) for (const b of [[4, 3], [-1, 3], [2, -5], [0.5, 1.5]]) {
  const o = { a, b, betrag: K.betragTeX(a), skalar: K.skalarTeX(a, b), spalte: K.spalte(a), punkt: K.punktT(a), wurzel: K.wurzel(K.dot(a, a)), wz: K.wz(K.dot(a, a)) };
  kaputt([o.betrag, o.skalar, o.spalte, o.punkt, o.wurzel, o.wz].join(' '), 'Rechenweg ' + a); d.texte.push(o);
}
for (const a of [[2, 3, 6], [6, -2, 3], [1, 1, 1], [0, 0, 0], [1.5, -2, 0]]) d.texte.push({ a, b: [1, -2, 2], betrag: K.betragTeX(a), skalar: K.skalarTeX(a, [1, -2, 2]), spalte: K.spalte(a), punkt: K.punktT(a), wurzel: K.wurzel(K.dot(a, a)), wz: K.wz(K.dot(a, a)) });
d.lin = [];
for (const c0 of [-3, -1, 0, 1, 2.5]) for (const c1 of [-2, -1, 0, 1, 4]) for (const c2 of [-1, 0, 1, 3]) { const t = K.lin([[c0, ''], [c1, 's'], [c2, 't']]); kaputt(t, 'lin'); d.lin.push({ c: [c0, c1, c2], t }); }
d.ug = [0, 1, -1, 0.5, 1 / 3, 2.25, Math.sqrt(2), -Math.sqrt(5), 2.999999999, 71.565].map(x => ({ x, t: K.ug(x), t1: K.ug(x, 1) }));

// Winkel: Zugfeld von Folie 10 (ausgedünnt) und Folie 9
d.winkel = [];
for (const u of gitter(-4, 4, -3, 3)) for (const v of [[4, 3], [1, 3], [-2, 5], [0, -3], [-6, -2]]) d.winkel.push({ u, v, w: K.winkel(u, v), sw: K.schnittwinkel(u, v) });
for (const [u, v] of [[[1, 2, 2], [2, -2, 1]], [[1, 1, 0], [0, 1, 1]], [[2, 1, 0], [0, 3, 1]]]) d.winkel.push({ u, v, w: K.winkel(u, v), sw: K.schnittwinkel(u, v) });
// Polarform: ganzes Zugfeld von Folie 7 und alle Reglerwerte
d.polar = gitter(-5, 5, -3, 3).map(a => ({ a, ...K.polar(a) }));
d.kart = []; for (const r of bereich(0, 4, 0.5)) for (const ph of bereich(0, 355, 5)) { const a = K.kart(r, ph), p = K.polar(a); d.kart.push({ r, ph, a, phi: p.phi, roh: p.roh, korr: p.korr, pr: p.r }); 
  if (a.some(x => Object.is(x, -0))) melde('kart liefert −0', r + ' ' + ph); }
// Zerlegung: ganzes Zugfeld von Folie 6, beide Richtungen b
d.zerlege = []; for (const b of [K.LK.b, K.LK.bk]) for (const c of gitter(-3, 10, -2, 6)) d.zerlege.push({ a: K.LK.a, b, c, ...K.zerlege(K.LK.a, b, c) });
// Projektion: Zugfelder von Folie 9 (b auf a) und Folie 11 (a auf b)
d.proj = []; for (const [fest, feld] of [[K.SP.a, gitter(-6, 6, -4, 4)], [K.PR.b, gitter(-5, 5, -3, 3)]]) for (const a of feld) d.proj.push({ a, b: fest, ...K.projektion(a, fest) });
// Punktprobe: Zugfeld von Folie 13, dazu Raumgeraden
d.probe = gitter(-4, 9, -2, 7).map(P => ({ A: K.G12.A, u: K.G12.u, P, ...K.punktprobe(K.G12.A, K.G12.u, P) }));
for (const [A, u, P] of [[[1, 2, 3], [2, -1, 2], [5, 0, 7]], [[1, 2, 3], [2, -1, 2], [5, 0, 6]], [[0, 1, 1], [2, 1, 0], [4, 3, 1]], [[0, 1, 1], [2, 1, 0], [4, 3, 2]], [[0, 1, 1], [2, 1, 0], [0, 3, 3]], [[1, 1], [0, 2], [1, 5]], [[1, 1], [0, 2], [2, 5]]])
  d.probe.push({ A, u, P, ...K.punktprobe(A, u, P) });
// Lotfusspunkt: Zugfeld von Folie 16 und die Gerade des Auftrags
d.lot = gitter(-7, 7, -2, 6).map(P => ({ A: K.L16.A, u: K.L16.u, P, ...K.lotfuss(K.L16.A, K.L16.u, P) }));
for (const [A, u, P] of [[[0, 0], [2, 1], [5, 5]], [[1, 0, 2], [1, 1, 0], [3, 3, 3]], [[0, 1], [2, 1], [4, 0]]]) d.lot.push({ A, u, P, ...K.lotfuss(A, u, P) });
// Gegenseitige Lage: die vier Fälle von Folie 14, Folie 15, 17 und die Aufträge, dazu ein Gitter von Raumgeraden
d.lage = [];
const lg = (A, u, B, v, wo) => d.lage.push({ A, u, B, v, wo, L: K.lage(A, u, B, v) });
K.L14.H.forEach((h, i) => lg(K.L14.A, K.L14.u, h.B, h.v, 'Folie 14, Fall ' + (i + 1)));
lg(K.S15.A, K.S15.u, K.S15.B, K.S15.v, 'Folie 15'); lg(K.B17.r1, K.B17.v1, K.B17.r2, K.B17.v2, 'Folie 17');
lg([1, 0, 2], [1, 1, 0], [0, 3, -2], [1, 0, 1], 'Auftrag 14'); lg([0, 1], [1, 1], [6, -2], [0, 3], 'Auftrag 15');
for (const B of [[0, 0, 0], [1, 2, 3], [4, 0, 2], [2, 2, 1]]) for (const v of [[1, 0, 0], [0, 3, 1], [2, 1, 0], [-4, -2, 0], [1, 1, 1], [0, 0, 2], [1, -1, 2]]) lg(K.L14.A, K.L14.u, B, v, 'Gitter');
// Bewegung: kleinster Abstand, dazu der Abstand an allen Reglerwerten
d.bew = [[K.B17.r1, K.B17.v1, K.B17.r2, K.B17.v2], [[0, 0], [1, 0], [5, 3], [1, 0]], [[0, 0], [1, 2], [6, 0], [-1, 1]], [[1, 1, 0], [1, 0, 1], [0, 4, 2], [2, -1, 0]]]
  .map(([r1, v1, r2, v2]) => ({ r1, v1, r2, v2, N: K.naechste(r1, v1, r2, v2), ab: bereich(0, 4, 0.05).map(t => [t, K.abstandT(r1, v1, r2, v2, t)]) }));
// Durchstosspunkt: die drei Fälle von Folie 19, der Auftrag, senkrechte Geraden (Höhe über der Ebene), ein Gitter
d.stoss = [];
const ds = (B, w, wo) => d.stoss.push({ B, w, wo, D: K.durchstoss(K.E18.A, K.E18.u, K.E18.v, B, w) });
K.G19.forEach((g, i) => ds(g.B, g.w, 'Folie 19, Fall ' + (i + 1))); ds([0, 5, 7], [1, 0, -2], 'Auftrag 19');
for (const B of [[3, 1, 4], [3, 3, 2], [0, 0, 0], [5, 2, 6]]) for (const w of [[0, 0, 1], [0, 1, -1], [0, 2, 1], [1, 0, 0], [1, 1, 1], [4, 4, 2], [2, -1, 3]]) ds(B, w, 'Gitter');
d.E18 = K.E18; d.epunkt = [[0, 0], [1, 0], [0.5, 0.5], [1, 0.5], [0.25, 1], [-0.25, 1.25]].map(([s, t]) => ({ s, t, P: K.epunkt(K.E18.A, K.E18.u, K.E18.v, s, t) }));
// Parallelprojektion
d.proj3 = []; for (const az of [-180, -60, 0, 25, 65, 90, 180]) for (const el of [0, 20, 45, 90]) for (const p of [[1, 0, 0], [0, 1, 0], [0, 0, 1], [2, 3, 6], [-1, 4, 2.5]])
  d.proj3.push({ az, el, p, q: K.proj3(p, az * Math.PI / 180, el * Math.PI / 180) });
// Beispiele der Folien
d.bsp = { V1: K.V1, A2: K.A2, AD: K.AD, SU: K.SU, A5: K.A5, LK: K.LK, P7: K.P7, R8: K.R8, SP: K.SP, W10: K.W10, PR: K.PR, G12: K.G12, P13: K.P13, L14: K.L14, S15: K.S15, L16: K.L16, B17: K.B17, G19: K.G19 };
d.r8 = K.R8.map(a => K.betrag(a));

// Aufträge und Lösungen: im Kern-Kontext ausgewertet (sie setzen Spalten mit sp(…)); Anker der Rücklinks
{ const ts = /const TS=(\{[^\n]*\});/.exec(html), sto = /const STOFF=(\[[^\n]*\]);/.exec(html), spd = /const sp=[^\n]*;/.exec(html);
  const themen = (html.match(/^folie\(S[A-D],/gm) || []).length;
  if (!ts || !sto || !spd) melde('TS, STOFF oder sp nicht gefunden', '');
  else { const TS = vm.runInNewContext('(' + ts[1] + ')'), STOFF = vm.runInNewContext(sto[1]);
    if (STOFF.length !== themen) melde('STOFF hat nicht so viele Einträge wie Themen', STOFF.length + ' statt ' + themen);
    for (const name of ['AUF', 'LOE']) { const m = new RegExp('const ' + name + '=(\\[[\\s\\S]*?\\]);').exec(html);
      let L = []; try { L = vm.runInContext(spd[0].replace('const sp=', 'globalThis.sp=') + '\n' + m[1], ctx); } catch (e) { melde(name + ' lässt sich nicht auswerten', e.message); }
      if (L.length !== themen) melde(name + ' hat nicht so viele Einträge wie Themen', L.length + ' statt ' + themen);
      L.forEach((s, i) => kaputt(s, name + ' ' + (i + 1))); d[name] = Array.from(L); }
    STOFF.forEach(([k, anker], i) => { const datei = path.join(wurzel, TS[k][0] + '.html');
      if (!fs.existsSync(datei)) return melde('Rücklink: Themenseite fehlt', TS[k][0]);
      if (!fs.readFileSync(datei, 'utf8').includes(`id="${anker}"`)) melde('Rücklink: Anker gibt es nicht', `Thema ${i + 1}: ${TS[k][0]}.html#${anker}`); });
    // jede der vier Themenseiten kommt vor, die Kapitel stehen in der Reihenfolge a, b, c, d
    const folge = STOFF.map(s => s[0]).join('');
    if (!/^a+b+c+d+$/.test(folge)) melde('STOFF: Kapitel nicht in der Reihenfolge a, b, c, d', folge); } }
d.html = html;

const py = String.raw`
import json, math, re, sys
from fractions import Fraction as Fr
d = json.load(sys.stdin)
fehler = []
def F(art, info): fehler.append([art, str(info)[:150]])
def B(v): return [Fr(str(x)) for x in v]
def sk(a, b): return sum(x * y for x, y in zip(a, b))
def kreuz(a, b):
    if len(a) == 2: return [a[0] * b[1] - a[1] * b[0]]
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def null(v): return all(x == 0 for x in v)
def nah(x, y, tol=1e-9): return abs(float(x) - float(y)) <= tol
def gauss(M):   # Zeilenstufenform mit Brüchen: (Matrix, Rang, Pivotspalten); letzte Spalte ist die rechte Seite
    M = [row[:] for row in M]; r = 0; piv = []; n = len(M[0]) - 1
    for c in range(n):
        p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]; M[r] = [x / M[r][c] for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0: M[i] = [x - M[i][c] * y for x, y in zip(M[i], M[r])]
        piv.append(c); r += 1
    return M, r, piv
def loese(M):   # ('eine', Lösung) | ('keine', None) | ('viele', None)
    R, r, piv = gauss(M); n = len(M[0]) - 1
    if any(all(x == 0 for x in row[:-1]) and row[-1] != 0 for row in R): return 'keine', None
    if r < n: return 'viele', None
    return 'eine', [R[i][-1] for i in range(n)]
def zahl(s): return Fr(s.replace('(', '').replace(')', ''))

# Rechenwege als Text
def lies_wurzel(s, q, wo):   # «5» oder «\sqrt{13} \approx 3.61»: passt zur Wurzel aus q?
    m = re.fullmatch(r'\\sqrt\{([\d.]+)\} \\approx (-?[\d.]+)', s)
    w = math.sqrt(float(q))
    if m:
        if Fr(m.group(1)) != q: F('Wurzel: Radikand falsch', wo + ': ' + s)
        if abs(float(m.group(2)) - w) > 0.005 + 1e-9: F('Wurzel: Näherung falsch', wo + ': ' + s)
        if abs(w - round(w, 2)) < 1e-9: F('Wurzel: ≈ obwohl der Wert abbricht', wo + ': ' + s)
    else:
        try: v = Fr(s)
        except Exception: F('Wurzel: nicht lesbar', wo + ': ' + s); return
        if v * v != q: F('Wurzel: Wert falsch', wo + ': ' + s)
for t in d['texte']:
    a, b = B(t['a']), B(t['b']); wo = str(t['a'])
    m = re.fullmatch(r'\\sqrt\{(.*)\} = (.*)', t['betrag'])
    if not m: F('betragTeX nicht lesbar', t['betrag']); continue
    teile = m.group(1).split(' + ')
    if len(teile) != len(a) or any(not p.endswith('^2') or zahl(p[:-2]) != x for p, x in zip(teile, a)): F('betragTeX: Summanden falsch', wo + ': ' + t['betrag'])
    if any(x < 0 and not p.startswith('(') for p, x in zip(teile, a)): F('betragTeX: negative Zahl ohne Klammer', t['betrag'])
    lies_wurzel(m.group(2), sk(a, a), 'betragTeX ' + wo); lies_wurzel(t['wurzel'], sk(a, a), 'wurzel ' + wo)
    m = re.fullmatch(r'(.*) = (-?[\d.]+)', t['skalar'])
    pr = [p.split(' \\cdot ') for p in m.group(1).split(' + ')]
    if len(pr) != len(a) or any(zahl(p[0]) != x or zahl(p[1]) != y for p, x, y in zip(pr, a, b)): F('skalarTeX: Produkte falsch', wo + ': ' + t['skalar'])
    if abs(Fr(m.group(2)) - sk(a, b)) > Fr(5, 1000): F('skalarTeX: Ergebnis falsch', wo + ': ' + t['skalar'])
    if any(y < 0 and not p[1].startswith('(') for p, y in zip(pr, b)): F('skalarTeX: negative Zahl ohne Klammer', t['skalar'])
    m = re.fullmatch(r'\\begin\{pmatrix\} (.*) \\end\{pmatrix\}', t['spalte'])
    if not m or [Fr(x) for x in m.group(1).split(' \\\\ ')] != a: F('spalte falsch', wo + ': ' + t['spalte'])
    m = re.fullmatch(r'\((.*)\)', t['punkt'])
    if not m or [Fr(x) for x in m.group(1).split(' \\mid ')] != a: F('punktT falsch', wo + ': ' + t['punkt'])
    q = sk(a, a); w = math.sqrt(float(q)); m = re.fullmatch(r'\\sqrt\{([\d.]+)\}', t['wz'])
    if m:
        if Fr(m.group(1)) != q or abs(w - round(w, 4)) < 1e-9: F('wz falsch', wo + ': ' + t['wz'])
    elif Fr(t['wz']) ** 2 != q: F('wz falsch', wo + ': ' + t['wz'])
def lies_lin(s):   # «-1 + 2s - t» → {'': -1, 's': 2, 't': -1}
    out = {'': Fr(0), 's': Fr(0), 't': Fr(0)}; s = s.replace(' ', '')
    if s == '0': return out
    weg = ''
    for m in re.finditer(r'([+-]?)(\d+(?:\.\d+)?)?([st])?', s):
        if not m.group(0): continue
        if not m.group(2) and not m.group(3): return None
        weg += m.group(0); out[m.group(3) or ''] += (-1 if m.group(1) == '-' else 1) * (Fr(m.group(2)) if m.group(2) else 1)
    return out if weg == s else None
for l in d['lin']:
    c = B(l['c']); g = lies_lin(l['t'])
    if g is None or [g[''], g['s'], g['t']] != c: F('lin: Text ergibt nicht den Ausdruck', '%s: %s' % (l['c'], l['t']))
    if re.search(r'(^|[^\d.])1[st]', l['t']): F('lin: Eins vor dem Buchstaben', l['t'])
for u in d['ug']:
    for t, n in ((u['t'], 2), (u['t1'], 1)):
        m = re.fullmatch(r'(= |\\approx )(-?[\d.]+)', t)
        if not m: F('ug nicht lesbar', t); continue
        genau = abs(u['x'] - round(u['x'], n)) < 1e-9
        if (m.group(1) == '= ') != genau or abs(float(m.group(2)) - u['x']) > 0.5 * 10 ** -n + 1e-9: F('ug falsch', '%s: %s' % (u['x'], t))

# Winkel: Cosinussatz mit den Seitenlängen des Dreiecks aus u, v und u − v
for w in d['winkel']:
    u, v = B(w['u']), B(w['v']); a2, b2 = sk(u, u), sk(v, v); c2 = sk([x - y for x, y in zip(u, v)], [x - y for x, y in zip(u, v)])
    if a2 == 0 or b2 == 0:
        if w['w'] is not None or w['sw'] is not None: F('Winkel mit dem Nullvektor', w['u'])
        continue
    cos = float(a2 + b2 - c2) / (2 * math.sqrt(float(a2)) * math.sqrt(float(b2))); soll = math.degrees(math.acos(max(-1, min(1, cos))))
    if w['w'] is None or abs(w['w'] - soll) > 1e-6: F('Winkel falsch', '%s, %s: %s statt %s' % (w['u'], w['v'], w['w'], soll))
    if w['sw'] is None or abs(w['sw'] - min(soll, 180 - soll)) > 1e-6: F('Schnittwinkel falsch', '%s, %s' % (w['u'], w['v']))
    if (a2 + b2 == c2) != (abs(soll - 90) < 1e-9): F('Winkel: Pythagoras und 90° passen nicht', w['u'])

# Polarform
def phi_soll(x, y):
    r = math.hypot(x, y); w = math.degrees(math.acos(max(-1, min(1, x / r))))
    return w if y >= 0 else (360 - w) % 360
for p in d['polar']:
    x, y = p['a']
    if x == 0 and y == 0:
        if p['r'] != 0 or p['phi'] is not None: F('Polarform des Nullvektors', p)
        continue
    if abs(p['r'] ** 2 - (x * x + y * y)) > 1e-9: F('Polarform: r falsch', p['a'])
    if abs(p['phi'] - phi_soll(x, y)) > 1e-9 or not (0 <= p['phi'] < 360): F('Polarform: Winkel falsch', '%s: %s statt %s' % (p['a'], p['phi'], phi_soll(x, y)))
    if x == 0:
        if p['roh'] is not None: F('Polarform: arctan trotz a1 = 0', p['a'])
        continue
    if not (-90 < p['roh'] < 90) or abs(math.tan(math.radians(p['roh'])) - y / x) > 1e-9: F('Polarform: arctan falsch', p['a'])
    soll = 180 if x < 0 else (360 if y < 0 else 0)
    if p['korr'] != soll or abs(p['roh'] + soll - p['phi']) > 1e-9: F('Polarform: Korrektur des Quadranten falsch', '%s: %s statt %s' % (p['a'], p['korr'], soll))
for k in d['kart']:
    x, y = k['a']
    if abs(math.hypot(x, y) - k['r']) > 1e-9: F('kart: Betrag falsch', k)
    if k['r'] > 0 and (abs(k['phi'] - k['ph']) > 1e-6 or abs(k['pr'] - k['r']) > 1e-9): F('kart und polar passen nicht zusammen', '%s %s: %s' % (k['r'], k['ph'], k['phi']))

# Zerlegung
for q in d['zerlege']:
    a, b, c = B(q['a']), B(q['b']), B(q['c'])
    if a[0] * b[1] == a[1] * b[0]:
        if q['s'] is not None or q['t'] is not None: F('Zerlegung trotz kollinearer Richtungen', q['c'])
        if q['loesbar'] != (c[0] * a[1] == c[1] * a[0]): F('Zerlegung: loesbar falsch', q['c'])
        continue
    art, L = loese([[a[0], b[0], c[0]], [a[1], b[1], c[1]]])
    if art != 'eine' or not nah(L[0], q['s']) or not nah(L[1], q['t']): F('Zerlegung falsch', '%s in %s, %s: %s, %s' % (q['c'], q['a'], q['b'], q['s'], q['t']))

# Normalprojektion
for p in d['proj']:
    a, b = B(p['a']), B(p['b']); P = p['p']; R = p['rest']
    if abs(P[0] * float(b[1]) - P[1] * float(b[0])) > 1e-9: F('Projektion nicht kollinear zu b', p['a'])
    if abs(R[0] * float(b[0]) + R[1] * float(b[1])) > 1e-9: F('Projektion: Rest nicht senkrecht', p['a'])
    if abs(P[0] + R[0] - float(a[0])) > 1e-9 or abs(P[1] + R[1] - float(a[1])) > 1e-9: F('Projektion: Schatten plus Rest ist nicht a', p['a'])
    if abs(P[0] - p['k'] * float(b[0])) > 1e-9: F('Projektion: k falsch', p['a'])
    hoehe = abs(float(a[0] * b[1] - a[1] * b[0])) / math.sqrt(float(sk(b, b)))          # Abstand der Spitze von der Geraden
    if abs(p['schatten'] ** 2 + hoehe ** 2 - float(sk(a, a))) > 1e-9: F('Projektion: Schattenlänge falsch (Pythagoras)', p['a'])
    if (p['schatten'] > 1e-12) != (sk(a, b) > 0) or (p['schatten'] < -1e-12) != (sk(a, b) < 0): F('Projektion: Vorzeichen des Schattens', p['a'])

# Punktprobe
for p in d['probe']:
    A, u, P = B(p['A']), B(p['u']), B(p['P']); auf = null(kreuz([x - y for x, y in zip(P, A)], u))
    if p['auf'] != auf: F('Punktprobe falsch', '%s auf %s + t %s' % (p['P'], p['A'], p['u']))
    if auf and any(A[i] + Fr(str(p['tw'])) * u[i] != P[i] for i in range(len(A))): F('Punktprobe: t falsch', p['P'])
    for i, t in enumerate(p['t']):
        if (t is None) != (u[i] == 0): F('Punktprobe: t je Komponente', p['P'])
        elif t is not None and not nah(A[i] + Fr(t) * u[i], P[i]): F('Punktprobe: t je Komponente falsch', p['P'])

# Lotfusspunkt
for l in d['lot']:
    A, u, P = B(l['A']), B(l['u']), B(l['P']); AP = [x - y for x, y in zip(P, A)]
    soll = math.sqrt(float(sk(kreuz(AP, u), kreuz(AP, u)))) / math.sqrt(float(sk(u, u)))
    if abs(l['d'] - soll) > 1e-9: F('Abstand Punkt–Gerade falsch', '%s: %s statt %s' % (l['P'], l['d'], soll))
    Fp = [Fr(x).limit_denominator(10**6) for x in l['F']]
    if not null(kreuz([x - y for x, y in zip(Fp, A)], u)): F('Lotfusspunkt liegt nicht auf g', l['P'])
    if any(A[i] + Fr(l['t']).limit_denominator(10**6) * u[i] != Fp[i] for i in range(len(A))): F('Lotfusspunkt: t passt nicht zu F', l['P'])
    if l['uu'] != sk(u, u) or l['c'] != sk([x - y for x, y in zip(A, P)], u) or l['uu'] * Fr(l['t']).limit_denominator(10**6) + l['c'] != 0: F('Lotbedingung falsch', l['P'])
    if any(not nah(f - p, q) for f, p, q in zip(Fp, P, l['PF'])): F('Vektor PF falsch', l['P'])

# Gegenseitige Lage
for g in d['lage']:
    A, u, Bv, v = B(g['A']), B(g['u']), B(g['B']), B(g['v']); L = g['L']; AB = [x - y for x, y in zip(Bv, A)]
    if null(kreuz(u, v)): soll = 'identisch' if null(kreuz(AB, u)) else 'parallel'
    elif len(A) == 2 or sk(AB, kreuz(u, v)) == 0: soll = 'schneidend'
    else: soll = 'windschief'
    wo = '%s: %s + t %s, %s + s %s' % (g['wo'], g['A'], g['u'], g['B'], g['v'])
    if L is None or L['art'] != soll: F('Lage falsch', wo + ': %s statt %s' % (L and L['art'], soll)); continue
    if soll == 'schneidend':
        art, X = loese([[u[i], -v[i], AB[i]] for i in range(len(A))])
        S = [A[i] + X[0] * u[i] for i in range(len(A))]
        if art != 'eine' or not nah(X[0], L['t']) or not nah(X[1], L['s']) or any(not nah(a, b) for a, b in zip(S, L['S'])): F('Schnittpunkt falsch', wo)
    if soll == 'windschief':
        if L['S'] is not None or nah(L['links'], L['rechts']): F('windschief, aber die dritte Gleichung stimmt', wo)
        i, j = L['ij']; k = L['k']
        if sorted([i, j, k]) != [0, 1, 2]: F('windschief: Komponenten', wo)
        for m in (i, j):
            if not nah(A[m] + Fr(L['t']).limit_denominator(10**6) * u[m], Bv[m] + Fr(L['s']).limit_denominator(10**6) * v[m]): F('windschief: t und s lösen die zwei Gleichungen nicht', wo)
        if not nah(L['links'], A[k] + Fr(L['t']).limit_denominator(10**6) * u[k]) or not nah(L['rechts'], Bv[k] + Fr(L['s']).limit_denominator(10**6) * v[k]): F('windschief: dritte Gleichung', wo)

# Bewegung: d² = a t² + b t + c, kleinster Wert durch quadratische Ergänzung
for b in d['bew']:
    dr = [x - y for x, y in zip(B(b['r2']), B(b['r1']))]; dv = [x - y for x, y in zip(B(b['v2']), B(b['v1']))]; N = b['N']
    a_, b_, c_ = sk(dv, dv), 2 * sk(dr, dv), sk(dr, dr)
    if (N['a'], N['b'], N['c']) != (a_, b_, c_): F('Bewegung: Koeffizienten falsch', b['r1'])
    if a_ == 0:
        if N['t'] is not None or abs(N['d'] - math.sqrt(float(c_))) > 1e-9: F('Bewegung mit gleicher Geschwindigkeit', b['r1'])
    else:
        t0 = -b_ / (2 * a_); d2 = c_ - b_ * b_ / (4 * a_)
        if not nah(N['t'], t0) or abs(N['d'] - math.sqrt(float(d2))) > 1e-9: F('Bewegung: kleinster Abstand falsch', '%s: t = %s, d = %s' % (b['r1'], N['t'], N['d']))
    for t, ab in b['ab']:
        T = Fr(str(t)); soll = math.sqrt(float(a_ * T * T + b_ * T + c_))
        if abs(ab - soll) > 1e-9: F('Bewegung: Abstand zur Zeit t falsch', t)
        if ab < N['d'] - 1e-9: F('Bewegung: Abstand kleiner als der kleinste', t)

# Durchstosspunkt
E = d['E18']; EA, Eu, Ev = B(E['A']), B(E['u']), B(E['v'])
for s in d['stoss']:
    Bp, w = B(s['B']), B(s['w']); D = s['D']; wo = '%s: %s + r %s' % (s['wo'], s['B'], s['w'])
    art, X = loese([[w[i], -Eu[i], -Ev[i], EA[i] - Bp[i]] for i in range(3)])
    soll = {'eine': 'schneidet', 'keine': 'parallel', 'viele': 'enthalten'}[art]
    if D['art'] != soll: F('Gerade und Ebene: Lage falsch', wo + ': %s statt %s' % (D['art'], soll)); continue
    if soll == 'schneidet':
        P = [Bp[i] + X[0] * w[i] for i in range(3)]
        if not (nah(X[0], D['r']) and nah(X[1], D['s']) and nah(X[2], D['t'])) or any(not nah(a, b) for a, b in zip(P, D['D'])): F('Durchstosspunkt falsch', wo)
        if any(not nah(EA[i] + X[1] * Eu[i] + X[2] * Ev[i], D['D'][i]) for i in range(3)): F('Durchstosspunkt liegt nicht in der Ebene', wo)
for e in d['epunkt']:
    if any(not nah(EA[i] + Fr(str(e['s'])) * Eu[i] + Fr(str(e['t'])) * Ev[i], e['P'][i]) for i in range(3)): F('Ebenenpunkt falsch', e)

# Parallelprojektion: Bildachsen rechts und oben als Einheitsvektoren, Bild = Skalarprodukte
for q in d['proj3']:
    az, el = math.radians(q['az']), math.radians(q['el'])
    blick = (math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))       # vom Bild zum Betrachter
    rechts = (math.cos(az), math.sin(az), 0.0)
    oben = (blick[1] * rechts[2] - blick[2] * rechts[1], blick[2] * rechts[0] - blick[0] * rechts[2], blick[0] * rechts[1] - blick[1] * rechts[0])   # blick × rechts
    for a, b in ((rechts, rechts), (oben, oben), (blick, blick)):
        if abs(sum(x * y for x, y in zip(a, b)) - 1) > 1e-12: F('proj3: Bildachse kein Einheitsvektor', q)
    if abs(sum(x * y for x, y in zip(rechts, oben))) > 1e-12 or oben[2] < -1e-12: F('proj3: Bildachsen nicht senkrecht oder z zeigt nach unten', q)
    soll = (sum(x * y for x, y in zip(q['p'], rechts)), sum(x * y for x, y in zip(q['p'], oben)))
    if abs(soll[0] - q['q'][0]) > 1e-9 or abs(soll[1] - q['q'][1]) > 1e-9: F('proj3 falsch', '%s: %s statt %s' % (q, q['q'], soll))

# Beispiele der Folien: was die Texte versprechen
b = d['bsp']
if [round(x, 9) for x in d['r8']] != [7, 6, 3] or any(sum(x * x for x in a) != r * r for a, r in zip(b['R8'], (7, 6, 3))): F('Folie 8: Beträge nicht ganz', d['r8'])
if sum(x * x for x in b['A5']) != 25: F('Folie 5: |a| ist nicht 5', b['A5'])
if b['LK']['a'][0] * b['LK']['bk'][1] != b['LK']['a'][1] * b['LK']['bk'][0] or b['LK']['a'][0] * b['LK']['b'][1] == b['LK']['a'][1] * b['LK']['b'][0]: F('Folie 6: Richtungen', b['LK'])
if not (b['P7'][0] < 0 < b['P7'][1]): F('Folie 7: Beispiel nicht im zweiten Quadranten', b['P7'])
arten = [g['L']['art'] for g in d['lage'][:4]]
if arten != ['identisch', 'parallel', 'schneidend', 'windschief']: F('Folie 14: die vier Fälle', arten)
if [s['D']['art'] for s in d['stoss'][:3]] != ['schneidet', 'parallel', 'enthalten']: F('Folie 19: die drei Fälle', '')
for s in d['stoss'][:1]:
    if not (0 < s['D']['r'] <= 2.5): F('Folie 19: Durchstosspunkt ausserhalb des Reglers', s['D'])
l16 = [l for l in d['lot'] if l['P'] == b['L16']['P']][0]
if l16['t'] != 1 or l16['d'] != 5 or l16['F'] != [1, 2]: F('Folie 16: Lot nicht ganzzahlig', l16)
s15 = d['lage'][4]['L']
if not (-2 <= s15['t'] <= 4 and -0.5 <= s15['s'] <= 6 and s15['t'] != s15['s']): F('Folie 15: Schnittpunkt ausserhalb der Regler oder t = s', s15)

h = d['html']; AUF, LOE = d.get('AUF', []), d.get('LOE', [])
def steht(text, wo, wozu):
    if text not in wo: F('Feste Angabe fehlt oder ist anders', wozu + ': ' + text)
def sp(*a): return '\\begin{pmatrix} ' + ' \\\\ '.join(('%g' % x) if not isinstance(x, str) else x for x in a) + ' \\end{pmatrix}'
def pk(*a): return '(' + ' \\mid '.join('%g' % x for x in a) + ')'
if len(AUF) == 19 and len(LOE) == 19:
    # 1
    v = (5 - 1, 4 - 1); steht('\\(%d\\) nach rechts, \\(%d\\) nach oben' % v, LOE[0], 'Lösung 1')
    steht("\\(Q'%s\\) und \\(R'%s\\)" % (pk(3 + v[0], 1 + v[1]), pk(2 + v[0], 3 + v[1])), LOE[0], 'Lösung 1'); steht('\\sqrt{%d^2 + %d^2} = %d' % (v[0], v[1], math.isqrt(v[0] ** 2 + v[1] ** 2)), LOE[0], 'Lösung 1')
    if b['V1']['D'] != [[1, 1], [3, 1], [2, 3]]: F('Auftrag 1 passt nicht zum Dreieck der Folie', b['V1'])
    # 2
    n = sum(1 for x in range(-5, 6) for y in range(-5, 6) if x * x + y * y == 25)
    if n != 12: F('Lösung 2: Anzahl', n)
    steht('Zwölf', LOE[1], 'Lösung 2')
    # 3
    steht('\\sqrt{3^2 + 4^2} = %d\\), nicht \\(3 + 4 = %d' % (math.isqrt(25), 3 + 4), LOE[2], 'Lösung 3')
    # 4
    A, Bq = (-1, 4), (3, 1); AB = (Bq[0] - A[0], Bq[1] - A[1])
    steht('= %s\\) und \\(\\vec{BA} = %s' % (sp(*AB), sp(-AB[0], -AB[1])), LOE[3], 'Lösung 4'); steht('= %d\\).' % math.isqrt(AB[0] ** 2 + AB[1] ** 2), LOE[3], 'Lösung 4')
    steht('A%s\\) und \\(B%s' % (pk(*A), pk(*Bq)), AUF[3], 'Auftrag 4')
    # 5
    f = Fr(-9, 6)
    if f * -4 != 6: F('Lösung 5: nicht kollinear', '')
    steht('\\(%g \\cdot %s = %s\\)' % (float(f), sp(6, -4), sp(-9, 6)), LOE[4], 'Lösung 5'); steht('|\\vec{a}| = %d' % math.isqrt(16 + 9), LOE[4], 'Lösung 5'); steht(sp(4 / 5, -3 / 5), LOE[4], 'Lösung 5')
    # 6
    art, L = loese([[Fr(2), Fr(1), Fr(5)], [Fr(1), Fr(2), Fr(1)]])
    steht('\\(s = %d\\) und \\(t = %d\\)' % (L[0], L[1]), LOE[5], 'Lösung 6'); steht('\\(3s = %d\\)' % (2 * 5 - 1), LOE[5], 'Lösung 6')
    steht(sp(*b['LK']['a']), AUF[5], 'Auftrag 6'); steht(sp(*b['LK']['b']), AUF[5], 'Auftrag 6')
    # 7
    steht('\\sqrt{%d} \\approx %.2f' % (4 + 4, math.sqrt(8)), LOE[6], 'Lösung 7'); steht('\\arctan(%d) = %d^\\circ' % (2 / -2, round(math.degrees(math.atan(-1)))), LOE[6], 'Lösung 7')
    steht('\\varphi = %d^\\circ' % round(phi_soll(-2, 2)), LOE[6], 'Lösung 7')
    steht('\\approx %.2f\\) und \\(a_2 = 4\\sin 150^\\circ = %g' % (4 * math.cos(math.radians(150)), round(4 * math.sin(math.radians(150)), 9)), LOE[6], 'Lösung 7')
    # 8
    a8 = (6, -2, 3); steht('\\sqrt{%d + %d + %d} = %d' % (36, 4, 9, math.isqrt(sum(x * x for x in a8))), LOE[7], 'Lösung 8'); steht('\\dfrac{1}{7} \\cdot ' + sp(*a8), LOE[7], 'Lösung 8'); steht('\\sqrt{3} \\approx %.2f' % math.sqrt(3), LOE[7], 'Lösung 8')
    # 9
    a9 = b['SP']['a']
    for q in ((-3, 4), (3, -4)):
        if a9[0] * q[0] + a9[1] * q[1] != 0: F('Lösung 9: nicht senkrecht', q)
        steht(sp(*q), LOE[8], 'Lösung 9')
    steht('%d \\cdot (-3) + %d \\cdot 4 = 0' % tuple(a9), LOE[8], 'Lösung 9')
    # 10
    A, Bq, C = (0, 0), (6, 2), (5, 5); BA = (A[0] - Bq[0], A[1] - Bq[1]); BC = (C[0] - Bq[0], C[1] - Bq[1])
    steht('(%d) \\cdot (%d) + (%d) \\cdot %d = %d' % (BA[0], BC[0], BA[1], BC[1], BA[0] * BC[0] + BA[1] * BC[1]), LOE[9], 'Lösung 10')
    if BA[0] * BC[0] + BA[1] * BC[1] != 0: F('Lösung 10: kein rechter Winkel bei B', '')
    AB, AC = (6, 2), (5, 5); a2, b2, c2 = 40, 50, (6 - 5) ** 2 + (2 - 5) ** 2
    alpha = math.degrees(math.acos((a2 + b2 - c2) / (2 * math.sqrt(a2 * b2))))
    steht('\\dfrac{%d}{\\sqrt{%d} \\cdot \\sqrt{%d}}\\), also \\(\\alpha \\approx %.2f^\\circ' % (AB[0] * AC[0] + AB[1] * AC[1], a2, b2, alpha), LOE[9], 'Lösung 10')
    # 11
    Fk, s = (30, 40), (5, 0); steht('30 \\cdot 5 + 40 \\cdot 0 = %d\\) J' % (Fk[0] * s[0] + Fk[1] * s[1]), LOE[10], 'Lösung 11'); steht('Betrag \\(%d\\) N' % math.isqrt(30 ** 2 + 40 ** 2), LOE[10], 'Lösung 11')
    steht('nur \\(%d\\) N' % ((Fk[0] * s[0] + Fk[1] * s[1]) / math.hypot(*s)), LOE[10], 'Lösung 11')
    # 12
    P, Q = (0, 4), (4, 2); u = (Q[0] - P[0], Q[1] - P[1]); steht('%s + t \\cdot %s' % (sp(*P), sp(*u)), LOE[11], 'Lösung 12')
    steht('\\(t = 0.5\\) gehört \\(%s\\)' % pk(P[0] + .5 * u[0], P[1] + .5 * u[1]), LOE[11], 'Lösung 12'); steht('\\(t = -1\\) gehört \\(%s\\)' % pk(P[0] - u[0], P[1] - u[1]), LOE[11], 'Lösung 12')
    # 13
    A, u = (1, 2, 3), (2, -1, 2)
    if [Fr(p - a, q) for p, a, q in zip((5, 0, 7), A, u)] != [2, 2, 2]: F('Lösung 13: P', '')
    if Fr(6 - 3, 2) != Fr(3, 2) or Fr(5 - 1, 2) != 2: F('Lösung 13: Q', '')
    steht('geben alle \\(t = 2\\)', LOE[12], 'Lösung 13'); steht('gibt \\(t = 1.5\\)', LOE[12], 'Lösung 13'); steht('%s + t \\cdot %s' % (sp(*A), sp(*u)), AUF[12], 'Auftrag 13')
    # 14
    art, X = loese([[Fr(1), Fr(-1), Fr(0 - 1)], [Fr(1), Fr(0), Fr(3 - 0)], [Fr(0), Fr(-1), Fr(-2 - 2)]])
    if art != 'eine': F('Lösung 14: kein Schnittpunkt', art)
    else: steht('\\(t = %d\\), \\(s = %d\\)' % (X[0], X[1]), LOE[13], 'Lösung 14'); steht('S%s' % pk(1 + X[0], 0 + X[0], 2), LOE[13], 'Lösung 14')
    steht('%s + t \\cdot %s' % (sp(1, 0, 2), sp(1, 1, 0)), AUF[13], 'Auftrag 14'); steht('%s + s \\cdot %s' % (sp(0, 3, -2), sp(1, 0, 1)), AUF[13], 'Auftrag 14')
    # 15
    art, X = loese([[Fr(1), Fr(0), Fr(6)], [Fr(1), Fr(-3), Fr(-2 - 1)]])
    steht('\\(s = %d\\): \\(S%s\\)' % (X[1], pk(X[0], 1 + X[0])), LOE[14], 'Lösung 15'); steht('\\(t = %d\\)' % X[0], LOE[14], 'Lösung 15')
    w15 = math.degrees(math.acos(abs(1 * 0 + 1 * 3) / (math.sqrt(2) * 3))); steht('\\varphi = %d^\\circ' % round(w15), LOE[14], 'Lösung 15')
    if abs(w15 - 45) > 1e-9: F('Lösung 15: Winkel', w15)
    # 16
    t16 = Fr(15, 5); F16 = (2 * t16, t16); PF = (F16[0] - 5, F16[1] - 5)
    steht('5t - 15 = 0\\), also \\(t = %d\\), \\(F%s\\)' % (t16, pk(*F16)), LOE[15], 'Lösung 16'); steht('\\sqrt{%d^2 + (%d)^2} = \\sqrt{%d} \\approx %.2f' % (PF[0], PF[1], PF[0] ** 2 + PF[1] ** 2, math.sqrt(PF[0] ** 2 + PF[1] ** 2)), LOE[15], 'Lösung 16')
    if 2 * PF[0] + PF[1] != 0: F('Lösung 16: nicht senkrecht', PF)
    # 17
    B17 = b['B17']; p1 = [B17['r1'][i] + 4 * B17['v1'][i] for i in (0, 1)]; p2 = [B17['r2'][i] + 4 * B17['v2'][i] for i in (0, 1)]
    steht('\\sqrt{%d} \\approx %.2f' % (sum(x * x for x in B17['v1']), math.hypot(*B17['v1'])), LOE[16], 'Lösung 17')
    if sum(x * x for x in B17['v1']) != sum(x * x for x in B17['v2']): F('Lösung 17: nicht gleich schnell', '')
    steht('in \\(%s\\) und \\(%s\\)' % (pk(*p1), pk(*p2)), LOE[16], 'Lösung 17'); steht('\\sqrt{%d^2 + %d^2} = %d' % (abs(p1[0] - p2[0]), abs(p1[1] - p2[1]), math.isqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)), LOE[16], 'Lösung 17')
    # 18
    for P, name in (((3, 5, 3), 'P'), ((5, 3, 3), 'Q')):
        s = Fr(P[0] - EA[0], Eu[0]); t = Fr(P[1] - EA[1], Ev[1]); zE = EA[2] + s * Eu[2] + t * Ev[2]
        if name == 'P':
            steht('\\(s = %g\\), \\(t = %g\\). Dritte Gleichung: \\(1 + 2 \\cdot %g = %g\\) stimmt' % (s, t, t, zE), LOE[17], 'Lösung 18')
            if zE != P[2]: F('Lösung 18: P liegt nicht in E', zE)
        else:
            steht('\\(s = %g\\), \\(t = %g\\), aber \\(1 + 2 \\cdot %g = %g \\neq 3\\)' % (s, t, t, zE), LOE[17], 'Lösung 18')
            if zE == P[2]: F('Lösung 18: Q liegt in E', zE)
    if (Eu[1], Eu[2], Ev[0]) != (0, 0, 0) or EA != [1, 1, 1]: F('Lösung 18 setzt u = (4, 0, 0), v = (0, 4, 2), A(1|1|1) voraus', E)
    # 19
    art, X = loese([[Fr(1), -Eu[0], -Ev[0], EA[0] - 0], [Fr(0), -Eu[1], -Ev[1], EA[1] - 5], [Fr(-2), -Eu[2], -Ev[2], EA[2] - 7]])
    if art != 'eine': F('Lösung 19: kein Durchstosspunkt', art)
    else: steht('\\(t = %g\\), dann \\(7 - 2r = %g\\), also \\(r = %g\\) und \\(s = %g\\). Durchstosspunkt \\(D%s\\)' % (X[2], 1 + 2 * X[2], X[0], X[1], pk(0 + X[0], 5, 7 - 2 * X[0])), LOE[18], 'Lösung 19')
# Folie 17: die Texte der Schritte nennen K, die beiden Zeiten und den kleinsten Abstand (aus dem Kern gesetzt)
for name in ('z(N.t)', 'z(N.d)', 'z(K.t)', 'z(K.s)', 'punktT(K.S)'):
    if name not in h: F('Folie 17 setzt ihre Zahlen nicht aus dem Kern', name)
k17 = d['lage'][5]['L']; n17 = d['bew'][0]['N']
if (k17['S'], k17['t'], k17['s']) != ([6, 4], 3, 2) or n17['t'] != 2.5 or round(n17['d'], 2) != 1.58: F('Folie 17: Kreuzungspunkt oder kleinster Abstand', (k17, n17))
json.dump(fehler, sys.stdout)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(d), encoding: 'utf8', maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log('python3 fehlgeschlagen:\n' + r.stderr); process.exit(1); }
for (const [art, info] of JSON.parse(r.stdout)) melde(art, info);
console.log(`Vektorgeometrie: ${d.texte.length} Rechenwege, ${d.winkel.length} Winkel, ${d.polar.length + d.kart.length} Polarformen, ${d.zerlege.length} Zerlegungen, ${d.proj.length} Projektionen, ` +
  `${d.probe.length} Punktproben, ${d.lot.length} Lote, ${d.lage.length} Lagen, ${d.stoss.length} Durchstosspunkte, ${d.proj3.length} Projektionen des Raums · Gegenrechnung in python3`);
if (!befunde.size) { console.log('alles stimmt mit python3 überein'); process.exit(0); }
for (const [art, { n, info }] of befunde) console.log(`[${n}×] ${art}: ${info}`);
process.exit(1);
