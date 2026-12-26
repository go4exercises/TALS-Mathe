// Prüft, was die allgemeinen Werkzeuge nicht sehen (HOWTO-leitprogramme §15, Nachtrag):
//   node scripts/lp/betrag-polynom-ungleichungen/pruef-sims.mjs [Bildordner] [Würfe je Übungstyp]
// Braucht den Vorschau-Server auf Port 8957 (python3 -m http.server 8957, vom Repo-Root).
//  A  Übungen: je Typ 60 Würfe (drittes Argument) — der gesetzte Text (Aufgabe, Eingabezeile, Rückmeldung, Lösung) enthält keinen
//     Rückstrich und kein «\(»; unsinnige Eingaben (1/0, 0/0, Text, leer) gelten nie als richtig.
//  B  Leisten: der gesetzte Text jeder Aufgabe und jeder Auflösung ohne rohes LaTeX.
//  C  Simulation 4 (Testwert am Zahlenstrahl): jede Aufgabe mit echter Maus am Regler gelöst, bei 1280 und 360 px;
//     jede Stufe des Reglers ist bei 360 px mit einem Klick erreichbar; Startwert zählt als besucht; die Auflösung
//     erscheint erst mit dem ✓; was die Auflösung behauptet, wird über alle 29 Stufen nachgerechnet.
//  D  Simulation 5 (Vorzeichentabelle): jede Aufgabe mit echten Klicks — leere Tabelle, falsche Tabelle (Markierung
//     und Hinweis), richtige Tabelle, jede falsche Lösungsmenge (eigene Rückmeldung), richtige; Zahlenstrahl zeigt
//     so viele Stücke wie die Lösungsmenge; die richtige Antwort steht nicht immer am selben Platz.
//  D2 «Ganzer Bereich» (Simulation 4) ist nicht mit zwei Klicks auf die Enden gelöst.
//  D3 Mengeneingabe: Ein Komma («{-8,4}», «{4, -8}») und jeder Formatfehler («1 oder 2», «x=1», «{1} ∪ {2}») geben im
//     Umformer und in den fünf Übungen mit Mengeneingabe einen Hinweis — nie richtig, nie falsch, die Serie bleibt.
//  D4 Formelgrösse: Keine Formel der Seite (alle Lösungen aufgeklappt) und keine Spalte der Vorzeichentabelle ist
//     kleiner gesetzt als der Rest (Massstab unter 90 % des Medians), bei 1280 und 360 px; kein seitliches Scrollen.
//  E  Umformer bei 360 px: Zeichenhöhe der Formeln, nichts läuft über; Lage des richtigen Knopfs verteilt.
//  Bilder: jede Simulation bei 360/1280/1600 px, hell und dunkel.
import { chromium } from 'playwright';
import fs from 'node:fs';
const URL = 'http://127.0.0.1:8957/leitprogramme/betrag-polynom-ungleichungen.html';
const BILD = process.argv[2] || null;
const WUERFE = +process.argv[3] || 60;
if (BILD) fs.mkdirSync(BILD, { recursive: true });
const browser = await chromium.launch();
const fehler = [], hinweise = [];
const F = s => { fehler.push(s); console.log('[FEHLER] ' + s); };
const roh = s => /\\|\$\$/.test(s);

async function seite(breite, dunkel){
  const ctx = await browser.newContext({ viewport: { width: breite, height: 900 }, colorScheme: dunkel ? 'dark' : 'light' });
  const page = await ctx.newPage();
  page.on('pageerror', e => F('JS-Fehler: ' + e.message));
  await page.goto(URL);
  await page.waitForFunction(() => window.MathJax && MathJax.startup && window.__lpTypen && document.querySelector('#sim5 .ls-text')?.textContent);
  await page.evaluate(() => MathJax.startup.promise);
  await page.waitForTimeout(400);
  return page;
}
const satz = page => page.evaluate(() => MathJax.typesetPromise());
/* Formeln, die kleiner gesetzt sind als der Rest (Prüfung M2): Massstab jeder sichtbaren Formel (Pixel je ex, geteilt
   durch die Schriftgrösse ihres Behälters) gegen den Median der Seite. Unter 0.9 gilt als geschrumpft. */
const schrumpf = (page, wurzel) => page.evaluate(sel => {
  const sichtbar = s => s.getBoundingClientRect().height > 0 && parseFloat(s.getAttribute('height')) > 0.3;
  const mass = s => s.getBoundingClientRect().height / parseFloat(s.getAttribute('height')) / parseFloat(getComputedStyle(s.parentNode).fontSize);
  const w = [...document.querySelectorAll('mjx-container > svg')].filter(sichtbar).map(mass).sort((a, b) => a - b), med = w[w.length >> 1];
  const hier = [...document.querySelectorAll(sel + ' mjx-container > svg')].filter(sichtbar);
  return { n: hier.length, min: Math.min(...hier.map(s => mass(s) / med)),
           klein: hier.filter(s => mass(s) / med < 0.9).map(s => Math.round(100 * mass(s) / med) + ' % «' + (s.parentNode.closest('p,td,th,li,div')?.textContent || '').trim().slice(0, 40) + '»') };
}, wurzel);

