// Baut die kleinen Vorschaubilder der Übersichten simulationen.html, werkzeuge.html und praesentationen.html:
// <ordner>/bilder/<name>.jpg (480 × 270). Die Seitennamen sind über die drei Ordner eindeutig.
// Aufruf vom Repo-Root:  node .claude/tools/build-sim-bilder.mjs [ordner | name …] [--nach ORDNER] [--zufall N]
// Ohne Angabe alle Seiten. Eine Seite ohne Eintrag in BILD wird mit den Vorgaben aufgenommen;
// jedes Bild danach ansehen. Aufgenommen wird die Bühne der Seite selbst, ohne Beschriftungen, die in 270 px
// Breite niemand lesen kann.
import { chromium } from 'playwright';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';

// sel: Bühne · js: Vorbereitung im Browser (k(/Text/) klickt den Knopf, folie('Titel') öffnet eine Folie, weiter(n) drückt n-mal «Weiter»)
// hash: Vorwahl in der Adresse (#thema=N) · url: Seite ausserhalb der drei Ordner (Kachel ohne eigene Datei) · warte: ms danach
// aus: Ausschnitt [links, oben, Breite] als Anteil der Bühne, die Höhe folgt aus 16:9; 'ganz' = ganze Bühne auf Weiss
// breite: Fensterbreite in px (schmal = grössere Schrift im Bild)
// zufall: Startwert für Math.random, wählt bei den Trainern die gezeigte Aufgabe
const BILD = {
  // Simulationen
  'boxplot': { sel: '#bp-s3', aus: [0, 0, 1] },
  'standardabweichung': { sel: '#sd-s2', aus: [0, 0, 1] },
  // Werkzeuge: Arbeitsfläche des Trainers mit Auftrag und Aufgabe, in schmalem Fenster (so bleibt die Schrift lesbar)
  'kongruenztrainer': { breite: 620 }, 'winkeltrainer': { breite: 620 }, 'steckbrieftrainer': { breite: 620 },
  'parabeltrainer': { sel: '#cv', js: `[...document.querySelectorAll('button,[role=tab],label,span,div')].find(e => !e.children.length && /^Vorführen$/.test(e.textContent.trim())).click(); k(/^▶ Abspielen/)`,
    breite: 1280, warte: 14000, aus: 'ganz' },
  'schraegbild-werkstatt': { sel: '.panel.view .stage', js: `const s = [...document.querySelectorAll('select')].find(x => /Beispiel laden/.test(x.options[0].textContent)); s.selectedIndex = 2; s.dispatchEvent(new Event('change', { bubbles: true }))`,
    breite: 1280, warte: 2000, aus: [0, 0.1, 1] },
  'kurzserien-grundlagenfach': { sel: 'table' },
  'kurzserien-schwerpunktfach': { sel: 'table' },
  'ansatz-trainer': { sel: '#at-widget', breite: 760, aus: [0, 0.16, 1] },
  // Präsentationen: Thema über hash '#thema=N', Schritte mit weiter(n)
};
const JE_ORDNER = { simulationen: {}, werkzeuge: { sel: '.tr-flaeche', breite: 440, warte: 900, aus: [0, 0, 1] },
  praesentationen: { sel: '.stage svg[id]:visible', js: 'weiter(4)', warte: 1500, aus: 'ganz' } };
const VORGABE = { sel: 'svg,canvas', js: '', hash: '', breite: 1280, warte: 1500, aus: [0, 0, 1] };
// Kacheln der Übersicht «Werkzeuge», die auf eine Seite ausserhalb von werkzeuge/ zeigen: Bild trotzdem in werkzeuge/bilder/
const ZUSATZ = { 'kurzserien-grundlagenfach': 'kurzserien/grundlagenfach.html', 'kurzserien-schwerpunktfach': 'kurzserien/schwerpunktfach.html',
  'ansatz-trainer': 'grundlagen/g2-modellieren.html#trainer' };
const B = 480, H = 270, WURZEL = process.cwd();

