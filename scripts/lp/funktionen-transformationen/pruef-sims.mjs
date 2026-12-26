// Bilder der fünf Simulationen: jede Leistenaufgabe im gelösten Zustand, dazu die Reglerenden,
// bei 1280 und 360 px, hell und dunkel. Misst dabei, ob etwas aus der Figur ragt und ob im
// gerenderten Text rohes LaTeX (Rückstrich, \( ) stehen bleibt.
//
//   SP=<Ordner für die Bilder> node scripts/lp/funktionen-transformationen/pruef-sims.mjs [http://localhost:8958]
//
// Braucht einen laufenden Server im Repo-Root. Exit 1 bei Befunden.
import { chromium } from 'playwright';
const basis = process.argv[2] || 'http://localhost:8958';
const SP = process.env.SP || '.';
const ZIELE = {
  sim1: [{ k: 2, x: 3 }, { k: 5, x: -4 }, { k: 4, x: -1 }, { k: 6, x: 2 }, { k: 2, x: 2 }, { k: 5, x: 0 }, { k: 6, x: -2 }],
  sim2: [{ u: 1, v: 1, k: 2 }, { k: 1, u: 2, v: -3 }, { k: 2, u: -2, v: 3 }, { k: 3, u: 1, v: -2 }, { k: 4, u: 2, v: 3 }, { k: 5, u: -1, v: -2 }, { k: 2, u: 5, v: -2 }, { k: 3, u: -3, v: 3 }],
  sim3: [{ a: 6, sp: true }, { k: 2, a: 1 }, { k: 3, a: 1, u: -1, v: 1 }, { k: 4, a: 2, v: 4 }, { k: 2, sp: true, u: -2 }, { k: 2, a: 5, sp: true, u: 3 }, { k: 1, a: 3, u: 2, v: 3 }, { k: 4, sp: true }],
  sim4: [{ a: -2, b: 2 }, { p: 1, a: -3, b: 2 }, { p: 1, a: 3, b: 5 }, { p: 2, a: 0, b: 4 }, { p: 3, a: 1.5, b: 2 }, { p: 2, a: 4, b: 6 }],
  sim5: [{ i: 24 }, { s: 1, i: 12 }, { s: 1, i: 4 }, { s: 2, i: 15 }, { s: 3, i: 8 }, { s: 3, i: 2 }],
};
const ENDEN = {
  sim1: [{ k: 8, x: -5 }, { k: 5, x: 7 }, { k: 3, x: 7 }, { k: 7, x: -5 }],
  sim2: [{ k: 3, u: -5, v: -5 }, { k: 4, u: 5, v: 5 }, { k: 5, u: 5, v: -5 }, { k: 2, u: -5, v: 5 }, { k: 1, u: 5, v: 5 }],
  sim3: [{ k: 3, a: 0, u: -4, v: -4 }, { k: 4, a: 7, u: 4, v: 4 }, { k: 1, a: 0, u: 4, v: 4, sp: true }, { k: 2, a: 7, u: -4, v: -4, sp: true }],
  sim4: [{ p: 1, a: -5, b: 7 }, { p: 2, a: -5, b: -4.5 }, { p: 3, a: 7, b: -5 }, { p: 2, a: 6.5, b: 7 }],
  sim5: [{ s: 1, i: 0 }, { s: 2, i: 24 }, { s: 3, i: 0 }, { s: 3, i: 24 }, { s: 2, i: 0 }],
};
const browser = await chromium.launch();
let fehler = 0;
for (const [breite, thema] of [[1280, 'light'], [360, 'light'], [360, 'dark'], [1600, 'dark']]) {
  const page = await browser.newPage({ viewport: { width: breite, height: 900 }, colorScheme: thema });
  const js = []; page.on('pageerror', e => js.push(e.message));
  await page.goto(basis + '/leitprogramme/funktionen-transformationen.html');
  await page.waitForTimeout(3500);
  for (const id of Object.keys(ZIELE)) {
    const fig = page.locator('#' + id);
    const lauf = async (z, name) => {
      const r = await page.evaluate(([id, z]) => {
        const fig = document.getElementById(id);
        for (const [k, v] of Object.entries(z)) {
          if (k === 'sp') { const c = fig.querySelector('.sim-schalter input'); if (c.checked !== v) { c.checked = v; c.dispatchEvent(new Event('change', { bubbles: true })); } continue; }
          const inp = fig.querySelector('input[data-p="' + k + '"]'); inp.value = v; inp.dispatchEvent(new Event('input', { bubbles: true }));
        }
        const R = fig.getBoundingClientRect(), aus = [];
        for (const e of fig.querySelectorAll('.sim-formel, .leiste, .sl-row, svg, .sl-grp, .sl-val')) {
          const r = e.getBoundingClientRect();
          if (r.right > R.right + 1 || r.left < R.left - 1) aus.push('ragt hinaus: ' + (e.className.baseVal || e.className || e.tagName));
        }
        const bild = fig.querySelector(':scope > svg'), svg = bild.getBoundingClientRect();   // das Bild der Simulation; MathJax setzt die Leiste auch als svg mit role=img
        for (const t of bild.querySelectorAll('text')) {
          const r = t.getBoundingClientRect(); if (!r.width) continue;   // oben 8 px Spielraum: der Kasten der kursiven Achsennamen ist höher als der Buchstabe
          if (r.right > svg.right + 2 || r.left < svg.left - 2 || r.top < svg.top - 8 || r.bottom > svg.bottom + 2) aus.push('Text ausserhalb des Bildes: ' + t.textContent);
        }
        const text = fig.querySelector('.sim-formel').innerText + ' ' + fig.querySelector('.ls-text').innerText;
        if (/\\\(|\\[a-z]+|NaN|undefined|Infinity/.test(text)) aus.push('roher Text: ' + text.slice(0, 120));
        if (document.documentElement.scrollWidth > document.documentElement.clientWidth + 1) aus.push('Seite scrollt seitlich');
        return aus;
      }, [id, z]);
      await page.waitForTimeout(350);
      await fig.screenshot({ path: `${SP}/${id}-${breite}-${thema}-${name}.png` });
      r.forEach(m => { console.log(`[FEHLER] ${id} ${breite} ${thema} ${name}: ${m}`); fehler++; });
    };
    await fig.scrollIntoViewIfNeeded();
    for (let i = 0; i < ZIELE[id].length; i++) {
      await lauf(ZIELE[id][i], 'aufg' + (i + 1));
      await fig.locator('.ls-weiter').click();
    }
    if (breite !== 1600) for (let i = 0; i < ENDEN[id].length; i++) await lauf(ENDEN[id][i], 'ende' + (i + 1));
  }
  if (js.length) { console.log('[FEHLER] JS: ' + js.join(' | ')); fehler++; }
  await page.close();
}
await browser.close();
console.log(fehler ? `\n${fehler} Befund(e).` : '\nSIMULATIONEN OHNE BEFUND (Bilder in ' + SP + ').');
process.exit(fehler ? 1 : 0);
