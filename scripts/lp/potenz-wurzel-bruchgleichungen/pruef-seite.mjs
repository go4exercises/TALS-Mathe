// Eigene Prüfungen der Seite (Nachtrag zu §6 des Bauauftrags, 26.12.2026):
//   node scripts/lp/potenz-wurzel-bruchgleichungen/pruef-seite.mjs [Port]      (Vorschauserver muss laufen, Vorgabe 8955)
// 1. Kein rohes LaTeX im gesetzten Text: Leistenaufgaben, Umformerzeilen, Übungen (150 Würfe je Typ), ganze Seite.
// 2. Unsinnige Eingaben («1/0», «0/0», «abc», leer) gelten in keiner Übung als richtig.
// 3. Umformer bei 360 px: Höhe der gesetzten Formeln.
// 4. Regler bei 360 px mit echter Maus: jede Stufe erreichbar; «zieh über den ganzen Bereich» zählt mit Mausziehen.
// 5. Keine Dublette in einer Fünferserie.
// Nach der Prüfung vom 26.12.2026 dazu:
// 6. Komma in der Mengeneingabe (H1): Jede Übung mit Feld 𝕃 und jede Lösungsmengen-Frage der Umformer bekommt die
//    richtige Menge, jede Fehlermenge und Paare aus beiden mit Komma statt Strichpunkt («{6,0}», «{-3, 4}», «6,0»).
//    Erwartet: jedes Mal der Hinweis «kein Komma», nie ✓, nie eine fachliche Rückmeldung, die Serie bleibt stehen.
// 7. Ziffernhöhe bei 360 px (M1): kleinste Höhe der Ziffern ([data-mml-node="mn"]) in jedem Schritt jedes Umformers
//    und in den aufgeklappten Lösungen der Übungen — mindestens 6.5 px. (Die Höhe des ganzen SVG sagt nichts: Ein
//    verkleinerter Bruch bleibt «hoch genug».)
// 8. Regler bei 360 px (M2): Bahnlänge des Reglers und Höhe der Live-Zeile bleiben über alle Stufen gleich.
import { createRequire } from 'node:module';
const require = createRequire('/home/paps/tals-mathe/');
const { chromium } = require('playwright');
const PORT = process.argv[2] || 8955;
const URL = `http://localhost:${PORT}/leitprogramme/potenz-wurzel-bruchgleichungen.html`;
const bef = [];
const roh = "(el) => { const k = el.cloneNode(true); k.querySelectorAll('mjx-container, script, style, code').forEach(x => x.remove()); const t = k.textContent; return /\\\\|\\$|\\{[a-zA-Z]+\\}/.test(t) ? t.replace(/\\s+/g, ' ').slice(0, 160) : null; }";
const b = await chromium.launch();
{
  const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  const err = []; p.on('pageerror', e => err.push(e.message));
  await p.goto(URL); await p.waitForTimeout(3000);
  // 1a ganze Seite
  const ganz = await p.evaluate(`(${roh})(document.querySelector('main') || document.body)`);
  if (ganz) bef.push('rohes LaTeX im Seitentext: ' + ganz);
  // 1b Leisten und Umformer: jede Aufgabe ansehen
  for (const id of ['sim1', 'sim2', 'sim3', 'sim4', 'sim5']){
    let n = 0;
    for (let i = 0; i < 12; i++){
      await p.waitForTimeout(250); n++;
      const r = await p.evaluate(`(${roh})(document.getElementById('${id}'))`);
      if (r) bef.push(`${id} Aufgabe ${i + 1}: ${r}`);
      const k = p.locator(`#${id}`).getByText('überspringen');
      if (!(await k.count()) || !(await k.isVisible())) break;
      await k.click();
    }
    console.log(`[OK?]   ${id}: ${n} Zustände der Leiste gelesen`);
  }
  // 1c + 2 + 5 Übungen
  const boxen = await p.evaluate(() => [...document.querySelectorAll('.uebung')].map(b => b.__typ && (b.__typ.id || b.dataset.typ)));
  let wuerfe = 0, unsinn = 0, dubl = 0;
  for (let i = 0; i < boxen.length; i++){
    const r = await p.evaluate(async ([i, rohS]) => {
      const roh = eval(rohS), box = document.querySelectorAll('.uebung')[i], out = { roh: [], unsinn: [], dubl: 0, n: 0 };
      const letzte = [];
      for (let w = 0; w < 150; w++){
        box.querySelector('.ue-neu').click(); out.n++;
        const s = box.__typ.schl(box.__aufgabe); if (letzte.includes(s)) out.dubl++; letzte.push(s); if (letzte.length > 4) letzte.shift();
        if (w < 30){ await new Promise(f => setTimeout(f, 20)); await MathJax.startup.promise; await new Promise(f => setTimeout(f, 60)); const r = roh(box); if (r && out.roh.length < 3) out.roh.push(r); }
        if (w < 12 && box.querySelector('.ue-eingabe input')) for (const ein of ['1/0', '0/0', 'abc', '', '{1/0}', '{abc}', '1/0; 2']){
          box.querySelectorAll('.ue-eingabe input').forEach(x => { x.value = ein; });
          box.querySelectorAll('.ue-eingabe select').forEach(x => { x.selectedIndex = 1; });
          box.querySelector('.ue-pruefen').click();
          if (box.querySelector('.ue-rueck').classList.contains('richtig')) out.unsinn.push(ein + ' → richtig bei ' + s);
          if (box.querySelector('.ue-rueck').classList.contains('richtig')) box.querySelector('.ue-neu').click();
        }
      }
      return out;
    }, [i, roh]);
    wuerfe += r.n; unsinn += r.unsinn.length; dubl += r.dubl;
    r.roh.forEach(x => bef.push(`Übung ${boxen[i]}: rohes LaTeX: ${x}`));
    r.unsinn.slice(0, 3).forEach(x => bef.push(`Übung ${boxen[i]}: ${x}`));
    if (r.dubl) bef.push(`Übung ${boxen[i]}: ${r.dubl} Dubletten in einer Fünferserie`);
  }
  console.log(`[OK?]   ${boxen.length} Übungen · ${wuerfe} Würfe · unsinnige Eingabe als richtig: ${unsinn} · Dubletten: ${dubl}`);
  // 6 Komma in der Mengeneingabe: Übungen
  let kommaN = 0, kommaF = 0;
  for (let i = 0; i < boxen.length; i++){
    const r = await p.evaluate(async (i) => {
      const box = document.querySelectorAll('.uebung')[i], T = box.__typ, out = { n: 0, f: [] };
      if (!T.felder || T.felder.indexOf('L') < 0) return out;
      const zahlen = t => (t.match(/-?\d+(?:\.\d+)?/g) || []);
      for (let w = 0; w < 300; w++){
        box.querySelector('.ue-neu').click();
        const A = box.__aufgabe, serie = box.querySelector('.ue-serie').textContent;
        const mengen = [T.eingabe(A).L].concat((T.fehler ? T.fehler(A) : []).map(f => f[0].L).filter(Boolean));
        const alle = [...new Set(mengen.flatMap(zahlen))], ein = new Set();
        for (const m of mengen){ const z = zahlen(m); if (z.length >= 2){ ein.add('{' + z.join(',') + '}'); ein.add('{' + z.join(', ') + '}'); ein.add(z.slice().reverse().join(',')); } if (z.length === 1){ ein.add('{' + z[0] + ',0}'); ein.add('{0,' + z[0] + '}'); ein.add('{' + z[0] + ',5}'); } }
        if (alle.length >= 2){ ein.add('{' + alle.join(',') + '}'); ein.add('{' + alle.slice().reverse().join(', ') + '}'); }
        for (const e of ein){
          box.querySelector('.ue-eingabe input').value = e; box.querySelector('.ue-pruefen').click(); out.n++;
          const rk = box.querySelector('.ue-rueck');
          if (!rk.classList.contains('hinweis') || !/kein Komma/.test(rk.textContent) || box.querySelector('.ue-serie').textContent !== serie){ if (out.f.length < 3) out.f.push(e + ' bei ' + T.schl(A) + ' → ' + rk.className + ': ' + rk.textContent.slice(0, 60)); }
          if (rk.classList.contains('richtig')) break;
        }
      }
      return out;
    }, i);
    kommaN += r.n; kommaF += r.f.length; r.f.forEach(x => bef.push(`Übung ${boxen[i]}: Komma-Eingabe ${x}`));
  }
  // 6 Komma in der Mengeneingabe: Umformer (jede Aufgabe bis zur Lösungsmenge durchspielen); Seite neu, damit die Leisten am Anfang stehen
  await p.reload(); await p.waitForTimeout(3000);
  for (const id of ['sim3', 'sim4', 'sim5']){
    const n = await p.evaluate(id => document.getElementById(id).__aufgaben.length, id);
    const S = p.locator('#' + id);
    for (let t = 0; t < n; t++){
      for (let schritt = 0; schritt < 40; schritt++){
        const st = await p.evaluate(({ id, t }) => { const fig = document.getElementById(id), U = fig.__U, Z = U.zustand(), A = Z.aufgabe; if (Z.fertig || !A) return { fertig: true, nr: fig.__aufgaben.indexOf(A) }; const K = A.k[U.knoten()]; if (!K) return { fertig: true, nr: -2 };
          return { art: K.w ? 'w' : K.feld ? 'feld' : 'L', ok: K.w ? K.w.findIndex(o => !(typeof o[1] === 'string' && '!?'.includes(o[1][0]))) : -1, feld: K.feld ? (K.feld.soll || K.feld.beispiel) : null, L: K.L, falsch: (K.Lfalsch || []).map(x => x[0]) }; }, { id, t });
        if (st.fertig){ if (st.nr !== t) bef.push(`${id}: Aufgabe ${t + 1} nicht durchgespielt (Stand: Aufgabe ${st.nr + 1})`); break; }
        if (st.art === 'w') await S.locator('.uf-knopf').nth(st.ok).click();
        else if (st.art === 'feld'){ const ins = S.locator('.uf-feld input'); const k = await ins.count();
          for (let q = 0; q < k; q++){ const f = await ins.nth(q).getAttribute('data-f'); await ins.nth(q).fill(String(st.feld[f])); }
          await S.locator('.uf-pruefen').click(); }
        else {
          const alle = [...new Set([...(Array.isArray(st.L) ? st.L : []), ...st.falsch.flat()])], ein = new Set();
          for (const m of [st.L, ...st.falsch].filter(Array.isArray)){ if (m.length >= 2){ ein.add('{' + m.join(',') + '}'); ein.add(m.join(', ')); } if (m.length === 1){ ein.add('{' + m[0] + ',0}'); ein.add('{0, ' + m[0] + '}'); } }
          if (alle.length >= 2) ein.add('{' + alle.join(',') + '}');
          ein.add('{1,5}');
          for (const e of ein){ await S.locator('.uf-menge').fill(e); await S.locator('.uf-pruefen').click(); kommaN++;
            const [cls, txt, fertig] = await S.evaluate(f => [f.querySelector('.uf-rueck').className, f.querySelector('.uf-rueck').textContent, f.__U.zustand().fertig]);
            if (fertig || !/hinweis/.test(cls) || !/kein Komma/.test(txt)){ kommaF++; bef.push(`${id} Aufgabe ${t + 1}: Komma-Eingabe ${e} → ${cls}: ${txt.slice(0, 60)}`); }
            if (fertig) break; }
          if (!(await S.evaluate(f => f.__U.zustand().fertig))){ await S.locator('.uf-menge').fill('{' + st.L.join('; ') + '}'); await S.locator('.uf-pruefen').click(); }
        }
        await p.waitForTimeout(40);
      }
      const k = S.locator('.ls-weiter'); if (await k.count() && await k.isVisible()) await k.click();
      await p.waitForTimeout(60);
    }
  }
  console.log(`[OK?]   Komma in der Mengeneingabe: ${kommaN} Eingaben in Übungen und Umformern, davon gewertet oder fachlich beantwortet: ${kommaF}`);
  if (err.length) bef.push('JS-Fehler: ' + err[0]);
  await p.close();
}
{
  const p = await b.newPage({ viewport: { width: 360, height: 800 }, hasTouch: false });
  // Wurzelexponenten (die kleine Zahl im Wurzelhaken) sind im Formelsatz immer klein und zählen nicht zur Ziffernhöhe.
  await p.addInitScript(() => { window.wexp = g => { const e = g.parentNode; return !!e && e.getAttribute('data-mml-node') === 'mroot' && e.firstElementChild !== g; }; });
  await p.goto(URL); await p.waitForTimeout(3000);
  // 3 + 7 Ziffernhöhe im Umformer: jede Aufgabe Schritt für Schritt, nach jedem Schritt messen
  const ziffer = (wo) => p.evaluate(async (wo) => { await MathJax.startup.promise; await new Promise(r => setTimeout(r, 120)); let m = 1e9;
    document.querySelectorAll(wo).forEach(c => c.querySelectorAll('[data-mml-node="mn"]').forEach(g => { if (wexp(g)) return; const h = g.getBoundingClientRect().height; if (h > 0) m = Math.min(m, h); })); return m === 1e9 ? null : +m.toFixed(1); }, wo);
  for (const id of ['sim3', 'sim4', 'sim5']){
    const n = await p.evaluate(id => document.getElementById(id).__aufgaben.length, id);
    const S = p.locator('#' + id); let min = 99, wo = '';
    for (let t = 0; t < n; t++){
      for (let schritt = 0; schritt < 40; schritt++){
        const h = await ziffer(`#${id} .uf-verlauf, #${id} .uf-wahl, #${id} .leiste`); if (h != null && h < min){ min = h; wo = `Aufgabe ${t + 1}, Schritt ${schritt}`; }
        const st = await p.evaluate(({ id, t }) => { const fig = document.getElementById(id), U = fig.__U, Z = U.zustand(), A = Z.aufgabe; if (Z.fertig || !A) return { fertig: true, nr: fig.__aufgaben.indexOf(A) }; const K = A.k[U.knoten()]; if (!K) return { fertig: true, nr: -2 };
          return { art: K.w ? 'w' : K.feld ? 'feld' : 'L', ok: K.w ? K.w.findIndex(o => !(typeof o[1] === 'string' && '!?'.includes(o[1][0]))) : -1, feld: K.feld ? (K.feld.soll || K.feld.beispiel) : null, L: K.L }; }, { id, t });
        if (st.fertig){ if (st.nr !== t) bef.push(`${id}: Aufgabe ${t + 1} nicht durchgespielt (Stand: Aufgabe ${st.nr + 1})`); break; }
        if (st.art === 'w') await S.locator('.uf-knopf').nth(st.ok).click();
        else if (st.art === 'feld'){ const ins = S.locator('.uf-feld input'); const k = await ins.count();
          for (let q = 0; q < k; q++){ const f = await ins.nth(q).getAttribute('data-f'); await ins.nth(q).fill(String(st.feld[f])); }
          await S.locator('.uf-pruefen').click(); }
        else { await S.locator('.uf-menge').fill('{' + st.L.join('; ') + '}'); await S.locator('.uf-pruefen').click(); }
      }
      const breit = await S.evaluate(f => f.scrollWidth > f.clientWidth + 1 || document.documentElement.scrollWidth > innerWidth);
      if (breit) bef.push(`${id} Aufgabe ${t + 1}: bei 360 px läuft etwas aus dem Kasten`);
      const k = S.locator('.ls-weiter'); if (await k.count() && await k.isVisible()) await k.click();
      await p.waitForTimeout(80);
    }
    console.log(`[OK?]   ${id} bei 360 px: kleinste Ziffernhöhe ${min} px (${wo})`);
    if (min < 6.5) bef.push(`${id}: Ziffern im Umformer bei 360 px nur ${min} px hoch (${wo})`);
  }
  // 7 Ziffernhöhe in den Lösungen der Übungen (zwei falsche Versuche, dann Lösung aufklappen)
  { let min = 99, wo = '';
    const k = await p.evaluate(() => document.querySelectorAll('.uebung').length);
    for (let i = 0; i < k; i++) for (let w = 0; w < 25; w++){
      await p.evaluate((i) => { const box = document.querySelectorAll('.uebung')[i]; box.querySelector('.ue-neu').click();
        for (let v = 0; v < 2; v++){ box.querySelectorAll('.ue-eingabe input').forEach(x => { x.value = x.dataset.f === 'L' ? '{98765}' : '98765'; });
          box.querySelectorAll('.ue-eingabe select').forEach(x => { const A = box.__aufgabe; x.selectedIndex = 1; if (x.value === String(A[x.dataset.f])) x.selectedIndex = 2; });
          box.querySelector('.ue-pruefen').click(); }
        const d = box.querySelector('.ue-loes'); if (d) d.open = true; }, i);
      const hh = await p.evaluate(async (i) => { await new Promise(r => setTimeout(r, 30)); const box = document.querySelectorAll('.uebung')[i]; let m = 1e9; box.querySelectorAll('.ue-loes [data-mml-node="mn"], .ue-aufgabe [data-mml-node="mn"]').forEach(g => { if (wexp(g)) return; const h = g.getBoundingClientRect().height; if (h > 0) m = Math.min(m, h); }); return [m === 1e9 ? null : +m.toFixed(1), box.dataset.typ, !!box.querySelector('.ue-loes')]; }, i);
      if (!hh[2] && w === 0) bef.push(`Übung ${hh[1]}: Lösung liess sich nicht aufklappen`);
      if (hh[0] != null && hh[0] < min){ min = hh[0]; wo = hh[1]; }
    }
    console.log(`[OK?]   Übungen bei 360 px: kleinste Ziffernhöhe in Aufgabe und Lösung ${min} px (${wo})`);
    if (min < 6.5) bef.push(`Übung ${wo}: Ziffern bei 360 px nur ${min} px hoch`);
  }
  // 8 Regler: Bahnlänge und Höhe der Live-Zeile über alle Stufen
  for (const [id, sel] of [['sim1', '#s1-a'], ['sim2', '#s2-q']]){
    const r = await p.evaluate(([id, sel]) => { const e = document.querySelector(sel), fig = document.getElementById(id), B = new Set(), H = new Set();
      const ns = id === 'sim1' ? [2, 3, 4, 5] : [0];
      for (const n of ns){ if (id === 'sim1'){ const nr = document.querySelector('#s1-n'); nr.value = n; nr.dispatchEvent(new Event('input', { bubbles: true })); }
        for (let v = +e.min; v <= +e.max + 1e-9; v += +e.step || 1){ e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); B.add(Math.round(e.getBoundingClientRect().width)); H.add(Math.round(fig.querySelector('.sim-formel').getBoundingClientRect().height)); } }
      return [[...B], [...H]]; }, [id, sel]);
    console.log(`[OK?]   ${id} bei 360 px: Bahnlänge ${r[0].join('/')} px, Höhe der Live-Zeile ${r[1].join('/')} px über alle Stufen`);
    if (r[0].length > 1) bef.push(`${id}: Der Regler ändert beim Ziehen seine Länge (${r[0].join('/')} px)`);
    if (r[1].length > 1) bef.push(`${id}: Die Live-Zeile ändert beim Ziehen ihre Höhe (${r[1].join('/')} px)`);
  }
  await p.reload(); await p.waitForTimeout(3000);
  // 4 Regler mit echter Maus
  for (const [sel, name] of [['#s1-a', 'a'], ['#s1-n', 'n'], ['#s2-q', 'q']]){
    const el = p.locator(sel); await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await p.waitForTimeout(200);
    const box = await el.boundingBox(); const werte = new Set();
    for (let dx = 1; dx < box.width; dx += 1){ const bb = await el.boundingBox();
      await el.evaluate((e, links) => { e.value = links ? e.max : e.min; }, dx < box.width / 2);   // Knopf weg vom Ziel: Ein Klick auf den Knopf selbst verschiebt nichts
      await p.mouse.click(bb.x + dx, bb.y + bb.height / 2); werte.add(await el.inputValue()); }
    if (await el.isDisabled()) console.log('        (Regler ' + name + ' ist in dieser Aufgabe gesperrt)');
    const [mn, mx, st] = await el.evaluate(e => [+e.min, +e.max, +e.step || 1]); const stufen = Math.round((mx - mn) / st) + 1;
    console.log(`[OK?]   Regler ${name} bei 360 px: Bahn ${Math.round(box.width)} px, ${stufen} Stufen, mit Klicks erreicht: ${werte.size}`);
    if (werte.size < stufen && !(await p.locator(`.sl-schritt[data-ziel="${sel.slice(1)}"]`).count())) bef.push(`Regler ${name}: nur ${werte.size} von ${stufen} Stufen mit der Maus erreichbar`);
    const knoepfe = await p.locator(`.sl-schritt[data-ziel="${sel.slice(1)}"]`).count();
    if (stufen > box.width / 6 && knoepfe < 2) bef.push(`Regler ${name}: ${stufen} Stufen auf ${Math.round(box.width)} px und keine Knöpfe − / +`);
    if (knoepfe === 2){   // jede Stufe auch mit den Knöpfen: vom Minimum mit + bis zum Maximum und mit − zurück
      await el.evaluate(e => { e.value = e.min; e.dispatchEvent(new Event('input', { bubbles: true })); });
      const plus = p.locator(`.sl-schritt[data-ziel="${sel.slice(1)}"][data-d="1"]`), minus = p.locator(`.sl-schritt[data-ziel="${sel.slice(1)}"][data-d="-1"]`), ges = new Set([await el.inputValue()]);
      for (let k = 0; k < stufen - 1; k++){ await plus.click(); ges.add(await el.inputValue()); }
      const oben = await el.inputValue(); for (let k = 0; k < stufen - 1; k++) await minus.click();
      const gr = await plus.boundingBox();
      console.log(`[OK?]   Regler ${name}: Knöpfe − / + (${Math.round(gr.width)} × ${Math.round(gr.height)} px) erreichen ${ges.size} von ${stufen} Stufen, Ende ${oben}, zurück auf ${await el.inputValue()}`);
      if (ges.size < stufen || +oben !== mx || +(await el.inputValue()) !== mn) bef.push(`Regler ${name}: Knöpfe − / + erreichen nicht alle Stufen`);
      if (gr.width < 30 || gr.height < 30) bef.push(`Regler ${name}: Knöpfe − / + kleiner als 30 px`);
    }
  }
  // «zieh über den ganzen Bereich» mit Mausziehen (sim1 Aufgabe 1, sim2 Aufgabe 1); Seite neu, damit die Leisten am Anfang stehen
  await p.reload(); await p.waitForTimeout(3000);
  for (const [id, sel] of [['sim1', '#s1-a'], ['sim2', '#s2-q']]){
    const el = p.locator(sel); await el.evaluate(e => e.scrollIntoView({ block: 'center' })); await p.waitForTimeout(200); const box = await el.boundingBox();
    const y = box.y + box.height / 2, v = +(await el.inputValue()), [mn, mx] = await el.evaluate(e => [+e.min, +e.max]);
    const x0 = box.x + 8 + (box.width - 16) * (v - mn) / (mx - mn);
    await p.mouse.move(x0, y); await p.mouse.down(); await p.mouse.move(box.x + box.width + 5, y, { steps: 25 }); await p.mouse.move(box.x - 5, y, { steps: 40 }); await p.mouse.up();
    await p.waitForTimeout(400);
    const fertig = await p.evaluate(id => { const l = document.querySelector(`#${id} .leiste`); return l.classList.contains('ok') || /✓/.test(l.textContent); }, id);
    console.log(`[OK?]   ${id} Aufgabe 1 mit Mausziehen gelöst: ${fertig}`);
    if (!fertig) bef.push(`${id}: Aufgabe 1 («zieh über den ganzen Bereich») mit Mausziehen nicht gelöst`);
  }
  await p.close();
}
await b.close();
bef.forEach(x => console.log('[FEHLER]', x));
console.log(bef.length ? `${bef.length} Befund(e).` : 'SEITE BESTANDEN (kein rohes LaTeX, keine unsinnige Eingabe richtig, Komma nie gewertet, Ziffern lesbar, Regler erreichbar und ruhig)');
process.exit(bef.length ? 1 : 0);
