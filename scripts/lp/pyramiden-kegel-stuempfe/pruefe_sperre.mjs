// Gleicht die Zufallsübungen mit den festen Aufgaben und Beispielen des Leitprogramms ab (HOWTO §15, Sperrliste).
//
//   node scripts/lp/pyramiden-kegel-stuempfe/pruefe_sperre.mjs [Würfe je Typ = 20000] [--dump <datei.json>]
//
// --dump: würfelt ohne Sperrliste 2 000 000-mal je Typ (der Typ «aehnlich» kennt rund 260 000 Aufgaben) (ohne Bildschirm, T.neu() direkt) und schreibt jede verschiedene
// Aufgabe mit ihren Zahlen in die Datei — das Futter für pruefe_fest.py, das die Zahlengruppen der festen Aufgaben
// aus den Texten liest und mit fest.json abgleicht.
//
// Die festen Aufgaben stehen als Schlüssel in fest.json («quellen»: Schlüssel → Fundort), in derselben Schreibweise,
// in der die Übungen ihre Aufgabe nennen (box.__aufgabe.schl, dazu box.__aufgabe.sperr): Körper und Masse, nicht der
// Wortlaut — «kegel:3,4» ist der Kegel mit r = 3 und h = 4, gleich, ob nach V, M, O oder w gefragt wird.
// Die Liste ist von Hand aus Seite, Simulationsaufgaben, Clips, Gesamttest und Themenseite zusammengetragen und von
// pruefe_fest.py aus den Texten ergänzt (Einträge «maschinell: …»). Geprüft wird hier viererlei:
//   1. Die Seite trägt genau die Liste aus fest.json.
//   2. In N Würfen je Typ stellt keine Übung eine feste Aufgabe, und jeder Typ hat genug verschiedene Aufgaben.
//   3. Gegenprobe: Mit geleerter Sperrliste würfeln dieselben Übungen feste Aufgaben — die Schlüssel haben also die
//      Schreibweise der Übungen, die Sperre greift wirklich. Schlüssel, die auch dann nie fallen, nennt der Prüfer
//      (vorsorglich gesperrte Körper ausserhalb der Wertebereiche; kein Fehler).
//   4. Kein Wurf, bei dem ein benannter Denkfehler die richtige Zahl liefert (Kegel mit m = 3h: Mantel mit π·r·h
//      gleich dem Volumen ohne ⅓ …), und keiner, bei dem zwei verschiedene Denkfehler dieselbe Zahl geben. Gegenprobe: Mit
//      abgestelltem Filter (SAUBER = false) fallen solche Würfe — der Zähler sieht sie also.
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
const HIER = path.dirname(new URL(import.meta.url).pathname);
const W = path.resolve(HIER, '..', '..', '..');
const N = +(process.argv.slice(2).find(a => /^\d+$/.test(a)) || 20000);
const DUMP = process.argv.includes('--dump') ? process.argv[process.argv.indexOf('--dump') + 1] : null;
const fest = JSON.parse(fs.readFileSync(HIER + '/fest.json', 'utf8'));
const liste = fest.sperre.slice().sort();
const ohneQuelle = liste.filter(k => !fest.quellen[k]), ohneSperre = Object.keys(fest.quellen).filter(k => !liste.includes(k));
let schlecht = 0;
if (ohneQuelle.length || ohneSperre.length){ console.log('fest.json: «sperre» und «quellen» nennen nicht dieselben Schlüssel', ohneQuelle, ohneSperre); schlecht++; }

async function wuerfeln(leer){
  const b = await chromium.launch(), p = await b.newPage();
  await p.route('**/vendor/mathjax/**', r => r.abort());
  if (leer) await p.route('**/leitprogramme/pyramiden-kegel-stuempfe.html', async r => {
    let t = fs.readFileSync(W + '/leitprogramme/pyramiden-kegel-stuempfe.html', 'utf8');
    const m = t.match(/var SPERRE = \[[^\]]*\];/);
    if (!m) throw new Error('SPERRE nicht gefunden');
    if (!t.includes('var SAUBER = true;')) throw new Error('SAUBER nicht gefunden');
    r.fulfill({ contentType: 'text/html', body: t.replace(m[0], 'var SPERRE = [];').replace('var SAUBER = true;', 'var SAUBER = ' + (leer === 'dump') + ';') });
  });
  const fehler = [];
  p.on('pageerror', e => fehler.push(String(e)));
  await p.goto('http://localhost:8961/leitprogramme/pyramiden-kegel-stuempfe.html');
  await p.waitForTimeout(800);
  if (leer === 'dump'){
    const d = await p.evaluate(M => {
      const zahlen = t => (t.replace(/\^\{?\\?\w+\}?/g, '').replace(/\\tfrac\{1\}\{2\}/g, '').match(/\d+(?:\\,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?/g) || []).map(s => parseFloat(s.replace(/\\,/g, '')));
      const aus = [];
      document.querySelectorAll('.uebung[data-typ]').forEach(box => {
        const T = box.__typ, seen = new Set();
        for (let k = 0; k < M; k++){ const A = T.neu(); if (seen.has(A.schl)) continue; seen.add(A.schl); aus.push([box.dataset.typ, A.schl, zahlen(A.text)]); }
      });
      return aus;
    }, 2000000);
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
    return { aus, seite: window.__lpPKS.sperre.slice().sort() };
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
if (JSON.stringify(a.erg.seite) !== JSON.stringify(liste)){ console.log('Die Seite trägt nicht die Liste aus fest.json (seite.py neu laufen lassen).'); schlecht++; }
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
