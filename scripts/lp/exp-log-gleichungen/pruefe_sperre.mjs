// Gleicht die Zufallsübungen maschinell mit allen GESTELLTEN festen Aufgaben ab (HOWTO-leitprogramme §15, Sperrliste).
//
//   node scripts/lp/exp-log-gleichungen/pruefe_sperre.mjs [Würfe je Typ = 20000]          prüfen
//   node scripts/lp/exp-log-gleichungen/pruefe_sperre.mjs --fuellen                        SPERRE_NF in seite.js neu füllen
//
// Verfahren (seit der Prüfung vom 26.12.2026, Seite M1/M2) — Vergleich in NORMALFORM statt in Schreibweise:
// Die Seite rechnet zu jeder Gleichung einen Abdruck (window.__lpSperre.abdruck in seite.js): «links − rechts» wird an
// zwölf festen Stellen ausgewertet, das Vorzeichen wird normiert. Der Abdruck ist darum gleich für vertauschte Seiten
// (3^x = 2^{x+1} und 2^{x+1} = 3^x), andere Basis-Schreibweise (9^x und 3^{2x}) und umgestellte Glieder
// (lg(x − 3) = 1 − lg(x) und lg(x) + lg(x − 3) = 1). Vielfache gelten NICHT als gleich: 2^{x+3} + 2^x = 72 und
// 2^{x+1} − 2^x = 8 sind verschiedene Aufgaben, obwohl beide auf 2^x = 8 führen.
// Gestellt ist (nicht jeder Zwischenschritt, sonst bleiben den Übungen nur hässliche Fälle):
//   Seite        jede Gleichung im Aufgabentext der Testaufgaben (.frage .txt, ohne Lösung); in «Festhalten» und
//                «Häufiger Fehler» je Absatz die erste Gleichung
//   Umformer     Aufgabentext und Ausgangsgleichung (Knoten a) jeder Aufgabe
//   Clips        je Szene die erste Formel, die eine Gleichung ist; in den Kontrollclips zusätzlich jede Frage
//   PDFs         jede Gleichung in gesamttest.tex; aus dem Bewertungspaket die Beispielgleichungen zu G8
//   Themenseite  schwerpunkt/s2-2b-…: je Absatz, Listenpunkt, Tabellenzelle und Frage die erste Gleichung (ohne Lösungen),
//                dazu die Clips der Themenseite (clips/s2-2b-*.json ohne -lp-)
//   Fremde Tests gesamttest.tex der vorausgesetzten Leitprogramme (logarithmen, gleichungen-strategie, potenzen-wurzeln,
//                exp-log-funktionen): jede Gleichung
// Typen ohne Gleichung (Rücksubstitution, Sachaufgabe) tragen einen Schlüssel; die festen Schlüssel stehen von Hand in
// SPERRE_S (seite.js) und hier in FEST_S, mit Quelle.
// Der Prüflauf würfelt über den echten Knopf («Neue Zahlen»), also mit Sperre; Treffer müssen 0 sein. Zusätzlich misst er
// OHNE Sperre, welcher Anteil der Würfe gesperrt würde: Ein Typ, dem die Sperre mehr als die Hälfte nimmt, ist ein Fehler.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
const HIER = path.dirname(new URL(import.meta.url).pathname);
const W = path.resolve(HIER, '..', '..', '..');
const FUELLEN = process.argv.includes('--fuellen');
const N = +(process.argv.slice(2).find(a => /^\d+$/.test(a)) || 20000);
const LP = W + '/leitprogramme/exp-log-gleichungen.html';
const TS = W + '/schwerpunkt/s2-2b-exponential-logarithmische-gleichungen.html';
const DL = W + '/downloads/leitprogramme/';

const FEST_S = {
  'rs|3|-3|9': 'Kontrollclip 3, Frage 2', 'rs|5|1|25': 'Kontrollclip 3, Frage 4',
  'sach|w|4000|2.5|5000': 'Clip 5 und Festhalten 5', 'sach|w|2500|1.5|3000': 'Aufgabe 5c', 'sach|w|6000|2|7000': 'Gesamttest G10',
  'sach|w|12000|3|15000': 'Umformer 5, Aufgabe 6',
};

