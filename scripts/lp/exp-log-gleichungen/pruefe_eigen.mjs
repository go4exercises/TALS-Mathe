// Eigene Prüfungen, die die allgemeinen Werkzeuge nicht machen (Auftrag §6, Nachtrag):
//   A  Rohes LaTeX: Der GESETZTE Text jeder Umformer-Zeichenkette (Aufgabe, Zeile, Frage, Knopf, Rückmeldung, Probe)
//      und jeder Übung (Aufgabe, Eingabezeile, Rückmeldung falsch mit Lösung, Rückmeldung richtig; viele Würfe) enthält
//      keinen Rückstrich, kein «\(» und keinen MathJax-Fehler. Braucht MathJax, also die Seite über http.
//   B  Unsinnige Eingaben: «1/0», «0/0», leer, Text gelten in keiner Übung und keinem Umformerfeld als richtig.
//   C  Serie: «Neue Zahlen» stellt in fünf aufeinanderfolgenden Würfen keine Aufgabe doppelt.
//   D  Umformer bei 360 px: Höhe der gesetzten Formeln (Ziffer in der Gleichungszeile) mindestens 9 px, nichts läuft über.
//
//   node scripts/lp/exp-log-gleichungen/pruefe_eigen.mjs http://localhost:8956 [Würfe je Typ = 40]
import { chromium } from 'playwright';
const BASIS = process.argv[2] || 'http://localhost:8956';
const N = +(process.argv[3] || 40);
const URL_ = BASIS + '/leitprogramme/exp-log-gleichungen.html';
const b = await chromium.launch();
let probleme = 0;
const melde = t => { probleme++; console.log('[FEHLER] ' + t); };

