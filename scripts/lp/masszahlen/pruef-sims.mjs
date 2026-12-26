// Löst jede Aufgabe der fünf Aufgabenleisten des Leitprogramms Datenanalyse: Masszahlen wirklich
// (pruef-leiste.mjs überspringt sie nur), prüft Anzeigen gegen nachgerechnete Werte und legt Bilder der
// Simulationen ab — an den Reglerenden, bei 360, 1280 und 1600 px, hell und dunkel.
//
//   node scripts/lp/masszahlen/pruef-sims.mjs [http://127.0.0.1:8950] [Bildordner]
//
// Braucht einen laufenden Server im Repo-Root. Exit 1, wenn eine Aufgabe nicht lösbar ist, schon beim Erscheinen
// gelöst ist, eine Anzeige nicht stimmt oder die Seite seitlich scrollt.
// Die Sollwerte der Anzeigen sind mit python3 (statistics, numpy.percentile) nachgerechnet, nicht mit dem Seitenskript.
import { chromium } from 'playwright';

const BASIS = process.argv[2] || 'http://127.0.0.1:8950';
const BILDER = process.argv[3] || '';
const URL_ = BASIS + '/leitprogramme/masszahlen.html';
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
const text = (page, wahl) => page.evaluate(w => document.querySelector(w).textContent.replace(/\s+/g, ' '), wahl);
async function bild(page, id, name) {
  if (!BILDER) return;
  await page.locator('#' + id).screenshot({ path: BILDER + '/' + name + '.png' });
}
// Eine Aufgabe darf nicht schon durch einen falschen Zwischenstand gelöst sein
async function nicht(page, id, werte, was) { await regler(page, id, werte); if (await geloest(page, id)) throw new Error(`${id}: ${was} löst die Aufgabe schon`); }

