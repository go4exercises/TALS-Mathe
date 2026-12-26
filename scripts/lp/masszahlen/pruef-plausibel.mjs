// Gegenprobe zur Übung «Kann das stimmen?» (Prüfung H1, 25.12.2026): 100 000 Würfe.
// Sind kleinster Wert, grösster Wert und Anzahl n gegeben (R = Spannweite), dann gilt für jede Stichprobe
//   min + R/n ≤ Mittelwert ≤ max − R/n        (mindestens ein Wert an jedem Ende)
//   min ≤ Median ≤ max
//   R/√(2(n − 1)) ≤ s ≤ R·√(n/(4(n − 1)))     (unten: zwei Werte an den Enden, alle anderen in der Mitte;
//                                              oben: je die Hälfte an einem Ende)
// «kann stimmen» muss innerhalb dieser Grenzen liegen, «kann nicht stimmen» ausserhalb.
//   node scripts/lp/masszahlen/pruef-plausibel.mjs http://127.0.0.1:<port> [würfe]
import { chromium } from 'playwright';
const basis = process.argv[2] || 'http://127.0.0.1:8950', N = +(process.argv[3] || 100000);
const b = await chromium.launch(), p = await b.newPage();
await p.goto(basis + '/leitprogramme/masszahlen.html'); await p.waitForFunction(() => window.__lpTypen);
const r = await p.evaluate(N => {
  const T = window.__lpTypen.plausibel, z = {}, fehler = [];
  for (let i = 0; i < N; i++) {
    const A = T.neu(), R = A.max - A.min, n = A.n, w = A.wert;
    let moeglich;
    if (A.name === 'Mittelwert') moeglich = w >= A.min + R / n && w <= A.max - R / n;
    else if (A.name === 'Median') moeglich = w >= A.min && w <= A.max;
    else moeglich = w >= R / Math.sqrt(2 * (n - 1)) && w <= R * Math.sqrt(n / (4 * (n - 1)));
    const k = A.art + (moeglich ? ' möglich' : ' unmöglich'); z[k] = (z[k] || 0) + 1;
    if (moeglich !== (A.a === 'kann stimmen') && fehler.length < 5) fehler.push(A.text + ' → ' + A.a);
    if (/nicht prüfen/.test(A.grund) && fehler.length < 5) fehler.push('Satz «Mehr lässt sich nicht prüfen»: ' + A.grund);
  }
  return { z, fehler, falsch: Object.keys(z).filter(k => /gut unmöglich|(tief|hoch|neg|gross) möglich/.test(k)).reduce((s, k) => s + z[k], 0) };
}, N);
for (const k of Object.keys(r.z).sort()) console.log('  ' + k.padEnd(22) + r.z[k]);
r.fehler.forEach(f => console.log('[FEHLER] ' + f));
console.log(r.falsch === 0 && !r.fehler.length ? 'PLAUSIBILITÄT BESTANDEN (' + N + ' Würfe, kein falscher Schlüssel)' : 'PLAUSIBILITÄT NICHT BESTANDEN: ' + r.falsch + ' falsche Schlüssel');
await b.close(); process.exit(r.falsch === 0 && !r.fehler.length ? 0 : 1);
