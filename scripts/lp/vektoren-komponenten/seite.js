<script>
/* Leitprogramm Vektoren: Begriff und Komponenten — Simulationen mit Aufgabenleiste und ziehbaren Pfeilen,
   Übungen mit Rückmeldung, Minigrafen. Notation wie auf Themenseite SP 4.3a:
   Vektor mit Pfeil, Komponenten a₁, a₂ (a₃) als Spalte; Punkt A(x | y) in einer Zeile; Ortsvektor r_A,
   Verbindungsvektor AB = r_B − r_A; Betrag |a|; Polarform (r; φ), φ in Grad gegen die positive x-Achse.
   Achsen, Leiste und Übungsgerüst wie im Leitprogramm Funktionen: Graphen und Transformationen
   (scripts/lp/funktionen-transformationen/seite.js); neu sind Pfeile und Griffe (Maus, Finger, Pfeiltasten).
   Eine Farbe, eine Bedeutung (HOWTO-leitprogramme §15, gleich wie in den Clips):
   blau = erster Vektor a und seine Zahlen (s, r) · orange = zweiter Vektor b und seine Zahlen (t, φ) ·
   grün = Ergebnis und Ziel (Summe, Differenz, Vielfaches, Einheitsvektor, Linearkombination) ·
   rot = Fehlerbild · Tinte = Punkte, Komponentenschritte (gestrichelt), Hilfslinien.
   Zahlen mit Dezimalpunkt und echtem Minus. */