/* ───────────── A  Übungen ───────────── */
{
  const page = await seite(1280);
  const n = await page.locator('.uebung').count();
  for (let i = 0; i < n; i++){
    const box = page.locator('.uebung').nth(i);
    const typ = await box.getAttribute('data-typ');
    let rohN = 0, unsinn = 0, bsp = '';
    for (let w = 0; w < WUERFE; w++){
      await box.locator('.ue-neu').click();
      // unsinnige Eingaben
      for (const murks of ['1/0', '0/0', 'abc', '']){
        const ins = box.locator('.ue-eingabe input'); const k = await ins.count();
        if (!k) break;
        for (let j = 0; j < k; j++) await ins.nth(j).fill(murks);
        const sel = box.locator('.ue-eingabe select'); const ks = await sel.count();
        for (let j = 0; j < ks; j++) await sel.nth(j).selectOption({ index: 1 });
        await box.locator('.ue-pruefen').click();
        if (await box.locator('.ue-rueck.richtig').count()){ unsinn++; bsp = murks; }
        if (w > 2) break;                                    // alle vier nur bei den ersten Würfen
      }
      // typischer Fehler → Rückmeldung, zweimal → Lösung
      const falsch = await box.evaluate(b => { const f = b.__typ.fehler ? b.__typ.fehler(b.__aufgabe) : []; return f.length ? f[0][0] : null; });
      if (falsch){
        for (const [feld, wert] of Object.entries(falsch)){
          const e = box.locator('.ue-eingabe [data-f="' + feld + '"]');
          if ((await e.evaluate(x => x.tagName)) === 'SELECT') await e.selectOption(wert); else await e.fill(wert);
        }
        await box.locator('.ue-pruefen').click(); await box.locator('.ue-pruefen').click();
      }
      if (w % 6 === 0){
        await satz(page);
        const t = await box.evaluate(b => b.innerText);
        if (roh(t)){ rohN++; bsp = t.slice(0, 200); }
      }
    }
    if (rohN || unsinn) F('Übung ' + typ + ': ' + rohN + '× rohes LaTeX, ' + unsinn + '× Unsinn als richtig (' + bsp + ')');
    else console.log('[OK]     Übung ' + typ.padEnd(18) + '' + WUERFE + ' Würfe · kein rohes LaTeX · 1/0, 0/0, Text, leer nie richtig');
  }
  await page.context().close();
}

/* ───────────── B  Leistentexte ───────────── */
{
  const page = await seite(1280);
  for (const id of ['sim1', 'sim2', 'sim3', 'sim4', 'sim5']){
    const fig = page.locator('#' + id);
    let schlecht = 0, n = 0;
    for (let k = 0; k < 12; k++){
      await satz(page);
      const nr = await fig.locator('.ls-nr').innerText();
      if (!/^\d+\/\d+$/.test(nr) || +nr.split('/')[0] !== k + 1) break;
      const t = await fig.locator('.leiste').innerText(); n++;
      if (roh(t)){ schlecht++; F(id + ' Aufgabe ' + nr + ': rohes LaTeX im Leistentext: ' + t.slice(0, 120)); }
      await fig.locator('.ls-weiter').click();
    }
    if (!schlecht) console.log('[OK]     Leiste ' + id + ': ' + n + ' Aufgabentexte ohne rohes LaTeX');
  }
  await page.context().close();
}

/* ───────────── C  Simulation 4 ───────────── */
const FAM = {
  A: x => 4 - 3 * x > -5, B: x => 2 * x - 3 >= 5 * x + 6, C: x => Math.abs(x - 1) <= 2.5, D: x => Math.abs(x + 2) > 3 };
