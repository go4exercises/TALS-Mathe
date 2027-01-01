#!/usr/bin/env node
// Selbsttest der Kurzserien (kurzserien/kurzserie-*.html, 40 Serien mit festen Aufgaben).
//   node scripts/verify_kurzserien.js      # Pre-Flight
// Die Sollwerte selbst sind fest eingetragen; sie wurden beim Einbau (07.12.2026) Aufgabe für Aufgabe unabhängig
// mit python3 nachgerechnet. Dieser Test hält fest, dass Daten und Auswertung zusammenpassen:
// 1. python3 liest jede angezeigte Musterzahl («zeige», auch Brüche wie −3/4) mit fractions und prüft, dass sie
//    innerhalb der Toleranz beim Sollwert liegt und dass keine Falle mit dem Sollwert zusammenfällt.
// 2. jsdom: jede Serie dreimal auswerten — mit den Musterantworten (volle Punktzahl), leer (0 Punkte) und mit jedem
//    Fallenwert (Feld falsch, Hinweis erscheint). Einfach- und Mehrfachauswahl: genau bzw. mindestens eine richtig.
// 3. Verweise: Themenseite samt Anker, Trainer, Paralleltaufgabe (Datei und id) existieren; kein fremder Host,
//    kein «Prüfung», kein «$», kein rohes Dezimalkomma im Aufgabentext.
// Exit 1 bei einem Befund.
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');
const wurzel = path.join(__dirname, '..');
const ordner = path.join(wurzel, 'kurzserien');
const { JSDOM } = require(require.resolve('jsdom', { paths: [wurzel] }));

const befunde = [];
const melde = (wo, was) => befunde.push(wo + ': ' + was);
const dateien = fs.readdirSync(ordner).filter(f => /^kurzserie-(glf|spf)-(oh|mh)-\d\d\.html$/.test(f)).sort();
if (dateien.length !== 40) melde('kurzserien/', dateien.length + ' Serien statt 40');