(function(){
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  /* Runden vom Betrag aus: Math.round rundet negative Hälften zur Null hin. */
  function runde(n, st){ var p = Math.pow(10, st), r = Math.round(Math.abs(n) * p + 1e-9) / p; return n < 0 && r !== 0 ? -r : r; }
  function z(n){ var r = runde(n, 2); return (r < 0 ? '−' : '') + String(Math.abs(r)); }
  function el(eltern, name, attr, text){
    var e = document.createElementNS(NS, name);
    for (var k in attr) e.setAttribute(k, attr[k]);
    if (text != null) e.textContent = text;
    eltern.appendChild(e); return e;
  }
  function sp(cls, s){ return '<span class="' + cls + '">' + s + '</span>'; }
  /* Formelsatz nacheinander, nie zwei Läufe zugleich auf demselben Kasten (schnelles Ziehen). */
  var satzKette = Promise.resolve();
  function setzen(e){
    if (!(window.MathJax && MathJax.typesetPromise)) return;
    satzKette = satzKette.then(function(){ return MathJax.typesetPromise([e]); }).catch(function(){});
  }
  var gl = function(a, b){ return Math.abs(a - b) < 1e-9; };
  function vgl(u, v){ return gl(u[0], v[0]) && gl(u[1], v[1]); }

  /* ---------- LaTeX-Bausteine ---------- */
  function tz(n){ return isFinite(n) ? String(runde(n, 4)) : String(n); }
  function t2(n){ var r = runde(n, 2); return gl(n, r) ? String(r) : r.toFixed(2); }      // gerundet: zwei Dezimalen mit Endnull («≈ −7.00»)
  function spalte(v, f){ return '\\begin{pmatrix} ' + v.map(f || tz).join(' \\\\ ') + ' \\end{pmatrix}'; }
  function punkt(v){ return '(' + v.map(tz).join(' \\mid ') + ')'; }
  function kl(n){ return n < 0 ? '(' + tz(n) + ')' : tz(n); }
  /* «= 5» oder «≈ 4.47», je nachdem ob die zweite Dezimale den Wert trifft */
  function gleichOderRund(x){ return (gl(x, runde(x, 2)) ? '= ' : '\\approx ') + t2(x); }

  /* ---------- Koordinatensystem mit Pfeilen ---------- */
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
    var griffe = el(svg, 'g', {});        // Griffe zuoberst: bleiben beim Neuzeichnen stehen
    var K = {
      X: X, Y: Y, o: o, griffe: griffe,
      xv: function(px){ return x0 + px / W * (x1 - x0); },
      yv: function(py){ return y0 + (H - py) / H * (y1 - y0); },
      leeren: function(){ while (ebene.firstChild) ebene.removeChild(ebene.firstChild); },
      strecke: function(xa, ya, xb, yb, cls){
        return el(ebene, 'line', { x1: X(xa), y1: Y(ya), x2: X(xb), y2: Y(yb), 'class': cls, 'clip-path': 'url(#' + id + ')' });
      },
      kreis: function(mx, my, r, cls){
        return el(ebene, 'circle', { cx: X(mx), cy: Y(my), r: r * W / (x1 - x0), 'class': cls, 'clip-path': 'url(#' + id + ')' });
      },
      /* Winkelbogen um den Ursprung von 0° bis grad (gegen den Uhrzeigersinn), Radius in Einheiten */
      bogen: function(grad, r, cls){
        if (grad <= 0) return null;
        var R = r * W / (x1 - x0), w = grad * Math.PI / 180, d;
        if (grad >= 359.999) return el(ebene, 'circle', { cx: X(0), cy: Y(0), r: R, 'class': cls });
        d = 'M' + (X(0) + R) + ' ' + Y(0) + ' A' + R + ' ' + R + ' 0 ' + (grad > 180 ? 1 : 0) + ' 0 ' + (X(0) + R * Math.cos(w)).toFixed(2) + ' ' + (Y(0) - R * Math.sin(w)).toFixed(2);
        return el(ebene, 'path', { d: d, 'class': cls });
      },
      text: function(x, y, s, cls, anker, dx, dy){
        return el(ebene, 'text', { x: X(x) + (dx || 0), y: Y(y) + (dy || 0), 'text-anchor': anker || 'middle', 'class': 'p-text ' + cls }, s);
      },
      punkt: function(x, y, cls, text, dx, dy, anker){
        if (x < x0 || x > x1 || y < y0 || y > y1) return;
        el(ebene, 'circle', { cx: X(x), cy: Y(y), r: o.r || 4, 'class': cls });
        if (text){
          var ty = Y(y) + (dy == null ? -8 : dy);
          if (ty < 11) ty = Y(y) + 16; else if (ty > H - 3) ty = Y(y) - 8;
          el(ebene, 'text', { x: X(x) + (dx == null ? 8 : dx), y: ty, 'text-anchor': anker || 'start', 'class': 'p-text ' + cls }, text);
        }
      },
      /* Pfeil von (xa | ya) nach (xb | yb): Schaft bis zum Ansatz der Spitze, Spitze als Dreieck.
         Der Nullvektor ist ein Punkt. */
      pfeil: function(xa, ya, xb, yb, cls){
        var X1 = X(xa), Y1 = Y(ya), X2 = X(xb), Y2 = Y(yb), L = Math.sqrt((X2 - X1) * (X2 - X1) + (Y2 - Y1) * (Y2 - Y1));
        var gp = el(ebene, 'g', { 'class': 'vpfeil ' + cls, 'clip-path': 'url(#' + id + ')' });
        if (L < 0.5){ el(gp, 'circle', { cx: X1, cy: Y1, r: 3.4, 'class': 'kopf' }); return gp; }
        var ux = (X2 - X1) / L, uy = (Y2 - Y1) / L, s = Math.min(o.spitze || 9, L * 0.7), b = s * 0.42;
        el(gp, 'line', { x1: X1, y1: Y1, x2: (X2 - ux * s * 0.8).toFixed(2), y2: (Y2 - uy * s * 0.8).toFixed(2) });
        el(gp, 'polygon', { 'class': 'kopf', points: X2.toFixed(2) + ',' + Y2.toFixed(2) + ' ' + (X2 - ux * s - uy * b).toFixed(2) + ',' + (Y2 - uy * s + ux * b).toFixed(2)
          + ' ' + (X2 - ux * s + uy * b).toFixed(2) + ',' + (Y2 - uy * s - ux * b).toFixed(2) });
        return gp;
      },
      /* Name eines Vektors im Bild: Buchstabe mit Pfeil darüber, davor wahlweise «−», «s·» …
         Der Name sitzt neben der Pfeilmitte, quer zur Pfeilrichtung versetzt (seite = +1 links, −1 rechts). */
      vname: function(xa, ya, xb, yb, vor, buchstabe, cls, seite){
        var X1 = X(xa), Y1 = Y(ya), X2 = X(xb), Y2 = Y(yb), L = Math.sqrt((X2 - X1) * (X2 - X1) + (Y2 - Y1) * (Y2 - Y1));
        if (L < 14) return;
        var nx = -(Y2 - Y1) / L * (seite || 1), ny = (X2 - X1) / L * (seite || 1), fs = o.schrift || 12;
        var breite = vor.length * fs * 0.56, mx = (X1 + X2) / 2 - nx * (fs * 0.95) - (breite + fs * 0.5) / 2, my = (Y1 + Y2) / 2 - ny * (fs * 0.95) + fs * 0.36;
        mx = Math.max(3, Math.min(W - breite - fs, mx)); my = Math.max(fs + 5, Math.min(H - 4, my));
        var t = el(ebene, 'text', { x: mx, y: my, 'class': 'p-text v-name ' + cls });
        if (vor) el(t, 'tspan', {}, vor);
        el(t, 'tspan', { 'class': 'kursiv' }, buchstabe);
        var bx = mx + breite, by = my - fs * 0.86;
        el(ebene, 'path', { 'class': 'v-dach ' + cls, d: 'M' + (bx - 0.5).toFixed(1) + ' ' + by.toFixed(1) + ' h' + (fs * 0.62).toFixed(1) + ' m-2.4 -2 l2.4 2 l-2.4 2' });
      }
    };
    return K;
  }
  /* Klick- oder Tippstelle → Koordinaten im Bild */
  function zuDaten(svg, K, ev, dx, dy){
    var m = svg.getScreenCTM(); if (!m) return null;
    var pt = svg.createSVGPoint(); pt.x = ev.clientX; pt.y = ev.clientY;
    var p = pt.matrixTransform(m.inverse());
    return [K.xv(p.x - (dx || 0)), K.yv(p.y - (dy || 0))];
  }
  /* ---------- Griff: ein ziehbarer Punkt ----------
     Fingergross (unsichtbare Fläche mit Radius 19 von 300 Bildeinheiten: am Handy gut 40 px breit), rastet auf dem Gitter ein,
     bleibt im Bereich [min; max]. Mit Tab erreichbar und mit den Pfeiltasten verschiebbar. */
  var ziehend = 0;      // Anzahl Griffe, die gerade gezogen werden
  function Griff(svg, K, o){
    var g = el(K.griffe, 'g', { 'class': 'griff ' + o.cls, tabindex: '0', role: 'button', 'aria-label': o.name + ' — ziehen oder mit den Pfeiltasten verschieben' });
    var fahne = el(g, 'line', { 'class': 'griff-fahne', x1: 0, y1: 0, x2: 0, y2: 0 }), gi = el(g, 'g', {});
    el(gi, 'circle', { r: 19, 'class': 'griff-flaeche' });
    el(gi, 'circle', { r: 5.2, 'class': 'griff-ring' });
    var st = o.schritt || 1, G = { x: o.x, y: o.y, g: g, x0: o.x, y0: o.y, vx: 0, vy: 0 };
    function lage(){ g.setAttribute('transform', 'translate(' + K.X(G.x).toFixed(2) + ',' + K.Y(G.y).toFixed(2) + ')'); }
    /* Versetzter Griff: Liegt dieser Griff genau unter einem anderen, rückt sein Knopf um 22 Bildeinheiten zur Bildmitte hin
       und hängt an einem kurzen Strich am Punkt. So bleiben beide greifbar (sonst Sackgasse beim Nullvektor). */
    function versatz(an){
      var dx = 0, dy = 0;
      if (an){ dx = K.X(G.x) > 150 ? -22 : 22; dy = K.Y(G.y) > 150 ? -22 : 22; }
      G.vx = dx; G.vy = dy;
      gi.setAttribute('transform', 'translate(' + dx + ',' + dy + ')');
      fahne.setAttribute('x2', dx); fahne.setAttribute('y2', dy); fahne.style.display = an ? '' : 'none';
    }
    G.versetze = function(an){ if (!!an !== !!(G.vx || G.vy) || an) versatz(!!an); };
    G.sichtbar = function(){ return g.style.display !== 'none'; };
    versatz(false);
    function nach(x, y){
      x = Math.max(o.min, Math.min(o.max, Math.round(x / st) * st)); y = Math.max(o.min, Math.min(o.max, Math.round(y / st) * st));
      if (x === G.x && y === G.y) return;
      var ax = G.x, ay = G.y;
      G.x = x; G.y = y;
      if (o.bewegt(G, ax, ay) === false){ G.x = ax; G.y = ay; }
      lage();
    }
    G.setze = function(x, y){ G.x = x; G.y = y; lage(); };
    G.zurueck = function(){ G.setze(G.x0, G.y0); };
    G.zeige = function(an){ g.style.display = an ? '' : 'none'; };
    var zieht = false;
    g.addEventListener('pointerdown', function(ev){ if (!zieht) ziehend++; zieht = true; g.classList.add('zieht'); try { g.setPointerCapture(ev.pointerId); } catch(e){} ev.preventDefault(); });
    g.addEventListener('pointermove', function(ev){ if (!zieht) return; var p = zuDaten(svg, K, ev, G.vx, G.vy); if (p) nach(p[0], p[1]); });
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function(n){ g.addEventListener(n, function(){
      if (!zieht) return;
      zieht = false; ziehend--; g.classList.remove('zieht');
      svg.dispatchEvent(new CustomEvent('griff-los', { bubbles: true }));      // jetzt darf die Leiste ihre Auflösung zeigen
    }); });
    g.addEventListener('touchstart', function(ev){ ev.preventDefault(); }, { passive: false });      // sonst rollt die Seite unter dem Finger
    g.addEventListener('keydown', function(ev){
      var d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[ev.key];
      if (!d) return; ev.preventDefault(); nach(G.x + d[0] * st, G.y + d[1] * st);
    });
    lage(); return G;
  }

  /* Zwei Griffe am selben Punkt: Der untere bekommt den versetzten Knopf. Nicht während eines Zugs umstellen
     (der Knopf bliebe sonst nicht unter dem Finger); nach dem Loslassen ruft «griff-los» die Funktion erneut. */
  function entdecken(unten, oben){
    if (ziehend) return;
    unten.versetze(unten.sichtbar() && oben.sichtbar() && unten.x === oben.x && unten.y === oben.y);
  }

  function regler(fig, weiter){
    var r = {};
    fig.querySelectorAll('input[type=range]').forEach(function(inp){ r[inp.dataset.p] = inp; inp.addEventListener('input', weiter); });
    return r;
  }
  function werte(r){ var w = {}; for (var k in r){ w[k] = +r[k].value; if (!r[k].dataset.eigen) r[k].parentNode.querySelector('.sl-val').textContent = z(w[k]); } return w; }
  function rolle(fig, n){ return fig.querySelector('[data-rolle="' + n + '"]'); }
  function anzeige(r, k, s){ r[k].dataset.eigen = '1'; r[k].parentNode.querySelector('.sl-val').textContent = s; }
  /* Live-Formel: nur neu setzen, wenn sich der Inhalt ändert */
  function formel(fig, html){
    /* Zustand der Schalter als Klasse an der Figur (an-ev, an-su …): Danach richtet das CSS die Höhe der Formelzeile. */
    fig.querySelectorAll('input[data-s]').forEach(function(c){ fig.classList.toggle('an-' + c.dataset.s, c.checked); });
    var f = rolle(fig, 'formel'); if (!f || f.__html === html) return;
    f.__html = html; f.innerHTML = html; setzen(f);
    /* Die Anzeige wächst, aber schrumpft nicht: Bricht die Zeile am Handy einmal um, bleibt der Platz stehen —
       sonst rutscht das Bild beim Ziehen unter dem Finger weg. Bei anderer Breite beginnt die Messung neu. */
    satzKette = satzKette.then(function(){
      var b = f.clientWidth;
      if (f.__breite !== b){ f.__breite = b; f.__hoch = 0; f.style.minHeight = ''; }
      var h = f.offsetHeight;
      if (h > (f.__hoch || 0)){ f.__hoch = h; f.style.minHeight = h + 'px'; }
    });
  }
  function schalter(fig, name){ return fig.querySelector('input[data-s="' + name + '"]'); }

  /* ---------- Aufgabenleiste in der Simulation ----------
     Eine Aufgabe nach der anderen; ✓ sobald der Zustand stimmt. «überspringen» geht immer. Beim Wechsel
     der Aufgabe stehen Regler, Schalter und Griffe wieder auf ihrem Startwert (HOWTO-leitprogramme §15:
     Der Endzustand einer Aufgabe darf die nächste nicht schon lösen); danach richtet `setup` die Aufgabe ein.
     `aufl` ist die Auflösung — sie erscheint erst nach dem ✓. */
  function Leiste(fig, aufgaben, sim){
    var box = fig.querySelector('.leiste'); if (!box) return function(){};
    var n = aufgaben.length, i = 0, erledigt = {}, gezeigt = false;
    fig.__aufgaben = aufgaben; fig.__sim = sim;      // Testhaken (pruef-sims.mjs)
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
      sim.aufgabe = aufgaben[i];
      if (aufgaben[i].setup) aufgaben[i].setup(sim);
      pruefen();
    }
    function pruefen(){
      if (i >= n) return;
      /* Solange ein Griff gezogen wird, zählt nichts: Wer auf dem Weg zufällig über die Lösung fährt, hat sie nicht
         gefunden. Geprüft wird beim Loslassen (Ereignis «griff-los»), bei Reglern und Pfeiltasten sofort. */
      var gut = !ziehend && !!aufgaben[i].ok(sim.zustand());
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
      if (i >= n) sim.aufgabe = null;
      zeigen(); if (sim.zeichnen) sim.zeichnen();
    }
    bt.addEventListener('click', function(){
      if (i >= n){ if (anzahl() === n){ erledigt = {}; gehe(0); } else gehe(offen(0)); }
      else gehe(offen(i + 1));
    });
    bv.addEventListener('click', function(){ erledigt = {}; gehe(0); });
    fig.addEventListener('griff-los', pruefen);
    setTimeout(function(){ zeigen(); if (sim.zeichnen) sim.zeichnen(); }, 0);
    return pruefen;
  }
  /* Spalte und Punkt für die Texte der Leiste */
  function S(x, y){ return '\\begin{pmatrix} ' + tz(x) + ' \\\\ ' + tz(y) + ' \\end{pmatrix}'; }
  function P(x, y){ return '(' + tz(x) + ' \\mid ' + tz(y) + ')'; }
  var VA = '\\vec{a}', VB = '\\vec{b}', VC = '\\vec{c}';

  /* Komponentenschritte: erst waagrecht, dann senkrecht, mit den Zahlen an den Schritten */
  function schritte(K, f, t, zahl){
    var dx = t[0] - f[0], dy = t[1] - f[1];
    if (dx !== 0) K.strecke(f[0], f[1], t[0], f[1], 'schritt');
    if (dy !== 0) K.strecke(t[0], f[1], t[0], t[1], 'schritt');
    if (dx !== 0) K.text(f[0] + dx / 2, f[1], zahl(dx), 'p-schritt', 'middle', 0, dy >= 0 ? 12 : -5);
    if (dy !== 0) K.text(t[0], f[1] + dy / 2, zahl(dy), 'p-schritt', dx >= 0 ? 'start' : 'end', dx >= 0 ? 5 : -5, 4);
  }

  /* ---------- Kapitel 1: Pfeil und Vektor ----------
     Ein Pfeil mit zwei Griffen: Am Fuss wandert der ganze Pfeil (der Vektor bleibt), an der Spitze ändert
     sich der Vektor. */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var svg = fig.querySelector('svg');
    var K = Achsen(svg, { w: 300, h: 300, x0: -7.5, x1: 7.5, y0: -7.5, y1: 7.5, xm: [-5, 5], ym: [-5, 5] });
    var Fu = [-3, -2], Ti = [-1, 1], marken = [], pruefen;
    function drin(p){ return Math.abs(p[0]) <= 7 && Math.abs(p[1]) <= 7; }
    var gF = Griff(svg, K, { cls: 'g-fuss', name: 'Fuss des Pfeils (verschiebt den ganzen Pfeil)', x: Fu[0], y: Fu[1], min: -7, max: 7,
      bewegt: function(G, ax, ay){
        var neu = [Ti[0] + G.x - ax, Ti[1] + G.y - ay];
        if (!drin(neu)) return false;            // die Spitze bliebe nicht im Bild
        Fu = [G.x, G.y]; Ti = neu; gT.setze(Ti[0], Ti[1]); zeichnen();
      } });
    var gT = Griff(svg, K, { cls: 'g-a', name: 'Spitze des Pfeils', x: Ti[0], y: Ti[1], min: -7, max: 7,
      bewegt: function(G){ Ti = [G.x, G.y]; zeichnen(); } });
    fig.addEventListener('griff-los', function(){ entdecken(gF, gT); });
    function zeichnen(){
      var v = [Ti[0] - Fu[0], Ti[1] - Fu[1]];
      K.leeren();
      schritte(K, Fu, Ti, z);
      marken.forEach(function(m){ K.punkt(m[1], m[2], 'p-pkt', m[0], m[3], m[4], m[5]); });
      K.pfeil(Fu[0], Fu[1], Ti[0], Ti[1], 'v-a');
      K.vname(Fu[0], Fu[1], Ti[0], Ti[1], '', 'a', 'v-a', 1);
      formel(fig, sp('tx-blau', '\\(' + VA + ' = ' + spalte(v) + '\\)') + ' ' + sp('teil zeile', 'Fuss \\(' + punkt(Fu) + '\\), Spitze \\(' + punkt(Ti) + '\\)'));
      entdecken(gF, gT);
      if (pruefen) pruefen();
    }
    function stelle(f, t, m){ Fu = f; Ti = t; gF.setze(f[0], f[1]); gT.setze(t[0], t[1]); marken = m || []; }
    var sim = { zustand: function(){ return { f: Fu, t: Ti, v: [Ti[0] - Fu[0], Ti[1] - Fu[1]] }; }, zeichnen: zeichnen, K: K,
      aufraeumen: function(){ stelle([-3, -2], [-1, 1], []); } };
    pruefen = Leiste(fig, [
      { text: 'Zieh die <b>Spitze</b>, bis der Pfeil den Vektor \\(' + VA + ' = ' + S(4, -2) + '\\) zeigt: 4 Schritte nach rechts, 2 nach unten.',
        ok: function(s){ return vgl(s.v, [4, -2]); } },
      { text: 'Fass den Pfeil am <b>Fuss</b> und verschieb ihn, bis er im Punkt \\(A' + P(-5, 3) + '\\) beginnt. Der Vektor soll \\(' + S(4, -2) + '\\) bleiben.',
        setup: function(){ stelle([-3, -2], [1, -4], [['A', -5, 3, -9, -8, 'end']]); },
        ok: function(s){ return vgl(s.f, [-5, 3]) && vgl(s.v, [4, -2]); },
        aufl: 'Ein anderer Pfeil, derselbe Vektor: Die Komponenten haben sich beim Verschieben nicht geändert.' },
      { text: 'Stell den Verbindungsvektor \\(\\vec{AB}\\) von \\(A' + P(-4, -3) + '\\) nach \\(B' + P(2, 1) + '\\) ein: Fuss auf \\(A\\), Spitze auf \\(B\\).',
        setup: function(){ stelle([-3, -2], [-1, 1], [['A', -4, -3, -9, 14, 'end'], ['B', 2, 1, 9, -7, 'start']]); },
        ok: function(s){ return vgl(s.f, [-4, -3]) && vgl(s.t, [2, 1]); },
        aufl: 'Spitze minus Fuss: \\(\\vec{AB} = \\begin{pmatrix} 2 - (-4) \\\\ 1 - (-3) \\end{pmatrix} = ' + S(6, 4) + '\\).' },
      { text: 'Stell den <b>Ortsvektor</b> des Punkts \\(P' + P(-3, 5) + '\\) ein.',
        setup: function(){ stelle([-3, -2], [-1, 1], [['P', -3, 5, -9, -7, 'end']]); },
        ok: function(s){ return vgl(s.f, [0, 0]) && vgl(s.t, [-3, 5]); },
        aufl: 'Der Ortsvektor beginnt im Ursprung und endet im Punkt: \\(\\vec{r}_P = ' + S(-3, 5) + '\\). Er hat dieselben Zahlen wie \\(P\\) — ist aber eine Verschiebung, kein Ort.' },
      { text: 'Der Pfeil zeigt den Vektor \\(' + S(6, 3) + '\\) und endet im Punkt \\(Q' + P(4, -1) + '\\). Wo beginnt er? Stell ihn ein.',
        setup: function(){ stelle([-3, -2], [-1, 1], [['Q', 4, -1, 9, 14, 'start']]); },
        ok: function(s){ return vgl(s.t, [4, -1]) && vgl(s.v, [6, 3]); },
        aufl: 'Rückwärts: Spitze minus Vektor gibt den Fuss \\(' + P(-2, -4) + '\\).' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Addieren, subtrahieren, vervielfachen ----------
     a und b beginnen im Ursprung (Griffe an den Spitzen). Die Kette hängt b (oder −b) an die Spitze von a;
     grün ist das Ergebnis. «Zweiten Weg zeigen»: bei der Summe die andere Reihenfolge (Parallelogramm),
     bei der Differenz der Pfeil von der Spitze von b zur Spitze von a. */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var svg = fig.querySelector('svg');
    var K = Achsen(svg, { w: 300, h: 300, x0: -7.5, x1: 7.5, y0: -7.5, y1: 7.5, xm: [-5, 5], ym: [-5, 5] });
    var a = [4, 1], b = [1, 3], pruefen;
    var r = regler(fig, function(){ zeichnen(); });
    var gB = Griff(svg, K, { cls: 'g-b', name: 'Spitze von b', x: b[0], y: b[1], min: -7, max: 7, bewegt: function(G){ b = [G.x, G.y]; zeichnen(); } });
    var gA = Griff(svg, K, { cls: 'g-a', name: 'Spitze von a', x: a[0], y: a[1], min: -7, max: 7, bewegt: function(G){ a = [G.x, G.y]; zeichnen(); } });
    fig.addEventListener('griff-los', function(){ entdecken(gB, gA); });
    var OPN = ['', 'Summe', 'Differenz', 'Vielfaches'];
    function erg(w){ return w.op === 1 ? [a[0] + b[0], a[1] + b[1]] : w.op === 2 ? [a[0] - b[0], a[1] - b[1]] : [w.s * a[0], w.s * a[1]]; }
    function zeichnen(){
      var w = werte(r), e = erg(w), A = sp('tx-blau', '\\(' + VA + '\\)'), B = sp('tx-orange', '\\(' + VB + '\\)');
      anzeige(r, 'op', OPN[w.op]);
      r.s.disabled = w.op !== 3; gB.zeige(w.op !== 3); entdecken(gB, gA);
      K.leeren();
      if (w.op === 3){
        K.pfeil(0, 0, e[0], e[1], 'v-c breit');
        K.pfeil(0, 0, a[0], a[1], 'v-a');
        K.vname(0, 0, a[0], a[1], '', 'a', 'v-a', 1);
        K.vname(0, 0, e[0], e[1], z(w.s) + '·', 'a', 'v-c', -1);
        formel(fig, sp('tx-gruen', '\\(' + tz(w.s) + ' \\cdot ' + VA + '\\)') + ' \\(= ' + tz(w.s) + ' \\cdot\\) ' + sp('tx-blau', '\\(' + spalte(a) + '\\)') + ' \\(=\\) ' + sp('tx-gruen', '\\(' + spalte(e) + '\\)'));
      } else {
        var vz = w.op === 1 ? 1 : -1, k = [vz * b[0], vz * b[1]];
        // zweiter Weg
        if (w.op === 1){ K.pfeil(b[0], b[1], e[0], e[1], 'v-a duenn hilfslinie'); }
        else { K.pfeil(b[0], b[1], a[0], a[1], 'v-c duenn strich hilfslinie'); }
        K.pfeil(a[0], a[1], e[0], e[1], 'v-b duenn');                       // Kette: b oder −b an der Spitze von a
        K.vname(a[0], a[1], e[0], e[1], vz < 0 ? '−' : '', 'b', 'v-b', -1);
        K.pfeil(0, 0, e[0], e[1], 'v-c');
        K.pfeil(0, 0, b[0], b[1], 'v-b');
        K.pfeil(0, 0, a[0], a[1], 'v-a');
        K.vname(0, 0, a[0], a[1], '', 'a', 'v-a', -1);
        K.vname(0, 0, b[0], b[1], '', 'b', 'v-b', 1);
        formel(fig, A + ' \\(' + (vz > 0 ? '+' : '-') + '\\) ' + B + ' \\(=\\) ' + sp('tx-blau', '\\(' + spalte(a) + '\\)') + ' \\(' + (vz > 0 ? '+' : '-') + '\\) '
          + sp('tx-orange', '\\(' + spalte(b) + '\\)') + ' \\(=\\) ' + sp('tx-gruen', '\\(' + spalte(e) + '\\)'));
      }
      if (pruefen) pruefen();
    }
    function stelle(op, a_, b_, s){ r.op.value = op; if (s != null) r.s.value = s; a = a_; b = b_; gA.setze(a[0], a[1]); gB.setze(b[0], b[1]); }
    var sim = { zustand: function(){ var w = werte(r); return { op: w.op, s: w.s, a: a, b: b, e: erg(w) }; }, zeichnen: zeichnen, K: K,
      aufraeumen: function(){ a = [4, 1]; b = [1, 3]; gA.zurueck(); gB.zurueck(); } };
    pruefen = Leiste(fig, [
      { text: '\\(' + VA + ' = ' + S(4, 1) + '\\) bleibt. Zieh die Spitze von \\(' + VB + '\\), bis \\(' + VA + ' + ' + VB + ' = ' + S(2, 5) + '\\) ist.',
        ok: function(s){ return s.op === 1 && vgl(s.a, [4, 1]) && vgl(s.e, [2, 5]); },
        aufl: 'Komponentenweise: \\(4 + (-2) = 2\\) und \\(1 + 4 = 5\\), also \\(' + VB + ' = ' + S(-2, 4) + '\\).' },
      { text: '\\(' + VA + ' = ' + S(4, 1) + '\\) bleibt. Zieh \\(' + VB + '\\) so, dass die Summe der Nullvektor \\(\\vec{0}\\) ist: Die Kette endet, wo sie begonnen hat.',
        ok: function(s){ return s.op === 1 && vgl(s.a, [4, 1]) && vgl(s.e, [0, 0]); },
        aufl: 'Das ist der <b>Gegenvektor</b> \\(-' + VA + ' = ' + S(-4, -1) + '\\): gleich lang, entgegengesetzt gerichtet.' },
      { text: 'Jetzt die Differenz. \\(' + VA + ' = ' + S(5, 2) + '\\) bleibt. Zieh \\(' + VB + '\\), bis \\(' + VA + ' - ' + VB + ' = ' + S(1, 4) + '\\) ist.',
        setup: function(){ stelle(2, [5, 2], [2, -1]); },
        ok: function(s){ return s.op === 2 && vgl(s.a, [5, 2]) && vgl(s.e, [1, 4]); },
        aufl: 'Subtrahieren heisst den Gegenvektor addieren: An der Spitze von \\(' + VA + '\\) hängt \\(-' + VB + '\\). Hier ist \\(' + VB + ' = ' + S(4, -2) + '\\).' },
      { text: '\\(' + VA + ' = ' + S(3, 4) + '\\) bleibt. Zieh \\(' + VB + '\\) so, dass \\(' + VA + ' - ' + VB + '\\) genau nach rechts zeigt und 5 Einheiten lang ist.',
        setup: function(){ stelle(2, [3, 4], [1, 1]); },
        ok: function(s){ return s.op === 2 && vgl(s.a, [3, 4]) && vgl(s.e, [5, 0]); },
        aufl: 'Schalte «zweiten Weg zeigen» ein: \\(' + VA + ' - ' + VB + '\\) ist auch der Pfeil von der Spitze von \\(' + VB + '\\) zur Spitze von \\(' + VA + '\\).' },
      { text: 'Vielfache: \\(' + VA + ' = ' + S(4, -2) + '\\) bleibt. Stell den Faktor \\(s\\) so ein, dass \\(s \\cdot ' + VA + ' = ' + S(-6, 3) + '\\) ist.',
        setup: function(){ stelle(3, [4, -2], [1, 3], 1); },
        ok: function(s){ return s.op === 3 && vgl(s.a, [4, -2]) && vgl(s.e, [-6, 3]); },
        aufl: '\\(s = -1.5\\): Der Betrag von \\(s\\) streckt auf das Anderthalbfache, das Minus dreht den Pfeil um.' },
      { text: 'Stell \\(s = -3\\) ein und zieh dann \\(' + VA + '\\) so, dass \\(s \\cdot ' + VA + ' = ' + S(6, -3) + '\\) ist.',
        setup: function(){ stelle(3, [1, 2], [1, 3], 1); },
        ok: function(s){ return s.op === 3 && gl(s.s, -3) && vgl(s.e, [6, -3]); },
        aufl: '\\(' + VA + ' = ' + S(-2, 1) + '\\). Die beiden Pfeile liegen auf derselben Geraden durch den Ursprung: \\(' + VA + '\\) und \\(s \\cdot ' + VA + '\\) sind <b>kollinear</b>.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Betrag und Einheitsvektor ----------
     Ein Pfeil aus dem Ursprung mit seinem Steigungsdreieck. Schalter: Einheitsvektor (mit Einheitskreis),
     Summe (zweiter Pfeil b an der Spitze von a, dazu die drei Beträge). */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var svg = fig.querySelector('svg');
    var K = Achsen(svg, { w: 300, h: 300, x0: -8.5, x1: 8.5, y0: -8.5, y1: 8.5, xm: [-5, 5], ym: [-5, 5] });
    var a = [6, 2], b = [1, -3], pruefen;
    var sE = schalter(fig, 'ev'), sS = schalter(fig, 'su');
    function klemm(v){ return Math.max(-8, Math.min(8, v)); }
    var gA = Griff(svg, K, { cls: 'g-a', name: 'Spitze von a', x: a[0], y: a[1], min: -8, max: 8,
      bewegt: function(G){ a = [G.x, G.y]; var e = [klemm(a[0] + b[0]), klemm(a[1] + b[1])]; b = [e[0] - a[0], e[1] - a[1]]; gB.setze(e[0], e[1]); zeichnen(); } });
    var gB = Griff(svg, K, { cls: 'g-b', name: 'Spitze von b (an a angehängt)', x: a[0] + b[0], y: a[1] + b[1], min: -8, max: 8,
      bewegt: function(G){ b = [G.x - a[0], G.y - a[1]]; zeichnen(); } });
    fig.addEventListener('griff-los', function(){ entdecken(gA, gB); });
    function wurzel(v){
      var n = v[0] * v[0] + v[1] * v[1], w = Math.sqrt(n);
      return '\\sqrt{' + kl(v[0]) + '^2 + ' + kl(v[1]) + '^2} = \\sqrt{' + n + '} ' + (gl(w, Math.round(w)) ? '= ' + Math.round(w) : '\\approx ' + t2(w));
    }
    function zeichnen(){
      var la = Math.sqrt(a[0] * a[0] + a[1] * a[1]), su = sS.checked, ev = sE.checked, html;
      gB.zeige(su); entdecken(gA, gB);
      K.leeren();
      if (ev) K.kreis(0, 0, 1, 'einheitskreis');
      schritte(K, [0, 0], a, z);
      K.pfeil(0, 0, a[0], a[1], 'v-a');
      K.vname(0, 0, a[0], a[1], '', 'a', 'v-a', 1);
      html = sp('tx-blau', '\\(|' + VA + '| = ' + wurzel(a) + '\\)');
      if (su){
        var e = [a[0] + b[0], a[1] + b[1]], lb = Math.sqrt(b[0] * b[0] + b[1] * b[1]), le = Math.sqrt(e[0] * e[0] + e[1] * e[1]);
        K.pfeil(a[0], a[1], e[0], e[1], 'v-b');
        K.vname(a[0], a[1], e[0], e[1], '', 'b', 'v-b', -1);
        K.pfeil(0, 0, e[0], e[1], 'v-c');
        html = sp('tx-blau', '\\(|' + VA + '| ' + gleichOderRund(la) + '\\)') + ' &nbsp; ' + sp('tx-orange', '\\(|' + VB + '| ' + gleichOderRund(lb) + '\\)')
          + ' &nbsp; ' + sp('tx-gruen', '\\(|' + VA + ' + ' + VB + '| ' + gleichOderRund(le) + '\\)') + '<br>' + sp('teil', '\\(|' + VA + '| + |' + VB + '| ' + gleichOderRund(la + lb) + '\\)');
      }
      if (ev){
        if (la > 0){
          K.pfeil(0, 0, a[0] / la, a[1] / la, 'v-c');
          html += '<br>' + sp('tx-gruen', '\\(\\vec{e}_a = \\dfrac{1}{|' + VA + '|} \\cdot ' + VA + ' ' + (gl(a[0] / la, runde(a[0] / la, 2)) && gl(a[1] / la, runde(a[1] / la, 2)) ? '= ' : '\\approx ') + spalte([a[0] / la, a[1] / la], t2) + '\\)');
        } else html += '<br>' + sp('tx-gruen', 'Nullvektor: kein Einheitsvektor.');
      }
      formel(fig, html);
      if (pruefen) pruefen();
    }
    sE.addEventListener('change', zeichnen); sS.addEventListener('change', zeichnen);
    function stelle(a_, b_, ev, su){ a = a_; b = b_; gA.setze(a[0], a[1]); gB.setze(a[0] + b[0], a[1] + b[1]); sE.checked = !!ev; sS.checked = !!su; }
    var sim = { zustand: function(){ return { a: a, b: b, ev: sE.checked, su: sS.checked, q: a[0] * a[0] + a[1] * a[1] }; }, zeichnen: zeichnen, K: K,
      aufraeumen: function(){ stelle([6, 2], [1, -3], false, false); } };
    pruefen = Leiste(fig, [
      { text: 'Zieh die Spitze so, dass \\(|' + VA + '| = 5\\) ist — und keine Komponente null.',
        ok: function(s){ return s.q === 25 && s.a[0] !== 0 && s.a[1] !== 0; },
        aufl: 'Die Schritte sind die Katheten, der Pfeil ist die Hypotenuse: \\(3^2 + 4^2 = 25\\).' },
      { text: 'Noch ein Vektor mit \\(|' + VA + '| = 5\\) — diesmal mit zwei negativen Komponenten.',
        ok: function(s){ return s.q === 25 && s.a[0] < 0 && s.a[1] < 0; },
        aufl: 'Beim Quadrieren fällt das Vorzeichen weg: \\((-3)^2 = 9\\). Darum ist ein Betrag nie negativ.' },
      { text: 'Der Einheitsvektor \\(\\vec{e}_a\\) (grün) zeigt wie \\(' + VA + '\\) und hat die Länge 1. Zieh \\(' + VA + '\\) so, dass \\(\\vec{e}_a = ' + S(0.6, -0.8) + '\\) und \\(|' + VA + '| = 10\\) ist.',
        setup: function(){ stelle([6, 2], [1, -3], true, false); },
        ok: function(s){ return vgl(s.a, [6, -8]); },
        aufl: 'Zehnmal der Einheitsvektor: \\(' + VA + ' = 10 \\cdot ' + S(0.6, -0.8) + ' = ' + S(6, -8) + '\\). Umgekehrt: Jede Komponente durch den Betrag teilen gibt \\(\\vec{e}_a\\).' },
      { text: 'Zieh die Spitze in den Ursprung. Was wird aus dem Einheitsvektor?',
        setup: function(){ stelle([6, 2], [1, -3], true, false); },
        ok: function(s){ return vgl(s.a, [0, 0]); },
        aufl: 'Der <b>Nullvektor</b> \\(\\vec{0}\\) hat die Länge 0 und keine Richtung. Normieren geht nicht: Du müsstest durch 0 teilen.' },
      { text: 'Jetzt mit Summe: \\(' + VA + ' = ' + S(4, 2) + '\\) bleibt. Zieh \\(' + VB + '\\) (nicht den Nullvektor) so, dass \\(|' + VA + ' + ' + VB + '| = |' + VA + '| + |' + VB + '|\\) gilt.',
        setup: function(){ stelle([4, 2], [1, -3], false, true); },
        ok: function(s){ return s.su && vgl(s.a, [4, 2]) && s.a[0] * s.b[1] - s.a[1] * s.b[0] === 0 && s.a[0] * s.b[0] > 0; },
        aufl: 'Das klappt nur, wenn beide in dieselbe Richtung zeigen (oder mit dem Nullvektor, der hier ausgeschlossen ist). Sonst ist der direkte Weg kürzer als der Umweg: \\(|' + VA + ' + ' + VB + '| \\lt |' + VA + '| + |' + VB + '|\\).' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4: Polarform ----------
     Regler für Betrag r und Winkel φ; die Komponenten erscheinen als Schritte. Schalter: was der Rechner
     mit arctan(a₂ / a₁) zeigt — rot gestrichelt, wenn es nicht der Winkel des Vektors ist. */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var svg = fig.querySelector('svg');
    var K = Achsen(svg, { w: 300, h: 300, x0: -8.5, x1: 8.5, y0: -8.5, y1: 8.5, xm: [-5, 5], ym: [-5, 5] });
    var pruefen, sR = schalter(fig, 'rw');
    var r = regler(fig, function(){ zeichnen(); });
    fig.querySelectorAll('.sl-grp').forEach(function(g){ g.style.flex = '1 1 100%'; });
    fig.querySelector('.sl-row').style.flexWrap = 'wrap';
    function komp(w){ var c = Math.cos(w.p * Math.PI / 180), s = Math.sin(w.p * Math.PI / 180);
      return [runde(w.r * c, 9), runde(w.r * s, 9)]; }
    function roh(v){ return Math.abs(v[0]) < 1e-9 ? null : runde(Math.atan(v[1] / v[0]) * 180 / Math.PI, 6); }
    function zeichnen(){
      var w = werte(r), v = komp(w), html;
      anzeige(r, 'p', w.p + '°');
      K.leeren();
      schritte(K, [0, 0], v, z);
      K.bogen(w.p, 1.3, 'winkelbogen');
      if (w.p > 0) K.text(1.9 * Math.cos(w.p * Math.PI / 360), 1.9 * Math.sin(w.p * Math.PI / 360), 'φ', 'p-phi', 'middle', 0, 4);
      K.pfeil(0, 0, v[0], v[1], 'v-a');
      html = sp('tx-blau', '\\(r = ' + tz(w.r) + '\\)') + ', ' + sp('tx-orange', '\\(\\varphi = ' + w.p + '^\\circ\\)') + ' &nbsp;\\(\\Rightarrow\\)&nbsp; '
        + sp('tx-blau', '\\(' + VA + ' ' + (gl(v[0], runde(v[0], 2)) && gl(v[1], runde(v[1], 2)) ? '= ' : '\\approx ') + spalte(v, t2) + '\\)');
      if (sR.checked){
        var q = roh(v);
        if (w.r === 0) html += '<br>' + sp('teil', 'Nullvektor: kein Winkel.');
        else if (q === null) html += '<br>' + sp('tx-rot', 'Rechner: \\(a_1 = 0\\) — der Quotient \\(\\dfrac{a_2}{a_1}\\) ist nicht definiert.');
        else {
          var richtung = gl(((q % 360) + 360) % 360, w.p), stimmt = richtung && q >= 0;
          if (!richtung){ var c = Math.cos(q * Math.PI / 180), s = Math.sin(q * Math.PI / 180); K.pfeil(0, 0, w.r * c, w.r * s, 'v-rot duenn strich'); }
          html += '<br>' + sp(stimmt ? 'tx-gruen' : richtung ? 'teil' : 'tx-rot', 'Rechner: \\(\\arctan\\dfrac{a_2}{a_1} ' + gleichOderRund(q) + '^\\circ\\)'
            + (stimmt ? ' ✓' : richtung ? ' — dieselbe Richtung, aber negativ: \\(+\\,360^\\circ\\).' : ' — das ist der rote Pfeil, nicht der blaue.'));
        }
      }
      formel(fig, html);
      if (pruefen) pruefen();
    }
    sR.addEventListener('change', zeichnen);
    var sim = { zustand: function(){ var w = werte(r), v = komp(w); return { r: w.r, p: w.p, v: v, rw: sR.checked, roh: roh(v) }; }, zeichnen: zeichnen, K: K };
    pruefen = Leiste(fig, [
      { text: 'Stell \\(r = 6\\) ein und den Winkel \\(\\varphi\\) so, dass \\(a_1 = -3\\) und \\(a_2\\) positiv ist.',
        ok: function(s){ return s.r === 6 && gl(s.v[0], -3) && s.v[1] > 0; },
        aufl: '\\(\\varphi = 120^\\circ\\): \\(a_1 = 6 \\cdot \\cos 120^\\circ = -3\\) und \\(a_2 = 6 \\cdot \\sin 120^\\circ \\approx 5.20\\). Sinus und Cosinus liefern die Vorzeichen selbst.' },
      { text: 'Stell den Vektor \\(' + S(0, -5) + '\\) ein.',
        ok: function(s){ return vgl(s.v, [0, -5]); },
        aufl: 'Genau nach unten: \\(r = 5\\), \\(\\varphi = 270^\\circ\\). Hier ist \\(a_1 = 0\\) — der Quotient \\(\\dfrac{a_2}{a_1}\\) hilft nicht, der Winkel folgt aus dem Bild.' },
      { text: 'Stell \\(r = 3\\) ein und \\(\\varphi\\) so, dass beide Komponenten negativ und gleich gross sind.',
        ok: function(s){ return s.r === 3 && s.p === 225; },
        aufl: '\\(\\varphi = 225^\\circ\\), also \\(180^\\circ + 45^\\circ\\): der 3. Quadrant. \\(' + VA + ' \\approx ' + S(-2.12, -2.12) + '\\).' },
      { text: 'Der Rechner zeigt für \\(\\arctan\\dfrac{a_2}{a_1}\\) den Wert \\(-30^\\circ\\). Der Pfeil soll aber nach links oben zeigen. Stell \\(\\varphi\\) ein.',
        setup: function(){ sR.checked = true; },
        ok: function(s){ return s.r > 0 && s.p === 150; },
        aufl: '\\(\\varphi = 150^\\circ = -30^\\circ + 180^\\circ\\). Der Rechner sieht nur den Quotienten — und der ist für \\(' + VA + '\\) und \\(-' + VA + '\\) derselbe.' },
      { text: 'Stell einen Vektor im 3. Quadranten ein (beide Komponenten negativ), für den der Rechner \\(60^\\circ\\) zeigt.',
        setup: function(){ sR.checked = true; },
        ok: function(s){ return s.r > 0 && s.p === 240; },
        aufl: '\\(\\varphi = 60^\\circ + 180^\\circ = 240^\\circ\\). Immer wenn \\(a_1\\) negativ ist, kommen \\(180^\\circ\\) dazu.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 5: Linearkombination ----------
     Zwei Richtungen a und b, ein Ziel c. Die Regler s und t bauen die Kette s·a + t·b; ✓, wenn sie im Ziel endet.
     Hilfslinien: die Parallelen zu a und b durch die Spitze von c. */
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var svg = fig.querySelector('svg');
    var K = Achsen(svg, { w: 300, h: 300, x0: -7.5, x1: 7.5, y0: -7.5, y1: 7.5, xm: [-5, 5], ym: [-5, 5] });
    var a = [3, 1], b = [1, 2], c = [5, 5], pruefen;
    var r = regler(fig, function(){ zeichnen(); });
    function gerade(p, d, cls){ K.strecke(p[0] - 20 * d[0], p[1] - 20 * d[1], p[0] + 20 * d[0], p[1] + 20 * d[1], cls); }
    function zeichnen(){
      var w = werte(r), m = [w.s * a[0], w.s * a[1]], e = [m[0] + w.t * b[0], m[1] + w.t * b[1]];
      K.leeren();
      gerade([0, 0], a, 'richtung r-a hilfslinie'); gerade([0, 0], b, 'richtung r-b hilfslinie');
      gerade(c, a, 'richtung r-a hilfslinie'); gerade(c, b, 'richtung r-b hilfslinie');
      K.pfeil(0, 0, c[0], c[1], 'v-c breit');
      K.vname(0, 0, c[0], c[1], '', 'c', 'v-c', 1);
      K.pfeil(0, 0, a[0], a[1], 'v-a duenn');
      K.pfeil(0, 0, b[0], b[1], 'v-b duenn');
      K.pfeil(0, 0, m[0], m[1], 'v-a');
      K.pfeil(m[0], m[1], e[0], e[1], 'v-b');
      K.vname(0, 0, m[0], m[1], z(w.s) + '·', 'a', 'v-a', -1);
      K.vname(m[0], m[1], e[0], e[1], z(w.t) + '·', 'b', 'v-b', -1);
      K.punkt(e[0], e[1], vgl(e, c) ? 'p-ziel' : 'p-pkt');
      formel(fig, sp('tx-blau', '\\(' + tz(w.s) + ' \\cdot ' + spalte(a) + '\\)') + ' \\(+\\) ' + sp('tx-orange', '\\(' + kl(w.t) + ' \\cdot ' + spalte(b) + '\\)') + ' \\(= ' + spalte(e) + '\\)'
        + ' &nbsp; ' + sp('tx-gruen', 'Ziel: \\(' + VC + ' = ' + spalte(c) + '\\)'));
      if (pruefen) pruefen();
    }
    function stelle(a_, b_, c_){ a = a_; b = b_; c = c_; }
    var wege = {};      // Aufgabe 6: die gefundenen Einstellungen «s|t»
    function auf(a_, b_, c_, zusatz, aufl){
      return { text: 'Bau ' + sp('tx-gruen', '\\(' + VC + ' = ' + S(c_[0], c_[1]) + '\\)') + ' aus ' + sp('tx-blau', '\\(' + VA + ' = ' + S(a_[0], a_[1]) + '\\)') + ' und ' + sp('tx-orange', '\\(' + VB + ' = ' + S(b_[0], b_[1]) + '\\)') + ': Stell \\(s\\) und \\(t\\) so ein, dass die Kette \\(s \\cdot ' + VA + ' + t \\cdot ' + VB + '\\) an der Spitze von \\(' + VC + '\\) endet.' + (zusatz || ''),
        setup: function(){ stelle(a_, b_, c_); },
        ok: function(s){ return vgl(s.e, c_); }, aufl: aufl };
    }
    var sim = { zustand: function(){ var w = werte(r); return { s: w.s, t: w.t, e: [w.s * a[0] + w.t * b[0], w.s * a[1] + w.t * b[1]] }; }, zeichnen: zeichnen, K: K,
      aufraeumen: function(){ stelle([3, 1], [1, 2], [5, 5]); } };
    pruefen = Leiste(fig, [
      auf([3, 1], [1, 2], [5, 5], '', '\\(s = 1,\\ t = 2\\). Probe in jeder Komponente: \\(1 \\cdot 3 + 2 \\cdot 1 = 5\\) und \\(1 \\cdot 1 + 2 \\cdot 2 = 5\\).'),
      auf([2, -1], [1, 2], [-3, 4], ' Schalte die Hilfslinien ein, wenn du nicht weiterkommst.', '\\(s = -2,\\ t = 1\\): Ein negativer Faktor heisst rückwärts gehen. Die Parallelen durch die Spitze von \\(' + VC + '\\) zeigen, wie weit.'),
      auf([2, 2], [-2, 1], [4, 1], '', '\\(s = 1,\\ t = -1\\).'),
      auf([4, 2], [-2, 2], [3, 6], ' Diesmal sind die Faktoren keine ganzen Zahlen.', '\\(s = 1.5,\\ t = 1.5\\). Solche Werte errät man schlecht — gerechnet wird mit zwei Gleichungen: \\(4s - 2t = 3\\) und \\(2s + 2t = 6\\).'),
      auf([2, -1], [1, 3], [-5, 2.5], '', '\\(s = -2.5,\\ t = 0\\): \\(' + VC + '\\) ist ein Vielfaches von \\(' + VA + '\\) allein, also kollinear zu \\(' + VA + '\\). Die Richtung \\(' + VB + '\\) wird nicht gebraucht.'),
      /* kollineare Richtungen: unendlich viele Zerlegungen oder keine */
      { text: 'Jetzt ist ' + sp('tx-orange', '\\(' + VB + ' = ' + S(2, 4) + '\\)') + ' kollinear zu ' + sp('tx-blau', '\\(' + VA + ' = ' + S(1, 2) + '\\)') + '. Finde <b>zwei verschiedene</b> Einstellungen von \\(s\\) und \\(t\\), bei denen die Kette an der Spitze von ' + sp('tx-gruen', '\\(' + VC + ' = ' + S(-1, -2) + '\\)') + ' endet. Könnte die Kette auch neben der Geraden enden?',
        setup: function(){ stelle([1, 2], [2, 4], [-1, -2]); Object.keys(wege).forEach(function(k){ delete wege[k]; }); },
        ok: function(s){ if (vgl(s.e, [-1, -2])) wege[z(s.s) + '|' + z(s.t)] = true; return Object.keys(wege).length >= 2; },
        aufl: 'Zum Beispiel \\(s = -1,\\ t = 0\\) oder \\(s = 1,\\ t = -1\\): Jedes \\(' + VB + '\\) mehr ersetzt zwei \\(' + VA + '\\), es gibt unendlich viele Zerlegungen. Neben die Gerade kommt die Kette nie. Läge \\(' + VC + '\\) dort, gäbe es keine.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Hilfslinien-Schalter: blendet alles mit Klasse .hilfslinie in seiner Animation aus ---------- */
  document.querySelectorAll('.hilfs-schalter input').forEach(function(hs){
    var fig = hs.closest('figure');
    fig.classList.toggle('ohne-hilfslinien', !hs.checked);
    hs.addEventListener('change', function(){ fig.classList.toggle('ohne-hilfslinien', !hs.checked); });
  });

  /* ---------- Übungen mit Rückmeldung ----------
     Vektoren werden als Spalte eingegeben (je Komponente ein Feld), Punkte in einer Zeile mit Strich. */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function bereich(a, b, ohne){ var r = []; for (var i = a; i <= b; i++) if (!ohne || ohne.indexOf(i) < 0) r.push(i); return r; }
    function vz(){ return Math.random() < 0.5 ? -1 : 1; }
    function vek(n, lo, hi){ var v = []; for (var i = 0; i < n; i++) v.push(zufall(bereich(lo, hi))); return v; }
    function null_(v){ return v.every(function(x){ return x === 0; }); }
    function plusV(a, b){ return a.map(function(x, i){ return x + b[i]; }); }
    function minusV(a, b){ return a.map(function(x, i){ return x - b[i]; }); }
    function malV(s, a){ return a.map(function(x){ return s * x; }); }
    function lang(a){ return Math.sqrt(a.reduce(function(q, x){ return q + x * x; }, 0)); }
    function gleichV(a, b){ return a.length === b.length && a.every(function(x, i){ return gl(x, b[i]); }); }
    function nah(e, soll, tol){ return Math.abs(e - soll) <= (tol || 0.015) + 1e-9; }
    function nahV(a, b, tol){ return a.every(function(x, i){ return nah(x, b[i], tol); }); }
    var NAMEN = ['x', 'y', 'z'];
    function eV(e, n){ return NAMEN.slice(0, n).map(function(k){ return e[k]; }); }             // Eingabe → Vektor
    function alsEingabe(v, f){ var o = {}; v.forEach(function(x, i){ o[NAMEN[i]] = (f || tz)(x); }); return o; }
    function fSpalte(n){ return '<span class="vek">' + NAMEN.slice(0, n).map(function(k){ return '{' + k + '}'; }).join('') + '</span>'; }
    function fPunkt(name){ return '\\(' + name + '\\) <span class="pkt-feld">( {x} | {y} )</span>'; }
    function treffer(e, soll){ var k = 0; soll.forEach(function(x, i){ if (gl(e[i], x)) k++; }); return k; }
    function plus(v){ return v === 0 ? '' : (v > 0 ? ' + ' + tz(v) : ' - ' + tz(-v)); }
    function mal(k, name){ return (k === 1 ? '' : k === -1 ? '-' : tz(k)) + name; }
    function lin2(p, q){ return p === 0 ? mal(q, 't') : mal(p, 's') + (q === 0 ? '' : q > 0 ? ' + ' + mal(q, 't') : ' - ' + mal(-q, 't')); }
    function grad(w){ return w * 180 / Math.PI; }
    function polar(v){ var p = grad(Math.atan2(v[1], v[0])); if (p < 0) p += 360; return [lang(v), p]; }
    function lesen(s){     // Leerzeichen nur um Minus und Bruchstrich: «2 3» ist keine Zahl, sondern ein Tippfehler
      var komma = /\d,\d/.test(s);
      s = String(s).trim().replace(/\u2212/g, '-').replace(',', '.').replace(/\s*([\/-])\s*/g, '$1').replace(/^\+(?=[\d.])/, '').replace(/°$/, '');
      if (!s) return { wert: NaN, leer: true };
      var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(\d+(?:\.\d+)?|\.\d+)$/);
      var w = m ? parseFloat(m[1]) / parseFloat(m[2]) : (/^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN);
      if (!isFinite(w)) w = NaN;     // «1/0» ist keine Zahl, sondern ein Eingabefehler
      return { wert: w, komma: komma };
    }

    /* Sperrliste: jede Aufgabe, die das Leitprogramm an fester Stelle stellt (Clips, Simulationen, Festhalten,
       Aufgaben, Vortest, Gesamttest, Bewertungspaket), die Aufgaben der Themenseite 4.3a und Punktepaare aus den
       Leitprogrammen des Vorwissens. Die Liste wird nicht von Hand geführt: sperre.py (im selben Ordner) liest
       die Quellen und bildet die Schlüssel; seite.py setzt sie hier ein. pruef-eigen.mjs würfelt je Typ
       20 000-mal dagegen und gegen eine zweite, von Hand geschriebene Aufstellung.
       EINE Normalform — sperre.py bildet dieselben Zeichenketten (Zahlen wie tz(): höchstens vier Dezimalen):
         E:x,y[,z]     ein Vektor oder Punkt, der an fester Stelle vorkommt
         B:p,q[,r]     dasselbe ohne Vorzeichen und Reihenfolge (Beträge aufsteigend) — für Betragsaufgaben
         P:t1|t2       zwei Vektoren oder Punkte derselben Aufgabe (sortiert): Summe, Differenz, Verbindungsvektor,
                       Abstand, Richtungen einer Zerlegung
         O:r:phi       Polarform (r; φ) */
    var FEST = [/*FEST*/];
    var FESTSATZ = {}; FEST.forEach(function(k){ FESTSATZ[k] = true; });
    function gesperrt(A){ return (A.schluessel || []).some(function(k){ return FESTSATZ[k]; }); }
    function tk(v){ return v.map(tz).join(','); }
    function ekey(v){ return 'E:' + tk(v); }
    function bkey(v){ return 'B:' + v.map(Math.abs).sort(function(p, q){ return p - q; }).map(tz).join(','); }
    function pkey(u, v){ return 'P:' + [tk(u), tk(v)].sort().join('|'); }
    function okey(r, p){ return 'O:' + tz(r) + ':' + tz(p); }

    var TRIPEL = [[3, 4, 5], [6, 8, 10], [5, 12, 13], [8, 15, 17], [9, 12, 15], [12, 16, 20], [7, 24, 25], [20, 21, 29], [10, 24, 26], [15, 20, 25], [9, 40, 41], [12, 35, 37], [16, 30, 34], [15, 36, 39]];
    var QUADRUPEL = [[1, 2, 2, 3], [2, 3, 6, 7], [1, 4, 8, 9], [4, 4, 7, 9], [2, 4, 4, 6], [3, 4, 12, 13], [6, 6, 7, 11], [2, 10, 11, 15], [2, 5, 14, 15], [8, 9, 12, 17], [1, 12, 12, 17], [4, 5, 20, 21], [6, 10, 15, 19], [1, 6, 18, 19]];
    function mischen(l){ var a = l.slice(); for (var i = a.length - 1; i > 0; i--){ var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
    function ausTripel(){ var t = zufall(TRIPEL), v = mischen([t[0], t[1]]); return { v: [vz() * v[0], vz() * v[1]], l: t[2] }; }
    function quadrat(v){ return v.map(function(x){ return kl(x) + '^2'; }).join(' + '); }
    function summeQ(v){ return v.reduce(function(q, x){ return q + x * x; }, 0); }
    function betragTex(v){ var n = summeQ(v), w = Math.sqrt(n); return '\\sqrt{' + quadrat(v) + '} = \\sqrt{' + n + '} ' + (gl(w, Math.round(w)) ? '= ' + Math.round(w) : '\\approx ' + t2(w)); }
    var RUNDE = ' Runde, wenn nötig, auf zwei Dezimalen.';
    var PYTH = 'Die Komponenten werden nicht einfach addiert: Der Pfeil ist die Hypotenuse über den beiden Schritten — <b>Pythagoras</b>.';

    var TYPEN = {
      /* ---------- Kapitel 1 ---------- */
      'verbindung': { felder: ['x', 'y', 'z'],
        neu: function(){
          for (;;){
            var n = Math.random() < 0.3 ? 3 : 2, A = vek(n, n === 3 ? -5 : -6, n === 3 ? 5 : 6), B = vek(n, n === 3 ? -5 : -6, n === 3 ? 5 : 6), v = minusV(B, A);
            if (null_(A) || null_(B) || null_(v) || gleichV(A, malV(2, B)) || gleichV(B, malV(2, A))) continue;
            if (v.filter(function(x){ return x === 0; }).length > (n - 2)) continue;
            return { n: n, A: A, B: B, v: v, schluessel: [pkey(A, B)], muster: '\\(\\vec{AB} =\\) ' + fSpalte(n),
              text: 'Gegeben sind die Punkte \\(A' + punkt(A) + '\\) und \\(B' + punkt(B) + '\\). Berechne den Verbindungsvektor \\(\\vec{AB}\\).' };
          } },
        eingabe: function(A){ return alsEingabe(A.v); },
        fehler: function(A){ return [[alsEingabe(minusV(A.A, A.B)), 'Spitze minus Fuss'], [alsEingabe(plusV(A.A, A.B)), 'subtrahiert'], [alsEingabe(A.B), 'Ortsvektor']]; },
        pruefen: function(A, e){
          var w = eV(e, A.n);
          if (gleichV(w, A.v)) return null;
          if (gleichV(w, minusV(A.A, A.B))) return 'Du hast Fuss minus Spitze gerechnet — das ist der Gegenvektor \\(\\vec{BA}\\). Die Regel heisst: Spitze minus Fuss.';
          if (gleichV(w, plusV(A.A, A.B))) return 'Hier wird subtrahiert, nicht addiert: Der Weg von \\(A\\) nach \\(B\\) ist der Unterschied der Koordinaten.';
          if (gleichV(w, A.B)) return 'Das ist der Ortsvektor von \\(B\\) — er beginnt im Ursprung. Der Verbindungsvektor beginnt in \\(A\\).';
          if (treffer(w, A.v) > 0) return 'Ein Teil stimmt schon. Achte bei den übrigen Komponenten auf die Vorzeichen: Minus eine negative Zahl heisst plus.';
          return 'Rechne für jede Komponente: Koordinate von \\(B\\) minus Koordinate von \\(A\\).'; },
        loesung: function(A){ return '\\vec{AB} = \\vec{r}_B - \\vec{r}_A = ' + spalte(A.B.map(function(b, i){ return tz(b) + ' - ' + kl(A.A[i]); }), String) + ' = ' + spalte(A.v); } },

      'endpunkt': { felder: ['x', 'y'],
        neu: function(){
          for (;;){
            var art = zufall(['ende', 'ende', 'start']), P0 = vek(2, -7, 7), v = vek(2, -6, 6);
            if (v[0] === 0 || v[1] === 0 || null_(P0)) continue;
            var Aa = art === 'ende' ? P0 : minusV(P0, v), Bb = art === 'ende' ? plusV(P0, v) : P0;
            if (gleichV(v, art === 'ende' ? Bb : Aa) || gleichV(v, art === 'ende' ? minusV(Aa, v) : plusV(Bb, v))) continue;
            if (Math.max(Math.abs(Aa[0]), Math.abs(Aa[1]), Math.abs(Bb[0]), Math.abs(Bb[1])) > 9) continue;
            return { art: art, A: Aa, B: Bb, v: v, soll: art === 'ende' ? Bb : Aa, schluessel: [pkey(P0, v), pkey(Aa, Bb)], muster: fPunkt(art === 'ende' ? 'B' : 'A'),
              text: art === 'ende' ? 'Ein Pfeil beginnt im Punkt \\(A' + punkt(Aa) + '\\) und zeigt den Vektor \\(\\vec{v} = ' + spalte(v) + '\\). In welchem Punkt \\(B\\) endet er?'
                : 'Ein Pfeil zeigt den Vektor \\(\\vec{v} = ' + spalte(v) + '\\) und endet im Punkt \\(B' + punkt(Bb) + '\\). In welchem Punkt \\(A\\) beginnt er?' };
          } },
        eingabe: function(A){ return alsEingabe(A.soll); },
        fehler: function(A){ return [[alsEingabe(A.art === 'ende' ? minusV(A.A, A.v) : plusV(A.B, A.v)), A.art === 'ende' ? 'addiert' : 'subtrahiert'], [alsEingabe(A.v), 'Punkt']]; },
        pruefen: function(A, e){
          var w = eV(e, 2);
          if (gleichV(w, A.soll)) return null;
          if (A.art === 'ende' && gleichV(w, minusV(A.A, A.v))) return 'Vom Fuss zur Spitze wird der Vektor addiert: Geh von \\(A\\) aus die Schritte des Vektors.';
          if (A.art === 'start' && gleichV(w, plusV(A.B, A.v))) return 'Du suchst den Fuss: Von der Spitze aus wird der Vektor subtrahiert — die Schritte rückwärts.';
          if (gleichV(w, A.v)) return 'Das sind die Komponenten des Vektors. Gesucht ist ein Punkt: Wo landest du, wenn du die Schritte ' + (A.art === 'ende' ? 'von \\(A\\) aus gehst' : 'von \\(B\\) aus rückwärts gehst') + '?';
          if (treffer(w, A.soll) > 0) return 'Eine Koordinate stimmt. Rechne die andere nochmals — achte auf das Vorzeichen.';
          return A.art === 'ende' ? 'Addiere die Komponenten des Vektors zu den Koordinaten von \\(A\\).' : 'Subtrahiere die Komponenten des Vektors von den Koordinaten von \\(B\\).'; },
        loesung: function(A){
          return A.art === 'ende' ? '\\vec{r}_B = \\vec{r}_A + \\vec{v} = ' + spalte(A.A) + ' + ' + spalte(A.v) + ' = ' + spalte(A.B) + ' \\qquad B' + punkt(A.B)
            : '\\vec{r}_A = \\vec{r}_B - \\vec{v} = ' + spalte(A.B) + ' - ' + spalte(A.v) + ' = ' + spalte(A.A) + ' \\qquad A' + punkt(A.A); } },

      'pfeil-ablesen': { felder: ['x', 'y'], muster: '\\(\\vec{a} =\\) ' + fSpalte(2), fenster: [-6, 6, -6, 6],
        neu: function(){
          for (;;){
            var Fu = vek(2, -5, 5), Ti = vek(2, -5, 5), v = minusV(Ti, Fu), w = [v[1], v[0]], g = malV(-1, v);
            if (v[0] === 0 || v[1] === 0 || null_(Fu) || Math.abs(v[0]) + Math.abs(v[1]) < 3) continue;
            if (gleichV(v, w) || gleichV(w, g) || gleichV(Ti, w) || gleichV(Ti, g) || gleichV(Ti, v) || gleichV(Fu, v)) continue;
            return { F: Fu, T: Ti, v: v, schluessel: [pkey(Fu, Ti)], text: 'Lies die Komponenten des Vektors \\(\\vec{a}\\) am Pfeil ab.' };
          } },
        bild: function(A, K){ K.pfeil(A.F[0], A.F[1], A.T[0], A.T[1], 'v-a'); K.vname(A.F[0], A.F[1], A.T[0], A.T[1], '', 'a', 'v-a', 1); },
        eingabe: function(A){ return alsEingabe(A.v); },
        fehler: function(A){ return [[alsEingabe(malV(-1, A.v)), 'Fuss zur Spitze'], [alsEingabe([A.v[1], A.v[0]]), 'Vertauscht'], [alsEingabe(A.T), 'Ursprung']]; },
        pruefen: function(A, e){
          var w = eV(e, 2);
          if (gleichV(w, A.v)) return null;
          if (gleichV(w, malV(-1, A.v))) return 'Die Zahlen stimmen, die Richtung nicht: Zähl vom Fuss zur Spitze, nicht umgekehrt.';
          if (gleichV(w, [A.v[1], A.v[0]])) return 'Vertauscht: Oben in der Spalte stehen die Schritte in \\(x\\)-Richtung, unten die in \\(y\\)-Richtung.';
          if (gleichV(w, A.T)) return 'Das sind die Koordinaten der Spitze. Der Pfeil beginnt aber nicht im Ursprung: Zähl die Schritte vom Fuss zur Spitze.';
          if (treffer(w, A.v) > 0) return 'Eine Komponente stimmt. Zähl bei der anderen die Kästchen nochmals — nach links und nach unten ist negativ.';
          return 'Zähl die Kästchen vom Fuss zur Spitze: nach rechts und nach oben positiv, nach links und nach unten negativ.'; },
        loesung: function(A){ return '\\text{Fuss } ' + punkt(A.F) + ',\\ \\text{Spitze } ' + punkt(A.T) + ' \\qquad \\vec{a} = ' + spalte(A.T.map(function(t, i){ return tz(t) + ' - ' + kl(A.F[i]); }), String) + ' = ' + spalte(A.v); } },

      /* ---------- Kapitel 2 ---------- */
      'summe': { felder: ['x', 'y', 'z'],
        neu: function(){
          for (;;){
            var n = Math.random() < 0.3 ? 3 : 2, a = vek(n, -9, 9), b = vek(n, -9, 9), op = zufall(['+', '-', '-']);
            if (null_(a) || null_(b) || gleichV(a, b) || a.indexOf(0) >= 0 && b.indexOf(0) >= 0) continue;
            if (b.filter(function(x){ return x < 0; }).length === 0 && op === '-' && Math.random() < 0.5) continue;      // Minus mal Minus soll oft vorkommen
            return { n: n, a: a, b: b, op: op, v: op === '+' ? plusV(a, b) : minusV(a, b), schluessel: [pkey(a, b)], muster: '\\(\\vec{a} ' + op + ' \\vec{b} =\\) ' + fSpalte(n),
              text: 'Berechne \\(\\vec{a} ' + op + ' \\vec{b}\\) für \\(\\vec{a} = ' + spalte(a) + '\\) und \\(\\vec{b} = ' + spalte(b) + '\\).' };
          } },
        eingabe: function(A){ return alsEingabe(A.v); },
        fehler: function(A){
          var f = [[alsEingabe(A.op === '+' ? minusV(A.a, A.b) : plusV(A.a, A.b)), A.op === '+' ? 'addiert' : 'subtrahiert']];
          if (A.op === '-') f.push([alsEingabe(minusV(A.b, A.a)), 'Reihenfolge']);
          return f; },
        pruefen: function(A, e){
          var w = eV(e, A.n);
          if (gleichV(w, A.v)) return null;
          if (A.op === '+' && gleichV(w, minusV(A.a, A.b))) return 'Hier wird addiert: Zähl die Komponenten von \\(\\vec{b}\\) zu denen von \\(\\vec{a}\\).';
          if (A.op === '-' && gleichV(w, plusV(A.a, A.b))) return 'Hier wird subtrahiert: Zieh die Komponenten von \\(\\vec{b}\\) von denen von \\(\\vec{a}\\) ab.';
          if (A.op === '-' && gleichV(w, minusV(A.b, A.a))) return 'Die Reihenfolge ist vertauscht: Du hast \\(\\vec{b} - \\vec{a}\\) gerechnet — den Gegenvektor des Gesuchten.';
          if (treffer(w, A.v) > 0) return 'Ein Teil stimmt schon. Prüf die übrigen Komponenten — vor allem die Vorzeichen.';
          return 'Rechne Zeile für Zeile: erste Komponente mit erster, zweite mit zweiter.'; },
        loesung: function(A){ return '\\vec{a} ' + A.op + ' \\vec{b} = ' + spalte(A.a.map(function(x, i){ return tz(x) + ' ' + A.op + ' ' + kl(A.b[i]); }), String) + ' = ' + spalte(A.v); } },

      'kombi': { felder: ['x', 'y'],
        neu: function(){
          for (;;){
            var s = zufall([2, 3, 4, -2, -3]), t = zufall([-3, -2, -1, 2, 3]), a = vek(2, -5, 5), b = vek(2, -5, 5);
            if (null_(a) || null_(b) || a.indexOf(0) >= 0 && b.indexOf(0) >= 0 || gleichV(a, b)) continue;
            var v = plusV(malV(s, a), malV(t, b)), f1 = [s * a[0] + t * b[0], a[1] + b[1]], f2 = minusV(malV(s, a), malV(t, b));
            if (gleichV(v, f1) || gleichV(v, f2) || gleichV(f1, f2) || gleichV(v, [a[0] + b[0], s * a[1] + t * b[1]])) continue;      // kein Fehlweg darf das Ergebnis liefern
            var term = mal(s, '\\vec{a}') + (t > 0 ? ' + ' : ' - ') + mal(Math.abs(t), '\\vec{b}');
            return { s: s, t: t, a: a, b: b, v: v, f1: f1, f2: f2, term: term, schluessel: [pkey(a, b)], muster: '\\(' + term + ' =\\) ' + fSpalte(2),
              text: 'Berechne \\(' + term + '\\) für \\(\\vec{a} = ' + spalte(a) + '\\) und \\(\\vec{b} = ' + spalte(b) + '\\).' };
          } },
        eingabe: function(A){ return alsEingabe(A.v); },
        fehler: function(A){ return [[alsEingabe(A.f1), 'jede Komponente'], [alsEingabe(A.f2), 'Vorzeichen']]; },
        pruefen: function(A, e){
          var w = eV(e, 2);
          if (gleichV(w, A.v)) return null;
          if (gleichV(w, A.f1)) return 'Oben stimmt es. Der Faktor gilt aber für <b>jede Komponente</b> des Vektors, nicht nur für die erste.';
          if (gleichV(w, A.f2)) return 'Achte auf das Vorzeichen vor \\(\\vec{b}\\): Es gilt für beide Komponenten von \\(' + tz(Math.abs(A.t)) + '\\vec{b}\\).';
          if (treffer(w, A.v) > 0) return 'Eine Komponente stimmt. Rechne die andere nochmals: zuerst vervielfachen, dann zusammenzählen.';
          return 'Zuerst jeden Vektor mit seinem Faktor multiplizieren (jede Komponente), dann komponentenweise addieren.'; },
        loesung: function(A){ return A.term + ' = ' + spalte(malV(A.s, A.a)) + (A.t > 0 ? ' + ' : ' - ') + spalte(malV(Math.abs(A.t), A.b)) + ' = ' + spalte(A.v); } },

      'kollinear': { felder: ['s', 'k'], muster: '\\(s =\\) {s} &nbsp; \\(k =\\) {k}',
        neu: function(){
          for (;;){
            var s = zufall([-3, -2, -1.5, -0.5, 0.5, 1.5, 2, 3, 4, -4]), a = vek(2, -6, 6), pos = zufall([0, 1]);
            if (a[0] === 0 || a[1] === 0 || Math.abs(a[0]) === Math.abs(a[1])) continue;
            if (s % 1 !== 0 && (a[0] % 2 !== 0 || a[1] % 2 !== 0)) continue;
            var b = malV(s, a), d = b[1 - pos] - a[1 - pos], fs = d, fk = a[pos] + d;
            if (Math.max(Math.abs(b[0]), Math.abs(b[1])) > 20) continue;
            if (gl(fs, s) || gl(fk, b[pos]) || gl(fk, -b[pos])) continue;
            var bt = b.map(tz); bt[pos] = 'k';
            return { s: s, a: a, b: b, pos: pos, k: b[pos], fs: fs, fk: fk, schluessel: [pkey(a, b)],
              text: 'Die Vektoren \\(\\vec{a} = ' + spalte(a) + '\\) und \\(\\vec{b} = ' + spalte(bt, String) + '\\) sind kollinear: \\(\\vec{b} = s \\cdot \\vec{a}\\). Bestimme \\(s\\) und \\(k\\).' };
          } },
        eingabe: function(A){ return { s: tz(A.s), k: tz(A.k) }; },
        fehler: function(A){ return [[{ s: tz(A.fs), k: tz(A.fk) }, 'Vielfaches'], [{ s: tz(A.s), k: tz(-A.k) }, 'Faktor']]; },
        pruefen: function(A, e){
          if (gl(e.s, A.s) && gl(e.k, A.k)) return null;
          if (gl(e.k, A.fk) || gl(e.s, A.fs)) return 'Kollinear heisst: \\(\\vec{b}\\) ist ein <b>Vielfaches</b> von \\(\\vec{a}\\). Es wird multipliziert, nicht addiert.';
          if (gl(e.s, A.s)) return 'Der Faktor \\(s\\) stimmt. Mit demselben Faktor entsteht auch die andere Komponente — samt Vorzeichen.';
          if (gl(e.k, A.k)) return '\\(k\\) stimmt, \\(s\\) nicht: \\(s\\) ist die Zahl, mit der du \\(\\vec{a}\\) multiplizierst, um \\(\\vec{b}\\) zu erhalten.';
          if (gl(e.s * A.s, 1)) return 'Du hast den Kehrwert: Gefragt ist \\(\\vec{b} = s \\cdot \\vec{a}\\), nicht umgekehrt.';
          return 'Vergleich die Komponenten, die du von beiden Vektoren kennst: Womit musst du die von \\(\\vec{a}\\) multiplizieren?'; },
        loesung: function(A){ var q = 1 - A.pos; return tz(A.a[q]) + ' \\cdot s = ' + tz(A.b[q]) + ' \\Rightarrow s = ' + tz(A.s) + ' \\qquad k = ' + tz(A.s) + ' \\cdot ' + kl(A.a[A.pos]) + ' = ' + tz(A.k); } },

      /* ---------- Kapitel 3 ---------- */
      'betrag': { felder: ['w'],
        neu: function(){
          for (;;){
            var n = Math.random() < 0.24 ? 3 : 2, a, q;      // nach den Verwerfungen unten bleiben rund 30 % im Raum
            if (Math.random() < 0.55){
              if (n === 2) a = ausTripel().v; else { q = zufall(QUADRUPEL); a = mischen(q.slice(0, 3)).map(function(x){ return vz() * x; }); }
            } else a = vek(n, -9, 9);
            if (a.indexOf(0) >= 0 || a.filter(function(x){ return x < 0; }).length === 0 && Math.random() < 0.6) continue;
            var l = lang(a), sb = a.reduce(function(p, x){ return p + Math.abs(x); }, 0), nq = summeQ(a);
            if (sb === nq || gl(Math.abs(a.reduce(function(p, x){ return p + x; }, 0)), l)) continue;      // «Komponenten addiert» darf nicht stimmen
            return { n: n, a: a, l: l, nq: nq, sb: sb, schluessel: [ekey(a)], muster: '\\(|\\vec{a}| ' + (gl(l, Math.round(l)) ? '=' : '\\approx') + '\\) {w}',
              text: 'Berechne den Betrag von \\(\\vec{a} = ' + spalte(a) + '\\).' + RUNDE };
          } },
        eingabe: function(A){ return { w: t2(A.l) }; },
        fehler: function(A){ return [[{ w: String(A.nq) }, 'Wurzel'], [{ w: String(A.sb) }, 'Pythagoras'], [{ w: t2(-A.l) }, 'nie negativ']]; },
        pruefen: function(A, e){
          if (nah(e.w, A.l, 0.011)) return null;
          if (gl(e.w, A.nq)) return 'Das ist erst die Summe der Quadrate — es fehlt die Wurzel.';
          if (e.w < 0) return 'Ein Betrag ist eine Länge und nie negativ.';
          if (gl(e.w, A.sb) || gl(e.w, Math.abs(A.a.reduce(function(p, x){ return p + x; }, 0)))) return PYTH;
          if (nah(e.w, A.l, 0.1)) return 'Fast. Runde erst am Schluss und auf zwei Dezimalen.';
          return 'Quadriere jede Komponente, addiere die Quadrate, zieh die Wurzel. Ein Quadrat ist nie negativ: \\((-3)^2 = 9\\).'; },
        loesung: function(A){ return '|\\vec{a}| = ' + betragTex(A.a); } },

      'abstand': { felder: ['w'],
        neu: function(){
          for (;;){
            var Aa = vek(2, -8, 8), v = Math.random() < 0.5 ? ausTripel().v : vek(2, -9, 9), Bb = plusV(Aa, v);
            if (v[0] === 0 || v[1] === 0 || null_(Aa) || null_(Bb) || Math.max(Math.abs(Bb[0]), Math.abs(Bb[1])) > 12) continue;
            var l = lang(v), fs = lang(plusV(Aa, Bb)), fb = Math.abs(v[0]) + Math.abs(v[1]);
            if (nah(fs, l, 0.1) || nah(fs, fb, 0.1) || nah(fs, summeQ(v), 0.1) || fb === summeQ(v) || nah(Math.abs(lang(Bb) - lang(Aa)), l, 0.1)) continue;
            return { A: Aa, B: Bb, v: v, l: l, fs: fs, fb: fb, schluessel: [pkey(Aa, Bb)], muster: '\\(|\\vec{AB}| ' + (gl(l, Math.round(l)) ? '=' : '\\approx') + '\\) {w}',
              text: 'Wie weit sind die Punkte \\(A' + punkt(Aa) + '\\) und \\(B' + punkt(Bb) + '\\) voneinander entfernt?' + RUNDE };
          } },
        eingabe: function(A){ return { w: t2(A.l) }; },
        fehler: function(A){ return [[{ w: t2(A.fs) }, 'Verbindungsvektor'], [{ w: String(A.fb) }, 'Pythagoras'], [{ w: String(summeQ(A.v)) }, 'Wurzel']]; },
        pruefen: function(A, e){
          if (nah(e.w, A.l, 0.011)) return null;
          if (nah(e.w, A.fs, 0.011)) return 'Für den Abstand brauchst du den <b>Verbindungsvektor</b> \\(\\vec{AB}\\): Spitze minus Fuss — nicht die Summe der Ortsvektoren.';
          if (gl(e.w, summeQ(A.v))) return 'Das ist erst die Summe der Quadrate — es fehlt die Wurzel.';
          if (gl(e.w, A.fb)) return PYTH;
          if (e.w < 0) return 'Ein Abstand ist nie negativ.';
          if (nah(e.w, A.l, 0.1)) return 'Fast. Runde erst am Schluss und auf zwei Dezimalen.';
          return 'Zwei Schritte: zuerst \\(\\vec{AB}\\) (Spitze minus Fuss), dann sein Betrag.'; },
        loesung: function(A){ return '\\vec{AB} = ' + spalte(A.v) + ' \\qquad |\\vec{AB}| = ' + betragTex(A.v); } },

      'laenge': { felder: ['x', 'y'], muster: '\\(\\vec{v} =\\) ' + fSpalte(2),
        neu: function(){
          for (;;){
            var T = ausTripel(), f = zufall([2, 3, 0.5, 1.5, 4, 0.2, 0.4]), gegen = Math.random() < 0.4, L = runde(f * T.l, 4), v = malV((gegen ? -1 : 1) * f, T.v).map(function(x){ return runde(x, 4); });
            if (T.l > 30 && f > 2 || !gl(v[0], runde(v[0], 2)) || !gl(v[1], runde(v[1], 2)) || gl(L, 1)) continue;
            return { a: T.v, la: T.l, L: L, f: f, gegen: gegen, v: v, schluessel: [ekey(T.v)],
              text: 'Gesucht ist der Vektor \\(\\vec{v}\\) mit der Länge \\(' + tz(L) + '\\), der ' + (gegen ? 'in die <b>Gegenrichtung</b> von' : 'in dieselbe Richtung zeigt wie') + ' \\(\\vec{a} = ' + spalte(T.v) + '\\)' + (gegen ? ' zeigt' : '') + '.' };
          } },
        eingabe: function(A){ return alsEingabe(A.v); },
        fehler: function(A){ return [[alsEingabe(malV((A.gegen ? -1 : 1) * A.L, A.a)), 'Einheitsvektor'], [alsEingabe(malV(-1, A.v)), 'Länge stimmt'],
          [alsEingabe(malV((A.gegen ? -1 : 1) / A.la, A.a).map(function(x){ return runde(x, 4); })), 'Länge 1']]; },
        pruefen: function(A, e){
          var w = eV(e, 2), ea = malV((A.gegen ? -1 : 1) / A.la, A.a);
          if (nahV(w, A.v, 0.011)) return null;
          if (nahV(w, A.v, 0.006 * A.L + 0.011)) return 'Fast. Du hast mit einem gerundeten Einheitsvektor weitergerechnet. Rechne mit dem Bruch \\(\\dfrac{1}{|\\vec{a}|}\\) weiter und runde erst am Schluss.';
          if (nahV(w, malV(-1, A.v), 0.011)) return A.gegen ? 'Die Länge stimmt. Für die Gegenrichtung wechseln beide Komponenten das Vorzeichen.' : 'Die Länge stimmt, aber dein Pfeil zeigt in die Gegenrichtung.';
          if (nahV(w, malV(A.L, A.a), 0.011) || nahV(w, malV(-A.L, A.a), 0.011)) return 'Zuerst normieren: Teil \\(\\vec{a}\\) durch seinen Betrag. Erst der <b>Einheitsvektor</b> wird mit der Länge multipliziert.';
          if (nahV(w, ea, 0.011) || nahV(w, malV(-1, ea), 0.011)) return 'Das ist ein Vektor der Länge 1. Er muss noch auf die Länge \\(' + tz(A.L) + '\\) gestreckt werden.';
          if (nah(lang(w), A.L, 0.02)) return 'Die Länge stimmt, die Richtung nicht: \\(\\vec{v}\\) muss ein Vielfaches von \\(\\vec{a}\\) sein.';
          return 'Drei Schritte: Betrag von \\(\\vec{a}\\) berechnen, \\(\\vec{a}\\) durch den Betrag teilen (Einheitsvektor), mit der gewünschten Länge multiplizieren.'; },
        loesung: function(A){ return '|\\vec{a}| = ' + tz(A.la) + ' \\qquad \\vec{e}_a = \\dfrac{1}{' + tz(A.la) + '} \\cdot ' + spalte(A.a) + ' \\qquad \\vec{v} = ' + (A.gegen ? '-' : '') + tz(A.L) + ' \\cdot \\vec{e}_a = ' + spalte(A.v); } },

      /* ---------- Kapitel 4 ---------- */
      'polar-komp': { felder: ['x', 'y'], muster: '\\(\\vec{a} \\approx\\) ' + fSpalte(2),
        neu: function(){
          for (;;){
            var r = Math.random() < 0.7 ? zufall(bereich(2, 12)) : zufall([2.5, 3.5, 4.5, 6.5, 7.5]), p = Math.random() < 0.5 ? 5 * zufall(bereich(1, 71)) : zufall(bereich(1, 359));
            if (p % 90 === 0) continue;
            var w = p * Math.PI / 180, v = [r * Math.cos(w), r * Math.sin(w)], sw = [v[1], v[0]], rad = [r * Math.cos(p), r * Math.sin(p)], ab = [Math.abs(v[0]), Math.abs(v[1])];
            if (nahV(v, sw, 0.3) || nahV(v, rad, 0.3) || nahV(sw, rad, 0.3) || nahV(ab, rad, 0.3) || nahV(ab, sw, 0.3)) continue;
            if (Math.abs(v[0]) < 0.3 || Math.abs(v[1]) < 0.3) continue;
            return { r: r, p: p, v: v, sw: sw, rad: rad, ab: ab, schluessel: [okey(r, p)],
              text: 'Ein Vektor hat die Polarform \\((r;\\ \\varphi) = (' + tz(r) + ';\\ ' + p + '^\\circ)\\). Berechne seine Komponenten auf zwei Dezimalen.' };
          } },
        eingabe: function(A){ return alsEingabe(A.v, t2); },
        fehler: function(A){
          var f = [[alsEingabe(A.sw, t2), 'vertauscht'], [alsEingabe(A.rad, t2), 'Grad']];
          if (A.v[0] < 0 || A.v[1] < 0) f.push([alsEingabe(A.ab, t2), 'Vorzeichen']);
          return f; },
        pruefen: function(A, e){
          var w = eV(e, 2);
          if (nahV(w, A.v, 0.015)) return null;
          if (nahV(w, A.sw, 0.015)) return 'Sinus und Cosinus sind vertauscht: Die \\(x\\)-Komponente gehört zum Cosinus, die \\(y\\)-Komponente zum Sinus.';
          if (nahV(w, A.rad, 0.015)) return 'Dein Rechner rechnet im Bogenmass. Stell ihn auf <b>Grad</b> (DEG) und rechne nochmals.';
          if (nahV([Math.abs(w[0]), Math.abs(w[1])], A.ab, 0.015)) return 'Die Beträge stimmen, die Vorzeichen nicht. Sinus und Cosinus liefern sie selbst — in welchem Quadranten liegt der Pfeil bei \\(' + A.p + '^\\circ\\)?';
          if (nahV(w, A.v, 0.12)) return 'Fast. Runde erst am Schluss — nicht schon den Sinus- oder Cosinuswert.';
          return 'Rechne \\(a_1 = r \\cdot \\cos\\varphi\\) und \\(a_2 = r \\cdot \\sin\\varphi\\), den Rechner auf Grad.'; },
        loesung: function(A){ return 'a_1 = ' + tz(A.r) + ' \\cdot \\cos ' + A.p + '^\\circ ' + gleichOderRund(A.v[0]) + ' \\qquad a_2 = ' + tz(A.r) + ' \\cdot \\sin ' + A.p + '^\\circ ' + gleichOderRund(A.v[1]); } },

      'komp-polar': { felder: ['r', 'p'],
        neu: function(){
          for (;;){
            var a = vek(2, -9, 9);
            if (null_(a)) continue;
            var achse = a[0] === 0 || a[1] === 0;
            if (achse && Math.random() < 0.85) continue;
            var po = polar(a), roh = a[0] === 0 ? null : grad(Math.atan(a[1] / a[0])), q = achse ? 0 : a[0] > 0 ? (a[1] > 0 ? 1 : 4) : (a[1] > 0 ? 2 : 3);
            if (!achse && Math.abs(Math.abs(a[0]) - Math.abs(a[1])) < 1 && Math.random() < 0.7) continue;
            return { a: a, r: po[0], p: po[1], roh: roh, q: q, sb: Math.abs(a[0]) + Math.abs(a[1]), schluessel: [ekey(a)],
              muster: '\\(r ' + (gl(po[0], Math.round(po[0])) ? '=' : '\\approx') + '\\) {r} &nbsp; \\(\\varphi ' + (gl(po[1], Math.round(po[1])) ? '=' : '\\approx') + '\\) {p}°',
              text: 'Schreib \\(\\vec{a} = ' + spalte(a) + '\\) in Polarform \\((r;\\ \\varphi)\\), mit \\(0^\\circ \\leq \\varphi \\lt 360^\\circ\\).' + RUNDE };
          } },
        eingabe: function(A){ return { r: t2(A.r), p: t2(A.p) }; },
        fehler: function(A){
          var f = A.q === 0 ? [] : [[{ r: String(A.sb), p: t2(A.p) }, 'Pythagoras']];
          if (A.q === 0) f.push([{ r: t2(A.r), p: t2((A.p + 180) % 360) }, 'Gegenrichtung']);
          if (A.q === 2 || A.q === 3) f.push([{ r: t2(A.r), p: t2(A.roh) }, 'Quadranten']);
          if (A.q === 4) f.push([{ r: t2(A.r), p: t2(A.roh) }, 'zwischen'], [{ r: t2(A.r), p: t2(A.roh + 180) }, 'Gegenrichtung']);
          if (A.q === 1 && Math.abs(90 - 2 * A.p) > 0.5) f.push([{ r: t2(A.r), p: t2(90 - A.p) }, 'Quotienten']);
          return f; },
        pruefen: function(A, e){
          var rOk = nah(e.r, A.r, 0.015), pOk = nah(e.p, A.p, 0.02);
          if (rOk && pOk) return null;
          if (pOk) return gl(e.r, A.sb) || gl(e.r, Math.abs(A.a[0] + A.a[1])) ? 'Der Winkel stimmt. ' + PYTH : e.r < 0 ? 'Der Winkel stimmt. \\(r\\) ist ein Betrag und nie negativ.' : 'Der Winkel stimmt. Für \\(r\\): Wurzel aus der Summe der Quadrate beider Komponenten.';
          var vor = rOk ? '\\(r\\) stimmt. ' : '';
          if (nah(e.p, A.p - 360, 0.02)) return vor + 'Die Richtung stimmt. Verlangt ist aber ein Winkel zwischen \\(0^\\circ\\) und \\(360^\\circ\\): Zähl \\(360^\\circ\\) dazu.';
          if (A.q !== 0 && nah(e.p, A.roh, 0.02)) return vor + 'Das ist der Wert, den der Rechner für \\(\\arctan\\dfrac{a_2}{a_1}\\) zeigt. Skizzier den Pfeil: In welchem Quadranten liegt er wirklich?';
          if (nah(Math.abs(e.p - A.p), 180, 0.02)) return vor + 'Dein Winkel zeigt genau in die Gegenrichtung. Prüf an den Vorzeichen der Komponenten, wohin der Pfeil zeigt.';
          if (A.q === 1 && nah(e.p, 90 - A.p, 0.02)) return vor + 'Im Quotienten steht \\(a_2\\) oben: \\(\\tan\\varphi = \\dfrac{a_2}{a_1}\\).';
          if (A.q === 0) return vor + 'Der Pfeil liegt auf einer Achse: Der Winkel ist \\(0^\\circ\\), \\(90^\\circ\\), \\(180^\\circ\\) oder \\(270^\\circ\\) — lies ihn aus einer Skizze ab.';
          return vor + 'Für den Winkel: \\(\\tan\\varphi = \\dfrac{a_2}{a_1}\\) — und dann mit einer Skizze den Quadranten prüfen.'; },
        loesung: function(A){
          var s = 'r = ' + betragTex(A.a) + ' \\qquad ';
          if (A.q === 0) return s + '\\text{Der Pfeil liegt auf einer Achse: } \\varphi = ' + tz(A.p) + '^\\circ';
          s += '\\arctan\\dfrac{' + tz(A.a[1]) + '}{' + tz(A.a[0]) + '} ' + gleichOderRund(A.roh) + '^\\circ \\qquad ';
          return s + (A.q === 1 ? '\\text{1. Quadrant: } \\varphi ' + gleichOderRund(A.p) + '^\\circ'
            : A.q === 4 ? '\\text{4. Quadrant: } \\varphi ' + gleichOderRund(A.roh) + '^\\circ + 360^\\circ = ' + t2(A.p) + '^\\circ'
            : '\\text{' + A.q + '. Quadrant } (a_1 \\lt 0)\\text{: } \\varphi ' + gleichOderRund(A.roh) + '^\\circ + 180^\\circ = ' + t2(A.p) + '^\\circ'); } },

      'quadrant': { felder: ['w'], muster: '\\(\\varphi\\) ist {w:der Rechnerwert selbst|der Rechnerwert + 180°|der Rechnerwert + 360°}',
        WAHL: ['der Rechnerwert selbst', 'der Rechnerwert + 180°', 'der Rechnerwert + 360°'],
        neu: function(){
          for (;;){
            var a = vek(2, -9, 9);
            if (a[0] === 0 || a[1] === 0 || Math.abs(a[0]) === Math.abs(a[1]) && Math.random() < 0.7) continue;
            var q = a[0] > 0 ? (a[1] > 0 ? 1 : 4) : (a[1] > 0 ? 2 : 3);
            if (q === 1 && Math.random() < 0.6) continue;
            var roh = grad(Math.atan(a[1] / a[0]));
            return { a: a, q: q, roh: roh, p: polar(a)[1], i: q === 1 ? 0 : q === 4 ? 2 : 1, schluessel: [ekey(a)],
              text: 'Für \\(\\vec{a} = ' + spalte(a) + '\\) zeigt der Rechner \\(\\arctan\\dfrac{a_2}{a_1} ' + gleichOderRund(roh) + '^\\circ\\). Wie gross ist der Winkel \\(\\varphi\\) der Polarform (zwischen \\(0^\\circ\\) und \\(360^\\circ\\))?' };
          } },
        eingabe: function(A){ return { w: TYPEN.quadrant.WAHL[A.i] }; },
        fehler: function(A){ return TYPEN.quadrant.WAHL.filter(function(w, i){ return i !== A.i; }).map(function(w){ return [{ w: w }, null]; }); },
        pruefen: function(A, e){
          var i = TYPEN.quadrant.WAHL.indexOf(e.w);
          if (i === A.i) return null;
          if (i === 0) return A.q === 4 ? 'Der Rechnerwert ist negativ. Verlangt ist ein Winkel zwischen \\(0^\\circ\\) und \\(360^\\circ\\).'
            : 'Der Rechner liefert nur Winkel zwischen \\(-90^\\circ\\) und \\(90^\\circ\\) — dort ist \\(a_1\\) positiv. Hier ist \\(a_1\\) negativ: Skizzier den Pfeil.';
          if (i === 1) return A.q === 1 ? 'Beide Komponenten sind positiv: Der Pfeil liegt im 1. Quadranten, der Rechnerwert auch.'
            : '\\(a_1\\) ist positiv: Der Rechner zeigt schon die richtige Richtung, nur als negativen Winkel. Mit \\(+180^\\circ\\) würde der Pfeil umgedreht.';
          return A.q === 1 ? 'Beide Komponenten sind positiv: Der Pfeil liegt im 1. Quadranten, der Rechnerwert auch — und er liegt schon zwischen \\(0^\\circ\\) und \\(360^\\circ\\).'
            : 'Mit \\(+360^\\circ\\) bleibt die Richtung dieselbe wie beim Rechnerwert. Die ist hier aber falsch, denn \\(a_1\\) ist negativ.'; },
        loesung: function(A){
          return A.q === 1 ? '\\text{1. Quadrant: } \\varphi ' + gleichOderRund(A.p) + '^\\circ'
            : A.q === 4 ? '\\text{4. Quadrant } (a_1 \\gt 0,\\ a_2 \\lt 0)\\text{:} \\qquad \\varphi ' + gleichOderRund(A.roh) + '^\\circ + 360^\\circ = ' + t2(A.p) + '^\\circ'
            : '\\text{' + A.q + '. Quadrant } (a_1 \\lt 0)\\text{:} \\qquad \\varphi ' + gleichOderRund(A.roh) + '^\\circ + 180^\\circ = ' + t2(A.p) + '^\\circ'; } },

      /* ---------- Kapitel 5 ---------- */
      'linearkombi': { felder: ['s', 't'], muster: '\\(s =\\) {s} &nbsp; \\(t =\\) {t}',
        neu: function(){
          for (;;){
            var a = vek(2, -4, 4), b = vek(2, -4, 4), s = zufall(bereich(-3, 3, [0])), t = zufall(bereich(-3, 3, [0]));
            if (a[0] * b[1] - a[1] * b[0] === 0 || a.indexOf(0) >= 0 && b.indexOf(0) >= 0) continue;
            if (a[1] === b[0]) continue;      // sonst liefert «Gleichung aus einem Vektor statt aus einer Zeile» dasselbe System
            if ((a.indexOf(0) >= 0 || b.indexOf(0) >= 0) && Math.random() < 0.65) continue;      // Nullkomponenten selten: eine Gleichung wäre sofort gelöst
            var c = plusV(malV(s, a), malV(t, b));
            if (Math.max(Math.abs(c[0]), Math.abs(c[1])) > 14 || null_(c)) continue;
            return { a: a, b: b, c: c, s: s, t: t, schluessel: [pkey(a, b)],
              text: 'Zerlege \\(\\vec{c} = ' + spalte(c) + '\\) in die Richtungen \\(\\vec{a} = ' + spalte(a) + '\\) und \\(\\vec{b} = ' + spalte(b) + '\\): Bestimme \\(s\\) und \\(t\\) mit \\(\\vec{c} = s \\cdot \\vec{a} + t \\cdot \\vec{b}\\).' };
          } },
        eingabe: function(A){ return { s: tz(A.s), t: tz(A.t) }; },
        fehler: function(A){ var f = [[{ s: tz(A.s + 1), t: tz(A.t) }, 'Probe'], [{ s: tz(-A.s), t: tz(-A.t) }, null]]; if (A.s !== A.t) f.push([{ s: tz(A.t), t: tz(A.s) }, 'Vertauscht']); return f; },
        pruefen: function(A, e){
          if (gl(e.s, A.s) && gl(e.t, A.t)) return null;
          if (gl(e.s, A.t) && gl(e.t, A.s)) return 'Vertauscht: \\(s\\) gehört zu \\(\\vec{a}\\), \\(t\\) zu \\(\\vec{b}\\).';
          var p = plusV(malV(e.s, A.a), malV(e.t, A.b)), o = gl(p[0], A.c[0]), u = gl(p[1], A.c[1]);
          if (o) return 'Mach die Probe: Die obere Gleichung geht mit deinen Werten auf, die untere nicht. Beide müssen stimmen.';
          if (u) return 'Mach die Probe: Die untere Gleichung geht mit deinen Werten auf, die obere nicht. Beide müssen stimmen.';
          return 'Mach die Probe: Mit deinen Werten entsteht \\(' + spalte(p) + '\\). Stell zwei Gleichungen auf — eine für die oberen, eine für die unteren Komponenten — und löse das System.'; },
        loesung: function(A){ return lin2(A.a[0], A.b[0]) + ' = ' + tz(A.c[0]) + ' \\qquad ' + lin2(A.a[1], A.b[1]) + ' = ' + tz(A.c[1]) + ' \\qquad s = ' + tz(A.s) + ',\\ t = ' + tz(A.t); } },

      'zerlegbar': { felder: ['w'], muster: 'Antwort: {w:ja, auf genau eine Art|nein|ja, auf unendlich viele Arten}',
        WAHL: ['ja, auf genau eine Art', 'nein', 'ja, auf unendlich viele Arten'],
        neu: function(){
          for (;;){
            var fall = zufall([0, 0, 0, 1, 1, 1, 2, 2]), a = vek(2, -4, 4), b, c, k, m, s, t;
            if (a[0] === 0 || a[1] === 0) continue;
            if (fall === 0){
              b = vek(2, -4, 4); s = zufall(bereich(-3, 3, [0])); t = zufall(bereich(-3, 3, [0]));
              if (a[0] * b[1] - a[1] * b[0] === 0) continue;
              c = plusV(malV(s, a), malV(t, b));
            } else {
              k = zufall([-3, -2, -1, 2, 3]); b = malV(k, a);
              if (fall === 1){ c = vek(2, -9, 9); if (a[0] * c[1] - a[1] * c[0] === 0) continue; }
              else { m = zufall([-2, -1.5, -0.5, 0.5, 1.5, 2.5, 4]); c = malV(m, a); if (c[0] % 1 !== 0 || c[1] % 1 !== 0 || gl(m, k)) continue; }
            }
            if (null_(c) || Math.max(Math.abs(c[0]), Math.abs(c[1]), Math.abs(b[0]), Math.abs(b[1])) > 14) continue;
            return { fall: fall, a: a, b: b, c: c, k: k, m: m, s: s, t: t, schluessel: [pkey(a, b)],
              text: 'Lässt sich \\(\\vec{c} = ' + spalte(c) + '\\) als Linearkombination \\(s \\cdot \\vec{a} + t \\cdot \\vec{b}\\) von \\(\\vec{a} = ' + spalte(a) + '\\) und \\(\\vec{b} = ' + spalte(b) + '\\) schreiben?' };
          } },
        eingabe: function(A){ return { w: TYPEN.zerlegbar.WAHL[A.fall] }; },
        fehler: function(A){ return TYPEN.zerlegbar.WAHL.filter(function(w, i){ return i !== A.fall; }).map(function(w){ return [{ w: w }, null]; }); },
        pruefen: function(A, e){
          var i = TYPEN.zerlegbar.WAHL.indexOf(e.w);
          if (i === A.fall) return null;
          if (A.fall === 0) return i === 1 ? 'Prüf zuerst, ob \\(\\vec{a}\\) und \\(\\vec{b}\\) kollinear sind. Sind sie es nicht, erreichst du mit ihnen jeden Vektor der Ebene.'
            : 'Zwei nicht kollineare Richtungen legen \\(s\\) und \\(t\\) eindeutig fest — wie die beiden Parallelen durch die Spitze von \\(\\vec{c}\\).';
          if (A.fall === 1) return i === 0 ? '\\(\\vec{b}\\) ist ein Vielfaches von \\(\\vec{a}\\): Alle Kombinationen liegen auf einer Geraden durch den Ursprung. Liegt \\(\\vec{c}\\) darauf?'
            : 'Unendlich viele Arten gäbe es nur, wenn auch \\(\\vec{c}\\) ein Vielfaches von \\(\\vec{a}\\) wäre. Prüf das.';
          return i === 0 ? 'Alle drei Vektoren sind kollinear. Dann gibt es mehr als eine Lösung — zum Beispiel einmal nur mit \\(\\vec{a}\\), einmal nur mit \\(\\vec{b}\\).'
            : 'Doch: \\(\\vec{c}\\) ist schon ein Vielfaches von \\(\\vec{a}\\) allein.'; },
        loesung: function(A){
          return A.fall === 0 ? '\\vec{a} \\text{ und } \\vec{b} \\text{ sind nicht kollinear:} \\qquad \\text{genau eine Zerlegung, } s = ' + tz(A.s) + ',\\ t = ' + tz(A.t)
            : A.fall === 1 ? '\\vec{b} = ' + tz(A.k) + ' \\cdot \\vec{a} \\qquad \\vec{c} \\text{ ist kein Vielfaches von } \\vec{a}\\text{: keine Zerlegung}'
            : '\\vec{b} = ' + tz(A.k) + ' \\cdot \\vec{a} \\qquad \\vec{c} = ' + tz(A.m) + ' \\cdot \\vec{a}\\text{: unendlich viele Zerlegungen}'; } },

      'resultierende': { felder: ['w'],
        neu: function(){
          for (;;){
            var art = zufall(['boot', 'drohne', 'kraft']), f = art === 'kraft' ? 10 : 1, v = malV(f, vek(2, -8, 8)), w = malV(f, vek(2, -5, 5));
            if (null_(v) || null_(w) || v[0] * w[1] - v[1] * w[0] === 0) continue;
            if (art !== 'kraft' && lang(w) >= lang(v)) continue;
            var e = plusV(v, w), l = lang(e), fb = lang(v) + lang(w), fd = lang(minusV(v, w));
            if (e[0] === 0 || e[1] === 0) continue;      // sonst liefert «Komponenten addiert» den Betrag
            if (art === 'boot' && lang(w) > 3) continue;      // Strömung höchstens 3 m/s
            if (null_(e) || nah(fb, l, 0.15 * f) || nah(fd, l, 0.15 * f) || nah(fb, fd, 0.15 * f)) continue;
            var ein = art === 'kraft' ? 'N' : 'm/s', E = '\\,\\text{' + ein + '}';
            var text = art === 'boot' ? 'Ein Boot fährt mit der Eigengeschwindigkeit \\(\\vec{v} = ' + spalte(v) + E + '\\) durch einen Fluss. Die Strömung hat die Geschwindigkeit \\(\\vec{w} = ' + spalte(w) + E + '\\). Wie schnell ist das Boot über Grund?'
              : art === 'drohne' ? 'Eine Drohne fliegt mit der Eigengeschwindigkeit \\(\\vec{v} = ' + spalte(v) + E + '\\). Der Wind weht mit \\(\\vec{w} = ' + spalte(w) + E + '\\). Wie schnell ist die Drohne über Grund?'
              : 'An einem Haken ziehen die Kräfte \\(\\vec{F}_1 = ' + spalte(v) + E + '\\) und \\(\\vec{F}_2 = ' + spalte(w) + E + '\\). Wie gross ist der Betrag der resultierenden Kraft?';
            return { art: art, v: v, w: w, e: e, l: l, fb: fb, fd: fd, ein: ein, schluessel: [pkey(v, w)],
              muster: '\\(' + (art === 'kraft' ? '|\\vec{F}_1 + \\vec{F}_2|' : '|\\vec{v} + \\vec w|') + ' ' + (gl(l, Math.round(l)) ? '=' : '\\approx') + '\\) {w} ' + ein, text: text + RUNDE };
          } },
        eingabe: function(A){ return { w: t2(A.l) }; },
        fehler: function(A){ return [[{ w: t2(A.fb) }, 'Beträge'], [{ w: t2(A.fd) }, 'subtrahiert']]; },
        pruefen: function(A, e){
          if (nah(e.w, A.l, 0.011)) return null;
          if (nah(e.w, A.fb, 0.011)) return 'Du hast die <b>Beträge</b> addiert. Das stimmt nur, wenn beide Pfeile in dieselbe Richtung zeigen (oder einer der Nullvektor ist). Addiere zuerst die Vektoren, bilde dann den Betrag.';
          if (nah(e.w, A.fd, 0.011)) return 'Die beiden Vektoren überlagern sich: Sie werden addiert, nicht subtrahiert.';
          if (e.w < 0) return 'Ein Betrag ist nie negativ.';
          if (nah(e.w, A.l, 0.1)) return 'Fast. Runde erst am Schluss und auf zwei Dezimalen.';
          return 'Zwei Schritte: die Vektoren komponentenweise addieren, dann den Betrag der Summe berechnen.'; },
        loesung: function(A){ return spalte(A.v) + ' + ' + spalte(A.w) + ' = ' + spalte(A.e) + ' \\qquad ' + betragTex(A.e) + '\\,\\text{' + A.ein + '}'; } }
    };

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false, gestellt = [];
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie'), bild = box.querySelector('.ue-bild');
      function neu(){
        // Trifft der Wurf eine feste Aufgabe (FEST) oder eine der letzten vier dieser Serie, wird neu gewürfelt.
        var v = 0;
        do { A = T.neu(); v++; } while (v < 200 && (gesperrt(A) || gestellt.indexOf(A.schluessel.join('#')) >= 0));
        gestellt.push(A.schluessel.join('#')); if (gestellt.length > 4) gestellt.shift();
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = A.muster || T.muster;      // ein Typ mit wechselnden Feldern nennt sein Muster je Aufgabe
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + ({ x: 'erste Komponente', y: 'zweite Komponente', z: 'dritte Komponente' }[f] || f) + '" data-f="' + f + '">';
            return '<select aria-label="Antwort" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        if (bild && T.bild){
          while (bild.firstChild) bild.removeChild(bild.firstChild);
          var fe = T.fenster;
          bild.setAttribute('viewBox', '0 0 190 190');
          T.bild(A, Achsen(bild, { w: 190, h: 190, x0: fe[0] - 0.4, x1: fe[1] + 0.4, y0: fe[2] - 0.4, y1: fe[3] + 0.4, r: 3.5, pfeil: 6, xm: [1], ym: [1], spitze: 8, schrift: 11 }));
        }
        setzen(auf); setzen(ein);
      }
      function pruefen(){
        if (geloest) return;   // nach ✓ zählt erst die nächste Aufgabe
        var e = {}, leer = false, kaputt = false, komma = false;
        ein.querySelectorAll('select').forEach(function(w){ e[w.dataset.f] = w.value; if (!w.value) leer = true; });
        ein.querySelectorAll('input').forEach(function(i){
          var r = lesen(i.value); e[i.dataset.f] = r.wert;
          if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; if (r.komma) komma = true;
          i.classList.toggle('falsch', !r.leer && isNaN(r.wert)); });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = ein.querySelector('select') ? 'Wähle eine Antwort aus.' : ein.querySelectorAll('input').length > 1 ? 'Fülle alle Felder aus.' : 'Trag deine Antwort ins Feld ein.'; return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'In jedes Feld gehört eine Zahl, zum Beispiel <code>-3</code>, <code>0.5</code> oder <code>1/2</code>.'; return; }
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
     <svg class="mini" data-fenster="x0,x1,y0,y1"
       data-pfeile="xa,ya,xb,yb,farbe[,name[,seite]];…"   Pfeile; farbe a | b | c | rot | tinte, dazu «d» für dünn, «s» für gestrichelt (z. B. «cd»)
       data-punkte="x,y[,name[,dx,dy]];…"                 Punkte mit Namen
       data-linien="xa,ya,xb,yb;…"                        gestrichelte Hilfslinien
       data-schritte="xa,ya,xb,yb"                        Komponentenschritte eines Pfeils mit Zahlen */
  document.querySelectorAll('svg.mini:not(.ue-bild)').forEach(function(svg){
    var D = svg.dataset, fe = (D.fenster || '-5,5,-5,5').split(',').map(Number);
    var w = 150, h = 150 * (fe[3] - fe[2]) / (fe[1] - fe[0]);
    svg.setAttribute('viewBox', '0 0 150 ' + h.toFixed(1)); svg.setAttribute('role', 'img');
    var K = Achsen(svg, { w: w, h: h, x0: fe[0], x1: fe[1], y0: fe[2], y1: fe[3], r: 2.6, xm: [1], ym: [1], pfeil: 6, spitze: 7, schrift: 10 });
    if (D.linien) D.linien.split(';').forEach(function(s){ var q = s.split(',').map(Number); K.strecke(q[0], q[1], q[2], q[3], 'lot'); });
    if (D.schritte){ var q = D.schritte.split(',').map(Number); schritte(K, [q[0], q[1]], [q[2], q[3]], z); }
    if (D.pfeile) D.pfeile.split(';').forEach(function(s){
      var q = s.split(','), f = q[4] || 'a', cls = 'v-' + f.replace(/[ds]$/, '').replace(/[ds]$/, '');
      if (/d/.test(f.slice(1)) ) cls += ' duenn'; if (/s/.test(f.slice(1))) cls += ' strich';
      K.pfeil(+q[0], +q[1], +q[2], +q[3], cls);
      if (q[5]){ var m = q[5].match(/^(.*?)([a-zA-Z])$/); K.vname(+q[0], +q[1], +q[2], +q[3], m ? m[1] : '', m ? m[2] : q[5], cls.split(' ')[0], q[6] ? +q[6] : 1); }
    });
    if (D.punkte) D.punkte.split(';').forEach(function(s){ var q = s.split(',');
      K.punkt(+q[0], +q[1], 'p-pkt', q[2] || '', q[3] == null ? 6 : +q[3], q[4] == null ? -6 : +q[4]); });
    if (!svg.getAttribute('aria-label')) svg.setAttribute('aria-label', 'Koordinatensystem mit Pfeilen zur Aufgabe');
  });
})();
</script>
