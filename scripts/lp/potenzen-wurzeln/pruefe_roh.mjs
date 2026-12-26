// Prüft, was pruef-formelsatz.mjs nicht sieht (Prüfung 25.12.2026, H1/H2/M9):
//   1. Roher Formelsatz: Jeder Text der Aufgabenleisten (alle Aufgaben aller fünf Leisten), der Umformer (jede
//      Zeile, jeder Knopf, jede Rückmeldung, soweit der Durchgang sie zeigt) und der elf Übungstypen (Aufgabe,
//      Rückmeldung zu jedem gezielten Fehler, Lösung) wird ohne MathJax gelesen. Nach dem Streichen aller
//      vollständigen \( … \) und \[ … \] darf kein Rückstrich übrig bleiben — sonst stünde er roh auf der Seite.
//   2. Unsinn-Eingaben (1/0, 0/0, -1/0, Text, leer, …) gelten in keinem Übungstyp als richtig.
//   3. Alle Reglerstellungen der Exponenten-Leiter (8 Aufgaben × 17 × 6) und der Faktor-Kette werden als JSON
//      ausgegeben (Datei im zweiten Argument) — die Gegenrechnung macht pruefe_leiter.py in python3.
//
//   node scripts/lp/potenzen-wurzeln/pruefe_roh.mjs [Würfe je Typ = 400] [Ausgabe.json]
// Braucht den Vorschau-Server auf Port 8952. Exit 1 bei Fehlern.
import fs from 'node:fs';
import { chromium } from 'playwright';
const N = +(process.argv[2] || 400), AUS = process.argv[3];
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
const jsFehler = []; p.on('pageerror', e => jsFehler.push(String(e)));
await p.route('**/vendor/mathjax/**', r => r.abort());
await p.goto('http://localhost:8952/leitprogramme/potenzen-wurzeln.html');
await p.waitForTimeout(600);

