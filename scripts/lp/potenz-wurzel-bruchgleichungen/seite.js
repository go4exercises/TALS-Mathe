<script>
/* Leitprogramm Potenz-, Wurzel- und Bruchgleichungen (SP 2.2a, 25.12.2026) — zwei Simulationen (Potenzgleichung als
   Kurve und Waagrechte; Wurzelgleichung mit gespiegeltem Ast), drei Umformer mit Aufgabenleiste, Übungen mit Rückmeldung.
   Grundgerüst (Zahlen und Mengen lesen, Achsen, Aufgabenleiste, Umformer, Übungsrahmen) aus dem Leitprogramm
   Quadratische Gleichungen (scripts/lp/quadratische-gleichungen/seite.js). Neu hier: Auflösung nach dem ✓ in der Leiste
   (`nach`), Umformer-Knoten ohne eigene Zeile (`z: null`, ihre Umformung hängt an der letzten Zeile), Lücke für 𝔻.
   Notation: Lösungsmenge 𝕃 mit Strichpunkt, leere Menge {}, Definitionsmenge 𝔻 = ℝ \ {…}.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Gleichung, Kurve · orange = Umformung, Parameter, Gerade ·
   grün = Lösungen · rot = Fehler, Scheinlösung. Zahlen mit Dezimalpunkt und echtem Minus. */
