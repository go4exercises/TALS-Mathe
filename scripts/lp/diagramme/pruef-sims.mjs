// Löst jede Aufgabe der fünf Aufgabenleisten des Leitprogramms Diagramme wirklich (pruef-leiste.mjs überspringt
// sie nur) und legt Bilder der Simulationen ab — an den Reglerenden, bei 360, 1280 und 1600 px, hell und dunkel.
//
//   node scripts/lp/diagramme/pruef-sims.mjs [http://localhost:8949] [Bildordner]
//
// Braucht einen laufenden Server im Repo-Root. Exit 1, wenn eine Aufgabe nicht lösbar ist, schon beim Erscheinen
// gelöst ist, eine Anzeige nicht stimmt oder die Seite seitlich scrollt.
import { chromium } from 'playwright';

const BASIS = process.argv[2] || 'http://localhost:8949';
const BILDER = process.argv[3] || '';
const URL_ = BASIS + '/leitprogramme/diagramme.html';
const fehler = [];
const browser = await chromium.launch();

async function seite(breite, dunkel) {
  const ctx = await browser.newContext({ viewport: { width: breite, height: 900 } });
  const page = await ctx.newPage();
  page.on('pageerror', e => fehler.push('JS: ' + e.message));
  await page.goto(URL_);
  await page.waitForFunction(() => window.MathJax && MathJax.startup && document.querySelector('#sim1 .leiste .ls-text'));
  await page.waitForTimeout(900);
  if (dunkel) { await page.click('#themenschalter'); await page.waitForTimeout(200); }
  return page;
}
const geloest = (page, id) => page.evaluate(i => document.querySelector('#' + i + ' .leiste').classList.contains('geloest'), id);
const weiter = async (page, id) => { await page.click('#' + id + ' .ls-weiter'); await page.waitForTimeout(60); };
async function regler(page, id, werte) {
  await page.evaluate(([i, w]) => {
    const fig = document.getElementById(i);
    for (const p in w) { const r = fig.querySelector('input[data-p="' + p + '"]'); r.value = w[p]; r.dispatchEvent(new Event('input', { bubbles: true })); }
  }, [id, werte]);
}
const anzeige = (page, id) => page.evaluate(i => document.querySelector('#' + i + ' [data-rolle="formel"]').textContent, id);
async function bild(page, id, name) {
  if (!BILDER) return;
  await page.locator('#' + id).screenshot({ path: BILDER + '/' + name + '.png' });
}
const zwei = (p, an) => an ? p.check('#sim3 .sim-schalter input') : p.uncheck('#sim3 .sim-schalter input');