const WEGE = {
  sim1: [
    async p => regler(p, 'sim1', { w: 11 }),
    async p => { await nicht(p, 'sim1', { w: 14 }, 'w = 14'); await regler(p, 'sim1', { w: 15 }); },
    async p => { await nicht(p, 'sim1', { w: 3 }, 'w = 3'); await regler(p, 'sim1', { w: 2 }); },
    async p => { await nicht(p, 'sim1', { w: 5 }, 'w = 5'); await regler(p, 'sim1', { w: 6 }); },
    async p => { await nicht(p, 'sim1', { w: 1 }, 'w = 1'); await regler(p, 'sim1', { w: 2 }); },
    async p => { await nicht(p, 'sim1', { w: 5 }, 'w = 5'); await regler(p, 'sim1', { w: 4 }); },      // achte Person gesetzt (setup)
    async p => { await nicht(p, 'sim1', { w: 2 }, 'w = 2'); await regler(p, 'sim1', { w: 3 }); },
  ],
  sim2: [
    async p => regler(p, 'sim2', { n: 9 }),
    async p => { await nicht(p, 'sim2', { n: 8 }, 'n = 8'); await regler(p, 'sim2', { n: 6 }); },
    async p => regler(p, 'sim2', { w: 20 }),
    async p => { await nicht(p, 'sim2', { w: 7 }, 'w = 7'); await regler(p, 'sim2', { w: 5 }); },
    async p => { await nicht(p, 'sim2', { n: 6 }, 'n = 6'); await regler(p, 'sim2', { n: 8 }); },
    async p => { await nicht(p, 'sim2', { n: 8 }, 'n = 8'); await regler(p, 'sim2', { n: 9 }); },
    async p => { await nicht(p, 'sim2', { w: 7 }, 'w = 7'); await regler(p, 'sim2', { w: 6 }); },        // n = 10 gesetzt (setup)
  ],
  sim3: [
    async p => { await regler(p, 'sim3', { w: 9 }); await regler(p, 'sim3', { c: 1 }); await regler(p, 'sim3', { k: 0.75 }); },
    async p => regler(p, 'sim3', { c: 2 }),
    async p => regler(p, 'sim3', { k: 0 }),
    async p => regler(p, 'sim3', { k: 0.5 }),
    async p => { await nicht(p, 'sim3', { c: 2 }, 'c = 2 allein'); await regler(p, 'sim3', { k: 0.75 }); },
    async p => regler(p, 'sim3', { w: 15 }),
    async p => { await nicht(p, 'sim3', { w: 4 }, 'w = 4'); await regler(p, 'sim3', { w: 3 }); },
  ],
  sim4: [
    async p => regler(p, 'sim4', { w: 9 }),
    async p => regler(p, 'sim4', { w: 80 }),
    async p => { await nicht(p, 'sim4', { w: 23 }, 'w = 23'); await regler(p, 'sim4', { w: 24 }); },
    async p => { await nicht(p, 'sim4', { w: 26 }, 'w = 26'); await nicht(p, 'sim4', { w: 28 }, 'w = 28'); await regler(p, 'sim4', { w: 27 }); },
    async p => regler(p, 'sim4', { w: 0 }),
    async p => regler(p, 'sim4', { w: 8 }),                                                                  // steht auf 80 (setup)
  ],
  sim5: [
    async p => regler(p, 'sim5', { w: 20000 }),
    async p => { await nicht(p, 'sim5', { w: 3000 }, '3000'); await nicht(p, 'sim5', { w: 5000 }, '5000'); await regler(p, 'sim5', { w: 3500 }); await regler(p, 'sim5', { w: 4500 }); },
    async p => { await nicht(p, 'sim5', { w: 9500 }, '9500'); await nicht(p, 'sim5', { w: 11500 }, '11 500'); await regler(p, 'sim5', { w: 10000 }); await regler(p, 'sim5', { w: 11000 }); },
    async p => { await nicht(p, 'sim5', { w: 4500 }, '4500'); await regler(p, 'sim5', { w: 4000 }); },
    async p => { await nicht(p, 'sim5', { w: 6000 }, '6000'); await regler(p, 'sim5', { w: 5500 }); },
    async p => { await nicht(p, 'sim5', { w: 34000 }, '34 000'); await regler(p, 'sim5', { w: 34500 }); },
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
      try { await WEGE[id][k](page); } catch (e) { fehler.push(`Aufgabe ${k + 1}: ` + e.message); }
      await page.waitForTimeout(40);
      if (!(await geloest(page, id))) fehler.push(`${id} Aufgabe ${k + 1}: Lösungsweg führt nicht zu ✓`);
      if (k === n - 1) await bild(page, id, id + '-letzte-aufgabe-1280');
      await weiter(page, id);
    }
    const ende = await text(page, '#' + id + ' .ls-text');
    if (!/Alle \d+ Aufgaben gelöst/.test(ende)) fehler.push(`${id}: Schluss «${ende}»`);
    console.log(`${id}: ${n} Aufgaben gelöst — «${ende}»`);
  }

  // Zahlenproben der Anzeigen (Sollwerte aus python3)
  await page.reload(); await page.waitForTimeout(900);
  const probe = async (was, wahl, muster) => { const t = await text(page, wahl); for (const m of muster) if (!t.includes(m)) fehler.push(`${was}: «${m}» fehlt in «${t}»`); };
  await probe('sim1 Start', '#sim1 [data-rolle="formel"]', ['Mittelwert x = 4', 'x̃ = 3', 'Modus: 2']);
  await probe('sim1 Start', '#sim1 [data-rolle="info"]', ['0; 2; 2; 3; 6; 7; 8', 'n = 7']);
  await regler(page, 'sim1', { w: 6 }); await probe('sim1 w = 6', '#sim1 [data-rolle="formel"]', ['Mittelwert x ≈ 3.71', 'x̃ = 3', 'Modus: 2 und 6']);
  await page.check('#sim1 .sim-schalter input'); await regler(page, 'sim1', { w: 4 });
  await probe('sim1 acht, w = 4', '#sim1 [data-rolle="formel"]', ['Mittelwert x = 3.5', 'x̃ = 3.5', 'Modus: 2 und 4']);
  await probe('sim2 Start', '#sim2 [data-rolle="formel"]', ['Q₁ = 2', 'Q₃ = 7', 'QD = 7 − 2 = 5']);
  for (const [n, w, soll] of [[5, 8, 'QD = 7.5 − 1 = 6.5'], [5, 20, 'QD = 13.5 − 1 = 12.5'], [6, 8, 'QD = 7 − 2 = 5'], [8, 8, 'QD = 6.5 − 2 = 4.5'], [9, 8, 'QD = 6.5 − 2 = 4.5'], [10, 8, 'QD = 7 − 2 = 5'], [10, 0, 'QD = 6 − 2 = 4'], [7, 0, 'QD = 6 − 0 = 6']]) {
    await regler(page, 'sim2', { n, w }); await probe(`sim2 n = ${n}, w = ${w}`, '#sim2 [data-rolle="formel"]', [soll]);
  }
  await probe('sim3 Start', '#sim3 [data-rolle="formel"]', ['s² = 54 : 6 = 9', 's = √s² = 3']);
  await probe('sim3 Start', '#sim3 .abw-tab', ['x = 4', 'Summe 0', 'Summe 54']);
  await regler(page, 'sim3', { w: 15 }); await probe('sim3 w = 15', '#sim3 [data-rolle="formel"]', ['s² = 152 : 6 ≈ 25.33', '≈ 5.03']);
  await regler(page, 'sim3', { w: 3 }); await probe('sim3 w = 3', '#sim3 [data-rolle="formel"]', ['≈ 2.43']);
  await regler(page, 'sim3', { w: 8, c: 2, k: 0.75 }); await probe('sim3 c = 2, k = 0.75', '#sim3 [data-rolle="formel"]', ['s² ≈ 30.38 : 6 ≈ 5.06', 's = √s² = 2.25']);
  await probe('sim3 c = 2, k = 0.75', '#sim3 .abw-tab tr.summe', ['x = 6']);
  await probe('sim4 Start', '#sim4 .formeln', ['=ANZAHL(B2:B23)22', '=MIN(B2:B23)0', '=MAX(B2:B23)8', '=MITTELWERT(B2:B23)4.27', '=STABW.S(B2:B23)1.86', '=MEDIAN(B2:B23)4', '; 1)3', '; 3)5', '; 1)2', '=MODUS.EINF(B2:B23)4']);
  await regler(page, 'sim4', { w: 80 }); await probe('sim4 B12 = 80', '#sim4 .formeln', ['=MAX(B2:B23)80', '=MITTELWERT(B2:B23)7.55', '=STABW.S(B2:B23)16.27', '=MEDIAN(B2:B23)4']);
  await regler(page, 'sim4', { w: 27 }); await probe('sim4 B12 = 27', '#sim4 .formeln', ['=STABW.S(B2:B23)5.16']);
  await probe('sim5 Start', '#sim5 [data-rolle="formel"]', ['Mittelwert ≈ 7071 Fr.', 's ≈ 7914 Fr.', 'Median 4200 Fr.', 'QD = 800 Fr.']);
  await regler(page, 'sim5', { w: 40000 }); await probe('sim5 40 000', '#sim5 [data-rolle="formel"]', ['Mittelwert ≈ 9214 Fr.', 's ≈ 13 580 Fr.', 'Median 4200 Fr.']);
  await regler(page, 'sim5', { w: 3000 }); await probe('sim5 3000', '#sim5 [data-rolle="formel"]', ['Mittelwert ≈ 3929 Fr.', 's ≈ 550 Fr.', 'Median 4000 Fr.', 'QD = 900 Fr.']);
  await page.context().close();
}