for (const breite of [1280, 360]){
  const page = await seite(breite);
  const fig = page.locator('#sim4'), reg = fig.locator('input[data-p="x"]');
  await fig.scrollIntoViewIfNeeded();
  const lage = async v => { const b = await reg.boundingBox(); return { x: b.x + 9 + (v + 7) / 14 * (b.width - 18), y: b.y + b.height / 2 }; };
  const wert = () => reg.evaluate(e => +e.value);
  async function zieh(nach){                                   // echte Maus: Daumen fassen, ziehen, loslassen
    const a = await lage(await wert()), z = await lage(nach);
    await page.mouse.move(a.x, a.y); await page.mouse.down();
    await page.mouse.move(z.x, z.y, { steps: 14 });
    for (let i = 0; i < 12 && Math.abs(await wert() - nach) > 1e-9; i++){ z.x += (await wert()) < nach ? 1 : -1; await page.mouse.move(z.x, z.y); }   // pixelweise nachführen, dann erst loslassen
    await page.mouse.up(); await page.waitForTimeout(550);
  }
  const ziele = [
    { fam: 'A', tu: async () => { await zieh(-7); await zieh(7); } },
    { fam: 'A', tu: async () => { await zieh(2); }, fast: 1.5 },
    { fam: 'B', tu: async () => { await zieh(-3); }, fast: -2.5 },
    { fam: 'C', tu: async () => { await zieh(-1.5); }, fast: 3.5 },
    { fam: 'D', tu: async () => { await zieh(-5.5); }, fast: -5 },
    { fam: 'D', tu: async () => { await zieh(7); await zieh(-7); } },
  ];
  let gut = 0;
  for (let k = 0; k < ziele.length; k++){
    const nr = await fig.locator('.ls-nr').innerText();
    if (nr !== (k + 1) + '/6'){ F('sim4 (' + breite + ' px): erwartet Aufgabe ' + (k + 1) + ', Leiste zeigt ' + nr); break; }
    if (await fig.locator('.leiste.geloest').count()) F('sim4 Aufgabe ' + (k + 1) + ': beim Erscheinen schon gelöst');
    if (await fig.locator('.ls-aufl').count()) F('sim4 Aufgabe ' + (k + 1) + ': Auflösung vor dem ✓ sichtbar');
    const z = await fig.evaluate(f => f.__sim4.zustand());
    if (z.fam !== ziele[k].fam) F('sim4 Aufgabe ' + (k + 1) + ': Ungleichung ' + z.fam + ' statt ' + ziele[k].fam);
    if (ziele[k].fast !== undefined){
      await zieh(ziele[k].fast);
      if (await fig.locator('.leiste.geloest').count()) F('sim4 Aufgabe ' + (k + 1) + ': «fast richtig» (x = ' + ziele[k].fast + ') gilt als gelöst');
    }
    await ziele[k].tu();
    if (!(await fig.locator('.leiste.geloest').count())) F('sim4 (' + breite + ' px) Aufgabe ' + (k + 1) + ': mit der Maus nicht lösbar (x = ' + await wert() + ')');
    else gut++;
    if (!(await fig.locator('.ls-aufl').count())) F('sim4 Aufgabe ' + (k + 1) + ': keine Auflösung nach dem ✓');
    // Anzeige gegen Rechnung
    const x = await wert(), txt = await fig.locator('[data-rolle="formel"]').innerText();
    if (/wahr/.test(txt) !== FAM[ziele[k].fam](x)) F('sim4 Aufgabe ' + (k + 1) + ': Anzeige «' + txt.split('\n').pop() + '» widerspricht der Rechnung bei x = ' + x);
    const spur = await fig.evaluate(f => [...f.querySelectorAll('svg circle.zs-wahr, svg circle.zs-falsch')].length);
    if (spur < 3) F('sim4 Aufgabe ' + (k + 1) + ': Spur fehlt');
    await satz(page);
    if (BILD) await fig.screenshot({ path: BILD + '/sim4-' + breite + '-a' + (k + 1) + '.png' });
    await fig.locator('.ls-weiter').click();
  }
  const ende = await fig.locator('.ls-text').innerText();
  if (!/Alle 6 Aufgaben gelöst/.test(ende)) F('sim4 (' + breite + ' px): Schluss «' + ende + '»');
  else console.log('[OK]     sim4 bei ' + breite + ' px: ' + gut + '/6 Aufgaben mit der Maus gelöst, «fast richtig» abgelehnt, Auflösung erst nach ✓');
  await page.context().close();
}
// Jede Stufe des Reglers bei 360 px mit einem Klick erreichbar? (eigene Seite, damit die Spur nichts verfälscht)
{
  const page = await seite(360);
  const fig = page.locator('#sim4'), reg = fig.locator('input[data-p="x"]');
  await fig.scrollIntoViewIfNeeded();
  const erreicht = new Set(); let bahn = 0;
  for (let px = 0; px <= 400; px++){
    const b = await reg.boundingBox(); bahn = b.width; if (px > b.width) break;        // Lage jedes Mal neu: Die Leiste kann wachsen
    await page.mouse.click(b.x + px, b.y + b.height / 2); erreicht.add(await reg.evaluate(e => +e.value));
  }
  const fehlt = []; for (let v = -7; v <= 7; v += 0.5) if (!erreicht.has(v)) fehlt.push(v);
  if (fehlt.length) F('sim4 bei 360 px: Stufen nicht per Klick erreichbar: ' + fehlt.join(', ') + ' (Bahn ' + Math.round(bahn) + ' px)');
  else console.log('[OK]     sim4 bei 360 px: alle 29 Stufen per Klick erreichbar (Bahn ' + Math.round(bahn) + ' px, ' + (bahn / 29).toFixed(1) + ' px je Stufe)');
  // Durchziehen über einen Zielwert löst die Aufgabe nicht (erst das Loslassen auf dem Wert)
  await fig.locator('.ls-weiter').click();                     // Aufgabe 2: grösste ganze Zahl (x = 2)
  const b = await reg.boundingBox(), X = v => b.x + 9 + (v + 7) / 14 * (b.width - 18), y = b.y + b.height / 2;
  await page.mouse.move(X(0), y); await page.mouse.down(); await page.mouse.move(X(5), y, { steps: 25 }); await page.mouse.up();
  await page.waitForTimeout(550);
  await reg.focus(); for (let i = 0; i < 12; i++) await page.keyboard.press('ArrowLeft');      // mit den Pfeiltasten über die 2 hinweg bis −1
  await page.waitForTimeout(550);
  if (await fig.locator('.leiste.geloest').count()) F('sim4 Aufgabe 2: Durchziehen über den Zielwert gilt als gelöst');
  else console.log('[OK]     sim4: Durchziehen über einen Zielwert löst die Aufgabe nicht (Maus und Pfeiltasten)');
  await page.context().close();
}
// Behauptungen der Auflösungen nachrechnen (alle 29 Stufen)
{
  const st = []; for (let v = -7; v <= 7; v += 0.5) st.push(v);
  const menge = f => st.filter(f);
  const pr = (name, ist, soll) => { if (JSON.stringify(ist) !== JSON.stringify(soll)) F('sim4 Auflösung ' + name + ': ' + ist + ' ≠ ' + soll); };
  pr('A: x < 3', menge(FAM.A), st.filter(x => x < 3));
  pr('B: x ≤ −3', menge(FAM.B), st.filter(x => x <= -3));
  pr('C: [−1.5; 3.5]', menge(FAM.C), st.filter(x => x >= -1.5 && x <= 3.5));
  pr('D: x < −5 oder x > 1', menge(FAM.D), st.filter(x => x < -5 || x > 1));
  console.log('[OK]     sim4: Auflösungen stimmen auf allen 29 Stufen mit der Rechnung überein');
}