// Formel → Stücke, die je eine Gleichung sein können (Ketten, Zeilen von aligned, «oder», Aufzählungen)
const stuecke = tex => String(tex).replace(/\\begin\{aligned\}|\\end\{aligned\}/g, ' ').replace(/&/g, ' ')
  .split(/\\\\|\\Rightarrow|\\Leftrightarrow|\\iff|\\q?quad|\\text\{[^}]*\}|;|,\s|\\ \\ |\\mid/)
  .map(t => t.replace(/[.;,:]\s*$/, '').trim()).filter(t => /=/.test(t));
const formelnIn = text => [...String(text).matchAll(/\\\(([\s\S]*?)\\\)|\\\[([\s\S]*?)\\\]|\$([^$]+)\$/g)].map(m => m[1] || m[2] || m[3]);

// ---- 1) Feste Aufgaben einsammeln: Liste [Quelle, TeX, nurErste?]
const roh = [];   // [quelle, [stück, …]] — je Eintrag zählt das erste Stück mit Abdruck (alle = false) oder jedes (alle = true)
const dazu = (quelle, tex, alle) => { const s = stuecke(tex); if (s.length) roh.push([quelle, s, !!alle]); };

const b = await chromium.launch();
{
  const p0 = await b.newPage();
  await p0.route('**/vendor/mathjax/**', r => r.abort());
  await p0.goto('file://' + LP); await p0.waitForTimeout(400);
  const g = await p0.evaluate(() => ({
    fragen: [...document.querySelectorAll('.test .frage .txt')].map(e => e.textContent),
    fest: [...document.querySelectorAll('.merk p, .merk li, .merk td, .warn p, .warn li')].map(e => e.textContent),
    umf: [...document.querySelectorAll('figure.umformer')].flatMap(f => (f.__aufgaben || []).flatMap(A => [A.text || '', '\\(' + A.k.a.z + '\\)'])),
  }));
  await p0.close();
  if (!g.fragen.length || !g.umf.length){ console.log('Seite: keine Aufgaben gefunden'); process.exit(2); }
  for (const t of g.fragen) for (const f of formelnIn(t)) dazu('Seite, Aufgabe', f, true);
  for (const t of g.fest){ const s = formelnIn(t).flatMap(stuecke); if (s.length) roh.push(['Seite, Festhalten', s, false]); }
  for (const t of g.umf) for (const f of formelnIn(t)) dazu('Umformer', f, true);
}
{
  const p0 = await b.newPage();
  await p0.route('**/vendor/mathjax/**', r => r.abort());
  await p0.goto('file://' + TS); await p0.waitForTimeout(400);
  const t = await p0.evaluate(() => [...document.querySelectorAll('main p, main li, main td, main h3, main .mc-frage, main .eingabe-row, p, li, td, h3')]
    .filter(e => !e.closest('.loesung-body, .mc-loesung, .mc-antwort, nav, footer, script'))
    .map(e => [...e.childNodes].filter(k => k.nodeType === 3 || !/^(UL|OL|TABLE|DIV|P)$/.test(k.nodeName)).map(k => k.textContent).join(' ')));
  await p0.close();
  let n = 0;
  for (const x of new Set(t)){ const s = formelnIn(x).flatMap(stuecke); if (s.length){ roh.push(['Themenseite', s, false]); n++; } }
  if (n < 20){ console.log('Themenseite: nur ' + n + ' Absätze mit Gleichung gefunden'); process.exit(2); }
}
for (const f of fs.readdirSync(W + '/clips').filter(f => /^s2-2b-.*\.json$/.test(f)).sort()){
  const d = JSON.parse(fs.readFileSync(W + '/clips/' + f, 'utf8')), eigen = /-lp-/.test(f);
  for (const sz of d.szenen || []){
    const s = (sz.elemente || []).filter(e => e.typ === 'formel' || e.typ === 'notiz').flatMap(e => e.typ === 'formel' ? stuecke(e.text) : [...String(e.text).matchAll(/@([^@]+)@/g)].flatMap(m => stuecke(m[1])));
    if (s.length) roh.push([(eigen ? 'Clip ' : 'Themenseiten-Clip ') + f.replace(/^s2-2b-(lp-)?|\.json$/g, ''), s, false]);
  }
  for (const fr of d.fragen || []) for (const key of ['formel', 'text']) if (fr[key]) dazu('Kontrollfrage ' + f.replace(/^s2-2b-lp-|\.json$/g, ''), fr[key], true);
}
const tex = f => fs.readFileSync(f, 'utf8').replace(/^%.*$/gm, '');
const eigenTest = tex(DL + 'exp-log-gleichungen/gesamttest.tex');
for (const f of formelnIn(eigenTest.slice(eigenTest.indexOf('\\lpteil')))) dazu('Gesamttest', f, true);
{ const bp = tex(DL + 'exp-log-gleichungen/bewertungspaket.tex'), a = bp.indexOf('\\begin{lpaufgabe}{G8}'), e = bp.indexOf('\\end{lpaufgabe}', a);
  for (const f of formelnIn(bp.slice(a, e))) dazu('Bewertungspaket G8', f, true); }
