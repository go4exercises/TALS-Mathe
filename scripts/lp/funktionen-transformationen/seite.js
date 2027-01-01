<script>
/* Leitprogramm Elementare Funktionen und Transformationen — Simulationen mit Aufgabenleiste,
   Übungen mit Rückmeldung, Minigrafen. Notation wie auf Themenseite SP 3.1:
   y = a · f(x − u) + v, Definitionsmenge D, Wertemenge W, Schnittpunkt S(x | y), 𝕃.
   Achsen, Leiste und Übungsgerüst wie im Leitprogramm Funktionen: Grundlagen
   (scripts/lp/funktionen-grundlagen/seite.js).
   Eine Farbe, eine Bedeutung (HOWTO-leitprogramme §15, gleich wie in den Clips):
   blau = die Kurve f und ihr Faktor a · orange = Verschiebung u, Stellen auf der x-Achse ·
   grün = Verschiebung v, Werte, Lösungsbereich und Extremwert · rot = Gegenbeispiel ·
   Tinte = Grundkurve (gestrichelt), zweite Funktion g, Asymptoten, gegebene Punkte.
   Zahlen mit Dezimalpunkt und echtem Minus. */
(function(){
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  /* Runden vom Betrag aus: Math.round rundet negative Hälften zur Null hin (−0.9375 → −0.937 statt −0.938). */
  function runde(n, st){ var p = Math.pow(10, st), r = Math.round(Math.abs(n) * p) / p; return n < 0 && r !== 0 ? -r : r; }
  function z(n){ var r = runde(n, 2); return (r < 0 ? '−' : '') + String(Math.abs(r)); }
  function z3(n){ var r = runde(n, 3); return (r < 0 ? '−' : '') + String(Math.abs(r)); }
  function el(eltern, name, attr, text){
    var e = document.createElementNS(NS, name);
    for (var k in attr) e.setAttribute(k, attr[k]);
    if (text != null) e.textContent = text;
    eltern.appendChild(e); return e;
  }
  function sp(cls, s){ return '<span class="' + cls + '">' + s + '</span>'; }
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  var gl = function(a, b){ return Math.abs(a - b) < 1e-9; };

  /* ---------- Die Grundfunktionen und ihre Transformation ----------
     y = a · f(x − u) + v; mit sp = true wird in der GANZEN Gleichung x durch −x ersetzt, also die
     eingestellte Kurve an der y-Achse gespiegelt: y = a · f(−x − u) + v (Ankerpunkt und Asymptote bei −u). */
  var GRUND = {
    lin:    { f: function(x){ return x; }, name: 'x', tex: 'x' },
    quad:   { f: function(x){ return x * x; }, name: 'x²', tex: 'x^2' },
    kub:    { f: function(x){ return x * x * x; }, name: 'x³', tex: 'x^3' },
    wurzel: { f: function(x){ return x >= 0 ? Math.sqrt(x) : NaN; }, name: '√x', tex: '\\sqrt{x}' },
    hyp:    { f: function(x){ return x === 0 ? NaN : 1 / x; }, name: '1/x', tex: '\\dfrac{1}{x}' },
    exp:    { f: function(x){ return Math.pow(2, x); }, name: '2ˣ', tex: '2^x' },
    log:    { f: function(x){ return x > 0 ? Math.log(x) / Math.LN2 : NaN; }, name: 'log₂ x', tex: '\\log_2 x' },
    sin:    { f: function(x){ return Math.sin(x); }, name: 'sin x', tex: '\\sin x' }
  };
  function rund(y){ var r = Math.round(y * 1e9) / 1e9; return Object.is(r, -0) ? 0 : r; }
  function trafo(typ, a, u, v, spg){
    var f = GRUND[typ].f;
    return function(x){ return rund(a * f(spg ? -x - u : x - u) + v); };
  }

  /* ---------- Koordinatensystem ----------
     Wie im Leitprogramm Funktionen: Grundlagen; die Kurve bricht an Lücken und Polen ab
     (Wurzel links vom Startpunkt, Hyperbel an der Polstelle) und setzt danach neu an. */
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
    // Eine Skalenzahl verschwindet, solange eine Beschriftung auf ihr liegt
    function frei(e){
      var b = e.getBBox();
      g.querySelectorAll('.skala').forEach(function(s){
        var c = s.getBBox();
        if (Math.min(b.x + b.width, c.x + c.width) - Math.max(b.x, c.x) > 0 && Math.min(b.y + b.height, c.y + c.height) - Math.max(b.y, c.y) > 3) s.style.display = 'none';
      });
    }
    return {
      X: X, Y: Y, o: o,
      leeren: function(){
        while (ebene.firstChild) ebene.removeChild(ebene.firstChild);
        g.querySelectorAll('.skala').forEach(function(s){ s.style.display = ''; });
      },
      kurve: function(f, cls, a, b){
        var d = '', A = a == null ? x0 : Math.max(a, x0), B = b == null ? x1 : Math.min(b, x1), sp_ = y1 - y0, offen = false, vor = null;
        if (B <= A) return null;
        for (var k = 0; k <= 400; k++){
          var x = A + (B - A) * k / 400, y = f(x);
          if (!isFinite(y) || y > y1 + sp_ || y < y0 - sp_){ offen = false; vor = null; continue; }
          if (vor !== null && Math.abs(y - vor) > sp_) offen = false;
          d += (offen ? ' L' : ' M') + X(x).toFixed(1) + ' ' + Y(y).toFixed(1);
          offen = true; vor = y;
        }
        return el(ebene, 'path', { d: d.trim() || 'M0 0', 'class': cls, 'clip-path': 'url(#' + id + ')' });
      },
      strecke: function(xa, ya, xb, yb, cls){
        return el(ebene, 'line', { x1: X(xa), y1: Y(ya), x2: X(xb), y2: Y(yb), 'class': cls, 'clip-path': 'url(#' + id + ')' });
      },
      flaeche: function(xa, ya, xb, yb, cls){
        return el(ebene, 'rect', { x: X(Math.min(xa, xb)), y: Y(Math.max(ya, yb)), width: Math.abs(X(xb) - X(xa)), height: Math.abs(Y(yb) - Y(ya)), 'class': cls, 'clip-path': 'url(#' + id + ')' });
      },
      text: function(x, y, s, cls, anker){
        if (x < x0 || x > x1 || y < y0 || y > y1) return;
        frei(el(ebene, 'text', { x: X(x), y: Y(y), 'text-anchor': anker || 'middle', 'class': 'p-text ' + cls }, s));
      },
      punkt: function(x, y, cls, text, dx, dy, anker){
        if (!isFinite(y) || x < x0 || x > x1 || y < y0 || y > y1) return;
        el(ebene, 'circle', { cx: X(x), cy: Y(y), r: o.r || 4.5, 'class': cls });
        if (text){
          var ty = Y(y) + (dy == null ? -8 : dy);
          if (ty < 11) ty = Y(y) + 16; else if (ty > H - 3) ty = Y(y) - 8;      // ragte sonst oben oder unten aus dem Bild
          frei(el(ebene, 'text', { x: X(x) + (dx == null ? 8 : dx), y: ty, 'text-anchor': anker || 'start', 'class': 'p-text ' + cls }, text));
        }
      }
    };
  }
  /* Zeichnet y = a·f(x − u) + v in das Koordinatensystem K — Wurzel und Logarithmus nur dort,
     wo es sie gibt, die Hyperbel in zwei Ästen. */
  function zeichneTrafo(K, typ, a, u, v, spg, cls){
    var f = trafo(typ, a, u, v, spg), e = 1e-6;
    var p = spg ? -u : u;            // Startstelle bzw. Polstelle
    if (typ === 'wurzel'){ if (spg) K.kurve(f, cls, null, p); else K.kurve(f, cls, p, null); }
    else if (typ === 'log'){ if (spg) K.kurve(f, cls, null, p - e); else K.kurve(f, cls, p + e, null); }
    else if (typ === 'hyp'){ K.kurve(f, cls, null, p - e); K.kurve(f, cls, p + e, null); }
    else K.kurve(f, cls);
    return f;
  }
  var FENSTER = { w: 300, h: 300, x0: -7.5, x1: 7.5, y0: -7.5, y1: 7.5, xm: [-5, 5], ym: [-5, 5] };

  function regler(fig, weiter){
    var r = {};
    fig.querySelectorAll('input[type=range]').forEach(function(inp){ r[inp.dataset.p] = inp; inp.addEventListener('input', weiter); });
    return r;
  }
  /* Regler mit eigener Anzeige (Kurvenname statt Nummer) beschriftet anzeige(); werte() lässt sie in Ruhe. */
  function werte(r){ var w = {}; for (var k in r){ w[k] = +r[k].value; if (!r[k].dataset.eigen) r[k].parentNode.querySelector('.sl-val').textContent = z(w[k]); } return w; }
  function rolle(fig, n){ return fig.querySelector('[data-rolle="' + n + '"]'); }
  function anzeige(r, k, s){ r[k].dataset.eigen = '1'; r[k].parentNode.querySelector('.sl-val').textContent = s; }

  /* ---------- Aufgabenleiste in der Simulation ----------
     Eine Aufgabe nach der anderen; ✓ sobald der Zustand stimmt. «überspringen» geht
     immer. Gelöst und übersprungen werden getrennt gezählt; am Ende führt «zu den offenen»
     zurück. Beim Wechsel der Aufgabe stehen alle Regler und Schalter wieder auf ihrem
     Startwert (HOWTO-leitprogramme §15: Der Endzustand einer Aufgabe darf die nächste nicht
     schon lösen). `aufl` ist die Auflösung einer Frage — sie erscheint erst nach dem ✓. */
  function Leiste(fig, aufgaben, sim){
    var box = fig.querySelector('.leiste'); if (!box) return function(){};
    var n = aufgaben.length, i = 0, erledigt = {}, gezeigt = false;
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
      box.classList.remove('fertig'); bv.hidden = true; gezeigt = false;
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
      if (erledigt[i] && aufgaben[i].aufl && !gezeigt){
        gezeigt = true;
        tx.innerHTML = aufgaben[i].text + ' <span class="ls-aufl">' + aufgaben[i].aufl + '</span>'; setzen(tx);
      }
    }
    function gehe(j){
      i = j;
      fig.querySelectorAll('input[type=range]').forEach(function(inp){ inp.value = inp.defaultValue; });
      fig.querySelectorAll('.sim-schalter input').forEach(function(c){ c.checked = c.defaultChecked; });
      if (sim.aufraeumen) sim.aufraeumen();
      zeigen(); if (sim.zeichnen) sim.zeichnen();
    }
    bt.addEventListener('click', function(){
      if (i >= n){ if (anzahl() === n){ erledigt = {}; gehe(0); } else gehe(offen(0)); }
      else gehe(offen(i + 1));
    });
    bv.addEventListener('click', function(){ erledigt = {}; gehe(0); });
    setTimeout(zeigen, 0);
    return pruefen;
  }
  function bewegtMerker(r, bewegt, nach){
    for (var k in r) (function(k){ r[k].addEventListener('input', function(){ bewegt[k] = true; nach(); }); })(k);
  }
  function leeren(o){ for (var k in o) delete o[k]; }
  /* Gleiche Kurve? An vielen Stellen vergleichen, nicht Reglerwerte (HOWTO §15). */
  function gleicheKurve(f, g, a, b){
    for (var k = 0; k <= 40; k++){ var x = a + (b - a) * k / 40 + 0.0137, p = f(x), q = g(x);
      if (isFinite(p) !== isFinite(q)) return false;
      if (isFinite(p) && Math.abs(p - q) > 1e-6) return false; }
    return true;
  }
  function uTerm(u, spg){            // Argument x − u als Text, u orange; gespiegelt: −x − u
    return (spg ? '−x' : 'x') + (u === 0 ? '' : (u > 0 ? ' − ' : ' + ') + sp('tx-orange', z(Math.abs(u))));
  }
  function termHTML(typ, a, u, v, spg){
    var arg = uTerm(u, spg), nackt = u === 0 && !spg, kern;
    var A = a === 1 ? '' : a === -1 ? '−' : sp('tx-blau', z(a)) + ' · ';
    if (typ === 'quad') kern = A + (nackt ? 'x²' : '(' + arg + ')²');
    else if (typ === 'kub') kern = A + (nackt ? 'x³' : '(' + arg + ')³');
    else if (typ === 'wurzel') kern = A + (nackt ? '√x' : '√(' + arg + ')');
    else if (typ === 'hyp') kern = (a < 0 ? '−' : '') + sp('tx-blau', z(Math.abs(a))) + '/' + (nackt ? 'x' : '(' + arg + ')');
    else if (typ === 'exp') kern = A + '2<sup>' + arg + '</sup>';
    else if (typ === 'log') kern = A + 'log₂(' + arg + ')';
    else if (typ === 'sin') kern = A + 'sin(' + arg + ')';
    else kern = A + (nackt ? 'x' : '(' + arg + ')');
    return 'y = ' + kern + (v === 0 ? '' : (v > 0 ? ' + ' : ' − ') + sp('tx-gruen', z(Math.abs(v))));
  }

  /* ---------- Kapitel 1: acht Grundgraphen ----------
     Unterschied zur «Grundfunktionen-Galerie» auf Themenseite 3.1: Dort stehen Graph und
     fertiger Steckbrief nebeneinander. Hier steht kein Steckbrief da — ein Punkt fährt auf
     der gewählten Kurve, und die markanten Punkte, Lücken und Ränder findet man selbst. */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var F1 = { w: 300, h: 300, x0: -5.5, x1: 7.5, y0: -6.5, y1: 6.5, xm: [-5, 5], ym: [-5, 5] };
    var K = Achsen(fig.querySelector('svg'), F1), pruefen = function(){}, bewegt = {};
    var REIHE = ['lin', 'quad', 'kub', 'wurzel', 'hyp', 'exp', 'log', 'sin'];
    var r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    function lage(w){ var typ = REIHE[w.k - 1], y = rund(GRUND[typ].f(w.x)); return { typ: typ, y: y, def: isFinite(y) }; }
    var sim = { zustand: function(){ var w = werte(r), l = lage(w); return { k: w.k, typ: l.typ, x: w.x, y: l.y, def: l.def, bewegt: bewegt }; },
                zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    function zeichnen(){
      var w = werte(r), l = lage(w), G = GRUND[l.typ];
      anzeige(r, 'k', G.name);
      K.leeren();
      zeichneTrafo(K, l.typ, 1, 0, 0, false, 'kurve');
      K.strecke(w.x, F1.y0, w.x, F1.y1, 'stelle');
      var s = sp('tx-blau', 'y = ' + G.name) + ', x = ' + sp('tx-orange', z(w.x)) + ': ';
      if (!l.def) s += sp('tx-rot', 'kein Punkt — hier ist die Funktion nicht definiert');
      else {
        var genau = Math.abs(l.y * 100 - Math.round(l.y * 100)) < 1e-7, aussen = l.y > F1.y1 || l.y < F1.y0;
        K.punkt(w.x, l.y, 'p-y', '(' + z(w.x) + ' | ' + z(l.y) + ')', w.x > 3 ? -9 : 9, l.y < 0 ? 16 : -8, w.x > 3 ? 'end' : 'start');
        s += 'Punkt ' + (genau ? '' : '≈ ') + '(' + sp('tx-orange', z(w.x)) + ' | ' + sp('tx-gruen', z(l.y)) + ')' + (aussen ? ' — ausserhalb des Bildes' : '');
      }
      rolle(fig, 'formel').innerHTML = s;
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Wähl mehrere Grundkurven und fahr mit der Stelle \\(x\\) über jede hinweg.', ok: function(s){ return s.bewegt.k && s.bewegt.x; } },
      { text: 'Eine der acht Grundkurven läuft durch \\((-4 \\mid -0.25)\\). Wähl sie und fahr den Punkt dorthin.', ok: function(s){ return s.def && s.x === -4 && gl(s.y, -0.25); },
        aufl: 'Es ist \\(y = \\dfrac{1}{x}\\): \\(1\\) geteilt durch \\(-4\\) gibt \\(-0.25\\).' },
      { text: 'Such eine Kurve, die an der Stelle \\(-1\\) <b>keinen</b> Punkt hat, und stell diese Stelle ein.', ok: function(s){ return s.x === -1 && !s.def; } },
      { text: 'Exponentialkurve \\(y = 2^x\\): Fahr zu dem Punkt mit dem Wert \\(4\\).', ok: function(s){ return s.typ === 'exp' && s.x === 2; } },
      { text: 'Noch eine zweite Grundkurve läuft durch \\((2 \\mid 4)\\). Such sie und fahr den Punkt dorthin.', ok: function(s){ return s.typ !== 'exp' && s.x === 2 && gl(s.y, 4); },
        aufl: 'Es ist \\(y = x^2\\). In \\((2 \\mid 4)\\) treffen sich die beiden Kurven; links davon verlaufen sie ganz verschieden.' },
      { text: 'Welche Kurve hat genau bei \\(0\\) eine Lücke, links und rechts davon aber Punkte? Wähl sie und stell \\(x = 0\\) ein.', ok: function(s){ return s.typ === 'hyp' && s.x === 0; } },
      { text: 'Such die Kurve, die an der Stelle \\(-2\\) den Wert \\(0.25\\) hat.', ok: function(s){ return s.x === -2 && s.def && gl(s.y, 0.25); },
        aufl: 'Es ist \\(y = 2^x\\): \\(2^{-2} = \\dfrac{1}{2^2} = 0.25\\).' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Verschieben ----------
     Unterschied zum «Transformations-Labor» auf Themenseite 3.1: Dort wirken a, u und v
     gleichzeitig und ohne Auftrag. Hier gibt es nur u und v, die Asymptoten und der
     Ankerpunkt wandern sichtbar mit, und jede Aufgabe nennt ein Ziel. */
  var ANKER = { wurzel: [0, 0], hyp: [1, 1], exp: [0, 1], kub: [0, 0], quad: [0, 0], log: [1, 0] };
  function asymptoten(K, typ, u, v){
    var o = K.o;
    if (typ === 'hyp' || typ === 'log') K.strecke(u, o.y0, u, o.y1, 'asym');
    if (typ === 'hyp' || typ === 'exp') K.strecke(o.x0, v, o.x1, v, 'asym');
  }
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var K = Achsen(fig.querySelector('svg'), FENSTER), pruefen = function(){}, bewegt = {}, ziel = null;
    var REIHE = ['quad', 'wurzel', 'hyp', 'exp', 'kub'];      // die Parabel zuerst: An ihr ist die Regel aus der Scheitelform bekannt
    var r = regler(fig, zeichnen);
    r.k.max = REIHE.length;
    // Drei Regler in einer Zeile, sobald die Figur breit genug ist (sonst bricht der dritte allein um und wird doppelt so lang)
    fig.querySelectorAll('.sl-grp').forEach(function(g){ g.style.flex = '1 1 170px'; });
    fig.querySelector('.sl-row').style.columnGap = '18px';
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    var sim = { zustand: function(){ var w = werte(r), typ = REIHE[w.k - 1];
                  return { typ: typ, u: w.u, v: w.v, f: trafo(typ, 1, w.u, w.v, false), bewegt: bewegt }; },
                zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); ziel = null; } };
    function zeichnen(){
      var w = werte(r), typ = REIHE[w.k - 1], G = GRUND[typ], an = ANKER[typ];
      anzeige(r, 'k', G.name);
      K.leeren();
      zeichneTrafo(K, typ, 1, 0, 0, false, 'normal hilfslinie');
      if (ziel) zeichneTrafo(K, ziel[0], 1, ziel[1], ziel[2], false, 'zielkurve');
      asymptoten(K, typ, w.u, w.v);
      zeichneTrafo(K, typ, 1, w.u, w.v, false, 'kurve');
      K.punkt(an[0], an[1], 'p-geist hilfslinie');
      var px = an[0] + w.u, py = an[1] + w.v;
      K.punkt(px, py, 'p-pkt', '(' + z(px) + ' | ' + z(py) + ')', px > 3 ? -9 : 9, typ === 'kub' || typ === 'exp' || typ === 'quad' ? 16 : -8, px > 3 ? 'end' : 'start');
      rolle(fig, 'formel').innerHTML = termHTML(typ, 1, w.u, w.v, false);
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an \\(u\\) und \\(v\\) und verfolg den markierten Punkt. Wechsle dann die Grundkurve.', ok: function(s){ return s.bewegt.u && s.bewegt.v && s.bewegt.k; } },
      { text: 'Parabel \\(y = x^2\\): Schieb den Scheitel nach \\((2 \\mid -3)\\) und lies die Gleichung in der Zeile darüber.', ok: function(s){ return s.typ === 'quad' && s.u === 2 && s.v === -3; },
        aufl: 'Das ist die Scheitelform, die du kennst: \\(u\\) ist \\(x_s\\), \\(v\\) ist \\(y_s\\). Dieselbe Regel gilt für jede andere Kurve.' },
      { text: 'Wurzelkurve: Schieb den Startpunkt nach \\((-2 \\mid 3)\\).', ok: function(s){ return s.typ === 'wurzel' && s.u === -2 && s.v === 3; } },
      { text: 'Hyperbel \\(y = \\frac{1}{x}\\): Stell die Asymptoten \\(x = 1\\) und \\(y = -2\\) ein.', ok: function(s){ return s.typ === 'hyp' && s.u === 1 && s.v === -2; } },
      { text: 'Exponentialkurve: Die Asymptote soll \\(y = 3\\) sein, und die Kurve soll durch \\((2 \\mid 4)\\) laufen.', ok: function(s){ return s.typ === 'exp' && s.v === 3 && gl(s.f(2), 4); } },
      { text: 'Kubische Parabel \\(y = x^3\\): Triff die grüne Kurve.', setup: function(){ ziel = ['kub', -1, -2]; },
        ok: function(s){ return s.typ === 'kub' && s.u === -1 && s.v === -2; } },
      { text: 'Wurzelkurve: Sie soll bei \\(x = 5\\) beginnen und durch \\((6 \\mid -1)\\) laufen.', ok: function(s){ return s.typ === 'wurzel' && s.u === 5 && gl(s.f(6), -1); } },
      { text: 'Hyperbel: Verschieb sie so, dass sie an der Stelle \\(-3\\) nicht definiert ist und durch \\((-2 \\mid 4)\\) läuft.', ok: function(s){ return s.typ === 'hyp' && s.u === -3 && gl(s.f(-2), 4); } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Strecken und Spiegeln ----------
     Unterschied zum «Transformations-Labor» auf Themenseite 3.1: Dort gibt es keine
     Spiegelung an der y-Achse und keinen Auftrag. Hier kommt der Schalter «x → −x» dazu (er ersetzt x in der ganzen eingestellten Gleichung),
     und die Aufgaben verlangen, a aus einem zweiten Punkt zu bestimmen. */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var K = Achsen(fig.querySelector('svg'), FENSTER), pruefen = function(){}, bewegt = {}, ziel = null;
    var REIHE = ['quad', 'wurzel', 'hyp', 'exp'], AW = [-3, -2, -1, -0.5, 0.5, 1, 2, 3];
    var schalter = fig.querySelector('.sim-schalter input');
    var r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    schalter.addEventListener('change', function(){ bewegt.sp = true; zeichnen(); });
    function lage(){ var w = werte(r); return { typ: REIHE[w.k - 1], a: AW[w.a], u: w.u, v: w.v, sp: schalter.checked }; }
    var sim = { zustand: function(){ var l = lage(); l.f = trafo(l.typ, l.a, l.u, l.v, l.sp); l.bewegt = bewegt; return l; },
                zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); ziel = null; } };
    function zeichnen(){
      var l = lage(), G = GRUND[l.typ], an = ANKER[l.typ];
      anzeige(r, 'k', G.name); anzeige(r, 'a', z(l.a));
      K.leeren();
      zeichneTrafo(K, l.typ, 1, 0, 0, false, 'normal hilfslinie');
      if (ziel) zeichneTrafo(K, ziel[0], ziel[1], ziel[2], ziel[3], false, 'zielkurve');
      asymptoten(K, l.typ, l.sp ? -l.u : l.u, l.v);
      zeichneTrafo(K, l.typ, l.a, l.u, l.v, l.sp, 'kurve');
      var px = l.sp ? -(an[0] + l.u) : an[0] + l.u, py = l.a * an[1] + l.v;
      K.punkt(px, py, 'p-pkt', '(' + z(px) + ' | ' + z(py) + ')', px > 3 ? -9 : 9, l.a > 0 && l.typ !== 'hyp' ? 16 : -8, px > 3 ? 'end' : 'start');
      rolle(fig, 'formel').innerHTML = termHTML(l.typ, l.a, l.u, l.v, l.sp);
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am Faktor \\(a\\) durch positive und negative Werte und leg den Schalter «an der \\(y\\)-Achse spiegeln» um.', ok: function(s){ return s.bewegt.a && s.bewegt.sp; } },
      { text: 'Wurzelkurve: Lass den Startpunkt im Ursprung und stell \\(a\\) so ein, dass die Kurve durch \\((4 \\mid -4)\\) läuft.', ok: function(s){ return s.typ === 'wurzel' && s.u === 0 && s.v === 0 && !s.sp && gl(s.f(4), -4); } },
      { text: 'Hyperbel: Asymptoten \\(x = -1\\) und \\(y = 1\\), und die Kurve läuft durch \\((0 \\mid -1)\\).', ok: function(s){ return s.typ === 'hyp' && s.u === -1 && s.v === 1 && gl(s.f(0), -1); } },
      { text: 'Exponentialkurve: Spiegle sie an der \\(x\\)-Achse und heb sie dann um \\(4\\) an. Wo liegt jetzt ihre Nullstelle?', ok: function(s){ return s.typ === 'exp' && gleicheKurve(s.f, function(x){ return -Math.pow(2, x) + 4; }, -6, 6); },
        aufl: 'Bei \\(x = 2\\): \\(-2^2 + 4 = 0\\). Mehrere Reglerstellungen geben diese Kurve, etwa auch \\(a = -2\\), \\(u = 1\\) — denn \\(2^{x - 1} = 0.5 \\cdot 2^x\\).' },
      { text: 'Wurzelkurve: Leg den Schalter um. Die Kurve soll bei \\((2 \\mid 0)\\) beginnen, nach links laufen und durch \\((-2 \\mid 2)\\) gehen.', ok: function(s){ return s.typ === 'wurzel' && s.sp && s.u === -2 && s.v === 0 && gl(s.f(-2), 2); },
        aufl: 'Die Gleichung heisst \\(y = \\sqrt{-x + 2}\\): Unter der Wurzel steht null bei \\(x = 2\\).' },
      { text: 'Reihenfolge: Schalter aus, Wurzelkurve, \\(a = 1\\), \\(v = 0\\). Schieb den Startpunkt nach \\((3 \\mid 0)\\) und leg <b>danach</b> den Schalter um. Wo liegt der Startpunkt jetzt?', ok: function(s){ return s.typ === 'wurzel' && s.sp && s.a === 1 && s.u === 3 && s.v === 0; },
        aufl: 'Bei \\((-3 \\mid 0)\\): Gespiegelt wird die schon verschobene Kurve, \\(y = \\sqrt{-x - 3}\\). Wer zuerst spiegelt und dann um \\(3\\) nach rechts schiebt, erhält \\(y = \\sqrt{-(x - 3)}\\) mit dem Startpunkt \\((3 \\mid 0)\\) — eine andere Kurve.' },
      { text: 'Parabel: Triff die grüne Kurve.', setup: function(){ ziel = ['quad', -0.5, 2, 3]; },
        ok: function(s){ return s.typ === 'quad' && gleicheKurve(s.f, trafo('quad', -0.5, 2, 3, false), -6, 6); } },
      { text: 'Exponentialkurve: Sie soll <b>fallen</b>, die \\(x\\)-Achse als Asymptote behalten und durch \\((0 \\mid 1)\\) laufen.', ok: function(s){ return s.typ === 'exp' && gleicheKurve(s.f, function(x){ return Math.pow(2, -x); }, -6, 6); },
        aufl: 'Die Gleichung heisst \\(y = 2^{-x}\\). Auch hier passen mehrere Reglerstellungen: Bei der Exponentialkurve leistet ein Verschieben nach rechts oder links dasselbe wie ein Stauchen oder Strecken, weil \\(2^{x - 1} = 0.5 \\cdot 2^x\\) ist.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4: Ungleichung auf einem Intervall ----------
     Unterschied zum «Ungleichungs-Labor» auf Themenseite 3.1: Dort verschiebt man die
     Parabel und liest die fertige Lösungsmenge ab. Hier steht keine Lösungsmenge da: Man
     wählt selbst ein Intervall und prüft mit dem Testwert in der Mitte, ob f dort über oder
     unter g liegt. Schnittpunkte sind nicht markiert — sie sind zu finden. */
  var PAARE = [
    { name: 'A', ft: 'f(x) = x² − 5', gt: 'g(x) = 1 − x', f: function(x){ return x * x - 5; }, g: function(x){ return 1 - x; },
      fen: { w: 300, h: 300, x0: -5.5, x1: 7.5, y0: -6.5, y1: 12.5, sy: 1, xm: [-5, 5], ym: [5, 10] } },
    { name: 'B', ft: 'f(x) = 2·√x', gt: 'g(x) = x', f: function(x){ return x >= 0 ? 2 * Math.sqrt(x) : NaN; }, g: function(x){ return x; }, ab: 0,
      fen: { w: 300, h: 300, x0: -5.5, x1: 7.5, y0: -4.5, y1: 8.5, xm: [-5, 5], ym: [5] } },
    { name: 'C', ft: 'f(x) = x³', gt: 'g(x) = 6 − x', f: function(x){ return x * x * x; }, g: function(x){ return 6 - x; },
      fen: { w: 300, h: 300, x0: -5.5, x1: 7.5, y0: -6.5, y1: 12.5, xm: [-5, 5], ym: [5, 10] } }
  ];
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var svg = fig.querySelector('svg'), pruefen = function(){}, bewegt = {}, K = null, kp = 0;
    var r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    /* Die Ziele verlangen genaue Grenzen; ein Reglerschritt ist nur rund 7 px breit. Darum stehen die drei Regler
       untereinander in voller Breite, und neben den beiden Grenzreglern sitzen Knöpfe «−» und «+» für genau einen
       Schritt (40 px, mit dem Finger bedienbar). Die Knöpfe setzen den Regler und lösen sein input-Ereignis aus. */
    fig.querySelectorAll('.sl-grp').forEach(function(g){ g.style.flex = '1 1 100%'; });
    ['a', 'b'].forEach(function(k){
      var inp = r[k], name = k === 'a' ? 'linke Grenze' : 'rechte Grenze';
      function knopf(zeichen, richtung){
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'schritt'; b.textContent = zeichen;
        b.setAttribute('aria-label', name + ' um ' + inp.step + (richtung < 0 ? ' kleiner' : ' grösser'));
        b.style.cssText = 'flex:none;width:40px;height:40px;border-radius:999px;border:1px solid var(--linie);background:var(--karte);color:var(--tinte);'
          + 'font-family:var(--sans);font-size:1.15rem;font-weight:700;line-height:1;cursor:pointer;padding:0;touch-action:manipulation';
        b.addEventListener('click', function(){
          var w = Math.min(+inp.max, Math.max(+inp.min, +inp.value + richtung * +inp.step));
          if (w === +inp.value) return;
          inp.value = w; inp.dispatchEvent(new Event('input', { bubbles: true }));
        });
        return b;
      }
      inp.parentNode.insertBefore(knopf('−', -1), inp);
      inp.parentNode.insertBefore(knopf('+', 1), inp.nextSibling);
    });
    /* Lage von f zu g auf ]a; b[: 'ueber', 'unter', 'wechsel', 'undef' — an 60 inneren Stellen verglichen;
       Berührung am Rand zählt nicht als Wechsel. */
    function lage(P, a, b){
      if (a >= b) return 'leer';
      var ue = 0, un = 0;
      for (var k = 1; k < 60; k++){ var x = a + (b - a) * k / 60, d = P.f(x) - P.g(x);
        if (!isFinite(d)) return 'undef';
        if (d > 1e-9) ue++; else if (d < -1e-9) un++; }
      return ue && un ? 'wechsel' : ue ? 'ueber' : 'unter';
    }
    function rand(P, a, b){            // gilt f ≤ g auch an beiden Rändern?
      return isFinite(P.f(a)) && P.f(a) <= P.g(a) + 1e-9 && P.f(b) <= P.g(b) + 1e-9;
    }
    var sim = { zustand: function(){ var w = werte(r), P = PAARE[w.p - 1];
                  return { p: w.p, a: w.a, b: w.b, lage: lage(P, w.a, w.b), randUnter: rand(P, w.a, w.b), bewegt: bewegt }; },
                zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    function zeichnen(){
      var w = werte(r), P = PAARE[w.p - 1], a = w.a, b = w.b, l = lage(P, a, b);
      anzeige(r, 'p', P.name);
      if (kp !== w.p){ while (svg.firstChild) svg.removeChild(svg.firstChild); K = Achsen(svg, P.fen); kp = w.p; }
      K.leeren();
      var o = P.fen;
      if (l !== 'leer'){
        K.flaeche(a, o.y0, b, o.y1, l === 'ueber' || l === 'unter' ? 'streifen gut' : 'streifen');
        K.strecke(a, 0, b, 0, l === 'ueber' || l === 'unter' ? 'wbalken' : 'dbalken');
      }
      if (P.ab != null) K.kurve(P.f, 'kurve', P.ab, null); else K.kurve(P.f, 'kurve');
      K.kurve(P.g, 'kurve g2');
      var s = sp('tx-blau', P.ft) + ' &nbsp; ' + sp('teil', P.gt) + '<br>';
      if (l === 'leer') s += sp('teil', 'Die linke Grenze muss kleiner sein als die rechte.');
      else {
        var m = (a + b) / 2, fm = P.f(m), gm = P.g(m);
        s += 'auf ]' + sp('tx-orange', z(a)) + '; ' + sp('tx-orange', z(b)) + '[: ';
        s += l === 'undef' ? sp('tx-rot', 'f ist dort nicht überall definiert')
           : l === 'ueber' ? sp('tx-gruen', 'f liegt überall über g')
           : l === 'unter' ? sp('tx-gruen', 'f liegt überall unter g')
           : 'f liegt teils über, teils unter g';
        if (isFinite(fm)){
          K.punkt(m, fm, 'p-f'); K.punkt(m, gm, 'p-pkt');
          var gf = Math.abs(fm * 1000 - Math.round(fm * 1000)) < 1e-6;
          s += '<br>' + sp('nb', 'Testwert x = ' + z(m) + ':') + ' ' + sp('nb', 'f ' + (gf ? '= ' : '≈ ') + z3(fm) + ',') + ' ' + sp('nb', 'g = ' + z3(gm));
        }
      }
      rolle(fig, 'formel').innerHTML = s;
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an beiden Grenzen und lies in der Zeile darüber, wie \\(f\\) im Intervall zu \\(g\\) liegt. Die Knöpfe − und + verschieben eine Grenze um genau einen Schritt.', ok: function(s){ return s.bewegt.a && s.bewegt.b; } },
      { text: 'Paar A: Stell das <b>grösste</b> Intervall ein, auf dem \\(f\\) überall unter \\(g\\) liegt.', ok: function(s){ return s.p === 1 && s.a === -3 && s.b === 2; },
        aufl: 'Die Grenzen \\(-3\\) und \\(2\\) sind die Schnittstellen: \\(\\mathbb{L} = \\,]{-}3;\\, 2[\\) für \\(f(x) \\lt g(x)\\).' },
      { text: 'Paar A: Stell ein Intervall der Länge \\(2\\) ein, auf dem \\(f\\) überall <b>über</b> \\(g\\) liegt.', ok: function(s){ return s.p === 1 && gl(s.b - s.a, 2) && s.lage === 'ueber'; } },
      { text: 'Paar B: Auf welchem Intervall liegt die Wurzelkurve über der Geraden? Stell es ganz ein.', ok: function(s){ return s.p === 2 && s.a === 0 && s.b === 4; },
        aufl: 'Schnittstellen \\(0\\) und \\(4\\): \\(2\\sqrt{4} = 4\\).' },
      { text: 'Paar C: Die Kurven schneiden sich nur einmal. Schliess die Schnittstelle in ein Intervall der Länge \\(0.5\\) ein.', ok: function(s){ return s.p === 3 && s.a === 1.5 && s.b === 2; },
        aufl: 'Bei \\(1.5\\) liegt \\(f\\) noch unter \\(g\\), bei \\(2\\) schon darüber — dazwischen liegt die Schnittstelle.' },
      { text: 'Paar B: Stell ein Intervall ein, das mit \\(4\\) beginnt und auf dem \\(f(x) \\leq g(x)\\) gilt — auch an den Rändern.', ok: function(s){ return s.p === 2 && s.a === 4 && s.b > 4 && s.lage === 'unter' && s.randUnter; },
        aufl: 'Bei \\(x = 4\\) sind beide Werte gleich: Bei \\(\\leq\\) gehört die Schnittstelle dazu.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 5: Extremwert suchen ----------
     Unterschied zur Animation «Weide am Fluss» auf Themenseite 3.1: Dort ist die Kurve der
     Zielfunktion fertig gezeichnet und das Maximum beschriftet. Hier entsteht die Kurve erst
     als Spur der besuchten Stellen, das Extremum ist zu finden — bei Aufgabe B nur
     eingekreist, bei Aufgabe C ist es ein Minimum. */
  var EXTREM = [
    { name: 'A', titel: 'Rechteck unter der Geraden y = 6 − 0.5x', gross: 'A', wort: 'Fläche',
      x: function(i){ return 0.5 * i; }, y: function(x){ return 6 - 0.5 * x; }, z: function(x){ return x * (6 - 0.5 * x); },
      bild: { w: 300, h: 170, x0: -1.5, x1: 13.5, y0: -1.2, y1: 7.3, xm: [5, 10], ym: [5] },
      graf: { w: 300, h: 170, x0: -1.5, x1: 13.5, y0: -3, y1: 21, sy: 5, xm: [5, 10], ym: [10, 20], yname: 'A' } },
    { name: 'B', titel: 'Rechteck unter der Parabel y = 10 − x²', gross: 'A', wort: 'Fläche',
      x: function(i){ return 0.125 * i; }, y: function(x){ return 10 - x * x; }, z: function(x){ return x * (10 - x * x); },
      bild: { w: 300, h: 170, x0: -0.6, x1: 3.9, y0: -1.5, y1: 10.5, sx: 1, sy: 3, xm: [1, 2, 3], ym: [3, 6, 9] },
      graf: { w: 300, h: 170, x0: -0.6, x1: 3.9, y0: -2, y1: 13, sx: 1, sy: 2.5, xm: [1, 2, 3], ym: [5, 10], yname: 'A' } },
    { name: 'C', titel: 'Rechteck mit der Fläche 36 m²: Seiten x und 36/x', gross: 'U', wort: 'Umfang',
      x: function(i){ return 2 + 0.5 * i; }, y: function(x){ return 36 / x; }, z: function(x){ return 2 * x + 72 / x; },
      bild: { w: 300, h: 170, x0: -2, x1: 20.5, y0: -2.5, y1: 20, sx: 5, sy: 5, xm: [5, 10, 15], ym: [5, 10, 15] },
      graf: { w: 300, h: 170, x0: -2, x1: 16, y0: -6, y1: 48, sx: 2, sy: 10, xm: [4, 8, 12], ym: [20, 40], yname: 'U' } }
  ];
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var svg = fig.querySelector('svg'), pruefen = function(){}, besucht = {}, spur = {}, KB = null, KG = null, ks = 0;
    var gOben = el(svg, 'g', {}), gUnten = el(svg, 'g', { transform: 'translate(0 190)' });
    var r = regler(fig, zeichnen);
    r.i.addEventListener('input', function(){ var w = +r.i.value; if (w === +r.i.min) besucht.links = true; if (w === +r.i.max) besucht.rechts = true; pruefen(); });
    r.s.addEventListener('input', function(){ spur = {}; });
    var sim = { zustand: function(){ var w = werte(r), E = EXTREM[w.s - 1], x = E.x(w.i);
                  return { s: w.s, i: w.i, x: x, wert: rund(E.z(x)), besucht: besucht }; },
                zeichnen: zeichnen, aufraeumen: function(){ leeren(besucht); spur = {}; } };
    function zeichnen(){
      var w = werte(r), E = EXTREM[w.s - 1], x = E.x(w.i), y = E.y(x), wert = E.z(x);
      anzeige(r, 's', E.name); anzeige(r, 'i', z3(x));
      if (ks !== w.s){
        [gOben, gUnten].forEach(function(g){ while (g.firstChild) g.removeChild(g.firstChild); });
        KB = Achsen(gOben, E.bild); KG = Achsen(gUnten, E.graf); ks = w.s; spur = {};
      }
      spur[w.i] = true;
      KB.leeren(); KG.leeren();
      if (w.s === 3){ if (x > 0) KB.flaeche(0, 0, x, y, 'feld'); }
      else {
        if (w.s === 1) KB.kurve(E.y, 'kurve g2', 0, 12); else KB.kurve(E.y, 'kurve g2', 0, 3);
        if (x > 0 && y > 0) KB.flaeche(0, 0, x, y, 'feld');
        KB.punkt(x, y, 'p-pkt');
      }
      KB.text(x / 2, w.s === 2 ? -1.2 : w.s === 3 ? -2 : -0.95, 'x = ' + z3(x), 'p-x');
      KG.kurve(E.z, 'kurve hilfslinie', E.x(0), E.x(24));
      for (var k in spur) if (+k !== w.i) KG.punkt(E.x(+k), E.z(E.x(+k)), 'p-spur');
      KG.strecke(x, 0, x, wert, 'lot');
      KG.punkt(x, wert, 'p-y');
      var genau = Math.abs(wert * 100 - Math.round(wert * 100)) < 1e-7, gy = Math.abs(y * 100 - Math.round(y * 100)) < 1e-7;
      rolle(fig, 'formel').innerHTML = sp('teil', 'Aufgabe ' + E.name + ': ' + E.titel) + '<br>'
        + 'x = ' + sp('tx-orange', z3(x)) + ', zweite Seite ' + (gy ? '= ' : '≈ ') + z(y) + ', '
        + E.wort + ' ' + E.gross + ' ' + (genau ? '= ' : '≈ ') + sp('tx-gruen', z(wert));
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde Aufgabe A: Zieh die Breite \\(x\\) einmal ganz nach links und einmal ganz nach rechts und verfolg die Fläche.', ok: function(s){ return s.besucht.links && s.besucht.rechts; } },
      { text: 'Aufgabe A: Stell das Rechteck mit der <b>grössten</b> Fläche ein.', ok: function(s){ return s.s === 1 && s.x === 6; },
        aufl: 'Breite \\(6\\), Höhe \\(3\\), Fläche \\(18\\) — die Stelle liegt in der Mitte zwischen den Nullstellen \\(0\\) und \\(12\\).' },
      { text: 'Aufgabe A: Stell eine Breite ein, bei der die Fläche genau \\(10\\) ist.', ok: function(s){ return s.s === 1 && gl(s.wert, 10); },
        aufl: 'Es gibt zwei solche Breiten, \\(2\\) und \\(10\\) — gleich weit von der besten Breite \\(6\\) entfernt.' },
      { text: 'Aufgabe B: Hier liegt die beste Breite nicht auf einer ganzen Zahl. Kreis sie ein: Stell den Reglerwert mit der grössten Fläche ein.', ok: function(s){ return s.s === 2 && s.i === 15; },
        aufl: 'Der Regler trifft \\(x = 1.875\\) mit \\(A \\approx 12.16\\); links und rechts davon ist die Fläche kleiner. Die beste Breite liegt also zwischen \\(1.75\\) und \\(2\\).' },
      { text: 'Aufgabe C: Die Fläche ist fest, \\(36\\ \\text{m}^2\\). Stell das Rechteck mit dem <b>kleinsten</b> Umfang ein.', ok: function(s){ return s.s === 3 && s.x === 6; },
        aufl: 'Das Quadrat mit der Seite \\(6\\) m: Umfang \\(24\\) m.' },
      { text: 'Aufgabe C: Stell eine Seite \\(x\\) ein, bei der der Umfang \\(30\\) m ist.', ok: function(s){ return s.s === 3 && gl(s.wert, 30); },
        aufl: 'Zwei Rechtecke passen: \\(3\\) m auf \\(12\\) m — und dasselbe gedreht, \\(12\\) m auf \\(3\\) m.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Hilfslinien-Schalter: blendet alles mit Klasse .hilfslinie in seiner Animation aus ---------- */
  document.querySelectorAll('.hilfs-schalter input').forEach(function(hs){
    var fig = hs.closest('figure');
    fig.classList.toggle('ohne-hilfslinien', !hs.checked);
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
      return String(runde(n, 4));
    }
    function kl(n){ return n < 0 ? '(' + tz(n) + ')' : tz(n); }
    function plus(v){ return v === 0 ? '' : (v > 0 ? ' + ' + tz(v) : ' - ' + tz(-v)); }
    function kx(m){ return m === 1 ? 'x' : m === -1 ? '-x' : tz(m) + 'x'; }
    function lin(m, b){ return m === 0 ? tz(b) : kx(m) + plus(b); }
    function quad(a, b, c){
      var s = (a === 1 ? '' : a === -1 ? '-' : tz(a)) + 'x^2';
      if (b !== 0) s += (b > 0 ? ' + ' : ' - ') + (Math.abs(b) === 1 ? '' : tz(Math.abs(b))) + 'x';
      return s + plus(c);
    }
    function xminus(p){ return p === 0 ? 'x' : p > 0 ? 'x - ' + tz(p) : 'x + ' + tz(-p); }
    /* y = a·f(x − u) + v in LaTeX */
    function ttex(typ, a, u, v){
      var arg = xminus(u), A = a === 1 ? '' : a === -1 ? '-' : tz(a), kern;
      if (typ === 'quad') kern = A + (u === 0 ? 'x^2' : '(' + arg + ')^2');
      else if (typ === 'kub') kern = A + (u === 0 ? 'x^3' : '(' + arg + ')^3');
      else if (typ === 'wurzel') kern = A + '\\sqrt{' + arg + '}';
      else if (typ === 'hyp') kern = (a < 0 ? '-' : '') + '\\dfrac{' + tz(Math.abs(a)) + '}{' + arg + '}';
      else if (typ === 'exp') kern = (a === 1 ? '' : a === -1 ? '-' : tz(a) + ' \\cdot ') + '2^{' + arg + '}';
      else kern = A + '\\log_2(' + arg + ')';
      return kern + plus(v);
    }
    function lesen(s){
      var komma = /\d,\d/.test(s);
      s = String(s).trim().replace(/\u2212/g, '-').replace(',', '.').replace(/\s+/g, '').replace(/^\+(?=[\d.])/, '');
      if (!s) return { wert: NaN, leer: true };
      var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(\d+(?:\.\d+)?|\.\d+)$/);
      var w = m ? parseFloat(m[1]) / parseFloat(m[2]) : (/^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN);
      if (!isFinite(w)) w = NaN;     // «1/0» ist keine Zahl, sondern ein Eingabefehler
      return { wert: w, komma: komma };
    }
    function paar(e1, e2, a, b){ return (gl(e1, a) && gl(e2, b)) || (gl(e1, b) && gl(e2, a)); }
    var NAME = { quad: 'Parabel', kub: 'kubische Parabel', wurzel: 'Wurzelkurve', hyp: 'Hyperbel', exp: 'Exponentialkurve', log: 'Logarithmuskurve' };

    /* Sperrliste: jede Aufgabe, die das Leitprogramm an fester Stelle stellt (Clips, Simulationen,
       Festhalten, Aufgaben, Vortest, Gesamttest, Bewertungspaket) und die Aufgaben der Themenseite 3.1.
       Die Liste wird nicht von Hand geführt: sperre.py (im selben Ordner) liest die Quellen, erkennt die
       Aufgaben und bildet die Schlüssel; seite.py setzt sie hier ein. pruef-eigen.mjs prüft mit 20 000 Würfen
       je Typ gegen eine zweite, von Hand geschriebene Aufstellung der festen Aufgaben.
       EINE Normalform — sperre.py bildet dieselben Zeichenketten (Zahlen wie tz(): höchstens vier Dezimalen):
         F:typ:a:u:v     Funktion y = a·f(x − u) + v; reine Verschiebung a = 1, Grundkurve F:typ:1:0:0.
                         Exponentialkurve: a ungerade ganz (a·2^(x−u) ist nicht eindeutig; 2·2^x = 2^(x+1))
         L:m:q           Gerade m·x + q                    Q:a:b:c   Parabel a·x² + b·x + c
         P:k1|k2         Paar zweier Funktionen (Schnittpunkte, Gleichung, Ungleichung); k1, k2 sortiert
         W:typ:x         Wert der Grundfunktion an der Stelle x (gerechnet oder am Bild)
         S:id:e          Steckbrief der Grundfunktion id, gefragte Eigenschaft e (d, w, as, n)
         A:p:k           Zielfunktion A(x) = x·(p − k·x)   M:a:b     Karton a auf b (a ≤ b) */
    var FEST = [/*FEST*/];
    var FESTSATZ = {}; FEST.forEach(function(k){ FESTSATZ[k] = true; });
    function gesperrt(A){ return (A.schluessel || []).some(function(k){ return FESTSATZ[k]; }); }
    function fkey(typ, a, u, v){
      if (typ === 'exp'){ var k = 0;
        while (a !== 0 && a % 2 === 0 && k++ < 30){ a /= 2; u -= 1; }
        while (a % 1 !== 0 && k++ < 60){ a *= 2; u += 1; } }
      return 'F:' + typ + ':' + tz(a) + ':' + tz(u) + ':' + tz(v);
    }
    function lkey(m, q){ return 'L:' + tz(m) + ':' + tz(q); }
    function qkey(a, b, c){ return 'Q:' + tz(a) + ':' + tz(b) + ':' + tz(c); }
    function pkey(k1, k2){ return 'P:' + [k1, k2].sort().join('|'); }

    /* Steckbrief: d, w, as, n sind Indizes in die Antwortlisten SB.*.wahl */
    var STECK = [
      { id: 'lin', tex: 'x', typ: 'lin', d: 0, w: 0, as: 0, n: 1 }, { id: 'quad', tex: 'x^2', typ: 'quad', d: 0, w: 2, as: 0, n: 1 },
      { id: 'kub', tex: 'x^3', typ: 'kub', d: 0, w: 0, as: 0, n: 1 }, { id: 'wurzel', tex: '\\sqrt{x}', typ: 'wurzel', d: 2, w: 2, as: 0, n: 1 },
      { id: 'hyp', tex: '\\dfrac{1}{x}', typ: 'hyp', d: 1, w: 1, as: 3, n: 0 },
      { id: 'exp2', tex: '2^x', typ: 'exp', d: 0, w: 3, as: 1, n: 0 }, { id: 'exp3', tex: '3^x', typ: 'exp', d: 0, w: 3, as: 1, n: 0 },
      { id: 'exp10', tex: '10^x', typ: 'exp', d: 0, w: 3, as: 1, n: 0 }, { id: 'exp0.5', tex: '0.5^x', typ: 'exp', d: 0, w: 3, as: 1, n: 0 },
      { id: 'exp4', tex: '4^x', typ: 'exp', d: 0, w: 3, as: 1, n: 0 }, { id: 'exp5', tex: '5^x', typ: 'exp', d: 0, w: 3, as: 1, n: 0 },
      { id: 'exp1.5', tex: '1.5^x', typ: 'exp', d: 0, w: 3, as: 1, n: 0 },
      { id: 'log2', tex: '\\log_2 x', typ: 'log', d: 3, w: 0, as: 2, n: 2 }, { id: 'log3', tex: '\\log_3 x', typ: 'log', d: 3, w: 0, as: 2, n: 2 },
      { id: 'log10', tex: '\\log_{10} x', typ: 'log', d: 3, w: 0, as: 2, n: 2 }, { id: 'log4', tex: '\\log_4 x', typ: 'log', d: 3, w: 0, as: 2, n: 2 },
      { id: 'log5', tex: '\\log_5 x', typ: 'log', d: 3, w: 0, as: 2, n: 2 }, { id: 'log8', tex: '\\log_8 x', typ: 'log', d: 3, w: 0, as: 2, n: 2 },
      { id: 'sin', tex: '\\sin x', typ: 'sin', d: 0, w: 4, as: 0, n: 3 }, { id: 'cos', tex: '\\cos x', typ: 'sin', d: 0, w: 4, as: 0, n: 3 }
    ];
    var SB = {
      d:  { name: 'Definitionsmenge', frage: 'die Definitionsmenge', zu: 'Zur Definitionsmenge', gut: 'Die Definitionsmenge stimmt.',
            wahl: ['alle reellen Zahlen', 'alle x ausser 0', 'alle x ≥ 0', 'alle x > 0'] },
      w:  { name: 'Wertemenge', frage: 'die Wertemenge', zu: 'Zur Wertemenge', gut: 'Die Wertemenge stimmt.',
            wahl: ['alle reellen Zahlen', 'alle y ausser 0', 'alle y ≥ 0', 'alle y > 0', 'alle y von −1 bis 1'] },
      as: { name: 'Asymptoten', frage: 'die Asymptoten (Achsen, denen sich der Graph anschmiegt)', zu: 'Zur Asymptote', gut: 'Die Angabe zu den Asymptoten stimmt.',
            wahl: ['keine', 'die x-Achse', 'die y-Achse', 'beide Achsen'] },
      n:  { name: 'Nullstellen', frage: 'die Nullstellen', zu: 'Zu den Nullstellen', gut: 'Die Angabe zu den Nullstellen stimmt.',
            wahl: ['keine', 'nur x = 0', 'nur x = 1', 'unendlich viele'] }
    };
    var SBPAARE = [['d', 'as'], ['d', 'w'], ['d', 'n'], ['w', 'as'], ['w', 'n'], ['as', 'n']];
    function sbHinweis(S, e){
      var t = S.typ;
      if (e === 'd') return t === 'wurzel' ? 'Unter der Wurzel darf nichts Negatives stehen — und \\(\\sqrt{0} = 0\\) gibt es.'
        : t === 'log' ? 'Der Logarithmus fragt nach einem Exponenten. Gibt es einen Exponenten, mit dem eine positive Basis \\(0\\) oder eine negative Zahl ergibt?'
        : t === 'hyp' ? 'Verboten ist nur die eine Stelle, an der durch null geteilt würde.'
        : t === 'exp' ? 'Im Exponenten darf jede Zahl stehen, auch eine negative oder null.'
        : 'Gibt es eine Zahl, die du hier nicht einsetzen darfst?';
      if (e === 'w') return t === 'quad' ? 'Ein Quadrat ist nie negativ — und \\(0^2 = 0\\) kommt vor.'
        : t === 'wurzel' ? 'Eine Wurzel ist nie negativ — und \\(\\sqrt{0} = 0\\) kommt vor.'
        : t === 'hyp' ? 'Welchen Wert kann \\(\\dfrac{1}{x}\\) nie annehmen, wie gross oder klein \\(x\\) auch ist?'
        : t === 'exp' ? 'Eine Potenz mit positiver Basis ist immer positiv; null wird sie nie.'
        : t === 'log' ? 'Der Logarithmus ist ein Exponent — und Exponenten können beliebig gross und beliebig stark negativ sein.'
        : t === 'sin' ? 'Die Welle pendelt zwischen einem tiefsten und einem höchsten Wert. Welche sind es?'
        : 'Die Kurve kommt von ganz unten und geht nach ganz oben. Wird dabei ein \\(y\\)-Wert ausgelassen?';
      if (e === 'as') return t === 'exp' ? 'Die Werte kommen der Null beliebig nahe, erreichen sie aber nie. Welcher Achse nähert sich die Kurve also?'
        : t === 'log' ? 'Was passiert mit den Werten, wenn \\(x\\) von rechts gegen \\(0\\) geht?'
        : t === 'hyp' ? 'Schau, was für sehr grosse \\(x\\) passiert — und was nahe bei \\(0\\).'
        : 'Eine Asymptote ist eine Gerade, der sich die Kurve weit aussen oder an einer Lücke beliebig nähert. Gibt es hier eine?';
      return t === 'exp' ? 'Kann eine Potenz mit positiver Basis null werden?'
        : t === 'hyp' ? 'Kann ein Bruch mit dem Zähler \\(1\\) null sein?'
        : t === 'log' ? 'Der Logarithmus ist null, wenn der Exponent null ist. Welche Zahl ergibt die Basis hoch \\(0\\)?'
        : t === 'sin' ? 'Die Welle wiederholt sich immer wieder — und schneidet die \\(x\\)-Achse in jeder Periode.'
        : 'Setz \\(x = 0\\) ein. Gibt es noch eine andere Stelle mit dem Wert \\(0\\)?';
    }
    var LART = ['zwischen x₁ und x₂', 'ausserhalb von x₁ und x₂', 'links von x₁ und zwischen 0 und x₂', 'zwischen x₁ und 0 und rechts von x₂'];
    var LRAND = ['die Schnittstellen gehören dazu', 'die Schnittstellen gehören nicht dazu'];

    var TYPEN = {
      /* ── Kapitel 1 ───────────────────────────────────────────── */
      'grundwert': { felder: ['w'], muster: 'Wert = {w}',
        neu: function(){
          var typ = zufall(['exp', 'exp', 'wurzel', 'hyp', 'kub', 'log', 'log']), x, w, f = [];
          if (typ === 'exp'){ x = zufall([-4, -3, -2, -1, 0, 3, 4, 5, 6]); w = Math.pow(2, x);
            if (x < 0) f.push([-Math.pow(2, -x), 'negativ', 'Ein negativer Exponent macht den Wert nicht negativ: \\(2^{-n} = \\dfrac{1}{2^n}\\).']);
            if (x !== 0) f.push([2 * x, 'mit sich selbst', '\\(2^x\\) heisst nicht \\(2\\) mal \\(x\\): Die \\(2\\) wird \\(x\\)-mal mit sich selbst multipliziert' + (x < 0 ? ', bei negativem Exponenten im Nenner' : '') + '.']);
            else f.push([0, 'hoch null', 'Jede Basis hoch null gibt \\(1\\), nicht \\(0\\).']); }
          else if (typ === 'wurzel'){ x = zufall([0.25, 0.04, 9, 16, 25, 36, 49, 64, 81, 100, 121, 144]); w = Math.sqrt(x);
            f.push([x / 2, 'Hälfte', 'Die Wurzel ist nicht die Hälfte: Gesucht ist die Zahl, die mit sich selbst multipliziert \\(' + tz(x) + '\\) gibt.']);
            f.push([x * x, 'umgekehrt', 'Das ist das Quadrat. Die Wurzel geht umgekehrt: Welche Zahl hoch \\(2\\) gibt \\(' + tz(x) + '\\)?']); }
          else if (typ === 'hyp'){ x = zufall([-10, -5, -4, -2, -0.5, -0.25, 0.1, 0.2, 0.25, 0.5, 4, 5, 8, 10]); w = 1 / x;
            f.push([-x, 'Kehrwert', 'Das ist die Gegenzahl. \\(\\dfrac{1}{x}\\) ist der Kehrwert: \\(1\\) geteilt durch \\(' + tz(x) + '\\).']);
            f.push([-1 / x, 'Vorzeichen', 'Der Betrag stimmt. Der Kehrwert hat dasselbe Vorzeichen wie die Zahl.']); }
          else if (typ === 'kub'){ x = zufall([-5, -4, -3, -2, -0.5, 0.5, 4, 5]); w = x * x * x;      // ohne 3: dort ist 3·x = x² = 9
            f.push([3 * x, 'nicht', '\\(x^3\\) heisst \\(x \\cdot x \\cdot x\\), nicht \\(3 \\cdot x\\).']);
            if (x < 0) f.push([-w, 'negative', 'Drei negative Faktoren: Das Produkt bleibt negativ.']);
            f.push([x * x, 'dritte', 'Das ist \\(x^2\\). Es fehlt der dritte Faktor.']); }
          else { x = zufall([0.125, 0.25, 0.5, 1, 8, 16, 32, 64]); w = Math.log(x) / Math.LN2; w = Math.round(w);
            if (x !== 1) f.push([x / 2, 'Exponent', 'Der Logarithmus ist kein Halbieren: Gesucht ist der Exponent, mit dem \\(2\\) die Zahl \\(' + tz(x) + '\\) ergibt.']);
            if (x < 1) f.push([-w, 'kleiner als', 'Der Betrag stimmt. Für Zahlen kleiner als \\(1\\) braucht es einen negativen Exponenten.']);
            if (x === 1) f.push([1, 'Welcher', '\\(2^1 = 2\\). Welcher Exponent gibt \\(1\\)?']); }
          f = f.filter(function(e, i){ return !gl(e[0], w) && f.findIndex(function(d){ return gl(d[0], e[0]); }) === i; });
          return { typ: typ, x: x, w: w, f: f, schluessel: ['W:' + typ + ':' + tz(x)],
            text: 'Welchen Wert hat \\(y = ' + GRUND[typ].tex + '\\) an der Stelle \\(x = ' + tz(x) + '\\)?' }; },
        /* Die allgemeine Probe nimmt eine Zahl, die keine der gezielten Fehlvorstellungen ist. */
        fehler: function(A){ var g = A.w + 1; while (A.f.some(function(e){ return gl(e[0], g); })) g += 1;
          return A.f.map(function(e){ return [{ w: String(e[0]) }, e[1]]; }).concat([[{ w: String(g) }, 'Setz']]); },
        pruefen: function(A, e){
          if (gl(e.w, A.w)) return null;
          for (var i = 0; i < A.f.length; i++) if (gl(e.w, A.f[i][0])) return A.f[i][2];
          return 'Setz \\(x = ' + tz(A.x) + '\\) in \\(' + GRUND[A.typ].tex + '\\) ein und rechne nach.'; },
        loesung: function(A){
          var x = tz(A.x), kx_ = kl(A.x);
          return A.typ === 'exp' ? '2^{' + x + '} = ' + (A.x < 0 ? '\\dfrac{1}{2^{' + tz(-A.x) + '}} = ' : '') + tz(A.w)
            : A.typ === 'wurzel' ? '\\sqrt{' + x + '} = ' + tz(A.w) + ', \\text{ denn } ' + tz(A.w) + '^2 = ' + x
            : A.typ === 'hyp' ? '\\dfrac{1}{' + x + '} = ' + tz(A.w)
            : A.typ === 'kub' ? kx_ + '^3 = ' + tz(A.w)
            : '\\log_2 ' + x + ' = ' + tz(A.w) + ', \\text{ denn } 2^{' + tz(A.w) + '} = ' + x; } },

      /* Steckbrief: Jede Grundkurven-Art kommt gleich oft; gefragt sind zwei von vier Eigenschaften
         (Definitionsmenge, Wertemenge, Asymptoten, Nullstellen). Die Felder wechseln mit der Aufgabe (A.muster). */
      'steckbrief': { felder: ['e1', 'e2'], muster: '{e1:?};   {e2:?}',
        eingabe: function(A){ return { e1: SB[A.p[0]].wahl[A.S[A.p[0]]], e2: SB[A.p[1]].wahl[A.S[A.p[1]]] }; },
        neu: function(){
          var typ = zufall(['lin', 'quad', 'kub', 'wurzel', 'hyp', 'exp', 'log', 'sin']);
          var S = zufall(STECK.filter(function(s){ return s.typ === typ; })), p = zufall(SBPAARE);
          return { S: S, p: p, schluessel: ['S:' + S.id + ':' + p[0], 'S:' + S.id + ':' + p[1]],
            muster: SB[p[0]].name + ': {e1:' + SB[p[0]].wahl.join('|') + '};   ' + SB[p[1]].name + ': {e2:' + SB[p[1]].wahl.join('|') + '}',
            text: 'Steckbrief von \\(y = ' + S.tex + '\\): Gib ' + SB[p[0]].frage + ' und ' + SB[p[1]].frage + ' an.' }; },
        fehler: function(A){
          var a = SB[A.p[0]], b = SB[A.p[1]], ia = A.S[A.p[0]], ib = A.S[A.p[1]];
          return [[{ e1: a.wahl[(ia + 1) % a.wahl.length], e2: b.wahl[ib] }, a.zu], [{ e1: a.wahl[ia], e2: b.wahl[(ib + 1) % b.wahl.length] }, b.zu]]; },
        pruefen: function(A, e){
          var a = SB[A.p[0]], b = SB[A.p[1]], ok1 = e.e1 === a.wahl[A.S[A.p[0]]], ok2 = e.e2 === b.wahl[A.S[A.p[1]]];
          if (ok1 && ok2) return null;
          if (!ok1) return a.zu + ': ' + sbHinweis(A.S, A.p[0]);
          return a.gut + ' ' + b.zu + ': ' + sbHinweis(A.S, A.p[1]); },
        loesung: function(A){ var a = SB[A.p[0]], b = SB[A.p[1]];
          return '\\text{' + a.name + ': ' + a.wahl[A.S[A.p[0]]] + '} \\qquad \\text{' + b.name + ': ' + b.wahl[A.S[A.p[1]]] + '}'; } },

      'graf-erkennen': { felder: ['fn', 'w'], muster: 'Die Kurve gehört zu {fn:x²|x³|√x|1/x|2ˣ|log₂ x};   Wert an der markierten Stelle: {w}', fenster: [-4, 4, -4, 4],
        eingabe: function(A){ return { fn: GRUND[A.typ].name, w: String(A.w) }; },
        neu: function(){
          var typ = zufall(['quad', 'kub', 'wurzel', 'hyp', 'exp', 'log']);
          var x0 = zufall({ quad: [-2, -1.5, -0.5, 0.5, 1.5, 2], kub: [-1.5, -1, -0.5, 0.5, 1.5], wurzel: [0.25, 0.36, 0.64, 1.44, 2.25, 2.56, 3.24, 4],
            hyp: [-4, -2.5, -2, -0.5, -0.4, -0.25, 0.25, 0.4, 0.5, 2, 2.5, 4], exp: [-3, -2, -1, 0, 2], log: [0.125, 0.25, 0.5, 1, 2, 4] }[typ]);
          var w = rund(GRUND[typ].f(x0)); if (typ === 'log') w = Math.round(w);
          return { typ: typ, x0: x0, w: w, schluessel: ['W:' + typ + ':' + tz(x0)],
            text: 'Welche Grundfunktion ist gezeichnet — und welchen Wert hat sie an der markierten Stelle \\(x = ' + tz(x0) + '\\)? (Rechne den Wert aus, lies ihn nicht ab.)' }; },
        bild: function(A, K){ zeichneTrafo(K, A.typ, 1, 0, 0, false, 'kurve'); K.strecke(A.x0, 0, A.x0, A.w, 'lot'); K.punkt(A.x0, 0, 'p-x'); },
        fehler: function(A){ var andere = A.typ === 'quad' ? 'kub' : 'quad';
          return [[{ fn: GRUND[andere].name, w: String(A.w) }, 'Kurve'], [{ fn: GRUND[A.typ].name, w: String(A.w + 1) }, 'stimmt']]; },
        pruefen: function(A, e){
          var fOk = e.fn === GRUND[A.typ].name;
          if (fOk && gl(e.w, A.w)) return null;
          if (!fOk) return 'Schau die Kurve nochmals an: Wo ist sie definiert? Läuft sie durch den Ursprung? Schmiegt sie sich an eine Achse?';
          return 'Die Funktion stimmt. Setz \\(x = ' + tz(A.x0) + '\\) in \\(' + GRUND[A.typ].tex + '\\) ein.'; },
        loesung: function(A){ return 'y = ' + GRUND[A.typ].tex + ', \\quad \\text{Wert } ' + tz(A.w); } },

      /* ── Kapitel 2 ───────────────────────────────────────────── */
      'anker': { felder: ['x', 'y'], muster: 'neuer Punkt: ( {x} | {y} )',
        eingabe: function(A){ return { x: String(A.px), y: String(A.py) }; },
        neu: function(){
          for (;;){
            var typ = zufall(['wurzel', 'hyp', 'exp', 'kub', 'log']), an = ANKER[typ], u = zufall(bereich(-5, 5, [0])), v = zufall(bereich(-5, 5, [0]));
            if (u === v || u === -v) continue;
            return { typ: typ, u: u, v: v, an: an, px: an[0] + u, py: an[1] + v, schluessel: [fkey(typ, 1, u, v)],
              text: 'Die Grundkurve \\(y = ' + GRUND[typ].tex + '\\) wird zu \\(y = ' + ttex(typ, 1, u, v) + '\\) verschoben. Wohin wandert ihr Punkt \\((' + an[0] + ' \\mid ' + an[1] + ')\\)?' };
          } },
        fehler: function(A){ return [[{ x: String(A.an[0] - A.u), y: String(A.py) }, 'Klammer'], [{ x: String(A.an[0] + A.v), y: String(A.an[1] + A.u) }, 'vertauscht'],
                                     [{ x: String(A.px), y: String(A.an[1] - A.v) }, 'ausserhalb']]; },
        pruefen: function(A, e){
          if (gl(e.x, A.px) && gl(e.y, A.py)) return null;
          if (gl(e.x, A.an[0] - A.u)) return 'Die Zahl in der Klammer wirkt gegenläufig: \\(' + xminus(A.u) + '\\) schiebt nach ' + (A.u > 0 ? 'rechts' : 'links') + '. Prüf nach: Für welches \\(x\\) wird die Klammer zu null?';
          if (gl(e.x, A.an[0] + A.v) && gl(e.y, A.an[1] + A.u)) return 'Du hast \\(u\\) und \\(v\\) vertauscht: Die Zahl bei \\(x\\) schiebt waagrecht, die Zahl ausserhalb senkrecht.';
          if (gl(e.x, A.px)) return 'Die waagrechte Verschiebung stimmt. Die Zahl ausserhalb wirkt gleichsinnig: Plus hebt, Minus senkt.';
          return 'Lies \\(u\\) bei \\(x\\) ab (mit umgekehrtem Vorzeichen) und \\(v\\) ausserhalb, dann: \\((x_0 + u \\mid y_0 + v)\\).'; },
        loesung: function(A){ return 'u = ' + tz(A.u) + ',\\ v = ' + tz(A.v) + ': \\quad (' + A.an[0] + ' + ' + kl(A.u) + ' \\mid ' + A.an[1] + ' + ' + kl(A.v) + ') = (' + tz(A.px) + ' \\mid ' + tz(A.py) + ')'; } },

      'graf-uv': { felder: ['u', 'v'], muster: 'u = {u}   v = {v}', fenster: [-4, 4, -4, 4],
        neu: function(){
          for (;;){
            var typ = zufall(['wurzel', 'hyp', 'kub']), u = zufall([-2, -1, 1, 2]), v = zufall([-2, -1, 0, 1, 2]);
            if (u === v) continue;
            return { typ: typ, u: u, v: v, schluessel: [fkey(typ, 1, u, v)],
              text: 'Gezeichnet ist die verschobene ' + NAME[typ] + ' \\(y = ' + (typ === 'wurzel' ? '\\sqrt{x - u} + v' : typ === 'hyp' ? '\\dfrac{1}{x - u} + v' : '(x - u)^3 + v') + '\\). Lies \\(u\\) und \\(v\\) ab.' };
          } },
        bild: function(A, K){ asymptoten(K, A.typ, A.u, A.v); zeichneTrafo(K, A.typ, 1, A.u, A.v, false, 'kurve');
          if (A.typ !== 'hyp') K.punkt(A.u, A.v, 'p-pkt'); else { K.punkt(A.u + 1, A.v + 1, 'p-pkt'); K.punkt(A.u - 1, A.v - 1, 'p-pkt'); } },
        fehler: function(A){ var f = [[{ u: String(-A.u), v: String(A.v) }, 'selbst']];
          if (A.v !== 0) f.push([{ u: String(A.v), v: String(A.u) }, 'vertauscht']);
          f.push([{ u: String(A.u), v: String(A.v + 1) }, 'stimmt']);
          return f; },
        pruefen: function(A, e){
          if (gl(e.u, A.u) && gl(e.v, A.v)) return null;
          if (gl(e.u, -A.u) && gl(e.v, A.v)) return '\\(u\\) ist die Verschiebung selbst: nach rechts positiv, nach links negativ. Umgekehrt ist das Vorzeichen erst in der Klammer \\(x - u\\).';
          if (gl(e.u, A.v) && gl(e.v, A.u)) return 'Du hast \\(u\\) und \\(v\\) vertauscht: \\(u\\) ist die Verschiebung waagrecht, \\(v\\) senkrecht.';
          if (gl(e.u, A.u)) return '\\(u\\) stimmt. Für \\(v\\): Um wie viel liegt ' + (A.typ === 'hyp' ? 'die waagrechte Asymptote' : 'der markierte Punkt') + ' über oder unter der \\(x\\)-Achse?';
          return A.typ === 'hyp' ? 'Die gestrichelten Asymptoten kreuzen sich bei \\((u \\mid v)\\).' : 'Der markierte Punkt ist aus \\((0 \\mid 0)\\) entstanden: Er liegt bei \\((u \\mid v)\\).'; },
        loesung: function(A){ return 'u = ' + tz(A.u) + ',\\ v = ' + tz(A.v) + ': \\quad y = ' + ttex(A.typ, 1, A.u, A.v); } },

      'asym': { felder: ['achse', 'zahl'], muster: 'Asymptote: {achse:x =|y =} {zahl}',
        eingabe: function(A){ return { achse: A.achse, zahl: String(A.zahl) }; },
        neu: function(){
          for (;;){
            var art = zufall(['exp', 'log', 'hyps', 'hypw']), typ = art.slice(0, 3) === 'hyp' ? 'hyp' : art, u = zufall(bereich(-6, 6, [0])), v = zufall(bereich(-6, 6, [0]));
            if (u === v || u === -v) continue;
            var senk = art === 'log' || art === 'hyps';
            return { art: art, typ: typ, u: u, v: v, achse: senk ? 'x =' : 'y =', zahl: senk ? u : v, schluessel: [fkey(typ, 1, u, v)],
              text: 'Gib die ' + (art === 'hyps' ? 'senkrechte ' : art === 'hypw' ? 'waagrechte ' : '') + 'Asymptote von \\(y = ' + ttex(typ, 1, u, v) + '\\) an.' };
          } },
        fehler: function(A){ var senk = A.achse === 'x =';
          return [[{ achse: senk ? 'y =' : 'x =', zahl: String(A.zahl) }, senk ? 'senkrechte' : 'waagrechte'],
                  [{ achse: A.achse, zahl: String(senk ? -A.u : A.u) }, senk ? 'null' : 'ausserhalb']]; },
        pruefen: function(A, e){
          var senk = A.achse === 'x =';
          if (e.achse === A.achse && gl(e.zahl, A.zahl)) return null;
          if (e.achse !== A.achse) return senk ? 'Gesucht ist eine senkrechte Gerade — sie hat die Form \\(x = \\ldots\\)' : 'Gesucht ist eine waagrechte Gerade — sie hat die Form \\(y = \\ldots\\)';
          if (senk) return 'Die Grundkurve hat die Asymptote \\(x = 0\\). Sie wandert mit \\(u\\) mit: Für welches \\(x\\) wird \\(' + xminus(A.u) + '\\) zu null?';
          return 'Die Grundkurve hat die Asymptote \\(y = 0\\). Sie wandert mit \\(v\\) mit — das ist die Zahl ausserhalb.'; },
        loesung: function(A){ return (A.achse === 'x =' ? 'x = ' : 'y = ') + tz(A.zahl); } },

      /* ── Kapitel 3 ───────────────────────────────────────────── */
      'bildpunkt': { felder: ['x', 'y'], muster: 'neuer Punkt: ( {x} | {y} )',
        eingabe: function(A){ return { x: String(A.px), y: String(A.py) }; },
        neu: function(){
          for (;;){
            var typ = zufall(['wurzel', 'hyp', 'exp', 'quad', 'kub']);
            var p = zufall({ wurzel: [[4, 2], [1, 1], [9, 3]], hyp: [[1, 1], [-1, -1], [0.5, 2]], exp: [[0, 1], [1, 2], [2, 4]], quad: [[1, 1], [2, 4], [-2, 4]], kub: [[1, 1], [-1, -1], [2, 8]] }[typ]);
            var a = zufall([-3, -2, -1, -0.5, 0.5, 2, 3]), u = zufall(bereich(-4, 4, [0])), v = zufall(bereich(-4, 4, [0]));
            if (gl(p[1] + v, 0)) continue;
            return { typ: typ, a: a, u: u, v: v, p: p, px: p[0] + u, py: a * p[1] + v, schluessel: [fkey(typ, a, u, v)],
              text: 'Der Punkt \\((' + tz(p[0]) + ' \\mid ' + tz(p[1]) + ')\\) liegt auf \\(y = ' + GRUND[typ].tex + '\\). Wo liegt der entsprechende Punkt auf \\(y = ' + ttex(typ, a, u, v) + '\\)?' };
          } },
        fehler: function(A){ return [[{ x: String(A.px), y: String(A.p[1] + A.v) }, 'Faktor'], [{ x: String(A.px), y: String(A.a * (A.p[1] + A.v)) }, 'zuerst'],
                                     [{ x: String(A.p[0] - A.u), y: String(A.py) }, 'Klammer']]; },
        pruefen: function(A, e){
          if (gl(e.x, A.px) && gl(e.y, A.py)) return null;
          if (!gl(e.x, A.px)){
            if (gl(e.x, A.p[0] - A.u)) return 'Die Zahl in der Klammer wirkt gegenläufig: \\(' + xminus(A.u) + '\\) schiebt nach ' + (A.u > 0 ? 'rechts' : 'links') + '.';
            return 'Waagrecht wirkt nur \\(u\\): die neue Stelle ist \\(x_0 + u\\).'; }
          if (gl(e.y, A.p[1] + A.v)) return 'Die Stelle stimmt. Beim Wert fehlt der Faktor \\(a\\): Er streckt den alten \\(y\\)-Wert, bevor \\(v\\) dazukommt.';
          if (gl(e.y, A.a * (A.p[1] + A.v))) return 'Die Stelle stimmt. Die Reihenfolge beim Wert: zuerst mit \\(a\\) strecken, dann \\(v\\) dazuzählen — \\(v\\) wird nicht mitgestreckt.';
          return 'Die Stelle stimmt. Neuer Wert: alter Wert mal \\(a\\), dann plus \\(v\\).'; },
        loesung: function(A){ return '(' + tz(A.p[0]) + ' + ' + kl(A.u) + ' \\mid ' + kl(A.a) + ' \\cdot ' + kl(A.p[1]) + ' + ' + kl(A.v) + ') = (' + tz(A.px) + ' \\mid ' + tz(A.py) + ')'; } },

      'a-bestimmen': { felder: ['a'], muster: 'a = {a}',
        neu: function(){
          for (;;){
            var typ = zufall(['wurzel', 'wurzel', 'hyp', 'kub']), d = zufall({ wurzel: [4, 9], hyp: [2, -2, 4], kub: [2, -2] }[typ]);
            var a = zufall(typ === 'kub' ? [-2, -1.5, -1, -0.5, 0.5, 1.5, 2] : [-4, -3, -2, -1, -0.5, 0.5, 2, 3, 4]), u = zufall(bereich(-4, 4)), v = zufall(bereich(-5, 5, [0]));
            var fd = GRUND[typ].f(d), yp = rund(a * fd + v), xp = u + d;
            var f1 = rund(yp / fd), f2 = rund(yp - v);
            if (gl(f1, a) || gl(f2, a) || gl(f1, f2) || gl(f1, -a) || gl(f2, -a) || gl(yp, 0)) continue;
            // schöne Punkte: y_P ein Vielfaches von 0.5 (keine drei Dezimalen bei der Hyperbel) und im Bereich bis 12
            if (!gl(yp * 2, Math.round(yp * 2)) || Math.abs(yp) > 12) continue;
            var was = typ === 'wurzel' ? 'Eine Wurzelkurve \\(y = a\\sqrt{x - u} + v\\) hat den Startpunkt \\((' + u + ' \\mid ' + v + ')\\)'
              : typ === 'hyp' ? 'Eine Hyperbel \\(y = \\dfrac{a}{x - u} + v\\) hat die Asymptoten \\(x = ' + u + '\\) und \\(y = ' + v + '\\)'
              : 'Eine Kurve \\(y = a(x - u)^3 + v\\) ist aus \\(y = x^3\\) entstanden: Der Punkt \\((0 \\mid 0)\\) ist nach \\((' + u + ' \\mid ' + v + ')\\) gewandert,';
            return { typ: typ, a: a, u: u, v: v, d: d, fd: fd, xp: xp, yp: yp, f1: f1, f2: f2, schluessel: [fkey(typ, a, u, v)],
              text: was + (typ === 'kub' ? ' und die Kurve' : ' und') + ' läuft durch \\(P(' + tz(xp) + ' \\mid ' + tz(yp) + ')\\). Bestimme \\(a\\).' };
          } },
        fehler: function(A){ return [[{ a: String(A.f1) }, 'abziehen'], [{ a: String(A.f2) }, 'teilen'], [{ a: String(-A.a) }, 'Vorzeichen']]; },
        pruefen: function(A, e){
          if (gl(e.a, A.a)) return null;
          if (gl(e.a, A.f1)) return 'Du hast \\(v\\) nicht berücksichtigt: Vor dem Teilen auf beiden Seiten \\(v\\) abziehen.';
          if (gl(e.a, A.f2)) return 'Bis \\(y_P - v\\) stimmt es. Jetzt noch durch den Wert der Grundfunktion teilen: Was gibt sie für \\(x_P - u = ' + tz(A.d) + '\\)?';
          if (gl(e.a, -A.a)) return 'Der Betrag stimmt. Vorzeichen: Liegt \\(P\\) höher oder tiefer, als es die ungespiegelte Kurve verlangt?';
          return 'Setz \\(u\\), \\(v\\) und die Koordinaten von \\(P\\) in die Gleichung ein — es bleibt eine Gleichung für \\(a\\).'; },
        loesung: function(A){
          var kern = A.typ === 'wurzel' ? 'a \\cdot \\sqrt{' + tz(A.d) + '}' : A.typ === 'hyp' ? '\\dfrac{a}{' + tz(A.d) + '}' : 'a \\cdot ' + kl(A.d) + '^3';
          return tz(A.yp) + ' = ' + kern + plus(A.v) + ' \\qquad \\Rightarrow ' + tz(A.yp - A.v) + ' = ' + tz(A.fd) + '\\,a \\qquad \\Rightarrow a = ' + tz(A.a); } },

      'graf-gleichung': { felder: ['a', 'u', 'v'], muster: 'a = {a}   u = {u}   v = {v}', fenster: [-4, 4, -4, 4],
        neu: function(){
          for (;;){
            var typ = zufall(['wurzel', 'hyp', 'kub']), a = zufall(typ === 'kub' ? [-1, -0.5, 0.5, 1, 2, -2] : [-2, -1, -0.5, 0.5, 2, 1]), u = zufall(bereich(-2, 2)), v = zufall(bereich(-2, 2));
            if (Math.abs(a + v) > 3.6 || Math.abs(v - a) > 3.6 || (u === 0 && v === 0 && a === 1)) continue;
            return { typ: typ, a: a, u: u, v: v, schluessel: [fkey(typ, a, u, v)],
              text: 'Gezeichnet ist \\(y = ' + (typ === 'wurzel' ? 'a\\sqrt{x - u} + v' : typ === 'hyp' ? '\\dfrac{a}{x - u} + v' : 'a(x - u)^3 + v') + '\\). Bestimme \\(a\\), \\(u\\) und <span style="white-space:nowrap">\\(v\\).</span> (Die markierten Punkte liegen auf Gitterpunkten oder auf halben Kästchen.)' };
          } },
        bild: function(A, K){ asymptoten(K, A.typ, A.u, A.v); zeichneTrafo(K, A.typ, A.a, A.u, A.v, false, 'kurve');
          if (A.typ !== 'hyp') K.punkt(A.u, A.v, 'p-pkt');
          K.punkt(A.u + 1, A.a + A.v, 'p-f'); if (A.typ !== 'wurzel') K.punkt(A.u - 1, -A.a + A.v, 'p-f'); },
        fehler: function(A){ var f = [];
          if (A.u !== 0) f.push([{ a: String(A.a), u: String(-A.u), v: String(A.v) }, 'selbst']);
          f.push([{ a: String(-A.a), u: String(A.u), v: String(A.v) }, 'Vorzeichen']);
          f.push([{ a: String(A.a + (A.a === -0.5 ? 2 : 1)), u: String(A.u), v: String(A.v) }, 'Schritt']);
          return f; },
        pruefen: function(A, e){
          var uv = gl(e.u, A.u) && gl(e.v, A.v);
          if (uv && gl(e.a, A.a)) return null;
          if (!uv){
            if (gl(e.u, -A.u) && gl(e.v, A.v)) return '\\(u\\) ist die Verschiebung selbst: nach rechts positiv, nach links negativ.';
            return A.typ === 'hyp' ? 'Zuerst \\(u\\) und \\(v\\): Die gestrichelten Asymptoten kreuzen sich bei \\((u \\mid v)\\).' : 'Zuerst \\(u\\) und \\(v\\): Der schwarze Punkt ist aus \\((0 \\mid 0)\\) entstanden und liegt bei \\((u \\mid v)\\).'; }
          if (gl(e.a, -A.a)) return 'Verschiebung und Betrag von \\(a\\) stimmen. Vorzeichen: ' + (A.typ === 'hyp'
            ? 'Liegt der Ast rechts von der senkrechten Asymptote über oder unter der waagrechten?'
            : 'Geht die Kurve vom Punkt \\((u \\mid v)\\) aus nach rechts hinauf oder hinunter?');
          return 'Die Verschiebung stimmt. Für \\(a\\): Geh von ' + (A.typ === 'hyp' ? 'der Kreuzung der Asymptoten' : '\\((u \\mid v)\\)') + ' einen Schritt nach rechts — um wie viel liegt der blaue Punkt dort höher oder tiefer?'; },
        loesung: function(A){ return 'a = ' + tz(A.a) + ',\\ u = ' + tz(A.u) + ',\\ v = ' + tz(A.v) + ': \\quad y = ' + ttex(A.typ, A.a, A.u, A.v); } },

      /* ── Kapitel 4 ───────────────────────────────────────────── */
      'schnitt-parabeln': { felder: ['x1', 'x2', 'y'], muster: 'x₁ = {x1}   x₂ = {x2}   y beim grösseren x: {y}',
        eingabe: function(A){ return { x1: String(A.r1), x2: String(A.r2), y: String(A.y) }; },
        neu: function(){
          for (;;){
            var r1 = zufall(bereich(-4, 3)), r2 = zufall(bereich(-3, 4)), b1 = zufall(bereich(-3, 3)), c1 = zufall(bereich(-5, 5));
            if (r1 >= r2 || r1 === -r2 || r1 === 0 || r2 === 0) continue;
            var b2 = b1 + 2 * (r1 + r2), c2 = c1 - 2 * r1 * r2;
            if (Math.abs(b2) > 8 || Math.abs(c2) > 14) continue;
            var y = r2 * r2 + b1 * r2 + c1, yk = r1 * r1 + b1 * r1 + c1;
            if (y === yk) continue;
            return { r1: r1, r2: r2, b1: b1, c1: c1, b2: b2, c2: c2, y: y, yk: yk, schluessel: [pkey(qkey(1, b1, c1), qkey(-1, b2, c2))],
              text: 'Berechne die Schnittstellen von \\(f(x) = ' + quad(1, b1, c1) + '\\) und \\(g(x) = ' + quad(-1, b2, c2) + '\\) und den \\(y\\)-Wert des Schnittpunkts mit dem grösseren \\(x\\).' };
          } },
        fehler: function(A){ return [[{ x1: String(-A.r1), x2: String(-A.r2), y: String(A.y) }, 'Probe'],
                                     [{ x1: String(A.r1), x2: String(A.r2), y: String(A.yk) }, 'kleineren'],
                                     [{ x1: String(A.r1), x2: String(A.r2), y: String(A.y + (A.y + 1 === A.yk ? 2 : 1)) }, 'stimmen']]; },
        pruefen: function(A, e){
          var nOk = paar(e.x1, e.x2, A.r1, A.r2);
          if (nOk && gl(e.y, A.y)) return null;
          if (!nOk){
            if (paar(e.x1, e.x2, -A.r1, -A.r2)) return 'Mach die Probe: Setz deine \\(x\\) in beide Terme ein — kommt beide Male dasselbe heraus? Achte auf die Vorzeichen beim Lösen.';
            return 'Gleichsetzen, alles auf eine Seite bringen, durch den gemeinsamen Faktor teilen und die quadratische Gleichung lösen.'; }
          if (gl(e.y, A.yk)) return 'Das ist der \\(y\\)-Wert beim kleineren \\(x\\). Gefragt ist der beim grösseren.';
          return 'Die Schnittstellen stimmen. Für \\(y\\): das grössere \\(x\\) in \\(f\\) oder \\(g\\) einsetzen.'; },
        loesung: function(A){ return quad(2, A.b1 - A.b2, A.c1 - A.c2) + ' = 0 \\qquad \\Rightarrow ' + quad(1, (A.b1 - A.b2) / 2, (A.c1 - A.c2) / 2) + ' = 0 \\qquad \\Rightarrow x_1 = ' + tz(A.r1) + ',\\ x_2 = ' + tz(A.r2) + '; \\qquad S_2(' + tz(A.r2) + ' \\mid ' + tz(A.y) + ')'; } },

      /* Zwei Bauarten: Parabel gegen Gerade (zwei Abschnittsgrenzen) und — in rund jedem dritten Wurf — Hyperbel a/x
         gegen Gerade x − c: Dort teilt auch die Definitionslücke 0 die x-Achse, die Lösungsmenge ist eine Vereinigung. */
      'ungleichung': { felder: ['art', 'a', 'b', 'rand'], muster: 'Lösung: {art:alle x zwischen den Grenzen|alle x ausserhalb der Grenzen};   Grenzen {a} und {b};   {rand:die Grenzen gehören dazu|die Grenzen gehören nicht dazu}',
        eingabe: function(A){ return { art: A.art, a: String(A.r1), b: String(A.r2), rand: A.rand }; },
        neu: function(){
          for (;;){
            var rel = zufall(['\\lt', '\\gt', '\\leq', '\\geq']), kleiner = rel === '\\lt' || rel === '\\leq', zu = rel === '\\leq' || rel === '\\geq';
            if (Math.random() < 0.34){
              var p1 = zufall(bereich(-5, -1)), p2 = zufall(bereich(1, 5));
              if (p1 === -p2) continue;
              var ah = -p1 * p2, c = p1 + p2;      // ah/x = x − c  ⇔  x² − c·x − ah = 0 mit den Lösungen p1 < 0 < p2
              return { luecke: true, r1: p1, r2: p2, ah: ah, c: c, rel: rel, ueber: !kleiner, zu: zu,
                art: kleiner ? LART[3] : LART[2], rand: zu ? LRAND[0] : LRAND[1],
                muster: 'Schnittstellen x₁ = {a} und x₂ = {b} (x₁ ist die kleinere);   Lösung: alle x {art:' + LART.join('|') + '};   {rand:' + LRAND.join('|') + '}',
                schluessel: [pkey(fkey('hyp', ah, 0, 0), lkey(1, -c))],
                text: 'Für welche \\(x\\) gilt \\(\\dfrac{' + ah + '}{x} ' + rel + ' ' + lin(1, -c) + '\\)? Denk an die Definitionslücke.' };
            }
            var s = zufall([1, -1]), r1 = zufall(bereich(-5, 4)), r2 = zufall(bereich(-4, 5)), q = zufall(bereich(-4, 4));
            if (r1 >= r2 || r1 === -r2) continue;
            var m = s * (r1 + r2), C = q + s * r1 * r2;
            if (Math.abs(m) > 6 || Math.abs(C) > 20) continue;
            var innen = (s === 1) === kleiner;
            return { s: s, r1: r1, r2: r2, m: m, q: q, C: C, rel: rel, innen: innen, zu: zu,
              art: innen ? 'alle x zwischen den Grenzen' : 'alle x ausserhalb der Grenzen', rand: zu ? 'die Grenzen gehören dazu' : 'die Grenzen gehören nicht dazu',
              schluessel: [pkey(qkey(s, 0, C), lkey(m, q))],
              text: 'Für welche \\(x\\) gilt \\(' + quad(s, 0, C) + ' ' + rel + ' ' + lin(m, q) + '\\)?' };
          } },
        fehler: function(A){
          if (A.luecke){
            var falschR = A.zu ? LRAND[1] : LRAND[0];
            return [[{ art: LART[0], a: String(A.r1), b: String(A.r2), rand: A.rand }, 'eine Lücke'],
                    [{ art: A.ueber ? LART[3] : LART[2], a: String(A.r1), b: String(A.r2), rand: A.rand }, 'vier Abschnitte'],
                    [{ art: A.art, a: String(A.r1), b: String(A.r2), rand: falschR }, 'Zeichen'],
                    [{ art: A.art, a: String(-A.r1), b: String(-A.r2), rand: A.rand }, 'multiplizieren']];
          }
          var andere = A.innen ? 'alle x ausserhalb der Grenzen' : 'alle x zwischen den Grenzen', anderR = A.zu ? 'die Grenzen gehören nicht dazu' : 'die Grenzen gehören dazu';
          return [[{ art: andere, a: String(A.r1), b: String(A.r2), rand: A.rand }, 'Testwert'],
                  [{ art: A.art, a: String(A.r1), b: String(A.r2), rand: anderR }, 'Zeichen'],
                  [{ art: A.art, a: String(-A.r1), b: String(-A.r2), rand: A.rand }, 'Schnittstellen']]; },
        pruefen: function(A, e){
          var gOk = paar(e.a, e.b, A.r1, A.r2);
          if (gOk && e.art === A.art && e.rand === A.rand) return null;
          if (A.luecke){
            if (!gOk) return 'Die Schnittstellen: beide Seiten gleichsetzen, mit \\(x\\) multiplizieren und die quadratische Gleichung lösen. Mach die Probe durch Einsetzen.';
            if (e.art === LART[0] || e.art === LART[1]) return 'Die Schnittstellen stimmen. Aber bei \\(x = 0\\) hat \\(\\dfrac{' + A.ah + '}{x}\\) eine Lücke: Dort kann die Lage wechseln, ohne dass sich die Graphen schneiden. Nimm je einen Testwert links und rechts von \\(0\\).';
            if (e.art !== A.art) return 'Die Schnittstellen stimmen, und die Lücke bei \\(0\\) ist berücksichtigt. Das gibt vier Abschnitte: Nimm in jedem einen Testwert und setz ihn auf beiden Seiten ein.';
            return 'Schnittstellen und Abschnitte stimmen. Schau auf das Zeichen: Lässt es Gleichheit zu? Dann gehören die Schnittstellen dazu — die Lücke bei \\(0\\) nie.';
          }
          if (!gOk) return 'Die Grenzen sind die Schnittstellen: beide Seiten gleichsetzen und die quadratische Gleichung lösen. Mach die Probe durch Einsetzen.';
          if (e.art !== A.art) return 'Die Grenzen stimmen. Nimm einen Testwert zwischen den Grenzen und setz ihn auf beiden Seiten ein: Stimmt die Ungleichung dort?';
          return 'Grenzen und Bereich stimmen. Schau auf das Zeichen: Sind an den Schnittstellen beide Seiten gleich — und lässt das Zeichen Gleichheit zu?'; },
        loesung: function(A){
          var l = A.zu ? '[' : ']', r = A.zu ? ']' : '[';
          if (A.luecke) return '\\text{Schnittstellen } {' + tz(A.r1) + '} \\text{ und } ' + tz(A.r2) + ', \\text{ Lücke bei } 0: \\qquad \\mathbb{L} = ' +
            (A.ueber ? '\\,]{-}\\infty;\\, ' + tz(A.r1) + r + ' \\,\\cup\\, ]0;\\, ' + tz(A.r2) + r
                     : '\\,' + l + '{' + tz(A.r1) + '}' + ';\\, 0[ \\,\\cup\\, ' + l + tz(A.r2) + ';\\, \\infty[');
          return '\\text{Schnittstellen } {' + tz(A.r1) + '} \\text{ und } {' + tz(A.r2) + '}: \\qquad \\mathbb{L} = ' +
            (A.innen ? '\\,' + l + '{' + tz(A.r1) + '}' + ';\\, ' + tz(A.r2) + r : '\\,]{-}\\infty;\\, ' + tz(A.r1) + r + ' \\cup ' + l + tz(A.r2) + ';\\, \\infty['); } },

      /* Nur Gleichungen, die sich nicht nach x auflösen lassen: x³ oder 2^x gegen die fallende Gerade q − x,
         2^x gegen die fallende Hyperbel q/x (für x > 0). Tabelle mit Step 1 (grob) oder Step 0.1 (verfeinert). */
      'einkreisen': { felder: ['a', 'b'], muster: 'zwischen {a} und {b}',
        eingabe: function(A){ return { a: String(A.lo), b: String(A.hi) }; },
        neu: function(){
          for (;;){
            var typ = zufall(['kub', 'exp', 'exph']), st = zufall([1, 0.1]);
            var q = zufall(typ === 'kub' ? bereich(3, 29) : typ === 'exp' ? bereich(4, 19) : bereich(3, 40));
            var f = typ === 'kub' ? GRUND.kub.f : GRUND.exp.f, g = typ === 'exph' ? function(x){ return q / x; } : function(x){ return q - x; };
            var lo = 0.01, hi = 6, k;
            for (k = 0; k < 60; k++){ var mi = (lo + hi) / 2; if (f(mi) - g(mi) < 0) lo = mi; else hi = mi; }
            var r1 = function(y){ return Math.round(y * 10) / 10; }, r3 = function(y){ return Math.round(y * 1000) / 1000; };
            var a = st === 1 ? Math.floor(lo) : Math.floor(lo * 10) / 10, unten = typ === 'exph' ? st : 0;
            var start = r1(a - zufall([1, 2]) * st), xs = [], i;
            if (start < unten) start = a;
            if (start < unten) continue;
            for (i = 0; i < 4; i++) xs.push(r1(start + st * i));
            var fs = xs.map(function(x){ return r3(f(x)); }), gs = xs.map(function(x){ return r3(g(x)); }), ia = xs.indexOf(a);
            if (ia < 0 || !(fs[ia] < gs[ia]) || !(fs[ia + 1] > gs[ia + 1])) continue;      // der Wechsel muss in den gerundeten Werten eindeutig sein
            return { typ: typ, q: q, st: st, lo: a, hi: xs[ia + 1], xs: xs,
              schluessel: [typ === 'exph' ? pkey(fkey('exp', 1, 0, 0), fkey('hyp', q, 0, 0)) : pkey(fkey(typ, 1, 0, 0), lkey(-1, q))],
              text: '\\(f(x) = ' + (typ === 'kub' ? 'x^3' : '2^x') + '\\) steigt, \\(g(x) = ' + (typ === 'exph' ? '\\dfrac{' + q + '}{x}' : q + ' - x') + '\\) fällt' + (typ === 'exph' ? ' (für \\(x \\gt 0\\))' : '') + '. Zwischen welchen zwei Stellen der Tabelle liegt die Schnittstelle?'
                + ' \\[\\begin{array}{c|cccc} x & ' + xs.map(tz).join(' & ') + ' \\\\ \\hline f(x) & ' + fs.map(tz).join(' & ') + ' \\\\ g(x) & ' + gs.map(tz).join(' & ') + ' \\end{array}\\]' };
          } },
        fehler: function(A){ var i = A.xs.indexOf(A.lo), f = [];
          if (i >= 1) f.push([{ a: String(A.xs[i - 1]), b: String(A.lo) }, 'kleiner']);
          if (i + 2 <= 3) f.push([{ a: String(A.hi), b: String(A.xs[i + 2]) }, 'grösser']);
          return f; },
        pruefen: function(A, e){
          var a = Math.min(e.a, e.b), b = Math.max(e.a, e.b);
          if (gl(a, A.lo) && gl(b, A.hi)) return null;
          if (b <= A.lo + 1e-9) return 'An diesen Stellen ist \\(f\\) noch kleiner als \\(g\\). Geh in der Tabelle nach rechts, bis \\(f\\) grösser wird als \\(g\\).';
          if (a >= A.hi - 1e-9) return 'An diesen Stellen ist \\(f\\) schon grösser als \\(g\\). Geh in der Tabelle nach links, bis \\(f\\) kleiner ist als \\(g\\).';
          return 'Such die zwei benachbarten Spalten, zwischen denen \\(f\\) von «kleiner als \\(g\\)» zu «grösser als \\(g\\)» wechselt.'; },
        loesung: function(A){ return '\\text{Bei } ' + tz(A.lo) + ' \\text{ ist } f \\lt g, \\qquad \\text{bei } ' + tz(A.hi) + ' \\text{ ist } f \\gt g: \\qquad \\text{Die Schnittstelle liegt dazwischen.}'; } },

      /* ── Kapitel 5 ───────────────────────────────────────────── */
      'zaun': { felder: ['x', 'w'], muster: 'beste Seite x = {x};   grösste Fläche = {w}',
        neu: function(){
          var art = zufall(['wand', 'wand', 'rinne', 'gerade', 'gerade', 'trenn']), L, m, text, x, w, f1;
          if (art === 'gerade'){
            var p = zufall([[8, 1], [10, 1], [8, 2], [12, 2], [12, 3], [6, 1], [10, 2], [14, 1], [16, 2], [18, 3], [8, 0.5], [10, 0.5],
                            [12, 1], [16, 1], [20, 1], [20, 2], [24, 2], [24, 3], [16, 4], [20, 4], [12, 0.5], [6, 0.5]]); L = p[0]; m = p[1];
            text = 'Ein Rechteck hat eine Ecke im Ursprung, zwei Seiten auf den Achsen und die gegenüberliegende Ecke auf der Geraden \\(y = ' + L + ' - ' + (m === 1 ? '' : tz(m)) + 'x\\) (im ersten Quadranten). Für welche Breite \\(x\\) ist seine Fläche am grössten, und wie gross ist sie?';
          } else if (art === 'trenn'){
            L = zufall([24, 36, 48, 60, 72, 84, 96, 120]); m = 3;
            text = 'Mit \\(' + L + '\\) m Zaun wird an einer Hauswand ein rechteckiges Gehege abgesteckt und durch einen Zaun senkrecht zur Wand in zwei Teile getrennt; an der Wand braucht es keinen Zaun. \\(x\\) ist die Länge der drei Zaunstücke senkrecht zur Wand (in m). Für welches \\(x\\) ist die Fläche am grössten, und wie gross ist sie (in m²)?';
          } else {
            L = art === 'wand' ? zufall([20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 60, 64, 68, 72, 76, 80, 84, 88, 92, 100, 120]) : zufall([16, 20, 24, 28, 32, 36, 44, 48, 56, 64, 72]); m = 2;
            text = art === 'wand'
              ? 'Mit \\(' + L + '\\) m Zaun wird an einer Hauswand ein rechteckiges Gehege abgesteckt; an der Wand braucht es keinen Zaun. \\(x\\) ist die Seite senkrecht zur Wand (in m). Für welches \\(x\\) ist die Fläche am grössten, und wie gross ist sie (in m²)?'
              : 'Ein \\(' + L + '\\) cm breiter Blechstreifen wird auf beiden Seiten um \\(x\\) cm senkrecht hochgebogen; es entsteht eine Rinne mit rechteckigem Querschnitt. Für welches \\(x\\) ist die Querschnittsfläche am grössten, und wie gross ist sie (in cm²)?';
          }
          x = L / (2 * m); w = L * L / (4 * m); f1 = L / m;
          return { art: art, L: L, m: m, x: x, w: w, f1: f1, schluessel: ['A:' + tz(L) + ':' + tz(m)], text: text }; },
        fehler: function(A){ return [[{ x: String(A.f1), w: '0' }, 'Nullstelle'], [{ x: String(A.x), w: String(A.w + 1) }, 'stimmt'], [{ x: String(A.x + 1), w: String(A.w) }, 'Zielfunktion']]; },
        pruefen: function(A, e){
          if (gl(e.x, A.x) && gl(e.w, A.w)) return null;
          if (gl(e.x, A.f1)) return 'Bei diesem \\(x\\) ist die zweite Seite null — das ist eine Nullstelle der Zielfunktion, nicht ihr höchster Punkt. Wo liegt der Scheitel zwischen den Nullstellen?';
          if (gl(e.x, A.x)) return 'Die Stelle stimmt. Für die Fläche: \\(x\\) in die Zielfunktion einsetzen — beide Seiten ausrechnen und multiplizieren.';
          return 'Stell die Zielfunktion \\(A(x) = x \\cdot (\\ldots)\\) auf. Ihre Nullstellen liest du an den Faktoren ab; der Scheitel liegt in der Mitte dazwischen.'; },
        loesung: function(A){ return 'A(x) = x(' + A.L + ' - ' + (A.m === 1 ? '' : tz(A.m)) + 'x); \\qquad \\text{Nullstellen } 0 \\text{ und } ' + tz(A.f1) + ' \\qquad \\Rightarrow x = ' + tz(A.x) + '; \\qquad A(' + tz(A.x) + ') = ' + tz(A.x) + ' \\cdot ' + tz(A.L - A.m * A.x) + ' = ' + tz(A.w); } },

      'nebenbedingung': { felder: ['p', 'k'], muster: 'A(x) = x · ( {p} − {k} · x )',
        neu: function(){
          var art = zufall(['wand', 'frei', 'trenn', 'freitrenn']), L = zufall(art === 'freitrenn' ? [24, 36, 48, 60, 72, 84] : [18, 24, 30, 36, 42, 48, 54, 66, 72, 90]);
          var p = art === 'frei' || art === 'freitrenn' ? L / 2 : L, k = art === 'wand' ? 2 : art === 'frei' ? 1 : art === 'trenn' ? 3 : 1.5;
          var text = { wand: 'Mit \\(' + L + '\\) m Zaun wird an einer Mauer ein Rechteck abgesteckt; die Mauerseite bleibt frei.',
            frei: 'Mit \\(' + L + '\\) m Zaun wird auf freiem Feld ein Rechteck rundum eingezäunt.',
            trenn: 'Mit \\(' + L + '\\) m Zaun wird an einer Mauer ein Rechteck abgesteckt (die Mauerseite bleibt frei) und durch einen Zaun senkrecht zur Mauer in zwei Teile getrennt.',
            freitrenn: 'Mit \\(' + L + '\\) m Zaun wird auf freiem Feld ein Rechteck rundum eingezäunt und durch einen Zaun parallel zur Seite \\(x\\) in zwei Teile getrennt.' }[art];
          var f = art === 'wand' ? [[L, 1, 'Zaunstücke']] : art === 'frei' ? [[L, 1, 'zweimal'], [L, 2, 'zweimal']] : art === 'trenn' ? [[L, 2, 'Trennzaun']] : [[L, 3, 'zweimal'], [L / 2, 1, 'Trennzaun']];
          return { art: art, L: L, p: p, k: k, f: f, schluessel: ['A:' + tz(p) + ':' + tz(k)],
            text: text + ' \\(x\\) ist die Länge ' + (art === 'wand' || art === 'trenn' ? 'der Seiten senkrecht zur Mauer' : 'einer Seite') + ' in m, \\(y\\) die andere Seite. Stell die Zielfunktion für die Fläche auf.' }; },
        fehler: function(A){ return A.f.map(function(e){ return [{ p: String(e[0]), k: String(e[1]) }, e[2]]; }); },
        pruefen: function(A, e){
          if (gl(e.p, A.p) && gl(e.k, A.k)) return null;
          var nb = { wand: '2x + y = ' + A.L, frei: '2x + 2y = ' + A.L, trenn: '3x + y = ' + A.L, freitrenn: '3x + 2y = ' + A.L }[A.art];
          if (A.art === 'wand') return 'Zähl die Zaunstücke: Wie viele haben die Länge \\(x\\), wie viele die Länge \\(y\\)? Schreib die Nebenbedingung auf und löse sie nach \\(y\\) auf.';
          if (A.art === 'frei') return 'Rundum heisst: Jede Seitenlänge kommt zweimal vor. Schreib die Nebenbedingung auf und löse sie nach \\(y\\) auf — dabei wird alles halbiert.';
          if (A.art === 'trenn') return 'Vergiss den Trennzaun nicht: Zähl alle Zaunstücke der Länge \\(x\\). Dann die Nebenbedingung nach \\(y\\) auflösen.';
          return 'Zähl die Zaunstücke: Der Trennzaun hat die Länge \\(x\\), und \\(y\\) kommt zweimal vor. Beim Auflösen nach \\(y\\) wird alles halbiert. (Zur Kontrolle: Die Nebenbedingung hat die Form \\(\\ldots x + \\ldots y = ' + A.L + '\\).)'; },
        loesung: function(A){
          var nb = { wand: '2x + y = ' + A.L, frei: '2x + 2y = ' + A.L, trenn: '3x + y = ' + A.L, freitrenn: '3x + 2y = ' + A.L }[A.art];
          return nb + ' \\qquad \\Rightarrow y = ' + tz(A.p) + ' - ' + (A.k === 1 ? '' : tz(A.k)) + 'x \\qquad \\Rightarrow A(x) = x(' + tz(A.p) + ' - ' + (A.k === 1 ? '' : tz(A.k)) + 'x)'; } },

      'tabelle-extremum': { felder: ['a', 'b'], muster: 'zwischen {a} und {b}',
        eingabe: function(A){ return { a: String(A.lo), b: String(A.hi) }; },
        neu: function(){
          for (;;){
            var a = 2 * zufall(bereich(5, 12)), b = a + 2 * zufall(bereich(0, 8)), V = function(x){ return x * (a - 2 * x) * (b - 2 * x); };
            var start = zufall([1, 1, 2, 3]), xs = [], vs = [], i, best = 0;
            for (i = 0; i < 4; i++){ xs.push(start + i); vs.push(V(start + i)); }
            if (xs[3] >= a / 2) continue;
            for (i = 1; i < 4; i++) if (vs[i] > vs[best]) best = i;
            if (best === 0 || best === 3) continue;
            if (vs.filter(function(v){ return v === vs[best]; }).length > 1) continue;      // kein Gleichstand beim grössten Wert
            return { a: a, b: b, start: start, xs: xs, vs: vs, best: best, lo: xs[best - 1], hi: xs[best + 1], schluessel: ['M:' + a + ':' + b],
              text: 'Aus einem Karton von \\(' + a + '\\) cm auf \\(' + b + '\\) cm werden an den Ecken Quadrate der Seite \\(x\\) weggeschnitten und die Ränder hochgeklappt: \\(V(x) = x(' + a + ' - 2x)(' + b + ' - 2x)\\). Zwischen welchen zwei Stellen der Tabelle liegt das grösste Volumen sicher?'
                + ' \\[\\begin{array}{c|cccc} x & ' + xs.join(' & ') + ' \\\\ \\hline V(x) & ' + vs.join(' & ') + ' \\end{array}\\]' };
          } },
        fehler: function(A){ return [[{ a: String(A.xs[A.best]), b: String(A.hi) }, 'davor'], [{ a: String(A.lo), b: String(A.xs[A.best]) }, 'danach']]; },
        pruefen: function(A, e){
          var a = Math.min(e.a, e.b), b = Math.max(e.a, e.b), m = A.xs[A.best];
          if (gl(a, A.lo) && gl(b, A.hi)) return null;
          if (gl(a, m) && gl(b, A.hi)) return 'Der grösste Tabellenwert steht bei \\(' + m + '\\). Der höchste Punkt der Kurve kann aber auch knapp davor liegen: Die Tabelle zeigt nur, dass die Werte davor noch steigen.';
          if (gl(a, A.lo) && gl(b, m)) return 'Der grösste Tabellenwert steht bei \\(' + m + '\\). Der höchste Punkt der Kurve kann aber auch knapp danach liegen: Die Tabelle zeigt nur, dass die Werte danach wieder fallen.';
          return 'Such den grössten Wert in der Tabelle. Sicher ist nur: Der höchste Punkt liegt zwischen seinen beiden Nachbarn.'; },
        loesung: function(A){ return '\\text{Grösster Tabellenwert bei } ' + A.xs[A.best] + '. \\qquad \\text{Das Maximum liegt zwischen } \\qquad \\text{den Nachbarn } ' + A.lo + ' \\text{ und } ' + A.hi + '.'; } }
    };

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false, gestellt = [];
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie'), bild = box.querySelector('.ue-bild');
      function neu(){
        // Trifft der Wurf eine feste Aufgabe (FEST) oder eine der letzten vier dieser Serie, wird neu gewürfelt.
        var v = 0;
        do { A = T.neu(); v++; } while (v < 80 && (gesperrt(A) || gestellt.indexOf(A.schluessel.join('#')) >= 0));
        gestellt.push(A.schluessel.join('#')); if (gestellt.length > 4) gestellt.shift();
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = A.muster || T.muster;      // ein Typ mit wechselnden Feldern nennt sein Muster je Aufgabe
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="decimal" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">';
            return '<select aria-label="' + f + '" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        if (bild && T.bild){
          while (bild.firstChild) bild.removeChild(bild.firstChild);
          var fe = T.fenster;
          bild.setAttribute('viewBox', '0 0 170 170');
          T.bild(A, Achsen(bild, { w: 170, h: 170, x0: fe[0] - 0.4, x1: fe[1] + 0.4, y0: fe[2] - 0.4, y1: fe[3] + 0.4, r: 3.5, pfeil: 6, xm: [1], ym: [1] }));
        }
        setzen(auf);
      }
      function pruefen(){
        if (geloest) return;   // nach ✓ zählt erst die nächste Aufgabe
        var e = {}, leer = false, kaputt = false, komma = false;
        ein.querySelectorAll('select').forEach(function(w){ e[w.dataset.f] = w.value; if (!w.value) leer = true; });
        ein.querySelectorAll('input').forEach(function(i){
          var r = lesen(i.value); e[i.dataset.f] = r.wert;
          if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; if (r.komma) komma = true;
          i.classList.toggle('falsch', !r.leer && isNaN(r.wert)); });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = ein.querySelector('select') ? 'Wähle aus und fülle alle Felder aus.' : 'Fülle alle Felder aus.'; return; }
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
          // Die Lösung bricht an «\qquad» um: je Stück eine eigene Formel, statt einer langen Zeile, die auf dem Handy winzig würde.
          rueck.innerHTML = f + (versuche >= 2 ? ' <details class="ue-loes"><summary>Lösung</summary>'
            + T.loesung(A).split('\\qquad ').map(function(t){ return '<span class="nb">\\(' + t + '\\)</span>'; }).join(' ') + '</details>' : '');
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
     <svg class="mini" data-fenster="x0,x1,y0,y1" data-punkte="x,y;…" data-titel data-xname data-yname data-xm data-ym>
       data-g="typ,a,u,v[,s];…"   Graph von a·f(x − u) + v, typ aus GRUND (s = 1: an der y-Achse gespiegelt); die zweite Kurve in Tinte
       data-q="a,b,c;…"           Graph von a·x² + b·x + c (a = 0: Gerade), mit data-von/data-bis nur ein Stück
       data-asym="x=1;y=-2"       gestrichelte Asymptoten      data-band="a,b"   grüner Lösungsbereich auf der x-Achse */
  document.querySelectorAll('svg.mini:not(.ue-bild)').forEach(function(svg){
    var D = svg.dataset, fe = (D.fenster || '-5,5,-5,5').split(',').map(Number);
    var w = 150, h = 150 * (fe[3] - fe[2]) / (fe[1] - fe[0]);
    if (D.hoehe) h = +D.hoehe;
    svg.setAttribute('viewBox', '0 0 150 ' + h.toFixed(1)); svg.setAttribute('role', 'img');
    var K = Achsen(svg, { w: w, h: h, x0: fe[0], x1: fe[1], y0: fe[2], y1: fe[3], r: 3, sx: D.sx ? +D.sx : 1, sy: D.sy ? +D.sy : 1,
      xm: D.xm ? D.xm.split(',').map(Number) : [1], ym: D.ym ? D.ym.split(',').map(Number) : [1], pfeil: 6, xname: D.xname, yname: D.yname });
    var von = D.von == null ? null : +D.von, bis = D.bis == null ? null : +D.bis;
    if (D.band){ var bd = D.band.split(',').map(Number); K.strecke(bd[0], 0, bd[1], 0, 'wbalken'); }
    if (D.asym) D.asym.split(';').forEach(function(s){ var p = s.split('='), c = +p[1];
      if (p[0] === 'x') K.strecke(c, fe[2], c, fe[3], 'asym'); else K.strecke(fe[0], c, fe[1], c, 'asym'); });
    if (D.g) D.g.split(';').forEach(function(s, i){ var q = s.split(',');
      zeichneTrafo(K, q[0], +q[1], +q[2], +q[3], q[4] === '1', 'kurve' + (i ? ' g2' : '')); });
    if (D.q) D.q.split(';').forEach(function(s, i){ var q = s.split(',').map(Number);
      K.kurve(function(x){ return q[0] * x * x + q[1] * x + q[2]; }, 'kurve' + (i || D.g ? ' g2' : ''), von, bis); });
    if (D.punkte) D.punkte.split(';').forEach(function(s){ var q = s.split(',').map(Number); K.punkt(q[0], q[1], 'p-pkt'); });
    if (D.titel) el(svg, 'text', { x: 6, y: 14, 'class': 'mini-titel' }, D.titel);
    if (!svg.getAttribute('aria-label')) svg.setAttribute('aria-label', 'Koordinatensystem' + (D.titel ? ' ' + D.titel : '') + ' zur Aufgabe');
  });
})();
</script>