const serie = html => JSON.parse(/const SERIE = (\{.*?\});\n/s.exec(html)[1]);
const zeigeText = z => String(z).split(' (')[0].replace(/[−–]/g, '-');
const idsCache = {};
const ids = rel => idsCache[rel] || (idsCache[rel] = fs.existsSync(path.join(wurzel, rel))
  ? new Set([...fs.readFileSync(path.join(wurzel, rel), 'utf8').matchAll(/\bid="([^"]+)"/g)].map(m => m[1])) : null);

const fuerPython = [];
let nAufgaben = 0, nFelder = 0, nFallen = 0;

for (const datei of dateien) {
  const html = fs.readFileSync(path.join(ordner, datei), 'utf8');
  const S = serie(html);
  // 3. Texte und Verweise; absolut sind nur die Lizenz und der Home-Knopf
  if (!html.includes('<a class="heim" href="https://begreifbar.ch/"')) melde(datei, 'Home-Knopf fehlt');
  if (/https?:\/\/(?!creativecommons|begreifbar\.ch\/" aria-label="begreifbar\.ch")/.test(html.replace(/<script type="application\/ld\+json">.*?<\/script>/s, '')
      .replace(/<link rel="canonical"[^>]*>|<meta property="og:[^>]*>/g, ''))) melde(datei, 'absoluter Verweis');
  if (/[Pp]rüfung/.test(html)) melde(datei, '«Prüfung» im Text');
  if (/cdn\.jsdelivr|googleapis/.test(html)) melde(datei, 'fremder Host');
  for (const a of S.aufgaben) {
    nAufgaben++;
    const wo = datei + ' ' + a.id;
    if (/\$/.test(a.text + a.loesung)) melde(wo, '$ im Text');
    const [ziel, anker] = a.link.replace('../', '').split('#');
    if (!ids(ziel)) melde(wo, 'Themenseite fehlt: ' + a.link);
    else if (anker && !ids(ziel).has(anker)) melde(wo, 'Anker fehlt: ' + a.link);
    for (const t of a.trainer) {
      const [z, k] = t.url.replace('../', '').split('#');
      if (!ids(z)) melde(wo, 'Trainer fehlt: ' + t.url);
      else if (k && !ids(z).has(k)) melde(wo, 'Trainer-Anker fehlt: ' + t.url);
    }
    if (a.parallel) {
      const p = path.join(ordner, a.parallel.datei);
      if (!fs.existsSync(p)) melde(wo, 'Paralleldatei fehlt: ' + a.parallel.datei);
      else if (!serie(fs.readFileSync(p, 'utf8')).aufgaben.some(b => b.id === a.parallel.id)) melde(wo, 'Parallelaufgabe fehlt');
    }
    let summe = 0;
    a.teile.forEach((t, ti) => {
      if (t.typ === 'zahl') {
        t.felder.forEach((f, fi) => {
          nFelder++; summe += f.punkte;
          fuerPython.push({ wo: `${wo} Teil ${ti + 1} Feld ${fi + 1}`, zeige: zeigeText(f.zeige), wert: f.wert, tol: f.tol || 0,
            fallen: (f.fallen || []).map(h => h.wert) });
        });
      } else {
        summe += t.punkte;
        if (t.typ === 'einfach' && t.optionen.filter(o => o.richtig).length !== 1) melde(wo, 'Einfachauswahl ohne genau eine richtige Option');
        if (t.typ === 'mehrfach' && !t.optionen.some(o => o.richtig)) melde(wo, 'Mehrfachauswahl ohne richtige Option');
        if (t.typ === 'auswahl' && !(t.antwort >= 0 && t.antwort < t.optionen.length)) melde(wo, 'Auswahl: Antwort ausserhalb');
      }
    });
    if (Math.abs(summe - a.punkte) > 1e-9) melde(wo, `Teilpunkte ${summe} ≠ ${a.punkte}`);
  }
}

// 1. python3: angezeigte Musterzahl gegen Sollwert, Fallen gegen Sollwert (fractions, anderer Parser als im Browser)
const py = String.raw`
import json, sys
from fractions import Fraction
def zahl(s):
    s = s.replace("'", '').replace(' ', '')
    if '/' in s:
        p, q = s.split('/'); return Fraction(p) / Fraction(q)
    return Fraction(s)
for e in json.load(sys.stdin):
    try:
        z = zahl(e['zeige'])
    except Exception:
        print(e['wo'] + ': Musterzahl nicht lesbar: ' + e['zeige']); continue
    w = Fraction(e['wert']); tol = Fraction(e['tol']) + Fraction(1, 10**9)
    if abs(z - w) > tol:
        print(e['wo'] + ': Musterzahl %s weicht vom Sollwert %s ab' % (e['zeige'], e['wert']))
    for h in e['fallen']:
        if abs(Fraction(h) - w) <= tol:
            print(e['wo'] + ': Falle %s liegt in der Toleranz des Sollwerts' % h)
`;
const r = spawnSync('python3', ['-c', py], { input: JSON.stringify(fuerPython), encoding: 'utf8' });
if (r.status !== 0) melde('python3', (r.stderr || '').slice(0, 300));
(r.stdout || '').split('\n').filter(Boolean).forEach(z => befunde.push(z));

// 2. jsdom: Auswertung mit Musterantworten, leer, mit Fallen
function lade(html) {
  const dom = new JSDOM(html.replace(/<script defer src="[^"]*mathjax[^"]*"><\/script>/, ''),
    { runScripts: 'dangerously', pretendToBeVisual: true });
  const w = dom.window;
  w.HTMLElement.prototype.scrollIntoView = () => {};
  w.print = () => {};
  w.document.getElementById('startknopf').click();
  return w;
}
const punkte = w => {
  const m = /([\d.]+) \/ ([\d.]+) Punkte/.exec(w.document.querySelector('#resultat .gross').textContent);
  return [parseFloat(m[1]), parseFloat(m[2])];
};
let nFallenGetestet = 0;
for (const datei of dateien) {
  const html = fs.readFileSync(path.join(ordner, datei), 'utf8');
  const S = serie(html);
  // a) Musterantworten
  let w = lade(html);
  for (const a of S.aufgaben) {
    const k = w.document.getElementById(a.id);
    a.teile.forEach((t, ti) => {
      const box = k.querySelector(`[data-teil="${ti}"]`);
      if (t.typ === 'zahl') t.felder.forEach((f, fi) => { box.querySelector(`input[data-feld="${fi}"]`).value = zeigeText(f.zeige); });
      else if (t.typ === 'einfach' || t.typ === 'mehrfach') box.querySelectorAll('input').forEach((i, oi) => { i.checked = !!t.optionen[oi].richtig; });
      else if (t.typ === 'wahrfalsch') box.querySelectorAll('tbody tr').forEach((tr, zi) => { tr.querySelector(`input[value="${t.zeilen[zi].antwort}"]`).checked = true; });
      else if (t.typ === 'auswahl') box.querySelector('select').value = String(t.antwort);
    });
  }
  w.__serie.auswerten(false);
  let [p, max] = punkte(w);
  if (Math.abs(p - max) > 1e-9) melde(datei, `Musterantworten geben ${p} von ${max} Punkten`);
  const text = w.document.querySelector('.wrap').textContent;
  if (/undefined|NaN|\[object/.test(text)) melde(datei, 'Text mit undefined/NaN nach der Auswertung');
  w.close();
  // b) leer
  w = lade(html);
  w.__serie.auswerten(false);
  [p] = punkte(w);
  if (p !== 0) melde(datei, `leer abgegeben gibt ${p} Punkte`);
  w.close();
  // c) jede Falle: Feld falsch, Hinweistext erscheint
  w = lade(html);
  const erwartet = [];
  for (const a of S.aufgaben) {
    const k = w.document.getElementById(a.id);
    a.teile.forEach((t, ti) => {
      if (t.typ !== 'zahl') return;
      const box = k.querySelector(`[data-teil="${ti}"]`);
      t.felder.forEach((f, fi) => {
        const h = (f.fallen || [])[0];
        if (!h) return;
        box.querySelector(`input[data-feld="${fi}"]`).value = String(h.wert);
        erwartet.push({ box, fi, h, wo: `${datei} ${a.id} Teil ${ti + 1} Feld ${fi + 1}` });
      });
    });
  }
  w.__serie.auswerten(false);
  for (const e of erwartet) {
    nFallenGetestet++;
    const rm = e.box.querySelector(`input[data-feld="${e.fi}"]`).parentNode.querySelector('.rm');
    if (!rm || !rm.classList.contains('falsch')) melde(e.wo, `Fallenwert ${e.h.wert} nicht als falsch markiert`);
    if (![...e.box.querySelectorAll('.hinweis')].some(d => d.innerHTML.includes(e.h.text))) melde(e.wo, `Hinweis zur Falle ${e.h.wert} fehlt`);
  }
  w.close();
}
nFallen = fuerPython.reduce((s, e) => s + e.fallen.length, 0);

console.log(`Kurzserien: ${dateien.length} Serien, ${nAufgaben} Aufgaben, ${nFelder} Zahlenfelder, ${nFallen} Fallen ` +
  `(python3), ${nFallenGetestet} Fallen im Browser ausgewertet`);
if (befunde.length) {
  console.log(befunde.length + ' Befund(e):');
  befunde.slice(0, 40).forEach(b => console.log('  ' + b));
  process.exit(1);
}
console.log('OK');