/* ───────────── D  Simulation 5 ───────────── */
for (const breite of [1280, 360]){
  const page = await seite(breite);
  const fig = page.locator('#sim5');
  await fig.scrollIntoViewIfNeeded();
  const n = await fig.evaluate(f => f.__vz.aufgaben.length);
  const platz = [];
  let gut = 0;
  for (let k = 0; k < n; k++){
    const nr = await fig.locator('.ls-nr').innerText();
    if (nr !== (k + 1) + '/' + n){ F('sim5: erwartet Aufgabe ' + (k + 1) + ', Leiste zeigt ' + nr); break; }
    const A = await fig.evaluate((f, k) => { const a = f.__vz.aufgaben[k]; return { vor: a.vor ? a.vor.w.map(o => o[1] === true) : null, wahl: a.wahl.map(o => o[1] === true), stuecke: a.menge.length, loch: (a.loch || []).length, zeilen: a.fakt.length + 1, spalten: a.st.length + 1 }; }, k);
    const meld = async () => { await satz(page); return (await fig.locator('.vz-rueck').innerText()).trim(); };
    if (A.vor){
      const texte = new Set();
      for (let j = 0; j < A.vor.length; j++) if (!A.vor[j]){
        await fig.locator('.vz-wahl .uf-knopf[data-j="' + j + '"]').click();
        const m = await meld(); if (!m || roh(m)) F('sim5 Aufgabe ' + (k + 1) + ': Rückmeldung zum falschen ersten Schritt fehlt oder roh: «' + m + '»'); texte.add(m);
        if (await fig.locator('.vz-zelle').count()) F('sim5 Aufgabe ' + (k + 1) + ': falscher erster Schritt führt weiter');
      }
      if (texte.size < A.vor.filter(x => !x).length) F('sim5 Aufgabe ' + (k + 1) + ': zwei falsche erste Schritte mit derselben Rückmeldung');
      await fig.locator('.vz-wahl .uf-knopf[data-j="' + A.vor.indexOf(true) + '"]').click();
    }
    const zellen = fig.locator('.vz-zelle');
    if (await zellen.count() !== A.zeilen * A.spalten) F('sim5 Aufgabe ' + (k + 1) + ': ' + await zellen.count() + ' Zellen statt ' + A.zeilen * A.spalten);
    await fig.locator('.vz-pruefen').click();
    if (!/alle Felder/.test(await meld())) F('sim5 Aufgabe ' + (k + 1) + ': leere Tabelle ohne Hinweis');
    // alles falsch: jede Zelle auf das Gegenteil
    const soll = await fig.evaluate((f, d) => { const r = []; for (let i = 0; i < d.zeilen; i++) for (let j = 0; j < d.spalten; j++) r.push(f.__vz.soll(i, j)); return r; }, A);
    const setze = async (i, ziel) => { const z = zellen.nth(i); for (let c = 0; c < 3 && (await z.innerText()) !== ziel; c++) await z.click(); };
    for (let i = 0; i < soll.length; i++) await setze(i, soll[i] === '+' ? '−' : '+');
    await fig.locator('.vz-pruefen').click();
    const rot = await fig.locator('.vz-zelle.falsch').count();
    if (rot !== soll.length) F('sim5 Aufgabe ' + (k + 1) + ': ' + rot + ' von ' + soll.length + ' falschen Zellen markiert');
    const m1 = await meld(); if (!/Testwert/.test(m1) || roh(m1)) F('sim5 Aufgabe ' + (k + 1) + ': Hinweis zur falschen Zelle: «' + m1 + '»');
    // Faktoren richtig, nur die letzte Zeile falsch
    for (let i = 0; i < soll.length - A.spalten; i++) await setze(i, soll[i]);
    await fig.locator('.vz-pruefen').click();
    const m2 = await meld(); if (!/letzten Zeile/.test(m2)) F('sim5 Aufgabe ' + (k + 1) + ': Hinweis zur Produktzeile: «' + m2 + '»');
    if (await fig.locator('.vz-wahl .uf-knopf').count()) F('sim5 Aufgabe ' + (k + 1) + ': Lösungswahl trotz falscher Tabelle');
    for (let i = 0; i < soll.length; i++) await setze(i, soll[i]);
    if (BILD && breite === 360) await fig.screenshot({ path: BILD + '/sim5-360-a' + (k + 1) + '-tabelle.png' });
    { await satz(page); const kl = await schrumpf(page, '#sim5 .vz-tabelle');
      if (kl.klein.length) F('sim5 Aufgabe ' + (k + 1) + ' bei ' + breite + ' px: Formeln der Tabelle geschrumpft: ' + kl.klein.slice(0, 4).join('; '));
      else if (breite === 360) console.log('[OK]     sim5 Aufgabe ' + (k + 1) + ' bei 360 px: ' + kl.n + ' Formeln der Tabelle in voller Grösse (kleinste ' + Math.round(100 * kl.min) + ' %)'); }
    await fig.locator('.vz-pruefen').click();
    await satz(page);
    const kn = fig.locator('.vz-wahl .uf-knopf');
    if (await kn.count() !== A.wahl.length){ F('sim5 Aufgabe ' + (k + 1) + ': Lösungswahl erscheint nicht'); break; }
    const reihen = await kn.evaluateAll(l => l.map(b => +b.dataset.j));
    platz.push(reihen.indexOf(A.wahl.indexOf(true)));
    const texte = new Set();
    for (let j = 0; j < A.wahl.length; j++) if (!A.wahl[j]){
      await fig.locator('.vz-wahl .uf-knopf[data-j="' + j + '"]').click();
      const m = await meld(); if (!m || roh(m)) F('sim5 Aufgabe ' + (k + 1) + ': Rückmeldung zur falschen Menge fehlt oder roh'); texte.add(m);
      if (await fig.locator('.leiste.geloest').count()) F('sim5 Aufgabe ' + (k + 1) + ': falsche Lösungsmenge gilt als gelöst');
    }
    if (texte.size < A.wahl.filter(x => !x).length) F('sim5 Aufgabe ' + (k + 1) + ': zwei falsche Mengen mit derselben Rückmeldung');
    await fig.locator('.vz-wahl .uf-knopf[data-j="' + A.wahl.indexOf(true) + '"]').click();
    await satz(page);
    if (!(await fig.locator('.leiste.geloest').count())) F('sim5 Aufgabe ' + (k + 1) + ': richtige Lösungsmenge nicht angenommen'); else gut++;
    const bild = await fig.evaluate(f => { const s = f.querySelector(':scope > svg') || [...f.querySelectorAll('svg')].find(x => x.querySelector('.zs-achse'));
      return { stuecke: s.querySelectorAll('.zs-menge').length, loch: s.querySelectorAll('.zs-loch').length, klammern: s.querySelectorAll('.zs-klammer').length, w: s.getBoundingClientRect().width }; });
    if (bild.stuecke !== A.stuecke || bild.loch !== A.loch) F('sim5 Aufgabe ' + (k + 1) + ': Zahlenstrahl zeigt ' + bild.stuecke + ' Stücke/' + bild.loch + ' Lücken statt ' + A.stuecke + '/' + A.loch);
    const ueber = await fig.evaluate(f => { const t = f.querySelector('.vz-tabelle'); return t.scrollWidth - t.clientWidth; });
    if (ueber > 1) hinweise.push('sim5 Aufgabe ' + (k + 1) + ' bei ' + breite + ' px: Tabelle scrollt seitlich um ' + ueber + ' px');
    if (BILD) await fig.screenshot({ path: BILD + '/sim5-' + breite + '-a' + (k + 1) + '.png' });
    await fig.locator('.ls-weiter').click();
  }
  if (breite === 1280){
    const h = [0, 0, 0, 0]; platz.forEach(p => h[p]++);
    if (Math.max(...h) > 3) F('sim5: richtige Lösungsmenge zu oft am selben Platz: ' + h.join('/'));
    else console.log('[OK]     sim5: Platz der richtigen Lösungsmenge (1./2./3./4.): ' + h.join('/'));
  }
  console.log((gut === n ? '[OK]     ' : '[FEHLER] ') + 'sim5 bei ' + breite + ' px: ' + gut + '/' + n + ' Aufgaben mit Klicks gelöst (leer, falsch, Produktzeile, jede falsche Menge geprüft)');
  if (gut !== n) fehler.push('sim5');
  await page.context().close();
}

