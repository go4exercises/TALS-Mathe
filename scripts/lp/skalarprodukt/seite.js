<script>
/* Leitprogramm Skalarprodukt — Simulationen mit Aufgabenleiste, Übungen mit Rückmeldung, Minibilder.
   Notation wie auf den Themenseiten SP 4.3a–d: Vektoren mit Pfeil, Spalten, Punkte A(x | y),
   Zwischenwinkel φ, Normalprojektion (Schatten). Leiste und Übungsgerüst wie im Leitprogramm
   Funktionen: Graphen und Transformationen (scripts/lp/funktionen-transformationen/seite.js);
   eigen sind die ziehbaren Pfeilspitzen, der Schatten und das drehbare Raumbild.
   Eine Farbe, eine Bedeutung (HOWTO-leitprogramme §15, gleich wie in den Clips):
   blau = der erste Vektor (a, Weg s) · orange = der zweite Vektor (b, Kraft F) ·
   grün = Schatten in Richtung von a, Skalarprodukt positiv, spitzer Winkel ·
   rot = Schatten gegen a, Skalarprodukt negativ, stumpfer Winkel ·
   Tinte = Figur, Punkte, Lot, rechter Winkel (Skalarprodukt null).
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
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  var gl = function(a, b){ return Math.abs(a - b) < 1e-9; };
  var nah = function(a, b){ return Math.abs(a - b) < 0.006; };       // zwei Dezimalen

  /* ---------- Vektorrechnung ---------- */
  function skp(a, b){ var s = 0; for (var i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }
  function btr(a){ return Math.sqrt(skp(a, a)); }
  function diff(p, q){ return p.map(function(x, i){ return x - q[i]; }); }       // Spitze minus Fuss: von q nach p
  function mal(k, a){ return a.map(function(x){ return k * x; }); }
  // Wurzel aus dem Produkt der Quadrate (nicht Produkt der Wurzeln): So ist der Cosinus paralleler Vektoren genau ±1.
  function cosw(a, b){ var c = skp(a, b) / Math.sqrt(skp(a, a) * skp(b, b)); if (Math.abs(Math.abs(c) - 1) < 1e-12) c = c > 0 ? 1 : -1; return Math.max(-1, Math.min(1, c)); }
  function acosd(c){ return Math.acos(c) * 180 / Math.PI; }
  function winkel(a, b){ return acosd(cosw(a, b)); }
  function kollinear(a, b){
    if (a.length === 2) return a[0] * b[1] - a[1] * b[0] === 0;
    return a[1] * b[2] - a[2] * b[1] === 0 && a[2] * b[0] - a[0] * b[2] === 0 && a[0] * b[1] - a[1] * b[0] === 0;
  }
  function gleichV(a, b){ return a.length === b.length && a.every(function(x, i){ return gl(x, b[i]); }); }

  /* ---------- LaTeX-Bausteine (Dezimalpunkt; MathJax setzt das Minus) ---------- */
  function tz(n){ return isFinite(n) ? String(runde(n, 4)) : String(n); }
  function kl(n){ return n < 0 ? '(' + tz(n) + ')' : tz(n); }
  function vek(v){ return '\\begin{pmatrix}' + v.map(function(x){ return typeof x === 'string' ? x : tz(x); }).join(' \\\\ ') + '\\end{pmatrix}'; }
  function pkt(n, p){ return n + '(' + p.map(tz).join(' \\mid ') + ')'; }
  function fb(cls, s){ return '\\class{tx-' + cls + '}{' + s + '}'; }
  function prod(a, b){ return a.map(function(x, i){ return (i === 0 ? tz(x) : kl(x)) + ' \\cdot ' + kl(b[i]); }).join(' + '); }
  function summe(p){ return p.map(function(x, i){ return i === 0 ? tz(x) : (x < 0 ? '- ' + tz(-x) : '+ ' + tz(x)); }).join(' '); }
  function wurzel(q){ var w = Math.sqrt(q); return gl(w, Math.round(w)) ? tz(Math.round(w)) : '\\sqrt{' + tz(q) + '}'; }
  /* «= 5» für eine Zahl, die mit st Dezimalen genau ist, sonst «≈ 4.47». */
  function gz(x, st){ var r = runde(x, st), g = Math.abs(r - x) < 1e-9; return (g ? '= ' : '\\approx ') + (g ? tz(r) : r.toFixed(st)); }
  function gzf(x, st, cls, eh){ var r = runde(x, st), g = Math.abs(r - x) < 1e-9; return (g ? '= ' : '\\approx ') + fb(cls, (g ? tz(r) : r.toFixed(st)) + eh); }
  function vzk(s){ return s > 0 ? 'gruen' : s < 0 ? 'rot' : 'tinte'; }
  function teil(t){ return '<span class="nb">\\(' + t + '\\)</span>'; }

  /* ---------- Koordinatensystem ----------
     Gitter, Achsen mit Pfeil und Namen; Pfeile (Vektoren), Winkelbögen, Vielecke; Griffe zum Ziehen.
     Alle Fenster sind in x und y gleich geteilt, sonst würde ein Winkelbogen zur Ellipse. */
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
    var achsen = !o.ohneAchsen;
    if (achsen && y0 <= 0 && y1 >= 0) el(g, 'line', { x1: 0, y1: Y(0), x2: W, y2: Y(0), 'class': 'achse' });
    if (achsen && x0 <= 0 && x1 >= 0) el(g, 'line', { x1: X(0), y1: 0, x2: X(0), y2: H, 'class': 'achse' });
    var pf = o.pfeil || 7, xn = o.xname || 'x', yn = o.yname || 'y';
    var namen = [];
    if (achsen && y0 <= 0 && y1 >= 0){
      el(g, 'polygon', { points: W + ',' + Y(0) + ' ' + (W - pf) + ',' + (Y(0) - pf / 2) + ' ' + (W - pf) + ',' + (Y(0) + pf / 2), 'class': 'pfeil' });
      namen.push([W - 3, Y(0) - pf, 'end', xn]);
    }
    if (achsen && x0 <= 0 && x1 >= 0){
      el(g, 'polygon', { points: X(0) + ',0 ' + (X(0) - pf / 2) + ',' + pf + ' ' + (X(0) + pf / 2) + ',' + pf, 'class': 'pfeil' });
      namen.push([X(0) + pf, pf + 3, 'start', yn]);
    }
    if (achsen){
      (o.xm || []).forEach(function(t){ el(g, 'text', { x: X(t), y: Y(Math.max(0, y0)) + 13, 'text-anchor': 'middle', 'class': 'skala' }, z(t)); });
      (o.ym || []).forEach(function(t){ el(g, 'text', { x: X(Math.max(0, x0)) - 5, y: Y(t) + 4, 'text-anchor': 'end', 'class': 'skala' }, z(t)); });
    }
    var ebene = el(svg, 'g', { 'clip-path': 'url(#' + id + ')' });
    var schilder = el(svg, 'g', {});      // Achsennamen über allem, mit Hof
    namen.forEach(function(n){ el(schilder, 'text', { x: n[0], y: n[1], 'text-anchor': n[2], 'class': 'achsname' }, n[3]); });
    var griffe = el(svg, 'g', {});        // Griffe zuoberst
    /* Belegte Kästen [x0, y0, x1, y1] in Bildpunkten: die Achsennamen fest, dazu in jedem Bild die schon gesetzten Namen. */
    var festK = namen.map(function(n){ return n[2] === 'end' ? [n[0] - 9, n[1] - 9, n[0], n[1] + 3] : [n[0], n[1] - 9, n[0] + 9, n[1] + 4]; }), belegt = [];
    function frei(k){ return !festK.concat(belegt).some(function(b){ return k[0] < b[2] && k[2] > b[0] && k[1] < b[3] && k[3] > b[1]; }); }
    function daten(ev){
      var p = svg.createSVGPoint(); p.x = ev.clientX; p.y = ev.clientY;
      var q = p.matrixTransform(svg.getScreenCTM().inverse());
      return [x0 + q.x / W * (x1 - x0), y1 - q.y / H * (y1 - y0)];
    }
    return {
      X: X, Y: Y, o: o,
      leeren: function(){ while (ebene.firstChild) ebene.removeChild(ebene.firstChild); belegt = []; },
      /* Stelle frei halten: um einen Griff (Kern 5 Punkte), damit kein Name darunter liegt. */
      meiden: function(x, y){ belegt.push([X(x) - 6, Y(y) - 6, X(x) + 6, Y(y) + 6]); },
      strecke: function(xa, ya, xb, yb, cls){
        return el(ebene, 'line', { x1: X(xa), y1: Y(ya), x2: X(xb), y2: Y(yb), 'class': cls });
      },
      vieleck: function(pts, cls){
        return el(ebene, 'polygon', { points: pts.map(function(p){ return X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1); }).join(' '), 'class': cls });
      },
      /* Vektorpfeil von (xa | ya) nach (xb | yb); der Nullvektor ist ein Punkt. */
      pfeil: function(xa, ya, xb, yb, cls, kopf){
        var X1 = X(xa), Y1 = Y(ya), X2 = X(xb), Y2 = Y(yb), L = Math.hypot(X2 - X1, Y2 - Y1), gr = el(ebene, 'g', { 'class': cls });
        if (L < 0.5){ el(gr, 'circle', { cx: X1, cy: Y1, r: 3.4, 'class': 'kopf' }); return gr; }
        var ux = (X2 - X1) / L, uy = (Y2 - Y1) / L, k = Math.min(kopf || 10, L * 0.6);
        el(gr, 'line', { x1: X1, y1: Y1, x2: X2 - ux * k * 0.8, y2: Y2 - uy * k * 0.8 });
        el(gr, 'polygon', { points: X2.toFixed(1) + ',' + Y2.toFixed(1) + ' ' + (X2 - ux * k - uy * k * 0.42).toFixed(1) + ',' + (Y2 - uy * k + ux * k * 0.42).toFixed(1) + ' '
          + (X2 - ux * k + uy * k * 0.42).toFixed(1) + ',' + (Y2 - uy * k - ux * k * 0.42).toFixed(1), 'class': 'kopf' });
        return gr;
      },
      /* Winkelfeld bei (x | y) von der Richtung w0 zur Richtung w1 (Grad, gegen den Uhrzeigersinn, w1 − w0 ≤ 180). */
      bogen: function(x, y, w0, w1, r, cls){
        var cx = X(x), cy = Y(y), a0 = w0 * Math.PI / 180, a1 = w1 * Math.PI / 180;
        return el(ebene, 'path', { d: 'M' + cx.toFixed(1) + ' ' + cy.toFixed(1) + ' L' + (cx + r * Math.cos(a0)).toFixed(1) + ' ' + (cy - r * Math.sin(a0)).toFixed(1)
          + ' A' + r + ' ' + r + ' 0 0 0 ' + (cx + r * Math.cos(a1)).toFixed(1) + ' ' + (cy - r * Math.sin(a1)).toFixed(1) + ' Z', 'class': cls });
      },
      rechter: function(x, y, w0, w1, q, cls){
        var cx = X(x), cy = Y(y), a0 = w0 * Math.PI / 180, a1 = w1 * Math.PI / 180;
        var u = [q * Math.cos(a0), -q * Math.sin(a0)], v = [q * Math.cos(a1), -q * Math.sin(a1)];
        el(ebene, 'path', { d: 'M' + (cx + u[0]).toFixed(1) + ' ' + (cy + u[1]).toFixed(1) + ' L' + (cx + u[0] + v[0]).toFixed(1) + ' ' + (cy + u[1] + v[1]).toFixed(1)
          + ' L' + (cx + v[0]).toFixed(1) + ' ' + (cy + v[1]).toFixed(1), 'class': cls });
        el(ebene, 'circle', { cx: cx + (u[0] + v[0]) / 2, cy: cy + (u[1] + v[1]) / 2, r: 1.6, 'class': 'rw-punkt' });
      },
      text: function(x, y, s, cls, anker){
        var px = Math.max(6, Math.min(W - 6, X(x))), py = Math.max(11, Math.min(H - 4, Y(y) + 4));
        if (!anker || anker === 'middle') belegt.push([px - 2.9 * s.length, py - 9, px + 2.9 * s.length, py + 3]);      // rund 5.8 Punkte je Zeichen
        return el(ebene, 'text', { x: px, y: py, 'text-anchor': anker || 'middle', 'class': 'p-text ' + cls }, s);
      },
      /* Name eines Vektors: Buchstabe(n) mit Pfeil darüber. Liegt an der Stelle schon ein Achsenname, ein Griff oder ein anderer
         Name, rückt er an die nächste freie Stelle (acht Richtungen, bis 26 Punkte). */
      vname: function(x, y, b, cls){
        var br = 5 + 3.4 * b.length, px, py, k, r, i;
        function setze(dx, dy){ px = Math.max(br + 3, Math.min(W - br - 3, X(x) + dx)); py = Math.max(19, Math.min(H - 5, Y(y) + 4 + dy)); k = [px - br, py - 15, px + br, py + 2]; return frei(k); }
        if (!setze(0, 0)){
          suche: for (r = 6; r <= 26; r += 4) for (i = 0; i < 8; i++) if (setze(r * Math.cos(i * Math.PI / 4), -r * Math.sin(i * Math.PI / 4))) break suche;
          if (r > 26) setze(0, 0);
        }
        belegt.push(k);
        var gr = el(ebene, 'g', { 'class': 'vname ' + cls }), d = 'M' + (px - br).toFixed(1) + ' ' + (py - 12.5).toFixed(1) + ' h' + (2 * br) + ' m-3 -2.2 l3 2.2 l-3 2.2';
        el(gr, 'path', { d: d, 'class': 'hof' });
        el(gr, 'text', { x: px, y: py, 'text-anchor': 'middle' }, b);
        el(gr, 'path', { d: d });
        return gr;
      },
      punkt: function(x, y, cls, text, dx, dy, anker){
        if (!isFinite(y) || x < x0 || x > x1 || y < y0 || y > y1) return;
        el(ebene, 'circle', { cx: X(x), cy: Y(y), r: o.r || 3.6, 'class': cls });
        if (text){
          var ty = Y(y) + (dy == null ? -8 : dy);
          if (ty < 11) ty = Y(y) + 16; else if (ty > H - 3) ty = Y(y) - 8;
          el(ebene, 'text', { x: Math.max(6, Math.min(W - 6, X(x) + (dx == null ? 8 : dx))), y: ty, 'text-anchor': anker || 'start', 'class': 'p-text ' + cls }, text);
        }
      },
      /* Griff zum Ziehen: grosse unsichtbare Fläche für den Finger, kleiner sichtbarer Kern.
         nach([x, y]) bekommt Datenkoordinaten; mit den Pfeiltasten geht es ohne Zeigegerät. */
      griff: function(cls, name, nach, wo){
        var gr = el(griffe, 'g', { 'class': 'griff ' + cls, tabindex: '0', role: 'button', 'aria-label': name + ' — ziehen oder mit den Pfeiltasten verschieben' });
        el(gr, 'circle', { r: 22, 'class': 'g-hof' }); el(gr, 'circle', { r: 5.2, 'class': 'g-kern' });
        var aktiv = false;
        gr.addEventListener('pointerdown', function(ev){ ev.preventDefault(); alleHalten(); aktiv = true; ZUG.an = true; gr.classList.add('zieht'); try { gr.setPointerCapture(ev.pointerId); } catch(e){} gr.focus({ preventScroll: true }); });
        gr.addEventListener('pointermove', function(ev){ if (aktiv) nach(daten(ev)); });
        ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function(n){ gr.addEventListener(n, function(){ if (!aktiv) return; aktiv = false; ZUG.an = false; gr.classList.remove('zieht'); ZUG.nach.forEach(function(f){ f(); }); }); });
        gr.addEventListener('keydown', function(ev){
          var d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[ev.key]; if (!d) return;
          ev.preventDefault(); var p = wo(); nach([p[0] + d[0], p[1] + d[1]]);
        });
        return { g: gr, nach: function(x, y){ gr.setAttribute('transform', 'translate(' + X(x).toFixed(1) + ' ' + Y(y).toFixed(1) + ')'); },
                 zeigen: function(ja){ gr.style.display = ja ? '' : 'none'; } };
      }
    };
  }
  var FENSTER = { w: 300, h: 300, x0: -7.5, x1: 7.5, y0: -7.5, y1: 7.5, xm: [-5, 5], ym: [-5, 5] };

  function regler(fig, weiter){
    var r = {};
    fig.querySelectorAll('input[type=range]').forEach(function(inp){ r[inp.dataset.p] = inp; inp.addEventListener('input', weiter); });
    return r;
  }
  function werte(r){ var w = {}; for (var k in r){ w[k] = +r[k].value; if (!r[k].dataset.eigen) r[k].parentNode.querySelector('.sl-val').textContent = z(w[k]); } return w; }
  function rolle(fig, n){ return fig.querySelector('[data-rolle="' + n + '"]'); }
  function anzeige(r, k, s){ r[k].dataset.eigen = '1'; r[k].parentNode.querySelector('.sl-val').textContent = s; }
  /* Formelzeile: nur neu setzen, wenn sich der Inhalt ändert (MathJax). */
  /* Solange eine Spitze gezogen wird, wartet die Leiste: ✓ und Auflösung erscheinen erst beim Loslassen. Sonst
     gäbe es ein ✓ im blossen Durchfahren, und die wachsende Leiste schöbe das Bild unter dem Zeiger weg. */
  var ZUG = { an: false, nach: [] };
  /* Die Formelzeile steht über dem Bild. Änderte sie beim Ziehen ihre Höhe, rutschte das Bild unter dem Zeiger weg
     und die Spitze landete ein Kästchen daneben. Darum: jeder Rechenschritt auf einer eigenen Zeile (CSS), zwei
     Zeilen für den Wortsatz reserviert (CSS), und die Zeile behält die grösste Höhe, die sie je hatte (halten). */
  var HALTEN = [];
  function Formel(fig){
    var F = rolle(fig, 'formel'), alt = null;
    function halten(neu){ if (neu === true) F.style.minHeight = ''; var h = F.offsetHeight; if (h > (parseFloat(F.style.minHeight) || 0)) F.style.minHeight = h + 'px'; }
    HALTEN.push(halten);
    return function(h){ if (h === alt) return; alt = h; F.innerHTML = h;
      if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([F]).then(halten, function(){}); };
  }
  function alleHalten(neu){ HALTEN.forEach(function(f){ f(neu); }); }
  (function(){
    var b = window.innerWidth;
    window.addEventListener('load', function(){ alleHalten(); setTimeout(alleHalten, 1500); });
    window.addEventListener('resize', function(){ if (window.innerWidth !== b){ b = window.innerWidth; alleHalten(true); } });
  })();

  /* ---------- Aufgabenleiste in der Simulation ----------
     Eine Aufgabe nach der anderen; ✓ sobald der Zustand stimmt. «überspringen» geht immer. Gelöst und
     übersprungen werden getrennt gezählt; am Ende führt «zu den offenen» zurück. Beim Wechsel der Aufgabe
     stehen alle Regler, Schalter und Pfeile wieder auf ihrem Startwert (HOWTO-leitprogramme §15: Der
     Endzustand einer Aufgabe darf die nächste nicht schon lösen). `aufl` erscheint erst nach dem ✓. */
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
      if (i >= n || ZUG.an) return;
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
    ZUG.nach.push(pruefen);
    setTimeout(zeigen, 0);
    return pruefen;
  }
  function bewegtMerker(r, bewegt, nach){
    for (var k in r) (function(k){ r[k].addEventListener('input', function(){ bewegt[k] = true; nach(); }); })(k);
  }
  function leeren(o){ for (var k in o) delete o[k]; }
  function grad(v){ return Math.atan2(v[1], v[0]) * 180 / Math.PI; }
  /* Winkelfeld zwischen den Richtungen u und v am Punkt p, in der Farbe des Vorzeichens; bei 90° das Zeichen für den rechten Winkel. */
  function winkelfeld(K, p, u, v, r, mitText){
    var s = skp(u, v), wu = grad(u), d = ((grad(v) - wu + 540) % 360) - 180, cls = s > 0 ? 'pos' : s < 0 ? 'neg' : 'null';
    if (s === 0) K.rechter(p[0], p[1], wu, wu + d, 11, 'rw');
    else if (d >= 0) K.bogen(p[0], p[1], wu, wu + d, r, 'bog ' + cls); else K.bogen(p[0], p[1], wu + d, wu, r, 'bog ' + cls);
    if (mitText){
      var m = (wu + d / 2) * Math.PI / 180, e = (r + 13) / (K.X(1) - K.X(0));
      K.text(p[0] + e * Math.cos(m), p[1] + e * Math.sin(m), mitText, 'p-w ' + cls);
    }
  }
  var LAGE = { pos: 'spitzer Winkel — Skalarprodukt positiv', neg: 'stumpfer Winkel — Skalarprodukt negativ', 'null': 'rechter Winkel — Skalarprodukt null',
               gleich: 'gleich gerichtet (φ = 0°) — Skalarprodukt positiv, nämlich |a| · |b|',
               gegen: 'entgegengesetzt (φ = 180°) — Skalarprodukt negativ: −|a| · |b|' };

  /* ---------- Kapitel 1 bis 3: zwei Pfeile zum Ziehen ----------
     Unterschied zum «Winkel-Labor» auf Themenseite 4.3b: Dort ist a fest und b dreht mit einem Regler auf einem
     Kreis. Hier werden beide Spitzen frei auf dem Gitter gezogen, es gibt Aufträge mit ✓, den Nullvektor als
     Fall und drei Lesarten derselben Figur: Komponenten (Kapitel 1), beide Formeln mit Schatten (Kapitel 2),
     Winkelformel (Kapitel 3). */
  function PfeilSim(id, opt){
    var fig = document.getElementById(id); if (!fig) return;
    var K = Achsen(fig.querySelector('svg'), FENSTER), pruefen = function(){}, formel = Formel(fig);
    var S = { a: opt.a.slice(), b: opt.b.slice() }, bewegt = {}, gesehen = {};
    function stelle(k, v, still){
      v = [Math.max(-7, Math.min(7, Math.round(v[0]))), Math.max(-7, Math.min(7, Math.round(v[1])))];
      if (v[0] === S[k][0] && v[1] === S[k][1]) return;
      S[k] = v; if (!still){ bewegt[k] = true; zeichnen(); }
    }
    var G = {
      a: K.griff('va', 'Spitze des Vektors a', function(p){ stelle('a', p); }, function(){ return S.a; }),
      b: K.griff('vb', 'Spitze des Vektors b', function(p){ stelle('b', p); }, function(){ return S.b; })
    };
    function lage(){
      var a = S.a, b = S.b, la = btr(a), lb = btr(b), nullv = la === 0 || lb === 0, s = skp(a, b);
      return { a: a, b: b, s: s, la: la, lb: lb, nullv: nullv, phi: nullv ? NaN : winkel(a, b), vz: s > 0 ? 'pos' : s < 0 ? 'neg' : 'null', bewegt: bewegt, gesehen: gesehen };
    }
    function zeichnen(){
      var L = lage(), a = L.a, b = L.b;
      if (!L.nullv) gesehen[L.vz] = true;
      K.leeren();
      if (opt.schatten && L.la > 0){
        var k = L.s / (L.la * L.la), f = mal(k, a), t = 22 / L.la;
        K.strecke(-t * a[0], -t * a[1], t * a[0], t * a[1], 'traeger');
        if (L.lb > 0){
          K.strecke(0, 0, f[0], f[1], 'schatten ' + L.vz);
          if (!gleichV(f, b)) K.strecke(b[0], b[1], f[0], f[1], 'lot');
        }
      }
      if (opt.bogen && !L.nullv && !kollinear(a, b)) winkelfeld(K, [0, 0], a, b, 24, null);
      K.pfeil(0, 0, a[0], a[1], 'vek va'); K.pfeil(0, 0, b[0], b[1], 'vek vb');
      var kr = a[0] * b[1] - a[1] * b[0] >= 0 ? 1 : -1;      // Namen auf die abgewandte Seite des anderen Pfeils
      function name(v, l, b_, cls, seite){
        if (l === 0) return K.vname(0.9 * seite, -0.9, b_, cls);
        K.vname(v[0] + 0.75 * v[0] / l + 0.55 * seite * v[1] / l, v[1] + 0.75 * v[1] / l - 0.55 * seite * v[0] / l, b_, cls);
      }
      K.meiden(a[0], a[1]); K.meiden(b[0], b[1]);
      name(a, L.la, 'a', 'va', kr); name(b, L.lb, 'b', 'vb', -kr);
      G.a.nach(a[0], a[1]); G.b.nach(b[0], b[1]);
      formel(opt.formel(L));
      pruefen();
    }
    var sim = { zustand: lage, zeichnen: zeichnen,
                aufraeumen: function(){ S.a = opt.a.slice(); S.b = opt.b.slice(); leeren(bewegt); leeren(gesehen); },
                stelle: function(a, b){ if (a) stelle('a', a, true); if (b) stelle('b', b, true); } };
    fig.__sim = { stelle: function(a, b){ if (a) stelle('a', a); if (b) stelle('b', b); }, zustand: lage };      // Testhaken (pruef-sims.mjs)
    pruefen = Leiste(fig, opt.aufgaben, sim);
    zeichnen();
  }
  function ist(v, x, y){ return v[0] === x && v[1] === y; }
  var A_ = fb('blau', '\\vec a'), B_ = fb('orange', '\\vec b');
  function kopfzeile(L){ return A_ + ' \\cdot ' + B_ + ' = ' + fb('blau', vek(L.a)) + ' \\cdot ' + fb('orange', vek(L.b)); }
  function komp(L){ return '= ' + L.a.map(function(x, i){ return fb('blau', i === 0 ? tz(x) : kl(x)) + ' \\cdot ' + fb('orange', kl(L.b[i])); }).join(' + ') + ' = ' + fb(vzk(L.s), tz(L.s)); }

  PfeilSim('sim1', { a: [4, 1], b: [1, 3],
    formel: function(L){ return teil(kopfzeile(L)) + ' ' + teil(komp(L)); },
    aufgaben: [
      { text: 'Erkunde: Zieh an beiden Pfeilspitzen und verfolg, wie aus vier Komponenten eine einzige Zahl wird.', ok: function(s){ return s.bewegt.a && s.bewegt.b; } },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}3 \\\\ 2\\end{pmatrix}\\) und \\(\\vec b = \\begin{pmatrix}4 \\\\ -1\\end{pmatrix}\\) ein. Rechne zuerst im Kopf, lies dann ab.',
        ok: function(s){ return ist(s.a, 3, 2) && ist(s.b, 4, -1); }, aufl: '\\(3 \\cdot 4 + 2 \\cdot (-1) = 12 - 2 = 10\\) — eine Zahl, kein Vektor.' },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}2 \\\\ 3\\end{pmatrix}\\) ein. Such dazu ein \\(\\vec b\\) mit \\(\\vec a \\cdot \\vec b = 12\\).',
        ok: function(s){ return ist(s.a, 2, 3) && s.s === 12; }, aufl: 'Es gibt mehrere: zum Beispiel \\(\\begin{pmatrix}6 \\\\ 0\\end{pmatrix}\\), \\(\\begin{pmatrix}3 \\\\ 2\\end{pmatrix}\\) oder \\(\\begin{pmatrix}0 \\\\ 4\\end{pmatrix}\\).' },
      { text: 'Wieder \\(\\vec a = \\begin{pmatrix}2 \\\\ 3\\end{pmatrix}\\) und \\(\\vec a \\cdot \\vec b = 12\\) — aber diesmal soll die erste Komponente von \\(\\vec b\\) negativ sein.',
        ok: function(s){ return ist(s.a, 2, 3) && s.s === 12 && s.b[0] < 0; },
        aufl: 'Zum Beispiel \\(\\begin{pmatrix}-3 \\\\ 6\\end{pmatrix}\\): \\(-6 + 18 = 12\\). Verschiedene \\(\\vec b\\), dasselbe Skalarprodukt — aus dem Ergebnis lässt sich \\(\\vec b\\) nicht zurückgewinnen.' },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}3 \\\\ 1\\end{pmatrix}\\) ein. Mach das Skalarprodukt negativ: \\(\\vec a \\cdot \\vec b = -10\\).',
        ok: function(s){ return ist(s.a, 3, 1) && s.s === -10; }, aufl: 'Zum Beispiel \\(\\begin{pmatrix}-3 \\\\ -1\\end{pmatrix}\\): \\(-9 - 1 = -10\\). Schau, wohin \\(\\vec b\\) dabei zeigt — Kapitel 2 erklärt es.' },
      { text: 'Leg beide Pfeile aufeinander: \\(\\vec a = \\vec b = \\begin{pmatrix}3 \\\\ 4\\end{pmatrix}\\). Vergleich das Ergebnis mit der Länge des Pfeils.',
        ok: function(s){ return ist(s.a, 3, 4) && ist(s.b, 3, 4); }, aufl: '\\(\\vec a \\cdot \\vec a = 3^2 + 4^2 = 25 = |\\vec a|^2\\), denn \\(|\\vec a| = 5\\).' }
    ] });

  PfeilSim('sim2', { a: [5, 1], b: [1, 4], schatten: true, bogen: true,
    formel: function(L){
      var h = teil(A_ + ' \\cdot ' + B_ + ' ' + komp(L));
      if (L.nullv) return h + '<span class="sim-wort">Nullvektor: Er hat keine Richtung, also gibt es keinen Zwischenwinkel — das Skalarprodukt ist trotzdem 0.</span>';
      return h + ' ' + teil('|' + A_ + '| ' + gz(L.la, 2) + ',\\quad |' + B_ + '| ' + gz(L.lb, 2) + ',\\quad \\varphi ' + gz(L.phi, 2) + '^\\circ')
        + ' ' + teil('|' + A_ + '| \\cdot |' + B_ + '| \\cdot \\cos\\varphi = ' + fb(vzk(L.s), tz(L.s)))
        + '<span class="sim-wort w-' + L.vz + '">' + LAGE[kollinear(L.a, L.b) ? (L.s > 0 ? 'gleich' : 'gegen') : L.vz] + '</span>';
    },
    aufgaben: [
      { text: 'Erkunde: Führ \\(\\vec b\\) einmal um \\(\\vec a\\) herum. Verfolg den Schatten von \\(\\vec b\\) auf \\(\\vec a\\) und das Vorzeichen.', ok: function(s){ return s.gesehen.pos && s.gesehen.neg; } },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}4 \\\\ 0\\end{pmatrix}\\) und \\(\\vec b = \\begin{pmatrix}2 \\\\ 5\\end{pmatrix}\\) ein. Wie lang ist der Schatten von \\(\\vec b\\) auf \\(\\vec a\\)?',
        ok: function(s){ return ist(s.a, 4, 0) && ist(s.b, 2, 5); }, aufl: 'Der Schatten ist \\(2\\) lang, und \\(|\\vec a| \\cdot 2 = 8\\) — dieselbe Zahl wie \\(4 \\cdot 2 + 0 \\cdot 5\\).' },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}3 \\\\ 6\\end{pmatrix}\\) ein. Zieh \\(\\vec b\\) so, dass der Schatten verschwindet — \\(\\vec b\\) soll aber nicht der Nullvektor sein.',
        ok: function(s){ return ist(s.a, 3, 6) && s.s === 0 && !s.nullv; }, aufl: 'Der Winkel misst \\(90^\\circ\\), \\(\\cos 90^\\circ = 0\\): Das Skalarprodukt ist null.' },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}4 \\\\ 2\\end{pmatrix}\\) ein. Zieh \\(\\vec b\\) so, dass \\(\\varphi = 180^\\circ\\) und \\(\\vec a \\cdot \\vec b = -20\\).',
        ok: function(s){ return ist(s.a, 4, 2) && s.s === -20 && !s.nullv && gl(s.phi, 180); }, aufl: '\\(\\vec b = -\\vec a\\). Bei \\(180^\\circ\\) ist \\(\\cos\\varphi = -1\\), also \\(\\vec a \\cdot \\vec b = -|\\vec a| \\cdot |\\vec b| = -20\\).' },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}3 \\\\ 0\\end{pmatrix}\\) und \\(\\vec b = \\begin{pmatrix}2 \\\\ 2\\end{pmatrix}\\) ein und merk dir das Ergebnis. Verdopple dann \\(\\vec b\\).',
        ok: function(s){ return ist(s.a, 3, 0) && ist(s.b, 4, 4); }, aufl: 'Der Winkel bleibt \\(45^\\circ\\), der Schatten wird doppelt so lang: Aus \\(6\\) wird \\(12\\).' },
      { text: 'Zieh die Spitze von \\(\\vec b\\) in den Ursprung: \\(\\vec b\\) ist jetzt der Nullvektor. Was zeigt die Simulation für Winkel und Skalarprodukt?',
        ok: function(s){ return s.lb === 0 && s.la > 0; }, aufl: 'Skalarprodukt \\(0\\), aber kein Winkel. Darum gilt «Skalarprodukt null heisst senkrecht» nur, wenn keiner der beiden Vektoren der Nullvektor ist.' }
    ] });

  PfeilSim('sim3', { a: [4, 0], b: [2, 3], bogen: true,
    formel: function(L){
      var h = teil(A_ + ' \\cdot ' + B_ + ' = ' + fb(vzk(L.s), tz(L.s)) + ',\\quad |' + A_ + '| = ' + wurzel(skp(L.a, L.a)) + ',\\quad |' + B_ + '| = ' + wurzel(skp(L.b, L.b)));
      if (L.nullv) return h + '<span class="sim-wort">Nullvektor: Durch den Betrag \\(0\\) lässt sich nicht teilen — es gibt keinen Zwischenwinkel.</span>';
      var c = cosw(L.a, L.b);
      return h + ' ' + teil('\\cos\\varphi = \\dfrac{' + tz(L.s) + '}{' + wurzel(skp(L.a, L.a)) + ' \\cdot ' + wurzel(skp(L.b, L.b)) + '} ' + gz(c, 4))
        + ' ' + teil('\\varphi ' + gz(L.phi, 2) + '^\\circ');
    },
    aufgaben: [
      { text: 'Erkunde: Zieh an beiden Spitzen. Welchen Winkel kannst du höchstens einstellen, welchen mindestens?', ok: function(s){ return s.bewegt.a && s.bewegt.b; } },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}6 \\\\ 2\\end{pmatrix}\\) und \\(\\vec b = \\begin{pmatrix}1 \\\\ 5\\end{pmatrix}\\) ein. Rechne den Winkel zuerst auf Papier.',
        ok: function(s){ return ist(s.a, 6, 2) && ist(s.b, 1, 5); }, aufl: '\\(\\cos\\varphi = \\dfrac{16}{\\sqrt{40} \\cdot \\sqrt{26}} \\approx 0.4961\\), also \\(\\varphi \\approx 60.26^\\circ\\).' },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}3 \\\\ 1\\end{pmatrix}\\) ein. Such ein \\(\\vec b\\), das mit \\(\\vec a\\) genau \\(45^\\circ\\) einschliesst.',
        ok: function(s){ return ist(s.a, 3, 1) && !s.nullv && gl(s.phi, 45); }, aufl: 'Zum Beispiel \\(\\begin{pmatrix}2 \\\\ 4\\end{pmatrix}\\): \\(\\cos\\varphi = \\dfrac{10}{\\sqrt{10} \\cdot \\sqrt{20}} = \\dfrac{10}{\\sqrt{200}} \\approx 0.7071\\).' },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}4 \\\\ -1\\end{pmatrix}\\) und \\(\\vec b = \\begin{pmatrix}1 \\\\ 2\\end{pmatrix}\\) ein und merk dir den Winkel. Verdreifache dann \\(\\vec b\\).',
        ok: function(s){ return ist(s.a, 4, -1) && ist(s.b, 3, 6); }, aufl: 'Der Winkel bleibt \\(\\approx 77.47^\\circ\\): Zähler und Nenner werden beide dreimal so gross. Der Winkel hängt nur von den Richtungen ab.' },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}2 \\\\ 2\\end{pmatrix}\\) ein. Such ein \\(\\vec b\\) mit \\(\\varphi = 135^\\circ\\).',
        ok: function(s){ return ist(s.a, 2, 2) && !s.nullv && gl(s.phi, 135); }, aufl: 'Zum Beispiel \\(\\begin{pmatrix}-3 \\\\ 0\\end{pmatrix}\\): Das Skalarprodukt ist negativ, \\(\\cos\\varphi \\approx -0.7071\\) — der Winkel ist stumpf.' },
      { text: 'Stell \\(\\vec a = \\begin{pmatrix}2 \\\\ -1\\end{pmatrix}\\) ein. Mach den Winkel so gross wie möglich.',
        ok: function(s){ return ist(s.a, 2, -1) && !s.nullv && gl(s.phi, 180); }, aufl: 'Mehr als \\(180^\\circ\\) gibt es nicht: \\(\\cos\\varphi = -1\\) ist der kleinste Wert des Cosinus. Der Zwischenwinkel liegt immer zwischen \\(0^\\circ\\) und \\(180^\\circ\\).' }
    ] });

  /* ---------- Kapitel 4: Schatten mit Winkelregler — und die Arbeit ----------
     a liegt waagrecht, b dreht mit dem Regler φ. Die letzten Aufgaben lesen dieselbe Figur als Weg s und Kraft F.
     Unterschied zur Animation «Arbeit» auf Themenseite 4.3b: Dort gehen 0° bis 90° bei festen 50 N und 8 m; hier
     sind Beträge einstellbar, der Winkel geht bis 180° (negative Arbeit), und es gibt Aufträge. */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var K = Achsen(fig.querySelector('svg'), { w: 300, h: 180, x0: -7.5, x1: 7.5, y0: -2, y1: 7, ohneAchsen: true }), pruefen = function(){}, formel = Formel(fig);
    var bewegt = {}, arbeit = false, r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    var schilder = {}; for (var k in r) schilder[k] = r[k].parentNode.querySelector('.var');
    function lage(){
      var w = werte(r), b = [w.b * Math.cos(w.p * Math.PI / 180), w.b * Math.sin(w.p * Math.PI / 180)];
      var c = w.p === 90 ? 0 : Math.cos(w.p * Math.PI / 180), s = w.a * w.b * c;
      if (Math.abs(s - Math.round(s * 2) / 2) < 1e-9) s = Math.round(s * 2) / 2;
      return { p: w.p, la: w.a, lb: w.b, b: b, c: c, s: s, schatten: w.b * Math.abs(c), arbeit: arbeit, bewegt: bewegt };
    }
    function zeichnen(){
      var L = lage(), vz = L.s > 0 ? 'pos' : L.s < 0 ? 'neg' : 'null', fx = L.lb * L.c;
      if (L.p === 0) bewegt.p0 = true;          // Aufgabe 1: beide Enden des Reglers gesehen (Start ist 40°)
      if (L.p === 180) bewegt.p180 = true;
      anzeige(r, 'p', z(L.p) + '°');
      anzeige(r, 'a', z(L.la) + (arbeit ? ' m' : '')); anzeige(r, 'b', z(L.lb) + (arbeit ? ' N' : ''));
      schilder.a.textContent = arbeit ? 'Weg |s|' : '|a|'; schilder.b.textContent = arbeit ? 'Kraft |F|' : '|b|';
      K.leeren();
      K.strecke(-7.5, 0, 7.5, 0, 'traeger');
      if (arbeit){ K.vieleck([[-1.5, -0.25], [0, -0.25], [0, -1.0], [-1.5, -1.0]], 'wagen'); K.strecke(-7.5, -1.32, 7.5, -1.32, 'boden');
        K.punkt(-1.15, -1.16, 'rad'); K.punkt(-0.35, -1.16, 'rad'); }
      K.strecke(0, 0, fx, 0, 'schatten ' + vz);
      if (L.p !== 0 && L.p !== 180) K.strecke(L.b[0], L.b[1], fx, 0, 'lot');
      if (L.p === 90) K.rechter(0, 0, 0, 90, 11, 'rw');
      else if (L.p > 0) K.bogen(0, 0, 0, L.p, 24, 'bog ' + vz);
      K.pfeil(0, 0, L.la, 0, 'vek va'); K.pfeil(0, 0, L.b[0], L.b[1], 'vek vb');
      if (L.p !== 90) K.text(fx / 2, -0.85, arbeit ? 'Kraft in Wegrichtung' : 'Schatten', 'p-s ' + vz);      // zuerst: Die Namen weichen ihm aus
      K.vname(L.la + 0.55, -0.75, arbeit ? 's' : 'a', 'va');
      K.vname(L.b[0] + (L.p < 90 ? 0.7 : -0.7), L.b[1] + 0.75, arbeit ? 'F' : 'b', 'vb');
      var A = fb('blau', arbeit ? '\\vec s' : '\\vec a'), B = fb('orange', arbeit ? '\\vec F' : '\\vec b'), cw = '\\cos ' + tz(L.p) + '^\\circ';
      if (arbeit) formel(teil('W = ' + B + ' \\cdot ' + A + ' = |' + B + '| \\cdot |' + A + '| \\cdot \\cos\\varphi') + ' '
        + teil('= ' + fb('orange', tz(L.lb) + '\\,\\text{N}') + ' \\cdot ' + fb('blau', tz(L.la) + '\\,\\text{m}') + ' \\cdot ' + cw + ' ' + gzf(L.s, 2, vzk(L.s), '\\,\\text{J}'))
        + '<span class="sim-wort w-' + vz + '">Kraft in Wegrichtung: ' + z(L.lb) + ' N · ' + (L.c < 0 ? '|cos ' : 'cos ') + z(L.p) + '°' + (L.c < 0 ? '|' : '') + (gl(L.schatten, runde(L.schatten, 2)) ? ' = ' : ' ≈ ') + z(L.schatten) + ' N'
          + (vz === 'neg' ? ' — gegen den Weg: Die Kraft bremst.' : vz === 'null' ? ' — die Kraft leistet keine Arbeit.' : '') + '</span>');
      else formel(teil('|' + B + '_a| = ' + tz(L.lb) + ' \\cdot |' + cw + '| ' + gz(L.schatten, 2)) + ' '
        + teil(A + ' \\cdot ' + B + ' = ' + tz(L.la) + ' \\cdot ' + tz(L.lb) + ' \\cdot ' + cw + ' ' + gzf(L.s, 2, vzk(L.s), '')) + ' '
        + teil(B + '_a = \\dfrac{' + A + ' \\cdot ' + B + '}{|' + A + '|^2} \\cdot ' + A + ' ' + gz(L.s / (L.la * L.la), 3) + ' \\cdot ' + A)
        + '<span class="sim-wort w-' + vz + '">' + (vz === 'pos' ? 'Der Schatten zeigt in Richtung von a.' : vz === 'neg' ? 'Der Schatten zeigt gegen a.' : 'Kein Schatten: b steht senkrecht auf a.') + '</span>');
      pruefen();
    }
    var sim = { zustand: lage, zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); arbeit = false; } };
    function alsArbeit(){ arbeit = true; }
    function wagen56(){ arbeit = true; r.a.value = 5; r.b.value = 6; }      // Weg und Kraft stehen im Text; gesucht ist nur der Winkel
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Dreh \\(\\vec b\\) mit dem Regler \\(\\varphi\\) von \\(0^\\circ\\) bis \\(180^\\circ\\) und verfolg den Schatten.', ok: function(s){ return s.bewegt.p0 && s.bewegt.p180; } },
      { text: 'Lass \\(|\\vec b| = 4\\). Stell den Winkel so ein, dass der Schatten halb so lang ist wie \\(\\vec b\\) und in Richtung von \\(\\vec a\\) zeigt.',
        ok: function(s){ return s.lb === 4 && s.p === 60; }, aufl: '\\(\\cos 60^\\circ = 0.5\\): Der Schatten misst \\(4 \\cdot 0.5 = 2\\).' },
      { text: 'Stell \\(|\\vec a| = 4\\) und \\(|\\vec b| = 5\\) ein. Für welchen Winkel ist \\(\\vec a \\cdot \\vec b = -10\\)?',
        ok: function(s){ return s.la === 4 && s.lb === 5 && s.p === 120; }, aufl: '\\(4 \\cdot 5 \\cdot \\cos\\varphi = -10\\) gibt \\(\\cos\\varphi = -0.5\\), also \\(\\varphi = 120^\\circ\\). Der Schatten ist \\(2.5\\) lang und zeigt gegen \\(\\vec a\\).' },
      { text: 'Stell \\(|\\vec b| = 3\\) ein. Der Schatten soll so lang sein wie \\(\\vec b\\) selbst, aber gegen \\(\\vec a\\) zeigen.',
        ok: function(s){ return s.lb === 3 && s.p === 180; }, aufl: 'Bei \\(180^\\circ\\) liegt \\(\\vec b\\) auf der Geraden von \\(\\vec a\\): Der Schatten ist \\(\\vec b\\) selbst.' },
      { text: 'Jetzt als Arbeit: Ein Wagen rollt \\(5\\,\\text{m}\\) weit, die Kraft misst \\(6\\,\\text{N}\\). Stell den Winkel so ein, dass die Kraft \\(15\\,\\text{J}\\) Arbeit leistet.', setup: wagen56,
        ok: function(s){ return s.arbeit && s.la === 5 && s.lb === 6 && s.p === 60; }, aufl: 'In Wegrichtung wirken nur \\(6\\,\\text{N} \\cdot \\cos 60^\\circ = 3\\,\\text{N}\\): \\(W = 3\\,\\text{N} \\cdot 5\\,\\text{m} = 15\\,\\text{J}\\).' },
      { text: 'Der Wagen rollt \\(4\\,\\text{m}\\) weit. Eine Kraft von \\(5\\,\\text{N}\\) soll ihn bremsen: \\(W = -20\\,\\text{J}\\). Stell alles ein.', setup: alsArbeit,
        ok: function(s){ return s.arbeit && s.la === 4 && s.lb === 5 && s.p === 180; }, aufl: 'Die Kraft zeigt genau gegen den Weg: \\(W = 5\\,\\text{N} \\cdot 4\\,\\text{m} \\cdot \\cos 180^\\circ = -20\\,\\text{J}\\).' },
      { text: 'Wie musst du ziehen, damit die Kraft gar keine Arbeit leistet — wie stark sie auch ist? Stell \\(|\\vec F| = 6\\,\\text{N}\\) ein und such den Winkel.', setup: alsArbeit,
        ok: function(s){ return s.arbeit && s.lb === 6 && s.p === 90; }, aufl: 'Senkrecht zum Weg: \\(\\cos 90^\\circ = 0\\), die Kraft hat keinen Anteil in Wegrichtung.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 5 (eben): Dreieck und Viereck mit ziehbaren Ecken ---------- */
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var K = Achsen(fig.querySelector('svg'), { w: 300, h: 300, x0: -0.5, x1: 9.5, y0: -0.5, y1: 9.5, xm: [1, 5], ym: [1, 5] }), pruefen = function(){}, formel = Formel(fig);
    var START = [[1, 1], [8, 2], [3, 7], [3, 7]], NAMEN = 'ABCD', GRIECH = ['\\alpha', '\\beta', '\\gamma', '\\delta'];
    var P = START.map(function(p){ return p.slice(); }), n = 3, bewegt = {}, r = regler(fig, zeichnen), schalter = fig.querySelector('.sim-schalter input');
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    schalter.addEventListener('change', function(){ bewegt.sch = true; zeichnen(); });
    function stelle(i, v, still){
      v = [Math.max(0, Math.min(9, Math.round(v[0]))), Math.max(0, Math.min(9, Math.round(v[1])))];
      if (v[0] === P[i][0] && v[1] === P[i][1]) return;
      P[i] = v; if (!still){ bewegt.p = true; zeichnen(); }
    }
    var G = [0, 1, 2, 3].map(function(i){ return K.griff('ve', 'Ecke ' + NAMEN[i], function(p){ stelle(i, p); }, function(){ return P[i]; }); });
    function nachbarn(i){ var a = (i + 1) % n, b = (i + n - 1) % n; return a < b ? [a, b] : [b, a]; }
    function lage(){
      var sk = [], w = [], i, entartet = false;
      for (i = 0; i < n; i++){ var nb = nachbarn(i), u = diff(P[nb[0]], P[i]), v = diff(P[nb[1]], P[i]);
        sk.push(skp(u, v)); if (btr(u) === 0 || btr(v) === 0 || kollinear(u, v)){ entartet = true; w.push(NaN); } else w.push(winkel(u, v)); }
      var e = Math.min(n, +r.e.value) - 1;
      return { P: P, n: n, ecke: e, flip: schalter.checked, sk: sk, w: w, entartet: entartet, bewegt: bewegt };
    }
    function zeichnen(){
      r.e.max = n; if (+r.e.value > n) r.e.value = n;
      var L = lage(), i = L.ecke, nb = nachbarn(i), u = diff(P[nb[0]], P[i]), v = diff(P[nb[1]], P[i]), q = P[i];
      anzeige(r, 'e', NAMEN[i]);
      var pts = P.slice(0, n), m = [0, 0]; pts.forEach(function(p){ m[0] += p[0] / n; m[1] += p[1] / n; });
      K.leeren();
      K.vieleck(pts, 'figur');
      var u2 = L.flip ? mal(-1, u) : u, null_ = btr(u) === 0 || btr(v) === 0;
      if (!null_ && !kollinear(u, v)) winkelfeld(K, q, u2, v, 22, null);
      if (L.flip){ K.pfeil(P[nb[0]][0], P[nb[0]][1], q[0], q[1], 'vek va'); K.pfeil(q[0], q[1], q[0] + u2[0], q[1] + u2[1], 'vek va geist'); }
      else K.pfeil(q[0], q[1], P[nb[0]][0], P[nb[0]][1], 'vek va');
      K.pfeil(q[0], q[1], P[nb[1]][0], P[nb[1]][1], 'vek vb');
      pts.forEach(function(p, j){ var d = [p[0] - m[0], p[1] - m[1]], l = btr(d) || 1; K.text(p[0] + 0.62 * d[0] / l, p[1] + 0.62 * d[1] / l, NAMEN[j], 'p-eck'); G[j].nach(p[0], p[1]); });
      G[3].zeigen(n === 4);
      var nu = '\\vec{' + (L.flip ? NAMEN[nb[0]] + NAMEN[i] : NAMEN[i] + NAMEN[nb[0]]) + '}', nv = '\\vec{' + NAMEN[i] + NAMEN[nb[1]] + '}', s = skp(u2, v), gw = L.flip ? '\\varphi' : GRIECH[i];
      var h = teil(fb('blau', nu + ' = ' + vek(u2)) + ',\\quad ' + fb('orange', nv + ' = ' + vek(v))) + ' ' + teil(fb('blau', nu) + ' \\cdot ' + fb('orange', nv) + ' = ' + fb(vzk(s), tz(s)));
      if (null_ || kollinear(u, v)) h += '<span class="sim-wort">' + (n === 4 ? 'An dieser Ecke gibt es keinen Winkel mehr: Zwei Ecken fallen zusammen oder drei liegen auf einer Geraden.' : 'Hier liegt kein Dreieck mehr vor: Zwei Ecken fallen zusammen oder alle liegen auf einer Geraden.') + '</span>';
      else {
        h += ' ' + teil('\\cos' + gw + ' = \\dfrac{' + tz(s) + '}{' + wurzel(skp(u, u)) + ' \\cdot ' + wurzel(skp(v, v)) + '} ' + gz(cosw(u2, v), 4)) + ' ' + teil(gw + ' ' + gz(winkel(u2, v), 2) + '^\\circ');
        h += '<span class="sim-wort">' + (L.flip ? 'Umgedrehter Pfeil: Das ist der Nebenwinkel (gestrichelt), nicht der Winkel bei ' + NAMEN[i] + '.'
          : s === 0 ? 'Skalarprodukt null: rechter Winkel bei ' + NAMEN[i] + '.' : 'Beide Pfeile zeigen von ' + NAMEN[i] + ' weg.') + '</span>';
      }
      formel(h);
      pruefen();
    }
    var sim = { zustand: lage, zeichnen: zeichnen,
                aufraeumen: function(){ P = START.map(function(p){ return p.slice(); }); n = 3; leeren(bewegt); } };
    fig.__sim = { stelle: function(i, v){ stelle(i, v); }, zustand: lage };
    function fest(L, liste){ return liste.every(function(i){ return L.P[i][0] === (n === 4 ? VIER : START)[i][0] && L.P[i][1] === (n === 4 ? VIER : START)[i][1]; }); }
    var VIER = [[1, 3], [5, 1], [8, 7], [3, 7]];
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an einer Ecke des Dreiecks und wechsle mit dem Regler die Ecke, an der gemessen wird.', ok: function(s){ return s.bewegt.p && s.bewegt.e; } },
      { text: 'Miss bei der Ecke \\(B\\). Zieh \\(C\\) so, dass bei \\(B\\) ein rechter Winkel entsteht — \\(A(1 \\mid 1)\\) und \\(B(8 \\mid 2)\\) bleiben.',
        ok: function(s){ return s.ecke === 1 && !s.flip && !s.entartet && s.sk[1] === 0 && fest(s, [0, 1]); },
        aufl: '\\(C(7 \\mid 9)\\): \\(\\vec{BA} \\cdot \\vec{BC} = (-7) \\cdot (-1) + (-1) \\cdot 7 = 0\\).' },
      { text: 'Miss bei der Ecke \\(A\\) und schalt «ersten Pfeil umdrehen» ein. Welcher Winkel wird jetzt berechnet?',
        ok: function(s){ return s.ecke === 0 && s.flip; },
        aufl: 'Mit \\(\\vec{BA}\\) statt \\(\\vec{AB}\\) wechselt das Skalarprodukt das Vorzeichen: Heraus kommt der Nebenwinkel \\(180^\\circ - \\alpha\\). Beide Pfeile müssen von der Ecke weg zeigen.' },
      { text: 'Miss bei der Ecke \\(C\\). Zieh an den Ecken, bis der Winkel bei \\(C\\) stumpf ist.',
        ok: function(s){ return s.ecke === 2 && !s.flip && !s.entartet && s.sk[2] < 0; }, aufl: 'Stumpf heisst: Das Skalarprodukt \\(\\vec{CA} \\cdot \\vec{CB}\\) ist negativ.' },
      { text: 'Viereck \\(ABCD\\) mit \\(A(1 \\mid 3)\\), \\(B(5 \\mid 1)\\), \\(C(8 \\mid 7)\\): Zieh \\(D\\) so, dass ein Rechteck entsteht. Prüf mit dem Regler jede Ecke.',
        setup: function(){ n = 4; P = VIER.map(function(p){ return p.slice(); }); },
        ok: function(s){ return s.n === 4 && !s.entartet && s.sk.every(function(x){ return x === 0; }) && fest(s, [0, 1, 2]); },
        aufl: '\\(D(4 \\mid 9)\\). An jeder Ecke ist das Skalarprodukt null, zum Beispiel \\(\\vec{AB} \\cdot \\vec{AD} = 4 \\cdot 3 + (-2) \\cdot 6 = 0\\).' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 5 (Raum): drehbarer Quader 4 × 3 × c ----------
     Senkrechte Parallelprojektion, Blick von vorn rechts oben (Azimut w zwischen 10° und 80°, Höhenwinkel 20°):
     Front, rechte Seite und Deckfläche sind sichtbar, die drei Kanten an der Ecke D verdeckt. */
  (function(){
    var fig = document.getElementById('sim6'); if (!fig) return;
    var svg = fig.querySelector('svg'), W = 300, H = 250, ebene = el(svg, 'g', {}), pruefen = function(){}, formel = Formel(fig);
    var QA = 4, QB = 3, EL = 20 * Math.PI / 180, M = 27, bewegt = {}, r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    var PAARE = [['G', 'C'], ['F', 'H'], ['G', 'E']];
    var KANTEN = ['AB', 'BC', 'CD', 'DA', 'EF', 'FG', 'GH', 'HE', 'AE', 'BF', 'CG', 'DH'];
    function ecken(c){ return { A: [0, 0, 0], B: [QA, 0, 0], C: [QA, QB, 0], D: [0, QB, 0], E: [0, 0, c], F: [QA, 0, c], G: [QA, QB, c], H: [0, QB, c] }; }
    function lage(){
      var w = werte(r), E = ecken(w.c), p = PAARE[w.p - 1], u = E[p[0]], v = E[p[1]];
      return { w: w.w, c: w.c, p: w.p, paar: p, u: u, v: v, s: skp(u, v), phi: winkel(u, v), bewegt: bewegt };
    }
    function zeichnen(){
      var L = lage(), E = ecken(L.c), a = L.w * Math.PI / 180, cw = Math.cos(a), sw = Math.sin(a);
      function pr(p){ var x = p[0] - QA / 2, y = p[1] - QB / 2, zz = p[2] - L.c / 2, X = x * cw + y * sw, d = -x * sw + y * cw;
        return [W / 2 + M * X, H / 2 + 4 - M * (zz * Math.cos(EL) + d * Math.sin(EL))]; }
      function linie(p, q, cls){ var P1 = pr(p), P2 = pr(q); return el(ebene, 'line', { x1: P1[0].toFixed(1), y1: P1[1].toFixed(1), x2: P2[0].toFixed(1), y2: P2[1].toFixed(1), 'class': cls }); }
      function pfeil(p, q, cls){ var P1 = pr(p), P2 = pr(q), l = Math.hypot(P2[0] - P1[0], P2[1] - P1[1]) || 1, ux = (P2[0] - P1[0]) / l, uy = (P2[1] - P1[1]) / l, k = Math.min(10, l * 0.6), gr = el(ebene, 'g', { 'class': cls });
        el(gr, 'line', { x1: P1[0].toFixed(1), y1: P1[1].toFixed(1), x2: (P2[0] - ux * k * 0.8).toFixed(1), y2: (P2[1] - uy * k * 0.8).toFixed(1) });
        el(gr, 'polygon', { points: P2[0].toFixed(1) + ',' + P2[1].toFixed(1) + ' ' + (P2[0] - ux * k - uy * k * 0.42).toFixed(1) + ',' + (P2[1] - uy * k + ux * k * 0.42).toFixed(1) + ' ' + (P2[0] - ux * k + uy * k * 0.42).toFixed(1) + ',' + (P2[1] - uy * k - ux * k * 0.42).toFixed(1), 'class': 'kopf' }); }
      anzeige(r, 'w', z(L.w) + '°'); anzeige(r, 'p', 'AG, AC|AF, AH|AG, AE'.split('|')[L.p - 1]);
      while (ebene.firstChild) ebene.removeChild(ebene.firstChild);
      KANTEN.forEach(function(k){ linie(E[k[0]], E[k[1]], k.indexOf('D') >= 0 ? 'kante verdeckt' : 'kante'); });
      // Winkelfeld in der Ebene der beiden Pfeile
      var lu = btr(L.u), lv = btr(L.v), eu = mal(1 / lu, L.u), ph = L.phi * Math.PI / 180, e2 = diff(mal(1 / lv, L.v), mal(Math.cos(ph), eu)), l2 = btr(e2), pts = [pr([0, 0, 0])];
      e2 = mal(1 / l2, e2);
      for (var t = 0; t <= 16; t++){ var q = ph * t / 16; pts.push(pr([0.95 * (eu[0] * Math.cos(q) + e2[0] * Math.sin(q)), 0.95 * (eu[1] * Math.cos(q) + e2[1] * Math.sin(q)), 0.95 * (eu[2] * Math.cos(q) + e2[2] * Math.sin(q))])); }
      el(ebene, 'polygon', { points: pts.map(function(p){ return p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join(' '), 'class': 'bog pos' });
      pfeil(E.A, L.u, 'vek va'); pfeil(E.A, L.v, 'vek vb');
      var mitte = pr([QA / 2, QB / 2, L.c / 2]);
      'ABCDEFGH'.split('').forEach(function(k){ var p = pr(E[k]), d = [p[0] - mitte[0], p[1] - mitte[1]], l = Math.hypot(d[0], d[1]) || 1;
        el(ebene, 'circle', { cx: p[0].toFixed(1), cy: p[1].toFixed(1), r: 1.9, 'class': 'p-pkt' });
        el(ebene, 'text', { x: (p[0] + 12 * d[0] / l).toFixed(1), y: (p[1] + 12 * d[1] / l + 4).toFixed(1), 'text-anchor': 'middle', 'class': 'p-text p-eck' }, k); });
      var nu = '\\vec{A' + L.paar[0] + '}', nv = '\\vec{A' + L.paar[1] + '}';
      formel(teil(fb('blau', nu + ' = ' + vek(L.u)) + ',\\quad ' + fb('orange', nv + ' = ' + vek(L.v))) + ' ' + teil(fb('blau', nu) + ' \\cdot ' + fb('orange', nv) + ' = ' + fb('gruen', tz(L.s)))
        + ' ' + teil('\\cos\\varphi = \\dfrac{' + tz(L.s) + '}{' + wurzel(skp(L.u, L.u)) + ' \\cdot ' + wurzel(skp(L.v, L.v)) + '} ' + gz(cosw(L.u, L.v), 4)) + ' ' + teil('\\varphi ' + gz(L.phi, 2) + '^\\circ'));
      pruefen();
    }
    var sim = { zustand: lage, zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Dreh den Quader und wechsle das Pfeilpaar. Der Winkel im Bild ändert sich beim Drehen — der berechnete nicht.', ok: function(s){ return s.bewegt.w && s.bewegt.p; } },
      { text: 'Pfeilpaar \\(\\vec{AG}\\), \\(\\vec{AC}\\): Der Quader ist \\(4\\) breit und \\(3\\) tief. Wie hoch muss er sein, damit die Raumdiagonale mit der Bodendiagonale \\(45^\\circ\\) einschliesst?',
        ok: function(s){ return s.p === 1 && s.c === 5; }, aufl: 'Höhe \\(5\\): \\(\\cos\\varphi = \\dfrac{25}{\\sqrt{50} \\cdot 5} \\approx 0.7071\\). Mit dem Hilfsdreieck \\(ACG\\): Beide Katheten messen \\(5\\).' },
      { text: 'Wechsle zu \\(\\vec{AF}\\), \\(\\vec{AH}\\). Kann der Winkel zwischen diesen beiden Flächendiagonalen \\(90^\\circ\\) werden? Mach den Quader so flach wie möglich.',
        ok: function(s){ return s.p === 2 && s.c === 1; }, aufl: 'Nein: \\(\\vec{AF} \\cdot \\vec{AH} = 4 \\cdot 0 + 0 \\cdot 3 + c \\cdot c = c^2\\) ist nie null. Der Winkel bleibt spitz, hier \\(\\approx 85.60^\\circ\\).' },
      { text: 'Wechsle zu \\(\\vec{AG}\\), \\(\\vec{AE}\\). Stell die Höhe so ein, dass die Raumdiagonale mit der senkrechten Kante weniger als \\(40^\\circ\\) einschliesst.',
        ok: function(s){ return s.p === 3 && s.phi < 40; }, aufl: 'Höhe \\(6\\): \\(\\cos\\varphi = \\dfrac{36}{\\sqrt{61} \\cdot 6} \\approx 0.7682\\), \\(\\varphi \\approx 39.81^\\circ\\). Je höher der Quader, desto steiler die Raumdiagonale.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function ganz(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function ohne0(a, b){ var x; do { x = ganz(a, b); } while (x === 0); return x; }
    function lesen(s){
      var komma = /\d,\d/.test(s);
      if (/\d\s+\d/.test(String(s).trim())) return { wert: NaN };     // «3 4» ist nicht 34
      s = String(s).trim().replace(/\u2212/g, '-').replace(',', '.').replace(/\s+/g, '').replace(/°$/, '').replace(/^\+(?=[\d.])/, '');
      if (!s) return { wert: NaN, leer: true };
      var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(\d+(?:\.\d+)?|\.\d+)$/);
      var w = m ? parseFloat(m[1]) / parseFloat(m[2]) : (/^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN);
      if (!isFinite(w)) w = NaN;     // «1/0» ist keine Zahl, sondern ein Eingabefehler
      return { wert: w, komma: komma };
    }

    /* Sperrliste: jede Aufgabe, die das Leitprogramm an fester Stelle stellt (Clips, Simulationen, Festhalten,
       Aufgaben, Vortest, Gesamttest, Bewertungspaket) und die Aufgaben der Themenseite 4.3b. Die Liste wird nicht
       von Hand geführt: sperre.py (im selben Ordner) liest die Quellen und bildet die Schlüssel; seite.py setzt
       sie hier ein. pruef-eigen.mjs würfelt je Typ 20 000-mal gegen eine zweite, von Hand geschriebene Aufstellung.
       EINE Normalform — sperre.py bildet dieselben Zeichenketten:
         P:v1|v2       Paar zweier Vektoren, je «x,y» oder «x,y,z», sortiert; ein Parameter heisst immer t
         D:p1|p2|p3    drei Punkte (Dreieck, auch im Raum), sortiert
         G:m:n:w       Beträge m ≤ n und Zwischenwinkel w          W:F:s:w   Kraft, Weg, Winkel
         Q:a,b,c       Quader mit den Kantenlängen a ≤ b ≤ c */
    var FEST = [/*FEST*/];
    var FESTSATZ = {}; FEST.forEach(function(k){ FESTSATZ[k] = true; });
    function gesperrt(A){ return (A.schluessel || []).some(function(k){ return FESTSATZ[k]; }); }
    function vs(v){ return v.map(function(x){ return typeof x === 'string' ? 't' : tz(x); }).join(','); }
    function pkey(a, b){ return 'P:' + [vs(a), vs(b)].sort().join('|'); }
    function dkey(p, q, r){ return 'D:' + [vs(p), vs(q), vs(r)].sort().join('|'); }

    function vpaar(dim, max){
      var a, b, v = 0, nullen = function(x){ return x.filter(function(k){ return k === 0; }).length; };
      do { a = []; b = []; for (var i = 0; i < dim; i++){ a.push(ganz(-max, max)); b.push(ganz(-max, max)); } v++; }
      /* In der Ebene gibt «über Kreuz multipliziert» genau dann das richtige Ergebnis, wenn a1 = a2 oder b1 = b2:
         a1·b2 + a2·b1 − (a1·b1 + a2·b2) = −(a1 − a2)·(b1 − b2). Solche Würfe verdecken den Fehler und fallen weg. */
      while (v < 300 && (btr(a) === 0 || btr(b) === 0 || kollinear(a, b) || nullen(a) + nullen(b) > 1 || (dim === 2 && (a[0] - a[1]) * (b[0] - b[1]) === 0)));
      return [a, b];
    }
    /* Fehlerliste: [Wert, Stichwort, Meldung]; ohne die richtige Zahl und ohne Dubletten (die erste gewinnt). */
    function fliste(w, kand, gleich){
      var aus = []; gleich = gleich || gl;
      kand.forEach(function(k){ if (!k || !isFinite(k[0]) || gleich(k[0], w)) return; if (aus.some(function(d){ return gleich(d[0], k[0]); })) return; aus.push(k); });
      return aus;
    }
    var RAD = 'Dein Rechner steht im Bogenmass (RAD). Stell ihn auf Grad (DEG) und rechne nochmals.';
    var GLEICHES = 'Multipliziert wird Gleiches mit Gleichem: erste Komponente mit erster, zweite mit zweiter. Dann werden die Produkte addiert.';
    /* Typische Fehler beim Winkel, wenn das Skalarprodukt s, das Produkt der Betragsquadrate q und der Winkel w stimmen. */
    function wfehler(s, q, w){
      var c = s / Math.sqrt(q), c2 = runde(c, 2), c1 = runde(c, 1);
      return fliste(w, [
        [180 - w, 'anderen Vorzeichen', 'Dein Winkel gehört zum Cosinus mit dem anderen Vorzeichen. Ist das Skalarprodukt positiv oder negativ — und was heisst das für den Winkel?'],
        [c, 'Umkehrung', 'Das ist \\(\\cos\\varphi\\), noch nicht der Winkel. Es fehlt die Umkehrung \\(\\cos^{-1}\\).'],
        [Math.acos(c), 'Bogenmass', RAD],
        Math.abs(s) <= q ? [acosd(s / q), 'Wurzeln', 'Im Nenner steht das Produkt der Beträge. Hast du die Wurzeln gezogen? \\(|\\vec a| = \\sqrt{\\vec a \\cdot \\vec a}\\).'] : null,
        [acosd(c2), 'vorgerundet', 'Du hast den Cosinus vorgerundet. Rechne mit dem ungerundeten Wert weiter und runde erst den Winkel.'],
        [acosd(c1), 'vorgerundet', 'Du hast den Cosinus vorgerundet. Rechne mit dem ungerundeten Wert weiter und runde erst den Winkel.']
      ], nah);
    }
    function wpruef(A, e){
      for (var i = 0; i < A.f.length; i++) if (nah(e.w, A.f[i][0])) return A.f[i][2];
      if (Math.abs(e.w - A.w) < 0.06) return 'Fast. Runde den Winkel auf zwei Dezimalen — mit dem ungerundeten Cosinus.';
      return 'Das Skalarprodukt stimmt. Teil es durch das Produkt der beiden Beträge und nimm davon \\(\\cos^{-1}\\) (Rechner im Modus DEG).';
    }
    function wloes(s, qa, qb, w, name){
      return '\\cos' + name + ' = \\dfrac{' + tz(s) + '}{' + wurzel(qa) + ' \\cdot ' + wurzel(qb) + '} ' + gz(s / Math.sqrt(qa * qb), 4) + ' \\qquad ' + name + ' ' + gz(w, 2) + '^\\circ';
    }
    function spfehler(a, b, s){
      var ab = a.map(function(x, i){ return x * b[i]; });
      return fliste(s, [
        [ab.reduce(function(t, x){ return t + Math.abs(x); }, 0), 'Vorzeichen', 'Achte auf die Vorzeichen: Plus mal Minus gibt Minus, Minus mal Minus gibt Plus.'],
        a.length === 2 ? [a[0] * b[1] + a[1] * b[0], 'Gleiches mit Gleichem', GLEICHES] : null,
        [ab[0] - ab.slice(1).reduce(function(t, x){ return t + x; }, 0), 'addiert', 'Die Produkte der Komponenten werden addiert, nicht subtrahiert.'],
        [ab.slice(0, -1).reduce(function(t, x){ return t + x; }, 0), 'letzte', 'Es fehlt das Produkt der letzten Komponenten.'],
        [a.reduce(function(t, x){ return t + x; }, 0) + b.reduce(function(t, x){ return t + x; }, 0), 'multipliziert', 'Du hast die Komponenten addiert. Beim Skalarprodukt werden sie paarweise multipliziert, dann wird addiert.']
      ]);
    }
    function sppruef(A, e){
      for (var i = 0; i < A.fs.length; i++) if (gl(e.s, A.fs[i][0])) return A.fs[i][2];
      return 'Rechne nach: ' + GLEICHES;
    }
    function sploes(a, b, na, nb){
      var ab = a.map(function(x, i){ return x * b[i]; });
      return na + ' \\cdot ' + nb + ' = ' + prod(a, b) + ' \\qquad = ' + summe(ab) + ' = ' + tz(skp(a, b));
    }
    function spAufgabe(dim, max){
      var p = vpaar(dim, max), a = p[0], b = p[1], s = skp(a, b);
      return { a: a, b: b, s: s, fs: spfehler(a, b, s), schluessel: [pkey(a, b)],
        text: 'Berechne \\(\\vec a \\cdot \\vec b\\) für \\(\\vec a = ' + vek(a) + '\\) und \\(\\vec b = ' + vek(b) + '\\).' };
    }
    var SP = { felder: ['s'], muster: 'Skalarprodukt = {s}',
      fehler: function(A){ return A.fs.map(function(f){ return [{ s: String(f[0]) }, f[1]]; }).concat([[{ s: String(A.s + 1000.5) }, 'Rechne nach']]); },
      pruefen: function(A, e){ return gl(e.s, A.s) ? null : sppruef(A, e); },
      loesung: function(A){ return sploes(A.a, A.b, '\\vec a', '\\vec b'); } };
    function winkelAufgabe(dim, max){
      var p, a, b, s, v = 0;
      do { p = vpaar(dim, max); a = p[0]; b = p[1]; s = skp(a, b); v++; } while (v < 200 && s === 0);
      var qa = skp(a, a), qb = skp(b, b), w = winkel(a, b);
      return { a: a, b: b, s: s, w: w, qa: qa, qb: qb, fs: spfehler(a, b, s), f: wfehler(s, qa * qb, w), schluessel: [pkey(a, b)],
        text: 'Berechne den Zwischenwinkel von \\(\\vec a = ' + vek(a) + '\\) und \\(\\vec b = ' + vek(b) + '\\): zuerst das Skalarprodukt, dann den Winkel in Grad auf zwei Dezimalen.' };
    }
    var WI = { felder: ['s', 'w'], muster: 'Skalarprodukt = {s};   <span class="nb">φ ≈ {w} °</span>',
      fehler: function(A){ return A.f.map(function(f){ return [{ s: String(A.s), w: String(f[0]) }, f[1]]; }).concat([[{ s: String(A.s + 1000.5), w: String(A.w) }, 'Rechne nach'], [{ s: String(A.s), w: String(A.w + 7.77) }, null]]); },
      pruefen: function(A, e){
        if (!gl(e.s, A.s)) return sppruef(A, e);
        return nah(e.w, A.w) ? null : wpruef(A, e); },
      loesung: function(A){ return sploes(A.a, A.b, '\\vec a', '\\vec b') + ' \\qquad ' + wloes(A.s, A.qa, A.qb, A.w, '\\varphi'); } };
    var COS = { 0: 1, 60: 0.5, 90: 0, 120: -0.5, 180: -1 };
    var NAMEN = 'ABC';
    function dreieck(){      // Ecken auf dem Gitter 0 … 8, nicht zu spitz, nicht zu klein
      var P, v = 0, gut;
      do { P = [[ganz(0, 8), ganz(0, 8)], [ganz(0, 8), ganz(0, 8)], [ganz(0, 8), ganz(0, 8)]]; v++;
        var u = diff(P[1], P[0]), w = diff(P[2], P[0]);
        gut = Math.abs(u[0] * w[1] - u[1] * w[0]) >= 12;
        if (gut) for (var i = 0; i < 3; i++){ var x = winkel(diff(P[(i + 1) % 3], P[i]), diff(P[(i + 2) % 3], P[i])); if (x < 22 || x > 135) gut = false; }
      } while (v < 500 && !gut);
      return P;
    }
    function eckprodukt(P, i){ return skp(diff(P[(i + 1) % 3], P[i]), diff(P[(i + 2) % 3], P[i])); }
    function dreieckText(P){ return '\\(' + pkt('A', P[0]) + '\\), \\(' + pkt('B', P[1]) + '\\), \\(' + pkt('C', P[2]) + '\\)'; }
    function dreieckBild(A, K){
      var P = A.P, m = [(P[0][0] + P[1][0] + P[2][0]) / 3, (P[0][1] + P[1][1] + P[2][1]) / 3];
      K.vieleck(P, 'figur');
      P.forEach(function(p, j){ var d = [p[0] - m[0], p[1] - m[1]], l = btr(d) || 1; K.punkt(p[0], p[1], 'p-pkt'); K.text(p[0] + 0.75 * d[0] / l, p[1] + 0.75 * d[1] / l, NAMEN[j], 'p-eck'); });
    }

    var TYPEN = {
      /* ── Kapitel 1 ───────────────────────────────────────────── */
      'sp2': { felder: SP.felder, muster: SP.muster, neu: function(){ return spAufgabe(2, 7); }, fehler: SP.fehler, pruefen: SP.pruefen, loesung: SP.loesung },
      'sp3': { felder: SP.felder, muster: SP.muster, neu: function(){ return spAufgabe(3, 5); }, fehler: SP.fehler, pruefen: SP.pruefen, loesung: SP.loesung },
      /* Rechenregeln: Das Skalarprodukt ist eine Zahl — mit ihr wird weitergerechnet. */
      'regel': { felder: ['e'], muster: 'Ergebnis = {e}',
        neu: function(){
          var v = ganz(0, 5), p = ohne0(-9, 9), q = ohne0(-9, 9), k = zufall([-3, -2, 2, 3, 4, 5]), m = zufall([3, 4, 5, 6, 7, 8, 9]), j = zufall([-2, 2, 3]), A;
          while ((v === 1 && k + p === k * p) || (v === 4 && k + j === k * j) || (v === 5 && p === q)){ p = ohne0(-9, 9); k = zufall([-3, -2, 2, 3, 4, 5]); }
          if (v === 0){ while (p + q === p * q || q === p) q = ohne0(-9, 9);
            A = { e: p + q, f: [[p * q, 'Summe', 'Distributivgesetz: \\(\\vec a \\cdot (\\vec b + \\vec c) = \\vec a \\cdot \\vec b + \\vec a \\cdot \\vec c\\) — die Summe der beiden Skalarprodukte, nicht ihr Produkt.'], [p - q, 'Summe', 'In der Klammer steht eine Summe: Die beiden Skalarprodukte werden addiert.']],
              text: 'Es gilt \\(\\vec a \\cdot \\vec b = ' + tz(p) + '\\) und \\(\\vec a \\cdot \\vec c = ' + tz(q) + '\\). Berechne \\(\\vec a \\cdot (\\vec b + \\vec c)\\).',
              loes: '\\vec a \\cdot (\\vec b + \\vec c) = \\vec a \\cdot \\vec b + \\vec a \\cdot \\vec c \\qquad = ' + summe([p, q]) + ' = ' + tz(p + q) }; }
          else if (v === 1) A = { e: k * p, f: [[p, 'Faktor', 'Eine Zahl vor einem Vektor darf vor das Skalarprodukt gezogen werden: \\((k \\vec a) \\cdot \\vec b = k \\cdot (\\vec a \\cdot \\vec b)\\). Der Faktor fehlt.'], [k * k * p, 'einmal', 'Der Faktor steht nur bei \\(\\vec a\\): Er wird einmal herausgezogen, nicht zweimal.'], [k + p, 'multipliziert', 'Der herausgezogene Faktor wird mit dem Skalarprodukt multipliziert, nicht dazugezählt.']],
              text: 'Es gilt \\(\\vec a \\cdot \\vec b = ' + tz(p) + '\\). Berechne \\((' + tz(k) + '\\,\\vec a) \\cdot \\vec b\\).',
              loes: '(' + tz(k) + '\\,\\vec a) \\cdot \\vec b = ' + tz(k) + ' \\cdot (\\vec a \\cdot \\vec b) \\qquad = ' + tz(k) + ' \\cdot ' + kl(p) + ' = ' + tz(k * p) };
          else if (v === 2) A = { e: m * m, f: [[m, 'Quadrat', '\\(\\vec a \\cdot \\vec a\\) ist nicht der Betrag, sondern sein Quadrat: \\(\\vec a \\cdot \\vec a = |\\vec a|^2\\).'], [2 * m, 'Quadrat', '\\(|\\vec a|^2\\) heisst Betrag mal Betrag, nicht zweimal der Betrag. Es ist das Quadrat.']],
              text: 'Es gilt \\(|\\vec a| = ' + m + '\\). Berechne \\(\\vec a \\cdot \\vec a\\).', loes: '\\vec a \\cdot \\vec a = |\\vec a|^2 = ' + m + '^2 = ' + (m * m) };
          else if (v === 3) A = { e: m, f: [[m * m, 'Wurzel', '\\(\\vec a \\cdot \\vec a\\) ist das Quadrat des Betrags. Für den Betrag fehlt die Wurzel.'], [m * m / 2, 'Wurzel', 'Gesucht ist die Zahl, deren Quadrat \\(' + (m * m) + '\\) ist — die Wurzel, nicht die Hälfte.']],
              text: 'Es gilt \\(\\vec a \\cdot \\vec a = ' + (m * m) + '\\). Wie lang ist \\(\\vec a\\)?', loes: '|\\vec a| = \\sqrt{\\vec a \\cdot \\vec a} = \\sqrt{' + (m * m) + '} = ' + m };
          else if (v === 4) A = { e: k * j * p, f: [[(k + j) * p, 'beide Faktoren', 'Es werden beide Faktoren herausgezogen und miteinander multipliziert: \\((k \\vec a) \\cdot (m \\vec b) = k \\cdot m \\cdot (\\vec a \\cdot \\vec b)\\).'], [k * p, 'beide Faktoren', 'Du hast nur einen der beiden Faktoren herausgezogen. Es sind beide Faktoren nötig.'], [j * p, 'beide Faktoren', 'Du hast nur einen der beiden Faktoren herausgezogen. Es sind beide Faktoren nötig.']],
              text: 'Es gilt \\(\\vec a \\cdot \\vec b = ' + tz(p) + '\\). Berechne \\((' + tz(k) + '\\,\\vec a) \\cdot (' + tz(j) + '\\,\\vec b)\\).',
              loes: '(' + tz(k) + '\\,\\vec a) \\cdot (' + tz(j) + '\\,\\vec b) = ' + tz(k) + ' \\cdot ' + kl(j) + ' \\cdot (\\vec a \\cdot \\vec b) \\qquad = ' + tz(k * j) + ' \\cdot ' + kl(p) + ' = ' + tz(k * j * p) };
          else A = { e: p - q, f: [[p + q, 'Gegenvektor', '\\(\\vec b - \\vec c = \\vec b + (-\\vec c)\\): Das Skalarprodukt mit dem Gegenvektor wechselt das Vorzeichen.'], [q - p, 'Reihenfolge', 'Achte auf die Reihenfolge in der Klammer: zuerst \\(\\vec a \\cdot \\vec b\\), davon wird \\(\\vec a \\cdot \\vec c\\) abgezogen.']],
              text: 'Es gilt \\(\\vec a \\cdot \\vec b = ' + tz(p) + '\\) und \\(\\vec a \\cdot \\vec c = ' + tz(q) + '\\). Berechne \\(\\vec a \\cdot (\\vec b - \\vec c)\\).',
              loes: '\\vec a \\cdot (\\vec b - \\vec c) = \\vec a \\cdot \\vec b - \\vec a \\cdot \\vec c \\qquad = ' + tz(p) + ' - ' + kl(q) + ' = ' + tz(p - q) };
          A.f = fliste(A.e, A.f); A.schluessel = ['R:' + v + ':' + [[p, q], [p, k], [m], [m], [p, k, j], [p, q]][v].join(':')];      // nur die Grössen, die im Text stehen
          return A; },
        fehler: function(A){ return A.f.map(function(f){ return [{ e: String(f[0]) }, f[1]]; }).concat([[{ e: String(A.e + 1000.5) }, 'Skalarprodukt']]); },
        pruefen: function(A, e){
          if (gl(e.e, A.e)) return null;
          for (var i = 0; i < A.f.length; i++) if (gl(e.e, A.f[i][0])) return A.f[i][2];
          return 'Das Skalarprodukt ist eine Zahl. Welche Rechenregel bringt den Ausdruck auf die gegebenen Zahlen zurück?'; },
        loesung: function(A){ return A.loes; } },

      /* ── Kapitel 2 ───────────────────────────────────────────── */
      'geo': { felder: ['s'], muster: 'Skalarprodukt = {s}',
        neu: function(){
          var m = ganz(2, 9), n = ganz(2, 9), w = zufall([0, 60, 60, 90, 120, 120, 180]);
          while (((w === 60 || w === 120) && (m * n) % 2) || (m === 2 && n === 2)) n = ganz(2, 9);
          var s = m * n * COS[w];
          return { m: m, n: n, w: w, s: s, schluessel: ['G:' + Math.min(m, n) + ':' + Math.max(m, n) + ':' + w],
            f: fliste(s, [[m * n, 'Cosinus', 'Das ist nur das Produkt der Beträge. Es fehlt der Cosinus des Zwischenwinkels als dritter Faktor.'],
              [-s, 'Vorzeichen', 'Der Betrag stimmt, das Vorzeichen nicht. ' + (w === 0 || w === 180 ? 'Zeigen die Vektoren gleich oder entgegengesetzt' : 'Ist der Winkel spitz oder stumpf') + ' — und welches Vorzeichen hat dann \\(\\cos\\varphi\\)?'],
              [m * n * runde(Math.sin(w * Math.PI / 180), 4), 'Cosinus', 'In der Formel steht der Cosinus des Zwischenwinkels, nicht der Sinus.'],
              [(m + n) * COS[w], 'Produkt', 'Die Beträge werden multipliziert, nicht addiert: Produkt der Beträge mal \\(\\cos\\varphi\\).']]),
            text: 'Es ist \\(|\\vec a| = ' + m + '\\), \\(|\\vec b| = ' + n + '\\), und der Zwischenwinkel misst \\(\\varphi = ' + w + '^\\circ\\). Berechne \\(\\vec a \\cdot \\vec b\\) ohne Rechner.' }; },
        fehler: function(A){ return A.f.map(function(f){ return [{ s: String(f[0]) }, f[1]]; }).concat([[{ s: String(A.s + 1000.3) }, 'Beträge']]); },
        pruefen: function(A, e){
          if (gl(e.s, A.s)) return null;
          for (var i = 0; i < A.f.length; i++) if (gl(e.s, A.f[i][0])) return A.f[i][2];
          return 'Beträge multiplizieren, dann mal \\(\\cos\\varphi\\). Den Cosinus dieses Winkels kennst du auswendig.'; },
        loesung: function(A){ return '\\vec a \\cdot \\vec b = |\\vec a| \\cdot |\\vec b| \\cdot \\cos\\varphi \\qquad = ' + A.m + ' \\cdot ' + A.n + ' \\cdot ' + kl(COS[A.w]) + ' = ' + tz(A.s); } },

      'lage': { felder: ['s', 'art'], muster: 'Skalarprodukt = {s};   <span class="nb">Winkel: {art:spitz|recht|stumpf}</span>',
        neu: function(){
          var dim = zufall([2, 2, 3]), ziel = zufall(['spitz', 'recht', 'stumpf']), p, s, v = 0;
          do { p = vpaar(dim, dim === 2 ? 7 : 5); s = skp(p[0], p[1]); v++; }
          while (v < 600 && ((ziel === 'spitz' && !(s > 0 && s <= 12)) || (ziel === 'recht' && s !== 0) || (ziel === 'stumpf' && !(s < 0 && s >= -12))));
          return { a: p[0], b: p[1], s: s, art: s > 0 ? 'spitz' : s < 0 ? 'stumpf' : 'recht', fs: spfehler(p[0], p[1], s), schluessel: [pkey(p[0], p[1])],
            text: 'Schliessen \\(\\vec a = ' + vek(p[0]) + '\\) und \\(\\vec b = ' + vek(p[1]) + '\\) einen spitzen, einen rechten oder einen stumpfen Winkel ein? Entscheide mit dem Skalarprodukt.' }; },
        fehler: function(A){ var andere = ['spitz', 'recht', 'stumpf'].filter(function(x){ return x !== A.art; });
          return [[{ s: String(A.s), art: andere[0] }, 'Vorzeichen'], [{ s: String(A.s), art: andere[1] }, 'Vorzeichen'], [{ s: String(A.s + 1000.5), art: A.art }, 'Rechne nach']]; },
        pruefen: function(A, e){
          if (!gl(e.s, A.s)) return sppruef(A, e);
          if (e.art === A.art) return null;
          return 'Das Skalarprodukt stimmt. Sein Vorzeichen ist das Vorzeichen von \\(\\cos\\varphi\\): Für welche Winkel ist der Cosinus positiv, null, negativ?'; },
        loesung: function(A){ return sploes(A.a, A.b, '\\vec a', '\\vec b') + ' \\qquad \\text{' + (A.s > 0 ? 'positiv: spitzer Winkel' : A.s < 0 ? 'negativ: stumpfer Winkel' : 'null: rechter Winkel') + '}'; } },

      /* Zwei Bauarten: einen senkrechten Vektor angeben (zwei Felder, viele richtige Antworten) oder den Parameter t bestimmen. */
      'senkrecht': { felder: ['b1', 'b2', 't'], muster: 'erste Komponente: {b1};   zweite Komponente: {b2}',
        eingabe: function(A){ return A.art === 'v' ? { b1: String(-A.a[1]), b2: String(A.a[0]) } : { t: String(A.t) }; },
        neu: function(){
          if (Math.random() < 0.5){
            var a = [ohne0(-7, 7), ohne0(-7, 7)];
            return { art: 'v', a: a, schluessel: ['S:' + vs(a)], muster: 'erste Komponente: {b1};   zweite Komponente: {b2}',
              text: 'Gib einen Vektor \\(\\vec b\\) an, der senkrecht auf \\(\\vec a = ' + vek(a) + '\\) steht — nicht den Nullvektor.' };
          }
          var a1, b1, b2, t, v = 0;
          do { a1 = ohne0(-6, 6); b1 = ohne0(-6, 6); b2 = ohne0(-6, 6); t = -a1 * b1 / b2; v++; } while (v < 300 && (!gl(2 * t, Math.round(2 * t)) || Math.abs(t) > 9 || Math.abs(b2) === 1));
          return { art: 't', a1: a1, b: [b1, b2], t: t, schluessel: [pkey([a1, 't'], [b1, b2])], muster: 't = {t}',
            f: fliste(t, [[-t, 'null ergeben', 'Die beiden Produkte müssen zusammen null ergeben. Welches Vorzeichen braucht dann das Produkt mit \\(t\\)?'],
              [-a1 * b1, 'teilen', 'Du hast \\(t \\cdot ' + kl(b2) + '\\) bestimmt. Jetzt noch durch \\(' + tz(b2) + '\\) teilen.'],
              [a1 * b1, 'null ergeben', 'Die beiden Produkte müssen zusammen null ergeben — und danach wird noch durch den Faktor bei \\(t\\) geteilt.']]),
            text: 'Für welche Zahl \\(t\\) steht \\(' + vek([a1, 't']) + '\\) senkrecht auf \\(' + vek([b1, b2]) + '\\)?' }; },
        fehler: function(A){
          if (A.art === 'v') return [[{ b1: '0', b2: '0' }, 'Nullvektor'], [{ b1: String(-A.a[0]), b2: String(-A.a[1]) }, 'Gegenvektor'],
            Math.abs(A.a[0]) !== Math.abs(A.a[1]) ? [{ b1: String(A.a[1]), b2: String(A.a[0]) }, 'ein Vorzeichen'] : [{ b1: String(A.a[0] + 1), b2: String(A.a[1]) }, 'Probe'],
            [{ b1: String(A.a[0]), b2: String(A.a[1]) }, 'derselbe']];
          return A.f.map(function(f){ return [{ t: String(f[0]) }, f[1]]; }).concat([[{ t: String(A.t + 1000.25) }, 'gleich null']]); },
        pruefen: function(A, e){
          if (A.art === 't'){
            if (gl(e.t, A.t)) return null;
            for (var i = 0; i < A.f.length; i++) if (gl(e.t, A.f[i][0])) return A.f[i][2];
            return 'Setz das Skalarprodukt gleich null und lös die Gleichung nach \\(t\\) auf.'; }
          var b = [e.b1, e.b2], a = A.a, s = skp(a, b);
          if (b[0] === 0 && b[1] === 0) return 'Der Nullvektor hat keine Richtung: Er steht auf nichts senkrecht, auch wenn das Skalarprodukt null ist.';
          if (gl(s, 0)) return null;
          if (gleichV(b, mal(-1, a))) return 'Das ist der Gegenvektor von \\(\\vec a\\): Er schliesst mit \\(\\vec a\\) \\(180^\\circ\\) ein, nicht \\(90^\\circ\\).';
          if (gleichV(b, a)) return 'Das ist derselbe Vektor: Er schliesst mit \\(\\vec a\\) \\(0^\\circ\\) ein. Probe: \\(\\vec a \\cdot \\vec a = |\\vec a|^2\\), nicht null.';
          if (gleichV(b, [a[1], a[0]])) return 'Die Komponenten zu tauschen reicht nicht: Es muss auch ein Vorzeichen wechseln. Mach die Probe mit dem Skalarprodukt.';
          return 'Mach die Probe: Für deinen Vektor ist \\(\\vec a \\cdot \\vec b = ' + tz(s) + '\\), nicht null.'; },
        loesung: function(A){
          if (A.art === 't') return tz(A.a1) + ' \\cdot ' + kl(A.b[0]) + ' + t \\cdot ' + kl(A.b[1]) + ' = 0 \\qquad ' + tz(A.b[1]) + '\\,t = ' + tz(-A.a1 * A.b[0]) + ' \\qquad t = ' + tz(A.t);
          var b = [-A.a[1], A.a[0]];
          return '\\text{zum Beispiel } \\vec b = ' + vek(b) + ' \\qquad \\text{Probe: } ' + prod(A.a, b) + ' = 0 \\qquad \\text{(auch jedes Vielfache davon)}'; } },

      /* ── Kapitel 3 ───────────────────────────────────────────── */
      'winkel2': { felder: WI.felder, muster: WI.muster, neu: function(){ return winkelAufgabe(2, 7); }, fehler: WI.fehler, pruefen: WI.pruefen, loesung: WI.loesung },
      'winkel3': { felder: WI.felder, muster: WI.muster, neu: function(){ return winkelAufgabe(3, 5); }, fehler: WI.fehler, pruefen: WI.pruefen, loesung: WI.loesung },
      'ausbetrag': { felder: ['w'], muster: 'φ ≈ {w} °',
        neu: function(){
          var m, n, s, v = 0;
          do { m = ganz(2, 9); n = ganz(2, 9); s = ohne0(-(m * n - 1), m * n - 1); v++; } while (v < 50 && Math.abs(s) > 0.97 * m * n);
          var w = acosd(s / (m * n));
          return { m: m, n: n, s: s, w: w, f: wfehler(s, m * m * n * n, w).filter(function(f){ return f[1] !== 'Wurzeln'; }), schluessel: ['B:' + Math.min(m, n) + ':' + Math.max(m, n) + ':' + s],
            text: 'Von zwei Vektoren kennst du \\(\\vec a \\cdot \\vec b = ' + tz(s) + '\\), \\(|\\vec a| = ' + m + '\\) und \\(|\\vec b| = ' + n + '\\). Wie gross ist ihr Zwischenwinkel? Grad, auf zwei Dezimalen.' }; },
        fehler: function(A){ return A.f.map(function(f){ return [{ w: String(f[0]) }, f[1]]; }).concat([[{ w: String(A.w + 7.77) }, null]]); },
        pruefen: function(A, e){ return nah(e.w, A.w) ? null : wpruef(A, e).replace('Das Skalarprodukt stimmt. ', ''); },
        loesung: function(A){ return '\\cos\\varphi = \\dfrac{' + tz(A.s) + '}{' + A.m + ' \\cdot ' + A.n + '} ' + gz(A.s / (A.m * A.n), 4) + ' \\qquad \\varphi ' + gz(A.w, 2) + '^\\circ'; } },

      /* ── Kapitel 4 ───────────────────────────────────────────── */
      'proj': { felder: ['p1', 'p2'], muster: 'erste Komponente: {p1};   zweite Komponente: {p2}',
        neu: function(){
          var a, k, m, b, v = 0;
          do { a = zufall([[1, 1], [1, 2], [2, 1], [1, -1], [2, -1], [-1, 2], [1, -2], [3, 1], [1, 3], [-2, 1], [3, -1], [-1, 3], [2, 3], [3, 2], [-3, 1], [1, -3], [2, -3], [-2, 3]]);
            k = zufall([-3, -2, -2, -1, -1, 0, 1, 2, 2, 3, 3]); m = ohne0(-3, 3);
            b = [k * a[0] - m * a[1], k * a[1] + m * a[0]]; v++; } while (v < 200 && (Math.abs(b[0]) > 12 || Math.abs(b[1]) > 12));
          var s = skp(a, b), q = skp(a, a), p = mal(k, a), qb = skp(b, b), kand = [
            [mal(-k, a), 'Vorzeichen', 'Die Richtung stimmt nicht: Das Vorzeichen des Skalarprodukts entscheidet, ob der Schatten mit \\(\\vec a\\) oder gegen \\(\\vec a\\) zeigt.'],
            [mal(k, b), 'liegt auf', 'Der Schatten von \\(\\vec b\\) liegt auf der Geraden von \\(\\vec a\\): Der Faktor wird mit \\(\\vec a\\) multipliziert, nicht mit \\(\\vec b\\).'],
            [mal(s, a), 'Betragsquadrat', 'Du hast das Skalarprodukt mit \\(\\vec a\\) multipliziert. Es fehlt die Division durch das Betragsquadrat \\(|\\vec a|^2\\).'],
            [mal(s / qb, b), 'Rollen', 'Du hast die Rollen vertauscht und \\(\\vec a\\) auf \\(\\vec b\\) projiziert. Gesucht ist der Schatten von \\(\\vec b\\) auf \\(\\vec a\\) — ein Vielfaches von \\(\\vec a\\).']
          ], f = [];
          kand.forEach(function(c){ if (nahV(c[0], p) || f.some(function(d){ return nahV(d[0], c[0]); })) return; f.push(c); });
          return { a: a, b: b, k: k, s: s, q: q, p1: p[0], p2: p[1], f: f, schluessel: [pkey(a, b)],
            text: 'Berechne die Normalprojektion \\(\\vec b_a\\) von \\(\\vec b = ' + vek(b) + '\\) auf \\(\\vec a = ' + vek(a) + '\\) — den Schatten von \\(\\vec b\\) auf \\(\\vec a\\).' }; },
        fehler: function(A){ return A.f.map(function(f){ return [{ p1: String(f[0][0]), p2: String(f[0][1]) }, f[1]]; }).concat([[{ p1: String(A.p1 + 1), p2: String(A.p2 - 1) }, null]]); },
        pruefen: function(A, e){
          var v = [e.p1, e.p2];
          if (gleichV(v, [A.p1, A.p2])) return null;
          for (var i = 0; i < A.f.length; i++) if (nahV(v, A.f[i][0])) return A.f[i][2];
          if (gl(v[0] * A.a[1] - v[1] * A.a[0], 0) && (v[0] !== 0 || v[1] !== 0)) return 'Die Richtung stimmt: Dein Vektor ist ein Vielfaches von \\(\\vec a\\). Der Faktor ist das Skalarprodukt geteilt durch \\(|\\vec a|^2\\) — rechne ihn nach.';
          return 'Der Schatten von \\(\\vec b\\) auf \\(\\vec a\\) liegt auf der Geraden von \\(\\vec a\\): Er ist ein Vielfaches von \\(\\vec a\\). Bestimm zuerst den Faktor.'; },
        loesung: function(A){ return '\\vec a \\cdot \\vec b = ' + tz(A.s) + ', \\quad |\\vec a|^2 = ' + tz(A.q) + ' \\qquad \\vec b_a = \\dfrac{' + tz(A.s) + '}{' + tz(A.q) + '} \\cdot ' + vek(A.a) + ' = ' + vek([A.p1, A.p2]); } },

      'arbeit': { felder: ['W'], muster: 'W = {W} J',
        neu: function(){
          if (Math.random() < 0.5){
            var F = 10 * ganz(2, 20), s = ganz(2, 30), w = zufall([20, 25, 30, 35, 40, 50, 55, 60, 70, 75, 80, 100, 110, 120, 130, 150, 160]), c = Math.cos(w * Math.PI / 180), W = F * s * c;
            return { art: 'w', F: F, s: s, w: w, W: W, schluessel: ['W:' + F + ':' + s + ':' + w],
              f: fliste(W, [[F * s, 'Wegrichtung', 'Das wäre die Arbeit, wenn die Kraft genau in Wegrichtung zeigte. Es zählt nur der Anteil der Kraft in Wegrichtung: Es fehlt \\(\\cos\\varphi\\).'],
                [F * s * Math.sin(w * Math.PI / 180), 'Cosinus', 'In Wegrichtung wirkt die Kraft mal Cosinus des Winkels, nicht mal Sinus.'],
                [-W, 'Vorzeichen', 'Der Betrag stimmt, das Vorzeichen nicht: Zeigt der Anteil der Kraft mit dem Weg oder gegen ihn?'],
                [F * s * Math.cos(w), 'Bogenmass', RAD]], function(x, y){ return Math.abs(x - y) < 0.06; }),
              text: 'Auf einen Wagen wirkt eine Kraft von \\(' + F + '\\,\\text{N}\\). Er rollt \\(' + s + '\\,\\text{m}\\) weit; die Kraft schliesst mit der Wegrichtung den Winkel \\(' + w + '^\\circ\\) ein. Berechne die Arbeit in Joule, auf eine Dezimale.' };
          }
          var p = vpaar(2, 9), Fv = mal(5, p[0]), sv = p[1], Wv = skp(Fv, sv);
          return { art: 'v', Fv: Fv, sv: sv, W: Wv, schluessel: [pkey(Fv, sv)],
            f: fliste(Wv, [[runde(btr(Fv) * btr(sv), 1), 'Beträge', 'Das Produkt der Beträge ist die Arbeit nur, wenn Kraft und Weg gleich gerichtet sind. Rechne mit den Komponenten.'],
              [Fv[0] * sv[1] + Fv[1] * sv[0], 'Gleiches mit Gleichem', GLEICHES],
              [Fv[0] * sv[0] - Fv[1] * sv[1], 'addiert', 'Die Produkte der Komponenten werden addiert, nicht subtrahiert.']]),
            text: 'Die Kraft \\(\\vec F = ' + vek(Fv) + '\\,\\text{N}\\) wirkt auf einen Körper, der sich um \\(\\vec s = ' + vek(sv) + '\\,\\text{m}\\) verschiebt. Berechne die Arbeit \\(W = \\vec F \\cdot \\vec s\\) in Joule.' }; },
        fehler: function(A){ return A.f.map(function(f){ return [{ W: String(f[0]) }, f[1]]; }).concat([[{ W: String(A.W + 100000.5) }, A.art === 'w' ? 'Wegrichtung' : 'Skalarprodukt']]); },
        pruefen: function(A, e){
          var tol = A.art === 'w' ? 0.06 : 1e-9;
          if (Math.abs(e.W - A.W) < tol) return null;
          for (var i = 0; i < A.f.length; i++) if (Math.abs(e.W - A.f[i][0]) < tol) return A.f[i][2];
          return A.art === 'w' ? 'Arbeit ist Kraft in Wegrichtung mal Weg: \\(W = |\\vec F| \\cdot |\\vec s| \\cdot \\cos\\varphi\\). Rechne nach und runde auf eine Dezimale.'
            : 'Die Arbeit ist das Skalarprodukt von Kraft und Weg: ' + GLEICHES; },
        loesung: function(A){
          return A.art === 'w' ? 'W = |\\vec F| \\cdot |\\vec s| \\cdot \\cos\\varphi \\qquad = ' + A.F + ' \\cdot ' + A.s + ' \\cdot \\cos ' + A.w + '^\\circ ' + gz(A.W, 1) + '\\,\\text{J}'
            : 'W = ' + prod(A.Fv, A.sv) + ' \\qquad = ' + tz(A.W) + '\\,\\text{J}'; } },

      /* ── Kapitel 5 ───────────────────────────────────────────── */
      'eckwinkel': { felder: ['s', 'w'], muster: 'Skalarprodukt = {s};   <span class="nb">Winkel ≈ {w} °</span>', fenster: [0, 8, 0, 8], bild: dreieckBild,
        neu: function(){
          var P, i, s, v = 0;
          do { P = dreieck(); i = ganz(0, 2); s = eckprodukt(P, i); v++; } while (v < 100 && s === 0);
          var u = diff(P[(i + 1) % 3], P[i]), w_ = diff(P[(i + 2) % 3], P[i]), qa = skp(u, u), qb = skp(w_, w_), w = winkel(u, w_);
          var andere = [eckprodukt(P, (i + 1) % 3), eckprodukt(P, (i + 2) % 3)].filter(function(x){ return x !== s && x !== -s; });
          return { P: P, i: i, u: u, v: w_, s: s, w: w, qa: qa, qb: qb, andere: andere, f: wfehler(s, qa * qb, w), schluessel: [dkey(P[0], P[1], P[2])],
            text: 'Dreieck ' + dreieckText(P) + '. Berechne den Winkel bei \\(' + NAMEN[i] + '\\): zuerst das Skalarprodukt der beiden Vektoren von \\(' + NAMEN[i] + '\\) weg, dann den Winkel in Grad auf zwei Dezimalen.' }; },
        fehler: function(A){
          var aus = [[{ s: String(-A.s), w: String(180 - A.w) }, 'von der Ecke weg']];
          if (A.andere.length) aus.push([{ s: String(A.andere[0]), w: String(A.w) }, 'anderen Ecke']);
          return aus.concat(A.f.map(function(f){ return [{ s: String(A.s), w: String(f[0]) }, f[1]]; }), [[{ s: String(A.s + 0.5), w: String(A.w) }, 'Spitze minus Fuss']]); },
        pruefen: function(A, e){
          var X = NAMEN[A.i];
          if (gl(e.s, A.s)) return nah(e.w, A.w) ? null : wpruef(A, e);
          if (gl(e.s, -A.s)) return 'Dein Skalarprodukt hat das falsche Vorzeichen: Einer deiner Pfeile zeigt zu \\(' + X + '\\) hin. Beide Vektoren müssen von der Ecke weg zeigen, sonst entsteht der Nebenwinkel.';
          if (A.andere.some(function(x){ return gl(e.s, x); })) return 'Das ist das Skalarprodukt an einer anderen Ecke. Gefragt ist der Winkel bei \\(' + X + '\\): Beide Vektoren beginnen in \\(' + X + '\\).';
          return 'Stell zuerst die beiden Verbindungsvektoren von \\(' + X + '\\) weg auf — Spitze minus Fuss — und multipliziere dann Gleiches mit Gleichem.'; },
        loesung: function(A){ var X = NAMEN[A.i], Y = NAMEN[(A.i + 1) % 3], Z = NAMEN[(A.i + 2) % 3], gw = ['\\alpha', '\\beta', '\\gamma'][A.i];
          return '\\vec{' + X + Y + '} = ' + vek(A.u) + ', \\quad \\vec{' + X + Z + '} = ' + vek(A.v) + ' \\qquad \\vec{' + X + Y + '} \\cdot \\vec{' + X + Z + '} = ' + tz(A.s) + ' \\qquad ' + wloes(A.s, A.qa, A.qb, A.w, gw); } },

      'rechtwinklig': { felder: ['e'], muster: 'Rechter Winkel: {e:bei A|bei B|bei C|nirgends}', fenster: [0, 8, 0, 8], bild: dreieckBild,
        neu: function(){
          var P, v = 0, gut, soll = Math.random() < 0.65;
          do { v++; gut = true;
            var X = [ganz(0, 8), ganz(0, 8)], u = [ohne0(-4, 4), ohne0(-4, 4)], m = zufall([-2, -1, 1, 2]), Y = [X[0] + u[0], X[1] + u[1]], Z = [X[0] - m * u[1], X[1] + m * u[0]];
            if (!soll){ if (Math.random() < 0.5) Z[0] += zufall([-1, 1]); else Z[1] += zufall([-1, 1]); }
            P = [X, Y, Z]; var d = ganz(0, 2); P = [P[d], P[(d + 1) % 3], P[(d + 2) % 3]];
            P.forEach(function(p){ if (p[0] < 0 || p[0] > 8 || p[1] < 0 || p[1] > 8) gut = false; });
            var u2 = diff(P[1], P[0]), w2 = diff(P[2], P[0]);
            if (Math.abs(u2[0] * w2[1] - u2[1] * w2[0]) < 8) gut = false;
            var sk = [0, 1, 2].map(function(i){ return eckprodukt(P, i); }), anz = sk.filter(function(x){ return x === 0; }).length;
            if (soll ? anz !== 1 : anz !== 0) gut = false;
          } while (v < 600 && !gut);
          var k = sk.indexOf(0);
          return { P: P, sk: sk, e: k < 0 ? 'nirgends' : 'bei ' + NAMEN[k], schluessel: [dkey(P[0], P[1], P[2])],
            text: 'Dreieck ' + dreieckText(P) + '. Hat es einen rechten Winkel — und wenn ja, bei welcher Ecke? Prüf mit dem Skalarprodukt.' }; },
        fehler: function(A){ return ['bei A', 'bei B', 'bei C', 'nirgends'].filter(function(x){ return x !== A.e; }).map(function(x){ return [{ e: x }, 'Skalarprodukt']; }); },
        pruefen: function(A, e){
          if (e.e === A.e) return null;
          if (e.e === 'nirgends') return 'Hast du an allen drei Ecken das Skalarprodukt der beiden Vektoren von der Ecke weg gebildet? Rechne nach.';
          var i = NAMEN.indexOf(e.e.slice(-1));
          return 'Bei \\(' + NAMEN[i] + '\\) ist das Skalarprodukt der beiden Vektoren von \\(' + NAMEN[i] + '\\) weg \\(' + tz(A.sk[i]) + '\\), nicht null. Prüf die anderen Ecken.'; },
        loesung: function(A){ var P = A.P;
          return [0, 1, 2].map(function(i){ var X = NAMEN[i], Y = NAMEN[(i + 1) % 3], Z = NAMEN[(i + 2) % 3];
            return '\\vec{' + X + Y + '} \\cdot \\vec{' + X + Z + '} = ' + prod(diff(P[(i + 1) % 3], P[i]), diff(P[(i + 2) % 3], P[i])) + ' = ' + tz(A.sk[i]); }).join(' \\qquad ')
            + ' \\qquad \\text{' + (A.e === 'nirgends' ? 'kein rechter Winkel' : 'rechter Winkel ' + A.e) + '}'; } },

      /* Winkel im Quader: drei Ecken mit Koordinaten, der Winkel an der mittleren. Würfel sind ausgeschlossen (Themenseite A7). */
      'raumwinkel': { felder: ['s', 'w'], muster: 'Skalarprodukt = {s};   <span class="nb">Winkel ≈ {w} °</span>',
        neu: function(){
          var a, b, c, v = 0;
          do { a = ganz(1, 8); b = ganz(1, 8); c = ganz(1, 8); v++; } while (v < 100 && (a === b || b === c || a === c));
          var E = { A: [0, 0, 0], B: [a, 0, 0], C: [a, b, 0], D: [0, b, 0], E: [0, 0, c], F: [a, 0, c], G: [a, b, c], H: [0, b, c] };
          var t = zufall(['AGC', 'AFH', 'GAC', 'BDG', 'EGB', 'CAF', 'AGB', 'HBD', 'FAC']), X = t[0], Y = t[1], Z = t[2];
          var u = diff(E[Y], E[X]), w_ = diff(E[Z], E[X]), s = skp(u, w_), qa = skp(u, u), qb = skp(w_, w_), w = winkel(u, w_);
          return { X: X, Y: Y, Z: Z, u: u, v: w_, s: s, w: w, qa: qa, qb: qb, f: s === 0 ? [] : wfehler(s, qa * qb, w), schluessel: ['Q:' + [a, b, c].sort(function(p, q){ return p - q; }).join(',')],
            text: 'Ein Quader \\(ABCDEFGH\\) hat die Ecken \\(' + pkt(X, E[X]) + '\\), \\(' + pkt(Y, E[Y]) + '\\) und \\(' + pkt(Z, E[Z]) + '\\). Berechne den Winkel bei \\(' + X + '\\) zwischen den Strecken \\(' + X + Y + '\\) und \\(' + X + Z + '\\): zuerst das Skalarprodukt der beiden Vektoren von \\(' + X + '\\) weg, dann den Winkel in Grad auf zwei Dezimalen.' }; },
        fehler: function(A){
          var aus = A.s === 0 ? [] : [[{ s: String(-A.s), w: String(180 - A.w) }, 'von der Ecke weg']];
          return aus.concat(A.f.map(function(f){ return [{ s: String(A.s), w: String(f[0]) }, f[1]]; }), [[{ s: String(A.s + 0.5), w: String(A.w) }, 'Spitze minus Fuss'], [{ s: String(A.s), w: String(A.w + 7.77) }, null]]); },
        pruefen: function(A, e){
          if (gl(e.s, A.s)) return nah(e.w, A.w) ? null : wpruef(A, e);
          if (A.s !== 0 && gl(e.s, -A.s)) return 'Dein Skalarprodukt hat das falsche Vorzeichen: Einer deiner Pfeile zeigt zu \\(' + A.X + '\\) hin. Beide Vektoren müssen von der Ecke weg zeigen, sonst entsteht der Nebenwinkel.';
          return 'Stell zuerst die beiden Verbindungsvektoren von \\(' + A.X + '\\) weg auf — Spitze minus Fuss, drei Komponenten — und multipliziere dann Gleiches mit Gleichem.'; },
        loesung: function(A){
          return '\\vec{' + A.X + A.Y + '} = ' + vek(A.u) + ', \\quad \\vec{' + A.X + A.Z + '} = ' + vek(A.v) + ' \\qquad \\vec{' + A.X + A.Y + '} \\cdot \\vec{' + A.X + A.Z + '} = ' + tz(A.s) + ' \\qquad ' + wloes(A.s, A.qa, A.qb, A.w, '\\varphi'); } }
    };
    function nahV(a, b){ return Math.abs(a[0] - b[0]) < 0.006 && Math.abs(a[1] - b[1]) < 0.006; }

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
            if (!wahl) return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">';
            return '<select aria-label="' + f + '" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        if (bild && T.bild){
          while (bild.firstChild) bild.removeChild(bild.firstChild);
          var fe = T.fenster;
          bild.setAttribute('viewBox', '0 0 170 170');
          T.bild(A, Achsen(bild, { w: 170, h: 170, x0: fe[0] - 0.9, x1: fe[1] + 0.9, y0: fe[2] - 0.9, y1: fe[3] + 0.9, r: 2.6, pfeil: 6, xm: [1, 5], ym: [1, 5] }));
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

  /* ---------- Minibilder ----------
     <svg class="mini" data-fenster="x0,x1,y0,y1" data-poly="x,y,Name;…" data-pfeile="xa,ya,xb,yb,va|vb|vs;…" data-punkte="x,y,Name;…">
       data-poly     geschlossenes Vieleck mit Eckennamen (nach aussen gesetzt)
       data-pfeile   Vektorpfeile: va blau, vb orange, vs grün (Schatten)      data-lot="xa,ya,xb,yb"   gestrichelte Hilfslinie */
  document.querySelectorAll('svg.mini:not(.ue-bild)').forEach(function(svg){
    var D = svg.dataset, fe = (D.fenster || '-1,9,-1,9').split(',').map(Number);
    var w = 150, h = 150 * (fe[3] - fe[2]) / (fe[1] - fe[0]);
    svg.setAttribute('viewBox', '0 0 150 ' + h.toFixed(1)); svg.setAttribute('role', 'img');
    var K = Achsen(svg, { w: w, h: h, x0: fe[0], x1: fe[1], y0: fe[2], y1: fe[3], r: 2.6, xm: D.xm ? D.xm.split(',').map(Number) : [1], ym: D.ym ? D.ym.split(',').map(Number) : [1], pfeil: 6 });
    if (D.poly){
      var pts = D.poly.split(';').map(function(s){ var q = s.split(','); return [+q[0], +q[1], q[2]]; }), m = [0, 0];
      pts.forEach(function(p){ m[0] += p[0] / pts.length; m[1] += p[1] / pts.length; });
      K.vieleck(pts, 'figur');
      pts.forEach(function(p){ var d = [p[0] - m[0], p[1] - m[1]], l = btr(d) || 1; K.punkt(p[0], p[1], 'p-pkt'); if (p[2]) K.text(p[0] + 0.8 * d[0] / l, p[1] + 0.8 * d[1] / l, p[2], 'p-eck'); });
    }
    if (D.lot) D.lot.split(';').forEach(function(s){ var q = s.split(',').map(Number); K.strecke(q[0], q[1], q[2], q[3], 'lot'); });
    if (D.pfeile) D.pfeile.split(';').forEach(function(s){ var q = s.split(','); K.pfeil(+q[0], +q[1], +q[2], +q[3], 'vek ' + q[4], 8); });
    if (D.punkte) D.punkte.split(';').forEach(function(s){ var q = s.split(','); K.punkt(+q[0], +q[1], 'p-pkt', q[2] || ''); });
    if (!svg.getAttribute('aria-label')) svg.setAttribute('aria-label', 'Figur im Koordinatensystem zur Aufgabe');
  });
})();
</script>
