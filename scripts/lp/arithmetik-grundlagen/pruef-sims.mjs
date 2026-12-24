// Löst jede Aufgabe der vier Aufgabenleisten des Leitprogramms Arithmetik/Algebra: Grundlagen wirklich
// (pruef-leiste.mjs überspringt sie nur) und legt Bilder der Simulationen ab — an den Reglerenden, bei 360,
// 1280 und 1600 px, hell und dunkel.
//
//   node scripts/lp/arithmetik-grundlagen/pruef-sims.mjs [http://localhost:8941] [Bildordner]
//
// Braucht einen laufenden Server im Repo-Root. Exit 1, wenn eine Aufgabe nicht lösbar ist, ein falscher Tipp
// keine Rückmeldung gibt oder die Seite seitlich scrollt.
import fs from 'node:fs';
import { chromium } from 'playwright';

const BASIS = process.argv[2] || 'http://localhost:8941';
const BILDER = process.argv[3] || '';
const URL_ = BASIS + '/leitprogramme/arithmetik-grundlagen.html';
const fehler = [], meldungen = new Set();
const browser = await chromium.launch();

async function seite(breite, dunkel) {
  const ctx = await browser.newContext({ viewport: { width: breite, height: 900 }, colorScheme: dunkel ? 'dark' : 'light' });
  const page = await ctx.newPage();
  page.on('pageerror', e => fehler.push('JS: ' + e.message));
  await page.goto(URL_);
  await page.waitForFunction(() => window.MathJax && MathJax.startup && document.querySelector('#sim1 .leiste .ls-text'));
  await page.waitForTimeout(900);
  return page;
}
const geloest = (page, id) => page.evaluate(i => document.querySelector('#' + i + ' .leiste').classList.contains('geloest'), id);
const weiter = async (page, id) => { await page.click('#' + id + ' .ls-weiter'); await page.waitForTimeout(60); };
const nr = (page, id) => page.evaluate(i => document.querySelector('#' + i + ' .ls-nr').textContent, id);
async function regler(page, id, werte) {
  await page.evaluate(([i, w]) => {
    const fig = document.getElementById(i);
    for (const p in w) { const r = fig.querySelector('input[data-p="' + p + '"]'); r.value = w[p]; r.dispatchEvent(new Event('input', { bubbles: true })); }
  }, [id, werte]);
}
async function wahl(page, id, wert) {
  await page.evaluate(([i, w]) => { const s = document.querySelector('#' + i + ' .sim-wahl'); s.value = w; s.dispatchEvent(new Event('change', { bubbles: true })); }, [id, wert]);
}
async function bild(page, id, name) {
  if (!BILDER) return;
  await page.waitForTimeout(350);
  await page.locator('#' + id).screenshot({ path: BILDER + '/' + name + '.png' });
}
// Tippt der Reihe nach alle Knöpfe an, bis die Aufgabe gelöst ist; falsche Tipps müssen eine Meldung geben.
async function tippen(page, id, auswahl) {
  for (let runde = 0; runde < 60; runde++) {
    if (await geloest(page, id)) return true;
    const n = await page.locator('#' + id + ' ' + auswahl).count();
    let geaendert = false;
    for (let k = 0; k < n && !geaendert; k++) {
      const vorher = await page.evaluate(i => document.querySelector('#' + i + ' .tb-term, #' + i + ' .sb-baum').innerHTML, id);
      await page.locator('#' + id + ' ' + auswahl).nth(k).click();
      const [nachher, rueck, cls] = await page.evaluate(i => [document.querySelector('#' + i + ' .tb-term, #' + i + ' .sb-baum').innerHTML,
        document.querySelector('#' + i + ' .tb-rueck').textContent, document.querySelector('#' + i + ' .tb-rueck').className], id);
      if (rueck) meldungen.add(cls.replace('tb-rueck', '').trim() + ': ' + rueck.replace(/\s+/g, ' ').slice(0, 150));
      if (nachher !== vorher) geaendert = true;
      else if (!/falsch/.test(cls)) fehler.push(id + ': Tipp ohne Wirkung und ohne Fehlermeldung');
    }
    if (!geaendert && !(await geloest(page, id))) return false;
  }
  return geloest(page, id);
}