for (const lp of ['logarithmen', 'gleichungen-strategie', 'potenzen-wurzeln', 'exp-log-funktionen']){
  const pf = DL + lp + '/gesamttest.tex';
  if (!fs.existsSync(pf)){ console.log('[HINWEIS] ' + lp + '/gesamttest.tex fehlt'); continue; }
  const t = tex(pf); for (const f of formelnIn(t.slice(Math.max(0, t.indexOf('\\lpteil'))))) dazu('Gesamttest ' + lp, f, true);
}

// ---- 2) Abdrücke in der Seite rechnen, würfeln
const p = await b.newPage();
await p.route('**/vendor/mathjax/**', r => r.abort());
const fehler = [];
p.on('pageerror', e => fehler.push(String(e)));
await p.goto('file://' + LP); await p.waitForTimeout(500);

const MUSS = ['4^{x-1} = 64', '8^{x+1} = 4^{x+3}', '2^{x+1} = 2^{3x-5}', '5 \\cdot 2^{x} = 60', '2^{x+1} = 3^{x}', '5^{x+1} + 5^{x} = 150',
  '\\log_2(x) + \\log_2(x - 6) = 4', '\\lg(x) + \\lg(x - 9) = 1', '9^{2x-1} = 27', '27^{x} = 9^{x+1}', '\\log_4(3x - 5) = 2', '\\lg(x) + \\lg(x - 15) = 2',
  '5^{x} = 3^{x+1}', '2 \\cdot 7^{x} = 30', '5^{2x} - 30 \\cdot 5^{x} + 125 = 0', '3^{x} = -27',
  // in anderer Schreibweise als gestellt (das ist der Sinn der Normalform):
  '3^{x} = 2^{x+1}', '3^{x+1} = 5^{x}', '25^{x} + 125 = 30 \\cdot 5^{x}', '\\lg(x - 9) = 1 - \\lg(x)', '3^{2x} + 27 = 12 \\cdot 3^{x}',
  // Themenseite und vorausgesetzte Leitprogramme (Messungen der Prüfung):
  '\\log_2(x - 3) + \\log_2(x + 4) = 3', '1.2^{x} = 5', '\\lg(x - 4) = 1', '2^{x} = -8', '5^{x} = -25', '2^{x+3} - 2^{x} = 63'];
const GLEICH = [['3^x = 2^{x+1}', '2^{x+1} = 3^{x}'], ['9^x - 12 \\cdot 3^x = -27', '3^{2x} - 12 \\cdot 3^{x} + 27 = 0'], ['\\lg(x - 3) = 1 - \\lg(x)', '\\lg(x) + \\lg(x - 3) = 1'],
  ['\\log_{2}(x - 1) = 3', '\\log_2\\left(x - 1\\right) - 3 = 0'], ['12\\,000 \\cdot 1.03^n = 15\\,000', '15000 = 12000 \\cdot 1.03^{t}']];
const VERSCHIEDEN = [['2^{x+3} + 2^x = 72', '2^{x+1} - 2^x = 8'], ['2^x = 8', '2^x = 81'], ['2^x = 8', '2^x = -8'], ['\\lg(x) = 1', '\\lg(x) = -1'], ['3^{x+1} = 9', '3^{x-1} = 9'], ['\\lg(x) + \\lg(x - 3) = 1', '\\lg(x) + \\lg(x + 3) = 1']];

