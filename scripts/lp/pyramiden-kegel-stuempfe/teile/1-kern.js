<script>
/* Leitprogramm Pyramiden, Kegel und Stümpfe (Schwerpunktfach 4.2b) — fünf Simulationen mit Aufgabenleiste (Pyramide
   mit Stützdreiecken, Treppenkörper «ein Drittel», Kegel mit abrollendem Mantel, Köpfen mit dem Faktor k, Kegelstumpf
   mit Ergänzungskegel) und zwölf Übungstypen mit Rückmeldung. Aufgabenleiste, Übungsgerüst und Raumkern wie im
   Leitprogramm Prismen und Zylinder (scripts/lp/prismen-zylinder/teile/); neu ist der Körper «spitz» (Pyramide, Kegel
   und ihre Stümpfe; dieselbe Rechnung wie scripts/lp/pyramiden-kegel-stuempfe/raum.py).
   Gebaut aus scripts/lp/pyramiden-kegel-stuempfe/teile/*.js (seite.py fügt sie zusammen).
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Grundfläche, Grundkante a, Radius r · grün = die Körperhöhe h ·
   orange = Mantel, Seitenhöhe h_s und Mantellinie m · Tinte = die Seitenkante s · rot = Fehler. */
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
  function vieleck(n, r){
    var aus = [], w0 = -90 - 180 / n;
    for (var i = 0; i < n; i++) aus.push([r * Math.cos(rad(w0 + 360 * i / n)), r * Math.sin(rad(w0 + 360 * i / n))]);
    return aus;
  }
  function umkreis(n, a){ return a / (2 * Math.sin(Math.PI / n)); }
  /* Prisma über dem Vieleck G (gegen den Uhrzeigersinn), Höhe h, Deckfläche um v verschoben. F[0] Boden, F[1] Deckel. */
  function prisma(G, h, v, z0){
    v = v || [0, 0]; z0 = z0 || 0;
    var n = G.length, E = [], F = [[], []], i;
    for (i = 0; i < n; i++) E.push([G[i][0], G[i][1], z0]);
    for (i = 0; i < n; i++) E.push([G[i][0] + v[0], G[i][1] + v[1], z0 + h]);
    for (i = n - 1; i >= 0; i--) F[0].push(i);
    for (i = 0; i < n; i++) F[1].push(n + i);
    for (i = 0; i < n; i++) F.push([i, (i + 1) % n, n + (i + 1) % n, n + i]);
    return { E: E, F: F, n: n };
  }
  /* Spitzer Körper oder Stumpf über dem Vieleck G: Die Deckfläche ist G, mit q gestreckt (q = 0: Spitze), in der Höhe h
     über z0. F[0] Boden, F[1] Deckfläche (bei q = 0 leer), F[2…] Seitenflächen (Dreiecke oder Trapeze). */
  function spitz(G, h, q, z0){
    q = q || 0; z0 = z0 || 0;
    var n = G.length, E = [], F = [[], []], i;
    for (i = 0; i < n; i++) E.push([G[i][0], G[i][1], z0]);
    for (i = n - 1; i >= 0; i--) F[0].push(i);
    if (q > 0){
      for (i = 0; i < n; i++) E.push([q * G[i][0], q * G[i][1], z0 + h]);
      for (i = 0; i < n; i++) F[1].push(n + i);
      for (i = 0; i < n; i++) F.push([i, (i + 1) % n, n + (i + 1) % n, n + i]);
    } else {
      E.push([0, 0, z0 + h]);
      for (i = 0; i < n; i++) F.push([i, (i + 1) % n, n]);
    }
    return { E: E, F: F, n: n, spitze: !(q > 0) };
  }
  /* Welche Flächen zeigen zum Betrachter, welche Kanten sind sichtbar? */
  function sichtbar(K, si){
    return K.F.map(function(f){
      if (f.length < 3) return false;   // leere Deckfläche eines spitzen Körpers
      var a = K.E[f[0]], b = K.E[f[1]], c = K.E[f[2]];
      var u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
      var nn = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
      return nn[0] * si.d[0] + nn[1] * si.d[1] + nn[2] * si.d[2] > 1e-9;
    });
  }
  function kanten(K, vis){
    var M = {}, aus = [];
    K.F.forEach(function(f, fi){
      for (var u = 0; u < f.length; u++){
        var i = f[u], j = f[(u + 1) % f.length], s = Math.min(i, j) + '-' + Math.max(i, j);
        if (!M[s]){ M[s] = { i: Math.min(i, j), j: Math.max(i, j), v: [] }; aus.push(M[s]); }
        M[s].v.push(vis[fi]);
      }
    });
    aus.forEach(function(k){ k.sichtbar = k.v.some(Boolean); });
    return aus;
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
    B.punkt = function(q, kl){ var p = B.xy(q); return el(svg, 'circle', { cx: p[0].toFixed(1), cy: p[1].toFixed(1), r: 3, 'class': kl }); };
    return B;
  }
  /* Konvexen Körper zeichnen. opt: glatt (Kegel, Zylinder: Mantel als eine Fläche), offen (Deckfläche nicht getönt),
     ohne (verdeckte Kanten nicht zeichnen), klasse (Klasse der Seitenflächen statt rk-m). Gilt für Prismen und für
     spitze Körper und Stümpfe (spitz). */
  function koerper(B, K, si, opt){
    opt = opt || {};
    var vis = sichtbar(K, si), n = K.n, P = K.E.map(si.p), i, j;
    function teil(a, b, q){ return [a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q]; }
    function ob(i){ return K.spitze ? n : n + i % n; }
    if (opt.glatt){
      var sb = []; for (i = 0; i < n; i++) if (vis[2 + i]) sb.push(i);
      if (!sb.length){ B.flaeche(K.F[vis[1] ? 1 : 0].map(function(q){ return P[q]; }), 'rk-g'); return P; }
      var start = sb[0]; sb.forEach(function(q){ if (sb.indexOf((q - 1 + n) % n) < 0) start = q; });
      var unten = [], oben = [], verd = [];
      for (j = 0; j <= sb.length; j++){ unten.push(P[(start + j) % n]); oben.push(P[ob(start + j)]); }
      for (j = sb.length; j <= n; j++) verd.push(P[(start + j) % n]);
      if (vis[0]) B.flaeche(K.F[0].map(function(q){ return P[q]; }), 'rk-g');
      else if (!opt.ohne && sb.length < n) B.zug(verd, 'rk-v');
      // flacher Kegel von oben gesehen: Der ganze Mantel ist sichtbar, es gibt keine Umrisslinien zur Spitze
      B.flaeche(K.spitze ? (sb.length === n ? unten.slice(0, n) : unten.concat([P[n]])) : unten.concat(oben.slice().reverse()), opt.klasse || 'rk-m');
      if (vis[1]) B.flaeche(K.F[1].map(function(q){ return P[q]; }), opt.offen ? 'rk-offen' : 'rk-g');
      return P;
    }
    if (vis[0]) B.flaeche(K.F[0].map(function(q){ return P[q]; }), 'rk-g rk-ohne');
    for (i = 0; i < n; i++) if (vis[2 + i]) B.flaeche(K.F[2 + i].map(function(q){ return P[q]; }), (opt.klasse || 'rk-m') + ' rk-ohne');
    if (vis[1]) B.flaeche(K.F[1].map(function(q){ return P[q]; }), 'rk-g rk-ohne');
    var ka = kanten(K, vis);
    if (!opt.ohne) ka.forEach(function(k){ if (!k.sichtbar) B.linie(P[k.i], P[k.j], 'rk-v'); });
    ka.forEach(function(k){ if (k.sichtbar) B.linie(P[k.i], P[k.j], 'rk-k'); });
    return P;
  }

  /* ---------- Aufgabenleiste (wie in den anderen Leitprogrammen) ----------
     Eine Aufgabe nach der anderen; ✓ sobald der Zustand stimmt. «überspringen» geht immer.
     aufl: Antwort auf eine Frage der Aufgabe, erscheint nach dem ✓. verb: Grössen, die die Live-Zeile bis zum ✓
     als «?» zeigt (sim.verb). */
  function Leiste(fig, aufgaben, sim){
    var box = fig.querySelector('.leiste'); if (!box) return function(){};
    var n = aufgaben.length, i = 0, erledigt = {};
    box.innerHTML = '<span class="ls-nr"></span><span class="ls-text"></span><span class="ls-ok" aria-live="polite"></span><button type="button" class="ls-weiter"></button><button type="button" class="ls-neu" hidden>von vorn</button>';
    var nr = box.querySelector('.ls-nr'), tx_ = box.querySelector('.ls-text'), ok = box.querySelector('.ls-ok'),
        bt = box.querySelector('.ls-weiter'), bv = box.querySelector('.ls-neu');
    sim.verb = {};
    function anzahl(){ var k = 0; for (var j = 0; j < n; j++) if (erledigt[j]) k++; return k; }
    function offen(ab){ for (var j = ab; j < n; j++) if (!erledigt[j]) return j; return n; }
    function text(){ tx_.innerHTML = aufgaben[i].text + (erledigt[i] && aufgaben[i].aufl ? ' <span class="ls-aufl">' + aufgaben[i].aufl + '</span>' : ''); setzen(tx_); }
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
