// Prüft die Zufallsübungen des Leitprogramms «Ebenen im Raum» gegen die Sperrliste und rechnet jede Aufgabe unabhängig
// vom Seitencode nach (HOWTO-leitprogramme §15).
//
//   node scripts/lp/ebenen-im-raum/pruef-sperre.mjs [http://127.0.0.1:8966] [würfe=20000]
//
// Je Typ: (1) der Typ hat Sperrschlüssel (sperr) und Aufgabenschlüssel (schl); (2) roh gewürfelt — wie oft träfe er eine
// feste Aufgabe (zeigt, dass die Liste greift); (3) gewürfelt wie auf der Seite (bis zu 40 Neuwürfe) — kein Treffer;
// (4) kein NaN/undefined in Aufgabe und Lösung; (5) die Liste fegt den Wurfraum nicht leer (verschiedene Aufgaben);
// (6) Gegenrechnung: Sollwerte und Lagen über Normalenvektor und Determinante (die Seite rechnet über die Konstruktion);
// (7) keine hinterlegte falsche Rechnung liefert den Sollwert; (8) Auswahl-Antworten etwa gleich oft.
// Dazu: Jede von Hand aufgezählte feste Aufgabe des Leitprogramms (HAND unten) steht in der maschinellen Liste.
// Braucht einen laufenden Server.
import { chromium } from 'playwright';

