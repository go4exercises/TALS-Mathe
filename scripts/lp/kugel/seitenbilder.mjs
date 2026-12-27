// Ganze Seite in drei Breiten, hell und dunkel, alles aufgeklappt; dazu Bedienproben:
//   node scripts/lp/kugel/seitenbilder.mjs <ordner>
// Braucht den Vorschau-Server auf Port 8962. Meldet Seitenfehler, seitliches Scrollen, nicht gesetzte Formeln,
// und probiert je eine Übung (richtig, falsch, Komma), die erste Leistenaufgabe von Simulation 1 und das Abhaken einer Aufgabe.
import { chromium } from 'playwright';
const ziel = process.argv[2];
const b = await chromium.launch(); let schlecht = 0;
for (const breite of [360, 1280, 1600]) for (const dunkel of [false, true]) {
  const page = await b.newPage({ viewport: { width: breite, height: 900 } });
  const fehler = []; page.on('pageerror', e => fehler.push(e.message)); page.on('console', m => { if (m.type() === 'error') fehler.push(m.text()); });
  page.on('response', r => { if (r.status() >= 400) fehler.push(r.status() + ' ' + r.url()); });
  await page.goto('http://localhost:8962/leitprogramme/kugel.html'); await page.waitForTimeout(3000);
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
    // Übung: richtig, falsch, Komma
    const box = page.locator('.uebung[data-typ="kugel-vol"]'); await box.scrollIntoViewIfNeeded();
    const A = await box.evaluate(x => ({ loes: x.__aufgabe.loes, n: x.querySelectorAll('input').length }));
    const felder = await box.locator('input').all();
    await felder[0].fill('1,5'); await box.locator('.ue-pruefen').click(); await page.waitForTimeout(600);
    console.log('  Übung, Komma:', JSON.stringify((await box.locator('.ue-rueck').innerText()).slice(0, 140)));
    await felder[0].fill('0.123'); await box.locator('.ue-pruefen').click(); await page.waitForTimeout(600);
    console.log('  Übung, falsch:', JSON.stringify((await box.locator('.ue-rueck').innerText()).slice(0, 140)));
    await box.screenshot({ path: `${ziel}/uebung-falsch.png` });
    console.log('  Übung, Aufgabe:', JSON.stringify(A));
    // Simulation 1, Aufgabe 1: den Schnitt ganz nach unten und ganz nach oben schieben
    const s1 = page.locator('#sim1'); await s1.scrollIntoViewIfNeeded();
    const vorher = (await s1.locator('.leiste').innerText()).replace(/\s+/g, ' ').slice(0, 160);
    for (const ende of ['min', 'max']) {
      await s1.locator('input[data-p=h]').evaluate((x, e) => { x.value = x[e]; x.dispatchEvent(new Event('input', { bubbles: true })); }, ende);
      await page.waitForTimeout(400);
    }
    await page.waitForTimeout(600);
    console.log('  Sim 1, vorher:', JSON.stringify(vorher));
    console.log('  Sim 1, nach beiden Enden:', JSON.stringify((await s1.locator('.leiste').innerText()).replace(/\s+/g, ' ').slice(0, 200)));
    await s1.screenshot({ path: `${ziel}/sim1-geloest.png` });
    // Fortschritt
    const vor = await page.locator('#fortschritt-text').innerText();
    await page.locator('#k1 .test input[type=checkbox]').first().check(); await page.waitForTimeout(200);
    console.log('  Fortschritt:', vor, '→', await page.locator('#fortschritt-text').innerText());
  }
  await page.close();
}
console.log(schlecht ? `SEITENBILDER: ${schlecht} FEHLER` : 'SEITENBILDER: ALLE SECHS ANSICHTEN OHNE FEHLER');
await b.close();