// Je Aufgabe ein Lösungsweg. Vor den Schritten darf die Leiste nicht «gelöst» zeigen.
const WEGE = {
  sim1: [
    async p => regler(p, 'sim1', { h: 5 }),
    async p => regler(p, 'sim1', { h: 6 }),
    async p => regler(p, 'sim1', { h: 8 }),
    async p => regler(p, 'sim1', { h: 16 }),
    async p => regler(p, 'sim1', { h: 9 }),
    async p => regler(p, 'sim1', { h: 2 }),
    async p => regler(p, 'sim1', { a: 1 }),
    async p => regler(p, 'sim1', { a: 1.5 }),
  ],
  sim2: [
    async p => regler(p, 'sim2', { b: 3 }),
    async p => regler(p, 'sim2', { b: 4 }),                      // Index 4 = 5 cm
    async p => regler(p, 'sim2', { b: 3 }),                      // Index 3 = 4 cm
    async p => { await regler(p, 'sim2', { b: 4 }); if (await geloest(p, 'sim2')) throw new Error('sim2: Breite allein löst Aufgabe 4'); await regler(p, 'sim2', { w: 169 }); },
    async p => regler(p, 'sim2', { b: 4, w: 170 }),
    async p => regler(p, 'sim2', { b: 0 }),
    async p => regler(p, 'sim2', { b: 6 }),
  ],
  sim3: [
    async p => regler(p, 'sim3', { p: 3 }),
    async p => regler(p, 'sim3', { p: 5 }),
    async p => regler(p, 'sim3', { p: 2 }),
    async p => regler(p, 'sim3', { p: 8 }),
    async p => { await zwei(p, true); if (await geloest(p, 'sim3')) throw new Error('sim3: Schalter allein löst Aufgabe 5'); await regler(p, 'sim3', { d: 4 }); },
    async p => { await zwei(p, true); await regler(p, 'sim3', { d: 3 }); if (await geloest(p, 'sim3')) throw new Error('sim3: Abstand 3 löst «kleinster Abstand»'); await regler(p, 'sim3', { d: 2 }); },
    async p => { await zwei(p, true); if (await geloest(p, 'sim3')) throw new Error('sim3: Abstand 0 löst Aufgabe 7'); await regler(p, 'sim3', { d: 1 }); },
  ],
  sim4: [
    async p => regler(p, 'sim4', { w: 5 }),
    async p => { await regler(p, 'sim4', { w: 1 }); if (await geloest(p, 'sim4')) throw new Error('sim4: w = 1 gilt als allein kleinster'); await regler(p, 'sim4', { w: 0 }); },
    async p => { await regler(p, 'sim4', { w: 8 }); if (await geloest(p, 'sim4')) throw new Error('sim4: w = 8 gilt als kleinster Wert mit Median 7'); await regler(p, 'sim4', { w: 7 }); },
    async p => regler(p, 'sim4', { w: 2 }),
    async p => regler(p, 'sim4', { w: 14 }),
    async p => { for (const w of [12, 13, 14]) await regler(p, 'sim4', { w }); },
    async p => regler(p, 'sim4', { w: 10 }),
  ],
  sim5: [
    async p => regler(p, 'sim5', { m: 0.25, s: 1 }),
    async p => regler(p, 'sim5', { x: 7, y: 3 }),
    async p => regler(p, 'sim5', { m: -0.75 }),
    async p => regler(p, 'sim5', { m: 0 }),
    async p => regler(p, 'sim5', { m: 1, s: 0.25 }),
    async p => { await regler(p, 'sim5', { m: 1, s: 0.5 }); if (await geloest(p, 'sim5')) throw new Error('sim5: Punkt in der Mitte gilt als Ausreisser'); await regler(p, 'sim5', { x: 2, y: 8 }); },
    async p => { await regler(p, 'sim5', { m: 1, s: 0.5, x: 2 }); if (await geloest(p, 'sim5')) throw new Error('sim5: y = 5 gilt als passend'); await regler(p, 'sim5', { y: 2 }); },
  ],
};

{
  const page = await seite(1280, false);
  for (const id of Object.keys(WEGE)) {
    const n = WEGE[id].length;
    const zahl = await page.evaluate(i => document.querySelector('#' + i + ' .ls-nr').textContent, id);
    if (zahl !== '1/' + n) fehler.push(`${id}: Leiste zeigt «${zahl}», erwartet 1/${n}`);
    for (let k = 0; k < n; k++) {
      if (await geloest(page, id)) fehler.push(`${id} Aufgabe ${k + 1}: gelöst, bevor etwas bewegt wurde`);
      try { await WEGE[id][k](page); } catch (e) { fehler.push(e.message); }
      await page.waitForTimeout(40);
      if (!(await geloest(page, id))) fehler.push(`${id} Aufgabe ${k + 1}: Lösungsweg führt nicht zu ✓`);
      if (k === n - 1) await bild(page, id, id + '-letzte-aufgabe-1280');
      await weiter(page, id);
    }
    const ende = await page.evaluate(i => document.querySelector('#' + i + ' .ls-text').textContent, id);
    if (!/Alle \d+ Aufgaben gelöst/.test(ende)) fehler.push(`${id}: Schluss «${ende}»`);
    console.log(`${id}: ${n} Aufgaben gelöst — «${ende}»`);
  }
  // Zahlenproben der Anzeigen (Sollwerte aus seite.py)
  await page.reload(); await page.waitForTimeout(900);
  const probe = async (id, w, muster) => { if (w) await regler(page, id, w); const t = await anzeige(page, id); if (!muster.test(t)) fehler.push(`${id} ${JSON.stringify(w)}: «${t}»`); };
  await probe('sim1', null, /Velo 4.*n = 20/);
  await probe('sim1', { h: 9, a: 1 }, /Velo 9.*n = 25.*beginnt bei 1/);
  await probe('sim2', null, /Breite 2 cm: 15 Klassen.*Wert 172 liegt in.*\(7 Werte\)/);
  await probe('sim2', { b: 4, w: 170 }, /5 cm: 6 Klassen.*\(14 Werte\)/);
  await probe('sim2', { b: 4, w: 169 }, /\(19 Werte\)/);
  await probe('sim2', { b: 6, w: 172 }, /15 cm: 3 Klassen.*\(40 Werte\)/);
  await probe('sim3', null, /n = 51 Punktzahlen.*Gipfel in Klasse 4/);
  await probe('sim4', null, /kleinster Wert 1.*Median 6.*grösster Wert 11/);
  await probe('sim4', { w: 14 }, /kleinster Wert 1.*Median 7.*grösster Wert 14/);
  await probe('sim5', null, /30 Punkte.*Richtung 0\.5, Streuung 0\.75/);
  await page.context().close();
}

