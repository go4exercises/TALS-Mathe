<script>
/* Leitprogramm Diagramme — fünf Simulationen mit Aufgabenleiste (vom Zählen zum Diagramm, Klassen bilden, Form einer
   Verteilung, ein Wert im Boxplot, Punktwolke) und zehn Übungen mit Rückmeldung. Aufgabenleiste und Übungsgerüst
   wie in den anderen Leitprogrammen (scripts/lp/datenanalyse-grundlagen/seite.js). Begriffe und Notation wie auf
   der Themenseite 4.2: absolute und relative Häufigkeit, Klassen [a; b[, Faustregel Wurzel aus n, Quartile als
   Mediane der Hälften, Schiefe nach der Seite des Schwanzes.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = die Daten (Balken, Punkte, Box, der eigene Wert) ·
   orange = was eingestellt wird (Regler, Klassengrenzen) · grün = Ergebnis (Median) · rot = Täuschung, Fehler.
   Zahlen mit Dezimalpunkt. Die Sperrliste SPERRE setzt seite.py ein (Platzhalter unten). */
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
  function nb(s){ return '<span class="nb">' + s + '</span>'; }
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  function gl(a, b){ return Math.abs(a - b) < 1e-9; }
  function leeren(e){ while (e.firstChild) e.removeChild(e.firstChild); }
  function aufst(l){ return l.slice().sort(function(a, b){ return a - b; }); }

  /* Zahl lesen: -3, 0.5, 1/2; ein Dezimalkomma wird verstanden (und angemerkt), ein Prozentzeichen überlesen. */
  function zahl(s){
    var komma = /\d,\d/.test(s);
    s = String(s).trim().replace(/\u2212/g, '-').replace(/(\d),(\d)/g, '$1.$2').replace(/\s+/g, '').replace(/%$/, '').replace(/^\+/, '');
    if (!s) return { wert: NaN, leer: true };
    var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(-?\d+(?:\.\d+)?)$/);
    if (m) return { wert: parseFloat(m[1]) / parseFloat(m[2]), komma: komma };
    return { wert: /^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN, komma: komma };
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
      // Fragt die Aufgabe etwas, das die Simulation nicht zeigt, steht die Antwort nach dem ✓ da (Feld danach).
      if (erledigt[i] && aufgaben[i].danach && !tx.querySelector('.ls-danach')) tx.insertAdjacentHTML('beforeend', ' <span class="ls-danach">' + aufgaben[i].danach + '</span>');
      bt.textContent = erledigt[i] ? 'Nächste ▶' : 'überspringen';
      box.classList.toggle('geloest', !!erledigt[i]);
    }
    // Beim Wechsel alles auf den Startwert, sonst erfüllt der Endzustand der vorigen Aufgabe die
    // nächste schon (HOWTO §15). Auswahllisten und Reglergrenzen stellt sim.aufraeumen zurück.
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

  /* ---------- Bilder als SVG-Text (Übungen und Aufgaben) ----------
     Dieselben Zeichner für die Zufallsübungen (Bild im Aufgabentext) und für die festen Bilder der Kapitelaufgaben
     (<span class="bildchen" data-art="…">, unten gefüllt). Farben über Klassen, damit Hell und Dunkel stimmen. */
  function histoSvg(werte, opt){
    opt = opt || {};
    var n = werte.length, B = opt.breit || 220, H = opt.hoch || 120, l = 26, u = opt.grenzen || opt.namen ? 30 : 12, o = 8, r = 6;
    var max = Math.max.apply(null, werte), schritt = opt.schritt || (max <= 6 ? 1 : max <= 12 ? 2 : max <= 20 ? 4 : max <= 40 ? 10 : 20), top = Math.ceil(max / schritt) * schritt;
    var w = (B - l - r) / n, h = H - u - o, s = '<svg class="bildsvg" viewBox="0 0 ' + B + ' ' + H + '" role="img" aria-label="' + (opt.label || 'Histogramm') + '">';
    function Y(v){ return (o + h - h * v / top).toFixed(1); }
    if (opt.fein) for (var vf = 0; vf <= top; vf += opt.fein) if (vf % schritt) s += '<line class="b-gitter fein" x1="' + l + '" x2="' + (B - r) + '" y1="' + Y(vf) + '" y2="' + Y(vf) + '"/>';
    for (var v = 0; v <= top; v += schritt)
      s += '<line class="b-gitter" x1="' + l + '" x2="' + (B - r) + '" y1="' + Y(v) + '" y2="' + Y(v) + '"/><text class="b-zahl" x="' + (l - 4) + '" y="' + (+Y(v) + 3) + '" text-anchor="end">' + v + '</text>';
    werte.forEach(function(c, i){
      var lu = opt.luecke ? w * 0.14 : 0;
      if (c > 0) s += '<rect class="b-balken" x="' + (l + i * w + lu).toFixed(1) + '" y="' + Y(c) + '" width="' + (w - 2 * lu).toFixed(1) + '" height="' + (h * c / top).toFixed(1) + '"/>';
      if (opt.namen) s += '<text class="b-zahl" x="' + (l + (i + 0.5) * w).toFixed(1) + '" y="' + (o + h + 11) + '" text-anchor="middle">' + opt.namen[i] + '</text>';
    });
    if (opt.grenzen) opt.grenzen.forEach(function(g, i){ s += '<text class="b-zahl" x="' + (l + i * w).toFixed(1) + '" y="' + (o + h + 11) + '" text-anchor="middle">' + g + '</text>'; });
    if (opt.name) s += '<text class="b-zahl" x="' + (B - r) + '" y="' + (H - 4) + '" text-anchor="end">' + opt.name + '</text>';
    s += '<line class="b-achse" x1="' + l + '" x2="' + (B - r) + '" y1="' + (o + h) + '" y2="' + (o + h) + '"/><line class="b-achse" x1="' + l + '" x2="' + l + '" y1="' + o + '" y2="' + (o + h) + '"/>';
    return s + '</svg>';
  }
  /* kaesten: [[min, q1, med, q3, max, Name?], …] übereinander über einer Achse amin … amax mit Schritt */
  function boxSvg(kaesten, amin, amax, schritt, opt){
    opt = opt || {};
    var B = opt.breit || 260, zh = 30, l = kaesten[0][5] ? 22 : 12, r = 12, H = 10 + kaesten.length * zh + (opt.name ? 34 : 24);
    function X(v){ return (l + (B - l - r) * (v - amin) / (amax - amin)).toFixed(1); }
    var s = '<svg class="bildsvg" viewBox="0 0 ' + B + ' ' + H + '" role="img" aria-label="' + (opt.label || 'Boxplot') + '">', ya = 10 + kaesten.length * zh;
    kaesten.forEach(function(k, i){
      var y = 10 + i * zh + zh / 2 - 2, cl = i === 1 ? ' zwei' : '';
      if (k[5]) s += '<text class="b-name' + cl + '" x="4" y="' + (y + 4) + '">' + k[5] + '</text>';
      s += '<line class="b-box' + cl + '" x1="' + X(k[0]) + '" x2="' + X(k[1]) + '" y1="' + y + '" y2="' + y + '"/><line class="b-box' + cl + '" x1="' + X(k[3]) + '" x2="' + X(k[4]) + '" y1="' + y + '" y2="' + y + '"/>';
      s += '<line class="b-box' + cl + '" x1="' + X(k[0]) + '" x2="' + X(k[0]) + '" y1="' + (y - 5) + '" y2="' + (y + 5) + '"/><line class="b-box' + cl + '" x1="' + X(k[4]) + '" x2="' + X(k[4]) + '" y1="' + (y - 5) + '" y2="' + (y + 5) + '"/>';
      s += '<rect class="b-box b-kasten' + cl + '" x="' + X(k[1]) + '" y="' + (y - 9) + '" width="' + (X(k[3]) - X(k[1])).toFixed(1) + '" height="18"/>';
      s += '<line class="b-median" x1="' + X(k[2]) + '" x2="' + X(k[2]) + '" y1="' + (y - 9) + '" y2="' + (y + 9) + '"/>';
    });
    s += '<line class="b-achse" x1="' + (l - 6) + '" x2="' + (B - r + 6) + '" y1="' + ya + '" y2="' + ya + '"/>';
    var kl = opt.klein || schritt;
    for (var v = amin; v <= amax + 1e-9; v += kl){
      var gross = Math.abs(v / schritt - Math.round(v / schritt)) < 1e-9;
      s += '<line class="b-achse" x1="' + X(v) + '" x2="' + X(v) + '" y1="' + (ya - (gross ? 3 : 2)) + '" y2="' + (ya + (gross ? 3 : 2)) + '"/>';
      if (gross) s += '<text class="b-zahl" x="' + X(v) + '" y="' + (ya + 13) + '" text-anchor="middle">' + z(v) + '</text>';
    }
    if (opt.name) s += '<text class="b-zahl" x="' + (B - r + 6) + '" y="' + (ya + 26) + '" text-anchor="end">' + opt.name + '</text>';
    return s + '</svg>';
  }
  /* punkte: [[x, y], …]; achsen: {x:[min,max,schritt], y:[…], xn, yn}; marke: Index eines hervorgehobenen Punkts */
  function wolkeSvg(punkte, a, opt){
    opt = opt || {};
    var B = opt.breit || 220, H = opt.hoch || 170, l = a.y ? 34 : 14, u = a.x ? 30 : 14, o = a.yn ? 16 : 8, r = 10;
    var xr = a.x || [0, 10, 0], yr = a.y || [0, 10, 0];
    function X(v){ return (l + (B - l - r) * (v - xr[0]) / (xr[1] - xr[0])).toFixed(1); }
    function Y(v){ return (H - u - (H - u - o) * (v - yr[0]) / (yr[1] - yr[0])).toFixed(1); }
    var s = '<svg class="bildsvg" viewBox="0 0 ' + B + ' ' + H + '" role="img" aria-label="' + (opt.label || 'Streudiagramm') + '">', v;
    if (a.x) for (v = xr[0]; v <= xr[1] + 1e-9; v += xr[2]) s += '<line class="b-gitter" x1="' + X(v) + '" x2="' + X(v) + '" y1="' + o + '" y2="' + (H - u) + '"/><text class="b-zahl" x="' + X(v) + '" y="' + (H - u + 11) + '" text-anchor="middle">' + z(v) + '</text>';
    if (a.y) for (v = yr[0]; v <= yr[1] + 1e-9; v += yr[2]) s += '<line class="b-gitter" x1="' + l + '" x2="' + (B - r) + '" y1="' + Y(v) + '" y2="' + Y(v) + '"/><text class="b-zahl" x="' + (l - 4) + '" y="' + (+Y(v) + 3) + '" text-anchor="end">' + z(v) + '</text>';
    s += '<line class="b-achse" x1="' + l + '" x2="' + (B - r) + '" y1="' + (H - u) + '" y2="' + (H - u) + '"/><line class="b-achse" x1="' + l + '" x2="' + l + '" y1="' + o + '" y2="' + (H - u) + '"/>';
    if (a.xn) s += '<text class="b-zahl" x="' + (B - r) + '" y="' + (H - 4) + '" text-anchor="end">' + a.xn + '</text>';
    if (a.yn) s += '<text class="b-zahl" x="4" y="9">' + a.yn + '</text>';
    punkte.forEach(function(p, i){ s += '<circle class="b-punkt' + (i === opt.marke ? ' marke' : '') + '" cx="' + X(p[0]) + '" cy="' + Y(p[1]) + '" r="' + (i === opt.marke ? 4 : 3) + '"/>'; });
    return s + '</svg>';
  }
  document.querySelectorAll('.bildchen').forEach(function(b){
    var d = JSON.parse(b.getAttribute('data-d')), art = b.getAttribute('data-art');
    b.innerHTML = art === 'histo' ? histoSvg(d.w, d) : art === 'box' ? boxSvg(d.k, d.a[0], d.a[1], d.a[2], d) : wolkeSvg(d.p, d.a, d);
  });

  /* Gipfel zählen: eine Klasse (oder ein Plateau gleich hoher Klassen), die höher ist als beide Nachbarn */
  function gipfel(l){
    var k = 0, i = 0, n = l.length;
    while (i < n){
      var j = i; while (j + 1 < n && l[j + 1] === l[i]) j++;
      if (l[i] > 0 && (i === 0 || l[i - 1] < l[i]) && (j === n - 1 || l[j + 1] < l[i])) k++;
      i = j + 1;
    }
    return k;
  }
  /* Fünf Kennzahlen wie auf der Themenseite: Quartile als Mediane der Hälften, bei ungeradem n ohne den Median */
  function med(l){ var k = l.length; return k % 2 ? l[(k - 1) / 2] : (l[k / 2 - 1] + l[k / 2]) / 2; }
  function fuenf(l){ var s = aufst(l), h = Math.floor(s.length / 2); return [s[0], med(s.slice(0, h)), med(s), med(s.slice(s.length - h)), s[s.length - 1]]; }
  function wertAn(fig, p, text){ fig.querySelector('input[data-p="' + p + '"]').parentNode.querySelector('.sl-val').textContent = text; }

  /* ---------- Kapitel 1: Vom Zählen zum Diagramm ----------
     Verkehrsmittel wie im Einführungsclip: Bus 8, Zug 6, zu Fuss 2 fest, Velo am Regler h (Start 4, n = 20).
     Links das Balkendiagramm, rechts das Kuchendiagramm. Zweiter Regler: Wert, bei dem die Hochachse beginnt
     (Start 0). Die Anzeige nennt nur die absoluten Häufigkeiten und n — Anteile und Winkel rechnest du selbst. */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var svg = fig.querySelector('svg'), hr = fig.querySelector('input[data-p="h"]'), ar = fig.querySelector('input[data-p="a"]');
    var NAMEN = ['Bus', 'Zug', 'Velo', 'zu Fuss'], bewegt = {}, pruefen = function(){};
    hr.addEventListener('input', function(){ bewegt.h = true; zeichnen(); });
    ar.addEventListener('input', function(){ bewegt.a = true; zeichnen(); });
    function zust(){
      var h = +hr.value, a = +ar.value;
      wertAn(fig, 'h', h); wertAn(fig, 'a', z(a));
      return { h: h, a: a, n: 16 + h, w: [8, 6, h, 2], bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; } };
    function zeichnen(){
      var s = zust(), top = Math.max(8, s.h), schritt = top > 8 ? 4 : 2, i, v;
      top = Math.ceil(top / schritt) * schritt;
      leeren(svg);
      var l = 30, r = 196, o = 24, u = 176, H = u - o;
      function Y(v){ return u - H * (v - s.a) / (top - s.a); }
      for (v = 0; v <= top; v++){
        if (v < s.a) continue;
        el(svg, 'line', { x1: l, x2: r, y1: Y(v), y2: Y(v), 'class': 'b-gitter' + (v % schritt ? ' fein' : '') });
        if (v % schritt === 0 && (s.a === 0 || v - s.a >= 1)) el(svg, 'text', { x: l - 5, y: Y(v) + 3, 'text-anchor': 'end', 'class': 'b-zahl' }, String(v));
      }
      if (s.a % 1 || s.a % schritt) el(svg, 'text', { x: l - 5, y: u + 3, 'text-anchor': 'end', 'class': 'b-zahl' }, z(s.a));
      if (s.a) el(svg, 'circle', { cx: l - 9, cy: u, r: 9, 'class': 'b-warnring' });
      var w = (r - l) / 4;
      for (i = 0; i < 4; i++){
        el(svg, 'rect', { x: l + i * w + 7, y: Y(s.w[i]), width: w - 14, height: u - Y(s.w[i]), 'class': 'b-balken' + (i === 2 ? ' wahl' : '') });
        el(svg, 'text', { x: l + (i + 0.5) * w, y: u + 13, 'text-anchor': 'middle', 'class': 'b-zahl' + (i === 2 ? ' wahl' : '') }, NAMEN[i]);
      }
      el(svg, 'line', { x1: l, x2: r, y1: u, y2: u, 'class': 'b-achse' }); el(svg, 'line', { x1: l, x2: l, y1: o - 6, y2: u, 'class': 'b-achse' });
      el(svg, 'text', { x: l - 22, y: 9, 'class': 'b-zahl' }, 'Anzahl');
      // Kuchen: im Uhrzeigersinn ab 12 Uhr
      var cx = 278, cy = 100, R = 52, w0 = -Math.PI / 2;
      for (i = 0; i < 4; i++){
        var w1 = w0 + 2 * Math.PI * s.w[i] / s.n, gross = w1 - w0 > Math.PI ? 1 : 0;
        if (s.w[i] > 0) el(svg, 'path', { d: 'M' + cx + ' ' + cy + ' L' + (cx + R * Math.cos(w0)).toFixed(2) + ' ' + (cy + R * Math.sin(w0)).toFixed(2) + ' A' + R + ' ' + R + ' 0 ' + gross + ' 1 ' + (cx + R * Math.cos(w1)).toFixed(2) + ' ' + (cy + R * Math.sin(w1)).toFixed(2) + ' Z', 'class': 'b-sektor s' + i + (i === 2 ? ' wahl' : '') });
        var wm = (w0 + w1) / 2;
        if (s.w[i] > 0) el(svg, 'text', { x: cx + (R + 7) * Math.cos(wm), y: cy + (R + 10) * Math.sin(wm) + 3, 'text-anchor': Math.cos(wm) > 0.25 ? 'start' : Math.cos(wm) < -0.25 ? 'end' : 'middle', 'class': 'b-zahl' + (i === 2 ? ' wahl' : '') }, NAMEN[i]);
        w0 = w1;
      }
      fig.querySelector('[data-rolle="formel"]').innerHTML = nb('Bus 8') + '; ' + nb('Zug 6') + '; ' + nb(sp('tx-orange', 'Velo ' + s.h)) + '; ' + nb('zu Fuss 2') + '; ' + nb('\u2003n = ' + s.n)
        + (s.a ? '<br>' + sp('tx-rot', 'Die Hochachse beginnt bei ' + z(s.a) + ', nicht bei 0.') : '');
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am Regler «Velo» und beobachte, wie sich Balken und Sektor verändern.', ok: function(s){ return s.bewegt.h; } },
      { text: 'Stell «Velo» so ein, dass die Balken von Velo und Zug gleich hoch sind.', ok: function(s){ return s.h === 6; } },
      { text: 'Velo soll genau ein Drittel aller Antworten ausmachen. Achtung: Mit der Häufigkeit von Velo ändert sich auch \\(n\\).', ok: function(s){ return s.h * 3 === s.n; } },
      { text: 'Der Sektor «Velo» soll genau ein Halbkreis sein.', ok: function(s){ return s.h * 2 === s.n; } },
      { text: 'Die relative Häufigkeit von «Velo» soll \\(36\\,\\%\\) betragen. Rechne zuerst, dann stell ein.', ok: function(s){ return gl(s.h / s.n, 0.36); } },
      { text: 'Der Sektor «Velo» soll einen Winkel von \\(40^\\circ\\) bekommen.', ok: function(s){ return gl(s.h / s.n * 360, 40); } },
      { text: 'Lass «Velo» auf 4 und stell den Achsenanfang auf 1. Bus ist 4-mal so häufig wie zu Fuss: Wievielmal so hoch sieht sein Balken jetzt aus?', danach: 'Antwort: 7-mal so hoch (7 Einheiten gegen 1), obwohl Bus nur 4-mal so häufig ist.', ok: function(s){ return s.h === 4 && s.a === 1; } },
      { text: 'Stell den Achsenanfang so ein, dass der Balken «Bus» 13-mal so hoch aussieht wie der Balken «zu Fuss».', ok: function(s){ return gl((8 - s.a) / (2 - s.a), 13); } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Klassen bilden ----------
     Die 60 Körpergrössen der Themenseite (Animation «Klassenbreite»): 59 fest, ein Wert (blau) am Regler w
     (157 … 183, Start 172). Regler b: Klassenbreite 1, 2, 3, 4, 5, 10 oder 15 cm (Start 2). Die erste Klasse
     beginnt beim grössten Vielfachen der Breite, das höchstens 156 ist. */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var svg = fig.querySelector('svg'), br = fig.querySelector('input[data-p="b"]'), wr = fig.querySelector('input[data-p="w"]');
    var FEST = [156, 158, 158, 159, 159, 160, 161, 161, 161, 161, 162, 163, 163, 163, 164, 164, 164, 165, 165, 166, 166, 166, 166, 166, 167, 167,
                167, 168, 168, 168, 168, 168, 168, 169, 169, 170, 170, 170, 171, 172, 172, 172, 172, 172, 173, 174, 174, 174, 175, 176, 176,
                176, 177, 178, 178, 179, 181, 182, 184];
    var BREITEN = [1, 2, 3, 4, 5, 10, 15], bewegt = {}, pruefen = function(){};
    br.addEventListener('input', function(){ bewegt.b = true; zeichnen(); });
    wr.addEventListener('input', function(){ bewegt.w = true; zeichnen(); });
    function zust(){
      var b = BREITEN[+br.value], w = +wr.value, von = Math.floor(156 / b) * b, k = Math.floor((184 - von) / b) + 1, c = [], i;
      for (i = 0; i < k; i++) c.push(0);
      FEST.concat([w]).forEach(function(v){ c[Math.floor((v - von) / b)]++; });
      var kw = Math.floor((w - von) / b);
      wertAn(fig, 'b', b + ' cm'); wertAn(fig, 'w', w + ' cm');
      return { b: b, w: w, von: von, k: k, c: c, kw: kw, u: von + kw * b, leer: c.filter(function(v){ return v === 0; }).length,
               max: Math.max.apply(null, c), bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; } };
    function zeichnen(){
      var s = zust(), l = 30, r = 350, o = 22, u = 150, H = u - o, i, v;
      var schritt = s.max <= 8 ? 2 : s.max <= 20 ? 5 : 10, top = Math.ceil(s.max / schritt) * schritt;
      var x0 = 150, x1 = 195;                                    // feste Zahlenachse 150 … 195 cm
      function X(v){ return l + (r - l) * (v - x0) / (x1 - x0); }
      function Y(v){ return u - H * v / top; }
      leeren(svg);
      for (v = 0; v <= top; v += schritt){
        el(svg, 'line', { x1: l, x2: r, y1: Y(v), y2: Y(v), 'class': 'b-gitter' });
        el(svg, 'text', { x: l - 5, y: Y(v) + 3, 'text-anchor': 'end', 'class': 'b-zahl' }, String(v));
      }
      for (i = 0; i < s.k; i++){
        var a = s.von + i * s.b;
        if (s.c[i]) el(svg, 'rect', { x: X(a), y: Y(s.c[i]), width: X(a + s.b) - X(a), height: u - Y(s.c[i]), 'class': 'b-balken' + (i === s.kw ? ' aktiv' : '') });
      }
      el(svg, 'line', { x1: l, x2: r, y1: u, y2: u, 'class': 'b-achse' }); el(svg, 'line', { x1: l, x2: l, y1: o - 4, y2: u, 'class': 'b-achse' });
      for (i = 0; i <= s.k; i++){                               // Klassengrenzen orange
        var g = s.von + i * s.b;
        el(svg, 'line', { x1: X(g), x2: X(g), y1: u - 3, y2: u + 5, 'class': 'b-grenze' });
        if (s.b >= 4 || (s.b >= 2 && g % 10 === 0) || g % 10 === 0 && s.b === 1) el(svg, 'text', { x: X(g), y: u + 15, 'text-anchor': 'middle', 'class': 'b-zahl grenze' }, String(g));
      }
      el(svg, 'path', { d: 'M' + X(s.w) + ' ' + (u + 19) + ' l-5 9 h10 Z', 'class': 'b-wert' });
      el(svg, 'text', { x: X(s.w), y: u + 38, 'text-anchor': 'middle', 'class': 'b-zahl wert' }, String(s.w));
      el(svg, 'text', { x: r, y: u + 51, 'text-anchor': 'end', 'class': 'b-zahl' }, 'Körpergrösse [cm]');
      el(svg, 'text', { x: l - 22, y: 9, 'class': 'b-zahl' }, 'Anzahl');
      fig.querySelector('[data-rolle="formel"]').innerHTML = nb('n = 60') + '; ' + nb(sp('tx-orange', 'Breite ' + s.b + ' cm') + ': ' + s.k + ' Klassen') + '; '
        + nb(sp('tx-blau', 'Wert ' + s.w) + ' liegt in') + ' ' + nb('\\([' + s.u + ';\\,' + (s.u + s.b) + (s.kw === s.k - 1 ? ']' : '[') + '\\)') + ' ' + nb('(' + s.c[s.kw] + (s.c[s.kw] === 1 ? ' Wert)' : ' Werte)'));
      setzen(fig.querySelector('[data-rolle="formel"]'));
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am Regler «Klassenbreite» und beobachte, wie sich das Histogramm verändert.', ok: function(s){ return s.bewegt.b; } },
      { text: 'Stell die Klassenbreite so ein, dass genau 6 Klassen entstehen.', ok: function(s){ return s.k === 6; } },
      { text: 'Die Faustregel schlägt für 60 Werte etwa 8 Klassen vor. Stell die Klassenbreite ein, die dazu passt.', ok: function(s){ return s.k === 8; } },
      { text: 'Klassenbreite 5 cm: Schieb den blauen Wert so weit nach rechts wie möglich, ohne dass er die Klasse \\([165;\\,170[\\) verlässt.', ok: function(s){ return s.b === 5 && s.w === 169; } },
      { text: 'Klassenbreite 5 cm: Stell den blauen Wert genau auf die Grenze 170. Zu welcher Klasse zählt er?', danach: 'Antwort: zur Klasse, die bei 170 beginnt. Die untere Grenze gehört dazu, die obere nicht.', ok: function(s){ return s.b === 5 && s.w === 170; } },
      { text: 'Stell die Klassenbreite so ein, dass mindestens eine Klasse leer bleibt. Was zeigt das Histogramm dann noch?', danach: 'Antwort: nur noch einzelne Zacken. Die Form der Verteilung ist nicht mehr zu erkennen.', ok: function(s){ return s.leer > 0; } },
      { text: 'Jetzt das andere Extrem: Mehr als die Hälfte aller Werte soll in einer einzigen Klasse liegen (genau die Hälfte reicht nicht).', ok: function(s){ return s.max > 30; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Die Form einer Verteilung ----------
     Punktzahlen einer Prüfung in neun Klassen [0; 10[ … [80; 90[. «Eine Gruppe»: Regler p legt die Klasse des Gipfels
     fest (2 … 8, Start 4); je weiter der Gipfel am Rand, desto länger der Schwanz auf der anderen Seite. «Zwei
     Gruppen» (Schalter): zwei gleiche Gruppen, Regler d ist der Abstand ihrer Gipfel in Klassen (0 … 6, Start 0).
     Die Höhen stehen als Tabellen hier (in seite.py nachgerechnet). Die Anzeige nennt die Form nicht. */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var svg = fig.querySelector('svg'), pr = fig.querySelector('input[data-p="p"]'), dr = fig.querySelector('input[data-p="d"]'),
        zw = fig.querySelector('.sim-schalter input');
    var EINE = { 2: [3, 12, 10, 8, 6, 4, 3, 2, 1], 3: [1, 6, 12, 10, 8, 6, 4, 2, 1], 4: [1, 4, 9, 12, 10, 7, 5, 2, 1], 5: [1, 3, 6, 10, 12, 10, 6, 3, 1] };
    [6, 7, 8].forEach(function(p){ EINE[p] = EINE[10 - p].slice().reverse(); });
    var HUEGEL = [1, 4, 8, 4, 1], bewegt = {}, pruefen = function(){};
    function zwei(d){
      var c = [0, 0, 0, 0, 0, 0, 0, 0, 0], li = 5 - Math.floor(d / 2);
      [li, li + d].forEach(function(m){ HUEGEL.forEach(function(h, j){ var i = m - 3 + j; if (i >= 0 && i < 9) c[i] += h; }); });
      return c;
    }
    pr.addEventListener('input', function(){ bewegt.p = true; zeichnen(); });
    dr.addEventListener('input', function(){ bewegt.d = true; zeichnen(); });
    zw.addEventListener('change', function(){ bewegt.z = true; zeichnen(); });
    function zust(){
      var p = +pr.value, d = +dr.value, z2 = zw.checked, c = z2 ? zwei(d) : EINE[p];
      pr.closest('.sl-row').hidden = z2; dr.closest('.sl-row').hidden = !z2;
      wertAn(fig, 'p', 'Klasse ' + p); wertAn(fig, 'd', d + (d === 1 ? ' Klasse' : ' Klassen'));
      return { p: p, d: d, zwei: z2, c: c, gipfel: gipfel(c), n: c.reduce(function(a, b){ return a + b; }, 0), bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; } };
    function zeichnen(){
      var s = zust(), l = 30, r = 350, o = 22, u = 150, H = u - o, top = 16, i, v, w = (r - l) / 9;
      function Y(v){ return u - H * v / top; }
      leeren(svg);
      for (v = 0; v <= top; v += 4){
        el(svg, 'line', { x1: l, x2: r, y1: Y(v), y2: Y(v), 'class': 'b-gitter' });
        el(svg, 'text', { x: l - 5, y: Y(v) + 3, 'text-anchor': 'end', 'class': 'b-zahl' }, String(v));
      }
      for (i = 0; i < 9; i++) if (s.c[i]) el(svg, 'rect', { x: l + i * w, y: Y(s.c[i]), width: w, height: u - Y(s.c[i]), 'class': 'b-balken' });
      el(svg, 'line', { x1: l, x2: r, y1: u, y2: u, 'class': 'b-achse' }); el(svg, 'line', { x1: l, x2: l, y1: o - 4, y2: u, 'class': 'b-achse' });
      for (i = 0; i <= 9; i++) el(svg, 'text', { x: l + i * w, y: u + 13, 'text-anchor': 'middle', 'class': 'b-zahl' }, String(10 * i));
      el(svg, 'text', { x: r, y: u + 28, 'text-anchor': 'end', 'class': 'b-zahl' }, 'Punktzahl');
      el(svg, 'text', { x: l - 22, y: 9, 'class': 'b-zahl' }, 'Anzahl');
      fig.querySelector('[data-rolle="formel"]').innerHTML = nb('n = ' + s.n + ' Punktzahlen') + '; '
        + (s.zwei ? sp('tx-orange', nb('zwei Gruppen,') + ' ' + nb('Abstand ' + s.d + (s.d === 1 ? ' Klasse' : ' Klassen'))) : sp('tx-orange', nb('eine Gruppe,') + ' ' + nb('Gipfel in Klasse ' + s.p)));
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am Regler «Gipfel» und beobachte, wie sich die beiden Seiten des Histogramms verändern.', ok: function(s){ return s.bewegt.p; } },
      { text: 'Stell eine symmetrische Verteilung ein.', ok: function(s){ return s.c.join() === s.c.slice().reverse().join(); } },
      { text: 'Stell eine rechtsschiefe Verteilung ein, deren Schwanz so lang wie möglich ist.', ok: function(s){ return !s.zwei && s.p === 2; } },
      { text: 'Fast alle erreichen viele Punkte, nur einzelne wenige. Stell die passende Form ein. Wie heisst sie?', danach: 'Antwort: linksschief. Der Gipfel liegt rechts, die Verteilung läuft nach links aus.', ok: function(s){ return !s.zwei && s.p >= 6; } },
      { text: 'Schalte «zwei Gruppen» ein und zieh die Gruppen auseinander, bis das Histogramm zwei Gipfel hat.', ok: function(s){ return s.zwei && s.gipfel === 2; } },
      { text: 'Zwei Gruppen: Such den kleinsten Abstand, bei dem das Histogramm noch zwei Gipfel zeigt.', ok: function(s){ return s.zwei && s.d === 2; } },
      { text: 'Zwei Gruppen können sich auch verstecken: Stell einen Abstand grösser als 0 ein, bei dem das Histogramm trotzdem nur einen Gipfel hat.', ok: function(s){ return s.zwei && s.d > 0 && s.gipfel === 1; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4: Ein Wert im Boxplot ----------
     Zehn feste Werte 1; 3; 4; 4; 6; 7; 8; 8; 9; 11 und ein elfter (blau) am Regler w (0 … 14, Start 6). Oben die
     Rangliste, darunter der Boxplot über der Achse 0 … 15. Quartile als Mediane der Hälften (n = 11: ohne den Median). */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var svg = fig.querySelector('svg'), wr = fig.querySelector('input[data-p="w"]');
    var FEST = [1, 3, 4, 4, 6, 7, 8, 8, 9, 11], bewegt = {}, pruefen = function(){};
    wr.addEventListener('input', function(){ bewegt.w = true; bewegt['w' + wr.value] = true; zeichnen(); });
    function zust(){
      var w = +wr.value, l = aufst(FEST.concat([w])), f = fuenf(l);
      wertAn(fig, 'w', w);
      return { w: w, l: l, f: f, mn: f[0], q1: f[1], md: f[2], q3: f[3], mx: f[4], bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; } };
    function zeichnen(){
      var s = zust(), i, ort = s.l.lastIndexOf(s.w), l = 20, r = 340, ya = 132, y = 100;
      function X(v){ return l + (r - l) * v / 15; }
      function K(i){ return 14 + i * 30.5; }
      leeren(svg);
      el(svg, 'text', { x: 14, y: 11, 'class': 'b-zahl links' }, 'Rangliste');
      for (i = 0; i < 11; i++){
        var blau = i === ort;
        el(svg, 'rect', { x: K(i), y: 17, width: 27, height: 26, rx: 3, 'class': 'b-karte' + (blau ? ' blau' : '') });
        el(svg, 'text', { x: K(i) + 13.5, y: 35, 'text-anchor': 'middle', 'class': 'b-kzahl' + (blau ? ' blau' : '') }, String(s.l[i]));
      }
      el(svg, 'rect', { x: K(5) - 2.5, y: 14.5, width: 32, height: 31, rx: 5, 'class': 'b-rahmen' });            // Median: 6. Wert
      el(svg, 'text', { x: K(5) + 13.5, y: 58, 'text-anchor': 'middle', 'class': 'b-zahl gruen' }, 'Median');
      el(svg, 'text', { x: K(2) + 13.5, y: 58, 'text-anchor': 'middle', 'class': 'b-zahl' }, 'untere Hälfte');
      el(svg, 'text', { x: K(8) + 13.5, y: 58, 'text-anchor': 'middle', 'class': 'b-zahl' }, 'obere Hälfte');
      el(svg, 'line', { x1: X(s.mn), x2: X(s.q1), y1: y, y2: y, 'class': 'b-box' }); el(svg, 'line', { x1: X(s.q3), x2: X(s.mx), y1: y, y2: y, 'class': 'b-box' });
      el(svg, 'line', { x1: X(s.mn), x2: X(s.mn), y1: y - 7, y2: y + 7, 'class': 'b-box' }); el(svg, 'line', { x1: X(s.mx), x2: X(s.mx), y1: y - 7, y2: y + 7, 'class': 'b-box' });
      el(svg, 'rect', { x: X(s.q1), y: y - 13, width: X(s.q3) - X(s.q1), height: 26, 'class': 'b-box b-kasten' });
      el(svg, 'line', { x1: X(s.md), x2: X(s.md), y1: y - 13, y2: y + 13, 'class': 'b-median' });
      el(svg, 'line', { x1: l - 8, x2: r + 8, y1: ya, y2: ya, 'class': 'b-achse' });
      for (i = 0; i <= 15; i++){
        el(svg, 'line', { x1: X(i), x2: X(i), y1: ya - 3, y2: ya + 3, 'class': 'b-achse' });
        el(svg, 'text', { x: X(i), y: ya + 14, 'text-anchor': 'middle', 'class': 'b-zahl' }, String(i));
      }
      el(svg, 'path', { d: 'M' + X(s.w) + ' ' + (ya - 5) + ' l-4 -8 h8 Z', 'class': 'b-wert' });
      fig.querySelector('[data-rolle="formel"]').innerHTML = nb('kleinster Wert ' + z(s.mn)) + '; ' + nb('\\(Q_1 = ' + z(s.q1) + '\\)') + '; ' + nb(sp('tx-gruen', 'Median ' + z(s.md))) + '; '
        + nb('\\(Q_3 = ' + z(s.q3) + '\\)') + '; ' + nb('grösster Wert ' + z(s.mx));
      setzen(fig.querySelector('[data-rolle="formel"]'));
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am blauen Wert und beobachte, welche Teile des Boxplots sich bewegen.', ok: function(s){ return s.bewegt.w; } },
      { text: 'Stell den blauen Wert so ein, dass er allein der kleinste Wert der Liste ist. Welcher Teil des Boxplots hat sich verändert?', danach: 'Antwort: Die linke Antenne reicht jetzt bis 0, und das untere Quartil rückt von 4 auf 3. Median, oberes Quartil und rechte Antenne bleiben.', ok: function(s){ return s.w === 0; } },
      { text: 'Der Median soll 7 sein. Such den kleinsten blauen Wert, mit dem das gelingt.', ok: function(s){ return s.w === 7; } },
      { text: 'Die Box soll von 3 bis 8 reichen.', ok: function(s){ return s.q1 === 3 && s.q3 === 8; } },
      { text: 'Stell den blauen Wert so ein, dass die rechte Antenne genau so lang ist wie die Box.', ok: function(s){ return s.mx - s.q3 === s.q3 - s.q1; } },
      { text: 'Schieb den blauen Wert von 12 über 13 auf 14. Was ändert sich am Boxplot, was bleibt gleich?', danach: 'Antwort: Nur die rechte Antenne wird länger. Box und Median bleiben gleich.', ok: function(s){ return s.bewegt.w12 && s.bewegt.w13 && s.bewegt.w14 && s.w === 14; } },
      { text: 'Das obere Quartil soll 9 sein, der grösste Wert aber 11 bleiben.', ok: function(s){ return s.q3 === 9 && s.mx === 11; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 5: Punktwolke ----------
     30 feste Punkte: x-Werte und Abweichungen e stehen fest (Zufallszahlen mit festem Startwert), die Regler legen
     Richtung m (−1 … 1) und Streuung s (0.25 … 1.5) fest: y = 5 + m·(x − 5) + s·e. Dazu ein eigener, blauer
     Punkt mit den Reglern x und y. Achsen 0 … 10, zwei beliebige Merkmale. */
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var svg = fig.querySelector('svg'), R = {}, bewegt = {}, pruefen = function(){};
    ['m', 's', 'x', 'y'].forEach(function(p){ R[p] = fig.querySelector('input[data-p="' + p + '"]'); R[p].addEventListener('input', function(){ bewegt[p] = true; zeichnen(); }); });
    var saat = 20261224, XS = [], ES = [], i;
    function zuf(){ saat = (saat * 1103515245 + 12345) % 2147483648; return saat / 2147483648; }
    for (i = 0; i < 30; i++){ XS.push(1.5 + 7 * (i + zuf()) / 30); ES.push(2 * zuf() - 1); }
    // Die Abweichungen dürfen nicht mit x zusammenhängen, sonst steigt die Wolke schon bei Richtung 0: den linearen
    // Anteil abziehen (danach ist r(XS, ES) = 0) und auf höchstens 1 skalieren. Nachgerechnet in seite.py.
    (function(){
      var mx = 0, me = 0, sxx = 0, sxe = 0, gr = 0;
      for (i = 0; i < 30; i++){ mx += XS[i] / 30; me += ES[i] / 30; }
      for (i = 0; i < 30; i++){ sxx += (XS[i] - mx) * (XS[i] - mx); sxe += (XS[i] - mx) * (ES[i] - me); }
      for (i = 0; i < 30; i++){ ES[i] = ES[i] - me - sxe / sxx * (XS[i] - mx); gr = Math.max(gr, Math.abs(ES[i])); }
      for (i = 0; i < 30; i++) ES[i] /= gr;
    })();
    function korr(m, s){                                        // Korrelation der gezeichneten Wolke
      var mx = 0, my = 0, a = 0, b = 0, c = 0, ys = [];
      for (i = 0; i < 30; i++){ ys.push(5 + m * (XS[i] - 5) + s * ES[i]); mx += XS[i] / 30; my += ys[i] / 30; }
      for (i = 0; i < 30; i++){ a += (XS[i] - mx) * (ys[i] - my); b += (XS[i] - mx) * (XS[i] - mx); c += (ys[i] - my) * (ys[i] - my); }
      return a / Math.sqrt(b * c);
    }
    window.__lpWolke = { xs: XS, es: ES, korr: korr };
    function zust(){
      var m = +R.m.value, s = +R.s.value, x = +R.x.value, y = +R.y.value;
      wertAn(fig, 'm', z(m)); wertAn(fig, 's', z(s)); wertAn(fig, 'x', z(x)); wertAn(fig, 'y', z(y));
      return { m: m, s: s, x: x, y: y, r: korr(m, s), ab: Math.abs(y - (5 + m * (x - 5))), bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; } };
    function zeichnen(){
      var s = zust(), l = 34, r = 350, o = 20, u = 214, v;
      function X(v){ return l + (r - l) * v / 10; }
      function Y(v){ return u - (u - o) * v / 10; }
      leeren(svg);
      for (v = 0; v <= 10; v++){
        el(svg, 'line', { x1: X(v), x2: X(v), y1: o, y2: u, 'class': 'b-gitter' + (v % 2 ? ' fein' : '') });
        el(svg, 'line', { x1: l, x2: r, y1: Y(v), y2: Y(v), 'class': 'b-gitter' + (v % 2 ? ' fein' : '') });
        if (v % 2 === 0){ el(svg, 'text', { x: X(v), y: u + 12, 'text-anchor': 'middle', 'class': 'b-zahl' }, String(v)); el(svg, 'text', { x: l - 5, y: Y(v) + 3, 'text-anchor': 'end', 'class': 'b-zahl' }, String(v)); }
      }
      el(svg, 'line', { x1: l, x2: r, y1: u, y2: u, 'class': 'b-achse' }); el(svg, 'line', { x1: l, x2: l, y1: o, y2: u, 'class': 'b-achse' });
      el(svg, 'text', { x: r, y: u + 25, 'text-anchor': 'end', 'class': 'b-zahl' }, 'Merkmal x'); el(svg, 'text', { x: 4, y: 9, 'class': 'b-zahl links' }, 'Merkmal y');
      for (var i = 0; i < 30; i++) el(svg, 'circle', { cx: X(XS[i]), cy: Y(5 + s.m * (XS[i] - 5) + s.s * ES[i]), r: 3.2, 'class': 'b-punkt' });
      el(svg, 'line', { x1: X(s.x), x2: X(s.x), y1: u, y2: Y(s.y), 'class': 'b-lot' }); el(svg, 'line', { x1: l, x2: X(s.x), y1: Y(s.y), y2: Y(s.y), 'class': 'b-lot' });
      el(svg, 'circle', { cx: X(s.x), cy: Y(s.y), r: 5, 'class': 'b-punkt eigen' });
      fig.querySelector('[data-rolle="formel"]').innerHTML = nb('30 Punkte') + '; ' + nb(sp('tx-orange', 'Richtung ' + z(s.m) + ', Streuung ' + z(s.s))) + '; ' + nb(sp('tx-blau', 'eigener Punkt') + ' \\((' + z(s.x) + ' \\mid ' + z(s.y) + ')\\)');
      setzen(fig.querySelector('[data-rolle="formel"]'));
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an den Reglern «Richtung» und «Streuung» und beobachte die Punktwolke.', ok: function(s){ return s.bewegt.m && s.bewegt.s; } },
      { text: 'Trag den blauen Punkt bei \\((7 \\mid 3)\\) ein.', ok: function(s){ return s.x === 7 && s.y === 3; } },
      { text: 'Stell einen deutlichen negativen Zusammenhang ein: Die Wolke soll klar fallen und schmal sein.', ok: function(s){ return s.r <= -0.8; } },
      { text: 'Stell die Richtung so ein, dass kein Zusammenhang zu erkennen ist.', ok: function(s){ return s.m === 0; } },
      { text: 'Die Richtung steht jetzt auf 0. Stell einen positiven Zusammenhang ein, bei dem die Punkte so eng wie möglich beisammenliegen.', setup: function(){ R.m.value = 0; }, ok: function(s){ return s.m > 0 && s.s === 0.25; } },
      { text: 'Richtung 1, Streuung 0.5: Setz den blauen Punkt so, dass er klar aus der Wolke fällt, als Ausreisser.', ok: function(s){ return s.m === 1 && s.s === 0.5 && s.ab >= 2; } },
      { text: 'Richtung 1, Streuung 0.5: Der blaue Punkt hat den x-Wert 2. Wähl seinen y-Wert so, dass er mitten in der Wolke liegt.', ok: function(s){ return s.m === 1 && s.s === 0.5 && s.x === 2 && s.ab <= 0.5; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function zT(v){ return String(+(+v).toFixed(10)); }
    function liste(l){ return l.map(function(v){ return zT(v); }).join('; '); }
    function texListe(l){ return l.map(function(v){ return zT(v); }).join(';\\ '); }
    function mischen(l){ for (var i = l.length - 1; i > 0; i--){ var j = Math.floor(Math.random() * (i + 1)), t = l[i]; l[i] = l[j]; l[j] = t; } return l; }
    /* Kandidaten für gezielte Fehler: [[Wert, Stichwort], …] → ohne die richtige Antwort; trifft ein Wert mehrere
       Stichworte, bleibt er ohne Diagnose (Stichwort null), denn dann wäre jede einzelne geraten. */
    function sichten(k, richtig){
      var aus = [];
      k.forEach(function(e){
        if (e[0] === undefined || !isFinite(e[0]) || gl(e[0], richtig)) return;
        var schon = aus.filter(function(f){ return gl(f[0], e[0]); })[0];
        if (schon){ if (schon[1] !== e[1]) schon[1] = null; } else aus.push([e[0], e[1]]);
      });
      return aus;
    }
    function diagnose(k, wert){ for (var i = 0; i < k.length; i++) if (gl(k[i][0], wert)) return k[i][1] || ''; return ''; }

    /* Feste Aufgaben, die eine Zufallsübung nicht treffen darf (HOWTO §15): Clips · Simulationen · Aufgaben der
       Kapitel · Vortest · Gesamttest · Themenseite. Erzeugt von seite.py aus der Liste FEST; je Typ ein Schlüssel
       (T.schl): hn|h|n (Anteil und Winkel), kz|u|o|sortierte Werte (Klasse auszählen), fr|n|min|max (Faustregel),
       hf|Häufigkeiten (Form), li|sortierte Werte (Kennzahlen), bp|fünf Kennzahlen (Boxplot lesen). Die Szenarien
       der Typen «typ» und «diagrammwahl» und die gewürfelten Punktwolken kommen in keiner festen Aufgabe vor
       (sz|… und pw|… stehen nie in der Liste). */
    var SPERRE = [/*SPERRE*/];
    function gesperrt(T, A){ return T.schl && SPERRE.indexOf(T.schl(A)) >= 0; }

    /* ── Kapitel 1: Merkmale (keines davon steht in einem Clip oder einer festen Aufgabe) ── */
    var MERKMALE = [
      { id: 'augen', text: 'Bei einer Umfrage wird die Augenfarbe notiert.', a: 'kategorial', g: 'Die Ausprägungen sind Namen.' },
      { id: 'kanton', text: 'Von jeder Person wird der Wohnkanton erfasst.', a: 'kategorial', g: 'Die Ausprägungen sind Namen.' },
      { id: 'fach', text: 'Lernende nennen ihr Lieblingsfach.', a: 'kategorial', g: 'Die Ausprägungen sind Namen.' },
      { id: 'blut', text: 'Ein Spital erfasst von jeder Person die Blutgruppe.', a: 'kategorial', g: 'Die Ausprägungen sind Namen.' },
      { id: 'plz', text: 'Ein Versandhaus notiert von jeder Bestellung die Postleitzahl.', a: 'kategorial', g: 'Die Zahl ist nur ein Name für den Ort: Rechnen ergibt keinen Sinn.' },
      { id: 'handy', text: 'Eine Klasse notiert, von welcher Marke das Handy jeder Person ist.', a: 'kategorial', g: 'Die Ausprägungen sind Namen.' },
      { id: 'haustiere', text: 'Jede Person gibt an, wie viele Haustiere sie hat.', a: 'diskret', g: 'Es wird gezählt.' },
      { id: 'tore', text: 'Bei jedem Spiel einer Saison wird die Anzahl Tore notiert.', a: 'diskret', g: 'Es wird gezählt.' },
      { id: 'fehltage', text: 'Ein Betrieb erfasst die Anzahl Fehltage jeder Person in einem Jahr.', a: 'diskret', g: 'Es wird gezählt.' },
      { id: 'kino', text: 'Jede Person gibt an, wie oft sie letztes Jahr im Kino war.', a: 'diskret', g: 'Es wird gezählt.' },
      { id: 'wurf', text: 'Ein Würfel wird 100-mal geworfen und jedes Mal die Augenzahl notiert.', a: 'diskret', g: 'Es gibt nur die einzelnen Werte 1 bis 6.' },
      { id: 'zimmer', text: 'Von jeder Wohnung eines Quartiers wird die Anzahl Zimmer mit Fenster gezählt.', a: 'diskret', g: 'Es wird gezählt.' },
      { id: 'paket', text: 'Von jedem Paket wird das Gewicht gemessen.', a: 'stetig', g: 'Es wird gemessen, jeder Zwischenwert ist möglich.' },
      { id: 'temp', text: 'Eine Wetterstation misst jeden Mittag die Temperatur.', a: 'stetig', g: 'Es wird gemessen, jeder Zwischenwert ist möglich.' },
      { id: 'sprung', text: 'Im Sportunterricht wird die Weite jedes Sprungs gemessen.', a: 'stetig', g: 'Es wird gemessen, jeder Zwischenwert ist möglich.' },
      { id: 'flasche', text: 'Bei jeder Flasche wird die Füllmenge gemessen.', a: 'stetig', g: 'Es wird gemessen, jeder Zwischenwert ist möglich.' },
      { id: 'akku', text: 'Bei jedem Gerät wird gemessen, wie lange der Akku hält.', a: 'stetig', g: 'Es wird gemessen, jeder Zwischenwert ist möglich.' },
      { id: 'reaktion', text: 'Bei jeder Versuchsperson wird die Reaktionszeit gemessen.', a: 'stetig', g: 'Es wird gemessen, jeder Zwischenwert ist möglich.' }
    ];
    var ARTEN3 = ['kategorial', 'diskret', 'stetig'];
    function typHilfe(soll, wahl){
      if (wahl === 'kategorial') return 'Kategorial sind Ausprägungen, mit denen sich nicht sinnvoll rechnen lässt. Hier lässt sich aber rechnen: Wird gezählt oder gemessen?';
      if (soll === 'kategorial') return (wahl === 'diskret' ? 'Diskret heisst zählen.' : 'Stetig heisst messen.') + ' Überleg zuerst: Lässt sich mit den Ausprägungen überhaupt sinnvoll rechnen?';
      return wahl === 'diskret' ? 'Diskret heisst: Nur einzelne Werte sind möglich. Gibt es hier Zwischenwerte?' : 'Stetig heisst: Jeder Zwischenwert ist möglich. Gibt es hier zum Beispiel den Wert 2.5?';
    }
    var ANTWORTEN = ['Ja', 'Nein', 'Weiss nicht', 'Bus', 'Tennis', 'Katze', 'Pizza', 'Blau', 'Gitarre', 'Winter'];

    /* ── Kapitel 3: Formen ── */
    var FORMEN = { sym: 'symmetrisch und unimodal', re: 'rechtsschief und unimodal', li: 'linksschief und unimodal', bi: 'bimodal' };
    var FORM_GRUND = { sym: 'ein Gipfel, beide Seiten spiegelbildlich', re: 'ein Gipfel, der Schwanz läuft nach rechts aus', li: 'ein Gipfel, der Schwanz läuft nach links aus', bi: 'zwei Gipfel' };
    function formNeu(){
      var art = zufall(['sym', 're', 'li', 'bi']), c, a, b, m, d, p, x, i;
      if (art === 'sym'){ a = zufallG(1, 3); b = a + zufallG(1, 3); m = b + zufallG(2, 4); d = m + zufallG(1, 3); c = [a, b, m, d, m, b, a]; }
      else if (art === 'bi'){
        var p1 = zufallG(8, 12), p2 = zufallG(8, 12), v = zufallG(1, 3);
        c = [zufallG(1, p1 - 3), p1, zufallG(v + 1, p1 - 2), v, zufallG(v + 1, p2 - 2), p2, zufallG(1, p2 - 3)];
      } else {
        p = zufallG(9, 14); c = [zufallG(3, p - 3), p]; x = p;
        for (i = 0; i < 5; i++){ x = Math.max(1, x - zufallG(2, 4)); c.push(x); }
        if (art === 'li') c.reverse();
      }
      return { art: art, c: c, a: FORMEN[art] };
    }
    function formHilfe(soll, wahl){
      var w = { 'symmetrisch und unimodal': 'sym', 'rechtsschief und unimodal': 're', 'linksschief und unimodal': 'li', 'bimodal': 'bi' }[wahl];
      if (soll === 'bi') return 'Zähl die Gipfel: Wie viele Stellen sind höher als die Klassen links und rechts davon?';
      if (w === 'bi') return 'Ein Gipfel ist eine Stelle, die höher ist als die Klassen links und rechts davon. Wie viele findest du hier?';
      if (w === 'sym') return 'Vergleiche die beiden Seiten des Gipfels: Laufen sie gleich weit aus?';
      if (soll === 'sym') return 'Vergleiche die beiden Seiten des Gipfels: Ist wirklich eine länger als die andere?';
      return 'Der Name richtet sich nach dem Schwanz, nicht nach dem Gipfel. Auf welcher Seite läuft die Verteilung lang aus?';
    }
    var FORM_TYP = {
      felder: ['a'], muster: 'Form: {a:symmetrisch und unimodal|rechtsschief und unimodal|linksschief und unimodal|bimodal}',
      schl: function(A){ return 'hf|' + A.c.join(' '); },
      fehler: function(A){ return Object.keys(FORMEN).filter(function(k){ return k !== A.art; }).map(function(k){ return [{ a: FORMEN[k] }, formHilfe(A.art, FORMEN[k]).slice(0, 22)]; }); },
      pruefen: function(A, e){ return e.a === A.a ? null : formHilfe(A.art, e.a); },
      loesung: function(A){ return '\\text{' + A.a + ': ' + FORM_GRUND[A.art] + '}'; }
    };
    function formTyp(neu){ var T = {}; for (var k in FORM_TYP) T[k] = FORM_TYP[k]; T.neu = neu; return T; }

    /* ── Kapitel 5: Diagrammwahl (keines der Szenarien steht in einem Clip oder einer festen Aufgabe) ── */
    var DIAGRAMME = ['Balkendiagramm', 'Kuchendiagramm', 'Histogramm', 'Boxplot', 'Streudiagramm'];
    var WAHL = [
      { id: 'wohnort', a: 0, text: 'Eine Schule zählt, wie viele Lernende aus jedem der neun Wohnorte der Umgebung kommen. Die Häufigkeiten sollen nebeneinander verglichen werden.' },
      { id: 'maschinen', a: 0, text: 'In einer Werkstatt wird notiert, welcher der sieben Maschinentypen wie oft ausfällt. Die Häufigkeiten sollen nebeneinander verglichen werden.' },
      { id: 'glace', a: 0, text: 'Ein Kiosk notiert für jede seiner zwölf Glacesorten die Anzahl Verkäufe eines Tages und will die Sorten vergleichen.' },
      { id: 'einnahmen', a: 1, text: 'Ein Verein hat drei Einnahmequellen: Beiträge, Spenden und Anlässe. Gezeigt werden soll, welchen Anteil am Ganzen jede Quelle hat.' },
      { id: 'abstimmung', a: 1, text: 'Bei einer Abstimmung gibt es Ja, Nein und Leer. Gezeigt werden soll der Anteil jeder Antwort an allen Stimmen.' },
      { id: 'haushalt', a: 1, text: 'Ein Haushalt teilt seine Monatsausgaben in vier Bereiche ein. Gezeigt werden soll, welcher Anteil des Ganzen auf jeden Bereich fällt.' },
      { id: 'schrauben', a: 2, text: 'Von 200 Schrauben wird die Länge auf Zehntelmillimeter gemessen. Gezeigt werden soll, welche Form die Verteilung der Längen hat.' },
      { id: 'anrufe', a: 2, text: 'Bei 150 Anrufen wird die Dauer gemessen. Gezeigt werden soll die Form der Verteilung: Wo liegen viele Werte, wo wenige?' },
      { id: 'mittag', a: 2, text: 'Eine Wetterstation misst an 365 Tagen die Mittagstemperatur. Gezeigt werden soll, welche Temperaturbereiche wie häufig vorkommen.' },
      { id: 'klassen', a: 3, text: 'Drei Klassen schreiben denselben Test. Median und Streuung der Punktzahlen der drei Klassen sollen auf einen Blick verglichen werden.' },
      { id: 'abfuellen', a: 3, text: 'Zwei Maschinen füllen Flaschen ab. Verglichen werden sollen Median und Streuung der Füllmengen beider Maschinen.' },
      { id: 'paketdienst', a: 3, text: 'Die Lieferzeiten von vier Paketdiensten sollen nebeneinander verglichen werden: Median, mittlere Hälfte und Extremwerte.' },
      { id: 'wohnung', a: 4, text: 'Für 25 Wohnungen kennt man Fläche und Miete. Gezeigt werden soll, wie die Miete mit der Fläche zusammenhängt.' },
      { id: 'badi', a: 4, text: 'An 30 Tagen werden die Temperatur und die Anzahl der Badegäste notiert. Gezeigt werden soll, ob die beiden Grössen zusammenhängen.' },
      { id: 'schlaf', a: 4, text: 'Von 40 Lernenden kennt man die Schlafdauer und die Punktzahl im Test am nächsten Morgen. Gezeigt werden soll, ob die beiden Merkmale zusammenhängen.' }
    ];
    var WAHL_HILFE = {
      'Balkendiagramm': 'Ein Balkendiagramm vergleicht die Häufigkeiten von Kategorien. Ist das hier gefragt?',
      'Kuchendiagramm': 'Ein Kuchendiagramm zeigt die Anteile weniger Kategorien an einem Ganzen. Ist das hier gefragt?',
      'Histogramm': 'Ein Histogramm zeigt die Form der Verteilung eines einzelnen stetigen Merkmals. Ist das hier gefragt?',
      'Boxplot': 'Ein Boxplot fasst ein Merkmal in fünf Kennzahlen zusammen und eignet sich, um Gruppen zu vergleichen. Ist das hier gefragt?',
      'Streudiagramm': 'Ein Streudiagramm braucht zwei Merkmale je Objekt. Wie viele Merkmale sind es hier?'
    };
    var ZUS = ['ein positiver Zusammenhang', 'ein negativer Zusammenhang', 'kein erkennbarer Zusammenhang'];
    function korr(p){
      var n = p.length, mx = 0, my = 0, sxy = 0, sxx = 0, syy = 0;
      p.forEach(function(q){ mx += q[0] / n; my += q[1] / n; });
      p.forEach(function(q){ sxy += (q[0] - mx) * (q[1] - my); sxx += (q[0] - mx) * (q[0] - mx); syy += (q[1] - my) * (q[1] - my); });
      return sxy / Math.sqrt(sxx * syy);
    }
    var KENN = ['der kleinste Wert, das Ende der linken Antenne', 'das untere Quartil, der linke Rand der Box', 'der Median, der Strich in der Box',
                'das obere Quartil, der rechte Rand der Box', 'der grösste Wert, das Ende der rechten Antenne'];

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      'typ': { felder: ['a'], muster: 'Das Merkmal ist {a:kategorial|diskret|stetig}',
        schl: function(A){ return 'sz|typ|' + A.id; },
        neu: function(){ var M; do { M = zufall(MERKMALE); } while (M.id === this.zuletzt); this.zuletzt = M.id; return { id: M.id, a: M.a, g: M.g, text: M.text + ' Welche Art von Merkmal ist das?' }; },
        fehler: function(A){ return ARTEN3.filter(function(a){ return a !== A.a; }).map(function(a){ return [{ a: a }, typHilfe(A.a, a).slice(0, 22)]; }); },
        pruefen: function(A, e){ return e.a === A.a ? null : typHilfe(A.a, e.a); },
        loesung: function(A){ return '\\text{' + A.a + ': ' + A.g + '}'; } },

      'sektor': { felder: ['x'], muster: function(A){ return A.art ? 'Winkel: {x} Grad' : 'Relative Häufigkeit: {x} %'; },
        schl: function(A){ return 'hn|' + A.h + '|' + A.n; },
        neu: function(){
          var n, h;
          do { n = zufall([20, 24, 25, 30, 36, 40, 45, 48, 50, 60, 72, 80, 90, 120]); h = zufallG(1, n - 1); }
          while ((360 * h) % n !== 0 || (1000 * h) % n !== 0);
          var art = Math.random() < 0.5 ? 0 : 1, aw = zufall(ANTWORTEN);
          return { art: art, n: n, h: h, x: art ? 360 * h / n : 100 * h / n,
            text: 'Bei einer Umfrage unter ' + n + ' Personen geben ' + h + ' die Antwort «' + aw + '». '
              + (art ? 'Welchen Winkel bekommt der Sektor dieser Antwort im Kuchendiagramm?' : 'Wie gross ist die relative Häufigkeit dieser Antwort in Prozent?') }; },
        kandidaten: function(A){
          return sichten(A.art ? [[100 * A.h / A.n, 'in Prozent'], [A.h, 'absolute Häufigkeit'], [A.h / A.n, 'Dezimalzahl']]
                               : [[A.h, 'absolute Häufigkeit'], [360 * A.h / A.n, 'Winkel'], [A.h / A.n, 'Dezimalzahl']], A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var d = diagnose(this.kandidaten(A), e.x);
          if (d === 'absolute Häufigkeit') return 'Das ist die absolute Häufigkeit. ' + (A.art ? 'Welcher Anteil des ganzen Kreises gehört dazu?' : 'Gefragt ist ihr Anteil an allen Antworten.');
          if (d === 'in Prozent') return 'Das ist die relative Häufigkeit in Prozent. Der ganze Kreis hat aber 360 Grad, nicht 100.';
          if (d === 'Winkel') return 'Das ist der Winkel im Kuchendiagramm. Gefragt ist der Anteil in Prozent.';
          if (d === 'Dezimalzahl') return 'Das ist der Anteil als Dezimalzahl. ' + (A.art ? 'Der Sektor bekommt diesen Anteil des ganzen Kreises.' : 'Gefragt ist er in Prozent.');
          return A.art ? 'Der Sektor bekommt denselben Anteil des ganzen Kreises, den die Antwort an allen Antworten hat.'
                       : 'Teile die absolute Häufigkeit durch die Anzahl aller Antworten und schreib das Ergebnis in Prozent.'; },
        loesung: function(A){ return A.art ? '\\tfrac{' + A.h + '}{' + A.n + '} \\cdot 360^\\circ = ' + zT(A.x) + '^\\circ'
                                           : '\\tfrac{' + A.h + '}{' + A.n + '} = ' + zT(A.h / A.n) + ' = ' + zT(A.x) + '\\,\\%'; } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      'klasse-zaehlen': { felder: ['x'], muster: 'Anzahl Werte in der Klasse: {x}',
        schl: function(A){ return 'kz|' + A.u + '|' + A.o + '|' + aufst(A.l).join(' '); },
        neu: function(){
          var b = zufall([5, 10, 20]), a0 = b * zufallG(0, 4), j = zufallG(1, 2), u = a0 + j * b, o = u + b, l = [u, o], i;
          if (Math.random() < 0.5) l.push(u); if (Math.random() < 0.5) l.push(o);
          while (l.length < 10) l.push(zufallG(a0, a0 + 4 * b - 1));
          mischen(l);
          var drin = l.filter(function(v){ return v >= u && v < o; });
          return { b: b, a0: a0, u: u, o: o, l: l, drin: drin, x: drin.length,
            text: 'Werte werden in Klassen der Breite ' + b + ' eingeteilt: \\([' + a0 + ';\\,' + (a0 + b) + '[\\), \\([' + (a0 + b) + ';\\,' + (a0 + 2 * b) + '[\\) und so weiter. '
              + 'Wie viele der folgenden zehn Werte liegen in der Klasse \\([' + u + ';\\,' + o + '[\\)?<br>' + nb(liste(l.slice(0, 5)) + ';') + ' ' + nb(liste(l.slice(5))) }; },
        kandidaten: function(A){
          var z2 = function(f){ return A.l.filter(f).length; };
          return sichten([[z2(function(v){ return v >= A.u && v <= A.o; }), 'rechten Grenze'], [z2(function(v){ return v > A.u && v < A.o; }), 'linken Grenze'],
                          [z2(function(v){ return v > A.u && v <= A.o; }), 'beide Grenzen']], A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var d = diagnose(this.kandidaten(A), e.x);
          if (d === 'rechten Grenze') return 'Schau die Werte an, die genau auf der rechten Grenze liegen: Wohin zeigt dort die Klammer?';
          if (d === 'linken Grenze') return 'Schau die Werte an, die genau auf der linken Grenze liegen: Wohin zeigt dort die Klammer?';
          if (d === 'beide Grenzen') return 'Prüf beide Grenzen einzeln: Welche gehört zur Klasse, welche nicht? Die Klammern zeigen es.';
          return 'Geh die Werte einzeln durch. In die Klasse gehört, was mindestens ' + A.u + ' und kleiner als ' + A.o + ' ist.'; },
        loesung: function(A){ return '\\text{in der Klasse: } ' + texListe(aufst(A.drin)) + '\\ \\Rightarrow\\ ' + A.x; } },

      'faustregel': { felder: ['k', 'b'], muster: 'Anzahl Klassen: {k}; Klassenbreite: {b}',
        schl: function(A){ return 'fr|' + A.n + '|' + zT(A.min) + '|' + zT(A.max); },
        neu: function(){
          var n = zufall([25, 36, 49, 64, 81, 100, 144, 50, 70, 80, 120, 170, 200]), k = Math.round(Math.sqrt(n)), b = zufall([0.5, 2, 5, 10, 20]),
              min = b * zufallG(4, 60), max = min + k * b;
          return { n: n, k: k, b: b, min: min, max: max,
            text: 'Eine Messreihe hat ' + n + ' Werte. Der kleinste ist \\(' + zT(min) + '\\), der grösste \\(' + zT(max) + '\\). Wie viele Klassen schlägt die Faustregel vor (auf eine ganze Zahl gerundet), und wie breit wird dann eine Klasse?' }; },
        fehler: function(A){
          var T = this, f = [{ k: A.n / 2, b: A.b }, { k: A.n, b: A.b }, { k: A.k, b: A.max / A.k }, { k: A.k, b: (A.max - A.min) / A.n }, { k: A.k, b: A.max - A.min }];
          return f.filter(function(e){ return !(gl(e.k, A.k) && gl(e.b, A.b)); }).map(function(e){ return [{ k: zT(e.k), b: zT(e.b) }, T.pruefen(A, e).slice(0, 24)]; }); },
        pruefen: function(A, e){
          if (gl(e.k, A.k) && gl(e.b, A.b)) return null;
          if (!gl(e.k, A.k)){
            if (gl(e.k, A.n / 2)) return 'Die Faustregel nimmt nicht die Hälfte von \\(n\\). Was rechnet sie mit \\(n\\)?';
            if (gl(e.k, A.n)) return 'Dann hätte jeder Wert seine eigene Klasse. Was rechnet die Faustregel mit \\(n\\)?';
            return 'Die Anzahl Klassen stimmt noch nicht: Die Faustregel rechnet mit der Wurzel aus \\(n\\), gerundet auf eine ganze Zahl.';
          }
          if (gl(e.b, A.max / A.k)) return 'Die Anzahl Klassen stimmt. Für die Breite zählt aber nicht der grösste Wert, sondern der Abstand vom kleinsten zum grössten.';
          if (gl(e.b, (A.max - A.min) / A.n)) return 'Die Anzahl Klassen stimmt. Für die Breite teilst du aber durch die Anzahl Klassen, nicht durch die Anzahl Werte.';
          if (gl(e.b, A.max - A.min)) return 'Die Anzahl Klassen stimmt. Das ist der Abstand vom kleinsten zum grössten Wert: Er wird noch auf die Klassen verteilt.';
          return 'Die Anzahl Klassen stimmt. Für die Breite: Verteile den Abstand vom kleinsten zum grössten Wert gleichmässig auf die Klassen.'; },
        loesung: function(A){ var w = Math.sqrt(A.n);
          return '\\sqrt{' + A.n + '} ' + (w === A.k ? '= ' + A.k : '\\approx ' + w.toFixed(1) + ' \\to ' + A.k) + ';\\quad (' + zT(A.max) + ' - ' + zT(A.min) + ') : ' + A.k + ' = ' + zT(A.b); } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      'form': formTyp(function(){ var A = formNeu(); A.text = 'Welche Form hat diese Verteilung?<br>' + histoSvg(A.c, { breit: 240, hoch: 110 }); return A; }),
      'form-tabelle': formTyp(function(){ var A = formNeu();
        A.text = 'Ein Histogramm hat sieben gleich breite Klassen. Von links nach rechts sind die Häufigkeiten ' + nb(liste(A.c) + '.') + ' Stell dir das Histogramm vor: Welche Form hat die Verteilung?'; return A; }),

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      'fuenfzahlen': { felder: ['q1', 'm', 'q3'], muster: 'Unteres Quartil: {q1}; Median: {m}; oberes Quartil: {q3}',
        schl: function(A){ return 'li|' + aufst(A.l).join(' '); },
        roh: function(l){ var h = Math.floor(l.length / 2); return { q1: med(l.slice(0, h)), m: med(l), q3: med(l.slice(l.length - h)) }; },
        neu: function(){
          var n = zufallG(7, 11), l, s, f, i, ok;
          do { l = []; for (i = 0; i < n; i++) l.push(zufallG(1, 30)); s = aufst(l); ok = l.join() !== s.join(); } while (!ok);
          f = fuenf(l);
          return { n: n, l: l, s: s, q1: f[1], m: f[2], q3: f[3],
            text: 'Bestimme aus der Urliste den Median und die beiden Quartile.<br>' + nb(liste(l.slice(0, 6)) + ';') + ' ' + nb(liste(l.slice(6))) }; },
        falsch: function(A){                                       // die drei typischen Fehlwege
          var s = A.s, n = A.n, h = Math.floor(n / 2), f = { ungeordnet: this.roh(A.l) };
          if (n % 2) f.mitMedian = { q1: med(s.slice(0, h + 1)), m: A.m, q3: med(s.slice(h)) };
          else f.einMittlerer = { q1: A.q1, m: s[n / 2 - 1], q3: A.q3 };
          return f; },
        passt: function(a, b){ return gl(a.q1, b.q1) && gl(a.m, b.m) && gl(a.q3, b.q3); },
        fehler: function(A){
          var T = this, f = T.falsch(A), aus = [];
          Object.keys(f).concat(['m+1', 'q1+1', 'q3+1']).forEach(function(k){
            var e = f[k] || { q1: A.q1 + (k === 'q1+1'), m: A.m + (k === 'm+1'), q3: A.q3 + (k === 'q3+1') };
            if (!T.passt(e, A)) aus.push([{ q1: zT(e.q1), m: zT(e.m), q3: zT(e.q3) }, T.pruefen(A, e).slice(0, 24)]);
          });
          return aus; },
        pruefen: function(A, e){
          if (this.passt(e, A)) return null;
          var f = this.falsch(A);
          if (this.passt(e, f.ungeordnet)) return 'Hast du die Werte zuerst der Grösse nach geordnet? Median und Quartile liest man aus der Rangliste.';
          if (f.mitMedian && this.passt(e, f.mitMedian)) return 'Der Median stimmt. Bei ungerader Anzahl gehört er aber zu keiner der beiden Hälften.';
          if (f.einMittlerer && this.passt(e, f.einMittlerer)) return 'Die Quartile stimmen. Bei gerader Anzahl gibt es aber keinen einzelnen mittleren Wert: Wo liegt dann der Median?';
          if (!gl(e.m, A.m)) return 'Der Median stimmt noch nicht. Ordne die ' + A.n + ' Werte und such die Mitte der Rangliste.';
          if (!gl(e.q1, A.q1)) return 'Der Median stimmt. Das untere Quartil ist der Median der unteren Hälfte: Welche Werte gehören zu ihr?';
          return 'Median und unteres Quartil stimmen. Das obere Quartil ist der Median der oberen Hälfte: Welche Werte gehören zu ihr?'; },
        loesung: function(A){ return '\\text{geordnet: } ' + texListe(A.s) + ';\\quad Q_1 = ' + zT(A.q1) + ',\\ \\text{Median} = ' + zT(A.m) + ',\\ Q_3 = ' + zT(A.q3); } },

      'boxplot-lesen': { felder: ['x'], muster: 'Antwort: {x}',
        schl: function(A){ return 'bp|' + A.f.join('|'); },
        neu: function(){
          var e = zufall([1, 2, 5, 10]), mn = zufallG(1, 4), q1 = mn + zufallG(2, 4), md = q1 + zufallG(1, 4), q3 = md + zufallG(1, 5), mx = q3 + zufallG(2, 5),
              f = [mn, q1, md, q3, mx].map(function(v){ return v * e; }), art = zufallG(0, 5), was = [2, 1, 3, 1, 2, 3][art];
          var frage = ['Lies den Median ab.', 'Lies das untere Quartil \\(Q_1\\) ab.', 'Lies das obere Quartil \\(Q_3\\) ab.',
                       'Etwa ein Viertel der Werte ist höchstens so gross wie welche Zahl?', 'Etwa die Hälfte der Werte ist mindestens so gross wie welche Zahl?',
                       'Etwa drei Viertel der Werte sind höchstens so gross wie welche Zahl?'][art];
          return { e: e, f: f, art: art, was: was, x: f[was],
            text: frage + '<br>' + boxSvg([f], 0, 24 * e, 2 * e, { klein: e, breit: 300 }) }; },
        kandidaten: function(A){ return sichten(A.f.map(function(v, i){ return [v, String(i)]; }), A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1] === null ? null : KENN[+e[1]].slice(0, 16)]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var d = diagnose(this.kandidaten(A), e.x);
          if (d !== '') return 'Das ist ' + KENN[+d] + '. ' + (A.art < 3 ? 'Gefragt ist eine andere Kennzahl.' : 'Welche Kennzahl trennt das gesuchte Stück der Daten ab?');
          return 'Lies genau an der Achse ab: Von Teilstrich zu Teilstrich sind es ' + A.e + '.'; },
        loesung: function(A){ return '\\text{' + ['', 'unteres Quartil, linker Rand der Box', 'Median, Strich in der Box', 'oberes Quartil, rechter Rand der Box'][A.was] + ': } ' + zT(A.x); } },

      /* ── Kapitel 5 ─────────────────────────────────────────────── */
      'zusammenhang': { felder: ['a'], muster: 'Zu sehen ist {a:ein positiver Zusammenhang|ein negativer Zusammenhang|kein erkennbarer Zusammenhang}',
        schl: function(A){ return 'pw|' + A.p.map(function(q){ return q.join(','); }).join(' '); },
        neu: function(){
          var art = zufallG(0, 2), p, r, i, x, y;
          do {
            p = [];
            for (i = 0; i < 14; i++){
              x = 1 + 8 * (i + Math.random()) / 14;
              y = art === 2 ? 1 + 8 * Math.random() : (art === 0 ? x : 10 - x) + 2.6 * (Math.random() - 0.5);
              p.push([Math.round(x * 10) / 10, Math.round(Math.min(9.7, Math.max(0.3, y)) * 10) / 10]);
            }
            r = korr(p);
          } while (art === 2 ? Math.abs(r) > 0.2 : Math.abs(r) < 0.8);
          return { art: art, p: p, a: ZUS[art], text: 'Welchen Zusammenhang zeigt dieses Streudiagramm?<br>' + wolkeSvg(p, { x: [0, 10, 2], y: [0, 10, 2] }, { breit: 220, hoch: 190 }) }; },
        hilfe: function(A, wahl){
          var w = ZUS.indexOf(wahl);
          if (A.art === 2) return 'Such eine Richtung: Liegen die Punkte rechts im Bild wirklich ' + (w === 0 ? 'höher' : 'tiefer') + ' als links?';
          if (w === 2) return 'Die Punkte liegen nicht ungeordnet da. In welche Richtung läuft die Wolke von links nach rechts?';
          return (w === 0 ? 'Positiv heisst: Je grösser x, desto grösser eher y.' : 'Negativ heisst: Je grösser x, desto kleiner eher y.') + ' In welche Richtung läuft die Wolke von links nach rechts?'; },
        fehler: function(A){ var T = this; return ZUS.filter(function(a){ return a !== A.a; }).map(function(a){ return [{ a: a }, T.hilfe(A, a).slice(0, 22)]; }); },
        pruefen: function(A, e){ return e.a === A.a ? null : this.hilfe(A, e.a); },
        loesung: function(A){ return '\\text{' + A.a + (A.art === 0 ? ': Die Wolke steigt.' : A.art === 1 ? ': Die Wolke fällt.' : ': Die Wolke hat keine Richtung.') + '}'; } },

      'diagrammwahl': { felder: ['a'], muster: 'Am besten passt: {a:Balkendiagramm|Kuchendiagramm|Histogramm|Boxplot|Streudiagramm}',
        schl: function(A){ return 'sz|dw|' + A.id; },
        neu: function(){ var S; do { S = zufall(WAHL); } while (S.id === this.zuletzt); this.zuletzt = S.id; return { id: S.id, a: DIAGRAMME[S.a], text: S.text + ' Welches Diagramm passt am besten?' }; },
        fehler: function(A){ return DIAGRAMME.filter(function(a){ return a !== A.a; }).map(function(a){ return [{ a: a }, WAHL_HILFE[a].slice(0, 22)]; }); },
        pruefen: function(A, e){ return e.a === A.a ? null : WAHL_HILFE[e.a]; },
        loesung: function(A){ return '\\text{' + A.a + '}'; } }
    };
    window.__lpTypen = TYPEN; window.__lpSperre = SPERRE;            // Testhaken (pruef-sperre.mjs)

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false;
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        for (var v = 0; v < 40 && gesperrt(T, A); v++) A = T.neu();
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = typeof T.muster === 'function' ? T.muster(A) : T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="text" autocomplete="off" aria-label="Antwort" data-f="' + f + '">';
            return '<select aria-label="Antwort" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        setzen(auf); setzen(ein);
      }
      function pruefen(){
        if (geloest) return;
        var e = {}, leer = false, kaputt = false, komma = false;
        ein.querySelectorAll('select').forEach(function(w){ e[w.dataset.f] = w.value; if (!w.value) leer = true; });
        ein.querySelectorAll('input').forEach(function(i){
          var r = zahl(i.value); e[i.dataset.f] = r.wert;
          if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; if (r.komma) komma = true;
          i.classList.toggle('falsch', !r.leer && isNaN(r.wert)); });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = ein.querySelector('select') ? 'Wähle eine Antwort aus.' : 'Fülle das Feld aus.'; return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>12</code>, <code>0.5</code>, <code>12.5</code>.'; return; }
        versuche++;
        var f = T.pruefen(A, e);
        if (f === null){
          serie = versuche === 1 ? serie + 1 : 0; geloest = true;
          rueck.className = 'ue-rueck richtig';
          rueck.innerHTML = '✓ Richtig' + (komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + ' <button type="button" class="ue-weiter">Nächste</button>';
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
