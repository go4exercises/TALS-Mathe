// Löst alle Aufgaben der vier Simulationen (Kapitel 1, 2, 3, 5) mit festen Zielwerten und prüft dabei:
//   – keine Aufgabe ist beim Erscheinen schon gelöst, «fast richtig» gibt kein ✓, die Zielstellung gibt ✓;
//   – an allen Ecken des Reglerbereichs (in jeder Aufgabe) steht nirgends NaN/undefined/Infinity, und kein Text des
//     Bildes ragt aus dem Bild;
// bei 1280 px und 360 px. Der Umformer (Kapitel 4) hat sein eigenes Werkzeug (.claude/tools/pruef-umformer.mjs).
//
//   node scripts/lp/logarithmen/pruef-sims.mjs [http://127.0.0.1:8953/leitprogramme/logarithmen.html]
import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const url = process.argv[2] || 'file://' + fs.realpathSync(path.join(hier, '../../../leitprogramme/logarithmen.html'));

// je Aufgabe: fast = Stellung knapp daneben (kein ✓), ziel = Stellung(en) der Reihe nach (am Schluss ✓)
const PLAN = {
  sim1: [
    { fast: [{ x: -3 }, { x: 4 }], ziel: [{ x: -3 }, { x: 5 }] },
    { fast: [{ a: 4, x: 2 }], ziel: [{ a: 4, x: 3 }] },
    { fast: [{ a: 6, x: 3 }], ziel: [{ a: 6, x: 4 }] },
    { fast: [{ a: 3, x: 4 }, { a: 3, x: 1 }], ziel: [{ a: 3, x: 5 }] },
    { fast: [{ a: 7, x: 3 }, { a: 7, x: -2 }], ziel: [{ a: 7, x: -3 }] },   // log₇(1/343)
    { fast: [{ a: 4, x: 3 }], ziel: [{ a: 8, x: 2 }] },
    { fast: [{ a: 1, x: 3 }, { a: 2, x: -3 }], ziel: [{ a: 1, x: -3 }] }      // Basis 1/2 (Regler ganz links): (1/2)^(−3) = 8
  ],
  sim2: [
    { fast: [{ n: 4, z: 0 }, { n: 5, z: 1 }], ziel: [{ n: 5, z: 0 }] },
    { fast: [{ n: 5, z: 5 }, { n: 5, z: 7 }], ziel: [{ n: 5, z: 6 }] },
    { fast: [{ n: 3, z: 9 }], ziel: [{ n: 3, z: 8 }] },
    { fast: [{ n: 2, z: 4 }], ziel: [{ n: 2, z: 5 }] },
    { fast: [{ n: 2, z: 9 }], ziel: [{ n: 2, z: 8 }] }
  ],
  sim3: [
    { fast: [{ v: 14 }], ziel: [{ v: 0 }, { v: 15 }] },
    { fast: [{ u: 8, v: 6 }], ziel: [{ u: 8, v: 7 }] },            // 40 · 25
    { fast: [{ u: 5, v: 15 }], ziel: [{ u: 10, v: 10 }] },         // 10 · 1000 zählt nicht (u > 10), 100 · 100
    { fast: [{ u: 14, v: 2 }], ziel: [{ u: 14, v: 3 }] },          // 500 : 5
    { fast: [{ u: 1, v: 15 }], ziel: [{ u: 0, v: 15 }] },          // 1 : 1000
    { fast: [{ u: 0, v: 0 }, { u: 1, v: 2 }], ziel: [{ u: 1, v: 1 }] }   // 2 + 2 = 2 · 2; 1 + 1 ≠ 1 · 1
  ],
  sim5: [
    { fast: [{ c: 0 }, { c: 1 }], ziel: [{ c: 0 }, { c: 1 }, { c: 2 }, { c: 3 }] },
    { fast: [{ a: 4, b: 10, c: 2 }], ziel: [{ a: 4, b: 10, c: 0 }] },    // log₈(32) mit Hilfsbasis 2
    { fast: [{ a: 8, b: 6 }], ziel: [{ a: 8, b: 3 }] },                  // 25 und 5 vertauscht
    { fast: [{ a: 4, b: 2 }, { a: 10, b: 6 }], ziel: [{ a: 10, b: 7 }] },   // log₃₂(16) = 4/5 (log₈(4) = 2/3 steht im Clip)
    { fast: [{ a: 6, b: 15 }], ziel: [{ a: 13, b: 15 }] }                // log₁₀₀(1000) = 1.5
  ]
};

const b = await chromium.launch();
let fehler = 0;
function melde(t){ fehler++; console.log('  FEHLER: ' + t); }