// ---- 1. Jede Aufgabe lösen (1280 px, hell)
{
  const page = await seite(1280, false);
  for (const [id, sel] of [['sim1', 'button.t-op'], ['sim2', 'button.t-op, button.sb-wahl']]) {
    const n = await page.evaluate(i => document.getElementById(i).__aufgaben.length, id);
    for (let k = 0; k < n; k++) {
      if (await geloest(page, id)) fehler.push(id + ' Aufgabe ' + (k + 1) + ': schon beim Erscheinen gelöst');
      if (!(await tippen(page, id, sel))) fehler.push(id + ' Aufgabe ' + (k + 1) + ': nicht lösbar');
      if (k === 2 || k === n - 1) await bild(page, id, id + '-aufgabe' + (k + 1) + '-1280');
      await weiter(page, id);
    }
    const t = await page.evaluate(i => document.querySelector('#' + i + ' .ls-text').textContent, id);
    if (!/^Alle/.test(t)) fehler.push(id + ': Schlusstext «' + t + '»');
    console.log('[OK]', id, n, 'Aufgaben gelöst');
  }
  const plan = {
    sim3: [[{ x: 2 }], [{ x: 0 }], [{ x: 4 }], ['B', { x: 2 }], [{ x: 1 }], ['C', { x: -4 }, { x: 4 }], ['D', { x: -4 }]],
    sim4: [[{ a: 2 }, { b: 5 }, { c: 3 }], [{ a: 4, b: 3, c: 6 }], [{ a: 4, b: 2, c: 5 }], ['minus', { a: 4, b: 5, c: 2 }], [{ a: 3, b: 5, c: 4 }], [{ a: 5, b: 6, c: 2 }]]
  };
  for (const id of ['sim3', 'sim4']) {
    for (let k = 0; k < plan[id].length; k++) {
      if (await geloest(page, id)) fehler.push(id + ' Aufgabe ' + (k + 1) + ': schon beim Erscheinen gelöst');
      for (const schritt of plan[id][k]) { if (typeof schritt === 'string') await wahl(page, id, schritt); else await regler(page, id, schritt); }
      if (!(await geloest(page, id))) fehler.push(id + ' Aufgabe ' + (k + 1) + ' (' + await nr(page, id) + '): mit den Zielwerten nicht gelöst');
      await bild(page, id, id + '-aufgabe' + (k + 1) + '-1280');
      await weiter(page, id);
    }
    const t = await page.evaluate(i => document.querySelector('#' + i + ' .ls-text').textContent, id);
    if (!/^Alle/.test(t)) fehler.push(id + ': Schlusstext «' + t + '»');
    console.log('[OK]', id, plan[id].length, 'Aufgaben gelöst');
  }
  await page.context().close();
}

// ---- 2. Bilder: Reglerenden, Breiten, hell und dunkel; seitliches Scrollen
for (const [breite, dunkel] of [[360, false], [360, true], [1280, true], [1600, false]]) {
  const page = await seite(breite, dunkel);
  const marke = breite + (dunkel ? '-dunkel' : '-hell');
  const ueber = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  if (ueber > 1) fehler.push(marke + ': Seite scrollt seitlich um ' + ueber + ' px');
  for (const id of ['sim1', 'sim2']) {                       // vorletzte Aufgabe: grösster Term bzw. Baum
    const n = await page.evaluate(i => document.getElementById(i).__aufgaben.length, id);
    for (let k = 0; k < (id === 'sim1' ? 4 : 1); k++) await weiter(page, id);
    await tippen(page, id, 'button.t-op, button.sb-wahl');
    await bild(page, id, id + '-' + marke);
    void n;
  }
  for (const [fam, x] of [['A', -4], ['B', 4], ['C', -4], ['D', 4]]) { await wahl(page, 'sim3', fam); await regler(page, 'sim3', { x }); await bild(page, 'sim3', 'sim3-' + fam + '-' + marke); }
  await regler(page, 'sim4', { a: 6, b: 6, c: 6 }); await bild(page, 'sim4', 'sim4-max-' + marke);
  await wahl(page, 'sim4', 'minus'); await bild(page, 'sim4', 'sim4-minus-leer-' + marke);
  await regler(page, 'sim4', { a: 1, b: 6, c: 1 }); await bild(page, 'sim4', 'sim4-minus-' + marke);
  for (const id of ['sim1', 'sim2', 'sim3', 'sim4']) {
    const zuBreit = await page.evaluate(i => { const f = document.getElementById(i); return f.scrollWidth - f.clientWidth; }, id);
    if (zuBreit > 1) fehler.push(marke + ' ' + id + ': Inhalt ' + zuBreit + ' px breiter als die Figur');
  }
  if (BILDER) {
    await page.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
    await page.waitForTimeout(600);
    for (const k of ['k0', 'k1', 'k2', 'k3', 'k4', 'gesamttest']) await page.locator('#' + k).screenshot({ path: BILDER + '/kap-' + k + '-' + marke + '.png' });
    await page.screenshot({ path: BILDER + '/kopf-' + marke + '.png' });
  }
  await page.context().close();
}
await browser.close();
if (BILDER) fs.writeFileSync(BILDER + '/meldungen.txt', [...meldungen].sort().join('\n') + '\n');
console.log(meldungen.size + ' verschiedene Rückmeldungen der Simulationen 1 und 2 gesehen');
if (fehler.length) { console.log('\n' + fehler.map(f => '[FEHLER] ' + f).join('\n')); process.exit(1); }
console.log('\nALLE AUFGABEN DER LEISTEN GELÖST, KEIN SEITLICHES SCROLLEN');
