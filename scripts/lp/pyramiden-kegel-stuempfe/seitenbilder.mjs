// Ganze Seite in drei Breiten, hell und dunkel, alles aufgeklappt; dazu Bedienproben:
//   node scripts/lp/pyramiden-kegel-stuempfe/seitenbilder.mjs <ordner>
// Braucht den Vorschau-Server auf Port 8961. Meldet Seitenfehler, seitliches Scrollen, nicht gesetzte Formeln,
// und probiert eine Übung (Komma, falsch, unsinnige Eingaben), Simulation 5 an den Reglerenden und das Abhaken einer Aufgabe.
import { chromium } from 'playwright';
const ziel = process.argv[2];
const b = await chromium.launch(); let schlecht = 0;
for (const breite of [360, 1280, 1600]) for (const dunkel of [false, true]) {
  const page = await b.newPage({ viewport: { width: breite, height: 900 } });
  const fehler = []; page.on('pageerror', e => fehler.push(e.message)); page.on('console', m => { if (m.type() === 'error') fehler.push(m.text()); });
  page.on('response', r => { if (r.status() >= 400) fehler.push(r.status() + ' ' + r.url()); });
  await page.goto('http://localhost:' + (process.env.PORT || 8961) + '/leitprogramme/pyramiden-kegel-stuempfe.html'); await page.waitForTimeout(3000);
  if (dunkel) { await page.click('#themenschalter'); await page.waitForTimeout(200); }
  await page.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
  await page.waitForTimeout(2500);
  const m = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
    roh: (document.querySelector('main').innerText.match(/\\\(|\\\[|\\text|\\cdot/g) || []).length,
    mjx: document.querySelectorAll('mjx-container').length, hoch: document.documentElement.scrollHeight }));
  await page.screenshot({ path: `${ziel}/seite-${breite}${dunkel ? 'd' : ''}.png`, fullPage: true });
  const ok = !fehler.length && m.sw <= m.cw && m.roh === 0 && m.mjx > 300;
  if (!ok) schlecht++;
  console.log(`${breite}${dunkel ? ' dunkel' : ' hell'}: ${ok ? 'ok' : 'FEHLER'} · scrollWidth ${m.sw}/${m.cw} · ${m.mjx} Formeln gesetzt · ${m.roh} roh · Höhe ${m.hoch}` + (fehler.length ? '\n  ' + fehler.join('\n  ') : ''));
  if (breite === 1280 && !dunkel) {
    // Übung: Komma, falsch, unsinnige Eingaben
    const box = page.locator('.uebung[data-typ="kegel-mantel"]'); await box.scrollIntoViewIfNeeded();
    const A = await box.evaluate(x => ({ schl: x.__aufgabe.schl, soll: x.__aufgabe.soll, n: x.querySelectorAll('input').length }));
    const felder = await box.locator('input').all();
    for (const [was, wert] of [['Komma', '1,5'], ['falsch', '0.123'], ['Buchstaben', 'abc'], ['leer', ''], ['negativ', '-5'], ['riesig', '1e999'], ['Einheit', '5 cm']]) {
      for (const f of felder) await f.fill(wert);
      await box.locator('.ue-pruefen').click(); await page.waitForTimeout(500);
      console.log(`  Übung, ${was} («${wert}»):`, JSON.stringify((await box.locator('.ue-rueck').innerText()).slice(0, 150)));
    }
    await box.screenshot({ path: `${ziel}/uebung-falsch.png` });
    console.log('  Übung, Aufgabe:', JSON.stringify(A));
    // Simulation 5 an den Reglerenden
    const s5 = page.locator('#sim5'); await s5.scrollIntoViewIfNeeded();
    const setz = (p, v) => s5.locator(`input[data-p=${p}]`).evaluate((el, v) => { el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); }, v);
    await setz('R', 6); await setz('r', 5.5); await setz('h', 8); await page.waitForTimeout(300);
    await s5.screenshot({ path: `${ziel}/sim5-ende-gross.png` });
    await setz('R', 2); await setz('r', 5.5); await setz('h', 2); await page.waitForTimeout(300);
    console.log('  Sim 5, r über R gestellt → r steht auf', await s5.locator('input[data-p=r]').inputValue(), '· R auf', await s5.locator('input[data-p=R]').inputValue());
    await s5.screenshot({ path: `${ziel}/sim5-ende-klein.png` });
    // Fortschritt
    const vor = await page.locator('#fortschritt-text').innerText();
    await page.locator('#k1 .test input[type=checkbox]').first().check(); await page.waitForTimeout(200);
    console.log('  Fortschritt:', vor, '→', await page.locator('#fortschritt-text').innerText());
  }
  await page.close();
}
console.log(schlecht ? `SEITENBILDER: ${schlecht} FEHLER` : 'SEITENBILDER: ALLE SECHS ANSICHTEN OHNE FEHLER');
await b.close();