const erg = await p.evaluate((N) => {
  const meld = [], zahl = { leisten: 0, texte: 0, unsinn: 0 };
  // Text eines Elements ohne vollständige Formeln; was an Rückstrichen bleibt, stünde roh da.
  function rest(s){ return s.replace(/\\\((?:(?!\\\(|\\\)|\\\[|\\\])[\s\S])*?\\\)/g, '').replace(/\\\[(?:(?!\\\(|\\\)|\\\[|\\\])[\s\S])*?\\\]/g, ''); }
  function pruef(wo, el){
    if (!el) return; const t = el.textContent || ''; zahl.texte++;
    const r = rest(t);
    if (/\\/.test(r) || /\$/.test(r)) meld.push(wo + ': roher Formelsatz in «' + t.slice(0, 160) + '»');
  }
  // 1a. Leisten
  const leiter = [], kette = [];
  document.querySelectorAll('.leiste').forEach((L) => {
    const fig = L.closest('figure'), id = fig.id, bt = L.querySelector('.ls-weiter');
    const n = +(L.querySelector('.ls-nr').textContent.split('/')[1]);
    for (let i = 0; i < n; i++){
      zahl.leisten++;
      pruef(id + ' Aufgabe ' + (i + 1), L.querySelector('.ls-text'));
      pruef(id + ' Formelkasten', fig.querySelector('[data-rolle="formel"]'));
      if (id === 'sim3' || id === 'sim2' || id === 'sim1'){
        const regler = [...fig.querySelectorAll('input[type=range]')];
        const [A, B] = regler, sa = +A.step || 1, sb = +B.step || 1;
        for (let a = +A.min; a <= +A.max + 1e-9; a = Math.round((a + sa) * 10) / 10) for (let c = +B.min; c <= +B.max + 1e-9; c += sb){
          A.value = String(a); A.dispatchEvent(new Event('input', { bubbles: true }));
          B.value = String(c); B.dispatchEvent(new Event('input', { bubbles: true }));
          const fk = fig.querySelector('[data-rolle="formel"]');
          pruef(id + ' Formelkasten', fk);
          const svgT = [...fig.querySelectorAll('svg text')].map(t => t.textContent);
          if (svgT.some(t => /[\\^<>]|sup/.test(t))) meld.push(id + ': rohe Zeichen im Bild: ' + svgT.join(' | '));
          if (id === 'sim3') leiter.push({ aufgabe: i + 1, m: a, n: c, formel: fk.firstChild ? fk.innerHTML.replace(/<span class="sim-notiz">[\s\S]*$/, '') : '', bild: fig.querySelector('.el-wert') ? fig.querySelector('.el-wert').textContent : null });
          if (id === 'sim2') kette.push({ aufgabe: i + 1, x: a, n: c, formel: fk.innerHTML.replace(/<span class="sim-notiz">[\s\S]*$/, ''), ok: (L.querySelector('.ls-ok').textContent || '').includes('✓') });
        }
        regler.forEach(r => { r.value = r.defaultValue; }); A.dispatchEvent(new Event('input', { bubbles: true }));
      }
      bt.click();
    }
    pruef(id + ' Schluss', L.querySelector('.ls-text'));
  });
  // 1b. Umformer: jeden Knopf jedes sichtbaren Schritts einmal drücken und alles lesen, dann den ersten nehmen,
  //     der weiterführt (die Zeile wächst); so wird jeder Weg der Aufgabe einmal begangen, soweit er offen liegt.
  document.querySelectorAll('figure.umformer').forEach((fig) => {
    const L = fig.querySelector('.leiste'), n = +(L.querySelector('.ls-nr').textContent.split('/')[1]);
    L.querySelector('.ls-weiter').click();   // nach 1b.-Durchgang oben steht die Leiste am Schluss: zurück zu Aufgabe 1
    for (let i = 0; i < n; i++){
      for (let schritt = 0; schritt < 12; schritt++){
        pruef(fig.id + ' Verlauf', fig.querySelector('.uf-verlauf'));
        const kn = [...fig.querySelectorAll('.uf-knopf')]; if (!kn.length) break;
        const vor = fig.querySelector('.uf-verlauf').textContent.length; let weiter = false;
        for (let k = 0; k < kn.length; k++){
          const jetzt = [...fig.querySelectorAll('.uf-knopf')]; if (!jetzt[k]) break;
          pruef(fig.id + ' Knopf', jetzt[k]); jetzt[k].click();
          pruef(fig.id + ' Rückmeldung', fig.querySelector('.uf-rueck'));
          if (fig.querySelector('.uf-verlauf').textContent.length !== vor){ weiter = true; break; }
        }
        if (!weiter) break;
      }
      pruef(fig.id + ' Ende', fig);
      L.querySelector('.ls-weiter').click();
    }
  });
  // 1c./2. Übungen
  const UNSINN = ['1/0', '0/0', '-1/0', '1/0.0', 'abc', '1/', '/2', '--3', '1e400', 'Infinity', 'NaN', ' '];
  const proTyp = {};
  document.querySelectorAll('.uebung').forEach((box) => {
    const typ = box.dataset.typ, texte = new Set(); let folge = 0, vorher = [];
    const setz = (e) => { box.querySelectorAll('.ue-eingabe input').forEach(i => { i.value = e[i.dataset.f] !== undefined ? e[i.dataset.f] : ''; }); box.querySelector('.ue-pruefen').click(); };
    // Jede neue Aufgabe zählt für die Serie: keine der letzten vier darf wiederkommen.
    const neu = () => { box.querySelector('.ue-neu').click(); const t = box.querySelector('.ue-aufgabe').textContent;
      if (vorher.includes(t)) folge++; vorher.push(t); if (vorher.length > 4) vorher.shift(); };
    for (let w = 0; w < N; w++){
      neu();
      const A = box.__aufgabe, T = box.__typ, txt = box.querySelector('.ue-aufgabe').textContent;
      texte.add(txt);
      pruef(typ + ' Aufgabe', box.querySelector('.ue-aufgabe'));
      pruef(typ + ' Eingabezeile', box.querySelector('.ue-eingabe'));
      const fe = T.fehler ? T.fehler(A) : [];
      fe.forEach((f) => { setz(f[0]); pruef(typ + ' Rückmeldung', box.querySelector('.ue-rueck')); });
      setz(Object.fromEntries(T.felder.map(f => [f, '987654'])));     // allgemeine Rückmeldung, ab dem 2. Versuch mit Lösung
      setz(Object.fromEntries(T.felder.map(f => [f, '987653'])));
      pruef(typ + ' Rückmeldung mit Lösung', box.querySelector('.ue-rueck'));
      if (w < 40) UNSINN.forEach((u) => {
        neu(); zahl.unsinn++;
        setz(Object.fromEntries(box.__typ.felder.map(f => [f, u])));
        if (box.querySelector('.ue-rueck').classList.contains('richtig')) meld.push(typ + ': Eingabe «' + u + '» gilt als richtig bei «' + box.querySelector('.ue-aufgabe').textContent + '»');
      });
    }
    if (folge) meld.push(typ + ': ' + folge + '-mal eine der letzten vier Aufgaben wiederholt');
    proTyp[typ] = texte.size;
  });
  return { meld, zahl, proTyp, leiter, kette };
}, N);

if (AUS) fs.writeFileSync(AUS, JSON.stringify({ leiter: erg.leiter, kette: erg.kette }));
console.log('Leistenaufgaben gelesen: ' + erg.zahl.leisten + ' · Texte geprüft: ' + erg.zahl.texte + ' · Unsinn-Eingaben: ' + erg.zahl.unsinn);
console.log('Verschiedene Aufgaben je Typ (' + N + ' Würfe): ' + Object.entries(erg.proTyp).map(([k, v]) => k + ' ' + v).join(' · '));
console.log('Reglerstellungen: Leiter ' + erg.leiter.length + ', Kette ' + erg.kette.length);
const alle = erg.meld.concat(jsFehler.map(f => 'JS-Fehler: ' + f));
[...new Set(alle)].slice(0, 40).forEach(m => console.log('  ✗ ' + m));
console.log(alle.length ? 'ROHER FORMELSATZ ODER UNSINN-EINGABE: ' + alle.length + ' Meldungen' : 'KEIN ROHER FORMELSATZ, KEINE UNSINN-EINGABE RICHTIG');
await b.close();
process.exit(alle.length ? 1 : 0);
