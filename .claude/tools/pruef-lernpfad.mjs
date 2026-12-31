// Spielt einen Lernpfad im Browser durch (1280 und 360 px) und rendert das Aufgabenblatt.
//
//   python3 -m http.server 8899 &
//   node .claude/tools/pruef-lernpfad.mjs http://localhost:8899/lernpfade/logarithmen.html /pfad/fuer/bilder
//
// Prüft: alle Knöpfe «Resultat» und «Ganzer Lösungsweg», Richtig/Falsch und Zuordnen (je richtig und falsch beantwortet),
// Filter und beide Ordnungen (jede Aufgabe steht beim Thema ihres Nachlese-Links, die Zahlen im Titel stimmen), Überlauf,
// Formelsatz. Legt je Aufgabe ein Bild und drei Aufgabenblätter als PDF ab: ANSEHEN, der Prüfer beurteilt keine Gestaltung.
import { chromium } from 'playwright';
const [url, ziel] = process.argv.slice(2);
if (!url || !ziel) { console.log('Aufruf: pruef-lernpfad.mjs <url> <vorhandener Ordner für Bilder und PDF, nicht im Repo>'); process.exit(2); }
const b = await chromium.launch();
let fehler = 0;
const melde = (wo, was, ok, mehr = '') => { if (!ok) fehler++; console.log(ok ? 'ok    ' : 'FEHLER', wo, was, mehr); };

async function seite(w) {
  const p = await b.newPage({ viewport: { width: w, height: 900 } });
  p.err = [];
  p.on('pageerror', e => p.err.push(String(e)));
  p.on('response', r => { if (r.status() >= 400) p.err.push(r.status() + ' ' + r.url()); });
  await p.goto(url);
  await p.evaluate(() => MathJax.startup.promise);
  await p.waitForTimeout(400);
  return p;
}

async function durchspielen(w) {
  const p = await seite(w);
  await p.screenshot({ path: `${ziel}/oben-${w}.png` });
  const reihe = () => p.evaluate(() => [...document.querySelectorAll('.lpf-aufg')].filter(a => a.offsetParent).map(a => a.id).join(' '));

  // Filter und Ordnung
  const anfang = await reihe();
  await p.selectOption('#lpf-ordnung', 'teil');
  const verirrt = await p.evaluate(() => [...document.querySelectorAll('.lpf-abschnitt[data-sicht=teil] .lpf-gruppe')].filter(g => {
    const thema = g.closest('.lpf-abschnitt').querySelector('h2').textContent.match(/\d+/)[0];
    const a = [...g.querySelectorAll('.lpf-aufg')];
    const n = a.reduce((s, x) => s + x.querySelectorAll('.lpf-teil').length, 0);
    const m = g.querySelector('h3 small').textContent.match(/\d+/g);
    return !a.length || a.length !== +m[0] || n !== +m[1] || a.some(x => (h => h.includes('thema=') && !h.endsWith('thema=' + thema))(x.querySelector('.lpf-nachlesen a').href));
  }).length);
  melde(w, 'Ordnung nach Teilkapitel', verirrt === 0);
  await p.selectOption('#lpf-ordnung', 'komp');
  const wahl = await p.$$eval('#lpf-niveau option', o => o.map(x => [x.value, +x.textContent.match(/\((\d+)\)/)[1]]));
  for (const [niveau, soll] of wahl) {
    await p.selectOption('#lpf-niveau', niveau);
    const n = (await reihe()).split(' ').filter(Boolean).length;
    if (n !== soll) melde(w, 'Filter ' + niveau, false, `${n} statt ${soll}`);
  }
  await p.selectOption('#lpf-niveau', 'alle');
  melde(w, 'Filter und zurück zur Anfangsordnung', await reihe() === anfang);

  // Richtig/Falsch: abwechselnd richtig und falsch antworten
  const rf = await p.evaluate(() => [...document.querySelectorAll('.lpf-antwort[role=group]')].map((f, i) => {
    const soll = f.closest('.lpf-teil').querySelector('.lpf-res').textContent.trim(), gut = i % 2 === 0;
    [...f.querySelectorAll('.lpf-wahl')].find(x => (x.textContent.trim() === soll) === gut).click();
    return f.querySelector('.lpf-stand').textContent.startsWith('Stimmt.') === gut;
  }));
  melde(w, 'Richtig/Falsch', rf.every(Boolean), rf.length);

  // Zuordnen: jede zweite Teilaufgabe zuerst falsch
  const zu = await p.evaluate(async () => {
    const zeichen = u => u.getAttribute('data-c') || u.getAttribute('xlink:href') || u.getAttribute('href');
    const bild = e => (e.textContent + [...e.querySelectorAll('use')].map(zeichen).join('|')).replace(/\s/g, '');
    const aus = [];
    for (const feld of document.querySelectorAll('.lpf-wahlfeld')) {
      const a = feld.closest('.lpf-aufg');
      await MathJax.typesetPromise([...a.querySelectorAll('.lpf-res .lpf-formeln')]);
      [...a.querySelectorAll('.lpf-teil')].forEach((t, i) => {
        const soll = bild(t.querySelector('.lpf-res .lpf-formeln')), wahlen = [...t.querySelectorAll('.lpf-wahl')];
        const gut = wahlen.filter(k => bild(k) === soll);
        if (gut.length !== 1) { aus.push(false); return; }
        let ok = true;
        if (i % 2 === 0) {
          const f = wahlen.find(k => k !== gut[0]);
          f.click();
          ok = f.classList.contains('lpf-nein');
        }
        gut[0].click();
        aus.push(ok && t.querySelector('.lpf-platz').classList.contains('lpf-ja'));
      });
    }
    return aus;
  });
  melde(w, 'Zuordnen', zu.every(Boolean), zu.length);

  // Knöpfe
  const knoepfe = await p.$$('.lpf-knopf');
  let falsch = 0;
  for (const k of knoepfe) {
    await k.click();
    const offen = await k.evaluate(e => {
      const f = [...e.closest('.lpf-aufg').querySelectorAll(e.dataset.zeigt)];
      return e.getAttribute('aria-expanded') === 'true' && f.length > 0 && f.every(x => !x.hidden);
    });
    if (!offen) falsch++;
  }
  melde(w, 'Resultat und Lösungsweg', falsch === 0, knoepfe.length);
  await p.waitForTimeout(1500);
  const r = await p.evaluate(() => {
    const roh = [], tw = document.createTreeWalker(document.querySelector('main'), 4);
    while (tw.nextNode()) {
      const s = tw.currentNode.data;
      if (s.includes('\\(') || s.includes('\\[')) roh.push(s.slice(0, 60));
    }
    const eng = [...document.querySelectorAll('.lpf-text,.lpf-formeln,.lpf-res,.lpf-aufg p,.lpf-wortlaut')]
      .filter(e => e.clientWidth && e.scrollWidth > e.clientWidth + 1)
      .map(e => (e.closest('.lpf-aufg')?.id || '') + ' ' + e.scrollWidth + ' statt ' + e.clientWidth);
    // Zeichnung, die über den Rand ihres Bildes hinausläuft, wird still abgeschnitten
    const ab = [...document.querySelectorAll('svg.lpf-bild')].filter(b => b.getClientRects().length).map(b => {
      const g = b.getBBox(), v = b.viewBox.baseVal;
      return g.x < v.x - 1 || g.y < v.y - 1 || g.x + g.width > v.x + v.width + 1 || g.y + g.height > v.y + v.height + 1 ? (b.closest('.lpf-aufg')?.id || '?') : '';
    }).filter(Boolean);
    return { ab, roh, eng, merr: document.querySelectorAll('mjx-merror,[data-mml-node=merror]').length, breit: document.documentElement.scrollWidth };
  });
  melde(w, 'Formelsatz', !r.roh.length && !r.merr, r.roh.join(' | '));
  melde(w, 'Breite', !r.eng.length && r.breit <= w, r.eng.join(' | '));
  melde(w, 'Bilder vollständig', !r.ab.length, r.ab.join(' | '));
  melde(w, 'Laufzeit und Netz', !p.err.length, p.err.join(' | '));
  await p.addStyleTag({ content: '#nav-root { display: none !important; }' });      // die mitlaufende Menüleiste verdeckt sonst Teile
  await p.setViewportSize({ width: w, height: 3000 });   // sonst sind lange Aufgaben im Bild unten abgeschnitten
  for (const a of await p.$$('.lpf-aufg')) await a.screenshot({ path: `${ziel}/${await a.getAttribute('id')}-${w}.png` });
}