const BASIS = process.argv[2] || 'http://127.0.0.1:8966';
const N = +(process.argv[3] || 20000);
// Zweite, von Hand geschriebene Aufstellung fester Ebenen (Spannvektorpaare) und Punktetripel dieses Leitprogramms
const HAND_UV = [
  [[2, 1, 0], [0, 1, 2]], [[2, 1, 0], [4, 2, 0]], [[2, 1, 1], [-1, 3, 2]], [[2, 1, 0], [1, 3, 1]], [[1, 1, 0], [0, 1, 2]], [[8, 0, 0], [0, 4, 2]],   // Clips, Festhalten
  [[1, 0, 2], [0, 2, 1]], [[1, 1, 0], [0, 2, 1]], [[1, 0, 1], [0, 1, 1]], [[6, 0, 0], [0, 4, 1]],                                                 // Kontrollclips
  [[2, 0, 1], [0, 2, 0]], [[2, 0, 1], [4, 0, 2]], [[2, 0, 1], [0, 2, 1]], [[1, 0, -1], [0, 2, 0]], [[6, 0, 0], [0, 5, 2]], [[6, 0, 0], [0, 5, 3]], // Arbeitsbereiche
  [[1, 0, 2], [-1, 2, 1]], [[3, 1, 0], [1, 0, -2]], [[1, 2, 3], [2, 4, 6]], [[2, -1, 4], [-1, 3, 2]], [[3, 0, -2], [0, 4, -2]], [[2, -1, 3], [1, 3, -1]],
  [[1, 0, 2], [0, 1, -1]], [[2, 1, 0], [1, -1, 3]], [[120, 0, 0.2], [0, 80, -0.1]], [[1, 0, 1], [0, 1, -1]], [[3, 0, 0], [0, 6, 0.9]], [[4, 0, 0], [0, 3, 2]],
  [[20, 0, 0], [0, 12, 3]], [[120, 0, 0], [0, 60, 12]],                                                                                        // Kapitelaufgaben
  [[1, 2, 0], [-2, 1, 1]], [[3, 1, 1], [1, 3, -2]], [[3, 0, 1], [1, 1, -1]], [[4, 1, 0], [2, -1, 2]], [[1, 0, 2], [0, 1, 1]], [[8, 0, 0], [0, 6, 0.9]],   // Gesamttest
  [[6, 0, 0], [0, 3, 1.5]],                                                                                                                   // Aufgabe 5e
  [[2, 1, 1], [-1, 2, 3]], [[1, 2, 0], [3, 0, -1]], [[4, 0, 0], [0, 6, 1.5]],                                                                                              // Themenseite 4.3d
];
const HAND_P3 = [
  [[2, 0, 1], [4, 1, 2], [1, 3, 3]], [[1, 1, 0], [2, 3, 1], [4, 2, 3]], [[1, 1, 1], [3, 2, 2], [5, 3, 3]], [[1, 2, 0], [3, 1, 4], [0, 5, 2]],
  [[2, 1, -1], [4, 4, 0], [8, 10, 2]], [[0, 0, 2], [3, 0, 0], [0, 4, 0]], [[1, 1, 2], [3, 0, 5], [2, 4, 1]], [[0, 0, 72], [120, 0, 72.2], [0, 80, 71.9]],
  [[1, -1, 2], [4, 0, 3], [2, 2, 0]], [[1, 2, 0], [3, 3, 1], [0, 4, 3]], [[0, 0, 2], [6, 0, 2], [0, 3, 3.5]],
];
const browser = await chromium.launch();
const page = await browser.newPage();
await page.route('**/vendor/mathjax/**', r => r.abort());
await page.goto(BASIS + '/leitprogramme/ebenen-im-raum.html');
await page.waitForTimeout(800);
const aus = await page.evaluate(([N, HAND_UV, HAND_P3]) => {
  const r = [];
  let S = null;
  const eq = (a, b) => Math.abs(a - b) < 1e-9;
  const kreuz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const skal = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const lin = (A, u, s, v, t) => [0, 1, 2].map(i => A[i] + s * u[i] + t * v[i]);
  const gleich = (a, b) => eq(a[0], b[0]) && eq(a[1], b[1]) && eq(a[2], b[2]);
  const null3 = a => eq(a[0], 0) && eq(a[1], 0) && eq(a[2], 0);
  // Gegenrechnung je Typ: gibt null zurück, wenn die Aufgabe stimmt, sonst einen Text
  const GEGEN = {
    'ebenenpunkt': A => null3(kreuz(A.u, A.v)) ? 'kollinear' : gleich(A.P, lin(A.A, A.u, A.s, A.v, A.t)) ? null : 'Punkt falsch',
    'spannt-auf': A => (null3(kreuz(A.u, A.v)) === (A.lage === 'sind kollinear')) ? null : 'Lage falsch',
    'spannvektoren': A => null3(kreuz(A.AB, A.AC)) ? 'Punkte auf einer Geraden' : gleich(A.AB, sub(A.B, A.A)) && gleich(A.AC, sub(A.C, A.A)) ? null : 'Vektor falsch',
    'drei-punkte': A => (null3(kreuz(sub(A.B, A.A), sub(A.C, A.A))) === (A.lage === 'liegen auf einer Geraden')) && !gleich(A.A, A.B) && !gleich(A.A, A.C) && !gleich(A.B, A.C) ? null : 'Lage falsch',
    'punktprobe': A => { const n = kreuz(A.u, A.v), X = lin(A.A, A.u, A.s, A.v, A.t);
      if (null3(n)) return 'kollinear';
      if (!eq(X[0], A.P[0]) || !eq(X[1], A.P[1])) return 's, t lösen x und y nicht';
      if (eq(A.u[0] * A.v[1] - A.u[1] * A.v[0], 0)) return 'x und y bestimmen s, t nicht eindeutig';
      return eq(skal(n, sub(A.P, A.A)), 0) === (A.lage === 'liegt in E') ? null : 'Lage falsch'; },
    'komponente': A => { const n = kreuz(A.u, A.v);
      if (null3(n) || eq(A.u[0] * A.v[1] - A.u[1] * A.v[0], 0)) return 'nicht eindeutig';
      return eq(skal(n, sub(A.P, A.A)), 0) && eq(A.P[2], A.soll) ? null : 'z falsch'; },
    'durchstoss': A => { const n = kreuz(A.u, A.v), nd = skal(n, A.d);
      if (null3(n) || eq(nd, 0)) return 'kein Durchstosspunkt';
      const rr = skal(n, sub(A.A, A.Q)) / nd, D = [0, 1, 2].map(i => A.Q[i] + rr * A.d[i]);
      return eq(rr, A.r) && gleich(D, A.D) && gleich(D, lin(A.A, A.u, A.s, A.v, A.t)) && A.r !== 0 ? null : 'r oder D falsch'; },
    'lage-ge': A => { const n = kreuz(A.u, A.v), nd = skal(n, A.d), nq = skal(n, sub(A.Q, A.A));
      if (null3(n) || null3(A.d)) return 'entartet';
      const l = !eq(nd, 0) ? 'durchstösst E in einem Punkt' : eq(nq, 0) ? 'liegt in E' : 'ist echt parallel zu E';
      return l === A.lage ? null : 'Lage falsch'; },
    'lage-ee': A => { const n = kreuz(A.u, A.v);
      if (null3(n) || null3(kreuz(A.p, A.q))) return 'entartet';
      const par = eq(skal(n, A.p), 0) && eq(skal(n, A.q), 0);
      const l = !par ? 'schneiden sich in einer Geraden' : eq(skal(n, sub(A.B, A.A)), 0) ? 'sind identisch' : 'sind echt parallel';
      return l === A.lage ? null : 'Lage falsch'; },
    'dachhoehe': A => A.x > 0 && A.x < A.b && A.y > 0 && A.y < A.l && eq(A.soll, A.h0 + A.dz * A.y / A.l) && eq(A.u[0], A.b) && eq(A.v[1], A.l) && eq(A.v[2], A.dz) ? null : 'Höhe falsch',
    'unter-dach': A => { const s = A.P[0] / A.b, t = A.P[1] / A.l, inE = eq(A.P[2], A.h0 + A.dz * t), drin = s >= -1e-9 && s <= 1 + 1e-9 && t >= -1e-9 && t <= 1 + 1e-9;
      const l = !inE ? 'liegt nicht in der Ebene' : drin ? 'liegt auf der Dachfläche' : 'liegt in der Ebene, aber neben dem Dach';
      return l === A.lage ? null : 'Lage falsch'; },
    'schraeg': A => { const P0 = [0, 0, A.h0], n = kreuz(A.u, A.v), nd = skal(n, A.d);
      if (null3(n) || eq(nd, 0) || !eq(A.Q[2], 0)) return 'kein Treffpunkt oder Start nicht am Boden';
      const rr = skal(n, sub(P0, A.Q)) / nd, T = [0, 1, 2].map(i => A.Q[i] + rr * A.d[i]), s = T[0] / A.u[0], t = T[1] / A.v[1];
      if (!gleich(T, A.T) || !gleich(T, lin(P0, A.u, s, A.v, t)) || rr <= 0) return 'T falsch';
      if (eq(s, 0) || eq(s, 1) || eq(t, 0) || eq(t, 1)) return 'Treffpunkt auf dem Rand';
      const l = s > 0 && s < 1 && t > 0 && t < 1 ? 'liegt auf der Fläche' : 'liegt neben der Fläche';
      return l === A.lage ? null : 'Lage falsch'; },
  };
  document.querySelectorAll('.uebung[data-typ]').forEach(box => {
    const t = box.__typ, typ = box.dataset.typ; S = box.__sperre;
    const e = { typ, schl: !!t.schl && !!t.sperr, roh: 0, seite: 0, kaputt: 0, gegen: 0, gegenText: '', sonder: 0, verschieden: new Set(), lage: {}, null0: 0 };
    if (!e.schl) { r.push(e); return; }
    for (let k = 0; k < N; k++) {
      let A = t.neu();
      if (S.indexOf(t.sperr(A)) >= 0) e.roh++;
      for (let v = 0; v < 40 && S.indexOf(t.sperr(A)) >= 0; v++) A = t.neu();
      if (S.indexOf(t.sperr(A)) >= 0) e.seite++;
      if (/NaN|undefined|Infinity|\[object/.test(A.text + ' ' + t.loesung(A))) e.kaputt++;
      const g = GEGEN[typ] ? GEGEN[typ](A) : 'keine Gegenrechnung';
      if (g) { e.gegen++; e.gegenText = g + ': ' + JSON.stringify(A).slice(0, 200); }
      if (A.falsch && typeof A.soll === 'number' && A.falsch.some(x => Math.abs(x[0] - A.soll) <= 0.07)) e.sonder++;
      if (A.falsch && A.P && Array.isArray(A.falsch[0][0]) && A.falsch.some(x => gleich(x[0], A.P))) e.sonder++;
      if (t.pruefen(A, Object.fromEntries(Object.entries(t.eingabe(A)).map(([f, w]) => [f, isNaN(+w) ? w : +w]))) !== null) e.null0++;   // richtige Eingabe gilt als richtig
      // H1 der Prüfung (27.12.2026): Ein Vektorpaar, das dieselbe Ebene aufspannt, darf keine Diagnose «falsch» ohne
      // den Zusatz bekommen, dass es die Ebene auch aufspannt und nur nicht verlangt ist; ein Paar, das sie nicht
      // aufspannt, darf diesen Zusatz nicht tragen.
      if (typ === 'spannvektoren') for (const f of A.falsch) {
        const n = kreuz(A.AB, A.AC), spannt = !null3(kreuz(f[0], f[1])) && eq(skal(n, f[0]), 0) && eq(skal(n, f[1]), 0);
        const sagtEs = /spannen die Ebene auf|stimmen, stehen aber/.test(f[2]);
        if (spannt !== sagtEs) { e.gegen++; e.gegenText = 'Diagnose passt nicht zur Rechnung: ' + f[2].slice(0, 80) + ' ' + JSON.stringify([A.A, A.B, A.C]); }
      }
      if (A.lage) e.lage[A.lage] = (e.lage[A.lage] || 0) + 1;
      e.verschieden.add(t.schl(A));
    }
    e.verschieden = e.verschieden.size;
    r.push(e);
  });
  const vs = v => v.map(String).join(',');
  const fehlt = [];
  HAND_UV.forEach(p => { const k = 'uv:' + [vs(p[0]), vs(p[1])].sort().join('|'); if (S.indexOf(k) < 0) fehlt.push(k); });
  HAND_P3.forEach(p => { const k = 'p3:' + p.map(vs).sort().join('|'); if (S.indexOf(k) < 0) fehlt.push(k); });
  return { r, sperre: S.length, fehlt };
}, [N, HAND_UV, HAND_P3]);
await browser.close();
let fehler = 0;
for (const e of aus.r) {
  const lw = Object.values(e.lage), nl = lw.length;
  const lageGut = !nl || (Math.min(...lw) / N > (nl === 2 ? 0.44 : 0.29) && Math.max(...lw) / N < (nl === 2 ? 0.56 : 0.38));
  const gut = e.schl && e.seite === 0 && e.kaputt === 0 && e.gegen === 0 && e.sonder === 0 && e.null0 === 0 && e.verschieden >= 20 && lageGut;
  if (!gut) fehler++;
  console.log(`${gut ? '[OK]    ' : '[FEHLER]'} ${e.typ.padEnd(14)} ${N} Würfe · roh gesperrt ${e.roh} · auf der Seite gesperrt ${e.seite} · kaputt ${e.kaputt} · Gegenrechnung falsch ${e.gegen} · Fehlwert = Sollwert ${e.sonder} · verschieden ${e.verschieden}` +
    (nl ? ' · ' + Object.entries(e.lage).map(([k, v]) => `${k} ${(v / N * 100).toFixed(1)} %`).join(', ') : '') + (e.gegenText ? '\n           ' + e.gegenText : ''));
}
if (aus.fehlt.length) { fehler++; console.log('[FEHLER] feste Aufgaben (HAND) fehlen in der maschinellen Sperrliste:\n           ' + aus.fehlt.join('\n           ')); }
else console.log(`[OK]     alle ${HAND_UV.length + HAND_P3.length} von Hand aufgezählten festen Aufgaben stehen in der maschinellen Sperrliste (${aus.sperre} Schlüssel)`);
console.log(fehler ? `\n${fehler} Problem(e).` : `\nSPERRLISTE UND GEGENRECHNUNG BESTANDEN (${aus.r.length} Typen × ${N} Würfe)`);
process.exit(fehler ? 1 : 0);
