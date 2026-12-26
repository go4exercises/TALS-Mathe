<script>
/* Leitprogramm Masszahlen — fünf Simulationen mit Aufgabenleiste (ein Wert wandert · Hälften bilden ·
   Abweichungstabelle · Tabelle mit Tippfehler · Löhne mit Ausreisser) und zehn Übungen mit Rückmeldung.
   Aufgabenleiste und Übungsgerüst wie in den anderen Leitprogrammen (scripts/lp/datenanalyse-grundlagen/seite.js).
   Begriffe und Notation wie auf der Themenseite 4.3: Mittelwert x̄, Median x̃, Modus, Quartile Q1 und Q3 als
   Median der Hälften (bei ungeradem n gehört der Median zu keiner Hälfte), Quartilsdifferenz QD = Q3 − Q1,
   Standardabweichung s mit n − 1.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Daten, betrachteter Wert · orange = was mit Rängen
   arbeitet (Median, Quartile, QD) · grün = was mit allen Werten rechnet (Mittelwert, Abweichungen, s) ·
   rot = Fehler, Ausreisser. Zahlen mit Dezimalpunkt. Die Sperrliste SPERRE setzt seite.py ein (Platzhalter unten). */
(function(){
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  function z(n){ var r = Math.round(n * 1000) / 1000; if (Object.is(r, -0)) r = 0; return (r < 0 ? '−' : '') + String(Math.abs(r)); }
  function z2(n){ var r = Math.round(n * 100) / 100; if (Object.is(r, -0)) r = 0; return (r < 0 ? '−' : '') + String(Math.abs(r)); }
  /* Anzeige mit «=» oder «≈», je nachdem, ob auf zwei Stellen gerundet wurde. */
  function gz(n){ return (Math.abs(n * 100 - Math.round(n * 100)) < 1e-7 ? '= ' : '≈ ') + z2(n); }
  function el(eltern, name, attr, text){
    var e = document.createElementNS(NS, name);
    for (var k in attr) e.setAttribute(k, attr[k]);
    if (text != null) e.textContent = text;
    eltern.appendChild(e); return e;
  }
  /* Zahl auf zwei Stellen, mit «≈» davor, wenn gerundet wurde. */
  function uz(n){ return (Math.abs(n * 100 - Math.round(n * 100)) < 1e-7 ? '' : '≈ ') + z2(n); }
  function sp(cls, s){ return '<span class="' + cls + '">' + s + '</span>'; }
  function nb(s){ return '<span class="nb">' + s + '</span>'; }
  var XQ = '<span class="ueb">x</span>';                     // x mit Überstrich (das Zeichen x̄ setzt die Festbreitenschrift schlecht)
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  function gl(a, b){ return Math.abs(a - b) < 1e-9; }
  function leeren(e){ while (e.firstChild) e.removeChild(e.firstChild); }
  function aufst(l){ return l.slice().sort(function(a, b){ return a - b; }); }

  /* Die Rechnung (Gegenrechnung in python3: seite.py; Zielwerte der Leisten: pruef-sims.mjs) */
  function summe(l){ var s = 0; for (var i = 0; i < l.length; i++) s += l[i]; return s; }
  function mittel(l){ return summe(l) / l.length; }
  function medS(s){ var n = s.length; return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2; }      // s ist geordnet
  function median(l){ return medS(aufst(l)); }
  /* Quartile als Median der Hälften; bei ungeradem n gehört der Median zu keiner Hälfte (Themenseite 4.3). */
  function quartile(l){ var s = aufst(l), h = Math.floor(s.length / 2); return { q1: medS(s.slice(0, h)), med: medS(s), q3: medS(s.slice(s.length - h)) }; }
  /* Variante «Median in beiden Hälften» — nur um diesen Fehler zu erkennen. */
  function quartileMit(l){ var s = aufst(l), h = Math.ceil(s.length / 2); return { q1: medS(s.slice(0, h)), q3: medS(s.slice(s.length - h)) }; }
  function quadratsumme(l){ var m = mittel(l), q = 0; for (var i = 0; i < l.length; i++) q += (l[i] - m) * (l[i] - m); return q; }
  function stabw(l){ return Math.sqrt(quadratsumme(l) / (l.length - 1)); }
  function modi(l){
    var c = {}, max = 0, aus = [];
    l.forEach(function(v){ c[v] = (c[v] || 0) + 1; if (c[v] > max) max = c[v]; });
    aufst(l).forEach(function(v){ if (c[v] === max && aus.indexOf(v) < 0) aus.push(v); });
    return { werte: aus, anzahl: max };
  }
  /* QUARTILE.INKL der Tabellenkalkulation: lineare Interpolation am Platz 1 + (n − 1) · p. */
  function quartilInkl(l, p){ var s = aufst(l), t = (s.length - 1) * p, i = Math.floor(t); return i + 1 < s.length ? s[i] + (t - i) * (s[i + 1] - s[i]) : s[i]; }
  window.__lpKern = { mittel: mittel, median: median, quartile: quartile, stabw: stabw, modi: modi, quartilInkl: quartilInkl, quadratsumme: quadratsumme };

  /* Zahl lesen: -3, 0.5, 1/2; ein Dezimalkomma wird verstanden (und angemerkt). */
  function zahl(s){
    var komma = /\d,\d/.test(s);
    s = String(s).trim().replace(/\u2212/g, '-').replace(/(\d),(\d)/g, '$1.$2').replace(/\s+/g, '').replace(/^\+/, '');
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

  /* ---------- Zahlenstrahl mit gestapelten Punkten (Simulationen 1, 3, 5) ---------- */
  function Strahl(svg, o){
    function X(v){ return o.x0 + (v - o.v0) / (o.v1 - o.v0) * (o.x1 - o.x0); }
    el(svg, 'line', { x1: o.x0 - 8, y1: o.y, x2: o.x1 + 8, y2: o.y, 'class': 'achse' });
    o.marken.forEach(function(m){
      el(svg, 'line', { x1: X(m), y1: o.y - 3, x2: X(m), y2: o.y + 3, 'class': 'achse' });
      el(svg, 'text', { x: X(m), y: o.y + 14, 'class': 'a-zahl' }, o.text ? o.text(m) : String(m));
    });
    if (o.name) el(svg, 'text', { x: o.x1 + 8, y: o.y + 27, 'class': 'a-name' }, o.name);
    return X;
  }
  /* werte: [{ v, cls }]; gleiche Werte (auf «raster» gerundet) stapeln sich. */
  /* hoch (optional): verfügbare Höhe über der Achse; hohe Stapel rücken dann zusammen, statt aus dem Bild zu laufen. */
  function Punkte(svg, X, y, werte, r, raster, hoch){
    var hoehe = {}, anz = {}, max = 1;
    function schl(p){ return raster ? Math.round(p.v / raster) : p.v; }
    werte.forEach(function(p){ var k = schl(p); anz[k] = (anz[k] || 0) + 1; if (anz[k] > max) max = anz[k]; });
    var schritt = 2 * r + 1.5;
    if (hoch && max > 1) schritt = Math.min(schritt, (hoch - 2 * r - 3) / (max - 1));
    werte.forEach(function(p){
      var k = schl(p), h = hoehe[k] || 0; hoehe[k] = h + 1;
      el(svg, 'circle', { cx: X(p.v), cy: y - r - 3 - h * schritt, r: r, 'class': 'dp' + (p.cls ? ' ' + p.cls : '') });
    });
  }
  function Dreieck(svg, x, y, oben, cls){
    var d = oben ? -1 : 1;
    el(svg, 'path', { d: 'M' + x + ' ' + (y + d * 5) + ' l-5 ' + (d * 9) + ' h10 z', 'class': cls });
  }

  /* ---------- Kapitel 1: Ein Wert wandert ----------
     Die sieben Lernzeiten des Clips; der fünfte Wert (8) hängt am Regler w. Schalter: achte Person mit 4 h.
     Anzeige: Mittelwert, Median, Modus. Start: w = 8, ohne achte Person (löst keine Aufgabe). */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var svg = fig.querySelector('svg'), wr = fig.querySelector('input[data-p="w"]'), acht = fig.querySelector('.sim-schalter input'),
        info = fig.querySelector('[data-rolle="info"]');
    var FEST = [3, 7, 2, 0, null, 2, 6], bewegt = {}, pruefen = function(){};
    wr.addEventListener('input', function(){ bewegt.w = true; zeichnen(); });
    acht.addEventListener('change', function(){ bewegt.acht = true; zeichnen(); });
    function zust(){
      var w = +wr.value, l = FEST.map(function(v){ return v === null ? w : v; });
      if (acht.checked) l.push(4);
      wr.parentNode.querySelector('.sl-val').textContent = w;
      var mo = modi(l);
      return { w: w, acht: acht.checked, l: l, mw: mittel(l), med: median(l), modi: mo.werte, modAnz: mo.anzahl, bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; } };
    function zeichnen(){
      var s = zust();
      leeren(svg);
      var X = Strahl(svg, { v0: 0, v1: 15, x0: 22, x1: 330, y: 118, marken: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15], name: 'Lernzeit [h]' });
      var pk = FEST.map(function(v){ return v === null ? { v: s.w, cls: 'w' } : { v: v }; });
      if (s.acht) pk.push({ v: 4, cls: 'neu' });
      // der blaue Wert zuoberst auf seinem Stapel
      pk.sort(function(a, b){ return (a.cls === 'w') - (b.cls === 'w'); });
      Punkte(svg, X, 118, pk, 7);
      Dreieck(svg, X(s.med), 62, true, 'm-med'); el(svg, 'text', { x: X(s.med), y: 46, 'class': 'm-text med' }, 'Median');
      el(svg, 'line', { x1: X(s.med), y1: 67, x2: X(s.med), y2: 118, 'class': 'm-linie med' });
      Dreieck(svg, X(s.mw), 150, false, 'm-mw'); el(svg, 'text', { x: X(s.mw), y: 176, 'class': 'm-text mw' }, 'Mittelwert');
      fig.querySelector('[data-rolle="formel"]').innerHTML =
        nb(sp('tx-gruen', 'Mittelwert ' + XQ + ' ' + gz(s.mw))) + '; ' + nb(sp('tx-orange', 'Median x̃ = ' + z(s.med))) + '; ' +
        nb('Modus: ' + (s.modAnz === 1 ? 'keiner (jeder Wert einmal)' : s.modi.map(z).join(' und ')));
      info.innerHTML = nb('Rangliste: ' + aufst(s.l).map(function(v){ return z(v); }).join('; ')) + ' ' + nb('(n = ' + s.l.length + ')');
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh den blauen Wert hin und her. Welche Masszahl bewegt sich bei jedem Schritt mit, welche nur selten?', ok: function(s){ return s.bewegt.w; } },
      { text: 'Stell den blauen Wert so ein, dass der Mittelwert genau \\(5\\) ist. Überleg zuerst: Wie gross muss dann die Summe sein?', ok: function(s){ return !s.acht && gl(s.mw, 5); } },
      { text: 'Mach den Median kleiner als \\(3\\). Wie weit musst du den blauen Wert dafür schieben?', ok: function(s){ return !s.acht && s.med < 3; } },
      { text: 'Stell den blauen Wert so ein, dass zwei Werte gleich oft am häufigsten vorkommen. Was zeigt die Anzeige beim Modus?', ok: function(s){ return !s.acht && s.modi.length === 2 && s.modAnz === 2; } },
      { text: 'Der Modus soll \\(2\\) bleiben, die \\(2\\) aber dreimal vorkommen.', ok: function(s){ return s.modi.length === 1 && s.modi[0] === 2 && s.modAnz === 3; } },
      { text: 'Eine achte Person mit \\(4\\) Stunden ist dazugekommen. Stell den blauen Wert so ein, dass Mittelwert und Median gleich gross sind.',
        setup: function(){ acht.checked = true; }, ok: function(s){ return s.acht && gl(s.mw, s.med); } },
      { text: 'Weiter mit acht Werten: Der Median soll genau \\(3\\) sein. Welche beiden Werte stehen dann in der Mitte der Rangliste?',
        setup: function(){ acht.checked = true; }, ok: function(s){ return s.acht && gl(s.med, 3); } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Hälften bilden ----------
     Die Antworten treffen der Reihe nach ein (Regler n: 5 bis 10); der fünfte Wert (8) hängt am Regler w.
     Gezeichnet wird die Rangliste als Karten, die Hälften auseinandergerückt. Start: n = 7, w = 8. */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var svg = fig.querySelector('svg'), nr = fig.querySelector('input[data-p="n"]'), wr = fig.querySelector('input[data-p="w"]'),
        info = fig.querySelector('[data-rolle="info"]');
    var POOL = [3, 7, 2, 0, null, 2, 6, 4, 5, 9], bewegt = {}, pruefen = function(){};
    nr.addEventListener('input', function(){ bewegt.n = true; zeichnen(); });
    wr.addEventListener('input', function(){ bewegt.w = true; zeichnen(); });
    function zust(){
      var n = +nr.value, w = +wr.value, l = POOL.slice(0, n).map(function(v){ return v === null ? w : v; }), q = quartile(l);
      nr.parentNode.querySelector('.sl-val').textContent = n; wr.parentNode.querySelector('.sl-val').textContent = w;
      return { n: n, w: w, l: l, q1: q.q1, med: q.med, q3: q.q3, qd: q.q3 - q.q1, bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; } };
    function zeichnen(){
      var s = zust(), n = s.n, h = Math.floor(n / 2), B = 28, LUECKE = 14;
      // Ordnung: gleiche Werte in der Reihenfolge des Eintreffens, der blaue Wert in seiner Gruppe zuletzt
      var idx = s.l.map(function(v, i){ return i; }).sort(function(a, b){ return s.l[a] - s.l[b] || (a === 4) - (b === 4) || a - b; });
      var breite = n * B + (n % 2 ? 2 : 1) * LUECKE, links = (352 - breite) / 2;
      function X(k){ return links + k * B + (k >= h ? LUECKE : 0) + (n % 2 && k > h ? LUECKE : 0); }
      leeren(svg);
      el(svg, 'text', { x: 8, y: 62, 'class': 'rl-titel' }, n < 9 ? 'Rangliste' : '');
      for (var k = 0; k < n; k++){
        var blau = idx[k] === 4, mitte = n % 2 && k === h;
        el(svg, 'rect', { x: X(k) + 2, y: 44, width: B - 4, height: 26, rx: 4, 'class': 'karte' + (blau ? ' blau' : '') });
        el(svg, 'text', { x: X(k) + B / 2, y: 62, 'class': 'k-zahl' + (blau ? ' blau' : '') }, z(s.l[idx[k]]));
        if (mitte) el(svg, 'rect', { x: X(k), y: 41, width: B, height: 32, rx: 5, 'class': 'k-rahmen' });
      }
      function klammer(a, b, name, q){
        var x1 = X(a) + 2, x2 = X(b) + B - 2, xm = (x1 + x2) / 2;
        el(svg, 'path', { d: 'M' + x1 + ' 78 v5 H' + x2 + ' v-5', 'class': 'kl' });
        el(svg, 'text', { x: xm, y: 96, 'class': 'kl-text' }, name);
        Dreieck(svg, xm, 32, true, 'm-med');
        el(svg, 'text', { x: xm, y: 13, 'class': 'm-text med' }, q);
      }
      klammer(0, h - 1, 'untere Hälfte', 'Q₁ = ' + z(s.q1));
      klammer(n - h, n - 1, 'obere Hälfte', 'Q₃ = ' + z(s.q3));
      var xm = n % 2 ? X(h) + B / 2 : (X(h - 1) + B + X(h)) / 2;
      el(svg, 'line', { x1: xm, y1: 100, x2: xm, y2: 112, 'class': 'm-linie med' });
      el(svg, 'text', { x: xm, y: 124, 'class': 'm-text med' }, 'Median = ' + z(s.med));
      fig.querySelector('[data-rolle="formel"]').innerHTML =
        sp('tx-orange', nb('Q₁ = ' + z(s.q1)) + '; ' + nb('Q₃ = ' + z(s.q3)) + '; ' + nb('QD = ' + z(s.q3) + ' − ' + z(s.q1) + ' = ' + z(s.qd)));
      info.innerHTML = n % 2 ? 'n = ' + n + ' ist ungerade: Der Median (umrahmt) gehört zu keiner Hälfte.' : 'n = ' + n + ' ist gerade: Jeder Wert gehört zu einer Hälfte.';
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am Regler \\(n\\). Bei welchen \\(n\\) bleibt eine Karte in der Mitte stehen, die zu keiner Hälfte gehört?', ok: function(s){ return s.bewegt.n; } },
      { text: 'Wähle \\(n\\) so, dass jede Hälfte genau drei Werte hat und kein Wert übrig bleibt.', ok: function(s){ return s.n === 6; } },
      { text: 'Lass \\(n = 7\\) und mach den blauen Wert zum Ausreisser, einem Wert weit weg von den anderen: Schieb ihn auf \\(20\\). Was geschieht mit \\(Q_3\\) und mit der Quartilsdifferenz?', ok: function(s){ return s.n === 7 && s.w === 20; } },
      { text: 'Lass \\(n = 7\\). Stell den blauen Wert so ein, dass die Quartilsdifferenz \\(4\\) wird.', ok: function(s){ return s.n === 7 && gl(s.qd, 4); } },
      { text: 'Wähle ein \\(n\\), bei dem die untere Hälfte eine gerade Anzahl Werte hat. Wie entsteht \\(Q_1\\) dann?', ok: function(s){ return Math.floor(s.n / 2) % 2 === 0; } },
      { text: 'Stell die Regler so ein, dass der Median \\(4\\) ist und die Quartilsdifferenz \\(4.5\\).', ok: function(s){ return gl(s.med, 4) && gl(s.qd, 4.5); } },
      { text: 'Es sind alle zehn Antworten da. Mach die Quartilsdifferenz mit dem blauen Wert kleiner als \\(5\\).',
        setup: function(){ nr.value = 10; }, ok: function(s){ return s.n === 10 && s.qd < 5; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Abweichungstabelle ----------
     Die sieben Lernzeiten; der fünfte Wert (8) hängt am Regler w. Regler c verschiebt alle Werte, Regler k
     staucht alle Abstände zum Mittelwert. Tabelle: x, x − x̄, (x − x̄)²; darunter Varianz und Standardabweichung.
     Start: w = 8, c = 0, k = 1 (x̄ = 4, Summe der Quadrate 54, s = 3). */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var svg = fig.querySelector('svg'), wr = fig.querySelector('input[data-p="w"]'), cr = fig.querySelector('input[data-p="c"]'),
        kr = fig.querySelector('input[data-p="k"]'), tab = fig.querySelector('.abw-tab tbody');
    var FEST = [3, 7, 2, 0, null, 2, 6], bewegt = {}, pruefen = function(){};
    [['w', wr], ['c', cr], ['k', kr]].forEach(function(p){ p[1].addEventListener('input', function(){ bewegt[p[0]] = true; zeichnen(); }); });
    function zust(){
      var w = +wr.value, c = +cr.value, k = +kr.value, roh = FEST.map(function(v){ return v === null ? w : v; }), m0 = mittel(roh);
      var l = roh.map(function(v){ return m0 + k * (v - m0) + c; });
      wr.parentNode.querySelector('.sl-val').textContent = w; cr.parentNode.querySelector('.sl-val').textContent = '+' + c;
      kr.parentNode.querySelector('.sl-val').textContent = '· ' + z(k);
      var qs = quadratsumme(l);
      return { w: w, c: c, k: k, l: l, mw: mittel(l), qs: qs, varianz: qs / 6, s: Math.sqrt(qs / 6), bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; } };
    function zeichnen(){
      var s = zust(), html = '', gross = 0;
      s.l.forEach(function(v){ var q = (v - s.mw) * (v - s.mw); if (q > gross) gross = q; });
      s.l.forEach(function(v, i){
        var a = v - s.mw, q = a * a;
        html += '<tr' + (i === 4 ? ' class="blau"' : '') + '><td>' + z2(v) + '</td><td>' + z2(a) + '</td><td' + (gross > 0 && gl(q, gross) ? ' class="gross"' : '') + '>' + z2(q) + '</td></tr>';
      });
      html += '<tr class="summe"><td>' + XQ + ' ' + gz(s.mw) + '</td><td>Summe 0</td><td>Summe ' + uz(s.qs) + '</td></tr>';
      tab.innerHTML = html;
      leeren(svg);
      var X = Strahl(svg, { v0: 0, v1: 20, x0: 18, x1: 334, y: 62, marken: [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20] });
      if (s.s > 0) el(svg, 'rect', { x: X(Math.max(s.mw - s.s, -0.5)), y: 12, width: X(Math.min(s.mw + s.s, 20.5)) - X(Math.max(s.mw - s.s, -0.5)), height: 50, 'class': 'band-s' });
      el(svg, 'line', { x1: X(s.mw), y1: 8, x2: X(s.mw), y2: 62, 'class': 'm-linie mw' });
      Punkte(svg, X, 62, s.l.map(function(v, i){ return { v: v, cls: i === 4 ? 'w' : '' }; }).sort(function(a, b){ return (a.cls === 'w') - (b.cls === 'w'); }), 5.5, 0.25, 54);
      el(svg, 'text', { x: X(s.mw), y: 92, 'class': 'm-text mw' }, 'Mittelwert ± s');
      fig.querySelector('[data-rolle="formel"]').innerHTML =
        sp('tx-gruen', nb('s² ' + (uz(s.qs).charAt(0) === '≈' ? '≈ ' : '= ') + z2(s.qs) + ' : 6 ' + gz(s.varianz)) + '; ' + nb('s = √s² ' + gz(s.s)));
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh nacheinander an allen drei Reglern. Welcher lässt die Standardabweichung unverändert?', ok: function(s){ return s.bewegt.w && s.bewegt.c && s.bewegt.k; } },
      { text: 'Alle lernen \\(2\\) Stunden mehr: Verschieb alle Werte um \\(2\\). Vergleiche Mittelwert, Abweichungen und Standardabweichung mit vorher.', ok: function(s){ return s.c === 2 && s.k === 1 && s.w === 8; } },
      { text: 'Zieh alle Werte auf den Mittelwert zusammen. Wie gross ist die Standardabweichung, wenn alle Werte gleich sind?', ok: function(s){ return s.k === 0; } },
      { text: 'Halbiere alle Abstände zum Mittelwert. Was wird aus der Standardabweichung \\(3\\), was aus der Summe der Quadrate \\(54\\)?', ok: function(s){ return s.k === 0.5 && s.w === 8; } },
      { text: 'Stell die Regler so ein, dass der Mittelwert \\(6\\) ist und die Standardabweichung \\(2.25\\).', ok: function(s){ return gl(s.mw, 6) && gl(s.s, 2.25); } },
      { text: 'Mach den blauen Wert zum Ausreisser: Schieb ihn auf \\(15\\). Welche Zeile liefert jetzt den grössten Beitrag zur Summe der Quadrate?', ok: function(s){ return s.w === 15 && s.k === 1; } },
      { text: 'Such den blauen Wert, bei dem die Standardabweichung am kleinsten ist. Wo liegt er im Vergleich zu den anderen sechs Werten?', ok: function(s){ return s.w === 3 && s.k === 1; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4: Tabelle mit Tippfehler ----------
     Die 22 Lernzeiten der Klasse in B2:B23 (Themenseite 4.1). Der Regler setzt den Wert in B12 (richtig: 8).
     Rechts liefern die Formeln der Tabellenkalkulation ihre Werte. Start: B12 = 8. */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var wr = fig.querySelector('input[data-p="w"]'), zelle = fig.querySelector('[data-zelle="B12"]');
    var K = [3, 5, 2, 4, 6, 3, 0, 7, 4, 5, null, 3, 4, 2, 5, 6, 4, 3, 5, 4, 7, 4], bewegt = {}, pruefen = function(){};
    wr.addEventListener('input', function(){ bewegt.w = true; zeichnen(); });
    function werte(w){ return K.map(function(v){ return v === null ? w : v; }); }
    function zust(){
      var w = +wr.value, l = werte(w), s = aufst(l);
      wr.parentNode.querySelector('.sl-val').textContent = w;
      return { w: w, l: l, n: l.length, min: s[0], max: s[s.length - 1], mw: mittel(l), med: medS(s), modus: modi(l).werte[0], s: stabw(l),
               sVor: w > 0 ? stabw(werte(w - 1)) : 0, q1: quartilInkl(l, 0.25), q3: quartilInkl(l, 0.75), bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; } };
    function zeichnen(){
      var s = zust();
      zelle.textContent = s.w; zelle.classList.toggle('falsch', s.w !== 8);
      var aus = { anzahl: String(s.n), min: z(s.min), max: z(s.max), mittelwert: z2(s.mw), median: z(s.med), modus: z(s.modus),
                  stabw: z2(s.s), q1: z2(s.q1), q3: z2(s.q3), qd: z2(s.q3 - s.q1) };
      for (var k in aus) fig.querySelector('[data-erg="' + k + '"]').textContent = aus[k];
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am Regler für die Zelle B12. Welche Formeln reagieren bei jedem Schritt, welche gar nicht?', ok: function(s){ return s.bewegt.w; } },
      { text: 'Tippfehler: In B12 steht \\(80\\) statt \\(8\\). Stell ihn ein und lies ab, wie stark Mittelwert und Standardabweichung wachsen.', ok: function(s){ return s.w === 80; } },
      { text: 'Stell B12 so ein, dass der Mittelwert genau \\(5\\) ist. Passt dieser Wert zu den übrigen Lernzeiten?', ok: function(s){ return gl(s.mw, 5); } },
      { text: 'Such den kleinsten Wert für B12, bei dem die Standardabweichung grösser als \\(5\\) ist.', ok: function(s){ return s.s > 5 && s.sVor <= 5; } },
      { text: 'Versuch, mit B12 den Median zu verändern. Stell zum Schluss \\(0\\) ein: Was zeigt die Formel für den Median?', ok: function(s){ return s.w === 0; } },
      { text: 'In B12 steht noch der Tippfehler. Stell die richtige \\(8\\) wieder ein und mach die drei Proben: Stimmt die Anzahl? Liegen Mittelwert und Median zwischen Minimum und Maximum? Ist die Standardabweichung höchstens so gross wie Maximum minus Minimum?',
        setup: function(){ wr.value = 80; }, ok: function(s){ return s.w === 8 && s.bewegt.w; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 5: Löhne mit Ausreisser ----------
     Sechs feste Löhne (Themenseite 4.3) und der Lohn der Inhaberin am Regler (3000 bis 40 000 Fr., Schritt 500).
     Die Ziele der Leiste sind Bereiche mit mindestens drei Reglerwerten (pruef-pixel.mjs misst es je Pixel nach).
     Anzeige: Mittelwert mit Standardabweichung (grün), Median mit Quartilsdifferenz (orange). Start: 25 000. */
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var svg = fig.querySelector('svg'), wr = fig.querySelector('input[data-p="w"]');
    var FEST = [3500, 3800, 4000, 4200, 4400, 4600], bewegt = {}, pruefen = function(){};
    function tsd(v){ v = Math.round(v); return v >= 10000 ? String(v).replace(/(\d)(?=(\d{3})+$)/g, '$1\u202f') : String(v); }
    function rd(v){ return (gl(v, Math.round(v)) ? '' : '≈ ') + tsd(v); }       // gerundete Franken mit «≈»
    wr.addEventListener('input', function(){ bewegt.w = true; zeichnen(); });
    function zust(){
      var w = +wr.value, l = FEST.concat([w]), q = quartile(l);
      wr.parentNode.querySelector('.sl-val').textContent = tsd(w);
      return { w: w, l: l, mw: mittel(l), med: q.med, q1: q.q1, q3: q.q3, qd: q.q3 - q.q1, s: stabw(l), bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; } };
    function zeichnen(){
      var s = zust();
      leeren(svg);
      var X = Strahl(svg, { v0: 0, v1: 40000, x0: 22, x1: 330, y: 96, marken: [0, 10000, 20000, 30000, 40000], text: function(m){ return m ? tsd(m) : '0'; }, name: 'Monatslohn [Fr.]' });
      el(svg, 'rect', { x: X(Math.max(s.mw - s.s, 0)), y: 128, width: X(Math.min(s.mw + s.s, 40500)) - X(Math.max(s.mw - s.s, 0)), height: 7, 'class': 'band-s' });
      el(svg, 'rect', { x: X(s.q1), y: 30, width: Math.max(X(s.q3) - X(s.q1), 1.5), height: 7, 'class': 'band-q' });
      FEST.forEach(function(v, i){ el(svg, 'circle', { cx: X(v), cy: 88 - i * 7, r: 3.6, 'class': 'dp' }); });
      el(svg, 'circle', { cx: X(s.w), cy: 88 - 6 * 7, r: 5, 'class': 'dp rot' });      // immer in derselben Zeile über der Treppe
      Dreieck(svg, X(s.med), 31, true, 'm-med'); el(svg, 'text', { x: Math.max(X(s.med), 40), y: 13, 'class': 'm-text med' }, 'Median, QD');
      Dreieck(svg, X(s.mw), 106, false, 'm-mw'); el(svg, 'text', { x: Math.min(Math.max(X(s.mw), 60), 292), y: 150, 'class': 'm-text mw' }, 'Mittelwert ± s');
      fig.querySelector('[data-rolle="formel"]').innerHTML =
        nb(sp('tx-gruen', 'Mittelwert ' + rd(s.mw) + ' Fr.')) + ' ' + nb(sp('tx-gruen', 'mit s ' + (gl(s.s, Math.round(s.s)) ? '= ' : '') + rd(s.s) + ' Fr.')) + '<br>' +
        nb(sp('tx-orange', 'Median ' + tsd(s.med) + ' Fr.')) + ' ' + nb(sp('tx-orange', 'mit QD = ' + tsd(s.qd) + ' Fr.'));
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am Lohn der Inhaberin. Welches Paar von Masszahlen geht mit, welches bleibt stehen?', ok: function(s){ return s.bewegt.w; } },
      { text: 'Die Inhaberin zahlt sich einen Lohn wie ihre Angestellten: zwischen \\(3500\\) und \\(4600\\) Franken. Wie nahe liegen Mittelwert und Median jetzt beieinander?', ok: function(s){ return s.w >= 3500 && s.w <= 4600; } },
      { text: 'Stell den Lohn der Inhaberin so ein, dass der Mittelwert zwischen \\(4900\\) und \\(5100\\) Franken liegt. Rechne zuerst: Wie gross muss die Summe der sieben Löhne sein?', ok: function(s){ return s.mw >= 4900 && s.mw <= 5100; } },
      { text: 'Lässt sich der Median überhaupt bewegen? Such einen Lohn der Inhaberin, bei dem er nicht mehr \\(4200\\) Franken ist.', ok: function(s){ return !gl(s.med, 4200); } },
      { text: 'Such einen Lohn, bei dem die Standardabweichung kleiner ist als die Quartilsdifferenz.', ok: function(s){ return s.s < s.qd; } },
      { text: 'Der Mittelwert soll mindestens doppelt so gross sein wie der Median. Rechne zuerst: Ab welchem Lohn der Inhaberin ist das so?', ok: function(s){ return s.mw >= 2 * s.med; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function zT(v){ return String(Math.round(v * 1000) / 1000); }
    function liste(l){ return l.map(function(v){ return zT(v); }).join('; '); }
    function texListe(l){ return l.map(function(v){ return zT(v); }).join(';\\ '); }
    function mische(l){ var a = l.slice(); for (var i = a.length - 1; i > 0; i--){ var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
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
    /* Vergleich auf drei Stellen: Wer 4.667 für 14/3 eintippt, hat denselben Fehler gemacht. */
    function diagnose(k, wert){ for (var i = 0; i < k.length; i++) if (Math.abs(k[i][0] - wert) < 0.0006) return k[i][1] || ''; return ''; }

    /* Feste Aufgaben, die eine Zufallsübung nicht treffen darf (HOWTO §15). Die Liste entsteht maschinell in
       seite.py: jede Zahlenliste aus dem gebauten Seitentext, aus den beiden .tex, aus den Simulationen und aus
       den Clips (feste-listen.json). Schlüssel je Typ (T.schl): li|sortierte Werte (alle Typen mit einer Liste),
       pl|Minimum|Maximum (Plausibilität); die Fallbeispiele der Typen «formel» und «welche» (sz|…) sind eigene
       Texte, die in keiner festen Aufgabe vorkommen. */
    var SPERRE = [/*SPERRE*/];
    function gesperrt(T, A){ return T.schl && SPERRE.indexOf(T.schl(A)) >= 0; }
    function liSchl(A){ return 'li|' + aufst(A.l).join(' '); }

    /* n ganze Zahlen von a bis b mit ganzzahliger Summe/n (Mittelwert ganz oder, mit halb = true, auch .5). */
    function ganzMittel(n, a, b, halb){
      var l, s;
      do { l = []; for (var i = 0; i < n; i++) l.push(zufallG(a, b)); s = summe(l); } while ((halb ? 2 * s : s) % n !== 0);
      return l;
    }
    /* Urliste, deren Mitte nicht schon der Median ist und die nicht geordnet dasteht. */
    function urliste(n, a, b){
      var l, s;
      do { l = []; for (var i = 0; i < n; i++) l.push(zufallG(a, b)); s = aufst(l); }
      while (s.join() === l.join() || s[n - 1] - s[0] < 4);
      return l;
    }

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      'mittelwert': { felder: ['x'], muster: function(A){ return A.art ? 'fehlender Wert: {x}' : '\\(\\bar x =\\) {x}'; }, schl: liSchl,
        neu: function(){
          var art = Math.random() < 0.4 ? 1 : 0, n = zufallG(4, 6), l, m;
          do { l = ganzMittel(n, 1, 20, !art); m = mittel(l); } while (aufst(l)[n - 1] === aufst(l)[0] || (art && gl(l[n - 1], m)));
          if (art) return { art: 1, l: l, n: n, m: m, x: l[n - 1], bekannt: l.slice(0, n - 1),
            text: 'Von ' + n + ' Werten sind ' + (n - 1) + ' bekannt: ' + liste(l.slice(0, n - 1)) + '. Der Mittelwert aller ' + n + ' Werte ist \\(' + zT(m) + '\\). Wie gross ist der fehlende Wert?' };
          return { art: 0, l: l, n: n, m: m, x: m, text: 'Urliste: ' + liste(l) + '. Berechne den Mittelwert.' }; },
        kandidaten: function(A){
          var mo = modi(A.l);
          return sichten(A.art ? [[A.m, 'Mittelwert'], [mittel(A.bekannt), 'bekannte'], [A.m * A.n, 'Summe'], [A.m * (A.n - 1) - summe(A.bekannt), 'nicht nur']]
                               : [[summe(A.l), 'Summe'], [median(A.l), 'Median'], [summe(A.l) / (A.n - 1), 'geteilt'], [mo.anzahl > 1 && mo.werte.length === 1 ? mo.werte[0] : undefined, 'Modus']], A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var d = diagnose(this.kandidaten(A), e.x);
          if (d === 'Summe') return A.art ? 'Das ist die Summe aller ' + A.n + ' Werte. Was fehlt noch bis zum gesuchten Wert?' : 'Das ist die Summe. Was fehlt noch bis zum Mittelwert?';
          if (d === 'Median') return 'Das ist der Median, der mittlere Wert der Rangliste. Für den Mittelwert rechnest du mit allen Werten.';
          if (d === 'Modus') return 'Das ist der häufigste Wert, also der Modus. Für den Mittelwert rechnest du mit allen Werten.';
          if (d === 'geteilt') return 'Du hast durch \\(' + (A.n - 1) + '\\) geteilt. Wie viele Werte sind es?';
          if (d === 'Mittelwert') return 'Das ist der Mittelwert selbst. Wie gross muss die Summe aller ' + A.n + ' Werte sein?';
          if (d === 'bekannte') return 'Das ist der Mittelwert der bekannten Werte. Geh von der Summe aus, die alle ' + A.n + ' Werte zusammen haben müssen.';
          if (d === 'nicht nur') return 'Die Summe gehört zu allen ' + A.n + ' Werten, nicht nur zu den bekannten. Rechne sie mit \\(n = ' + A.n + '\\).';
          return A.art ? 'Mittelwert mal Anzahl gibt die Summe aller Werte. Zieh davon die bekannten Werte ab.' : 'Zähl alle Werte zusammen und teile durch ihre Anzahl.'; },
        loesung: function(A){ return A.art ? zT(A.n) + ' \\cdot ' + zT(A.m) + ' = ' + zT(A.n * A.m) + ',\\quad ' + zT(A.n * A.m) + ' - ' + zT(summe(A.bekannt)) + ' = ' + zT(A.x)
                                           : '\\bar{x} = \\tfrac{' + zT(summe(A.l)) + '}{' + A.n + '} = ' + zT(A.m); } },

      'median': { felder: ['x'], muster: '\\(\\tilde x =\\) {x}', schl: liSchl,
        neu: function(){
          var n, l, x, mitte;
          do { n = zufallG(5, 8); l = urliste(n, 1, 30); x = median(l); mitte = n % 2 ? l[(n - 1) / 2] : (l[n / 2 - 1] + l[n / 2]) / 2; } while (gl(mitte, x) || gl(mittel(l), x));
          return { l: l, n: n, x: x, mitte: mitte, text: 'Urliste: ' + liste(l) + '. Bestimme den Median.' }; },
        kandidaten: function(A){
          var s = aufst(A.l), n = A.n;
          return sichten([[A.mitte, 'Urliste'], [mittel(A.l), 'Mittelwert'], [n % 2 ? undefined : s[n / 2 - 1], 'einer'], [n % 2 ? undefined : s[n / 2], 'einer'],
                          [n % 2 ? (n + 1) / 2 : undefined, 'Rang']], A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var d = diagnose(this.kandidaten(A), e.x);
          if (d === 'Urliste') return 'Das ist die Mitte der Urliste. Der Median steht in der Mitte der Rangliste: Ordne zuerst.';
          if (d === 'Mittelwert') return 'Das ist der Mittelwert. Der Median wird nicht gerechnet, sondern in der Rangliste abgezählt.';
          if (d === 'einer') return 'Das ist nur einer der beiden mittleren Werte. Was tust du bei gerader Anzahl?';
          if (d === 'Rang') return 'Das ist der Rang des mittleren Werts. Gefragt ist der Wert, der an dieser Stelle der Rangliste steht.';
          return 'Ordne die ' + A.n + ' Werte der Grösse nach. ' + (A.n % 2 ? 'Der Median hat den Rang \\(' + ((A.n + 1) / 2) + '\\).' : 'Der Median ist der Mittelwert der Werte mit den Rängen \\(' + (A.n / 2) + '\\) und \\(' + (A.n / 2 + 1) + '\\).'); },
        loesung: function(A){ return '\\text{Rangliste: } ' + texListe(aufst(A.l)) + '\\ \\Rightarrow\\ \\tilde{x} = ' + zT(A.x); } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      'quartile': { felder: ['q1', 'q3'], muster: '\\(Q_1 =\\) {q1} \\(Q_3 =\\) {q3}', schl: liSchl,
        neu: function(){
          var n = zufallG(6, 11), l, q, m;
          do { l = aufst(urliste(n, 1, 40)); q = quartile(l); m = quartileMit(l); }
          while (q.q3 - q.q1 < 2 || (n % 2 && gl(m.q1, q.q1) && gl(m.q3, q.q3)) || gl(q.q1, l[0]) || gl(q.q3, l[n - 1]));      // kein Quartil am Rand: sonst träfe «kleinster/grösster Wert» ein richtiges
          return { l: l, n: n, q1: q.q1, q3: q.q3, med: q.med, m1: m.q1, m3: m.q3, text: 'Rangliste: ' + liste(l) + '. Bestimme die Quartile \\(Q_1\\) und \\(Q_3\\).' }; },
        fehler: function(A){
          var f = [[{ q1: zT(A.q1), q3: zT(A.q3 + 0.25) }, 'obere'], [{ q1: zT(A.q1 - 0.25), q3: zT(A.q3) }, 'untere'],
                   [{ q1: zT(A.q3), q3: zT(A.q1) }, 'vertauscht']];
          if (A.n % 2) f.push([{ q1: zT(A.m1), q3: zT(A.m3) }, 'keiner Hälfte']);
          if (!gl(A.l[0], A.q1) && !gl(A.l[A.n - 1], A.q3) && !(A.n % 2 && gl(A.l[0], A.m1) && gl(A.l[A.n - 1], A.m3))) f.push([{ q1: zT(A.l[0]), q3: zT(A.l[A.n - 1]) }, 'kleinste']);
          return f; },
        pruefen: function(A, e){
          var a = gl(e.q1, A.q1), b = gl(e.q3, A.q3);
          if (a && b) return null;
          if (gl(e.q1, A.q3) && gl(e.q3, A.q1)) return 'Die beiden Werte sind vertauscht: \\(Q_1\\) gehört zur unteren Hälfte, \\(Q_3\\) zur oberen.';
          if (A.n % 2 && (a || gl(e.q1, A.m1)) && (b || gl(e.q3, A.m3))) return 'Du hast den Median in die Hälften mitgenommen. Bei ungerader Anzahl gehört er zu keiner Hälfte.';
          if (gl(e.q1, A.l[0]) && gl(e.q3, A.l[A.n - 1])) return 'Das sind der kleinste und der grösste Wert. Die Quartile sind die Mediane der beiden Hälften.';
          if (a) return '\\(Q_1\\) stimmt. Schau die obere Hälfte nochmals an: Welche Werte gehören dazu, und wo ist ihre Mitte?';
          if (b) return '\\(Q_3\\) stimmt. Schau die untere Hälfte nochmals an: Welche Werte gehören dazu, und wo ist ihre Mitte?';
          return 'Bestimme zuerst den Median und teile die Rangliste in zwei Hälften zu je \\(' + Math.floor(A.n / 2) + '\\) Werten. \\(Q_1\\) und \\(Q_3\\) sind die Mediane dieser Hälften.'; },
        loesung: function(A){ var h = Math.floor(A.n / 2); return '\\begin{aligned}&\\text{untere Hälfte: } ' + texListe(A.l.slice(0, h)) + '\\ \\Rightarrow\\ Q_1 = ' + zT(A.q1) + '\\\\&\\text{obere Hälfte: } ' + texListe(A.l.slice(A.n - h)) + '\\ \\Rightarrow\\ Q_3 = ' + zT(A.q3) + '\\end{aligned}'; } },

      'qd': { felder: ['x'], muster: '\\(\\text{QD} =\\) {x}', schl: liSchl,
        neu: function(){
          var n = zufallG(5, 9), l, q, m;
          var s;
          do { l = urliste(n, 1, 30); q = quartile(l); m = quartileMit(l); s = aufst(l); }
          while (q.q3 - q.q1 < 2 || (n % 2 && gl(m.q3 - m.q1, q.q3 - q.q1)) || gl(s[n - 1] - s[0], q.q3 - q.q1));           // QD ≠ Spannweite
          return { l: l, n: n, q1: q.q1, q3: q.q3, x: q.q3 - q.q1, mit: m.q3 - m.q1, spann: s[n - 1] - s[0], text: 'Urliste: ' + liste(l) + '. Bestimme die Quartilsdifferenz.' }; },
        kandidaten: function(A){
          var ur = (function(l){ var h = Math.floor(l.length / 2); return medS(aufst(l.slice(l.length - h))) - medS(aufst(l.slice(0, h))); })(A.l);
          return sichten([[A.spann, 'Spannweite'], [A.q3, 'Abstand von'], [A.q3 + A.q1, 'zusammengezählt'], [A.n % 2 ? A.mit : undefined, 'keiner Hälfte'], [ur, 'Urliste']], A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var d = diagnose(this.kandidaten(A), e.x);
          if (d === 'Spannweite') return 'Das ist grösster minus kleinster Wert, also die Spannweite. Die Quartilsdifferenz braucht \\(Q_1\\) und \\(Q_3\\).';
          if (d === 'Abstand von') return 'Das ist \\(Q_3\\). Gefragt ist der Abstand von \\(Q_1\\) bis \\(Q_3\\).';
          if (d === 'zusammengezählt') return 'Du hast die Quartile zusammengezählt. Gefragt ist ihr Abstand.';
          if (d === 'keiner Hälfte') return 'Du hast den Median in die Hälften mitgenommen. Bei ungerader Anzahl gehört er zu keiner Hälfte.';
          if (d === 'Urliste') return 'Du hast die Hälften aus der Urliste gebildet. Ordne zuerst alle Werte der Grösse nach.';
          return 'Ordne, bestimme den Median, bilde die Hälften, bestimme \\(Q_1\\) und \\(Q_3\\) und rechne \\(Q_3 - Q_1\\).'; },
        loesung: function(A){ return '\\begin{aligned}&\\text{Rangliste: } ' + texListe(aufst(A.l)) + '\\\\&Q_1 = ' + zT(A.q1) + ',\\ Q_3 = ' + zT(A.q3) + '\\ \\Rightarrow\\ \\text{QD} = ' + zT(A.x) + '\\end{aligned}'; } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      'quadratsumme': { felder: ['x'], muster: 'Summe der Quadrate: {x}', schl: liSchl,
        neu: function(){
          var n = zufallG(4, 5), l, s;
          do { l = ganzMittel(n, 1, 15, false); s = aufst(l); } while (s[n - 1] - s[0] < 3 || s[n - 1] - s[0] > 9);
          var m = mittel(l);
          return { l: l, n: n, m: m, x: quadratsumme(l), text: 'Urliste: ' + liste(l) + '. Der Mittelwert ist \\(' + zT(m) + '\\). Berechne die Summe der quadrierten Abweichungen vom Mittelwert.' }; },
        kandidaten: function(A){
          var betr = 0, wq = 0; A.l.forEach(function(v){ betr += Math.abs(v - A.m); wq += v * v; });
          return sichten([[0, 'Null ist'], [betr, 'Minuszeichen'], [wq, 'Werte selbst'], [A.x / (A.n - 1), 'Varianz'], [Math.sqrt(A.x / (A.n - 1)), 'Standardabweichung']], A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var d = diagnose(this.kandidaten(A), e.x);
          if (d === 'Null ist') return 'Null ist die Summe der Abweichungen selbst. Was tust du mit jeder Abweichung, bevor du zusammenzählst?';
          if (d === 'Minuszeichen') return 'Du hast nur die Minuszeichen weggelassen. Jede Abweichung wird quadriert.';
          if (d === 'Werte selbst') return 'Du hast die Werte selbst quadriert. Quadriert werden die Abweichungen vom Mittelwert.';
          if (d === 'Varianz') return 'Das ist schon die Varianz. Gefragt ist die Summe davor, noch nicht geteilt.';
          if (d === 'Standardabweichung') return 'Das ist schon die Standardabweichung. Gefragt ist die Summe der Quadrate, noch nicht geteilt und ohne Wurzel.';
          return 'Bilde für jeden Wert die Abweichung vom Mittelwert \\(' + zT(A.m) + '\\), quadriere sie und zähl die Quadrate zusammen.'; },
        loesung: function(A){ return A.l.map(function(v){ var a = v - A.m; return (a < 0 ? '(' + zT(a) + ')' : zT(a)) + '^2'; }).join(' + ') + ' = ' + zT(A.x); } },

      'standardabweichung': { felder: ['x'], muster: '\\(s =\\) {x}', schl: liSchl,
        neu: function(){
          var n, l, qs, v;
          var a;                                                    // enger Wertebereich je Wurf, damit auch s = 1, 2, 3 oft vorkommen
          do { n = zufallG(4, 6); a = zufallG(1, 14); l = ganzMittel(n, a, a + zufall([4, 6, 9, 12]), false); qs = quadratsumme(l); v = qs / (n - 1); }
          while ([1, 4, 9, 16, 25, 36].indexOf(Math.round(v * 1e6) / 1e6) < 0);
          return { l: l, n: n, m: mittel(l), qs: Math.round(qs), v: Math.round(v), x: Math.sqrt(Math.round(v)), text: 'Urliste: ' + liste(l) + '. Berechne die Standardabweichung \\(s\\) dieser Stichprobe.' }; },
        kandidaten: function(A){ return sichten([[A.v, 'Varianz'], [A.qs, 'Summe der Quadrate'], [Math.sqrt(A.qs / A.n), 'geteilt'], [gl(Math.sqrt(A.qs), A.v) ? undefined : Math.sqrt(A.qs), 'Vor der Wurzel'], [0, 'Null ist']], A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          if (gl(e.x, A.v)) return 'Das ist die Varianz. Welcher Schritt fehlt noch?';      // vor den Sonderprüfungen: bei n = 5, s² = 4 ist √16 = 4
          if (Math.abs(e.x - Math.sqrt(A.qs / A.n)) < 0.006) return 'Du hast durch \\(n = ' + A.n + '\\) geteilt. Wodurch teilst du bei einer Stichprobe?';
          if (Math.abs(e.x - Math.sqrt(A.qs)) < 0.006) return 'Du hast die Wurzel aus der Summe der Quadrate gezogen. Vor der Wurzel wird geteilt.';
          var d = diagnose(this.kandidaten(A), e.x);
          if (d === 'Varianz') return 'Das ist die Varianz. Welcher Schritt fehlt noch?';
          if (d === 'Summe der Quadrate') return 'Das ist die Summe der Quadrate. Es fehlen noch zwei Schritte.';
          if (d === 'Null ist') return 'Null ist die Summe der Abweichungen. Die Abweichungen werden zuerst quadriert.';
          return 'Mittelwert \\(' + zT(A.m) + '\\), Abweichungen bilden, quadrieren, zusammenzählen, durch \\(n - 1 = ' + (A.n - 1) + '\\) teilen, Wurzel ziehen.'; },
        loesung: function(A){ return '\\bar{x} = ' + zT(A.m) + ';\\quad s^2 = \\tfrac{' + A.qs + '}{' + (A.n - 1) + '} = ' + A.v + ';\\quad s = \\sqrt{' + A.v + '} = ' + zT(A.x); } },

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      'formel': { felder: ['f'], muster: '{f:=MITTELWERT(…)|=MEDIAN(…)|=MODUS.EINF(…)|=STABW.S(…)|=MAX(…)|=ANZAHL(…)}',
        schl: function(A){ return 'sz|' + A.id; },
        neu: function(){
          var F = [['=MITTELWERT(…)', 'die Summe aller Werte, geteilt durch ihre Anzahl', 'mittel'],
                   ['=MEDIAN(…)', 'den Wert in der Mitte der Rangliste', 'median'],
                   ['=MODUS.EINF(…)', 'den Wert, der am häufigsten vorkommt', 'modus'],
                   ['=STABW.S(…)', 'ein Mass dafür, wie weit die Werte typischerweise vom Mittelwert abweichen', 'stabw'],
                   ['=MAX(…)', 'den grössten Wert', 'max'],
                   ['=ANZAHL(…)', 'die Anzahl der Zahlen im Bereich', 'anzahl']];
          // QUARTILE.INKL fehlt hier mit Absicht: Die Formel liefert nicht das Q1 des Leitprogramms (Median der Hälften).
          var S = zufall([['C', 3, 'Körpergrössen'], ['D', 2, 'Schulwege in Kilometern'], ['B', 4, 'Reaktionszeiten'], ['E', 2, 'Stückgewichte'], ['C', 5, 'Tagestemperaturen'], ['F', 3, 'Arbeitswege in Minuten']]);
          var k = zufallG(0, 5), n = zufall([30, 45, 60, 80, 120, 250]);
          return { id: S[0] + S[1] + '-' + n + '-' + F[k][2], f: F[k][0], was: F[k][2],
            text: 'In den Zellen ' + S[0] + S[1] + ' bis ' + S[0] + (S[1] + n - 1) + ' stehen ' + n + ' ' + S[2] + '. Welche Formel liefert ' + F[k][1] + '? Die drei Punkte stehen für den Bereich.' }; },
        HILFE: { '=MITTELWERT(…)': 'Diese Formel zählt alle Werte zusammen und teilt durch ihre Anzahl.', '=MEDIAN(…)': 'Diese Formel liefert den mittleren Wert der Rangliste.',
                 '=MODUS.EINF(…)': 'Diese Formel liefert den häufigsten Wert.', '=STABW.S(…)': 'Diese Formel liefert die Standardabweichung, ein Streumass.',
                 '=MAX(…)': 'Hier kommt der grösste Wert des Bereichs heraus.', '=ANZAHL(…)': 'Hier wird nur gezählt, wie viele Zahlen im Bereich stehen.' },
        fehler: function(A){ var H = this.HILFE; return Object.keys(H).filter(function(f){ return f !== A.f; }).map(function(f){ return [{ f: f }, H[f].slice(0, 18)]; }); },
        pruefen: function(A, e){ return e.f === A.f ? null : this.HILFE[e.f] + ' Ist das hier gefragt?'; },
        loesung: function(A){ return '\\text{' + A.f.replace('…', '\\ldots ') + '}'; } },

      'plausibel': { felder: ['a'], muster: '{a:kann stimmen|kann nicht stimmen}',
        schl: function(A){ return 'pl|' + A.min + '|' + A.max; },
        neu: function(){
          var S = zufall([['Körpergrössen in Zentimetern', 150, 200], ['Tagestemperaturen in Grad Celsius', 5, 35], ['Wartezeiten in Minuten', 0, 45], ['Stückgewichte in Gramm', 240, 290],
                          ['Punktzahlen', 10, 100], ['Schulwege in Kilometern', 1, 40]]);
          var min = zufallG(S[1], S[1] + Math.floor((S[2] - S[1]) / 3)), max = zufallG(S[2] - Math.floor((S[2] - S[1]) / 3), S[2]), sp_ = max - min;
          /* «gut»-Fälle müssen sicher möglich sein (Prüfung H1): Mit zwei Werten an den Enden gilt bei n Werten
             s ≥ R/√(2(n − 1)) und s ≤ rund R/2; der Mittelwert liegt zwischen min + R/n und max − R/n. Mit n ≥ 24
             liegen s aus [R/5, R/3] und ein Mittelwert mit Randabstand R/10 sicher darin (pruef-plausibel.mjs). */
          var art = zufall(['mw-tief', 'mw-hoch', 'mw-gut', 'med-hoch', 'med-gut', 's-neg', 's-gross', 's-gut', 'mw-gut', 's-gut']), wert, name, ok, grund;
          if (art === 'mw-tief'){ name = 'Mittelwert'; wert = min - zufallG(1, 6); ok = false; grund = 'Der Mittelwert kann nicht unter dem kleinsten Wert liegen.'; }
          else if (art === 'mw-hoch'){ name = 'Mittelwert'; wert = max + zufallG(1, 6); ok = false; grund = 'Der Mittelwert kann nicht über dem grössten Wert liegen.'; }
          else if (art === 'mw-gut'){ name = 'Mittelwert'; var rand = Math.ceil(sp_ / 10); wert = min + zufallG(rand, sp_ - rand); ok = true; grund = 'Der Mittelwert liegt zwischen kleinstem und grösstem Wert. Diese Probe spricht nicht dagegen.'; }
          else if (art === 'med-hoch'){ name = 'Median'; wert = max + zufallG(1, 6); ok = false; grund = 'Der Median ist ein Wert aus der Mitte der Rangliste. Er kann nicht über dem grössten Wert liegen.'; }
          else if (art === 'med-gut'){ name = 'Median'; wert = min + zufallG(1, sp_ - 1); ok = true; grund = 'Der Median liegt zwischen kleinstem und grösstem Wert. Diese Probe spricht nicht dagegen.'; }
          else if (art === 's-neg'){ name = 'Standardabweichung'; wert = -zufallG(1, Math.max(2, Math.floor(sp_ / 4))); ok = false; grund = 'Die Standardabweichung ist eine Wurzel. Sie ist nie negativ.'; }
          else if (art === 's-gross'){ name = 'Standardabweichung'; wert = sp_ + zufallG(2, 15); ok = false; grund = 'Grösster minus kleinster Wert ist \\(' + sp_ + '\\). Die Standardabweichung kann nicht grösser sein.'; }
          else { name = 'Standardabweichung'; wert = zufallG(Math.ceil(sp_ / 5), Math.floor(sp_ / 3)); ok = true; grund = 'Die Standardabweichung ist nicht negativ und kleiner als grösster minus kleinster Wert, \\(' + sp_ + '\\). Diese Proben sprechen nicht dagegen.'; }
          var n = zufall([24, 36, 50, 75, 120]);
          return { min: min, max: max, n: n, wert: wert, art: art, a: ok ? 'kann stimmen' : 'kann nicht stimmen', grund: grund, name: name,
            text: n + ' ' + S[0] + ', kleinster Wert \\(' + min + '\\), grösster Wert \\(' + max + '\\). Das Programm zeigt an: ' + name + ' \\(' + wert + '\\). Kann das stimmen?' }; },
        fehler: function(A){ return [[{ a: A.a === 'kann stimmen' ? 'kann nicht stimmen' : 'kann stimmen' }, 'Vergleiche']]; },
        pruefen: function(A, e){
          if (e.a === A.a) return null;
          return A.name === 'Standardabweichung' ? 'Vergleiche die Zahl mit null und mit grösster minus kleinster Wert. Was gilt für jede Standardabweichung?'
                                                 : 'Vergleiche die Zahl mit dem kleinsten und mit dem grössten Wert. Wo muss ein ' + A.name + ' liegen?'; },
        loesung: function(A){ return '\\text{' + A.a + '}'; }, nachsatz: function(A){ return A.grund; } },

      /* ── Kapitel 5 ─────────────────────────────────────────────── */
      'welche': { felder: ['m'], muster: '{m:Mittelwert|Median|Modus}',
        schl: function(A){ return 'sz|' + A.id; },
        FAELLE: [
          { id: 'einkommen', m: 'Median', text: 'In einer Gemeinde wohnen viele Personen mit gewöhnlichem Einkommen und zwei mit einem Millioneneinkommen. Welches Lagemass beschreibt das typische Einkommen am besten?' },
          { id: 'eisdiele', m: 'Modus', text: 'Eine Eisdiele notiert einen Tag lang, welche Sorte verkauft wird. Welches Lagemass lässt sich für die Sorten angeben?' },
          { id: 'ernte', m: 'Mittelwert', text: 'Ein Hof wiegt jeden Tag die geerntete Menge Äpfel und will am Ende der Woche aus einer einzigen Zahl die gesamte Erntemenge berechnen können. Welches Lagemass braucht er?' },
          { id: 'ping', m: 'Median', text: 'Die Antwortzeit eines Servers liegt fast immer bei rund 20 Millisekunden, wegen eines Aussetzers aber einmal bei 9000 Millisekunden. Welches Lagemass beschreibt die übliche Antwortzeit am besten?' },
          { id: 'trikot', m: 'Modus', text: 'Ein Verein bestellt Trikots in den Grössen S, M, L und XL und will wissen, welche Grösse am meisten gebraucht wird. Welches Lagemass gibt die Antwort?' },
          { id: 'schrauben', m: 'Mittelwert', text: 'Die Längen von 200 Schrauben einer Maschine sind symmetrisch um den Sollwert verteilt, ohne Ausreisser. Dazu soll die Standardabweichung angegeben werden. Welches Lagemass gehört zu ihr?' },
          { id: 'alter-kurs', m: 'Median', text: 'In einem Kurs sind elf Teilnehmende zwischen 17 und 20 Jahre alt, eine Person ist 64. Welches Lagemass beschreibt das typische Alter am besten?' },
          { id: 'haarfarbe', m: 'Modus', text: 'In einer Klasse wird die Haarfarbe notiert. Welches Lagemass lässt sich angeben?' },
          { id: 'verbrauch', m: 'Mittelwert', text: 'Ein Betrieb kennt den Stromverbrauch jedes Tages im Monat und will daraus den Verbrauch des ganzen Monats hochrechnen. Mit welchem Lagemass geht das?' },
          { id: 'hauspreise', m: 'Median', text: 'Die Kaufpreise in einem Quartier sind schief verteilt: viele günstige Häuser, wenige sehr teure. Welches Lagemass beschreibt den typischen Preis am besten?' },
          { id: 'wahlfach', m: 'Modus', text: 'Eine Schule fragt alle Lernenden nach ihrem liebsten Wahlfach. Welches Lagemass lässt sich angeben?' },
          { id: 'noten-symm', m: 'Mittelwert', text: 'Die Noten einer Klasse liegen symmetrisch zwischen 3.5 und 5.5, ohne Ausreisser. Für das Zeugnis zählt, dass jede Note mit ihrem Wert eingeht. Welches Lagemass erfüllt das?' },
          { id: 'spenden', m: 'Median', text: 'Bei einer Sammlung geben fast alle zwischen 10 und 50 Franken, eine Firma gibt 20\u202f000 Franken. Welches Lagemass beschreibt die typische Spende am besten?' },
          { id: 'spendensumme', m: 'Mittelwert', text: 'Bei einer Sammlung geben fast alle zwischen 10 und 50 Franken, eine Firma gibt 20\u202f000 Franken. Aus welchem Lagemass lässt sich zusammen mit der Anzahl der Spenden die gesamte Summe berechnen?' }
        ],
        HILFE: { 'Mittelwert': 'Der Mittelwert rechnet mit jedem Wert, auch mit einem Ausreisser, und braucht Zahlen.',
                 'Median': 'Der Median braucht Werte, die sich ordnen lassen. Er reagiert nicht auf einzelne extreme Werte, sagt aber nichts über die Summe.',
                 'Modus': 'Der Modus nennt nur den häufigsten Wert. Bei Messwerten, die kaum zweimal vorkommen, sagt er wenig.' },
        neu: function(){ var S = zufall(this.FAELLE); return { id: S.id, m: S.m, text: S.text }; },
        fehler: function(A){ var H = this.HILFE; return Object.keys(H).filter(function(m){ return m !== A.m; }).map(function(m){ return [{ m: m }, H[m].slice(0, 18)]; }); },
        pruefen: function(A, e){ return e.m === A.m ? null : this.HILFE[e.m] + ' Passt das zu dieser Situation?'; },
        loesung: function(A){ return '\\text{' + A.m + '}'; } },

      'wirkung': { felder: ['a', 'b'], muster: '<span class="nb">Mittelwert: + {a}</span> <span class="nb">Median: + {b}</span>', schl: liSchl,
        neu: function(){
          var n = zufall([4, 5, 8, 10]), l, s, art = Math.random() < 0.65 ? 0 : 1, d = n * zufallG(2, 9);
          do { l = []; while (l.length < n){ var v = zufallG(10, 60); if (l.indexOf(v) < 0) l.push(v); } s = aufst(l); } while (s[n - 1] - s[n - 2] < 1);
          if (art) d = zufallG(2, 12);
          return { l: s, n: n, art: art, d: d, a: art ? d : d / n, b: art ? d : 0,
            text: 'Rangliste: ' + liste(s) + '. ' + (art ? 'Jeder Wert wird um \\(' + d + '\\) erhöht.' : 'Der grösste Wert, \\(' + s[n - 1] + '\\), wird durch \\(' + (s[n - 1] + d) + '\\) ersetzt.')
                  + ' Um wie viel steigt der Mittelwert, um wie viel der Median?' }; },
        fehler: function(A){
          return A.art ? [[{ a: zT(A.d * A.n), b: zT(A.d) }, 'Summe'], [{ a: zT(A.d), b: '0' }, 'Median'], [{ a: zT(A.d / A.n), b: zT(A.d) }, 'Teile']]
                       : [[{ a: zT(A.d), b: '0' }, 'Summe'], [{ a: zT(A.a), b: zT(A.a) }, 'Median'], [{ a: zT(A.a), b: zT(A.d) }, 'Median'], [{ a: '0', b: '0' }, 'Summe']]; },
        pruefen: function(A, e){
          var a = gl(e.a, A.a), b = gl(e.b, A.b);
          if (a && b) return null;
          if (A.art){
            if (!b) return 'Jeder Wert rückt um \\(' + A.d + '\\) nach oben, auch der in der Mitte der Rangliste. Was heisst das für den Median?';
            if (gl(e.a, A.d * A.n)) return 'Um so viel steigt die Summe. Der Mittelwert ist Summe durch Anzahl.';
            return 'Die Summe steigt um \\(' + A.n + ' \\cdot ' + A.d + '\\). Teile diese Zunahme durch die Anzahl der Werte.';
          }
          if (!b) return 'Der grösste Wert bleibt der grösste: An den Rängen ändert sich nichts. Was heisst das für den Median?';
          if (gl(e.a, A.d)) return 'Um so viel steigt die Summe. Der Mittelwert ist Summe durch Anzahl.';
          if (gl(e.a, 0)) return 'Der Mittelwert rechnet mit allen Werten. Wird einer grösser, steigt die Summe.';
          return 'Die Summe steigt um \\(' + A.d + '\\). Teile diese Zunahme durch die Anzahl der Werte, \\(n = ' + A.n + '\\).'; },
        loesung: function(A){ return A.art ? '\\text{Mittelwert } +' + A.d + ',\\quad \\text{Median } +' + A.d
                                           : '\\text{Mittelwert } +\\tfrac{' + A.d + '}{' + A.n + '} = +' + zT(A.a) + ',\\quad \\text{Median } +0'; } }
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
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = ein.querySelector('select') ? 'Wähle eine Antwort aus.' : (T.felder.length > 1 ? 'Fülle beide Felder aus.' : 'Fülle das Feld aus.'); return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>12</code>, <code>0.5</code>, <code>12.5</code>.'; return; }
        versuche++;
        var f = T.pruefen(A, e);
        if (f === null){
          serie = versuche === 1 ? serie + 1 : 0; geloest = true;
          rueck.className = 'ue-rueck richtig';
          rueck.innerHTML = '✓ Richtig' + (T.nachsatz ? ': ' + T.nachsatz(A) : '') + (komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + ' <button type="button" class="ue-weiter">Nächste</button>';
          rueck.querySelector('.ue-weiter').addEventListener('click', neu);
        } else {
          serie = 0; rueck.className = 'ue-rueck falsch';
          rueck.innerHTML = f + (versuche >= 2 ? ' <details class="ue-loes"><summary>Lösung</summary>\\(' + T.loesung(A) + '\\)' + (T.nachsatz ? ' ' + T.nachsatz(A) : '') + '</details>' : '');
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
