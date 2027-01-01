//   node scripts/lp/vektoren-komponenten/pruef-klick.mjs      (Server auf Port 8963; NUR=betrag für einen Clip; BILDER=<ordner> für Fotos)
// Die Kontrollclips EINGEBETTET im Leitprogramm (Clip-Bühne mit iframe) bei 1600 und 390 px, mit echter Maus bzw. echtem Finger:
// 1. Durchlauf: jede Frage erscheint, ihr Kasten liegt ganz in der Bühne und schneidet nichts ab (Kasten, Knöpfe, Rückmeldung).
// 2. Klickfrage: Tipp aufs Ziel (Mitte und knapp innerhalb der Toleranz, vier Richtungen) zählt; knapp ausserhalb, auf jede
//    Falle und daneben zählt nicht — und die Falle meldet ihren eigenen Text.
import { chromium } from 'playwright';
const S = process.env.BILDER || '';
const PORT = process.env.PORT || 8963;
const NAMEN = process.env.NUR ? [process.env.NUR] : ['pfeil-vektor', 'addieren', 'betrag', 'polarform', 'zerlegen'];
const b = await chromium.launch();
let falsch = 0, gesamt = 0, kasten = 0, kastenFehler = 0;

async function oeffne(clip, vw, vh, touch) {
  const ctx = await b.newContext({ viewport: { width: vw, height: vh }, hasTouch: touch });
  const p = await ctx.newPage();
  await p.addInitScript(() => { HTMLMediaElement.prototype.play = function () { return Promise.reject(new Error('stumm')); }; });
  await p.goto(`http://127.0.0.1:${PORT}/leitprogramme/vektoren-komponenten.html`);
  await p.evaluate(() => window.MathJax?.startup?.promise ?? null);
  const knopf = p.locator(`.clipkarte[data-clip$="${clip}.html"] .clip-start`);
  await knopf.scrollIntoViewIfNeeded(); await knopf.click();
  const el = await p.waitForSelector('.clip-buehne iframe'); const fr = await el.contentFrame();
  await fr.waitForFunction(() => typeof FRAGEN !== 'undefined' && document.getElementById('frage'));
  await fr.evaluate(() => window.MathJax?.startup?.promise ?? null);
  const F = await fr.evaluate(() => ({ t: FRAGEN.map(F => F.t), dur: DUR, klick: FRAGEN.findIndex(F => F.typ === 'klick'), n: FRAGEN.length }));
  const sichtbar = () => fr.waitForFunction(() => document.getElementById('frage').style.display === 'block', null, { timeout: 15000 });
  // zur Frage j springen: an der Zeitleiste kurz vor ihren Zeitpunkt
  const zu = async j => {
    // Frage 1 steht gleich am Anfang offen und sperrt die Zeitleiste: erst beantworten (sonst hängt der Sprung vom Zufall ab)
    if (F.t[0] <= 2.5) {
      const offen = await fr.waitForFunction(() => document.getElementById('frage').style.display === 'block'
        && document.querySelector('#frage .fr-text').textContent.startsWith(FRAGEN[0].text.slice(0, 12)), null, { timeout: 2500 }).then(() => true, () => false);
      if (offen && j === 0) return;                                  // die verlangte Frage ist schon gestellt
      if (offen && await fr.evaluate(() => FRAGEN[0].typ !== 'klick')) {
        await fr.evaluate(() => document.querySelectorAll('#frage .fr-knoepfe button')[FRAGEN[0].richtig].click());
        await fr.waitForFunction(() => document.getElementById('frage').style.display !== 'block', null, { timeout: 8000 });
      }
    }
    const r = await fr.evaluate(() => { const r = document.getElementById('bar').getBoundingClientRect(); return [r.left, r.width, r.top + r.height / 2]; });
    const o = await el.boundingBox();
    await p.mouse.click(o.x + r[0] + Math.max(0, F.t[j] - 0.8) / F.dur * r[1], o.y + r[2]);
  };
  const richtig = async j => {
    await fr.evaluate(j => document.querySelectorAll('#frage .fr-knoepfe button')[FRAGEN[j].richtig].click(), j);
    await p.waitForTimeout(150);
  };
  const weiter = async () => {
    await fr.evaluate(() => { const w = [...document.querySelectorAll('#frage button')].find(k => /weiter/i.test(k.textContent)); if (w) w.click(); });
    await fr.waitForFunction(() => document.getElementById('frage').style.display !== 'block', null, { timeout: 8000 });
  };
  return { ctx, p, el, fr, F, sichtbar, zu, richtig, weiter };
}

