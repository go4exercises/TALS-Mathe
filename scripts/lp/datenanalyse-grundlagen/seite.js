<script>
/* Leitprogramm Datenanalyse: Grundlagen — vier Simulationen mit Aufgabenleiste (Stichprobe ziehen, ein Wert
   wandert durch die Rangliste, Mini-Tabellenkalkulation, Stichproben im Vergleich) und acht Übungen mit
   Rückmeldung. Aufgabenleiste und Übungsgerüst wie in den anderen Leitprogrammen (scripts/lp/lineare-gleichungen/
   seite.js). Begriffe und Notation wie auf der Themenseite 4.1: Grundgesamtheit, Stichprobe, Stichprobenumfang n,
   Urliste, Rangliste, Rang (gleiche Werte belegen verschiedene Ränge), Formeln ANZAHL, MIN, KKLEINSTE.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Grundgesamtheit und Daten (betrachteter Wert, Bereich) ·
   orange = Stichprobe, Rang bzw. k · grün = Ergebnis (was eine Formel liefert, wahrer Anteil) · rot = Fehler.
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

  /* ---------- Die Schule: 12 Klassen zu 20 Lernenden (Simulationen 1 und 4) ----------
     Jede Klasse ein Block 5 × 4. Person p = 20 · Klasse + Platz. */
  var KLASSEN = 12, JE = 20, ALLE_P = KLASSEN * JE;
  function ort(p){
    var c = Math.floor(p / JE), j = p % JE;
    return { x: 15 + (c % 4) * 86 + (j % 5) * 14, y: 27 + Math.floor(c / 4) * 78 + Math.floor(j / 5) * 14, klasse: c };
  }
  function klassenNamen(svg){
    for (var c = 0; c < KLASSEN; c++) el(svg, 'text', { x: 8 + (c % 4) * 86, y: 15 + Math.floor(c / 4) * 78, 'class': 'kl-name' }, 'Klasse ' + (c + 1));
  }
  /* k verschiedene Zahlen aus der Liste, zufällig und ohne Zurücklegen. */
  function ziehe(liste, k){
    var a = liste.slice(), aus = [];
    for (var i = 0; i < k && a.length; i++){ var j = Math.floor(Math.random() * a.length); aus.push(a[j]); a[j] = a[a.length - 1]; a.pop(); }
    return aus;
  }
  function bereichP(von, bis){ var a = []; for (var p = von; p < bis; p++) a.push(p); return a; }

  /* ---------- Kapitel 1: Stichprobe ziehen ----------
     Grundgesamtheit wählbar (ganze Schule N = 240 oder nur Klasse 1, N = 20), Regler n in Fünferschritten,
     «neu ziehen» wählt andere Personen. Die Anzeige nennt N und n, den Anteil bewusst nicht — den rechnen
     die Aufgaben der Leiste. Antippen zeigt Merkmalsträger, Merkmal (Schulweg) und Ausprägung.
     Start: Schule, n = 40 (löst keine Aufgabe). */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var svg = fig.querySelector('svg'), nr = fig.querySelector('input[data-p="n"]'), wahl = fig.querySelector('.sim-wahl'),
        info = fig.querySelector('[data-rolle="info"]');
    var bewegt = {}, zuege = 0, getippt = null, tipps = 0, probe = [], pruefen = function(){};
    function weg(p){ return 5 + (p * 37) % 56; }                 // Schulweg in Minuten, fest je Person
    function gg(){ return wahl.value === 'klasse' ? bereichP(0, JE) : bereichP(0, ALLE_P); }
    function neuZiehen(){ probe = ziehe(gg(), +nr.value); }
    // Passt n nicht mehr in die neue Grundgesamtheit, fällt es auf 10 — nicht auf das Maximum: Ein Griff in die Auswahlliste
    // darf keine Aufgabe lösen («Befrage alle», «einen Viertel davon»).
    function grenzen(){ var alt = +nr.value; nr.max = wahl.value === 'klasse' ? JE : ALLE_P; if (alt >= +nr.max) nr.value = 10; }   // alt vorher lesen: der Browser klemmt den Wert schon beim Setzen von max
    nr.addEventListener('input', function(){ bewegt.n = true; neuZiehen(); zeichnen(); });
    wahl.addEventListener('change', function(){ grenzen(); getippt = null; neuZiehen(); zeichnen(); });
    fig.querySelector('.neu-ziehen').addEventListener('click', function(){ zuege++; neuZiehen(); zeichnen(); });
    svg.addEventListener('click', function(ev){
      var r = svg.getBoundingClientRect(), x = (ev.clientX - r.left) * 352 / r.width, y = (ev.clientY - r.top) * 250 / r.height;
      var best = null, d = 81;
      for (var p = 0; p < ALLE_P; p++){ var o = ort(p), q = (o.x - x) * (o.x - x) + (o.y - y) * (o.y - y); if (q < d){ d = q; best = p; } }
      if (best === null) return;
      getippt = best; tipps++; zeichnen();
    });
    function zust(){
      var N = gg().length;
      nr.parentNode.querySelector('.sl-val').textContent = nr.value;
      return { N: N, n: +nr.value, klasse: wahl.value === 'klasse', zuege: zuege, bewegt: bewegt, tipps: tipps,
               getippt: getippt, getipptDrin: getippt !== null && probe.indexOf(getippt) >= 0,
               getipptAussen: getippt !== null && wahl.value === 'klasse' && ort(getippt).klasse > 0 };
    }
    var sim = { zustand: zust, zeichnen: zeichnen,
      aufraeumen: function(){ wahl.value = 'schule'; nr.max = ALLE_P; nr.value = nr.defaultValue;
        for (var k in bewegt) delete bewegt[k]; zuege = 0; tipps = 0; getippt = null; neuZiehen(); } };
    function zeichnen(){
      var s = zust(), drin = {};
      probe.forEach(function(p){ drin[p] = true; });
      leeren(svg); klassenNamen(svg);
      for (var p = 0; p < ALLE_P; p++){
        var o = ort(p), aussen = s.klasse && o.klasse > 0;
        el(svg, 'circle', { cx: o.x, cy: o.y, r: 4.6, 'class': 'pers' + (aussen ? ' aussen' : drin[p] ? ' drin' : '') });
      }
      if (getippt !== null){ var g = ort(getippt); el(svg, 'circle', { cx: g.x, cy: g.y, r: 7.6, 'class': 'tipp' }); }
      fig.querySelector('[data-rolle="formel"]').innerHTML =
        nb(sp('tx-blau', 'Grundgesamtheit: N = ' + s.N)) + '; ' +
        nb(sp('tx-orange', s.n === s.N ? 'Vollerhebung: n = N = ' + s.n : 'Stichprobe: n = ' + s.n));
      if (getippt === null) info.textContent = 'Tippe eine Person an.';
      else {
        var o2 = ort(getippt), ausserhalb = s.klasse && o2.klasse > 0;
        info.innerHTML = nb('Merkmalsträger: Person ' + (getippt + 1) + ' (Klasse ' + (o2.klasse + 1) + ')') + '; ' + nb('Merkmal: Schulweg') + '; ' +
          nb('Ausprägung: ' + weg(getippt) + ' min') + '; ' + nb(ausserhalb ? 'gehört nicht zur Grundgesamtheit' : s.getipptDrin ? sp('tx-orange', 'in der Stichprobe') : 'nicht in der Stichprobe');
      }
      pruefen();
    }
    neuZiehen();
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am Regler \\(n\\) und drück einmal «neu ziehen». Was ändert sich, was bleibt?', ok: function(s){ return s.bewegt.n && s.zuege >= 1; } },
      { text: 'Befrage genau einen Viertel der Schule.', ok: function(s){ return !s.klasse && s.n === 60; } },
      { text: 'Tippe eine Person an, die zur Grundgesamtheit gehört, aber nicht in der Stichprobe ist.', ok: function(s){ return s.tipps >= 1 && s.getippt !== null && !s.getipptDrin && !s.getipptAussen; } },
      { text: 'Die Stichprobe soll \\(12.5\\,\\%\\) der Grundgesamtheit umfassen.', ok: function(s){ return !s.klasse && s.n === 30; } },
      { text: 'Lass \\(n\\) stehen und zieh dreimal neu. Sind es jedes Mal dieselben Personen?', ok: function(s){ return s.zuege >= 3; } },
      { text: 'Befrage alle 240. Wie gross ist \\(n\\) dann, und wie nennt die Anzeige eine solche Erhebung?', ok: function(s){ return !s.klasse && s.n === s.N; } },
      { text: 'Neue Fragestellung: Dich interessiert nur Klasse 1. Wähle sie als Grundgesamtheit und befrage einen Viertel davon.', ok: function(s){ return s.klasse && s.n === 5; } },
      { text: 'Die Grundgesamtheit ist jetzt Klasse 1. Tippe eine Person an, die nicht mehr dazugehört.', setup: function(){ wahl.value = 'klasse'; grenzen(); neuZiehen(); },
        ok: function(s){ return s.klasse && s.tipps >= 1 && s.getipptAussen; } },
      { text: 'Tippe eine Person an, die in der Stichprobe ist, und lies Merkmal und Ausprägung ab.', ok: function(s){ return s.tipps >= 1 && s.getipptDrin; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Ein Wert wandert durch die Rangliste ----------
     Urliste mit zehn Werten: neun fest, der vierte (blau) hängt am Regler w. Darunter die Rangliste mit den
     Rängen 1 bis 10; Regler k markiert den Wert mit Rang k (orange). Start: w = 5.5 (Rang 6), k = 4. */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var svg = fig.querySelector('svg'), wr = fig.querySelector('input[data-p="w"]'), kr = fig.querySelector('input[data-p="k"]');
    var FEST = [6, 2, 9, null, 4, 7, 2, 5, 8, 4], ORT = 3, bewegt = {}, pruefen = function(){};
    wr.addEventListener('input', function(){ bewegt.w = true; zeichnen(); });
    kr.addEventListener('input', function(){ bewegt.k = true; zeichnen(); });
    function zust(){
      var w = +wr.value, k = +kr.value, ur = FEST.map(function(v){ return v === null ? w : v; });
      // Ordnung: gleiche Werte in der Reihenfolge der Urliste, der blaue Wert innerhalb seiner Gruppe zuletzt
      var idx = ur.map(function(v, i){ return i; }).sort(function(a, b){ return ur[a] - ur[b] || (a === ORT) - (b === ORT) || a - b; });
      var gleich = ur.filter(function(v){ return v === w; }).length, kleiner = ur.filter(function(v){ return v < w; }).length;
      wr.parentNode.querySelector('.sl-val').textContent = z(w); kr.parentNode.querySelector('.sl-val').textContent = k;
      return { w: w, k: k, ur: ur, idx: idx, gleich: gleich, rangVon: kleiner + 1, rangBis: kleiner + gleich, wertK: ur[idx[k - 1]], bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; } };
    function X(i){ return 10 + i * 34; }
    function zeichnen(){
      var s = zust(), i, platzBlau = s.idx.indexOf(ORT);
      leeren(svg);
      el(svg, 'text', { x: 10, y: 13, 'class': 'rl-titel' }, 'Urliste');
      el(svg, 'text', { x: 10, y: 85, 'class': 'rl-titel' }, 'Rangliste');
      el(svg, 'line', { x1: X(ORT) + 15, y1: 50, x2: X(platzBlau) + 15, y2: 92, 'class': 'rl-weg' });
      for (i = 0; i < 10; i++){
        el(svg, 'rect', { x: X(i), y: 20, width: 30, height: 30, rx: 3, 'class': 'karte' + (i === ORT ? ' blau' : '') });
        el(svg, 'text', { x: X(i) + 15, y: 40, 'class': 'k-zahl' + (i === ORT ? ' blau' : '') }, z(s.ur[i]));
      }
      for (i = 0; i < 10; i++){
        var u = s.idx[i], blau = u === ORT;
        el(svg, 'rect', { x: X(i), y: 92, width: 30, height: 30, rx: 3, 'class': 'karte' + (blau ? ' blau' : '') });
        el(svg, 'text', { x: X(i) + 15, y: 112, 'class': 'k-zahl' + (blau ? ' blau' : '') }, z(s.ur[u]));
        el(svg, 'text', { x: X(i) + 15, y: 138, 'class': 'rang' + (i === s.k - 1 ? ' aktiv' : '') }, String(i + 1));
      }
      el(svg, 'rect', { x: X(s.k - 1) - 2.5, y: 89.5, width: 35, height: 55, rx: 5, 'class': 'k-rahmen' });
      el(svg, 'text', { x: 10, y: 161, 'class': 'rl-titel rang-wort' }, 'Rang');
      var t = nb('n = 10') + '; ';
      t += s.gleich === 1 ? nb(sp('tx-blau', 'Wert ' + z(s.w)) + ' hat Rang ' + s.rangVon)
        : nb(sp('tx-blau', 'Wert ' + z(s.w)) + ' kommt ' + s.gleich + '-mal vor:') + ' ' + nb('Ränge ' + s.rangVon + ' bis ' + s.rangBis);
      t += '; ' + nb(sp('tx-orange', 'Rang k = ' + s.k) + ' hat der Wert ' + z(s.wertK));
      fig.querySelector('[data-rolle="formel"]').innerHTML = t;
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am blauen Wert und beobachte, wie er durch die Rangliste wandert.', ok: function(s){ return s.bewegt.w; } },
      { text: 'Stell den blauen Wert so ein, dass er allein Rang 1 hat.', ok: function(s){ return s.gleich === 1 && s.rangVon === 1; } },
      { text: 'Jetzt soll der blaue Wert allein Rang 10 haben.', ok: function(s){ return s.gleich === 1 && s.rangVon === 10; } },
      { text: 'Stell den blauen Wert so ein, dass derselbe Wert dreimal in der Liste steht. Welche Ränge belegt er?', ok: function(s){ return s.gleich === 3; } },
      { text: 'Der blaue Wert soll Rang 3 haben, ohne dass er einem anderen gleicht.', ok: function(s){ return s.gleich === 1 && s.rangVon === 3; } },
      { text: 'Lass den blauen Wert stehen. Stell \\(k\\) so ein, dass der grösste Wert markiert ist.', ok: function(s){ return s.k === 10; } },
      { text: 'Welchen Rang hat der Wert 7? Stell \\(k\\) darauf.', ok: function(s){ return s.wertK === 7; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Mini-Tabellenkalkulation ----------
     Spalte B mit acht Lernzeiten (B2:B9); B5 hängt am Regler. Drei Formeln mit gemeinsamem Bereich B2:B<e>;
     der Regler «Bereich bis Zeile» verschiebt e, der Regler k steuert KKLEINSTE. Schalter: In B8 steht Text
     («krank») statt einer Zahl — ANZAHL, MIN und KKLEINSTE übergehen Text und leere Zellen. Ist k grösser als
     die Anzahl Zahlen im Bereich, zeigt KKLEINSTE eine Fehlermeldung.
     Start: B5 = 4, k = 2, Bereich B2:B7 (die Formeln sehen sechs der acht Werte). */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var blatt = fig.querySelector('.blatt tbody'), wr = fig.querySelector('input[data-p="w"]'), kr = fig.querySelector('input[data-p="k"]'),
        er = fig.querySelector('input[data-p="e"]'), krank = fig.querySelector('.sim-schalter input'), aus = fig.querySelector('.formeln');
    var NAMEN = ['Anna', 'Ben', 'Clara', 'Dario', 'Elif', 'Fabio', 'Gina', 'Hugo'], WERTE = [3, 5, 2, null, 6, 3, 1, 7];
    var bewegt = {}, pruefen = function(){};
    [wr, kr, er].forEach(function(r){ r.addEventListener('input', function(){ bewegt[r.dataset.p] = true; zeichnen(); }); });
    krank.addEventListener('change', zeichnen);
    function zust(){
      var w = +wr.value, k = +kr.value, e = +er.value, zellen = [], zahlen = [];
      for (var zl = 2; zl <= 10; zl++){
        var i = zl - 2, v = i < 8 ? (WERTE[i] === null ? w : WERTE[i]) : '';
        if (zl === 8 && krank.checked) v = 'krank';
        zellen.push(v);
        if (zl <= e && typeof v === 'number') zahlen.push(v);
      }
      var sort = aufst(zahlen);
      wr.parentNode.querySelector('.sl-val').textContent = z(w); kr.parentNode.querySelector('.sl-val').textContent = k;
      er.parentNode.querySelector('.sl-val').textContent = e;
      return { w: w, k: k, e: e, krank: krank.checked, zellen: zellen, anzahl: zahlen.length, min: sort[0], max: sort[sort.length - 1],
               minAllein: sort.length < 2 || sort[0] < sort[1],
               kk: k <= sort.length ? sort[k - 1] : null, bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var q in bewegt) delete bewegt[q]; },
      setze: function(p, v){ fig.querySelector('input[data-p="' + p + '"]').value = v; } };
    function zeichnen(){
      var s = zust(), h = '<tr><th>1</th><td class="kopf">Name</td><td class="kopf">Lernzeit [h]</td></tr>';
      for (var zl = 2; zl <= 10; zl++){
        var v = s.zellen[zl - 2], kl = (zl <= s.e ? 'im-bereich' : '') + (zl === 5 ? ' wert' : '') + (typeof v === 'string' && v ? ' text' : '');
        h += '<tr><th>' + zl + '</th><td>' + (zl <= 9 ? NAMEN[zl - 2] : '') + '</td><td class="' + kl.trim() + '">' + (typeof v === 'number' ? z(v) : v) + '</td></tr>';
      }
      blatt.innerHTML = h;
      var B = sp('tx-blau', 'B2:B' + s.e);
      aus.innerHTML =
        '<div class="fz"><code>=ANZAHL(' + B + ')</code><span class="erg">' + s.anzahl + '</span></div>' +
        '<div class="fz"><code>=MIN(' + B + ')</code><span class="erg">' + z(s.min) + '</span></div>' +
        '<div class="fz"><code>=KKLEINSTE(' + B + '; ' + sp('tx-orange', s.k) + ')</code>' +
        (s.kk === null ? '<span class="erg fehler">Fehlermeldung</span>' : '<span class="erg">' + z(s.kk) + '</span>') + '</div>';
      pruefen();
    }
    function bis9(sm){ sm.setze('e', 9); }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am Wert in B5 und beobachte, was die drei Formeln liefern.', ok: function(s){ return s.bewegt.w; } },
      { text: 'Die Tabelle hat acht Personen, die Formeln sehen erst sechs. Erweitere den Bereich, bis ANZAHL 8 liefert.', ok: function(s){ return s.anzahl === 8; } },
      { text: 'Der Bereich reicht jetzt bis Zeile 9. Stell B5 so ein, dass Dario allein den kleinsten Wert hat. Was liefert MIN?', setup: bis9, ok: function(s){ return s.e >= 9 && s.w === s.min && s.minAllein; } },
      { text: 'Wähle \\(k\\) so, dass KKLEINSTE den grössten der acht Werte liefert.', setup: bis9, ok: function(s){ return s.anzahl === 8 && s.k === 8; } },
      { text: 'KKLEINSTE soll 5 liefern. Welches \\(k\\) brauchst du?', setup: bis9, ok: function(s){ return s.kk === 5; } },
      { text: 'Gina war krank: Schalte «Gina fehlt» ein. Was liefert ANZAHL jetzt? Stell \\(k\\) so ein, dass KKLEINSTE wieder den grössten Wert liefert.', setup: bis9, ok: function(s){ return s.krank && s.kk !== null && s.k === s.anzahl; } },
      { text: 'Schalte «Gina fehlt» ein und stell \\(k\\) auf 8. Was zeigt KKLEINSTE? Überleg, warum, und vergleiche mit dem Festhalten.', setup: bis9, ok: function(s){ return s.krank && s.k === 8 && s.kk === null; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4: Stichproben im Vergleich ----------
     Dieselbe Schule (240 Lernende). Merkmal: kommt mit dem Velo (gefüllt). Je Klasse 16, 14, 12, 10, 9, 8, 7, 6, 5,
     4, 3, 2 Velofahrende, zusammen 96 = 40 %. Befragt wird zufällig aus der ganzen Schule oder nur aus Klasse 1
     (80 %) bzw. Klasse 12 (10 %). Der Streifen zeigt den wahren Anteil (grün) und die Ergebnisse der Züge
     (orange). Jede Änderung an n oder an der Auswahl beginnt eine neue Reihe.
     Start: zufällig, n = 40, ein Zug (löst keine Aufgabe). */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var svg = fig.querySelector('svg'), nr = fig.querySelector('input[data-p="n"]'), wahl = fig.querySelector('.sim-wahl');
    var VELO = [16, 14, 12, 10, 9, 8, 7, 6, 5, 4, 3, 2], WAHR = 40;
    var probe = [], reihe = [], knopf = 0, pruefen = function(){};
    function velo(p){ var c = Math.floor(p / JE), j = p % JE; return (j * 7 + c * 3) % JE < VELO[c]; }
    function topf(){ return wahl.value === 'k1' ? bereichP(0, JE) : wahl.value === 'k12' ? bereichP(11 * JE, 12 * JE) : bereichP(0, ALLE_P); }
    function ziehen(){
      probe = ziehe(topf(), +nr.value);
      var v = probe.filter(velo).length;
      reihe.push({ velo: v, p: 100 * v / probe.length });
      if (reihe.length > 40) reihe.shift();
    }
    function neueReihe(){ reihe = []; knopf = 0; ziehen(); }
    function grenzen(){ var alt = +nr.value; nr.max = wahl.value === 'alle' ? ALLE_P : JE; if (alt >= +nr.max) nr.value = 10; }      // wie in Simulation 1
    nr.addEventListener('input', function(){ neueReihe(); zeichnen(); });
    wahl.addEventListener('change', function(){ grenzen(); neueReihe(); zeichnen(); });
    fig.querySelector('.neu-ziehen').addEventListener('click', function(){ knopf++; ziehen(); zeichnen(); });
    function zust(){
      nr.parentNode.querySelector('.sl-val').textContent = nr.value;
      var weit = 0; reihe.forEach(function(r){ weit = Math.max(weit, Math.abs(r.p - WAHR)); });
      return { n: +nr.value, wahl: wahl.value, knopf: knopf, weit: weit, letzter: reihe[reihe.length - 1] };
    }
    var sim = { zustand: zust, zeichnen: zeichnen,
      aufraeumen: function(){ wahl.value = 'alle'; nr.max = ALLE_P; nr.value = nr.defaultValue; neueReihe(); } };
    function SX(p){ return 26 + 3 * p; }
    function zeichnen(){
      var s = zust(), drin = {}, p;
      probe.forEach(function(q){ drin[q] = true; });
      leeren(svg); klassenNamen(svg);
      for (p = 0; p < ALLE_P; p++){
        var o = ort(p);
        el(svg, 'circle', { cx: o.x, cy: o.y, r: 4.2, 'class': 'pers' + (velo(p) ? ' velo' : '') });
        if (drin[p]) el(svg, 'circle', { cx: o.x, cy: o.y, r: 6.3, 'class': 'ring' });
      }
      // Streifen 0 … 100 %
      var Y = 292;
      el(svg, 'line', { x1: SX(0), y1: Y, x2: SX(100), y2: Y, 'class': 'st-achse' });
      [0, 20, 40, 60, 80, 100].forEach(function(q){
        el(svg, 'line', { x1: SX(q), y1: Y - 3, x2: SX(q), y2: Y + 3, 'class': 'st-achse' });
        el(svg, 'text', { x: SX(q), y: Y + 15, 'class': 'st-zahl' }, q + ' %');
      });
      el(svg, 'line', { x1: SX(WAHR), y1: Y - 40, x2: SX(WAHR), y2: Y + 5, 'class': 'st-wahr' });
      el(svg, 'text', { x: SX(WAHR) + 4, y: Y - 34, 'class': 'st-wahr-text' }, 'wahr: 40 %');
      var stapel = {};
      reihe.forEach(function(r, i){
        var key = Math.round(r.p * 2), h = stapel[key] = (stapel[key] || 0) + 1;
        el(svg, 'circle', { cx: SX(r.p), cy: Y - 6 * h + (h > 6 ? 6 * (h - 6) : 0), r: i === reihe.length - 1 ? 4 : 2.8, 'class': 'st-zug' + (i === reihe.length - 1 ? ' neu' : '') });
      });
      var L = s.letzter;
      fig.querySelector('[data-rolle="formel"]').innerHTML = nb(sp('tx-orange', 'Stichprobe: n = ' + s.n)) + '; ' + nb('davon mit Velo: ' + L.velo) + '; ' +
        nb((1000 * L.velo % s.n === 0 ? 'Anteil: ' : 'Anteil ≈ ') + z(Math.round(L.p * 10) / 10) + ' %') + '; ' + nb(sp('tx-gruen', 'wahr: 40 %')) + '; ' + nb('Züge in dieser Reihe: ' + reihe.length);
      pruefen();
    }
    neueReihe();
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Drück dreimal «neu ziehen». Gefüllt heisst: kommt mit dem Velo. Wie nah liegen die Ergebnisse beim wahren Anteil?', ok: function(s){ return s.knopf >= 3; } },
      { text: 'Stell \\(n = 10\\) ein und zieh fünfmal neu. Wie weit streuen die Ergebnisse?', ok: function(s){ return s.wahl === 'alle' && s.n === 10 && s.knopf >= 5; } },
      { text: 'Jetzt \\(n = 80\\) und wieder fünfmal neu ziehen. Was ist anders?', ok: function(s){ return s.wahl === 'alle' && s.n === 80 && s.knopf >= 5; } },
      { text: 'Befrage nur Klasse 1, und zwar alle 20. Die Klasse hat ihr Zimmer neben dem Veloständer. Was kommt heraus?', ok: function(s){ return s.wahl === 'k1' && s.n === 20; } },
      { text: 'Befrage nur Klasse 12, wieder alle 20. Wie weit liegt das Ergebnis neben dem wahren Anteil?', ok: function(s){ return s.wahl === 'k12' && s.n === 20; } },
      { text: 'Befrage zufällig aus der ganzen Schule und mach \\(n\\) so gross wie möglich. Kann das Ergebnis jetzt noch schwanken?', ok: function(s){ return s.wahl === 'alle' && s.n === 240; } },
      { text: 'Zufällig aus der ganzen Schule, \\(n = 10\\): Zieh neu, bis ein Ergebnis bei höchstens \\(20\\,\\%\\) oder bei mindestens \\(60\\,\\%\\) liegt.', ok: function(s){ return s.wahl === 'alle' && s.n === 10 && s.weit >= 20 - 1e-9; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function zT(v){ return String(+v); }
    function liste(l){ return l.map(function(v){ return zT(v); }).join('; '); }
    function texListe(l){ return l.map(function(v){ return zT(v); }).join(';\\ '); }
    function tsd(n){ return n >= 10000 ? String(n).replace(/(\d)(?=(\d{3})+$)/g, '$1\\,') : String(n); }      // 12 000 in Formeln
    function tsdT(n){ return n >= 10000 ? String(n).replace(/(\d)(?=(\d{3})+$)/g, '$1\u202f') : String(n); }   // 12 000 im Text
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
       (T.schl): pn|N|n (Anteil und Rücklauf), li|sortierte Werte (Rang), tb|Werte in Zellenreihenfolge (Formeln),
       br|erste Zeile|Anzahl (Bereich); die Szenarien der Typen «begriffe» und «verzerrung» kommen in keiner festen
       Aufgabe vor (sz|… steht nie in der Liste). */
    var SPERRE = [/*SPERRE*/];
    function gesperrt(T, A){ return T.schl && SPERRE.indexOf(T.schl(A)) >= 0; }

    /* ── Szenarien Kapitel 1: je fünf Rollen ── */
    var ERHEBUNGEN = [
      { id: 'baeckerei', text: 'Eine Bäckerei backt an einem Morgen 800 Brötchen. 40 davon werden gewogen; eines wiegt 62 g.',
        gg: 'die 800 Brötchen dieses Morgens', st: 'die 40 gewogenen Brötchen', tr: 'ein einzelnes gewogenes Brötchen', me: 'das Gewicht', au: '62 g' },
      { id: 'wald', text: 'In einem Waldstück stehen 3000 Bäume. Bei 120 davon misst der Förster den Stammumfang; bei einem sind es 94 cm.',
        gg: 'die 3000 Bäume des Waldstücks', st: 'die 120 vermessenen Bäume', tr: 'ein einzelner vermessener Baum', me: 'der Stammumfang', au: '94 cm' },
      { id: 'bibliothek', text: 'Eine Bibliothek besitzt 15\u202f000 Bücher. Von 200 davon wird die Seitenzahl notiert; ein Buch hat 312 Seiten.',
        gg: 'die 15\u202f000 Bücher der Bibliothek', st: 'die 200 erfassten Bücher', tr: 'ein einzelnes erfasstes Buch', me: 'die Seitenzahl', au: '312 Seiten' },
      { id: 'akku', text: 'Eine Fabrik stellt an einem Tag 5000 Akkus her. Bei 60 davon wird die Laufzeit getestet; ein Akku hält 7.5 h.',
        gg: 'die 5000 Akkus der Tagesproduktion', st: 'die 60 getesteten Akkus', tr: 'ein einzelner getesteter Akku', me: 'die Laufzeit', au: '7.5 h' },
      { id: 'verein', text: 'Ein Sportverein hat 450 Mitglieder. 90 davon geben an, wie viele Stunden pro Woche sie trainieren; ein Mitglied nennt 4 Stunden.',
        gg: 'die 450 Mitglieder des Vereins', st: 'die 90 befragten Mitglieder', tr: 'ein einzelnes befragtes Mitglied', me: 'die Trainingszeit pro Woche', au: '4 Stunden' },
      { id: 'obst', text: 'Ein Obsthof erntet 2400 Äpfel. Bei 80 davon wird der Durchmesser gemessen; ein Apfel misst 7.2 cm.',
        gg: 'die 2400 geernteten Äpfel', st: 'die 80 gemessenen Äpfel', tr: 'ein einzelner gemessener Apfel', me: 'der Durchmesser', au: '7.2 cm' },
      { id: 'bus', text: 'Eine Buslinie fährt in einem Monat 1800 Fahrten. Bei 150 davon wird die Verspätung ausgewertet; eine Fahrt kam 3 min zu spät.',
        gg: 'die 1800 Fahrten des Monats', st: 'die 150 ausgewerteten Fahrten', tr: 'eine einzelne ausgewertete Fahrt', me: 'die Verspätung', au: '3 min' },
      { id: 'spital', text: 'Ein Spital hat 620 Angestellte. 124 davon geben die Länge ihres Arbeitswegs an; eine Person nennt 12 km.',
        gg: 'die 620 Angestellten des Spitals', st: 'die 124 befragten Angestellten', tr: 'eine einzelne befragte Person', me: 'die Länge des Arbeitswegs', au: '12 km' },
      { id: 'webshop', text: 'Ein Webshop erhält in einem Monat 9000 Bestellungen. Von 300 davon wird der Bestellwert ausgewertet; eine Bestellung kostet 84 Franken.',
        gg: 'die 9000 Bestellungen des Monats', st: 'die 300 ausgewerteten Bestellungen', tr: 'eine einzelne ausgewertete Bestellung', me: 'der Bestellwert', au: '84 Franken' },
      { id: 'kino', text: 'Ein Kino zählt in einem Monat 6400 Besucherinnen und Besucher. 160 davon werden nach ihrem Alter gefragt; eine Person ist 34 Jahre alt.',
        gg: 'die 6400 Besucherinnen und Besucher des Monats', st: 'die 160 befragten Personen', tr: 'eine einzelne befragte Person', me: 'das Alter', au: '34 Jahre' }
    ];
    var ROLLEN = { gg: 'Grundgesamtheit', st: 'Stichprobe', tr: 'Merkmalsträger', me: 'Merkmal', au: 'Ausprägung' };
    var ROLLE_HILFE = {
      'Grundgesamtheit': 'Die Grundgesamtheit umfasst alle, über die etwas ausgesagt werden soll.',
      'Stichprobe': 'Die Stichprobe ist der Teil, an dem wirklich gemessen wird.',
      'Merkmalsträger': 'Ein Merkmalsträger ist ein einzelnes Objekt, an dem gemessen wird.',
      'Merkmal': 'Ein Merkmal ist die Eigenschaft, die gemessen oder erfragt wird.',
      'Ausprägung': 'Eine Ausprägung ist ein einzelner Wert, den das Merkmal annimmt.' };

    /* ── Szenarien Kapitel 4: je eine klare Schwäche ── */
    var ARTEN = ['Auswahl der Befragten', 'Formulierung der Frage', 'Antwortverhalten', 'Messung'];
    var ART_HILFE = {
      'Auswahl der Befragten': 'Bei der Auswahl fragst du: Hatte jede Person der Grundgesamtheit dieselbe Chance, befragt zu werden? Lies nach, wer hier befragt oder gemessen wird.',
      'Formulierung der Frage': 'Bei der Formulierung fragst du: Drängt die Frage zu einer Antwort, oder ist sie unklar? Lies nach, ob das hier zutrifft.',
      'Antwortverhalten': 'Beim Antwortverhalten fragst du: Gibt es einen Grund, nicht ehrlich zu antworten, etwa weil jemand zuhört? Lies nach, ob das hier zutrifft.',
      'Messung': 'Bei der Messung fragst du: Wird bei allen gleich und genau genug gemessen? Lies nach, ob hier überhaupt gemessen wird und wie.' };
    var SCHWAECHEN = [
      { id: 'kino-ausgang', a: 0, text: 'Eine Stadt will wissen, wie oft ihre Jugendlichen ins Kino gehen. Befragt werden 50 Jugendliche, die gerade aus dem Kino kommen. Die Frage lautet: «Wie oft warst du in den letzten drei Monaten im Kino?»' },
      { id: 'nur-online', a: 0, text: 'Ein Amt will wissen, wie viele Stunden pro Tag die Bevölkerung das Internet nutzt. Die Umfrage mit der Frage «Wie viele Stunden pro Tag nutzen Sie das Internet?» lässt sich nur online ausfüllen.' },
      { id: 'fruehaufsteher', a: 0, text: 'Eine Schule will wissen, wie lange ihre Lernenden schlafen. Befragt werden anonym die 30 Lernenden, die am Morgen als Erste im Schulhaus sind: «Wie viele Stunden hast du letzte Nacht geschlafen?»' },
      { id: 'radio', a: 0, text: 'Ein Radiosender will wissen, wie beliebt sein Programm in der Region ist. Er bittet in der Sendung darum, auf seiner Website anonym eine Note von 1 bis 6 abzugeben.' },
      { id: 'service', a: 1, text: 'Ein Geschäft schreibt 200 zufällig ausgewählte Kundinnen und Kunden an. Sie antworten anonym auf die Frage: «Sie sind doch sicher auch zufrieden mit unserem ausgezeichneten Service?»' },
      { id: 'stadion', a: 1, text: '400 zufällig ausgewählte Stimmberechtigte werden anonym gefragt: «Sind Sie gegen die unnötige Verschwendung von Steuergeld für das neue Stadion?»' },
      { id: 'unklar', a: 1, text: '80 zufällig ausgewählte Lernende beantworten anonym die Frage: «Hast du in letzter Zeit ziemlich viel gelernt?» Was «in letzter Zeit» und «ziemlich viel» heisst, steht nirgends.' },
      { id: 'handzeichen', a: 2, text: 'Ein Lehrer will wissen, wie viele seiner Klasse die Hausaufgaben nicht gemacht haben. Er fragt alle zusammen: «Wer hat die Hausaufgaben nicht gemacht?» Geantwortet wird mit Handzeichen.' },
      { id: 'haustuer', a: 2, text: 'Zufällig ausgewählte Personen werden an der Haustür befragt, während die Familie daneben steht: «Wie viele Gläser Alkohol trinken Sie pro Woche?»' },
      { id: 'mit-namen', a: 2, text: 'Zufällig ausgewählte Lernende füllen einen Fragebogen aus, auf dem zuoberst ihr Name steht. Die Frage: «Wie oft hast du in diesem Semester bei einem Test abgeschrieben?»' },
      { id: 'schuhe', a: 3, text: 'In einer Klasse wird bei allen die Körpergrösse bestimmt. Die einen behalten die Schuhe an, die anderen ziehen sie aus.' },
      { id: 'temperatur', a: 3, text: 'Im Schulzimmer wird jeden Mittag die Temperatur notiert: einmal am Fenster in der Sonne, einmal in der schattigen Ecke, je nachdem, wer gerade abliest.' },
      { id: 'kuechenwaage', a: 3, text: 'Von 40 zufällig ausgewählten Briefen wird das Gewicht bestimmt. Die Waage zeigt nur auf 100 g genau an; die Briefe wiegen zwischen 20 g und 90 g.' },
      { id: 'puls', a: 3, text: 'In einem Kurs wird bei allen Teilnehmenden der Ruhepuls erhoben. Einige zählen 15 Sekunden lang und rechnen hoch, andere schätzen ihn bloss.' }
    ];

    /* Urliste für die Rang-Übungen: 6 bis 8 Werte, ganze Zahlen oder Zehntel, meist mit einem doppelten Wert. */
    function urliste(){
      var n = zufallG(6, 8), dez = Math.random() < 0.35, basis = dez ? zufallG(8, 60) : 0, l = [];
      while (l.length < n){
        var v = dez ? Math.round((basis + zufallG(0, 39) / 10) * 10) / 10 : zufallG(1, 24);
        if (l.indexOf(v) < 0) l.push(v);
      }
      if (Math.random() < 0.65){ var i = zufallG(0, n - 1), j; do { j = zufallG(0, n - 1); } while (j === i); l[j] = l[i]; }
      if (Math.random() < 0.15){ var a = zufallG(0, n - 1), b = (a + 1 + zufallG(0, n - 2)) % n, c = l[a]; l[b] = c; }   // gelegentlich dreifach
      return l;
    }
    function einzeln(l){ return l.filter(function(v){ return l.indexOf(v) === l.lastIndexOf(v); }); }
    function verschieden(l){ return aufst(l).filter(function(v, i, a){ return i === 0 || v !== a[i - 1]; }); }
    function liSchl(A){ return 'li|' + aufst(A.l).join(' '); }

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      'anteil': { felder: ['x'], muster: function(A){ return A.art ? '\\(n =\\) {x}' : 'Anteil: {x} %'; },
        schl: function(A){ return 'pn|' + A.N + '|' + A.n; },
        neu: function(){
          // je Zusammenhang: [Wer, Verb, kleinstes N, grösstes N, grösster Anteil in %] — Warenprüfung nur mit kleinen Anteilen
          var K = zufall([['Lernenden einer Schule', 'befragt', 120, 1600, 40], ['Mitgliedern eines Vereins', 'befragt', 40, 1200, 60],
                          ['Schrauben einer Lieferung', 'nachgemessen', 400, 4000, 10], ['Angestellten einer Firma', 'befragt', 40, 4000, 75],
                          ['Joghurtbechern einer Tagesproduktion', 'geprüft', 800, 4000, 10], ['Haushalten einer Gemeinde', 'befragt', 200, 4000, 40]]);
          var N, p, n;
          do { N = zufall([40, 80, 120, 160, 200, 240, 320, 400, 480, 560, 600, 720, 800, 960, 1200, 1600, 2000, 2400, 3200, 4000]);
               p = zufall([2, 2.5, 4, 5, 7.5, 8, 10, 12.5, 15, 20, 25, 30, 37.5, 40, 60, 75]); n = N * p / 100; }
          while (n !== Math.round(n) || n < 5 || N < K[2] || N > K[3] || p > K[4]);
          var art = Math.random() < 0.5 ? 0 : 1;
          return { art: art, N: N, n: n, p: p, x: art ? n : p,
            text: art ? 'Von ' + N + ' ' + K[0] + ' sollen \\(' + p + '\\,\\%\\) ' + K[1] + ' werden. Wie gross ist der Stichprobenumfang \\(n\\)?'
                      : 'Von ' + N + ' ' + K[0] + ' werden ' + n + ' ' + K[1] + '. Wie viel Prozent der Grundgesamtheit umfasst die Stichprobe?' }; },
        kandidaten: function(A){
          return sichten(A.art ? [[A.N / A.p, 'geteilt'], [A.N * A.p, 'Hundertstel'], [A.N - A.n, 'nicht in der Stichprobe']]
                               : [[A.N / A.n, 'vertauscht'], [A.n / A.N, 'Dezimalzahl'], [100 - A.p, 'nicht in der Stichprobe']], A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var d = diagnose(this.kandidaten(A), e.x);
          if (d === 'geteilt') return 'Du hast durch die Prozentzahl geteilt. \\(' + A.p + '\\,\\%\\) heisst \\(' + A.p + '\\) Hundertstel der Grundgesamtheit.';
          if (d === 'Hundertstel') return 'Prozent heisst Hundertstel. Was fehlt deiner Rechnung noch?';
          if (d === 'vertauscht') return 'Zähler und Nenner sind vertauscht: Der Anteil ist Stichprobe durch Grundgesamtheit.';
          if (d === 'Dezimalzahl') return 'Das ist der Anteil als Dezimalzahl. Gefragt ist er in Prozent.';
          if (d === 'nicht in der Stichprobe') return 'Das ist der Teil, der nicht in der Stichprobe ist. Gefragt ist die Stichprobe selbst.';
          return A.art ? 'Rechne \\(' + A.p + '\\,\\%\\) von \\(' + A.N + '\\): zuerst \\(1\\,\\%\\), dann mal \\(' + A.p + '\\).'
                       : 'Teile den Stichprobenumfang durch den Umfang der Grundgesamtheit und schreib das Ergebnis in Prozent.'; },
        loesung: function(A){ return A.art ? 'n = \\tfrac{' + A.p + '}{100} \\cdot ' + A.N + ' = ' + A.n : '\\tfrac{' + A.n + '}{' + A.N + '} = ' + zT(A.p / 100) + ' = ' + A.p + '\\,\\%'; } },

      'begriffe': { felder: ['b'], muster: '{b:Grundgesamtheit|Stichprobe|Merkmalsträger|Merkmal|Ausprägung}',
        schl: function(A){ return 'sz|' + A.id + '|' + A.rolle; },
        neu: function(){
          var S = zufall(ERHEBUNGEN), r = zufall(['gg', 'st', 'tr', 'me', 'au']);
          return { id: S.id, rolle: r, b: ROLLEN[r], was: S[r], text: S.text + ' Was ist hier «' + S[r] + '»?' }; },
        fehler: function(A){ return Object.keys(ROLLEN).filter(function(r){ return ROLLEN[r] !== A.b; }).map(function(r){ return [{ b: ROLLEN[r] }, ROLLE_HILFE[ROLLEN[r]].slice(0, 22)]; }); },
        pruefen: function(A, e){
          if (e.b === A.b) return null;
          return ROLLE_HILFE[e.b] + ' Passt das auf «' + A.was + '»?'; },
        loesung: function(A){ return '\\text{' + A.b + '}'; } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      'rang': { felder: ['r'], muster: 'Rang {r}', schl: liSchl,
        neu: function(){
          // Nur Werte, deren Platz in der Urliste nicht schon ihr Rang ist: Sonst bekäme ✓, wer gar nicht ordnet.
          var l, e;
          do { l = urliste(); e = einzeln(l).filter(function(v){ return l.indexOf(v) !== l.filter(function(q){ return q < v; }).length; }); } while (!e.length);
          var v = zufall(e), r = l.filter(function(q){ return q < v; }).length + 1;
          return { l: l, v: v, r: r, text: 'Urliste: ' + liste(l) + '. Welchen Rang hat der Wert ' + zT(v) + '?' }; },
        kandidaten: function(A){
          var n = A.l.length;
          return sichten([[A.l.indexOf(A.v) + 1, 'Platz in der Urliste'], [n + 1 - A.r, 'vom grössten'],
                          [verschieden(A.l).indexOf(A.v) + 1, 'eigenen Rang']], A.r); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ r: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.r, A.r)) return null;
          var d = diagnose(this.kandidaten(A), e.r);
          if (d === 'Platz in der Urliste') return 'Das ist der Platz in der Urliste. Der Rang zählt in der Rangliste: Ordne zuerst der Grösse nach.';
          if (d === 'vom grössten') return 'Du hast vom grössten Wert her gezählt. Rang 1 hat der kleinste Wert.';
          if (d === 'eigenen Rang') return 'Gleiche Werte belegen je einen eigenen Rang. Zähl jeden Wert einzeln.';
          return 'Ordne die Werte der Grösse nach und zähl, an welcher Stelle ' + zT(A.v) + ' steht.'; },
        loesung: function(A){ return '\\text{Rangliste: } ' + texListe(aufst(A.l)) + '\\ \\Rightarrow\\ \\text{Rang } ' + A.r; } },

      'rang-wert': { felder: ['w'], muster: 'Wert {w}', schl: liSchl,
        neu: function(){
          // Neu würfeln, solange an Stelle k der Urliste schon der Wert mit Rang k steht (Ablesen ohne Ordnen gäbe ✓).
          var l, k;
          do { l = urliste(); k = zufallG(1, l.length);
               if (Math.random() < 0.2) k = l.length;                 // Sonderfall: der höchste Rang
          } while (l[k - 1] === aufst(l)[k - 1]);
          return { l: l, k: k, w: aufst(l)[k - 1], text: 'Urliste: ' + liste(l) + '. Welcher Wert hat Rang ' + k + '?' }; },
        kandidaten: function(A){
          var s = aufst(A.l), n = s.length;
          return sichten([[A.l[A.k - 1], 'Stelle der Urliste'], [s[n - A.k], 'vom grössten'], [verschieden(A.l)[A.k - 1], 'eigenen Rang'],
                          [A.k, 'Platznummer']], A.w); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ w: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.w, A.w)) return null;
          var d = diagnose(this.kandidaten(A), e.w);
          if (d === 'Stelle der Urliste') return 'Das ist der Wert an dieser Stelle der Urliste. Der Rang zählt in der Rangliste: Ordne zuerst.';
          if (d === 'vom grössten') return 'Du hast vom grössten Wert her gezählt. Rang 1 hat der kleinste Wert.';
          if (d === 'eigenen Rang') return 'Gleiche Werte belegen je einen eigenen Rang. Zähl jeden Wert einzeln.';
          if (d === 'Platznummer') return 'Der Rang ist nur die Platznummer. Gefragt ist der Wert, der an diesem Platz steht.';
          return 'Ordne die Werte der Grösse nach und lies ab, welcher an Stelle ' + A.k + ' steht.'; },
        loesung: function(A){ return '\\text{Rangliste: } ' + texListe(aufst(A.l)) + '\\ \\Rightarrow\\ ' + zT(A.w); } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      'formel-wert': { felder: ['w'], muster: 'Die Formel liefert {w}',
        schl: function(A){ return 'tb|' + A.l.join(' '); },
        neu: function(){
          /* Neu würfeln, solange ein Hauptfehler dieselbe Zahl gäbe wie die richtige Rechnung: bei verkürztem Bereich
             muss die ganze Spalte etwas anderes liefern (MIN, KKLEINSTE), und bei KKLEINSTE darf in der k-ten Zelle
             nicht schon der Wert mit Rang k stehen. */
          var n, halb, l, v, letzte, e, im, s, art, k, w, ganz, blind;
          do {
            n = zufallG(5, 7); halb = Math.random() < 0.3; l = [];
            while (l.length < n){ v = halb ? zufallG(2, 24) / 2 : zufallG(0, 14); if (l.indexOf(v) < 0) l.push(v); }
            if (Math.random() < 0.6){ var i = zufallG(0, n - 1), j; do { j = zufallG(0, n - 1); } while (j === i); l[j] = l[i]; }
            letzte = n + 1; e = letzte;
            if (Math.random() < 0.3) e = letzte - zufallG(1, 2);        // Sonderfall: Der Bereich endet vor der letzten Zahl
            im = l.slice(0, e - 1); s = aufst(im); ganz = aufst(l); art = zufall(['ANZAHL', 'MIN', 'KK', 'KK']); k = zufallG(1, im.length);
            if (art === 'KK' && Math.random() < 0.2) k = im.length;    // Sonderfall: der grösste Wert
            w = art === 'ANZAHL' ? im.length : art === 'MIN' ? s[0] : s[k - 1];
            blind = (e < letzte && ((art === 'MIN' && ganz[0] === w) || (art === 'KK' && ganz[k - 1] === w))) || (art === 'KK' && im[k - 1] === w);
          } while (blind);
          var f = art === 'KK' ? '=KKLEINSTE(B2:B' + e + '; ' + k + ')' : '=' + art + '(B2:B' + e + ')';
          return { l: l, e: e, art: art, k: k, w: w, formel: f,
            text: 'In den Zellen B2 bis B' + letzte + ' stehen der Reihe nach: ' + liste(l) + '. Was liefert <code>' + f + '</code>?' }; },
        kandidaten: function(A){
          var im = A.l.slice(0, A.e - 1), s = aufst(im), ganz = aufst(A.l), kurz = A.e < A.l.length + 1, k = [];
          if (A.art === 'ANZAHL') k = [[kurz ? A.l.length : undefined, 'Bis zu welcher Zeile'], [A.e, 'Nummer der letzten Zeile'], [verschieden(im).length, 'jede Zelle zählt']];
          else if (A.art === 'MIN') k = [[kurz ? ganz[0] : undefined, 'Bis zu welcher Zeile'], [s[s.length - 1], 'nicht den grössten']];
          else k = [[im[A.k - 1], 'Zelle des Bereichs'], [s[s.length - A.k], 'vom grössten'], [verschieden(im)[A.k - 1], 'eigenen Rang'],
                    [kurz ? ganz[A.k - 1] : undefined, 'Bis zu welcher Zeile']];
          return sichten(k, A.w); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ w: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.w, A.w)) return null;
          var d = diagnose(this.kandidaten(A), e.w);
          if (d === 'Bis zu welcher Zeile') return 'Schau den Bereich in der Formel genau an: Bis zu welcher Zeile reicht er?';
          if (d === 'Nummer der letzten Zeile') return 'Das ist die Nummer der letzten Zeile des Bereichs. Er beginnt aber erst in Zeile 2: Zähl die Zellen.';
          if (d === 'jede Zelle zählt') return 'Gleiche Zahlen stehen in verschiedenen Zellen, und jede Zelle zählt.';
          if (d === 'nicht den grössten') return 'MIN liefert den kleinsten Wert des Bereichs, nicht den grössten.';
          if (d === 'Zelle des Bereichs') return 'Das ist die Zahl in der ' + A.k + '. Zelle des Bereichs. KKLEINSTE ordnet zuerst der Grösse nach.';
          if (d === 'vom grössten') return 'Du hast vom grössten Wert her gezählt. Mit \\(k = 1\\) liefert KKLEINSTE den kleinsten Wert.';
          if (d === 'eigenen Rang') return 'Gleiche Werte belegen je einen eigenen Rang. Zähl jeden Wert einzeln.';
          return A.art === 'ANZAHL' ? 'ANZAHL zählt die Zellen mit Zahlen im Bereich. Zähl sie von B2 bis B' + A.e + '.'
               : A.art === 'MIN' ? 'MIN liefert den kleinsten Wert im Bereich B2 bis B' + A.e + '.'
               : 'Ordne die Werte im Bereich der Grösse nach und lies den Wert an Stelle ' + A.k + ' ab.'; },
        loesung: function(A){
          var im = A.l.slice(0, A.e - 1);
          return A.art === 'ANZAHL' ? '\\text{B2 bis B' + A.e + ': } ' + im.length + ' \\text{ Zellen mit Zahlen}'
               : '\\text{geordnet: } ' + texListe(aufst(im)) + '\\ \\Rightarrow\\ ' + zT(A.w); } },

      'bereich': { felder: ['x'], muster: function(A){ return A.art ? 'ANZAHL liefert {x}' : 'Der Bereich reicht bis Zeile {x}'; },
        schl: function(A){ return 'br|' + A.z0 + '|' + A.n; },
        neu: function(){
          var S = zufall(['B', 'C', 'D', 'E']), z0 = zufall([2, 2, 3, 4, 5]), n = zufallG(8, 60), e = z0 + n - 1, art = Math.random() < 0.5 ? 0 : 1;
          return { art: art, S: S, z0: z0, n: n, e: e, x: art ? n : e,
            text: art ? 'In jeder Zelle des Bereichs ' + S + z0 + ':' + S + e + ' steht eine Zahl. Was liefert <code>=ANZAHL(' + S + z0 + ':' + S + e + ')</code>?'
                      : 'Die Messwerte von ' + n + ' Personen stehen untereinander in Spalte ' + S + ', der erste in Zeile ' + z0 + '. Bis zu welcher Zeile muss der Bereich reichen, damit er genau alle Werte abdeckt?' }; },
        kandidaten: function(A){
          return sichten(A.art ? [[A.e, 'Nummer der letzten Zeile'], [A.e - A.z0, 'kleinen Beispiel']]
                               : [[A.n, 'nicht in Zeile 1'], [A.z0 + A.n, 'kleinen Beispiel']], A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var d = diagnose(this.kandidaten(A), e.x);
          if (d === 'Nummer der letzten Zeile') return 'Das ist die Nummer der letzten Zeile. Der Bereich beginnt aber erst in Zeile ' + A.z0 + '.';
          if (d === 'nicht in Zeile 1') return 'Der erste Wert steht nicht in Zeile 1, sondern in Zeile ' + A.z0 + '.';
          if (d === 'kleinen Beispiel') return 'Knapp daneben. Zähl an einem kleinen Beispiel nach: Wie viele Zeilen sind es von Zeile 2 bis Zeile 4?';
          return A.art ? 'Zähl die Zeilen von ' + A.z0 + ' bis ' + A.e + ', beide mitgezählt.'
                       : 'Der erste Wert steht in Zeile ' + A.z0 + ', der zweite in Zeile ' + (A.z0 + 1) + '. In welcher Zeile steht der ' + A.n + '.?'; },
        loesung: function(A){ return A.art ? A.e + ' - ' + A.z0 + ' + 1 = ' + A.n : A.z0 + ' + ' + A.n + ' - 1 = ' + A.e + '\\text{, also } \\text{' + A.S + A.z0 + ':' + A.S + A.e + '}'; } },

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      'ruecklauf': { felder: ['x'], muster: function(A){ return A.art ? '{x} Personen' : 'Rücklaufquote: {x} %'; },
        schl: function(A){ return 'pn|' + A.N + '|' + A.r; },
        neu: function(){
          var N, q, r;
          do { N = zufall([40, 80, 120, 160, 200, 240, 400, 480, 640, 800, 1200]); q = zufall([12.5, 15, 20, 25, 30, 35, 37.5, 40, 45, 60, 65, 70, 75, 80]); r = N * q / 100; }
          while (r !== Math.round(r));
          var art = Math.random() < 0.5 ? 0 : 1;
          return { art: art, N: N, r: r, q: q, x: art ? N - r : q,
            text: art ? 'Ein Fragebogen geht an ' + N + ' Personen. Die Rücklaufquote beträgt \\(' + q + '\\,\\%\\). Wie viele Personen haben nicht geantwortet?'
                      : 'Ein Fragebogen geht an ' + N + ' Personen. ' + r + ' schicken ihn ausgefüllt zurück. Wie gross ist die Rücklaufquote?' }; },
        kandidaten: function(A){
          return sichten(A.art ? [[A.r, 'geantwortet haben'], [100 - A.q, 'Anteil in Prozent']]
                               : [[100 - A.q, 'nicht geantwortet'], [A.r / A.N, 'Dezimalzahl'], [A.N / A.r, 'vertauscht']], A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var d = diagnose(this.kandidaten(A), e.x);
          if (d === 'geantwortet haben') return 'Das sind die Personen, die geantwortet haben. Gefragt sind die anderen.';
          if (d === 'Anteil in Prozent') return 'Das ist der Anteil in Prozent. Gefragt ist die Anzahl Personen.';
          if (d === 'nicht geantwortet') return 'Das ist der Anteil derer, die nicht geantwortet haben. Die Rücklaufquote zählt die Antworten.';
          if (d === 'Dezimalzahl') return 'Das ist der Anteil als Dezimalzahl. Gefragt ist er in Prozent.';
          if (d === 'vertauscht') return 'Zähler und Nenner sind vertauscht: Rücklaufquote ist Antworten durch verschickte Fragebogen.';
          return A.art ? 'Rechne zuerst, wie viele geantwortet haben: \\(' + A.q + '\\,\\%\\) von \\(' + A.N + '\\). Der Rest hat nicht geantwortet.'
                       : 'Teile die Anzahl Antworten durch die Anzahl verschickter Fragebogen und schreib das Ergebnis in Prozent.'; },
        loesung: function(A){ return A.art ? '\\tfrac{' + A.q + '}{100} \\cdot ' + A.N + ' = ' + A.r + ',\\ ' + A.N + ' - ' + A.r + ' = ' + (A.N - A.r)
                                           : '\\tfrac{' + A.r + '}{' + A.N + '} = ' + zT(A.q / 100) + ' = ' + A.q + '\\,\\%'; } },

      'verzerrung': { felder: ['a'], muster: 'Grösste Schwäche: {a:Auswahl der Befragten|Formulierung der Frage|Antwortverhalten|Messung}',
        schl: function(A){ return 'sz|' + A.id; },
        neu: function(){ var S = zufall(SCHWAECHEN); return { id: S.id, a: ARTEN[S.a], text: S.text + ' Wo liegt die grösste Schwäche dieser Erhebung?' }; },
        fehler: function(A){ return ARTEN.filter(function(a){ return a !== A.a; }).map(function(a){ return [{ a: a }, ART_HILFE[a].slice(0, 20)]; }); },
        pruefen: function(A, e){ return e.a === A.a ? null : ART_HILFE[e.a]; },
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
