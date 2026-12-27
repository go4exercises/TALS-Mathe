// node scripts/lp/skalarprodukt/pruef-bewegung.mjs [-v] — tastet die bewegten Szenen ab (HOWTO §15: «eine neue Bewegung
// einmal wirklich laufen lassen»): Die Figuren müssen sich über die Zeit ändern, und nirgends darf NaN stehen.
// Braucht den Server auf Port 8964.
import { chromium } from 'playwright';
import fs from 'node:fs';
const JOBS = [];
for (const f of fs.readdirSync('clips').filter(f => /^s4-3b-lp-.*\.json$/.test(f))) {
  const d = JSON.parse(fs.readFileSync('clips/' + f, 'utf8')); let t = 0;
  for (const s of d.szenen) { if (JSON.stringify(s.elemente || []).includes('"parameter"')) JOBS.push([f.slice(9, -5), s.name, t, s.dauer]); t += s.dauer; }
}
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1600, height: 900 } });
let fehler = 0;
for (const [n, name, ab, dauer] of JOBS) {
  await p.goto(`http://127.0.0.1:8964/clips/s4-3b-lp-${n}.html?render`);
  await p.waitForFunction(() => typeof window.__seek === 'function'); await p.waitForTimeout(400);
  const bilder = [];
  for (let i = 0; i <= 8; i++) {
    const t = ab + 0.3 + (dauer - 0.6) * i / 8;
    await p.evaluate(t => window.__seek(t), t); await p.waitForTimeout(120);
    bilder.push(await p.evaluate(() => { const L = [...document.querySelectorAll('.l')].filter(l => +getComputedStyle(l).opacity > 0.5 && l.querySelector('[data-fenster]')).pop(); if (!L) return 'kein Bild';
      return L.querySelector('svg').innerHTML.replace(/<text[\s\S]*?<\/text>/g, m => m.slice(0, 80)); }));
  }
  const versch = new Set(bilder).size, nan = /NaN|undefined/.test(bilder.join()), leer = bilder.includes('kein Bild');
  const schlecht = versch < 3 || nan || leer; if (schlecht) fehler++;
  console.log(`${schlecht ? '[FEHLER]' : '[OK]    '} ${n} / ${name}: ${versch} verschiedene Zustände in 9 Abtastungen${leer ? ' · kein Bild' : ''}${nan ? ' · NaN im Bild' : ''}`);
  if (process.argv.includes('-v')) console.log(bilder[4].slice(0, 1500));
}
await b.close();
console.log(fehler ? `\n${fehler} Problem(e).` : `\nALLE BEWEGUNGEN LAUFEN (${JOBS.length} Szenen)`);
process.exit(fehler ? 1 : 0);
