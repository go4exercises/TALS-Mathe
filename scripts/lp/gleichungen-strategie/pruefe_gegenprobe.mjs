// Gegenproben zu den zwei HOCH-Befunden der Prüfung vom 26.12.2026 und zur Verteilung der Übung «Potenzgleichung».
//   node scripts/lp/gleichungen-strategie/pruefe_gegenprobe.mjs [Würfe = 20000]
// 1. Wertetabelle (Simulation 4, H1): jede Gleichung × jeder Step × jeder Start von −8 bis 8 im Raster des Steps.
//    In keiner Zelle steht «0» für einen Wert, der nicht null ist; wo f(x) nicht null ist, unterscheiden sich die
//    Anzeigen «links» und «rechts»; in zwei Nachbarzeilen mit Vorzeichenwechsel tragen die angezeigten f-Werte
//    verschiedene Vorzeichen; grün (wt-null) ist eine Zeile nur bei exakter Gleichheit. Gerechnet wird hier neu.
// 2. Übung «Methode wählen» (H2): Für jede gewürfelte Exponentialgleichung a · b^x = e wird unabhängig vom Seitenskript
//    entschieden, ob e/a und b Potenzen derselben ganzen Basis sind (b^j = c^i mit kleinen ganzen i, j). Dann muss die
//    Musterantwort «Exponenten vergleichen» sein, sonst «logarithmieren». Beide Fälle etwa gleich oft (35–65 %).
// 3. Übung «Potenzgleichung» (M5): Zahl der verschiedenen Aufgaben je Fall; «gerader Exponent > 2, zwei Lösungen»
//    braucht mindestens 8 verschiedene, und keine Aufgabe kommt öfter als in 4 % der Würfe.
// Braucht keinen Server (file://). Exit 1 bei einem Fehler.
import { chromium } from 'playwright';
import path from 'node:path';
const W = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..', '..');
const N = +(process.argv[2] || 20000);
const fehler = [];
const b = await chromium.launch(); const p = await b.newPage();
p.on('pageerror', e => fehler.push('JS: ' + e.message));
await p.goto('file://' + W + '/leitprogramme/gleichungen-strategie.html');
await p.waitForFunction(() => window.__lpTypen && document.getElementById('sim4').__tabelle);

// ---- 1. Tabelle
const F = [x => x * x - 2 ** x, x => x ** 3 - (3 * x + 1), x => x === 0 ? NaN : 4 / x - 2 ** x];
const zahl = t => t === 'nicht definiert' ? NaN : +t.replace('−', '-');
let lagen = 0, zellen = 0;
for (let g = 0; g < 3; g++) for (const step of [1, 0.1, 0.01]){
  const starts = []; for (let i = Math.round(-8 / step); i <= Math.round(8 / step); i++) starts.push(Math.round(i * step * 1e6) / 1e6);
  const R = await p.evaluate(([g, step, starts]) => starts.map(st => { document.getElementById('sim4').__tabelle(g, st, step);
    return [...document.querySelectorAll('#sim4 table.wt tbody tr')].map(tr => [tr.className, +tr.dataset.x, ...[...tr.cells].slice(1).map(c => c.textContent)]); }), [g, step, starts]);
  R.forEach((rows, k) => { lagen++;
    rows.forEach((r, i) => { zellen += 3;
      const [cls, x, lt, rt, ft] = r, f = F[g](x), wo = `Gleichung ${g + 1}, Step ${step}, Start ${starts[k]}, x = ${x}`;
      if (isNaN(f)) { if (ft !== 'nicht definiert') fehler.push(wo + ': f nicht definiert, Anzeige ' + ft); return; }
      const exakt = Math.abs(f) < 1e-9;
      if ((ft === '0' || ft === '−0') !== exakt) fehler.push(`${wo}: f = ${f}, Anzeige «${ft}»`);
      if (!exakt && lt === rt) fehler.push(`${wo}: links und rechts gleich angezeigt («${lt}»), f = ${f}`);
      if (!exakt && Math.sign(zahl(ft)) !== Math.sign(f)) fehler.push(`${wo}: Vorzeichen der Anzeige «${ft}» falsch (f = ${f})`);
      if (!exakt && Math.abs(zahl(ft) - f) > 0.00051) fehler.push(`${wo}: Anzeige «${ft}» weicht ab von f = ${f}`);
      if ((cls === 'wt-null') !== exakt) fehler.push(`${wo}: Klasse «${cls}», f = ${f}`);
      const n = rows[i + 1];
      if (n && cls === 'wt-wechsel' && n[0] === 'wt-wechsel' && f * F[g](n[1]) < 0 && Math.sign(zahl(ft)) === Math.sign(zahl(n[4]))) fehler.push(`${wo}: Wechsel in der Anzeige nicht sichtbar («${ft}», «${n[4]}»)`);
      if (n && !exakt && Math.abs(F[g](n[1])) >= 1e-9 && f * F[g](n[1]) < 0 && !(cls === 'wt-wechsel' && n[0] === 'wt-wechsel')) fehler.push(`${wo}: Vorzeichenwechsel nicht markiert`);
    }); });
}
console.log(`${fehler.length ? '[FEHLER]' : '[OK]    '} Wertetabelle: ${lagen} Lagen (3 Gleichungen × 3 Steps × alle Starts), ${zellen} Zellen — keine gerundete 0, jeder Wechsel sichtbar`);
await p.evaluate(() => document.getElementById('sim4').__tabelle(0, -3, 1));