/* ───────────── D2  «Ganzer Bereich» ist nicht mit zwei Klicks gelöst (Prüfung N2) ───────────── */
{
  const page = await seite(360);
  const fig = page.locator('#sim4'), reg = fig.locator('input[data-p="x"]');
  await fig.scrollIntoViewIfNeeded();
  const b = await reg.boundingBox(), y = b.y + b.height / 2;
  await page.mouse.click(b.x + 2, y); await page.waitForTimeout(550);
  const b2 = await reg.boundingBox(); await page.mouse.click(b2.x + b2.width - 2, b2.y + b2.height / 2); await page.waitForTimeout(550);
  const z = await fig.evaluate(f => f.__sim4.zustand());
  if (z.min > -7 || z.max < 7) F('sim4: die zwei Klicks erreichen die Enden nicht (' + z.min + ' … ' + z.max + ')');
  else if (await fig.locator('.leiste.geloest').count()) F('sim4 Aufgabe 1: «ganzer Bereich» mit zwei Klicks gelöst (' + z.stufen + ' Stufen)');
  else console.log('[OK]     sim4 Aufgabe 1: zwei Klicks auf die Enden genügen nicht (' + z.stufen + ' von 29 Stufen besucht, verlangt 20)');
  await page.context().close();
}

/* ───────────── D3  Mengeneingabe: Komma und Formatfehler sind Hinweise, nie richtig oder falsch (Prüfung H1, M1) ───────────── */
{
  const page = await seite(1280);
  // Umformer 1, Aufgabe 1: bis zur Lösungsmenge klicken, dann die Eingaben
  const fig = page.locator('#sim1'); await fig.scrollIntoViewIfNeeded();
  for (let i = 0; i < 12 && !(await fig.locator('.uf-wahl input.uf-menge').count()); i++){
    const j = await fig.evaluate(f => { const K = f.__aufgaben[0].k[f.__U.knoten()]; return K.w ? K.w.findIndex(o => typeof o[1] === 'string' && o[1][0] !== '!' && o[1][0] !== '?') : -1; });
    if (j < 0) break;
    await fig.locator('.uf-wahl .uf-knopf[data-j="' + j + '"]').click(); await page.waitForTimeout(60);
  }
  const ein = fig.locator('.uf-wahl input.uf-menge');
  if (await ein.count() !== 1) F('Mengeneingabe: Umformer 1 Aufgabe 1 erreicht das Eingabefeld nicht (Felder: ' + await ein.count() + ')');
  else {
    const soll = await fig.evaluate(f => f.__aufgaben[0].k[f.__U.knoten()].L);
    const probe = async (text) => { await ein.fill(text); await fig.locator('.uf-wahl .uf-pruefen').click(); await page.waitForTimeout(80);
      return { kl: await fig.locator('.uf-rueck').getAttribute('class'), t: await fig.locator('.uf-rueck').innerText() }; };
    const [a, b] = soll;
    for (const t of ['{' + a + ',' + b + '}', '{' + b + ',' + a + '}', '{' + a + ', ' + b + '}', a + ',' + b, '{0,5}']){
      const r = await probe(t);
      if (!/hinweis/.test(r.kl) || !/Strichpunkt trennen, Dezimalpunkt/.test(r.t)) F('Umformer 1: Eingabe «' + t + '» gibt «' + r.kl + '»: ' + r.t.slice(0, 70));
    }
    for (const t of [a + ' oder ' + b, 'x=' + a, '{' + a + '} ∪ {' + b + '}', '[' + a + '; ' + b + ']', '{1/0}']){
      const r = await probe(t);
      if (!/hinweis/.test(r.kl)) F('Umformer 1: Formatfehler «' + t + '» gibt «' + r.kl + '»: ' + r.t.slice(0, 70));
    }
    const r = await probe('{' + b + '; ' + a + '}');
    if (!/richtig/.test(r.kl)) F('Umformer 1: richtige Menge nach den Hinweisen nicht angenommen: ' + r.t.slice(0, 70));
    else console.log('[OK]     Umformer 1: Komma in der Menge (5 Schreibweisen) gibt immer den Formathinweis, 5 Formatfehler geben Hinweise, danach gilt die richtige Menge');
  }
  // Übungen mit Mengeneingabe: Die Serie bleibt, kein Fehlversuch
  let gut = 0, typen = 0;
  for (const typ of ['betrag-c', 'betrag-isol', 'fall-loesen', 'produktform', 'ausklammern']){
    const box = page.locator('.uebung[data-typ="' + typ + '"]'); await box.scrollIntoViewIfNeeded(); typen++;
    const loese = async () => { const L = await box.evaluate(b => b.__typ.eingabe(b.__aufgabe).L); await box.locator('.ue-eingabe input').fill(L); await box.locator('.ue-pruefen').click(); await page.waitForTimeout(50); };
    await box.locator('.ue-neu').click(); await loese();
    if (!/^1 in Folge/.test(await box.locator('.ue-serie').innerText())){ F('Übung ' + typ + ': erste richtige Lösung gibt «' + await box.locator('.ue-serie').innerText() + '»'); continue; }
    await box.locator('.ue-weiter').click();
    let zwei = null;                                           // eine Aufgabe mit mindestens zwei Lösungen suchen
    for (let i = 0; i < 60; i++){ zwei = await box.evaluate(b => { const L = b.__aufgabe.L; return Array.isArray(L) && L.length >= 2 ? L : null; }); if (zwei) break; await box.locator('.ue-neu').click(); }
    if (!zwei){ F('Übung ' + typ + ': keine Aufgabe mit zwei Lösungen gefunden'); continue; }
    if (!/^1 in Folge/.test(await box.locator('.ue-serie').innerText())){ F('Übung ' + typ + ': «Neue Zahlen» löscht die Serie'); continue; }
    let schlecht = 0;
    for (const t of ['{' + zwei.join(',') + '}', '{' + zwei.slice().reverse().join(',') + '}', '{' + zwei.join(', ') + '}', zwei.join(' oder '), 'x=' + zwei[0], '{' + zwei[0] + '} ∪ {' + zwei[1] + '}', 'keine Ahnung', '[' + zwei.join(';') + ']']){
      await box.locator('.ue-eingabe input').fill(t); await box.locator('.ue-pruefen').click(); await page.waitForTimeout(40);
      const kl = await box.locator('.ue-rueck').getAttribute('class'), se = await box.locator('.ue-serie').innerText(), tx = await box.locator('.ue-rueck').innerText();
      if (!/hinweis/.test(kl) || !/^1 in Folge/.test(se) || (t.includes(',') && !/Strichpunkt trennen, Dezimalpunkt/.test(tx))){ schlecht++; F('Übung ' + typ + ': Eingabe «' + t + '» gibt «' + kl + '», Serie «' + se + '»: ' + tx.slice(0, 60)); }
    }
    await loese();
    const se = await box.locator('.ue-serie').innerText();
    if (!/^2 in Folge/.test(se)){ schlecht++; F('Übung ' + typ + ': nach acht Formathinweisen gilt die richtige Lösung nicht als erster Versuch (Serie «' + se + '»)'); }
    if (!schlecht) gut++;
  }
  if (gut === typen) console.log('[OK]     Übungen mit Mengeneingabe (' + typen + ' Typen): 8 Formatfehler je Typ (3 mit Komma) geben Hinweise, kein Fehlversuch, die Serie bleibt');
  await page.context().close();
}