const erg = await p.evaluate(({ N, FUELLEN, roh, MUSS, GLEICH, VERSCHIEDEN }) => {
  const S = window.__lpSperre, fest = {}, ohne = [];
  for (const [q, s, alle] of roh){
    let n = 0;
    for (const t of s){ const a = S.abdruck(t); if (a){ (fest[a] = fest[a] || []).push([q, t]); n++; if (!alle) break; } }
    if (!n && /\^|\\l[og]/.test(s.join(' ')) && /[xnt]/.test(s.join(' '))) ohne.push(q + ': ' + s[0]);
  }
  const muss = MUSS.filter(t => !fest[S.abdruck(t)]);
  const gleich = GLEICH.filter(([a, c]) => !S.abdruck(a) || S.abdruck(a) !== S.abdruck(c)).map(x => x.join('  ≠  '));
  const versch = VERSCHIEDEN.filter(([a, c]) => !S.abdruck(a) || !S.abdruck(c) || S.abdruck(a) === S.abdruck(c)).map(x => x.join('  =  '));
  const aus = {};
  document.querySelectorAll('.uebung[data-typ]').forEach(box => {
    const T = box.__typ, typ = box.dataset.typ, zahl = {}, treffer = {}, schl = {}; let gesperrt = 0, ohneAbdruck = 0, hatGl = false;
    for (let i = 0; i < N; i++){          // ohne Sperre: Was nähme die Liste weg?
      const A = T.neu(); if (!A.gl) continue; hatGl = true;
      const a = S.abdruck(A.gl); if (!a) ohneAbdruck++; else if (fest[a]) gesperrt++;
    }
    for (let i = 0; i < N && !FUELLEN; i++){   // über den echten Knopf: mit Sperre
      box.querySelector('.ue-neu').click(); const A = box.__aufgabe;
      const k = S.kennung(T, A); zahl[k] = (zahl[k] || 0) + 1;
      if (A.gl){ const a = S.abdruck(A.gl); if (a && fest[a]) treffer[A.gl] = fest[a][0].join(': '); }
      if (T.schl){ const s = T.schl(A); if (S.s.indexOf(s) >= 0) schl[s] = 1; }
    }
    const top = Object.keys(zahl).sort((x, y) => zahl[y] - zahl[x])[0];
    aus[typ] = { hatGl, gesperrt, ohneAbdruck, versch: Object.keys(zahl).length, top: top ? zahl[top] : 0, treffer, schl: Object.keys(schl) };
  });
  return { fest, ohne, muss, gleich, versch, aus, nf: S.nf, s: S.s };
}, { N, FUELLEN, roh, MUSS, GLEICH, VERSCHIEDEN });
await b.close();
if (fehler.length){ console.log('JS-Fehler: ' + fehler.join(' | ')); process.exit(2); }

// Gegenprobe des Prüfers selbst
if (erg.gleich.length){ console.log('NORMALFORM ERKENNT GLEICHE AUFGABEN NICHT: ' + erg.gleich.join(' | ')); process.exit(2); }
if (erg.versch.length){ console.log('NORMALFORM WIRFT VERSCHIEDENE AUFGABEN ZUSAMMEN: ' + erg.versch.join(' | ')); process.exit(2); }
if (erg.muss.length){ console.log('PRÜFER FINDET FESTE GLEICHUNGEN NICHT: ' + erg.muss.join(' | ')); process.exit(2); }

const alle = Object.keys(erg.fest).sort();
if (FUELLEN){
  const js = fs.readFileSync(HIER + '/seite.js', 'utf8');
  if (!/var SPERRE_NF = \[[^\]]*\];/.test(js)){ console.log('SPERRE_NF nicht gefunden'); process.exit(2); }
  fs.writeFileSync(HIER + '/seite.js', js.replace(/var SPERRE_NF = \[[^\]]*\];/, () => 'var SPERRE_NF = [/*SPERRE_NF*/' + alle.map(a => JSON.stringify(a)).join(', ') + '];'));
  console.log('SPERRE_NF: ' + alle.length + ' Abdrücke eingetragen (vorher ' + erg.nf.length + '). Jetzt seite.py laufen lassen und ohne --fuellen prüfen.');
  for (const [typ, a] of Object.entries(erg.aus)) if (a.hatGl) console.log('   ' + typ.padEnd(16) + ' ohne Sperre gesperrt: ' + (100 * a.gesperrt / N).toFixed(1) + ' %' + (a.ohneAbdruck ? ' · OHNE ABDRUCK: ' + a.ohneAbdruck : ''));
  process.exit(0);
}