// Bilder an den Reglerenden, drei Breiten, hell und dunkel
for (const [breite, dunkel] of [[360, false], [360, true], [1280, false], [1280, true], [1600, false]]) {
  const page = await seite(breite, dunkel);
  const marke = breite + (dunkel ? '-dunkel' : '');
  await bild(page, 'sim1', 'sim1-start-' + marke);
  await regler(page, 'sim1', { h: 0, a: 1.5 }); await bild(page, 'sim1', 'sim1-min-' + marke);
  await regler(page, 'sim1', { h: 16, a: 0 }); await bild(page, 'sim1', 'sim1-max-' + marke);
  await bild(page, 'sim2', 'sim2-start-' + marke);
  await regler(page, 'sim2', { b: 0, w: 157 }); await bild(page, 'sim2', 'sim2-min-' + marke);
  await regler(page, 'sim2', { b: 6, w: 183 }); await bild(page, 'sim2', 'sim2-max-' + marke);
  await regler(page, 'sim2', { b: 4, w: 170 }); await bild(page, 'sim2', 'sim2-fuenf-' + marke);
  await bild(page, 'sim3', 'sim3-start-' + marke);
  await regler(page, 'sim3', { p: 2 }); await bild(page, 'sim3', 'sim3-min-' + marke);
  await regler(page, 'sim3', { p: 8 }); await bild(page, 'sim3', 'sim3-max-' + marke);
  await zwei(page, true); await bild(page, 'sim3', 'sim3-zwei0-' + marke);
  await regler(page, 'sim3', { d: 6 }); await bild(page, 'sim3', 'sim3-zwei6-' + marke);
  await bild(page, 'sim4', 'sim4-start-' + marke);
  await regler(page, 'sim4', { w: 0 }); await bild(page, 'sim4', 'sim4-min-' + marke);
  await regler(page, 'sim4', { w: 14 }); await bild(page, 'sim4', 'sim4-max-' + marke);
  await bild(page, 'sim5', 'sim5-start-' + marke);
  await regler(page, 'sim5', { m: -1, s: 1.5, x: 0, y: 0 }); await bild(page, 'sim5', 'sim5-min-' + marke);
  await regler(page, 'sim5', { m: 1, s: 1.5, x: 10, y: 10 }); await bild(page, 'sim5', 'sim5-max-' + marke);
  const quer = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  if (quer > 1) fehler.push(`${marke}: Seite scrollt seitlich um ${quer} px`);
  await page.context().close();
}
await browser.close();
if (fehler.length) { console.log('FEHLER:\n  ' + fehler.join('\n  ')); process.exit(1); }
console.log('ALLE SIMULATIONEN BESTANDEN');