// ---------- A: rohes LaTeX
{
  const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  const fehler = []; p.on('pageerror', e => fehler.push(String(e)));
  await p.goto(URL_); await p.waitForFunction(() => window.MathJax && MathJax.typesetPromise);
  await p.evaluate(() => MathJax.startup.promise);
  const umf = await p.evaluate(async () => {
    const teile = [];
    const T = t => teile.push('\\(' + t + '\\)'), H = t => teile.push(String(t));
    document.querySelectorAll('figure.umformer').forEach(fig => (fig.__aufgaben || []).forEach(A => {
      H(A.text);
      for (const id in A.k){
        const K = A.k[id];
        ['z', 'probe', 'fertig', 'vor'].forEach(k => { if (typeof K[k] === 'string') T(K[k]); });
        if (K.frage) H(K.frage);
        (K.w || []).forEach(o => { H(o[0]); if (typeof o[1] === 'string' && /^[!?]/.test(o[1])) H(o[1].slice(1)); if (o[2]) T(o[2]); if (o[3]) H(o[3]); });
        if (K.feld){ const F = K.feld; H(F.muster.replace(/\{[a-z]\w*\}/g, '□')); ['richtig', 'tipp'].forEach(k => { if (F[k]) H(F[k]); }); if (F.op) T(F.op); (F.fehler || []).forEach(f => H(f[1])); }
        (K.Lfalsch || []).forEach(f => H(f[1]));
      }
    }));
    const d = document.createElement('div'); document.body.appendChild(d);
    const schlecht = [];
    for (let i = 0; i < teile.length; i += 40){
      d.innerHTML = teile.slice(i, i + 40).map(t => '<p>' + t + '</p>').join('');
      await MathJax.typesetPromise([d]);
      [...d.children].forEach((e, j) => { if (/\\/.test(e.innerText) || e.querySelector('mjx-merror, [data-mjx-error]')) schlecht.push(teile[i + j].slice(0, 120) + ' → ' + e.innerText.slice(0, 120)); });
    }
    d.remove();
    return { n: teile.length, schlecht };
  });
  umf.schlecht.forEach(t => melde('Umformer, rohes LaTeX: ' + t));
  console.log('A  Umformer: ' + umf.n + ' Zeichenketten gesetzt, ' + umf.schlecht.length + ' mit Rückstrich oder Satzfehler');

  const ueb = await p.evaluate(async (N) => {
    const schlecht = [], zahl = {};
    const roh = e => /\\/.test(e.innerText) || !!e.querySelector('mjx-merror, [data-mjx-error]');
    for (const box of document.querySelectorAll('.uebung[data-typ]')){
      const typ = box.dataset.typ; let n = 0;
      const fuelle = soll => {
        box.querySelectorAll('.ue-eingabe input, .ue-eingabe select').forEach(i => { i.value = soll[i.dataset.f] !== undefined ? soll[i.dataset.f] : ''; });
      };
      for (let i = 0; i < N; i++){
        box.querySelector('.ue-neu').click();
        const T = box.__typ, A = box.__aufgabe;
        await MathJax.typesetPromise([box]);
        if (roh(box.querySelector('.ue-aufgabe')) || roh(box.querySelector('.ue-eingabe'))) schlecht.push(typ + ' Aufgabe: ' + box.innerText.slice(0, 160));
        // alle gezielten Fehler durchspielen, dann die Lösung aufklappen
        const proben = T.fehler ? T.fehler(A) : [];
        for (const pr of proben.slice(0, 6)){
          fuelle(pr[0]); box.querySelector('.ue-pruefen').click();
          await MathJax.typesetPromise([box]);
          const r = box.querySelector('.ue-rueck'); r.querySelectorAll('details').forEach(d => d.open = true);
          if (roh(r)) schlecht.push(typ + ' Rückmeldung: ' + r.innerText.slice(0, 200));
          n++;
        }
        fuelle(T.eingabe(A)); box.querySelector('.ue-pruefen').click();
        await MathJax.typesetPromise([box]);
        const r = box.querySelector('.ue-rueck');
        if (!/richtig/.test(r.className)) schlecht.push(typ + ' Solleingabe nicht richtig: ' + r.innerText.slice(0, 120));
        if (roh(r)) schlecht.push(typ + ' Rückmeldung richtig: ' + r.innerText.slice(0, 200));
        n++;
      }
      zahl[typ] = n;
    }
    return { schlecht, zahl };
  }, N);
  ueb.schlecht.slice(0, 20).forEach(t => melde('Übung, rohes LaTeX: ' + t));
  if (ueb.schlecht.length > 20) probleme += ueb.schlecht.length - 20;
  console.log('A  Übungen: ' + Object.entries(ueb.zahl).map(([k, v]) => k + ' ' + v).join(', ') + ' gesetzte Zustände, ' + ueb.schlecht.length + ' mit Rückstrich oder Satzfehler');
  // statischer Seitentext (ohne Skripte): kein Rückstrich im gesetzten Text
  const stat = await p.evaluate(async () => {
    document.querySelectorAll('details').forEach(d => d.open = true);
    await MathJax.typesetPromise();
    return [...document.querySelectorAll('main p, main li, main td, main th, main summary, main figcaption, main h2, main h3, main span.txt')]
      .filter(e => /\\/.test(e.innerText) || e.querySelector('mjx-merror, [data-mjx-error]')).map(e => e.innerText.slice(0, 140));
  });
  stat.forEach(t => melde('Seitentext, rohes LaTeX: ' + t));
  console.log('A  Seitentext (alles aufgeklappt): ' + stat.length + ' Stellen mit Rückstrich oder Satzfehler');
  if (fehler.length) melde('JS-Fehler: ' + fehler.join(' | '));
  await p.close();
}

