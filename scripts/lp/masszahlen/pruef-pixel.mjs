// Erreichbarkeit der Leistenziele mit echten Mausklicks (Prüfung H2, 25.12.2026), bei 360 und 1280 px.
// Für jeden Regler wird jeder Pixel der Bahn angeklickt und gezählt, wie viele Pixel auf jeden Wert fallen.
// Dann wird jede Leistenaufgabe mit Klicks gelöst (ein Pixel je verlangtem Reglerwert) und das ✓ der Leiste geprüft.
// Verlangt: Jede Aufgabe hat einen Lösungsweg, bei dem jeder nötige Reglerwert mindestens MINPX Pixel breit ist.
//   node scripts/lp/masszahlen/pruef-pixel.mjs http://127.0.0.1:<port> [sim4,sim5]     (dauert für alle fünf rund 10 Minuten)
import { chromium } from 'playwright';
const basis = process.argv[2] || 'http://127.0.0.1:8950', MINPX = 2;
// je Aufgabe (ab der zweiten; die erste ist «Erkunde») die möglichen Lösungen: Regler → Wert. Werte aus pruef-sims.mjs
// und python3; bei Bereichen stehen alle Reglerwerte des Bereichs als eigene Lösungen.
const reihe = (p, werte, fest = {}) => werte.map(w => ({ ...fest, [p]: w }));
const LOES = {
  sim1: [reihe('w', [15]), reihe('w', [0, 1, 2]), reihe('w', [0, 3, 6, 7]), reihe('w', [2]), reihe('w', [4]), reihe('w', [3])],
  sim2: [reihe('n', [6]), [{ w: 20 }], reihe('w', [2, 3, 4, 5, 6]), reihe('n', [5, 8, 9]), reihe('w', [7, 8, 9, 10, 12, 15, 20], { n: 9 }), reihe('w', [0, 1, 2, 3, 4, 5, 6])],
  sim3: [[{ c: 2 }], [{ k: 0 }], [{ k: 0.5 }], [{ c: 2, k: 0.75 }], [{ w: 15 }], [{ w: 3 }]],
  sim4: [[{ w: 80 }], [{ w: 24 }], [{ w: 27 }], [{ w: 0 }], [{ w: 8 }]],
  sim5: [reihe('w', [3500, 4000, 4500]), reihe('w', [10000, 10500, 11000]), reihe('w', [3000, 3500, 4000]), reihe('w', [3000, 3500, 4000, 4500, 5000, 5500]),
         reihe('w', [34500, 35000, 36000, 37000, 38000, 39000, 40000])]
};
const NUR = process.argv[3] ? process.argv[3].split(',') : Object.keys(LOES);
const b = await chromium.launch(); let schlecht = 0;
for (const breite of [360, 1280]) {
  const page = await b.newPage({ viewport: { width: breite, height: 900 } });
  await page.goto(basis + '/leitprogramme/masszahlen.html'); await page.waitForTimeout(1500);
  async function klick(sim, p, dx) {           // Klick auf den Pixel dx ab dem linken Rand der Bahn (die Bahn kann sich mit dem Aufgabentext
    // seitlich verschieben, darum kein fester Bildschirmpixel); vorher den Knopf ans andere Ende (sonst trifft der Klick den Knopf)
    const inp = page.locator('#' + sim + ' input[data-p="' + p + '"]');
    await inp.evaluate(i => i.scrollIntoView({ block: 'center' }));
    const c = await inp.boundingBox();
    const start = await inp.inputValue();
    await inp.evaluate((i, links) => { i.value = links ? i.max : i.min; }, dx < c.width / 2);
    await page.mouse.click(c.x + dx, c.y + c.height / 2);
    return { wert: +(await inp.inputValue()), start: +start };
  }
  for (const sim of NUR) {
    // 1. Pixelkarte je Regler
    const karte = {}, bahn = {};
    const ps = await page.locator('#' + sim + ' input[type=range]').evaluateAll(l => l.map(i => i.dataset.p));
    for (const p of ps) {
      const inp = page.locator('#' + sim + ' input[data-p="' + p + '"]');
      await inp.evaluate(i => i.scrollIntoView({ block: 'center' }));
      const c = await inp.boundingBox(); karte[p] = {}; bahn[p] = Math.round(c.width);
      for (let dx = 0; dx <= Math.floor(c.width); dx++) {
        const r = await klick(sim, p, dx); (karte[p][r.wert] = karte[p][r.wert] || []).push(dx);
      }
    }
    // 2. jede Aufgabe mit Klicks lösen
    const weiter = page.locator('#' + sim + ' .ls-weiter'), ok = page.locator('#' + sim + ' .ls-ok');
    // zurück auf Aufgabe 1: Seite neu laden wäre teuer; die Leiste steht nach der Pixelkarte noch auf Aufgabe 1 (✓ durch Bewegen)
    for (let a = 0; a < LOES[sim].length; a++) {
      await weiter.evaluate(k => k.click()); await page.waitForTimeout(60);              // nächste Aufgabe (setzt die Regler zurück)
      let beste = null;
      for (const l of LOES[sim][a]) {
        const px = Math.min(...Object.keys(l).map(p => (karte[p][l[p]] || []).length));
        if (!beste || px > beste.px) beste = { l, px };
      }
      const summe = {};                                   // Pixel, die insgesamt zum Ziel führen (Summe über alle Lösungen, je Regler)
      for (const l of LOES[sim][a]) for (const p of Object.keys(l)) (summe[p] = summe[p] || new Set()).add(l[p]);
      const breitePx = Object.keys(summe).map(p => p + ': ' + [...summe[p]].reduce((s, w) => s + (karte[p][w] || []).length, 0) + ' px').join(', ');
      let geloest = false; const gelesen = [];
      if (beste.px > 0) {
        for (const p of Object.keys(beste.l)) {
          // Die Bahn ist je nach Breite der Wertanzeige ein paar Pixel schmaler oder breiter als beim Kartieren: von der
          // Mitte des kartierten Bereichs aus nach beiden Seiten suchen, bis der Klick den Wert trifft (höchstens ±12 px).
          const xs = karte[p][beste.l[p]], mitte = xs[Math.floor(xs.length / 2)]; let r = null;
          for (let k = 0; k <= 24; k++) { const dx = mitte + (k % 2 ? -1 : 1) * Math.ceil(k / 2); if (dx < 0) continue; r = await klick(sim, p, dx); if (r.wert === beste.l[p]) break; }
          gelesen.push(p + '=' + r.wert);
        }
        await page.waitForTimeout(250);
        geloest = (await ok.textContent()).includes('✓');
      }
      const gut = geloest && beste.px >= MINPX; if (!gut) schlecht++;
      console.log((gut ? '[OK]     ' : '[FEHLER] ') + breite + ' px ' + sim + ' Aufgabe ' + (a + 2) + ': ' + JSON.stringify(beste.l) + ' — schmalster nötiger Wert ' + beste.px + ' px, Zielbereich ' + breitePx
        + (geloest ? '' : ' — mit Klick NICHT gelöst [' + gelesen.join(', ') + '; Leiste: ' + (await page.locator('#' + sim + ' .leiste').innerText()).replace(/\s+/g, ' ').slice(0, 90) + ']') + '  (Bahn ' + Object.keys(beste.l).map(p => bahn[p]).join('/') + ' px)');
    }
  }
  await page.close();
}
await b.close();
console.log(schlecht ? schlecht + ' AUFGABEN NICHT SICHER EINSTELLBAR' : 'ALLE LEISTENZIELE MIT KLICKS ERREICHBAR (360 und 1280 px, mindestens ' + MINPX + ' px je nötigem Reglerwert)');
process.exit(schlecht ? 1 : 0);
