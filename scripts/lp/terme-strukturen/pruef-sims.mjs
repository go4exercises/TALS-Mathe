// Löst jede Aufgabe der beiden Regler-Simulationen (Regel-Prüfstand #sim1, Flächen-Umbau #sim3) wirklich —
// pruef-leiste.mjs überspringt sie nur — und legt Bilder ab: Reglerenden, 360/1280/1600 px, hell und dunkel.
//
//   node scripts/lp/terme-strukturen/pruef-sims.mjs [http://localhost:8951] [Bildordner]
//
// Regel-Prüfstand zusätzlich (Prüfung 24.12.2026, H1/H2/M10 — nur im Bild sichtbar gewesen): In jeder Aufgabe steht die
// Regel als Formel im Kopf und die Zahlenzeile im eigenen Kasten; an allen vier Ecken des Reglerbereichs liegen beide
// Balken samt Zahl im Bild, der längere Balken gehört zum grösseren Betrag, und der längste Balken des Bereichs ist
// mindestens 100 Einheiten lang (von 420).
// Braucht einen laufenden Server im Repo-Root. Exit 1, wenn eine Aufgabe mit der Musterlösung nicht ✓ zeigt, schon
// beim Erscheinen gelöst ist, eine «fast richtige» Einstellung angenommen wird oder die Seite seitlich scrollt.
import { chromium } from 'playwright';
const BASIS = process.argv[2] || 'http://localhost:8951', BILDER = process.argv[3] || '';
const URL_ = BASIS + '/leitprogramme/terme-strukturen.html';
const fehler = [];
const browser = await chromium.launch();
async function seite(breite, dunkel){
  const ctx = await browser.newContext({ viewport: { width: breite, height: 900 }, colorScheme: dunkel ? 'dark' : 'light' });
  const page = await ctx.newPage();
  page.on('pageerror', e => fehler.push('JS: ' + e.message));
  await page.goto(URL_);
  await page.waitForFunction(() => window.MathJax && MathJax.startup && document.querySelector('#sim1 .leiste .ls-text'));
  await page.waitForTimeout(900);
  return page;
}
const geloest = (page, id) => page.evaluate(i => document.querySelector('#' + i + ' .leiste').classList.contains('geloest'), id);
const weiter = async (page, id) => { await page.click('#' + id + ' .ls-weiter'); await page.waitForTimeout(80); };
async function regler(page, id, werte){
  await page.evaluate(([i, w]) => {
    const fig = document.getElementById(i);
    for (const p in w){ const r = fig.querySelector('input[data-p="' + p + '"]'); r.value = w[p]; r.dispatchEvent(new Event('input', { bubbles: true })); }
  }, [id, werte]);
}
async function bild(page, id, name){ if (!BILDER) return; await page.waitForTimeout(300); await page.locator('#' + id).screenshot({ path: BILDER + '/' + name + '.png' }); }

const REGELTEXT = ['(a + b)^2', '(a + b)^2', '(a \\cdot b)^2', '\\sqrt{a + b}', '\\sqrt{a \\cdot b}', '(a - b)^2'];
async function pruefstand(page, k, marke){
  const ecken = await page.evaluate(() => { const f = document.getElementById('sim1'), a = f.querySelector('[data-p=a]'), b = f.querySelector('[data-p=b]'); return [+a.max, +b.max]; });
  let laengster = 0;
  for (const [n, w] of [['min', { a: 0, b: 0 }], ['amax', { a: ecken[0], b: 0 }], ['bmax', { a: 0, b: ecken[1] }], ['max', { a: ecken[0], b: ecken[1] }], ['mitte', { a: Math.ceil(ecken[0] / 2), b: Math.floor(ecken[1] / 3) }]]){
    await regler(page, 'sim1', w);
    const m = await page.evaluate(() => {
      const f = document.getElementById('sim1'), kopf = f.querySelector('.pb-regel'), zeile = f.querySelector('div.sim-formel'), svg = f.querySelector(':scope > svg');
      const zahl = t => parseFloat(t.replace('−', '-').replace(/\s/g, ''));
      const r = [...svg.querySelectorAll('rect')].map(q => ({ x: +q.getAttribute('x'), w: +q.getAttribute('width') }));
      const t = [...svg.querySelectorAll('.pb-zahl')].map(q => { const b = q.getBBox(); return { wert: zahl(q.textContent), rechts: b.x + b.width }; });
      const tex = (kopf.querySelector('mjx-container') && (kopf.querySelector('mjx-assistive-mml') || kopf).textContent) || '';
      return { kopf: kopf.textContent, kopfMath: kopf.querySelectorAll('mjx-container').length, zeile: zeile.textContent, r, t, hoehe: zeile.getBoundingClientRect().height };
    });
    const wo = `sim1 Aufgabe ${k + 1} (${n}, ${marke})`;
    if (!/Auf dem Prüfstand/.test(m.kopf) || m.kopfMath < 1) fehler.push(`${wo}: Die Regel steht nicht im Kopf («${m.kopf.slice(0, 40)}»)`);
    if (/links:/.test(m.kopf)) fehler.push(`${wo}: Die Zahlenzeile hat den Kopf überschrieben`);
    if (!/links:.*rechts:/s.test(m.zeile) || m.hoehe < 20) fehler.push(`${wo}: Die Zahlenzeile «links … rechts …» fehlt`);
    if (m.r.length !== 2 || m.t.length !== 2){ fehler.push(`${wo}: ${m.r.length} Balken, ${m.t.length} Zahlen statt je 2`); continue; }
    m.r.forEach((q, i) => { if (q.x + q.w > 400) fehler.push(`${wo}: Balken ${i + 1} reicht bis ${Math.round(q.x + q.w)} (Bild 420 breit)`); laengster = Math.max(laengster, q.w); });
    m.t.forEach((q, i) => { if (q.rechts > 420) fehler.push(`${wo}: Zahl ${i + 1} ragt bis ${Math.round(q.rechts)} aus dem Bild`); });
    const d = Math.abs(m.t[0].wert) - Math.abs(m.t[1].wert), dw = m.r[0].w - m.r[1].w;
    if (Math.abs(d) > 1e-9 && d * dw <= 0 && Math.max(m.r[0].w, m.r[1].w) > 1.6) fehler.push(`${wo}: Beträge ${m.t[0].wert} und ${m.t[1].wert}, aber Balken ${m.r[0].w.toFixed(1)} und ${m.r[1].w.toFixed(1)}`);
    if (Math.abs(d) < 1e-9 && Math.abs(dw) > 0.5) fehler.push(`${wo}: gleiche Beträge, verschiedene Balken`);
    if ((n === 'min' || n === 'max') && (marke === '1280h' || marke === '360h')) await bild(page, 'sim1', `pb-a${k + 1}-${n}-${marke}`);
  }
  if (laengster < 100) fehler.push(`sim1 Aufgabe ${k + 1} (${marke}): längster Balken im ganzen Reglerbereich nur ${laengster.toFixed(0)} von 420`);
}