// ---------- B, C: unsinnige Eingaben, Serie (ohne MathJax, schnell)
{
  const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  await p.route('**/vendor/mathjax/**', r => r.abort());
  await p.goto(URL_); await p.waitForTimeout(400);
  const erg = await p.evaluate(() => {
    const UNSINN = ['1/0', '0/0', '', 'abc', '{1/0}', '{0/0}', '-', '1/', '{;}', 'NaN', 'Infinity', '1e999'];
    const schlecht = [], dubl = [], ungenau = [], kommaF = [];
    let n = 0, wuerfe = 0, exakt = 0, kommaN = 0;
    document.querySelectorAll('.uebung[data-typ]').forEach(box => {
      const typ = box.dataset.typ, S = window.__lpSperre;
      const letzte = [];
      for (let i = 0; i < 400; i++){
        box.querySelector('.ue-neu').click(); wuerfe++;
        const T = box.__typ, A = box.__aufgabe, soll = T.eingabe(A);
        const kenn = S.kennung(T, A);
        if (letzte.includes(kenn)) dubl.push(typ + ': ' + kenn);
        letzte.push(kenn); if (letzte.length > 4) letzte.shift();
        // E  exakte Sollwerte: Jede Lösung muss die Gleichung auf Rechengenauigkeit erfüllen — ein gerundeter Sollwert
        //    (0.333 statt 1/3) fällt hier auf. Näherungsaufgaben (auf drei Dezimalen verlangt) sind ausgenommen.
        if (A.gl && Array.isArray(A.L) && A.L.length && !['log-naeherung', 'zwei-basen'].includes(typ)){
          const f = S.f(A.gl);
          if (f) for (const v of A.L){
            const x = typeof v === "object" ? v.n / v.d : v, h = 1e-4, w = f(x), steig = Math.abs((f(x + h) - f(x - h)) / (2 * h)) || 1;
            exakt++;
            if (!(Math.abs(w) / steig < 1e-9)) ungenau.push(typ + ': ' + A.gl + ' mit Sollwert ' + x + ' (Abstand zur Lösung ' + (Math.abs(w) / steig).toExponential(1) + ')');
            // gerundete Dezimalzahl an Stelle eines nicht abbrechenden Bruchs darf nicht richtig sein
            if (typeof v === 'object' && A.L.length === 1 && Math.abs(x * 1000 - Math.round(x * 1000)) > 1e-6){
              const inp = box.querySelector('.ue-eingabe input'); inp.value = '{' + (Math.round(x * 1000) / 1000) + '}';
              box.querySelector('.ue-pruefen').click();
              if (/richtig/.test(box.querySelector('.ue-rueck').className)){ ungenau.push(typ + ': gerundet ' + inp.value + ' gilt als richtig bei ' + A.gl); box.querySelector('.ue-neu').click(); continue; }
            }
          }
        }
        // F  Komma in der Mengeneingabe: weder richtig noch falsch, sondern Hinweis
        if (i < 30 && soll.L !== undefined){
          for (const u of ['{1,2}', '{3,0}', '{1, 2}', soll.L.replace(/;/g, ',').replace(/\./g, ',')].filter(u => /,/.test(u))){
            box.querySelectorAll('.ue-eingabe select').forEach(s => { s.value = soll[s.dataset.f]; });
            box.querySelectorAll('.ue-eingabe input').forEach(f => { f.value = f.dataset.f === 'L' ? u : soll[f.dataset.f]; });
            box.querySelector('.ue-pruefen').click(); kommaN++;
            const kl = box.querySelector('.ue-rueck').className;
            if (!/hinweis/.test(kl)){ kommaF.push(typ + ': «' + u + '» → ' + kl); if (/richtig/.test(kl)){ box.querySelector('.ue-neu').click(); break; } }
          }
        }
        if (i >= 60) continue;
        const felder = [...box.querySelectorAll('.ue-eingabe input')];
        if (!felder.length) continue;   // reine Auswahlübung: kein Textfeld
        for (const u of UNSINN){
          // (1) alle Textfelder Unsinn, Auswahlfelder richtig; (2) je ein Textfeld Unsinn, die übrigen richtig
          const faelle = [felder.map(() => u)].concat(felder.length > 1 ? felder.map((f, j) => felder.map((g, k) => k === j ? u : soll[g.dataset.f])) : []);
          for (const fall of faelle){
            box.querySelectorAll('.ue-eingabe select').forEach(s => { s.value = soll[s.dataset.f]; });
            felder.forEach((f, k) => { f.value = fall[k]; });
            box.querySelector('.ue-pruefen').click(); n++;
            if (/richtig/.test(box.querySelector('.ue-rueck').className)){ schlecht.push(typ + ' nimmt «' + fall.join('», «') + '» als richtig (' + (A.gl || A.text).slice(0, 60) + ')'); box.querySelector('.ue-neu').click(); break; }
          }
        }
      }
    });
    return { schlecht, dubl, n, wuerfe, ungenau, exakt, kommaF, kommaN };
  });
  erg.schlecht.slice(0, 15).forEach(melde); if (erg.schlecht.length > 15) probleme += erg.schlecht.length - 15;
  console.log('B  Übungen: ' + erg.n + ' unsinnige Eingaben (1/0, 0/0, leer, Text …), ' + erg.schlecht.length + ' als richtig gewertet');
  erg.dubl.slice(0, 10).forEach(t => melde('Dublette in einer Serie: ' + t)); if (erg.dubl.length > 10) probleme += erg.dubl.length - 10;
  erg.ungenau.slice(0, 10).forEach(melde); if (erg.ungenau.length > 10) probleme += erg.ungenau.length - 10;
  console.log('E  Exakte Sollwerte: ' + erg.exakt + ' Lösungen in die Gleichung eingesetzt, ' + erg.ungenau.length + ' ungenau oder gerundet angenommen');
  erg.kommaF.slice(0, 10).forEach(t => melde('Komma in der Menge: ' + t)); if (erg.kommaF.length > 10) probleme += erg.kommaF.length - 10;
  console.log('F  Komma in der Mengeneingabe (Übungen): ' + erg.kommaN + ' Eingaben, ' + erg.kommaF.length + ' nicht als Hinweis behandelt');
  console.log('C  Serie: ' + erg.wuerfe + ' Würfe, ' + erg.dubl.length + ' Dubletten innerhalb von fünf aufeinanderfolgenden Aufgaben');

  // Umformer mit echten Eingaben: den Sollweg gehen (erste Wahl, die weiterführt), an jedem Feld zuerst Unsinn eingeben
  const umf = await p.evaluate(() => {
    const UNSINN = ['1/0', '0/0', '', 'abc', '{1/0}', '{0/0}', 'x=1/0', '{1,2}', '{3,0}'];
    const schlecht = []; let n = 0, felder = 0;
    document.querySelectorAll('figure.umformer').forEach(fig => {
      const U = fig.__U;
      fig.__aufgaben.forEach((A, ai) => {
        U.laden(A);
        for (let schritt = 0; schritt < 40 && !U.zustand().fertig; schritt++){
          const id = U.knoten(), K = A.k[id];
          if (K.w){
            const j = K.w.findIndex(o => !(typeof o[1] === 'string' && /^[!?]/.test(o[1])));
            fig.querySelectorAll('.uf-wahl .uf-knopf')[j].click();
          } else {
            const ins = [...fig.querySelectorAll('.uf-wahl input')]; felder++;
            for (const u of UNSINN){
              ins.forEach(i => { i.value = u; }); fig.querySelector('.uf-pruefen').click(); n++;
              if (U.knoten() !== id || U.zustand().fertig){ schlecht.push(fig.id + '/' + (ai + 1) + '/' + id + ' nimmt «' + u + '»'); break; }
            }
            if (U.knoten() !== id || U.zustand().fertig) continue;
            if (K.feld){ const so = K.feld.soll || K.feld.beispiel; if (!so){ schlecht.push(fig.id + '/' + (ai + 1) + '/' + id + ': Feld ohne soll/beispiel'); break; } ins.forEach(i => { i.value = String(so[i.dataset.f]); }); }
            else ins[0].value = K.L === 'R' ? 'R' : '{' + K.L.join('; ') + '}';
            fig.querySelector('.uf-pruefen').click();
            if (U.knoten() === id && !U.zustand().fertig){ schlecht.push(fig.id + '/' + (ai + 1) + '/' + id + ': Solleingabe nicht angenommen'); break; }
          }
        }
        if (!U.zustand().fertig) schlecht.push(fig.id + '/' + (ai + 1) + ': Sollweg endet nicht');
      });
      U.leeren();
    });
    return { schlecht, n, felder };
  });
  umf.schlecht.forEach(melde);
  console.log('B  Umformer: ' + umf.felder + ' Felder auf dem Sollweg, ' + umf.n + ' unsinnige Eingaben, ' + umf.schlecht.length + ' Befunde');
  await p.close();
}

