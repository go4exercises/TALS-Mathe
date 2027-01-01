<script>
/* Leitprogramm Kugel und zusammengesetzte Körper (Schwerpunktfach 4.2c) — fünf Simulationen mit Aufgabenleiste
   (Cavalieri: Halbkugel gegen Zylinder ohne Kegel, Kugel im engsten Zylinder, Kugelteile im Querschnitt mit
   Hilfsdreieck, zusammengesetzte Körper zum Zerlegen, ähnliche Kugeln mit Dichte) und zwölf Übungstypen mit
   Rückmeldung. Aufgabenleiste, Zeichenfläche und Übungsgerüst wie im Leitprogramm Prismen und Zylinder
   (scripts/lp/prismen-zylinder/teile/); neu sind die Rotationskörper (Kreis, Ellipse, Ring, Halbkugel).
   Gebaut aus scripts/lp/kugel/teile/*.js (seite.py fügt sie zusammen).
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = die Kugel und ihr Radius r · orange = Schnittkreis,
   Schnittfläche und ihr Radius a · grün = die Höhe h · rot = Fehler und Flächen, die innen liegen. */
(function(){
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  function el(eltern, name, attr, text){
    var e = document.createElementNS(NS, name);
    for (var k in attr) e.setAttribute(k, attr[k]);
    if (text != null) e.textContent = text;
    eltern.appendChild(e); return e;
  }
  function leeren(svg){ while (svg.firstChild) svg.removeChild(svg.firstChild); }
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  function gl(a, b){ return Math.abs(a - b) < 1e-9; }
  function rund(v, d){ var f = Math.pow(10, d), r = Math.round(v * f + (v >= 0 ? 1e-9 : -1e-9)) / f; return Object.is(r, -0) ? 0 : r; }
  /* Zahl als Text: höchstens d Dezimalen, ohne Nullen am Schluss; ab fünf Stellen gegliedert. */
  function fz(n, d){
    var t = String(rund(n, d == null ? 2 : d)).split('.');
    if (t[0].replace('-', '').length > 4) t[0] = t[0].replace(/\B(?=(\d{3})+(?!\d))/g, '\u2009');
    return t.join('.').replace('-', '−');
  }
  function fzT(n, d){
    var t = String(rund(n, d == null ? 2 : d)).split('.');
    if (t[0].replace('-', '').length > 4) t[0] = t[0].replace(/\B(?=(\d{3})+(?!\d))/g, '\\,');
    return t.join('.');
  }
  /* genau d Dezimalen (für gerundete Ergebnisse) */
  function fx(n, d){ var t = rund(n, d).toFixed(d).split('.'); if (t[0].replace('-', '').length > 4) t[0] = t[0].replace(/\B(?=(\d{3})+(?!\d))/g, '\\,'); return t.join('.'); }
  /* genau zwei Dezimalen, für die Live-Zeilen nach «≈» (Endnullen bleiben stehen: 150.80) */
  function f2(n){ var t = rund(n, 2).toFixed(2).split('.'); if (t[0].replace('-', '').length > 4) t[0] = t[0].replace(/\B(?=(\d{3})+(?!\d))/g, '\u2009'); return t.join('.').replace('-', '−'); }
  function zahl(s){
    s = String(s).trim().replace(/\u2212/g, '-').replace(/[\s\u2009']/g, '').replace(/^\+/, '');
    if (!s) return { wert: NaN, leer: true };
    if (/^-?\d+,\d+$/.test(s)) return { wert: NaN, komma: true };
    return { wert: /^-?(\d+(\.\d*)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN };
  }

  /* ---------- Raumkern: senkrechte Parallelprojektion (wie raum.py) ----------
     x nach rechts, y nach hinten, z nach oben. Verdeckt ist eine Kante eines konvexen Körpers, wenn keine ihrer
     beiden Flächen zum Betrachter zeigt. */
  function rad(w){ return w * Math.PI / 180; }
  function Sicht(az, elv){
    var ca = Math.cos(rad(az)), sa = Math.sin(rad(az)), ce = Math.cos(rad(elv)), se = Math.sin(rad(elv));
    return { az: az, el: elv, d: [sa * ce, -ca * ce, se],
      p: function(P){ return [ca * P[0] + sa * P[1], -sa * se * P[0] + ca * se * P[1] + ce * P[2]]; },
      tiefe: function(P){ return sa * ce * P[0] - ca * ce * P[1] + se * P[2]; } };
  }
  /* Zeichenfläche: Modellpunkte (u, v) der Projektion → Bildpunkte; k Pixel je Zentimeter, (cu, cv) in der Bildmitte. */
  function Bild(svg, W, H){
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    var B = { W: W, H: H, k: 1, cu: 0, cv: 0 };
    B.leer = function(){ leeren(svg); };
    B.xy = function(q){ return [W / 2 + B.k * (q[0] - B.cu), H / 2 - B.k * (q[1] - B.cv)]; };
    B.passen = function(punkte, rand, kmax){
      var x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
      punkte.forEach(function(q){ x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); });
      B.k = Math.min((W - 2 * rand[0]) / Math.max(x1 - x0, 1e-6), (H - 2 * rand[1]) / Math.max(y1 - y0, 1e-6));
      if (kmax) B.k = Math.min(B.k, kmax);
      B.cu = (x0 + x1) / 2; B.cv = (y0 + y1) / 2;
    };
    B.mitte = function(punkte){
      var x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
      punkte.forEach(function(q){ x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); });
      B.cu = (x0 + x1) / 2; B.cv = (y0 + y1) / 2;
    };
    function pfad(pts){ return pts.map(function(q){ var p = B.xy(q); return p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join(' '); }
    B.flaeche = function(pts, kl){ return el(svg, 'polygon', { points: pfad(pts), 'class': kl }); };
    B.zug = function(pts, kl){ return el(svg, 'polyline', { points: pfad(pts), 'class': kl }); };
    B.linie = function(a, b, kl){ var p = B.xy(a), q = B.xy(b); return el(svg, 'line', { x1: p[0].toFixed(1), y1: p[1].toFixed(1), x2: q[0].toFixed(1), y2: q[1].toFixed(1), 'class': kl }); };
    B.text = function(q, t, kl, anker, dx, dy){ var p = B.xy(q); return el(svg, 'text', { x: (p[0] + (dx || 0)).toFixed(1), y: (p[1] + (dy || 0)).toFixed(1), 'text-anchor': anker || 'middle', 'class': 'rk-t ' + (kl || '') }, t); };
    B.ring = function(zuege, kl){ return el(svg, 'path', { d: zuege.map(function(z){ return 'M' + z.map(function(q){ var p = B.xy(q); return p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join('L') + 'Z'; }).join(' '), 'fill-rule': 'evenodd', 'class': kl }); };
    B.kreis = function(q, r, kl){ var p = B.xy(q); return el(svg, 'circle', { cx: p[0].toFixed(1), cy: p[1].toFixed(1), r: (r * B.k).toFixed(1), 'class': kl }); };
    B.punkt = function(q, kl){ var p = B.xy(q); return el(svg, 'circle', { cx: p[0].toFixed(1), cy: p[1].toFixed(1), r: 3, 'class': kl }); };
    return B;
  }
  /* Rotationskörper: Punkte einer Ellipse (Mitte (cx, cy), Halbachsen a, b) von Winkel w0 bis w1 in Grad. */
  function ell(cx, cy, a, b, w0, w1, n){
    var aus = [], i; n = n || 48; if (w0 == null){ w0 = 0; w1 = 360; }
    for (i = 0; i <= n; i++){ var w = rad(w0 + (w1 - w0) * i / n); aus.push([cx + a * Math.cos(w), cy + b * Math.sin(w)]); }
    return aus;
  }

  /* ---------- Aufgabenleiste (wie in den anderen Leitprogrammen) ----------
     Eine Aufgabe nach der anderen; ✓ sobald der Zustand stimmt. «überspringen» geht immer.
     aufl: Antwort auf eine Frage der Aufgabe, erscheint nach dem ✓. verb: Grössen, die die Live-Zeile bis zum ✓
     als «?» zeigt (sim.verb). */
  /* Satzzeichen nach einer Formel nicht allein auf die nächste Zeile: bei langen Formeln (am Handy ein eigener Block) in
     die Formel hinein wie in seite.py, bei kurzen mit ihr zusammenhalten. */
  function satz(t){
    return t.replace(/\(?\\\(((?:(?!\\\)).)+)\\\)([.,;:]|\)[.,;:]?)/g, function(g, f, z){
      return f.length >= 38 && g.charAt(1) === '(' && /^[.,;]$/.test(z) ? '\\(' + f + z + '\\)' : '<span class="nb">' + g + '</span>'; });
  }
  function Leiste(fig, aufgaben, sim){
    var box = fig.querySelector('.leiste'); if (!box) return function(){};
    var n = aufgaben.length, i = 0, erledigt = {};
    box.innerHTML = '<span class="ls-nr"></span><span class="ls-text"></span><span class="ls-ok" aria-live="polite"></span><button type="button" class="ls-weiter"></button><button type="button" class="ls-neu" hidden>von vorn</button>';
    var nr = box.querySelector('.ls-nr'), tx_ = box.querySelector('.ls-text'), ok = box.querySelector('.ls-ok'),
        bt = box.querySelector('.ls-weiter'), bv = box.querySelector('.ls-neu');
    sim.verb = {};
    function anzahl(){ var k = 0; for (var j = 0; j < n; j++) if (erledigt[j]) k++; return k; }
    function offen(ab){ for (var j = ab; j < n; j++) if (!erledigt[j]) return j; return n; }
    function text(){ tx_.innerHTML = satz(aufgaben[i].text) + (erledigt[i] && aufgaben[i].aufl ? ' <span class="ls-aufl">' + satz(aufgaben[i].aufl) + '</span>' : ''); setzen(tx_); }
    function zeigen(){
      if (i >= n){
        var k = anzahl();
        ok.textContent = ''; box.classList.remove('geloest'); sim.verb = {}; sim.aufgabe = null;
        if (k === n){ nr.textContent = '✓'; tx_.innerHTML = 'Alle ' + n + ' Aufgaben gelöst — weiter mit ' + (sim.danach || 'dem Kontrollclip') + '.'; bt.textContent = 'nochmals'; bv.hidden = true; box.classList.add('fertig'); }
        else { nr.textContent = k + '/' + n; tx_.innerHTML = k + ' von ' + n + ' gelöst, ' + (n - k) + ' übersprungen.'; bt.textContent = 'zu den offenen ▶'; bv.hidden = false; box.classList.remove('fertig'); }
        if (sim.ende) sim.ende();
        return;
      }
      box.classList.remove('fertig'); bv.hidden = true;
      nr.textContent = (i + 1) + '/' + n; sim.aufgabe = i; text();
      if (aufgaben[i].setup) aufgaben[i].setup(sim);
      pruefen();
    }
    function pruefen(){
      if (i >= n) return;
      var vorher = !!erledigt[i], gut = !!aufgaben[i].ok(sim.zustand());
      if (gut) erledigt[i] = true;
      sim.verb = erledigt[i] ? {} : (aufgaben[i].verb || {});
      ok.textContent = erledigt[i] ? '✓' : '';
      bt.textContent = erledigt[i] ? 'Nächste ▶' : 'überspringen';
      box.classList.toggle('geloest', !!erledigt[i]);
      if (erledigt[i] && !vorher && aufgaben[i].aufl) text();
    }
    // Beim Wechsel alles auf den Startwert, sonst erfüllt der Endzustand der vorigen Aufgabe die nächste schon.
    function gehe(j){
      i = j;
      fig.querySelectorAll('input[type=range]').forEach(function(inp){ inp.value = inp.defaultValue; });
      fig.querySelectorAll('input[type=checkbox]').forEach(function(inp){ inp.checked = inp.defaultChecked; });
      fig.querySelectorAll('select').forEach(function(s){ s.selectedIndex = 0; });
      fig.querySelectorAll('input[type=text]').forEach(function(inp){ inp.value = ''; });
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
  /* Wert der Live-Zeile: «?» solange die Aufgabe ihn verbirgt. */
  function lv(sim, name, text){ return sim.verb && sim.verb[name] ? '<span class="lv-frage">?</span>' : text; }