// Bilder an den Reglerenden, drei Breiten, hell und dunkel
for (const [breite, dunkel] of [[360, false], [360, true], [1280, false], [1280, true], [1600, false]]) {
  const page = await seite(breite, dunkel);
  const marke = breite + (dunkel ? '-dunkel' : '');
  await bild(page, 'sim1', 'sim1-start-' + marke);
  await regler(page, 'sim1', { w: 0 }); await bild(page, 'sim1', 'sim1-min-' + marke);
  await page.check('#sim1 .sim-schalter input'); await regler(page, 'sim1', { w: 15 }); await bild(page, 'sim1', 'sim1-max-' + marke);
  await regler(page, 'sim1', { w: 2 }); await bild(page, 'sim1', 'sim1-stapel-' + marke);
  await bild(page, 'sim2', 'sim2-start-' + marke);
  await regler(page, 'sim2', { n: 5, w: 0 }); await bild(page, 'sim2', 'sim2-min-' + marke);
  await regler(page, 'sim2', { n: 10, w: 20 }); await bild(page, 'sim2', 'sim2-max-' + marke);
  await bild(page, 'sim3', 'sim3-start-' + marke);
  await regler(page, 'sim3', { w: 15, c: 5, k: 1 }); await bild(page, 'sim3', 'sim3-max-' + marke);
  await regler(page, 'sim3', { w: 0, c: 0, k: 0 }); await bild(page, 'sim3', 'sim3-min-' + marke);
  await regler(page, 'sim3', { w: 5, c: 3, k: 0.25 }); await bild(page, 'sim3', 'sim3-mitte-' + marke);
  await bild(page, 'sim4', 'sim4-start-' + marke);
  await regler(page, 'sim4', { w: 80 }); await bild(page, 'sim4', 'sim4-max-' + marke);
  await bild(page, 'sim5', 'sim5-start-' + marke);
  await regler(page, 'sim5', { w: 3000 }); await bild(page, 'sim5', 'sim5-min-' + marke);
  await regler(page, 'sim5', { w: 40000 }); await bild(page, 'sim5', 'sim5-max-' + marke);
  const quer = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  if (quer > 1) fehler.push(`seitliches Scrollen bei ${marke}: ${quer} px`);
  await page.context().close();
}
await browser.close();
for (const f of fehler) console.log('[FEHLER]', f);
console.log(fehler.length ? `\n${fehler.length} Problem(e).` : '\nALLE SIMULATIONEN BESTANDEN');
process.exit(fehler.length ? 1 : 0);
