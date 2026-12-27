// Gleicht die Zufallsübungen mit den festen Aufgaben und Beispielen des Leitprogramms ab (HOWTO §15, Sperrliste).
//
//   node scripts/lp/kugel/pruefe_sperre.mjs [Würfe je Typ = 20000] [--dump <datei.json>]
//
// --dump: würfelt ohne Sperrliste 200 000-mal je Typ (ohne Bildschirm, T.neu() direkt) und schreibt jede verschiedene
// Aufgabe mit ihren Zahlen in die Datei — das Futter für pruefe_fest.py, das die Zahlengruppen der festen Aufgaben
// aus den Texten liest und mit fest.json abgleicht.
//
// Die festen Aufgaben stehen Stelle um Stelle in feste.json («stellen»: Stelle → Schlüssel), in derselben Schreibweise,
// in der die Übungen ihre Aufgabe nennen (box.__aufgabe.schl, dazu box.__aufgabe.sperr): Körper und Masse, nicht der
// Wortlaut — «kugel:5» ist die Kugel mit r = 5, gleich, ob nach V oder O gefragt wird; «teil:5,2» das Kugelteil mit r = 5, h = 2.
// Die Liste ist von Hand aus Seite, Simulationsaufgaben, Clips, Gesamttest und Themenseite zusammengetragen;
// pruefe_fest.py zählt die Stellen nach, liest die Texte zur Gegenprobe und schreibt daraus fest.json für die Seite.
// Geprüft wird hier viererlei:
//   1. Die Seite trägt genau die Schlüssel aus feste.json.
//   2. In N Würfen je Typ stellt keine Übung eine feste Aufgabe, und jeder Typ hat genug verschiedene Aufgaben.
//   3. Gegenprobe: Mit geleerter Sperrliste würfeln dieselben Übungen feste Aufgaben — die Schlüssel haben also die
//      Schreibweise der Übungen, die Sperre greift wirklich. Schlüssel, die auch dann nie fallen, nennt der Prüfer
//      (vorsorglich gesperrte Körper ausserhalb der Wertebereiche; kein Fehler).
//   4. Kein Wurf, bei dem ein benannter Denkfehler die richtige Zahl liefert (Kugel mit r = 3: Oberfläche = Volumen;
//      Halbkugel mit r = 3), und keiner, bei dem zwei verschiedene Denkfehler dieselbe Zahl geben. Gegenprobe: Mit
//      abgestelltem Filter (SAUBER = false) fallen solche Würfe — der Zähler sieht sie also.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
const HIER = path.dirname(new URL(import.meta.url).pathname);
const W = path.resolve(HIER, '..', '..', '..');
const N = +(process.argv.slice(2).find(a => /^\d+$/.test(a)) || 20000);
const DUMP = process.argv.includes('--dump') ? process.argv[process.argv.indexOf('--dump') + 1] : null;
// Gewürfelt wird gegen feste.json, die von Hand geführte Liste Stelle um Stelle — nicht gegen fest.json, das die Seite
// trägt: Sonst prüfte sich die Sperrliste an sich selbst (Befund der Prüfung vom 27.12.2026).
const feste = JSON.parse(fs.readFileSync(HIER + '/feste.json', 'utf8'));
const fest = { quellen: {} };
for (const [stelle, ks] of Object.entries(feste.stellen)) for (const k of ks)
  for (const q of (k.startsWith('aehn:*,') ? ['kO', 'kV', 'Vk', 'Ok', 'OV'].map(a => 'aehn:' + a + ',' + k.split(',')[1]) : [k]))
    fest.quellen[q] = (fest.quellen[q] ? fest.quellen[q] + '; ' : '') + stelle;
const liste = Object.keys(fest.quellen).sort();
let schlecht = 0;