/* ───────────── D4  Formelgrösse (Prüfung M2): keine Formel der Seite ist geschrumpft ───────────── */
for (const breite of [1280, 360]){
  const page = await seite(breite);
  await page.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
  await satz(page); await page.waitForTimeout(200);
  const kl = await schrumpf(page, 'body');
  if (kl.klein.length) F('Formelgrösse bei ' + breite + ' px: ' + kl.klein.length + ' von ' + kl.n + ' Formeln geschrumpft: ' + kl.klein.slice(0, 6).join('; '));
  else console.log('[OK]     Formelgrösse bei ' + breite + ' px: ' + kl.n + ' Formeln, keine unter 90 % (kleinste ' + Math.round(100 * kl.min) + ' %)');
  const quer = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  if (quer > 1) F('Seite scrollt bei ' + breite + ' px seitlich um ' + quer + ' px');
  if (BILD) for (const [sel, name] of [['#k1 .festhalten', 'fest1'], ['#k3 .festhalten', 'fest3'], ['#k4 .festhalten', 'fest4'], ['#k5 .festhalten', 'fest5'], ['#k0', 'k0'], ['#gesamttest', 'gesamttest'], ['#k2 .erw', 'erw2'], ['#k5 .erw', 'erw5']])
    await page.locator(sel).first().screenshot({ path: BILD + '/' + name + '-' + breite + '.png' });
  await page.context().close();
}

