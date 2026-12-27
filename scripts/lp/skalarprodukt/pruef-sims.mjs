// Simulationen des Leitprogramms Skalarprodukt im Browser prüfen (27.12.2026).
//   SP=<ordner für Bilder> node scripts/lp/skalarprodukt/pruef-sims.mjs [port=8964]
// Prüft: keine Konsolenfehler · jede Live-Formel ist gesetzt (kein rohes LaTeX, kein MathJax-Fehler) ·
// Ziehen mit der echten Maus bewegt den Vektor und rastet auf ganze Zahlen · Pfeiltasten bewegen die Spitze ·
// jeder Mauszug landet im gemeinten Kästchen, das Bild steht dabei still · mit dem Finger (echte Touch-Ereignisse, 360 px)
// ist jede Leistenaufgabe von sim1, sim2, sim3, sim5 lösbar, und neben dem Bild scrollt die Seite ·
// die Formelfarben (\class{tx-…}) kommen im SVG an, hell und dunkel · sim6: bei jeder Reglerstellung liegen die
// acht Ecken im Bild und keine zwei Ecken näher als 8 px beisammen (Bildregel) · kein Überlauf bei 360 px.
// Legt je Simulation Bilder bei 360, 1280 und 1600 px ab, hell und dunkel — die Bilder trotzdem ansehen.
import { chromium } from 'playwright';
const port = process.argv[2] || 8964, SP = process.env.SP || '.';
const url = 'http://localhost:' + port + '/leitprogramme/skalarprodukt.html';
let fehler = 0; const melde = (ok, t) => { console.log((ok ? '[OK]     ' : '[FEHLER] ') + t); if (!ok) fehler++; };
const b = await chromium.launch();
for (const [breite, schema] of [[1280, 'light'], [1280, 'dark'], [360, 'light'], [360, 'dark'], [1600, 'light']]) {
  const ctx = await b.newContext({ viewport: { width: breite, height: 900 }, colorScheme: schema, hasTouch: breite === 360 });
  const p = await ctx.newPage(); const kons = [];
  p.on('console', m => { if (m.type() === 'error') kons.push(m.text()); }); p.on('pageerror', e => kons.push(String(e)));
  await p.goto(url, { waitUntil: 'networkidle' }); await p.waitForTimeout(900);
  for (const id of ['sim1', 'sim2', 'sim3', 'sim4', 'sim5', 'sim6']) {
    const f = p.locator('#' + id); await f.scrollIntoViewIfNeeded(); await p.waitForTimeout(250);
    await f.screenshot({ path: `${SP}/${id}-${breite}-${schema}.png` });
    const z = await f.evaluate(el => { const fo = el.querySelector('.sim-formel');
      return { roh: /\\\(|\\class|\\vec|\\begin/.test(fo.textContent), mj: fo.querySelectorAll('mjx-container').length, err: fo.querySelectorAll('mjx-merror, [data-mjx-error]').length,
        ueber: el.scrollWidth > el.clientWidth + 1, fbreit: fo.scrollWidth > fo.clientWidth + 1, text: fo.textContent.slice(0, 80) }; });
    melde(!z.roh && z.mj > 0 && z.err === 0, `${id} ${breite}/${schema}: Formel gesetzt (${z.mj} Ausdrücke)` + (z.roh ? ' — ROH: ' + z.text : ''));
    melde(!z.ueber && !z.fbreit, `${id} ${breite}/${schema}: kein Überlauf` + (z.ueber ? ' — Figur' : '') + (z.fbreit ? ' — Formel' : ''));
  }
  // Farben in der Formel
  const farben = await p.evaluate(() => { const aus = {};
    for (const c of ['tx-blau', 'tx-orange', 'tx-gruen', 'tx-rot']) { const e = document.querySelector('.sim-formel mjx-container .' + c); aus[c] = e ? getComputedStyle(e).fill : null; }
    aus.tinte = getComputedStyle(document.querySelector('.sim-formel mjx-container svg')).color; return aus; });
  melde(farben['tx-blau'] && farben['tx-orange'] && farben['tx-blau'] !== farben['tx-orange'], `${breite}/${schema}: Formelfarben blau ${farben['tx-blau']} · orange ${farben['tx-orange']} · grün ${farben['tx-gruen']} · rot ${farben['tx-rot']}`);
  // Ziehen mit der echten Maus (sim1, Spitze von b) und Pfeiltasten
  if (breite !== 360) {
    for (const id of ['sim1', 'sim2', 'sim3']) {
      const f = p.locator('#' + id); await f.scrollIntoViewIfNeeded();
      const vor = await f.evaluate(el => JSON.stringify(el.__sim.zustand()));
      const g = f.locator('.griff.vb'); const bb = await g.locator('.g-kern').boundingBox();
      const x = bb.x + bb.width / 2, y = bb.y + bb.height / 2;
      await p.mouse.move(x, y); await p.mouse.down(); await p.mouse.move(x + 23, y - 31, { steps: 6 }); await p.mouse.up();
      const nach = await f.evaluate(el => el.__sim.zustand());
      const ganz = [nach.a, nach.b].every(v => v.every(k => Number.isInteger(k)));
      melde(JSON.stringify(nach) !== vor && ganz, `${id} ${breite}: Ziehen mit der Maus bewegt b und rastet ein → b = (${nach.b})`);
      await g.focus(); await p.keyboard.press('ArrowLeft'); await p.keyboard.press('ArrowUp');
      const t = await f.evaluate(el => el.__sim.zustand());
      melde(t.b[0] === nach.b[0] - 1 && t.b[1] === nach.b[1] + 1 || Math.abs(t.b[0]) === 7 || Math.abs(t.b[1]) === 7, `${id} ${breite}: Pfeiltasten bewegen die Spitze → b = (${t.b})`);
    }
    const f5 = p.locator('#sim5'); await f5.scrollIntoViewIfNeeded();
    const v5 = await f5.evaluate(el => JSON.stringify(el.__sim.zustand()));
    const bb = await f5.locator('.griff').nth(2).locator('.g-kern').boundingBox();
    await p.mouse.move(bb.x + 5, bb.y + 5); await p.mouse.down(); await p.mouse.move(bb.x + 45, bb.y + 30, { steps: 5 }); await p.mouse.up();
    const n5 = await f5.evaluate(el => JSON.stringify(el.__sim.zustand()));
    melde(v5 !== n5, `sim5 ${breite}: Ecke mit der Maus gezogen → ${n5.slice(0, 90)}`);
  } else {
    // Finger: Tippen und Ziehen über touchscreen ist in Playwright nur als tap verfügbar — Hofgrösse messen
    const hof = await p.locator('#sim1 .griff.vb .g-hof').boundingBox();
    melde(hof.width >= 40 && hof.height >= 40, `360: Griff-Hof ${hof.width.toFixed(0)} × ${hof.height.toFixed(0)} px (fingergross ab 40)`);
    const sw = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    melde(sw <= 0, '360: kein seitliches Scrollen (' + sw + ')');
  }
  // sim6: Bildregel über alle Reglerstellungen
  if (breite === 1280 && schema === 'light') {
    const r = await p.evaluate(() => { const f = document.getElementById('sim6'); const sv = f.querySelector(':scope > svg'); let min = 1e9, wo = '', aussen = 0, n = 0;
      const setz = (k, v) => { const i = f.querySelector('input[data-p=' + k + ']'); i.value = v; i.dispatchEvent(new Event('input', { bubbles: true })); };
      for (let w = 10; w <= 80; w += 5) for (let c = 1; c <= 6; c++) for (let pp = 1; pp <= 3; pp++) { setz('w', w); setz('c', c); setz('p', pp); n++;
        const P = [...sv.querySelectorAll('circle.p-pkt')].map(e => [+e.getAttribute('cx'), +e.getAttribute('cy')]);
        if (P.length !== 8) return { fehler: 'Ecken: ' + P.length };
        P.forEach(q => { if (q[0] < 6 || q[0] > 294 || q[1] < 6 || q[1] > 244) aussen++; });
        for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++) { const d = Math.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]); if (d < min) { min = d; wo = `w=${w} c=${c}`; } } }
      setz('w', 30); setz('c', 2); setz('p', 1); return { min, wo, aussen, n }; });
    const skala = (await p.locator('#sim6 > svg').boundingBox()).width / 300;
    melde(!r.fehler && r.aussen === 0 && r.min * skala >= 8, `sim6 Bildregel: ${r.n} Stellungen, kleinster Eckenabstand ${(r.min * skala).toFixed(1)} px (${r.wo}), ausserhalb ${r.aussen}` + (r.fehler || ''));
  }
  // Jede Leistenaufgabe ist lösbar: Lösung einstellen → Leiste meldet «gelöst» → weiter
  if (breite === 1280 && schema === 'light') {
    const V = (a, b) => ({ v: [a, b] }), R = o => ({ r: o }), E = (i, v) => ({ e: [i, v] }), X = an => ({ x: an });
    const WEGE = {
      sim1: [[V([2, 2], [1, 1])], [V([3, 2], [4, -1])], [V([2, 3], [6, 0])], [V([2, 3], [-3, 6])], [V([3, 1], [-3, -1])], [V([3, 4], [3, 4])]],
      sim2: [[V(null, [2, 4]), V(null, [-2, -4])], [V([4, 0], [2, 5])], [V([3, 6], [-2, 1])], [V([4, 2], [-4, -2])], [V([3, 0], [4, 4])], [V(null, [0, 0])]],
      sim3: [[V([2, 2], [1, 1])], [V([6, 2], [1, 5])], [V([3, 1], [2, 4])], [V([4, -1], [3, 6])], [V([2, 2], [-3, 0])], [V([2, -1], [-2, 1])]],
      sim4: [[R({ p: 0 }), R({ p: 180 })], [R({ b: 4, p: 60 })], [R({ a: 4, b: 5, p: 120 })], [R({ b: 3, p: 180 })], [R({ p: 60 })], [R({ a: 4, b: 5, p: 180 })], [R({ b: 6, p: 90 })]],
      sim5: [[E(2, [4, 6]), R({ e: 2 })], [R({ e: 2 }), E(2, [7, 9])], [R({ e: 1 }), X(true)], [X(false), R({ e: 3 }), E(2, [4, 2])], [E(3, [4, 9])]],
      sim6: [[R({ w: 50, p: 2 })], [R({ p: 1, c: 5 })], [R({ p: 2, c: 1 })], [R({ p: 3, c: 6 })]]
    };
    for (const id of Object.keys(WEGE)) {
      let ok = 0; const n = WEGE[id].length;
      for (let i = 0; i < n; i++) {
        const vorher = await p.evaluate(id => document.querySelector('#' + id + ' .leiste').classList.contains('geloest'), id);
        if (vorher && !(id === 'sim6' && i === 0)) { melde(false, `${id} Aufgabe ${i + 1}: schon beim Erscheinen gelöst`); }
        await p.evaluate(([id, schritte]) => { const f = document.getElementById(id);
          for (const s of schritte) {
            if (s.v) f.__sim.stelle(s.v[0], s.v[1]);
            if (s.e) f.__sim.stelle(s.e[0], s.e[1]);
            if (s.r) for (const k in s.r) { const inp = f.querySelector('input[data-p=' + k + ']'); inp.value = s.r[k]; inp.dispatchEvent(new Event('input', { bubbles: true })); }
            if ('x' in s) { const cb = f.querySelector('.sim-schalter input'); if (cb.checked !== s.x) cb.click(); }
          } }, [id, WEGE[id][i]]);
        await p.waitForTimeout(120);
        const z = await p.evaluate(id => { const l = document.querySelector('#' + id + ' .leiste'); return { g: l.classList.contains('geloest') || l.classList.contains('fertig'), roh: /\\\(|\\vec|\\begin/.test(l.textContent) }; }, id);
        if (z.g) ok++; else melde(false, `${id} Aufgabe ${i + 1}: mit der vorgesehenen Lösung nicht gelöst`);
        await p.waitForTimeout(350);
        const roh = await p.evaluate(id => /\\\(|\\vec|\\begin/.test(document.querySelector('#' + id + ' .leiste').textContent), id);
        if (roh) melde(false, `${id} Aufgabe ${i + 1}: rohes LaTeX in der Auflösung`);
        const w = p.locator('#' + id + ' .ls-weiter'); if (await w.count() && await w.isVisible()) await w.click();
        await p.waitForTimeout(250);
      }
      melde(ok === n, `${id}: ${ok} von ${n} Leistenaufgaben mit der vorgesehenen Lösung gelöst`);
      await p.locator('#' + id).screenshot({ path: `${SP}/${id}-fertig.png` });
    }
  }
  melde(kons.length === 0, `${breite}/${schema}: Konsole ohne Fehler` + (kons.length ? ' — ' + kons.slice(0, 3).join(' | ') : ''));
  await ctx.close();
}

// ── Bild steht still (Prüfbefund Seite M3): Mauszüge durch Zustände mit verschieden hoher Formelzeile (Nullvektor,
//    parallel, Wurzel/ganze Zahl). Jeder Zug muss im gemeinten Kästchen landen, und die Oberkante des Bildes darf sich
//    während des Zugs nicht bewegen.
const ZIELE = [[3, 2], [0, 0], [-4, 5], [6, 3], [-6, -3], [1, 7], [0, 0], [-7, -7], [2, 1], [4, 2], [-2, -1], [5, -6]];
const ZIELE5 = [[4, 6], [1, 1], [9, 9], [0, 5], [8, 2], [6, 0], [2, 2], [5, 5], [7, 8], [3, 3], [9, 0], [4, 7]];
const ort = (p, id, v) => p.evaluate(([id, v]) => { const sv = document.querySelector('#' + id + ' > svg'), r = sv.getBoundingClientRect(), f5 = id === 'sim5';
  const X = f5 ? (v[0] + 0.5) / 10 : (v[0] + 7.5) / 15, Y = f5 ? (9.5 - v[1]) / 10 : (7.5 - v[1]) / 15;
  return { x: r.left + X * r.width, y: r.top + Y * r.height, oben: r.top + scrollY }; }, [id, v]);
const kern = async (p, id, k) => { const bb = await p.locator('#' + id + ' .griff').nth(k).locator('.g-kern').boundingBox(); return { x: bb.x + bb.width / 2, y: bb.y + bb.height / 2 }; };
const mitte = (p, id) => p.evaluate(id => document.querySelector('#' + id + ' > svg').scrollIntoView({ block: 'center' }), id);
const lies = (p, id, k) => p.evaluate(([id, k]) => { const z = document.getElementById(id).__sim.zustand(); return id === 'sim5' ? z.P[k] : (k === 0 ? z.a : z.b); }, [id, k]);
for (const breite of [1280, 1600, 360]) {
  const ctx = await b.newContext({ viewport: { width: breite, height: 900 } }); const p = await ctx.newPage();
  await p.goto(url, { waitUntil: 'networkidle' }); await p.waitForTimeout(1800);
  for (const id of ['sim1', 'sim2', 'sim3', 'sim5']) {
    let daneben = 0, sprung = 0; const liste = id === 'sim5' ? ZIELE5 : ZIELE;
    for (let i = 0; i < liste.length; i++) {
      const k = id === 'sim5' ? i % 3 : i % 2;
      await mitte(p, id); await p.waitForTimeout(60);
      const von = await kern(p, id, k), nach = await ort(p, id, liste[i]);
      await p.mouse.move(von.x, von.y); await p.mouse.down(); await p.mouse.move(nach.x, nach.y, { steps: 8 }); await p.waitForTimeout(160);
      await p.mouse.move(nach.x, nach.y); await p.waitForTimeout(60);
      const ist = await lies(p, id, k), jetzt = await ort(p, id, liste[i]);
      await p.mouse.up(); await p.waitForTimeout(120);
      if (ist[0] !== liste[i][0] || ist[1] !== liste[i][1]) { daneben++; console.log(`         ${id} ${breite}: Zug ${i + 1} nach (${liste[i]}) landet auf (${ist})`); }
      if (Math.abs(jetzt.oben - nach.oben) > 0.5) sprung++;
    }
    melde(daneben === 0 && sprung === 0, `${id} ${breite}: ${liste.length} Mauszüge, ${daneben} neben dem Kästchen, Bild bewegt sich in ${sprung} Zügen`);
  }
  await ctx.close();
}

// ── Finger (Prüfbefund Seite H1): echte Touch-Ereignisse über CDP bei 360 px. Jede Leistenaufgabe von sim1, sim2, sim3
//    und sim5 wird mit dem Finger gelöst; beim Ziehen darf die Seite nicht scrollen, neben dem Bild muss sie es weiterhin.
{
  const ctx = await b.newContext({ viewport: { width: 360, height: 740 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 }); const p = await ctx.newPage(); const kons = [];
  p.on('pageerror', e => kons.push(String(e)));
  await p.goto(url, { waitUntil: 'networkidle' }); await p.waitForTimeout(1800);
  const cdp = await ctx.newCDPSession(p);
  // Gegenprobe (GEGENPROBE=1): ohne touch-action auf dem <svg> muss dieser Teil scheitern — sonst prüft er nichts.
  if (process.env.GEGENPROBE) await p.addStyleTag({ content: '#sim1 > svg,#sim2 > svg,#sim3 > svg,#sim5 > svg{touch-action:auto !important}' });
  const tp = (x, y) => [{ x: Math.round(x), y: Math.round(y), id: 1 }];
  const wisch = async (von, nach, schritte = 10) => {
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: tp(von.x, von.y) });
    for (let i = 1; i <= schritte; i++) { await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: tp(von.x + (nach.x - von.x) * i / schritte, von.y + (nach.y - von.y) * i / schritte) }); await p.waitForTimeout(16); }
    await p.waitForTimeout(80);
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await p.waitForTimeout(120); };
  const zieh = async (id, k, ziel) => {
    await mitte(p, id); await p.waitForTimeout(80);
    const y0 = await p.evaluate(() => scrollY), von = await kern(p, id, k), nach = await ort(p, id, ziel);
    await wisch(von, nach);
    const ist = await lies(p, id, k), y1 = await p.evaluate(() => scrollY);
    return { gut: ist[0] === ziel[0] && ist[1] === ziel[1], scroll: y1 - y0, ist }; };
  const regler = async (id, k, wert) => {       // Regler mit dem Finger: auf die Stelle der Skala tippen
    const inp = p.locator(`#${id} input[data-p=${k}]`); await inp.scrollIntoViewIfNeeded(); const bb = await inp.boundingBox();
    const [mn, mx] = await inp.evaluate(e => [+e.min, +e.max]), d = 9;
    await p.touchscreen.tap(bb.x + d + (wert - mn) / (mx - mn) * (bb.width - 2 * d), bb.y + bb.height / 2); await p.waitForTimeout(100);
    return +(await inp.inputValue()) === wert; };
  const Z = (k, v) => ({ z: [k, v] }), Rg = (k, w) => ({ r: [k, w] }), Sch = an => ({ x: an });
  const TOUCH = {
    sim1: [[Z(0, [2, 2]), Z(1, [1, 1])], [Z(0, [3, 2]), Z(1, [4, -1])], [Z(0, [2, 3]), Z(1, [6, 0])], [Z(0, [2, 3]), Z(1, [-3, 6])], [Z(0, [3, 1]), Z(1, [-3, -1])], [Z(0, [3, 4]), Z(1, [3, 4])]],
    sim2: [[Z(1, [-2, 5]), Z(1, [-4, -1]), Z(1, [2, -4])], [Z(0, [4, 0]), Z(1, [2, 5])], [Z(0, [3, 6]), Z(1, [-2, 1])], [Z(0, [4, 2]), Z(1, [-4, -2])], [Z(0, [3, 0]), Z(1, [2, 2]), Z(1, [4, 4])], [Z(1, [0, 0])]],
    sim3: [[Z(0, [2, 2]), Z(1, [1, 1])], [Z(0, [6, 2]), Z(1, [1, 5])], [Z(0, [3, 1]), Z(1, [2, 4])], [Z(0, [4, -1]), Z(1, [1, 2]), Z(1, [3, 6])], [Z(0, [2, 2]), Z(1, [-3, 0])], [Z(0, [2, -1]), Z(1, [-2, 1])]],
    sim5: [[Z(2, [4, 6]), Rg('e', 2)], [Rg('e', 2), Z(2, [7, 9])], [Sch(true)], [Rg('e', 3), Z(2, [4, 2])], [Z(3, [4, 9])]]
  };
  for (const id of Object.keys(TOUCH)) {
    let ok = 0, scroll = 0, n = TOUCH[id].length; const mist = [];
    for (let i = 0; i < n; i++) {
      for (const s of TOUCH[id][i]) {
        if (s.z) { const r = await zieh(id, s.z[0], s.z[1]); scroll = Math.max(scroll, Math.abs(r.scroll)); if (!r.gut) mist.push(`Aufgabe ${i + 1}: Griff ${s.z[0]} nach (${s.z[1]}) landet auf (${r.ist})`); }
        if (s.r && !(await regler(id, s.r[0], s.r[1]))) mist.push(`Aufgabe ${i + 1}: Regler ${s.r[0]} nicht auf ${s.r[1]}`);
        if ('x' in s) { const cb = p.locator(`#${id} .sim-schalter input`); await cb.scrollIntoViewIfNeeded(); if ((await cb.isChecked()) !== s.x) await cb.tap(); await p.waitForTimeout(100); }
      }
      await p.waitForTimeout(150);
      const g = await p.evaluate(id => { const l = document.querySelector('#' + id + ' .leiste'); return l.classList.contains('geloest') || l.classList.contains('fertig'); }, id);
      if (g) ok++; else mist.push(`Aufgabe ${i + 1}: nicht gelöst`);
      const w = p.locator('#' + id + ' .ls-weiter'); await w.scrollIntoViewIfNeeded(); await w.tap(); await p.waitForTimeout(250);
    }
    melde(ok === n && scroll === 0 && mist.length === 0, `${id} Finger 360: ${ok} von ${n} Leistenaufgaben mit dem Finger gelöst, Seite scrollt beim Ziehen um ${scroll} px` + (mist.length ? ' — ' + mist.slice(0, 4).join(' | ') : ''));
  }
  // Neben dem Bild scrollt die Seite weiter: Wisch auf der Formelzeile, auf der Leiste und am Rand der Figur
  for (const id of ['sim1', 'sim5']) for (const wo of ['.sim-formel', '.leiste']) {
    await mitte(p, id); await p.waitForTimeout(80);
    const bb = await p.locator(`#${id} ${wo}`).boundingBox(), y0 = await p.evaluate(() => scrollY);
    await wisch({ x: bb.x + bb.width / 2, y: Math.max(40, bb.y + bb.height / 2) }, { x: bb.x + bb.width / 2, y: Math.max(40, bb.y + bb.height / 2) - 160 }); await p.waitForTimeout(300);
    const y1 = await p.evaluate(() => scrollY);
    melde(y1 - y0 > 60, `${id} Finger 360: Wisch auf ${wo} scrollt die Seite (${Math.round(y1 - y0)} px)`);
  }
  melde(kons.length === 0, 'Finger 360: keine Laufzeitfehler' + (kons.length ? ' — ' + kons[0] : ''));
  await ctx.close();
}
await b.close();
console.log(fehler ? `\n${fehler} Problem(e).` : '\nALLE SIMULATIONEN BESTANDEN');
process.exit(fehler ? 1 : 0);