// Musterlösungen und je eine «fast richtige» Einstellung, die NICHT gelten darf.
const LOES = {
  sim1: [ { gut: [{ a: 3, b: 5 }], fast: { a: 4, b: 4 } }, { gut: [{ a: 0, b: 7 }], fast: { a: 1, b: 1 } },
          { gut: [{ b: 0 }, { b: 10 }], fast: null, vorher: [{ b: 0 }] }, { gut: [{ a: 8, b: 15 }], fast: { a: 8, b: 8 } },      // Wurzelregeln: Reglerstand = Wurzel der Zahl
          { gut: [{ a: 2, b: 3 }], fast: { a: 3, b: 3 } }, { gut: [{ a: 5, b: 5 }], fast: { a: 5, b: 0 } } ],
  sim3: [ { gut: [{ u: 100 }], fast: { u: 95 } }, { gut: [{ a: 20, b: 2, u: 100 }], fast: { a: 20, b: 2, u: 0 } },
          { gut: [{ a: 30, b: 4, u: 100 }], fast: { a: 30, b: 2, u: 100 } }, { gut: [{ b: 2, u: 100 }], fast: { b: 3, u: 100 } },
          { gut: [{ a: 15, b: 2, u: 100 }], fast: { a: 15, b: 3, u: 100 } } ]
};
for (const [breite, dunkel] of [[1280, false], [360, false], [1600, true], [360, true]]){
  const page = await seite(breite, dunkel), marke = breite + (dunkel ? 'd' : 'h');
  for (const id of ['sim1', 'sim3']){
    await page.locator('#' + id).scrollIntoViewIfNeeded();
    for (let k = 0; k < LOES[id].length; k++){
      const L = LOES[id][k];
      if (await geloest(page, id)) fehler.push(`${id} Aufgabe ${k + 1}: gelöst, sobald sie erscheint`);
      if (L.fast){ await regler(page, id, L.fast); if (await geloest(page, id)) fehler.push(`${id} Aufgabe ${k + 1}: «fast richtig» ${JSON.stringify(L.fast)} wird angenommen`); }
      if (L.vorher){ for (const w of L.vorher) await regler(page, id, w); if (await geloest(page, id)) fehler.push(`${id} Aufgabe ${k + 1}: schon nach dem halben Weg gelöst`); }
      for (const w of L.gut) await regler(page, id, w);
      if (!(await geloest(page, id))) fehler.push(`${id} Aufgabe ${k + 1}: Musterlösung ${JSON.stringify(L.gut)} gibt kein ✓ (${marke})`);
      await bild(page, id, `${id}-a${k + 1}-${marke}`);
      if (id === 'sim1') await pruefstand(page, k, marke);
      await weiter(page, id);
    }
    await bild(page, id, `${id}-ende-${marke}`);
  }
  // Reglerenden
  await page.reload(); await page.waitForFunction(() => window.MathJax && document.querySelector('#sim1 .leiste .ls-text')); await page.waitForTimeout(900);
    for (const [n, w] of [['klein', { a: 8, b: 6, u: 0 }], ['klein-halb', { a: 8, b: 6, u: 50 }], ['klein-um', { a: 8, b: 6, u: 100 }], ['gross', { a: 50, b: 1, u: 100 }], ['gross0', { a: 50, b: 6, u: 0 }]]){
    await regler(page, 'sim3', w); await bild(page, 'sim3', `sim3-${n}-${marke}`); }
  const quer = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  if (quer > 1) fehler.push(`seitliches Scrollen bei ${breite} px: ${quer} px`);
  if (BILDER) await page.screenshot({ path: `${BILDER}/seite-${marke}.png`, fullPage: true });
  await page.context().close();
}
await browser.close();
for (const f of fehler) console.log('[FEHLER] ' + f);
console.log(fehler.length ? `\n${fehler.length} Problem(e).` : '\nALLE SIMULATIONEN BESTANDEN (2 Simulationen, 11 Aufgaben, 4 Ansichten)');
process.exit(fehler.length ? 1 : 0);