// ---------- D: Umformer bei 360 px
{
  const p = await b.newPage({ viewport: { width: 360, height: 800 } });
  await p.goto(URL_); await p.waitForFunction(() => window.MathJax && MathJax.typesetPromise);
  await p.evaluate(() => MathJax.startup.promise);
  const erg = await p.evaluate(async () => {
    const aus = [];
    for (const fig of document.querySelectorAll('figure.umformer')){
      const U = fig.__U;
      for (let ai = 0; ai < fig.__aufgaben.length; ai++){
        const A = fig.__aufgaben[ai];
        U.laden(A);
        let minH = 1e9, ueber = 0, zeilen = 0;
        for (let schritt = 0; schritt < 40 && !U.zustand().fertig; schritt++){
          const id = U.knoten(), K = A.k[id];
          if (K.w){ const j = K.w.findIndex(o => !(typeof o[1] === 'string' && /^[!?]/.test(o[1]))); fig.querySelectorAll('.uf-wahl .uf-knopf')[j].click(); }
          else {
            const ins = [...fig.querySelectorAll('.uf-wahl input')];
            if (K.feld) ins.forEach(i => { i.value = String((K.feld.soll || K.feld.beispiel)[i.dataset.f]); }); else ins[0].value = K.L === 'R' ? 'R' : '{' + K.L.join('; ') + '}';
            fig.querySelector('.uf-pruefen').click();
          }
          await MathJax.typesetPromise([fig]);
          const fr = fig.getBoundingClientRect();
          fig.querySelectorAll('.uf-zeile .uf-gl mjx-container').forEach(c => {
            zeilen++;
            // Zeichenhöhe: Höhe der gesetzten Formel geteilt durch ihre Höhe in ex wäre ungenau — gemessen wird die Schriftgrösse
            const fs = parseFloat(getComputedStyle(c).fontSize);
            // SVG-Ausgabe skaliert über die Breite des Kastens: tatsächliche Höhe einer Ziffer aus dem svg (1 ex = halbe Schriftgrösse, Skalierung über width)
            const svg = c.querySelector('svg'); let h = fs;
            if (svg){ const vb = svg.viewBox.baseVal, r = svg.getBoundingClientRect(); h = r.width / vb.width * 1000 * 0.666; }   // Ziffernhöhe ≈ 0.666 em, 1 em = 1000 Einheiten
            minH = Math.min(minH, h);
            const r = c.getBoundingClientRect(); if (r.right > fr.right + 1 || r.left < fr.left - 1) ueber++;
          });
          fig.querySelectorAll('.uf-wahl, .uf-frage, .uf-rueck').forEach(e => { if (e.scrollWidth > e.clientWidth + 1) ueber++; });
        }
        aus.push({ wo: fig.id + '/' + (ai + 1), minH: Math.round(minH * 10) / 10, ueber, zeilen, fertig: U.zustand().fertig });
      }
      U.leeren();
    }
    return { aus, scroll: document.documentElement.scrollWidth };
  });
  const klein = erg.aus.filter(a => a.minH < 9), ueber = erg.aus.filter(a => a.ueber), offen = erg.aus.filter(a => !a.fertig);
  klein.forEach(a => melde('Umformer ' + a.wo + ' bei 360 px: Ziffernhöhe ' + a.minH + ' px'));
  ueber.forEach(a => melde('Umformer ' + a.wo + ' bei 360 px: ' + a.ueber + ' Teile laufen über'));
  offen.forEach(a => melde('Umformer ' + a.wo + ': Sollweg endet nicht'));
  if (erg.scroll > 360) melde('Seite bei 360 px ' + erg.scroll + ' px breit');
  console.log('D  Umformer bei 360 px: ' + erg.aus.length + ' Aufgaben, kleinste Ziffernhöhe ' + Math.min(...erg.aus.map(a => a.minH)) + ' px (bei ' + erg.aus.sort((x, y) => x.minH - y.minH)[0].wo
    + '), ' + ueber.length + ' mit Überlauf, Seitenbreite ' + erg.scroll + ' px');
  await p.close();
}
await b.close();
console.log(probleme ? '\n' + probleme + ' Problem(e).' : '\nEIGENE PRÜFUNGEN BESTANDEN');
process.exit(probleme ? 1 : 0);
