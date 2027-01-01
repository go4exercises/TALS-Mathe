<script>
/* Leitprogramm Exponential- und Logarithmusgleichungen (Schwerpunktfach 2.2b) — Umformer mit Aufgabenleiste (Kapitel 1–5),
   Übungen mit Rückmeldung (25.12.2026). Grundgerüst (Zahlen und Mengen lesen, Aufgabenleiste, Umformer, Übungsrahmen) aus dem
   Leitprogramm «Quadratische Gleichungen» (scripts/lp/quadratische-gleichungen/seite.js), erweitert um: Näherungslösungen
   (K.naeh: auf drei Dezimalen, Toleranz 0.0005), eigene Schlusszeile (K.fertig), eigenes Antwortfeld (K.vor, Sachaufgabe).
   Notation wie im Leitprogramm Logarithmen: log_a(b), lg(b); Lösungsmenge 𝕃 mit Strichpunkt, leere Menge {}.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Gleichung · orange = Umformung, Substitution u · grün = Lösungen ·
   rot = Fehler, Scheinlösung. Zahlen mit Dezimalpunkt. */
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
     Menge, «R» oder «ℝ» für alle Zahlen. Getrennt wird mit Strichpunkt; «0, 3» (Komma mit Leerschlag)
     gilt auch als Trenner. */
  function zahl(s){
    var komma = /\d,\d/.test(s);
    s = String(s).trim().replace(/\u2212/g, '-').replace(/(\d),(\d)/g, '$1.$2').replace(/\s+/g, '').replace(/^\+/, '');
    if (!s) return { wert: NaN, leer: true };
    var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(-?\d+(?:\.\d+)?)$/);
    if (m){ var nen = parseFloat(m[2]); return { wert: nen === 0 ? NaN : parseFloat(m[1]) / nen, komma: komma }; }   // «1/0» ist keine Zahl
    return { wert: /^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN, komma: komma };
  }
  function menge(s){
    var t = String(s).trim().replace(/\u2212/g, '-');
    if (!t) return { leer: true };
    var komma = false;
    t = t.replace(/^𝕃\s*=\s*/, '').replace(/^L\s*=\s*/i, '');
    if (/^(r|ℝ|\{\s*(r|ℝ)\s*\}|alle|alle zahlen)$/i.test(t)) return { alle: true, werte: [] };
    t = t.replace(/^\{/, '').replace(/\}$/, '').trim();
    if (!t || /^(leer|keine|∅)$/i.test(t)) return { werte: [], komma: komma };
    if (/^[a-z]\w*\s*=/i.test(t)) return { kaputt: true, xgleich: true };
    /* Ein Komma wird in einer Menge nie umgedeutet: «{1,2}» kann {1; 2} oder {1.2} heissen, «{3,0}» {3; 0} oder {3}.
       Weder richtig noch falsch, sondern ein Hinweis auf die Schreibweise (Prüfung 26.12.2026, M3). */
    if (/,/.test(t)) return { kaputt: true, kommaM: true };
    t = t.replace(/-\s+(?=[\d.])/g, '-');   // «- 3» wie «-3»
    var teile = t.split(/;|\||\s+/), w = [];
    for (var i = 0; i < teile.length; i++){
      if (!teile[i].trim()) continue;
      var r = zahl(teile[i]); if (isNaN(r.wert)) return { kaputt: true };
      if (r.komma) komma = true;
      if (!w.some(function(v){ return gl(v, r.wert); })) w.push(r.wert);
    }
    if (!w.length) return { kaputt: true };   // nur Trennzeichen («{;}») ist keine Menge
    return { werte: w, komma: komma };
  }
  /* Vergleich mit der Soll-Menge: soll = Zahlenliste, [] (leer) oder 'R' (alle). */
  function mengeGleich(e, soll, tol){
    if (soll === 'R') return !!e.alle;
    if (e.alle) return false;
    if (e.werte.length !== soll.length) return false;
    return soll.every(function(v){ return e.werte.some(function(w){ return tol ? Math.abs(v - w) < tol : gl(v, w); }); });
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
    (o.xm || []).forEach(function(t){ el(g, 'text', { x: X(t), y: Y(Math.max(0, y0)) + 13, 'text-anchor': 'middle', 'class': 'skala' }, z(t)); });
    (o.ym || []).forEach(function(t){ el(g, 'text', { x: X(Math.max(0, x0)) - 5, y: Y(t) + 4, 'text-anchor': 'end', 'class': 'skala' }, z(t)); });
    var ebene = el(svg, 'g', {}), schilder = el(svg, 'g', {});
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
      return '<div class="uf-zeile"><span class="uf-gl">\\(' + K.z + '\\)</span><span class="uf-op">' + (op ? '\\(' + op + '\\)' : '') + '</span></div>';
    }
    function meldung(cls, html){ rueck.className = 'uf-rueck ' + cls; rueck.innerHTML = html; setzen(rueck); }
    function zeichnen(){
      if (!A){ verl.innerHTML = ''; frage.innerHTML = ''; wahl.innerHTML = ''; return; }
      var html = '', zeilen = [];
      pfad.forEach(function(id, j){ if (knoten(id).z != null) zeilen.push([id, ops[j]]); });
      zeilen.forEach(function(p){ html += zeile(p[0], p[1]); });
      verl.innerHTML = html;
      var K = knoten(pfad[pfad.length - 1]);
      zur.disabled = pfad.length < 2 || fertig;
      if (fertig){
        frage.innerHTML = '';
        wahl.innerHTML = '<div class="uf-loesung">\\(' + (K.fertig || mengeTex(K.L)) + '\\)</div>' + (K.probe ? '<p class="uf-probe">Probe: \\(' + K.probe + '\\)</p>' : '');
      } else if (K.w){
        frage.innerHTML = K.frage || 'Wähle den nächsten Schritt:';
        wahl.innerHTML = K.w.map(function(o, j){ return '<button type="button" class="uf-knopf" data-j="' + j + '">' + o[0] + '</button>'; }).join('');
        wahl.querySelectorAll('.uf-knopf').forEach(function(b){ b.addEventListener('click', function(){ waehle(+b.dataset.j); }); });
      } else if (K.feld){
        frage.innerHTML = K.frage || 'Fülle die Lücke:';
        wahl.innerHTML = '<span class="uf-feld">' + K.feld.muster.replace(/\{([a-z]\w*)\}/g, function(m, f){
          return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">'; })
          + '</span><button type="button" class="uf-pruefen">Prüfen</button>';
        wahl.querySelector('.uf-pruefen').addEventListener('click', feldPruefen);
        wahl.querySelectorAll('input').forEach(function(i){ i.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') feldPruefen(); }); });
      } else if (K.L != null){
        frage.innerHTML = K.frage || 'Gib die Lösungsmenge an (mehrere Lösungen mit Strichpunkt, leere Menge <code>{}</code>):';
        wahl.innerHTML = '<span class="uf-feld">\\(' + (K.vor || '\\mathbb{L} = ') + '\\)<input type="text" class="uf-menge" inputmode="text" autocomplete="off" aria-label="Lösungsmenge" placeholder="{ … }"></span><button type="button" class="uf-pruefen">Prüfen</button>';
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
      if (K.vor){   // Antwortfeld einer Sachaufgabe («n = »): eine Zahl, keine Menge
        if (e.leer) return meldung('hinweis', 'Gib die Anzahl Jahre ein, zum Beispiel <code>5</code>.');
        if (e.kaputt || e.alle || !e.werte.length || e.werte.length > 1) return meldung('hinweis', 'Gesucht ist eine Anzahl Jahre: eine einzige Zahl, zum Beispiel <code>5</code>.');
      }
      if (e.leer) return meldung('hinweis', 'Gib die Lösungsmenge ein, zum Beispiel <code>{2; -1}</code>, <code>{}</code> oder <code>R</code>.');
      if (e.kommaM) return meldung('hinweis', KOMMA_M);
      if (e.kaputt) return meldung('hinweis', e.xgleich ? 'Gefragt ist die Lösungsmenge, zum Beispiel <code>{3}</code> statt <code>x = 3</code>.' : 'Trenne die Lösungen mit Strichpunkt: <code>{0; 3}</code>. Brüche als <code>1/3</code>.');
      if (mengeGleich(e, K.L, K.naeh ? 0.00051 : 0)){
        fertig = true; meldung('richtig', '✓ Richtig' + (e.komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + '.'); zeichnen(); pruefen(); return;
      }
      var soll = K.L, t;
      if (K.Lfalsch) for (var q = 0; q < K.Lfalsch.length; q++) if (mengeGleich(e, K.Lfalsch[q][0], K.naeh || K.Lfalsch[q][0] === 'R' || !K.Lfalsch[q][0].every(function(v){ return gl(v, Math.round(v)); }) ? 0.0051 : 0)) return meldung('falsch', K.Lfalsch[q][1]);
      if (K.naeh && mengeGleich(e, soll, 0.02)) t = 'Fast. Runde erst das Ergebnis, und zwar auf drei Dezimalen.';
      else if (K.Ltipp && !e.alle) t = K.Ltipp;
      else if (soll === 'R') t = e.werte.length ? 'Die Aussage, die übrig bleibt, ist wahr — für <b>jedes</b> \\(x\\). Schreib <code>R</code>.' : 'Die Aussage ist wahr, nicht falsch: Jede Zahl ist Lösung.';
      else if (!soll.length) t = e.alle ? 'Nicht jede Zahl ist Lösung: Hier erfüllt gar keine Zahl die Gleichung.' : 'Mach die Probe mit deiner Zahl in der gegebenen Gleichung: Erfüllt sie die Gleichung?';
      else if (e.alle) t = 'Nicht jede Zahl ist Lösung. Schau auf die letzte Zeile: Welche Zahl' + (soll.length > 1 ? 'en erfüllen' : ' erfüllt') + ' sie?';
      else if (!e.werte.length) t = soll.length > 1 ? 'Es gibt Lösungen: Schau auf die letzte Zeile.' : 'Es gibt eine Lösung: Schau auf die letzte Zeile' + (K.frage && /Definitionsmenge/.test(K.frage) ? ' und vergleiche mit der Definitionsmenge.' : '.');
      else if (e.werte.length < soll.length && e.werte.every(function(w){ return soll.some(function(v){ return gl(v, w); }); })) t = 'Es fehlt eine Lösung: In der letzten Zeile stehen zwei.';
      else t = 'Noch nicht. Schau auf die letzte Zeile und mach die Probe mit deiner Zahl.';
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
  var ODER = '\\;\\text{ oder }\\;';
  var KOMMA_M = 'Trenne die Elemente mit Strichpunkt und schreib Dezimalzahlen mit Punkt: <code>{0.5; 3}</code>.';
  var RUND = 'Berechne mit dem Taschenrechner (Basiswechsel) und runde auf drei Dezimalen. Gib die Lösungsmenge an:';
  var KEINFAKTOR = 'Die Basis einer Potenz ist kein Faktor: Teilen holt den Exponenten nicht herunter.';

  /* ---------- Kapitel 1: gleiche Basis, Exponenten vergleichen ----------
     Startgleichungen sind nicht die Beispiele der Clips (2^x = 64, 5^{2x-1} = 125, 4^x = 8, 3^x = -9). */
  umformerSim('sim1', [
    { text: 'Löse \\(3^{x+2} = 81\\).', k: {
      a: { z: '3^{x+2} = 81', w: [['\\(81\\) als Potenz von \\(3\\) schreiben', 'b'],
        ['beidseitig \\(:3\\): \\(x + 2 = 27\\)', '!' + KEINFAKTOR + ' \\(3^{x+2}\\) heisst nicht \\(3 \\cdot (x + 2)\\).'],
        ['Exponenten vergleichen: \\(x + 2 = 81\\)', '!Rechts steht noch keine Potenz von \\(3\\). Vergleichen darfst du erst, wenn beide Seiten dieselbe Basis haben.']] },
      b: { frage: 'Fülle die Lücke: \\(81\\) ist \\(3\\) hoch wie viel?', feld: { muster: '\\(81 = 3\\) hoch {n}', soll: { n: 4 },
        fehler: [[{ n: 27 }, '\\(3 \\cdot 27 = 81\\) ist eine Multiplikation. Gesucht ist der Exponent.']], tipp: 'Zähl die Faktoren: \\(3 \\cdot 3 = 9\\), \\(9 \\cdot 3 = 27\\), …', nach: 'c' } },
      c: { z: '3^{x+2} = 3^4', w: [['Exponenten vergleichen', 'd', '\\text{gleiche Basis}'], ['beidseitig \\(:3\\)', '?Erlaubt, gibt aber \\(3^{x+1} = 3^3\\) und bringt dich nicht weiter. Beide Seiten haben dieselbe Basis: Vergleiche die Exponenten.']] },
      d: { z: 'x + 2 = 4', w: [['beidseitig \\(-2\\)', 'e', '\\mid -2'], ['beidseitig \\(+2\\)', '?Erlaubt, gibt aber \\(x + 4 = 6\\) und bringt \\(x\\) nicht allein. Die Gegenoperation zu \\(+2\\) ist \\(-2\\).']] },
      e: { z: 'x = 2', L: [2], Lfalsch: [[[6], 'Vorzeichen: \\(x + 2 = 4\\) gibt \\(x = 4 - 2\\).'], [[4], 'Die \\(4\\) ist der ganze Exponent \\(x + 2\\). Gefragt ist \\(x\\).']], probe: '3^{2+2} = 3^4 = 81' } } },
    { text: 'Löse \\(8^x = 32\\).', k: {
      a: { z: '8^x = 32', w: [['beide Seiten als Potenz von \\(2\\) schreiben', 'b'],
        ['beidseitig \\(:8\\): \\(x = 4\\)', '!Probe: \\(8^4 = 4096\\), nicht \\(32\\). ' + KEINFAKTOR],
        ['Es gibt keine Lösung: \\(32\\) ist keine Potenz von \\(8\\).', '!Keine Potenz von \\(8\\) mit ganzem Exponenten, das stimmt. Der Exponent darf aber ein Bruch sein: \\(8\\) und \\(32\\) sind beide Potenzen von \\(2\\).']] },
      b: { frage: 'Fülle die Lücken: \\(8 = 2^3\\) und \\(32 = 2^5\\). Wie heisst der Exponent links?', feld: { muster: '\\(\\left(2^3\\right)^x = 2\\) hoch {m} \\(\\cdot\\, x\\)', soll: { m: 3 },
        tipp: 'Potenz einer Potenz: Die Exponenten werden multipliziert.', nach: 'c' } },
      c: { z: '2^{3x} = 2^5', w: [['Exponenten vergleichen', 'd', '\\text{gleiche Basis}']] },
      d: { z: '3x = 5', w: [['beidseitig \\(:3\\)', 'e', '\\mid :3'], ['beidseitig \\(-3\\)', '?Erlaubt, gibt aber \\(3x - 3 = 2\\) und bringt \\(x\\) nicht allein. \\(3x\\) heisst \\(3 \\cdot x\\): Die Gegenoperation ist \\(:3\\).']] },
      e: { z: 'x = \\frac{5}{3}', frage: 'Gib die Lösungsmenge an (Bruch als <code>5/3</code>):', L: [5 / 3], Lfalsch: [[[4], 'Probe: \\(8^4 = 4096\\).'], [[0.6], 'Kehrwert: \\(3x = 5\\) gibt \\(x = \\tfrac{5}{3}\\).']],
        probe: '8^{5/3} = \\left(\\sqrt[3]{8}\\right)^5 = 2^5 = 32' } } },
    { text: 'Löse \\(5^{x-1} = -25\\).', k: {
      a: { z: '5^{x-1} = -25', frage: 'Schau zuerst auf die rechte Seite. Was gilt?', w: [
        ['\\(-25 = 5^{-2}\\), also \\(x - 1 = -2\\)', '!\\(5^{-2}\\) ist \\(\\tfrac{1}{25}\\), eine positive Zahl. Ein negativer Exponent macht die Potenz klein, nicht negativ.'],
        ['Eine Potenz von \\(5\\) ist nie negativ.', 'b'],
        ['\\(-25 = (-5)^2\\), also \\(x - 1 = 2\\)', '!\\((-5)^2\\) ist \\(+25\\), nicht \\(-25\\). Und links steht die Basis \\(5\\), nicht \\(-5\\): Vergleichen geht nur bei gleicher Basis.']] },
      b: { z: '5^{x-1} \\gt 0 \\text{ für jedes } x', frage: 'Gib die Lösungsmenge an:', L: [],
        Lfalsch: [[[-1], 'Probe: \\(5^{-1-1} = \\tfrac{1}{25}\\), nicht \\(-25\\).'], [[3], 'Probe: \\(5^{3-1} = 25\\), nicht \\(-25\\).'], ['R', 'Kein \\(x\\) macht \\(5^{x-1}\\) negativ.']] } } },
    { text: 'Löse \\(2^{3x-4} = \\tfrac{1}{16}\\).', k: {
      a: { z: '2^{3x-4} = \\tfrac{1}{16}', w: [['\\(\\tfrac{1}{16}\\) als Potenz von \\(2\\) schreiben', 'b'],
        ['Es gibt keine Lösung: Rechts steht ein Bruch.', '!Ein Bruch zwischen \\(0\\) und \\(1\\) ist positiv. Negative Exponenten liefern genau solche Werte.']] },
      b: { frage: 'Fülle die Lücke:', feld: { muster: '\\(\\tfrac{1}{16} = 2\\) hoch {n}', soll: { n: -4 },
        fehler: [[{ n: 4 }, '\\(2^4 = 16\\). Für den Kehrwert \\(\\tfrac{1}{16}\\) braucht es den Exponenten mit Minus.'], [{ n: -8 }, '\\(2 \\cdot 8 = 16\\) ist eine Multiplikation. \\(16 = 2^4\\).']],
        tipp: '\\(16 = 2^4\\), und der Kehrwert hat den Exponenten mit Minus.', nach: 'c' } },
      c: { z: '2^{3x-4} = 2^{-4}', w: [['Exponenten vergleichen', 'd', '\\text{gleiche Basis}']] },
      d: { z: '3x - 4 = -4', w: [['beidseitig \\(+4\\)', 'e', '\\mid +4'], ['beidseitig \\(-4\\)', '?Erlaubt, gibt aber \\(3x - 8 = -8\\) und bringt \\(x\\) nicht allein. Die Gegenoperation zu \\(-4\\) ist \\(+4\\).']] },
      e: { z: '3x = 0', w: [['beidseitig \\(:3\\)', 'f', '\\mid :3'], ['Es gibt keine Lösung.', '!\\(3x = 0\\) hat eine Lösung: \\(0 : 3 = 0\\). Null ist eine Zahl wie jede andere.']] },
      f: { z: 'x = 0', L: [0], Lfalsch: [[[], '\\(x = 0\\) ist eine Lösung, nicht «keine Lösung».']], probe: '2^{3 \\cdot 0 - 4} = 2^{-4} = \\tfrac{1}{16}' } } },
    { text: 'Löse \\(9^{x+1} = 3^{x+5}\\).', k: {
      a: { z: '9^{x+1} = 3^{x+5}', w: [['links \\(9 = 3^2\\) einsetzen', 'b'],
        ['Exponenten vergleichen: \\(x + 1 = x + 5\\)', '!Die Basen sind verschieden (\\(9\\) und \\(3\\)). Exponenten vergleichen darfst du erst bei gleicher Basis.']] },
      b: { z: '\\left(3^2\\right)^{x+1} = 3^{x+5}', frage: 'Potenz einer Potenz: Wie heisst die linke Seite?', w: [
        ['\\(3^{2x+2}\\)', 'c'], ['\\(3^{2x+1}\\)', '!Die \\(2\\) multipliziert den ganzen Exponenten: \\(2 \\cdot (x + 1) = 2x + 2\\).'], ['\\(3^{x+3}\\)', '!Bei der Potenz einer Potenz werden die Exponenten multipliziert, nicht addiert.']] },
      c: { z: '3^{2x+2} = 3^{x+5}', w: [['Exponenten vergleichen', 'd', '\\text{gleiche Basis}']] },
      d: { z: '2x + 2 = x + 5', w: [['beidseitig \\(-x\\)', 'e', '\\mid -x'], ['beidseitig \\(-2\\)', 'e2', '\\mid -2']] },
      e: { z: 'x + 2 = 5', w: [['beidseitig \\(-2\\)', 'f', '\\mid -2']] },
      e2: { z: '2x = x + 3', w: [['beidseitig \\(-x\\)', 'f', '\\mid -x']] },
      f: { z: 'x = 3', L: [3], Lfalsch: [[[4], 'Das gäbe \\(2x + 1 = x + 5\\): Die \\(2\\) gilt für den ganzen Exponenten \\(x + 1\\).']], probe: '9^{4} = 6561 \\text{ und } 3^{8} = 6561' } } },
    { text: 'Löse \\(10^{2x} = 0.001\\).', k: {
      a: { z: '10^{2x} = 0.001', w: [['\\(0.001\\) als Potenz von \\(10\\) schreiben', 'b'],
        ['Es gibt keine Lösung: \\(0.001\\) ist zu klein.', '!\\(0.001\\) ist klein, aber positiv. Negative Exponenten liefern solche Werte.']] },
      b: { frage: 'Fülle die Lücke:', feld: { muster: '\\(0.001 = 10\\) hoch {n}', soll: { n: -3 },
        fehler: [[{ n: 3 }, '\\(10^3 = 1000\\). Für \\(0.001 = \\tfrac{1}{1000}\\) braucht es das Minus.'], [{ n: -2 }, '\\(10^{-2} = 0.01\\). Die \\(1\\) steht an der dritten Stelle nach dem Punkt.']],
        tipp: 'An welcher Stelle nach dem Punkt steht die \\(1\\)?', nach: 'c' } },
      c: { z: '10^{2x} = 10^{-3}', w: [['Exponenten vergleichen', 'd', '\\text{gleiche Basis}']] },
      d: { z: '2x = -3', w: [['beidseitig \\(:2\\)', 'e', '\\mid :2'], ['beidseitig \\(-2\\)', '?Erlaubt, gibt aber \\(2x - 2 = -5\\) und bringt \\(x\\) nicht allein. \\(2x\\) heisst \\(2 \\cdot x\\): Die Gegenoperation ist \\(:2\\).']] },
      e: { z: 'x = -1.5', L: [-1.5], Lfalsch: [[[1.5], 'Das Vorzeichen fehlt: \\(10^{2 \\cdot 1.5} = 1000\\).'], [[], 'Die rechte Seite ist positiv; ein negativer Exponent ist erlaubt.']], probe: '10^{2 \\cdot (-1.5)} = 10^{-3} = 0.001' } } }
  ]);

  /* ---------- Kapitel 2: logarithmieren ----------
     Nicht die Beispiele des Clips (3^x = 20, 5 · 2^x = 60, 2^{x+1} = 3^x). */
  umformerSim('sim2', [
    { text: 'Löse \\(2^x = 11\\): exakt und auf drei Dezimalen.', k: {
      a: { z: '2^x = 11', frage: '\\(11\\) ist keine Potenz von \\(2\\). Wie heisst die exakte Lösung?', w: [
        ['\\(x = \\log_2(11)\\)', 'b', '\\text{Definition}'], ['\\(x = \\log_{11}(2)\\)', '!Basis und Argument sind vertauscht. Frag: «\\(2\\) hoch was gibt \\(11\\)?» Die Basis der Potenz ist die Basis des Logarithmus.'],
        ['\\(x = \\tfrac{11}{2}\\)', '!Probe: \\(2^{5.5} \\approx 45.3\\), nicht \\(11\\). ' + KEINFAKTOR]] },
      b: { z: 'x = \\log_2(11)', frage: RUND, L: [3.459], naeh: true, fertig: '\\mathbb{L} = \\{\\log_2(11)\\},\\quad \\log_2(11) \\approx 3.459',
        Lfalsch: [[[0.289], 'Oben und unten vertauscht: \\(\\log_2(11) = \\dfrac{\\lg(11)}{\\lg(2)}\\). Kontrolle: Die Lösung liegt zwischen \\(3\\) und \\(4\\).'], [[0.74], 'Das ist \\(\\lg\\!\\left(\\tfrac{11}{2}\\right)\\). Der Basiswechsel ist ein Quotient zweier Logarithmen: \\(\\dfrac{\\lg(11)}{\\lg(2)}\\).']],
        probe: '2^{3.459} \\approx 11.00' } } },
    { text: 'Löse \\(4 \\cdot 3^x = 100\\): exakt und auf drei Dezimalen.', k: {
      a: { z: '4 \\cdot 3^x = 100', w: [['beidseitig \\(:4\\)', 'b', '\\mid :4'],
        ['zusammenfassen: \\(12^x = 100\\)', '!\\(4 \\cdot 3^x\\) ist nicht \\((4 \\cdot 3)^x\\): Der Exponent gehört nur zur \\(3\\). Stell zuerst die Potenz allein.'],
        ['\\(x = \\log_3(100)\\)', '!Vor der Potenz steht noch der Faktor \\(4\\). Stell zuerst die Potenz allein.']] },
      b: { z: '3^x = 25', frage: 'Die Potenz steht allein. Wie heisst die exakte Lösung?', w: [['\\(x = \\log_3(25)\\)', 'c', '\\text{Definition}'], ['\\(x = \\log_{25}(3)\\)', '!Basis und Argument sind vertauscht: «\\(3\\) hoch was gibt \\(25\\)?»'],
        ['\\(x = 2\\), denn \\(25 = 5^2\\)', '!\\(25\\) ist eine Potenz von \\(5\\), nicht von \\(3\\): \\(3^2 = 9\\).']] },
      c: { z: 'x = \\log_3(25)', frage: RUND, L: [2.93], naeh: true, fertig: '\\mathbb{L} = \\{\\log_3(25)\\},\\quad \\log_3(25) \\approx 2.930',
        Lfalsch: [[[0.341], 'Oben und unten vertauscht: \\(\\dfrac{\\lg(25)}{\\lg(3)}\\). Kontrolle: Die Lösung liegt knapp unter \\(3\\), denn \\(3^3 = 27\\).']], probe: '4 \\cdot 3^{2.930} \\approx 100.0' } } },
    { text: 'Löse \\(5^{2x-1} = 40\\): exakt und auf drei Dezimalen.', k: {
      a: { z: '5^{2x-1} = 40', frage: 'Die Potenz steht allein. Was gibt die Definition des Logarithmus?', w: [
        ['\\(2x - 1 = \\log_5(40)\\)', 'b', '\\text{Definition}'], ['\\(x = \\log_5(40)\\)', '!Der Logarithmus liefert den <b>ganzen</b> Exponenten, und der heisst hier \\(2x - 1\\).'],
        ['\\(2x - 1 = 8\\), denn \\(40 : 5 = 8\\)', '!' + KEINFAKTOR + ' Probe: \\(5^8 = 390\\,625\\).']] },
      b: { z: '2x - 1 = \\log_5(40)', w: [['beidseitig \\(+1\\), dann \\(:2\\)', 'c', '\\mid +1,\\ :2'], ['beidseitig \\(:2\\), dann \\(+1\\)', '!Die Reihenfolge zählt: Beim Teilen durch \\(2\\) wird auch die \\(-1\\) geteilt. Erst \\(+1\\), dann \\(:2\\).']] },
      c: { z: 'x = \\dfrac{\\log_5(40) + 1}{2}', frage: RUND, L: [1.646], naeh: true, fertig: '\\mathbb{L} = \\left\\{\\tfrac{\\log_5(40) + 1}{2}\\right\\},\\quad x \\approx 1.646',
        Lfalsch: [[[2.292], 'Das ist \\(\\log_5(40)\\), also der Exponent \\(2x - 1\\). Jetzt noch \\(+1\\) und \\(:2\\).'], [[2.792], 'Der Bruchstrich gilt für den ganzen Zähler: \\((2.292 + 1) : 2\\). Setz den Zähler am Rechner in Klammern.'], [[2.146], 'Die Reihenfolge zählt: erst \\(+1\\), dann \\(:2\\). Hier ist zuerst geteilt worden.']],
        probe: '5^{2 \\cdot 1.646 - 1} = 5^{2.292} \\approx 40.0' } } },
    { text: 'Löse \\(10^x + 7 = 3\\).', k: {
      a: { z: '10^x + 7 = 3', w: [['beidseitig \\(-7\\)', 'b', '\\mid -7'], ['\\(x = \\lg(3) - 7\\)', '!Erst die Potenz allein stellen, dann logarithmieren. Für eine Summe gibt es kein Logarithmengesetz.']] },
      b: { z: '10^x = -4', frage: 'Was jetzt?', w: [['\\(x = \\lg(-4)\\)', '!\\(\\lg(-4)\\) gibt es nicht: Das Argument eines Logarithmus muss positiv sein. Was heisst das für die Gleichung?'],
        ['Eine Potenz von \\(10\\) ist nie negativ.', 'c'], ['\\(x = -\\lg(4)\\)', '!Probe: \\(10^{-\\lg(4)} = \\tfrac{1}{4}\\), eine positive Zahl. Das Minus im Exponenten macht die Potenz nicht negativ.']] },
      c: { z: '10^x \\gt 0 \\text{ für jedes } x', frage: 'Gib die Lösungsmenge an:', L: [], Lfalsch: [[[-0.602], 'Probe: \\(10^{-0.602} \\approx 0.25\\), nicht \\(-4\\).'], [[0.602], 'Probe: \\(10^{0.602} \\approx 4\\), nicht \\(-4\\).'], ['R', 'Kein \\(x\\) macht \\(10^x\\) negativ.']] } } },
    { text: 'Löse \\(3^x = 2^{x+2}\\): exakt und auf drei Dezimalen.', k: {
      a: { z: '3^x = 2^{x+2}', frage: 'Zwei verschiedene Basen, und keine ist eine Potenz der anderen. Was hilft?', w: [
        ['beide Seiten logarithmieren (mit \\(\\lg\\))', 'b', '\\mid \\lg'], ['Exponenten vergleichen: \\(x = x + 2\\)', '!Die Basen sind verschieden. Exponenten vergleichen geht nur bei gleicher Basis.'],
        ['beidseitig \\(:2^x\\)', 'q', '\\mid :2^x']] },
      b: { z: '\\lg\\left(3^x\\right) = \\lg\\left(2^{x+2}\\right)', frage: 'Die Potenzregel holt die Exponenten nach vorn. Welche Zeile stimmt?', w: [
        ['\\(x \\cdot \\lg(3) = (x + 2) \\cdot \\lg(2)\\)', 'c', '\\text{Potenzregel}'], ['\\(x \\cdot \\lg(3) = x + 2 \\cdot \\lg(2)\\)', '!Der ganze Exponent \\(x + 2\\) kommt nach vorn. Ohne Klammer wird nur die \\(2\\) mit \\(\\lg(2)\\) multipliziert.'],
        ['\\(\\lg(3x) = \\lg(2x + 4)\\)', '!Der Exponent wird zum Faktor <b>vor</b> dem Logarithmus, nicht im Argument: \\(\\lg\\left(3^x\\right) = x \\cdot \\lg(3)\\).']] },
      c: { z: 'x \\cdot \\lg(3) = x \\cdot \\lg(2) + 2 \\cdot \\lg(2)', frage: 'Das ist eine lineare Gleichung: \\(\\lg(3)\\) und \\(\\lg(2)\\) sind Zahlen. Bring alle \\(x\\) auf eine Seite:', w: [
        ['beidseitig \\(-x \\cdot \\lg(2)\\), dann \\(x\\) ausklammern', 'd', '\\mid -x \\cdot \\lg(2)'], ['beidseitig \\(:x\\)', '!Dann bleibt rechts \\(\\tfrac{2 \\cdot \\lg(2)}{x}\\) stehen, und \\(x\\) ist nicht allein. Sammle die \\(x\\)-Glieder auf einer Seite.']] },
      d: { z: 'x \\cdot \\left(\\lg(3) - \\lg(2)\\right) = 2 \\cdot \\lg(2)', w: [['beidseitig durch die Klammer teilen', 'e', '\\mid :(\\lg(3) - \\lg(2))']] },
      e: { z: 'x = \\dfrac{2 \\cdot \\lg(2)}{\\lg(3) - \\lg(2)}', frage: 'Berechne mit dem Taschenrechner und runde auf drei Dezimalen. Gib die Lösungsmenge an:', L: [3.419], naeh: true,
        fertig: '\\mathbb{L} = \\left\\{\\tfrac{2 \\cdot \\lg(2)}{\\lg(3) - \\lg(2)}\\right\\},\\quad x \\approx 3.419',
        Lfalsch: [[[0.961], 'Der Nenner ist die ganze Differenz \\(\\lg(3) - \\lg(2)\\). Setz ihn am Rechner in Klammern.']], probe: '3^{3.419} \\approx 42.8 \\text{ und } 2^{5.419} \\approx 42.8' },
      q: { z: '\\left(\\tfrac{3}{2}\\right)^x = 4', frage: 'Links steht eine einzige Potenz: \\(\\tfrac{3^x}{2^x} = \\left(\\tfrac{3}{2}\\right)^x\\), rechts \\(2^2 = 4\\). Wie heisst die exakte Lösung?', w: [
        ['\\(x = \\log_{1.5}(4)\\)', 'r', '\\text{Definition}'], ['\\(x = \\log_4(1.5)\\)', '!Basis und Argument sind vertauscht: «\\(1.5\\) hoch was gibt \\(4\\)?»']] },
      r: { z: 'x = \\log_{1.5}(4)', frage: RUND, L: [3.419], naeh: true, fertig: '\\mathbb{L} = \\{\\log_{1.5}(4)\\},\\quad \\log_{1.5}(4) \\approx 3.419',
        Lfalsch: [[[0.292], 'Oben und unten vertauscht: \\(\\dfrac{\\lg(4)}{\\lg(1.5)}\\).']], probe: '3^{3.419} \\approx 42.8 \\text{ und } 2^{5.419} \\approx 42.8' } } },
    { text: 'Löse \\(6 \\cdot 0.5^x = 0.75\\).', k: {
      a: { z: '6 \\cdot 0.5^x = 0.75', w: [['beidseitig \\(:6\\)', 'b', '\\mid :6'], ['zusammenfassen: \\(3^x = 0.75\\)', '!\\(6 \\cdot 0.5^x\\) ist nicht \\((6 \\cdot 0.5)^x\\): Der Exponent gehört nur zu \\(0.5\\).']] },
      b: { z: '0.5^x = 0.125', frage: 'Schau genau hin, bevor du zum Rechner greifst: \\(0.5 = \\tfrac{1}{2}\\) und \\(0.125 = \\tfrac{1}{8}\\).', w: [
        ['beide Seiten als Potenz von \\(\\tfrac{1}{2}\\) schreiben', 'c'], ['\\(x = \\log_{0.5}(0.125)\\) eintippen', '?Richtig, und der Rechner gäbe \\(3\\). Es geht aber ohne ihn: \\(\\tfrac{1}{8} = \\left(\\tfrac{1}{2}\\right)^3\\). Prüf immer zuerst, ob sich die Exponenten vergleichen lassen.']] },
      c: { z: '\\left(\\frac{1}{2}\\right)^x = \\left(\\frac{1}{2}\\right)^3', w: [['Exponenten vergleichen', 'd', '\\text{gleiche Basis}']] },
      d: { z: 'x = 3', L: [3], Lfalsch: [[[-3], 'Die Basis ist \\(\\tfrac{1}{2}\\), nicht \\(2\\): \\(\\left(\\tfrac{1}{2}\\right)^3 = \\tfrac{1}{8}\\). Mit der Basis \\(2\\) wäre der Exponent \\(-3\\).']], probe: '6 \\cdot 0.5^3 = 6 \\cdot 0.125 = 0.75' } } }
  ]);

  /* ---------- Kapitel 3: ausklammern und substituieren ----------
     Nicht die Beispiele des Clips (2^{x+3} + 2^x = 45, 4^x − 2 · 2^x − 8 = 0). */
  function uFeld(u1, u2, nach){
    return { muster: '\\(u_1 = \\) {p} \\(\\quad u_2 = \\) {q}', nach: nach, beispiel: { p: u1, q: u2 },
      pruef: function(e){
        if ((gl(e.p, u1) && gl(e.q, u2)) || (gl(e.p, u2) && gl(e.q, u1))) return null;
        if ((gl(e.p, -u1) && gl(e.q, -u2)) || (gl(e.p, -u2) && gl(e.q, -u1))) return 'Die Vorzeichen sind vertauscht. Setz deine Werte zur Probe in die quadratische Gleichung ein.';
        if (gl(e.p, u1) || gl(e.p, u2) || gl(e.q, u1) || gl(e.q, u2)) return 'Eine der beiden Lösungen stimmt. Rechne die andere nach.';
        return 'Löse die quadratische Gleichung, zum Beispiel mit dem Zweiklammersatz oder der Mitternachtsformel.'; } };
  }
  var NEGU = 'Eine Potenz mit positiver Basis ist nie negativ: Aus diesem \\(u\\) entsteht keine Lösung.';
  umformerSim('sim3', [
    { text: 'Löse \\(3^{x+2} - 3^x = 72\\).', k: {
      a: { z: '3^{x+2} - 3^x = 72', frage: 'Links steht eine Differenz von Potenzen. Was ist erlaubt?', w: [
        ['\\(3^{x+2} = 3^x \\cdot 3^2\\) schreiben und \\(3^x\\) ausklammern', 'b'],
        ['Exponenten abziehen: \\((x + 2) - x = \\log_3(72)\\)', '!Exponenten darf man nur bei einem Produkt oder Quotienten von Potenzen verrechnen. Hier steht eine Differenz.'],
        ['zusammenfassen: \\(3^{2} = 72\\)', '!\\(3^{x+2} - 3^x\\) ist nicht \\(3^{(x+2) - x}\\). Das gälte für den Quotienten \\(3^{x+2} : 3^x\\).']] },
      b: { z: '3^x \\cdot \\left(3^2 - 1\\right) = 72', frage: 'Rechne die Klammer aus:', feld: { muster: '\\(3^x \\cdot \\) {k} \\(= 72\\)', soll: { k: 8 }, fehler: [[{ k: 9 }, 'In der Klammer steht \\(3^2 - 1\\): Die \\(1\\) kommt vom zweiten Glied \\(3^x = 3^x \\cdot 1\\).'], [{ k: 5 }, '\\(3^2\\) ist \\(9\\), nicht \\(6\\).']],
        tipp: '\\(3^2 - 1 = \\ldots\\)', nach: 'c' } },
      c: { z: '8 \\cdot 3^x = 72', w: [['beidseitig \\(:8\\)', 'd', '\\mid :8'], ['zusammenfassen: \\(24^x = 72\\)', '!\\(8 \\cdot 3^x\\) ist nicht \\((8 \\cdot 3)^x\\).']] },
      d: { z: '3^x = 9', w: [['Exponenten vergleichen: \\(3^x = 3^2\\)', 'e', '\\text{gleiche Basis}'], ['beidseitig \\(:3\\): \\(x = 3\\)', '!' + KEINFAKTOR + ' Probe: \\(3^3 = 27\\).']] },
      e: { z: 'x = 2', L: [2], probe: '3^4 - 3^2 = 81 - 9 = 72' } } },
    { text: 'Löse \\(9^x - 12 \\cdot 3^x + 27 = 0\\).', k: {
      a: { z: '9^x - 12 \\cdot 3^x + 27 = 0', frage: 'Drei Glieder, und \\(9^x = \\left(3^x\\right)^2\\). Was hilft?', w: [
        ['substituieren: \\(u = 3^x\\)', 'b', 'u = 3^x'], ['\\(3^x\\) ausklammern', '?Erlaubt, aber es bleibt \\(3^x \\cdot (3^x - 12) = -27\\): kein Produkt, das null ist. Weil \\(9^x\\) das Quadrat von \\(3^x\\) ist, hilft die Substitution.'],
        ['jedes Glied einzeln logarithmieren', '!Für eine Summe gibt es kein Logarithmengesetz: \\(\\lg(a + b)\\) ist nicht \\(\\lg(a) + \\lg(b)\\).']] },
      b: { z: 'u^2 - 12u + 27 = 0', frage: 'Eine quadratische Gleichung in \\(u\\). Gib ihre beiden Lösungen an:', feld: uFeld(3, 9, 'c') },
      c: { z: 'u = 3' + ODER + 'u = 9', frage: 'Jetzt zurück zu \\(x\\) (Rücksubstitution: \\(u = 3^x\\)). Beide \\(u\\) sind positiv.', w: [
        ['\\(3^x = 3\\) oder \\(3^x = 9\\)', 'd', '3^x = u'], ['\\(x = 3\\) oder \\(x = 9\\)', '!Das sind die Lösungen für \\(u\\). Gesucht ist \\(x\\): Setz für \\(u\\) wieder \\(3^x\\) ein.']] },
      d: { z: '3^x = 3' + ODER + '3^x = 9', L: [1, 2], Lfalsch: [[[3, 9], 'Das sind die Werte von \\(u\\). Gesucht sind die Exponenten: \\(3^x = 3\\) und \\(3^x = 9\\).'], [[2], '\\(3^x = 3\\) hat auch eine Lösung: \\(3^1 = 3\\).'], [[0, 2], '\\(3^0 = 1\\), nicht \\(3\\).']],
        probe: '9 - 36 + 27 = 0;\\ \\ 81 - 108 + 27 = 0' } } },
    { text: 'Löse \\(4^x + 2^x - 20 = 0\\).', k: {
      a: { z: '4^x + 2^x - 20 = 0', frage: '\\(4^x = \\left(2^2\\right)^x = \\left(2^x\\right)^2\\). Was hilft?', w: [
        ['substituieren: \\(u = 2^x\\)', 'b', 'u = 2^x'], ['zusammenfassen: \\(6^x = 20\\)', '!\\(4^x + 2^x\\) ist nicht \\((4 + 2)^x\\). Probe mit \\(x = 2\\): \\(16 + 4 = 20\\), aber \\(6^2 = 36\\).'],
        ['substituieren: \\(u = 4^x\\)', '?Geht, aber dann ist \\(2^x = \\sqrt{u}\\), und es entsteht eine Wurzelgleichung. Nimm die kleinere Potenz als \\(u\\).']] },
      b: { z: 'u^2 + u - 20 = 0', frage: 'Gib die beiden Lösungen der quadratischen Gleichung an:', feld: uFeld(4, -5, 'c') },
      c: { z: 'u = 4' + ODER + 'u = -5', frage: 'Rücksubstitution mit \\(u = 2^x\\). Was gilt für \\(u = -5\\)?', w: [
        ['\\(2^x = -5\\) hat keine Lösung; es bleibt \\(2^x = 4\\).', 'd', '2^x = u,\\ u \\gt 0'], ['\\(2^x = -5\\) gibt \\(x = -\\log_2(5)\\).', '!Probe: \\(2^{-\\log_2(5)} = \\tfrac{1}{5}\\), nicht \\(-5\\). ' + NEGU],
        ['Die ganze Gleichung hat keine Lösung.', '!Nur \\(u = -5\\) fällt weg. \\(u = 4\\) ist positiv und liefert eine Lösung.']] },
      d: { z: '2^x = 4', L: [2], Lfalsch: [[[4], 'Das ist \\(u\\). Gesucht ist \\(x\\) mit \\(2^x = 4\\).'], [[4, -5], 'Das sind die Werte von \\(u\\), und \\(u = -5\\) fällt weg. Gesucht ist \\(x\\) mit \\(2^x = 4\\).']], probe: '4^2 + 2^2 - 20 = 16 + 4 - 20 = 0' } } },
    { text: 'Löse \\(25^x - 6 \\cdot 5^x + 5 = 0\\).', k: {
      a: { z: '25^x - 6 \\cdot 5^x + 5 = 0', w: [['substituieren: \\(u = 5^x\\)', 'b', 'u = 5^x'], ['\\(25^x - 5^x\\) zu \\(20^x\\) zusammenfassen', '!Potenzen mit verschiedenen Basen lassen sich nicht subtrahieren. \\(25^x = \\left(5^x\\right)^2\\): Substituiere.']] },
      b: { z: 'u^2 - 6u + 5 = 0', frage: 'Gib die beiden Lösungen der quadratischen Gleichung an:', feld: uFeld(1, 5, 'c') },
      c: { z: 'u = 1' + ODER + 'u = 5', frage: 'Rücksubstitution mit \\(u = 5^x\\). Was gilt für \\(u = 1\\)?', w: [
        ['\\(5^x = 1\\) hat die Lösung \\(x = 0\\).', 'd', '5^x = u'], ['\\(5^x = 1\\) hat keine Lösung.', '!\\(5^0 = 1\\). Verworfen werden nur \\(u \\leq 0\\); die \\(1\\) ist positiv.'],
        ['\\(5^x = 1\\) hat die Lösung \\(x = 1\\).', '!\\(5^1 = 5\\). Welcher Exponent gibt \\(1\\)?']] },
      d: { z: '5^x = 1' + ODER + '5^x = 5', L: [0, 1], Lfalsch: [[[1], 'Es fehlt die Lösung aus \\(5^x = 1\\).'], [[1, 5], 'Das sind die Werte von \\(u\\). Gesucht sind die Exponenten.']], probe: '1 - 6 + 5 = 0;\\ \\ 25 - 30 + 5 = 0' } } },
    { text: 'Löse \\(2^{x+1} + 2^{x-1} = 20\\).', k: {
      a: { z: '2^{x+1} + 2^{x-1} = 20', frage: 'Zweimal dieselbe Potenz \\(2^x\\), nur verschoben. Klammere \\(2^x\\) aus:', w: [
        ['\\(2^x \\cdot \\left(2 + \\tfrac{1}{2}\\right) = 20\\)', 'b', '2^{x \\pm 1} = 2^x \\cdot 2^{\\pm 1}'], ['\\(2^x \\cdot (1 - 1) = 20\\)', '!Ausgeklammert werden die Faktoren \\(2^1\\) und \\(2^{-1}\\), nicht die Exponenten: \\(2^{x+1} = 2^x \\cdot 2\\).'],
        ['\\(2^{2x} = 20\\)', '!Addiert werden Exponenten beim <b>Multiplizieren</b> von Potenzen. Hier steht eine Summe.']] },
      b: { z: '2.5 \\cdot 2^x = 20', w: [['beidseitig \\(:2.5\\)', 'c', '\\mid :2.5'], ['zusammenfassen: \\(5^x = 20\\)', '!\\(2.5 \\cdot 2^x\\) ist nicht \\((2.5 \\cdot 2)^x\\).']] },
      c: { z: '2^x = 8', L: [3], Lfalsch: [[[4], '\\(2^4 = 16\\). Gesucht ist der Exponent zu \\(8\\).']], probe: '2^4 + 2^2 = 16 + 4 = 20' } } },
    { text: 'Vertiefung: Löse \\(3^x - 6 = 27 \\cdot 3^{-x}\\).', k: {
      a: { z: '3^x - 6 = 27 \\cdot 3^{-x}', frage: '\\(3^{-x} = \\tfrac{1}{3^x}\\). Mit \\(u = 3^x\\) steht rechts \\(\\tfrac{27}{u}\\). Was räumt den Bruch weg?', w: [
        ['beidseitig mit \\(3^x\\) multiplizieren', 'b', '\\mid \\cdot 3^x'], ['beidseitig logarithmieren: \\(x - \\lg(6) = \\ldots\\)', '!Links steht eine Differenz. Für sie gibt es kein Logarithmengesetz.']] },
      b: { z: '\\left(3^x\\right)^2 - 6 \\cdot 3^x = 27', w: [['substituieren: \\(u = 3^x\\), dann \\(-27\\)', 'c', 'u = 3^x']] },
      c: { z: 'u^2 - 6u - 27 = 0', frage: 'Gib die beiden Lösungen der quadratischen Gleichung an:', feld: uFeld(9, -3, 'd') },
      d: { z: 'u = 9' + ODER + 'u = -3', w: [['\\(3^x = 9\\); \\(u = -3\\) fällt weg.', 'e', '3^x = u,\\ u \\gt 0'], ['\\(3^x = 9\\) oder \\(3^x = -3\\), also \\(x = 2\\) oder \\(x = -1\\)', '!Probe: \\(3^{-1} = \\tfrac{1}{3}\\), nicht \\(-3\\). ' + NEGU]] },
      e: { z: '3^x = 9', L: [2], Lfalsch: [[[9], 'Das ist \\(u\\). Gesucht ist \\(x\\) mit \\(3^x = 9\\).'], [[-1, 2], NEGU]], probe: '3^2 - 6 = 3 \\text{ und } 27 \\cdot 3^{-2} = 3' } } }
  ]);

  /* ---------- Kapitel 4: Logarithmusgleichungen ----------
     Nicht die Beispiele des Clips (log_2(x − 1) = 3, log_2(x) + log_2(x − 6) = 4). */
  var ERSTD = '?Richtig gerechnet wäre das, aber zuerst kommt die Definitionsmenge: Sie entscheidet am Schluss, welche Kandidaten gelten.';
  umformerSim('sim4', [
    { text: 'Löse \\(\\log_5(2x + 1) = 2\\).', k: {
      a: { z: '\\log_5(2x + 1) = 2', frage: 'Zuerst die Definitionsmenge: Für welche \\(x\\) ist das Argument positiv?', w: [
        ['\\(x \\gt -\\tfrac{1}{2}\\)', 'b', '\\mathbb{D}:\\ x \\gt -\\tfrac{1}{2}'], ['\\(x \\gt 0\\)', '!Positiv sein muss das <b>Argument</b> \\(2x + 1\\), nicht \\(x\\) selbst. Löse \\(2x + 1 \\gt 0\\).'],
        ['\\(x \\gt \\tfrac{1}{2}\\)', '!Vorzeichen: \\(2x + 1 \\gt 0\\) heisst \\(2x \\gt -1\\).']] },
      b: { z: '\\log_5(2x + 1) = 2', frage: 'Entlogarithmieren mit der Definition: «\\(5\\) hoch \\(2\\) gibt das Argument.»', w: [
        ['\\(2x + 1 = 5^2\\)', 'c', '\\text{Definition}'], ['\\(2x + 1 = 2^5\\)', '!Basis und Wert vertauscht: Die Basis des Logarithmus ist die Basis der Potenz.'],
        ['\\(2x + 1 = 5 \\cdot 2\\)', '!Der Logarithmus ist ein Exponent: \\(5^2\\), nicht \\(5 \\cdot 2\\).']] },
      c: { z: '2x + 1 = 25', w: [['beidseitig \\(-1\\), dann \\(:2\\)', 'd', '\\mid -1,\\ :2']] },
      d: { z: 'x = 12', frage: 'Liegt \\(12\\) in der Definitionsmenge? Gib die Lösungsmenge an:', L: [12], Lfalsch: [[[], '\\(12 \\gt -\\tfrac{1}{2}\\): Der Kandidat liegt in der Definitionsmenge.']], probe: '\\log_5(2 \\cdot 12 + 1) = \\log_5(25) = 2' } } },
    { text: 'Löse \\(\\lg(x) + \\lg(x - 15) = 2\\).', k: {
      a: { z: '\\lg(x) + \\lg(x - 15) = 2', frage: 'Zuerst die Definitionsmenge: <b>Beide</b> Argumente müssen positiv sein.', w: [
        ['\\(x \\gt 15\\)', 'b', '\\mathbb{D}:\\ x \\gt 15'], ['\\(x \\gt 0\\)', '!Das genügt für \\(\\lg(x)\\), aber nicht für \\(\\lg(x - 15)\\): Mit \\(x = 3\\) stünde dort \\(\\lg(-12)\\).'],
        ['zusammenfassen: \\(\\lg\\left(x^2 - 15x\\right) = 2\\)', ERSTD]] },
      b: { z: '\\lg(x) + \\lg(x - 15) = 2', frage: 'Fasse die linke Seite zu einem Logarithmus zusammen:', w: [
        ['\\(\\lg\\left(x \\cdot (x - 15)\\right) = 2\\)', 'c', '\\text{Produktregel}'], ['\\(\\lg(2x - 15) = 2\\)', '!Eine Summe von Logarithmen ist der Logarithmus des <b>Produkts</b>, nicht der Summe.'],
        ['\\(\\lg(x) \\cdot \\lg(x - 15) = 2\\)', '!Die Logarithmen werden addiert, nicht multipliziert. Multipliziert werden die Argumente.']] },
      c: { z: '\\lg\\left(x^2 - 15x\\right) = 2', w: [['entlogarithmieren: \\(x^2 - 15x = 10^2\\)', 'd', '\\text{Definition}'], ['entlogarithmieren: \\(x^2 - 15x = 2^{10}\\)', '!\\(\\lg\\) hat die Basis \\(10\\): Das Argument ist \\(10^2\\).'],
        ['entlogarithmieren: \\(x^2 - 15x = 20\\)', '!\\(10^2\\) ist \\(100\\), nicht \\(10 \\cdot 2\\).']] },
      d: { z: 'x^2 - 15x - 100 = 0', frage: 'Gib die beiden Lösungen der quadratischen Gleichung an (die Kandidaten):', feld: { muster: '\\(x_1 = \\) {p} \\(\\quad x_2 = \\) {q}', nach: 'e', beispiel: { p: 20, q: -5 },
        pruef: function(e){ if ((gl(e.p, 20) && gl(e.q, -5)) || (gl(e.p, -5) && gl(e.q, 20))) return null;
          if ((gl(e.p, -20) && gl(e.q, 5)) || (gl(e.p, 5) && gl(e.q, -20))) return 'Die Vorzeichen sind vertauscht: Die Summe der Lösungen ist \\(15\\), ihr Produkt \\(-100\\).';
          return 'Gesucht sind zwei Zahlen mit der Summe \\(15\\) und dem Produkt \\(-100\\).'; } } },
      e: { z: 'x = 20' + ODER + 'x = -5', frage: 'Vergleiche die Kandidaten mit der Definitionsmenge \\(x \\gt 15\\). Gib die Lösungsmenge an:', L: [20],
        Lfalsch: [[[-5, 20], '\\(-5\\) liegt nicht in der Definitionsmenge: \\(\\lg(-5)\\) gibt es nicht. Das ist eine Scheinlösung.'], [[-5], 'Genau umgekehrt: \\(-5\\) fällt weg, \\(20\\) bleibt.'], [[], '\\(20 \\gt 15\\): Dieser Kandidat liegt in der Definitionsmenge.']],
        probe: '\\lg(20) + \\lg(5) = \\lg(100) = 2' } } },
    { text: 'Löse \\(\\log_2(x + 3) - \\log_2(x) = 2\\).', k: {
      a: { z: '\\log_2(x + 3) - \\log_2(x) = 2', frage: 'Zuerst die Definitionsmenge: Beide Argumente müssen positiv sein.', w: [
        ['\\(x \\gt 0\\)', 'b', '\\mathbb{D}:\\ x \\gt 0'], ['\\(x \\gt -3\\)', '!Das genügt für \\(\\log_2(x + 3)\\), aber nicht für \\(\\log_2(x)\\): Mit \\(x = -1\\) stünde dort \\(\\log_2(-1)\\).'],
        ['\\(x \\gt 3\\)', '!Vorzeichen: \\(x + 3 \\gt 0\\) heisst \\(x \\gt -3\\). Und es gibt noch eine zweite Bedingung.']] },
      b: { z: '\\log_2(x + 3) - \\log_2(x) = 2', frage: 'Fasse die linke Seite zusammen:', w: [
        ['\\(\\log_2\\left(\\tfrac{x + 3}{x}\\right) = 2\\)', 'c', '\\text{Quotientenregel}'], ['\\(\\log_2(3) = 2\\)', '!Eine Differenz von Logarithmen ist der Logarithmus des <b>Quotienten</b>, nicht der Differenz der Argumente.'],
        ['\\(\\log_2\\left(\\tfrac{x}{x + 3}\\right) = 2\\)', '!Was abgezogen wird, steht im Nenner: \\(\\tfrac{x + 3}{x}\\).']] },
      c: { z: '\\log_2\\left(\\tfrac{x + 3}{x}\\right) = 2', w: [['entlogarithmieren: \\(\\tfrac{x + 3}{x} = 2^2\\)', 'd', '\\text{Definition}'], ['entlogarithmieren: \\(\\tfrac{x + 3}{x} = 2\\)', '!Rechts steht der Exponent. Das Argument ist \\(2^2 = 4\\).']] },
      d: { z: '\\tfrac{x + 3}{x} = 4', w: [['beidseitig \\(\\cdot x\\)', 'e', '\\mid \\cdot x']] },
      e: { z: 'x + 3 = 4x', w: [['beidseitig \\(-x\\), dann \\(:3\\)', 'f', '\\mid -x,\\ :3']] },
      f: { z: 'x = 1', frage: 'Liegt \\(1\\) in der Definitionsmenge \\(x \\gt 0\\)? Gib die Lösungsmenge an:', L: [1], Lfalsch: [[[], '\\(1 \\gt 0\\): Der Kandidat liegt in der Definitionsmenge.']], probe: '\\log_2(4) - \\log_2(1) = 2 - 0 = 2' } } },
    { text: 'Löse \\(\\lg(x - 4) = \\lg(10 - x)\\).', k: {
      a: { z: '\\lg(x - 4) = \\lg(10 - x)', frage: 'Zuerst die Definitionsmenge: \\(x - 4 \\gt 0\\) und \\(10 - x \\gt 0\\).', w: [
        ['\\(4 \\lt x \\lt 10\\)', 'b', '\\mathbb{D} = \\left]4;\\,10\\right['], ['\\(x \\gt 10\\)', '!\\(10 - x \\gt 0\\) heisst \\(x \\lt 10\\): Für \\(x = 11\\) stünde rechts \\(\\lg(-1)\\).'],
        ['\\(x \\gt 4\\)', '!Das ist die erste Bedingung. Die zweite, \\(10 - x \\gt 0\\), begrenzt \\(x\\) nach oben.']] },
      b: { z: '\\lg(x - 4) = \\lg(10 - x)', frage: 'Links und rechts steht je ein Logarithmus mit derselben Basis. Was folgt?', w: [
        ['Argumente gleichsetzen: \\(x - 4 = 10 - x\\)', 'c', '\\text{gleiche Basis}'], ['\\(\\lg\\) kürzen: \\(-4 = 10\\), keine Lösung', '!\\(\\lg\\) ist kein Faktor und \\(x\\) auch nicht. Gleiche Logarithmen heisst: gleiche Argumente.']] },
      c: { z: 'x - 4 = 10 - x', w: [['beidseitig \\(+x\\), dann \\(+4\\)', 'd', '\\mid +x,\\ +4']] },
      d: { z: '2x = 14', w: [['beidseitig \\(:2\\)', 'e', '\\mid :2']] },
      e: { z: 'x = 7', frage: 'Liegt \\(7\\) in \\(\\mathbb{D} = \\left]4;\\,10\\right[\\)? Gib die Lösungsmenge an:', L: [7], Lfalsch: [[[], '\\(4 \\lt 7 \\lt 10\\): Der Kandidat liegt in der Definitionsmenge.']], probe: '\\lg(7 - 4) = \\lg(3) \\text{ und } \\lg(10 - 7) = \\lg(3)' } } },
    { text: 'Löse \\(\\lg(2x - 9) = \\lg(x - 6)\\).', k: {
      a: { z: '\\lg(2x - 9) = \\lg(x - 6)', frage: 'Zuerst die Definitionsmenge: \\(2x - 9 \\gt 0\\) und \\(x - 6 \\gt 0\\).', w: [
        ['\\(x \\gt 6\\)', 'b', '\\mathbb{D}:\\ x \\gt 6'], ['\\(x \\gt 4.5\\)', '!Das genügt für \\(\\lg(2x - 9)\\), aber nicht für \\(\\lg(x - 6)\\): Mit \\(x = 5\\) stünde dort \\(\\lg(-1)\\). Es gilt die strengere Bedingung.'],
        ['Argumente gleichsetzen: \\(2x - 9 = x - 6\\)', ERSTD]] },
      b: { z: '\\lg(2x - 9) = \\lg(x - 6)', w: [['Argumente gleichsetzen: \\(2x - 9 = x - 6\\)', 'c', '\\text{gleiche Basis}']] },
      c: { z: '2x - 9 = x - 6', w: [['beidseitig \\(-x\\), dann \\(+9\\)', 'd', '\\mid -x,\\ +9']] },
      d: { z: 'x = 3', frage: 'Vergleiche den Kandidaten mit der Definitionsmenge \\(x \\gt 6\\). Gib die Lösungsmenge an:', L: [],
        Lfalsch: [[[3], '\\(3\\) liegt nicht in der Definitionsmenge: Eingesetzt stünde \\(\\lg(-3) = \\lg(-3)\\), und \\(\\lg(-3)\\) gibt es nicht.'],
          ['R', 'Nicht jede Zahl ist Lösung. Vergleiche den Kandidaten \\(3\\) mit der Definitionsmenge \\(x \\gt 6\\).']],
        Ltipp: 'Die Rechnung liefert nur den Kandidaten \\(3\\). Vergleiche ihn mit der Definitionsmenge \\(x \\gt 6\\).' } } },
    { text: 'Löse \\(\\lg\\left(x^2\\right) = 4\\).', k: {
      a: { z: '\\lg\\left(x^2\\right) = 4', frage: 'Zuerst die Definitionsmenge: Wann ist \\(x^2\\) positiv?', w: [
        ['für jedes \\(x \\neq 0\\)', 'b', '\\mathbb{D} = \\mathbb{R} \\setminus \\{0\\}'], ['nur für \\(x \\gt 0\\)', '!Auch das Quadrat einer negativen Zahl ist positiv: \\((-3)^2 = 9\\). Ausgeschlossen ist nur \\(x = 0\\).']] },
      b: { z: '\\lg\\left(x^2\\right) = 4', w: [['entlogarithmieren: \\(x^2 = 10^4\\)', 'c', '\\text{Definition}'],
        ['Potenzregel: \\(2 \\cdot \\lg(x) = 4\\)', '?Vorsicht: \\(\\lg\\left(x^2\\right) = 2 \\cdot \\lg(x)\\) gilt nur für \\(x \\gt 0\\). Die neue Gleichung ist für negative \\(x\\) nicht mehr definiert, und eine Lösung ginge verloren. Entlogarithmiere direkt.']] },
      c: { z: 'x^2 = 10\\,000', w: [['Wurzel ziehen: \\(x = \\pm 100\\)', 'd'], ['Wurzel ziehen: \\(x = 100\\)', '!Auch \\((-100)^2 = 10\\,000\\). Zu \\(x^2 = 10\\,000\\) gehören zwei Lösungen.']] },
      d: { z: 'x = 100' + ODER + 'x = -100', frage: 'Beide Kandidaten sind von null verschieden. Gib die Lösungsmenge an:', L: [-100, 100],
        Lfalsch: [[[100], 'Auch \\(-100\\) liegt in der Definitionsmenge: \\((-100)^2\\) ist positiv.']], probe: '\\lg\\left((\\pm 100)^2\\right) = \\lg(10\\,000) = 4' } } }
  ]);

  /* ---------- Kapitel 5: den Weg wählen ----------
     Erster Schritt ist immer die Wahl des Verfahrens; die Rechnung danach ist kurz gehalten. */
  var WEG = 'Welcher Weg passt?';
  umformerSim('sim5', [
    { text: 'Wähle den Weg und löse \\(2^{x+5} = 8^{x-1}\\).', k: {
      a: { z: '2^{x+5} = 8^{x-1}', frage: WEG, w: [
        ['gleiche Basis herstellen, Exponenten vergleichen', 'b', '8 = 2^3'], ['substituieren: \\(u = 2^x\\)', '?Möglich, aber unnötig: Es stehen nur zwei Potenzen da, eine auf jeder Seite. \\(8\\) ist eine Potenz von \\(2\\).'],
        ['beide Seiten logarithmieren', '?Das führt auch ans Ziel, braucht aber den Rechner. \\(8 = 2^3\\): Es geht exakt und ohne ihn.']] },
      b: { z: '2^{x+5} = 2^{3x-3}', w: [['Exponenten vergleichen', 'c', '\\text{gleiche Basis}']] },
      c: { z: 'x + 5 = 3x - 3', w: [['beidseitig \\(-x\\), dann \\(+3\\)', 'd', '\\mid -x,\\ +3']] },
      d: { z: '8 = 2x', L: [4], Lfalsch: [[[3], 'Das gäbe \\(x + 5 = 3x - 1\\): Die \\(3\\) gilt für den ganzen Exponenten \\(x - 1\\).']], probe: '2^9 = 512 \\text{ und } 8^3 = 512' } } },
    { text: 'Wähle den Weg und löse \\(6^x = 15\\): exakt und auf drei Dezimalen.', k: {
      a: { z: '6^x = 15', frage: WEG, w: [
        ['logarithmieren: \\(x = \\log_6(15)\\)', 'b', '\\text{Definition}'], ['gleiche Basis herstellen, Exponenten vergleichen', '!\\(15\\) ist keine Potenz von \\(6\\), und \\(6\\) und \\(15\\) sind auch nicht Potenzen einer gemeinsamen Basis.'],
        ['substituieren: \\(u = 6^x\\)', '?Erlaubt, aber dann steht \\(u = 15\\) da, und du bist so weit wie vorher. Substituieren lohnt sich bei einer Summe mit \\(u\\) und \\(u^2\\).']] },
      b: { z: 'x = \\log_6(15)', frage: RUND, L: [1.511], naeh: true, fertig: '\\mathbb{L} = \\{\\log_6(15)\\},\\quad \\log_6(15) \\approx 1.511',
        Lfalsch: [[[0.662], 'Oben und unten vertauscht: \\(\\dfrac{\\lg(15)}{\\lg(6)}\\). Kontrolle: \\(6^1 = 6\\) und \\(6^2 = 36\\), die Lösung liegt zwischen \\(1\\) und \\(2\\).']], probe: '6^{1.511} \\approx 15.0' } } },
    { text: 'Wähle den Weg und löse \\(16^x - 5 \\cdot 4^x + 4 = 0\\).', k: {
      a: { z: '16^x - 5 \\cdot 4^x + 4 = 0', frage: WEG, w: [
        ['substituieren: \\(u = 4^x\\)', 'b', 'u = 4^x'], ['jedes Glied logarithmieren', '!Für eine Summe gibt es kein Logarithmengesetz.'],
        ['Exponenten vergleichen', '!Dafür müsste auf jeder Seite genau eine Potenz stehen. Hier stehen drei Glieder.']] },
      b: { z: 'u^2 - 5u + 4 = 0', frage: 'Gib die beiden Lösungen der quadratischen Gleichung an:', feld: uFeld(1, 4, 'c') },
      c: { z: 'u = 1' + ODER + 'u = 4', w: [['\\(4^x = 1\\) oder \\(4^x = 4\\)', 'd', '4^x = u'], ['\\(u = 1\\) verwerfen', '!Verworfen werden nur \\(u \\leq 0\\). \\(4^x = 1\\) hat die Lösung \\(x = 0\\).']] },
      d: { z: '4^x = 1' + ODER + '4^x = 4', L: [0, 1], Lfalsch: [[[1], 'Es fehlt die Lösung aus \\(4^x = 1\\).'], [[1, 4], 'Das sind die Werte von \\(u\\). Gesucht sind die Exponenten.']], probe: '1 - 5 + 4 = 0;\\ \\ 16 - 20 + 4 = 0' } } },
    { text: 'Wähle den Weg und löse \\(\\lg(x + 1) + \\lg(x - 2) = 1\\).', k: {
      a: { z: '\\lg(x + 1) + \\lg(x - 2) = 1', frage: WEG, w: [
        ['Definitionsmenge bestimmen, zusammenfassen, entlogarithmieren', 'b', '\\mathbb{D}:\\ x \\gt 2'], ['Argumente gleichsetzen: \\(x + 1 = x - 2\\)', '!Das ginge bei \\(\\lg(\\ldots) = \\lg(\\ldots)\\). Hier steht links eine Summe von Logarithmen und rechts eine Zahl.'],
        ['Klammern auflösen: \\(\\lg(x) + \\lg(1) + \\lg(x) - \\lg(2) = 1\\)', '!Für \\(\\lg(a + b)\\) gibt es kein Gesetz. Zusammenfassen geht nur in die andere Richtung: Summe von Logarithmen zu einem Produkt im Argument.']] },
      b: { z: '\\lg\\left((x + 1)(x - 2)\\right) = 1', w: [['entlogarithmieren: \\((x + 1)(x - 2) = 10\\)', 'c', '\\text{Definition}'], ['entlogarithmieren: \\((x + 1)(x - 2) = 1\\)', '!Rechts steht der Exponent. Das Argument ist \\(10^1 = 10\\).']] },
      c: { z: 'x^2 - x - 12 = 0', frage: 'Gib die beiden Lösungen der quadratischen Gleichung an (die Kandidaten):', feld: { muster: '\\(x_1 = \\) {p} \\(\\quad x_2 = \\) {q}', nach: 'd', beispiel: { p: 4, q: -3 },
        pruef: function(e){ if ((gl(e.p, 4) && gl(e.q, -3)) || (gl(e.p, -3) && gl(e.q, 4))) return null;
          if ((gl(e.p, -4) && gl(e.q, 3)) || (gl(e.p, 3) && gl(e.q, -4))) return 'Die Vorzeichen sind vertauscht: Die Summe der Lösungen ist \\(1\\), ihr Produkt \\(-12\\).';
          return 'Gesucht sind zwei Zahlen mit der Summe \\(1\\) und dem Produkt \\(-12\\).'; } } },
      d: { z: 'x = 4' + ODER + 'x = -3', frage: 'Vergleiche mit der Definitionsmenge \\(x \\gt 2\\). Gib die Lösungsmenge an:', L: [4],
        Lfalsch: [[[-3, 4], '\\(-3\\) liegt nicht in der Definitionsmenge: \\(\\lg(-3 + 1)\\) gibt es nicht. Das ist eine Scheinlösung.']], probe: '\\lg(5) + \\lg(2) = \\lg(10) = 1' } } },
    { text: 'Wähle den Weg und löse \\(5^{x+1} - 5^x = 12\\): exakt und auf drei Dezimalen.', k: {
      a: { z: '5^{x+1} - 5^x = 12', frage: WEG, w: [
        ['\\(5^x\\) ausklammern', 'b', '5^{x+1} = 5 \\cdot 5^x'], ['substituieren: \\(u = 5^x\\)', 'b', 'u = 5^x', 'Auch gut: Mit \\(u = 5^x\\) steht \\(5u - u = 12\\) da. Das ist dasselbe wie Ausklammern.'],
        ['Exponenten abziehen: \\((x + 1) - x = \\log_5(12)\\)', '!Exponenten darf man nur bei einem Quotienten von Potenzen abziehen. Hier steht eine Differenz.']] },
      b: { z: '4 \\cdot 5^x = 12', w: [['beidseitig \\(:4\\)', 'c', '\\mid :4'], ['zusammenfassen: \\(20^x = 12\\)', '!\\(4 \\cdot 5^x\\) ist nicht \\((4 \\cdot 5)^x\\).']] },
      c: { z: '5^x = 3', w: [['\\(x = \\log_5(3)\\)', 'd', '\\text{Definition}'], ['\\(x = \\log_3(5)\\)', '!Basis und Argument sind vertauscht: «\\(5\\) hoch was gibt \\(3\\)?»']] },
      d: { z: 'x = \\log_5(3)', frage: RUND, L: [0.683], naeh: true, fertig: '\\mathbb{L} = \\{\\log_5(3)\\},\\quad \\log_5(3) \\approx 0.683',
        Lfalsch: [[[1.465], 'Oben und unten vertauscht: \\(\\dfrac{\\lg(3)}{\\lg(5)}\\). Kontrolle: \\(3 \\lt 5\\), also muss der Exponent kleiner als \\(1\\) sein.']], probe: '5^{1.683} - 5^{0.683} \\approx 15.0 - 3.0 = 12.0' } } },
    { text: 'Ein Wald enthält 12 000 m³ Holz. Der Bestand wächst jedes Jahr um 3 %; gemessen wird einmal am Jahresende. Nach wie vielen Jahren sind es erstmals mehr als 15 000 m³?', k: {
      a: { z: '12\\,000 \\cdot 1.03^n = 15\\,000', frage: 'Das Modell: Jedes Jahr mal \\(1.03\\). Stell zuerst die Potenz allein:', w: [
        ['beidseitig \\(:12\\,000\\)', 'b', '\\mid :12\\,000'], ['zusammenfassen: \\(12\\,360^n = 15\\,000\\)', '!\\(12\\,000 \\cdot 1.03^n\\) ist nicht \\((12\\,000 \\cdot 1.03)^n\\): Der Exponent gehört nur zu \\(1.03\\).']] },
      b: { z: '1.03^n = 1.25', w: [['\\(n = \\log_{1.03}(1.25)\\)', 'c', '\\text{Definition}'], ['\\(n = \\log_{1.25}(1.03)\\)', '!Basis und Argument sind vertauscht: «\\(1.03\\) hoch was gibt \\(1.25\\)?»'],
        ['\\(n = 1.25 : 1.03\\)', '!' + KEINFAKTOR]] },
      c: { z: 'n = \\log_{1.03}(1.25) \\approx 7.55', frage: 'Die Gleichung hat die Lösung \\(n \\approx 7.55\\). Gemessen wird aber nur am Jahresende. Nach wie vielen Jahren ist der Bestand erstmals über 15 000 m³?',
        vor: 'n = ', L: [8], fertig: '\\text{nach } 8 \\text{ Jahren}',
        Ltipp: 'Rechne den Bestand nach deiner Anzahl Jahre aus und vergleiche mit 15 000 m³. Gesucht ist das erste Jahr, in dem es reicht.',
        Lfalsch: [[[9], 'Nach \\(9\\) Jahren stimmt es, aber schon früher: Gesucht ist das <b>erste</b> Jahr, in dem der Bestand über 15 000 m³ liegt.'], [[10], 'Nach \\(10\\) Jahren stimmt es, aber schon früher: Gesucht ist das <b>erste</b> Jahr, in dem der Bestand über 15 000 m³ liegt.'], [[7], 'Nach \\(7\\) Jahren sind es \\(12\\,000 \\cdot 1.03^7 \\approx 14\\,758\\) m³: noch nicht genug.'], [[7.55], 'Das ist die Lösung der Gleichung. Gemessen wird nur nach ganzen Jahren: Welches ist das erste, in dem es reicht?'], [[7.549], 'Das ist die Lösung der Gleichung. Gemessen wird nur nach ganzen Jahren: Welches ist das erste, in dem es reicht?']],
        probe: '12\\,000 \\cdot 1.03^7 \\approx 14\\,758 \\quad 12\\,000 \\cdot 1.03^8 \\approx 15\\,201' } } }
  ]);

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function ggT(a, b){ a = Math.abs(a); b = Math.abs(b); while (b){ var t = a % b; a = b; b = t; } return a; }
    /* Brüche exakt: { n, d } gekürzt, d > 0 */
    function Q(n, d){ if (d < 0){ n = -n; d = -d; } var g = ggT(n, d) || 1; return { n: n / g, d: d / g }; }
    function qW(q){ return q.n / q.d; }
    function qText(q){ return q.d === 1 ? String(q.n) : q.n + '/' + q.d; }
    function qTex(q){ return q.d === 1 ? tz(q.n) : (q.n < 0 ? '-' : '') + '\\tfrac{' + Math.abs(q.n) + '}{' + q.d + '}'; }
    function r3(v){ var r = Math.round(v * 1000) / 1000; return Object.is(r, -0) ? 0 : r; }
    function r2(v){ var r = Math.round(v * 100) / 100; return Object.is(r, -0) ? 0 : r; }
    function sig(v){ var a = Math.abs(v);
      return tz(a >= 100 ? Math.round(v) : a >= 10 ? Math.round(v * 10) / 10 : a >= 1 ? Math.round(v * 100) / 100 : +v.toPrecision(3)); }
    /* Wert mit Beziehungszeichen: «= 24», «\approx 0.00391», «\gt 100\,000» — und dasselbe ohne das Gleichheitszeichen */
    function relT(v){ if (!isFinite(v) || Math.abs(v) >= 100000) return (v < 0 ? '\\lt -' : '\\gt ') + '100\\,000';
      if (v !== 0 && Math.abs(v) < 0.0001) return v > 0 ? '\\lt 0.0001' : '\\gt -0.0001';
      var t = sig(v); return (Math.abs(parseFloat(t) - v) < 1e-9 * Math.max(1, Math.abs(v)) ? '= ' : '\\approx ') + t; }
    function wT(v){ return relT(v).replace(/^= /, ''); }
    function f3(v){ return tz(r3(v)).replace(/^(-?\d+)$/, '$1.000').replace(/^(-?\d+\.\d)$/, '$100').replace(/^(-?\d+\.\d\d)$/, '$10'); }
    function lg(v){ return Math.log(v) / Math.LN10; }
    function logB(a, b){ return Math.log(b) / Math.log(a); }
    /* Exponent m·x + n in LaTeX */
    function linT(m, n, v){ v = v || 'x'; var t = (m === 1 ? '' : m === -1 ? '-' : tz(m)) + v; if (n) t += (n < 0 ? ' - ' + (-n) : ' + ' + n); return t; }
    function hoch(b, e){ return b + '^{' + e + '}'; }
    /* r^k als Zahl: 8, 1/8, 0.01 */
    function potT(r, k){ if (k >= 0) return String(Math.pow(r, k)); if (r === 10) return (1 / Math.pow(10, -k)).toFixed(-k); return '\\tfrac{1}{' + Math.pow(r, -k) + '}'; }
    function basT(r, p){ return p === -1 ? '\\left(\\tfrac{1}{' + r + '}\\right)' : String(Math.pow(r, p)); }
    function logT(a, arg){ return (a === 10 ? '\\lg' : '\\log_' + (String(a).length > 1 ? '{' + a + '}' : a)) + '(' + arg + ')'; }
    function mText(L){ return L === 'R' ? 'R' : '{' + L.map(function(v){ return typeof v === 'object' ? qText(v) : String(v); }).join('; ') + '}'; }
    function mTex(L){ return !L.length ? '\\mathbb{L} = \\{\\,\\}' : '\\mathbb{L} = \\{' + L.map(function(v){ return typeof v === 'object' ? qTex(v) : tz(v); }).join(';\\ ') + '\\}'; }
    function werte(L){ return L.map(function(v){ return typeof v === 'object' ? qW(v) : v; }); }
    function mengeOk(e){ var m = menge(e); return (m.kaputt || m.leer) ? null : m; }
    function mNah(m, soll, tol){ return mengeGleich(m, soll, tol); }
    var MENGE = 'Lösungsmenge wie <code>{3}</code>, <code>{-1; 2}</code>, <code>{5/3}</code> oder <code>{}</code>.';
    var NIENEG = 'Eine Potenz mit positiver Basis ist nie negativ und nie null';

    /* Sperrliste (HOWTO §15) in NORMALFORM (Prüfung 26.12.2026, M1/M2): Jede Gleichung wird als Funktion
       «links − rechts» an festen Stellen ausgewertet; der Abdruck (bis aufs Vorzeichen) ist für vertauschte Seiten, andere
       Basis-Schreibweise (9^x oder 3^{2x}) und umgestellte Glieder gleich.
       SPERRE_NF: Abdrücke aller GESTELLTEN festen Aufgaben (Seite, Umformer, Clips, Gesamttest, Themenseite, Gesamttests
       der vorausgesetzten Leitprogramme), von pruefe_sperre.mjs --fuellen eingetragen — nicht von Hand.
       SPERRE_S: Schlüssel der Typen ohne Gleichung (Rücksubstitution, Sachaufgaben), von Hand, Quelle in pruefe_sperre.mjs. */
    var SPERRE_NF = [/*SPERRE_NF*/"103yjfqgguref", "1043d5713jdfro", "108bsjfdkv1ia", "10dsye811u1s4n", "10nqgy61306haj", "10pyiqp1g2vkmw", "115j6r4bsn5cl", "116ppx71h0auue", "116wkjt19f7ur0", "11pc5vo16b87af", "11y6nxmau3sxp", "123hwgf1mz7sxi", "12n08aa1lorakh", "1399adbmetrxm", "13eqd7a4fbjtd", "13vxzjf11ivxd2", "140xeagi6kfq1", "144kpwu7nlw9j", "145vt0m109b3lf", "14jvem21pqa53n", "14uunhxl65nzk", "14wggnt1kgofda", "1560kmrgirkfq", "15mfqrd1ou1k10", "169nbg01l5u8db", "16oc51uc0zdlh", "16qdb0jhd6h3", "16rys591xt60ic", "172xyr8ps4141", "17mk3ak16dxm1b", "17mpdg71x97zvy", "17rcodprd2r52", "17xtw0agqnkn9", "19mlwio3yucwz", "19su7tejdmnnx", "19xgwast913xj", "1b0ru6m117rysz", "1b87i1tk8gm8o", "1bbls20xcexp3", "1bzbkyq1291w5f", "1c5vc9o1nvu4f7", "1c8o6k6vtol21", "1cc5vl8144g36z", "1cmjj5717g5wli", "1e2ydd319edv6q", "1e9xpki1qhpcmd", "1evs6w0emm8vl", "1f24d05fymphu", "1fapns6qdt76d", "1fms3fx66fs02", "1frfw2y1e1pult", "1fzf8in14wvjcq", "1g6y7e81rsy09v", "1hgh02nu004iy", "1hmebu112sian4", "1hsaldxfadmao", "1hyaex492skk1", "1i0abh01c11njj", "1i3zvsu1q1vg8l", "1ikfxl1dfdz0o", "1itvn9nwgmcy", "1j4xp8m10qtbb", "1jeot72aizoct", "1jlt91xum37ek", "1jmr9aa1gfp517", "1ju2x4a1by4wo9", "1juvgrg14gny4b", "1jwxbysfzlxe3", "1k5jifg1wwfjfx", "1k6ucpb5v4ac6", "1kc4bbz1rhszao", "1khbnz133zni6", "1kyk69x1d0dene", "1l6gz491yg5rvq", "1m2h7hkpjnfe1", "1mgfdh11o0ftpo", "1mwrxfz15eibeq", "1mze2mj1630q66", "1nci6wr1tzlfp2", "1ojywu9183952a", "1p1i7821sjwzjt", "1p9norrstpfjq", "1pglusb6ubrhg", "1puf2wf1lkwsw0", "1py0dr715cb70i", "1q7663qrll6ol", "1q87vth1ydy2cy", "1qrckkdx8w00m", "1raxl981kxeh3p", "1rn2u4nf32csi", "1rx4wyo1b590yd", "1ryheiyewfm4l", "1s2ge5lme3ptc", "1s6iaru1rpczxl", "1saib1113zu0vg", "1seej1s3e4g2n", "1te0b8jbvqt8a", "1tryhmj1bdambo", "1upjj44utlpur", "1ux0k0233upl9", "1vspubj1ebe7ns", "1w49p0ktgg363", "1w60ncii83bop", "1wr2q75h6do1a", "1xn0y7eyay0fp", "1xx91ke1c5hfgv", "1y5nyy0zd2d91", "1y82h90153lvc7", "29qzgn9lu8o4", "2id3y01b7t0kz", "2rk9smz8fd93", "3c46g510gjsa2", "3esa471hhxt56", "3j9e3mwcq8td", "3lorq5rwf1lk", "3vlczo16iaeo1", "41cp0u1xf1wc5", "42aodi19jsqhz", "441l11ez9xek", "4cz7tw5smhil", "4iha8kchggbd", "5en27p1mq59g4", "5x8ax1phwwkc", "6dvf9l1s8jioc", "6oitjdzmkada", "6xdt237fejoo", "791rsv1fu31ge", "8g8ofemkhbl5", "8k4brk1j5rtmv", "8vckt8gzujvd", "9dngxc16vsbct", "9ewszzyzxvuw", "9i6axq1gzuegx", "a95miena4l2d", "ayvn5m1ta9pgv", "b2qtk61wiws7r", "b9tqdn1q1tv4g", "bkon787z09c9", "bo10hsx8p69f", "bx5fw123dcvb", "c65aa31t3ks6w", "d540ty122zk5d", "eial9h14peu5k", "ejlqwh1lf966", "en2r9h1181wmc", "f088vcw7uddf", "flinqkbal5wn", "fq3g9yx02e1", "g402omo6rtdz", "g48fkjztnsi8", "g6xg7u1mvr1eh", "g8nnio5zecrb", "ghud0kkhxk85", "gjba52jtyrpv", "gkblz14vwdki", "gzl2z46u99sz", "ip6aqjw7nz56", "ipuh6n1m73mx4", "jbm8ljfiibxm", "jd0lslfmx2p4", "lctasl6jxq0q", "ldejc9kyk62u", "lejtrc161urwp", "lkqlz91bo1ylq", "lul0ks1aaic67", "mcfmq111ggiem", "mjhscz1wpn156", "mn0f9y4roa27", "n30fno12zzfvf", "nfl6fz7iqw8i", "nm4sck34algx", "nqfe8awfhgif", "nuipag1mz1p5t", "nuxqvk157vx1t", "nvno618gojxb", "o037931mvkanu", "o5pe791lv21qi", "oltree9gwt1t", "op0ugi1d7v5ll", "osm9era199vy", "p8gwi9cp57e0", "pazqm313yfboi", "pnablleo9hno", "q2vb9n1s1l4my", "qgaane1r03arv", "qhqd611mpee6m", "qiq2rg673wvn", "qqcuk2rc48ip", "r1fordypfjfu", "rmc8z51wt9xwq", "rqzdvw17oykpj", "t4jk29180trwc", "t5sok5v1likg", "tf6mn416wbo0b", "ts9hjfcmc7l6", "ty4tyodmuqap", "ue3x82d2lcgp", "ujhzf1fd7gdu", "ur0dqm6zehk7", "v25zg2p0hb1d", "v5ivo6j9949x", "vbi9ykyqlutz", "vi74d31enawky", "vi7lb41ng1k4r", "vkjzv1v1cfd6", "vqz7qtxefeai", "x5k5wa1513orl", "xoc99t1yoxm", "y8erjh7cuzz8", "yfy93siwuayt", "zg7isf1rijaiq"];
    var SPERRE_S = ['rs|3|-3|9', 'rs|5|1|25', 'sach|w|4000|2.5|5000', 'sach|w|2500|1.5|3000', 'sach|w|6000|2|7000', 'sach|w|12000|3|15000'];
    /* TeX einer Gleichung → Funktion x ↦ links − rechts; null, wenn es keine Gleichung in einer Unbekannten (x, n, t) ist. */
    function gleichungF(tex){
      var t = String(tex).replace(/(\d)\\,(?=\d{3})/g, '$1').replace(/\u2212/g, '-')
        .replace(/\\(left|right|displaystyle|quad|qquad)(?![a-zA-Z])/g, ' ').replace(/\\[!,;: ]/g, ' ')
        .replace(/\\f[a-e](?![a-zA-Z])/g, ' ').replace(/\\[dt]frac/g, '\\frac').replace(/\\(cdot|times)(?![a-zA-Z])/g, '*')
        .replace(/\\lg(?![a-zA-Z])/g, '\\log_{10}').replace(/\\ln(?![a-zA-Z])/g, '\\log_{2.718281828459045}');
      var tok = [], re = /\s*(\d+(?:\.\d+)?|\\[a-zA-Z]+|[a-zA-Z]|[-+*\/^_(){}=:])/y, m, i = 0, hatVar = null;
      t = t.replace(/\s+$/, '');
      while (re.lastIndex < t.length){ m = re.exec(t); if (!m) return null; tok.push(m[1]); }
      function nimm(z){ if (tok[i] !== z) throw 0; i++; }
      function startet(z){ return z !== undefined && (/^\d/.test(z) || /^[xnt]$/.test(z) || z === '(' || z === '{' || z === '\\frac' || z === '\\log' || z === '\\sqrt'); }
      function arg(){ if (tok[i] === '{'){ i++; var e = summe(); nimm('}'); return e; } var z = tok[i]; if (/^\d/.test(z) || /^[xnt]$/.test(z)) return atom(); throw 0; }
      function atom(){
        var z = tok[i++];
        if (z === undefined) throw 0;
        if (/^\d/.test(z)){ var v = parseFloat(z); return function(){ return v; }; }
        if (/^[xnt]$/.test(z)){ if (hatVar && hatVar !== z) throw 0; hatVar = z; return function(x){ return x; }; }
        if (z === '('){ var e = summe(); nimm(')'); return e; }
        if (z === '{'){ var e2 = summe(); nimm('}'); return e2; }
        if (z === '\\frac'){ var p = arg(), q = arg(); return function(x){ return p(x) / q(x); }; }
        if (z === '\\sqrt'){ var w = arg(); return function(x){ return Math.sqrt(w(x)); }; }
        if (z === '\\log'){ nimm('_'); var bas = arg(), a;
          if (tok[i] === '('){ i++; a = summe(); nimm(')'); } else a = potenz();   // auch «\\lg x» ohne Klammer (Themenseite)
          return function(x){ var v = a(x); return v > 0 ? Math.log(v) / Math.log(bas(x)) : NaN; }; }
        throw 0;
      }
      function potenz(){ var b = atom(); if (tok[i] === '^'){ i++; var e = arg(); return function(x){ return Math.pow(b(x), e(x)); }; } return b; }
      function vorz(){ if (tok[i] === '-'){ i++; var u = vorz(); return function(x){ return -u(x); }; } if (tok[i] === '+'){ i++; return vorz(); } return potenz(); }
      function produkt(){ var f = vorz();
        for (;;){
          if (tok[i] === '*'){ i++; f = (function(p, q){ return function(x){ return p(x) * q(x); }; })(f, vorz()); }
          else if (tok[i] === '/' || tok[i] === ':'){ i++; f = (function(p, q){ return function(x){ return p(x) / q(x); }; })(f, vorz()); }
          else if (startet(tok[i])) f = (function(p, q){ return function(x){ return p(x) * q(x); }; })(f, potenz());
          else return f; } }
      function summe(){ var f = produkt();
        for (;;){
          if (tok[i] === '+'){ i++; f = (function(p, q){ return function(x){ return p(x) + q(x); }; })(f, produkt()); }
          else if (tok[i] === '-'){ i++; f = (function(p, q){ return function(x){ return p(x) - q(x); }; })(f, produkt()); }
          else return f; } }
      try {
        var L = summe(); nimm('='); var R = summe();
        if (i < tok.length && tok[i] !== '=') return null;      // Ketten «a = b = c»: die ersten zwei Seiten
        if (!hatVar) return null;
        var F = function(x){ return L(x) - R(x); };
        F.nv = tok.filter(function(z){ return /^[xnt]$/.test(z); }).length;   // wie oft die Unbekannte dasteht
        return F;
      } catch (e){ return null; }
    }
    var STELLEN = [0.37, 1.13, 2.71, 4.19, 5.3, 6.83, 8.47, 11.9, 17.3, 23.7, 47.1, 97.3];
    function abdruck(tex){
      var f = gleichungF(tex); if (!f) return null;
      var w = STELLEN.map(f), gross = 0, n = 0;
      w.forEach(function(v){ if (isFinite(v)){ n++; if (Math.abs(v) > Math.abs(gross)) gross = v; } });
      if (n < 2 || !gross) return null;
      /* Nur das Vorzeichen wird normiert, nicht die Grösse: 2^{x+3} + 2^x = 72 ist als Funktion ein Vielfaches von
         2^{x+1} - 2^x = 8, aber eine andere Aufgabe. */
      var vz = gross < 0 ? -1 : 1, txt = w.map(function(v){ return isFinite(v) ? (vz * v).toPrecision(7) : 'n'; }).join('|'), h = 5381;
      for (var k = 0; k < txt.length; k++) h = ((h << 5) + h + txt.charCodeAt(k)) | 0;
      var h2 = 0; for (k = 0; k < txt.length; k++) h2 = (h2 * 31 + txt.charCodeAt(k)) | 0;
      return (h >>> 0).toString(36) + (h2 >>> 0).toString(36);
    }
    function norm(t){ return String(t).replace(/\\(left|right|,|!|;|:)/g, '').replace(/\\[dt]frac/g, '\\frac').replace(/[\s{}]/g, ''); }
    function kennung(T, A){ return A.gl ? (abdruck(A.gl) || norm(A.gl)) : (T.schl ? T.schl(A) : A.text); }
    function gesperrt(T, A){ return (A.gl && SPERRE_NF.indexOf(abdruck(A.gl)) >= 0) || (T.schl && SPERRE_S.indexOf(T.schl(A)) >= 0); }
    window.__lpSperre = { norm: norm, abdruck: abdruck, f: gleichungF, nf: SPERRE_NF, s: SPERRE_S, kennung: kennung };   // Testhaken (pruefe_sperre.mjs, pruefe_eigen.mjs)

    var WEGE = ['Exponenten vergleichen', 'logarithmieren', 'ausklammern', 'substituieren', 'entlogarithmieren'];
    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      'basis-zahl': { felder: ['L'], muster: '𝕃 = {L}',
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            var r = zufall([2, 2, 3, 3, 5, 10]), p = zufall(r === 2 || r === 3 ? [1, 1, 2, 3] : [1, 1, 2]), a = Math.pow(r, p);
            var kmin = { 2: -4, 3: -3, 5: -2, 10: -3 }[r], kmax = { 2: 6, 3: 4, 5: 3, 10: 4 }[r], k = zufallG(kmin, kmax);
            var m = zufall([1, 1, 2, 3]), n = zufallG(-3, 3), neg = Math.random() < 0.15;
            var x = Q(k - n * p, p * m);
            if (x.d > 6 || Math.abs(qW(x)) > 6) continue;
            if (neg && k < 1) continue;
            var rhs = neg ? (Math.random() < 0.25 ? '0' : '-' + potT(r, k)) : potT(r, k);
            var gl_ = hoch(a, linT(m, n)) + ' = ' + rhs;
            return { r: r, p: p, a: a, k: k, m: m, n: n, neg: neg, null_: rhs === '0', x: x, L: neg ? [] : [x], gl: gl_, text: 'Löse \\(' + gl_ + '\\) ohne Taschenrechner.' };
          } },
        fehler: function(A){
          if (A.neg) return (A.null_ ? [] : [[{ L: mText([A.x]) }, 'nie negativ']]).concat([[{ L: 'R' }, 'nie negativ']]);
          var f = [[{ L: '{}' }, null]], xb = Q(A.k - A.n, A.p * A.m);
          if (A.x.n !== 0) f.push([{ L: mText([Q(-A.x.n, A.x.d)]) }, null]);
          if (A.p > 1 && A.n !== 0 && !gl(qW(xb), qW(A.x)) && !gl(qW(xb), -qW(A.x))) f.push([{ L: mText([xb]) }, 'ganzen Exponenten']);
          return f; },
        pruefen: function(A, e){
          var mm = mengeOk(e.L); if (!mm) return MENGE;
          if (mengeGleich(mm, werte(A.L))) return null;
          if (A.neg) return NIENEG + ': Rechts steht \\(' + (A.null_ ? '0' : '-' + potT(A.r, A.k)) + '\\).' + (mm.werte.length === 1 ? ' Mach die Probe mit deiner Zahl.' : '');
          if (mm.alle || !mm.werte.length) return 'Die rechte Seite ist positiv: Es gibt eine Lösung. Schreib beide Seiten als Potenz von \\(' + A.r + '\\).';
          if (mm.werte.length > 1) return 'Eine Exponentialfunktion nimmt jeden positiven Wert genau einmal an: höchstens eine Lösung.';
          var w = mm.werte[0], xb = qW(Q(A.k - A.n, A.p * A.m));
          if (A.p > 1 && A.n !== 0 && gl(w, xb)) return '\\(' + A.a + ' = ' + A.r + '^' + A.p + '\\): Die \\(' + A.p + '\\) multipliziert den ganzen Exponenten \\(' + linT(A.m, A.n) + '\\), nicht nur das \\(x\\)-Glied.';
          return 'Probe mit deiner Zahl: \\(' + hoch(A.a, tz(r3(A.m * w + A.n))) + ' ' + relT(Math.pow(A.a, A.m * w + A.n)) + '\\), nicht \\(' + potT(A.r, A.k) + '\\). Schreib beide Seiten als Potenz von \\(' + A.r + '\\).'; },
        loesung: function(A){
          if (A.neg) return hoch(A.a, linT(A.m, A.n)) + ' \\gt 0 \\text{ für jedes } x:\\ \\mathbb{L} = \\{\\,\\}';
          return hoch(A.r, A.p === 1 ? linT(A.m, A.n) : linT(A.p * A.m, A.p * A.n)) + ' = ' + hoch(A.r, tz(A.k)) + ' \\ \\Rightarrow\\ ' + linT(A.p * A.m, A.p * A.n) + ' = ' + tz(A.k) + ' \\ \\Rightarrow\\ ' + mTex(A.L); } },

      'basis-beide': { felder: ['L'], muster: '𝕃 = {L}',
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            var r = zufall([2, 2, 3, 5]), paare = [[1, 2], [2, 1], [1, 3], [3, 1], [2, 3], [3, 2], [1, -1], [-1, 2], [2, -1]];
            var pq = zufall(paare), p = pq[0], q = pq[1];
            if (r === 5 && (p === 3 || q === 3)) continue;
            var m1 = zufall([1, 1, 2]), m2 = zufall([1, 1, 2]), n1 = zufallG(-3, 3), n2 = zufallG(-3, 3), den = p * m1 - q * m2;
            if (den === 0 || (n1 === 0 && n2 === 0)) continue;
            var x = Q(q * n2 - p * n1, den);
            if (x.d > 4 || Math.abs(qW(x)) > 8) continue;
            var gl_ = hoch(basT(r, p), linT(m1, n1)) + ' = ' + hoch(basT(r, q), linT(m2, n2));
            return { r: r, p: p, q: q, m1: m1, m2: m2, n1: n1, n2: n2, x: x, L: [x], gl: gl_, text: 'Löse \\(' + gl_ + '\\) ohne Taschenrechner.' };
          } },
        /* typische Fehler: Klammer vergessen (p · m1 · x + n1), Exponenten trotz verschiedener Basen direkt verglichen */
        falsch: function(A){
          var x = qW(A.x), aus = {}, den = A.p * A.m1 - A.q * A.m2;
          var xb = (A.n2 - A.n1) / den;
          if (!gl(xb, x)) aus.klammer = Q(A.n2 - A.n1, den);
          if (A.m1 !== A.m2){ var xd = Q(A.n2 - A.n1, A.m1 - A.m2); if (!gl(qW(xd), x) && !(aus.klammer && gl(qW(xd), qW(aus.klammer)))) aus.direkt = xd; }
          else if (A.n1 !== A.n2) aus.direktLeer = true;
          return aus; },
        fehler: function(A){
          var F = this.falsch(A), f = [];
          if (F.klammer) f.push([{ L: mText([F.klammer]) }, 'ganzen Exponenten']);
          if (F.direkt) f.push([{ L: mText([F.direkt]) }, 'gleicher Basis']);
          if (F.direktLeer) f.push([{ L: '{}' }, 'gleicher Basis']);
          f.push([{ L: mText([Q(A.x.n + A.x.d, A.x.d)]) }, null]);
          return f; },
        pruefen: function(A, e){
          var mm = mengeOk(e.L); if (!mm) return MENGE;
          if (mengeGleich(mm, werte(A.L))) return null;
          var F = this.falsch(A), DIR = 'Exponenten vergleichen darfst du erst bei gleicher Basis. Schreib beide Seiten als Potenz von \\(' + A.r + '\\).';
          if (mm.alle || !mm.werte.length) return F.direktLeer || (A.m1 === A.m2 && A.n1 === A.n2) ? DIR : 'Es gibt eine Lösung. Schreib beide Seiten als Potenz von \\(' + A.r + '\\) und vergleiche die Exponenten.';
          if (mm.werte.length > 1) return 'Nach dem Exponentenvergleich bleibt eine lineare Gleichung: höchstens eine Lösung.';
          var w = mm.werte[0];
          if (F.klammer && gl(w, qW(F.klammer))) return 'Potenz einer Potenz: Der neue Exponent multipliziert den ganzen Exponenten, auch die Zahl ohne \\(x\\).';
          if (F.direkt && gl(w, qW(F.direkt))) return DIR;
          return 'Probe mit deiner Zahl: links \\(' + wT(Math.pow(Math.pow(A.r, A.p), A.m1 * w + A.n1)) + '\\), rechts \\(' + wT(Math.pow(Math.pow(A.r, A.q), A.m2 * w + A.n2)) + '\\). Schreib beide Seiten als Potenz von \\(' + A.r + '\\).'; },
        loesung: function(A){
          return hoch(A.r, linT(A.p * A.m1, A.p * A.n1)) + ' = ' + hoch(A.r, linT(A.q * A.m2, A.q * A.n2)) + ' \\ \\Rightarrow\\ ' + linT(A.p * A.m1, A.p * A.n1) + ' = ' + linT(A.q * A.m2, A.q * A.n2) + ' \\ \\Rightarrow\\ ' + mTex(A.L); } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      'log-exakt': { felder: ['bas', 'arg'], muster: '\\(x = \\log\\) zur Basis {bas} von {arg}',
        eingabe: function(A){ return { bas: String(A.a), arg: String(A.b) }; },
        neu: function(){
          for (;;){
            var a = zufall([2, 3, 4, 5, 6, 7, 1.5]), b = zufall([3, 5, 6, 7, 10, 11, 12, 13, 14, 15, 20, 21, 24, 30, 40, 50]);
            var t = logB(a, b) * 12; if (Math.abs(t - Math.round(t)) < 1e-6) continue;
            var c = zufall([1, 1, 2, 3, 4, 5]), d = zufall([0, 0, 0, 1, 2, 3, 5, 7, 9, -1, -2, -3, -5, -8]), e = c * b + d;
            if (e < 2 || (c === 1 && d === 0 && Math.random() < 0.6)) continue;
            if ((c > 1 || d) && (e === b || Math.abs(logB(c * a, e) - logB(a, b)) < 1e-9)) continue;   // sonst wäre eine Fehleingabe zufällig richtig
            var gl_ = (c > 1 ? c + ' \\cdot ' : '') + a + '^x' + (d ? (d < 0 ? ' - ' + (-d) : ' + ' + d) : '') + ' = ' + e;
            return { a: a, b: b, c: c, d: d, e: e, gl: gl_, text: 'Gib die exakte Lösung von \\(' + gl_ + '\\) als Logarithmus an.' };
          } },
        fehler: function(A){
          var f = [[{ bas: String(A.b), arg: String(A.a) }, 'vertauscht']];
          if (A.c > 1 || A.d) f.push([{ bas: String(A.a), arg: String(A.e) }, 'allein']);
          if (A.c > 1) f.push([{ bas: String(r3(A.c * A.a)), arg: String(A.e) }, 'gehört nur']);
          return f; },
        pruefen: function(A, e){
          if (!(e.bas > 0) || gl(e.bas, 1) || !(e.arg > 0)) return 'Die Basis muss positiv und von \\(1\\) verschieden sein, das Argument positiv.';
          if (Math.abs(logB(e.bas, e.arg) - logB(A.a, A.b)) < 1e-9) return null;
          if (gl(e.bas, A.b) && gl(e.arg, A.a)) return 'Basis und Argument sind vertauscht. Frag: «\\(' + A.a + '\\) hoch was gibt \\(' + A.b + '\\)?»';
          if (A.c > 1 && gl(e.bas, A.c * A.a)) return '\\(' + A.c + ' \\cdot ' + A.a + '^x\\) ist nicht \\((' + A.c + ' \\cdot ' + A.a + ')^x\\): Der Exponent gehört nur zur \\(' + A.a + '\\). Stell die Potenz allein.';
          if (gl(e.bas, A.a) && (A.c > 1 || A.d)) return 'Die Basis stimmt. Stell zuerst die Potenz allein: Was steht rechts, wenn links nur noch \\(' + A.a + '^x\\) steht?';
          return 'Stell die Potenz allein. Ihre Basis ist die Basis des Logarithmus, die Zahl auf der anderen Seite das Argument.'; },
        loesung: function(A){ return A.a + '^x = ' + A.b + ' \\ \\Rightarrow\\ x = ' + logT(A.a, A.b); } },

      'log-naeherung': { felder: ['L'], muster: '𝕃 = {L}',
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            var a = zufall([2, 3, 5, 7, 1.5, 1.2, 0.5, 0.8]), b = zufall([0.2, 0.6, 3, 5, 7, 12, 20, 30, 45, 60, 80, 150]);
            var art = zufall(['a', 'c', 'c', 'm', 'm', 'neg']), c = 1, m = 1, n = 0, gl_, x, L;
            var t = logB(a, b) * 12; if (Math.abs(t - Math.round(t)) < 1e-6) continue;
            if (art === 'neg'){
              var d = zufall([2, 3, 5, 8]), e = d - zufall([0, 1, 2, 4, 6]);     // a^x + d = e mit e − d ≤ 0
              gl_ = a + '^x + ' + d + ' = ' + e; L = []; b = e - d; x = b < 0 ? logB(a, -b) : NaN;
            } else {
              if (art === 'c'){ c = zufall([2, 3, 4, 5, 10]); gl_ = c + ' \\cdot ' + a + '^x = ' + r3(c * b); }
              else if (art === 'm'){ m = zufall([1, 2, 3]); n = zufall([-3, -2, -1, 1, 2, 3]); gl_ = hoch(a, linT(m, n)) + ' = ' + b; }
              else gl_ = a + '^x = ' + b;
              x = (logB(a, b) - n) / m; L = [r3(x)];
              if (Math.abs(x) > 40 || Math.abs(x) < 0.02) continue;
            }
            return { a: a, b: b, c: c, m: m, n: n, art: art, x: x, L: L, gl: gl_, text: 'Löse \\(' + gl_ + '\\). Runde die Lösung auf drei Dezimalen.' };
          } },
        fehler: function(A){
          if (A.art === 'neg') return (A.b < 0 ? [[{ L: mText([r3(A.x)]) }, 'nie negativ']] : []).concat([[{ L: 'R' }, 'nie negativ']]);
          var f = [[{ L: '{}' }, null]], kehr = logB(A.b, A.a);
          if (A.art !== 'm' && Math.abs(kehr - A.x) > 0.03) f.push([{ L: mText([r3(kehr)]) }, 'vertauscht']);
          if (A.art === 'm' && Math.abs(logB(A.a, A.b) - A.x) > 0.03) f.push([{ L: mText([r3(logB(A.a, A.b))]) }, 'ganze Exponent']);
          if (A.art === 'c' && Math.abs(logB(A.a, A.c * A.b) - A.x) > 0.03) f.push([{ L: mText([r3(logB(A.a, A.c * A.b))]) }, 'allein']);
          return f; },
        pruefen: function(A, e){
          var mm = mengeOk(e.L); if (!mm) return MENGE;
          if (A.art === 'neg') return mengeGleich(mm, []) ? null : NIENEG + ': Stell die Potenz allein und schau auf die rechte Seite.';
          if (mNah(mm, A.L, 0.00051)) return null;
          if (mm.alle || !mm.werte.length) return 'Die Potenz ist gleich einer positiven Zahl: Es gibt eine Lösung.';
          if (mm.werte.length > 1) return 'Eine Exponentialfunktion nimmt jeden positiven Wert genau einmal an: höchstens eine Lösung.';
          var w = mm.werte[0];
          if (Math.abs(w - A.x) < 0.02) return 'Fast. Runde erst das Ergebnis, und zwar auf drei Dezimalen.';
          if (A.art !== 'm' && Math.abs(w - logB(A.b, A.a)) < 0.002) return 'Oben und unten vertauscht: \\(' + logT(A.a, sig(A.b)) + ' = \\dfrac{\\lg(' + sig(A.b) + ')}{\\lg(' + A.a + ')}\\).';
          if (A.art === 'm' && Math.abs(w - logB(A.a, A.b)) < 0.002) return 'Das ist \\(' + logT(A.a, A.b) + '\\), also der ganze Exponent \\(' + linT(A.m, A.n) + '\\). Löse jetzt noch nach \\(x\\) auf.';
          if (A.art === 'c' && Math.abs(w - logB(A.a, A.c * A.b)) < 0.002) return 'Stell zuerst die Potenz allein: beidseitig durch \\(' + A.c + '\\) teilen.';
          return 'Probe mit deiner Zahl: Die linke Seite gibt \\(' + wT(A.c * Math.pow(A.a, A.m * w + A.n)) + '\\), nicht \\(' + sig(A.c * A.b) + '\\).'; },
        loesung: function(A){
          if (A.art === 'neg') return A.a + '^x = ' + tz(A.b) + ':\\ \\mathbb{L} = \\{\\,\\}';
          var L0 = logT(A.a, sig(A.b)) + ' = \\tfrac{\\lg(' + sig(A.b) + ')}{\\lg(' + A.a + ')}';
          if (A.art === 'm') return linT(A.m, A.n) + ' = ' + L0 + ' \\approx ' + f3(logB(A.a, A.b)) + ' \\ \\Rightarrow\\ x \\approx ' + f3(A.x);
          return (A.art === 'c' ? A.a + '^x = ' + sig(A.b) + ' \\ \\Rightarrow\\ ' : '') + 'x = ' + L0 + ' \\approx ' + f3(A.x); } },

      'zwei-basen': { felder: ['L'], muster: '𝕃 = {L}',
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            var ab = zufall([[3, 2], [5, 2], [5, 3], [7, 2], [7, 3], [10, 3], [2, 3], [2, 5], [3, 5], [10, 2], [6, 5], [3, 7]]), a = ab[0], b = ab[1], k = zufall([-2, -1, 1, 2, 3]);
            var x = k * lg(b) / (lg(a) - lg(b));
            if (Math.abs(x) > 30) continue;
            var gl_ = a + '^x = ' + hoch(b, linT(1, k));
            return { a: a, b: b, k: k, x: x, L: [r3(x)], gl: gl_, text: 'Löse \\(' + gl_ + '\\). Runde die Lösung auf drei Dezimalen.' };
          } },
        fehler: function(A){
          return [[{ L: mText([r3(A.k / (lg(A.a) - lg(A.b)))]) }, 'ganze Exponent'], [{ L: mText([r3(A.k / (Math.log(A.a) - Math.log(A.b)))]) }, 'ganze Exponent'], [{ L: '{}' }, 'verschieden']]; },
        pruefen: function(A, e){
          var mm = mengeOk(e.L); if (!mm) return MENGE;
          if (mNah(mm, A.L, 0.00051)) return null;
          if (mm.alle || !mm.werte.length) return 'Die Basen sind verschieden, darum lassen sich die Exponenten nicht direkt vergleichen. Logarithmiere beide Seiten: Dann bleibt eine lineare Gleichung mit einer Lösung.';
          if (mm.werte.length > 1) return 'Nach dem Logarithmieren bleibt eine lineare Gleichung: genau eine Lösung.';
          var w = mm.werte[0];
          if (Math.abs(w - A.x) < 0.02) return 'Fast. Runde erst das Ergebnis, und zwar auf drei Dezimalen.';
          if (Math.abs(w - A.k / (lg(A.a) - lg(A.b))) < 0.002 || Math.abs(w - A.k / (Math.log(A.a) - Math.log(A.b))) < 0.002)
            return 'Der ganze Exponent \\(' + linT(1, A.k) + '\\) kommt vor den Logarithmus: \\((' + linT(1, A.k) + ') \\cdot \\lg(' + A.b + ')\\), mit Klammer.';
          return 'Probe mit deiner Zahl: links \\(' + wT(Math.pow(A.a, w)) + '\\), rechts \\(' + wT(Math.pow(A.b, w + A.k)) + '\\). Logarithmiere beide Seiten und sammle die \\(x\\)-Glieder.'; },
        loesung: function(A){ var kk = (A.k === 1 ? '' : A.k === -1 ? '-' : tz(A.k) + ' \\cdot ');
          return 'x \\cdot \\lg(' + A.a + ') = (' + linT(1, A.k) + ') \\cdot \\lg(' + A.b + ') \\ \\Rightarrow\\ x = \\tfrac{' + kk + '\\lg(' + A.b + ')}{\\lg(' + A.a + ') - \\lg(' + A.b + ')} \\approx ' + f3(A.x); } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      'ausklammern': { felder: ['L'], muster: '𝕃 = {L}',
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            var a = zufall([2, 2, 3, 5]), k = zufall(a === 5 ? [1, 2, -1] : [1, 2, 3, -1]), vz = k === -1 ? 1 : zufall([1, -1]);
            var n = zufallG(k === -1 ? 1 : 0, { 2: 5, 3: 3, 5: 2 }[a]);
            var c = Math.pow(a, n + k) + vz * Math.pow(a, n);
            var dreh = vz === 1 && Math.random() < 0.3;
            var gl_ = (dreh ? a + '^x + ' + hoch(a, linT(1, k)) : hoch(a, linT(1, k)) + (vz === 1 ? ' + ' : ' - ') + a + '^x') + ' = ' + c;
            return { a: a, k: k, vz: vz, n: n, c: c, L: [n], gl: gl_, text: 'Löse \\(' + gl_ + '\\) ohne Taschenrechner.' };
          } },
        add: function(A){ return (logB(A.a, A.c) - A.k) / 2; },
        fehler: function(A){ return [[{ L: mText([r3(this.add(A))]) }, 'Multiplizieren'], [{ L: mText([A.n + 1]) }, 'Probe'], [{ L: '{}' }, null]]; },
        pruefen: function(A, e){
          var mm = mengeOk(e.L); if (!mm) return MENGE;
          if (mengeGleich(mm, A.L)) return null;
          if (mm.alle || !mm.werte.length) return 'Es gibt eine Lösung. Klammere \\(' + A.a + '^x\\) aus: \\(' + hoch(A.a, linT(1, A.k)) + ' = ' + A.a + '^x \\cdot ' + hoch(A.a, tz(A.k)) + '\\).';
          if (mm.werte.length > 1) return 'Nach dem Ausklammern steht eine einzige Potenz da: höchstens eine Lösung.';
          var w = mm.werte[0];
          if (Math.abs(w - this.add(A)) < 0.002) return 'Exponenten addiert man nur beim Multiplizieren von Potenzen. Hier steht eine ' + (A.vz === 1 ? 'Summe' : 'Differenz') + ': Klammere \\(' + A.a + '^x\\) aus.';
          return 'Probe mit deiner Zahl: Die linke Seite gibt \\(' + wT(Math.pow(A.a, w + A.k) + A.vz * Math.pow(A.a, w)) + '\\), nicht \\(' + A.c + '\\). Klammere \\(' + A.a + '^x\\) aus.'; },
        loesung: function(A){ var kl = Math.pow(A.a, A.k) + A.vz;
          return A.a + '^x \\cdot \\left(' + hoch(A.a, tz(A.k)) + (A.vz === 1 ? ' + 1' : ' - 1') + '\\right) = ' + A.c + ' \\ \\Rightarrow\\ ' + A.a + '^x = ' + r3(A.c / kl) + ' \\ \\Rightarrow\\ ' + mTex(A.L); } },

      'ruecksub': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ var u = [A.u1, A.u2].sort(function(p, q){ return p - q; }); return 'rs|' + A.a + '|' + r3(u[0]) + '|' + r3(u[1]); },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            var a = zufall([2, 3, 5, 10]), nmax = { 2: 4, 3: 3, 5: 2, 10: 3 }[a], n = zufallG(-2, nmax), art = zufall(['neg', 'neg', 'neg', 'pot', 'pot', 'null']);
            var u1 = Math.pow(a, n), u2, m = null, t2;
            if (art === 'neg'){ var j = Math.random() < 0.5 ? zufallG(0, nmax) : null; u2 = j === null ? -zufall([2, 3, 5, 6, 7]) : -Math.pow(a, j); m = j; t2 = tz(u2); if (j === null && Math.abs(logB(a, -u2) - Math.round(logB(a, -u2))) < 1e-9) continue; }
            else if (art === 'null'){ u2 = 0; t2 = '0'; }
            else { m = zufallG(-2, nmax); if (m === n) continue; u2 = Math.pow(a, m); t2 = potT(a, m); }
            var L = art === 'pot' ? [n, m].sort(function(p, q){ return p - q; }) : [n];
            var dreh = Math.random() < 0.5, t1 = potT(a, n);
            return { a: a, n: n, m: m, art: art, u1: u1, u2: u2, L: L,
              text: 'Die Substitution \\(u = ' + a + '^x\\) hat zu \\(u_1 = ' + (dreh ? t2 : t1) + '\\) und \\(u_2 = ' + (dreh ? t1 : t2) + '\\) geführt. Gib die Lösungsmenge der Exponentialgleichung an.' };
          } },
        fehler: function(A){
          var f = [], uL = [A.u1, A.u2], uT = function(k){ return k === null ? String(A.u2) : k < 0 ? '1/' + Math.pow(A.a, -k) : String(Math.pow(A.a, k)); };
          if (!mengeGleich({ werte: uL }, A.L)) f.push([{ L: '{' + uT(A.n) + '; ' + (A.art === 'pot' ? uT(A.m) : String(A.u2)) + '}' }, 'Rücksubstitution']);
          if (A.art === 'neg' && A.m !== null && A.m !== A.n) f.push([{ L: mText([A.n, A.m]) }, 'nie negativ']);
          if (A.art === 'pot' && !mengeGleich({ werte: [A.n] }, [A.u1, A.u2])) f.push([{ L: mText([A.n]) }, 'fehlt']);
          f.push([{ L: '{}' }, null]);
          return f; },
        pruefen: function(A, e){
          var mm = mengeOk(e.L); if (!mm) return MENGE;
          if (mengeGleich(mm, A.L)) return null;
          if (mm.alle) return 'Jedes positive \\(u\\) liefert genau ein \\(x\\).';
          if (mengeGleich(mm, [A.u1, A.u2]) || (mm.werte.length === 1 && gl(mm.werte[0], A.u1) && A.art !== 'pot' && !gl(A.u1, A.n)))
            return 'Das sind die Werte von \\(u\\). Es fehlt die Rücksubstitution: Löse \\(' + A.a + '^x = u\\) für jedes positive \\(u\\).';
          if (A.art !== 'pot' && mm.werte.length > 1) return NIENEG + ': Aus \\(u = ' + tz(A.u2) + '\\) entsteht keine Lösung.';
          if (!mm.werte.length) return 'Nur \\(u \\leq 0\\) fällt weg. Ein positives \\(u\\) liefert eine Lösung: \\(' + A.a + '^x = ' + potT(A.a, A.n) + '\\).';
          if (A.art === 'pot' && mm.werte.length === 1 && (gl(mm.werte[0], A.n) || gl(mm.werte[0], A.m))) return 'Es fehlt eine Lösung: Beide \\(u\\) sind positiv' + (A.n === 0 || A.m === 0 ? ', auch \\(u = 1\\) (\\(' + A.a + '^0 = 1\\))' : '') + '.';
          return 'Löse \\(' + A.a + '^x = u\\) für jedes positive \\(u\\): Schreib \\(u\\) als Potenz von \\(' + A.a + '\\).'; },
        loesung: function(A){
          return A.a + '^x = ' + potT(A.a, A.n) + ' \\Rightarrow x = ' + tz(A.n) + ';\\quad ' + (A.art === 'pot' ? A.a + '^x = ' + potT(A.a, A.m) + ' \\Rightarrow x = ' + tz(A.m) : 'u = ' + tz(A.u2) + ' \\text{ fällt weg}') + ';\\quad ' + mTex(A.L); } },

      'substitution': { felder: ['L'], muster: '𝕃 = {L}',
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            var a = zufall([2, 2, 3, 5]), nmax = { 2: 3, 3: 2, 5: 2 }[a], n = zufallG(0, nmax), neg = Math.random() < 0.6, m = null, u1 = Math.pow(a, n), u2;
            if (neg) u2 = -zufallG(1, 9); else { m = zufallG(0, nmax); if (m === n) continue; u2 = Math.pow(a, m); }
            var B = -(u1 + u2), C = u1 * u2; if (B === 0) continue;
            var quad = Math.random() < 0.5 ? (a * a) + '^x' : a + '^{2x}';
            var mitte = (B < 0 ? ' - ' : ' + ') + (Math.abs(B) === 1 ? '' : Math.abs(B) + ' \\cdot ') + a + '^x';
            var gl_ = Math.random() < 0.6 ? quad + mitte + (C < 0 ? ' - ' + (-C) : ' + ' + C) + ' = 0' : quad + mitte + ' = ' + tz(-C);
            return { a: a, n: n, m: m, neg: neg, u1: u1, u2: u2, B: B, C: C, L: neg ? [n] : [n, m].sort(function(p, q){ return p - q; }), gl: gl_,
              text: 'Löse \\(' + gl_ + '\\) ohne Taschenrechner.' };
          } },
        fehler: function(A){
          var f = [], uL = [A.u1, A.u2];
          if (!mengeGleich({ werte: uL }, A.L)) f.push([{ L: mText(uL) }, 'Rücksubstitution']);
          if (!A.neg) f.push([{ L: mText([Math.max(A.n, A.m)]) }, 'fehlt']);
          f.push([{ L: '{}' }, null]);
          return f; },
        pruefen: function(A, e){
          var mm = mengeOk(e.L); if (!mm) return MENGE;
          if (mengeGleich(mm, A.L)) return null;
          if (mm.alle) return 'Substituiere \\(u = ' + A.a + '^x\\): Es entsteht eine quadratische Gleichung mit höchstens zwei Lösungen.';
          if (mengeGleich(mm, [A.u1, A.u2])) return 'Das sind die Werte von \\(u\\). Es fehlt die Rücksubstitution: Löse \\(' + A.a + '^x = u\\) für jedes positive \\(u\\).';
          if (!mm.werte.length) return 'Mindestens ein \\(u\\) ist positiv und liefert eine Lösung. Substituiere \\(u = ' + A.a + '^x\\).';
          if (!A.neg && mm.werte.length === 1 && (gl(mm.werte[0], A.n) || gl(mm.werte[0], A.m))) return 'Es fehlt eine Lösung: Beide \\(u\\) sind positiv' + (A.n === 0 || A.m === 0 ? ', auch \\(u = 1\\) (\\(' + A.a + '^0 = 1\\))' : '') + '.';
          var f = function(x){ var u = Math.pow(A.a, x); return u * u + A.B * u + A.C; };
          var schlecht = mm.werte.filter(function(w){ return Math.abs(f(w)) > 1e-9; });
          if (!schlecht.length) return 'Es fehlt eine Lösung.';
          return 'Probe mit \\(x = ' + tz(r3(schlecht[0])) + '\\): Mit allem auf einer Seite gibt die linke Seite \\(' + wT(f(schlecht[0])) + '\\), nicht \\(0\\). ' + (A.neg && mm.werte.length > 1 ? NIENEG + ': Ein negatives \\(u\\) fällt weg.' : 'Substituiere \\(u = ' + A.a + '^x\\).'); },
        loesung: function(A){
          return 'u^2 ' + (A.B < 0 ? '- ' : '+ ') + (Math.abs(A.B) === 1 ? '' : Math.abs(A.B)) + 'u ' + (A.C < 0 ? '- ' + (-A.C) : '+ ' + A.C) + ' = 0:\\ u = ' + tz(A.u1) + ' \\text{ oder } u = ' + tz(A.u2) + (A.neg ? ' \\text{ (fällt weg)}' : '') + ';\\quad ' + mTex(A.L); } },

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      'log-definition': { felder: ['L'], muster: '𝕃 = {L}',
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            var a = zufall([2, 2, 3, 4, 5, 10, 10]), cb = { 2: [-2, 5], 3: [-1, 3], 4: [0, 3], 5: [0, 3], 10: [-2, 3] }[a], c = zufallG(cb[0], cb[1]), m, n, x;
            var ac = Math.pow(a, c);
            if (c < 0){ m = 1; n = zufallG(-3, 3);
              /* exakt: endlicher Dezimalbruch (Basis 2, 4, 5, 10) als Zahl, sonst als Bruch — nie gerundet (Prüfung 26.12.2026, H1) */
              var nen = Math.pow(a, -c); x = (a === 3) ? Q(1 - n * nen, nen) : r3(1 / nen - n); }
            else { m = zufall([1, 1, 2, 3, 4]); x = zufallG(-5, 30); n = ac - m * x; if (Math.abs(n) > 30 || (n === 0 && Math.random() < 0.8)) continue; }
            var gl_ = logT(a, linT(m, n)) + ' = ' + tz(c);
            return { a: a, c: c, m: m, n: n, x: x, xw: typeof x === 'object' ? qW(x) : x, L: [x], gl: gl_, text: 'Löse \\(' + gl_ + '\\) ohne Taschenrechner.' };
          } },
        falsch: function(A){
          var aus = [], add = function(v, art){ v = r3(v); if (Math.abs(v - A.xw) > 0.002 && !aus.some(function(p){ return gl(p[0], v); })) aus.push([v, art]); };
          add((A.a * A.c - A.n) / A.m, 'mal');
          if (A.c > 0) add((Math.pow(A.c, A.a) - A.n) / A.m, 'tausch');
          add((A.c - A.n) / A.m, 'ohne');
          return aus; },
        fehler: function(A){ var W = { mal: 'Exponent', tausch: 'vertauscht', ohne: 'Exponent' };
          return this.falsch(A).map(function(p){ return [{ L: mText([p[0]]) }, W[p[1]]]; }).concat([[{ L: '{}' }, null]]); },
        pruefen: function(A, e){
          var mm = mengeOk(e.L); if (!mm) return MENGE;
          if (mengeGleich(mm, werte(A.L))) return null;
          if (mm.alle || !mm.werte.length) return 'Jeder Wert eines Logarithmus gehört zu genau einem Argument: Es gibt eine Lösung. Auch ein negativer Wert ist erlaubt.';
          if (mm.werte.length > 1) return 'Nach dem Entlogarithmieren bleibt eine lineare Gleichung: höchstens eine Lösung.';
          var w = mm.werte[0], F = this.falsch(A);
          if (typeof A.x === 'object' && Math.abs(w - A.xw) < 0.002) return 'Fast: Das ist ein gerundeter Wert. Ohne Taschenrechner bleibt die Lösung ein Bruch, zum Beispiel <code>{1/3}</code>.';
          var ARG = 'Der Logarithmus ist ein Exponent: Das Argument ist \\(' + hoch(A.a, tz(A.c)) + '\\)';
          for (var i = 0; i < F.length; i++) if (gl(w, F[i][0])){
            if (F[i][1] === 'mal') return ARG + ', nicht \\(' + A.a + ' \\cdot ' + (A.c < 0 ? '(' + tz(A.c) + ')' : A.c) + '\\).';
            if (F[i][1] === 'tausch') return 'Basis und Wert sind vertauscht: Die Basis des Logarithmus ist die Basis der Potenz, also \\(' + hoch(A.a, tz(A.c)) + '\\).';
            return ARG + ', nicht \\(' + tz(A.c) + '\\) selbst.'; }
          var arg = A.m * w + A.n;
          if (arg <= 0) return 'Mit deiner Zahl ist das Argument \\(' + tz(r3(arg)) + '\\), und davon gibt es keinen Logarithmus. Entlogarithmiere: \\(' + linT(A.m, A.n) + ' = ' + hoch(A.a, tz(A.c)) + '\\).';
          return 'Probe mit deiner Zahl: \\(' + logT(A.a, tz(r3(arg))) + ' ' + relT(logB(A.a, arg)) + '\\), nicht \\(' + tz(A.c) + '\\). Entlogarithmiere mit der Definition.'; },
        loesung: function(A){ return linT(A.m, A.n) + ' = ' + hoch(A.a, tz(A.c)) + ' = ' + potT(A.a, A.c) + ' \\ \\Rightarrow\\ ' + mTex(A.L); } },

      'dmenge': { felder: ['g'], muster: '\\(x \\gt\\) {g}',
        eingabe: function(A){ return { g: String(A.g) }; },
        neu: function(){
          for (;;){
            var m1 = zufall([1, 1, 2, 4]), m2 = zufall([1, 1, 2, 4]), n1 = zufallG(-12, 12), n2 = zufallG(-12, 12), g1 = -n1 / m1, g2 = -n2 / m2;
            if (g1 === g2 || !gl(g1 * 2, Math.round(g1 * 2)) || !gl(g2 * 2, Math.round(g2 * 2)) || (n1 === 0 && n2 === 0)) continue;
            var a = zufall([10, 10, 2, 3]), vz = zufall([' + ', ' - ']), c = zufallG(1, 3);
            var gl_ = logT(a, linT(m1, n1)) + vz + logT(a, linT(m2, n2)) + ' = ' + c;
            return { m1: m1, m2: m2, n1: n1, n2: n2, g1: g1, g2: g2, g: Math.max(g1, g2), k: Math.min(g1, g2), gl: gl_,
              text: 'Für welche \\(x\\) ist \\(' + gl_ + '\\) definiert? Gib die Bedingung an, ohne die Gleichung zu lösen.' };
          } },
        fehler: function(A){ var f = [[{ g: String(A.k) }, 'beide']];
          if (A.g !== 0 && !gl(-A.g, A.k)) f.push([{ g: String(-A.g) }, 'Vorzeichen']);
          return f; },
        pruefen: function(A, e){
          if (gl(e.g, A.g)) return null;
          if (gl(e.g, A.k)) return 'Das macht nur ein Argument positiv. Es müssen beide positiv sein: Es gilt die strengere Bedingung. Teste eine Zahl knapp über deiner Grenze.';
          if (gl(e.g, -A.g) || gl(e.g, -A.k)) return 'Vorzeichen: Aus \\(mx + n \\gt 0\\) folgt \\(x \\gt -\\tfrac{n}{m}\\). Prüfe mit einer Zahl knapp über deiner Grenze.';
          return 'Setz jedes Argument grösser als null und löse nach \\(x\\) auf. Am Schluss gilt die strengere der beiden Bedingungen.'; },
        loesung: function(A){ var b = function(m, n, g){ return m === 1 && n === 0 ? 'x \\gt 0' : linT(m, n) + ' \\gt 0 \\Rightarrow x \\gt ' + texZahl(g); };
          return b(A.m1, A.n1, A.g1) + ';\\quad ' + b(A.m2, A.n2, A.g2) + ';\\quad \\mathbb{D}:\\ x \\gt ' + texZahl(A.g); } },

      'log-summe': { felder: ['L'], muster: '𝕃 = {L}',
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            if (Math.random() < 0.7){
              var T = zufall([[2, 2], [2, 3], [2, 4], [2, 5], [3, 2], [3, 3], [4, 2], [5, 2], [6, 2], [10, 1], [10, 2]]), a = T[0], c = T[1], N = Math.pow(a, c);
              var teiler = []; for (var t = 1; t <= N; t++) if (N % t === 0 && t * t !== N) teiler.push(t);
              var p = zufall(teiler), q = N / p, d = p - q;
              if (Math.abs(d) > 30) continue;
              var gl_ = logT(a, 'x') + ' + ' + logT(a, linT(1, -d)) + ' = ' + c;
              return { art: 's', a: a, c: c, p: p, q: q, d: d, L: [p], gl: gl_, text: 'Löse \\(' + gl_ + '\\). Bestimme zuerst die Definitionsmenge.' };
            }
            var a2 = zufall([2, 3, 10]), c2 = zufallG(1, a2 === 2 ? 3 : 2), x = zufall([1, 2, 3, 4, 5]), d2 = x * (Math.pow(a2, c2) - 1);
            if (d2 > 60) continue;
            var gl2 = logT(a2, linT(1, d2)) + ' - ' + logT(a2, 'x') + ' = ' + c2;
            return { art: 'd', a: a2, c: c2, d: d2, x: x, L: [x], gl: gl2, text: 'Löse \\(' + gl2 + '\\). Bestimme zuerst die Definitionsmenge.' };
          } },
        fehler: function(A){
          if (A.art === 's'){ var f = [[{ L: mText([-A.q, A.p]) }, 'Scheinlösung'], [{ L: mText([-A.q]) }, null]], xa = (Math.pow(A.a, A.c) + A.d) / 2;
            if (!gl(xa, A.p)) f.push([{ L: mText([r3(xa)]) }, 'Produkt']);
            return f; }
          var g = [[{ L: '{}' }, null]];
          if (A.c !== 1 && !gl(A.d / (A.c - 1), A.x)) g.push([{ L: mText([r3(A.d / (A.c - 1))]) }, 'Exponent']);
          return g; },
        pruefen: function(A, e){
          var mm = mengeOk(e.L); if (!mm) return MENGE;
          if (mengeGleich(mm, A.L)) return null;
          if (mm.alle) return 'Nach dem Entlogarithmieren bleibt eine Gleichung mit höchstens zwei Kandidaten.';
          var links = function(x){ return A.art === 's' ? [x, x - A.d] : [x + A.d, x]; };
          if (A.art === 's'){
            if (mm.werte.some(function(w){ return gl(w, -A.q); })) return '\\(' + tz(-A.q) + '\\) ist eine Scheinlösung: Die Zahl liegt nicht in der Definitionsmenge, denn \\(' + logT(A.a, tz(-A.q)) + '\\) gibt es nicht.';
            if (mm.werte.length === 1 && gl(mm.werte[0], (Math.pow(A.a, A.c) + A.d) / 2)) return 'Eine Summe von Logarithmen ist der Logarithmus des Produkts: \\(' + logT(A.a, 'x \\cdot (' + linT(1, -A.d) + ')') + '\\), nicht der Summe der Argumente.';
          } else if (A.c !== 1 && mm.werte.length === 1 && gl(mm.werte[0], A.d / (A.c - 1))) return 'Der Logarithmus ist ein Exponent: Der Quotient der Argumente ist \\(' + hoch(A.a, A.c) + '\\), nicht \\(' + A.c + '\\).';
          if (!mm.werte.length) return 'Ein Kandidat liegt in der Definitionsmenge. Fasse zusammen, entlogarithmiere und vergleiche die Kandidaten mit der Definitionsmenge.';
          var w = mm.werte[0], ar = links(w);
          if (ar[0] <= 0 || ar[1] <= 0) return 'Mit \\(x = ' + tz(r3(w)) + '\\) ist ein Argument nicht positiv. Bestimme zuerst die Definitionsmenge.';
          var wert = A.art === 's' ? logB(A.a, ar[0]) + logB(A.a, ar[1]) : logB(A.a, ar[0]) - logB(A.a, ar[1]);
          return 'Probe mit \\(x = ' + tz(r3(w)) + '\\): Die linke Seite gibt \\(' + wT(wert) + '\\), nicht \\(' + A.c + '\\). Fasse zu einem Logarithmus zusammen und entlogarithmiere.'; },
        loesung: function(A){
          if (A.art === 's') return '\\mathbb{D}:\\ x \\gt ' + Math.max(0, A.d) + ';\\quad x \\cdot (' + linT(1, -A.d) + ') = ' + Math.pow(A.a, A.c) + ' \\Rightarrow x = ' + A.p + ' \\text{ oder } x = ' + tz(-A.q) + ' \\notin \\mathbb{D};\\quad ' + mTex(A.L);
          return '\\mathbb{D}:\\ x \\gt 0;\\quad \\tfrac{' + linT(1, A.d) + '}{x} = ' + Math.pow(A.a, A.c) + ' \\Rightarrow ' + mTex(A.L); } },

      /* ── Kapitel 5 ─────────────────────────────────────────────── */
      'weg': { felder: ['w'], muster: 'Verfahren: {w:' + WEGE.join('|') + '}',
        eingabe: function(A){ return { w: WEGE[A.w] }; },
        neu: function(){
          var art = zufallG(0, 4), a = zufall([2, 3, 5]), gl_, grund;
          if (art === 0){
            if (Math.random() < 0.5){ var k = zufallG(2, a === 2 ? 6 : 4); gl_ = hoch(a * a, linT(zufall([1, 2]), zufallG(-3, 3))) + ' = ' + Math.pow(a, k); grund = 'Beide Seiten sind Potenzen von \\(' + a + '\\).'; }
            else { gl_ = hoch(a * a, linT(1, zufallG(1, 4))) + ' = ' + hoch(a, linT(zufall([1, 3]), zufallG(-4, -1))); grund = '\\(' + (a * a) + '\\) ist eine Potenz von \\(' + a + '\\).'; }
          } else if (art === 1){
            var b = zufall([7, 11, 13, 14, 17, 19, 21, 22, 23]), f = Math.random();
            gl_ = f < 0.35 ? a + '^x = ' + b : f < 0.7 ? zufall([2, 3, 4]) + ' \\cdot ' + a + '^x = ' + zufall([33, 51, 57, 69, 77, 91])
              : hoch(a, linT(1, zufall([-2, -1, 1, 2]))) + ' = ' + hoch(zufall([7, 11]), 'x');
            grund = 'Die Zahlen sind keine Potenzen einer gemeinsamen Basis, und es steht je eine Potenz da.';
          } else if (art === 2){
            var k2 = zufall([1, 2, 3]), v2 = zufall([1, -1]), c2 = zufall([10, 14, 22, 26, 34, 38, 46]);
            gl_ = hoch(a, linT(1, k2)) + (v2 > 0 ? ' + ' : ' - ') + a + '^x = ' + c2;
            grund = 'Zweimal dieselbe Potenz \\(' + a + '^x\\), nur verschoben: \\(' + a + '^x\\) ausklammern. Danach steht eine einzige Potenz da.';
          } else if (art === 3){
            var B3, C3;   // nur Fälle mit mindestens einem positiven u (sonst hätte die Gleichung keine Lösung)
            do { B3 = zufall([1, -1]) * zufallG(2, 9); C3 = zufall([1, -1]) * zufallG(2, 12); } while (B3 * B3 - 4 * C3 < 0 || -B3 + Math.sqrt(B3 * B3 - 4 * C3) <= 0);
            gl_ = (Math.random() < 0.5 ? (a * a) + '^x' : a + '^{2x}') + (B3 < 0 ? ' - ' : ' + ') + Math.abs(B3) + ' \\cdot ' + a + '^x' + (C3 < 0 ? ' - ' : ' + ') + Math.abs(C3) + ' = 0';
            grund = 'Drei Glieder, und das erste ist das Quadrat von \\(' + a + '^x\\): \\(u = ' + a + '^x\\) gibt eine quadratische Gleichung.';
          } else {
            var bs = zufall([10, 2, 3]);
            gl_ = Math.random() < 0.5 ? logT(bs, 'x') + ' + ' + logT(bs, linT(1, -zufallG(1, 9))) + ' = ' + zufallG(1, 3) : logT(bs, linT(zufall([1, 2, 3]), zufallG(1, 9))) + ' = ' + zufallG(1, 4);
            grund = 'Die Unbekannte steht im Argument eines Logarithmus: Definitionsmenge bestimmen, entlogarithmieren, Kandidaten prüfen.';
          }
          return { w: art, gl: gl_, grund: grund, text: 'Welches Verfahren führt bei \\(' + gl_ + '\\) am direktesten zur exakten Lösung? (Nicht lösen.)' }; },
        fehler: function(A){ return WEGE.filter(function(t, i){ return i !== A.w; }).map(function(t){ return [{ w: t }, null]; }); },
        pruefen: function(A, e){
          var i = WEGE.indexOf(e.w); if (i === A.w) return null;
          if (A.w === 0 && i === 1) return 'Logarithmieren ginge, braucht aber den Rechner. Schau, ob sich beide Seiten als Potenzen derselben Basis schreiben lassen.';
          if (i === 4) return 'Entlogarithmieren kannst du nur, wo ein Logarithmus steht. Wo steht hier die Unbekannte?';
          if (A.w === 4) return 'Die Unbekannte steht hier nicht im Exponenten. Wo steht sie?';
          if (A.w === 1 && i === 0) return 'Dafür müssten beide Seiten Potenzen derselben Basis sein. Prüfe das an den Zahlen.';
          if (A.w === 3 && i === 2) return 'Ausklammern hilft, wenn dieselbe Potenz zweimal vorkommt, nur verschoben. Hier ist die erste Potenz das Quadrat der zweiten.';
          if (A.w === 2 && i === 3) return 'Substituieren ginge, ist hier aber ein Umweg: Es kommt zweimal dieselbe Potenz vor, nur verschoben, und kein Quadrat.';
          if (i === 2 || i === 3) return 'Ausklammern und Substituieren brauchst du bei einer Summe oder Differenz von Potenzen. Zähl die Potenzen.';
          if (A.w === 2) return 'Links steht eine Summe oder Differenz aus zweimal derselben Potenz. Für eine Summe gibt es kein Logarithmengesetz, und Exponenten vergleichen geht nur mit je einer Potenz pro Seite.';
          return 'Hier stehen drei Glieder. Schau, wie die erste Potenz mit der zweiten zusammenhängt.'; },
        loesung: function(A){ return '\\text{' + WEGE[A.w] + '}'; } },

      'sach': { felder: ['n'], muster: 'nach {n} Jahren',
        schl: function(A){ return 'sach|' + A.art + '|' + A.K + '|' + A.p + '|' + A.Z; },
        eingabe: function(A){ return { n: String(A.n) }; },
        neu: function(){
          for (;;){
            var art = Math.random() < 0.55 ? 'w' : 'z', K, p, f, q;
            var tsd = function(n){ return n >= 10000 ? String(n).replace(/(\d)(?=(\d{3})+$)/g, '$1\u202f') : String(n); };
            if (art === 'w'){ K = zufall([1500, 2000, 2500, 3000, 4000, 5000, 6000, 8000]); p = zufall([1, 1.5, 2, 2.5, 3, 4, 5]); f = zufall([1.1, 1.2, 1.25, 1.3, 1.4, 1.5, 1.6, 1.75, 2]); q = 1 + p / 100; }
            else { K = zufall([12000, 18000, 24000, 30000, 45000, 60000]); p = zufall([5, 8, 10, 12, 15, 20]); f = zufall([0.75, 0.6, 0.5, 0.4, 0.25, 0.2]); q = 1 - p / 100; }
            var Z = Math.round(K * f), nx = logB(q, f), n = Math.ceil(nx);
            if (Math.abs(nx - Math.round(nx)) < 0.04 || n > 60) continue;
            var text = art === 'w'
              ? 'Ein Kapital von ' + tsd(K) + ' CHF wird zu ' + p + ' % Jahreszins angelegt. Der Zins wird am Jahresende gutgeschrieben und mitverzinst. Nach wie vielen Jahren sind es erstmals mehr als ' + tsd(Z) + ' CHF?'
              : 'Eine Maschine kostet neu ' + tsd(K) + ' CHF. Ihr Wert sinkt jedes Jahr um ' + p + ' %; bewertet wird einmal am Jahresende. Nach wie vielen Jahren ist sie erstmals weniger als ' + tsd(Z) + ' CHF wert?';
            return { art: art, K: K, p: p, q: r3(q), f: f, Z: Z, nx: nx, n: n, text: text, tsd: tsd };
          } },
        fehler: function(A){ return [[{ n: String(A.n - 1) }, 'noch'], [{ n: String(r2(A.nx)) }, 'Jahresende'], [{ n: String(A.n + 2) }, 'erste']]; },
        pruefen: function(A, e){
          if (gl(e.n, A.n)) return null;
          var wert = function(n){ return Math.round(A.K * Math.pow(A.q, n)); };
          if (!gl(e.n, Math.round(e.n))) return Math.abs(e.n - A.nx) < 0.06 ? 'Das ist die Lösung der Gleichung. Abgerechnet wird aber nur am Jahresende: Welches ist das erste ganze Jahr, in dem es reicht?' : 'Abgerechnet wird nur am Jahresende: Gesucht ist eine ganze Zahl. Stell die Gleichung auf und logarithmiere.';
          if (e.n < 0) return 'Gesucht ist eine Anzahl Jahre, also eine natürliche Zahl.';
          if (e.n < A.n) return 'Nach \\(' + tz(e.n) + '\\) Jahren sind es ' + (A.art === 'w' ? 'erst' : 'noch') + ' rund ' + A.tsd(wert(e.n)) + ' CHF. Das ist noch nicht ' + (A.art === 'w' ? 'mehr' : 'weniger') + ' als ' + A.tsd(A.Z) + ' CHF.';
          return 'Nach \\(' + tz(e.n) + '\\) Jahren stimmt es, aber schon früher: Gesucht ist das erste Jahr. Stell \\(' + A.tsd(A.K).replace(/\u202f/g, '\\,') + ' \\cdot ' + A.q + '^n = ' + A.tsd(A.Z).replace(/\u202f/g, '\\,') + '\\) auf.'; },
        loesung: function(A){ var tt = function(n){ return A.tsd(n).replace(/\u202f/g, '\\,'); };
          return tt(A.K) + ' \\cdot ' + A.q + '^n = ' + tt(A.Z) + ' \\Rightarrow ' + A.q + '^n = ' + A.f + ' \\Rightarrow n = \\tfrac{\\lg(' + A.f + ')}{\\lg(' + A.q + ')} \\approx ' + r2(A.nx) + ':\\ \\text{nach } ' + A.n + ' \\text{ Jahren}'; } }
    };

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false, zuletzt = [];   // zuletzt: die letzten fünf Aufgaben (keine Dublette in einer Serie)
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        for (var v = 0; v < 80 && (gesperrt(T, A) || zuletzt.indexOf(kennung(T, A)) >= 0); v++) A = T.neu();
        zuletzt.push(kennung(T, A)); if (zuletzt.length > 5) zuletzt.shift();
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + (f === 'L' ? 'Lösungsmenge' : f) + '" data-f="' + f + '"' + (f === 'L' ? ' class="menge" placeholder="{ … }"' : '') + '>';
            return '<select aria-label="Verfahren" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        setzen(auf); setzen(ein);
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
          rueck.innerHTML = '✓ Richtig' + (komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + (A.grund ? ' — ' + A.grund : '') + ' <button type="button" class="ue-weiter">Nächste</button>';
          rueck.querySelector('.ue-weiter').addEventListener('click', neu);
        } else {
          serie = 0; rueck.className = 'ue-rueck falsch';
          rueck.innerHTML = f + (versuche >= 2 ? ' <details class="ue-loes"><summary>Lösung</summary>\\(' + T.loesung(A) + '\\)</details>' : '');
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
