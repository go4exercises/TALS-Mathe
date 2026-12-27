// Bilder der Simulationen: node scripts/lp/pyramiden-kegel-stuempfe/sims.mjs <ordner> [breite=1280] [dunkel]
// Braucht den Vorschau-Server auf Port 8961 (python3 -m http.server 8961 im Repo-Root).
// Je Simulation: Startzustand, jeder Regler an beiden Enden, Zwischenstände beim Aufklappen (im Rahmen?), jede
// Leistenaufgabe (ungelöst), dazu jeder Schalter und jede Auswahl. Meldet Seitenfehler und Zeichnungen, die aus dem
// Rahmen ragen (bei jedem Bild gemessen: getBBox gegen viewBox).
import { chromium } from 'playwright';
const ziel = process.argv[2], breite = +(process.argv[3] || 1280), dunkel = process.argv[4] === 'dunkel';
const b = await chromium.launch(); const page = await b.newPage({ viewport: { width: breite, height: 900 } });
const fehler = []; page.on('pageerror', e => fehler.push(e.message)); page.on('console', m => { if (m.type() === 'error') fehler.push(m.text()); });
await page.goto('http://localhost:' + (process.env.PORT || 8961) + '/leitprogramme/pyramiden-kegel-stuempfe.html'); await page.waitForTimeout(3500);
if (dunkel) { await page.click('#themenschalter'); await page.waitForTimeout(300); }
const name = (s, t) => `${ziel}/${s}-${breite}${dunkel ? 'd' : ''}-${t}.png`;
async function bild(fig, id, t) {
  const raus = await fig.evaluate(f => { const s = f.querySelector('svg'), q = s.getBBox(), v = s.viewBox.baseVal;
    return Math.max(v.x - q.x, v.y - q.y, q.x + q.width - v.x - v.width, q.y + q.height - v.y - v.height); });
  if (raus > 1) fehler.push(`${id} ${t}: Zeichnung ragt ${raus.toFixed(0)} Einheiten aus dem Rahmen`);
  await fig.screenshot({ path: name(id, t) });
}
for (const id of ['sim1', 'sim2', 'sim3', 'sim4', 'sim5']) {
  const fig = page.locator('#' + id); await fig.scrollIntoViewIfNeeded();
  await bild(fig, id, 'start');
  const regler = await fig.locator('input[type=range]').all();
  for (const r of regler) {
    const p = await r.getAttribute('data-p'), [lo, hi, def] = await r.evaluate(e => [e.min, e.max, e.defaultValue]);
    for (const [w, n] of [[lo, 'min'], [hi, 'max']]) {
      await r.evaluate((e, w) => { e.value = w; e.dispatchEvent(new Event('input', { bubbles: true })); }, w);
      await page.waitForTimeout(120); await bild(fig, id, p + '-' + n);
    }
    await r.evaluate((e, w) => { e.value = w; e.dispatchEvent(new Event('input', { bubbles: true })); }, def);
  }
  // Schalter und Auswahl: jeder Zustand einmal, dazu mit dem grössten und dem kleinsten Körper
  for (const c of await fig.locator('input[type=checkbox]').all()) {
    const p = await c.getAttribute('data-p');
    await c.evaluate(e => { e.checked = !e.defaultChecked; e.dispatchEvent(new Event('change', { bubbles: true })); });
    await page.waitForTimeout(120); await bild(fig, id, 'schalter-' + p);
    for (const ende of ['max', 'min']) {
      for (const r of regler) { const q = await r.getAttribute('data-p'); if (q !== 't' && q !== 'w' && q !== 'd') await r.evaluate((e, ende) => { e.value = e[ende]; e.dispatchEvent(new Event('input', { bubbles: true })); }, ende); }
      await page.waitForTimeout(120); await bild(fig, id, 'schalter-' + p + '-' + ende);
    }
    for (const r of regler) await r.evaluate(e => { e.value = e.defaultValue; e.dispatchEvent(new Event('input', { bubbles: true })); });
  }
  for (const c of await fig.locator('input[type=checkbox]').all()) await c.evaluate(e => { e.checked = e.defaultChecked; e.dispatchEvent(new Event('change', { bubbles: true })); });
  for (const sel of await fig.locator('select').all()) {
    await sel.evaluate(e => { e.selectedIndex = 1; e.dispatchEvent(new Event('change', { bubbles: true })); });
    await page.waitForTimeout(120); await bild(fig, id, 'auswahl');
    for (const r of regler) {
      const p = await r.getAttribute('data-p');
      for (const ende of ['min', 'max']) {
        await r.evaluate((e, ende) => { e.value = e[ende]; e.dispatchEvent(new Event('input', { bubbles: true })); }, ende);
        await page.waitForTimeout(100); await bild(fig, id, 'auswahl-' + p + '-' + ende);
      }
      await r.evaluate(e => { e.value = e.defaultValue; e.dispatchEvent(new Event('input', { bubbles: true })); });
    }
    await sel.evaluate(e => { e.selectedIndex = 0; e.dispatchEvent(new Event('change', { bubbles: true })); });
  }
  // Zwischenstände beim Aufklappen und Abrollen (Prüfung 26.12.2026, M8): grösster und kleinster Körper, Regler «t» in
  // Zehnerschritten — die Zeichnung muss im Rahmen bleiben. Gemessen am Zeichenrahmen (getBBox gegen viewBox).
  const tR = fig.locator('input[type=range][data-p="t"]');
  if (await tR.count()) {
    const setze = (r, w) => r.evaluate((e, w) => { e.value = w; e.dispatchEvent(new Event('input', { bubbles: true })); }, w);
    for (const ende of ['max', 'min']) {
      for (const r of regler) { const p = await r.getAttribute('data-p'); if (p !== 't' && p !== 'w' && p !== 'e') await setze(r, await r.evaluate((e, ende) => e[ende], ende)); }
      const [lo, hi] = await tR.evaluate(e => [+e.min, +e.max]);
      for (let k = 0; k <= 10; k++) {
        await setze(tR, lo + (hi - lo) * k / 10); await page.waitForTimeout(60);
        const raus = await fig.evaluate(f => { const s = f.querySelector('svg'), q = s.getBBox(), v = s.viewBox.baseVal;
          return Math.max(v.x - q.x, v.y - q.y, q.x + q.width - v.x - v.width, q.y + q.height - v.y - v.height); });
        if (raus > 1) fehler.push(`${id} ${ende} t=${k * 10} %: Zeichnung ragt ${raus.toFixed(0)} Einheiten aus dem Rahmen`);
        if (k === 3 || k === 6) await fig.screenshot({ path: name(id, 'zwischen-' + ende + '-' + k * 10) });
      }
    }
    for (const r of regler) await setze(r, await r.evaluate(e => e.defaultValue));
  }
  const n = +(await fig.locator('.ls-nr').innerText()).split('/')[1];
  for (let i = 1; i <= n; i++) {
    await page.waitForTimeout(500); await bild(fig, id, 'aufgabe' + i);
    await fig.locator('.ls-weiter').click();
  }
  await page.waitForTimeout(300); await fig.screenshot({ path: name(id, 'ende') });
}
console.log(fehler.length ? 'SEITENFEHLER:\n' + fehler.join('\n') : 'keine Seitenfehler', '· Breite', breite, dunkel ? 'dunkel' : 'hell');
await b.close();