for (const breite of [1280, 360]){
  const p = await b.newPage({ viewport: { width: breite, height: 900 } });
  const konsole = [];
  p.on('pageerror', e => konsole.push(String(e)));
  await p.goto(url);
  await p.evaluate(() => window.MathJax?.startup?.promise);
  await p.waitForTimeout(400);
  for (const id of Object.keys(PLAN)){
    const stell = (w) => p.evaluate(([id, w]) => {
      const fig = document.getElementById(id);
      let r; for (const k in w){ r = fig.querySelector('[data-p=' + k + ']'); r.value = w[k]; }   // erst alle setzen, dann einmal melden
      r.dispatchEvent(new Event('input', { bubbles: true }));
    }, [id, w]);
    const stand = () => p.evaluate((id) => {
      const fig = document.getElementById(id);
      return { nr: fig.querySelector('.ls-nr').textContent, ok: fig.querySelector('.ls-ok').textContent,
               text: fig.querySelector('.ls-text').textContent };
    }, id);
    const ecken = (wo) => p.evaluate((id) => {
      const fig = document.getElementById(id), svg = fig.querySelector(':scope > svg'), aus = [];
      const rs = [...fig.querySelectorAll('input[type=range]')], alt = rs.map(r => r.value);
      const vb = svg.viewBox.baseVal;
      for (let m = 0; m < (1 << rs.length); m++){
        rs.forEach((r, i) => { r.value = (m >> i) & 1 ? r.max : r.min; });
        rs[0].dispatchEvent(new Event('input', { bubbles: true }));
        const t = fig.querySelector('.sim-formel').textContent + ' ' + svg.textContent + ' ' + [...fig.querySelectorAll('.sl-val')].map(e => e.textContent).join(' ');
        if (/NaN|undefined|Infinity|null/.test(t)) aus.push('Text «' + t.slice(0, 80) + '» bei ' + rs.map(r => r.value));
        svg.querySelectorAll('text').forEach(e => { const q = e.getBBox();
          if (q.x < vb.x - 0.5 || q.x + q.width > vb.x + vb.width + 0.5 || q.y < vb.y - 0.5 || q.y + q.height > vb.y + vb.height + 0.5)
            aus.push('«' + e.textContent + '» ragt aus dem Bild bei ' + rs.map(r => r.value)); });
        const f = fig.querySelector('.sim-formel');
        if (f.scrollWidth > f.clientWidth + 1) aus.push('Zeile unter dem Bild läuft über bei ' + rs.map(r => r.value));
      }
      rs.forEach((r, i) => { r.value = alt[i]; }); rs[0].dispatchEvent(new Event('input', { bubbles: true }));
      return aus;
    }, id);
    // «=» steht nur vor exakten Werten (Prüfung 25.12.2026, H1): alle Reglerstellungen der laufenden Aufgabe
    const gleichheit = () => p.evaluate((id) => {
      const fig = document.getElementById(id), svg = fig.querySelector(':scope > svg'), aus = [];
      if (svg.querySelectorAll('text').length < 3) aus.push('Bild der Simulation nicht gefunden (falsches svg?)');
      const rs = [...fig.querySelectorAll('input[type=range]')], alt = rs.map(r => r.value);
      const num = t => +t.replace(/[\u2009\s]/g, '').replace('−', '-');
      const alle = (i, w) => { if (i === rs.length){ pruef(); return; }
        for (let v = +rs[i].min; v <= +rs[i].max; v++){ rs[i].value = v; alle(i + 1); } };
      let n = 0;
      function pruef(){
        rs[0].dispatchEvent(new Event('input', { bubbles: true })); n++;
        const wo = ' bei ' + rs.map(r => r.value);
        if (id === 'sim2'){
          const t = [...svg.querySelectorAll('text')].map(e => e.textContent);
          for (let k = 0; k < t.length - 1; k++){
            const m = t[k].match(/^(\d+) hoch (−?\d+)$/); if (!m) continue;
            const soll = Math.pow(+m[1], num(m[2])), z = t[k + 1].match(/^(=|≈) (.+)$/);
            if (!z){ aus.push('Randbeschriftung fehlt' + wo); continue; }
            if (z[1] === '=' && Math.abs(num(z[2]) - soll) > 1e-12 * soll) aus.push('«' + t[k] + ' ' + t[k + 1] + '» ist gerundet, steht aber mit «=»' + wo);
          }
          const F = fig.querySelector('.sim-formel'), kopf = F.querySelector('.tx-blau').textContent + ' ' + F.querySelector('sup').textContent + ' ';
          const f = (kopf + F.textContent.slice(kopf.length - 2)).match(/^(\d+) (−?[\d.]+)  ?(=|≈) ([\d\u2009.]+):/);
          if (!f) aus.push('Zeile unter dem Bild unlesbar' + wo);
          else { const soll = Math.pow(+f[1], num(f[2]));
            if (f[3] === '=' && Math.abs(num(f[4]) - soll) > 1e-12 * soll) aus.push('Zeile «' + f[0] + '» ist gerundet, steht aber mit «=»' + wo);
            if (f[3] === '≈' && Math.abs(num(f[4]) - soll) < 1e-12 * soll) aus.push('Zeile «' + f[0] + '» ist exakt, steht aber mit «≈»' + wo); }
        }
        if (id === 'sim5'){
          // jede Zahl hinter «=» muss exakt sein: lg/ln/log der Balken und der Quotient
          const t = [...svg.querySelectorAll('text')].map(e => e.textContent);
          const ZL = [2, 3, 4, 5, 8, 9, 10, 16, 25, 27, 32, 64, 81, 100, 125, 1000], C = [2, 3, 10, Math.E][+rs[2].value];
          const a = ZL[+rs[0].value], b = ZL[+rs[1].value], zb = Math.log(b) / Math.log(C), za = Math.log(a) / Math.log(C), w = Math.log(b) / Math.log(a);
          const ex = v => Math.abs(v - Math.round(v * 1000) / 1000) < 1e-9;
          if (ex(zb) !== !/^≈/.test(t[1])) aus.push('oberer Balken «' + t[1] + '»: «≈» falsch gesetzt' + wo);
          if (ex(za) !== !/^≈/.test(t[3])) aus.push('unterer Balken «' + t[3] + '»: «≈» falsch gesetzt' + wo);
          const q = t[4];
          if (/=/.test(q) && !(ex(zb) && ex(za) && ex(w))) aus.push('«' + q + '»: «=» mit gerundeten Werten' + wo);
          if (/genau/.test(q) && !ex(w)) aus.push('«' + q + '»: nicht genau' + wo);
          const f = fig.querySelector('.sim-formel').textContent;
          if (/= −?[\d.]+$/.test(f) && !ex(w)) aus.push('Zeile «' + f + '»: «=» vor gerundetem Wert' + wo);
          if (/≈ −?[\d.]+$/.test(f) && ex(w)) aus.push('Zeile «' + f + '»: «≈» vor exaktem Wert' + wo);
        }
        if (id === 'sim3'){
          const f = fig.querySelector('.sim-formel').textContent, LISTE = [1, 2, 4, 5, 8, 10, 20, 25, 40, 50, 100, 125, 200, 250, 500, 1000];
          const u = LISTE[+rs[0].value], v = LISTE[+rs[1].value], g = x => { const l = Math.log10(x); return Math.abs(l - Math.round(l)) < 1e-9; };
          const erste = f.split('Die Spitze')[0];
          if (/=/.test(erste) && !(g(u) && g(v))) aus.push('«' + erste + '»: «=» mit gerundeten Logarithmen' + wo);
          if (/≈/.test(erste) && g(u) && g(v)) aus.push('«' + erste + '»: «≈» vor exakten Werten' + wo);
        }
      }
      alle(0);
      rs.forEach((r, i) => { r.value = alt[i]; }); rs[0].dispatchEvent(new Event('input', { bubbles: true }));
      return { aus: aus.slice(0, 8), n };
    }, id);
    let stellungen = 0;
    const plan = PLAN[id];
    for (let i = 0; i < plan.length; i++){
      let s = await stand();
      if (s.nr !== (i + 1) + '/' + plan.length) melde(`${id} Aufgabe ${i + 1}: Leiste zeigt «${s.nr}»`);
      if (s.ok) melde(`${id} Aufgabe ${i + 1}: beim Erscheinen schon gelöst`);
      // Ecken des Reglerbereichs, dann zurück auf Start (die Leiste merkt sich bei Wisch-Aufgaben die Spanne:
      // darum Ecken nur dort prüfen, wo das die Aufgabe nicht löst — sonst nach dem Lösen)
      const wisch = plan[i].ziel.length > 1;
      if (!wisch && id !== 'sim1'){ const g = await gleichheit(); stellungen += g.n; for (const e of g.aus) melde(`${id} Aufgabe ${i + 1} (${breite} px): ${e}`); }
      if (!wisch){ for (const e of await ecken()) melde(`${id} Aufgabe ${i + 1} (${breite} px): ${e}`); }
      s = await stand();
      if (s.ok && !wisch){ /* eine Ecke darf zufällig die Lösung sein */ }
      else {
        for (const f of plan[i].fast){ await stell(f); s = await stand(); if (s.ok) melde(`${id} Aufgabe ${i + 1}: «fast richtig» ${JSON.stringify(f)} gibt ✓`); }
      }
      for (const z of plan[i].ziel) await stell(z);
      s = await stand();
      if (s.ok !== '✓') melde(`${id} Aufgabe ${i + 1}: Zielstellung ${JSON.stringify(plan[i].ziel)} gibt kein ✓ («${s.text.slice(0, 60)}»)`);
      if (wisch){ for (const e of await ecken()) melde(`${id} Aufgabe ${i + 1} (${breite} px): ${e}`); }
      await p.locator('#' + id + ' .ls-weiter').click();
      await p.waitForTimeout(60);
    }
    const s = await stand();
    if (!/^Alle \d+ Aufgaben gelöst/.test(s.text)) melde(`${id}: Schluss der Leiste fehlt («${s.text}»)`);
    console.log(`${breite} px  ${id}: ${plan.length} Aufgaben gelöst` + (stellungen ? `, ${stellungen} Reglerstellungen auf «=»/«≈» geprüft` : ''));
  }
  if (konsole.length) melde('Konsole: ' + konsole.join(' | '));
  await p.close();
}
await b.close();
console.log(fehler ? fehler + ' Fehler' : 'alle Simulationsaufgaben lösbar, Ecken sauber');
process.exit(fehler ? 1 : 0);