let probleme = 0;
const fehlt = alle.filter(a => !erg.nf.includes(a)), zuviel = erg.nf.filter(a => !erg.fest[a]);
if (fehlt.length){ console.log('[FEHLER] ' + fehlt.length + ' feste Aufgaben stehen nicht in SPERRE_NF (zuerst --fuellen und seite.py): ' + fehlt.slice(0, 5).map(a => erg.fest[a][0].join(': ')).join(' | ')); probleme++; }
if (zuviel.length){ console.log('[FEHLER] SPERRE_NF nennt ' + zuviel.length + ' Abdrücke ohne Quelle (zuerst --fuellen und seite.py)'); probleme++; }
for (const k in FEST_S) if (!erg.s.includes(k)){ console.log('[FEHLER] fester Schlüssel fehlt in SPERRE_S: ' + k + ' (' + FEST_S[k] + ')'); probleme++; }
for (const k of erg.s) if (!(k in FEST_S)){ console.log('[FEHLER] SPERRE_S nennt einen Schlüssel ohne Quelle: ' + k); probleme++; }
// Der eigene Gesamttest darf keine andere feste Aufgabe wiederholen (Bewertungspaket und G8-Beispiele ausgenommen)
for (const a of alle){
  const q = erg.fest[a].filter(x => /\^|\\l[og]/.test(x[1])), test = q.filter(x => x[0] === 'Gesamttest'), sonst = q.filter(x => x[0] !== 'Gesamttest' && x[0] !== 'Bewertungspaket G8');
  if (test.length && sonst.length){ console.log('[FEHLER] Gesamttest wiederholt eine feste Aufgabe: ' + test[0][1] + '  ←  ' + sonst[0].join(': ')); probleme++; }
}
for (const o of erg.ohne.slice(0, 12)) console.log('[HINWEIS] feste Formel ohne Abdruck (keine Gleichung in einer Unbekannten?): ' + o);
for (const [typ, a] of Object.entries(erg.aus)){
  const tr = Object.entries(a.treffer), ant = a.hatGl ? 100 * a.gesperrt / N : 0;
  const ok = !tr.length && !a.schl.length && !a.ohneAbdruck && ant <= 50;
  if (!ok) probleme++;
  console.log((ok ? '[OK]     ' : '[FEHLER] ') + typ.padEnd(16) + String(N).padStart(6) + ' Würfe · ' + String(a.versch).padStart(5) + ' verschiedene · Treffer Normalform '
    + (a.hatGl ? tr.length : '–') + ' · Treffer Schlüssel ' + a.schl.length + ' · häufigste ' + (100 * a.top / N).toFixed(1) + ' % · ohne Sperre gesperrt '
    + (a.hatGl ? ant.toFixed(1) + ' %' : '–') + (a.ohneAbdruck ? ' · OHNE ABDRUCK ' + a.ohneAbdruck : ''));
  for (const [g, q] of tr.slice(0, 6)) console.log('           ' + g + '  ←  ' + q);
  for (const s of a.schl) console.log('           Schlüssel ' + s + ' (' + FEST_S[s] + ')');
}
const quellen = {}; for (const a of alle) for (const [q] of erg.fest[a]) { const k = q.replace(/ .*/, ''); quellen[k] = (quellen[k] || 0) + 1; }
console.log('\nfeste Aufgaben: ' + alle.length + ' Abdrücke aus ' + roh.length + ' Fundstellen (' + Object.entries(quellen).map(([k, n]) => k + ' ' + n).join(', ') + ') · Gegenprobe: '
  + MUSS.length + ' feste Gleichungen gefunden, ' + GLEICH.length + ' Paare gleich, ' + VERSCHIEDEN.length + ' Paare verschieden · ' + Object.keys(FEST_S).length + ' feste Schlüssel');
console.log(probleme ? '\n' + probleme + ' Problem(e).' : '\nSPERRLISTE BESTANDEN (' + Object.keys(erg.aus).length + ' Typen × ' + N + ' Würfe, 0 Treffer)');
process.exit(probleme ? 1 : 0);