async function wuerfeln(leer){
  const b = await chromium.launch(), p = await b.newPage();
  await p.route('**/vendor/mathjax/**', r => r.abort());
  if (leer) await p.route('**/leitprogramme/kugel.html', async r => {
    let t = fs.readFileSync(W + '/leitprogramme/kugel.html', 'utf8');
    const m = t.match(/var SPERRE = \[[^\]]*\];/);
    if (!m) throw new Error('SPERRE nicht gefunden');
    if (!t.includes('var SAUBER = true;')) throw new Error('SAUBER nicht gefunden');
    r.fulfill({ contentType: 'text/html', body: t.replace(m[0], 'var SPERRE = [];').replace('var SAUBER = true;', 'var SAUBER = ' + (leer === 'dump') + ';') });
  });
  const fehler = [];
  p.on('pageerror', e => fehler.push(String(e)));
  await p.goto('http://localhost:8962/leitprogramme/kugel.html');
  await p.waitForTimeout(800);
  if (leer === 'dump'){
    const d = await p.evaluate(M => {
      const zahlen = t => (t.replace(/\^\{?\\?\w+\}?/g, '').replace(/\\tfrac\{\d\}\{\d\}/g, '').match(/\d+(?:\\,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?/g) || []).map(s => parseFloat(s.replace(/\\,/g, '')));
      const aus = [];
      document.querySelectorAll('.uebung[data-typ]').forEach(box => {
        const T = box.__typ, seen = new Set();
        for (let k = 0; k < M; k++){ const A = T.neu(); if (seen.has(A.schl)) continue; seen.add(A.schl); aus.push([box.dataset.typ, A.schl, zahlen(A.text)]); }
      });
      return aus;
    }, 200000);
    await b.close();
    return d;
  }
  const erg = await p.evaluate(({ liste, N }) => {
    const F = new Set(liste), aus = {};
    document.querySelectorAll('.uebung[data-typ]').forEach(box => {
      const zahl = new Map(), treffer = new Map(); let gleich = 0, unsauber = 0, bsp = '';
      for (let k = 0; k < N; k++){
        box.querySelector('.ue-neu').click();
        const A = box.__aufgabe, T = box.__typ, ks = (A.sperr || []).concat([A.schl]);
        zahl.set(A.schl, (zahl.get(A.schl) || 0) + 1);
        ks.forEach(s => { if (F.has(s)) treffer.set(s, (treffer.get(s) || 0) + 1); });
        // unabhängig vom Filter der Seite nachgerechnet: liefert ein benannter Denkfehler die richtige Zahl?
        let g = false;
        for (const f of (A.felder || T.felder)){
          const d = A.dez[f] || 0, tol = (d ? 0.5 * Math.pow(10, -d) : 1e-6) + 1e-9 * Math.max(1, Math.abs(A.soll[f]));
          for (const q of ((A.falsch || {})[f] || [])) if (Math.abs(q[0] - A.soll[f]) <= tol) g = true;
        }
        if (g){ gleich++; if (!bsp) bsp = A.schl; }
        if (T.unsauber(A)) unsauber++;
      }
      let max = 0, wer = ''; zahl.forEach((n, t) => { if (n > max){ max = n; wer = t; } });
      aus[box.dataset.typ] = { verschieden: zahl.size, treffer: [...treffer], max, wer, gleich, unsauber, bsp };
    });
    return { aus, seite: window.__lpKU.sperre.slice().sort() };
  }, { liste, N });
  await b.close();
  return { erg, fehler };
}

if (DUMP){
  const d = await wuerfeln('dump');
  fs.writeFileSync(DUMP, JSON.stringify(d));
  console.log(`${d.length} verschiedene Aufgaben nach ${DUMP}`);
  process.exit(0);
}
const a = await wuerfeln(false);
a.fehler.forEach(f => { console.log('JS-Fehler:', f); schlecht++; });
if (JSON.stringify(a.erg.seite) !== JSON.stringify(liste)){ console.log('Die Seite trägt nicht die Liste aus feste.json (pruefe_fest.py --schreiben, dann seite.py).'); schlecht++; }
console.log(`Feste Schlüssel: ${liste.length}`);
for (const typ in a.erg.aus){
  const t = a.erg.aus[typ];
  console.log(`${typ.padEnd(16)} ${N} Würfe · ${String(t.verschieden).padStart(5)} verschiedene · häufigste ${(100 * t.max / N).toFixed(2)} % (${t.wer}) · Treffer auf feste Aufgaben: ${t.treffer.length}`);
  t.treffer.forEach(x => console.log('     ' + x[0] + ' (' + x[1] + '×)   ≙   ' + fest.quellen[x[0]]));
  schlecht += t.treffer.length;
  if (t.verschieden < 12){ console.log('     ZU WENIG VERSCHIEDENE AUFGABEN'); schlecht++; }
  if (t.gleich || t.unsauber){ console.log(`     DENKFEHLER LIEFERT DIE RICHTIGE ZAHL: ${t.gleich} Würfe (z. B. ${t.bsp}); mehrdeutig: ${t.unsauber}`); schlecht++; }
}
const g = await wuerfeln(true);
const gefallen = new Set();
for (const typ in g.erg.aus) g.erg.aus[typ].treffer.forEach(x => gefallen.add(x[0]));
const nie = liste.filter(k => !gefallen.has(k));
console.log(`Gegenprobe ohne Sperrliste: ${gefallen.size} von ${liste.length} festen Aufgaben werden gewürfelt.`);
if (nie.length) console.log('  nie gewürfelt (ausserhalb der Wertebereiche, vorsorglich gesperrt): ' + nie.join('  '));
let gg = 0, gu = 0; const wo = [];
for (const typ in g.erg.aus){ gg += g.erg.aus[typ].gleich; gu += g.erg.aus[typ].unsauber; if (g.erg.aus[typ].gleich) wo.push(typ + ' ' + g.erg.aus[typ].gleich + ' (' + g.erg.aus[typ].bsp + ')'); }
console.log(`Gegenprobe ohne Filter: ${gg} Würfe, in denen ein benannter Denkfehler die richtige Zahl liefert; ${gu} mehrdeutige. ${wo.join(' · ')}`);
if (!gg){ console.log('  Gegenprobe zu schwach: Der Zähler sieht keinen solchen Wurf.'); schlecht++; }
if (gefallen.size < 20){ console.log('  Gegenprobe zu schwach: Die Schlüssel passen nicht zur Schreibweise der Übungen.'); schlecht++; }
console.log(schlecht ? `SPERRLISTE UNVOLLSTÄNDIG (${schlecht})` : `SPERRLISTE BESTANDEN (${Object.keys(a.erg.aus).length} Typen × ${N} Würfe, keine feste Aufgabe gewürfelt, kein Denkfehler mit richtiger Zahl)`);
process.exit(schlecht ? 1 : 0);
