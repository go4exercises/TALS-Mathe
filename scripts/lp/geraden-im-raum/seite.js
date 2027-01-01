<script>
/* Leitprogramm Geraden in Ebene und Raum — Simulationen mit Aufgabenleiste, Übungen mit Rückmeldung,
   Minigrafen. Notation wie auf Themenseite SP 4.3c: g: r = r_A + t·u (Stützpunkt A, Richtungsvektor u,
   Parameter t), zweite Gerade h: r = r_B + s·v, Punkte (x | y | z), Lotfusspunkt F, Schnittwinkel φ.
   Achsen, Leiste und Übungsgerüst wie im Leitprogramm Funktionen: Graphen und Transformationen
   (scripts/lp/funktionen-transformationen/seite.js); das Raumbild (senkrechte Parallelprojektion) wie im
   Leitprogramm Raumgeometrie-Grundlagen.
   Eine Farbe, eine Bedeutung (HOWTO-leitprogramme §15, gleich wie in den Clips):
   blau = die Gerade g · orange = Richtungsvektoren und der Parameter · grün = das Gesuchte (laufender
   Punkt, Schnittpunkt, Lotfusspunkt, Schnittwinkel) · rot = Widerspruch, Fehler · Tinte = die zweite
   Gerade h und gegebene Punkte. Zahlen mit Dezimalpunkt und echtem Minus. */
