// Löst jede Aufgabe der drei Simulationen mit Leiste wirklich (Typ-Baukasten #sim1, Gerade verschieben #sim3,
// Wertetabelle #sim4) — pruef-leiste.mjs überspringt sie nur; den Umformer #sim2 prüft pruef-umformer.mjs.
//
//   node scripts/lp/gleichungen-strategie/pruef-sims.mjs [http://localhost:8954] [Bildordner]
//
// Je Breite (360, 1280, 1600 px) und Farbschema (hell, dunkel): Jede Aufgabe ist beim Erscheinen offen, eine «fast
// richtige» Einstellung wird nicht angenommen, die Musterlösung zeigt ✓. Dazu alle Reglerenden und Stellen: keine
// «NaN», «undefined» oder «Infinity» in Anzeige und Tabelle, kein JS-Fehler, kein seitliches Scrollen.
// Braucht einen laufenden Server im Repo-Root. Exit 1 bei einem Fehler.
import { chromium } from 'playwright';
const BASIS = process.argv[2] || 'http://localhost:8954', BILDER = process.argv[3] || '';
const URL_ = BASIS + '/leitprogramme/gleichungen-strategie.html';
const fehler = [];
const browser = await chromium.launch();
let geprueft = 0;
for (const breite of [360, 1280, 1600]) for (const dunkel of [false, true]){
  const marke = breite + (dunkel ? 'd' : 'h');
  const ctx = await browser.newContext({ viewport: { width: breite, height: 900 }, colorScheme: dunkel ? 'dark' : 'light' });
  const page = await ctx.newPage();
  page.on('pageerror', e => fehler.push(marke + ' JS: ' + e.message));
  await page.goto(URL_);
  await page.waitForFunction(() => window.MathJax && MathJax.startup && document.querySelector('#sim4 .leiste .ls-text'));
  await page.waitForTimeout(900);
  const geloest = id => page.evaluate(i => document.querySelector('#' + i + ' .leiste').classList.contains('geloest'), id);
  const weiter = async id => { await page.click('#' + id + ' .ls-weiter'); await page.waitForTimeout(60); };
  const regler = (id, w) => page.evaluate(([i, w]) => { const fig = document.getElementById(i);
    for (const p in w){ const r = fig.querySelector('input[data-p="' + p + '"]'); r.value = w[p]; r.dispatchEvent(new Event('input', { bubbles: true })); } }, [id, w]);
  const stelle = v => page.selectOption('#sim1 .sim-wahl', v);
  const sauber = async (id, wo) => { const t = await page.evaluate(i => document.getElementById(i).innerText, id);
    if (/NaN|undefined|Infinity/.test(t)) fehler.push(`${marke} ${id} ${wo}: «${t.match(/.{0,30}(NaN|undefined|Infinity).{0,20}/)[0]}»`); };
  const bild = async (id, name) => { if (BILDER) { await page.waitForTimeout(250); await page.locator('#' + id).screenshot({ path: `${BILDER}/${marke}-${name}.png` }); } };
  async function aufgabe(id, nr, fast, loesung){
    if (await geloest(id)) fehler.push(`${marke} ${id} A${nr}: schon beim Erscheinen gelöst`);
    if (fast){ await fast(); if (await geloest(id)) fehler.push(`${marke} ${id} A${nr}: «fast richtig» angenommen`); }
    await loesung(); await page.waitForTimeout(40);
    if (!(await geloest(id))) fehler.push(`${marke} ${id} A${nr}: Musterlösung zeigt kein ✓`);
    await sauber(id, 'A' + nr); geprueft++;
    if (nr === 1 || BILDER && breite !== 1600) await bild(id, id + '-a' + nr);
    await weiter(id);
  }
  // ---- sim1
  const S = ['basis', 'expo', 'radikand', 'nenner', 'betrag'];
  await aufgabe('sim1', 1, async () => { for (const s of S.slice(0, 4)) await stelle(s); }, async () => { await stelle('betrag'); });
  await aufgabe('sim1', 2, async () => { await stelle('expo'); await regler('sim1', { n: 3, c: 4 }); }, async () => { await regler('sim1', { n: 3, c: 3 }); });
  await aufgabe('sim1', 3, async () => { await regler('sim1', { n: 3, c: -2 }); }, async () => { await regler('sim1', { n: 4, c: -2 }); });
  await aufgabe('sim1', 4, async () => { await regler('sim1', { n: 3, c: 2 }); }, async () => { await regler('sim1', { n: 5, c: -1 }); });
  await aufgabe('sim1', 5, async () => { await stelle('radikand'); await regler('sim1', { n: 3, c: 0 }); }, async () => { await regler('sim1', { n: 3, c: -1 }); });
  await aufgabe('sim1', 6, async () => { await stelle('betrag'); await regler('sim1', { n: 2, c: 1 }); }, async () => { await regler('sim1', { n: 2, c: 0 }); });
  await aufgabe('sim1', 7, async () => { await stelle('nenner'); await regler('sim1', { n: 2, c: 1 }); }, async () => { await regler('sim1', { n: 4, c: -2 }); });
  for (const s of S) for (const n of [2, 3, 5]) for (const c of [-3, 0, 1, 4]){ await stelle(s); await regler('sim1', { n, c }); await sauber('sim1', `${s} n=${n} c=${c}`); }
  await stelle('expo'); await regler('sim1', { n: 5, c: 4 }); await bild('sim1', 'sim1-ende');
  // ---- sim3
  const bmin = await page.evaluate(() => +document.querySelector('#sim3 [data-p=b]').min), bmax = await page.evaluate(() => +document.querySelector('#sim3 [data-p=b]').max);
  await aufgabe('sim3', 1, async () => { await regler('sim3', { b: bmin }); await sauber('sim3', 'b min'); await bild('sim3', 'sim3-bmin'); }, async () => { await regler('sim3', { b: bmax }); await bild('sim3', 'sim3-bmax'); });
  await aufgabe('sim3', 2, async () => { await regler('sim3', { b: 1.5 }); }, async () => { await regler('sim3', { b: 1.25 }); });
  await aufgabe('sim3', 3, async () => { await regler('sim3', { b: 0.25 }); }, async () => { await regler('sim3', { b: -0.5 }); });
  await aufgabe('sim3', 4, async () => { await regler('sim3', { b: -1 }); }, async () => { await regler('sim3', { b: -1.5 }); });
  if (await page.evaluate(() => document.querySelector('#sim3 [data-fam=B]').hidden)) fehler.push(marke + ' sim3 A5: Regler k nicht sichtbar');
  await aufgabe('sim3', 5, async () => { await regler('sim3', { k: 2 }); }, async () => { await regler('sim3', { k: -2 }); });
  await aufgabe('sim3', 6, async () => { await regler('sim3', { k: 1 }); }, async () => { await regler('sim3', { k: 0 }); });
  for (const k of [-3, 4]){ await regler('sim3', { k }); await sauber('sim3', 'k=' + k); await bild('sim3', 'sim3-k' + k); }
  // ---- sim4
  // Getippt wird auf die Zeile (letzte Zelle), nicht auf den Knopf: Die ganze Zeile ist die Tippfläche.
  const tipp = x => page.click(`#sim4 table.wt tbody tr[data-x="${x}"] td:last-child`);
  const step = s => page.click(`#sim4 [data-step="${s}"]`);
  await aufgabe('sim4', 1, async () => { await step(0.1); }, async () => { await step(1); await tipp(-1); await step(0.1); });
  await aufgabe('sim4', 2, async () => { await tipp(-0.8); }, async () => { await step(0.01); });
  await aufgabe('sim4', 3, async () => { await tipp(-2); await step(0.1); }, async () => { await step(1); await tipp(1); await step(0.1); });
  await aufgabe('sim4', 4, async () => { await tipp(-2); await step(0.1); }, async () => { await tipp(-1.6); await step(0.01); });
  await aufgabe('sim4', 5, async () => { await tipp(-0.5); await step(0.1); }, async () => { await step(1); await tipp(0.5); await step(0.1); });
  // Tippfläche: jede Zeile mindestens 30 px hoch und so breit wie die Tabelle
  const tf = await page.evaluate(() => [...document.querySelectorAll('#sim4 table.wt tbody tr')].map(tr => tr.getBoundingClientRect().height));
  if (Math.min(...tf) < 30) fehler.push(`${marke} sim4: Tabellenzeile nur ${Math.min(...tf).toFixed(1)} px hoch`);
  for (let i = 0; i < 25; i++) await page.click('#sim4 [data-a="vor"]');
  await sauber('sim4', 'Start ganz rechts'); await bild('sim4', 'sim4-rechts');
  await step(1); for (let i = 0; i < 25; i++) await page.click('#sim4 [data-a="zurueck"]');
  await sauber('sim4', 'Start ganz links'); await bild('sim4', 'sim4-links');
  const sw = await page.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]);
  if (sw[0] > sw[1] + 1) fehler.push(`${marke}: seitliches Scrollen ${sw[0]} > ${sw[1]}`);
  for (const id of ['sim1', 'sim3', 'sim4']){ const f = await page.evaluate(i => document.querySelector('#' + i + ' .leiste').classList.contains('fertig'), id); if (!f) fehler.push(`${marke} ${id}: Leiste am Schluss nicht fertig`); }
  await ctx.close();
}
await browser.close();
if (fehler.length){ console.log(fehler.join('\n')); console.log(`\n${fehler.length} Fehler`); process.exit(1); }
console.log(`ALLE SIMULATIONEN BESTANDEN (${geprueft} Aufgaben gelöst: 18 je Ansicht × 3 Breiten × hell/dunkel)`);
