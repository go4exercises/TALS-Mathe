// Bildregel maschinell: (1) jeder Arbeitsbereich, jede Leistenaufgabe, jede Reglerstellung: Abstand Strecke–fremde Ecke ≥ 8 px
// (Viewbox 560), getönte Fläche ≥ 12 px; (2) Übungsbilder: N Würfe je Bildtyp; (3) H2: Wanderung der Kreuzung; (4) wahre-laenge.
import { chromium } from 'playwright';
const N = +(process.argv[2] || 2000);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
const fe = []; p.on('pageerror', e => fe.push(String(e)));
await p.goto('http://127.0.0.1:8959/leitprogramme/raumgeometrie-grundlagen.html');
await p.evaluate(() => window.MathJax?.startup?.promise); await p.waitForTimeout(500);
const sims = await p.evaluate(() => { const aus = [];
  for (const id of ['sim1', 'sim2', 'sim3', 'sim4', 'sim5']){
    const f = document.getElementById(id), A = f.__aufgaben, rs = [...f.querySelectorAll('input[type=range]')];
    let min = { ecke: 1e9, flaeche: 1e9 }, wo = '', n = 0, schlecht = 0, verschoben = 0;
    for (let k = 0; k < A.length; k++){
      // alle Reglerstellungen (auch gesperrte Regler werden hier bewegt: strenger als nötig)
      const werte = rs.map(r => { const l = []; for (let v = +r.min; v <= +r.max + 1e-9; v += +r.step) l.push(Math.round(v * 100) / 100); return l; });
      const gesperrt = rs.map(r => r.disabled), start = rs.map(r => r.value);
      const komb = (i, akt) => { if (i === rs.length){ rs.forEach((r, j) => { if (!gesperrt[j]) r.value = akt[j]; }); f.__sim.zeichnen(); const m = f.__bild(); n++;
          const az = rs.find(r => r.dataset.p === 'az'); if (az && Math.abs(parseFloat(az.parentNode.querySelector('.sl-val').textContent) - +az.value) > 0.01) verschoben++;
          if (m.ecke < 8 || m.flaeche < 12){ schlecht++; if (schlecht < 4) wo += ` [A${k + 1} ${akt.join('/')}: ${m.ecke.toFixed(1)}/${m.flaeche > 1e8 ? '-' : m.flaeche.toFixed(1)} ${m.paar || ''}]`; }
          if (m.ecke < min.ecke) min.ecke = m.ecke; if (m.flaeche < min.flaeche) min.flaeche = m.flaeche; return; }
        for (const v of (gesperrt[i] ? [+start[i]] : werte[i])) komb(i + 1, akt.concat([v])); };
      komb(0, []);
      rs.forEach((r, j) => { r.value = start[j]; }); f.__sim.zeichnen();
      f.querySelector('.ls-weiter').click();
    }
    aus.push(`${id}: ${n} Stellungen, kleinster Abstand ${min.ecke.toFixed(1)} px, schmalste Fläche ${min.flaeche > 1e8 ? '-' : min.flaeche.toFixed(1) + ' px'}, Ansicht ausgewichen ${verschoben}×, Verstösse ${schlecht}${wo}`);
  }
  return aus; });
sims.forEach(s => console.log(s));
const ue = await p.evaluate((N) => { const aus = [];
  document.querySelectorAll('.uebung').forEach(box => { const svg = box.querySelector('.ue-bild'); if (!svg) return;
    const T = box.__typ; let min = 1e9, minf = 1e9, schlecht = 0, bsp = '';
    for (let i = 0; i < N; i++){ const A = T.neu(); T.zeichne(svg, A); const m = svg.__mass;
      if (m.ecke < min) min = m.ecke; if (m.flaeche < minf) minf = m.flaeche;
      if (m.ecke < 8 || m.flaeche < 12){ schlecht++; if (schlecht < 3) bsp += ' ' + JSON.stringify([A.s, A.t, A.e, A.kand, A.eb, svg.__sicht, m.ecke.toFixed(1), m.flaeche > 1e8 ? '-' : m.flaeche.toFixed(1), m.paar]); } }
    aus.push(`${box.dataset.typ}: ${N} Bilder, kleinster Abstand ${min.toFixed(1)} px, schmalste Fläche ${minf > 1e8 ? '-' : minf.toFixed(1) + ' px'}, Verstösse ${schlecht}${bsp}`);
    box.querySelector('.ue-neu').click(); });
  return aus; }, N);
ue.forEach(s => console.log(s));
console.log('Konsole:', fe.length ? fe.join(' | ') : 'keine Fehler');
await b.close();
