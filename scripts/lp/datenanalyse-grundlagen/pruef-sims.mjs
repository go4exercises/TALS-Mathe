// Löst jede Aufgabe der vier Aufgabenleisten des Leitprogramms Datenanalyse: Grundlagen wirklich
// (pruef-leiste.mjs überspringt sie nur) und legt Bilder der Simulationen ab — an den Reglerenden, bei 360,
// 1280 und 1600 px, hell und dunkel.
//
//   node scripts/lp/datenanalyse-grundlagen/pruef-sims.mjs [http://localhost:8947] [Bildordner]
//
// Braucht einen laufenden Server im Repo-Root. Exit 1, wenn eine Aufgabe nicht lösbar ist, schon beim Erscheinen
// gelöst ist oder die Seite seitlich scrollt.
import { chromium } from 'playwright';

const BASIS = process.argv[2] || 'http://localhost:8947';
const BILDER = process.argv[3] || '';
const URL_ = BASIS + '/leitprogramme/datenanalyse-grundlagen.html';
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
async function wahl(page, id, wert) {
  await page.evaluate(([i, w]) => { const s = document.querySelector('#' + i + ' .sim-wahl'); s.value = w; s.dispatchEvent(new Event('change', { bubbles: true })); }, [id, wert]);
}
const ziehen = async (page, id, mal = 1) => { for (let k = 0; k < mal; k++) await page.click('#' + id + ' .neu-ziehen'); };
async function tippe(page, wahl_) {
  const ort = await page.evaluate(w => { const c = document.querySelector('#sim1 svg ' + w).getBoundingClientRect(); return [c.x + c.width / 2, c.y + c.height / 2]; }, wahl_);
  await page.mouse.click(ort[0], ort[1]);
}
async function bild(page, id, name) {
  if (!BILDER) return;
  await page.locator('#' + id).screenshot({ path: BILDER + '/' + name + '.png' });
}

// Jede Aufgabe: [Beschreibung, Lösungsschritte]. Vor den Schritten darf die Leiste nicht «gelöst» zeigen.
const WEGE = {
  sim1: [
    async p => { await regler(p, 'sim1', { n: 100 }); await ziehen(p, 'sim1'); },
    async p => regler(p, 'sim1', { n: 60 }),
    async p => tippe(p, 'circle.pers:not(.drin):not(.aussen)'),          // in der Grundgesamtheit, nicht in der Stichprobe
    async p => regler(p, 'sim1', { n: 30 }),
    async p => ziehen(p, 'sim1', 3),
    async p => {       // ein Griff in die Auswahlliste allein darf «Befrage alle» nicht lösen
      await wahl(p, 'sim1', 'klasse'); if (await geloest(p, 'sim1')) throw new Error('sim1: Auswahlliste allein löst «Befrage alle»');
      await wahl(p, 'sim1', 'schule'); await regler(p, 'sim1', { n: 240 });
      const t = await p.evaluate(() => document.querySelector('#sim1 [data-rolle="formel"]').textContent);
      if (!/Vollerhebung: n = N = 240/.test(t)) throw new Error('sim1: bei n = N steht nicht «Vollerhebung»: ' + t);
    },
    async p => { await wahl(p, 'sim1', 'klasse'); if (await geloest(p, 'sim1')) throw new Error('sim1: Auswahlliste allein löst «einen Viertel»'); await regler(p, 'sim1', { n: 5 }); },
    async p => tippe(p, 'circle.pers.aussen'),                           // Klasse 1 ist schon gewählt (setup)
    async p => tippe(p, 'circle.drin'),                                  // eine Person der Stichprobe
  ],
  sim2: [
    async p => regler(p, 'sim2', { w: 6.5 }),
    async p => regler(p, 'sim2', { w: 1 }),
    async p => regler(p, 'sim2', { w: 9.5 }),
    async p => regler(p, 'sim2', { w: 4 }),
    async p => regler(p, 'sim2', { w: 3 }),
    async p => regler(p, 'sim2', { k: 10 }),
    async p => regler(p, 'sim2', { k: 8 }),
  ],
  sim3: [
    async p => regler(p, 'sim3', { w: 8 }),
    async p => regler(p, 'sim3', { e: 9 }),
    async p => regler(p, 'sim3', { w: 0.5 }),
    async p => regler(p, 'sim3', { k: 8 }),
    async p => regler(p, 'sim3', { k: 6 }),
    async p => { await p.check('#sim3 .sim-schalter input'); await regler(p, 'sim3', { k: 7 }); },
    async p => { await p.check('#sim3 .sim-schalter input'); await regler(p, 'sim3', { k: 8 }); },
  ],
  sim4: [
    async p => ziehen(p, 'sim4', 3),
    async p => { await regler(p, 'sim4', { n: 10 }); await ziehen(p, 'sim4', 5); },
    async p => { await regler(p, 'sim4', { n: 80 }); await ziehen(p, 'sim4', 5); },
    async p => { await wahl(p, 'sim4', 'k1'); if (await geloest(p, 'sim4')) throw new Error('sim4: Auswahlliste allein löst Aufgabe 4'); await regler(p, 'sim4', { n: 20 }); },
    async p => { await wahl(p, 'sim4', 'k12'); if (await geloest(p, 'sim4')) throw new Error('sim4: Auswahlliste allein löst Aufgabe 5'); await regler(p, 'sim4', { n: 20 }); },
    async p => regler(p, 'sim4', { n: 240 }),
    async p => { await regler(p, 'sim4', { n: 10 }); for (let k = 0; k < 200 && !(await geloest(p, 'sim4')); k++) await ziehen(p, 'sim4'); },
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
      await WEGE[id][k](page);
      await page.waitForTimeout(40);
      if (!(await geloest(page, id))) fehler.push(`${id} Aufgabe ${k + 1}: Lösungsweg führt nicht zu ✓`);
      if (k === n - 1) await bild(page, id, id + '-letzte-aufgabe-1280');
      await weiter(page, id);
    }
    const ende = await page.evaluate(i => document.querySelector('#' + i + ' .ls-text').textContent, id);
    if (!/Alle \d+ Aufgaben gelöst/.test(ende)) fehler.push(`${id}: Schluss «${ende}»`);
    console.log(`${id}: ${n} Aufgaben gelöst — «${ende}»`);
  }
  // Zahlenproben der Anzeigen
  await page.reload(); await page.waitForTimeout(900);
  const t2 = await page.evaluate(() => document.querySelector('#sim2 [data-rolle="formel"]').textContent);
  if (!/Wert 5\.5 hat Rang 6/.test(t2) || !/Rang k = 4 hat der Wert 4/.test(t2)) fehler.push('sim2 Startanzeige: ' + t2);
  const t3 = await page.evaluate(() => [...document.querySelectorAll('#sim3 .erg')].map(e => e.textContent).join('|'));
  if (t3 !== '6|2|3') fehler.push('sim3 Startanzeige: ' + t3);
  await regler(page, 'sim4', { n: 240 });
  const t4 = await page.evaluate(() => document.querySelector('#sim4 [data-rolle="formel"]').textContent);
  if (!/davon mit Velo: 96/.test(t4) || !/Anteil: 40 %/.test(t4)) fehler.push('sim4 bei n = 240: ' + t4);
  await wahl(page, 'sim4', 'k1'); await regler(page, 'sim4', { n: 20 });
  const t41 = await page.evaluate(() => document.querySelector('#sim4 [data-rolle="formel"]').textContent);
  if (!/Anteil: 80 %/.test(t41)) fehler.push('sim4 Klasse 1: ' + t41);
  await wahl(page, 'sim4', 'k12'); await regler(page, 'sim4', { n: 20 });
  const t412 = await page.evaluate(() => document.querySelector('#sim4 [data-rolle="formel"]').textContent);
  if (!/Anteil: 10 %/.test(t412)) fehler.push('sim4 Klasse 12: ' + t412);
  await page.context().close();
}