// ---- 2. Methode, 3. Potenz
const D = await p.evaluate(N => { const aus = { methode: [], potenz: [] };
  for (const k of ['methode', 'potenz']) for (let i = 0; i < N; i++){ const T = __lpTypen[k], A = __lpWurf(T); aus[k].push([T.schl(A), k === 'methode' ? A.m : A.L.length, A.n || 0]); }
  return aus; }, N);
const vorher = fehler.length;
function vergleichbar(bb, c){ for (let i = 1; i <= 12; i++) for (let j = 1; j <= 40; j++){ const l = bb ** j, r = c ** i; if (l === r) return true; if (l > 1e15 && r > 1e15) break; } return false; }
let ex = 0, vgl = 0;
for (const [s, m] of D.methode){
  const k = s.split('|'); if (k[0] !== 'ex') { if (m === 'Exponenten vergleichen' || m === 'logarithmieren') fehler.push(`methode ${s}: ${m}`); continue; }
  ex++; const a = +k[1], bb = +k[2], c = +k[4] / a;
  if (!Number.isInteger(c)) { fehler.push(`methode ${s}: rechte Seite nicht durch ${a} teilbar`); continue; }
  const soll = vergleichbar(bb, c) ? 'Exponenten vergleichen' : 'logarithmieren';
  if (soll === 'Exponenten vergleichen') vgl++;
  if (m !== soll) fehler.push(`methode ${s}: Musterantwort «${m}», gerechnet «${soll}»`);
}
const anteil = vgl / ex;
if (anteil < 0.35 || anteil > 0.65) fehler.push(`methode: «Exponenten vergleichen» in ${(100 * anteil).toFixed(1)} % der Exponentialgleichungen (soll 35–65 %)`);
console.log(`${fehler.length > vorher ? '[FEHLER]' : '[OK]    '} Methode: ${N} Würfe, davon ${ex} Exponentialgleichungen — ${vgl} «Exponenten vergleichen» (${(100 * anteil).toFixed(1)} %), ${ex - vgl} «logarithmieren»; jede Musterantwort nachgerechnet`);
const v2 = fehler.length, faelle = {}, zaehl = new Map();
for (const [s, anz, n] of D.potenz){ const f = (n % 2 ? 'ungerade' : n === 2 ? 'n = 2' : 'gerade > 2') + ', ' + anz + ' Lös.'; (faelle[f] = faelle[f] || new Set()).add(s); zaehl.set(s, (zaehl.get(s) || 0) + 1); }
const max = Math.max(...zaehl.values()) / N;
if ((faelle['gerade > 2, 2 Lös.'] || new Set()).size < 8) fehler.push('potenz: zu wenige Aufgaben mit geradem Exponenten > 2 und zwei Lösungen');
if (max > 0.04) fehler.push(`potenz: häufigste Aufgabe ${(100 * max).toFixed(1)} %`);
console.log(`${fehler.length > v2 ? '[FEHLER]' : '[OK]    '} Potenzgleichung: ${zaehl.size} verschiedene, häufigste ${(100 * max).toFixed(1)} % — ` + Object.entries(faelle).map(([k, v]) => `${k}: ${v.size}`).sort().join(' · '));
await b.close();
if (fehler.length){ console.log(fehler.slice(0, 30).join('\n')); console.log(`\n${fehler.length} Fehler`); process.exit(1); }
console.log('\nGEGENPROBEN BESTANDEN');