(function(){
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  function z(n){ var r = Math.round(n * 1000) / 1000; if (Object.is(r, -0)) r = 0; return (r < 0 ? '−' : '') + String(Math.abs(r)); }
  function el(eltern, name, attr, text){
    var e = document.createElementNS(NS, name);
    for (var k in attr) e.setAttribute(k, attr[k]);
    if (text != null) e.textContent = text;
    eltern.appendChild(e); return e;
  }
  function sp(cls, s){ return '<span class="' + cls + '">' + s + '</span>'; }
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  function zz(v){ var r = Math.round(v * 1000) / 1000; return (Math.abs(v - r) > 1e-9 ? '≈\u00a0' : '') + z(v); }
  function gl(a, b){ return Math.abs(a - b) < 1e-9; }

  /* ---------- Zahlen und Lösungsmengen lesen ----------
     Zahl: -3, 0.5, 1/2, -2/3, Dezimalkomma wird verstanden (und angemerkt).
     Menge: «{0; 3}», «0; 3», «3;0;0» (Reihenfolge und Doppelte egal), «{}» oder «leer» für die leere
     Menge, «R» oder «ℝ» für alle Zahlen. Getrennt wird mit Strichpunkt. Ein Komma in einer Mengeneingabe
     wird NIE gedeutet (Prüfung H1: «{6,0}» wäre 6.0 und bestätigte eine Scheinlösung, «{-6,6}» wäre −6.6):
     menge() meldet «kommaM», die Aufrufer zeigen KOMMA_M und werten weder richtig noch falsch. */
  var KOMMA_M = 'In einer Menge steht kein Komma: Trenne die Elemente mit Strichpunkt und schreib den Dezimalpunkt, zum Beispiel <code>{-2; 0.5}</code>.';
  function zahl(s){
    var komma = /\d,\d/.test(s);
    s = String(s).trim().replace(/\u2212/g, '-').replace(/(\d),(\d)/g, '$1.$2').replace(/\s+/g, '').replace(/^\+/, '');
    if (!s) return { wert: NaN, leer: true };
    var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(-?\d+(?:\.\d+)?)$/);
    if (m) return { wert: parseFloat(m[1]) / parseFloat(m[2]), komma: komma };
    return { wert: /^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN, komma: komma };
  }
  function menge(s){
    var t = String(s).trim().replace(/\u2212/g, '-');
    if (!t) return { leer: true };
    if (t.indexOf(',') >= 0) return { kaputt: true, kommaM: true };
    var komma = false;
    t = t.replace(/^𝕃\s*=\s*/, '').replace(/^L\s*=\s*/i, '');
    if (/^(r|ℝ|\{\s*(r|ℝ)\s*\}|alle|alle zahlen)$/i.test(t)) return { alle: true, werte: [] };
    t = t.replace(/^\{/, '').replace(/\}$/, '').trim();
    if (!t || /^(leer|keine|∅)$/i.test(t)) return { werte: [], komma: komma };
    if (/^[a-z]\w*\s*=/i.test(t)) return { kaputt: true, xgleich: true };
    t = t.replace(/-\s+(?=[\d.])/g, '-');   // «- 3» wie «-3»
    var teile = t.split(/;|\||\s+/), w = [];
    for (var i = 0; i < teile.length; i++){
      if (!teile[i].trim()) continue;
      var r = zahl(teile[i]); if (isNaN(r.wert)) return { kaputt: true };
      if (r.komma) komma = true;
      if (!w.some(function(v){ return gl(v, r.wert); })) w.push(r.wert);
    }
    return { werte: w, komma: komma };
  }
  /* Vergleich mit der Soll-Menge: soll = Zahlenliste, [] (leer) oder 'R' (alle). */
  function mengeGleich(e, soll){
    if (soll === 'R') return !!e.alle;
    if (e.alle) return false;
    if (e.werte.length !== soll.length) return false;
    return soll.every(function(v){ return e.werte.some(function(w){ return gl(v, w); }); });
  }
  function mengeTex(soll){
    if (soll === 'R') return '\\mathbb{L} = \\mathbb{R}';
    if (!soll.length) return '\\mathbb{L} = \\{\\,\\}';
    return '\\mathbb{L} = \\{' + soll.slice().sort(function(a, b){ return a - b; }).map(texZahl).join(';\\ ') + '\\}';
  }
  /* Zahl in LaTeX: ganze und Dezimalzahlen direkt, Drittel und Sechstel als Bruch. */
  function texZahl(v){
    if (gl(v, Math.round(v))) return tz(Math.round(v));
    for (var d of [2, 3, 4, 5, 6, 8, 9, 10, 12]){
      var n = Math.round(v * d);
      if (gl(v * d, n)){
        if (d === 2 || d === 4 || d === 5 || d === 8 || d === 10) return tz(Math.round(v * 1000) / 1000);
        return (n < 0 ? '-' : '') + '\\tfrac{' + Math.abs(n) + '}{' + d + '}';
      }
    }
    return tz(Math.round(v * 1000) / 1000);
  }
  function tz(n){ return n < 0 ? '-' + Math.abs(n) : String(n); }

  /* ---------- Koordinatensystem (wie in den anderen Leitprogrammen) ---------- */
  function Achsen(svg, o){
    var W = o.w, H = o.h, x0 = o.x0, x1 = o.x1, y0 = o.y0, y1 = o.y1;
    var id = 'k' + Math.random().toString(36).slice(2, 8);
    function X(x){ return (x - x0) / (x1 - x0) * W; }
    function Y(y){ return H - (y - y0) / (y1 - y0) * H; }
    var g = el(svg, 'g', {});
    var cp = el(g, 'clipPath', { id: id }); el(cp, 'rect', { x: 0, y: 0, width: W, height: H });
    var sx = o.sx || 1, sy = o.sy || 1, i;
    for (i = Math.ceil(x0 / sx) * sx; i <= x1 + 1e-9; i += sx) el(g, 'line', { x1: X(i), y1: 0, x2: X(i), y2: H, 'class': 'gitter' });
    for (i = Math.ceil(y0 / sy) * sy; i <= y1 + 1e-9; i += sy) el(g, 'line', { x1: 0, y1: Y(i), x2: W, y2: Y(i), 'class': 'gitter' });
    if (y0 <= 0 && y1 >= 0) el(g, 'line', { x1: 0, y1: Y(0), x2: W, y2: Y(0), 'class': 'achse' });
    if (x0 <= 0 && x1 >= 0) el(g, 'line', { x1: X(0), y1: 0, x2: X(0), y2: H, 'class': 'achse' });
    var pf = o.pfeil || 7, namen = [];
    if (y0 <= 0 && y1 >= 0){
      el(g, 'polygon', { points: W + ',' + Y(0) + ' ' + (W - pf) + ',' + (Y(0) - pf / 2) + ' ' + (W - pf) + ',' + (Y(0) + pf / 2), 'class': 'pfeil' });
      namen.push([W - 3, Y(0) - pf, 'end', o.xname || 'x']);
    }
    if (x0 <= 0 && x1 >= 0){
      el(g, 'polygon', { points: X(0) + ',0 ' + (X(0) - pf / 2) + ',' + pf + ' ' + (X(0) + pf / 2) + ',' + pf, 'class': 'pfeil' });
      namen.push([X(0) + pf, pf + 3, 'start', o.yname || 'y']);
    }
    var ebene = el(svg, 'g', {}), schilder = el(svg, 'g', {});
    // Skalenzahlen über der Zeichenebene und mit Hof (CSS): Eine Kurve oder Gerade streicht sie sonst durch (Prüfung N2)
    (o.xm || []).forEach(function(t){ el(schilder, 'text', { x: X(t), y: Y(Math.max(0, y0)) + 13, 'text-anchor': 'middle', 'class': 'skala skala-hof' }, z(t)); });
    (o.ym || []).forEach(function(t){ el(schilder, 'text', { x: X(Math.max(0, x0)) - 5, y: Y(t) + 4, 'text-anchor': 'end', 'class': 'skala skala-hof' }, z(t)); });
    namen.forEach(function(n){ el(schilder, 'text', { x: n[0], y: n[1], 'text-anchor': n[2], 'class': 'achsname' }, n[3]); });
    return {
      X: X, Y: Y, ebene: ebene,
      leeren: function(){ while (ebene.firstChild) ebene.removeChild(ebene.firstChild); },
      kurve: function(f, cls){
        var d = '', an = false, Hh = y1 - y0;
        for (var k = 0; k <= 400; k++){
          var x = x0 + (x1 - x0) * k / 400, y = f(x);
          if (y == null || !isFinite(y)){ an = false; continue; }
          y = Math.max(y0 - 3 * Hh, Math.min(y1 + 3 * Hh, y));
          d += (an ? ' L' : 'M') + X(x).toFixed(1) + ' ' + Y(y).toFixed(1); an = true;
        }
        return el(ebene, 'path', { d: d, 'class': cls, 'clip-path': 'url(#' + id + ')' });
      },
      punkt: function(x, y, cls, text, dx, dy, anker){
        if (x < x0 || x > x1 || y < y0 || y > y1) return;
        el(ebene, 'circle', { cx: X(x), cy: Y(y), r: o.r || 4.5, 'class': cls });
        if (text) el(ebene, 'text', { x: X(x) + (dx == null ? 8 : dx), y: Y(y) + (dy == null ? -8 : dy), 'text-anchor': anker || 'start', 'class': 'p-text ' + cls }, text);
      }
    };
  }

  /* ---------- Aufgabenleiste (wie in den anderen Leitprogrammen) ----------
     Eine Aufgabe nach der anderen; ✓ sobald der Zustand stimmt. «überspringen» geht immer. */
  function Leiste(fig, aufgaben, sim){
    var box = fig.querySelector('.leiste'); if (!box) return function(){};
    var n = aufgaben.length, i = 0, erledigt = {};
    box.innerHTML = '<span class="ls-nr"></span><span class="ls-text"></span><span class="ls-ok" aria-live="polite"></span><button type="button" class="ls-weiter"></button><button type="button" class="ls-neu" hidden>von vorn</button>';
    var nr = box.querySelector('.ls-nr'), tx = box.querySelector('.ls-text'), ok = box.querySelector('.ls-ok'),
        bt = box.querySelector('.ls-weiter'), bv = box.querySelector('.ls-neu');
    function anzahl(){ var k = 0; for (var j = 0; j < n; j++) if (erledigt[j]) k++; return k; }
    function offen(ab){ for (var j = ab; j < n; j++) if (!erledigt[j]) return j; return n; }
    function zeigen(){
      if (i >= n){
        var k = anzahl();
        ok.textContent = ''; box.classList.remove('geloest');
        if (k === n){ nr.textContent = '✓'; tx.innerHTML = 'Alle ' + n + ' Aufgaben gelöst — weiter mit dem Kontrollclip.'; bt.textContent = 'nochmals'; bv.hidden = true; box.classList.add('fertig'); }
        else { nr.textContent = k + '/' + n; tx.innerHTML = k + ' von ' + n + ' gelöst, ' + (n - k) + ' übersprungen.'; bt.textContent = 'zu den offenen ▶'; bv.hidden = false; box.classList.remove('fertig'); }
        if (sim.ende) sim.ende();
        return;
      }
      box.classList.remove('fertig'); bv.hidden = true;
      nr.textContent = (i + 1) + '/' + n; tx.innerHTML = aufgaben[i].text; setzen(tx);
      if (aufgaben[i].setup) aufgaben[i].setup(sim);
      pruefen();
    }
    function pruefen(){
      if (i >= n) return;
      var gut = !!aufgaben[i].ok(sim.zustand());
      if (gut) erledigt[i] = true;
      ok.textContent = erledigt[i] ? '✓' : '';
      if (erledigt[i] && aufgaben[i].nach && !box.querySelector('.ls-nach')){ tx.insertAdjacentHTML('beforeend', ' <span class="ls-nach">' + aufgaben[i].nach + '</span>'); setzen(tx); }
      bt.textContent = erledigt[i] ? 'Nächste ▶' : 'überspringen';
      box.classList.toggle('geloest', !!erledigt[i]);
    }
    // Beim Wechsel alles auf den Startwert, sonst erfüllt der Endzustand der vorigen Aufgabe die
    // nächste schon (HOWTO §15).
    function gehe(j){
      i = j;
      fig.querySelectorAll('input[type=range]').forEach(function(inp){ inp.value = inp.defaultValue; });
      fig.querySelectorAll('.sim-schalter input').forEach(function(inp){ inp.checked = inp.defaultChecked; });
      if (sim.aufraeumen) sim.aufraeumen(); zeigen(); if (sim.zeichnen) sim.zeichnen();
    }
    bt.addEventListener('click', function(){
      if (i >= n){ if (anzahl() === n){ erledigt = {}; gehe(0); } else gehe(offen(0)); }
      else gehe(offen(i + 1));
    });
    bv.addEventListener('click', function(){ erledigt = {}; gehe(0); });
    setTimeout(zeigen, 0);
    return pruefen;
  }

  /* ---------- Umformer: Lösungswege selbst wählen ----------
     Unterschied zur Themenseite («Schrittweise» in 2.2a, Faktorisieren in 2.2b): Dort klickt man
     einen festen Weg durch. Hier wählen die Lernenden jeden Schritt selbst, füllen Lücken und
     geben am Schluss die Lösungsmenge ein; gültige andere Wege führen ebenfalls ans Ziel, Fehler
     bekommen eine eigene Rückmeldung (HOWTO-GleichungLP, Abschnitt 2).

     Eine Aufgabe ist ein kleiner Graph von Knoten:
       { z: 'LaTeX der Zeile', frage: 'Text über den Knöpfen',
         w: [[Knopftext, Ziel | '!Rückmeldung', Umformung, Hinweis], …]   — Schritt wählen
         feld: { muster: 'D = {D}', soll: { D: 49 } | pruef: function(e){ … }, fehler: [[{…}, 'Text']],
                 tipp: 'Text', nach: Ziel }                               — Lücke füllen
         L: [Zahlen] | [] | 'R', probe: 'LaTeX' }                         — Lösungsmenge eingeben
     Die Umformung (z. B. '\\mid -2x') steht wie im Heft rechts neben der Zeile, auf die sie wirkt. */
  function Umformer(fig, aufgaben){
    var verl = fig.querySelector('.uf-verlauf'), frage = fig.querySelector('.uf-frage'), wahl = fig.querySelector('.uf-wahl'),
        rueck = fig.querySelector('.uf-rueck'), zur = fig.querySelector('.uf-zurueck');
    var A = null, pfad = [], ops = [], fertig = false, pruefen = function(){};
    function knoten(id){ return A.k[id]; }
    function zeile(id, op){
      var K = knoten(id);
      return '<div class="uf-zeile"><span class="uf-gl">\\(' + K.z + '\\)</span><span class="uf-op">' + op.filter(Boolean).map(function(o){ return '\\(' + o + '\\)'; }).join('<br>') + '</span></div>';
    }
    function meldung(cls, html){ rueck.className = 'uf-rueck ' + cls; rueck.innerHTML = html; setzen(rueck); }
    function zeichnen(){
      if (!A){ verl.innerHTML = ''; frage.innerHTML = ''; wahl.innerHTML = ''; return; }
      var html = '', zeilen = [];
      pfad.forEach(function(id, j){ if (knoten(id).z != null) zeilen.push([id, [ops[j]]]); else if (zeilen.length) zeilen[zeilen.length - 1][1].push(ops[j]); });
      zeilen.forEach(function(p){ html += zeile(p[0], p[1]); });
      verl.innerHTML = html;
      var K = knoten(pfad[pfad.length - 1]);
      zur.disabled = pfad.length < 2 || fertig;
      if (fertig){
        frage.innerHTML = '';
        wahl.innerHTML = '<div class="uf-loesung">\\(' + mengeTex(K.L) + '\\)</div>' + (K.probe ? '<p class="uf-probe">Probe: ' + K.probe.split('\\qquad').map(function(t){ return '<span class="uf-pz">\\(' + t + '\\)</span>'; }).join(' ') + '</p>' : '');
      } else if (K.w){
        frage.innerHTML = K.frage || 'Wähle den nächsten Schritt:';
        wahl.innerHTML = K.w.map(function(o, j){ return '<button type="button" class="uf-knopf" data-j="' + j + '">' + o[0] + '</button>'; }).join('');
        wahl.querySelectorAll('.uf-knopf').forEach(function(b){ b.addEventListener('click', function(){ waehle(+b.dataset.j); }); });
      } else if (K.feld){
        frage.innerHTML = K.frage || 'Fülle die Lücke:';
        wahl.innerHTML = '<span class="uf-feld">' + K.feld.muster.replace(/\{(\w+)\}/g, function(m, f){
          return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">'; })
          + '</span><button type="button" class="uf-pruefen">Prüfen</button>';
        wahl.querySelector('.uf-pruefen').addEventListener('click', feldPruefen);
        wahl.querySelectorAll('input').forEach(function(i){ i.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') feldPruefen(); }); });
      } else if (K.L != null){
        frage.innerHTML = K.frage || 'Gib die Lösungsmenge an — Elemente mit Strichpunkt, leere Menge {}, alle Zahlen R:';
        wahl.innerHTML = '<span class="uf-feld">\\(\\mathbb{L} = \\)<input type="text" class="uf-menge" inputmode="text" autocomplete="off" aria-label="Lösungsmenge" placeholder="{ … }"></span><button type="button" class="uf-pruefen">Prüfen</button>';
        wahl.querySelector('.uf-pruefen').addEventListener('click', mengePruefen);
        wahl.querySelector('input').addEventListener('keydown', function(ev){ if (ev.key === 'Enter') mengePruefen(); });
      }
      setzen(verl); setzen(frage); setzen(wahl);
    }
    function weiter(ziel, op, hinweis){
      ops[pfad.length - 1] = op || '';
      pfad.push(ziel); ops.push('');
      if (hinweis) meldung('hinweis', hinweis); else { rueck.className = 'uf-rueck'; rueck.innerHTML = ''; }
      zeichnen();
    }
    function waehle(j){
      var o = knoten(pfad[pfad.length - 1]).w[j];
      if (typeof o[1] === 'string' && o[1].charAt(0) === '!') return meldung('falsch', o[1].slice(1));
      // '?': eine gültige Umformung, die hier ein Umweg ist — Hinweis (grau), kein Fehler (Prüfung 06.10.2026, M5)
      if (typeof o[1] === 'string' && o[1].charAt(0) === '?') return meldung('hinweis', o[1].slice(1));
      weiter(o[1], o[2], o[3]);
    }
    function feldPruefen(){
      var F = knoten(pfad[pfad.length - 1]).feld, e = {}, leer = false, kaputt = false;
      wahl.querySelectorAll('input').forEach(function(i){ var r = zahl(i.value); e[i.dataset.f] = r.wert; if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; });
      if (leer) return meldung('hinweis', 'Fülle alle Lücken aus.');
      if (kaputt) return meldung('hinweis', 'Zahlen wie <code>-3</code>, <code>0.5</code> oder <code>1/2</code>.');
      var f = F.pruef ? F.pruef(e) : (function(){
        for (var k in F.soll) if (!gl(e[k], F.soll[k])) return 'x';
        return null; })();
      if (f === null) return weiter(F.nach, F.op, F.richtig);
      for (var q = 0; F.fehler && q < F.fehler.length; q++){
        var pass = true; for (var kk in F.fehler[q][0]) if (!gl(e[kk], F.fehler[q][0][kk])) pass = false;
        if (pass) return meldung('falsch', F.fehler[q][1]);
      }
      meldung('falsch', f !== 'x' ? f : (F.tipp || 'Noch nicht. Rechne nach.'));
    }
    function mengePruefen(){
      var K = knoten(pfad[pfad.length - 1]), i = wahl.querySelector('input'), e = menge(i.value);
      if (e.leer) return meldung('hinweis', 'Gib die Lösungsmenge ein, zum Beispiel <code>{2; -1}</code>, <code>{}</code> oder <code>R</code>.');
      if (e.kommaM) return meldung('hinweis', KOMMA_M);
      if (e.kaputt) return meldung('hinweis', e.xgleich ? 'Gefragt ist die Lösungsmenge, zum Beispiel <code>{3}</code> statt <code>x = 3</code>.' : 'Trenne die Lösungen mit Strichpunkt: <code>{0; 3}</code>. Brüche als <code>1/3</code>.');
      if (mengeGleich(e, K.L)){
        fertig = true; meldung('richtig', '✓ Richtig' + (e.komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + '.'); zeichnen(); pruefen(); return;
      }
      var soll = K.L, t;
      if (K.Lfalsch) for (var q = 0; q < K.Lfalsch.length; q++) if (mengeGleich(e, K.Lfalsch[q][0])) return meldung('falsch', K.Lfalsch[q][1]);
      if (soll === 'R') t = e.werte.length ? 'Die Aussage, die übrig bleibt, ist wahr — für <b>jedes</b> \\(x\\). Schreib <code>R</code>.' : 'Die Aussage ist wahr, nicht falsch: Jede Zahl ist Lösung.';
      else if (!soll.length) t = e.alle ? 'Die Aussage, die übrig bleibt, ist falsch — keine Zahl erfüllt die Gleichung.' : 'Geh die Kandidaten nochmals durch: Besteht einer die Probe oder den Vergleich mit \\(\\mathbb{D}\\)?';
      else if (e.werte.length < soll.length && e.werte.every(function(w){ return soll.some(function(v){ return gl(v, w); }); })) t = 'Es fehlt eine Lösung: ' + soll.length + ' Kandidaten bleiben übrig.';
      else t = 'Noch nicht. In die Lösungsmenge gehören genau die Kandidaten, die oben übrig geblieben sind.';
      meldung('falsch', t);
    }
    zur.addEventListener('click', function(){ if (pfad.length > 1 && !fertig){ pfad.pop(); ops.pop(); ops[pfad.length - 1] = ''; rueck.className = 'uf-rueck'; rueck.innerHTML = ''; zeichnen(); } });
    return {
      laden: function(a){ A = a; pfad = [a.start || 'a']; ops = ['']; fertig = false; rueck.className = 'uf-rueck'; rueck.innerHTML = ''; zeichnen(); },
      leeren: function(){ A = null; pfad = []; ops = []; fertig = false; rueck.className = 'uf-rueck'; rueck.innerHTML = ''; zeichnen(); },
      zustand: function(){ return { fertig: fertig, aufgabe: A }; },
      knoten: function(){ return pfad[pfad.length - 1]; },
      setPruefen: function(f){ pruefen = f; }
    };
  }
  /* Eine Umformer-Simulation: Die Leiste lädt Aufgabe für Aufgabe; ✓, sobald die Lösungsmenge stimmt. */
  function umformerSim(id, aufgaben){
    var fig = document.getElementById(id); if (!fig) return;
    var U = Umformer(fig, aufgaben);
    fig.__aufgaben = aufgaben; fig.__U = U;      // Testhaken (Prüfskript des Umformers)
    var sim = { zustand: U.zustand, aufraeumen: function(){}, ende: U.leeren };
    var pr = Leiste(fig, aufgaben.map(function(a){
      return { text: a.text, setup: function(){ U.laden(a); }, ok: function(s){ return s.fertig && s.aufgabe === a; } }; }), sim);
    U.setPruefen(pr);
  }

  /* Knöpfe «−» und «+» neben einem Regler: ein Schritt je Tipp. Am Handy ist ein einzelner Wert auf dem Regler
     nur 3 bis 4 px breit (Prüfung M3). */
  document.querySelectorAll('.sl-schritt').forEach(function(k){
    k.addEventListener('click', function(){
      var r = document.getElementById(k.dataset.ziel); if (!r) return;
      if (+k.dataset.d < 0) r.stepDown(); else r.stepUp();
      r.dispatchEvent(new Event('input', { bubbles: true }));
    });
  });

  /* ---------- Kapitel 1: Potenzgleichung x^n = a als Bild (Kurve y = x^n, Waagrechte y = a) ---------- */
  var HOCH = { 2: '²', 3: '³', 4: '⁴', 5: '⁵' };
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var svg = fig.querySelector('svg');
    var K = Achsen(svg, { w: 300, h: 280, x0: -6, x1: 6, y0: -36, y1: 36, sx: 1, sy: 8, xm: [-4, -2, 2, 4], ym: [-32, -16, 16, 32] });
    var nr = fig.querySelector('input[data-p="n"]'), ar = fig.querySelector('input[data-p="a"]'), bewegt = {}, pruefen = function(){};
    function merk(){ var a = +ar.value; bewegt.min = Math.min(bewegt.min == null ? a : bewegt.min, a); bewegt.max = Math.max(bewegt.max == null ? a : bewegt.max, a); }
    ar.addEventListener('input', function(){ merk(); zeichnen(); });
    nr.addEventListener('input', function(){ delete bewegt.min; delete bewegt.max; zeichnen(); });
    function zust(){
      var n = +nr.value, a = +ar.value, L, w = Math.pow(Math.abs(a), 1 / n);
      if (Math.abs(w - Math.round(w)) < 1e-9) w = Math.round(w);
      if (n % 2 === 0) L = a > 0 ? [-w, w] : a === 0 ? [0] : [];
      else L = [a < 0 ? -w : w];
      if (L.length === 1 && L[0] === 0) L = [0];
      return { n: n, a: a, L: L, bewegt: bewegt };
    }
    function zeichnen(){
      var s = zust(), n = s.n, a = s.a;
      nr.parentNode.querySelector('.sl-val').textContent = n;
      ar.parentNode.querySelector('.sl-val').textContent = z(a);
      K.leeren();
      K.kurve(function(x){ return Math.pow(x, n); }, 'kurve');
      el(K.ebene, 'line', { x1: K.X(-6), y1: K.Y(a), x2: K.X(6), y2: K.Y(a), 'class': 'gerade' });
      s.L.forEach(function(x){
        el(K.ebene, 'line', { x1: K.X(x), y1: K.Y(a), x2: K.X(x), y2: K.Y(0), 'class': 'lot' });
        K.punkt(x, a, 'p-loes'); });
      var art = n % 2 === 0 ? 'Exponent gerade' : 'Exponent ungerade';
      var fall = !s.L.length ? 'keine Lösung' : s.L.length === 1 ? 'eine Lösung' : 'zwei Lösungen';
      var menge = '𝕃 = {' + (s.L.length ? ' ' + s.L.map(zz).join('; ') + ' ' : ' ') + '}';
      // immer vier Zeilen, keine bricht um: Sonst springt das Bild beim Ziehen (Prüfung M2)
      fig.querySelector('[data-rolle="formel"]').innerHTML = sp('nb', sp('tx-blau', 'x' + HOCH[n]) + ' = ' + sp('tx-orange', z(a))) + '<br>' + sp('nb', art + ', a ' + (a > 0 ? '> 0' : a < 0 ? '< 0' : '= 0')) + '<br>' + sp('nb tx-gruen', fall) + '<br>' + sp('nb tx-gruen', menge);
      pruefen();
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; } };
    function ganz(s){ return s.bewegt.min != null && s.bewegt.min <= -32 && s.bewegt.max >= 32; }
    pruefen = Leiste(fig, [
      { text: 'Lass \\(n = 2\\) und zieh \\(a\\) von ganz oben bis ganz unten. Wie viele Lösungen hat \\(x^2 = a\\) für \\(a \\gt 0\\), für \\(a = 0\\), für \\(a \\lt 0\\)?',
        ok: function(s){ return s.n === 2 && ganz(s); }, nach: 'Zwei, eine, keine.' },
      { text: 'Stell \\(n = 4\\) ein und wähle \\(a\\) so, dass die Lösungen \\(-2\\) und \\(2\\) sind.', ok: function(s){ return s.n === 4 && s.a === 16; } },
      { text: 'Stell eine Gleichung mit <b>geradem</b> Exponenten ein, die keine Lösung hat.', ok: function(s){ return s.n % 2 === 0 && s.a < 0; } },
      { text: 'Stell \\(n = 3\\) ein und zieh \\(a\\) über den ganzen Bereich. Gibt es ein \\(a\\), für das \\(x^3 = a\\) keine Lösung hat?',
        ok: function(s){ return s.n === 3 && ganz(s); }, nach: 'Nein: Die Kurve steigt von ganz unten nach ganz oben, jede Waagrechte trifft sie genau einmal.' },
      { text: 'Die einzige Lösung soll \\(-2\\) sein.', ok: function(s){ return s.n % 2 === 1 && Math.pow(-2, s.n) === s.a; } },
      { text: 'Die einzige Lösung soll \\(3\\) sein.', ok: function(s){ return s.n % 2 === 1 && Math.pow(3, s.n) === s.a; } },
      { text: 'Stell eine Gleichung ein, deren einzige Lösung \\(0\\) ist.', ok: function(s){ return s.a === 0; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Wurzelgleichung √(x + 4) = x + q als Bild.
     Blau: y = √(x + 4). Gestrichelt: der gespiegelte Ast y = −√(x + 4). Quadrieren macht aus beiden dieselbe Gleichung
     x + 4 = (x + q)²; ihre Lösungen sind die Schnittstellen der Geraden mit BEIDEN Ästen. Nur die auf dem blauen Ast
     erfüllen die Wurzelgleichung (grün), die auf dem gestrichelten sind Scheinlösungen (rot).
     Kandidaten: x = (1 − 2q ± √(17 − 4q)) / 2; Lösung genau dann, wenn x + q ≥ 0. ---------- */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var svg = fig.querySelector('svg');
    var K = Achsen(svg, { w: 308, h: 242, x0: -5, x1: 9, y0: -5, y1: 6, xm: [-4, -2, 2, 4, 6, 8], ym: [-4, -2, 2, 4] });
    var qr = fig.querySelector('input[data-p="q"]'), bewegt = {}, pruefen = function(){};
    qr.addEventListener('input', function(){ var q = +qr.value; bewegt.min = Math.min(bewegt.min == null ? q : bewegt.min, q); bewegt.max = Math.max(bewegt.max == null ? q : bewegt.max, q); zeichnen(); });
    function zust(){
      var q = +qr.value, D = 17 - 4 * q, kand = [], echt = [], schein = [];
      if (D > 1e-9) kand = [(1 - 2 * q - Math.sqrt(D)) / 2, (1 - 2 * q + Math.sqrt(D)) / 2];
      else if (Math.abs(D) <= 1e-9) kand = [(1 - 2 * q) / 2];
      kand = kand.map(function(x){ return Math.abs(x - Math.round(x)) < 1e-9 ? Math.round(x) : x; });
      kand.forEach(function(x){ (x + q >= -1e-9 ? echt : schein).push(x); });
      return { q: q, D: D, kand: kand, echt: echt, schein: schein, bewegt: bewegt };
    }
    function ast(v, cls){
      var d = '';
      for (var k = 0; k <= 120; k++){ var y = v * 3.7 * k / 120, x = y * y - 4; d += (k ? ' L' : 'M') + K.X(x).toFixed(1) + ' ' + K.Y(y).toFixed(1); }
      el(K.ebene, 'path', { d: d, 'class': cls });
    }
    function zeichnen(){
      var s = zust(), q = s.q;
      qr.parentNode.querySelector('.sl-val').textContent = z(q);
      K.leeren();
      ast(-1, 'kurve k-spiegel'); ast(1, 'kurve');
      K.kurve(function(x){ return x + q; }, 'gerade');
      s.schein.forEach(function(x){ K.punkt(x, x + q, 'p-schein'); });
      s.echt.forEach(function(x){ K.punkt(x, x + q, 'p-loes'); });
      var rechts = 'x' + (q === 0 ? '' : q < 0 ? ' − ' + sp('tx-orange', z(-q)) : ' + ' + sp('tx-orange', z(q)));
      var kand = !s.kand.length ? 'keine Kandidaten' : s.kand.length === 1 ? 'ein Kandidat: ' + zz(s.kand[0]) : 'Kandidaten: ' + zz(s.kand[0]) + '; ' + zz(s.kand[1]);
      var L = '𝕃 = {' + (s.echt.length ? ' ' + s.echt.map(zz).join('; ') + ' ' : ' ') + '}';
      // immer vier Zeilen, keine bricht um (Prüfung M2); die Scheinlösung steht auf einer eigenen Zeile (Prüfung N1)
      fig.querySelector('[data-rolle="formel"]').innerHTML = sp('nb', sp('tx-blau', '√(x + 4)') + ' = ' + rechts) + '<br>' + sp('nb', kand) + '<br>' + sp('nb tx-gruen', L) + '<br>' +
        (s.schein.length ? sp('nb tx-rot', 'Scheinlösung: ' + s.schein.map(zz).join('; ')) : sp('nb', 'keine Scheinlösung'));
      pruefen();
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; } };
    function hat(l, v){ return l.some(function(x){ return gl(x, v); }); }
    pruefen = Leiste(fig, [
      { text: 'Zieh \\(q\\) über den ganzen Bereich. Grün: Die Gerade trifft die Wurzelkurve, das ist eine Lösung. Rot: Sie trifft die gespiegelte Kurve, das ist eine Scheinlösung.',
        ok: function(s){ return s.bewegt.min != null && s.bewegt.min <= -4 && s.bewegt.max >= 5; } },
      { text: 'Stell \\(q\\) so ein, dass \\(x = 5\\) eine Lösung ist.', ok: function(s){ return hat(s.echt, 5); }, nach: 'Der zweite Kandidat \\(0\\) ist eine Scheinlösung: \\(\\sqrt{4} = 2\\), aber \\(0 - 2 = -2\\).' },
      { text: 'Stell eine Gleichung ein, die \\(x = -3\\) als Scheinlösung hat.', ok: function(s){ return hat(s.schein, -3); }, nach: 'Probe: \\(\\sqrt{-3 + 4} = 1\\), aber \\(-3 + 2 = -1\\).' },
      { text: 'Stell eine Gleichung mit <b>zwei</b> Lösungen ein.', ok: function(s){ return s.echt.length === 2; }, nach: 'Beide Kandidaten bestehen die Probe: Nicht jede Wurzelgleichung hat eine Scheinlösung.' },
      { text: 'Die Gerade soll die Wurzelkurve nur berühren.', ok: function(s){ return s.kand.length === 1 && s.echt.length === 1; } },
      { text: 'Stell eine Gleichung ein, bei der schon die quadrierte Gleichung keine Lösung hat.', ok: function(s){ return s.kand.length === 0; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Umformer: Bausteine ---------- */
  var OHNE_PROBE = '!Quadrieren ist keine Äquivalenzumformung: Ohne Probe weisst du nicht, ob der Kandidat eine Lösung ist.';
  var MITTEL = 'Das Quadrat einer Summe oder Differenz hat ein Mittelglied: \\((a \\pm b)^2 = a^2 \\pm 2ab + b^2\\).';
  var D_FRAGE = 'Zuerst die Definitionsmenge: Für welche Zahlen wird ein Nenner null?';
  var L_FRAGE = 'Vergleiche jeden Kandidaten mit \\(\\mathbb{D}\\) und gib die Lösungsmenge an — Elemente mit Strichpunkt, leere Menge {}:';
  var L_PROBE = 'Gib die Lösungsmenge an — Elemente mit Strichpunkt, leere Menge {}:';
  function gleichM(a, b){ return a.length === b.length && a.every(function(v){ return b.some(function(w){ return gl(v, w); }); }); }
  /* Lücke für die Definitionsmenge: eine oder zwei ausgeschlossene Zahlen, Reihenfolge egal. */
  function dFeld(aus, nach){
    var sorted = aus.slice().sort(function(a, b){ return a - b; });
    var tex = '\\mathbb{D} = \\mathbb{R} \\setminus \\{' + sorted.map(tz).join(';\\ ') + '\\}';
    if (aus.length === 1) return { muster: '\\(\\mathbb D = \\mathbb R \\setminus \\{\\) {p} \\(\\}\\)', beispiel: { p: aus[0] }, nach: nach, op: tex,
      pruef: function(e){ return gl(e.p, aus[0]) ? null : (aus[0] !== 0 && gl(e.p, -aus[0])) ? 'Vorzeichen: Setz den Nenner gleich null und löse nach \\(x\\) auf.' : 'Für welche Zahl wird der Nenner null?'; } };
    return { muster: '\\(\\mathbb D = \\mathbb R \\setminus \\{\\) {p} \\(;\\) {q} \\(\\}\\)', beispiel: { p: aus[0], q: aus[1] }, nach: nach, op: tex,
      pruef: function(e){
        if (gleichM([e.p, e.q], aus)) return null;
        if (!gleichM(aus, aus.map(function(v){ return -v; })) && gleichM([e.p, e.q], aus.map(function(v){ return -v; }))) return 'Vorzeichen: Setz jeden Nenner gleich null und löse nach \\(x\\) auf.';
        if (aus.some(function(v){ return gl(v, e.p) || gl(v, e.q); })) return 'Eine Zahl stimmt. Setz auch den anderen Nenner gleich null.';
        return 'Für welche Zahlen wird ein Nenner null? Jeder Nenner gibt eine.'; } };
  }
  /* Lücke für zwei Kandidaten x₁, x₂ einer quadratischen Gleichung (Reihenfolge egal). */
  function kFeld(r1, r2, nach, op){
    return { muster: '\\(x_1 = \\) {p} \\(,\\ x_2 = \\) {q}', beispiel: { p: r1, q: r2 }, nach: nach, op: op || '\\text{Zweiklammeransatz}',
      pruef: function(e){
        if (gleichM([e.p, e.q], [r1, r2])) return null;
        if (r1 !== -r2 && gleichM([e.p, e.q], [-r1, -r2])) return 'Vorzeichen: Aus \\((x - x_1)(x - x_2) = 0\\) liest du \\(x_1\\) und \\(x_2\\) ab. Prüf mit Summe und Produkt.';
        return 'Gesucht sind zwei Zahlen mit der Summe \\(' + tz(r1 + r2) + '\\) und dem Produkt \\(' + tz(r1 * r2) + '\\) (oder die Mitternachtsformel).'; } };
  }

  /* ---------- Kapitel 3: zwei Wurzeln ---------- */
  umformerSim('sim3', [
    { text: 'Löse \\(\\sqrt{3x - 2} = \\sqrt{x + 6}\\).', k: {
      a: { z: '\\sqrt{3x - 2} = \\sqrt{x + 6}', w: [
        ['beide Seiten quadrieren', 'b', '\\mid (\\ldots)^2'],
        ['aus jedem Glied die Wurzel ziehen: \\(\\sqrt{3x} - \\sqrt{2} = \\sqrt{x} + \\sqrt{6}\\)', '!Aus einer Summe oder Differenz zieht man nicht gliedweise die Wurzel: \\(\\sqrt{9 + 16} = 5\\), aber \\(\\sqrt{9} + \\sqrt{16} = 7\\).'],
        ['\\(\\mid -\\sqrt{x + 6}\\)', '?Erlaubt, aber dann stehen beide Wurzeln auf einer Seite, und ihr Quadrat hätte ein Mittelglied. Hier steht schon je eine Wurzel pro Seite.']] },
      b: { z: '3x - 2 = x + 6', frage: 'Löse nach \\(x\\) auf:', feld: { muster: '\\(x = \\) {x}', soll: { x: 4 }, nach: 'c', op: '\\mid -x + 2,\\ :2',
        fehler: [[{ x: 2 }, 'Bring \\(x\\) nach links und die Zahlen nach rechts: \\(2x = 8\\).']], tipp: 'Ordnen: \\(x\\) nach links, Zahlen nach rechts.' } },
      c: { z: 'x = 4', frage: 'Probe in der Ausgangsgleichung: Was gibt \\(x = 4\\)?', w: [
        ['links \\(\\sqrt{10}\\), rechts \\(\\sqrt{10}\\) — aber \\(\\sqrt{10}\\) geht nicht auf, also keine Lösung', '!Die Wurzel muss nicht aufgehen. Es zählt: Beide Radikanden sind nicht negativ, und beide Seiten sind gleich.'],
        ['links \\(\\sqrt{10}\\), rechts \\(\\sqrt{10}\\): stimmt', 'd', '\\text{Probe}'],
        ['Die Probe braucht es hier nicht.', OHNE_PROBE]] },
      d: { z: '\\sqrt{10} = \\sqrt{10}\\ \\checkmark', frage: L_PROBE, L: [4] } } },
    { text: 'Löse \\(\\sqrt{2x - 9} = \\sqrt{x - 5}\\).', k: {
      a: { z: '\\sqrt{2x - 9} = \\sqrt{x - 5}', w: [
        ['beide Seiten quadrieren', 'b', '\\mid (\\ldots)^2'],
        ['die Wurzeln kürzen sich weg: \\(2x - 9 = x - 5\\), ohne Probe weiter', OHNE_PROBE]] },
      b: { z: '2x - 9 = x - 5', frage: 'Löse nach \\(x\\) auf:', feld: { muster: '\\(x = \\) {x}', soll: { x: 4 }, nach: 'c', op: '\\mid -x + 9',
        fehler: [[{ x: -4 }, 'Vorzeichen: \\(-5 + 9 = 4\\).'], [{ x: 14 }, 'Vorzeichen: \\(-5 + 9\\), nicht \\(5 + 9\\).']], tipp: 'Ordnen: \\(x\\) nach links, Zahlen nach rechts.' } },
      c: { z: 'x = 4', frage: 'Probe in der Ausgangsgleichung: Was gibt \\(x = 4\\)?', w: [
        ['links \\(\\sqrt{-1}\\), rechts \\(\\sqrt{-1}\\): gleich, also Lösung', '!Eine Quadratwurzel aus einer negativen Zahl gibt es in \\(\\mathbb{R}\\) nicht: Die beiden Seiten haben gar keinen Wert.'],
        ['\\(8 - 9 = 4 - 5\\): stimmt', '!Das ist die Probe in der quadrierten Gleichung. Setz in die Ausgangsgleichung ein, mit den Wurzeln.'],
        ['Der Radikand links ist \\(2 \\cdot 4 - 9 = -1\\): Die Wurzel ist nicht definiert.', 'd', '\\text{Probe}']] },
      d: { z: '2 \\cdot 4 - 9 = -1 \\lt 0:\\ \\text{nicht definiert}', frage: L_PROBE, L: [],
        Lfalsch: [[[4], '\\(4\\) ist nur ein Kandidat der quadrierten Gleichung. In der Ausgangsgleichung sind die Wurzeln für \\(x = 4\\) nicht definiert: Scheinlösung.']] } } },
    { text: 'Löse \\(5\\sqrt{x + 1} = 12 + 2\\sqrt{x + 1}\\).', k: {
      a: { z: '5\\sqrt{x + 1} = 12 + 2\\sqrt{x + 1}', w: [
        ['sofort quadrieren: \\(25(x + 1) = 144 + 4(x + 1)\\)', '!Rechts steht eine Summe. ' + MITTEL + ' Einfacher: zuerst die gleichen Wurzeln zusammenfassen.'],
        ['\\(\\mid -2\\sqrt{x + 1}\\): gleiche Wurzeln zusammenfassen', 'b', '\\mid -2\\sqrt{x + 1}'],
        ['\\(\\mid :5\\)', '?Erlaubt, bringt aber Brüche. Behandle \\(\\sqrt{x + 1}\\) wie eine Variable und bring beide Wurzelglieder auf eine Seite.']] },
      b: { z: '3\\sqrt{x + 1} = 12', w: [
        ['quadrieren: \\(3(x + 1) = 144\\)', '!Auch die \\(3\\) wird quadriert: \\((3\\sqrt{x + 1})^2 = 9(x + 1)\\).'],
        ['\\(\\mid :3\\), dann quadrieren', 'c', '\\mid :3'],
        ['quadrieren: \\(9(x + 1) = 144\\)', 'c2', '\\mid (\\ldots)^2']] },
      c: { z: '\\sqrt{x + 1} = 4', frage: 'Quadriere beide Seiten:', feld: { muster: '\\(x + 1 = \\) {r}', soll: { r: 16 }, nach: 'e', op: '\\mid (\\ldots)^2',
        fehler: [[{ r: 8 }, 'Quadrieren heisst mit sich selbst multiplizieren: \\(4 \\cdot 4\\), nicht \\(4 \\cdot 2\\).'], [{ r: 2 }, 'Du hast die Wurzel gezogen. Hier wird quadriert.'], [{ r: 4 }, 'Auch die rechte Seite wird quadriert.']], tipp: 'Rechts steht \\(4^2\\).' } },
      c2: { z: '9(x + 1) = 144', frage: 'Teile durch \\(9\\):', feld: { muster: '\\(x + 1 = \\) {r}', soll: { r: 16 }, nach: 'e', op: '\\mid :9', tipp: '\\(144 : 9\\) — denk an \\(12 \\cdot 12\\) und \\(3 \\cdot 3\\).' } },
      e: { z: 'x + 1 = 16', frage: 'Löse nach \\(x\\) auf:', feld: { muster: '\\(x = \\) {x}', soll: { x: 15 }, nach: 'f', op: '\\mid -1', fehler: [[{ x: 17 }, 'Die \\(1\\) wird abgezogen.']], tipp: 'Zieh auf beiden Seiten \\(1\\) ab.' } },
      f: { z: 'x = 15', frage: 'Probe in der Ausgangsgleichung:', w: [
        ['links \\(5 \\cdot 16 = 80\\), rechts \\(12 + 2 \\cdot 16 = 44\\): stimmt nicht', '!\\(\\sqrt{15 + 1} = \\sqrt{16} = 4\\), nicht \\(16\\).'],
        ['links \\(5 \\cdot 4 = 20\\), rechts \\(12 + 2 \\cdot 4 = 20\\): stimmt', 'g', '\\text{Probe}']] },
      g: { z: '20 = 20\\ \\checkmark', frage: L_PROBE, L: [15] } } },
    { text: 'Löse \\(\\sqrt{x + 9} - \\sqrt{x} = 1\\).', k: {
      a: { z: '\\sqrt{x + 9} - \\sqrt{x} = 1', w: [
        ['\\(\\mid +\\sqrt{x}\\): eine Wurzel allein stellen', 'b', '\\mid +\\sqrt{x}'],
        ['sofort quadrieren: \\(x + 9 - x = 1\\)', '!' + MITTEL + ' Dein Ergebnis wäre \\(9 = 1\\). Stell zuerst eine Wurzel allein.'],
        ['sofort quadrieren, mit Mittelglied', '?Richtig gerechnet bleibt dann \\(2\\sqrt{x + 9}\\,\\sqrt{x}\\) stehen — eine Wurzel aus einem Produkt. Einfacher: erst eine Wurzel allein stellen.']] },
      b: { z: '\\sqrt{x + 9} = 1 + \\sqrt{x}', frage: 'Quadriere beide Seiten. Rechts steht eine Summe: binomische Formel.',
        feld: { muster: '\\(x + 9 = 1 + \\) {m} \\(\\sqrt x + x\\)', soll: { m: 2 }, nach: 'c', op: '\\mid (\\ldots)^2',
          fehler: [[{ m: 0 }, 'Das Mittelglied fehlt nicht: \\((1 + \\sqrt{x})^2 = 1 + 2 \\cdot 1 \\cdot \\sqrt{x} + x\\).'], [{ m: 1 }, 'Das Mittelglied ist das <b>doppelte</b> Produkt.']], tipp: 'Mittelglied: \\(2 \\cdot 1 \\cdot \\sqrt{x}\\).' } },
      c: { z: 'x + 9 = 1 + 2\\sqrt{x} + x', w: [
        ['nochmals quadrieren, so wie es dasteht', '?Geht, aber rechts stehen dann drei Glieder. Stell zuerst die Wurzel allein.'],
        ['\\(\\mid -x - 1\\), dann \\(:2\\): die Wurzel allein stellen', 'd', '\\mid -x - 1,\\ :2']] },
      d: { z: '\\sqrt{x} = 4', frage: 'Quadriere nochmals:', feld: { muster: '\\(x = \\) {x}', soll: { x: 16 }, nach: 'e', op: '\\mid (\\ldots)^2',
        fehler: [[{ x: 2 }, 'Du hast die Wurzel gezogen. Hier wird quadriert.'], [{ x: 8 }, 'Quadrieren: \\(4 \\cdot 4\\), nicht \\(4 \\cdot 2\\).']], tipp: 'Rechts steht \\(4^2\\).' } },
      e: { z: 'x = 16', frage: 'Probe in der Ausgangsgleichung:', w: [
        ['\\(\\sqrt{25 - 16} = \\sqrt{9} = 3\\): stimmt nicht', '!Die Differenz zweier Wurzeln ist nicht die Wurzel der Differenz. Zieh jede Wurzel einzeln.'],
        ['\\(\\sqrt{25} - \\sqrt{16} = 5 - 4 = 1\\): stimmt', 'f', '\\text{Probe}']] },
      f: { z: '5 - 4 = 1\\ \\checkmark', frage: L_PROBE, L: [16] } } },
    { text: 'Löse \\(\\sqrt{x + 7} + \\sqrt{x} = 1\\).', k: {
      a: { z: '\\sqrt{x + 7} + \\sqrt{x} = 1', w: [
        ['sofort quadrieren: \\(x + 7 + x = 1\\)', '!' + MITTEL + ' Stell zuerst eine Wurzel allein.'],
        ['\\(\\mid -\\sqrt{x}\\): eine Wurzel allein stellen', 'b', '\\mid -\\sqrt{x}']] },
      b: { z: '\\sqrt{x + 7} = 1 - \\sqrt{x}', frage: 'Quadriere beide Seiten. Rechts steht eine Differenz: binomische Formel.',
        feld: { muster: '\\(x + 7 = 1 - \\) {m} \\(\\sqrt x + x\\)', soll: { m: 2 }, nach: 'c', op: '\\mid (\\ldots)^2',
          fehler: [[{ m: 0 }, 'Das Mittelglied fehlt nicht: \\((1 - \\sqrt{x})^2 = 1 - 2 \\cdot 1 \\cdot \\sqrt{x} + x\\).'], [{ m: 1 }, 'Das Mittelglied ist das <b>doppelte</b> Produkt.']], tipp: 'Mittelglied: \\(2 \\cdot 1 \\cdot \\sqrt{x}\\).' } },
      c: { z: 'x + 7 = 1 - 2\\sqrt{x} + x', frage: 'Stell die Wurzel allein (\\(\\mid -x - 1\\), dann \\(: (-2)\\)):',
        feld: { muster: '\\(\\sqrt x = \\) {w}', soll: { w: -3 }, nach: 'd', op: '\\mid -x - 1,\\ :(-2)',
          fehler: [[{ w: 3 }, 'Vorzeichen: \\(6 = -2\\sqrt{x}\\), geteilt durch \\(-2\\).'], [{ w: 6 }, 'Noch durch \\(-2\\) teilen.'], [{ w: -4 }, '\\(7 - 1 = 6\\).']], tipp: 'Nach \\(\\mid -x - 1\\) steht \\(6 = -2\\sqrt{x}\\).' } },
      d: { z: '\\sqrt{x} = -3', frage: 'Was jetzt?', w: [
        ['quadrieren: \\(x = 9\\), also \\(\\mathbb{L} = \\{9\\}\\)', '!Probe mit \\(9\\): \\(\\sqrt{16} + \\sqrt{9} = 7\\), nicht \\(1\\). Schau die Zeile \\(\\sqrt{x} = -3\\) an: Kann eine Wurzel negativ sein?'],
        ['\\(x = -9\\)', '!\\(\\sqrt{-9}\\) gibt es in \\(\\mathbb{R}\\) nicht. Schau die Zeile \\(\\sqrt{x} = -3\\) an: Kann eine Wurzel negativ sein?'],
        ['Eine Wurzel ist nie negativ: Hier endet die Rechnung.', 'e', '\\sqrt{x} \\geq 0']] },
      e: { z: '\\text{Widerspruch}', frage: L_PROBE, L: [],
        Lfalsch: [[[9], '\\(9\\) ist eine Scheinlösung: \\(\\sqrt{16} + \\sqrt{9} = 7\\), nicht \\(1\\).']] } } },
    { text: 'Löse \\(\\sqrt{2x + 1} - \\sqrt{x - 3} = 2\\).', k: {
      a: { z: '\\sqrt{2x + 1} - \\sqrt{x - 3} = 2', w: [
        ['\\(\\mid +\\sqrt{x - 3}\\): eine Wurzel allein stellen', 'b', '\\mid +\\sqrt{x - 3}'],
        ['sofort quadrieren: \\(2x + 1 - (x - 3) = 4\\)', '!' + MITTEL + ' Stell zuerst eine Wurzel allein.']] },
      b: { z: '\\sqrt{2x + 1} = 2 + \\sqrt{x - 3}', frage: 'Quadriere beide Seiten (rechts: binomische Formel):',
        feld: { muster: '\\(2x + 1 = 4 + \\) {m} \\(\\sqrt{x - 3} + x - 3\\)', soll: { m: 4 }, nach: 'c', op: '\\mid (\\ldots)^2',
          fehler: [[{ m: 2 }, 'Das doppelte Produkt: \\(2 \\cdot 2 \\cdot \\sqrt{x - 3}\\).'], [{ m: 0 }, 'Das Mittelglied fehlt nicht: \\(2 \\cdot 2 \\cdot \\sqrt{x - 3}\\).']], tipp: 'Mittelglied: \\(2 \\cdot 2 \\cdot \\sqrt{x - 3}\\).' } },
      c: { z: '2x + 1 = 4 + 4\\sqrt{x - 3} + x - 3', frage: 'Stell die Wurzel allein (\\(\\mid -x - 1\\)). Was bleibt?', w: [
        ['\\(x + 2 = 4\\sqrt{x - 3}\\)', '!Rechts ist \\(4 - 3 = 1\\). Also wird auf beiden Seiten \\(1\\) abgezogen, nicht addiert.'],
        ['\\(x = 4\\sqrt{x - 3}\\)', 'd', '\\mid -x - 1'],
        ['\\(x = \\sqrt{x - 3}\\)', '!Die \\(4\\) vor der Wurzel bleibt stehen.']] },
      d: { z: 'x = 4\\sqrt{x - 3}', frage: 'Quadriere nochmals und multipliziere aus:',
        feld: { muster: '\\(x^2 = \\) {a} \\(x - \\) {b}', soll: { a: 16, b: 48 }, nach: 'e', op: '\\mid (\\ldots)^2,\\ -16x + 48',
          fehler: [[{ a: 4, b: 12 }, 'Auch die \\(4\\) wird quadriert: \\((4\\sqrt{x - 3})^2 = 16(x - 3)\\).'], [{ a: 16, b: 3 }, 'Klammer ausmultiplizieren: \\(16 \\cdot (x - 3) = 16x - 48\\).']], tipp: '\\((4\\sqrt{x - 3})^2 = 16 \\cdot (x - 3)\\).' } },
      e: { z: 'x^2 - 16x + 48 = 0', frage: 'Löse die quadratische Gleichung:', feld: kFeld(4, 12, 'f') },
      f: { z: 'x_1 = 4,\\quad x_2 = 12', frage: 'Probe mit beiden Kandidaten in der Ausgangsgleichung:', w: [
        ['nur \\(12\\) stimmt', '!Setz auch \\(4\\) ein: \\(\\sqrt{9} - \\sqrt{1}\\).'],
        ['nur \\(4\\) stimmt', '!Setz auch \\(12\\) ein: \\(\\sqrt{25} - \\sqrt{9}\\).'],
        ['beide stimmen: \\(3 - 1 = 2\\) und \\(5 - 3 = 2\\)', 'g', '\\text{Probe}']] },
      g: { z: '3 - 1 = 2\\ \\checkmark \\qquad 5 - 3 = 2\\ \\checkmark', frage: L_PROBE, L: [4, 12] } } }
  ]);

  /* ---------- Kapitel 4: Bruchgleichungen, die auf eine lineare Gleichung führen ---------- */
  umformerSim('sim4', [
    { text: 'Löse \\(\\dfrac{5}{x + 2} = \\dfrac{3}{x - 4}\\).', k: {
      a: { z: '\\dfrac{5}{x + 2} = \\dfrac{3}{x - 4}', frage: D_FRAGE, feld: dFeld([-2, 4], 'a1') },
      a1: { z: null, frage: 'Multipliziere mit dem Hauptnenner \\((x + 2)(x - 4)\\) und kürze. Was bleibt?', w: [
        ['\\(5(x + 2) = 3(x - 4)\\)', '!Links kürzt sich \\(x + 2\\) weg. Übrig bleibt der <b>andere</b> Faktor des Hauptnenners.'],
        ['\\(5(x - 4) = 3(x + 2)\\)', 'b', '\\mid \\cdot (x + 2)(x - 4)'],
        ['\\(5 = 3\\)', '!Die Nenner sind verschieden: Nach dem Kürzen bleibt auf jeder Seite ein Faktor stehen.']] },
      b: { z: '5(x - 4) = 3(x + 2)', frage: 'Multipliziere aus und löse nach \\(x\\) auf:', feld: { muster: '\\(x = \\) {x}', soll: { x: 13 }, nach: 'c', op: '\\text{ausmultiplizieren, ordnen}',
        fehler: [[{ x: 3 }, 'Die Zahl vor der Klammer trifft beide Glieder: \\(5 \\cdot (x - 4) = 5x - 20\\).'], [{ x: -13 }, 'Vorzeichen: \\(5x - 20 = 3x + 6\\).'], [{ x: 7 }, '\\(6 + 20 = 26\\), nicht \\(14\\).']], tipp: '\\(5x - 20 = 3x + 6\\).' } },
      c: { z: 'x = 13', frage: L_FRAGE, L: [13], probe: '\\tfrac{5}{15} = \\tfrac{1}{3},\\ \\tfrac{3}{9} = \\tfrac{1}{3}\\ \\checkmark' } } },
    { text: 'Löse \\(\\dfrac{3x - 1}{x + 2} = 2 - \\dfrac{7}{x + 2}\\).', k: {
      a: { z: '\\dfrac{3x - 1}{x + 2} = 2 - \\dfrac{7}{x + 2}', frage: D_FRAGE, feld: dFeld([-2], 'a1') },
      a1: { z: null, frage: 'Womit multiplizierst du beide Seiten?', w: [
        ['mit \\((x + 2)^2\\)', '?Nicht nötig: Beide Brüche haben denselben Nenner. Einmal \\(x + 2\\) genügt.'],
        ['mit \\(x + 2\\)', 'a2', '\\mid \\cdot (x + 2)']] },
      a2: { z: null, frage: 'Was steht nach dem Multiplizieren da?', w: [
        ['\\(3x - 1 = 2 - 7\\)', '!Jedes Glied wird multipliziert — auch die \\(2\\), die kein Bruch ist.'],
        ['\\(3x - 1 = 2(x + 2) - 7\\)', 'b']] },
      b: { z: '3x - 1 = 2(x + 2) - 7', frage: 'Löse die Klammer auf und löse nach \\(x\\) auf:', feld: { muster: '\\(x = \\) {x}', soll: { x: -2 }, nach: 'c', op: '\\text{ausmultiplizieren, ordnen}',
        fehler: [[{ x: -4 }, 'Rechne nach: \\(2 \\cdot (x + 2) = 2x + 4\\), und \\(-3 + 1 = -2\\).'], [{ x: 2 }, 'Vorzeichen: \\(3x - 1 = 2x - 3\\).']], tipp: '\\(3x - 1 = 2x - 3\\).' } },
      c: { z: 'x = -2', frage: L_FRAGE, L: [],
        Lfalsch: [[[-2], '\\(-2\\) ist ausgeschlossen: Beide Brüche hätten den Nenner \\(0\\). Der Kandidat ist eine Scheinlösung.']] } } },
    { text: 'Löse \\(\\dfrac{3}{x} + \\dfrac{1}{2} = \\dfrac{5}{x}\\).', k: {
      a: { z: '\\dfrac{3}{x} + \\dfrac{1}{2} = \\dfrac{5}{x}', frage: D_FRAGE, feld: dFeld([0], 'a1') },
      a1: { z: null, frage: 'Womit multiplizierst du beide Seiten?', w: [
        ['mit \\(2 + x\\)', '!Der Hauptnenner ist ein Produkt, das jeden Nenner als Faktor enthält — keine Summe.'],
        ['mit \\(x\\)', 'b2', '\\mid \\cdot x', 'Geht auch: Es bleibt der Bruch \\(\\tfrac{x}{2}\\) stehen. Mit dem Hauptnenner \\(2x\\) wären alle Brüche weg.'],
        ['mit dem Hauptnenner \\(2x\\)', 'b', '\\mid \\cdot 2x']] },
      b: { z: '6 + x = 10', frage: 'Löse nach \\(x\\) auf:', feld: { muster: '\\(x = \\) {x}', soll: { x: 4 }, nach: 'c', op: '\\mid -6', fehler: [[{ x: 16 }, 'Die \\(6\\) wird abgezogen.']], tipp: 'Zieh auf beiden Seiten \\(6\\) ab.' } },
      b2: { z: '3 + \\dfrac{x}{2} = 5', frage: 'Löse nach \\(x\\) auf:', feld: { muster: '\\(x = \\) {x}', soll: { x: 4 }, nach: 'c', op: '\\mid -3,\\ \\cdot 2', fehler: [[{ x: 1 }, '\\(\\tfrac{x}{2} = 2\\): mit \\(2\\) multiplizieren, nicht teilen.']], tipp: '\\(\\tfrac{x}{2} = 2\\).' } },
      c: { z: 'x = 4', frage: L_FRAGE, L: [4], probe: '\\tfrac{3}{4} + \\tfrac{1}{2} = \\tfrac{5}{4}\\ \\checkmark' } } },
    { text: 'Löse \\(\\dfrac{x}{x + 1} - 2 = \\dfrac{3}{x + 1}\\).', k: {
      a: { z: '\\dfrac{x}{x + 1} - 2 = \\dfrac{3}{x + 1}', frage: D_FRAGE, feld: dFeld([-1], 'a1') },
      a1: { z: null, frage: 'Multipliziere mit \\(x + 1\\). Was steht dann da?', w: [
        ['\\(x - 2 = 3\\)', '!Jedes Glied wird multipliziert — auch die \\(2\\), die kein Bruch ist.'],
        ['\\(x - 2(x + 1) = 3\\)', 'b', '\\mid \\cdot (x + 1)'],
        ['\\(x - 2x + 1 = 3\\)', '!Die \\(2\\) wird mit der ganzen Klammer multipliziert: \\(2(x + 1)\\).']] },
      b: { z: 'x - 2(x + 1) = 3', frage: 'Löse die Klammer auf und löse nach \\(x\\) auf:', feld: { muster: '\\(x = \\) {x}', soll: { x: -5 }, nach: 'c', op: '\\text{ausmultiplizieren, ordnen}',
        fehler: [[{ x: -1 }, 'Vorzeichen: \\(-2(x + 1) = -2x - 2\\).'], [{ x: 5 }, '\\(-x = 5\\): noch das Vorzeichen drehen.']], tipp: '\\(x - 2x - 2 = 3\\).' } },
      c: { z: 'x = -5', frage: L_FRAGE, L: [-5], probe: '\\tfrac{-5}{-4} - 2 = -\\tfrac{3}{4},\\ \\tfrac{3}{-4} = -\\tfrac{3}{4}\\ \\checkmark' } } },
    { text: 'Löse \\(\\dfrac{x + 2}{x - 2} = \\dfrac{x + 5}{x}\\).', k: {
      a: { z: '\\dfrac{x + 2}{x - 2} = \\dfrac{x + 5}{x}', frage: D_FRAGE, feld: dFeld([2, 0], 'a1') },
      a1: { z: null, frage: 'Multipliziere mit dem Hauptnenner \\(x(x - 2)\\) und kürze. Was bleibt?', w: [
        ['\\(x(x + 2) = (x + 5)(x - 2)\\)', 'b', '\\mid \\cdot x(x - 2)'],
        ['\\((x + 2)(x - 2) = x(x + 5)\\)', '!Links kürzt sich \\(x - 2\\) weg. Der Zähler \\(x + 2\\) trifft den <b>anderen</b> Faktor, also \\(x\\).'],
        ['\\(x + 2 = x + 5\\)', '!Die Nenner sind verschieden: Nach dem Kürzen bleibt auf jeder Seite ein Faktor stehen.']] },
      b: { z: 'x(x + 2) = (x + 5)(x - 2)', frage: 'Multipliziere beide Seiten aus:', feld: { muster: '\\(x^2 + 2x = x^2 + \\) {m} \\(x - \\) {n}', soll: { m: 3, n: 10 }, nach: 'c', op: '\\text{ausmultiplizieren}',
        fehler: [[{ m: 7, n: 10 }, '\\(-2x + 5x = 3x\\).'], [{ m: 3, n: -10 }, 'Vor der Lücke steht schon das Minus: \\(5 \\cdot (-2) = -10\\).']], tipp: '\\((x + 5)(x - 2) = x^2 - 2x + 5x - 10\\).' } },
      c: { z: 'x^2 + 2x = x^2 + 3x - 10', frage: 'Die \\(x^2\\) heben sich weg. Löse nach \\(x\\) auf:', feld: { muster: '\\(x = \\) {x}', soll: { x: 10 }, nach: 'd', op: '\\mid -x^2 - 3x,\\ \\cdot (-1)', fehler: [[{ x: -10 }, '\\(-x = -10\\): noch das Vorzeichen drehen.'], [{ x: 2 }, '\\(2x - 3x = -x\\).']], tipp: '\\(-x = -10\\).' } },
      d: { z: 'x = 10', frage: L_FRAGE, L: [10], probe: '\\tfrac{12}{8} = \\tfrac{3}{2},\\ \\tfrac{15}{10} = \\tfrac{3}{2}\\ \\checkmark' } } }
  ]);

  /* ---------- Kapitel 5: Bruchgleichungen, die auf eine quadratische Gleichung führen ---------- */
  umformerSim('sim5', [
    { text: 'Löse \\(\\dfrac{15}{x} = x - 2\\).', k: {
      a: { z: '\\dfrac{15}{x} = x - 2', frage: D_FRAGE, feld: dFeld([0], 'a1') },
      a1: { z: null, frage: 'Multipliziere mit \\(x\\). Was steht dann da?', w: [
        ['\\(15 = x - 2x\\)', '!\\(x \\cdot x = x^2\\).'],
        ['\\(15 = x^2 - 2\\)', '!Jedes Glied wird multipliziert — auch \\(-2\\).'],
        ['\\(15 = x^2 - 2x\\)', 'b', '\\mid \\cdot x']] },
      b: { z: '15 = x^2 - 2x', w: [
        ['auf beiden Seiten die Wurzel ziehen', '!Es gibt ein Glied mit \\(x\\): Wurzelziehen geht nur bei \\(x^2 = \\text{Zahl}\\). Bring alles auf eine Seite.'],
        ['alles auf eine Seite: \\(x^2 - 2x - 15 = 0\\)', 'c', '\\mid -15']] },
      c: { z: 'x^2 - 2x - 15 = 0', frage: 'Löse die quadratische Gleichung:', feld: kFeld(-3, 5, 'd') },
      d: { z: 'x_1 = -3,\\quad x_2 = 5', frage: L_FRAGE, L: [-3, 5], probe: '\\tfrac{15}{-3} = -5 = -3 - 2\\ \\checkmark \\qquad \\tfrac{15}{5} = 3 = 5 - 2\\ \\checkmark' } } },
    { text: 'Löse \\(\\dfrac{x + 3}{x - 1} = x\\).', k: {
      a: { z: '\\dfrac{x + 3}{x - 1} = x', frage: D_FRAGE, feld: dFeld([1], 'a1') },
      a1: { z: null, frage: 'Wie weiter?', w: [
        ['kürzen: \\(\\dfrac{3}{-1} = x\\)', '!Aus Summen kürzt man nicht: \\(x\\) ist oben und unten ein Summand, kein Faktor.'],
        ['mit \\(x - 1\\) multiplizieren: \\(x + 3 = x - 1\\)', '!Rechts steht \\(x\\): mal \\((x - 1)\\) gibt \\(x(x - 1)\\).'],
        ['mit \\(x - 1\\) multiplizieren: \\(x + 3 = x(x - 1)\\)', 'b', '\\mid \\cdot (x - 1)']] },
      b: { z: 'x + 3 = x^2 - x', frage: 'Bring alles auf eine Seite:', feld: { muster: '\\(x^2 - \\) {m} \\(x - \\) {n} \\(= 0\\)', soll: { m: 2, n: 3 }, nach: 'c', op: '\\mid -x - 3',
        fehler: [[{ m: 0, n: 3 }, '\\(-x - x = -2x\\).'], [{ m: 2, n: -3 }, 'Vor der Lücke steht schon das Minus.']], tipp: 'Zieh auf beiden Seiten \\(x\\) und \\(3\\) ab.' } },
      c: { z: 'x^2 - 2x - 3 = 0', frage: 'Löse die quadratische Gleichung:', feld: kFeld(-1, 3, 'd') },
      d: { z: 'x_1 = -1,\\quad x_2 = 3', frage: L_FRAGE, L: [-1, 3], probe: '\\tfrac{2}{-2} = -1\\ \\checkmark \\qquad \\tfrac{6}{2} = 3\\ \\checkmark' } } },
    { text: 'Löse \\(\\dfrac{x^2}{x - 3} = \\dfrac{x + 6}{x - 3}\\).', k: {
      a: { z: '\\dfrac{x^2}{x - 3} = \\dfrac{x + 6}{x - 3}', frage: D_FRAGE, feld: dFeld([3], 'a1') },
      a1: { z: null, frage: 'Wie weiter?', w: [
        ['mit \\(x - 3\\) multiplizieren', 'b', '\\mid \\cdot (x - 3)'],
        ['kürzen: \\(x^2\\) gegen \\(x\\)', '!Über das Gleichheitszeichen hinweg wird nicht gekürzt. Multipliziere beide Seiten mit dem Nenner.']] },
      b: { z: 'x^2 = x + 6', frage: 'Bring alles auf eine Seite:', feld: { muster: '\\(x^2 - \\) {m} \\(x - \\) {n} \\(= 0\\)', soll: { m: 1, n: 6 }, nach: 'c', op: '\\mid -x - 6', fehler: [[{ m: 1, n: -6 }, 'Vor der Lücke steht schon das Minus.']], tipp: 'Zieh auf beiden Seiten \\(x\\) und \\(6\\) ab.' } },
      c: { z: 'x^2 - x - 6 = 0', frage: 'Löse die quadratische Gleichung:', feld: kFeld(-2, 3, 'd') },
      d: { z: 'x_1 = -2,\\quad x_2 = 3', frage: L_FRAGE, L: [-2],
        Lfalsch: [[[-2, 3], '\\(3\\) ist ausgeschlossen: Die Nenner wären \\(0\\). Nur der andere Kandidat ist eine Lösung.'], [[3], 'Genau umgekehrt: \\(3\\) ist ausgeschlossen, \\(-2\\) liegt in \\(\\mathbb{D}\\).'], [[], 'Verboten ist nur \\(3\\). Der andere Kandidat liegt in \\(\\mathbb{D}\\).']] } } },
    { text: 'Löse \\(\\dfrac{3}{x - 2} + \\dfrac{2}{x + 2} = \\dfrac{x^2 + 8}{x^2 - 4}\\).', k: {
      a: { z: '\\dfrac{3}{x - 2} + \\dfrac{2}{x + 2} = \\dfrac{x^2 + 8}{x^2 - 4}', frage: 'Faktorisiere den Nenner rechts: \\(x^2 - 4 = (x - 2)(x + 2)\\). Für welche Zahlen wird ein Nenner null?', feld: dFeld([-2, 2], 'a1') },
      a1: { z: null, frage: 'Womit multiplizierst du beide Seiten?', w: [
        ['mit \\((x - 2)(x + 2)(x^2 - 4)\\)', '?Das ist zu viel: \\(x^2 - 4\\) ist schon \\((x - 2)(x + 2)\\). Der Hauptnenner enthält jeden Faktor nur so oft wie nötig.'],
        ['mit dem Hauptnenner \\((x - 2)(x + 2)\\)', 'b', '\\mid \\cdot (x - 2)(x + 2)'],
        ['mit \\(x - 2\\)', '?Dann bleiben zwei Brüche mit dem Nenner \\(x + 2\\) stehen. Nimm den ganzen Hauptnenner.']] },
      b: { z: '3(x + 2) + 2(x - 2) = x^2 + 8', frage: 'Fasse die linke Seite zusammen:', feld: { muster: '{m} \\(x + \\) {n} \\(= x^2 + 8\\)', soll: { m: 5, n: 2 }, nach: 'c', op: '\\text{ausmultiplizieren}',
        fehler: [[{ m: 5, n: 10 }, '\\(2 \\cdot (-2) = -4\\).'], [{ m: 5, n: 0 }, '\\(3 \\cdot 2 = 6\\) und \\(2 \\cdot (-2) = -4\\).']], tipp: '\\(3x + 6 + 2x - 4\\).' } },
      c: { z: '5x + 2 = x^2 + 8', frage: 'Bring alles auf eine Seite:', feld: { muster: '\\(x^2 - \\) {m} \\(x + \\) {n} \\(= 0\\)', soll: { m: 5, n: 6 }, nach: 'd', op: '\\mid -5x - 2', fehler: [[{ m: 5, n: 10 }, '\\(8 - 2 = 6\\).']], tipp: 'Zieh auf beiden Seiten \\(5x\\) und \\(2\\) ab.' } },
      d: { z: 'x^2 - 5x + 6 = 0', frage: 'Löse die quadratische Gleichung:', feld: kFeld(2, 3, 'e') },
      e: { z: 'x_1 = 2,\\quad x_2 = 3', frage: L_FRAGE, L: [3],
        Lfalsch: [[[2, 3], '\\(2\\) ist ausgeschlossen: Zwei Nenner wären \\(0\\). Nur der andere Kandidat ist eine Lösung.'], [[2], 'Genau umgekehrt: \\(2\\) ist ausgeschlossen, \\(3\\) liegt in \\(\\mathbb{D}\\).'], [[], 'Verboten sind nur \\(-2\\) und \\(2\\). Der andere Kandidat liegt in \\(\\mathbb{D}\\).']],
        probe: '\\tfrac{3}{1} + \\tfrac{2}{5} = \\tfrac{17}{5}\\ \\checkmark' } } },
    { text: 'Löse \\(\\dfrac{12}{x - 1} - \\dfrac{12}{x} = 1\\).', k: {
      a: { z: '\\dfrac{12}{x - 1} - \\dfrac{12}{x} = 1', frage: D_FRAGE, feld: dFeld([1, 0], 'a1') },
      a1: { z: null, frage: 'Multipliziere mit dem Hauptnenner \\(x(x - 1)\\). Was steht dann da?', w: [
        ['\\(12x - 12(x - 1) = 1\\)', '!Auch die rechte Seite wird multipliziert: \\(1 \\cdot x(x - 1)\\).'],
        ['\\(12x - 12(x - 1) = x(x - 1)\\)', 'b', '\\mid \\cdot x(x - 1)'],
        ['\\(12(x - 1) - 12x = x(x - 1)\\)', '!Beim ersten Bruch kürzt sich \\(x - 1\\) weg, übrig bleibt \\(12 \\cdot x\\). Beim zweiten kürzt sich \\(x\\) weg.']] },
      b: { z: '12x - 12(x - 1) = x(x - 1)', frage: 'Vereinfache die linke Seite:', feld: { muster: '{k} \\(= x^2 - x\\)', soll: { k: 12 }, nach: 'c', op: '\\text{ausmultiplizieren}',
        fehler: [[{ k: -12 }, 'Minus mal minus: \\(-12 \\cdot (-1) = +12\\).'], [{ k: 0 }, '\\(12x - 12x\\) hebt sich weg, aber \\(-12 \\cdot (-1)\\) bleibt.']], tipp: '\\(12x - 12x + 12\\).' } },
      c: { z: '12 = x^2 - x', frage: 'Bring alles auf eine Seite (\\(x^2 - x - 12 = 0\\)) und löse:', feld: kFeld(-3, 4, 'd', '\\mid -12,\\ \\text{Zweiklammeransatz}') },
      d: { z: 'x_1 = -3,\\quad x_2 = 4', frage: L_FRAGE, L: [-3, 4], probe: '\\tfrac{12}{-4} - \\tfrac{12}{-3} = -3 + 4 = 1\\ \\checkmark \\qquad \\tfrac{12}{3} - \\tfrac{12}{4} = 4 - 3 = 1\\ \\checkmark' } } }
  ]);

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function ohne0(a, b){ var v = 0; while (v === 0) v = zufallG(a, b); return v; }
    function ganz(v){ return gl(v, Math.round(v)); }
    /* Terme in LaTeX ohne «1x» und «+ −». */
    function glied(c, v, erst){
      if (c === 0) return '';
      var s = Math.abs(c) === 1 && v ? '' : String(Math.abs(c));
      return (c < 0 ? (erst ? '-' : ' - ') : (erst ? '' : ' + ')) + s + v;
    }
    function poly(a, b, c){ var t = glied(a, 'x^2', true); t += glied(b, 'x', !t); t += glied(c, '', !t); return t || '0'; }
    function lin(m, q){ var t = glied(m, 'x', true); t += glied(q, '', !t); return t || '0'; }
    /* Radikand: bei negativem Faktor vor x die Zahl voran («12 − 3x»). */
    function rad(a, b){ return a < 0 && b > 0 ? b + ' - ' + (a === -1 ? '' : -a) + 'x' : lin(a, b); }
    function xm(p){ return p === 0 ? 'x' : 'x ' + (p < 0 ? '+ ' + (-p) : '- ' + p); }       // x − p
    function fk(a, t){ return a === 1 ? t : a + '(' + t + ')'; }                    // a·(t) ohne «1(…)»
    function bruch(z, n){ return '\\dfrac{' + z + '}{' + n + '}'; }
    function gross(t){ return String(t).replace(/^(-?\d+)(\d{3})(\d{3})$/, '$1\\,$2\\,$3').replace(/^(-?\d{2,3})(\d{3})$/, '$1\\,$2'); }
    function zText(v){ return ganz(v) ? String(Math.round(v)) : String(Math.round(v * 10000) / 10000); }
    function mText(L){ return '{' + L.map(zText).join('; ') + '}'; }
    function mengeOk(e){ var m = menge(e); return (m.kaputt || m.alle) ? null : m; }
    function ist(m, L){ return mengeGleich(m, L); }
    var MENGE = 'Lösungsmenge wie <code>{-2; 3}</code>, <code>{4}</code> oder <code>{}</code>.';

    /* Sperrliste: Schlüssel aller festen Aufgaben des Leitprogramms (Clips, Umformer, Festhalten, Aufgaben, Gesamttest),
       die eine Zufallsübung treffen könnte. Erzeugt von sperre_fuellen.py aus feste.py — nicht von Hand ändern. */
    /* SPERRE:ANFANG */
    var SPERRE = [
      'po|4|256',              // C1 gerade: x**4 = 256
      'po|4|-256',             // C1 gerade negativ: x**4 = -256
      'po|3|-125',             // C1 ungerade: x**3 = -125
      'po|3|125',              // C1 ungerade positiv: x**3 = 125
      'pi|4|3|27|3',           // C1 allein stellen: 4*x**3 + 3 = 111
      'po|4|16',               // S1 Leiste 2: x**4 = 16
      'po|3|-8',               // S1 Leiste 5a: x**3 = -8
      'po|5|-32',              // S1 Leiste 5b: x**5 = -32
      'po|3|27',               // S1 Leiste 6: x**3 = 27
      'po|6|-64',              // F1.1: x**6 = -64
      'po|3|-216',             // F1.2: x**3 = -216
      'pi|2|3|64|7',           // F1.3: 2*x**3 + 7 = 135
      'po|4|10000',            // F1.4: x**4 = 10000
      'po|3|216',              // H1 Fehler teilen: x**3 = 216
      'po|3|343',              // A 1a(a): x**3 = 343
      'po|8|256',              // A 1a(b): x**8 = 256
      'po|5|-1024',            // A 1a(c): x**5 = -1024
      'pi|2|4|81|-162',        // A 1c(a): 2*x**4 - 162 = 0
      'pi|5|3|-8|40',          // A 1c(b): 5*x**3 + 40 = 0
      'po|3|0.125',            // A 1d: x**3 = 0.125
      'po|3|-1000',            // A 1e: x**3 = -1000
      'po|6|1',                // G1(a): x**6 = 1
      'po|3|-0.008',           // G1(b): x**3 = -0.008
      'pi|3|3|-64|192',        // G2: 3*x**3 + 192 = 0
      'wq|1|6|0',              // C2 Hauptbeispiel: sqrt(x + 6) = x
      'wl|1|-2|5|8',           // C2 allein stellen: sqrt(x - 2) + 5 = 8
      'wl|1|-2|5|3',           // C2 allein stellen, negativ: sqrt(x - 2) + 5 = 3
      'wq|1|4|-2',             // S2 q=-2: sqrt(x + 4) = x - 2
      'wq|1|4|2',              // S2 q=2: sqrt(x + 4) = x + 2
      'wq|1|4|4',              // S2 q=4: sqrt(x + 4) = x + 4
      'wq|1|5|-1',             // F2.3: sqrt(x + 5) = x - 1
      'wl|1|2|3|7',            // F2.4: sqrt(x + 2) + 3 = 7
      'wl|2|-5|4|7',           // A 2b: sqrt(2*x - 5) + 4 = 7
      'wq|4|-3|0',             // A 2c: sqrt(4*x - 3) = x
      'wq|2|5|-5',             // A 2d: sqrt(2*x + 5) = x - 5
      'wq|3|4|0',              // A 2e: sqrt(3*x + 4) = x
      'wq|2|-1|-2',            // G3: sqrt(2*x - 1) = x - 2
      'wl|5|-1|7|4',           // G4: sqrt(5*x - 1) + 7 = 4
      'gw|3|1|0|10',           // C3 gleiche Wurzeln: 3*sqrt(x) = 10 + sqrt(x)
      'wg|1|4|2|1',            // C3 Wurzel = Wurzel: sqrt(2*x + 1) = sqrt(x + 4)
      'zw|+|5|5',              // C3 Summe: sqrt(x + 5) + sqrt(x) = 5
      'zw|-|5|5',              // C3 Differenz: sqrt(x + 5) - sqrt(x) = 5
      'wg|1|6|3|-2',           // S3 A1: sqrt(3*x - 2) = sqrt(x + 6)
      'wg|1|-5|2|-9',          // S3 A2: sqrt(2*x - 9) = sqrt(x - 5)
      'gw|5|2|1|12',           // S3 A3: 5*sqrt(x + 1) = 12 + 2*sqrt(x + 1)
      'zw|-|9|1',              // S3 A4: sqrt(x + 9) - sqrt(x) = 1
      'zw|+|7|1',              // S3 A5: sqrt(x + 7) + sqrt(x) = 1
      'zw|-|8|2',              // F3.1: sqrt(x + 8) = 2 + sqrt(x)
      'wg|1|-6|2|-10',         // F3.3: sqrt(x - 6) = sqrt(2*x - 10)
      'wg|2|19|5|4',           // A 3a: sqrt(5*x + 4) = sqrt(2*x + 19)
      'wg|1|-7|2|-12',         // H3 Fehler: sqrt(x - 7) = sqrt(2*x - 12)
      'zw|-|12|2',             // A 3c: sqrt(x + 12) - sqrt(x) = 2
      'zw|+|3|3',              // A 3d: sqrt(x + 3) + sqrt(x) = 3
      'wg|1|-4|3|-10',         // G6: sqrt(3*x - 10) = sqrt(x - 4)
      'bl|2|-3|4|1',           // C4 Hauptnenner: 4/(x - 1) = 2/(x + 3)
      'bs|1|0|4|4|2',          // C4 Scheinlösung: x/(x - 4) = 4/(x - 4) + 2
      'bl|3|4|5|-2',           // S4 B1: 5/(x + 2) = 3/(x - 4)
      'bs|1|0|-1|3|2',         // S4 B4: x/(x + 1) - 2 = 3/(x + 1)
      'bl|2|0|3|-5',           // F4.1: 3/(x + 5) = 2/x
      'bl|2|5|5|-1',           // A 4c: 2/(x - 5) = 5/(x + 1)
      'bs|3|-2|2|4|1',         // A 4d: (3*x - 2)/(x - 2) = 4/(x - 2) + 1
      'bq|-5|2',               // C5 Hyperbel und Gerade: 10/x = x + 3
      'bf|2|2|0|4',            // C5 Falle: 1/(x - 2) + 1 = 4/(x**2 - 4)
      'bq|-3|5',               // S5 C1: 15/x = x - 2
      'bq|-1|3',               // S5 C2: (x + 3)/(x - 1) = x
      'bf|1|3|1|6',            // S5 C3: x**2/(x - 3) = (x + 6)/(x - 3)
      'bq|2|3',                // F5.1: x + 6/x = 5
      'bq|3|4',                // A 5a: x + 12/x = 7
      'bq|-3|2',               // A 5b: 6/(x + 1) = x
      'po|3|64',               // abgeleitet aus F1.3
      'po|4|81',               // abgeleitet aus A 1c(a)
      'po|3|-64',              // abgeleitet aus G2
      'bd|0|2|-3|4|1',         // abgeleitet aus C4 Hauptnenner
      'bd|0|3|4|5|-2',         // abgeleitet aus S4 B1
      'bd|0|2|0|3|-5',         // abgeleitet aus F4.1
      'bd|0|2|5|5|-1',         // abgeleitet aus A 4c
      'wq|1|4|-4',             // S2 Familie √(x + 4) = x + q
      'wq|1|4|-3',             // S2 Familie √(x + 4) = x + q
      'wq|1|4|-1',             // S2 Familie √(x + 4) = x + q
      'wq|1|4|0',              // S2 Familie √(x + 4) = x + q
      'wq|1|4|1',              // S2 Familie √(x + 4) = x + q
      'wq|1|4|3',              // S2 Familie √(x + 4) = x + q
      'wq|1|4|5',              // S2 Familie √(x + 4) = x + q
      'an|8|5',                // A 1b Anzahl
      'an|7|-5',               // A 1b Anzahl
      'an|6|-5',               // A 1b Anzahl
      'an|4|0',                // A 1b Anzahl
      'dm|2|-6',               // C2 Definitionsmenge √(2x − 6)
      'dm|-1|5',               // H2 Definitionsmenge √(5 − x)
      'dm|3|12',               // A 2a Definitionsmenge √(3x + 12), √(8 − 2x)
      'dm|-2|8',               // A 2a Definitionsmenge √(3x + 12), √(8 − 2x)
      'bd|1|1|1|-2|1',         // A 5d als Aufgabe zur Definitionsmenge
      'bf|1|5|0|25',           // Gesamttest Gleichungen: Strategie, x²/(x − 5) = 25/(x − 5)
      'wq|1|7|-5',             // Gesamttest Gleichungen: Strategie, √(x + 7) = x − 5
      'wq|1|30|0',             // Gesamttest Gleichungen: Strategie, √(x + 30) = x
      'an|6|50',               // Gesamttest Gleichungen: Strategie, x⁶ = 50
      'wq|3|1|-3',             // Gesamttest Gleichungen: Grundlagen, √(3x + 1) = x − 3
      'po|3|-27',              // Themenseite 2.2a, Mini-Check und A3: x³ = −27, x⁴ = −16
      'po|4|-16',              // Themenseite 2.2a, Mini-Check und A3: x³ = −27, x⁴ = −16
      'wq|2|3|0',              // Leitprogramm Gleichungen: Strategie und Themenseiten-Clip, √(2x + 3) = x
      'an|5|-50',              // Gesamttest Gleichungen: Strategie, x⁵ = −50
      'wl|1|0|2|5',            // Themenseite 2.2a, √x + 2 = 5 und √(2x + 3) − 4 = 1
      'wl|2|3|-4|1',           // Themenseite 2.2a, √x + 2 = 5 und √(2x + 3) − 4 = 1
      'po|5|-243',             // Themenseite 2.2a, x⁵ = −243, 3x⁵ + 96 = 0, 2x³ + 54 = 0
      'pi|3|5|-32|96',         // Themenseite 2.2a, x⁵ = −243, 3x⁵ + 96 = 0, 2x³ + 54 = 0
      'pi|2|3|-27|54',         // Themenseite 2.2a, x⁵ = −243, 3x⁵ + 96 = 0, 2x³ + 54 = 0
      'wl|3|-2|-4|0',          // Themenseite 2.2a, √(3x − 2) − 4 = 0
      'wq|2|9|-3',             // Themenseite 2.2a, √(2x + 9) = x − 3, √(x + 1) = x − 1, √(x + 2) = x
      'wq|1|1|-1',             // Themenseite 2.2a, √(2x + 9) = x − 3, √(x + 1) = x − 1, √(x + 2) = x
      'wq|1|2|0',              // Themenseite 2.2a, √(2x + 9) = x − 3, √(x + 1) = x − 1, √(x + 2) = x
      'bq|-2|5',               // Themenseite 2.2a, 10/x = x − 3
      ''
    ];
    /* SPERRE:ENDE */
    function gesperrt(T, A){ return SPERRE.indexOf(T.schl(A)) >= 0; }
    /* Normalform für Gleichungen, deren Seiten vertauschbar sind: beide Seiten als Text, alphabetisch geordnet.
       So trifft die Sperrliste auch die gespiegelte Gleichung (Prüfung M4). Dieselbe Regel steht in feste.py (paar). */
    function paar(u, v){ u = u.join('|'); v = v.join('|'); return u < v ? u + '|' + v : v + '|' + u; }

    /* Potenzen mit glatter Basis: [n, Basis, Potenz als Text]. Keine Basis 1 (verdeckt jeden Fehler). */
    var POT = [[3, 2, '8'], [3, 3, '27'], [3, 4, '64'], [3, 5, '125'], [3, 6, '216'], [3, 7, '343'], [3, 10, '1000'], [3, 20, '8000'],
      [4, 2, '16'], [4, 3, '81'], [4, 4, '256'], [4, 5, '625'], [4, 10, '10000'], [5, 2, '32'], [5, 3, '243'], [5, 10, '100000'],
      [6, 2, '64'], [6, 10, '1000000'], [7, 2, '128'], [3, 0.5, '0.125'], [4, 0.5, '0.0625'], [3, 0.1, '0.001'], [4, 0.1, '0.0001']];
    var KRUMM = [3, 6, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 26, 28, 29, 30, 31, 33, 34, 35, 37, 38, 39, 40, 50, 60];
    // «Erst allein stellen» wird ohne Rechner gelöst: nur Potenzen bis 256 und 10³, und keine Zahl der Aufgabe über 1000 (Prüfung M10)
    var POT_KLEIN = POT.filter(function(p){ return ganz(p[1]) && (+p[2] <= 256 || p[2] === '1000'); });
    function potL(n, b, neg){ return n % 2 === 0 ? (neg ? [] : [-b, b]) : [neg ? -b : b]; }
    function potFehler(A){
      if (A.n % 2 === 0) return A.neg ? [[{ L: mText([-A.b, A.b]) }, 'nie negativ'], [{ L: mText([-A.b]) }, 'nie negativ']] : [[{ L: mText([A.b]) }, 'zwei']];
      return A.neg ? [[{ L: '{}' }, 'ungerade'], [{ L: mText([A.b]) }, 'Vorzeichen']] : [[{ L: mText([-A.b, A.b]) }, 'ungerade'], [{ L: mText([-A.b]) }, 'Vorzeichen']];
    }
    function potPruefen(A, e, sonst){
      var m = mengeOk(e.L); if (!m) return MENGE;
      if (ist(m, A.L)) return null;
      if (A.n % 2 === 0){
        if (A.neg) return 'Eine Potenz mit geradem Exponenten ist nie negativ. Setz eine deiner Zahlen ein.';
        if (m.werte.length === 1 && gl(Math.abs(m.werte[0]), A.b)) return 'Bei geradem Exponenten gibt es zwei Lösungen: Auch die Gegenzahl passt.';
        return sonst;
      }
      if (m.werte.length === 2) return 'Der Exponent ist ungerade: Die Potenz behält das Vorzeichen der Basis. Setz beide Zahlen ein.';
      if (!m.werte.length) return 'Der Exponent ist ungerade: Auch negative Zahlen kommen als Potenz vor.';
      if (gl(m.werte[0], -A.L[0])) return 'Vorzeichen: Setz deine Zahl ein. Welches Vorzeichen hat ihre Potenz?';
      return sonst;
    }
    function potLoesung(A){
      var a = gross(A.at.replace('-', ''));
      if (A.n % 2 === 0) return A.neg ? 'x^{' + A.n + '} \\geq 0:\\ \\mathbb{L} = \\{\\,\\}' : 'x = \\pm\\sqrt[' + A.n + ']{' + a + '} = \\pm ' + A.b + ':\\ ' + mengeTex(A.L);
      return (A.neg ? 'x = -\\sqrt[' + A.n + ']{' + a + '} = -' + A.b : 'x = \\sqrt[' + A.n + ']{' + a + '} = ' + A.b) + ':\\ ' + mengeTex(A.L);
    }

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      'potenz': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'po|' + A.n + '|' + A.at; },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var p = zufall(POT), neg = Math.random() < 0.4, at = (neg ? '-' : '') + p[2];
          return { n: p[0], b: p[1], neg: neg, at: at, L: potL(p[0], p[1], neg), text: 'Löse \\(x^{' + p[0] + '} = ' + gross(at) + '\\).' }; },
        fehler: potFehler,
        pruefen: function(A, e){ return potPruefen(A, e, 'Gesucht ist die Zahl, deren \\(' + A.n + '\\)-te Potenz die rechte Seite ist. Probier kleine Zahlen.'); },
        loesung: potLoesung },

      'anzahl': { felder: ['k'], muster: 'Anzahl Lösungen: {k:keine|eine|zwei}',
        schl: function(A){ return 'an|' + A.n + '|' + A.a; },
        neu: function(){
          var n = zufallG(2, 9), a = Math.random() < 0.2 ? 0 : (Math.random() < 0.5 ? -1 : 1) * zufall(KRUMM);   // keine Potenzen kleiner Zahlen: Die stehen in festen Aufgaben
          var k = n % 2 === 0 ? (a > 0 ? 'zwei' : a === 0 ? 'eine' : 'keine') : 'eine';
          return { n: n, a: a, k: k, text: 'Wie viele Lösungen hat \\(x^{' + n + '} = ' + tz(a) + '\\)? Entscheide ohne zu rechnen.' }; },
        fehler: function(A){ return ['keine', 'eine', 'zwei'].filter(function(k){ return k !== A.k; }).map(function(k){ return [{ k: k }, null]; }); },
        pruefen: function(A, e){
          if (e.k === A.k) return null;
          if (A.n % 2 === 1) return 'Der Exponent ist ungerade. Denk an die Kurve von \\(x^3\\): Wie oft trifft eine Waagrechte sie?';
          if (A.a < 0) return 'Der Exponent ist gerade. Kann eine solche Potenz negativ sein?';
          if (A.a === 0) return 'Welche Zahlen geben potenziert null?';
          return e.k === 'eine' ? 'Der Exponent ist gerade: Was passiert beim Potenzieren mit dem Vorzeichen der Basis?' : 'Die rechte Seite ist positiv. Denk an die Kurve von \\(x^2\\) oder \\(x^4\\).'; },
        loesung: function(A){ return '\\text{Exponent ' + (A.n % 2 === 0 ? 'gerade' : 'ungerade') + ', rechte Seite ' + (A.a > 0 ? 'positiv' : A.a < 0 ? 'negativ' : 'null') + ': ' + A.k + ' Lösung' + (A.k === 'eine' ? '' : 'en') + '}'; } },

      'potenz-iso': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'pi|' + A.c + '|' + A.n + '|' + A.at + '|' + A.d; },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var p, neg, at, a, c, d, e;
          do { p = zufall(POT_KLEIN); neg = Math.random() < 0.4; at = (neg ? '-' : '') + p[2]; a = +at;
            c = zufall([2, 3, 4, 5, -2, -3]); d = Math.random() < 0.3 ? -c * a : ohne0(-20, 20); e = c * a + d;
          } while (Math.abs(c * a) > 1000 || Math.abs(d) > 1000 || Math.abs(e) > 1000);
          return { n: p[0], b: p[1], neg: neg, at: at, c: c, d: d, L: potL(p[0], p[1], neg),
            text: 'Löse \\(' + tz(c) + 'x^{' + p[0] + '}' + (d < 0 ? ' - ' + (-d) : ' + ' + d) + ' = ' + tz(e) + '\\).' }; },
        fehler: potFehler,
        pruefen: function(A, e){ return potPruefen(A, e, 'Stell zuerst \\(x^{' + A.n + '}\\) allein: die Zahl ohne \\(x\\) auf die andere Seite bringen, dann durch den Faktor vor \\(x^{' + A.n + '}\\) teilen.'); },
        loesung: function(A){ return 'x^{' + A.n + '} = ' + A.at + ':\\ ' + mengeTex(A.L); } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      'defmenge': { felder: ['rel', 'g'], muster: '\\(x\\) {rel:≥|≤} {g}',
        schl: function(A){ return 'dm|' + A.a + '|' + A.b; },
        neu: function(){
          var a = zufall([1, 2, 3, 4, 5, -1, -2, -3, -4]), g = ohne0(-6, 6);
          if (a % 2 === 0 && Math.random() < 0.25) g = zufall([-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]);
          var b = -a * g;
          return { a: a, b: b, g: g, rel: a > 0 ? '≥' : '≤', text: 'Für welche \\(x\\) ist \\(\\sqrt{' + rad(a, b) + '}\\) definiert?' }; },
        fehler: function(A){ return [[{ rel: A.rel === '≥' ? '≤' : '≥', g: String(A.g) }, A.a < 0 ? 'negative' : 'Radikand'], [{ rel: A.rel, g: String(-A.g) }, 'Vorzeichen']]; },
        pruefen: function(A, e){
          if (e.rel === A.rel && gl(e.g, A.g)) return null;
          if (gl(e.g, A.g)) return A.a < 0 ? 'Die Grenze stimmt. Beim Teilen durch eine negative Zahl dreht sich das Ungleichheitszeichen.' : 'Die Grenze stimmt. Setz eine Zahl ein: Auf welcher Seite der Grenze ist der Radikand nicht negativ?';
          if (e.rel === A.rel && gl(e.g, -A.g)) return 'Vorzeichen: Löse \\(' + rad(A.a, A.b) + ' \\geq 0\\) Schritt für Schritt nach \\(x\\) auf.';
          return 'Der Radikand darf nicht negativ sein: Löse \\(' + rad(A.a, A.b) + ' \\geq 0\\) nach \\(x\\) auf.'; },
        loesung: function(A){ return rad(A.a, A.b) + ' \\geq 0 \\iff x ' + (A.a > 0 ? '\\geq ' : '\\leq ') + tz(A.g); } },

      'wurzel-lin': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'wl|' + A.a + '|' + A.b + '|' + A.c + '|' + A.d; },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var r, a, x, b;
          do { r = Math.random() < 0.25 ? -zufallG(1, 4) : zufallG(2, 9); a = zufall([1, 2, 3, 4, 5]); x = zufallG(-5, 12); b = r * r - a * x; } while (Math.abs(b) > 40);
          var c = ohne0(-9, 9), d = r + c;
          return { r: r, a: a, x: x, b: b, c: c, d: d, L: r > 0 ? [x] : [],
            text: 'Löse \\(\\sqrt{' + lin(a, b) + '}' + (c < 0 ? ' - ' + (-c) : ' + ' + c) + ' = ' + tz(d) + '\\).' }; },
        fehler: function(A){
          if (A.r < 0) return [[{ L: mText([A.x]) }, 'nie negativ']];
          return [[{ L: '{}' }, 'positiv'], [{ L: mText([A.x + 1]) }, null]]; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (ist(m, A.L)) return null;
          if (A.r < 0) return 'Stell die Wurzel allein und schau die rechte Seite an: Eine Wurzel ist nie negativ.';
          if (!m.werte.length) return 'Stell die Wurzel allein: Die rechte Seite ist dann positiv, es gibt also einen Kandidaten.';
          if (m.werte.length === 1 && gl(m.werte[0] * A.a + A.b, A.r)) return 'Nach dem Alleinstellen werden <b>beide</b> Seiten quadriert.';
          return 'Wurzel allein stellen, beide Seiten quadrieren, nach \\(x\\) auflösen, Probe.'; },
        loesung: function(A){ var w = '\\sqrt{' + lin(A.a, A.b) + '} = ' + tz(A.r);
          return A.r < 0 ? w + ' \\lt 0:\\ \\mathbb{L} = \\{\\,\\}' : w + ' \\Rightarrow ' + lin(A.a, A.b) + ' = ' + A.r * A.r + ':\\ ' + mengeTex(A.L); } },

      'wurzel-quad': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'wq|' + A.a + '|' + A.b + '|' + A.q; },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var q, r1, r2, a, b;
          do { q = zufallG(-6, 6); r1 = zufallG(-8, 9); r2 = zufallG(r1 + 1, 10); a = 2 * q + r1 + r2; b = q * q - r1 * r2; } while (a === 0 || Math.abs(a) > 9 || Math.abs(b) > 60);
          var L = [r1, r2].filter(function(r){ return r + q >= 0; });
          return { q: q, r1: r1, r2: r2, a: a, b: b, L: L, text: 'Löse \\(\\sqrt{' + rad(a, b) + '} = ' + lin(1, q) + '\\). Denk an die Probe.' }; },
        fehler: function(A){
          var f = [];
          if (A.L.length < 2){ f.push([{ L: mText([A.r1, A.r2]) }, 'Kandidaten']); if (A.L.length === 1) f.push([{ L: mText([A.L[0] === A.r1 ? A.r2 : A.r1]) }, 'umgekehrt']); }
          else f.push([{ L: mText([A.r2]) }, 'zweite']);
          return f; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (ist(m, A.L)) return null;
          if (A.L.length < 2 && ist(m, [A.r1, A.r2])) return 'Das sind die Kandidaten der quadrierten Gleichung. Mach mit jedem die Probe in der Ausgangsgleichung.';
          if (A.L.length === 1 && ist(m, [A.L[0] === A.r1 ? A.r2 : A.r1])) return 'Genau umgekehrt: Setz beide Kandidaten in die Ausgangsgleichung ein. Eine Wurzel ist nie negativ.';
          if (A.L.length === 2 && m.werte.length === 1 && A.L.some(function(v){ return gl(v, m.werte[0]); })) return 'Auch der zweite Kandidat besteht die Probe.';
          return 'Beide Seiten quadrieren (rechts: binomische Formel), alles auf eine Seite bringen, lösen — und mit jedem Kandidaten die Probe machen.'; },
        loesung: function(A){ return poly(1, -(A.r1 + A.r2), A.r1 * A.r2) + ' = 0 \\Rightarrow x_1 = ' + tz(A.r1) + ',\\ x_2 = ' + tz(A.r2) + ' §§ \\text{Probe: } ' + mengeTex(A.L); } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      'gleichewurzeln': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'gw|' + A.p + '|' + A.q + '|' + A.c + '|' + A.m; },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var p = zufallG(3, 9), q = zufallG(1, p - 2), w = zufallG(2, 9), c = zufallG(-9, 9), m = (p - q) * w, form = Math.random() < 0.5 ? 0 : 1;
          var W = '\\sqrt{' + lin(1, c) + '}', qW = (q === 1 ? '' : q) + W;
          return { p: p, q: q, w: w, c: c, m: m, L: [w * w - c],
            text: 'Löse \\(' + (form ? p + W + ' = ' + m + ' + ' + qW : p + W + ' - ' + m + ' = ' + qW) + '\\).' }; },
        fehler: function(A){ return [[{ L: mText([A.w - A.c]) }, 'quadrier'], [{ L: '{}' }, null]]; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (ist(m, A.L)) return null;
          if (ist(m, [A.w - A.c])) return 'Du hast den Wert der Wurzel benutzt, ohne zu quadrieren: Aus \\(\\sqrt{\\ldots} = \\text{Zahl}\\) wird durch Quadrieren \\(\\ldots = \\text{Zahl}^2\\).';
          return 'Behandle die Wurzel wie eine Variable: Bring beide Wurzelglieder auf eine Seite und fass sie zusammen.'; },
        loesung: function(A){ var W = '\\sqrt{' + lin(1, A.c) + '}'; return (A.p - A.q === 1 ? '' : A.p - A.q) + W + ' = ' + A.m + ' \\Rightarrow ' + W + ' = ' + A.w + ' §§ \\Rightarrow\\ ' + lin(1, A.c) + ' = ' + A.w * A.w + ':\\ ' + mengeTex(A.L); } },

      'wurzelgleich': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'wg|' + paar([A.a, A.b], [A.c, A.d]); },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var a, c, x, R, b, d;
          do { a = zufallG(1, 6); c = zufallG(1, 6); x = zufallG(-6, 9); R = Math.random() < 0.3 ? -zufallG(1, 9) : zufallG(0, 30); b = R - a * x; d = R - c * x; } while (a === c || Math.abs(b) > 40 || Math.abs(d) > 40);
          return { a: a, b: b, c: c, d: d, x: x, R: R, L: R >= 0 ? [x] : [], text: 'Löse \\(\\sqrt{' + lin(a, b) + '} = \\sqrt{' + lin(c, d) + '}\\).' }; },
        fehler: function(A){ return A.R < 0 ? [[{ L: mText([A.x]) }, 'Radikand']] : [[{ L: '{}' }, 'Radikand'], [{ L: mText([A.x + 1]) }, null]]; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (ist(m, A.L)) return null;
          if (A.R < 0) return 'Setz deinen Kandidaten in die Ausgangsgleichung ein: Welches Vorzeichen hat der Radikand?';
          if (!m.werte.length) return 'Es gibt eine Lösung: Quadriere beide Seiten und prüf den Kandidaten in jedem Radikanden.';
          return 'Quadriere beide Seiten: Dann steht eine lineare Gleichung da. Den Kandidaten zum Schluss in die Ausgangsgleichung einsetzen.'; },
        loesung: function(A){ return lin(A.a, A.b) + ' = ' + lin(A.c, A.d) + ' \\Rightarrow x = ' + tz(A.x) + ' §§ \\text{Radikand: } ' + tz(A.R) + (A.R < 0 ? ' \\lt 0' : ' \\geq 0') + ':\\ ' + mengeTex(A.L); } },

      'zweiwurzeln': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'zw|' + A.s + '|' + A.c + '|' + A.d; },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var s, d, t, c, leer = Math.random() < 0.25;   // der Fall «keine Lösung» wird zuerst gewählt, sonst macht ihn das Verwerfen zu häufig (Prüfung N9)
          do { s = zufall(['+', '-']); d = zufallG(1, 9); t = leer ? -zufallG(1, 4) : zufallG(2, 8);   /* t = 1 nicht: dort gäbe «Wurzel x statt x» zufällig die richtige Menge (M11) */ c = s === '-' ? d * d + 2 * d * t : d * d - 2 * d * t; } while (c < 1 || c > 99);
          return { s: s, d: d, t: t, c: c, L: t > 0 ? [t * t] : [], text: 'Löse \\(\\sqrt{x + ' + c + '} ' + s + ' \\sqrt{x} = ' + d + '\\).' }; },
        fehler: function(A){ return A.t < 0 ? [[{ L: mText([A.t * A.t]) }, 'Probe']] : [[{ L: mText([A.t]) }, 'quadrier'], [{ L: '{}' }, 'Kandidaten']]; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (ist(m, A.L)) return null;
          if (A.t < 0) return 'Mach die Probe in der Ausgangsgleichung: Erfüllt dein Kandidat sie wirklich?';
          if (ist(m, [A.t])) return 'Das ist der Wert von \\(\\sqrt{x}\\). Für \\(x\\) musst du noch quadrieren.';
          if (!m.werte.length) return 'Es gibt eine Lösung: Rechne bis zum Kandidaten und mach die Probe.';
          if (A.s === '+' && ist(m, [(A.d * A.d - A.c) / 2])) return 'Das Quadrat einer Summe hat ein Mittelglied. Stell zuerst eine Wurzel allein.';
          return 'Eine Wurzel allein stellen, quadrieren (binomische Formel), die übrige Wurzel allein stellen, nochmals quadrieren, Probe.'; },
        loesung: function(A){ return '\\sqrt{x + ' + A.c + '} = ' + A.d + (A.s === '+' ? ' - ' : ' + ') + '\\sqrt{x} §§ \\Rightarrow\\ \\sqrt{x} = ' + tz(A.t) + (A.t < 0 ? ' \\lt 0' : '') + ':\\ ' + mengeTex(A.L); } },

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      'bruchdef': { felder: ['L'], muster: '\\(\\mathbb D = \\mathbb R \\setminus\\) {L}',
        schl: function(A){ return 'bd|' + A.form + '|' + (A.form === 0 ? paar([A.par[0], A.par[1]], [A.par[2], A.par[3]]) : A.par.join('|')); },
        eingabe: function(A){ return { L: mText(A.V) }; },
        neu: function(){
          var form = zufallG(0, 3), a = zufallG(1, 9), b = zufallG(1, 9), p = ohne0(-7, 7), q, t, V, par;
          if (form === 0){ do q = ohne0(-7, 7); while (q === p); t = bruch(a, xm(p)) + ' = ' + bruch(b, xm(q)); V = [p, q]; par = [a, p, b, q]; }
          else if (form === 1){ var c = zufallG(1, 5); t = bruch(a, 'x') + ' + ' + bruch(b, xm(p)) + ' = ' + c; V = [0, p]; par = [a, b, p, c]; }
          else if (form === 2){ var m = zufall([2, 3, 4, 5]), v = ohne0(-5, 5); if (m % 2 === 0 && Math.random() < 0.3) v = zufall([-2.5, -1.5, -0.5, 0.5, 1.5, 2.5]);
            t = bruch(a, lin(m, -m * v)) + ' = ' + b; V = [v]; par = [a, m, v, b]; }
          else { p = zufallG(2, 7); var vz = zufall([1, -1]); t = bruch(a, 'x^2 - ' + p * p) + ' = ' + bruch(b, xm(vz * p)); V = [-p, p]; par = [a, p, b, vz]; }
          return { form: form, par: par, V: V, p: p, text: 'Welche Zahlen sind bei \\(' + t + '\\) ausgeschlossen? Gib sie als Menge an.' }; },
        fehler: function(A){
          var f = [], neg = A.V.map(function(v){ return -v; });
          if (!A.V.every(function(v){ return neg.indexOf(v) >= 0; })) f.push([{ L: mText(neg) }, 'Vorzeichen']);
          if (A.V.length === 2) f.push([{ L: mText([A.V[1]]) }, 'fehlt']);
          f.push([{ L: '{}' }, null]);
          return f; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return 'Die ausgeschlossenen Zahlen als Menge, zum Beispiel <code>{-2; 3}</code>.';
          if (ist(m, A.V)) return null;
          var neg = A.V.map(function(v){ return -v; });
          if (ist(m, neg)) return 'Vorzeichen: Setz jeden Nenner gleich null und löse nach \\(x\\) auf.';
          if (m.werte.length && m.werte.length < A.V.length && m.werte.every(function(w){ return A.V.some(function(v){ return gl(v, w); }); }))
            return 'Es fehlt eine Zahl: Jeder Nenner kann null werden' + (A.form === 3 ? ' — faktorisiere \\(x^2 - ' + A.p * A.p + '\\).' : '.');
          return 'Ausgeschlossen sind genau die Zahlen, für die ein Nenner null wird.'; },
        loesung: function(A){ return '\\mathbb{D} = \\mathbb{R} \\setminus \\{' + A.V.slice().sort(function(a, b){ return a - b; }).map(texZahl).join(';\\ ') + '\\}'; } },

      'bruchlin': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'bl|' + paar([A.a, A.p], [A.b, A.q]); },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var a, b, p, q, x;
          do { a = zufallG(1, 9); b = zufallG(1, 9); p = zufallG(-6, 6); q = zufallG(-6, 6); x = (a * q - b * p) / (a - b); }
          // die typischen Fehler dürfen nicht zufällig auf die richtige Zahl führen (Prüfung M11)
          while (a === b || p === q || !ganz(x) || Math.abs(x) > 20 || gl((a * p - b * q) / (a - b), x) || gl((q - p) / (a - b), x));
          x = Math.round(x);
          return { a: a, b: b, p: p, q: q, x: x, L: [x], text: 'Löse \\(' + bruch(a, xm(p)) + ' = ' + bruch(b, xm(q)) + '\\).' }; },
        kreuz: function(A){ return (A.a * A.p - A.b * A.q) / (A.a - A.b); },
        klammer: function(A){ return (A.q - A.p) / (A.a - A.b); },
        fehler: function(A){
          var f = [[{ L: '{}' }, 'ausgeschlossen']], k = this.kreuz(A), l = this.klammer(A);
          if (ganz(k) && !gl(k, A.x)) f.push([{ L: mText([k]) }, 'anderen']);
          if (ganz(l) && !gl(l, A.x) && !gl(l, k)) f.push([{ L: mText([l]) }, 'Klammer']);
          return f; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (ist(m, A.L)) return null;
          if (!m.werte.length) return 'Prüf nochmals: Welche Zahlen sind ausgeschlossen — und ist dein Kandidat eine davon?';
          if (ist(m, [this.kreuz(A)])) return 'Über Kreuz: Jeder Zähler wird mit dem Nenner der <b>anderen</b> Seite multipliziert.';
          if (ist(m, [this.klammer(A)])) return 'Klammern setzen: Der Zähler wird mit dem ganzen Nenner multipliziert.';
          return 'Mit dem Hauptnenner multiplizieren, Klammern auflösen, nach \\(x\\) auflösen, Kandidaten mit \\(\\mathbb{D}\\) vergleichen.'; },
        loesung: function(A){ return fk(A.a, xm(A.q)) + ' = ' + fk(A.b, xm(A.p)) + ' §§ \\Rightarrow\\ x = ' + tz(A.x) + ':\\ ' + mengeTex(A.L); } },

      'bruchschein': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'bs|' + A.a + '|' + A.b + '|' + A.p + '|' + A.c + '|' + A.d; },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var a, d, p, x0, c, b, fall;
          do { a = zufallG(1, 5); d = zufallG(1, 4); p = ohne0(-5, 5); fall = Math.random() < 0.45; x0 = fall ? p : zufallG(-6, 6); c = zufallG(1, 9); b = c - d * p - (a - d) * x0; }
          while (a === d || (!fall && x0 === p) || Math.abs(b) > 30 || gl((c + d - b) / a, x0));   // «Zahl ohne Bruch nicht multipliziert» darf nicht stimmen (Prüfung M11)
          return { a: a, b: b, p: p, c: c, d: d, x0: x0, fall: fall, L: fall ? [] : [x0],
            text: 'Löse \\(' + bruch(lin(a, b), xm(p)) + ' = ' + bruch(c, xm(p)) + ' + ' + d + '\\).' }; },
        glied: function(A){ return (A.c + A.d - A.b) / A.a; },
        fehler: function(A){
          if (A.fall) return [[{ L: mText([A.p]) }, 'Definitionsmenge']];
          var f = [[{ L: '{}' }, 'ausgeschlossen']], g = this.glied(A);
          if (ganz(g) && !gl(g, A.x0)) f.push([{ L: mText([g]) }, 'Jedes Glied']);
          return f; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (ist(m, A.L)) return null;
          if (A.fall) return ist(m, [A.p]) ? 'Vergleiche deinen Kandidaten mit der Definitionsmenge.'
            : 'Dein Kandidat stimmt noch nicht: Jedes Glied mit \\(' + xm(A.p) + '\\) multiplizieren — auch die Zahl ohne Bruch —, nach \\(x\\) auflösen und den Kandidaten dann mit der Definitionsmenge vergleichen.';
          if (!m.werte.length) return 'Prüf nochmals: Welche Zahl ist ausgeschlossen — und ist dein Kandidat diese Zahl?';
          if (ist(m, [this.glied(A)])) return 'Jedes Glied wird mit dem Nenner multipliziert — auch die Zahl ohne Bruch.';
          return 'Mit \\(' + xm(A.p) + '\\) multiplizieren (jedes Glied), nach \\(x\\) auflösen, Kandidaten mit \\(\\mathbb{D}\\) vergleichen.'; },
        loesung: function(A){ return lin(A.a, A.b) + ' = ' + A.c + ' + ' + fk(A.d, xm(A.p)) + ' §§ \\Rightarrow\\ x = ' + tz(A.x0) + (A.fall ? ' \\notin \\mathbb{D}' : '') + ':\\ ' + mengeTex(A.L); } },

      /* ── Kapitel 5 ─────────────────────────────────────────────── */
      'bruchquad': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'bq|' + A.r1 + '|' + A.r2; },   // die Kandidaten: alle drei Formen führen auf dieselbe quadratische Gleichung (Prüfung N8)
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var form = zufallG(1, 3), r1, r2, k, m, t;
          do { r1 = ohne0(-8, 8); r2 = ohne0(-8, 8); } while (r1 >= r2 || (form === 3 && (r1 === 1 || r2 === 1)));   // jedes Paar gleich häufig (Prüfung N8)
          if (form === 1){ m = -(r1 + r2); k = -r1 * r2; t = (k < 0 ? '-' : '') + bruch(Math.abs(k), 'x') + ' = ' + lin(1, m); }
          else if (form === 2){ m = r1 + r2; k = r1 * r2; t = 'x ' + (k < 0 ? '- ' : '+ ') + bruch(Math.abs(k), 'x') + ' = ' + tz(m); }
          else { m = r1 + r2 - 1; k = -r1 * r2; t = bruch(lin(1, k), xm(m)) + ' = x'; }
          return { form: form, r1: r1, r2: r2, k: k, m: m, L: [r1, r2], text: 'Löse \\(' + t + '\\).' }; },
        fehler: function(A){
          var f = [[{ L: mText([A.r2]) }, 'zwei']];
          if (A.r1 !== -A.r2) f.push([{ L: mText([-A.r1, -A.r2]) }, 'Vorzeichen']);
          return f; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (ist(m, A.L)) return null;
          if (A.r1 !== -A.r2 && ist(m, [-A.r1, -A.r2])) return 'Vorzeichen: Setz deine Zahlen in die Ausgangsgleichung ein.';
          if (m.werte.length === 1 && A.L.some(function(v){ return gl(v, m.werte[0]); })) return 'Die quadratische Gleichung hat zwei Lösungen, und beide liegen in \\(\\mathbb{D}\\).';
          return 'Mit dem Nenner multiplizieren (jedes Glied), alles auf eine Seite bringen, die quadratische Gleichung lösen, Kandidaten mit \\(\\mathbb{D}\\) vergleichen.'; },
        loesung: function(A){ return poly(1, -(A.r1 + A.r2), A.r1 * A.r2) + ' = 0:\\ ' + mengeTex(A.L); } },

      'bruchfalle': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'bf|' + A.form + '|' + A.p + '|' + A.k + '|' + A.c; },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var form = Math.random() < 0.25 ? 2 : 1, p, r1, r2, k, c, t;
          if (form === 2){ p = zufallG(2, 9); r1 = p; r2 = -1 - p; k = 0; c = 2 * p;
            t = bruch(1, xm(p)) + ' + 1 = ' + bruch(c, 'x^2 - ' + p * p); }
          else {
            p = ohne0(-6, 6);
            if (Math.random() < 0.6){ r1 = p; do r2 = zufallG(-7, 7); while (r2 === p); }
            else { do { r1 = zufallG(-7, 7); r2 = zufallG(-7, 7); } while (r1 === r2 || r1 === p || r2 === p); }
            k = r1 + r2; c = -r1 * r2;
            t = bruch('x^2', xm(p)) + ' = ' + bruch(lin(k, c), xm(p)); }
          var W = [r1, r2].sort(function(a, b){ return a - b; });
          return { form: form, p: p, k: k, c: c, W: W, L: W.filter(function(v){ return v !== p; }), text: 'Löse \\(' + t + '\\).' }; },
        fehler: function(A){
          if (A.L.length < 2) return [[{ L: mText(A.W) }, 'Definitionsmenge'], [{ L: mText([A.p]) }, 'Definitionsmenge']];
          return [[{ L: mText([A.W[1]]) }, 'zwei']]; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (ist(m, A.L)) return null;
          if (A.L.length < 2 && (ist(m, A.W) || ist(m, [A.p]))) return 'Vergleiche jeden Kandidaten mit der Definitionsmenge.';
          if (A.L.length === 2 && m.werte.length === 1 && A.L.some(function(v){ return gl(v, m.werte[0]); })) return 'Beide Kandidaten liegen in \\(\\mathbb{D}\\): Die Gleichung hat zwei Lösungen.';
          return (A.form === 2 ? 'Faktorisiere \\(x^2 - ' + A.p * A.p + '\\), multipliziere mit dem Hauptnenner' : 'Multipliziere mit \\(' + xm(A.p) + '\\)') + ', löse die quadratische Gleichung und vergleiche die Kandidaten mit \\(\\mathbb{D}\\).'; },
        loesung: function(A){ return poly(1, -(A.W[0] + A.W[1]), A.W[0] * A.W[1]) + ' = 0 \\Rightarrow x_1 = ' + tz(A.W[0]) + ',\\ x_2 = ' + tz(A.W[1]) + ' §§ \\mathbb{D} = \\mathbb{R} \\setminus \\{' + (A.form === 2 ? '-' + A.p + ';\\ ' + A.p : tz(A.p)) + '\\}:\\ ' + mengeTex(A.L); } }
    };

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false;
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      var letzte = [];
      function neu(){
        A = T.neu();
        for (var v = 0; v < 40 && (gesperrt(T, A) || letzte.indexOf(T.schl(A)) >= 0); v++) A = T.neu();
        letzte.push(T.schl(A)); if (letzte.length > 5) letzte.shift();   // keine Dublette in einer Fünferserie
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '"' + (f === 'L' ? ' class="menge" placeholder="{ … }"' : '') + '>';
            return '<select aria-label="' + f + '" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        setzen(auf); setzen(ein);   // auch das Eingabemuster neu setzen (sonst steht nach «Neue Zahlen» rohes LaTeX da)
      }
      function pruefen(){
        if (geloest) return;
        var e = {}, leer = false, kaputt = false, komma = false, kommaM = false;
        ein.querySelectorAll('select').forEach(function(w){ e[w.dataset.f] = w.value; if (!w.value) leer = true; });
        ein.querySelectorAll('input').forEach(function(i){
          if (i.dataset.f === 'L'){ e.L = i.value; var mm = menge(i.value); if (mm.leer) leer = true; if (mm.kommaM) kommaM = true; return; }
          var r = zahl(i.value); e[i.dataset.f] = r.wert;
          if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; if (r.komma) komma = true;
          i.classList.toggle('falsch', !r.leer && isNaN(r.wert)); });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = 'Fülle alle Felder aus.'; return; }
        if (kommaM){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = KOMMA_M; return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>-3</code>, <code>0.5</code>, <code>1/2</code>.'; return; }
        versuche++;
        var f = T.pruefen(A, e);
        if (f === null){
          serie = versuche === 1 ? serie + 1 : 0; geloest = true;
          rueck.className = 'ue-rueck richtig';
          rueck.innerHTML = '✓ Richtig' + (komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + ' <button type="button" class="ue-weiter">Nächste</button>';
          rueck.querySelector('.ue-weiter').addEventListener('click', neu);
        } else {
          serie = 0; rueck.className = 'ue-rueck falsch';
          rueck.innerHTML = f + (versuche >= 2 ? ' <details class="ue-loes"><summary>Lösung</summary>' + T.loesung(A).split(' §§ ').map(function(t){ return '<span class="ue-lz">\\(' + t + '\\)</span>'; }).join(' ') + '</details>' : '');
        }
        zaehler.textContent = serie + ' in Folge' + (serie >= 3 ? ' ✓' : '');
        setzen(rueck);
      }
      box.querySelector('.ue-pruefen').addEventListener('click', pruefen);
      box.querySelector('.ue-neu').addEventListener('click', neu);
      ein.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') pruefen(); });
      neu();
    });
  })();
})();
</script>