// Bilder an den Reglerenden, drei Breiten, hell und dunkel
for (const [breite, dunkel] of [[360, false], [360, true], [1280, false], [1280, true], [1600, false]]) {
  const page = await seite(breite, dunkel);
  const marke = breite + (dunkel ? '-dunkel' : '');
  await bild(page, 'sim1', 'sim1-start-' + marke);
  await regler(page, 'sim1', { n: 240 }); await bild(page, 'sim1', 'sim1-max-' + marke);
  await wahl(page, 'sim1', 'klasse'); await regler(page, 'sim1', { n: 5 }); await bild(page, 'sim1', 'sim1-klasse-' + marke);
  await bild(page, 'sim2', 'sim2-start-' + marke);
  await regler(page, 'sim2', { w: 0, k: 1 }); await bild(page, 'sim2', 'sim2-min-' + marke);
  await regler(page, 'sim2', { w: 10, k: 10 }); await bild(page, 'sim2', 'sim2-max-' + marke);
  await regler(page, 'sim2', { w: 2, k: 5 }); await bild(page, 'sim2', 'sim2-gleich-' + marke);
  await bild(page, 'sim3', 'sim3-start-' + marke);
  await regler(page, 'sim3', { w: 10, e: 10, k: 8 }); await page.check('#sim3 .sim-schalter input'); await bild(page, 'sim3', 'sim3-max-' + marke);
  await regler(page, 'sim3', { w: 0, e: 5, k: 1 }); await bild(page, 'sim3', 'sim3-min-' + marke);
  await ziehen(page, 'sim4', 8); await bild(page, 'sim4', 'sim4-start-' + marke);
  await regler(page, 'sim4', { n: 5 }); await ziehen(page, 'sim4', 25); await bild(page, 'sim4', 'sim4-min-' + marke);
  await regler(page, 'sim4', { n: 240 }); await bild(page, 'sim4', 'sim4-max-' + marke);
  await wahl(page, 'sim4', 'k1'); await regler(page, 'sim4', { n: 20 }); await bild(page, 'sim4', 'sim4-klasse1-' + marke);
  const quer = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  if (quer > 1) fehler.push(`seitliches Scrollen bei ${marke}: ${quer} px`);
  await page.context().close();
}
await browser.close();
for (const f of fehler) console.log('[FEHLER]', f);
console.log(fehler.length ? `\n${fehler.length} Problem(e).` : '\nALLE SIMULATIONEN BESTANDEN');
process.exit(fehler.length ? 1 : 0);