// Liegt der Fragekasten ganz in der Bühne, und schneidet er nichts ab?
async function messeKasten(fr) {
  return fr.evaluate(() => {
    const k = document.getElementById('frage'), st = document.getElementById('stage').getBoundingClientRect(), r = k.getBoundingClientRect(), aus = [];
    if (!k.classList.contains('fr-schmal') && (r.left < st.left - 1 || r.right > st.right + 1 || r.top < st.top - 1 || r.bottom > st.bottom + 1))   // schmal: ausserhalb der Bühne, misst pruef-fragen K2
      aus.push(`Kasten ${Math.round(r.left - st.left)},${Math.round(r.top - st.top)} bis ${Math.round(r.right - st.left)},${Math.round(r.bottom - st.top)} ragt aus der Bühne ${Math.round(st.width)}×${Math.round(st.height)}`);
    if (k.scrollHeight > k.clientHeight + 1 && getComputedStyle(k).overflowY !== 'auto' ||   // am Handy ist der Kasten rollbar (wie pruef-fragen K2)
        k.scrollWidth > k.clientWidth + 1) aus.push(`Kasten schneidet ab (${k.scrollWidth}×${k.scrollHeight} in ${k.clientWidth}×${k.clientHeight})`);
    k.querySelectorAll('button, .fr-text, .fr-rueck').forEach(e => { const q = e.getBoundingClientRect(); if (!q.width) return;
      if (q.left < r.left - 1 || q.right > r.right + 1 || q.top < r.top - 1 || q.bottom > r.bottom + 1) aus.push(`«${e.textContent.slice(0, 30)}» ragt aus dem Kasten`);
      if (e.scrollWidth > e.clientWidth + 1) aus.push(`«${e.textContent.slice(0, 30)}» ist abgeschnitten`); });
    return aus;
  });
}

// Bildschirmort eines Datenpunkts der Klickfrage k (Ziel, Falle oder freier Punkt), dazu Toleranz und Texte
// Das Bild der Klickfrage blendet ein: warten, bis seine Ebene steht (sonst misst ort() ins Leere)
const bildDa = L => L.fr.waitForFunction(() => [...document.querySelectorAll('.l')].some(l => +l.style.opacity > 0.5 && l.querySelector('[data-fenster]')), null, { timeout: 8000 }).catch(() => null);
const GITTER = { betrag: 5 };        // kontrolle-betrag: Gitterlinien alle 5 Einheiten
// Schmale Bühne: Der Kasten liegt über dem Bild, zuerst «Bild zeigen» (seit 28.12.2026)
const bildFrei = async L => { await L.fr.evaluate(() => { if (document.getElementById('frage').classList.contains('fr-schmal')) document.querySelector('#frage .fr-bild').click(); }); await L.p.waitForTimeout(150); };
const ort = (L, k, wo) => L.fr.evaluate(([k, wo]) => { const F = FRAGEN[k];
      const Lg = [...document.querySelectorAll('.l')].find(l => +l.style.opacity > 0.5 && l.querySelector('[data-fenster]'));
      const svg = Lg.querySelector('svg'), [x0, x1, y0, y1, bb, h, rd] = Lg.querySelector('[data-fenster]').dataset.fenster.split(',').map(Number), r = svg.getBoundingClientRect();
      let tol = F.toleranz || 0.5; const pxE = (bb - 2 * rd) / (x1 - x0) * r.width / bb;
      // Schmale Bühne: Das Ziel reicht 12 px weit, höchstens das 1.6-Fache (build-clips.py, fingerbreit; seit 01.01.2027)
      if (document.getElementById('frage').classList.contains('fr-schmal')) tol = Math.max(tol, Math.min(12, 1.6 * tol * pxE) / pxE);
      const z = wo.falle != null ? F.fallen[wo.falle].bei : wo.punkt || F.ziel;
      const x = z[0] + (wo.dx || 0) * tol, y = z[1] + (wo.dy || 0) * tol;
      const sx = rd + (x - x0) / (x1 - x0) * (bb - 2 * rd), sy = h - rd - (y - y0) / (y1 - y0) * (h - 2 * rd);
      return { cx: r.left + sx / bb * r.width, cy: r.top + sy / h * r.height, pxJeE: (bb - 2 * rd) / (x1 - x0) * r.width / bb, tol,
               fallen: (F.fallen || []).map(f => f.text), ziel: F.ziel, richtigText: F.richtig_text, fenster: [x0, x1, y0, y1] }; }, [k, wo]);