async function blatt(niveau, ordnung) {
  const p = await seite(1280);
  await p.evaluate(() => { window.print = () => {}; });
  // Angetipptes und Lösungen dürfen nicht mitdrucken
  for (const s of ['.lpf-knopf[data-zeigt=".lpf-weg"]', '.lpf-antwort[role=group] .lpf-wahl', '.lpf-wahlfeld .lpf-wahl']) if (await p.$(s)) await p.click(s);
  await p.selectOption('#lpf-niveau', niveau);
  await p.selectOption('#lpf-ordnung', ordnung);
  await p.click('.lpf-druck');
  await p.emulateMedia({ media: 'print' });                    // vor dem PDF messen: Es löst afterprint aus und beendet die Druckansicht
  const breit = await p.evaluate(() => {                       // Satzbreite A4 mit 15 mm Rand: Ragt eine Figur hinaus, schneidet der Druck sie ab
    const c = document.querySelector('.content'); c.style.width = '680px';
    const rand = c.getBoundingClientRect().right + 1;
    const r = [...document.querySelectorAll('.lpf-aufg svg.lpf-bild')].filter(e => e.getClientRects().length && e.getBoundingClientRect().right > rand).map(e => e.closest('.lpf-aufg').id);
    c.style.width = ''; return r;
  });
  await p.emulateMedia({ media: null });
  melde('Blatt', niveau + ': Figuren in der Satzbreite', !breit.length, breit.join(', '));
  await p.pdf({ path: `${ziel}/blatt-${niveau}.pdf`, preferCSSPageSize: true });
  const zurueck = await p.evaluate(() => {
    dispatchEvent(new Event('afterprint'));
    return !document.body.classList.contains('lpf-blatt') && [...document.querySelectorAll('.lpf-wahlfeld')].every(f => f.closest('.lpf-teil'));
  });
  melde('Blatt', niveau + ' nach ' + ordnung, zurueck, `${ziel}/blatt-${niveau}.pdf`);
}

await Promise.all([durchspielen(1280), durchspielen(360), blatt('alle', 'komp'), blatt('kern', 'komp'), blatt('vertiefung', 'teil')]);
await b.close();
console.log(fehler ? `${fehler} FEHLER` : 'Lernpfad durchgespielt, keine Fehler. Bilder und PDF ansehen.');
process.exit(fehler ? 1 : 0);