/* ───────────── E  Umformer bei 360 px, Lage des richtigen Knopfs ───────────── */
{
  const page = await seite(360);
  for (const id of ['sim1', 'sim2', 'sim3']){
    const fig = page.locator('#' + id);
    await fig.scrollIntoViewIfNeeded(); await satz(page);
    const m = await fig.evaluate(f => {
      const hs = [...f.querySelectorAll('.uf-gl mjx-container svg')].map(s => s.getBoundingClientRect().height);
      const kn = [...f.querySelectorAll('.uf-knopf')].map(b => ({ ueber: b.scrollWidth - b.clientWidth, r: b.getBoundingClientRect().right }));
      const ex = (() => { const p = document.createElement('span'); p.style.cssText = 'display:inline-block;height:1ex;font-size:' + getComputedStyle(f.querySelector('.uf-gl')).fontSize; f.appendChild(p); const h = p.getBoundingClientRect().height; p.remove(); return h; })();
      return { hs, kn, ex, breit: f.scrollWidth - f.clientWidth, fs: parseFloat(getComputedStyle(f.querySelector('.uf-gl')).fontSize) };
    });
    const klein = m.hs.filter(h => h < 12);
    if (!m.hs.length || klein.length) F(id + ' bei 360 px: Formelhöhe ' + m.hs.map(h => h.toFixed(1)).join(', ') + ' px (Schrift ' + m.fs + ' px)');
    else console.log('[OK]     ' + id + ' bei 360 px: Formelhöhe ' + m.hs.map(h => h.toFixed(0)).join(', ') + ' px bei Schrift ' + m.fs + ' px; Knöpfe im Rahmen');
    if (m.kn.some(k => k.ueber > 1 || k.r > 361)) F(id + ' bei 360 px: Knopf läuft über');
    if (BILD) await fig.screenshot({ path: BILD + '/' + id + '-360.png' });
  }
  const lage = await page.evaluate(() => {
    const h = [0, 0, 0, 0];
    for (const id of ['sim1', 'sim2', 'sim3']) for (const a of document.getElementById(id).__aufgaben) for (const n of Object.keys(a.k)){
      const w = a.k[n].w; if (!w) continue;
      const i = w.findIndex(o => o[1][0] !== '!' && o[1][0] !== '?'); if (i >= 0) h[i]++;
    }
    return h;
  });
  const sum = lage.reduce((a, b) => a + b, 0);
  if (lage[0] > 0.5 * sum) F('Umformer: richtiger Schritt zu oft zuoberst: ' + lage.join('/'));
  else console.log('[OK]     Umformer: Platz des (ersten) richtigen Schritts (1./2./3./4.): ' + lage.join('/'));
  await page.context().close();
}

/* ───────────── Bilder ───────────── */
if (BILD){
  for (const breite of [360, 1280, 1600]) for (const dunkel of [false, true]){
    const page = await seite(breite, dunkel);
    for (const id of ['sim1', 'sim2', 'sim3', 'sim4', 'sim5']){
      const fig = page.locator('#' + id); await fig.scrollIntoViewIfNeeded(); await satz(page);
      if (id === 'sim4'){ const r = fig.locator('input[data-p="x"]'); await r.focus(); for (let i = 0; i < 16; i++) await page.keyboard.press('ArrowLeft'); for (let i = 0; i < 30; i++) await page.keyboard.press('ArrowRight'); }
      await fig.screenshot({ path: BILD + '/' + id + '-' + breite + (dunkel ? '-dunkel' : '-hell') + '.png' });
    }
    await page.context().close();
  }
  console.log('Bilder in ' + BILD);
}
for (const h of hinweise) console.log('[HINWEIS] ' + h);
await browser.close();
console.log(fehler.length ? '\nSIMULATIONEN: ' + fehler.length + ' FEHLER' : '\nALLE SIMULATIONSPRÜFUNGEN BESTANDEN');
process.exit(fehler.length ? 1 : 0);
