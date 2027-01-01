// Löst jede Leistenaufgabe der fünf Simulationen mit ECHTER Maus (Griffe ziehen, Regler anklicken) und prüft,
// dass das ✓ erscheint; macht davon Bilder bei 1280 px (hell), 360 px (dunkel) und 1600 px (dunkel), dazu
// die Reglerenden. Misst, ob etwas aus der Figur ragt und ob im gerenderten Text rohes LaTeX stehen bleibt.
// Zum Schluss ein Zug mit dem Finger (Touch über CDP) bei 390 px: Der Griff folgt, die Seite rollt nicht.
//
//   SP=<Ordner für die Bilder> node scripts/lp/vektoren-komponenten/pruef-sims.mjs [http://localhost:8963]
//
// Braucht einen laufenden Server im Repo-Root. Exit 1 bei Befunden.
import { chromium } from 'playwright';
const basis = process.argv[2] || 'http://localhost:' + (process.env.PORT || 8963);
const SP = process.env.SP || '.';
const SEITE = basis + '/leitprogramme/vektoren-komponenten.html';
// Je Aufgabe die Schritte zur Lösung: ['g', Griffklasse, x, y] zieht einen Griff, ['r', Regler, Wert] stellt einen Regler.
const ZIELE = {
  sim1: [[['g', 'g-a', 1, -4]], [['g', 'g-fuss', -5, 3]], [['g', 'g-fuss', -4, -3], ['g', 'g-a', 2, 1]], [['g', 'g-fuss', 0, 0], ['g', 'g-a', -3, 5]], [['g', 'g-fuss', -2, -4], ['g', 'g-a', 4, -1]]],
  sim2: [[['g', 'g-b', -2, 4]], [['g', 'g-b', -4, -1]], [['g', 'g-b', 4, -2]], [['g', 'g-b', -2, 4]], [['r', 's', -1.5]], [['r', 's', -3], ['g', 'g-a', -2, 1]]],
  sim3: [[['g', 'g-a', 3, 4]], [['g', 'g-a', -3, -4]], [['g', 'g-a', 6, -8]], [['g', 'g-a', 0, 0]], [['g', 'g-b', 6, 3]]],
  sim4: [[['r', 'r', 6], ['r', 'p', 120]], [['r', 'r', 5], ['r', 'p', 270]], [['r', 'r', 3], ['r', 'p', 225]], [['r', 'p', 150]], [['r', 'p', 240]]],
  sim5: [[['r', 's', 1], ['r', 't', 2]], [['r', 's', -2], ['r', 't', 1]], [['r', 's', 1], ['r', 't', -1]], [['r', 's', 1.5], ['r', 't', 1.5]], [['r', 's', -2.5], ['r', 't', 0]], [['r', 's', -1], ['r', 't', 0], ['r', 's', 1], ['r', 't', -1]]],
};
const ENDEN = {
  sim2: [[['r', 'op', 3], ['r', 's', 3]], [['r', 'op', 3], ['r', 's', -3]], [['r', 'op', 2], ['g', 'g-a', 7, 7], ['g', 'g-b', -7, -7]], [['r', 'op', 1], ['g', 'g-a', -7, 7], ['g', 'g-b', -7, 7]]],
  sim3: [[['g', 'g-a', 8, 8]], [['g', 'g-a', -8, -8]]],
  sim4: [[['r', 'r', 8], ['r', 'p', 355]], [['r', 'r', 0], ['r', 'p', 0]], [['r', 'r', 8], ['r', 'p', 180]], [['r', 'r', 8], ['r', 'p', 90]]],
  sim5: [[['r', 's', 3], ['r', 't', 3]], [['r', 's', -3], ['r', 't', -3]], [['r', 's', 3], ['r', 't', -3]]],
};
const browser = await chromium.launch();
let fehler = 0, korrigiert = 0, reglerzuege = 0;
const melde = (...a) => { fehler++; console.log('[FEHLER]', ...a); };