for (const name of NAMEN) for (const [vw, vh, touch] of [[1600, 1000, false], [390, 844, true]].filter(b => !process.env.BREITE || +process.env.BREITE === b[0])) {
  const clip = 's4-3a-lp-kontrolle-' + name;
  // ---- 1. Durchlauf: jede Frage, Kasten vor der Antwort und mit der längsten Rückmeldung
  {
    const L = await oeffne(clip, vw, vh, touch);
    for (let j = 0; j < L.F.n; j++) {
      await L.zu(j); await L.sichtbar(); await L.p.waitForTimeout(200);
      let m = await messeKasten(L.fr); kasten++;
      if (S) await L.p.screenshot({ path: `${S}/kasten-${name}-${vw}-f${j + 1}.png` });
      if (j === L.F.klick) {
        // weit daneben tippen: Rückmeldung mit «Weiter» ist der grösste Kasten dieser Frage
        await bildFrei(L);
        const o = await ort(L, j, { falle: 0 }), r0 = await L.el.boundingBox();
        if (touch) await L.p.touchscreen.tap(r0.x + o.cx, r0.y + o.cy); else await L.p.mouse.click(r0.x + o.cx, r0.y + o.cy);
      } else {
        // die Antwort mit der längsten Rückmeldung wählen (meist eine falsche: dann kommt «Weiter» dazu)
        await L.fr.evaluate(j => { const F = FRAGEN[j]; let k = 0; F.optionen.forEach((o, i) => { if (((F.rueck || {})[i] || '').length > ((F.rueck || {})[k] || '').length) k = i; });
          document.querySelectorAll('#frage .fr-knoepfe button')[k].click(); }, j);
      }
      await L.p.waitForTimeout(200);
      m = m.concat(await messeKasten(L.fr)); kasten++;
      if (S) await L.p.screenshot({ path: `${S}/kasten-${name}-${vw}-f${j + 1}-rueck.png` });
      if (m.length) { kastenFehler++; console.log(`FALSCH ${name} ${vw}px Frage ${j + 1}: ${[...new Set(m)].join(' · ')}`); }
      await L.fr.evaluate(() => { const w = document.querySelector('#frage .fr-weiter'); if (w) w.click(); });
      await L.fr.waitForFunction(() => document.getElementById('frage').style.display !== 'block', null, { timeout: 8000 });
    }
    await L.ctx.close();
  }
  if (process.env.NURKASTEN) continue;      // NURKASTEN=1: nur die Fragekästen messen
  // ---- 2. Klickfrage mit echten Tipps
  // Unter Last kann der Abspieler nach dem Sprung an der Frage vorbeilaufen: dann nochmals (höchstens dreimal).
  const tipp = async (bez, wo, erwartet, text) => {
    for (let v = 0; v < 3; v++) { try { const r = await tipp1(bez, wo, erwartet, text, v === 2); if (r) return r; } catch (e) { if (v === 2) throw e; } }
  };
  const tipp1 = async (bez, wo, erwartet, text, letzter) => {
    const L = await oeffne(clip, vw, vh, touch), k = L.F.klick;
    if (k < 0) { console.log(`FALSCH ${name}: keine Klickfrage`); falsch++; await L.ctx.close(); return { fallen: [], ziel: [0, 0] }; }
    await L.zu(k); await L.sichtbar(); await L.p.waitForTimeout(250);
    await bildDa(L);
    await bildFrei(L);
    const o = await ort(L, k, wo);
    const r0 = await L.el.boundingBox();
    if (touch) await L.p.touchscreen.tap(r0.x + o.cx, r0.y + o.cy); else await L.p.mouse.click(r0.x + o.cx, r0.y + o.cy);
    await L.p.waitForTimeout(250);
    const rueck = await L.fr.evaluate(() => document.querySelector('#frage .fr-rueck')?.textContent || '');
    if (!rueck && !letzter) { await L.ctx.close(); return null; }      // Frage war nicht offen: neuer Versuch
    const ok = rueck.startsWith('✓'); gesamt++;
    let passt = ok === erwartet;
    if (passt && wo.falle != null && !rueck.includes(o.fallen[wo.falle].slice(0, 25))) passt = false;   // die Falle muss IHREN Text melden
    if (passt && text && !rueck.includes(text)) passt = false;
    const m = await messeKasten(L.fr); kasten++;
    if (m.length) { kastenFehler++; console.log(`FALSCH ${name} ${vw}px ${bez}: ${m.join(' · ')}`); }
    if (!passt) falsch++;
    if (S && wo.bild) await L.p.screenshot({ path: `${S}/klick-${name}-${vw}-${bez}.png` });
    if (!passt || wo.bild) console.log(`${passt ? 'ok    ' : 'FALSCH'} ${name} ${vw}px ${bez}: ${ok ? 'Treffer' : 'kein Treffer'} · «${rueck.slice(0, 70)}» · Toleranz ${(o.tol * o.pxJeE).toFixed(1)} px`);
    await L.ctx.close(); return o;
  };
  const o = await tipp('ziel', { bild: true }, true);
  if (!o) continue;
  for (const [dx, dy] of [[0.8, 0], [-0.8, 0], [0, 0.8], [0, -0.8], [0.55, 0.55]]) await tipp(`ziel+${dx},${dy}`, { dx, dy }, true);
  for (const [dx, dy] of [[1.25, 0], [0, -1.25], [-0.95, 0.95]]) await tipp(`knapp-daneben ${dx},${dy}`, { dx, dy }, false);
  for (let f = 0; f < o.fallen.length; f++) {
    await tipp('falle' + f, { falle: f, bild: f === 0 }, false);
    await tipp('falle' + f + '-rand', { falle: f, dx: 0.5, dy: -0.5 }, false);
  }
  // Die vier Nachbar-Gitterpunkte dürfen nicht zählen (Gitterweite: Abstand der Gitterlinien im Bild, sonst 1)
  const g = GITTER[name] || 1;
  for (const [dx, dy] of [[g, 0], [-g, 0], [0, g], [0, -g]]) {
    const q = [o.ziel[0] + dx, o.ziel[1] + dy];
    if (q[0] < o.fenster[0] || q[0] > o.fenster[1] || q[1] < o.fenster[2] || q[1] > o.fenster[3]) { console.log(`       ${name} ${vw}px Nachbar (${q}) liegt ausserhalb des Fensters`); continue; }
    await tipp(`nachbar (${q})`, { punkt: q }, false);
  }
  console.log(`       ${name} ${vw}px: Ziel (${o.ziel}), Fenster [${o.fenster}], Toleranz ${o.tol} = ${(o.tol * o.pxJeE).toFixed(1)} px, Gitterweite ${(g * o.pxJeE).toFixed(1)} px`);
  await tipp('ursprung-fern', { punkt: [o.ziel[0] > 0 ? o.ziel[0] - 3.5 : o.ziel[0] + 3.5, o.ziel[1] > 0 ? o.ziel[1] - 2.5 : o.ziel[1] + 2.5] }, false);
}
console.log(`\nFragekästen: ${kasten} Messungen, ${kastenFehler} Fragen mit Beanstandung`);
console.log(`Klickfragen eingebettet: ${gesamt} Tipps, ${falsch} mit falscher Wertung`);
await b.close();
process.exit(falsch || kastenFehler ? 1 : 0);
