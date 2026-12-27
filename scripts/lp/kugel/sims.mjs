// Bilder der Simulationen: node scripts/lp/kugel/sims.mjs <ordner> [breite=1280] [dunkel]
// Braucht den Vorschau-Server auf Port 8962 (python3 -m http.server 8962 im Repo-Root).
// Je Simulation: Startzustand, jeder Regler an beiden Enden, jede Auswahl, jede Ecke des Reglerbereichs (alle Regler
// zugleich am Anfang oder am Ende; die Höhe folgt dabei dem Radius, ihr Bereich hängt an ihm) und jede
// Leistenaufgabe (ungelöst). Meldet Seitenfehler, Zeichnungen, die aus dem Rahmen ragen (getBBox gegen viewBox), und
// Live-Zeilen, die aus ihrem Kasten ragen.
import { chromium } from 'playwright';
const ziel = process.argv[2], breite = +(process.argv[3] || 1280), dunkel = process.argv[4] === 'dunkel';
const b = await chromium.launch(); const page = await b.newPage({ viewport: { width: breite, height: 900 } });
const fehler = []; page.on('pageerror', e => fehler.push(e.message)); page.on('console', m => { if (m.type() === 'error') fehler.push(m.text()); });
await page.goto('http://localhost:8962/leitprogramme/kugel.html'); await page.waitForTimeout(3500);
if (dunkel) { await page.click('#themenschalter'); await page.waitForTimeout(300); }
const name = (s, t) => `${ziel}/${s}-${breite}${dunkel ? 'd' : ''}-${t}.png`;
const setze = (r, w) => r.evaluate((e, w) => { e.value = w; e.dispatchEvent(new Event('input', { bubbles: true })); }, w);
const raus = fig => fig.evaluate(f => { const s = f.querySelector(':scope > svg'), q = s.getBBox(), v = s.viewBox.baseVal;
  return Math.max(v.x - q.x, v.y - q.y, q.x + q.width - v.x - v.width, q.y + q.height - v.y - v.height); });
// Live-Zeile: Ragt ein nicht umbrechbares Stück (.nb) aus dem Kasten?
const breit = fig => fig.evaluate(f => { const k = f.querySelector('.sim-formel'), q = k.getBoundingClientRect(); let m = k.scrollWidth - k.clientWidth;
  k.querySelectorAll('.nb').forEach(e => { const r = e.getBoundingClientRect(); m = Math.max(m, r.right - q.right, q.left - r.left); }); return m; });
let ecken = 0;
for (const id of ['sim1', 'sim2', 'sim3', 'sim4', 'sim5']) {
  const fig = page.locator('#' + id); await fig.scrollIntoViewIfNeeded();
  await fig.screenshot({ path: name(id, 'start') });
  const regler = await fig.locator('input[type=range]').all();
  for (const r of regler) {
    const p = await r.getAttribute('data-p'), def = await r.evaluate(e => e.defaultValue);
    for (const n of ['min', 'max']) {
      await setze(r, await r.evaluate((e, n) => e[n], n));
      await page.waitForTimeout(120); await fig.screenshot({ path: name(id, p + '-' + n) });
      const q = await raus(fig); if (q > 1) fehler.push(`${id} ${p} ${n}: Zeichnung ragt ${q.toFixed(0)} Einheiten aus dem Rahmen`);
    }
    await setze(r, def);
  }
  // jede Auswahl, darin jede Ecke des Reglerbereichs
  const wahl = fig.locator('select'), optionen = await wahl.count() ? await wahl.first().evaluate(s => [...s.options].map(o => o.value)) : [null];
  for (const o of optionen) {
    if (o !== null) await wahl.first().selectOption(o);
    for (let m = 0; m < (1 << regler.length); m++) {
      for (let i = 0; i < regler.length; i++) await setze(regler[i], await regler[i].evaluate((e, hi) => hi ? e.max : e.min, !!(m >> i & 1)));
      await page.waitForTimeout(40); ecken++;
      const q = await raus(fig); if (q > 1) fehler.push(`${id} ${o || ''} Ecke ${m}: Zeichnung ragt ${q.toFixed(0)} Einheiten aus dem Rahmen`);
      const u = await breit(fig); if (u > 1) fehler.push(`${id} ${o || ''} Ecke ${m}: Live-Zeile ragt ${u.toFixed(0)} px aus dem Kasten`);
      const t = await fig.locator('.sim-formel').innerText(); if (/NaN|undefined|Infinity/.test(t)) fehler.push(`${id} ${o || ''} Ecke ${m}: ${t}`);
      if (m === (1 << regler.length) - 1 && o !== null) await fig.screenshot({ path: name(id, 'wahl-' + o + '-max') });
    }
    for (const r of regler) await setze(r, await r.evaluate(e => e.defaultValue));
    if (o !== null) { await page.waitForTimeout(80); await fig.screenshot({ path: name(id, 'wahl-' + o) }); }
  }
  if (optionen[0] !== null) await wahl.first().selectOption(optionen[0]);
  const n = +(await fig.locator('.ls-nr').innerText()).split('/')[1];
  for (let i = 1; i <= n; i++) {
    await page.waitForTimeout(500); await fig.screenshot({ path: name(id, 'aufgabe' + i) });
    const u = await breit(fig); if (u > 1) fehler.push(`${id} Aufgabe ${i}: Live-Zeile ragt ${u.toFixed(0)} px aus dem Kasten`);
    await fig.locator('.ls-weiter').click();
  }
  await page.waitForTimeout(300); await fig.screenshot({ path: name(id, 'ende') });
}
console.log(fehler.length ? 'SEITENFEHLER:\n' + fehler.join('\n') : 'keine Seitenfehler', '·', ecken, 'Ecken geprüft · Breite', breite, dunkel ? 'dunkel' : 'hell');
await b.close();
