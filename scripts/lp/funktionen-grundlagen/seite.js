<script>
/* Leitprogramm Funktionen: Grundlagen — Simulationen mit Aufgabenleiste, Übungen mit
   Rückmeldung, Minigrafen. Notation wie auf Themenseite 3.1: f(x), D, W, Nullstelle x₀,
   Schnittpunkt S(x | y). Achsen, Leiste und Übungsgerüst wie im Leitprogramm Lineare
   Funktionen (scripts/lp/lineare-funktionen/seite.js).
   Eine Farbe, eine Bedeutung (HOWTO-leitprogramme §15): blau = die Funktion f und ihr
   Graph, orange = Argument, Stelle x und Definitionsmenge, grün = Funktionswert y,
   Wertemenge und die Waagrechte y = c, rot = Gegenbeispiel (keine Funktion), Tinte = zweite
   Funktion g und gegebene Punkte. Zahlen mit Dezimalpunkt und echtem Minus. */
(function(){
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  function z(n){ var r = Math.round(n * 100) / 100; if (Object.is(r, -0)) r = 0; return (r < 0 ? '−' : '') + String(Math.abs(r)); }
  function el(eltern, name, attr, text){
    var e = document.createElementNS(NS, name);
    for (var k in attr) e.setAttribute(k, attr[k]);
    if (text != null) e.textContent = text;
    eltern.appendChild(e); return e;
  }
  function sp(cls, s){ return '<span class="' + cls + '">' + s + '</span>'; }
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }

  /* ---------- Koordinatensystem (wie im Leitprogramm Quadratische Funktionen) ---------- */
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
    // Pfeil in positiver Richtung, Achsenname am Pfeil; bei Anwendungen mit Grösse und Einheit
    var pf = o.pfeil || 7, xn = o.xname || 'x', yn = o.yname || 'y';
    var namen = [];
    if (y0 <= 0 && y1 >= 0){
      el(g, 'polygon', { points: W + ',' + Y(0) + ' ' + (W - pf) + ',' + (Y(0) - pf / 2) + ' ' + (W - pf) + ',' + (Y(0) + pf / 2), 'class': 'pfeil' });
      namen.push([W - 3, Y(0) - pf, 'end', xn]);
    }
    if (x0 <= 0 && x1 >= 0){
      el(g, 'polygon', { points: X(0) + ',0 ' + (X(0) - pf / 2) + ',' + pf + ' ' + (X(0) + pf / 2) + ',' + pf, 'class': 'pfeil' });
      namen.push([X(0) + pf, pf + 3, 'start', yn]);
    }
    (o.xm || []).forEach(function(t){ el(g, 'text', { x: X(t), y: Y(Math.max(0, y0)) + 13, 'text-anchor': 'middle', 'class': 'skala' }, z(t)); });
    (o.ym || []).forEach(function(t){ el(g, 'text', { x: X(Math.max(0, x0)) - 5, y: Y(t) + 4, 'text-anchor': 'end', 'class': 'skala' }, z(t)); });
    var ebene = el(svg, 'g', {});
    var schilder = el(svg, 'g', {});      // Achsennamen über allem, mit Hof
    namen.forEach(function(n){ el(schilder, 'text', { x: n[0], y: n[1], 'text-anchor': n[2], 'class': 'achsname' }, n[3]); });
    return {
      X: X, Y: Y,
      leeren: function(){ while (ebene.firstChild) ebene.removeChild(ebene.firstChild); },
      kurve: function(f, cls, a, b){
        var d = '', A = a == null ? x0 : a, B = b == null ? x1 : b;
        for (var k = 0; k <= 240; k++){ var x = A + (B - A) * k / 240, y = Math.max(y0 - 3 * (y1 - y0), Math.min(y1 + 3 * (y1 - y0), f(x)));
          d += (d ? ' L' : 'M') + X(x).toFixed(1) + ' ' + Y(y).toFixed(1); }
        return el(ebene, 'path', { d: d, 'class': cls, 'clip-path': 'url(#' + id + ')' });
      },
      strecke: function(xa, ya, xb, yb, cls){
        return el(ebene, 'line', { x1: X(xa), y1: Y(ya), x2: X(xb), y2: Y(yb), 'class': cls, 'clip-path': 'url(#' + id + ')' });
      },
      senkrecht: function(x, cls){ return el(ebene, 'line', { x1: X(x), y1: 0, x2: X(x), y2: H, 'class': cls }); },
      text: function(x, y, s, cls, anker){
        if (x < x0 || x > x1 || y < y0 || y > y1) return;
        el(ebene, 'text', { x: X(x), y: Y(y), 'text-anchor': anker || 'middle', 'class': 'p-text ' + cls }, s);
      },
      /* Intervallgrenze im Bild mit derselben Klammer wie in der Schreibweise (STYLEGUIDE §2.7):
         '[' und ']' an einem waagrechten Balken, 'u' (unteres Ende) und 'o' (oberes Ende) an einem senkrechten. */
      klammer: function(x, y, art, cls){
        var px = X(x), py = Y(y), h = 7, s = 4, d;
        if (art === '[') d = 'M' + (px + s) + ' ' + (py - h) + ' H' + px + ' V' + (py + h) + ' H' + (px + s);
        else if (art === ']') d = 'M' + (px - s) + ' ' + (py - h) + ' H' + px + ' V' + (py + h) + ' H' + (px - s);
        else if (art === 'u') d = 'M' + (px - h) + ' ' + (py - s) + ' V' + py + ' H' + (px + h) + ' V' + (py - s);
        else d = 'M' + (px - h) + ' ' + (py + s) + ' V' + py + ' H' + (px + h) + ' V' + (py + s);
        el(ebene, 'path', { d: d, 'class': cls });
      },
      punkt: function(x, y, cls, text, dx, dy, anker){
        if (x < x0 || x > x1 || y < y0 || y > y1) return;
        el(ebene, 'circle', { cx: X(x), cy: Y(y), r: o.r || 4.5, 'class': cls });
        if (text) el(ebene, 'text', { x: X(x) + (dx == null ? 8 : dx), y: Y(y) + (dy == null ? -8 : dy), 'text-anchor': anker || 'start', 'class': 'p-text ' + cls }, text);
      }
    };
  }
  var FENSTER = { w: 300, h: 300, x0: -7.5, x1: 7.5, y0: -7.5, y1: 7.5, xm: [-5, 5], ym: [-5, 5] };

  function regler(fig, weiter){
    var r = {};
    fig.querySelectorAll('input[type=range]').forEach(function(inp){ r[inp.dataset.p] = inp; inp.addEventListener('input', weiter); });
    return r;
  }
  /* Regler mit data-namen="A,B,C,D" zeigen den Buchstaben statt der Zahl — hier gesetzt, weil jede
     Zustandsabfrage der Leiste die Anzeige neu schreibt. */
  function werte(r){ var w = {}; for (var k in r){ w[k] = +r[k].value; var nm = r[k].dataset.namen;
    r[k].parentNode.querySelector('.sl-val').textContent = nm ? nm.split(',')[w[k] - 1] : z(w[k]); } return w; }
  function rolle(fig, n){ return fig.querySelector('[data-rolle="' + n + '"]'); }

  /* ---------- Aufgabenleiste in der Simulation ----------
     Eine Aufgabe nach der anderen; ✓ sobald der Zustand stimmt. «überspringen» geht
     immer — wer hängt, soll nicht festsitzen. Gelöst und übersprungen werden getrennt
     gezählt; am Ende führt «zu den offenen» zurück zu den übersprungenen Aufgaben. */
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
    // nächste schon (HOWTO §15). Eine Aufgabe, die auf einer Einstellung aufbaut, stellt sie in setup() her.
    function gehe(j){
      i = j;
      fig.querySelectorAll('input[type=range]').forEach(function(inp){ inp.value = inp.defaultValue; });
      fig.querySelectorAll('.hilfs-schalter input').forEach(function(inp){
        if (inp.checked !== inp.defaultChecked){ inp.checked = inp.defaultChecked; inp.dispatchEvent(new Event('change', { bubbles: true })); } });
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

  /* Zahl für die Anzeige: genau, wenn sie auf zwei Stellen aufgeht, sonst mit «≈». */
  function zr(n){ return (Math.abs(n * 100 - Math.round(n * 100)) > 1e-7 ? '≈ ' : '') + z(n); }
  function bewegtMerker(r, bewegt, nach){
    for (var k in r) (function(k){ r[k].addEventListener('input', function(){ bewegt[k] = true; nach(); }); })(k);
  }
  function leeren(o){ for (var k in o) delete o[k]; }
  /* Zahlenpaar, das am Zeilenende nicht auseinanderbricht. */
  function nb(s){ return '<span class="nb">' + s + '</span>'; }

  /* ---------- Kapitel 1: Funktion oder nicht ----------
     Unterschied zur Animation «Senkrechten-Test» auf Themenseite 3.1: dort fährt eine
     Testgerade über eine einzige Kurve. Hier stehen vier Kurven zur Wahl, und die Zeile
     darüber nennt die getroffenen Punkte als Zahlenpaare — auch den Fall «kein Punkt», der
     in Kapitel 3 zur Definitionsmenge wird. */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var K = Achsen(fig.querySelector('svg'), FENSTER), pruefen = function(){}, bewegt = {};
    var NAMEN = 'ABCD';
    function treffer(k, x){
      if (k === 1) return [0.5 * x * x - 3];
      if (k === 2) return Math.abs(x) < 4 ? [Math.sqrt(16 - x * x), -Math.sqrt(16 - x * x)] : Math.abs(x) === 4 ? [0] : [];
      if (k === 3) return x > -2 ? [Math.sqrt(x + 2), -Math.sqrt(x + 2)] : x === -2 ? [0] : [];
      return x >= -3 ? [Math.sqrt(x + 3)] : [];
    }
    var r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    var sim = { zustand: function(){ var w = werte(r); return { k: w.k, x: w.x, n: treffer(w.k, w.x).length, bewegt: bewegt }; },
                zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    function zeichnen(){
      var w = werte(r), k = w.k, x = w.x, t = treffer(k, x);
      K.leeren();
      var cls = 'kurve';
      if (k === 1) K.kurve(function(u){ return 0.5 * u * u - 3; }, cls);
      if (k === 2){ K.kurve(function(u){ return Math.sqrt(Math.max(0, 16 - u * u)); }, cls, -4, 4);
                    K.kurve(function(u){ return -Math.sqrt(Math.max(0, 16 - u * u)); }, cls, -4, 4); }
      if (k === 3){ K.kurve(function(u){ return Math.sqrt(Math.max(0, u + 2)); }, cls, -2, FENSTER.x1);
                    K.kurve(function(u){ return -Math.sqrt(Math.max(0, u + 2)); }, cls, -2, FENSTER.x1); }
      if (k === 4) K.kurve(function(u){ return Math.sqrt(Math.max(0, u + 3)); }, cls, -3, FENSTER.x1);
      K.senkrecht(x, 'stelle');
      // Beschriftung nahe am oberen Rand unter den Punkt, sonst schneidet der Bildrand sie ab.
      t.forEach(function(y, i){ K.punkt(x, y, t.length > 1 ? 'p-rot' : 'p-y', '(' + z(x) + ' | ' + zr(y) + ')', x > 3 ? -9 : 9, i || y > 6 ? 16 : -8, x > 3 ? 'end' : 'start'); });
      var paare = t.map(function(y){ return nb('(' + sp('tx-orange', z(x)) + ' | ' + sp(t.length > 1 ? 'tx-rot' : 'tx-gruen', z(y)) + ')'); });
      var rund = t.some(function(y){ return Math.abs(y * 100 - Math.round(y * 100)) > 1e-7; });
      rolle(fig, 'formel').innerHTML = 'Kurve ' + NAMEN.charAt(k - 1) + ', x = ' + sp('tx-orange', z(x)) + ':<br>'
        + (t.length === 0 ? 'kein Punkt'
           : t.length === 1 ? 'ein Punkt ' + (rund ? '≈ ' : '') + paare[0]
           : sp('tx-rot', 'zwei Punkte') + ' ' + (rund ? '≈ ' : '') + paare.join(' und '))
        + (t.some(function(y){ return y > FENSTER.y1 || y < FENSTER.y0; }) ? ' ' + nb('(über dem Bild)') : '');
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Wähl eine andere Kurve und schieb die Senkrechte hin und her. Schau dir so alle vier an.', ok: function(s){ return s.bewegt.k && s.bewegt.x; } },
      { text: 'Kurve A: Stell \\(x = 3\\) ein und lies \\(f(3)\\) in der Zeile darüber. <em>(✓ heisst: Einstellung stimmt.)</em>', ok: function(s){ return s.k === 1 && s.x === 3; } },
      { text: 'Kurve A: Such eine Stelle mit dem Funktionswert \\(5\\).', ok: function(s){ return s.k === 1 && Math.abs(s.x) === 4; } },
      { text: 'Such eine Kurve und eine Stelle, an der die Senkrechte <b>mehr als einen</b> Punkt trifft.', ok: function(s){ return s.n === 2; } },
      { text: 'Kurve C: Stell \\(x\\) so ein, dass die Senkrechte genau <b>einen</b> Punkt trifft. Ist C damit eine Funktion? <em>(✓ heisst: Einstellung stimmt. Die Antwort gibst du dir selbst.)</em>', ok: function(s){ return s.k === 3 && s.n === 1; } },
      { text: 'Kurve D: Such eine Stelle, an der die Senkrechte <b>keinen</b> Punkt trifft.', ok: function(s){ return s.k === 4 && s.n === 0; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Tabelle und Graph ----------
     Unterschied zur Animation «Drei Darstellungen» auf Themenseite 3.1: dort stehen Term,
     Tabelle und Graph einer festen Funktion nebeneinander. Hier wählt man wie am Rechner
     Start und Step der Tabelle, sieht die Änderung von Zeile zu Zeile — und bei Funktion B
     gibt es keinen Term: Die Kurve ist ausgeblendet, bis man sie einschaltet. */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var F2 = { w: 300, h: 300, x0: -7, x1: 9, y0: -4, y1: 16, sx: 1, sy: 2, xm: [-5, 5], ym: [5, 10, 15] };
    var K = Achsen(fig.querySelector('svg'), F2), pruefen = function(){}, bewegt = {};
    var FN = [
      { name: 'A', term: 'f(x) = x² − 2x − 1', f: function(x){ return x * x - 2 * x - 1; } },
      { name: 'B', term: 'Term unbekannt', f: function(x){ return 0.5 * x + 1 - Math.cos(Math.PI * x); } },
      { name: 'C', term: 'f(x) = −0.5x + 3', f: function(x){ return -0.5 * x + 3; } }
    ];
    var schalter = fig.querySelector('.hilfs-schalter input');
    fig.classList.add('ohne-hilfslinien');                 // Kurve zuerst aus: die Tabelle ist eine Stichprobe
    var r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    schalter.addEventListener('change', function(){ pruefen(); });
    function stellen(w){ var l = []; for (var i = 0; i < 5; i++) l.push(Math.round((w.start + i * w.step) * 100) / 100); return l; }
    var sim = { zustand: function(){ var w = werte(r); return { fn: w.fn, start: w.start, step: w.step, xs: stellen(w), kurve: schalter.checked, bewegt: bewegt }; },
                zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    function zeichnen(){
      var w = werte(r), F = FN[w.fn - 1], xs = stellen(w);
      K.leeren();
      K.kurve(F.f, 'kurve hilfslinie');
      var zeilen = '', vor = null, aussen = 0;
      xs.forEach(function(x){
        var y = Math.round(F.f(x) * 1000) / 1000;
        var drin = x >= F2.x0 && x <= F2.x1 && y >= F2.y0 && y <= F2.y1;
        if (!drin) aussen++;
        K.punkt(x, y, 'p-f');
        zeilen += '<tr' + (drin ? '' : ' class="aus"') + '><td>' + z(x) + '</td><td>' + z(y) + '</td><td>' + (vor === null ? '' : (y - vor > 0 ? '+' : '') + z(y - vor)) + '</td></tr>';
        vor = y;
      });
      // Die Hinweiszeile steht immer da (auch leer), damit das Bild beim Ziehen nicht springt.
      rolle(fig, 'formel').innerHTML = 'Funktion ' + F.name + ': ' + sp(w.fn === 2 ? 'teil' : 'tx-blau', F.term)
        + '<table class="werttab"><thead><tr><th>x</th><th>f(x)</th><th>Änderung</th></tr></thead><tbody>' + zeilen + '</tbody></table>'
        + '<div class="werttab-hinweis">' + (aussen ? (aussen === 1 ? '1 Punkt liegt' : aussen + ' Punkte liegen') + ' ausserhalb des Bildes (graue Zeilen).' : '&nbsp;') + '</div>';
      pruefen();
    }
    function hat(s, x){ return s.xs.indexOf(x) >= 0; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an <b>Start</b> und <b>Step</b> und verfolg, wie Tabelle und Punkte mitgehen. Graue Zeilen liegen ausserhalb des Bildes.', ok: function(s){ return s.bewegt.start && s.bewegt.step; } },
      { text: 'Funktion A: Stell die Tabelle so ein, dass sie bei \\(-2\\) beginnt und in Schritten von \\(0.5\\) läuft.', ok: function(s){ return s.fn === 1 && s.start === -2 && s.step === 0.5; } },
      { text: 'Funktion A: An welcher Stelle steht der Wert \\(14\\)? Stell die Tabelle so ein, dass die Zeile zu sehen ist.', ok: function(s){ return s.fn === 1 && (hat(s, 5) || hat(s, -3)); } },
      { text: 'Funktion C: Stell Step \\(2\\) ein. Um wie viel ändert sich der Wert von Zeile zu Zeile — und bei Step \\(1\\)? <em>(✓ heisst: Einstellung stimmt.)</em>', ok: function(s){ return s.fn === 3 && s.step === 2; } },
      { text: 'Funktion B, <b>Kurve ausgeblendet</b>: Start \\(-4\\), Step \\(2\\). Liegen die fünf Punkte auf einer Geraden?', ok: function(s){ return s.fn === 2 && s.start === -4 && s.step === 2 && !s.kurve; } },
      { text: 'Funktion B steht wieder mit Start \\(-4\\) und Step \\(2\\) da. Stell Step \\(1\\) ein und blende dann die Kurve ein. Was hat die grobe Tabelle verschwiegen?',
        setup: function(){ r.fn.value = 2; r.start.value = -4; r.step.value = 2; },
        ok: function(s){ return s.fn === 2 && s.step === 1 && s.kurve; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Definitionsmenge und Wertemenge ----------
     Unterschied zur Themenseite 3.1: Dort stehen D und W als Text neben Beispielen. Hier
     schneidet man D selbst zurecht und sieht W als Schatten des Graphen auf der y-Achse —
     und dass die Randwerte nicht immer die Ränder von W sind. */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var F3 = { w: 300, h: 300, x0: -4.5, x1: 4.5, y0: -3.5, y1: 8.5, xm: [-3, 3], ym: [5] };
    var K = Achsen(fig.querySelector('svg'), F3), pruefen = function(){}, bewegt = {};
    function f(x){ return x * x - 2; }
    function grenzen(a, b){
      if (a >= b) return null;
      var fa = f(a), fb = f(b);
      return { lo: a <= 0 && b >= 0 ? -2 : Math.min(fa, fb), hi: Math.max(fa, fb), xlo: a <= 0 && b >= 0 ? 0 : (fa < fb ? a : b), xhi: fa > fb ? a : b };
    }
    var r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    var sim = { zustand: function(){ var w = werte(r), g = grenzen(w.a, w.b);
                  return { a: w.a, b: w.b, gueltig: !!g, lo: g ? g.lo : null, hi: g ? g.hi : null, bewegt: bewegt }; },
                zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    function zeichnen(){
      var w = werte(r), a = w.a, b = w.b, g = grenzen(a, b);
      K.leeren();
      K.kurve(f, 'kurve blass');
      if (!g){
        rolle(fig, 'formel').innerHTML = 'f(x) = x² − 2<br>' + sp('teil', 'Die linke Grenze muss kleiner sein als die rechte.');
        pruefen(); return;
      }
      K.strecke(g.xlo, g.lo, 0, g.lo, 'lot'); K.strecke(g.xhi, g.hi, 0, g.hi, 'lot');
      K.strecke(a, f(a), a, 0, 'lot'); K.strecke(b, f(b), b, 0, 'lot');
      K.strecke(a, 0, b, 0, 'dbalken'); K.strecke(0, g.lo, 0, g.hi, 'wbalken');
      K.klammer(a, 0, '[', 'dklammer'); K.klammer(b, 0, ']', 'dklammer');
      K.klammer(0, g.lo, 'u', 'wklammer'); K.klammer(0, g.hi, 'o', 'wklammer');
      K.kurve(f, 'kurve', a, b);
      K.punkt(a, f(a), 'p-f'); K.punkt(b, f(b), 'p-f');
      rolle(fig, 'formel').innerHTML = 'f(x) = x² − 2<br>' + nb(sp('tx-orange', 'D = [' + z(a) + '; ' + z(b) + ']'))
        + ' &nbsp; ' + nb(sp('tx-gruen', 'W = [' + z(g.lo) + '; ' + z(g.hi) + ']'));
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an beiden Grenzen. Orange auf der \\(x\\)-Achse liegt \\(D\\), grün auf der \\(y\\)-Achse \\(W\\).', ok: function(s){ return s.bewegt.a && s.bewegt.b; } },
      { text: 'Stell \\(D = [0;\\, 2]\\) ein und lies \\(W\\) ab. <em>(✓ heisst: Einstellung stimmt.)</em>', ok: function(s){ return s.a === 0 && s.b === 2; } },
      { text: 'Stell \\(D = [-2;\\, 1]\\) ein. Vergleich \\(W\\) mit den Randwerten \\(f(-2)\\) und \\(f(1)\\) — was fällt auf? <em>(✓ heisst: Einstellung stimmt.)</em>', ok: function(s){ return s.a === -2 && s.b === 1; } },
      { text: 'Such ein \\(D\\) mit \\(W = [-2;\\, 7]\\).', ok: function(s){ return s.gueltig && s.lo === -2 && s.hi === 7; } },
      { text: 'Such ein \\(D\\) aus lauter negativen Zahlen mit \\(W = [-1;\\, 2]\\).', ok: function(s){ return s.gueltig && s.b < 0 && s.lo === -1 && s.hi === 2; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4: f(x) = c als Höhe ----------
     Unterschied zu den Animationen «Achsenschnitte» auf Themenseite 3.1: dort verändert man
     die Funktion und sieht ihre Schnittpunkte mit den Achsen. Hier bleibt die Funktion fest,
     und die Waagrechte y = c wandert — die x-Achse ist nur der Sonderfall c = 0. */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var F4 = { w: 300, h: 300, x0: -7.5, x1: 5.5, y0: -5.5, y1: 7.5, xm: [-5, 5], ym: [-5, 5] };
    var K = Achsen(fig.querySelector('svg'), F4), pruefen = function(){}, bewegt = {};
    function f(x){ return -0.5 * x * x - x + 4; }
    // −0.5x² − x + 4 = c  ⇔  x² + 2x − 8 + 2c = 0  ⇔  x = −1 ± √(9 − 2c)
    function loesungen(c){ var d = 9 - 2 * c; return d > 1e-9 ? [-1 - Math.sqrt(d), -1 + Math.sqrt(d)] : Math.abs(d) <= 1e-9 ? [-1] : []; }
    var r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    var sim = { zustand: function(){ var w = werte(r); return { c: w.c, l: loesungen(w.c), bewegt: bewegt }; },
                zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    function zeichnen(){
      var w = werte(r), c = w.c, l = loesungen(c);
      K.leeren();
      K.kurve(f, 'kurve');
      K.strecke(F4.x0, c, F4.x1, c, 'hoehe');
      K.text(F4.x0 + 0.3, c + (c > 6 ? -0.9 : 0.35), 'y = ' + z(c), 'p-y', 'start');     // links: rechts stünde sie auf dem Achsennamen
      l.forEach(function(x){
        if (c !== 0) K.strecke(x, c, x, 0, 'lot');
        K.punkt(x, c, 'p-pkt');
        K.punkt(x, 0, 'p-x');
      });
      var s = sp('tx-blau', 'f(x) = −0.5x² − x + 4') + '<br>f(x) = ' + sp('tx-gruen', z(c)) + ': ';
      if (l.length === 2) s += nb('x₁ ' + (zr(l[0]).charAt(0) === '≈' ? '' : '= ') + sp('tx-orange', zr(l[0])) + ',') + ' ' + nb('x₂ ' + (zr(l[1]).charAt(0) === '≈' ? '' : '= ') + sp('tx-orange', zr(l[1])));
      else if (l.length === 1) s += 'eine Lösung, x = ' + sp('tx-orange', z(l[0]));
      else s += 'keine Lösung';
      rolle(fig, 'formel').innerHTML = s;
      pruefen();
    }
    function sind(s, a, b){ return s.l.length === 2 && Math.abs(s.l[0] - a) < 1e-9 && Math.abs(s.l[1] - b) < 1e-9; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Schieb die grüne Waagrechte hinauf und hinunter und verfolg die Lösungen in der Zeile darüber.', ok: function(s){ return s.bewegt.c; } },
      { text: 'Stell \\(c = 0\\) ein: Die Waagrechte liegt auf der \\(x\\)-Achse. Wo sind die Nullstellen? <em>(✓ heisst: Einstellung stimmt.)</em>', ok: function(s){ return s.c === 0; } },
      { text: 'Stell \\(c\\) so ein, dass \\(f(x) = c\\) die Lösungen \\(-2\\) und \\(0\\) hat.', ok: function(s){ return sind(s, -2, 0); } },
      { text: 'Stell \\(c\\) so ein, dass \\(f(x) = c\\) die Lösungen \\(-3\\) und \\(1\\) hat.', ok: function(s){ return sind(s, -3, 1); } },
      { text: 'Stell \\(c\\) so ein, dass die Gleichung genau <b>eine</b> Lösung hat.', ok: function(s){ return s.l.length === 1; } },
      { text: 'Stell \\(c\\) so ein, dass die Gleichung <b>keine</b> Lösung hat.', ok: function(s){ return s.l.length === 0; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 5: Gerade trifft Parabel ----------
     Unterschied zur Animation «Schnittpunkte» auf Themenseite 3.1: dort wählt man die
     Gerade und liest ab. Hier sind die Schnittpunkte vorgegeben, und gesucht ist die Gerade
     dazu — samt den Fällen «berührt» und «kein gemeinsamer Punkt». */
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var F5 = { w: 300, h: 300, x0: -4.5, x1: 4.5, y0: -3, y1: 12, xm: [-3, 3], ym: [5, 10] };
    var K = Achsen(fig.querySelector('svg'), F5), pruefen = function(){}, bewegt = {};
    function schnitte(m, b){ var d = m * m + 4 * b; return d > 1e-9 ? [(m - Math.sqrt(d)) / 2, (m + Math.sqrt(d)) / 2] : Math.abs(d) <= 1e-9 ? [m / 2] : []; }
    var r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    var sim = { zustand: function(){ var w = werte(r); return { m: w.m, b: w.b, l: schnitte(w.m, w.b), bewegt: bewegt }; },
                zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    function gterm(m, b){
      var s = m === 0 ? z(b) : (m === 1 ? 'x' : m === -1 ? '−x' : z(m) + 'x') + (b === 0 ? '' : (b > 0 ? ' + ' : ' − ') + z(Math.abs(b)));
      return 'g(x) = ' + s;
    }
    function zeichnen(){
      var w = werte(r), m = w.m, b = w.b, l = schnitte(m, b);
      K.leeren();
      K.kurve(function(x){ return x * x; }, 'kurve');
      K.kurve(function(x){ return m * x + b; }, 'kurve g2');
      var rund = l.some(function(x){ return Math.abs(x * 100 - Math.round(x * 100)) > 1e-7; });
      var paare = l.map(function(x){ return '(' + z(x) + ' | ' + z(x * x) + ')'; });
      l.forEach(function(x, i){ K.punkt(x, x * x, 'p-pkt', paare[i], i === 0 && l.length === 2 ? -8 : 8, 4, i === 0 && l.length === 2 ? 'end' : 'start'); });
      rolle(fig, 'formel').innerHTML = nb(sp('tx-blau', 'f(x) = x²')) + ' &nbsp; ' + nb(sp('teil', gterm(m, b))) + '<br>'
        + (l.length === 2 ? 'zwei Schnittpunkte ' + (rund ? '≈ ' : '') + nb(paare[0]) + ' und ' + nb(paare[1])
           : l.length === 1 ? 'ein gemeinsamer Punkt ' + nb(paare[0]) + ' — die Gerade berührt'
           : 'kein gemeinsamer Punkt')
        + (l.some(function(x){ return x * x > F5.y1; }) ? ' ' + nb('(einer über dem Bild)') : '');
      pruefen();
    }
    function sind(s, a, b){ return s.l.length === 2 && Math.abs(s.l[0] - a) < 1e-9 && Math.abs(s.l[1] - b) < 1e-9; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an \\(m\\) und \\(b\\) und verfolg, wie die Schnittpunkte wandern, zusammenfallen und verschwinden.', ok: function(s){ return s.bewegt.m && s.bewegt.b; } },
      { text: 'Stell die Gerade so ein, dass sie die Parabel in \\((-2 \\mid 4)\\) und \\((2 \\mid 4)\\) schneidet.', ok: function(s){ return sind(s, -2, 2); } },
      { text: 'Stell die Gerade so ein, dass die Schnittstellen \\(0\\) und \\(3\\) sind.', ok: function(s){ return sind(s, 0, 3); } },
      { text: 'Stell eine Gerade ein, die die Parabel nur <b>berührt</b>.', ok: function(s){ return s.l.length === 1; } },
      { text: 'Stell eine Gerade ein, die mit der Parabel <b>keinen</b> Punkt gemeinsam hat.', ok: function(s){ return s.l.length === 0; } },
      { text: 'Stell die Gerade so ein, dass die Schnittstellen \\(1\\) und \\(2\\) sind. Prüf mit der Gleichung \\(x^2 = m\\,x + b\\) nach.', ok: function(s){ return sind(s, 1, 2); } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Hilfslinien-Schalter: blendet alles mit Klasse .hilfslinie in seiner Animation aus ---------- */
  document.querySelectorAll('.hilfs-schalter input').forEach(function(hs){
    var fig = hs.closest('figure');
    hs.addEventListener('change', function(){ fig.classList.toggle('ohne-hilfslinien', !hs.checked); });
  });

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function bereich(a, b, ohne){ var r = []; for (var i = a; i <= b; i++) if (!ohne || ohne.indexOf(i) < 0) r.push(i); return r; }
    /* Zahlen in LaTeX: Dezimalpunkt, Minus als «-» (MathJax setzt das richtige Zeichen). */
    function tz(n){
      if (!isFinite(n)) return String(n);
      var r = Math.round(n * 10000) / 10000; if (Object.is(r, -0)) r = 0;
      return String(r);
    }
    function kl(n){ return n < 0 ? '(' + tz(n) + ')' : tz(n); }            // negative Zahl in Klammern
    function kx(m, v){ v = v || 'x'; return m === 1 ? v : m === -1 ? '-' + v : tz(m) + v; }
    function plus(v){ return v === 0 ? '' : (v > 0 ? ' + ' + tz(v) : ' - ' + tz(-v)); }
    /* Term m·x + b in LaTeX; m = 0 gibt die Konstante. */
    function lin(m, b, v){ return m === 0 ? tz(b) : kx(m, v) + plus(b); }
    /* Term a·x² + b·x + c in LaTeX; a = 0 gibt den linearen Term. */
    function quad(a, b, c){
      if (a === 0) return lin(b, c);
      var s = (a === 1 ? '' : a === -1 ? '-' : tz(a)) + 'x^2';
      if (b !== 0) s += (b > 0 ? ' + ' : ' - ') + (Math.abs(b) === 1 ? '' : tz(Math.abs(b))) + 'x';
      return s + plus(c);
    }
    function xminus(p){ return p > 0 ? 'x - ' + tz(p) : 'x + ' + tz(-p); }   // x − p
    function lesen(s){
      var komma = /\d,\d/.test(s);
      s = String(s).trim().replace(/\u2212/g, '-').replace(',', '.').replace(/\s+/g, '').replace(/^\+(?=[\d.])/, '');
      if (!s) return { wert: NaN, leer: true };
      var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(\d+(?:\.\d+)?|\.\d+)$/);
      var w = m ? parseFloat(m[1]) / parseFloat(m[2]) : (/^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN);
      if (!isFinite(w)) w = NaN;     // «1/0» ist keine Zahl, sondern ein Eingabefehler
      return { wert: w, komma: komma };
    }
    var gl = function(a, b){ return Math.abs(a - b) < 1e-9; };
    function paar(e1, e2, a, b){ return (gl(e1, a) && gl(e2, b)) || (gl(e1, b) && gl(e2, a)); }

    /* Sperrliste: Funktionen und Aufgaben, nach denen das Leitprogramm an fester Stelle fragt
       (Clips, Simulationen mit ihren Leistenzielen, Festhalten, Aufgaben der Kapitel, Vortest, Gesamttest,
       dazu der eingebettete Rechnerclip und die Themenseite g3-1 samt ihren Clips, Stand 01.01.2027). Jeder Typ nennt in A.schluessel, was er gewürfelt hat; trifft ein
       Schlüssel die Liste, wird neu gewürfelt (HOWTO-leitprogramme §15).

       Die Schlüssel sind NORMALFORMEN, keine Schreibweisen:
         Q:a,b,c   die Funktion a·x² + b·x + c — gleich, ob sie als −(x + 1)(x − 3) oder ausmultipliziert dasteht
         E:p,q     die quadratische Gleichung x² + p·x + q = 0 (durch den Leitkoeffizienten geteilt, alles auf
                   einer Seite) — «x² − 2x = x + 4», «x² = 3x + 4» und «Nullstellen von (x + 1)(x − 4)» sind dieselbe
         L:m,b     die Gerade m·x + b              P:…|…  ein Paar zweier Geraden (sortiert)
         D:form,p  eine Definitionsmenge           T:…    eine Wertetabelle      A:s1,s2  Quadrat wächst von s1 auf s2
       Jede feste quadratische Funktion sperrt auch ihre Nullstellengleichung (E). Geprüft wird das NICHT gegen
       diese Liste, sondern gegen eine zweite, unabhängig geführte Aufstellung aller gestellten Aufgaben und
       gegen die Texte von Seite, Clips und Gesamttest: scripts/lp/funktionen-grundlagen/pruef-eigen.mjs
       (20 000 Würfe je Typ). Neue feste Aufgabe → hier UND dort eintragen. */
    var FEST_Q = [   // [a, b, c]
      // Clips
      [1, 0, -5], [1, 3, 0], [1, 0, 0], [0.5, 0, -1], [-1, 2, 2], [1, -2, -3], [0.5, -1, -4], [-1, 4, 0], [1, -2, -8], [1, 0, -4],
      [1, -4, 3],                                   // Rechnerclip g3-1-ti30x-wertetabelle (und Aufgabe 4b)
      // Simulationen
      [0.5, 0, -3], [1, -2, -1], [1, 0, -2], [-0.5, -1, 4],
      // Seite: Vortest, Festhalten, Aufgaben
      [3, -2, 0], [1, -5, 6], [1, 0, -16], [1, -4, 1], [-0.5, 0, 2], [0.5, -2, 0], [1, 0, 3], [1, 0, 1], [-1, 0, 4], [1, -2, -2],
      [1, 0, -9], [1, 1, -6], [1, 0, -7], [1, 3, -10], [1, 0, -3], [1, 0, 2],
      // Gesamttest
      [2, -3, -4], [1, 0, -6], [0.5, 4, 6], [1, -2, 0],
      // Themenseite g3-1: fallender Stein, Beispiel «Gerade und Parabel», Mini-Check x² = x + 6 (übrige oben schon gesperrt)
      [5, 0, 0], [1, 0, -1], [1, -1, -6],
      // Grundformen, die in Lösungswegen ausgeschrieben stehen (pruef-eigen.mjs findet sie in den Texten)
      [1, -1, -2], [1, -3, -4], [1, -1, -4], [1, 2, -3], [1, -2, 1]
    ];
    var FEST_E = [   // [p, q] für x² + p·x + q = 0 — Gleichungen f(x) = c und f(x) = g(x), die nicht schon als f(x) = 0 oben stehen
      [-2, -8],                                     // Clip 4: x² − 2x − 3 = 5; Kontrollfrage x² = 2x + 8
      [-4, 3], [-4, 0], [-4, 4], [-4, 5],           // Kontrollfrage −x² + 4x = 3; Aufgabe 4b: f(x) = 3, −1, −2
      [2, -2], [2, -8], [2, 0], [2, -3], [2, 1], [2, 3],   // Simulation 4, Leistenziele c = 3, 0, 4, 2.5, 4.5, 5.5 (und Aufgabe 5b)
      [0, -4], [-3, 0], [-3, 2], [-1, -2],          // Simulation 5, Leistenziele; Clip 5: x² = x + 2
      [-2, 1],                                      // Aufgabe 5d
      [8, 0], [8, 16], [-3, -4],                    // Gesamttest G5: f(x) = 6, f(x) = −2; G6
      [0, 1]                                        // Themenseite: x² − 4 auf der Höhe −5
    ];
    var FEST_L = [   // [m, b]
      [0.5, -1], [-2, 16], [3, 5], [2, 1], [1, 1], [2, 0], [3, -6], [-4, 60], [6, 10], [1, 2], [0.5, 1], [-1, 4], [2, -2], [-1, 10],
      [2, -1], [-1, 6], [1, 30], [4, 0],                                                    // Clips (2x − 1 auch im Rechnerclip)
      [-0.5, 3], [0, 4], [3, 0], [3, -2],                                                   // Simulationen 2 und 5
      [-0.5, 1], [15, 120], [-3, 1800], [-2, 7], [3, -5], [-1, 7], [-2, 0], [0.1, 15], [0.25, 0], [5, -8], [2, 7],   // Seite
      [4, 20], [1, 4], [25, 50], [-50, 350],                                                // Gesamttest
      [3, -1], [2, -6], [2, -4], [-1, 5], [1, 6], [-3, 5], [-2, 8], [-8, 200], [5, 10], [2, 25]   // Themenseite: Beispiele, Mini-Checks, A1, A4 bis A7
    ];
    var FEST = [
      'P:-4,60|6,10', 'P:-1,4|0.5,1', 'P:-1,10|2,-2', 'P:1,30|4,0',                       // Clips
      'P:-1,7|3,-5', 'P:0.1,15|0.25,0', 'P:2,7|5,-8',                                      // Seite
      'P:-50,350|25,50',                                                                    // Gesamttest G7
      'P:-1,5|2,-4', 'P:-2,8|1,2', 'P:2,25|5,10', 'P:-1,5|2,-1',                           // Themenseite: Beispiel 1, A5, A7, Clip
      'D:wurzel,-2', 'D:bruch,1', 'D:bruch,-2', 'D:wurzel,3',                              // Clips
      'D:bruch,4', 'D:wurzel,-1', 'D:bruchwurzel,5',                                       // Aufgabe 3a
      'D:bruch,3', 'D:wurzelminus,4',                                                      // Gesamttest G4
      'D:bruch,0', 'D:wurzel,0', 'D:bruch,2', 'D:wurzel,-5', 'D:bruchwurzel,0',             // Themenseite: Theorie, Mini-Check, A2
      'T:1,2,2,3|4,5,7,8', 'T:-2,-1,1,2|4,1,1,4',                                          // Clips
      'T:1,2,3,4|2,2,2,2', 'T:0,1,1,4|0,1,-1,2', 'T:-1,0,1,2|3,0,3,12',                    // Aufgabe 1b
      'T:-1,0,2,3|6,2,2,6',                                                                // Gesamttest G2
      'T:0,1,2,3|0,5,20,45', 'T:0,1,2,3|0,1,4,9',                                          // Themenseite
      'A:1,2', 'A:2,3', 'A:1,3'                                                            // Clip 2 und Kontrollfrage 4
    ];
    function nk(n){ var r = Math.round(n * 10000) / 10000; return String(Object.is(r, -0) ? 0 : r); }
    function kL(m, b){ return 'L:' + nk(m) + ',' + nk(b); }
    /* a = 0 ist eine Gerade und trägt den Schlüssel der Geraden. */
    function kQ(a, b, c){ return a === 0 ? kL(b, c) : 'Q:' + nk(a) + ',' + nk(b) + ',' + nk(c); }
    function kE(a, b, c){ return 'E:' + nk(b / a) + ',' + nk(c / a); }
    function kP(m1, b1, m2, b2){ var l = [nk(m1) + ',' + nk(b1), nk(m2) + ',' + nk(b2)].sort(); return 'P:' + l.join('|'); }
    var FESTSATZ = {}; FEST.forEach(function(k){ FESTSATZ[k] = true; });
    FEST_Q.forEach(function(q){ FESTSATZ[kQ(q[0], q[1], q[2])] = true; FESTSATZ[kE(q[0], q[1], q[2])] = true; });
    FEST_E.forEach(function(e){ FESTSATZ[kE(1, e[0], e[1])] = true; });
    FEST_L.forEach(function(l){ FESTSATZ[kL(l[0], l[1])] = true; });
    function marke(A){ return (A.schluessel || []).join('#') + '|' + A.text; }
    function gesperrt(A){ return (A.schluessel || []).some(function(k){ return FESTSATZ[k]; }); }

    var KONTEXTE = [
      { text: 'Ein Handwerker verlangt {b} CHF für die Anfahrt und {m} CHF pro Stunde. Gesucht: die Kosten \\(K\\) in CHF nach \\(t\\) Stunden.',
        f: 'K', v: 't', s: 1, ms: [70, 80, 90, 110], bs: [40, 50, 60] },
      { text: 'Ein Regenfass enthält {b} Liter. Pro Minute fliessen {m} Liter ab. Gesucht: der Inhalt \\(V\\) in Litern nach \\(t\\) Minuten.',
        f: 'V', v: 't', s: -1, ms: [4, 6, 8, 12], bs: [150, 180, 240] },
      { text: 'Auf einem Konto liegen {b} CHF. Jeden Monat kommen {m} CHF dazu. Gesucht: der Kontostand \\(K\\) in CHF nach \\(n\\) Monaten.',
        f: 'K', v: 'n', s: 1, ms: [25, 40, 75], bs: [200, 350, 500] },
      { text: 'Ein Zug ist noch {b} km vom Ziel entfernt und fährt {m} km pro Stunde. Gesucht: die Entfernung \\(s\\) zum Ziel in km nach \\(t\\) Stunden.',
        f: 's', v: 't', s: -1, ms: [80, 90, 120], bs: [240, 300, 360] }
    ];
    var ANGEBOTE = [
      { was: 'Besuch', viele: 'Besuchen', ort: 'Fitnesscenter' },
      { was: 'Stunde', viele: 'Stunden', ort: 'Veloverleih' },
      { was: 'Lektion', viele: 'Lektionen', ort: 'Sprachschule' }
    ];
    var ART_D = { bruch: 'alle x ausser', wurzel: 'alle x ≥', bruchwurzel: 'alle x >', wurzelminus: 'alle x ≤' };

    var TYPEN = {
      /* ── Kapitel 1 ───────────────────────────────────────────── */
      'wert-einsetzen': { felder: ['w'], muster: 'Funktionswert = {w}',
        neu: function(){ var a, b, c, x0, A;
          for (;;){
          do { a = zufall([-2, -1, 1, 1, 2, 0]); b = zufall(bereich(-4, 4)); c = zufall(bereich(-5, 5)); } while (a === 0 && b === 0);
          x0 = zufall([-4, -3, -2, -1, 2, 3, 4]);
          A = { a: a, b: b, c: c, x0: x0, w: a * x0 * x0 + b * x0 + c, schluessel: [kQ(a, b, c)] };
          A.f1 = x0 < 0 && a !== 0 ? -a * x0 * x0 + b * x0 + c : null;                 // −x0² statt (x0)²
          A.f2 = x0 < 0 && b !== 0 ? a * x0 * x0 - b * x0 + c : null;                  // Vorzeichen im x-Teil
          A.f3 = x0 > 0 && a !== 0 && x0 !== 2 ? a * 2 * x0 + b * x0 + c : null;       // 2·x0 statt x0²
          if (A.f2 !== null && A.f1 !== null && gl(A.f1, A.f2)) A.f2 = null;
          if ([A.f1, A.f2, A.f3].some(function(v){ return v !== null && gl(v, A.w + 1); })) continue;   // sonst träfe die Probe «knapp daneben» ein Fehlermuster
          break; }
          A.text = 'Berechne \\(f(' + tz(x0) + ')\\) für \\(f(x) = ' + quad(a, b, c) + '\\).';
          return A; },
        fehler: function(A){ var f = [];
          if (A.f1 !== null) f.push([{ w: String(A.f1) }, 'Klammer']);
          if (A.f2 !== null) f.push([{ w: String(A.f2) }, 'Teil mit']);
          if (A.f3 !== null) f.push([{ w: String(A.f3) }, 'mal sich selbst']);
          f.push([{ w: String(A.w + 1) }, 'Setz']);
          return f; },
        pruefen: function(A, e){
          if (gl(e.w, A.w)) return null;
          if (A.f1 !== null && gl(e.w, A.f1)) return 'Die Klammer fehlt: Quadriert wird die ganze Zahl \\((' + tz(A.x0) + ')\\), samt Vorzeichen.';
          if (A.f2 !== null && gl(e.w, A.f2)) return 'Vorzeichen im Teil mit \\(x\\): Dort steht ' + (A.b < 0 ? 'Minus mal Minus' : 'Plus mal Minus') + '.';
          if (A.f3 !== null && gl(e.w, A.f3)) return '\\(x^2\\) heisst \\(x\\) mal sich selbst, nicht \\(x\\) mal \\(2\\).';
          return 'Setz für jedes \\(x\\) die Zahl \\(' + tz(A.x0) + '\\) ein' + (A.x0 < 0 ? ' — in Klammern' : '') + ' und rechne Schritt für Schritt: erst die Potenz, dann die Produkte, dann die Summe.'; },
        loesung: function(A){ var s = [];
          if (A.a !== 0) s.push((A.a === 1 ? '' : A.a === -1 ? '-' : tz(A.a) + ' \\cdot ') + kl(A.x0) + '^2');
          if (A.b !== 0) s.push((A.b < 0 ? '- ' : s.length ? '+ ' : '') + (Math.abs(A.b) === 1 ? '' : tz(Math.abs(A.b)) + ' \\cdot ') + kl(A.x0));
          if (A.c !== 0) s.push((A.c < 0 ? '- ' : '+ ') + tz(Math.abs(A.c)));
          return 'f(' + tz(A.x0) + ') = ' + s.join(' ') + ' = ' + tz(A.w); } },

      'tabelle-funktion': { felder: ['art', 'x'], muster: 'Die Tabelle beschreibt {art:eine Funktion|keine Funktion};   doppelt belegtes x: {x}',
        wahl: function(ein){ var w = ein.querySelector('select'), i = ein.querySelector('input');
          if (!w || !i) return;
          i.disabled = w.value !== 'keine Funktion';
          if (i.disabled) i.value = ''; },
        eingabe: function(A){ return { art: A.art, x: A.art === 'keine Funktion' ? String(A.x) : '' }; },
        neu: function(){
          var fn = Math.random() < 0.5, pool = bereich(-3, 6), xs = [], ys = [], i, x = null;
          while (xs.length < 4){ i = Math.floor(Math.random() * pool.length); xs.push(pool.splice(i, 1)[0]); }
          xs.sort(function(a, b){ return a - b; });
          for (i = 0; i < 4; i++) ys.push(zufall(bereich(-5, 9)));
          var gleichY = false;
          if (!fn){
            i = zufall([0, 1, 2]); xs[i + 1] = xs[i]; x = xs[i];
            if (ys[i + 1] === ys[i]) ys[i + 1] = ys[i] + zufall([1, 2, 3]);
          } else if (Math.random() < 0.65){
            i = zufall([0, 1, 2]); var j = i + 1 + Math.floor(Math.random() * (3 - i)); ys[j] = ys[i];
          }
          for (i = 0; i < 4; i++) for (var k = i + 1; k < 4; k++) if (ys[i] === ys[k] && xs[i] !== xs[k]) gleichY = true;
          return { xs: xs, ys: ys, art: fn ? 'eine Funktion' : 'keine Funktion', x: x, gleichY: gleichY,
            schluessel: ['T:' + xs.join(',') + '|' + ys.join(',')],
            text: 'Beschreibt die Tabelle eine Funktion \\(x \\mapsto y\\)? \\[\\begin{array}{c|cccc} x & ' + xs.map(tz).join(' & ')
              + ' \\\\ \\hline y & ' + ys.map(tz).join(' & ') + ' \\end{array}\\]' }; },
        fehler: function(A){
          if (A.art === 'eine Funktion') return [[{ art: 'keine Funktion', x: String(A.xs[0]) }, 'zweimal']];
          var anderes = A.xs.filter(function(v){ return v !== A.x; })[0];
          return [[{ art: 'eine Funktion', x: '' }, 'zweimal'], [{ art: 'keine Funktion', x: String(anderes) }, 'zweimal']]; },
        pruefen: function(A, e){
          if (e.art !== A.art){
            if (A.art === 'eine Funktion') return (A.gleichY ? 'Gleiche \\(y\\)-Werte sind erlaubt. ' : '') + 'Entscheidend ist die Zeile der \\(x\\): Steht dort eine Zahl zweimal?';
            return 'Schau die Zeile der \\(x\\) genau an: Steht dort eine Zahl zweimal — mit verschiedenen \\(y\\)?'; }
          if (A.art === 'eine Funktion' || gl(e.x, A.x)) return null;
          return 'Gesucht ist das \\(x\\), das in der oberen Zeile zweimal steht.'; },
        loesung: function(A){
          if (A.art === 'eine Funktion') return '\\text{Funktion: Jedes } x \\text{ kommt nur einmal vor.}';
          var i = A.xs.indexOf(A.x);
          return '\\text{keine Funktion: zu } x = ' + tz(A.x) + ' \\text{ gehören } ' + tz(A.ys[i]) + ' \\text{ und } ' + tz(A.ys[i + 1]); } },

      'graf-wert': { felder: ['w'], muster: 'Funktionswert = {w}', fenster: [-4, 4, -4, 4],
        neu: function(){
          for (;;){
            var a = zufall([1, -1, 0.5, -0.5]), u = zufall([-1, 0, 1]), v = (a > 0 ? -1 : 1) * zufall([1, 2, 3]);
            var f = function(x){ return a * (x - u) * (x - u) + v; }, kand = [], x;
            for (x = -4; x <= 4; x++){ var y = f(x); if (Number.isInteger(y) && Math.abs(y) <= 3 && y !== 0 && y !== x && x !== 0) kand.push(x); }
            if (!kand.length) continue;
            var x0 = zufall(kand), w = f(x0), rueck = [];
            for (x = -4; x <= 4; x++) if (gl(f(x), x0) && x !== w) rueck.push(x);
            return { a: a, u: u, v: v, x0: x0, w: w, rueck: rueck, f: f, schluessel: [kQ(a, -2 * a * u, a * u * u + v)],
              text: 'Lies am Graphen ab: \\(f(' + tz(x0) + ')\\). (Der gesuchte Punkt liegt auf einem Gitterpunkt.)' };
          } },
        bild: function(A, K){ K.kurve(A.f, 'kurve'); },
        fehler: function(A){ var f = [[{ w: String(-A.w) }, 'über oder unter']];
          A.rueck.forEach(function(x){ if (!gl(x, -A.w)) f.push([{ w: String(x) }, 'umgekehrt']); });
          f.push([{ w: String(A.w + 20) }, 'senkrecht']);
          return f; },
        pruefen: function(A, e){
          if (gl(e.w, A.w)) return null;
          if (gl(e.w, -A.w)) return 'Vorzeichen: Liegt der Punkt des Graphen an dieser Stelle über oder unter der \\(x\\)-Achse?';
          if (A.rueck.some(function(x){ return gl(e.w, x); })) return 'Du hast umgekehrt gelesen: Die Zahl in der Klammer ist die Stelle auf der \\(x\\)-Achse, gesucht ist die Höhe des Graphen dort.';
          return 'Geh bei \\(x = ' + tz(A.x0) + '\\) senkrecht bis zum Graphen und lies die Höhe an der \\(y\\)-Achse ab.'; },
        loesung: function(A){ return 'f(' + tz(A.x0) + ') = ' + tz(A.w) + ' \\quad \\text{Punkt } (' + tz(A.x0) + ' \\mid ' + tz(A.w) + ')'; } },

      /* ── Kapitel 2 ───────────────────────────────────────────── */
      'text-term': { felder: ['a', 'b'], muster: 'Term: {a} · Argument + {b}',
        eingabe: function(A){ return { a: String(A.m), b: String(A.b) }; },
        neu: function(){ var Kx = zufall(KONTEXTE), m0 = zufall(Kx.ms), b = zufall(Kx.bs), m = Kx.s * m0;
          return { m: m, b: b, K: Kx, schluessel: [kL(m, b)],
            text: Kx.text.replace('{b}', b).replace('{m}', m0) + ' Schreib den Term in der Form \\(a \\cdot ' + Kx.v + ' + b\\).' }; },
        fehler: function(A){ return [[{ a: String(A.b), b: String(A.m) }, 'Vertauscht'], [{ a: String(-A.m), b: String(A.b) }, 'Vorzeichen'],
                                     [{ a: String(A.m), b: String(A.b + 10) }, 'zu Beginn']]; },
        pruefen: function(A, e){
          if (gl(e.a, A.m) && gl(e.b, A.b)) return null;
          if (gl(e.a, A.b)) return 'Vertauscht: Was <em>pro</em> Schritt dazukommt oder wegfällt, steht vor dem Argument; der Wert zu Beginn steht allein.';
          if (gl(e.a, -A.m)) return 'Vorzeichen: Die Grösse nimmt ' + (A.m < 0 ? 'ab — vor dem Argument steht eine negative Zahl' : 'zu — vor dem Argument steht eine positive Zahl') + '.';
          if (!gl(e.a, A.m)) return 'Vor dem Argument steht die Änderung pro Schritt — such im Text das Wort «pro» oder «jeden».';
          return 'Allein steht der Wert zu Beginn, also für \\(' + A.K.v + ' = 0\\).'; },
        loesung: function(A){ return A.K.f + '(' + A.K.v + ') = ' + tz(A.b) + (A.m < 0 ? ' - ' : ' + ') + tz(Math.abs(A.m)) + A.K.v; } },

      'aenderung': { felder: ['d'], muster: 'Änderung = {d}',
        neu: function(){
          if (Math.random() < 0.4){
            var s1 = zufall([1, 2, 3, 4, 5]), dd = zufall([1, 2, 3]), s2 = s1 + dd;
            return { quadrat: true, s1: s1, s2: s2, d: s2 * s2 - s1 * s1, wert: s2 * s2, falsch: dd * dd, schluessel: ['A:' + s1 + ',' + s2],
              text: 'Die Seite eines Quadrats wächst von \\(s = ' + s1 + '\\) cm auf \\(s = ' + s2 + '\\) cm. Um wie viele cm² wächst die Fläche \\(A(s) = s^2\\)?' };
          }
          for (;;){
            var m = zufall([-4, -3, -2, -1.5, -0.5, 0.5, 1.5, 2, 3, 4]), b = zufall(bereich(-6, 6)), x1 = zufall(bereich(-3, 3)), d = zufall([2, 3, 4, 5]);
            var x2 = x1 + d, ans = m * d, wert = m * x2 + b;
            if (gl(wert, ans) || gl(wert, -ans) || gl(wert, m)) continue;
            return { quadrat: false, m: m, b: b, x1: x1, x2: x2, d: ans, wert: wert, schluessel: [kL(m, b)],
              text: 'Bei \\(f(x) = ' + lin(m, b) + '\\) wächst \\(x\\) von \\(' + tz(x1) + '\\) auf \\(' + tz(x2) + '\\). Um wie viel ändert sich \\(f(x)\\)? (Eine Abnahme als negative Zahl.)' };
          } },
        fehler: function(A){
          if (A.quadrat) return [[{ d: String(A.falsch) }, 'Unterschied der Seiten'], [{ d: String(A.wert) }, 'neue Fläche']];
          return [[{ d: String(A.wert) }, 'Funktionswert'], [{ d: String(-A.d) }, A.m < 0 ? 'nimmt ab' : 'nimmt zu'], [{ d: String(A.m) }, 'einen Schritt']]; },
        pruefen: function(A, e){
          if (gl(e.d, A.d)) return null;
          if (A.quadrat){
            if (gl(e.d, A.falsch)) return 'Das ist das Quadrat vom Unterschied der Seiten. Gefragt ist der Unterschied der beiden Flächen.';
            if (gl(e.d, A.wert)) return 'Das ist die neue Fläche. Gefragt ist, um wie viel sie gewachsen ist.';
            return 'Rechne beide Flächen aus und zieh die alte von der neuen ab.'; }
          if (gl(e.d, A.wert)) return 'Das ist der Funktionswert am Ende. Gefragt ist der Unterschied zum Wert am Anfang.';
          if (gl(e.d, -A.d)) return 'Vorzeichen: Der Wert ' + (A.m < 0 ? 'nimmt ab — die Änderung ist negativ' : 'nimmt zu — die Änderung ist positiv') + '.';
          if (gl(e.d, A.m)) return 'Das ist die Änderung für einen Schritt. \\(x\\) wächst hier um mehr als einen.';
          return 'Rechne \\(f\\) an beiden Stellen aus und zieh den ersten Wert vom zweiten ab.'; },
        loesung: function(A){
          if (A.quadrat) return 'A(' + A.s2 + ') - A(' + A.s1 + ') = ' + A.s2 * A.s2 + ' - ' + A.s1 * A.s1 + ' = ' + A.d;
          return 'f(' + tz(A.x2) + ') - f(' + tz(A.x1) + ') = ' + tz(A.wert) + ' - ' + kl(A.m * A.x1 + A.b) + ' = ' + tz(A.d); } },

      /* ── Kapitel 3 ───────────────────────────────────────────── */
      'def-menge': { felder: ['art', 'zahl'], muster: 'D enthält {art:alle x ausser|alle x ≥|alle x >|alle x ≤}  {zahl}',
        eingabe: function(A){ return { art: A.art, zahl: String(A.p) }; },
        neu: function(){ var form = zufall(['bruch', 'wurzel', 'bruchwurzel', 'wurzelminus']), p = zufall(bereich(-6, 6, [0])), k = zufall([1, 2, 3, 5]);
          var term = form === 'bruch' ? '\\dfrac{' + k + '}{' + xminus(p) + '}'
            : form === 'wurzel' ? '\\sqrt{' + xminus(p) + '}'
            : form === 'bruchwurzel' ? '\\dfrac{' + k + '}{\\sqrt{' + xminus(p) + '}}'
            : '\\sqrt{' + tz(p) + ' - x}';
          return { form: form, p: p, art: ART_D[form], schluessel: ['D:' + form + ',' + p],
            text: 'Grösstmögliche Definitionsmenge von \\(f(x) = ' + term + '\\)?' }; },
        fehler: function(A){
          var falsch = { bruch: ['alle x ≥', 'eine Stelle'], wurzel: ['alle x >', 'gehört dazu'], bruchwurzel: ['alle x ≥', 'im Nenner'], wurzelminus: ['alle x ≥', 'kleiner'] }[A.form];
          return [[{ art: A.art, zahl: String(-A.p) }, 'Vorzeichen'], [{ art: falsch[0], zahl: String(A.p) }, falsch[1]]]; },
        pruefen: function(A, e){
          var artOk = e.art === A.art, zahlOk = gl(e.zahl, A.p);
          if (artOk && zahlOk) return null;
          if (!zahlOk && gl(e.zahl, -A.p)) return 'Vorzeichen: Setz deine Zahl ein — wird der ' + (A.form === 'bruch' ? 'Nenner' : 'Ausdruck unter der Wurzel') + ' damit wirklich null?';
          if (!zahlOk) return 'Die Grenze ist die Stelle, an der der ' + (A.form === 'bruch' ? 'Nenner' : 'Ausdruck unter der Wurzel') + ' null wird.';
          if (A.form === 'bruch') return 'Ein Bruch verbietet nur die eine Stelle, an der der Nenner null ist — links und rechts davon ist alles erlaubt.';
          if (A.form === 'wurzel') return e.art === 'alle x >' ? 'Die Wurzel aus null gibt es: \\(\\sqrt{0} = 0\\). Die Grenze gehört dazu.' : 'Unter der Wurzel darf nichts Negatives stehen. Auf welcher Seite der Grenze ist der Ausdruck positiv? Die Grenze selbst gehört dazu.';
          if (A.form === 'bruchwurzel') return e.art === 'alle x ≥' ? 'Unter der Wurzel wäre null erlaubt — aber die Wurzel steht im Nenner, und der darf nicht null sein.' : 'Wurzel im Nenner: Der Ausdruck darunter muss positiv sein, null reicht nicht.';
          return 'Hier steht \\(x\\) mit Minus unter der Wurzel: Wird \\(x\\) grösser, wird der Ausdruck kleiner.'; },
        loesung: function(A){
          return A.form === 'bruch' ? 'D = \\mathbb{R} \\setminus \\{' + tz(A.p) + '\\}'
            : A.form === 'wurzel' ? 'D = [' + tz(A.p) + ';\\, \\infty['
            : A.form === 'bruchwurzel' ? 'D = \\,]' + tz(A.p) + ';\\, \\infty['
            : 'D = \\,]-\\infty;\\, ' + tz(A.p) + ']'; } },

      'werte-menge': { felder: ['lo', 'hi'], muster: 'W = [ {lo} ; {hi} ]',
        neu: function(){
          for (;;){
            var s = zufall([1, -1]), c = zufall(bereich(-6, 6)), a, b;
            if (Math.random() < 0.6){ a = zufall([-4, -3, -2, -1]); b = zufall([1, 2, 3, 4]); }
            else { a = zufall(bereich(-4, 3)); b = a + zufall([1, 2, 3]); }
            if (b > 4 || Math.abs(a) === Math.abs(b)) continue;
            var fa = s * a * a + c, fb = s * b * b + c, l = [fa, fb];
            if (a <= 0 && b >= 0) l.push(c);
            var lo = Math.min.apply(null, l), hi = Math.max.apply(null, l), innen = a < 0 && b > 0;
            return { s: s, c: c, a: a, b: b, fa: fa, fb: fb, lo: lo, hi: hi, innen: innen, rlo: Math.min(fa, fb), rhi: Math.max(fa, fb),
              schluessel: [kQ(s, 0, c)],
              text: 'Bestimme die Wertemenge von \\(f(x) = ' + quad(s, 0, c) + '\\) auf \\(D = [' + tz(a) + ';\\, ' + tz(b) + ']\\).' };
          } },
        fehler: function(A){ var f = [[{ lo: String(A.hi), hi: String(A.lo) }, 'kleinere Zahl']];
          if (A.innen) f.push([{ lo: String(A.rlo), hi: String(A.rhi) }, 'Rändern']);
          f.push([{ lo: String(A.lo), hi: String(A.hi + 1) }, 'Eine Grenze stimmt']);
          return f; },
        pruefen: function(A, e){
          if (gl(e.lo, A.lo) && gl(e.hi, A.hi)) return null;
          if (gl(e.lo, A.hi) && gl(e.hi, A.lo)) return 'Im Intervall steht die kleinere Zahl zuerst.';
          if (A.innen && gl(e.lo, A.rlo) && gl(e.hi, A.rhi)) return 'Das sind die Werte an den beiden Rändern. Zwischen den Rändern liegt aber \\(x = 0\\) — was ist dort?';
          if (gl(e.lo, A.lo) || gl(e.hi, A.hi)) return 'Eine Grenze stimmt. Für die andere: die Werte an beiden Rändern und, falls \\(0\\) in \\(D\\) liegt, bei \\(x = 0\\) vergleichen.';
          return 'Rechne die Werte an beiden Rändern aus und, falls \\(0\\) in \\(D\\) liegt, bei \\(x = 0\\): Der kleinste und der grösste begrenzen \\(W\\).'; },
        loesung: function(A){ return 'f(' + tz(A.a) + ') = ' + tz(A.fa) + ',\\ f(' + tz(A.b) + ') = ' + tz(A.fb)
          + (A.a <= 0 && A.b >= 0 && A.a !== 0 && A.b !== 0 ? ',\\ f(0) = ' + tz(A.c) : '') + ' \\Rightarrow W = [' + tz(A.lo) + ';\\, ' + tz(A.hi) + ']'; } },

      /* ── Kapitel 4 ───────────────────────────────────────────── */
      'achsenschnitte': { felder: ['x1', 'x2', 'y0'], muster: 'Nullstellen: {x1} und {x2};   f(0) = {y0}',
        eingabe: function(A){ return { x1: String(A.p), x2: String(A.q), y0: String(A.y0) }; },
        neu: function(){ var a, p, q;
          do { a = zufall([1, 1, -1, 2]); p = zufall(bereich(-6, 5, [0])); q = zufall(bereich(-5, 6, [0])); } while (p >= q || p === -q);
          // a·(x − p)(x − q) = a·x² − a(p + q)·x + a·p·q: Schlüssel der Funktion und ihrer Nullstellengleichung
          return { a: a, p: p, q: q, y0: a * p * q, schluessel: [kQ(a, -a * (p + q), a * p * q), kE(1, -(p + q), p * q)],
            text: 'Nullstellen und \\(y\\)-Achsenabschnitt von \\(f(x) = ' + (a === 1 ? '' : a === -1 ? '-' : a) + '(' + xminus(p) + ')(' + xminus(q) + ')\\)?' }; },
        fehler: function(A){ return [[{ x1: String(-A.p), x2: String(-A.q), y0: String(A.y0) }, 'Vorzeichen'],
                                     [{ x1: String(A.p), x2: String(A.q), y0: String(-A.y0) }, 'Nullstellen stimmen'],
                                     [{ x1: String(A.p), x2: String(A.q), y0: '0' }, 'Nullstellen stimmen']]; },
        pruefen: function(A, e){
          var nOk = paar(e.x1, e.x2, A.p, A.q), yOk = gl(e.y0, A.y0);
          if (nOk && yOk) return null;
          if (!nOk){
            if (paar(e.x1, e.x2, -A.p, -A.q)) return 'Vorzeichen: Ein Faktor \\((x - k)\\) wird bei \\(x = k\\) null, ein Faktor \\((x + k)\\) bei \\(x = -k\\).';
            return 'Ein Produkt ist null, wenn ein Faktor null ist: Setz jede Klammer einzeln gleich null.'; }
          return 'Die Nullstellen stimmen. Für \\(f(0)\\): \\(x = 0\\) in beide Klammern einsetzen und ausmultiplizieren — auf die Vorzeichen achten.'; },
        loesung: function(A){ return 'x_1 = ' + tz(A.p) + ',\\ x_2 = ' + tz(A.q) + ';\\quad f(0) = ' + (A.a === 1 ? '' : tz(A.a) + ' \\cdot ') + kl(-A.p) + ' \\cdot ' + kl(-A.q) + ' = ' + tz(A.y0); } },

      'stelle-zu-wert': { felder: ['x'], muster: 'x = {x}',
        neu: function(){
          for (;;){
            var m = zufall([-4, -3, -2, 2, 3, 4, 0.5, -0.5]), x = zufall(Number.isInteger(m) ? bereich(-5, 6, [0]) : [-6, -4, -2, 2, 4, 6]), b = zufall(bereich(-6, 6, [0]));
            var w = m * x + b, f1 = m * w + b, f2 = (w + b) / m;
            if (gl(w, x) || gl(f1, x) || gl(f2, x) || gl(f1, f2) || gl(f1, x + 1) || gl(f2, x + 1)) continue;
            return { m: m, b: b, x: x, w: w, f1: f1, f2: f2, schluessel: [kL(m, b)],
              text: 'An welcher Stelle hat \\(f(x) = ' + lin(m, b) + '\\) den Wert \\(' + tz(w) + '\\)?' };
          } },
        fehler: function(A){ return [[{ x: String(A.f1) }, 'eingesetzt'], [{ x: String(A.f2) }, 'Vorzeichen'], [{ x: String(A.x + 1) }, 'gleich']]; },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          if (gl(e.x, A.f1)) return 'Du hast \\(' + tz(A.w) + '\\) für \\(x\\) eingesetzt. \\(' + tz(A.w) + '\\) ist aber der Funktionswert — gesucht ist das \\(x\\) dazu.';
          if (gl(e.x, A.f2)) return 'Vorzeichen beim Umstellen: Um \\(' + tz(A.b) + '\\) wegzubringen, auf beiden Seiten ' + (A.b > 0 ? 'abziehen' : 'dazuzählen') + '.';
          return 'Setz den Term gleich \\(' + tz(A.w) + '\\) und löse die Gleichung nach \\(x\\) auf.'; },
        loesung: function(A){ return lin(A.m, A.b) + ' = ' + tz(A.w) + ' \\Rightarrow ' + kx(A.m) + ' = ' + tz(A.w - A.b) + ' \\Rightarrow x = ' + tz(A.x); } },

      'anzahl-loesungen': { felder: ['art'], muster: 'Die Gleichung hat {art:keine Lösung|genau eine Lösung|zwei Lösungen}', fenster: [-4, 4, -4, 4],
        eingabe: function(A){ return { art: A.art }; },
        neu: function(){
          for (;;){
            var a = zufall([1, -1, 0.5, -0.5]), u = zufall([-1, 0, 1]), v = zufall([-2, -1, 1, 2]), c = v + zufall([-2, -1, 0, 0, 1, 2]);
            if (Math.abs(c) > 3) continue;
            var q = (c - v) / a;
            return { a: a, u: u, v: v, c: c, f: function(x){ return a * (x - u) * (x - u) + v; },
              art: q > 0 ? 'zwei Lösungen' : q === 0 ? 'genau eine Lösung' : 'keine Lösung', schluessel: [kQ(a, -2 * a * u, a * u * u + v), kE(a, -2 * a * u, a * u * u + v - c)],
              text: 'Der Graph von \\(f\\) ist gezeichnet. Wie viele Lösungen hat die Gleichung \\(f(x) = ' + tz(c) + '\\)?' };
          } },
        bild: function(A, K){ K.kurve(A.f, 'kurve'); },
        fehler: function(A){ return ['keine Lösung', 'genau eine Lösung', 'zwei Lösungen'].filter(function(t){ return t !== A.art; })
          .map(function(t){ return [{ art: t }, 'Waagrechte']; }); },
        pruefen: function(A, e){
          if (e.art === A.art) return null;
          return 'Leg in Gedanken die Waagrechte auf die Höhe \\(' + tz(A.c) + '\\) und zähl ihre gemeinsamen Punkte mit dem Graphen. Vergleich die Höhe mit dem ' + (A.a > 0 ? 'tiefsten' : 'höchsten') + ' Punkt.'; },
        loesung: function(A){ return '\\text{' + A.art + '}'; } },

      /* ── Kapitel 5 ───────────────────────────────────────────── */
      'schnitt-geraden': { felder: ['x', 'y'], muster: 'S( {x} | {y} )',
        eingabe: function(A){ return { x: String(A.xs), y: String(A.ys) }; },
        neu: function(){
          for (;;){
            var m1 = zufall([-3, -2, -1, 1, 2, 3, 0.5, -0.5]), m2 = zufall([-3, -2, -1, 1, 2, 3, 0.5, -0.5]);
            if (m1 === m2) continue;
            var halb = !Number.isInteger(m1) || !Number.isInteger(m2);
            var xs = zufall(halb ? [-4, -2, 2, 4] : bereich(-4, 4, [0])), ys = zufall(bereich(-5, 5, [0]));
            if (xs === ys || xs === -ys) continue;
            var b1 = ys - m1 * xs, b2 = ys - m2 * xs;
            return { m1: m1, b1: b1, m2: m2, b2: b2, xs: xs, ys: ys, schluessel: [kP(m1, b1, m2, b2), kL(m1, b1), kL(m2, b2)],   // auch jede feste Gerade für sich
              text: 'Berechne den Schnittpunkt von \\(f(x) = ' + lin(m1, b1) + '\\) und \\(g(x) = ' + lin(m2, b2) + '\\).' };
          } },
        fehler: function(A){ return [[{ x: String(A.ys), y: String(A.xs) }, 'Vertauscht'], [{ x: String(A.xs), y: String(A.ys + 1) }, 'stimmt'],
                                     [{ x: String(-A.xs), y: String(A.ys) }, 'Vorzeichen']]; },
        pruefen: function(A, e){
          if (gl(e.x, A.xs) && gl(e.y, A.ys)) return null;
          if (gl(e.x, A.ys) && gl(e.y, A.xs)) return 'Vertauscht: Zuerst steht die Stelle \\(x\\), dann der Wert \\(y\\).';
          if (gl(e.x, A.xs)) return '\\(x_S\\) stimmt. Setz es in eine der beiden Funktionen ein — und zur Probe in die andere.';
          if (gl(e.x, -A.xs)) return 'Vorzeichen beim Auflösen: alle \\(x\\) auf eine Seite, alle Zahlen auf die andere — und auf beiden Seiten dasselbe tun.';
          return 'Setz die beiden Terme gleich und löse nach \\(x\\) auf.'; },
        loesung: function(A){ return lin(A.m1, A.b1) + ' = ' + lin(A.m2, A.b2) + ' \\Rightarrow x_S = ' + tz(A.xs) + ',\\quad y_S = ' + tz(A.ys) + ' \\Rightarrow S(' + tz(A.xs) + ' \\mid ' + tz(A.ys) + ')'; } },

      'schnitt-parabel': { felder: ['x1', 'x2', 'y'], muster: 'x₁ = {x1}   x₂ = {x2}   y beim grösseren x: {y}',
        eingabe: function(A){ return { x1: String(A.r1), x2: String(A.r2), y: String(A.y) }; },
        neu: function(){ var r1, r2;
          do { r1 = zufall(bereich(-7, 6, [0])); r2 = zufall(bereich(-6, 7, [0])); } while (r1 >= r2 || r1 === -r2 || r2 - r1 > 9);
          var m = r1 + r2, q = -r1 * r2;
          // x² = m·x + q  ⇔  x² − m·x − q = 0
          return { r1: r1, r2: r2, m: m, q: q, y: r2 * r2, schluessel: [kE(1, -m, -q)],
            text: 'An welchen Stellen schneiden sich \\(f(x) = x^2\\) und \\(g(x) = ' + lin(m, q) + '\\)? Gib auch den \\(y\\)-Wert des Schnittpunkts mit dem grösseren \\(x\\) an.' }; },
        fehler: function(A){ return [[{ x1: String(-A.r1), x2: String(-A.r2), y: String(A.y) }, 'Probe'],
                                     [{ x1: String(A.r1), x2: String(A.r2), y: String(A.r1 * A.r1) }, 'kleineren'],
                                     [{ x1: String(A.r1), x2: String(A.r2), y: String(A.y + 1) }, 'Schnittstellen stimmen']]; },
        pruefen: function(A, e){
          var nOk = paar(e.x1, e.x2, A.r1, A.r2);
          if (nOk && gl(e.y, A.y)) return null;
          if (!nOk){
            if (paar(e.x1, e.x2, -A.r1, -A.r2)) return 'Mach die Probe: Setz deine \\(x\\) in beide Terme ein — kommt beide Male dasselbe heraus? Achte auf die Vorzeichen beim Lösen.';
            return 'Gleichsetzen, alles auf eine Seite bringen und die quadratische Gleichung lösen.'; }
          if (gl(e.y, A.r1 * A.r1)) return 'Das ist der \\(y\\)-Wert beim kleineren \\(x\\). Gefragt ist der beim grösseren.';
          return 'Die Schnittstellen stimmen. Für \\(y\\): das grössere \\(x\\) in \\(f\\) oder \\(g\\) einsetzen.'; },
        loesung: function(A){ return quad(1, -A.m, -A.q) + ' = 0 \\Rightarrow x_1 = ' + tz(A.r1) + ',\\ x_2 = ' + tz(A.r2) + ';\\quad S_2(' + tz(A.r2) + ' \\mid ' + tz(A.y) + ')'; } },

      'tarif': { felder: ['x', 'k'], muster: 'gleich teuer bei {x} ;   Kosten dort: {k} CHF',
        eingabe: function(A){ return { x: String(A.xs), k: String(A.k) }; },
        neu: function(){ var O = zufall(ANGEBOTE), pA = zufall([2, 3, 4, 5]), dp = zufall([2, 3, 4, 5]), pB = pA + dp, xs = zufall([4, 5, 6, 8, 10, 12]),
            gB = zufall([0, 0, 10, 20]), gA = gB + dp * xs, k = gA + pA * xs;
          return { pA: pA, pB: pB, gA: gA, gB: gB, xs: xs, k: k, O: O, diff: gA - gB, schluessel: [kP(pA, gA, pB, gB)],
            text: O.ort + ': Angebot A verlangt ' + gA + ' CHF Grundgebühr und ' + pA + ' CHF pro ' + O.was + '. Angebot B verlangt '
              + (gB ? gB + ' CHF Grundgebühr und ' : 'keine Grundgebühr, dafür ') + pB + ' CHF pro ' + O.was
              + '. Bei wie vielen ' + O.viele + ' kosten beide gleich viel — und wie viel?' }; },
        fehler: function(A){ return [[{ x: String(A.xs), k: String(A.k + 1) }, 'Anzahl stimmt'], [{ x: String(A.diff), k: String(A.k) }, 'Unterschied der Grundgebühren'],
                                     [{ x: String(A.xs + 1), k: String(A.k) }, 'gleich']]; },
        pruefen: function(A, e){
          if (gl(e.x, A.xs) && gl(e.k, A.k)) return null;
          if (gl(e.x, A.xs)) return 'Die Anzahl stimmt. Setz sie in einen der beiden Terme ein — beide müssen dasselbe geben.';
          if (gl(e.x, A.diff)) return 'Das ist der Unterschied der Grundgebühren. Wie viel holt B davon pro ' + A.O.was + ' auf?';
          return 'Stell für beide Angebote einen Term auf, setz die Terme gleich und löse nach der Anzahl auf.'; },
        loesung: function(A){ return tz(A.gA) + ' + ' + tz(A.pA) + 'n = ' + (A.gB ? tz(A.gB) + ' + ' : '') + tz(A.pB) + 'n \\Rightarrow n = ' + tz(A.xs) + ',\\quad \\text{Kosten } ' + tz(A.k) + ' \\text{ CHF}'; } }
    };

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false;
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie'), bild = box.querySelector('.ue-bild');
      function neu(){
        // Trifft der Wurf eine Aufgabe, nach der das Leitprogramm an fester Stelle fragt, wird
        // neu gewürfelt (FESTSATZ oben). 200 Versuche reichen weit; danach gilt der letzte Wurf.
        // Dasselbe gilt, wenn der Wurf die Aufgabe von eben wiederholt.
        var vorher = A ? marke(A) : null;
        A = T.neu();
        for (var v = 0; v < 200 && (gesperrt(A) || marke(A) === vorher); v++) A = T.neu();
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="decimal" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">';
            return '<select aria-label="' + f + '" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        if (T.wahl){ ein.querySelectorAll('select').forEach(function(w){ w.addEventListener('change', function(){ T.wahl(ein); }); }); T.wahl(ein); }
        if (bild && T.bild){
          while (bild.firstChild) bild.removeChild(bild.firstChild);
          var fe = T.fenster;
          bild.setAttribute('viewBox', '0 0 170 170');
          T.bild(A, Achsen(bild, { w: 170, h: 170, x0: fe[0] - 0.4, x1: fe[1] + 0.4, y0: fe[2] - 0.4, y1: fe[3] + 0.4, r: 3.5, pfeil: 6, xm: [-4, -2, 2, 4], ym: [-4, -2, 2, 4] }));
        }
        setzen(auf);
      }
      function pruefen(){
        if (geloest) return;   // nach ✓ zählt erst die nächste Aufgabe
        var e = {}, leer = false, kaputt = false, komma = false;
        ein.querySelectorAll('select').forEach(function(w){ e[w.dataset.f] = w.value; if (!w.value) leer = true; });
        ein.querySelectorAll('input').forEach(function(i){ if (i.disabled){ e[i.dataset.f] = NaN; i.classList.remove('falsch'); return; }
          var r = lesen(i.value); e[i.dataset.f] = r.wert;
          if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; if (r.komma) komma = true;
          i.classList.toggle('falsch', !r.leer && isNaN(r.wert)); });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = ein.querySelector('select') ? 'Wähle aus und fülle alle offenen Felder aus.' : 'Fülle alle Felder aus.'; return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>-3</code>, <code>0.5</code> oder <code>1/2</code>.'; return; }
        versuche++;
        var f = T.pruefen(A, e);
        if (f === null){
          serie = versuche === 1 ? serie + 1 : 0; geloest = true;
          rueck.className = 'ue-rueck richtig';
          rueck.innerHTML = '✓ Richtig' + (komma ? ' (In diesem Lehrmittel steht der Dezimalpunkt: <code>1.5</code>.)' : '') + ' <button type="button" class="ue-weiter">Nächste</button>';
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

  /* ---------- Minigrafen ----------
     <svg class="mini" data-fenster="x0,x1,y0,y1" data-punkte="x,y;…" data-titel data-xname data-yname data-xm="2,4" data-ym="5,10">
       data-q="a,b,c[;a,b,c…]"   Graph von a·x² + b·x + c (a = 0: Gerade), mit data-von/data-bis nur ein Stück
       data-kreis="mx,my,r"      Kreis            data-quer="s,k"   liegende Parabel x = s·y² + k
       data-stueck="x,y x,y …"   Streckenzug (stückweise linearer Graph) */
  document.querySelectorAll('svg.mini:not(.ue-bild)').forEach(function(svg){
    var D = svg.dataset, fe = (D.fenster || '-5,5,-5,5').split(',').map(Number);
    var w = 150, h = 150 * (fe[3] - fe[2]) / (fe[1] - fe[0]);
    svg.setAttribute('viewBox', '0 0 150 ' + h.toFixed(1)); svg.setAttribute('role', 'img');
    // Ohne data-xm/data-ym: Marken an jeder zweiten Einheit (HOWTO §15: beschriftete Stellen an den abzulesenden Werten).
    function gerade(a, b){ var l = []; for (var t = Math.ceil(a / 2) * 2; t <= b - 0.5; t += 2) if (t !== 0 && t >= a + 0.5) l.push(t); return l; }
    var K = Achsen(svg, { w: w, h: h, x0: fe[0], x1: fe[1], y0: fe[2], y1: fe[3], r: 3, pfeil: 6,
      xm: D.xm ? D.xm.split(',').map(Number) : gerade(fe[0], fe[1]), ym: D.ym ? D.ym.split(',').map(Number) : gerade(fe[2], fe[3]),
      xname: D.xname, yname: D.yname });
    var von = D.von == null ? null : +D.von, bis = D.bis == null ? null : +D.bis;
    if (D.q) D.q.split(';').forEach(function(s, i){ var q = s.split(',').map(Number);
      K.kurve(function(x){ return q[0] * x * x + q[1] * x + q[2]; }, 'kurve' + (i ? ' g2' : ''), von, bis); });
    if (D.kreis){ var c = D.kreis.split(',').map(Number);
      [1, -1].forEach(function(v){ K.kurve(function(x){ return c[1] + v * Math.sqrt(Math.max(0, c[2] * c[2] - (x - c[0]) * (x - c[0]))); }, 'kurve', c[0] - c[2], c[0] + c[2]); }); }
    if (D.quer){ var p = D.quer.split(',').map(Number);
      [1, -1].forEach(function(v){ K.kurve(function(x){ return v * Math.sqrt(Math.max(0, (x - p[1]) / p[0])); }, 'kurve', p[1], fe[1]); }); }
    if (D.stueck){ var d = D.stueck.trim().split(/\s+/).map(function(s, i){ var q = s.split(',').map(Number); return (i ? 'L' : 'M') + K.X(q[0]).toFixed(1) + ' ' + K.Y(q[1]).toFixed(1); }).join(' ');
      el(svg, 'path', { d: d, 'class': 'stueck' }); }
    if (D.punkte) D.punkte.split(';').forEach(function(s){ var q = s.split(',').map(Number); K.punkt(q[0], q[1], 'p-pkt'); });
    if (D.titel) el(svg, 'text', { x: 6, y: 14, 'class': 'mini-titel' }, D.titel);
    if (!svg.getAttribute('aria-label')) svg.setAttribute('aria-label', 'Koordinatensystem' + (D.titel ? ' ' + D.titel : '') + ' zur Aufgabe');
  });
})();
</script>