const ORDNER = ['simulationen', 'werkzeuge', 'praesentationen'];
const seiten = o => fs.readdirSync(o).filter(f => f.endsWith('.html')).map(f => `${o}/${f.slice(0, -5)}`);
const arg = process.argv.slice(2), i = arg.indexOf('--nach'), nach = i < 0 ? '' : arg.splice(i, 2)[1];
const iz = arg.indexOf('--zufall'), startwert = iz < 0 ? 0 : +arg.splice(iz, 2)[1]; // andere Aufgabe ausprobieren
const alle = [...ORDNER.flatMap(seiten), ...Object.keys(ZUSATZ).map(n => 'werkzeuge/' + n)];
const offen = arg.length ? arg.flatMap(a => ORDNER.includes(a) ? alle.filter(s => s.startsWith(a + '/')) : alle.filter(s => s.endsWith('/' + a))) : alle;
const TYP = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2' };
const server = http.createServer((q, a) => {
  const f = path.join(WURZEL, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (!f.startsWith(WURZEL) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { a.writeHead(404); return a.end(); }
  a.writeHead(200, { 'Content-Type': TYP[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(a);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const basis = `http://127.0.0.1:${server.address().port}/`;
const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
let fehler = 0;

async function aufnahme(seite) {
  const [ordner, name] = seite.split('/'), ziel = nach || path.join(WURZEL, ordner, 'bilder'); fs.mkdirSync(ziel, { recursive: true });
  const dreiD = name.endsWith('-3d'), o = { ...VORGABE, ...JE_ORDNER[ordner], ...(dreiD ? DREI_D : {}), ...BILD[name] };
  const p = await browser.newPage({ viewport: { width: o.breite, height: dreiD ? 720 : 900 }, deviceScaleFactor: dreiD ? 1 : 2 });
  try {
    // Fester Zufall: dieselbe Aufgabe bei jedem Lauf
    await p.addInitScript(z => { let a = z; Math.random = () => { a = (a * 16807) % 2147483647; return a / 2147483647; }; }, startwert || o.zufall || 7);
    // Ohne preserveDrawingBuffer ist die WebGL-Bühne beim Aufnehmen schon wieder leer
    if (dreiD) await p.addInitScript(() => {
      window.requestAnimationFrame = f => setTimeout(() => f(performance.now()), 300); // Software-Renderer: 3 Bilder je Sekunde genügen
      const g = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (a, o) { return g.call(this, a, /webgl/.test(a) ? { ...o, preserveDrawingBuffer: true } : o); }; });
    // ?t hält die Schleife der 3D-Rahmenseiten an (window.__t), sonst bremst der Software-Renderer alles aus
    await p.goto(basis + (ZUSATZ[name] || seite + '.html' + (dreiD ? '?t' : '') + (o.hash || '')), { timeout: 40000 }); await p.waitForTimeout(o.url ? 1500 : 400);
    await p.addStyleTag({ content: '*{caret-color:transparent!important}' });
    await p.evaluate(({ js, dreiD }) => {
      const k = r => [...document.querySelectorAll('button')].find(b => r.test(b.textContent.trim()))?.click();
      const folie = titel => [...document.querySelectorAll('#index button')]
        .find(b => { const x = b.lastElementChild.textContent.trim(); return titel.test ? titel.test(x) : x === titel; }).click();
      const weiter = n => { for (let i = 0; i < n; i++) document.getElementById('next')?.click(); };
      new Function('k', 'folie', 'weiter', js)(k, folie, weiter);
      if (dreiD) { document.head.insertAdjacentHTML('beforeend', '<style>*{visibility:hidden!important}#buehne,#buehne>canvas{visibility:visible!important}</style>');
        for (let i = 0; i < 25 && window.__t; i++) window.__t.bild(0.05); }
    }, { js: o.js, dreiD });
    await p.waitForTimeout(dreiD && await p.evaluate(() => !!window.__t) ? 100 : o.warte);
    const el = p.locator(o.sel).first(); await el.scrollIntoViewIfNeeded({ timeout: 6000 });
    const ganz = o.aus === 'ganz', r = await el.boundingBox(), [x, y, w] = ganz ? [0, 0, 1] : o.aus, breite = r.width * w;
    if (ganz) await el.evaluate(e => { e.style.border = '0'; e.style.background = '#fff'; });
    const roh = await p.screenshot({ clip: { x: r.x + x * r.width, y: r.y + y * r.height, width: breite, height: ganz ? r.height : breite * H / B }, timeout: 40000 });
    const klein = await p.evaluate(async ({ d, B, H }) => {
      const q = await (await fetch('data:image/png;base64,' + d)).blob(), v = await createImageBitmap(q), s = Math.min(B / v.width, H / v.height);
      const w = Math.round(v.width * s), h = Math.round(v.height * s), b = await createImageBitmap(q, { resizeWidth: w, resizeHeight: h, resizeQuality: 'high' });
      const c = document.createElement('canvas'); c.width = B; c.height = H; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, B, H); g.drawImage(b, Math.round((B - w) / 2), Math.round((H - h) / 2));
      return c.toDataURL('image/jpeg', 0.82).split(',')[1];
    }, { d: roh.toString('base64'), B, H });
    fs.writeFileSync(path.join(ziel, name + '.jpg'), Buffer.from(klein, 'base64'));
    console.log(`${name}: ${Math.round(klein.length * 0.75 / 1024)} kB`);
  } catch (e) { fehler++; console.log(`[FEHLER] ${name}: ${e.message.split('\n')[0]}`); }
  await p.close();
}
const reihe = async () => { while (offen.length) await aufnahme(offen.shift()); };
await Promise.all([reihe(), reihe(), reihe()]);
await browser.close(); server.close(); process.exitCode = fehler ? 1 : 0;
