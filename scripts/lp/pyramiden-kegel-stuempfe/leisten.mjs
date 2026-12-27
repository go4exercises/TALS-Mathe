// Löst jede Leistenaufgabe der fünf Simulationen mit ihren Zielwerten und prüft: vorher kein ✓, die Live-Zeile
// verbirgt das Gefragte («?»), nachher ✓ und Auflösung, kein roher LaTeX-Text in Leiste und Live-Zeile.
//
//   node scripts/lp/pyramiden-kegel-stuempfe/leisten.mjs [bildordner]      (braucht den Vorschau-Server auf Port 8961)
//
// Die Zielwerte stehen hier ein zweites Mal, unabhängig vom Seitenskript; zahlen.py rechnet sie nach.
import { chromium } from 'playwright';
const B = process.argv[2];
// je Aufgabe: Liste von Schritten [Regler/Schalter/Auswahl, Wert]; fragt: Zahl der «?» in der Live-Zeile vor dem ✓
const ZIELE = {
  sim1: [ { s: [['d1', true], ['d2', true], ['w', -60], ['w', 60]], fragt: 0 },
          { s: [['a', 5], ['h', 6]], fragt: 3 }, { s: [['a', 8], ['h', 7]], fragt: 1 },
          { s: [['a', 9], ['h', 6]], fragt: 3 }, { s: [['a', 3], ['h', 2]], fragt: 3 } ],
  sim2: [ { s: [['n', 0], ['n', 11]], fragt: 0 }, { s: [['n', 6]], fragt: 0 }, { s: [['form', 'kegel'], ['n', 7]], fragt: 0 },
          { s: [['a', 5], ['h', 6]], fragt: 2 }, { s: [['form', 'kegel'], ['a', 6], ['h', 7]], fragt: 2 }, { s: [['a', 3], ['h', 9]], fragt: 2 } ],
  sim3: [ { s: [['t', 100], ['t', 0]], fragt: 0 }, { s: [['r', 4], ['h', 7], ['t', 100]], fragt: 0 },
          { s: [['r', 6], ['h', 4.5]], fragt: 5 }, { s: [['r', 5], ['h', 5]], fragt: 2 },
          { s: [['r', 4], ['h', 3]], fragt: 5 }, { s: [['r', 2], ['h', 1.5]], fragt: 5 } ],
  sim4: [ { s: [['k', 0.1], ['k', 0.9]], fragt: 0 }, { s: [['k', 0.6]], fragt: 3 }, { s: [['k', 0.8]], fragt: 0 },
          { s: [['form', 'pyramide'], ['k', 0.5]], fragt: 1 }, { s: [['form', 'pyramide'], ['k', 0.4]], fragt: 3 }, { s: [['k', 0.25]], fragt: 1 } ],
  sim5: [ { s: [['erg', true], ['r', 1], ['r', 4.5]], fragt: 0 }, { s: [['R', 6], ['h', 4], ['r', 4]], fragt: 4 },
          { s: [['R', 5], ['r', 2], ['h', 4]], fragt: 2 }, { s: [['R', 4], ['r', 2], ['h', 7]], fragt: 3 },
          { s: [['R', 6], ['r', 3], ['h', 5]], fragt: 2 } ]
};
const b = await chromium.launch(); const page = await b.newPage({ viewport: { width: 1280, height: 1000 } });
const fehler = []; page.on('pageerror', e => fehler.push('Seitenfehler: ' + e.message));
await page.goto('http://localhost:' + (process.env.PORT || 8961) + '/leitprogramme/pyramiden-kegel-stuempfe.html'); await page.waitForTimeout(3500);
let n = 0;
for (const id of Object.keys(ZIELE)) {
  const fig = page.locator('#' + id); await fig.scrollIntoViewIfNeeded();
  const anz = +(await fig.locator('.ls-nr').innerText()).split('/')[1];
  if (anz !== ZIELE[id].length) fehler.push(`${id}: ${anz} Aufgaben auf der Seite, ${ZIELE[id].length} Ziele hier`);
  for (let i = 0; i < ZIELE[id].length; i++) {
    const z = ZIELE[id][i], wo = `${id} Aufgabe ${i + 1}`; n++;
    await page.waitForTimeout(350);
    if ((await fig.locator('.ls-ok').innerText()).trim()) fehler.push(wo + ': schon gelöst, bevor etwas bewegt ist');
    const fr = await fig.locator('.sim-formel .lv-frage').count();
    if (fr !== z.fragt) fehler.push(`${wo}: ${fr} verborgene Werte, erwartet ${z.fragt}`);
    for (let j = 0; j < z.s.length; j++) {
      const [p, w] = z.s[j];
      await fig.locator(`[data-p="${p}"]`).evaluate((e, w) => {
        if (e.type === 'checkbox') { e.checked = w; e.dispatchEvent(new Event('change', { bubbles: true })); }
        else if (e.tagName === 'SELECT') { e.value = w; e.dispatchEvent(new Event('change', { bubbles: true })); }
        else { e.value = w; e.dispatchEvent(new Event('input', { bubbles: true })); }
      }, w);
      await page.waitForTimeout(60);
      if (j < z.s.length - 1 && (await fig.locator('.ls-ok').innerText()).trim()) fehler.push(`${wo}: ✓ schon nach Schritt ${j + 1} von ${z.s.length}`);
    }
    await page.waitForTimeout(700);
    if (!(await fig.locator('.ls-ok').innerText()).trim()) fehler.push(wo + ': kein ✓ mit den Zielwerten');
    if (!(await fig.locator('.ls-aufl').count())) fehler.push(wo + ': keine Auflösung nach dem ✓');
    if (await fig.locator('.sim-formel .lv-frage').count()) fehler.push(wo + ': Live-Zeile zeigt nach dem ✓ noch «?»');
    const roh = await fig.evaluate(f => [f.querySelector('.leiste').innerText, f.querySelector('.sim-formel').innerText].join(' '));
    if (/\\[a-zA-Z(\[]|\$|undefined|NaN/.test(roh)) fehler.push(wo + ': roher Text: ' + roh.match(/.{0,30}(\\[a-zA-Z(\[]|\$|undefined|NaN).{0,30}/)[0]);
    if (B) await fig.screenshot({ path: `${B}/${id}-geloest${i + 1}.png` });
    await fig.locator('.ls-weiter').click();
  }
  await page.waitForTimeout(300);
  const ende = await fig.locator('.ls-text').innerText();
  if (!/^Alle \d+ Aufgaben gelöst/.test(ende)) fehler.push(`${id}: Schlusszeile «${ende}»`);
}
console.log(fehler.length ? 'FEHLER:\n' + fehler.join('\n') : `alle ${n} Leistenaufgaben mit den Zielwerten gelöst, vorher offen, Gefragtes verborgen`);
await b.close(); process.exit(fehler.length ? 1 : 0);