// Die Seite rollt weich (scroll-behavior): sofort an die Stelle springen, sonst stimmen die gemessenen Orte nicht mehr.
async function zeig(page, sel) {
  await page.evaluate((sel) => { const e = document.querySelector(sel), b = e.getBoundingClientRect();
    if (b.top < 60 || b.bottom > innerHeight - 10) window.scrollTo({ top: scrollY + b.top - Math.max(60, (innerHeight - b.height) / 2), behavior: 'instant' }); }, sel);
  await page.waitForTimeout(60);
}
async function zieh(page, id, cls, x, y) {
  const fig = page.locator('#' + id);
  const griff = fig.locator('.griff.' + cls);
  await zeig(page, '#' + id + ' > svg');
  const von = await griff.locator('.griff-ring').boundingBox();
  const nach = await page.evaluate(([id, x, y]) => {
    const fig = document.getElementById(id), svg = fig.querySelector(':scope > svg'), K = fig.__sim.K;
    const pt = svg.createSVGPoint(); pt.x = K.X(x); pt.y = K.Y(y);
    const q = pt.matrixTransform(svg.getScreenCTM()); return [q.x, q.y];
  }, [id, x, y]);
  await page.mouse.move(von.x + von.width / 2, von.y + von.height / 2);
  await page.mouse.down();
  await page.mouse.move((von.x + nach[0]) / 2, (von.y + nach[1]) / 2, { steps: 4 });
  await page.mouse.move(nach[0], nach[1], { steps: 4 });
  await page.mouse.up();
}
async function stell(page, id, name, wert) {
  const inp = page.locator('#' + id + ' input[data-p="' + name + '"]');
  await zeig(page, '#' + id + ' input[data-p="' + name + '"]');
  const b = await inp.boundingBox();
  const { min, max, step } = await inp.evaluate(e => ({ min: +e.min, max: +e.max, step: +e.step }));
  const daumen = 16;      // Breite des Schiebeknopfs: die Mitte läuft von daumen/2 bis Breite − daumen/2
  await page.mouse.click(b.x + daumen / 2 + (wert - min) / (max - min) * (b.width - daumen), b.y + b.height / 2);
  reglerzuege++;
  let ist = +(await inp.inputValue());
  if (Math.abs(ist - wert) > 1e-9) {
    const n = Math.round(Math.abs(ist - wert) / step);
    if (n > 2) melde(id, 'Regler', name, 'Ziel', wert, 'mit der Maus um', n, 'Schritte verfehlt (Breite', Math.round(b.width), 'px)');
    korrigiert++;
    for (let k = 0; k < n; k++) await inp.press(ist < wert ? 'ArrowRight' : 'ArrowLeft');
    ist = +(await inp.inputValue());
    if (Math.abs(ist - wert) > 1e-9) melde(id, 'Regler', name, 'nicht einstellbar auf', wert);
  }
}
async function schritte(page, id, liste) { for (const s of liste) { if (s[0] === 'g') await zieh(page, id, s[1], s[2], s[3]); else await stell(page, id, s[1], s[2]); } }
async function pruefBild(page, id, name) {
  const r = await page.evaluate((id) => {
    const fig = document.getElementById(id), f = fig.getBoundingClientRect(), aus = [];
    fig.querySelectorAll('.leiste, .sim-formel, svg, .sl-row, figcaption, label').forEach(e => { const b = e.getBoundingClientRect(); if (b.width && (b.left < f.left - 1 || b.right > f.right + 1)) aus.push(e.className.baseVal || e.className || e.tagName); });
    const klon = fig.cloneNode(true); klon.querySelectorAll('mjx-container, script').forEach(m => m.remove());
    const roh = /\\[a-zA-Z(\[]|\$/.test(klon.textContent) ? klon.textContent.match(/.{0,30}\\[a-zA-Z(\[].{0,30}/)?.[0] : null;
    const formelBreit = [...fig.querySelectorAll('.sim-formel mjx-container')].some(m => m.getBoundingClientRect().right > f.right + 1);
    return { aus, roh, formelBreit, seiteBreit: document.documentElement.scrollWidth > innerWidth + 1 };
  }, id);
  if (r.aus.length) melde(name, 'ragt aus der Figur:', r.aus.join(', '));
  if (r.roh) melde(name, 'rohes LaTeX:', r.roh);
  if (r.formelBreit) melde(name, 'Live-Formel breiter als die Figur');
  if (r.seiteBreit) melde(name, 'Seite rollt seitlich');
  await page.locator('#' + id).screenshot({ path: `${SP}/${name}.png` });
}
for (const [breite, thema] of [[1280, 'light'], [360, 'dark'], [1600, 'dark']]) {
  const page = await browser.newPage({ viewport: { width: breite, height: 900 }, colorScheme: thema });
  const js = []; page.on('pageerror', e => js.push(e.message));
  await page.goto(SEITE);
  await page.waitForTimeout(3500);
  for (const id of Object.keys(ZIELE)) {
    const L = page.locator('#' + id + ' .leiste');
    for (let k = 0; k < ZIELE[id].length; k++) {
      const vorher = await L.locator('.ls-ok').textContent();
      if (vorher.includes('✓')) melde(id, 'Aufgabe', k + 1, 'ist schon beim Erscheinen gelöst');
      await schritte(page, id, ZIELE[id][k]);
      await page.waitForTimeout(450);
      const ok = (await L.locator('.ls-ok').textContent()).includes('✓');
      if (!ok) melde(id, 'Aufgabe', k + 1, 'bei', breite, 'px nicht gelöst:', (await L.locator('.ls-text').textContent()).slice(0, 80));
      await page.waitForTimeout(350);
      await pruefBild(page, id, `${id}-a${k + 1}-${breite}-${thema}`);
      await zeig(page, '#' + id + ' .leiste'); await L.locator('.ls-weiter').click();
      await page.waitForTimeout(150);
    }
    const ende = await L.locator('.ls-text').textContent();
    if (!/Alle \d+ Aufgaben gelöst/.test(ende)) melde(id, 'Schlussmeldung fehlt:', ende.slice(0, 60));
    if (breite !== 1600) for (let k = 0; k < (ENDEN[id] || []).length; k++) {
      await schritte(page, id, ENDEN[id][k]);
      await page.waitForTimeout(500);
      await pruefBild(page, id, `${id}-ende${k + 1}-${breite}-${thema}`);
    }
  }
  for (const e of js) melde('JS', breite, e);
  await page.close();
}
// Finger: Griff von Simulation 1 mit Touch ziehen, die Seite darf dabei nicht rollen
{
  const ctx = await browser.newContext({ viewport: { width: 390, height: 800 }, hasTouch: true, isMobile: true });
  const page = await ctx.newPage();
  await page.goto(SEITE); await page.waitForTimeout(3000);
  const griff = page.locator('#sim1 .griff.g-a');
  await zeig(page, '#sim1 > svg'); await page.waitForTimeout(300);
  const b = await griff.locator('.griff-flaeche').boundingBox();
  const y0 = await page.evaluate(() => scrollY);
  const cdp = await ctx.newCDPSession(page);
  const x = b.x + b.width / 2, y = b.y + b.height / 2;
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] });
  for (let k = 1; k <= 8; k++) await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: x + 9 * k, y: y + 12 * k }] });
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  await page.waitForTimeout(400);
  const nach = await page.evaluate(() => ({ y: scrollY, v: document.getElementById('sim1').__sim.zustand().v }));
  console.log('Finger: Griffläche', Math.round(b.width), 'px breit; Vektor nach dem Zug', JSON.stringify(nach.v), '; Seite gerollt um', nach.y - y0, 'px');
  if (b.width < 40) melde('Grifffläche kleiner als 40 px am Handy:', b.width);
  if (nach.v[0] === 2 && nach.v[1] === 3) melde('Finger zieht den Griff nicht');
  if (Math.abs(nach.y - y0) > 2) melde('Seite rollt beim Ziehen mit dem Finger');
  await ctx.close();
}
await browser.close();
console.log(`Regler: ${reglerzuege} Züge mit der Maus, davon ${korrigiert} um einen bis zwei Schritte mit den Pfeiltasten nachgestellt`);
console.log(fehler ? `\n${fehler} Befund(e).` : '\nALLE SIMULATIONEN BESTANDEN (jede Leistenaufgabe mit echter Maus gelöst, 3 Breiten)');
process.exit(fehler ? 1 : 0);
