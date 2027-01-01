// Löst jede Leistenaufgabe der fünf Simulationen bei 360 px mit ECHTEM Touch (Kontext mit hasTouch, Finger über
// Input.dispatchTouchEvent: derselbe Weg durch den Browser wie ein Finger, samt touch-action und Rollen der Seite).
// Griffe werden in vielen kleinen Bewegungen gezogen, Regler getippt. Geprüft wird:
//   – jede Aufgabe bekommt ihr ✓, kein pointercancel während eines Zugs, die Seite rollt beim Ziehen nicht;
//   – das Bild springt beim Ziehen nicht (Oberkante des <svg> bleibt stehen; die Formelzeile darüber hat feste Höhe);
//   – der Griff landet auf dem verlangten Gitterpunkt (kein Kästchen daneben);
//   – neben dem Bild (Bildunterschrift, Text) rollt die Seite mit dem Finger weiter.
//
//   node scripts/lp/vektoren-komponenten/pruef-finger.mjs [http://localhost:8963]
//
// Braucht einen laufenden Server im Repo-Root. Exit 1 bei Befunden.
import { chromium } from 'playwright';
const basis = process.argv[2] || 'http://localhost:' + (process.env.PORT || 8963);
const SEITE = basis + '/leitprogramme/vektoren-komponenten.html';
const ZIELE = {
  sim1: [[['g', 'g-a', 1, -4]], [['g', 'g-fuss', -5, 3]], [['g', 'g-fuss', -4, -3], ['g', 'g-a', 2, 1]], [['g', 'g-fuss', 0, 0], ['g', 'g-a', -3, 5]], [['g', 'g-fuss', -2, -4], ['g', 'g-a', 4, -1]]],
  sim2: [[['g', 'g-b', -2, 4]], [['g', 'g-b', -4, -1]], [['g', 'g-b', 4, -2]], [['g', 'g-b', -2, 4]], [['r', 's', -1.5]], [['r', 's', -3], ['g', 'g-a', -2, 1]]],
  sim3: [[['g', 'g-a', 3, 4]], [['g', 'g-a', -3, -4]], [['g', 'g-a', 6, -8]], [['g', 'g-a', 0, 0]], [['g', 'g-b', 6, 3]]],
  sim4: [[['r', 'r', 6], ['r', 'p', 120]], [['r', 'r', 5], ['r', 'p', 270]], [['r', 'r', 3], ['r', 'p', 225]], [['r', 'p', 150]], [['r', 'p', 240]]],
  sim5: [[['r', 's', 1], ['r', 't', 2]], [['r', 's', -2], ['r', 't', 1]], [['r', 's', 1], ['r', 't', -1]], [['r', 's', 1.5], ['r', 't', 1.5]], [['r', 's', -2.5], ['r', 't', 0]], [['r', 's', -1], ['r', 't', 0], ['r', 's', 1], ['r', 't', -1]]],
};
const browser = await chromium.launch();
let fehler = 0, zuege = 0, bewegungen = 0, tipps = 0, nachgestellt = 0;
const melde = (...a) => { fehler++; console.log('[FEHLER]', ...a); };
const ctx = await browser.newContext({ viewport: { width: 360, height: 780 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
const page = await ctx.newPage();
const js = []; page.on('pageerror', e => js.push(e.message));
await page.goto(SEITE); await page.waitForTimeout(4000);
const cdp = await ctx.newCDPSession(page);
await page.evaluate(() => { window.__abbruch = 0; document.addEventListener('pointercancel', () => { window.__abbruch++; }, true); });
const finger = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });

async function zeig(sel) {
  await page.evaluate((sel) => { const e = document.querySelector(sel), b = e.getBoundingClientRect();
    if (b.top < 70 || b.bottom > innerHeight - 20) window.scrollTo({ top: scrollY + b.top - Math.max(70, (innerHeight - b.height) / 2), behavior: 'instant' }); }, sel);
  await page.waitForTimeout(80);
}
const lage = (id) => page.evaluate((id) => { const s = document.querySelector('#' + id + ' > svg').getBoundingClientRect(), f = document.querySelector('#' + id + ' .sim-formel').getBoundingClientRect();
  return { y: scrollY, oben: s.top, formel: f.height, abbruch: window.__abbruch,
    schalter: [...document.querySelectorAll('#' + id + ' input[data-s]')].map(c => c.dataset.s + (c.checked ? '+' : '−')).join(' ') || 'ohne Schalter' }; }, id);
const hoehen = {};      // je Simulation und Schalterzustand die gesehenen Höhen der Formelzeile
const merk = (id, l) => { const m = hoehen[id] = hoehen[id] || {}; (m[l.schalter] = m[l.schalter] || new Set()).add(Math.round(l.formel)); };
const bericht = (id) => Object.entries(hoehen[id] || {}).map(([k, v]) => { const h = [...v].sort((a, b) => a - b); if (h.length > 1) melde(id, 'Formelzeile ändert ihre Höhe bei gleichem Schalterzustand (' + k + '):', h.join(', ')); return k + ': ' + h.join(', ') + ' px'; }).join(' · ');
async function zieh(id, cls, x, y) {
  await zeig('#' + id + ' > svg');
  const von = await page.locator('#' + id + ' .griff.' + cls + ' .griff-ring').boundingBox();
  const nach = await page.evaluate(([id, x, y]) => {
    const fig = document.getElementById(id), svg = fig.querySelector(':scope > svg'), K = fig.__sim.K;
    const pt = svg.createSVGPoint(); pt.x = K.X(x); pt.y = K.Y(y);
    const q = pt.matrixTransform(svg.getScreenCTM()); return [q.x, q.y];
  }, [id, x, y]);
  const x0 = von.x + von.width / 2, y0 = von.y + von.height / 2;
  const n = Math.max(12, Math.round(Math.hypot(nach[0] - x0, nach[1] - y0) / 6));
  const vor = await lage(id);
  let sprung = 0, roll = 0;
  await finger('touchStart', x0, y0);
  for (let k = 1; k <= n; k++) {
    await finger('touchMove', x0 + (nach[0] - x0) * k / n, y0 + (nach[1] - y0) * k / n); bewegungen++;
    if (k % 4 === 0 || k === n) { const l = await lage(id); sprung = Math.max(sprung, Math.abs(l.oben - vor.oben)); roll = Math.max(roll, Math.abs(l.y - vor.y));
      merk(id, l); }
  }
  await finger('touchEnd'); zuege++;
  await page.waitForTimeout(120);
  const l = await lage(id);
  if (l.abbruch !== vor.abbruch) melde(id, cls, 'nach', x, y, ': pointercancel während des Zugs');
  if (roll > 1) melde(id, cls, 'nach', x, y, ': Seite rollt beim Ziehen um', roll, 'px');
  if (sprung > 1) melde(id, cls, 'nach', x, y, ': Bild springt beim Ziehen um', sprung.toFixed(1), 'px');
}
async function stell(id, name, wert) {
  const sel = '#' + id + ' input[data-p="' + name + '"]';
  await zeig(sel);
  const inp = page.locator(sel), b = await inp.boundingBox();
  const { min, max, step } = await inp.evaluate(e => ({ min: +e.min, max: +e.max, step: +e.step }));
  const daumen = 16;
  await page.touchscreen.tap(b.x + daumen / 2 + (wert - min) / (max - min) * (b.width - daumen), b.y + b.height / 2); tipps++;
  let ist = +(await inp.inputValue());
  if (Math.abs(ist - wert) > 1e-9) {     // am Handy trifft der Finger den Schritt nicht immer: nachstellen mit dem Daumen = Ziehen in kleinen Bewegungen
    const n = Math.round(Math.abs(ist - wert) / step); nachgestellt++;
    for (let k = 0; k < n; k++) await inp.press(ist < wert ? 'ArrowRight' : 'ArrowLeft');
    ist = +(await inp.inputValue());
    if (Math.abs(ist - wert) > 1e-9) melde(id, 'Regler', name, 'nicht einstellbar auf', wert);
  }
}
for (const id of Object.keys(ZIELE)) {
  const L = page.locator('#' + id + ' .leiste');
  for (let k = 0; k < ZIELE[id].length; k++) {
    for (const s of ZIELE[id][k]) { if (s[0] === 'g') await zieh(id, s[1], s[2], s[3]); else await stell(id, s[1], s[2]); }
    await page.waitForTimeout(450);
    const ok = (await L.locator('.ls-ok').textContent()).includes('✓');
    if (!ok) melde(id, 'Aufgabe', k + 1, 'mit dem Finger nicht gelöst:', (await L.locator('.ls-text').textContent()).slice(0, 80));
    const l = await lage(id); merk(id, l);
    await zeig('#' + id + ' .leiste'); await L.locator('.ls-weiter').tap();
    await page.waitForTimeout(150);
  }
  const ende = await L.locator('.ls-text').textContent();
  if (!/Alle \d+ Aufgaben gelöst/.test(ende)) melde(id, 'Schlussmeldung fehlt:', ende.slice(0, 60));
  console.log(id + ': ' + ZIELE[id].length + ' Aufgaben mit dem Finger; Höhe der Formelzeile — ' + bericht(id));
}
// Mit eingeschalteten Schaltern (längste Formelzeilen): Das Bild darf beim Ziehen und Stellen trotzdem nicht springen
for (const [id, schalter, zuegeHier] of [['sim3', ['ev'], [['g-a', 0, 0], ['g-a', 7, -6], ['g-a', -8, 8], ['g-a', 1, 0]]], ['sim3', ['su'], [['g-a', 0, 0], ['g-b', -7, 7], ['g-a', 5, 5], ['g-b', 0, 0]]],
                                     ['sim4', ['rw'], [['r', 0], ['p', 90], ['r', 8], ['p', 355], ['p', 135], ['p', 300]]]]) {
  hoehen[id] = {};
  for (const n of schalter) { await zeig('#' + id + ' input[data-s="' + n + '"]'); await page.locator('#' + id + ' input[data-s="' + n + '"]').tap(); }
  await page.waitForTimeout(400);
  for (const zg of zuegeHier) {
    if (zg.length === 3) await zieh(id, zg[0], zg[1], zg[2]);
    else { await zeig('#' + id + ' > svg'); const vor = await lage(id); await stell(id, zg[0], zg[1]); await page.waitForTimeout(300); const l = await lage(id); merk(id, l);
      if (Math.abs(l.formel - vor.formel) > 1) melde(id, 'Regler', zg[0], '=', zg[1], ': Formelzeile ändert ihre Höhe von', vor.formel, 'auf', l.formel); }
  }
  const zustand = await page.evaluate((id) => JSON.stringify(document.getElementById(id).__sim.zustand()), id);
  console.log(id + ' nach Tipp auf Schalter ' + schalter.join('+') + ': Höhe der Formelzeile — ' + bericht(id) + '; Endzustand ' + zustand.slice(0, 90));
}
// Griffe übereinander (Prüfung Seite H1): Nullvektor herstellen und wieder auflösen. Der obere Griff bleibt am Punkt
// greifbar, der untere bekommt einen versetzten Knopf — beide müssen sich mit dem Finger fassen lassen.
const ort = (id, x, y) => page.evaluate(([id, x, y]) => {
  const fig = document.getElementById(id), svg = fig.querySelector(':scope > svg'), K = fig.__sim.K;
  const pt = svg.createSVGPoint(); pt.x = K.X(x); pt.y = K.Y(y);
  const q = pt.matrixTransform(svg.getScreenCTM()); return [q.x, q.y];
}, [id, x, y]);
const knopf = async (id, cls) => { const b = await page.locator('#' + id + ' .griff.' + cls + ' .griff-ring').boundingBox(); return [b.x + b.width / 2, b.y + b.height / 2]; };
const zustand = id => page.evaluate(id => JSON.parse(JSON.stringify(document.getElementById(id).__sim.zustand())), id);
async function wisch(von, nach) {
  const n = Math.max(12, Math.round(Math.hypot(nach[0] - von[0], nach[1] - von[1]) / 6));
  await finger('touchStart', von[0], von[1]);
  for (let k = 1; k <= n; k++) { await finger('touchMove', von[0] + (nach[0] - von[0]) * k / n, von[1] + (nach[1] - von[1]) * k / n); bewegungen++; }
  await finger('touchEnd'); zuege++; await page.waitForTimeout(150);
}
const gleich = (u, v) => u[0] === v[0] && u[1] === v[1];
{
  // Simulation 1: Spitze auf den Fuss, dann (a) die Spitze wieder wegziehen, (b) am versetzten Knopf den Fuss fassen
  await zeig('#sim1 > svg');
  let z = await zustand('sim1'); const fuss = [z.t[0] - z.v[0], z.t[1] - z.v[1]];
  await zieh('sim1', 'g-a', fuss[0], fuss[1]); z = await zustand('sim1');
  if (!gleich(z.v, [0, 0])) melde('sim1: Nullvektor nicht herstellbar', JSON.stringify(z));
  let P = await ort('sim1', fuss[0], fuss[1]), kF = await knopf('sim1', 'g-fuss'), kT = await knopf('sim1', 'g-a');
  const abstand = Math.hypot(kF[0] - kT[0], kF[1] - kT[1]);
  if (abstand < 24) melde('sim1: Knöpfe von Fuss und Spitze liegen beim Nullvektor nur', abstand.toFixed(1), 'px auseinander');
  // (b) Fuss am versetzten Knopf um (−2 | 1) verschieben: Der Nullvektor wandert mit
  let Z = await ort('sim1', fuss[0] - 2, fuss[1] + 1);
  await wisch(kF, [Z[0] + kF[0] - P[0], Z[1] + kF[1] - P[1]]); z = await zustand('sim1');
  if (!gleich(z.v, [0, 0]) || !gleich(z.t, [fuss[0] - 2, fuss[1] + 1])) melde('sim1: Fuss liess sich beim Nullvektor nicht fassen', JSON.stringify(z));
  // (a) Spitze am Punkt selbst fassen und um (3 | 2) wegziehen
  const f2 = [fuss[0] - 2, fuss[1] + 1]; P = await ort('sim1', f2[0], f2[1]); Z = await ort('sim1', f2[0] + 3, f2[1] + 2);
  await wisch(P, Z); z = await zustand('sim1');
  if (!gleich(z.v, [3, 2])) melde('sim1: Spitze liess sich beim Nullvektor nicht wieder fassen (Sackgasse)', JSON.stringify(z));
  kF = await knopf('sim1', 'g-fuss');
  if (Math.hypot(kF[0] - P[0], kF[1] - P[1]) > 2) melde('sim1: Knopf des Fusses bleibt versetzt, obwohl die Griffe getrennt sind');
  console.log('sim1 Nullvektor: hergestellt, Fuss am versetzten Knopf verschoben (Abstand der Knöpfe ' + abstand.toFixed(1) + ' px), Spitze wieder weggezogen → v = ' + JSON.stringify(z.v));
  // Simulation 3 mit Summe: b auf den Nullvektor, dann (a) b wieder wegziehen, (b) a am versetzten Knopf fassen
  await zeig('#sim3 > svg');
  if (!(await zustand('sim3')).su) { await zeig('#sim3 input[data-s="su"]'); await page.locator('#sim3 input[data-s="su"]').tap(); await page.waitForTimeout(300); }
  await zieh('sim3', 'g-a', 4, 2); z = await zustand('sim3');
  await zieh('sim3', 'g-b', z.a[0], z.a[1]); z = await zustand('sim3');
  if (!gleich(z.b, [0, 0])) melde('sim3: b = Nullvektor nicht herstellbar', JSON.stringify(z));
  await zeig('#sim3 > svg');
  P = await ort('sim3', z.a[0], z.a[1]); let kA = await knopf('sim3', 'g-a');
  const abst3 = Math.hypot(kA[0] - P[0], kA[1] - P[1]);
  if (abst3 < 24) melde('sim3: Knopf von a liegt bei b = 0 nur', abst3.toFixed(1), 'px neben dem von b');
  Z = await ort('sim3', z.a[0] - 1, z.a[1] - 1);
  await wisch(kA, [Z[0] + kA[0] - P[0], Z[1] + kA[1] - P[1]]); z = await zustand('sim3');
  if (!gleich(z.a, [3, 1]) || !gleich(z.b, [0, 0])) melde('sim3: a liess sich bei b = 0 nicht fassen', JSON.stringify(z));
  P = await ort('sim3', 3, 1); Z = await ort('sim3', 6, 2);
  await wisch(P, Z); z = await zustand('sim3');
  if (!gleich(z.b, [3, 1]) || !gleich(z.a, [3, 1])) melde('sim3: b liess sich aus dem Nullvektor nicht wieder wegziehen (Sackgasse)', JSON.stringify(z));
  console.log('sim3 b = Nullvektor: hergestellt, a am versetzten Knopf verschoben (' + abst3.toFixed(1) + ' px daneben), b wieder weggezogen → a = ' + JSON.stringify(z.a) + ', b = ' + JSON.stringify(z.b));
  // Simulation 2: b genau auf a, beide bleiben greifbar
  await zeig('#sim2 > svg');
  await page.evaluate(() => { const r = document.querySelector('#sim2 input[data-p="op"]'); r.value = 1; r.dispatchEvent(new Event('input', { bubbles: true })); });
  await zieh('sim2', 'g-a', 3, 2); await zieh('sim2', 'g-b', 3, 2); z = await zustand('sim2');
  P = await ort('sim2', 3, 2); const kB = await knopf('sim2', 'g-b'); Z = await ort('sim2', 1, 4);
  await wisch(kB, [Z[0] + kB[0] - P[0], Z[1] + kB[1] - P[1]]); z = await zustand('sim2');
  if (!gleich(z.b, [1, 4]) || !gleich(z.a, [3, 2])) melde('sim2: b liess sich unter a nicht fassen', JSON.stringify(z));
  console.log('sim2 a = b: b am versetzten Knopf weggezogen → a = ' + JSON.stringify(z.a) + ', b = ' + JSON.stringify(z.b));
}
// Die Seite muss neben dem Bild mit dem Finger rollen: Wisch auf der Bildunterschrift und auf dem Text unter der Simulation
for (const sel of ['#sim1 figcaption', '#sim3 figcaption', '#sim2 .leiste']) {
  await zeig(sel);
  const b = await page.locator(sel).boundingBox(), y0 = await page.evaluate(() => scrollY);
  const x = b.x + b.width / 2, y = b.y + b.height / 2;
  await finger('touchStart', x, y);
  for (let k = 1; k <= 12; k++) await finger('touchMove', x, y - 10 * k);
  await finger('touchEnd'); await page.waitForTimeout(500);
  const dy = (await page.evaluate(() => scrollY)) - y0;
  console.log('Wisch auf ' + sel + ': Seite rollt um ' + Math.round(dy) + ' px');
  if (dy < 40) melde('Seite rollt nicht beim Wisch auf', sel);
}
for (const e of js) melde('JS', e);
await browser.close();
console.log(`Finger: ${zuege} Züge an Griffen mit ${bewegungen} Bewegungen, ${tipps} Tipps auf Regler (${nachgestellt} nachgestellt)`);
console.log(fehler ? `${fehler} BEFUNDE` : 'ALLE LEISTENAUFGABEN MIT DEM FINGER GELÖST (360 px, echter Touch)');
process.exit(fehler ? 1 : 0);