(function(){
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  /* Runden vom Betrag aus: Math.round rundet negative Hälften zur Null hin. */
  function runde(n, st){ var p = Math.pow(10, st), r = Math.round(Math.abs(n) * p + 1e-9) / p; return n < 0 && r !== 0 ? -r : r; }
  function z(n){ var r = runde(n, 2); return (r < 0 ? '−' : '') + String(Math.abs(r)); }
  function z2(n){ var r = runde(n, 2); return (r < 0 ? '−' : '') + Math.abs(r).toFixed(2); }      // nach «≈» bleiben Endnullen
  function el(eltern, name, attr, text){
    var e = document.createElementNS(NS, name);
    for (var k in attr) e.setAttribute(k, attr[k]);
    if (text != null) e.textContent = text;
    eltern.appendChild(e); return e;
  }
  function sp(cls, s){ return '<span class="' + cls + '">' + s + '</span>'; }
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  var gl = function(a, b){ return Math.abs(a - b) < 1e-9; };

  /* ---------- Vektoren (ganzzahlig, exakt) ---------- */
  function vadd(a, b, k){ k = k == null ? 1 : k; return a.map(function(x, i){ return x + k * b[i]; }); }
  function vsub(a, b){ return a.map(function(x, i){ return x - b[i]; }); }
  function vmal(a, k){ return a.map(function(x){ return k * x; }); }
  function dot(a, b){ var s = 0; for (var i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }
  function norm(a){ return Math.sqrt(dot(a, a)); }
  function kreuz(a, b){ return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function null_(a){ return a.every(function(x){ return x === 0; }); }
  function gleich(a, b){ return a.length === b.length && a.every(function(x, i){ return gl(x, b[i]); }); }
  function d3(a){ return a.length === 3 ? a : [a[0], a[1], 0]; }
  function kollinear(u, v){ return null_(kreuz(d3(u), d3(v))); }
  function ggt(a, b){ a = Math.abs(a); b = Math.abs(b); while (b){ var t = a % b; a = b; b = t; } return a; }
  function pkt(p){ return '(' + p.map(z).join('\u00a0|\u00a0') + ')'; }   // geschützte Leerzeichen: ein Punkt bricht nicht um
  /* Lage zweier Geraden A + t·u und B + s·v (2D oder 3D, ganzzahlig): 'identisch', 'parallel', 'windschief' oder
     { art: 'schneidend', t, s, S }. Gelöst wird mit zwei Zeilen, deren Determinante nicht null ist. */
  function lage(A, u, B, v){
    var a = d3(A), b = d3(B), p = d3(u), q = d3(v), n = kreuz(p, q), w = vsub(b, a);
    if (null_(n)) return { art: null_(kreuz(w, p)) ? 'identisch' : 'parallel' };
    if (dot(w, n) !== 0) return { art: 'windschief', n: n };
    var k = Math.abs(n[2]) >= Math.abs(n[1]) && Math.abs(n[2]) >= Math.abs(n[0]) ? 2 : Math.abs(n[1]) >= Math.abs(n[0]) ? 1 : 0;
    var i = (k + 1) % 3, j = (k + 2) % 3, det = p[i] * (-q[j]) - p[j] * (-q[i]);
    var t = (w[i] * (-q[j]) - w[j] * (-q[i])) / det, s = (p[i] * w[j] - p[j] * w[i]) / det;
    return { art: 'schneidend', t: t, s: s, S: vadd(A, u, t) };
  }

  /* ---------- Koordinatensystem (Ebene) ---------- */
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
    var pf = o.pfeil || 7, xn = o.xname || 'x', yn = o.yname || 'y', namen = [];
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
    var schilder = el(svg, 'g', {});
    namen.forEach(function(n){ el(schilder, 'text', { x: n[0], y: n[1], 'text-anchor': n[2], 'class': 'achsname' }, n[3]); });
    var K = {
      X: X, Y: Y, o: o,
      entzerren: function(){ entzerren(svg, W, H); },
      leeren: function(){ while (ebene.firstChild) ebene.removeChild(ebene.firstChild); },
      strecke: function(xa, ya, xb, yb, cls){
        return el(ebene, 'line', { x1: X(xa), y1: Y(ya), x2: X(xb), y2: Y(yb), 'class': cls, 'clip-path': 'url(#' + id + ')' });
      },
      /* Gerade A + t·u, über das ganze Fenster gezogen */
      gerade: function(A, u, cls){
        if (u[0] === 0 && u[1] === 0) return null;
        var L = (x1 - x0 + y1 - y0) * 2 / Math.sqrt(u[0] * u[0] + u[1] * u[1]);
        return K.strecke(A[0] - L * u[0], A[1] - L * u[1], A[0] + L * u[0], A[1] + L * u[1], cls);
      },
      /* Vektorpfeil von A nach A + u */
      vektor: function(A, u, cls){
        var xa = X(A[0]), ya = Y(A[1]), xb = X(A[0] + u[0]), yb = Y(A[1] + u[1]), l = Math.hypot(xb - xa, yb - ya);
        if (l < 1) return;
        var ex = (xb - xa) / l, ey = (yb - ya) / l, s = Math.min(9, l * 0.45);
        el(ebene, 'line', { x1: xa, y1: ya, x2: xb - ex * s * 0.8, y2: yb - ey * s * 0.8, 'class': 'vek ' + cls, 'clip-path': 'url(#' + id + ')' });
        el(ebene, 'polygon', { points: xb + ',' + yb + ' ' + (xb - ex * s - ey * s * 0.45) + ',' + (yb - ey * s + ex * s * 0.45) + ' ' + (xb - ex * s + ey * s * 0.45) + ',' + (yb - ey * s - ex * s * 0.45),
                               'class': 'vekspitze ' + cls, 'clip-path': 'url(#' + id + ')' });
      },
      /* Winkelbogen um M von der Richtung w0 bis w1 (Grad, Gegenuhrzeigersinn), Radius in Pixeln */
      bogen: function(M, w0, w1, r, cls){
        var d = '', n = 24;
        for (var k = 0; k <= n; k++){ var w = (w0 + (w1 - w0) * k / n) * Math.PI / 180;
          d += (k ? ' L' : 'M') + (X(M[0]) + r * Math.cos(w)).toFixed(1) + ' ' + (Y(M[1]) - r * Math.sin(w)).toFixed(1); }
        return el(ebene, 'path', { d: d, 'class': cls });
      },
      rechts: function(F, u, cls){            // Zeichen für den rechten Winkel bei F zwischen u und der Senkrechten dazu (zu P hin: Seite s)
        var l = Math.hypot(u[0], u[1]) || 1, e = [u[0] / l, u[1] / l], q = 0.45;
        return function(n){ var ln = Math.hypot(n[0], n[1]) || 1, f = [n[0] / ln, n[1] / ln];
          var a = [F[0] + q * e[0], F[1] + q * e[1]], b = [a[0] + q * f[0], a[1] + q * f[1]], c = [F[0] + q * f[0], F[1] + q * f[1]];
          el(ebene, 'path', { d: 'M' + X(a[0]) + ' ' + Y(a[1]) + ' L' + X(b[0]) + ' ' + Y(b[1]) + ' L' + X(c[0]) + ' ' + Y(c[1]), 'class': cls }); };
      },
      text: function(x, y, s, cls, anker, dx, dy){
        if (x < x0 || x > x1 || y < y0 || y > y1) return;
        el(ebene, 'text', { x: X(x) + (dx || 0), y: Y(y) + (dy || 0), 'text-anchor': anker || 'middle', 'class': 'p-text ' + cls }, s);
      },
      punkt: function(x, y, cls, text, dx, dy, anker){
        if (!isFinite(y) || x < x0 || x > x1 || y < y0 || y > y1) return false;
        el(ebene, 'circle', { cx: X(x), cy: Y(y), r: o.r || 4.5, 'class': cls });
        if (text){
          var ty = Y(y) + (dy == null ? -8 : dy);
          if (ty < 11) ty = Y(y) + 16; else if (ty > H - 3) ty = Y(y) - 8;
          var tx = X(x) + (dx == null ? 8 : dx), an = anker || 'start';
          if (an === 'start' && tx > W - 62){ tx = X(x) - 8; an = 'end'; }
          el(ebene, 'text', { x: tx, y: ty, 'text-anchor': an, 'class': 'p-text ' + cls, 'data-pt': X(x) + ' ' + Y(y) }, text);
        }
        return true;
      },
      ring: function(x, y, cls){
        if (x < x0 || x > x1 || y < y0 || y > y1) return;
        el(ebene, 'circle', { cx: X(x), cy: Y(y), r: 7, 'class': cls });
      }
    };
    return K;
  }
  /* Schilder entzerren: Achsenzahlen und Achsennamen stehen fest, dann rücken die übrigen Schilder in der Reihenfolge, in der sie
     gezeichnet sind. Stösst ein Schild an ein anderes, an einen Punkt, an eine Gerade oder an den Bildrand, kommt es an die nächste
     freie Stelle: bei einem Punkt (data-pt) rechts oder links davon, sonst in der Nähe. Findet sich keine Stelle ohne Gerade
     dahinter, darf eine Gerade durchlaufen (das Schild hat einen Saum). Die Kästen kommen aus getBBox, passen also zur Schrift am Handy. */
  function entzerren(svg, W, H){
    var T = [].slice.call(svg.querySelectorAll('text')).filter(function(e){ return e.textContent; }); if (!T.length || !T[0].getBBox) return;
    var at = function(e, n){ return +e.getAttribute(n); }, cl = function(e){ return e.getAttribute('class') || ''; };
    var pkte = [].slice.call(svg.querySelectorAll('circle')).filter(function(c){ return !/p-schritt/.test(cl(c)); }).map(function(c){ var x = at(c, 'cx'), y = at(c, 'cy'), r = at(c, 'r'); return [x - r, y - r, x + r, y + r]; });
    var linien = [].slice.call(svg.querySelectorAll('line.kurve,line.vek,line.lot,line.lotweg,line.lotgut')).map(function(l){ return [at(l, 'x1'), at(l, 'y1'), at(l, 'x2'), at(l, 'y2')]; });
    function kreuzt(a, b){ return a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1]; }
    function quer(l, b){                // läuft die Strecke durch den Kasten? (Liang–Barsky)
      var p = [l[0] - l[2], l[2] - l[0], l[1] - l[3], l[3] - l[1]], q = [l[0] - b[0], b[2] - l[0], l[1] - b[1], b[3] - l[1]], u = 0, v = 1, i, r;
      for (i = 0; i < 4; i++){ if (Math.abs(p[i]) < 1e-9){ if (q[i] < 0) return false; continue; }
        r = q[i] / p[i]; if (p[i] < 0) u = Math.max(u, r); else v = Math.min(v, r); }
      return u < v; }
    function kasten(e){ var b = e.getBBox(), y = at(e, 'y'); return [b.x, y - b.height * 0.56, b.x + b.width, y + b.height * 0.06]; }
    var fest = [], lose = [];
    T.forEach(function(e){ (/skala|achsname(?!3)/.test(cl(e)) ? fest : lose).push(e); });
    lose.sort(function(a, b){ return /achsname3/.test(cl(a)) - /achsname3/.test(cl(b)); });
    fest = fest.map(kasten);
    lose.forEach(function(e){
      var K = kasten(e), b = K[2] - K[0], h = K[3] - K[1], wege = [[0, 0]], r, w, i, runde_, k, gut = null;
      if (e.dataset.pt){ var p = e.dataset.pt.split(' ').map(Number), ys = [];
        [6, 10, 15].forEach(function(d){ ys.push(p[1] - d - h, p[1] + d); }); ys.splice(2, 0, p[1] - h / 2);
        ys.forEach(function(y){ [p[0] + 8, p[0] - 8 - b].forEach(function(x){ wege.push([x - K[0], y - K[1]]); }); });
        [-10, 10].forEach(function(d){ wege.push([p[0] - b / 2 - K[0], d < 0 ? p[1] - 8 - h - K[1] : p[1] + 8 - K[1]]); });
      } else for (r = 3; r <= 30; r += 3) for (w = 0; w < 360; w += 30) wege.push([r * Math.cos(w * Math.PI / 180), r * Math.sin(w * Math.PI / 180)]);
      for (runde_ = 0; runde_ < 2 && !gut; runde_++) for (i = 0; i < wege.length && !gut; i++){
        k = [K[0] + wege[i][0], K[1] + wege[i][1], K[2] + wege[i][0], K[3] + wege[i][1]];
        if (k[0] < 2 || k[1] < 2 || k[2] > W - 2 || k[3] > H - 2) continue;
        if (fest.some(function(f){ return kreuzt(k, f); }) || pkte.some(function(f){ return kreuzt(k, f); })) continue;
        if (!runde_ && linien.some(function(l){ return quer(l, k); })) continue;
        gut = [wege[i], k]; }
      if (!gut) gut = [[0, 0], K];
      fest.push(gut[1]);
      if (gut[0][0] || gut[0][1]) e.setAttribute('transform', 'translate(' + gut[0][0].toFixed(1) + ' ' + gut[0][1].toFixed(1) + ')');
    });
  }
  /* Ansicht durch horizontales Ziehen im Bild drehen (Maus und Finger); der Regler läuft mit. touch-action: pan-y (.drehbar)
     lässt dem Finger das vertikale Scrollen der Seite. */
  function ziehbar(svg, inp){
    var zug = null; svg.classList.add('drehbar');
    svg.addEventListener('pointerdown', function(ev){ if (ev.button) return; zug = { x: ev.clientX, w: +inp.value, id: ev.pointerId };
      if (svg.setPointerCapture) try { svg.setPointerCapture(ev.pointerId); } catch (e){} });
    svg.addEventListener('pointermove', function(ev){ if (!zug || ev.pointerId !== zug.id) return;
      var st = +inp.step || 1, neu = zug.w - (ev.clientX - zug.x) * 0.3;
      neu = Math.max(+inp.min, Math.min(+inp.max, Math.round((neu - inp.min) / st) * st + +inp.min));
      if (neu === +inp.value) return;
      inp.value = neu; inp.dispatchEvent(new Event('input', { bubbles: true })); });
    ['pointerup', 'pointercancel'].forEach(function(n){ svg.addEventListener(n, function(){ zug = null; }); });
  }
  var FENSTER = { w: 300, h: 300, x0: -7.5, x1: 7.5, y0: -7.5, y1: 7.5, xm: [-5, 5], ym: [-5, 5] };
  function imBild(p, F){ F = F || FENSTER; return p[0] >= F.x0 && p[0] <= F.x1 && p[1] >= F.y0 && p[1] <= F.y1; }

  function regler(fig, weiter){
    var r = {};
    fig.querySelectorAll('input[type=range]').forEach(function(inp){ r[inp.dataset.p] = inp; inp.addEventListener('input', weiter); });
    return r;
  }
  /* Regler mit eigener Anzeige (Name statt Nummer) beschriftet anzeige(); werte() lässt sie in Ruhe. */
  function werte(r){ var w = {}; for (var k in r){ w[k] = +r[k].value; if (!r[k].dataset.eigen) r[k].parentNode.querySelector('.sl-val').textContent = z(w[k]); } return w; }
  function rolle(fig, n){ return fig.querySelector('[data-rolle="' + n + '"]'); }
  function anzeige(r, k, s){ r[k].dataset.eigen = '1'; r[k].parentNode.querySelector('.sl-val').textContent = s; }
  /* Knöpfe «−» und «+» neben einem Regler: genau ein Schritt, 40 px gross — die Ziele der Leiste sind so auch
     mit dem Finger sicher einstellbar (HOWTO-leitprogramme §15). Sie setzen den Regler und lösen sein input-Ereignis aus. */
  function schrittKnoepfe(inp, name){
    function knopf(zeichen, richtung){
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'schritt'; b.textContent = zeichen;
      b.setAttribute('aria-label', name + (richtung < 0 ? ' einen Schritt kleiner' : ' einen Schritt grösser'));
      b.addEventListener('click', function(){
        var w = Math.min(+inp.max, Math.max(+inp.min, +inp.value + richtung * +inp.step));
        if (w === +inp.value) return;
        inp.value = w; inp.dispatchEvent(new Event('input', { bubbles: true }));
      });
      return b;
    }
    inp.parentNode.insertBefore(knopf('−', -1), inp);
    inp.parentNode.insertBefore(knopf('+', 1), inp.nextSibling);
  }

  /* ---------- Aufgabenleiste in der Simulation ----------
     Eine Aufgabe nach der anderen; ✓ sobald der Zustand stimmt. «überspringen» geht immer. Gelöst und
     übersprungen werden getrennt gezählt; am Ende führt «zu den offenen» zurück. Beim Wechsel der Aufgabe
     stehen alle Regler wieder auf ihrem Startwert (HOWTO-leitprogramme §15: Der Endzustand einer Aufgabe
     darf die nächste nicht schon lösen). `aufl` ist die Auflösung einer Frage — sie erscheint erst nach dem ✓. */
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
    for (var k in r) (function(k){ r[k].addEventListener('input', function(){
      bewegt[k] = true;
      if (+r[k].value === +r[k].min) bewegt[k + 'Min'] = true;
      if (+r[k].value === +r[k].max) bewegt[k + 'Max'] = true;
      nach(); }); })(k);
  }
  function leeren(o){ for (var k in o) delete o[k]; }      // leeren, nicht neu zuweisen (HOWTO §15)
  /* Punkt/Vektor in einer Formelzeile (HTML): als Ganzes ohne Umbruch. Das geschützte Leerzeichen allein genügt nicht —
     nach «|» darf der Browser trotzdem umbrechen (Durchsicht 27.12.2026, Seite M5). spalteT/pkt sind die Textfassungen (SVG, Regleranzeige). */
  function spalteT(v){ return '(' + v.map(z).join('\u00a0|\u00a0') + ')'; }
  function spalte(v, cls){ return sp('nb', '(' + v.map(function(x){ return cls ? sp(cls, z(x)) : z(x); }).join('\u00a0|\u00a0') + ')'); }
  function pktH(p){ return sp('nb', pkt(p)); }
  function malV(par, v, cls){ return sp('nb', par + ' · ' + spalte(v, cls)); }      // «t · (…)» bleibt beisammen

  /* Feste Geraden der Simulationen (Startwerte und Ziele der Leisten) — sperre.py liest diese Liste und sperrt
     sie für die Zufallsübungen. Je Eintrag [Stützpunkt, Richtungsvektor]. */
  var SIMFEST = [[[-2,1],[-4,-4]],[[-2,1],[-4,-3]],[[-2,1],[-4,-2]],[[-2,1],[-4,-1]],[[-2,1],[-4,0]],[[-2,1],[-4,1]],[[-2,1],[-4,2]],[[-2,1],[-4,3]],[[-2,1],[-4,4]],[[-2,1],[-3,-4]],[[-2,1],[-3,-3]],[[-2,1],[-3,-2]],[[-2,1],[-3,-1]],[[-2,1],[-3,0]],[[-2,1],[-3,1]],[[-2,1],[-3,2]],[[-2,1],[-3,3]],[[-2,1],[-3,4]],[[-2,1],[-2,-4]],[[-2,1],[-2,-3]],[[-2,1],[-2,-2]],[[-2,1],[-2,-1]],[[-2,1],[-2,0]],[[-2,1],[-2,1]],[[-2,1],[-2,2]],[[-2,1],[-2,3]],[[-2,1],[-2,4]],[[-2,1],[-1,-4]],[[-2,1],[-1,-3]],[[-2,1],[-1,-2]],[[-2,1],[-1,-1]],[[-2,1],[-1,0]],[[-2,1],[-1,1]],[[-2,1],[-1,2]],[[-2,1],[-1,3]],[[-2,1],[-1,4]],[[-2,1],[0,-4]],[[-2,1],[0,-3]],[[-2,1],[0,-2]],[[-2,1],[0,-1]],[[-2,1],[0,1]],[[-2,1],[0,2]],[[-2,1],[0,3]],[[-2,1],[0,4]],[[-2,1],[1,-4]],[[-2,1],[1,-3]],[[-2,1],[1,-2]],[[-2,1],[1,-1]],[[-2,1],[1,0]],[[-2,1],[1,1]],[[-2,1],[1,2]],[[-2,1],[1,3]],[[-2,1],[1,4]],[[-2,1],[2,-4]],[[-2,1],[2,-3]],[[-2,1],[2,-2]],[[-2,1],[2,-1]],[[-2,1],[2,0]],[[-2,1],[2,1]],[[-2,1],[2,2]],[[-2,1],[2,3]],[[-2,1],[2,4]],[[-2,1],[3,-4]],[[-2,1],[3,-3]],[[-2,1],[3,-2]],[[-2,1],[3,-1]],[[-2,1],[3,0]],[[-2,1],[3,1]],[[-2,1],[3,2]],[[-2,1],[3,3]],[[-2,1],[3,4]],[[-2,1],[4,-4]],[[-2,1],[4,-3]],[[-2,1],[4,-2]],[[-2,1],[4,-1]],[[-2,1],[4,0]],[[-2,1],[4,1]],[[-2,1],[4,2]],[[-2,1],[4,3]],[[-2,1],[4,4]],[[-1,4],[2,-1]],[[1,2,0],[1,1,1]],[[6,1,3],[-1,2,0]],[[6,1,3],[-2,-2,-2]],[[6,1,3],[2,-4,1]],[[6,1,3],[1,0,1]],[[6,1,4],[-1,2,0]],[[6,1,4],[-2,-2,-2]],[[6,1,4],[2,-4,1]],[[6,1,4],[1,0,1]],[[3,4,2],[-1,2,0]],[[3,4,2],[-2,-2,-2]],[[3,4,2],[2,-4,1]],[[3,4,2],[1,0,1]],[[5,3,3],[-1,2,0]],[[5,3,3],[-2,-2,-2]],[[5,3,3],[2,-4,1]],[[5,3,3],[1,0,1]],[[0,0],[1,3]],[[0,0],[1,-2]],[[0,0],[3,-1]],[[0,0],[2,1]],[[0,0],[4,-1]],[[0,0],[2,-1]],[[4,4],[4,3]],[[-5,-2],[2,1]],[[-4,3],[4,-2]]];
  var SIMWINKEL = [[[1,3],[-4,-4]],[[1,3],[-4,-3]],[[1,3],[-4,-2]],[[1,3],[-4,-1]],[[1,3],[-4,0]],[[1,3],[-4,1]],[[1,3],[-4,2]],[[1,3],[-4,3]],[[1,3],[-4,4]],[[1,3],[-3,-4]],[[1,3],[-3,-3]],[[1,3],[-3,-2]],[[1,3],[-3,-1]],[[1,3],[-3,0]],[[1,3],[-3,1]],[[1,3],[-3,2]],[[1,3],[-3,3]],[[1,3],[-3,4]],[[1,3],[-2,-4]],[[1,3],[-2,-3]],[[1,3],[-2,-2]],[[1,3],[-2,-1]],[[1,3],[-2,0]],[[1,3],[-2,1]],[[1,3],[-2,2]],[[1,3],[-2,3]],[[1,3],[-2,4]],[[1,3],[-1,-4]],[[1,3],[-1,-3]],[[1,3],[-1,-2]],[[1,3],[-1,-1]],[[1,3],[-1,0]],[[1,3],[-1,1]],[[1,3],[-1,2]],[[1,3],[-1,3]],[[1,3],[-1,4]],[[1,3],[0,-4]],[[1,3],[0,-3]],[[1,3],[0,-2]],[[1,3],[0,-1]],[[1,3],[0,1]],[[1,3],[0,2]],[[1,3],[0,3]],[[1,3],[0,4]],[[1,3],[1,-4]],[[1,3],[1,-3]],[[1,3],[1,-2]],[[1,3],[1,-1]],[[1,3],[1,0]],[[1,3],[1,1]],[[1,3],[1,2]],[[1,3],[1,3]],[[1,3],[1,4]],[[1,3],[2,-4]],[[1,3],[2,-3]],[[1,3],[2,-2]],[[1,3],[2,-1]],[[1,3],[2,0]],[[1,3],[2,1]],[[1,3],[2,2]],[[1,3],[2,3]],[[1,3],[2,4]],[[1,3],[3,-4]],[[1,3],[3,-3]],[[1,3],[3,-2]],[[1,3],[3,-1]],[[1,3],[3,0]],[[1,3],[3,1]],[[1,3],[3,2]],[[1,3],[3,3]],[[1,3],[3,4]],[[1,3],[4,-4]],[[1,3],[4,-3]],[[1,3],[4,-2]],[[1,3],[4,-1]],[[1,3],[4,0]],[[1,3],[4,1]],[[1,3],[4,2]],[[1,3],[4,3]],[[1,3],[4,4]]];

  /* ---------- Kapitel 1: die Gerade als Fahrplan ----------
     Unterschied zur Animation «Drohnenflug» auf Themenseite 4.3c: Dort ist die Gerade fest und nur t läuft. Hier ist
     auch der Richtungsvektor einstellbar (samt Nullvektor), die Schritte t = 0, 1, 2, … sind auf der Geraden markiert,
     die Schrittlänge |u| steht dabei, und jede Aufgabe nennt ein Ziel. */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var K = Achsen(fig.querySelector('svg'), FENSTER), pruefen = function(){}, bewegt = {};
    var A = [-2, 1];
    var r = regler(fig, zeichnen);
    schrittKnoepfe(r.t, 'Parameter t');
    r.t.addEventListener('input', function(){ if (!+r.a.value && !+r.b.value) bewegt.tNull = true; });      // Aufgabe 5: t ziehen, während u der Nullvektor ist
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    function zustand(){ var w = werte(r), u = [w.a, w.b]; return { t: w.t, u: u, P: vadd(A, u, w.t), tempo: norm(u), bewegt: bewegt }; }
    var sim = { zustand: zustand, zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    function zeichnen(){
      var s = zustand(), u = s.u, P = s.P, k;
      K.leeren();
      K.gerade(A, u, 'kurve');
      if (!null_(u)) for (k = -6; k <= 6; k++){ var Q = vadd(A, u, k); if (imBild(Q)) K.punkt(Q[0], Q[1], 'p-schritt'); }
      K.vektor(A, u, 'v-u');
      K.punkt(A[0], A[1], 'p-pkt', 'A', -9, 16, 'end');
      /* Schild auf der Seite, die die Gerade frei lässt: steigt sie, rechts unten (am rechten Rand links oben); fällt sie, rechts oben (links unten). */
      var steigt = u[0] * u[1] > 0, re = P[0] <= 3, unten = steigt === re && u[0] * u[1] !== 0;
      var drin = K.punkt(P[0], P[1], 'p-y', pkt(P), re ? 9 : -9, unten ? 18 : -9, re ? 'start' : 'end');
      K.entzerren();
      var genau = Number.isInteger(dot(u, u)) && Number.isInteger(Math.sqrt(dot(u, u)));
      rolle(fig, 'formel').innerHTML =
        'r = ' + spalte(A) + ' + ' + malV(sp('tx-orange', s.t < 0 ? '(' + z(s.t) + ')' : z(s.t)), u, 'tx-orange') + ' = ' + sp('tx-gruen', pktH(P)) + (drin ? '' : sp('teil', ' — ausserhalb des Bildes'))
        + '<br>' + (null_(u) ? sp('tx-rot', 'Der Nullvektor gibt keine Richtung: keine Gerade.')
                             : sp('teil', 'Schrittlänge: ') + '|u| ' + (genau ? '= ' + z(norm(u)) : '≈ ' + z2(norm(u))));
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an \\(t\\) — auch ins Negative — und verändere dann beide Komponenten des Richtungsvektors.', ok: function(s){ return s.bewegt.t && s.bewegt.a && s.bewegt.b; } },
      { text: 'Lass den Richtungsvektor \\((2 \\mid 1)\\) und fahr den Punkt nach \\((-5 \\mid -0.5)\\).', ok: function(s){ return gleich(s.u, [2, 1]) && gleich(s.P, [-5, -0.5]); },
        aufl: 'Mit \\(t = -1.5\\): eineinhalb Schritte gegen den Richtungsvektor.' },
      { text: 'Stell den Richtungsvektor so ein, dass die Gerade durch \\(B(1 \\mid -2)\\) läuft, und fahr den Punkt nach \\(B\\).', ok: function(s){ return gleich(s.P, [1, -2]) && !null_(s.u); },
        aufl: 'Von \\(A\\) nach \\(B\\) sind es \\(3\\) nach rechts und \\(3\\) nach unten. Jedes Vielfache von \\((1 \\mid -1)\\) führt hin — nur mit einem anderen \\(t\\).' },
      { text: 'Die Gerade soll parallel zur \\(y\\)-Achse laufen und der Punkt bei \\((-2 \\mid -5)\\) stehen.', ok: function(s){ return s.u[0] === 0 && gleich(s.P, [-2, -5]); },
        aufl: 'Die erste Komponente des Richtungsvektors ist \\(0\\): Die \\(x\\)-Koordinate bleibt für jedes \\(t\\) gleich.' },
      { text: 'Stell beide Komponenten des Richtungsvektors auf \\(0\\) und zieh dann an \\(t\\).', ok: function(s){ return null_(s.u) && s.bewegt.tNull; },
        aufl: 'Der Punkt bleibt in \\(A\\) stehen. Darum verlangt die Parametergleichung einen Richtungsvektor, der nicht der Nullvektor ist.' },
      { text: 'Bewegung: \\(t\\) in Sekunden, Längen in Metern. Stell einen Richtungsvektor ein, mit dem der Punkt genau \\(5\\) Meter pro Sekunde zurücklegt.', ok: function(s){ return gl(s.tempo, 5); },
        aufl: 'Zum Beispiel \\((3 \\mid 4)\\): \\(\\sqrt{3^2 + 4^2} = 5\\). Das Tempo ist der Betrag des Richtungsvektors.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Punktprobe ----------
     Unterschied zur Themenseite 4.3c: Dort gibt es die Punktprobe nur als Rechnung (Mini-Check, A3b). Hier ist P frei
     verschiebbar; zu jeder Komponente wird der Geradenpunkt mit diesem t eingeblendet — fallen beide zusammen,
     liegt P auf g. Dazu lässt sich derselben Geraden ein anderer Richtungsvektor geben. */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var K = Achsen(fig.querySelector('svg'), FENSTER), pruefen = function(){}, bewegt = {};
    var A = [-1, 4], U0 = [2, -1], FAKT = [-2, -1, 1, 2];
    var r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    function zustand(){
      var w = werte(r), k = FAKT[w.k - 1], u = vmal(U0, k), P = [w.x, w.y];
      var tx = (P[0] - A[0]) / u[0], ty = (P[1] - A[1]) / u[1];
      return { k: k, u: u, P: P, tx: tx, ty: ty, auf: gl(tx, ty), bewegt: bewegt };
    }
    var sim = { zustand: zustand, zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    function mal(k){ return (Math.abs(k) === 1 ? '' : z(Math.abs(k))) + 't'; }
    function zeichnen(){
      var s = zustand(), u = s.u, P = s.P;
      anzeige(r, 'k', spalteT(u));
      K.leeren();
      K.gerade(A, u, 'kurve');
      K.vektor(A, u, 'v-u');
      K.punkt(A[0], A[1], 'p-pkt', 'A', 9, -8);
      var Qx = vadd(A, u, s.tx), Qy = vadd(A, u, s.ty);
      if (!s.auf){
        K.strecke(P[0], P[1], Qx[0], Qx[1], 'lot'); K.strecke(P[0], P[1], Qy[0], Qy[1], 'lot');
        K.ring(Qx[0], Qx[1], 'ring-t'); K.ring(Qy[0], Qy[1], 'ring-t');
      }
      K.punkt(P[0], P[1], s.auf ? 'p-y' : 'p-rot', 'P' + pkt(P), P[0] > 3 ? -9 : 9, P[1] < -5 ? -9 : 17, P[0] > 3 ? 'end' : 'start');
      K.entzerren();
      rolle(fig, 'formel').innerHTML =
        'g: r = ' + spalte(A) + ' + ' + malV('t', u, 'tx-orange')
        + '<br>' + sp('nb', 'x: ' + z(A[0]) + (u[0] < 0 ? ' − ' : ' + ') + mal(u[0]) + ' = ' + z(P[0]) + ' gibt ' + sp('tx-orange', 't = ' + z(s.tx)) + ';') + ' '
        + sp('nb', 'y: ' + z(A[1]) + (u[1] < 0 ? ' − ' : ' + ') + mal(u[1]) + ' = ' + z(P[1]) + ' gibt ' + sp('tx-orange', 't = ' + z(s.ty)))
        + '<br>' + (s.auf ? sp('tx-gruen', 'dasselbe t: P liegt auf g') : sp('tx-rot', 'zwei verschiedene t: P liegt nicht auf g'));
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Verschieb \\(P\\) in beide Richtungen und verfolg die zwei Kreise auf der Geraden. Wann fallen sie zusammen?', ok: function(s){ return s.bewegt.x && s.bewegt.y; },
        aufl: 'Jeder Kreis zeigt den Geradenpunkt, den eine der beiden Zeilen verlangt. Sie fallen genau dann zusammen, wenn \\(P\\) auf \\(g\\) liegt.' },
      { text: 'Stell \\(P\\) so ein, dass beide Zeilen \\(t = -2\\) liefern.', ok: function(s){ return s.auf && gl(s.tx, -2); } },
      { text: '\\(P\\) hat die \\(x\\)-Koordinate \\(7\\). Stell \\(y\\) so ein, dass \\(P\\) auf \\(g\\) liegt.', ok: function(s){ return s.P[0] === 7 && s.auf; },
        aufl: 'Die erste Zeile gibt \\(t = 4\\); damit verlangt die zweite \\(y = 4 - 4 = 0\\).' },
      { text: 'Stell \\(P(1 \\mid 2)\\) ein. Was liefern die beiden Zeilen?', ok: function(s){ return gleich(s.P, [1, 2]); },
        aufl: 'Die erste Zeile gibt \\(t = 1\\), die zweite \\(t = 2\\): \\(P\\) liegt nicht auf \\(g\\). Wer nur eine Zeile prüft, merkt das nicht.' },
      { text: 'Wähl den Richtungsvektor \\((-4 \\mid 2)\\) — die Gerade bleibt dieselbe. Stell \\(P\\) so ein, dass beide Zeilen \\(t = 1.5\\) liefern.', ok: function(s){ return s.k === -2 && s.auf && gl(s.tx, 1.5); },
        aufl: '\\(P(-7 \\mid 7)\\). Mit dem Richtungsvektor \\((2 \\mid -1)\\) gehört zum selben Punkt \\(t = -3\\): Der Parameterwert hängt von der Gleichung ab, der Punkt nicht.' },
      { text: 'Mit welchem \\(t\\) erreicht man \\((3 \\mid 2)\\), wenn der Richtungsvektor \\((-2 \\mid 1)\\) ist? Stell beides ein.', ok: function(s){ return s.k === -1 && gleich(s.P, [3, 2]); },
        aufl: 'Mit \\(t = -2\\): zwei Schritte gegen den Richtungsvektor.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 3: zwei Geraden im Raum ----------
     Unterschied zur Animation «Windschiefe Geraden im Schrägbild» auf Themenseite 4.3c: Dort hebt ein Regler die
     Gerade h, die Richtungen bleiben fest. Hier lässt sich das Bild drehen, Stützpunkt und Richtungsvektor von h sind
     wählbar, und alle vier Lagen kommen vor; ein Schnittpunkt wird erst gezeigt, wenn es ihn gibt.
     Raumbild: senkrechte Parallelprojektion mit Azimut az und Höhenwinkel 20° (wie Leitprogramm Raumgeometrie). */
  var RAUM = { A: [1, 2, 0], u: [1, 1, 1], B: [[6, 1, 3], [6, 1, 4], [3, 4, 2], [5, 3, 3]], v: [[-1, 2, 0], [-2, -2, -2], [2, -4, 1], [1, 0, 1]],
               box: [7, 7, 5] };
  function Sicht(az, elw){
    var a = az * Math.PI / 180, e = elw * Math.PI / 180, ca = Math.cos(a), sa = Math.sin(a), ce = Math.cos(e), se = Math.sin(e);
    return function(P){ return [ca * P[0] + sa * P[1], -sa * se * P[0] + ca * se * P[1] + ce * P[2]]; };
  }
  /* Stück der Geraden A + t·u im Kasten [0; bx] × [0; by] × [0; bz]: [t0, t1] oder null */
  function imKasten(A, u, box){
    var t0 = -1e9, t1 = 1e9;
    for (var i = 0; i < 3; i++){
      if (u[i] === 0){ if (A[i] < -1e-9 || A[i] > box[i] + 1e-9) return null; continue; }
      var a = (0 - A[i]) / u[i], b = (box[i] - A[i]) / u[i];
      t0 = Math.max(t0, Math.min(a, b)); t1 = Math.min(t1, Math.max(a, b));
    }
    return t1 > t0 ? [t0, t1] : null;
  }
  /* Nächste Punkte zweier windschiefer Geraden (nur für die gestrichelte Lücke im Bild) */
  function naechste(A, u, B, v){
    var w = vsub(A, B), a = dot(u, u), b = dot(u, v), c = dot(v, v), d = dot(u, w), e = dot(v, w), D = a * c - b * b;
    var t = (b * e - c * d) / D, s = (a * e - b * d) / D;
    return [vadd(A, u, t), vadd(B, v, s)];
  }
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var svg = fig.querySelector('svg'), pruefen = function(){}, bewegt = {};
    ziehbar(svg, fig.querySelector('[data-p="az"]'));
    var W = 340, H = 300, MITTE = [3.5, 3.5, 2.1], MASS = 31;
    var r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    function zustand(){
      var w = werte(r), B = RAUM.B[w.b - 1], v = RAUM.v[w.v - 1], L = lage(RAUM.A, RAUM.u, B, v);
      return { az: w.az, b: w.b - 1, v: w.v - 1, B: B, vv: v, lage: L.art, L: L, bewegt: bewegt };
    }
    var sim = { zustand: zustand, zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    function zeichnen(){
      var s = zustand(), S = Sicht(s.az, 20), m = S(MITTE);
      function p(P){ var q = S(P); return [W / 2 + (q[0] - m[0]) * MASS, H / 2 + 8 - (q[1] - m[1]) * MASS]; }
      function linie(P, Q, cls){ var a = p(P), b = p(Q); return el(svg, 'line', { x1: a[0].toFixed(1), y1: a[1].toFixed(1), x2: b[0].toFixed(1), y2: b[1].toFixed(1), 'class': cls }); }
      function text(P, t, cls, dx, dy, anker, pt){ var a = p(P), e = el(svg, 'text', { x: a[0] + (dx || 0), y: a[1] + (dy || 0), 'text-anchor': anker || 'middle', 'class': 'p-text ' + cls }, t); if (pt) e.dataset.pt = a[0] + ' ' + a[1]; }
      function punkt(P, cls){ var a = p(P); el(svg, 'circle', { cx: a[0].toFixed(1), cy: a[1].toFixed(1), r: 4.2, 'class': cls }); }
      function pfeil(P, u, cls){
        var a = p(P), b = p(vadd(P, u)), l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < 1) return;
        var ex = (b[0] - a[0]) / l, ey = (b[1] - a[1]) / l, k = Math.min(9, l * 0.45);
        el(svg, 'line', { x1: a[0], y1: a[1], x2: b[0] - ex * k * 0.8, y2: b[1] - ey * k * 0.8, 'class': 'vek ' + cls });
        el(svg, 'polygon', { points: b[0] + ',' + b[1] + ' ' + (b[0] - ex * k - ey * k * 0.45) + ',' + (b[1] - ey * k + ex * k * 0.45) + ' ' + (b[0] - ex * k + ey * k * 0.45) + ',' + (b[1] - ey * k - ex * k * 0.45), 'class': 'vekspitze ' + cls });
      }
      function gerade(A, u, cls, name, unten){
        var I = imKasten(A, u, RAUM.box); if (!I) return;
        var P = vadd(A, u, I[0]), Q = vadd(A, u, I[1]);
        linie([P[0], P[1], 0], [Q[0], Q[1], 0], 'schatten');            // Grundriss auf dem Boden
        linie(P, Q, cls);
        var oben = Q[2] >= P[2] ? Q : P;
        if (unten) oben = oben === Q ? P : Q;              // identische Geraden: g am oberen, h am unteren Ende angeschrieben
        text(oben, name, cls === 'kurve' ? 'p-f' : 'p-pkt', 9, unten ? 14 : -5, 'start');
      }
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
      var bx = RAUM.box, i;
      for (i = 0; i <= bx[0]; i++) linie([i, 0, 0], [i, bx[1], 0], 'gitter');
      for (i = 0; i <= bx[1]; i++) linie([0, i, 0], [bx[0], i, 0], 'gitter');
      linie([0, 0, 0], [bx[0] + 0.7, 0, 0], 'achse'); text([bx[0] + 0.7, 0, 0], 'x', 'achsname3', 8, 4);
      linie([0, 0, 0], [0, bx[1] + 0.7, 0], 'achse'); text([0, bx[1] + 0.7, 0], 'y', 'achsname3', 8, 0);
      linie([0, 0, 0], [0, 0, bx[2] + 0.5], 'achse'); text([0, 0, bx[2] + 0.5], 'z', 'achsname3', 0, -6);
      gerade(RAUM.A, RAUM.u, 'kurve', 'g');
      gerade(s.B, s.vv, 'kurve g2' + (s.lage === 'identisch' ? ' deckt' : ''), 'h', s.lage === 'identisch');
      pfeil(RAUM.A, RAUM.u, 'v-u'); pfeil(s.B, s.vv, 'v-u');
      punkt(RAUM.A, 'p-f'); punkt(s.B, 'p-pkt');
      var zeile;
      if (s.lage === 'schneidend'){ punkt(s.L.S, 'p-y'); text(s.L.S, 'S' + pkt(s.L.S), 'p-y', 9, 15, 'start', true);
        zeile = sp('tx-gruen', 'schneidend: ' + sp('nb', 'Schnittpunkt S' + pkt(s.L.S))); }
      else if (s.lage === 'windschief'){ var N = naechste(RAUM.A, RAUM.u, s.B, s.vv);
        var drin = N[0].concat(N[1]).every(function(x, i){ return x >= -0.01 && x <= RAUM.box[i % 3] + 0.01; });
        if (drin) linie(N[0], N[1], 'luecke');      // nur, wenn die Lücke im gezeichneten Kasten liegt
        zeile = sp('tx-rot', 'windschief: nicht parallel und kein gemeinsamer Punkt') + (drin ? '' : sp('teil', ' (die kürzeste Verbindung liegt ausserhalb des Bildes)')); }
      else if (s.lage === 'parallel') zeile = 'echt parallel: Richtungen kollinear, kein gemeinsamer Punkt';
      else zeile = 'identisch: Richtungen kollinear, der Stützpunkt von h liegt auf g';
      entzerren(svg, W, H);
      anzeige(r, 'b', spalteT(s.B)); anzeige(r, 'v', spalteT(s.vv)); anzeige(r, 'az', z(s.az) + '°');
      rolle(fig, 'formel').innerHTML =
        sp('tx-blau', 'g: r = ' + spalte(RAUM.A) + ' + ') + sp('nb', sp('tx-blau', 't · ') + spalte(RAUM.u, 'tx-orange'))
        + '<br>h: r = ' + spalte(s.B) + ' + ' + malV('s', s.vv, 'tx-orange') + '<br>' + zeile;
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Dreh die Ansicht (im Bild ziehen oder am Regler) und wähl für \\(h\\) verschiedene Stützpunkte und Richtungsvektoren. Die dünnen grauen Linien sind die Schatten der Geraden auf dem Boden.', ok: function(s){ return s.bewegt.az && s.bewegt.b && s.bewegt.v; } },
      { text: 'Stell \\(h\\) so ein, dass \\(g\\) und \\(h\\) <b>echt parallel</b> sind.', ok: function(s){ return s.lage === 'parallel'; },
        aufl: 'Der Richtungsvektor \\((-2 \\mid -2 \\mid -2)\\) ist das \\((-2)\\)-Fache von \\((1 \\mid 1 \\mid 1)\\), und der Stützpunkt von \\(h\\) liegt nicht auf \\(g\\).' },
      { text: 'Stell \\(h\\) so ein, dass beide Gleichungen <b>dieselbe</b> Gerade beschreiben.', ok: function(s){ return s.lage === 'identisch'; },
        aufl: 'Kollineare Richtungsvektoren, und \\((3 \\mid 4 \\mid 2)\\) liegt auf \\(g\\): Alle drei Zeilen geben \\(t = 2\\).' },
      { text: 'Stützpunkt \\((6 \\mid 1 \\mid 3)\\): Wähl den Richtungsvektor, mit dem \\(h\\) die Gerade \\(g\\) schneidet.', ok: function(s){ return s.b === 0 && s.lage === 'schneidend'; },
        aufl: 'Mit \\((-1 \\mid 2 \\mid 0)\\): Gleichsetzen gibt \\(t = 3\\) und \\(s = 2\\), und alle drei Zeilen stimmen.' },
      { text: 'Richtungsvektor \\((2 \\mid -4 \\mid 1)\\): Mit welchem Stützpunkt schneidet \\(h\\) die Gerade \\(g\\) in einem Punkt, der <b>nicht</b> der Stützpunkt von \\(h\\) ist?', ok: function(s){ return s.v === 2 && s.lage === 'schneidend' && !gleich(s.L.S, s.B); },
        aufl: 'Mit \\((6 \\mid 1 \\mid 4)\\): \\(t = 3\\) und \\(s = -1\\). Die Geraden erreichen den Schnittpunkt mit verschiedenen Parameterwerten.' },
      { text: 'Stell mit dem Richtungsvektor \\((-1 \\mid 2 \\mid 0)\\) eine <b>windschiefe</b> Lage ein und dreh die Ansicht einmal ganz nach links und ganz nach rechts.', ok: function(s){ return s.v === 0 && s.lage === 'windschief' && s.bewegt.azMin && s.bewegt.azMax; },
        aufl: 'Die Schatten kreuzen sich immer an derselben Stelle: Die ersten beiden Zeilen geben \\(t = 3\\) und \\(s = 2\\). Die dritte Zeile verlangt aber \\(3 = 4\\) — \\(h\\) läuft eine Einheit über \\(g\\) hinweg. Die rote Strecke zeigt die kürzeste Verbindung der beiden Geraden.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4: Schnittwinkel ----------
     Unterschied zur Themenseite 4.3c: Sie hat zum Schnittwinkel keine Animation. Hier stehen der Winkel zwischen den
     Richtungsvektoren (orange, 0° bis 180°) und der Schnittwinkel der Geraden (grün, 0° bis 90°) nebeneinander. */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var F4 = { w: 300, h: 300, x0: -5.5, x1: 5.5, y0: -5.5, y1: 5.5, xm: [-5, 5], ym: [-5, 5] };
    var K = Achsen(fig.querySelector('svg'), F4), pruefen = function(){}, bewegt = {};
    var U = [1, 3], O = [0, 0];
    var r = regler(fig, zeichnen);
    bewegtMerker(r, bewegt, function(){ pruefen(); });
    function zustand(){
      var w = werte(r), v = [w.a, w.b], nul = null_(v), s = dot(U, v);
      var wv = nul ? NaN : Math.acos(Math.max(-1, Math.min(1, s / (norm(U) * norm(v))))) * 180 / Math.PI;
      return { v: v, nul: nul, sp: s, wv: wv, phi: nul ? NaN : Math.min(wv, 180 - wv), bewegt: bewegt };
    }
    var sim = { zustand: zustand, zeichnen: zeichnen, aufraeumen: function(){ leeren(bewegt); } };
    function grad(w, genau){ return (genau ? '= ' + z(w) : '≈ ' + z2(w)) + '°'; }
    function zeichnen(){
      var s = zustand(), v = s.v;
      K.leeren();
      K.gerade(O, U, 'kurve');
      K.text(1.75, 4.75, 'g', 'p-f', 'start');
      var zeile;
      if (s.nul) zeile = sp('tx-rot', 'Der Nullvektor gibt keine Richtung: keine Gerade h.');
      else {
        K.gerade(O, v, 'kurve g2');
        var wu = Math.atan2(U[1], U[0]) * 180 / Math.PI, w2 = Math.atan2(v[1], v[0]) * 180 / Math.PI, d = w2 - wu;
        while (d > 180) d -= 360; while (d < -180) d += 360;
        K.bogen(O, wu, wu + d, 30, 'bogen-v');
        // Schnittwinkel: zwischen g und derjenigen Hälfte von h, die den kleineren Winkel einschliesst
        var d2 = Math.abs(d) > 90 ? d - 180 * Math.sign(d) : d;
        if (!kollinear(U, v)) K.bogen(O, wu, wu + d2, 46, 'bogen-phi');
        var genau = s.sp === 0 || kollinear(U, v) || gl(Math.abs(s.sp) / (norm(U) * norm(v)), Math.SQRT1_2);
        zeile = sp('tx-orange', 'Winkel zwischen den Vektoren ' + sp('nb', grad(s.wv, genau))) + '; '
              + sp('tx-gruen', 'Schnittwinkel der Geraden ' + sp('nb', grad(s.phi, genau)) + (kollinear(U, v) ? ' (h fällt mit g zusammen)' : ''));
        var hl = norm(v), hp = [v[0] / hl * 4.9, v[1] / hl * 4.9];
        if (Math.abs(hp[0]) > 4.6 || Math.abs(hp[1]) > 4.6){ var q = 4.6 / Math.max(Math.abs(hp[0]), Math.abs(hp[1])); hp = [hp[0] * q, hp[1] * q]; }
        K.text(-hp[0], -hp[1], 'h', 'p-pkt', 'middle', 10, -4);
      }
      K.vektor(O, U, 'v-u'); if (!s.nul) K.vektor(O, v, 'v-u');
      K.entzerren();
      rolle(fig, 'formel').innerHTML =
        'u = ' + spalte(U, 'tx-orange') + ', v = ' + spalte(v, 'tx-orange') + ': ' + sp('nb', 'u · v = ' + z(s.sp)) + '<br>' + zeile;
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Verändere beide Komponenten von \\(\\vec{v}\\) und vergleich den orangen Bogen (Winkel zwischen den Vektoren) mit dem grünen (Schnittwinkel der Geraden).', ok: function(s){ return s.bewegt.a && s.bewegt.b; } },
      { text: 'Stell \\(\\vec{v}\\) so ein, dass \\(h\\) senkrecht auf \\(g\\) steht.', ok: function(s){ return !s.nul && s.sp === 0; },
        aufl: 'Zum Beispiel \\((3 \\mid -1)\\): \\(1 \\cdot 3 + 3 \\cdot (-1) = 0\\). Das Skalarprodukt der Richtungsvektoren ist null.' },
      { text: 'Der Schnittwinkel soll \\(45°\\) sein — mit einem Vektor \\(\\vec{v}\\), der mit \\(\\vec{u}\\) einen <b>spitzen</b> Winkel bildet.', ok: function(s){ return !s.nul && s.sp > 0 && gl(s.phi, 45); },
        aufl: 'Zum Beispiel \\((2 \\mid 1)\\) oder \\((-1 \\mid 2)\\). Beim Start mit \\((1 \\mid -2)\\) war der Schnittwinkel auch \\(45°\\), der Winkel zwischen den Vektoren aber \\(135°\\).' },
      { text: 'Stell \\(\\vec{v} = (-1 \\mid 2)\\) ein, den Gegenvektor zum Start. Was ändert sich, was bleibt?', ok: function(s){ return gleich(s.v, [-1, 2]); },
        aufl: 'Der Winkel zwischen den Vektoren springt von \\(135°\\) auf \\(45°\\); der Schnittwinkel bleibt \\(45°\\). \\(\\vec{v}\\) und \\(-\\vec{v}\\) beschreiben dieselbe Gerade.' },
      { text: 'Stell einen Schnittwinkel zwischen \\(80°\\) und \\(90°\\) ein, der nicht genau \\(90°\\) ist.', ok: function(s){ return !s.nul && s.phi > 80 && s.phi < 90 - 1e-9; },
        aufl: 'Das Skalarprodukt ist dann nahe bei null, aber nicht null — zum Beispiel \\(1\\) oder \\(-1\\).' },
      { text: 'Gib \\(h\\) dieselbe Richtung wie \\(g\\). Was zeigt die Anzeige?', ok: function(s){ return !s.nul && kollinear(U, s.v); },
        aufl: 'Schnittwinkel \\(0°\\): Die Richtungsvektoren sind kollinear. Weil hier beide Geraden durch den Ursprung gehen, fallen sie zusammen; mit einem anderen Stützpunkt wären sie echt parallel. Der Winkel zwischen den Vektoren ist \\(0°\\) oder \\(180°\\), je nachdem, ob \\(\\vec{v}\\) gleich oder entgegengesetzt zeigt.' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 5: Lotfusspunkt ----------
     Unterschied zur Animation «Lot vom Punkt auf die Gerade» auf Themenseite 4.3c: Dort gibt es eine Gerade und die
     Anzeige des Abstands. Hier stehen drei Fälle zur Wahl, das Skalarprodukt PF · u wird mit Vorzeichen angezeigt,
     und der rechte Winkel erscheint erst, wenn es null ist. */
  /* Die Schritte sind Achtel: Simulation 5 zeigt t, F und PF · u mit drei Stellen — exakt, darum mit «=» (Durchsicht 27.12.2026, Seite M1). */
  function z3(n){ var r = runde(n, 3); return (r < 0 ? '−' : '') + String(Math.abs(r)); }
  var LOT = [
    { name: 'A', A: [4, 4], u: [4, 3], P: [-3, 5], t0: -2.5, dt: 0.125 },
    { name: 'B', A: [-5, -2], u: [2, 1], P: [1, 6], t0: 0, dt: 0.25 },
    { name: 'C', A: [-4, 3], u: [4, -2], P: [3, 2], t0: -0.5, dt: 0.125 }
  ];
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var K = Achsen(fig.querySelector('svg'), FENSTER), pruefen = function(){}, besucht = {};
    var r = regler(fig, zeichnen);
    schrittKnoepfe(r.i, 'Parameter t');
    r.i.addEventListener('input', function(){ var w = +r.i.value; if (w === +r.i.min) besucht.links = true; if (w === +r.i.max) besucht.rechts = true; pruefen(); });
    function zustand(){
      var w = werte(r), L = LOT[w.k - 1], t = L.t0 + L.dt * w.i, F = vadd(L.A, L.u, t), PF = vsub(F, L.P);
      return { k: w.k, L: L, t: t, F: F, PF: PF, sp: dot(PF, L.u), d: norm(PF), besucht: besucht };
    }
    var sim = { zustand: zustand, zeichnen: zeichnen, aufraeumen: function(){ leeren(besucht); } };
    function zeichnen(){
      var s = zustand(), L = s.L, F = s.F, P = L.P;
      anzeige(r, 'k', L.name); anzeige(r, 'i', z3(s.t));
      K.leeren();
      K.gerade(L.A, L.u, 'kurve');
      K.vektor(L.A, L.u, 'v-u');
      K.punkt(L.A[0], L.A[1], 'p-f', 'A', 8, 15);
      K.strecke(P[0], P[1], F[0], F[1], gl(s.sp, 0) ? 'lotgut' : 'lotweg');
      if (gl(s.sp, 0)) K.rechts(F, L.u, 'rw')(vsub(P, F));
      K.punkt(P[0], P[1], 'p-pkt', 'P' + pkt(P), P[0] > 3 ? -9 : 9, -9, P[0] > 3 ? 'end' : 'start');
      K.punkt(F[0], F[1], 'p-y', 'F', 6, 17);
      K.entzerren();
      var d2 = runde(s.d, 2), genau = gl(d2 * d2, dot(s.PF, s.PF));      // nur was mit zwei Stellen exakt ist, steht hinter «=»
      rolle(fig, 'formel').innerHTML =
        sp('teil', 'Fall ' + L.name + ': ') + 'g: r = ' + spalte(L.A) + ' + ' + malV('t', L.u, 'tx-orange') + ', ' + sp('nb', 'P' + pkt(P))
        + '<br>' + sp('nb', 't = ' + sp('tx-orange', z3(s.t)) + ':') + ' ' + sp('nb', 'F' + sp('tx-gruen', '(' + F.map(z3).join('\u00a0|\u00a0') + ')') + ',') + ' ' + sp('nb', 'PF · u = ' + sp(gl(s.sp, 0) ? 'tx-gruen' : 'tx-rot', z3(s.sp)) + ',') + ' '
        + sp('nb', '|PF| ' + (genau ? '= ' + z(s.d) : '≈ ' + z2(s.d)));
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde Fall A: Zieh \\(t\\) einmal ganz nach links und einmal ganz nach rechts. Verfolg den Abstand \\(|\\overrightarrow{PF}|\\) und das Vorzeichen des Skalarprodukts.', ok: function(s){ return s.besucht.links && s.besucht.rechts; } },
      { text: 'Fall A: Stell \\(t\\) so ein, dass das Skalarprodukt \\(\\overrightarrow{PF} \\cdot \\vec{u}\\) null ist.', ok: function(s){ return s.k === 1 && gl(s.sp, 0); },
        aufl: 'Bei \\(t = -1\\) steht \\(\\overrightarrow{PF}\\) senkrecht auf \\(g\\): \\(F(0 \\mid 1)\\) ist der Lotfusspunkt, der Abstand ist \\(5\\). Kleiner wird er nirgends.' },
      { text: 'Fall B: Stell den Lotfusspunkt ein.', ok: function(s){ return s.k === 2 && gl(s.sp, 0); },
        aufl: '\\(t = 4\\), \\(F(3 \\mid 2)\\), Abstand \\(\\sqrt{20} \\approx 4.47\\).' },
      { text: 'Fall B: Stell ein \\(t\\) ein, bei dem \\(|\\overrightarrow{PF}|\\) genau \\(5\\) ist.', ok: function(s){ return s.k === 2 && gl(s.d, 5); },
        aufl: 'Es gibt zwei solche Punkte, bei \\(t = 3\\) und bei \\(t = 5\\) — gleich weit vom Lotfusspunkt bei \\(t = 4\\) entfernt. Mit \\(P\\) und dem Lotfusspunkt bildet jeder ein rechtwinkliges Dreieck.' },
      { text: 'Fall C: Stell den Lotfusspunkt ein.', ok: function(s){ return s.k === 3 && gl(s.sp, 0); },
        aufl: '\\(t = 1.5\\), \\(F(2 \\mid 0)\\), Abstand \\(\\sqrt{5} \\approx 2.24\\). Der Parameter muss keine ganze Zahl sein.' },
      { text: 'Fall C: Das Skalarprodukt soll <b>positiv</b> sein und \\(|\\overrightarrow{PF}|\\) kleiner als \\(3\\).', ok: function(s){ return s.k === 3 && s.sp > 1e-9 && s.d < 3; },
        aufl: 'Ein positives Skalarprodukt heisst: \\(F\\) ist am Lotfusspunkt schon vorbei, in Richtung von \\(\\vec{u}\\).' }
    ], sim);
    zeichnen();
  })();

  /* ---------- Übungen mit Rückmeldung ---------- */
  var STATISTIK = { widerspruch: 0 };      // Würfe, deren Lage die Gegenrechnung nicht bestätigt — muss 0 bleiben (pruef-sperre.mjs)
  window.__lpStatistik = STATISTIK;
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function bereich(a, b, ohne){ var r = []; for (var i = a; i <= b; i++) if (!ohne || ohne.indexOf(i) < 0) r.push(i); return r; }
    function vek(n, a, b){ var v; do { v = []; for (var i = 0; i < n; i++) v.push(zufall(bereich(a, b))); } while (null_(v)); return v; }
    function vekOhneNull(n, a, b){ var v = []; for (var i = 0; i < n; i++) v.push(zufall(bereich(a, b, [0]))); return v; }
    function klein(v, m){ return v.every(function(x){ return Math.abs(x) <= m; }); }
    /* Zahlen in LaTeX: Dezimalpunkt, Minus als «-» (MathJax setzt das richtige Zeichen). */
    function tz(n){ return isFinite(n) ? String(runde(n, 4)) : String(n); }
    /* Quotient zweier ganzer Zahlen: als Dezimalzahl, wenn sie abbricht, sonst als gekürzter Bruch — nie gerundet hinter «=». */
    function qz(a, b){
      var g = ggt(a, b) || 1, zl = a / g, nn = b / g; if (nn < 0){ zl = -zl; nn = -nn; }
      var r = nn; while (r % 2 === 0) r /= 2; while (r % 5 === 0) r /= 5;
      return r === 1 ? tz(zl / nn) : (zl < 0 ? '-' : '') + '\\tfrac{' + Math.abs(zl) + '}{' + nn + '}';
    }
    function kl(n){ return n < 0 ? '(' + tz(n) + ')' : tz(n); }
    function sv(v){ return v.length === 2 ? '\\binom{' + tz(v[0]) + '}{' + tz(v[1]) + '}' : '\\begin{pmatrix} ' + v.map(tz).join(' \\\\ ') + ' \\end{pmatrix}'; }
    function pt(v){ return '(' + v.map(tz).join(' \\mid ') + ')'; }
    function ger(name, A, u, par){ return name + '\\colon\\ \\vec{r} = ' + sv(A) + ' + ' + par + sv(u); }
    /* Zwei Geradengleichungen: nebeneinander, wo Platz ist, sonst untereinander (.ue-paar) — eine einzige Formel würde bei 360 px auf
       die halbe Schriftgrösse schrumpfen. */
    function paar(a, b){ return '<span class="ue-paar"><span>\\(\\displaystyle ' + a + '\\)</span><span>\\(\\displaystyle ' + b + '\\)</span></span>'; }
    function zeile(a, u, par){            // a + u·t als Term, z. B. «3 - 2t»
      if (u === 0) return tz(a);
      var k = (Math.abs(u) === 1 ? '' : tz(Math.abs(u))) + par;
      return a === 0 ? (u < 0 ? '-' : '') + k : tz(a) + (u < 0 ? ' - ' : ' + ') + k;
    }
    function lesen(s){
      var komma = /\d,\d/.test(s);
      s = String(s).trim().replace(/\u2212/g, '-').replace(',', '.').replace(/\s+/g, '').replace(/°$/, '').replace(/^\+(?=[\d.])/, '').replace(/^(-?\d+)\.$/, '$1');      // «3.» gilt als 3
      if (!s) return { wert: NaN, leer: true };
      var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(\d+(?:\.\d+)?|\.\d+)$/);
      var w = m ? parseFloat(m[1]) / parseFloat(m[2]) : (/^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN);
      if (!isFinite(w)) w = NaN;     // «1/0» ist keine Zahl, sondern ein Eingabefehler
      return { wert: w, komma: komma };
    }
    var KO = ['x', 'y', 'z'], ZL = ['erste', 'zweite', 'dritte'];
    function felder(vor, n, name){ return '<span class="nb">' + (name || '') + '( ' + KO.slice(0, n).map(function(k){ return '{' + vor + k + '}'; }).join(' | ') + ' )</span>'; }
    function lies(e, vor, n){ return KO.slice(0, n).map(function(k){ return e[vor + k]; }); }
    function alsEingabe(vor, v){ var o = {}; v.forEach(function(x, i){ o[vor + KO[i]] = String(runde(x, 4)); }); return o; }
    /* Gültig, aber nicht das Gefragte: grauer Hinweis, zählt nicht als Fehlversuch. */
    function grau(t){ var s = new String(t); s.grau = true; return s; }
    function misch(o, p){ var r = {}; for (var k in o) r[k] = o[k]; for (k in p) r[k] = p[k]; return r; }

    /* Sperrliste: jede Gerade und jedes Vektorpaar, die das Leitprogramm an fester Stelle verwendet (Clips,
       Simulationen, Festhalten, Aufgaben, Vortest, Gesamttest, Bewertungspaket), dazu die der Themenseite 4.3c und
       die Geraden der anderen Leitprogramme. Die Liste wird nicht von Hand geführt: sperre.py (im selben Ordner)
       liest die Quellen und bildet die Schlüssel; seite.py setzt sie hier ein. pruef-sperre.mjs würfelt je Typ
       20 000-mal dagegen und gegen eine zweite, von Hand geschriebene Aufstellung.
       EINE Normalform — sperre.py bildet dieselben Zeichenketten:
         G:d|m     Gerade: d = gekürzter Richtungsvektor (erste Komponente ≠ 0 positiv), m = A × d (Moment; in der
                   Ebene mit z = 0 gerechnet). Jede Gleichung derselben Geraden gibt denselben Schlüssel.
         W:d1|d2   Paar zweier Richtungen (gekürzt wie oben, sortiert) — Winkelaufgaben
         K:…       Vektorpaar mit Parameter k (Aufgaben «für welches k senkrecht») */
    var FEST = [/*FEST*/];
    var FESTSATZ = {}; FEST.forEach(function(k){ FESTSATZ[k] = true; });
    function gesperrt(A){ return (A.schluessel || []).some(function(k){ return FESTSATZ[k]; }); }
    function prim(u){
      var d = d3(u), g = ggt(ggt(d[0], d[1]), d[2]) || 1; d = d.map(function(x){ return x / g; });
      var e = d[0] !== 0 ? d[0] : d[1] !== 0 ? d[1] : d[2];
      if (e < 0) d = d.map(function(x){ return -x; });
      return d.map(function(x){ return x === 0 ? 0 : x; });
    }
    function gkey(A, u){ var d = prim(u), m = kreuz(d3(A), d).map(function(x){ return x === 0 ? 0 : x; }); return 'G:' + d.join(',') + '|' + m.join(','); }
    function wkey(u, v){ return 'W:' + [prim(u).join(','), prim(v).join(',')].sort().join('|'); }
    window.__lpKeys = { gkey: gkey, wkey: wkey };

    /* Bausteine für Geradenpaare */
    function nichtKollinear(n, u, a, b){ var v; do { v = vek(n, a, b); } while (kollinear(u, v)); return v; }
    function schnittpaar(n, m){
      for (;;){
        var A = vek(n, -m, m), u = vek(n, -3, 3), v = nichtKollinear(n, u, -3, 3);
        var t = zufall([-2, -1, 1, 2, 3]), s = zufall([-3, -2, -1, 1, 2, 3]);
        if (t === s) continue;
        var S = vadd(A, u, t), B = vadd(S, v, -s);
        if (!klein(S, 9) || !klein(B, 9) || null_(B) || null_(A)) continue;
        // Derselbe Buchstabe für beide Parameter darf nicht zufällig zum richtigen Punkt führen:
        // A + q·u = B + q·v hätte dann eine Lösung q mit demselben Punkt S (nur bei t = s möglich) — ausgeschlossen durch t ≠ s.
        return { A: A, u: u, B: B, v: v, t: t, s: s, S: S };
      }
    }
    var LAGEN = ['identisch', 'echt parallel', 'schneidend', 'windschief'];

    var TYPEN = {
      /* ── Kapitel 1 ───────────────────────────────────────────── */
      'punkt-bei-t': { felder: ['px', 'py', 'pz'], muster: '',
        eingabe: function(A){ return alsEingabe('p', A.P); },
        neu: function(){
          for (;;){
            var n = zufall([2, 2, 3]), a = vek(n, -5, 5), u = vek(n, -4, 4), t = zufall([-3, -2, -1, 2, 3, 4]);
            var P = vadd(a, u, t), f = [[vmal(u, t), 'Stützpunkt'], [vadd(u, a, t), 'vertauscht'], [vadd(a, u, -t), 'Vorzeichen']];
            if (!klein(P, 19) || null_(a)) continue;
            if (f.some(function(e){ return gleich(e[0], P); }) || gleich(f[0][0], f[1][0]) || gleich(f[0][0], f[2][0]) || gleich(f[1][0], f[2][0])) continue;
            return { n: n, a: a, u: u, t: t, P: P, f: f, schluessel: [gkey(a, u)], muster: 'Punkt ' + felder('p', n),
              text: 'Welcher Punkt von \\(' + ger('g', a, u, 't') + '\\) gehört zum Parameterwert \\(t = ' + tz(t) + '\\)?' };
          } },
        fehler: function(A){ var g = A.P.slice(); g[0] += 1; while (A.f.some(function(e){ return gleich(e[0], g); })) g[0] += 1;
          return A.f.map(function(e){ return [alsEingabe('p', e[0]), e[1]]; }).concat([[alsEingabe('p', g), 'einzeln']]); },
        pruefen: function(A, e){
          var p = lies(e, 'p', A.n);
          if (gleich(p, A.P)) return null;
          if (gleich(p, A.f[0][0])) return 'Das ist nur \\(t\\)-mal der Richtungsvektor. Der Weg beginnt aber nicht im Ursprung, sondern beim Stützpunkt.';
          if (gleich(p, A.f[1][0])) return 'Du hast die Rollen vertauscht: Mit \\(t\\) multipliziert wird der Richtungsvektor, nicht der Stützvektor.';
          if (gleich(p, A.f[2][0])) return 'Achte auf das Vorzeichen von \\(t\\): ' + (A.t < 0 ? 'Ein negatives \\(t\\) läuft gegen den Richtungsvektor.' : 'Ein positives \\(t\\) läuft in Richtung des Richtungsvektors.');
          return 'Rechne jede Komponente einzeln: Koordinate des Stützpunkts plus \\(t\\) mal Komponente des Richtungsvektors.'; },
        loesung: function(A){ return sv(A.a) + ' + ' + kl(A.t) + ' \\cdot ' + sv(A.u) + ' = ' + sv(A.P) + ' \\qquad \\Rightarrow P' + pt(A.P); } },

      'gerade-aus-punkten': { felder: ['ux', 'uy', 'uz'], muster: '',
        eingabe: function(A){ return alsEingabe('u', A.u); },
        neu: function(){
          for (;;){
            var n = zufall([2, 3, 3]), a = vek(n, -6, 6), b = vek(n, -6, 6), u = vsub(b, a), sum = vadd(a, b);
            if (null_(u) || kollinear(sum, u) || kollinear(b, u) || kollinear(a, u)) continue;
            if (u.filter(function(x){ return x === 0; }).length > 1) continue;
            return { n: n, a: a, b: b, u: u, sum: sum, schluessel: [gkey(a, u)], muster: '\\(\\overrightarrow{AB}\\) = ' + felder('u', n),
              text: 'Die Gerade \\(g\\) geht durch \\(A' + pt(a) + '\\) und \\(B' + pt(b) + '\\). Gib den Richtungsvektor \\(\\overrightarrow{AB}\\) an.' };
          } },
        fehler: function(A){ var g, k = 0; do { k++; g = A.u.slice(); g[0] += k; g[1] += k % 2; } while (kollinear(g, A.u) || gleich(g, A.sum) || gleich(g, A.b));
          return [[alsEingabe('u', vmal(A.u, -1)), 'Spitze minus Anfang'], [alsEingabe('u', A.sum), 'Differenz'], [alsEingabe('u', A.b), 'Ortsvektor'], [alsEingabe('u', g), 'Komponente']]; },
        pruefen: function(A, e){
          var p = lies(e, 'u', A.n);
          if (gleich(p, A.u)) return null;
          if (!null_(p) && kollinear(p.map(function(x){ return Math.round(x * 1000); }), A.u) && p.every(function(x){ return gl(x * 1000, Math.round(x * 1000)); }))
            return grau('Auch das ist ein Richtungsvektor der Geraden durch \\(A\\) und \\(B\\) — jedes Vielfache passt. Gefragt ist hier aber genau \\(\\overrightarrow{AB}\\): Spitze minus Anfang, also \\(B\\) minus \\(A\\).');
          if (gleich(p, A.sum)) return 'Du hast die Koordinaten addiert. Der Verbindungsvektor ist eine Differenz: \\(B\\) minus \\(A\\).';
          if (gleich(p, A.b)) return 'Das ist der Ortsvektor von \\(B\\) — er zeigt vom Ursprung nach \\(B\\), nicht von \\(A\\) nach \\(B\\).';
          return 'Rechne Komponente für Komponente: Koordinate von \\(B\\) minus Koordinate von \\(A\\).'; },
        loesung: function(A){ return '\\overrightarrow{AB} = ' + sv(A.b) + ' - ' + sv(A.a) + ' = ' + sv(A.u) + ' \\qquad \\Rightarrow ' + ger('g', A.a, A.u, 't'); } },

      'tempo': { felder: ['px', 'py', 'pz', 'w'], muster: '',
        eingabe: function(A){ return misch(alsEingabe('p', A.P), { w: String(A.w) }); },
        neu: function(){
          for (;;){
            var n = zufall([2, 3]), basis = n === 2 ? zufall([[3, 4], [4, 3], [6, 8], [8, 6], [5, 12], [12, 5]]) : zufall([[1, 2, 2], [2, 1, 2], [2, 2, 1], [2, 3, 6], [3, 6, 2], [6, 2, 3], [4, 4, 7], [1, 4, 8], [4, 8, 1]]);
            var v = basis.map(function(x){ return x * zufall([1, 1, -1]); }), a = vek(n, -9, 9).map(function(x){ return x * (n === 2 ? 5 : 2); });
            var T = zufall([2, 3, 4, 5, 6]), w = norm(basis), P = vadd(a, v, T), su = v.reduce(function(s, x){ return s + x; }, 0), sb = basis.reduce(function(s, x){ return s + x; }, 0);
            if (gl(su, w) || null_(a)) continue;
            var ding = zufall(n === 2 ? [['Ein Schiff', 'es'], ['Ein Roboter', 'er'], ['Ein Velo', 'es']] : [['Eine Drohne', 'sie'], ['Ein Ballon', 'er'], ['Ein Vogel', 'er']]);
            return { n: n, a: a, v: v, T: T, w: w, P: P, su: su, sb: sb, schluessel: [gkey(a, v)], muster: 'Ort ' + felder('p', n) + ';   <span class="nb">Tempo {w} m/s</span>',
              text: ding[0] + ' bewegt sich geradlinig: \\(\\vec{r}(t) = ' + sv(a) + ' + t' + sv(v) + '\\) (Längen in m, \\(t\\) in s). Wo ist ' + ding[1] + ' nach \\(' + T + '\\) Sekunden, und wie schnell ist ' + ding[1] + '?' };
          } },
        fehler: function(A){ var f = [[misch(alsEingabe('p', A.P), { w: String(A.sb) }), 'Betrag'], [misch(alsEingabe('p', A.P), { w: String(A.w * A.T) }), 'pro Sekunde']];
          var g = A.P.slice(); g[0] += 1; f.push([misch(alsEingabe('p', g), { w: String(A.w) }), 'Ort']);
          return f; },
        pruefen: function(A, e){
          var p = lies(e, 'p', A.n), ortOk = gleich(p, A.P);
          if (ortOk && gl(e.w, A.w)) return null;
          if (!ortOk) return 'Zum Ort: Setz \\(t = ' + A.T + '\\) ein und rechne jede Komponente einzeln.';
          if (gl(e.w, A.sb) || gl(e.w, A.su)) return 'Der Ort stimmt. Das Tempo ist der Betrag des Richtungsvektors, nicht die Summe seiner Komponenten.';
          if (gl(e.w, A.w * A.T)) return 'Der Ort stimmt. Du hast die Strecke in \\(' + A.T + '\\) Sekunden berechnet — das Tempo ist die Strecke pro Sekunde.';
          return 'Der Ort stimmt. Das Tempo ist die Länge des Wegstücks für einen Schritt \\(t = 1\\): der Betrag des Richtungsvektors.'; },
        loesung: function(A){ return '\\vec{r}(' + A.T + ') = ' + sv(A.a) + ' + ' + A.T + ' \\cdot ' + sv(A.v) + ' = ' + sv(A.P) + ' \\qquad |\\vec{v}| = \\sqrt{' + A.v.map(function(x){ return kl(x) + '^2'; }).join(' + ') + '} = ' + tz(A.w) + '\\ \\text{m/s}'; } },

      /* ── Kapitel 2 ───────────────────────────────────────────── */
      /* Jede Zeile liefert ein ganzzahliges t. Ohne Nullkomponenten im Richtungsvektor: Dort gibt eine Zeile kein t —
         diesen Sonderfall behandeln Festhalten und Aufgabe 2d. */
      'punktprobe': { felder: ['tx', 'ty', 'tz', 'auf'], muster: '',
        eingabe: function(A){ return misch(alsEingabe('t', A.ts), { auf: A.auf }); },
        neu: function(){
          for (;;){
            var n = zufall([2, 3, 3]), a = vek(n, -5, 5), u = vekOhneNull(n, -3, 3), drauf = Math.random() < 0.5, ts = [], i;
            var t0 = zufall(bereich(-3, 4, [0]));
            for (i = 0; i < n; i++) ts.push(t0);
            if (!drauf){ var j = zufall(bereich(0, n - 1)); if (n === 3 && Math.random() < 0.6) j = 2;
              ts[j] = t0 + zufall([-2, -1, 1, 2]); if (ts[j] === 0) continue; }
            var P = a.map(function(x, k){ return x + ts[k] * u[k]; });
            if (!klein(P, 15) || null_(a)) continue;
            return { n: n, a: a, u: u, ts: ts, P: P, drauf: drauf, auf: drauf ? 'P liegt auf g' : 'P liegt nicht auf g', schluessel: [gkey(a, u)],
              muster: KO.slice(0, n).map(function(k, q){ return '<span class="nb">' + ZL[q] + ' Zeile: t = {t' + k + '}</span>'; }).join(';   ') + ';   {auf:P liegt auf g|P liegt nicht auf g}',
              text: 'Mach die Punktprobe: Liegt \\(P' + pt(P) + '\\) auf \\(' + ger('g', a, u, 't') + '\\)?' };
          } },
        fehler: function(A){ var t2 = A.ts.slice(); t2[0] += 1;
          return [[misch(alsEingabe('t', A.ts), { auf: A.drauf ? 'P liegt nicht auf g' : 'P liegt auf g' }), 'Vergleich'], [misch(alsEingabe('t', t2), { auf: A.auf }), 'ersten Zeile']]; },
        pruefen: function(A, e){
          var t = lies(e, 't', A.n);
          for (var i = 0; i < A.n; i++) if (!gl(t[i], A.ts[i]))
            return 'Schau die ' + (i ? 'Rechnung zur ' + ZL[i] + 'n Zeile' : 'Rechnung zur ersten Zeile') + ' nochmals an: \\(' + zeile(A.a[i], A.u[i], 't') + ' = ' + tz(A.P[i]) + '\\).';
          if (e.auf === A.auf) return null;
          return 'Die Parameterwerte stimmen. Vergleich sie: \\(P\\) liegt nur dann auf \\(g\\), wenn <b>alle</b> Zeilen dasselbe \\(t\\) liefern.'; },
        loesung: function(A){ return A.ts.map(function(t, i){ return zeile(A.a[i], A.u[i], 't') + ' = ' + tz(A.P[i]) + ' \\Rightarrow t = ' + tz(t); }).join(' \\qquad ')
          + ' \\qquad ' + (A.drauf ? '\\text{überall dasselbe } t\\text{: } P \\in g' : '\\text{verschiedene } t\\text{: } P \\notin g'); } },

      'fehlende-koordinate': { felder: ['t', 'qy', 'qz'], muster: '',
        eingabe: function(A){ var o = { t: String(A.t) }; o.qy = String(A.P[1]); if (A.n === 3) o.qz = String(A.P[2]); return o; },
        neu: function(){
          for (;;){
            var n = zufall([2, 3]), a = vek(n, -5, 5), u = vekOhneNull(n, -3, 3), t = zufall(bereich(-3, 4, [0, 1]));
            var P = vadd(a, u, t), falsch = a.map(function(x, i){ return x + u[i] * P[0]; });      // «x-Koordinate als t eingesetzt»
            if (!klein(P, 15) || null_(a) || P[0] === t) continue;
            if (n === 2 && (u[0] === u[1] || a[0] === a[1])) continue;
            return { n: n, a: a, u: u, t: t, P: P, falsch: falsch, schluessel: [gkey(a, u)],
              muster: '<span class="nb">t = {t}</span>;   <span class="nb">y = {qy}</span>' + (n === 3 ? ';   <span class="nb">z = {qz}</span>' : ''),
              text: 'Der Punkt \\(P(' + tz(P[0]) + ' \\mid y' + (n === 3 ? ' \\mid z' : '') + ')\\) liegt auf \\(' + ger('g', a, u, 't') + '\\). Bestimme zuerst \\(t\\), dann ' + (n === 3 ? 'die fehlenden Koordinaten.' : 'die fehlende Koordinate.') };
          } },
        fehler: function(A){ var o = { t: String(A.t + 1), qy: String(A.P[1]) }, p = { t: String(A.t), qy: String(A.P[1] + 1) }, q = { t: String(A.P[0]), qy: String(A.falsch[1]) };
          if (A.n === 3){ o.qz = String(A.P[2]); p.qz = String(A.P[2]); q.qz = String(A.falsch[2]); }
          return [[o, 'ersten Zeile'], [p, 'einsetzen'], [q, 'Parameterwert']]; },
        pruefen: function(A, e){
          var ok = gl(e.qy, A.P[1]) && (A.n === 2 || gl(e.qz, A.P[2]));
          if (gl(e.t, A.t) && ok) return null;
          if (gl(e.t, A.P[0])) return 'Die Zahl \\(' + tz(A.P[0]) + '\\) ist die \\(x\\)-Koordinate von \\(P\\), nicht der Parameterwert. Den bekommst du aus der ersten Zeile.';
          if (!gl(e.t, A.t)) return 'Bestimme \\(t\\) aus der ersten Zeile: \\(' + zeile(A.a[0], A.u[0], 't') + ' = ' + tz(A.P[0]) + '\\).';
          return 'Der Parameterwert stimmt. Jetzt dasselbe \\(t\\) in die ' + (A.n === 3 ? 'anderen Zeilen' : 'zweite Zeile') + ' einsetzen.'; },
        loesung: function(A){ return zeile(A.a[0], A.u[0], 't') + ' = ' + tz(A.P[0]) + ' \\Rightarrow t = ' + tz(A.t) + ' \\qquad y = ' + tz(A.a[1]) + ' + ' + kl(A.t) + ' \\cdot ' + kl(A.u[1]) + ' = ' + tz(A.P[1])
          + (A.n === 3 ? ' \\qquad z = ' + tz(A.a[2]) + ' + ' + kl(A.t) + ' \\cdot ' + kl(A.u[2]) + ' = ' + tz(A.P[2]) : ''); } },

      /* Ebene: dieselbe Gerade, echt parallel oder keines von beiden — jede Antwort gleich oft. In der Hälfte der
         nicht parallelen Fälle liegt der Stützpunkt von h auf g («ein gemeinsamer Punkt genügt» ist der Denkfehler). */
      'gleiche-gerade': { felder: ['koll', 'art'], muster: 'Richtungsvektoren kollinear? {koll:ja|nein};   {art:dieselbe Gerade|parallel, aber nicht dieselbe|weder noch}',
        eingabe: function(A){ return { koll: A.koll, art: A.art }; },
        neu: function(){
          for (;;){
            var a = vek(2, -5, 5), u = vekOhneNull(2, -3, 3), fall = zufall([0, 1, 2]), k = 0, v, b, m = zufall(bereich(-3, 3, [0]));
            if (fall < 2){ k = zufall([-3, -2, -1, 2, 3, 0.5, -0.5]); v = vmal(u, k);
              if (!v.every(Number.isInteger)) continue;
              b = vadd(a, u, m); if (fall === 1){ b = vadd(b, [-u[1], u[0]], zufall([-1, 1])); } }
            else { v = nichtKollinear(2, u, -4, 4); if (v[0] === 0 || v[1] === 0) continue;
              b = vadd(a, u, m); if (Math.random() < 0.5) b = vadd(b, [-u[1], u[0]], zufall([-1, 1])); }
            if (!klein(b, 12) || !klein(v, 9) || null_(a) || null_(b)) continue;
            var L = lage(a, u, b, v).art, soll = ['identisch', 'parallel', 'schneidend'][fall];
            if (L !== soll){ STATISTIK.widerspruch++; continue; }
            return { a: a, u: u, b: b, v: v, k: k, fall: fall, koll: fall < 2 ? 'ja' : 'nein', art: ['dieselbe Gerade', 'parallel, aber nicht dieselbe', 'weder noch'][fall],
              aufG: lage(a, u, b, u).art === 'identisch', schluessel: [gkey(a, u), gkey(b, v)],
              text: 'Beschreiben die beiden Gleichungen dieselbe Gerade? ' + paar(ger('g', a, u, 't'), ger('h', b, v, 's')) };
          } },
        fehler: function(A){
          var andere = ['dieselbe Gerade', 'parallel, aber nicht dieselbe', 'weder noch'].filter(function(x){ return x !== A.art; });
          return [[{ koll: A.koll === 'ja' ? 'nein' : 'ja', art: A.art }, 'Vielfaches']].concat(andere.map(function(x){
            return [{ koll: A.koll, art: x }, A.fall === 2 ? 'Vielfaches' : x === 'weder noch' ? 'kollinear' : 'Punktprobe']; })); },
        pruefen: function(A, e){
          if (e.koll === A.koll && e.art === A.art) return null;
          if (e.koll !== A.koll) return 'Zuerst die Richtungsvektoren: Ist \\(\\vec{v}\\) ein Vielfaches von \\(\\vec{u}\\)? Beide Komponenten müssen denselben Faktor liefern.';
          if (A.fall === 2) return 'Stimmt: \\(\\vec{v}\\) ist kein Vielfaches von \\(\\vec{u}\\). Dann können die Geraden weder dieselbe noch parallel sein' + (A.aufG ? ' — auch wenn der Stützpunkt von \\(h\\) auf \\(g\\) liegt.' : '.');
          if (e.art === 'weder noch') return 'Die Richtungsvektoren sind kollinear — damit sind die Geraden parallel oder dieselbe.';
          return 'Kollinear stimmt. Jetzt entscheidet die Punktprobe: Liegt der Stützpunkt von \\(h\\) auf \\(g\\)?'; },
        loesung: function(A){
          if (A.fall === 2) return '\\vec{v} \\text{ ist kein Vielfaches von } \\vec{u} \\qquad \\Rightarrow \\text{weder noch: Die Geraden schneiden sich in einem Punkt.}';
          var tx = qz(A.b[0] - A.a[0], A.u[0]), ty = qz(A.b[1] - A.a[1], A.u[1]);
          return '\\vec{v} = ' + kl(A.k) + ' \\cdot \\vec{u} \\qquad \\text{Punktprobe mit } ' + pt(A.b) + '\\text{:} \\qquad t = ' + tx + ' \\text{ und } t = ' + ty
            + ' \\qquad \\Rightarrow \\text{' + (A.fall === 0 ? 'dieselbe Gerade' : 'echt parallel') + '}'; } },

      /* ── Kapitel 3 ───────────────────────────────────────────── */
      /* Jede der vier Lagen gleich oft; jede gewürfelte Lage wird mit lage() gegengerechnet (STATISTIK.widerspruch). */
      'lage-raum': { felder: ['koll', 'art'], muster: 'Richtungsvektoren kollinear? {koll:ja|nein};   Lage: {art:identisch|echt parallel|schneidend|windschief}',
        eingabe: function(A){ return { koll: A.koll, art: A.art }; },
        neu: function(){
          for (;;){
            var fall = zufall([0, 1, 2, 3]), a, u, b, v, t, s, S, kz = -1;
            if (fall < 2){
              a = vek(3, -5, 5); u = vek(3, -3, 3); var k = zufall([-3, -2, -1, 2, 3]); v = vmal(u, k); b = vadd(a, u, zufall(bereich(-3, 3, [0])));
              if (fall === 1){ var w = vek(3, -2, 2); if (kollinear(w, u)) continue; b = vadd(b, w); }
            } else {
              var q = schnittpaar(3, 5); a = q.A; u = q.u; b = q.B; v = q.v; t = q.t; s = q.s; S = q.S;
              var n = kreuz(u, v), ks = [0, 1, 2].filter(function(i){ return n[i] !== 0; }); kz = zufall(ks);
              if (fall === 3){ b = b.slice(); b[kz] += zufall([-2, -1, 1, 2]); }
            }
            if (!klein(b, 9) || !klein(v, 9) || null_(a) || null_(b)) continue;
            var L = lage(a, u, b, v), soll = ['identisch', 'parallel', 'schneidend', 'windschief'][fall];
            if (L.art !== soll){ STATISTIK.widerspruch++; continue; }
            return { a: a, u: u, b: b, v: v, fall: fall, t: t, s: s, S: S, kz: kz, koll: fall < 2 ? 'ja' : 'nein', art: LAGEN[fall], schluessel: [gkey(a, u), gkey(b, v)],
              text: 'Bestimme die gegenseitige Lage. ' + paar(ger('g', a, u, 't'), ger('h', b, v, 's')) };
          } },
        fehler: function(A){
          var f = [[{ koll: A.koll === 'ja' ? 'nein' : 'ja', art: A.art }, 'Vielfaches']];
          LAGEN.forEach(function(l){ if (l !== A.art) f.push([{ koll: A.koll, art: l }, A.fall < 2 ? (l === 'identisch' || l === 'echt parallel' ? 'Punktprobe' : 'kollinear') : (l === 'schneidend' || l === 'windschief' ? 'dritte' : 'nicht kollinear')]); });
          return f; },
        pruefen: function(A, e){
          if (e.koll === A.koll && e.art === A.art) return null;
          if (e.koll !== A.koll) return 'Zuerst die Richtungsvektoren: Ist der eine ein Vielfaches des anderen? Alle drei Komponenten müssen denselben Faktor liefern.';
          if (A.fall < 2){
            if (e.art === 'schneidend' || e.art === 'windschief') return 'Die Richtungsvektoren sind kollinear — dann sind die Geraden identisch oder echt parallel, nichts anderes.';
            return 'Kollinear stimmt. Jetzt entscheidet die Punktprobe: Liegt der Stützpunkt von \\(h\\) auf \\(g\\)?'; }
          if (e.art === 'identisch' || e.art === 'echt parallel') return 'Die Richtungsvektoren sind nicht kollinear — identisch oder parallel können die Geraden dann nicht sein.';
          return 'Nicht kollinear stimmt. Setz gleich — mit \\(t\\) für \\(g\\) und \\(s\\) für \\(h\\) —, lös zwei Zeilen und prüf dann die dritte Zeile.'; },
        loesung: function(A){
          if (A.fall < 2){ var k = [0, 1, 2].filter(function(i){ return A.u[i] !== 0; })[0];
            return '\\vec{v} = ' + kl(A.v[k] / A.u[k]) + ' \\cdot \\vec{u} \\qquad \\text{Punktprobe mit } ' + pt(A.b) + '\\text{: ' + (A.fall === 0 ? 'alle Zeilen geben dasselbe } t' : 'die Zeilen widersprechen sich}')
              + ' \\qquad \\Rightarrow \\text{' + A.art + '}'; }
          var i = (A.kz + 1) % 3, j = (A.kz + 2) % 3, lo = Math.min(i, j), hi = Math.max(i, j);
          var links = A.a[A.kz] + A.t * A.u[A.kz], rechts = A.b[A.kz] + A.s * A.v[A.kz];
          return '\\text{Zeilen } ' + (lo + 1) + ' \\text{ und } ' + (hi + 1) + '\\text{: } t = ' + tz(A.t) + ',\\ s = ' + tz(A.s) + ' \\qquad \\text{Zeile } ' + (A.kz + 1) + '\\text{: } ' + tz(links) + (A.fall === 2 ? ' = ' : ' \\neq ') + tz(rechts)
            + ' \\qquad \\Rightarrow \\text{' + A.art + '}' + (A.fall === 2 ? ',\\ S' + pt(A.S) : ''); } },

      'schnittpunkt': { felder: ['t', 's', 'sx', 'sy', 'sz'], muster: '',
        eingabe: function(A){ return misch({ t: String(A.t), s: String(A.s) }, alsEingabe('s', A.S)); },
        neu: function(){
          for (;;){
            var n = zufall([2, 2, 3]), q = schnittpaar(n, 5);
            if (q.u.concat(q.v).filter(function(x){ return x === 0; }).length > 1) continue;
            var L = lage(q.A, q.u, q.B, q.v);
            if (L.art !== 'schneidend' || !gl(L.t, q.t) || !gl(L.s, q.s)){ STATISTIK.widerspruch++; continue; }
            // Fehlerbild «Parameter vertauscht»: t und s getauscht eingesetzt
            var tausch = vadd(q.A, q.u, q.s);
            if (gleich(tausch, q.S)) continue;
            return { n: n, a: q.A, u: q.u, b: q.B, v: q.v, t: q.t, s: q.s, S: q.S, schluessel: [gkey(q.A, q.u), gkey(q.B, q.v)],
              muster: '<span class="nb">t = {t}</span>;   <span class="nb">s = {s}</span>;   ' + felder('s', n, 'S'),
              text: 'Die Geraden schneiden sich. Berechne die Parameterwerte und den Schnittpunkt \\(S\\). ' + paar(ger('g', q.A, q.u, 't'), ger('h', q.B, q.v, 's')) };
          } },
        fehler: function(A){ var g = A.S.slice(); g[0] += 1;
          return [[misch({ t: String(A.s), s: String(A.t) }, alsEingabe('s', A.S)), 'vertauscht'], [misch({ t: String(A.t), s: String(A.s) }, alsEingabe('s', g)), 'einsetzen'],
                  [misch({ t: String(A.t + 1), s: String(A.s) }, alsEingabe('s', A.S)), 'Gleichungssystem']]; },
        pruefen: function(A, e){
          var p = lies(e, 's', A.n), pOk = gleich(p, A.S), parOk = gl(e.t, A.t) && gl(e.s, A.s);
          if (pOk && parOk) return null;
          if (gl(e.t, A.s) && gl(e.s, A.t)) return 'Du hast die Parameter vertauscht: \\(t\\) gehört zu \\(g\\), \\(s\\) zu \\(h\\).';
          if (parOk) return 'Die Parameterwerte stimmen. Für \\(S\\): \\(t\\) in \\(g\\) einsetzen — und zur Kontrolle \\(s\\) in \\(h\\). Beide Male muss derselbe Punkt entstehen.';
          return 'Setz die Geraden zeilenweise gleich. Das gibt ein Gleichungssystem für \\(t\\) und \\(s\\); lös es mit zwei Zeilen' + (A.n === 3 ? ' und prüf die dritte.' : '.'); },
        loesung: function(A){
          return A.a.map(function(x, i){ return zeile(x, A.u[i], 't') + ' = ' + zeile(A.b[i], A.v[i], 's'); }).join(' \\qquad ')
            + ' \\qquad \\Rightarrow t = ' + tz(A.t) + ',\\ s = ' + tz(A.s) + ' \\qquad S' + pt(A.S); } },

      /* ── Kapitel 4 ───────────────────────────────────────────── */
      /* Die Geraden schneiden sich immer (auch im Raum: aus einem Schnittpunkt gebaut). Verworfen werden Würfe mit
         exaktem Winkel (45°, 60°, 30° — dort stünde «≈» zu Unrecht) und solche, in denen eine der Fehlerrechnungen
         (kein Betrag, Sinus statt Kosinus, Bogenmass, Stützvektoren) auf zwei Dezimalen den Sollwert liefert. */
      'schnittwinkel': { felder: ['sp', 'phi'], muster: '<span class="nb">u · v = {sp}</span>;   <span class="nb">φ ≈ {phi}°</span>',
        eingabe: function(A){ return { sp: String(A.sp), phi: A.phi.toFixed(2) }; },
        neu: function(){
          for (;;){
            var n = zufall([2, 2, 3]), R = n === 2 ? 7 : 4;      // Ebene: grösserer Wurfraum — bei −4…4 sperrte die Liste fast alle ebenen Richtungspaare
            var S = vek(n, -4, 4), u = vek(n, -R, R), v = nichtKollinear(n, u, -R, R), s = dot(u, v);
            var a = vadd(S, u, zufall([-2, -1, 1, 2])), b = vadd(S, v, zufall([-2, -1, 1, 2]));
            if (s === 0 || (s > 0 && Math.random() < 0.6) || null_(a) || null_(b) || !klein(a, 12) || !klein(b, 12)) continue;
            if (lage(a, u, b, v).art !== 'schneidend'){ STATISTIK.widerspruch++; continue; }
            var c = Math.abs(s) / (norm(u) * norm(v)), phi = Math.acos(c) * 180 / Math.PI, r2 = runde(phi, 2), bog = runde(Math.acos(c), 2);
            if (Number.isInteger(runde(4 * c * c, 9)) || phi < 5) continue;
            if ([180 - r2, 90 - r2, bog].some(function(w){ return Math.abs(w - r2) < 0.03; }) || Math.abs(bog - (90 - r2)) < 0.03) continue;
            var ca = Math.abs(dot(a, b)) / (norm(a) * norm(b)), stuetz = runde(Math.acos(Math.min(1, ca)) * 180 / Math.PI, 2);
            if (Math.abs(dot(a, b) - s) < 2 || [r2, 180 - r2, 90 - r2].some(function(w){ return Math.abs(stuetz - w) < 0.03; })) continue;
            return { n: n, a: a, b: b, u: u, v: v, sp: s, phi: r2, bog: bog, stuetz: stuetz, spStuetz: dot(a, b), schluessel: [wkey(u, v), gkey(a, u), gkey(b, v)],
              text: 'Die Geraden \\(g\\) und \\(h\\) schneiden sich. Berechne das Skalarprodukt der Richtungsvektoren und den Schnittwinkel \\(\\varphi\\) (zwei Dezimalen). ' + paar(ger('g', a, u, 't'), ger('h', b, v, 's')) };
          } },
        fehler: function(A){
          return [[{ sp: String(A.sp), phi: (180 - A.phi).toFixed(2) }, A.sp < 0 ? 'Betrag' : 'kleinere'], [{ sp: String(A.sp), phi: (90 - A.phi).toFixed(2) }, 'Kosinus'],
                  [{ sp: String(A.spStuetz), phi: A.stuetz.toFixed(2) }, 'Richtungsvektoren'], [{ sp: String(A.sp + 1), phi: A.phi.toFixed(2) }, 'Skalarprodukt'],
                  [{ sp: String(A.sp), phi: A.bog.toFixed(2) }, 'DEG']]; },
        pruefen: function(A, e){
          var pOk = Math.abs(e.phi - A.phi) < 0.006;
          if (gl(e.sp, A.sp) && pOk) return null;
          if (gl(e.sp, A.spStuetz)) return 'Du hast mit den Stützvektoren gerechnet. Der Winkel hängt nur von den Richtungsvektoren ab — das sind die Vektoren hinter \\(t\\) und \\(s\\).';
          if (!gl(e.sp, A.sp)) return 'Schau das Skalarprodukt nochmals an: Komponenten paarweise multiplizieren, dann addieren. Achte auf die Vorzeichen.';
          if (Math.abs(e.phi - (180 - A.phi)) < 0.006) return A.sp < 0
            ? 'Das Skalarprodukt stimmt. Das ist aber der Winkel zwischen den Vektoren — er ist stumpf. Der Schnittwinkel zweier Geraden ist höchstens \\(90°\\): Im Zähler steht der Betrag des Skalarprodukts.'
            : 'Das Skalarprodukt stimmt. An der Kreuzung entstehen zwei Winkel, die sich zu \\(180°\\) ergänzen — der Schnittwinkel ist der kleinere der beiden.';
          if (Math.abs(e.phi - (90 - A.phi)) < 0.006) return 'Das Skalarprodukt stimmt. Die Formel liefert den Kosinus des Winkels, nicht den Sinus: Prüf die Umkehrfunktion.';
          if (e.phi < 3.2) return 'Das Skalarprodukt stimmt. Dein Winkel sieht nach Bogenmass aus: Die Kopfzeile der Rechneranzeige muss DEG zeigen.';
          var cosG = Math.abs(A.sp) / (norm(A.u) * norm(A.v));
          if ([2, 3].some(function(st){ return Math.abs(e.phi - runde(Math.acos(Math.min(1, runde(cosG, st))) * 180 / Math.PI, 2)) < 0.006; }) || Math.abs(e.phi - A.phi) < 0.3)
            return 'Fast: Der Rechenweg stimmt, aber ein Zwischenwert war gerundet. Rechne mit dem ungerundeten Kosinus weiter und runde erst den Winkel.';
          return 'Das Skalarprodukt stimmt. Jetzt: Betrag davon, geteilt durch das Produkt der beiden Beträge — und davon den Winkel.'; },
        loesung: function(A){ return '\\vec{u} \\cdot \\vec{v} = ' + tz(A.sp) + ' \\qquad |\\vec{u}| = \\sqrt{' + dot(A.u, A.u) + '},\\ |\\vec{v}| = \\sqrt{' + dot(A.v, A.v) + '} \\qquad \\cos\\varphi = \\dfrac{|' + tz(A.sp) + '|}{\\sqrt{' + dot(A.u, A.u) + '} \\cdot \\sqrt{' + dot(A.v, A.v) + '}} \\qquad \\Rightarrow \\varphi \\approx ' + A.phi.toFixed(2) + '^\\circ'; } },

      'senkrecht-k': { felder: ['k'], muster: 'k = {k}',
        neu: function(){
          for (;;){
            var n = zufall([2, 3, 3]), u = vekOhneNull(n, -5, 5), v = vekOhneNull(n, -5, 5), j = zufall(bereich(0, n - 1));
            var rest = dot(u, v) - u[j] * v[j], k = -rest / v[j];
            if (!Number.isInteger(k) || k === 0 || Math.abs(k) > 9 || rest === 0) continue;
            var us = u.map(function(x, i){ return i === j ? 'k' : tz(x); });
            var ut = n === 2 ? '\\binom{' + us[0] + '}{' + us[1] + '}' : '\\begin{pmatrix} ' + us.join(' \\\\ ') + ' \\end{pmatrix}';
            var f2 = rest / v[j];            // Vorzeichenfehler beim Auflösen
            var schl = 'K:' + [us.join(','), v.join(',')].join('|');
            return { n: n, u: u, v: v, j: j, k: k, rest: rest, f2: f2, ut: ut, schluessel: [schl],
              text: 'Für welches \\(k\\) stehen zwei Geraden mit den Richtungsvektoren \\(\\vec{u} = ' + ut + '\\) und \\(\\vec{v} = ' + sv(v) + '\\) senkrecht aufeinander?' };
          } },
        fehler: function(A){ var g = A.k + 1; if (gl(g, A.f2)) g += 1; return [[{ k: String(A.f2) }, 'Vorzeichen'], [{ k: String(g) }, 'Skalarprodukt']]; },
        pruefen: function(A, e){
          if (gl(e.k, A.k)) return null;
          if (gl(e.k, A.f2)) return 'Der Betrag stimmt. Achte beim Auflösen auf das Vorzeichen: Die Zahl wechselt die Seite.';
          return 'Senkrecht heisst: Das Skalarprodukt der Richtungsvektoren ist null. Schreib es mit \\(k\\) auf und lös nach \\(k\\) auf.'; },
        loesung: function(A){ return '\\vec{u} \\cdot \\vec{v} = ' + A.u.map(function(x, i){ return (i === A.j ? 'k' : kl(x)) + ' \\cdot ' + kl(A.v[i]); }).join(' + ') + ' = 0 \\qquad \\Rightarrow ' + zeile(0, A.v[A.j], 'k') + (A.rest < 0 ? ' - ' : ' + ') + tz(Math.abs(A.rest)) + ' = 0 \\qquad \\Rightarrow k = ' + tz(A.k); } },

      /* ── Kapitel 5 ───────────────────────────────────────────── */
      /* In rund jedem zehnten Wurf ist t = 0: Der Stützpunkt selbst ist der Lotfusspunkt (Sonderfall, eigene Lösungszeile). */
      'lotfuss': { felder: ['t', 'fx', 'fy'], muster: '<span class="nb">t = {t}</span>;   <span class="nb">F( {fx} | {fy} )</span>',
        eingabe: function(A){ return misch({ t: String(A.t) }, alsEingabe('f', A.F)); },
        neu: function(){
          for (;;){
            var a = vek(2, -6, 6), u = vek(2, -3, 3), t = Math.random() < 0.1 ? 0 : zufall([-2, -1, 1, 2, 3]), m = zufall([-2, -1, 1, 2]);
            if (ggt(u[0], u[1]) !== 1) continue;
            var F = vadd(a, u, t), P = vadd(F, [-u[1], u[0]], m);
            if (!klein(F, 9) || !klein(P, 9) || null_(a)) continue;
            return { a: a, u: u, t: t, F: F, P: P, c: dot(vsub(a, P), u), q: dot(u, u), schluessel: [gkey(a, u)],
              text: 'Bestimme den Lotfusspunkt \\(F\\) von \\(P' + pt(P) + '\\) auf \\(' + ger('g', a, u, 't') + '\\): Stell die Lotbedingung auf und lös sie nach \\(t\\) auf.' };
          } },
        fehler: function(A){ var g = A.F.slice(); g[0] += 1; if (gleich(g, A.P)) g[0] += 1; var f = [[misch({ t: String(A.t) }, alsEingabe('f', g)), 'einsetzen'], [misch({ t: String(A.t + 1) }, alsEingabe('f', A.F)), 'Lotbedingung']];
          if (A.t !== 0) f.push([misch({ t: String(-A.t) }, alsEingabe('f', vadd(A.a, A.u, -A.t))), 'Vorzeichen']);
          f.push([misch({ t: String(A.t) }, alsEingabe('f', A.P)), 'auf der Geraden']);
          return f; },
        pruefen: function(A, e){
          var f = [e.fx, e.fy], fOk = gleich(f, A.F);
          if (gl(e.t, A.t) && fOk) return null;
          if (gl(e.t, A.t) && gleich(f, A.P)) return 'Der Parameterwert stimmt. \\(F\\) ist aber nicht \\(P\\): Der Lotfusspunkt liegt auf der Geraden — setz \\(t\\) in \\(g\\) ein.';
          if (gl(e.t, A.t)) return 'Der Parameterwert stimmt. Für \\(F\\): \\(t\\) in die Geradengleichung einsetzen.';
          if (A.t !== 0 && gl(e.t, -A.t)) return 'Der Betrag von \\(t\\) stimmt, das Vorzeichen nicht. Lös die Lotbedingung nochmals nach \\(t\\) auf: Wechselt die Zahl die Seite, wechselt ihr Vorzeichen.';
          return 'Stell die Lotbedingung auf: \\(F\\) ist der allgemeine Geradenpunkt, \\(\\overrightarrow{PF} = F - P\\), und \\(\\overrightarrow{PF} \\cdot \\vec{u} = 0\\). Das ist eine Gleichung für \\(t\\).'; },
        loesung: function(A){
          var pf = [0, 1].map(function(i){ return zeile(A.a[i] - A.P[i], A.u[i], 't'); });
          return '\\overrightarrow{PF} = \\binom{' + pf[0] + '}{' + pf[1] + '} \\qquad \\overrightarrow{PF} \\cdot \\vec{u} = ' + zeile(A.c, A.q, 't') + ' = 0 \\qquad \\Rightarrow t = ' + tz(A.t)
            + ' \\qquad F' + pt(A.F) + (A.t === 0 ? ' \\qquad \\text{(der Stützpunkt selbst)}' : ''); } },

      /* Verworfen werden Würfe, in denen «Abstand zum Stützpunkt» oder «Wurzel vergessen» den Sollwert liefert. */
      'abstand': { felder: ['t', 'd'], muster: '<span class="nb">t = {t}</span>;   <span class="nb">d ≈ {d}</span>',
        eingabe: function(A){ return { t: String(A.t), d: A.d.toFixed(2) }; },
        neu: function(){
          for (;;){
            var n = zufall([2, 3, 3]), a = vek(n, -5, 5), u = vek(n, -3, 3), t = zufall([-2, -1, 1, 2, 3]), w;
            if (n === 2) w = vmal([-u[1], u[0]], zufall([-2, -1, 1, 2]));
            else { w = vek(3, -3, 3); if (dot(w, u) !== 0) continue; }
            var F = vadd(a, u, t), P = vsub(F, w), d = norm(w), d2 = dot(w, w), dA = norm(vsub(a, P));
            if (!klein(F, 9) || !klein(P, 9) || null_(a) || d2 < 2 || Number.isInteger(Math.sqrt(d2))) continue;      // Quadratzahlen verworfen: dort stünde «≈» zu Unrecht
            var r2 = runde(d, 2);
            if (Math.abs(runde(dA, 2) - r2) < 0.03 || Math.abs(d2 - r2) < 0.03 || Math.abs(runde(dA, 2) - (r2 + 0.5)) < 0.03 || Math.abs(d2 - (r2 + 0.5)) < 0.03 || Math.abs(runde(dA, 2) - d2) < 0.03) continue;
            return { n: n, a: a, u: u, t: t, F: F, P: P, w: w, d: r2, d2: d2, dA: runde(dA, 2), c: dot(vsub(a, P), u), q: dot(u, u), schluessel: [gkey(a, u)],
              text: 'Berechne den Abstand \\(d\\) des Punktes \\(P' + pt(P) + '\\) von \\(' + ger('g', a, u, 't') + '\\) (zwei Dezimalen). Gib auch den Parameterwert des Lotfusspunkts an.' };
          } },
        fehler: function(A){ return [[{ t: String(A.t), d: A.dA.toFixed(2) }, 'Stützpunkt'], [{ t: String(A.t), d: String(A.d2) }, 'Wurzel'], [{ t: String(A.t + 1), d: A.d.toFixed(2) }, 'Lotbedingung'],
                                     [{ t: String(A.t), d: (A.d + 0.5).toFixed(2) }, 'Betrag']]; },
        pruefen: function(A, e){
          var dOk = Math.abs(e.d - A.d) < 0.006;
          if (gl(e.t, A.t) && dOk) return null;
          if (!gl(e.t, A.t)) return 'Zum Parameterwert: Stell die Lotbedingung \\(\\overrightarrow{PF} \\cdot \\vec{u} = 0\\) mit dem allgemeinen Geradenpunkt \\(F\\) auf und lös sie nach \\(t\\) auf.';
          if (Math.abs(e.d - A.dA) < 0.006) return 'Der Parameterwert stimmt. Du hast aber den Abstand von \\(P\\) zum Stützpunkt berechnet. Gesucht ist der Abstand zum Lotfusspunkt \\(F\\).';
          if (Math.abs(e.d - A.d2) < 0.006) return 'Der Parameterwert stimmt. Beim Betrag fehlt die Wurzel: \\(|\\overrightarrow{PF}| = \\sqrt{\\ldots}\\).';
          return 'Der Parameterwert stimmt. Berechne \\(F\\), dann \\(\\overrightarrow{PF}\\) und davon den Betrag.'; },
        loesung: function(A){
          return '\\overrightarrow{PF} \\cdot \\vec{u} = ' + zeile(A.c, A.q, 't') + ' = 0 \\qquad \\Rightarrow t = ' + tz(A.t) + ' \\qquad F' + pt(A.F) + ' \\qquad \\overrightarrow{PF} = ' + sv(A.w)
            + ' \\qquad d = \\sqrt{' + A.d2 + '} \\approx ' + A.d.toFixed(2); } }
    };
    window.__lpTypen = TYPEN;

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false, gestellt = [];
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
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
            if (!wahl) return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">';
            return '<select aria-label="' + f + '" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html.split(';   ').map(function(t){ return '<span class="ue-teil">' + t + '</span>'; }).join(' ');
        rueck.className = 'ue-rueck'; rueck.innerHTML = '';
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
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = ein.querySelector('select') ? 'Wähle aus und fülle alle Felder aus.' : 'Fülle alle Felder aus.'; return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>-3</code>, <code>0.5</code> oder <code>1/2</code>.'; return; }
        var f = T.pruefen(A, e);
        if (f && f.grau){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = String(f); setzen(rueck); return; }      // gültig, aber nicht das Gefragte: zählt nicht als Fehlversuch
        versuche++;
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
       data-linien="ax,ay,ux,uy[,2];…"   Gerade durch (ax | ay) mit Richtung (ux | uy); mit «,2» in Tinte (zweite Gerade)
       data-vek="x,y,dx,dy;…"            Vektorpfeil (orange)
       data-punkte="x,y[,Name];…"        Punkt, mit Name beschriftet
       data-xm, data-ym                  beschriftete Stellen der Achsen */
  document.querySelectorAll('svg.mini').forEach(function(svg){
    var D = svg.dataset, fe = (D.fenster || '-5,5,-5,5').split(',').map(Number);
    var w = 190, h = 190 * (fe[3] - fe[2]) / (fe[1] - fe[0]);
    svg.setAttribute('viewBox', '0 0 190 ' + h.toFixed(1)); svg.setAttribute('role', 'img');
    var K = Achsen(svg, { w: w, h: h, x0: fe[0], x1: fe[1], y0: fe[2], y1: fe[3], r: 3.4, pfeil: 6,
      xm: D.xm ? D.xm.split(',').map(Number) : [1], ym: D.ym ? D.ym.split(',').map(Number) : [1] });
    if (D.linien) D.linien.split(';').forEach(function(s){ var q = s.split(',').map(Number); K.gerade([q[0], q[1]], [q[2], q[3]], 'kurve' + (q[4] === 2 ? ' g2' : '')); });
    if (D.vek) D.vek.split(';').forEach(function(s){ var q = s.split(',').map(Number); K.vektor([q[0], q[1]], [q[2], q[3]], 'v-u'); });
    if (D.punkte) D.punkte.split(';').forEach(function(s){ var q = s.split(','); K.punkt(+q[0], +q[1], 'p-pkt', q[2] || null, q[3] ? +q[3] : 7, q[4] ? +q[4] : -7); });
    if (!svg.getAttribute('aria-label')) svg.setAttribute('aria-label', 'Koordinatensystem zur Aufgabe');
  });
})();
</script>
