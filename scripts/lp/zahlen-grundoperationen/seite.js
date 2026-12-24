<script>
/* Leitprogramm Zahlen und Grundoperationen — Simulationen an der Zahlengeraden (Kapitel 1–4), Rechenweg
   (Kapitel 5, nach dem Umformer des Leitprogramms Lineare Gleichungen), Aufgabenleiste, Übungen mit Rückmeldung,
   kleine Zahlengeraden in den Aufgaben. Grundgerüst (Zahlen lesen, Aufgabenleiste, Übungsrahmen) wie in
   scripts/lp/lineare-gleichungen/seite.js. Notation wie auf der Themenseite 1.2: ℕ mit der Null, Intervalle
   [a; b], ]a; b[, Mengen mit Strichpunkt, leere Menge { }, Dezimalpunkt.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = erste Zahl (a, Zähler p, linke Grenze) ·
   orange = zweite Zahl (b, Nenner q, rechte Grenze), der Schritt · grün = Ergebnis (der Ort der Zahl, die Menge,
   der Abstand) · rot = Fehler · Tinte = neutral. */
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
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  function gl(a, b){ return Math.abs(a - b) < 1e-9; }
  function ggT(a, b){ a = Math.abs(a); b = Math.abs(b); while (b){ var t = a % b; a = b; b = t; } return a; }
  function tz(n){ return n < 0 ? '-' + Math.abs(n) : String(n); }
  function kl(n){ return n < 0 ? '(' + tz(n) + ')' : String(n); }            // negative Zahl in Klammern (LaTeX)
  function bt(n, d){ return (n < 0 ? '-' : '') + '\\tfrac{' + Math.abs(n) + '}{' + d + '}'; }   // Bruch in LaTeX
  function btk(n, d){ var g = ggT(n, d) || 1; n /= g; d /= g; return d === 1 ? tz(n) : bt(n, d); }   // gekürzt

  /* ---------- Zahlen lesen: -3, 0.5, 1/2, -2/3; Dezimalkomma wird verstanden (und angemerkt) ---------- */
  function zahl(s){
    var komma = /\d,\d/.test(s);
    s = String(s).trim().replace(/\u2212/g, '-').replace(/(\d),(\d)/g, '$1.$2').replace(/\s+/g, '').replace(/^\+/, '');
    if (!s) return { wert: NaN, leer: true };
    var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(-?\d+(?:\.\d+)?)$/);
    if (m) return { wert: parseFloat(m[1]) / parseFloat(m[2]), komma: komma, zaehler: parseFloat(m[1]), nenner: parseFloat(m[2]) };
    return { wert: /^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN, komma: komma };
  }

  /* ---------- Zahlengerade ----------
     Gerade(svg, { w, y, x0, x1, schritt, marken, klein }) zeichnet die Gerade mit Pfeil in positiver Richtung,
     Teilstrichen und Zahlen; zurück kommen X(x) und eine Ebene für alles, was sich ändert. */
  function Gerade(svg, o){
    var L = o.links == null ? 14 : o.links, R = o.rechts == null ? o.w - 18 : o.rechts, y = o.y;
    function X(x){ return L + (x - o.x0) / (o.x1 - o.x0) * (R - L); }
    var g = el(svg, 'g', {}), i;
    el(g, 'line', { x1: L - 6, y1: y, x2: R + 9, y2: y, 'class': 'achse' });
    el(g, 'polygon', { points: (R + 15) + ',' + y + ' ' + (R + 8) + ',' + (y - 3.5) + ' ' + (R + 8) + ',' + (y + 3.5), 'class': 'pfeil' });
    if (o.klein) for (i = Math.round(o.x0 / o.klein); i * o.klein <= o.x1 + 1e-9; i++)
      el(g, 'line', { x1: X(i * o.klein), y1: y - 2.5, x2: X(i * o.klein), y2: y + 2.5, 'class': 'achse' });
    var s = o.schritt || 1;
    for (i = Math.ceil(o.x0 / s - 1e-9); i * s <= o.x1 + 1e-9; i++)
      el(g, 'line', { x1: X(i * s), y1: y - 4.5, x2: X(i * s), y2: y + 4.5, 'class': 'achse' });
    (o.marken || []).forEach(function(t){
      var m = typeof t === 'number' ? [t, z(t)] : t;
      el(g, 'text', { x: X(m[0]), y: y + 17, 'text-anchor': 'middle', 'class': 'skala' }, m[1]); });
    var ebene = el(svg, 'g', {});
    return {
      X: X, y: y, ebene: ebene, g: g,
      leeren: function(){ while (ebene.firstChild) ebene.removeChild(ebene.firstChild); },
      punkt: function(x, cls, text, dy, r){
        el(ebene, 'circle', { cx: X(x), cy: y, r: r || 5, 'class': cls });
        if (text) el(ebene, 'text', { x: X(x), y: y + (dy == null ? -10 : dy), 'text-anchor': 'middle', 'class': 'zg-text ' + cls }, text);
      },
      strich: function(a, b, cls, dy){ return el(ebene, 'line', { x1: X(a), y1: y + (dy || 0), x2: X(b), y2: y + (dy || 0), 'class': cls }); },
      /* Pfeil von a nach b auf der Höhe y + dy; bei a = b ein kleiner Kreis (kein Schritt). */
      pfeil: function(a, b, dy, cls){
        var yy = y + dy, x1 = X(a), x2 = X(b), r = x2 > x1 ? 1 : -1;
        if (Math.abs(x2 - x1) < 0.5){ el(ebene, 'circle', { cx: x1, cy: yy, r: 2.5, 'class': cls + ' fuell' }); return; }
        el(ebene, 'line', { x1: x1, y1: yy, x2: x2 - r * 6, y2: yy, 'class': cls });
        el(ebene, 'polygon', { points: x2 + ',' + yy + ' ' + (x2 - r * 8) + ',' + (yy - 4) + ' ' + (x2 - r * 8) + ',' + (yy + 4), 'class': cls + ' fuell' });
      },
      /* Intervallklammer bei x: form '[' öffnet nach rechts, ']' nach links — dieselbe Klammer wie in der Schreibweise. */
      klammer: function(x, form, cls){
        var px = X(x), r = form === '[' ? 1 : -1, h = 10;
        el(ebene, 'path', { d: 'M' + (px + r * 5) + ' ' + (y - h) + ' H' + px + ' V' + (y + h) + ' H' + (px + r * 5), 'class': cls });
      },
      text: function(x, dy, t, cls, anker){ return el(ebene, 'text', { x: X(x), y: y + dy, 'text-anchor': anker || 'middle', 'class': 'zg-text ' + (cls || '') }, t); }
    };
  }

  /* ---------- Aufgabenleiste (wie in den anderen Leitprogrammen) ----------
     Eine Aufgabe nach der anderen; ✓ sobald der Zustand stimmt. «überspringen» geht immer. */
  function Leiste(fig, aufgaben, sim){
    var box = fig.querySelector('.leiste'); if (!box) return function(){};
    var n = aufgaben.length, i = 0, erledigt = {};
    box.innerHTML = '<span class="ls-nr"></span><span class="ls-text"></span><span class="ls-ok" aria-live="polite"></span><button type="button" class="ls-weiter"></button><button type="button" class="ls-neu" hidden>von vorn</button>';
    var nr = box.querySelector('.ls-nr'), tx = box.querySelector('.ls-text'), ok = box.querySelector('.ls-ok'),
        bt_ = box.querySelector('.ls-weiter'), bv = box.querySelector('.ls-neu');
    function anzahl(){ var k = 0; for (var j = 0; j < n; j++) if (erledigt[j]) k++; return k; }
    function offen(ab){ for (var j = ab; j < n; j++) if (!erledigt[j]) return j; return n; }
    function zeigen(){
      if (i >= n){
        var k = anzahl();
        ok.textContent = ''; box.classList.remove('geloest');
        if (k === n){ nr.textContent = '✓'; tx.innerHTML = 'Alle ' + n + ' Aufgaben gelöst — weiter mit dem Kontrollclip.'; bt_.textContent = 'nochmals'; bv.hidden = true; box.classList.add('fertig'); }
        else { nr.textContent = k + '/' + n; tx.innerHTML = k + ' von ' + n + ' gelöst, ' + (n - k) + ' übersprungen.'; bt_.textContent = 'zu den offenen ▶'; bv.hidden = false; box.classList.remove('fertig'); }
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
      bt_.textContent = erledigt[i] ? 'Nächste ▶' : 'überspringen';
      box.classList.toggle('geloest', !!erledigt[i]);
    }
    // Beim Wechsel alles auf den Startwert, sonst erfüllt der Endzustand der vorigen Aufgabe die
    // nächste schon (HOWTO §15). Auswahl (Rechenart, Grundmenge) setzt sim.aufraeumen zurück.
    function gehe(j){
      i = j;
      fig.querySelectorAll('input[type=range]').forEach(function(inp){ inp.value = inp.defaultValue; });
      fig.querySelectorAll('.sim-schalter input').forEach(function(inp){ inp.checked = inp.defaultChecked; });
      if (sim.aufraeumen) sim.aufraeumen(); zeigen(); if (sim.zeichnen) sim.zeichnen();
    }
    bt_.addEventListener('click', function(){
      if (i >= n){ if (anzahl() === n){ erledigt = {}; gehe(0); } else gehe(offen(0)); }
      else gehe(offen(i + 1));
    });
    bv.addEventListener('click', function(){ erledigt = {}; gehe(0); });
    setTimeout(zeigen, 0);
    return pruefen;
  }

  /* ---------- Kapitel 1: ein Bruch p/q, sein Ort und seine kleinste Menge ----------
     Unterschied zu den Animationen der Themenseite: «Werkstatt-Werte» zeigt fünf feste Zahlen per Klick, der
     «Konverter» die drei Schreibweisen eines Bruchs. Hier baut man die Zahl selbst aus Zähler und Nenner, sieht
     ihren Ort (Lupe: der Abschnitt zwischen zwei ganzen Zahlen in q gleichen Teilen) und die kleinste Menge —
     und löst Aufträge dazu. Regler wie im Konverter: p blau, q orange. Start 3/4 wie im Clip. */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var svg = fig.querySelector('svg');
    var G = Gerade(svg, { w: 360, y: 30, x0: -12.5, x1: 12.5, marken: [-12, -8, -4, 0, 4, 8, 12] });
    var pr = fig.querySelector('input[data-p="p"]'), qr = fig.querySelector('input[data-p="q"]');
    var bewegt = {}, wurzel = false, pruefen = function(){};
    var W2 = Math.SQRT2;
    // verschachtelte Mengen (fest): ℝ ⊃ ℚ ⊃ ℤ ⊃ ℕ
    var M = { R: [8, 158, 344, 116], Q: [70, 168, 276, 100], Z: [132, 178, 208, 84], N: [194, 188, 140, 68] }, rahmen = {};
    ['R', 'Q', 'Z', 'N'].forEach(function(k){
      rahmen[k] = el(svg, 'rect', { x: M[k][0], y: M[k][1], width: M[k][2], height: M[k][3], rx: 8, 'class': 'menge' });
      el(svg, 'text', { x: M[k][0] + 8, y: M[k][1] + 17, 'class': 'menge-name' }, { R: 'ℝ', Q: 'ℚ', Z: 'ℤ', N: 'ℕ' }[k]);
    });
    var ORT = { N: [264, 236], Z: [163, 236], Q: [101, 236], R: [39, 236] };
    var ebene2 = el(svg, 'g', {});
    pr.addEventListener('input', function(){ bewegt.p = true; zeichnen(); });
    qr.addEventListener('input', function(){ bewegt.q = true; zeichnen(); });
    function zust(){
      var p = +pr.value, q = +qr.value, g = ggT(p, q) || 1, v = p / q, ganz = p % q === 0;
      pr.parentNode.querySelector('.sl-val').textContent = z(p); qr.parentNode.querySelector('.sl-val').textContent = z(q);
      return { p: p, q: q, v: v, ganz: ganz, kp: p / g, kq: q / g, menge: ganz ? (v >= 0 ? 'N' : 'Z') : 'Q', bewegt: bewegt, wurzel: wurzel, abstand: Math.abs(v - W2) };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; wurzel = false; } };
    function zeichnen(){
      var s = zust(), n = Math.floor(s.v + 1e-12), LX0 = 46, LX1 = 314, LY = 112, i;
      G.leeren(); while (ebene2.firstChild) ebene2.removeChild(ebene2.firstChild);
      // Lupe: der Abschnitt [n; n + 1] in q gleichen Teilen
      el(G.ebene, 'line', { x1: G.X(n), y1: 35, x2: LX0, y2: LY - 8, 'class': 'lupe' });
      el(G.ebene, 'line', { x1: G.X(n + 1), y1: 35, x2: LX1, y2: LY - 8, 'class': 'lupe' });
      el(G.ebene, 'line', { x1: LX0, y1: LY, x2: LX1, y2: LY, 'class': 'achse' });
      for (i = 0; i <= s.q; i++){
        var lx = LX0 + (LX1 - LX0) * i / s.q, gross = i === 0 || i === s.q;
        el(G.ebene, 'line', { x1: lx, y1: LY - (gross ? 7 : 4), x2: lx, y2: LY + (gross ? 7 : 4), 'class': 'achse' });
      }
      el(G.ebene, 'text', { x: LX0, y: LY + 20, 'text-anchor': 'middle', 'class': 'skala' }, z(n));
      el(G.ebene, 'text', { x: LX1, y: LY + 20, 'text-anchor': 'middle', 'class': 'skala' }, z(n + 1));
      el(G.ebene, 'text', { x: 180, y: LY + 34, 'text-anchor': 'middle', 'class': 'skala' }, 'Lupe: zwischen ' + z(n) + ' und ' + z(n + 1) + ' in ' + s.q + (s.q === 1 ? ' Teil' : ' gleichen Teilen'));
      var fx = LX0 + (LX1 - LX0) * (s.v - n);
      el(G.ebene, 'circle', { cx: fx, cy: LY, r: 5.5, 'class': 'p-erg' });
      G.punkt(s.v, 'p-erg', null, null, 4.5);
      if (s.wurzel){
        G.punkt(W2, 'p-ziel', '√2', -9, 3.5);
        if (n === 1){ var wx = LX0 + (LX1 - LX0) * (W2 - 1); el(G.ebene, 'circle', { cx: wx, cy: LY, r: 4, 'class': 'p-ziel' });
          el(G.ebene, 'text', { x: wx, y: LY - 11, 'text-anchor': 'middle', 'class': 'zg-text p-ziel' }, '√2'); }
        el(ebene2, 'text', { x: ORT.R[0], y: ORT.R[1] + 4, 'text-anchor': 'middle', 'class': 'zg-text p-ziel' }, '√2');
      }
      ['R', 'Q', 'Z', 'N'].forEach(function(k){ rahmen[k].setAttribute('class', 'menge' + (k === s.menge ? ' aktiv' : '')); });
      el(ebene2, 'circle', { cx: ORT[s.menge][0], cy: ORT[s.menge][1], r: 5.5, 'class': 'p-erg' });
      var wert = s.ganz ? z(s.v) : (s.kq !== s.q ? s.kp < 0 ? '−' + (-s.kp) + '/' + s.kq : s.kp + '/' + s.kq : '');
      var dez = gl(s.v * 1000, Math.round(s.v * 1000)) ? z(s.v) : '≈ ' + z(s.v);
      var txt = sp('tx-blau', z(s.p)) + '/' + sp('tx-orange', s.q) + (wert ? ' = ' + wert : '') + (s.ganz ? '' : (dez.charAt(0) === '≈' ? ' ' : ' = ') + dez)
        + '<br><span class="nb">kleinste Menge: ' + sp('tx-gruen', { N: 'ℕ', Z: 'ℤ', Q: 'ℚ' }[s.menge]) + ';</span> <span class="nb">liegt in '
        + { N: 'ℕ, ℤ, ℚ und ℝ', Z: 'ℤ, ℚ und ℝ, nicht in ℕ', Q: 'ℚ und ℝ, nicht in ℕ und ℤ' }[s.menge] + '</span>';
      if (s.wurzel) txt += '<br><span class="nb">Abstand zu √2: ≈ ' + s.abstand.toFixed(4) + ' — nie 0, √2 ist kein Bruch</span>';
      fig.querySelector('[data-rolle="formel"]').innerHTML = txt;
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an \\(p\\) und an \\(q\\). In welchen Mengen liegt die Zahl \\(\\tfrac{p}{q}\\)?', ok: function(s){ return s.bewegt.p && s.bewegt.q; } },
      { text: 'Stell eine Zahl ein, die in \\(\\mathbb{Z}\\) liegt, aber nicht in \\(\\mathbb{N}\\).', ok: function(s){ return s.ganz && s.v < 0; } },
      { text: 'Lass \\(q = 4\\). Stell \\(p\\) so ein, dass die Zahl natürlich ist, aber nicht \\(0\\).', ok: function(s){ return s.q === 4 && s.ganz && s.v > 0; } },
      { text: 'Stell eine Zahl zwischen \\(-1\\) und \\(0\\) ein. Welche ist ihre kleinste Menge?', ok: function(s){ return s.v > -1 && s.v < 0; } },
      { text: 'Stell \\(-1.5\\) ein, aber nicht mit dem Nenner \\(2\\).', ok: function(s){ return s.q !== 2 && 2 * s.p === -3 * s.q; } },
      { text: 'Grün umrandet: \\(\\sqrt{2} \\approx 1.4142\\). Komm ihr mit \\(\\tfrac{p}{q}\\) so nah wie möglich: Abstand unter \\(0.015\\).', setup: function(){ wurzel = true; }, ok: function(s){ return s.wurzel && s.abstand < 0.015; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: ein Ort, drei Schreibweisen ----------
     Unterschied zum «Konverter» der Themenseite: Dort stehen die drei Schreibweisen als Formelzeile. Hier liegen
     Bruch, Dezimalzahl und Prozent als drei Skalen übereinander — ein Ort, drei Namen —, und die Aufträge gehen
     rückwärts (von der Dezimalzahl oder dem Prozentwert zum Bruch). Regler wie dort: p blau, q orange.
     Fenster 0 bis 2: Der Zähler reicht bis 2q, damit die Zahl im Bild bleibt. Start 3/8 wie im Clip. */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var svg = fig.querySelector('svg'), X0 = 22, X1 = 330;
    function X(v){ return X0 + (X1 - X0) * v / 2; }
    var YB = 52, YD = 112, YP = 172, i;
    [[YB, 'Bruch'], [YD, 'Dezimalzahl'], [YP, 'Prozent']].forEach(function(r){
      el(svg, 'line', { x1: X0, y1: r[0], x2: X1 + 6, y2: r[0], 'class': 'achse' });
    });
    for (i = 0; i <= 20; i++){
      var g5 = i % 5 === 0;
      el(svg, 'line', { x1: X(i / 10), y1: YD - (g5 ? 5 : 3), x2: X(i / 10), y2: YD + (g5 ? 5 : 3), 'class': 'achse' });
      el(svg, 'line', { x1: X(i / 10), y1: YP - (g5 ? 5 : 3), x2: X(i / 10), y2: YP + (g5 ? 5 : 3), 'class': 'achse' });
      if (g5){ el(svg, 'text', { x: X(i / 10), y: YD + 17, 'text-anchor': 'middle', 'class': 'skala' }, z(i / 10));
        el(svg, 'text', { x: X(i / 10), y: YP + 17, 'text-anchor': 'middle', 'class': 'skala' }, (i * 10) + ' %'); }
    }
    var ebene = el(svg, 'g', {});
    // Die Namen der Skalen liegen über der gestrichelten Linie (mit Hof in der Kartenfarbe), sonst streicht sie sie durch.
    [[YB, 'Bruch'], [YD, 'Dezimalzahl'], [YP, 'Prozent']].forEach(function(r){ el(svg, 'text', { x: X0 - 8, y: r[0] - 24, 'class': 'reihe-name' }, r[1]); });
    var pr = fig.querySelector('input[data-p="p"]'), qr = fig.querySelector('input[data-p="q"]');
    var bewegt = {}, pruefen = function(){};
    // Korrektur vor dem Zeichnen: Der Zähler bleibt im Fenster (p ≤ 2q).
    function grenze(){ var q = +qr.value; pr.max = 2 * q; if (+pr.value > 2 * q) pr.value = 2 * q; }
    pr.addEventListener('input', function(){ bewegt.p = true; zeichnen(); });
    qr.addEventListener('input', function(){ bewegt.q = true; grenze(); zeichnen(); });
    /* Dezimalentwicklung von n/d (n ≥ 0): Ziffern vor und in der Periode, aus der schriftlichen Division. */
    function entw(n, d){
      var ganz = Math.floor(n / d), r = n % d, zif = '', gesehen = {}, pos = 0;
      while (r !== 0 && gesehen[r] == null){ gesehen[r] = pos++; r *= 10; zif += Math.floor(r / d); r %= d; }
      if (r === 0) return { ganz: ganz, vor: zif, per: '' };
      return { ganz: ganz, vor: zif.slice(0, gesehen[r]), per: zif.slice(gesehen[r]) };
    }
    function entwHtml(e){ return e.ganz + (e.vor || e.per ? '.' + e.vor + (e.per ? '<span class="periode">' + e.per + '</span>' : '') : ''); }
    function entwKurz(e, n, d){ return e.per ? '≈ ' + (n / d).toFixed(3) : entwHtml(e); }
    function faktoren(n){ var f = [], t = 2; while (n > 1){ while (n % t === 0){ f.push(t); n /= t; } t++; } return f; }
    function zust(){
      var p = +pr.value, q = +qr.value, g = ggT(p, q) || 1, e = entw(p, q);
      pr.parentNode.querySelector('.sl-val').textContent = z(p); qr.parentNode.querySelector('.sl-val').textContent = z(q);
      return { p: p, q: q, kp: p / g, kq: q / g, v: p / q, e: e, per: e.per, ganz: p % q === 0, bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; pr.max = 2 * +qr.defaultValue; pr.value = pr.defaultValue; qr.value = qr.defaultValue; } };
    function zeichnen(){
      var s = zust(), x = X(s.v), k;
      while (ebene.firstChild) ebene.removeChild(ebene.firstChild);
      for (k = 0; k <= 2 * s.q; k++){
        var gz = k % s.q === 0;
        el(ebene, 'line', { x1: X(k / s.q), y1: YB - (gz ? 6 : 3.5), x2: X(k / s.q), y2: YB + (gz ? 6 : 3.5), 'class': 'achse' });
        if (gz) el(ebene, 'text', { x: X(k / s.q), y: YB + 18, 'text-anchor': 'middle', 'class': 'skala' }, String(k / s.q));
      }
      el(ebene, 'line', { x1: x, y1: YB - 16, x2: x, y2: YP + 6, 'class': 'senk' });
      var rechts = x > 215, dx = rechts ? -7 : 7, anker = rechts ? 'end' : 'start', e100 = entw(100 * s.p, s.q);
      [[YB, s.p + '/' + s.q], [YD, entwKurz(s.e, s.p, s.q).replace(/<[^>]+>/g, '')], [YP, (e100.per ? '≈ ' + (100 * s.p / s.q).toFixed(1) : entwHtml(e100)) + ' %']].forEach(function(r){
        el(ebene, 'circle', { cx: x, cy: r[0], r: 4.5, 'class': 'p-erg' });
        el(ebene, 'text', { x: x + dx, y: r[0] - 9, 'text-anchor': anker, 'class': 'zg-text p-erg' }, r[1]);
      });
      var fk = faktoren(s.kq), nur25 = fk.every(function(f){ return f === 2 || f === 5; });
      var txt = sp('tx-blau', s.p) + '/' + sp('tx-orange', s.q) + ' = ' + sp('tx-blau', s.p) + ' : ' + sp('tx-orange', s.q) + ' = ' + sp('tx-gruen', entwHtml(s.e)) + ' = ' + sp('tx-gruen', entwHtml(e100) + ' %');
      txt += '<br><span class="nb">gekürzter Nenner ' + s.kq + (fk.length > 1 ? ' = ' + fk.join(' · ') : '') + ':</span> <span class="nb">'
        + (s.kq === 1 ? 'eine ganze Zahl' : nur25 ? 'nur die Primfaktoren 2 und 5 → bricht ab' : 'Primfaktor ' + fk.filter(function(f){ return f !== 2 && f !== 5; })[0] + ' → periodisch') + '</span>';
      fig.querySelector('[data-rolle="formel"]').innerHTML = txt;
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an \\(p\\) und an \\(q\\). Lies die Zahl auf allen drei Skalen ab.', ok: function(s){ return s.bewegt.p && s.bewegt.q; } },
      { text: 'Stell die Dezimalzahl \\(0.8\\) ein.', ok: function(s){ return 5 * s.p === 4 * s.q; } },
      { text: 'Stell \\(25\\,\\%\\) ein — mit einem anderen Nenner als \\(4\\).', ok: function(s){ return 4 * s.p === s.q && s.q !== 4; } },
      { text: 'Stell \\(125\\,\\%\\) ein.', ok: function(s){ return 4 * s.p === 5 * s.q; } },
      { text: 'Stell \\(1.\\overline{3} = 1.333\\ldots\\) ein.', ok: function(s){ return 3 * s.p === 4 * s.q; } },
      { text: 'Stell einen Bruch ein, dessen Dezimalzahl eine Periode aus zwei Ziffern hat.', ok: function(s){ return s.per.length === 2; } },
      { text: 'Nenner \\(q = 6\\): Stell \\(p\\) so ein, dass die Dezimalzahl abbricht und keine ganze Zahl ist.', ok: function(s){ return s.q === 6 && !s.per && !s.ganz; } }
    ], sim);
    grenze(); zeichnen();
  })();

  /* ---------- Kapitel 3: Intervalle — drei Schreibweisen für dieselbe Menge ----------
     Unterschied zur Animation «Intervalle» der Themenseite: Dort wählt man eine von sechs festen Zeilen. Hier stellt
     man Grenzen und Klammern selbst ein (Reglerende = −∞ bzw. +∞), kann die Grundmenge auf ℤ wechseln (dann wird
     aufgezählt) und löst Aufträge: von der Schreibweise zum Bild. Am Zahlenstrahl steht dieselbe Klammer wie in
     der Schreibweise. Start [2; 5] wie auf der Themenseite. */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var svg = fig.querySelector('svg');
    var G = Gerade(svg, { w: 360, y: 48, x0: -7, x1: 7, klein: 0.5, marken: [-6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6] });
    var ar = fig.querySelector('input[data-p="a"]'), br = fig.querySelector('input[data-p="b"]');
    var ca = fig.querySelector('input[data-s="a"]'), cb = fig.querySelector('input[data-s="b"]'), gm = fig.querySelector('.sim-wahl');
    var bewegt = {}, merk = { a: true, b: true }, pruefen = function(){};
    // Korrektur vor dem Zeichnen: linke Grenze bleibt links der rechten.
    ar.addEventListener('input', function(){ bewegt.a = true; if (+ar.value >= +br.value) br.value = Math.min(6.5, +ar.value + 0.5); zeichnen(); });
    br.addEventListener('input', function(){ bewegt.b = true; if (+br.value <= +ar.value) ar.value = Math.max(-6.5, +br.value - 0.5); zeichnen(); });
    ca.addEventListener('change', function(){ bewegt.s = true; merk.a = ca.checked; zeichnen(); });
    cb.addEventListener('change', function(){ bewegt.s = true; merk.b = cb.checked; zeichnen(); });
    gm.addEventListener('change', zeichnen);
    function zust(){
      var a = +ar.value, b = +br.value, aInf = a < -6.25, bInf = b > 6.25;
      // bei ∞ gibt es nichts, was dazugehören könnte: Schalter aus und gesperrt
      ca.disabled = aInf; cb.disabled = bInf;
      if (aInf) ca.checked = false; else ca.checked = merk.a;
      if (bInf) cb.checked = false; else cb.checked = merk.b;
      var la = !aInf && ca.checked, lb = !bInf && cb.checked, el_ = [], k;
      ar.parentNode.querySelector('.sl-val').textContent = aInf ? '−∞' : z(a);
      br.parentNode.querySelector('.sl-val').textContent = bInf ? '+∞' : z(b);
      var von = aInf ? -8 : (la ? Math.ceil(a - 1e-9) : Math.floor(a + 1e-9) + 1), bis = bInf ? 8 : (lb ? Math.floor(b + 1e-9) : Math.ceil(b - 1e-9) - 1);
      for (k = von; k <= bis; k++) el_.push(k);
      return { a: a, b: b, aInf: aInf, bInf: bInf, la: la, lb: lb, gm: gm.value, el: el_, bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; merk.a = true; merk.b = true; gm.value = 'R'; } };
    function zeichnen(){
      var s = zust(), xa = s.aInf ? -7.35 : s.a, xb = s.bInf ? 7.2 : s.b;
      G.leeren();
      G.strich(xa, xb, s.gm === 'R' ? 'iv' : 'iv blass');
      if (s.aInf) el(G.ebene, 'polygon', { points: (G.X(-7.35) - 7) + ',48 ' + G.X(-7.35) + ',43.5 ' + G.X(-7.35) + ',52.5', 'class': 'iv-spitze' + (s.gm === 'R' ? '' : ' blass') });
      if (!s.aInf) G.klammer(s.a, s.la ? '[' : ']', 'kl-a');
      if (!s.bInf) G.klammer(s.b, s.lb ? ']' : '[', 'kl-b');
      if (s.gm === 'Z') s.el.forEach(function(k){ if (k >= -7 && k <= 7) G.punkt(k, 'p-erg', null, null, 4.5); });
      var A = s.aInf ? '−∞' : z(s.a), B = s.bInf ? '+∞' : z(s.b), M = s.gm === 'R' ? 'ℝ' : 'ℤ';
      var iv = (s.la ? '[' : ']') + sp('tx-blau', A) + '; ' + sp('tx-orange', B) + (s.lb ? ']' : '[');
      var bed = s.aInf && s.bInf ? '' : s.aInf ? 'x ' + (s.lb ? '≤ ' : '&lt; ') + sp('tx-orange', B) : s.bInf ? 'x ' + (s.la ? '≥ ' : '&gt; ') + sp('tx-blau', A)
        : sp('tx-blau', A) + (s.la ? ' ≤ ' : ' &lt; ') + 'x' + (s.lb ? ' ≤ ' : ' &lt; ') + sp('tx-orange', B);
      var mg = bed ? '{x ∈ ' + M + ' | ' + bed + '}' : M;
      var txt;
      if (s.gm === 'R') txt = '<span class="nb">Intervall: ' + sp('tx-gruen', iv) + '</span><br><span class="nb">Menge: ' + mg + '</span>';
      else {
        // Lange Aufzählungen kürzen, damit die Zeile in ihrem Kasten bleibt: ohne Ende die Zahlen am festen Rand
        // (oder um 0), mit beiden Enden die ersten und letzten drei.
        var sicht = s.el.filter(function(k){ return k >= -7 && k <= 7; }), liste;
        if (s.aInf && s.bInf) liste = ['…', z(-2), z(-1), '0', '1', '2', '…'];
        else if (s.aInf) liste = ['…'].concat(sicht.slice(-4).map(z));
        else if (s.bInf) liste = sicht.slice(0, 4).map(z).concat(['…']);
        else if (sicht.length > 8) liste = sicht.slice(0, 3).map(z).concat(['…'], sicht.slice(-3).map(z));
        else liste = sicht.map(z);
        txt = '<span class="nb">Menge: ' + mg + '</span><br><span class="nb">aufgezählt: ' + sp('tx-gruen', s.el.length ? '{' + liste.join('; ') + '}' : '{ }') + (s.el.length ? '' : ' — die leere Menge') + '</span>';
      }
      fig.querySelector('[data-rolle="formel"]').innerHTML = txt;
      pruefen();
    }
    function menge(s, liste){ return s.gm === 'Z' && !s.aInf && !s.bInf && s.el.length === liste.length && liste.every(function(v, i){ return s.el[i] === v; }); }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an beiden Grenzen und leg einen Schalter um. Was ändert sich an den Klammern und an den Zeichen \\(\\lt\\) und \\(\\leq\\)?', ok: function(s){ return s.bewegt.a && s.bewegt.b && s.bewegt.s; } },
      { text: 'Stell das Intervall \\([-4;\\,1[\\) ein.', ok: function(s){ return s.gm === 'R' && s.a === -4 && s.b === 1 && s.la && !s.lb; } },
      { text: 'Stell die Menge \\(\\{x \\in \\mathbb{R} \\mid -3 \\lt x \\leq 2\\}\\) ein.', ok: function(s){ return s.gm === 'R' && s.a === -3 && s.b === 2 && !s.la && s.lb; } },
      { text: 'Stell alle reellen Zahlen ein, die grösser als \\(-2\\) sind.', ok: function(s){ return s.gm === 'R' && s.a === -2 && !s.la && s.bInf; } },
      { text: 'Stell alle reellen Zahlen ein, die höchstens \\(3.5\\) sind.', ok: function(s){ return s.gm === 'R' && s.aInf && s.b === 3.5 && s.lb; } },
      { text: 'Wähle die Grundmenge \\(\\mathbb{Z}\\). Stell die Menge \\(\\{-2;\\,-1;\\,0;\\,1\\}\\) ein — mit Grenzen, die selbst nicht zur Menge gehören.', ok: function(s){ return menge(s, [-2, -1, 0, 1]) && s.el.indexOf(s.a) < 0 && s.el.indexOf(s.b) < 0; } },
      { text: 'Grundmenge \\(\\mathbb{Z}\\): Stell Grenzen und Schalter so ein, dass die Menge keine einzige Zahl enthält. Wie heisst diese Menge?', setup: function(){ gm.value = 'Z'; }, ok: function(s){ return s.gm === 'Z' && !s.aInf && !s.bInf && s.el.length === 0; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4: Plus und Minus als Schritte ----------
     Unterschied zur Animation «Plus und Minus als Pfeile» der Themenseite: Dort ist b positiv, und vier Knöpfe
     wählen den Fall. Hier trägt b sein Vorzeichen selbst (Regler von −8 bis 8), gewählt wird nur die Rechenart —
     und die Aufträge verlangen ein Ziel (Start, Landepunkt, Vorzeichen). Wie dort: gestrichelt die Zahl b allein,
     ausgezogen der Schritt, der gegangen wird. Start 7 − (−2) = 9 wie auf der Themenseite und im Clip.
     Fenster −16 bis 16: |a| ≤ 8 und |b| ≤ 8, das Ergebnis bleibt im Bild. */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var svg = fig.querySelector('svg');
    var G = Gerade(svg, { w: 360, y: 84, x0: -16.5, x1: 16.5, marken: [-16, -12, -8, -4, 0, 4, 8, 12, 16] });
    var ar = fig.querySelector('input[data-p="a"]'), br = fig.querySelector('input[data-p="b"]'), op = fig.querySelector('.sim-wahl');
    var bewegt = {}, pruefen = function(){};
    ar.addEventListener('input', function(){ bewegt.a = true; zeichnen(); });
    br.addEventListener('input', function(){ bewegt.b = true; zeichnen(); });
    op.addEventListener('change', function(){ bewegt.op = true; zeichnen(); });
    function zust(){
      var a = +ar.value, b = +br.value, minus = op.value === '-';
      ar.parentNode.querySelector('.sl-val').textContent = z(a); br.parentNode.querySelector('.sl-val').textContent = z(b);
      return { a: a, b: b, minus: minus, e: minus ? a - b : a + b, bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; op.value = '-'; } };
    function zeichnen(){
      var s = zust(), bK = s.b < 0 ? '(' + z(s.b) + ')' : z(s.b);
      G.leeren();
      // Beschriftung eines Pfeils: über seiner Mitte, wenn er lang genug ist; sonst neben der Spitze (am Rand des
      // Fensters neben dem Anfang) — ein kurzer Pfeil trüge sie sonst über die gestrichelte Startlinie.
      function marke(von, nach, dy, t){
        var d = nach - von;
        if (Math.abs(d) >= 6) return G.text((von + nach) / 2, dy, t, 'p-b');
        if (d >= 0) return nach <= 9 ? G.text(nach + 0.8, dy + 4, t, 'p-b', 'start') : G.text(von - 0.8, dy + 4, t, 'p-b', 'end');
        return nach >= -9 ? G.text(nach - 0.8, dy + 4, t, 'p-b', 'end') : G.text(von + 0.8, dy + 4, t, 'p-b', 'start');
      }
      G.pfeil(s.a, s.a + s.b, -44, 'pf-zahl');                       // die Zahl b allein
      marke(s.a, s.a + s.b, -51, 'die Zahl ' + z(s.b));
      G.pfeil(s.a, s.e, -20, 'pf-schritt');                           // der Schritt
      marke(s.a, s.e, -27, 'der Schritt');
      el(G.ebene, 'line', { x1: G.X(s.a), y1: 84, x2: G.X(s.a), y2: 84 - 48, 'class': 'lupe' });
      G.punkt(s.a, 'p-a', null, null, 5);
      G.text(s.a, 34, 'Start ' + z(s.a), 'p-a');
      G.punkt(s.e, 'p-erg', null, null, 5);
      if (s.b !== 0) G.text(s.e, 48, 'Ziel ' + z(s.e), 'p-erg');
      var kette = sp('tx-blau', z(s.a)) + (s.minus ? ' − ' : ' + ') + sp('tx-orange', bK);
      if (s.b < 0) kette += ' = ' + sp('tx-blau', z(s.a)) + (s.minus ? ' + ' : ' − ') + sp('tx-orange', z(-s.b));
      kette += ' = ' + sp('tx-gruen', z(s.e));
      var r = s.b > 0 ? 'rechts' : 'links', g = s.b > 0 ? 'links' : 'rechts', erk;
      if (s.b === 0) erk = 'Die Null ändert nichts: kein Schritt.';
      else if (!s.minus) erk = 'Die Zahl ' + z(s.b) + ' zeigt nach ' + r + '. Das Plus übernimmt die Richtung: ' + z(Math.abs(s.b)) + ' nach ' + r + '.';
      else erk = 'Die Zahl ' + z(s.b) + ' zeigt nach ' + r + '. Das Minus kehrt die Richtung um: ' + z(Math.abs(s.b)) + ' nach ' + g + '.';
      if (!s.minus && s.a !== 0 && s.e === 0) erk += ' Summe null: ' + z(s.b) + ' ist die Gegenzahl von ' + z(s.a) + '.';
      fig.querySelector('[data-rolle="formel"]').innerHTML = kette + '<br><span class="sim-erkl">' + erk + '</span>';
      pruefen();
    }
    function plus(){ op.value = '+'; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an \\(a\\) und \\(b\\) und wechsle die Rechenart. Wann zeigen die beiden Pfeile in verschiedene Richtungen?', ok: function(s){ return s.bewegt.a && s.bewegt.b && s.bewegt.op; } },
      { text: 'Plus: Starte bei \\(a = 3\\) und lande bei \\(-4\\).', setup: plus, ok: function(s){ return !s.minus && s.a === 3 && s.e === -4; } },
      { text: 'Minus: Starte bei \\(a = -2\\) und lande bei \\(4\\).', ok: function(s){ return s.minus && s.a === -2 && s.e === 4; } },
      { text: 'Minus: Stell zwei negative Zahlen ein, deren Differenz \\(a - b\\) positiv ist.', ok: function(s){ return s.minus && s.a < 0 && s.b < 0 && s.e > 0; } },
      { text: 'Plus: Stell zwei Zahlen ungleich null ein, deren Summe \\(0\\) ist. Wie heisst \\(b\\) dann im Verhältnis zu \\(a\\)?', setup: plus, ok: function(s){ return !s.minus && s.a !== 0 && s.e === 0; } },
      { text: 'Minus: Lass \\(a = 5\\). Für welches \\(b\\) landest du am selben Ort wie bei \\(5 + 3\\)?', ok: function(s){ return s.minus && s.a === 5 && s.e === 8; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 5: Rechenweg — die Reihenfolge selbst wählen ----------
     Gebaut wie der Umformer des Leitprogramms Lineare Gleichungen (HOWTO-leitprogramme §8d), aber für Terme statt
     Gleichungen: Die Lernenden wählen, was zuerst gerechnet wird, füllen Zwischenergebnisse ein und geben am
     Schluss das Ergebnis ein. Gültige andere Wege führen auch ans Ziel ('?' = grauer Hinweis), jeder Fehler hat
     eine eigene Rückmeldung ('!'). Unterschied zur Themenseite: Dort stehen fertige Beispiele; die Animation
     «Stufe um Stufe» (Themenseite 1.1) wertet einen Term selbst aus.

     Eine Aufgabe ist ein kleiner Graph von Knoten:
       { z: 'LaTeX der Zeile', frage: 'Text über den Knöpfen',
         w: [[Knopftext, Ziel | '!Rückmeldung' | '?Hinweis', Regel rechts, Hinweis], …]   — Schritt wählen
         feld: { muster: '3 · (−4) = {v}', soll: { v: -12 }, fehler: [[{…}, 'Text']], tipp, nach, op }   — Lücke
         L: [Zahl], gekuerzt: true, probe }                                              — Ergebnis eingeben
     Die Regel (z. B. 'Klammer') steht wie im Heft rechts neben der Zeile, auf die sie wirkt.
     Testhaken wie beim Umformer (fig.__aufgaben, fig.__U), damit pruef-umformer.mjs die Wege abläuft. */
  function Rechenweg(fig){
    var verl = fig.querySelector('.uf-verlauf'), frage = fig.querySelector('.uf-frage'), wahl = fig.querySelector('.uf-wahl'),
        rueck = fig.querySelector('.uf-rueck'), zur = fig.querySelector('.uf-zurueck');
    var A = null, pfad = [], ops = [], fertig = false, pruefen = function(){};
    function knoten(id){ return A.k[id]; }
    function meldung(cls, html){ rueck.className = 'uf-rueck ' + cls; rueck.innerHTML = html; setzen(rueck); }
    function zeichnen(){
      if (!A){ verl.innerHTML = ''; frage.innerHTML = ''; wahl.innerHTML = ''; return; }
      var html = '', erste = true;
      pfad.forEach(function(id, j){ var K = knoten(id); if (K.z == null) return;
        html += '<div class="uf-zeile"><span class="uf-gl">\\(' + (erste ? '' : '= ') + K.z + '\\)</span><span class="uf-op">' + (ops[j] ? '\\(\\text{' + ops[j] + '}\\)' : '') + '</span></div>';
        erste = false; });
      verl.innerHTML = html;
      var K = knoten(pfad[pfad.length - 1]);
      zur.disabled = pfad.length < 2 || fertig;
      if (fertig){
        frage.innerHTML = '';
        wahl.innerHTML = '<div class="uf-loesung">\\(= ' + K.Ltex + '\\)</div>';
      } else if (K.w){
        frage.innerHTML = K.frage || 'Was rechnest du als Nächstes?';
        wahl.innerHTML = K.w.map(function(o, j){ return '<button type="button" class="uf-knopf" data-j="' + j + '">' + o[0] + '</button>'; }).join('');
        wahl.querySelectorAll('.uf-knopf').forEach(function(b){ b.addEventListener('click', function(){ waehle(+b.dataset.j); }); });
      } else if (K.feld){
        frage.innerHTML = K.frage || 'Rechne:';
        wahl.innerHTML = '<span class="uf-feld">' + K.feld.muster.replace(/\{(\w+)\}/g, function(m, f){
          return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">'; })
          + '</span><button type="button" class="uf-pruefen">Prüfen</button>';
        wahl.querySelector('.uf-pruefen').addEventListener('click', feldPruefen);
        wahl.querySelectorAll('input').forEach(function(i){ i.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') feldPruefen(); }); });
      } else if (K.L != null){
        frage.innerHTML = K.frage || ('Gib das Ergebnis ein' + (K.gekuerzt ? ' — als gekürzten Bruch wie <code>5/6</code>:' : ':'));
        wahl.innerHTML = '<span class="uf-feld">\\(=\\)<input type="text" class="uf-menge" inputmode="text" autocomplete="off" aria-label="Ergebnis"></span><button type="button" class="uf-pruefen">Prüfen</button>';
        wahl.querySelector('.uf-pruefen').addEventListener('click', ergebnisPruefen);
        wahl.querySelector('input').addEventListener('keydown', function(ev){ if (ev.key === 'Enter') ergebnisPruefen(); });
      }
      setzen(verl); setzen(frage); setzen(wahl);
    }
    function weiter(ziel, op, hinweis){
      ops[pfad.length - 1] = op || '';
      pfad.push(ziel); ops.push('');
      if (hinweis) meldung('hinweis', hinweis); else { rueck.className = 'uf-rueck'; rueck.innerHTML = ''; }
      zeichnen();
    }
    function waehle(j){
      var o = knoten(pfad[pfad.length - 1]).w[j];
      if (typeof o[1] === 'string' && o[1].charAt(0) === '!') return meldung('falsch', o[1].slice(1));
      if (typeof o[1] === 'string' && o[1].charAt(0) === '?') return meldung('hinweis', o[1].slice(1));
      weiter(o[1], o[2], o[3]);
    }
    function feldPruefen(){
      var F = knoten(pfad[pfad.length - 1]).feld, e = {}, leer = false, kaputt = false;
      wahl.querySelectorAll('input').forEach(function(i){ var r = zahl(i.value); e[i.dataset.f] = r.wert; if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; });
      if (leer) return meldung('hinweis', 'Fülle alle Lücken aus.');
      if (kaputt) return meldung('hinweis', 'Zahlen wie <code>-3</code>, <code>0.5</code> oder <code>1/2</code>.');
      var gut = true; for (var k in F.soll) if (!gl(e[k], F.soll[k])) gut = false;
      if (gut) return weiter(F.nach, F.op, F.richtig);
      for (var q = 0; F.fehler && q < F.fehler.length; q++){
        var pass = true; for (var kk in F.fehler[q][0]) if (!gl(e[kk], F.fehler[q][0][kk])) pass = false;
        if (pass) return meldung(/^(Richtig|Fast)/.test(F.fehler[q][1]) ? 'hinweis' : 'falsch', F.fehler[q][1]);   // gültiger Zwischenstand: grau
      }
      meldung('falsch', F.tipp || 'Noch nicht. Rechne nach.');
    }
    function ergebnisPruefen(){
      var K = knoten(pfad[pfad.length - 1]), i = wahl.querySelector('input');
      var r = zahl(String(i.value).replace(/^\s*\{/, '').replace(/\}\s*$/, ''));
      if (r.leer) return meldung('hinweis', 'Gib das Ergebnis ein, zum Beispiel <code>-7</code> oder <code>5/6</code>.');
      if (isNaN(r.wert)) return meldung('hinweis', 'Eine Zahl wie <code>-7</code>, <code>0.5</code> oder <code>5/6</code>.');
      if (gl(r.wert, K.L[0])){
        if (K.gekuerzt && r.nenner && ggT(r.zaehler, r.nenner) !== 1) return meldung('hinweis', 'Der Wert stimmt. Kürze noch: Zähler und Nenner haben den gemeinsamen Teiler \\(' + ggT(r.zaehler, r.nenner) + '\\).');
        fertig = true; meldung('richtig', '✓ Richtig' + (r.komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + '.'); zeichnen(); pruefen(); return;
      }
      if (K.Lfalsch) for (var q = 0; q < K.Lfalsch.length; q++) if (gl(r.wert, K.Lfalsch[q][0])) return meldung('falsch', K.Lfalsch[q][1]);
      meldung('falsch', gl(r.wert, -K.L[0]) ? 'Der Betrag stimmt, das Vorzeichen nicht. Schau die letzte Zeile nochmals an.' : 'Noch nicht. Rechne die letzte Zeile nochmals nach.');
    }
    zur.addEventListener('click', function(){ if (pfad.length > 1 && !fertig){ pfad.pop(); ops.pop(); ops[pfad.length - 1] = ''; rueck.className = 'uf-rueck'; rueck.innerHTML = ''; zeichnen(); } });
    return {
      laden: function(a){ A = a; pfad = [a.start || 'a']; ops = ['']; fertig = false; rueck.className = 'uf-rueck'; rueck.innerHTML = ''; zeichnen(); },
      leeren: function(){ A = null; pfad = []; ops = []; fertig = false; rueck.className = 'uf-rueck'; rueck.innerHTML = ''; zeichnen(); },
      zustand: function(){ return { fertig: fertig, aufgabe: A }; },
      knoten: function(){ return pfad[pfad.length - 1]; },
      setPruefen: function(f){ pruefen = f; }
    };
  }
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var PVS = '!Punkt vor Strich: Zwischen einer Strich- und einer Punktrechnung kommt die Punktrechnung zuerst.';
    /* Startterme sind nicht die Beispiele aus den Clips (2 + 3 · 4, 20 − 3 · (4 − 7), −3², 2/3 + 1/4, 3/5 · 10/9, 4/7 : 2/3). */
    var aufgaben = [
      { text: 'Rechne aus: \\(7 + 3 \\cdot (-4)\\)', k: {
        a: { z: '7 + 3 \\cdot (-4)', w: [['zuerst \\(3 \\cdot (-4)\\)', 'b', 'Punkt vor Strich'], ['zuerst \\(7 + 3\\)', PVS]] },
        b: { feld: { muster: '3 · (−4) = {v}', soll: { v: -12 }, fehler: [[{ v: 12 }, 'Vorzeichen: Plus mal minus gibt minus.'], [{ v: -1 }, 'Hier wird multipliziert, nicht addiert.']], nach: 'c' } },
        c: { z: '7 + (-12)', w: [['als \\(7 - 12\\) schreiben', 'd', 'plus eine negative Zahl'], ['als \\(7 + 12\\) schreiben', '!Plus eine negative Zahl heisst abziehen: \\(7 + (-12) = 7 - 12\\).']] },
        d: { z: '7 - 12', L: [-5], Ltex: '-5', Lfalsch: [[5, 'Du ziehst mehr ab, als da ist: Von \\(7\\) aus \\(12\\) nach links landest du links der Null.'], [19, 'Hier steht \\(7 - 12\\), nicht \\(7 + 12\\).']] } } },
      { text: 'Rechne aus: \\(18 - 2 \\cdot (5 - 8)\\)', k: {
        a: { z: '18 - 2 \\cdot (5 - 8)', w: [['zuerst die Klammer \\(5 - 8\\)', 'b', 'Klammer'], ['zuerst \\(18 - 2\\)', PVS + ' Und davor kommt hier noch die Klammer.'],
          ['zuerst \\(2 \\cdot 5\\)', '!Die Klammer gehört als Ganzes zur \\(2\\): Rechne zuerst aus, was in der Klammer steht.']] },
        b: { feld: { muster: '5 − 8 = {v}', soll: { v: -3 }, fehler: [[{ v: 3 }, 'Du ziehst mehr ab, als da ist: \\(5 - 8\\) ist negativ.']], nach: 'c' } },
        c: { z: '18 - 2 \\cdot (-3)', w: [['zuerst \\(2 \\cdot (-3)\\)', 'd', 'Punkt vor Strich'], ['zuerst \\(18 - 2\\)', PVS]] },
        d: { feld: { muster: '2 · (−3) = {v}', soll: { v: -6 }, fehler: [[{ v: 6 }, 'Vorzeichen: Plus mal minus gibt minus.']], nach: 'e' } },
        e: { z: '18 - (-6)', w: [['als \\(18 + 6\\) schreiben', 'f', 'minus eine negative Zahl'], ['als \\(18 - 6\\) schreiben', '!Minus eine negative Zahl heisst dazuzählen: \\(18 - (-6) = 18 + 6\\).']] },
        f: { z: '18 + 6', L: [24], Ltex: '24', Lfalsch: [[12, 'Hier steht \\(18 + 6\\).']] } } },
      { text: 'Rechne aus: \\(-4^2 + (-3)^2\\)', k: {
        a: { z: '-4^2 + (-3)^2', frage: 'Zuerst die Potenzen. Welche Zeile stimmt?', w: [['\\(-16 + 9\\)', 'b', 'Potenz vor Strich'],
          ['\\(16 + 9\\)', '!Potenz vor Vorzeichen: \\(-4^2\\) heisst \\(-(4 \\cdot 4) = -16\\). Das Minus steht nicht in einer Klammer und wird darum nicht mitquadriert.'],
          ['\\(-16 - 9\\)', '!Bei \\((-3)^2\\) nimmt die Klammer das Minus mit ins Quadrat: \\((-3) \\cdot (-3) = 9\\).'],
          ['\\(-8 + 6\\)', '!Hoch zwei heisst: die Zahl mit sich selbst multiplizieren, nicht verdoppeln. \\(4^2 = 16\\), \\((-3)^2 = 9\\).']] },
        b: { z: '-16 + 9', L: [-7], Ltex: '-7', Lfalsch: [[7, 'Von \\(-16\\) aus \\(9\\) nach rechts: Du bleibst links der Null.'], [-25, 'Hier steht \\(-16 + 9\\): \\(9\\) nach rechts, nicht nach links.']] } } },
      { text: 'Rechne aus: \\(24 : 4 \\cdot 2 - 3^2\\)', k: {
        a: { z: '24 : 4 \\cdot 2 - 3^2', w: [['zuerst die Potenz \\(3^2\\)', 'b', 'Potenz'], ['zuerst \\(2 - 3\\)', '!Die \\(3\\) trägt eine Potenz, und Potenz kommt vor Strich: Erst \\(3^2\\) ausrechnen.'],
          ['zuerst \\(24 : 4\\)', 'b2', 'Punkt vor Strich', 'Erlaubt: Die Punktrechnung links stört die Potenz rechts nicht. Üblich ist, mit der höchsten Stufe zu beginnen.']] },
        b: { feld: { muster: '3² = {v}', soll: { v: 9 }, fehler: [[{ v: 6 }, 'Hoch zwei heisst \\(3 \\cdot 3\\), nicht \\(3 \\cdot 2\\).']], nach: 'c' } },
        c: { z: '24 : 4 \\cdot 2 - 9', w: [['zuerst \\(24 : 4\\)', 'd', 'von links nach rechts'], ['zuerst \\(4 \\cdot 2\\)', '!Geteilt und mal stehen auf derselben Stufe: Dann wird von links nach rechts gerechnet, also zuerst \\(24 : 4\\).'],
          ['zuerst \\(2 - 9\\)', PVS]] },
        d: { z: '6 \\cdot 2 - 9', w: [['zuerst \\(6 \\cdot 2\\)', 'e', 'Punkt vor Strich'], ['zuerst \\(2 - 9\\)', PVS]] },
        e: { z: '12 - 9', L: [3], Ltex: '3', Lfalsch: [[-3, 'Hier steht \\(12 - 9\\), nicht \\(9 - 12\\).']] },
        b2: { z: '6 \\cdot 2 - 3^2', w: [['zuerst die Potenz \\(3^2\\)', 'c2', 'Potenz'], ['zuerst \\(2 - 3\\)', '!Die \\(3\\) trägt eine Potenz, und Potenz kommt vor Strich.']] },
        c2: { z: '6 \\cdot 2 - 9', w: [['zuerst \\(6 \\cdot 2\\)', 'e', 'Punkt vor Strich'], ['zuerst \\(2 - 9\\)', PVS]] } } },
      { text: 'Rechne aus: \\(\\tfrac{3}{4} - \\tfrac{1}{6}\\)', k: {
        a: { z: '\\tfrac{3}{4} - \\tfrac{1}{6}', frage: 'Wie machst du weiter?', w: [['auf den Hauptnenner \\(12\\) bringen', 'b', 'Hauptnenner 12'],
          ['Zähler minus Zähler, Nenner minus Nenner', '!Viertel und Sechstel sind verschieden grosse Stücke. Zusammenzählen oder abziehen kannst du erst gleich grosse Stücke: Bring beide Brüche auf denselben Nenner.'],
          ['auf den Nenner \\(24\\) bringen', 'b2', 'Nenner 24', 'Geht auch: \\(24 = 4 \\cdot 6\\) ist ein gemeinsamer Nenner. Der kleinste ist \\(12\\); mit \\(24\\) musst du am Schluss kürzen.']] },
        b: { feld: { muster: '{a}/12 − {b}/12', soll: { a: 9, b: 2 }, fehler: [[{ a: 3, b: 1 }, 'Beim Erweitern ändert sich auch der Zähler: \\(\\tfrac{3}{4}\\) wird mit \\(3\\) erweitert, \\(\\tfrac{1}{6}\\) mit \\(2\\).']],
          tipp: 'Womit musst du \\(4\\) multiplizieren, um \\(12\\) zu erhalten? Mit derselben Zahl auch den Zähler multiplizieren.', nach: 'c' }, frage: 'Erweitere beide Brüche auf Zwölftel:' },
        c: { z: '\\tfrac{9}{12} - \\tfrac{2}{12}', L: [7 / 12], Ltex: '\\tfrac{7}{12}', gekuerzt: true, Lfalsch: [[11 / 12, 'Hier wird subtrahiert: \\(9 - 2\\).'], [7 / 24, 'Der Nenner bleibt \\(12\\): Zwölftel minus Zwölftel sind Zwölftel.'], [0.5, 'Schon erweitert? \\(\\tfrac{3}{4} = \\tfrac{9}{12}\\) und \\(\\tfrac{1}{6} = \\tfrac{2}{12}\\); dann \\(9 - 2\\).']] },
        b2: { feld: { muster: '{a}/24 − {b}/24', soll: { a: 18, b: 4 }, fehler: [[{ a: 3, b: 1 }, 'Beim Erweitern ändert sich auch der Zähler: \\(\\tfrac{3}{4}\\) wird mit \\(6\\) erweitert, \\(\\tfrac{1}{6}\\) mit \\(4\\).']],
          tipp: 'Womit musst du \\(4\\) multiplizieren, um \\(24\\) zu erhalten? Mit derselben Zahl auch den Zähler multiplizieren.', nach: 'c2' }, frage: 'Erweitere beide Brüche auf Vierundzwanzigstel:' },
        c2: { z: '\\tfrac{18}{24} - \\tfrac{4}{24}', w: [['\\(\\tfrac{14}{24}\\), dann mit \\(2\\) kürzen', 'd2', 'Zähler subtrahieren'], ['\\(\\tfrac{14}{48}\\)', '!Der Nenner bleibt \\(24\\): Vierundzwanzigstel minus Vierundzwanzigstel sind Vierundzwanzigstel. Verrechnet werden nur die Zähler.']] },
        d2: { z: '\\tfrac{14}{24}', L: [7 / 12], Ltex: '\\tfrac{7}{12}', gekuerzt: true } } },
      { text: 'Rechne aus: \\(\\tfrac{2}{3} : \\tfrac{4}{9} - \\tfrac{1}{2}\\)', k: {
        a: { z: '\\tfrac{2}{3} : \\tfrac{4}{9} - \\tfrac{1}{2}', w: [['zuerst \\(\\tfrac{2}{3} : \\tfrac{4}{9}\\)', 'b', 'Punkt vor Strich'], ['zuerst \\(\\tfrac{4}{9} - \\tfrac{1}{2}\\)', PVS + ' Das gilt auch für Brüche.']] },
        b: { frage: 'Wie dividierst du durch \\(\\tfrac{4}{9}\\)?', w: [['\\(\\tfrac{2}{3} \\cdot \\tfrac{9}{4}\\)', 'c', 'mal Kehrwert'],
          ['\\(\\tfrac{3}{2} \\cdot \\tfrac{4}{9}\\)', '!Umgekehrt wird der zweite Bruch, der Teiler, nicht der erste.'],
          ['\\(\\tfrac{2 : 4}{3 : 9}\\)', '?Das stimmt sogar, führt hier aber auf \\(\\tfrac{0.5}{0.333\\ldots}\\), einen Bruch aus Brüchen. Sicherer ist die Regel: mit dem Kehrwert des zweiten Bruchs multiplizieren.']] },
        c: { z: '\\tfrac{2}{3} \\cdot \\tfrac{9}{4} - \\tfrac{1}{2}', feld: { muster: '2/3 · 9/4 = {z}/{n} (gekürzt)', soll: { z: 3, n: 2 }, fehler: [[{ z: 18, n: 12 }, 'Richtig gerechnet. Kürze noch: \\(18\\) und \\(12\\) haben den gemeinsamen Teiler \\(6\\).'],
          [{ z: 9, n: 6 }, 'Fast: \\(9\\) und \\(6\\) lassen sich nochmals kürzen, mit \\(3\\).'], [{ z: 6, n: 4 }, 'Fast: \\(6\\) und \\(4\\) lassen sich nochmals kürzen, mit \\(2\\).'], [{ z: 8, n: 27 }, 'Das ist \\(\\tfrac{2}{3} \\cdot \\tfrac{4}{9}\\). Multipliziert wird mit dem Kehrwert \\(\\tfrac{9}{4}\\).']],
          tipp: 'Zähler mal Zähler, Nenner mal Nenner: \\(\\tfrac{2 \\cdot 9}{3 \\cdot 4}\\). Dann kürzen.', nach: 'd' }, frage: 'Multipliziere und kürze:' },
        d: { z: '\\tfrac{3}{2} - \\tfrac{1}{2}', L: [1], Ltex: '1', Lfalsch: [[2, 'Hier wird subtrahiert: \\(3 - 1\\) Halbe.'], [0.5, '\\(\\tfrac{3}{2} - \\tfrac{1}{2} = \\tfrac{2}{2}\\). Und zwei Halbe sind?']] } } }
    ];
    var U = Rechenweg(fig);
    fig.__aufgaben = aufgaben; fig.__U = U;      // Testhaken (pruef-umformer.mjs)
    var sim = { zustand: U.zustand, aufraeumen: function(){}, ende: U.leeren };
    var pr = Leiste(fig, aufgaben.map(function(a){
      return { text: a.text, setup: function(){ U.laden(a); }, ok: function(s){ return s.fertig && s.aufgabe === a; } }; }), sim);
    U.setPruefen(pr);
  })();

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function zT(v){ return String(+v); }
    function einzig(k, soll){ return k.filter(function(e, i){ return isFinite(e[0]) && !gl(e[0], soll) && !k.slice(0, i).some(function(f){ return gl(f[0], e[0]); }); }); }
    function treffer(k, wert){ for (var i = 0; i < k.length; i++) if (gl(k[i][0], wert)) return k[i]; return null; }
    var MN = { N: '\\mathbb{N}', Z: '\\mathbb{Z}', Q: '\\mathbb{Q}', R: '\\mathbb{R}' }, MU = { N: 'ℕ', Z: 'ℤ', Q: 'ℚ', R: 'ℝ' };

    /* Feste Aufgaben, die eine Zufallsübung nicht treffen darf (HOWTO §15): Clips · Simulationen · Rechenweg ·
       Aufgaben der Kapitel · Vortest · Gesamttest. Je Typ ein eigener Schlüssel (T.schl). Der obere Teil ist von Hand
       gepflegt, der Block SPERRE-AUTO wird von sperre.mjs geschrieben. Nach jeder Änderung an einer festen Aufgabe:
       node scripts/lp/zahlen-grundoperationen/sperre.mjs --schreiben, Seite neu bauen, dann sperre.mjs ohne Schalter (README). */
    var SPERRE = [
      // Zahl einordnen (zm|LaTeX): beide Typen von Kapitel 1
      'zm|-8', 'zm|\\tfrac{15}{3}', 'zm|2.4', 'zm|\\sqrt{36}', 'zm|\\sqrt{10}', 'zm|-\\tfrac{7}{2}', 'zm|-6', 'zm|\\sqrt{25}', 'zm|\\sqrt{7}', 'zm|1.5',
      'zm|-\\tfrac{3}{8}', 'zm|\\sqrt{81}', 'zm|-\\tfrac{18}{6}', 'zm|0.\\overline{5}', 'zm|\\sqrt{9}', 'zm|\\sqrt{2}', 'zm|-4', 'zm|0.\\overline{6}', 'zm|-5', 'zm|0.5',
      'zm|\\tfrac{3}{4}', 'zm|-\\tfrac{12}{4}', 'zm|-3', 'zm|\\sqrt{16}', 'zm|\\tfrac{8}{2}', 'zm|-2.5', 'zm|-1', 'zm|3',
      // Bruch → Dezimalzahl, Prozent (um|p|q) und zurück (ab|p|q)
      'um|3|8', 'um|5|8', 'um|3|5', 'um|11|20', 'um|7|8', 'um|7|20', 'um|1|8', 'um|8|5', 'um|7|5', 'um|9|25', 'um|9|20', 'um|1|4', 'um|5|4', 'um|2|5', 'um|9|5', 'um|6|25', 'um|27|20',
      'ab|9|20', 'ab|9|25', 'ab|7|5', 'ab|1|8', 'ab|8|5', 'ab|1|4', 'ab|5|4', 'ab|3|5', 'ab|11|20', 'ab|3|8', 'ab|5|8', 'ab|7|20', 'ab|2|5', 'ab|9|5', 'ab|6|25', 'ab|27|20', 'ab|7|8',
      // Runden (ru|Zahl|Stellen)
      'ru|4.3651|2', 'ru|-7.25|1', 'ru|19.96|1', 'ru|2.449|1', 'ru|6.348|1', 'ru|7.85|1', 'ru|2.678|1', 'ru|0.667|2',
      // Vergleichen (ve|links|rechts), beide Reihenfolgen
      've|-3.2|-3.02', 've|-3.02|-3.2', 've|\\tfrac{5}{6}|\\tfrac{7}{9}', 've|\\tfrac{7}{9}|\\tfrac{5}{6}', 've|-\\tfrac{1}{3}|-0.3', 've|-0.3|-\\tfrac{1}{3}',
      've|\\tfrac{2}{3}|\\tfrac{3}{4}', 've|\\tfrac{3}{4}|\\tfrac{2}{3}', 've|-1.5|-1.25', 've|-1.25|-1.5', 've|-\\tfrac{3}{4}|-0.8', 've|-0.8|-\\tfrac{3}{4}', 've|\\tfrac{2}{3}|0.6', 've|0.6|\\tfrac{2}{3}',
      // Intervall (iv|a|b|links zu|rechts zu)
      'iv|2|5|1|1', 'iv|2|5|1|0', 'iv|-4|1|1|0', 'iv|-3|2|0|1', 'iv|-3|4|0|1', 'iv|-2|3|1|0', 'iv|-2|4|0|1', 'iv|0|4|0|0', 'iv|-2|5|1|1',
      // Strichrechnung mit Vorzeichen (st|Form|a|b|c)
      'st|1|7|2|0', 'st|2|7|2|0', 'st|2|4|7|0', 'st|2|4|6|0', 'st|3|6|9|0', 'st|1|12|20|0', 'st|4|8|5|0', 'st|4|3|5|0', 'st|1|3|5|0', 'st|5|3|5|0', 'st|5|7|12|0', 'st|3|5|3|0',
      // Punktrechnung (pk|Art|a|b|c)
      'pk|m|-7|6|0', 'pk|d|-48|-8|0', 'pk|m3|-2|-3|-5', 'pk|m3|-2|-3|-4', 'pk|m|-3|-4|0', 'pk|m|-6|-2|0', 'pk|m|6|-2|0', 'pk|m|-6|2|0', 'pk|m|2|-3|0', 'pk|m|3|-4|0',
      // Betrag (bt|Form|a|b|c)
      'bt|1|3|11|0', 'bt|1|2|9|0', 'bt|1|4|9|0', 'bt|2|3|7|0', 'bt|4|4|9|2', 'bt|4|9|4|2', 'bt|3|4|9|0',
      // Hierarchie (hi|Form|a|b|c|d)
      'hi|1|2|3|4|0', 'hi|1|10|-2|3|0', 'hi|2|20|3|4|7', 'hi|2|18|2|5|8', 'hi|2|15|2|3|8', 'hi|3|3|0|0|0', 'hi|3|4|9|0|0', 'hi|3|5|-25|0|0', 'hi|4|24|4|2|0', 'hi|5|12|3|4|0', 'hi|3|5|30|0|0', 'hi|4|36|6|3|0', 'hi|5|40|4|3|0', 'hi|2|30|4|2|5', 'hi|5|5|3|2|0', 'hi|4|48|8|2|0',
      // Clips (Einführung und Kontrolle) und Gesamttest, soweit oben nicht schon gesperrt
      'zm|\\tfrac{18}{6}', 'zm|\\sqrt{5}', 'zm|0.25', 'zm|\\tfrac{7}{4}', 'zm|\\tfrac{12}{4}', 'zm|-\\sqrt{16}', 'zm|-\\sqrt{49}', 'zm|\\tfrac{21}{6}', 'zm|0.\\overline{4}', 'zm|\\sqrt{12}',
      'ab|3|2', 'ru|3.85|1', 'ru|12.3449|2', 'ru|99.95|1', 've|\\tfrac{3}{5}|\\tfrac{5}{8}', 've|\\tfrac{5}{8}|\\tfrac{3}{5}',
      'iv|-2|3|0|1', 'st|1|5|8|0', 'st|4|4|9|0', 'st|2|6|3|0', 'st|3|2|5|0', 'st|4|9|4|0', 'st|3|5|8|0',
      'pk|m3|-3|-4|-1', 'pk|m3|-3|-4|-2', 'pk|m|3|-2|0', 'pk|m|2|-2|0', 'pk|m|-1|-2|0', 'bt|2|3|2|0',
      'hi|1|12|-2|5|0', 'hi|4|18|3|2|0',
      'bs|1|2|+|1|4', 'bp|3|4|:|1|2', 'bp|3|4|:|9|8',
      // Brüche: Strich (bs|p1|q1|Zeichen|p2|q2) und Punkt (bp|…)
      'bs|2|3|+|1|4', 'bs|3|4|-|1|6', 'bs|5|6|-|3|4', 'bs|3|8|+|5|12', 'bs|1|4|+|1|6', 'bs|7|12|-|3|8', 'bs|1|2|+|1|3', 'bs|1|2|-|2|3', 'bs|2|3|+|3|4', 'bs|3|4|+|1|6',
      'bp|3|5|*|10|9', 'bp|4|7|:|2|3', 'bp|4|9|*|3|8', 'bp|5|6|:|10|3', 'bp|3|4|:|3|2', 'bp|2|3|:|4|9', 'bp|5|6|:|10|9', 'bp|2|3|*|9|4', 'bp|3|4|*|2|9',
      // Maschinell abgeglichen (node scripts/lp/zahlen-grundoperationen/sperre.mjs --schreiben): jede würfelbare Aufgabe,
      // deren Term oder Zahl wörtlich in Seite, Clips, Gesamttest oder Bewertungspaket steht. Nicht von Hand ändern.
      /* SPERRE-AUTO:ANFANG */
      'ab|17|20', 'ab|1|2', 'ab|1|4', 'ab|27|20', 'ab|2|25', 'ab|2|5', 'ab|3|2', 'ab|3|20',
      'ab|3|4', 'ab|3|5', 'ab|3|8', 'ab|5|8', 'ab|6|25', 'ab|6|5', 'ab|7|20', 'ab|7|40',
      'ab|7|5', 'ab|7|8', 'ab|9|20', 'bp|1|3|*|3|4', 'bp|1|6|:|1|2', 'bp|2|3|*|1|4', 'bp|2|3|*|4|9', 'bp|2|3|*|9|4',
      'bp|2|3|:|4|9', 'bp|3|4|*|1|2', 'bp|3|4|*|8|9', 'bp|3|4|:|1|2', 'bp|3|4|:|9|8', 'bp|3|5|*|10|9', 'bp|4|7|*|3|2', 'bp|4|7|:|2|3',
      'bp|4|9|*|3|8', 'bp|5|6|*|3|10', 'bp|5|6|*|3|4', 'bp|5|6|:|10|3', 'bs|1|2|+|1|3', 'bs|1|2|+|1|4', 'bs|1|2|-|2|3', 'bs|1|3|+|1|6',
      'bs|2|3|+|1|4', 'bs|2|3|-|1|6', 'bs|3|4|-|1|6', 'bs|3|8|+|5|12', 'bs|4|9|-|1|2', 'bs|5|6|-|3|4', 'bs|7|12|-|3|8', 'bt|1|2|9|0',
      'bt|1|3|11|0', 'bt|1|3|8|0', 'bt|2|2|5|0', 'bt|2|3|2|0', 'bt|2|6|2|0', 'bt|3|4|9|0', 'hi|1|10|-2|3|0', 'hi|1|12|-2|5|0',
      'hi|1|2|3|4|0', 'hi|1|6|7|3|0', 'hi|2|15|2|3|8', 'hi|2|18|2|5|8', 'hi|2|20|3|4|7', 'hi|3|5|30|0|0', 'hi|3|6|15|0|0', 'hi|4|18|3|2|0',
      'hi|4|24|4|2|0', 'hi|4|36|6|3|0', 'hi|4|8|4|2|0', 'hi|5|40|4|3|0', 'iv|-1.5|4|0|1', 'iv|-1.5|4|1|0', 'iv|-1.5|4|1|1', 'iv|-1|3|1|0',
      'iv|-2|3|0|1', 'iv|-2|3|1|0', 'iv|-2|3|1|1', 'iv|-2|4|0|1', 'iv|-2|4|1|0', 'iv|-3|2|0|1', 'iv|-3|4|0|1', 'iv|-4|1|1|0',
      'iv|-4|2|0|0', 'iv|-5|-1|1|0', 'iv|0|1|0|0', 'iv|2|5|1|0', 'iv|2|5|1|1', 'iv|3|4|0|0', 'pk|d|-36|-4|0', 'pk|d|-48|-8|0',
      'pk|m3|-2|-3|-4', 'pk|m3|-2|-3|-5', 'pk|m|-2|-3|0', 'pk|m|-3|-3|0', 'pk|m|-3|-4|0', 'pk|m|-3|-5|0', 'pk|m|-4|-2|0', 'pk|m|-4|-6|0',
      'pk|m|-5|-5|0', 'pk|m|-7|6|0', 'pk|m|2|-2|0', 'pk|m|2|-3|0', 'pk|m|2|-5|0', 'pk|m|3|-2|0', 'pk|m|3|-3|0', 'pk|m|3|-4|0',
      'pk|m|4|-3|0', 'pk|m|9|-2|0', 'ru|-0.015|1', 'ru|-0.015|2', 'ru|-0.048|1', 'ru|-0.048|2', 'ru|-0.052|1', 'ru|-0.052|2',
      'ru|-0.08|0', 'ru|-0.08|1', 'ru|-0.25|0', 'ru|-0.25|1', 'ru|-0.33|0', 'ru|-0.33|1', 'ru|-0.375|1', 'ru|-0.375|2',
      'ru|-0.3|0', 'ru|-0.45|0', 'ru|-0.45|1', 'ru|-0.58|0', 'ru|-0.58|1', 'ru|-0.5|0', 'ru|-0.66|0', 'ru|-0.66|1',
      'ru|-1.0|0', 'ru|-1.1|0', 'ru|-1.2|0', 'ru|-1.4142|2', 'ru|-1.4|0', 'ru|-12.3449|2', 'ru|-12.345|1', 'ru|-12.345|2',
      'ru|-12.34|0', 'ru|-12.34|1', 'ru|-12.35|0', 'ru|-12.35|1', 'ru|-19.96|0', 'ru|-19.96|1', 'ru|-19.9|0', 'ru|-2.11|0',
      'ru|-2.11|1', 'ru|-2.449|1', 'ru|-2.449|2', 'ru|-2.45|0', 'ru|-2.45|1', 'ru|-2.475|1', 'ru|-2.475|2', 'ru|-2.48|0',
      'ru|-2.48|1', 'ru|-2.4|0', 'ru|-2.5|0', 'ru|-2.675|1', 'ru|-2.675|2', 'ru|-2.68|0', 'ru|-2.68|1', 'ru|-20.0|0',
      'ru|-24.12|0', 'ru|-24.12|1', 'ru|-3.14|0', 'ru|-3.14|1', 'ru|-3.849|1', 'ru|-3.849|2', 'ru|-3.8|0', 'ru|-37.5|0',
      'ru|-4.3651|2', 'ru|-4.37|0', 'ru|-4.37|1', 'ru|-6.348|1', 'ru|-6.348|2', 'ru|-6.35|0', 'ru|-6.35|1', 'ru|-6.3|0',
      'ru|-6.4|0', 'ru|-7.25|0', 'ru|-7.25|1', 'ru|-7.3|0', 'ru|0.015|1', 'ru|0.015|2', 'ru|0.048|1', 'ru|0.048|2',
      'ru|0.052|1', 'ru|0.052|2', 'ru|0.08|0', 'ru|0.08|1', 'ru|0.25|0', 'ru|0.25|1', 'ru|0.33|0', 'ru|0.33|1',
      'ru|0.375|1', 'ru|0.375|2', 'ru|0.3|0', 'ru|0.45|0', 'ru|0.45|1', 'ru|0.58|0', 'ru|0.58|1', 'ru|0.5|0',
      'ru|0.66|0', 'ru|0.66|1', 'ru|1.0|0', 'ru|1.1|0', 'ru|1.2|0', 'ru|1.4142|2', 'ru|1.4|0', 'ru|12.3449|2',
      'ru|12.345|1', 'ru|12.345|2', 'ru|12.34|0', 'ru|12.34|1', 'ru|12.35|0', 'ru|12.35|1', 'ru|19.96|0', 'ru|19.96|1',
      'ru|19.9|0', 'ru|2.11|0', 'ru|2.11|1', 'ru|2.449|1', 'ru|2.449|2', 'ru|2.45|0', 'ru|2.45|1', 'ru|2.475|1',
      'ru|2.475|2', 'ru|2.48|0', 'ru|2.48|1', 'ru|2.4|0', 'ru|2.5|0', 'ru|2.675|1', 'ru|2.675|2', 'ru|2.68|0',
      'ru|2.68|1', 'ru|20.0|0', 'ru|24.12|0', 'ru|24.12|1', 'ru|3.14|0', 'ru|3.14|1', 'ru|3.849|1', 'ru|3.849|2',
      'ru|3.8|0', 'ru|37.5|0', 'ru|4.3651|2', 'ru|4.37|0', 'ru|4.37|1', 'ru|6.348|1', 'ru|6.348|2', 'ru|6.35|0',
      'ru|6.35|1', 'ru|6.3|0', 'ru|6.4|0', 'ru|7.25|0', 'ru|7.25|1', 'ru|7.3|0', 'st|1|4|4|0', 'st|1|5|8|0',
      'st|1|7|12|0', 'st|2|3|7|0', 'st|2|4|6|0', 'st|2|4|7|0', 'st|2|5|2|0', 'st|2|6|3|0', 'st|2|7|2|0', 'st|2|9|4|0',
      'st|3|2|5|0', 'st|3|3|2|0', 'st|3|3|5|0', 'st|3|4|6|0', 'st|3|5|8|0', 'st|3|6|2|0', 'st|3|6|9|0', 'st|4|12|15|0',
      'st|4|2|5|0', 'st|4|3|7|0', 'st|4|4|9|0', 'st|4|8|5|0', 'st|4|8|6|0', 'st|4|9|4|0', 'st|5|10|12|0', 'st|5|10|15|0',
      'st|5|12|20|0', 'st|5|2|3|0', 'st|5|2|5|0', 'st|5|2|9|0', 'st|5|3|11|0', 'st|5|3|5|0', 'st|5|3|8|0', 'st|5|4|6|0',
      'st|5|4|7|0', 'st|5|4|9|0', 'st|5|5|8|0', 'st|5|6|8|0', 'st|5|6|9|0', 'st|5|7|12|0', 'st|5|9|12|0', 'um|17|20',
      'um|1|2', 'um|1|4', 'um|27|20', 'um|2|25', 'um|2|5', 'um|3|2', 'um|3|20', 'um|3|4',
      'um|3|5', 'um|3|8', 'um|5|8', 'um|6|25', 'um|6|5', 'um|7|20', 'um|7|5', 'um|7|8',
      'um|8|5', 'um|9|20', 've|-0.66|-\\tfrac{2}{3}', 've|-3.02|-3.2', 've|-3.2|-3.02', 've|-\\tfrac{2}{3}|-0.66', 've|0.25|\\tfrac{1}{4}', 've|0.4|\\tfrac{2}{5}',
      've|0.55|\\tfrac{5}{9}', 've|0.66|\\tfrac{2}{3}', 've|0.6|\\tfrac{3}{5}', 've|0.75|\\tfrac{3}{4}', 've|\\tfrac{11}{12}|\\tfrac{1}{3}', 've|\\tfrac{11}{12}|\\tfrac{1}{4}', 've|\\tfrac{11}{12}|\\tfrac{1}{6}', 've|\\tfrac{11}{12}|\\tfrac{2}{3}',
      've|\\tfrac{11}{12}|\\tfrac{3}{4}', 've|\\tfrac{11}{12}|\\tfrac{3}{8}', 've|\\tfrac{14}{18}|\\tfrac{7}{9}', 've|\\tfrac{14}{24}|\\tfrac{7}{12}', 've|\\tfrac{15}{18}|\\tfrac{5}{6}', 've|\\tfrac{15}{24}|\\tfrac{5}{8}', 've|\\tfrac{1}{2}|\\tfrac{1}{3}', 've|\\tfrac{1}{2}|\\tfrac{1}{4}',
      've|\\tfrac{1}{2}|\\tfrac{1}{6}', 've|\\tfrac{1}{2}|\\tfrac{2}{3}', 've|\\tfrac{1}{2}|\\tfrac{2}{4}', 've|\\tfrac{1}{2}|\\tfrac{2}{5}', 've|\\tfrac{1}{2}|\\tfrac{3}{4}', 've|\\tfrac{1}{2}|\\tfrac{3}{6}', 've|\\tfrac{1}{2}|\\tfrac{4}{9}', 've|\\tfrac{1}{2}|\\tfrac{5}{6}',
      've|\\tfrac{1}{2}|\\tfrac{5}{8}', 've|\\tfrac{1}{3}|\\tfrac{11}{12}', 've|\\tfrac{1}{3}|\\tfrac{1}{2}', 've|\\tfrac{1}{3}|\\tfrac{1}{4}', 've|\\tfrac{1}{3}|\\tfrac{1}{6}', 've|\\tfrac{1}{3}|\\tfrac{2}{5}', 've|\\tfrac{1}{3}|\\tfrac{2}{6}', 've|\\tfrac{1}{3}|\\tfrac{2}{9}',
      've|\\tfrac{1}{3}|\\tfrac{3}{4}', 've|\\tfrac{1}{3}|\\tfrac{3}{8}', 've|\\tfrac{1}{3}|\\tfrac{5}{6}', 've|\\tfrac{1}{3}|\\tfrac{5}{8}', 've|\\tfrac{1}{3}|\\tfrac{7}{12}', 've|\\tfrac{1}{3}|\\tfrac{7}{9}', 've|\\tfrac{1}{4}|0.25', 've|\\tfrac{1}{4}|\\tfrac{11}{12}',
      've|\\tfrac{1}{4}|\\tfrac{1}{2}', 've|\\tfrac{1}{4}|\\tfrac{1}{3}', 've|\\tfrac{1}{4}|\\tfrac{1}{6}', 've|\\tfrac{1}{4}|\\tfrac{2}{3}', 've|\\tfrac{1}{4}|\\tfrac{3}{10}', 've|\\tfrac{1}{4}|\\tfrac{3}{12}', 've|\\tfrac{1}{4}|\\tfrac{3}{5}', 've|\\tfrac{1}{4}|\\tfrac{3}{8}',
      've|\\tfrac{1}{4}|\\tfrac{4}{7}', 've|\\tfrac{1}{4}|\\tfrac{5}{6}', 've|\\tfrac{1}{4}|\\tfrac{5}{8}', 've|\\tfrac{1}{4}|\\tfrac{7}{12}', 've|\\tfrac{1}{6}|\\tfrac{11}{12}', 've|\\tfrac{1}{6}|\\tfrac{1}{2}', 've|\\tfrac{1}{6}|\\tfrac{1}{3}', 've|\\tfrac{1}{6}|\\tfrac{1}{4}',
      've|\\tfrac{1}{6}|\\tfrac{2}{12}', 've|\\tfrac{1}{6}|\\tfrac{2}{3}', 've|\\tfrac{1}{6}|\\tfrac{2}{9}', 've|\\tfrac{1}{6}|\\tfrac{3}{10}', 've|\\tfrac{1}{6}|\\tfrac{3}{4}', 've|\\tfrac{1}{6}|\\tfrac{5}{8}', 've|\\tfrac{1}{6}|\\tfrac{7}{12}', 've|\\tfrac{2}{12}|\\tfrac{1}{6}',
      've|\\tfrac{2}{3}|0.66', 've|\\tfrac{2}{3}|\\tfrac{11}{12}', 've|\\tfrac{2}{3}|\\tfrac{1}{2}', 've|\\tfrac{2}{3}|\\tfrac{1}{4}', 've|\\tfrac{2}{3}|\\tfrac{1}{6}', 've|\\tfrac{2}{3}|\\tfrac{3}{4}', 've|\\tfrac{2}{3}|\\tfrac{3}{5}', 've|\\tfrac{2}{3}|\\tfrac{3}{8}',
      've|\\tfrac{2}{3}|\\tfrac{4}{6}', 've|\\tfrac{2}{3}|\\tfrac{4}{7}', 've|\\tfrac{2}{3}|\\tfrac{4}{9}', 've|\\tfrac{2}{3}|\\tfrac{5}{6}', 've|\\tfrac{2}{3}|\\tfrac{5}{8}', 've|\\tfrac{2}{3}|\\tfrac{5}{9}', 've|\\tfrac{2}{3}|\\tfrac{6}{7}', 've|\\tfrac{2}{3}|\\tfrac{7}{12}',
      've|\\tfrac{2}{3}|\\tfrac{8}{9}', 've|\\tfrac{2}{4}|\\tfrac{1}{2}', 've|\\tfrac{2}{5}|0.4', 've|\\tfrac{2}{5}|\\tfrac{1}{2}', 've|\\tfrac{2}{5}|\\tfrac{1}{3}', 've|\\tfrac{2}{5}|\\tfrac{5}{6}', 've|\\tfrac{2}{6}|\\tfrac{1}{3}', 've|\\tfrac{2}{9}|\\tfrac{1}{3}',
      've|\\tfrac{2}{9}|\\tfrac{1}{6}', 've|\\tfrac{3}{10}|\\tfrac{1}{4}', 've|\\tfrac{3}{10}|\\tfrac{1}{6}', 've|\\tfrac{3}{10}|\\tfrac{5}{6}', 've|\\tfrac{3}{12}|\\tfrac{1}{4}', 've|\\tfrac{3}{4}|0.75', 've|\\tfrac{3}{4}|\\tfrac{11}{12}', 've|\\tfrac{3}{4}|\\tfrac{1}{2}',
      've|\\tfrac{3}{4}|\\tfrac{1}{3}', 've|\\tfrac{3}{4}|\\tfrac{1}{6}', 've|\\tfrac{3}{4}|\\tfrac{2}{3}', 've|\\tfrac{3}{4}|\\tfrac{3}{8}', 've|\\tfrac{3}{4}|\\tfrac{5}{12}', 've|\\tfrac{3}{4}|\\tfrac{5}{6}', 've|\\tfrac{3}{4}|\\tfrac{5}{8}', 've|\\tfrac{3}{4}|\\tfrac{7}{12}',
      've|\\tfrac{3}{4}|\\tfrac{8}{9}', 've|\\tfrac{3}{4}|\\tfrac{9}{12}', 've|\\tfrac{3}{5}|0.6', 've|\\tfrac{3}{5}|\\tfrac{1}{4}', 've|\\tfrac{3}{5}|\\tfrac{2}{3}', 've|\\tfrac{3}{5}|\\tfrac{4}{7}', 've|\\tfrac{3}{5}|\\tfrac{5}{12}', 've|\\tfrac{3}{5}|\\tfrac{5}{8}',
      've|\\tfrac{3}{5}|\\tfrac{6}{10}', 've|\\tfrac{3}{5}|\\tfrac{9}{15}', 've|\\tfrac{3}{6}|\\tfrac{1}{2}', 've|\\tfrac{3}{8}|\\tfrac{11}{12}', 've|\\tfrac{3}{8}|\\tfrac{1}{3}', 've|\\tfrac{3}{8}|\\tfrac{1}{4}', 've|\\tfrac{3}{8}|\\tfrac{2}{3}', 've|\\tfrac{3}{8}|\\tfrac{3}{4}',
      've|\\tfrac{3}{8}|\\tfrac{4}{9}', 've|\\tfrac{3}{8}|\\tfrac{5}{12}', 've|\\tfrac{3}{8}|\\tfrac{5}{6}', 've|\\tfrac{3}{8}|\\tfrac{7}{12}', 've|\\tfrac{4}{6}|\\tfrac{2}{3}', 've|\\tfrac{4}{7}|\\tfrac{1}{4}', 've|\\tfrac{4}{7}|\\tfrac{2}{3}', 've|\\tfrac{4}{7}|\\tfrac{3}{5}',
      've|\\tfrac{4}{9}|\\tfrac{1}{2}', 've|\\tfrac{4}{9}|\\tfrac{2}{3}', 've|\\tfrac{4}{9}|\\tfrac{3}{8}', 've|\\tfrac{4}{9}|\\tfrac{5}{6}', 've|\\tfrac{5}{12}|\\tfrac{3}{4}', 've|\\tfrac{5}{12}|\\tfrac{3}{5}', 've|\\tfrac{5}{12}|\\tfrac{3}{8}', 've|\\tfrac{5}{12}|\\tfrac{5}{6}',
      've|\\tfrac{5}{6}|\\tfrac{15}{18}', 've|\\tfrac{5}{6}|\\tfrac{1}{2}', 've|\\tfrac{5}{6}|\\tfrac{1}{3}', 've|\\tfrac{5}{6}|\\tfrac{1}{4}', 've|\\tfrac{5}{6}|\\tfrac{2}{3}', 've|\\tfrac{5}{6}|\\tfrac{2}{5}', 've|\\tfrac{5}{6}|\\tfrac{3}{10}', 've|\\tfrac{5}{6}|\\tfrac{3}{4}',
      've|\\tfrac{5}{6}|\\tfrac{3}{8}', 've|\\tfrac{5}{6}|\\tfrac{4}{9}', 've|\\tfrac{5}{6}|\\tfrac{5}{12}', 've|\\tfrac{5}{6}|\\tfrac{5}{8}', 've|\\tfrac{5}{6}|\\tfrac{7}{9}', 've|\\tfrac{5}{8}|\\tfrac{15}{24}', 've|\\tfrac{5}{8}|\\tfrac{1}{2}', 've|\\tfrac{5}{8}|\\tfrac{1}{3}',
      've|\\tfrac{5}{8}|\\tfrac{1}{4}', 've|\\tfrac{5}{8}|\\tfrac{1}{6}', 've|\\tfrac{5}{8}|\\tfrac{2}{3}', 've|\\tfrac{5}{8}|\\tfrac{3}{4}', 've|\\tfrac{5}{8}|\\tfrac{3}{5}', 've|\\tfrac{5}{8}|\\tfrac{5}{6}', 've|\\tfrac{5}{9}|0.55', 've|\\tfrac{5}{9}|\\tfrac{2}{3}',
      've|\\tfrac{6}{10}|\\tfrac{3}{5}', 've|\\tfrac{6}{7}|\\tfrac{2}{3}', 've|\\tfrac{7}{12}|\\tfrac{14}{24}', 've|\\tfrac{7}{12}|\\tfrac{1}{3}', 've|\\tfrac{7}{12}|\\tfrac{1}{4}', 've|\\tfrac{7}{12}|\\tfrac{1}{6}', 've|\\tfrac{7}{12}|\\tfrac{2}{3}', 've|\\tfrac{7}{12}|\\tfrac{3}{4}',
      've|\\tfrac{7}{12}|\\tfrac{3}{8}', 've|\\tfrac{7}{9}|\\tfrac{14}{18}', 've|\\tfrac{7}{9}|\\tfrac{1}{3}', 've|\\tfrac{7}{9}|\\tfrac{5}{6}', 've|\\tfrac{8}{9}|\\tfrac{2}{3}', 've|\\tfrac{8}{9}|\\tfrac{3}{4}', 've|\\tfrac{9}{12}|\\tfrac{3}{4}', 've|\\tfrac{9}{15}|\\tfrac{3}{5}',
      'zm|-0.12', 'zm|-0.13', 'zm|-0.3', 'zm|-0.36', 'zm|-0.42', 'zm|-0.45', 'zm|-0.5', 'zm|-0.66',
      'zm|-0.7', 'zm|-0.8', 'zm|-1.5', 'zm|-2.48', 'zm|-2.5', 'zm|-3.02', 'zm|-3.2', 'zm|-3.5',
      'zm|-3.6', 'zm|-3.9', 'zm|-\\sqrt{16}', 'zm|-\\sqrt{25}', 'zm|-\\sqrt{49}', 'zm|-\\tfrac{1}{3}', 'zm|-\\tfrac{1}{6}', 'zm|-\\tfrac{2}{3}',
      'zm|-\\tfrac{7}{2}', 'zm|0.08', 'zm|0.1', 'zm|0.12', 'zm|0.13', 'zm|0.15', 'zm|0.2', 'zm|0.24',
      'zm|0.25', 'zm|0.3', 'zm|0.33', 'zm|0.35', 'zm|0.36', 'zm|0.4', 'zm|0.42', 'zm|0.45',
      'zm|0.5', 'zm|0.55', 'zm|0.58', 'zm|0.6', 'zm|0.65', 'zm|0.66', 'zm|0.67', 'zm|0.7',
      'zm|0.75', 'zm|0.78', 'zm|0.8', 'zm|0.85', 'zm|0.\\overline{2}', 'zm|0.\\overline{3}', 'zm|0.\\overline{4}', 'zm|0.\\overline{6}',
      'zm|1.1', 'zm|1.14', 'zm|1.2', 'zm|1.35', 'zm|1.4', 'zm|1.5', 'zm|1.6', 'zm|1.67',
      'zm|1.75', 'zm|1.76', 'zm|1.8', 'zm|2.11', 'zm|2.2', 'zm|2.4', 'zm|2.45', 'zm|2.48',
      'zm|2.5', 'zm|2.68', 'zm|3.02', 'zm|3.14', 'zm|3.2', 'zm|3.46', 'zm|3.5', 'zm|3.6',
      'zm|3.8', 'zm|3.85', 'zm|3.9', 'zm|\\pi', 'zm|\\sqrt{10}', 'zm|\\sqrt{12}', 'zm|\\sqrt{16}', 'zm|\\sqrt{20}',
      'zm|\\sqrt{25}', 'zm|\\sqrt{2}', 'zm|\\sqrt{36}', 'zm|\\sqrt{49}', 'zm|\\sqrt{5}', 'zm|\\sqrt{64}', 'zm|\\sqrt{9}', 'zm|\\tfrac{10}{3}',
      'zm|\\tfrac{10}{5}', 'zm|\\tfrac{10}{9}', 'zm|\\tfrac{11}{12}', 'zm|\\tfrac{12}{4}', 'zm|\\tfrac{12}{5}', 'zm|\\tfrac{15}{3}', 'zm|\\tfrac{16}{3}', 'zm|\\tfrac{18}{6}',
      'zm|\\tfrac{1}{12}', 'zm|\\tfrac{1}{2}', 'zm|\\tfrac{1}{3}', 'zm|\\tfrac{1}{4}', 'zm|\\tfrac{1}{6}', 'zm|\\tfrac{2}{2}', 'zm|\\tfrac{2}{3}', 'zm|\\tfrac{2}{5}',
      'zm|\\tfrac{2}{9}', 'zm|\\tfrac{3}{10}', 'zm|\\tfrac{3}{2}', 'zm|\\tfrac{3}{4}', 'zm|\\tfrac{3}{5}', 'zm|\\tfrac{3}{8}', 'zm|\\tfrac{4}{11}', 'zm|\\tfrac{4}{3}',
      'zm|\\tfrac{4}{4}', 'zm|\\tfrac{4}{7}', 'zm|\\tfrac{4}{9}', 'zm|\\tfrac{5}{12}', 'zm|\\tfrac{5}{6}', 'zm|\\tfrac{5}{8}', 'zm|\\tfrac{5}{9}', 'zm|\\tfrac{6}{7}',
      'zm|\\tfrac{7}{12}', 'zm|\\tfrac{7}{2}', 'zm|\\tfrac{7}{4}', 'zm|\\tfrac{7}{5}', 'zm|\\tfrac{7}{8}', 'zm|\\tfrac{7}{9}', 'zm|\\tfrac{8}{5}', 'zm|\\tfrac{8}{9}',
      'zm|\\tfrac{9}{3}', 'zm|\\tfrac{9}{4}', 'zm|\\tfrac{9}{5}', 'zm|\\tfrac{9}{8}',
      /* SPERRE-AUTO:ENDE */
      'ende'
    ];
    function gesperrt(T, A){ return T.schl && SPERRE.indexOf(T.schl(A)) >= 0; }

    /* Eine Zahl zum Einordnen: Text, kleinste Menge und die Vereinfachung, die sie zeigt. */
    function zahlZumEinordnen(){
      var art = zufall(['nat', 'neg', 'neg', 'bruchganz', 'bruchganz', 'bruch', 'bruch', 'dez', 'dez', 'per', 'wq', 'wq', 'wn', 'wn', 'pi']), v = Math.random() < 0.5 ? 1 : -1, n, d, k, g;
      if (art === 'nat'){ n = zufallG(0, 60); return { tex: String(n), m: 'N', weg: n === 0 ? '0 \\in \\mathbb{N}' : n + ' \\in \\mathbb{N}', grund: n === 0 ? 'Die Null gehört hier zu \\(\\mathbb{N}\\).' : 'Mit \\(' + n + '\\) kann man zählen: eine natürliche Zahl.' }; }
      if (art === 'neg'){ n = zufallG(1, 40); return { tex: '-' + n, m: 'Z', weg: '-' + n + ' \\in \\mathbb{Z}', grund: '\\(-' + n + '\\) ist negativ, aber ohne Bruchteil: eine ganze Zahl.' }; }
      if (art === 'bruchganz'){ d = zufallG(2, 9); k = zufallG(1, 9);
        return { tex: (v < 0 ? '-' : '') + '\\tfrac{' + (k * d) + '}{' + d + '}', m: v < 0 ? 'Z' : 'N', weg: (v < 0 ? '-' : '') + '\\tfrac{' + (k * d) + '}{' + d + '} = ' + (v * k) + ' \\in ' + MN[v < 0 ? 'Z' : 'N'],
          grund: 'Kürze zuerst: \\(' + (k * d) + ' : ' + d + ' = ' + k + '\\). Der Bruch ist die ganze Zahl \\(' + (v * k) + '\\).' }; }
      if (art === 'bruch'){ do { d = zufallG(2, 12); n = zufallG(1, 23); } while (ggT(n, d) !== 1);
        return { tex: (v < 0 ? '-' : '') + '\\tfrac{' + n + '}{' + d + '}', m: 'Q', weg: (v < 0 ? '-' : '') + '\\tfrac{' + n + '}{' + d + '} \\in \\mathbb{Q}', grund: 'Der Bruch lässt sich nicht zu einer ganzen Zahl kürzen: \\(' + n + '\\) ist kein Vielfaches von \\(' + d + '\\).' }; }
      if (art === 'dez'){ d = zufall([10, 100]); do { n = zufallG(1, 4 * d); } while (n % d === 0); g = ggT(n, d);
        return { tex: (v < 0 ? '-' : '') + String(n / d), m: 'Q', weg: (v < 0 ? '-' : '') + (n / d) + ' = ' + (v < 0 ? '-' : '') + '\\tfrac{' + (n / g) + '}{' + (d / g) + '} \\in \\mathbb{Q}',
          grund: 'Eine abbrechende Dezimalzahl ist ein Bruch: \\(' + (n / d) + ' = \\tfrac{' + n + '}{' + d + '}\\).' }; }
      if (art === 'per'){ n = zufallG(1, 8); g = ggT(n, 9);
        return { tex: '0.\\overline{' + n + '}', m: 'Q', weg: '0.\\overline{' + n + '} = \\tfrac{' + (n / g) + '}{' + (9 / g) + '} \\in \\mathbb{Q}', grund: 'Eine periodische Dezimalzahl ist ein Bruch: \\(0.\\overline{' + n + '} = \\tfrac{' + (n / g) + '}{' + (9 / g) + '}\\).' }; }
      if (art === 'wq'){ k = zufallG(2, 12);
        return { tex: (v < 0 ? '-' : '') + '\\sqrt{' + (k * k) + '}', m: v < 0 ? 'Z' : 'N', weg: (v < 0 ? '-' : '') + '\\sqrt{' + (k * k) + '} = ' + (v * k) + ' \\in ' + MN[v < 0 ? 'Z' : 'N'],
          grund: 'Zieh zuerst die Wurzel: \\(\\sqrt{' + (k * k) + '} = ' + k + '\\), denn \\(' + k + ' \\cdot ' + k + ' = ' + (k * k) + '\\).' }; }
      if (art === 'wn'){ n = zufall([2, 3, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 17, 20]);
        return { tex: '\\sqrt{' + n + '}', m: 'R', weg: '\\sqrt{' + n + '} \\approx ' + (Math.floor(Math.sqrt(n) * 1000) / 1000).toFixed(3) + '\\ldots \\in \\mathbb{R} \\text{ (irrational)}', grund: '\\(' + n + '\\) ist keine Quadratzahl: \\(\\sqrt{' + n + '}\\) ist irrational, also kein Bruch ganzer Zahlen.' }; }
      return { tex: (v < 0 ? '-' : '') + '\\pi', m: 'R', weg: (v < 0 ? '-' : '') + '\\pi \\approx ' + (v < 0 ? '-' : '') + '3.14159\\ldots \\in \\mathbb{R} \\text{ (irrational)}', grund: '\\(\\pi\\) ist irrational: Die Dezimalzahl bricht nie ab und wird nie periodisch.' };
    }
    var RANG = { N: 0, Z: 1, Q: 2, R: 3 }, NAME = { N: 'natürliche', Z: 'ganze', Q: 'rationale', R: 'reelle' };

    function bruchPruefen(e, n, d){     // Eingabe z/n gegen den gekürzten Bruch n/d (d > 0): null, 'kuerzen', 'null' oder 'falsch'
      if (gl(e.n, 0)) return 'null';
      var ez = e.z, en = e.n; if (en < 0){ ez = -ez; en = -en; }
      if (!gl(ez * d, en * n)) return 'falsch';
      if (!gl(ez, Math.round(ez)) || !gl(en, Math.round(en))) return 'kuerzen';
      return ggT(Math.round(ez), Math.round(en)) === 1 ? null : 'kuerzen';
    }
    function kgV(a, b){ return a * b / ggT(a, b); }
    function echterBruch(nenner){ var q, p; do { q = zufall(nenner); p = zufallG(1, q - 1); } while (ggT(p, q) !== 1); return [p, q]; }

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      'kleinste-menge': { felder: ['m'], muster: 'kleinste Menge: {m:ℕ|ℤ|ℚ|ℝ}', schl: function(A){ return 'zm|' + A.tex; },
        neu: function(){ var Z = zahlZumEinordnen(); Z.m = MU[Z.m]; Z.kurz = Object.keys(MU).filter(function(k){ return MU[k] === Z.m; })[0];
          Z.text = 'Welche ist die kleinste der Mengen \\(\\mathbb{N}, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}\\), in der \\(' + Z.tex + '\\) liegt?'; return Z; },
        fehler: function(A){ return ['ℕ', 'ℤ', 'ℚ', 'ℝ'].filter(function(m){ return m !== A.m; }).map(function(m){
          return [{ m: m }, RANG[Object.keys(MU).filter(function(k){ return MU[k] === m; })[0]] > RANG[A.kurz] ? 'kleinste' : 'liegt nicht']; }); },
        pruefen: function(A, e){
          if (e.m === A.m) return null;
          var k = Object.keys(MU).filter(function(q){ return MU[q] === e.m; })[0];
          if (RANG[k] > RANG[A.kurz]) return 'Die Zahl liegt in \\(' + MN[k] + '\\), aber gefragt ist die kleinste Menge. ' + A.grund;
          return 'Die Zahl liegt nicht in \\(' + MN[k] + '\\). ' + A.grund; },
        loesung: function(A){ return A.weg; } },

      'wie-viele': { felder: ['n'], muster: 'in {n} der vier Mengen', schl: function(A){ return 'zm|' + A.tex; },
        neu: function(){ var Z = zahlZumEinordnen(); Z.n = 4 - RANG[Z.m];
          Z.text = 'In wie vielen der vier Mengen \\(\\mathbb{N}, \\mathbb{Z}, \\mathbb{Q}, \\mathbb{R}\\) liegt \\(' + Z.tex + '\\)?'; return Z; },
        fehler: function(A){ var f = []; if (A.n > 1) f.push([{ n: '1' }, 'nicht nur']); f.push([{ n: String(A.n === 4 ? 3 : A.n + 1) }, 'kleinste Menge']); f.push([{ n: '7' }, 'zwischen']); return f; },
        pruefen: function(A, e){
          if (gl(e.n, A.n)) return null;
          if (!(e.n >= 0 && e.n <= 4)) return 'Es gibt vier Mengen: Die Antwort liegt zwischen \\(0\\) und \\(4\\).';
          if (gl(e.n, 1) && A.n > 1) return 'Gezählt werden alle Mengen, nicht nur die kleinste: Jede Menge steckt in der nächstgrösseren, \\(\\mathbb{N} \\subset \\mathbb{Z} \\subset \\mathbb{Q} \\subset \\mathbb{R}\\).';
          return 'Bestimme zuerst die kleinste Menge, in der die Zahl liegt. ' + A.grund + ' Von dort an zählt jede grössere Menge mit.'; },
        loesung: function(A){ return A.weg + ';\\ \\text{also in } ' + A.n + (A.n === 1 ? ' \\text{ Menge}' : ' \\text{ Mengen}'); } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      'umwandeln': { felder: ['dez', 'proz'], muster: 'Dezimalzahl {dez}; Prozent {proz} %', schl: function(A){ return 'um|' + A.p + '|' + A.q; },
        neu: function(){ var q, p; do { q = zufall([2, 4, 5, 8, 10, 20, 25, 50]); p = zufallG(1, Math.floor(1.6 * q)); } while (ggT(p, q) !== 1 || q === 1 || p === q);
          return { p: p, q: q, dez: p / q, proz: 100 * p / q, text: 'Schreib \\(\\tfrac{' + p + '}{' + q + '}\\) als Dezimalzahl und in Prozent.' }; },
        fehler: function(A){ var f = [[{ dez: zT(A.dez), proz: zT(A.dez) }, 'mal 100']];
          if (!gl(A.q / A.p, A.dez)) f.push([{ dez: zT(A.q / A.p), proz: zT(A.proz) }, 'nicht umgekehrt']);
          f.push([{ dez: zT(A.dez), proz: zT(A.dez * 10) }, 'zwei Stellen']); return f; },
        pruefen: function(A, e){
          var r = [];
          if (!gl(e.dez, A.dez)) r.push(gl(e.dez, A.q / A.p) ? 'Der Bruchstrich heisst «geteilt durch»: Zähler durch Nenner, nicht umgekehrt, also \\(' + A.p + ' : ' + A.q + '\\).'
            : gl(e.dez, A.proz) ? 'Das ist der Prozentwert. Die Dezimalzahl ist \\(' + A.p + ' : ' + A.q + '\\).'
            : 'Dezimalzahl: Teile den Zähler durch den Nenner, \\(' + A.p + ' : ' + A.q + '\\) — oder erweitere auf Zehntel, Hundertstel oder Tausendstel.');
          if (!gl(e.proz, A.proz)) r.push(gl(e.proz, A.dez) ? 'Prozent heisst Hundertstel: Für den Prozentwert die Dezimalzahl mal 100 nehmen.'
            : gl(e.proz, A.dez * 10) || gl(e.proz, A.dez * 1000) ? 'Mal \\(100\\) rückt den Dezimalpunkt um genau zwei Stellen nach rechts.'
            : gl(e.dez, A.dez) ? 'Die Dezimalzahl stimmt. Prozent: Dezimalzahl mal \\(100\\).' : 'Prozent: Dezimalzahl mal \\(100\\).');
          return r.length ? r.join(' ') : null; },
        loesung: function(A){ return '\\tfrac{' + A.p + '}{' + A.q + '} = ' + A.p + ' : ' + A.q + ' = ' + zT(A.dez) + ' = ' + zT(A.proz) + '\\,\\%'; } },

      'als-bruch': { felder: ['z', 'n'], muster: 'Zähler {z} / Nenner {n}', schl: function(A){ return 'ab|' + A.z + '|' + A.n; },
        neu: function(){ var art = zufall(['dez', 'dez', 'proz']), q, p;
          do { q = zufall(art === 'proz' ? [2, 4, 5, 20, 25, 50] : [2, 4, 5, 8, 20, 25, 40, 50]); p = zufallG(1, Math.floor(1.5 * q)); } while (ggT(p, q) !== 1 || p === q);
          var dez = p / q, s = String(dez), k = s.indexOf('.') < 0 ? 0 : s.length - s.indexOf('.') - 1;
          var A = { art: art, z: p, n: q, dez: dez, k: k };
          if (art === 'proz'){ A.roh = [100 * p / q, 100]; A.text = 'Schreib \\(' + zT(100 * p / q) + '\\,\\%\\) als gekürzten Bruch.'; }
          else { A.roh = [Math.round(dez * Math.pow(10, k)), Math.pow(10, k)]; A.text = 'Schreib \\(' + s + '\\) als gekürzten Bruch.'; }
          return A; },
        fehler: function(A){ return [[{ z: String(A.roh[0]), n: String(A.roh[1]) }, 'noch nicht gekürzt'], [{ z: String(A.roh[0]), n: String(A.roh[1] * 10) }, A.art === 'proz' ? 'Hundertstel' : 'Nachkommastellen'],
          [{ z: String(A.roh[0]), n: String(A.roh[1] / 10) }, A.art === 'proz' ? 'Hundertstel' : 'Nachkommastellen']]; },
        pruefen: function(A, e){
          var b = bruchPruefen(e, A.z, A.n);
          if (b === null) return null;
          if (b === 'null') return 'Der Nenner darf nicht \\(0\\) sein.';
          if (b === 'kuerzen') return 'Der Wert stimmt, aber der Bruch ist noch nicht gekürzt: Teile Zähler und Nenner durch ihren grössten gemeinsamen Teiler.';
          var w = e.z / e.n;
          if (gl(w, A.dez * 10) || gl(w, A.dez / 10)) return A.art === 'proz' ? 'Prozent heisst Hundertstel: \\(' + zT(A.roh[0]) + '\\,\\% = \\tfrac{' + zT(A.roh[0]) + '}{100}\\).'
            : 'Zähl die Nachkommastellen: \\(' + zT(A.dez) + '\\) hat ' + A.k + ', der Nenner ist also \\(' + A.roh[1] + '\\).';
          return A.art === 'proz' ? 'Prozent heisst Hundertstel: Schreib zuerst mit dem Nenner \\(100\\), dann kürzen.' : 'Schreib zuerst mit dem Nenner \\(' + A.roh[1] + '\\) (so viele Nullen wie Nachkommastellen), dann kürzen.'; },
        loesung: function(A){ return (A.art === 'proz' ? zT(A.roh[0]) + '\\,\\%' : zT(A.dez)) + ' = \\tfrac{' + A.roh[0] + '}{' + A.roh[1] + '} = \\tfrac{' + A.z + '}{' + A.n + '}'; } },

      'runden': { felder: ['r'], muster: '≈ {r}', schl: function(A){ return 'ru|' + A.xs + '|' + A.s; },
        /* Gerechnet wird mit ganzen Zahlen: N = |x| · 10^(s + extra). «5 oder grösser → aufrunden», bei negativen
           Zahlen wird der Betrag gerundet (Themenseite: −2.475 ≈ −2.48). */
        neu: function(){
          var s = zufall([0, 1, 1, 2, 2]), extra = zufall([1, 2, 2]), k = s + extra, P = Math.pow(10, extra), v = Math.random() < 0.2 ? -1 : 1, N, d;
          do { N = zufallG(Math.pow(10, k - 1) + 1, 60 * Math.pow(10, k)); if (Math.random() < 0.2) N = N - (N % (10 * P)) + 9 * P + zufallG(P / 2, P - 1);
            d = Math.floor(N / (P / 10)) % 10; } while (N % P === 0 || N % 10 === 0);
          var ab = Math.floor(N / P), auf = ab + 1, soll = d >= 5 ? auf : ab, S = Math.pow(10, s);
          var A = { s: s, extra: extra, v: v, d: d, xs: (v < 0 ? '-' : '') + (N / Math.pow(10, k)).toFixed(k), r: v * soll / S, ab: v * ab / S, auf: v * auf / S, rs: (v < 0 && soll !== 0 ? '-' : '') + (soll / S).toFixed(s) };
          if (extra === 2){ var z1 = Math.floor((N + 5) / 10), z2 = Math.floor((z1 + 5) / 10); A.doppelt = v * z2 / S; A.daneben = v * z1 / (S * 10); }
          else A.daneben = v * Math.floor((N + 5 * P) / (P * 10)) * 10 / S;   // eine Stelle zu grob (Prüfung 24.12.2026: vorher durch 1000 geteilt)
          A.text = 'Runde \\(' + A.xs + '\\) ' + ['auf Ganze', 'auf eine Nachkommastelle', 'auf zwei Nachkommastellen'][s] + '.';
          return A; },
        kandidaten: function(A){
          var k = [];
          if (A.r !== 0) k.push([-A.r, 'Vorzeichen', 'Das Vorzeichen bleibt beim Runden erhalten.']);
          if (A.d >= 5) k.push([A.ab, 'Abgeschnitten', 'Abgeschnitten statt gerundet: Die erste Ziffer, die wegfällt, ist \\(' + A.d + '\\) — bei \\(5\\) oder grösser wird aufgerundet.']);
          else {
            if (A.doppelt != null && gl(A.doppelt, A.auf)) k.push([A.auf, 'zwei Schritten', 'In zwei Schritten gerundet? Es zählt nur die erste Ziffer, die wegfällt: \\(' + A.d + '\\), kleiner als \\(5\\), also abrunden.']);
            else k.push([A.auf, 'abrunden', 'Die erste Ziffer, die wegfällt, ist \\(' + A.d + '\\), kleiner als \\(5\\): abrunden.']);
          }
          k.push([A.daneben, 'Gefragt', 'Falsche Stelle: Gefragt ' + ['sind Ganze, also keine Nachkommastelle', 'ist eine Nachkommastelle', 'sind zwei Nachkommastellen'][A.s] + '.']);
          return einzig(k, A.r); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ r: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.r, A.r)) return null;
          var t = treffer(this.kandidaten(A), e.r);
          return t ? t[2] : 'Schau auf die erste Ziffer, die wegfällt (hier \\(' + A.d + '\\)): bei \\(5\\) oder grösser aufrunden, sonst abrunden.'; },
        loesung: function(A){ return A.xs + ' \\approx ' + A.rs + '\\quad \\text{(erste weggelassene Ziffer: ' + A.d + ')}'; } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      'vergleichen': { felder: ['rel'], muster: 'links {rel:<|=|>} rechts', schl: function(A){ return 've|' + A.L.tex + '|' + A.R.tex; },
        /* Jede Seite als gekürzter Bruch n/d mit ihrer Schreibweise; verglichen wird exakt (über Kreuz). */
        neu: function(){
          var art = zufall(['dezneg', 'bruch', 'bruch', 'bruchdez', 'bruchdez', 'bruchneg']), L, R, v, t;
          function B(n, d, tex){ return { n: n, d: d, tex: tex || bt(n, d), w: n / d }; }
          if (art === 'dezneg'){ var g = zufallG(1, 9), a = zufallG(1, 9), b = zufallG(1, 9);
            L = B(-(g * 100 + a * 10), 100, '-' + g + '.' + a); R = B(-(g * 100 + b), 100, '-' + g + '.0' + b); }
          else if (art === 'bruchdez'){ var f = echterBruch([3, 4, 5, 6, 8, 9]), dz = Math.round(f[0] / f[1] * 100) + zufall([-1, 0, 0, 1]); v = Math.random() < 0.4 ? -1 : 1;
            if (dz <= 0 || dz % 10 === 0 && Math.random() < 0.5) dz += 1;
            L = B(v * f[0], f[1]); R = B(v * dz, 100, (v < 0 ? '-' : '') + String(dz / 100)); }
          else { var f1 = echterBruch([2, 3, 4, 5, 6, 8, 9, 10, 12]), f2; v = art === 'bruchneg' ? -1 : 1;
            if (Math.random() < 0.15){ t = zufall([2, 3]); f2 = [f1[0] * t, f1[1] * t]; } else do { f2 = echterBruch([3, 4, 5, 6, 7, 8, 9, 10, 12]); } while (f2[1] === f1[1]);
            L = B(v * f1[0], f1[1]); R = B(v * f2[0], f2[1]); }
          if (Math.random() < 0.5){ t = L; L = R; R = t; }
          var diff = L.n * R.d - R.n * L.d;
          if (diff !== 0 && Math.abs(L.w - R.w) < 0.004) return TYPEN['vergleichen'].neu();
          return { art: art, L: L, R: R, rel: diff < 0 ? '<' : diff > 0 ? '>' : '=', neg: L.w < 0,
            text: 'Welches Zeichen gehört zwischen die beiden Zahlen? \\(' + L.tex + ' \\;\\square\\; ' + R.tex + '\\)' }; },
        stich: function(A){ return A.rel === '=' ? 'denselben Wert' : A.neg ? 'weiter links' : A.art === 'bruchdez' ? 'Dezimalzahl' : 'Hauptnenner'; },
        fehler: function(A){ var s = this.stich(A); return ['<', '=', '>'].filter(function(r){ return r !== A.rel; }).map(function(r){ return [{ rel: r }, s]; }); },
        pruefen: function(A, e){
          if (e.rel === A.rel) return null;
          var N = kgV(A.L.d, A.R.d), hn = 'Hauptnenner \\(' + N + '\\): \\(' + bt(A.L.n * N / A.L.d, N) + '\\) und \\(' + bt(A.R.n * N / A.R.d, N) + '\\).';
          if (A.rel === '=') return 'Haben beide Schreibweisen denselben Wert? Prüf es: ' + (A.art === 'bruchdez' ? 'Schreib den Bruch als Dezimalzahl.' : 'Kürze oder erweitere.') ;
          if (A.neg) return 'Beide Zahlen sind negativ: Die Zahl, die weiter von der Null entfernt ist, liegt weiter links und ist darum die kleinere.' + (A.art === 'dezneg' ? '' : ' ' + hn);
          if (A.art === 'bruchdez') return 'Schreib den Bruch als Dezimalzahl und vergleiche Stelle für Stelle.';
          return 'Bring beide Brüche auf den ' + hn + ' Dann entscheiden die Zähler.'; },
        loesung: function(A){ var r = { '<': '\\lt', '>': '\\gt', '=': '=' }[A.rel];
          function nah(B){ var s = B.w.toFixed(4); return gl(+s, B.w) ? zT(+s) : (Math.trunc(B.w * 1e4) / 1e4).toFixed(4) + '\\ldots'; }   // abgeschnitten, nicht gerundet
          return A.L.tex + ' ' + r + ' ' + A.R.tex + ',\\ \\text{denn } ' + nah(A.L) + ' ' + r + ' ' + nah(A.R); } },

      'intervall': { felder: ['lk', 'a', 'b', 'rk'], muster: '{lk:[|]} {a} ; {b} {rk:]|[}', schl: function(A){ return 'iv|' + A.a + '|' + A.b + '|' + (A.la ? 1 : 0) + '|' + (A.lb ? 1 : 0); },
        eingabe: function(A){ return { lk: A.la ? '[' : ']', a: String(A.a), b: String(A.b), rk: A.lb ? ']' : '[' }; },
        neu: function(){
          var a = zufallG(-9, 7), b = a + zufallG(1, 9), la = Math.random() < 0.5, lb = Math.random() < 0.5;
          if (Math.random() < 0.3){ a += 0.5; if (b <= a) b += 1; }
          var A = { a: a, b: b, la: la, lb: lb };
          if (Math.random() < 0.5) A.text = 'Schreib als Intervall: \\(\\{x \\in \\mathbb{R} \\mid ' + tz(a) + (la ? ' \\leq ' : ' \\lt ') + 'x' + (lb ? ' \\leq ' : ' \\lt ') + tz(b) + '\\}\\)';
          else A.text = 'Schreib als Intervall: alle reellen Zahlen, die ' + (la ? 'mindestens' : 'grösser als') + ' \\(' + tz(a) + '\\) und ' + (lb ? 'höchstens' : 'kleiner als') + ' \\(' + tz(b) + '\\) sind.';
          return A; },
        fehler: function(A){ var r = this.eingabe(A);
          return [[{ lk: r.lk === '[' ? ']' : '[', a: r.a, b: r.b, rk: r.rk }, 'linke Grenze'], [{ lk: r.lk, a: r.a, b: r.b, rk: r.rk === ']' ? '[' : ']' }, 'rechte Grenze'],
                  [{ lk: r.lk, a: r.b, b: r.a, rk: r.rk }, 'kleinere Grenze']]; },
        pruefen: function(A, e){
          var r = [], la = e.lk === '[', lb = e.rk === ']';
          if (gl(e.a, A.b) && gl(e.b, A.a)) return 'Die kleinere Grenze steht links, wie auf der Zahlengeraden.';
          if (!gl(e.a, A.a) || !gl(e.b, A.b)) r.push('Die Grenzen stimmen noch nicht: links die kleinere, rechts die grössere Zahl aus der Beschreibung.');
          if (la !== A.la) r.push('Die linke Grenze \\(' + tz(A.a) + '\\) gehört ' + (A.la ? 'dazu: Die Klammer öffnet sich zum Intervall hin, \\([\\).' : 'nicht dazu: Die Klammer öffnet sich nach aussen, \\(]\\).'));
          if (lb !== A.lb) r.push('Die rechte Grenze \\(' + tz(A.b) + '\\) gehört ' + (A.lb ? 'dazu: Die Klammer öffnet sich zum Intervall hin, \\(]\\).' : 'nicht dazu: Die Klammer öffnet sich nach aussen, \\([\\).'));
          return r.length ? r.join(' ') : null; },
        loesung: function(A){ return (A.la ? '[' : ']') + '{' + tz(A.a) + '};\\,' + tz(A.b) + (A.lb ? ']' : '['); } },

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      'strich': { felder: ['x'], muster: '= {x}', schl: function(A){ return 'st|' + A.f + '|' + A.a + '|' + A.b + '|' + A.c; },
        /* Formen: 1 a + (−b) · 2 a − (−b) · 3 −a − b · 4 −a + b · 5 a − b mit b > a · 6 a − (−b) + (−c) */
        neu: function(){
          var f = zufall([1, 2, 2, 3, 3, 4, 5, 6]), a = zufallG(2, 15), b = zufallG(2, 15), c = 0, tex, x;
          if (f === 5 && b <= a) b = a + zufallG(1, 9);
          if (f === 4 && a === b) b += 1;
          if (f === 1){ tex = a + ' + (-' + b + ')'; x = a - b; }
          else if (f === 2){ tex = a + ' - (-' + b + ')'; x = a + b; }
          else if (f === 3){ tex = '-' + a + ' - ' + b; x = -a - b; }
          else if (f === 4){ tex = '-' + a + ' + ' + b; x = -a + b; }
          else if (f === 5){ tex = a + ' - ' + b; x = a - b; }
          else { c = zufallG(2, 12); tex = a + ' - (-' + b + ') + (-' + c + ')'; x = a + b - c; }
          return { f: f, a: a, b: b, c: c, x: x, tex: tex, text: 'Berechne ohne Rechner: \\(' + tex + '\\)' }; },
        kandidaten: function(A){
          var a = A.a, b = A.b, c = A.c, k = [];
          if (A.f === 1) k.push([a + b, 'abziehen', 'Plus eine negative Zahl heisst abziehen: \\(' + a + ' + (-' + b + ') = ' + a + ' - ' + b + '\\).']);
          if (A.f === 2) k.push([a - b, 'dazuzählen', 'Minus eine negative Zahl heisst dazuzählen: \\(' + a + ' - (-' + b + ') = ' + a + ' + ' + b + '\\).']);
          if (A.f === 3){ k.push([a + b, 'nach links', '«Minus und minus gibt plus» gilt nur, wenn ein Minus auf eine negative Zahl trifft. Hier gehst du von \\(-' + a + '\\) aus \\(' + b + '\\) nach links.']);
            k.push([b - a, 'nach links', 'Von \\(-' + a + '\\) aus \\(' + b + '\\) nach links, nicht nach rechts.']); k.push([a - b, 'nach links', 'Start ist \\(-' + a + '\\), links der Null. Von dort \\(' + b + '\\) nach links.']); }
          if (A.f === 4){ k.push([-(a + b), 'nach rechts', 'Das Minus gehört nur zur \\(' + a + '\\): Von \\(-' + a + '\\) aus \\(' + b + '\\) nach rechts.']); k.push([a + b, 'nach rechts', 'Start ist \\(-' + a + '\\), links der Null. Von dort \\(' + b + '\\) nach rechts.']); }
          if (A.f === 5) k.push([b - a, 'negativ', 'Du ziehst mehr ab, als da ist: Das Ergebnis wird negativ.']);
          if (A.f === 6){ k.push([a - b - c, 'dazuzählen', 'Minus eine negative Zahl heisst dazuzählen: \\(-(-' + b + ') = +' + b + '\\).']); k.push([a + b + c, 'abziehen', 'Plus eine negative Zahl heisst abziehen: \\(+(-' + c + ') = -' + c + '\\).']);
            k.push([a - b + c, 'umgekehrt', 'Genau umgekehrt: \\(-(-' + b + ') = +' + b + '\\) und \\(+(-' + c + ') = -' + c + '\\).']); }
          k.push([-A.x, 'Vorzeichen', 'Der Betrag stimmt, das Vorzeichen nicht. Geh die Schritte auf der Zahlengeraden nach.']);
          return einzig(k, A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var t = treffer(this.kandidaten(A), e.x);
          return t ? t[2] : 'Geh auf der Zahlengeraden: Das Plus übernimmt die Richtung der Zahl, das Minus kehrt sie um.'; },
        loesung: function(A){ var a = A.a, b = A.b, c = A.c;
          return A.tex + (A.f === 1 ? ' = ' + a + ' - ' + b : A.f === 2 ? ' = ' + a + ' + ' + b : A.f === 6 ? ' = ' + a + ' + ' + b + ' - ' + c : '') + ' = ' + tz(A.x); } },

      'punkt': { felder: ['x'], muster: '= {x}', schl: function(A){ return 'pk|' + A.art + '|' + A.a + '|' + A.b + '|' + A.c; },
        neu: function(){
          function vz(n){ return Math.random() < 0.6 ? -n : n; }
          var art = zufall(['m', 'm', 'd', 'd', 'm3']), a, b, c = 0, tex, x;
          do {
            if (art === 'm'){ a = vz(zufallG(2, 12)); b = vz(zufallG(2, 12)); x = a * b; tex = kl(a) + ' \\cdot ' + kl(b); }
            else if (art === 'd'){ b = vz(zufallG(2, 12)); x = vz(zufallG(2, 12)); a = b * x; tex = kl(a) + ' : ' + kl(b); }
            else { a = vz(zufallG(2, 5)); b = vz(zufallG(2, 5)); c = vz(zufallG(2, 5)); x = a * b * c; tex = kl(a) + ' \\cdot ' + kl(b) + ' \\cdot ' + kl(c); }
          } while (a > 0 && b > 0 && c >= 0);
          var minus = [a, b, c].filter(function(v){ return v < 0; }).length;
          return { art: art, a: a, b: b, c: c, x: x, minus: minus, tex: tex, text: 'Berechne ohne Rechner: \\(' + tex + '\\)' }; },
        kandidaten: function(A){
          var k = [[-A.x, 'Minuszeichen', 'Zähl die Minuszeichen: Es ' + (A.minus === 1 ? 'ist eines' : 'sind ' + A.minus) + ', eine ' + (A.minus % 2 ? 'ungerade' : 'gerade') + ' Anzahl — das Ergebnis ist ' + (A.minus % 2 ? 'negativ' : 'positiv') + '.']];
          if (A.art === 'm') k.push([A.a + A.b, 'multipliziert', 'Hier wird multipliziert, nicht addiert.']);
          if (A.art === 'd') k.push([A.a * A.b, 'geteilt', 'Hier wird geteilt, nicht multipliziert.']);
          return einzig(k, A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var t = treffer(this.kandidaten(A), e.x);
          return t ? t[2] : 'Rechne zuerst mit den Beträgen, dann das Vorzeichen: gleiche Vorzeichen geben plus, verschiedene minus.'; },
        loesung: function(A){ return A.tex + ' = ' + tz(A.x) + '\\quad \\text{(' + A.minus + ' Minuszeichen)}'; } },

      'betrag': { felder: ['x'], muster: '= {x}', schl: function(A){ return 'bt|' + A.f + '|' + A.a + '|' + A.b + '|' + A.c; },
        /* Formen: 1 |a − b| · 2 |−a − b| · 3 |−a| − |b| mit a < b · 4 |a − b| − |−c| */
        neu: function(){
          var f = zufall([1, 1, 2, 3, 4]), a = zufallG(1, 12), b = zufallG(1, 12), c = 0, tex, x;
          if (a === b) b += 1;
          if (f === 3 && a > b){ var t = a; a = b; b = t; }
          if (f === 1){ tex = '|' + a + ' - ' + b + '|'; x = Math.abs(a - b); }
          else if (f === 2){ tex = '|{-' + a + '} - ' + b + '|'; x = a + b; }
          else if (f === 3){ tex = '|{-' + a + '}| - |' + b + '|'; x = a - b; }
          else { c = zufallG(1, 9); tex = '|' + a + ' - ' + b + '| - |{-' + c + '}|'; x = Math.abs(a - b) - c; }
          return { f: f, a: a, b: b, c: c, x: x, tex: tex, text: 'Berechne: \\(' + tex + '\\)' }; },
        kandidaten: function(A){
          var a = A.a, b = A.b, c = A.c, k = [], ZW = 'Rechne zuerst aus, was zwischen den Betragsstrichen steht, und nimm dann den Betrag. Die Striche sind keine Klammern, die nur ein Minus streichen.';
          if (A.f === 1){ k.push([a - b, 'nie negativ', 'Ein Betrag ist ein Abstand und darum nie negativ: \\(|' + (a - b) + '| = ' + Math.abs(a - b) + '\\).']); k.push([a + b, 'zwischen den Betragsstrichen', ZW]); }
          if (A.f === 2){ k.push([-(a + b), 'nie negativ', 'Ein Betrag ist ein Abstand und darum nie negativ.']); k.push([Math.abs(a - b), 'zwischen den Betragsstrichen', ZW]); k.push([a - b, 'zwischen den Betragsstrichen', ZW]); }
          if (A.f === 3){ k.push([b - a, 'Differenz', 'Nur jeder einzelne Betrag ist nie negativ. Die Differenz zweier Beträge darf negativ sein: \\(' + a + ' - ' + b + '\\).']); k.push([-a - b, 'einzeln', 'Zuerst jeden Betrag einzeln: \\(|{-' + a + '}| = ' + a + '\\).']); k.push([a + b, 'einzeln', 'Zuerst jeden Betrag einzeln; das Minus zwischen den Beträgen bleibt ein Minus.']); }
          if (A.f === 4){ k.push([Math.abs(a - b) + c, 'einzeln', 'Zuerst jeden Betrag einzeln: \\(|{-' + c + '}| = ' + c + '\\). Das Minus davor bleibt.']); k.push([a - b - c, 'nie negativ', 'Der erste Betrag ist nie negativ: \\(|' + (a - b) + '| = ' + Math.abs(a - b) + '\\).']); k.push([a + b - c, 'zwischen den Betragsstrichen', ZW]); }
          return einzig(k, A.x); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var t = treffer(this.kandidaten(A), e.x);
          return t ? t[2] : 'Rechne zuerst aus, was zwischen den Betragsstrichen steht. Der Betrag ist dann der Abstand dieser Zahl zur Null.'; },
        loesung: function(A){ var a = A.a, b = A.b, c = A.c, d = Math.abs(a - b);
          return A.tex + (A.f === 1 ? ' = |' + (a - b) + '|' : A.f === 2 ? ' = |{-' + (a + b) + '}|' : A.f === 3 ? ' = ' + a + ' - ' + b : ' = |' + (a - b) + '| - ' + c + ' = ' + d + ' - ' + c) + ' = ' + tz(A.x); } },

      /* ── Kapitel 5 ─────────────────────────────────────────────── */
      'hierarchie': { felder: ['x'], muster: '= {x}', schl: function(A){ return 'hi|' + A.f + '|' + A.a + '|' + A.b + '|' + A.c + '|' + A.d; },
        /* Formen: 1 a + b · c (b auch negativ: a − |b| · c) · 2 a − b · (c − d) mit c < d · 3 −a² + b bzw. (−a)² + b
           (dann c = 1) · 4 a : b · c · 5 a − b · c² */
        neu: function(){
          var f = zufall([1, 1, 2, 2, 3, 3, 4, 5]), a, b, c = 0, d = 0, tex, x, k = [];
          var PVS = 'Punkt vor Strich: Zuerst die Punktrechnung, dann die Strichrechnung.';
          if (f === 1){ a = zufallG(2, 15); b = zufallG(2, 9) * zufall([1, -1]); c = zufallG(2, 9); tex = a + (b < 0 ? ' - ' : ' + ') + Math.abs(b) + ' \\cdot ' + c; x = a + b * c;
            k.push([(a + (b < 0 ? -1 : 1) * Math.abs(b)) * c, 'Punkt vor Strich', PVS]); }
          else if (f === 2){ a = zufallG(5, 25); b = zufallG(2, 6); c = zufallG(1, 7); d = c + zufallG(1, 6); tex = a + ' - ' + b + ' \\cdot (' + c + ' - ' + d + ')'; x = a - b * (c - d);
            k.push([(a - b) * (c - d), 'Punkt vor Strich', PVS + ' Hier also zuerst die Klammer, dann \\(' + b + ' \\cdot (' + (c - d) + ')\\).']);
            k.push([a - b * (d - c), 'Vorzeichen', 'Vorzeichen: \\(' + b + ' \\cdot (' + (c - d) + ') = ' + (b * (c - d)) + '\\), und minus eine negative Zahl heisst dazuzählen.']);
            k.push([a - b * c - d, 'Klammer', 'Die Klammer zuerst: \\(' + c + ' - ' + d + ' = ' + (c - d) + '\\). Erst dann mal \\(' + b + '\\).']); }
          else if (f === 3){ a = zufallG(3, 9); b = zufallG(1, 30) * zufall([1, -1]); c = zufall([0, 1]);
            tex = (c ? '(-' + a + ')^2' : '-' + a + '^2') + (b < 0 ? ' - ' : ' + ') + Math.abs(b); x = (c ? a * a : -a * a) + b;
            k.push([(c ? -a * a : a * a) + b, c ? 'Klammer' : 'Potenz vor Vorzeichen', c ? 'Die Klammer nimmt das Minus mit ins Quadrat: \\((-' + a + ') \\cdot (-' + a + ') = ' + (a * a) + '\\).'
              : 'Potenz vor Vorzeichen: \\(-' + a + '^2\\) heisst \\(-(' + a + ' \\cdot ' + a + ') = -' + (a * a) + '\\).']);
            k.push([-2 * a + b, 'mit sich selbst', 'Hoch zwei heisst: die Zahl mit sich selbst multiplizieren, nicht verdoppeln.']);
            if (c) k.push([2 * a + b, 'mit sich selbst', 'Hoch zwei heisst: die Zahl mit sich selbst multiplizieren, nicht verdoppeln.']); }
          else if (f === 4){ b = zufallG(2, 6); c = zufallG(2, 5); a = b * zufallG(2, 9); tex = a + ' : ' + b + ' \\cdot ' + c; x = a / b * c;
            k.push([a / (b * c), 'von links nach rechts', 'Geteilt und mal stehen auf derselben Stufe: Dann wird von links nach rechts gerechnet, also zuerst \\(' + a + ' : ' + b + '\\).']); }
          else { a = zufallG(5, 40); b = zufallG(2, 4); c = zufallG(3, 5); tex = a + ' - ' + b + ' \\cdot ' + c + '^2'; x = a - b * c * c;
            k.push([a - b * b * c * c, 'Potenz vor Punkt', 'Potenz vor Punkt: Das Quadrat gilt nur für die \\(' + c + '\\), also \\(' + b + ' \\cdot ' + (c * c) + '\\).']);
            k.push([(a - b) * c * c, 'Punkt vor Strich', PVS]); k.push([a - b * c * 2, 'mit sich selbst', 'Hoch zwei heisst: die Zahl mit sich selbst multiplizieren, nicht verdoppeln.']); }
          return { f: f, a: a, b: b, c: c, d: d, x: x, tex: tex, k: einzig(k, x), text: 'Berechne ohne Rechner: \\(' + tex + '\\)' }; },
        fehler: function(A){ return A.k.map(function(e){ return [{ x: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.x, A.x)) return null;
          var t = treffer(A.k, e.x);
          return t ? t[2] : 'Halte die Reihenfolge ein: Klammer vor Potenz vor Punkt vor Strich; auf derselben Stufe von links nach rechts.'; },
        loesung: function(A){ var a = A.a, b = A.b, c = A.c, d = A.d;
          return A.tex + ' = ' + (A.f === 1 ? a + (b < 0 ? ' - ' : ' + ') + Math.abs(b * c) : A.f === 2 ? a + ' - ' + b + ' \\cdot (' + (c - d) + ') = ' + a + ' + ' + (-b * (c - d))
            : A.f === 3 ? (c ? a * a : '-' + (a * a)) + (b < 0 ? ' - ' : ' + ') + Math.abs(b) : A.f === 4 ? (a / b) + ' \\cdot ' + c : a + ' - ' + b + ' \\cdot ' + (c * c) + ' = ' + a + ' - ' + (b * c * c)) + ' = ' + tz(A.x); } },

      'bruch-strich': { felder: ['z', 'n'], muster: 'Zähler {z} / Nenner {n}', schl: function(A){ return 'bs|' + A.p1 + '|' + A.q1 + '|' + A.op + '|' + A.p2 + '|' + A.q2; },
        neu: function(){
          var f1, f2, op, N, zz_, g;
          do { f1 = echterBruch([2, 3, 4, 5, 6, 8, 9, 10, 12]); f2 = echterBruch([2, 3, 4, 5, 6, 8, 9, 10, 12]); op = zufall(['+', '-']); N = kgV(f1[1], f2[1]);
            zz_ = f1[0] * N / f1[1] + (op === '+' ? 1 : -1) * f2[0] * N / f2[1]; } while (f1[1] === f2[1] || zz_ === 0 || N > 60);
          g = ggT(zz_, N);
          return { p1: f1[0], q1: f1[1], p2: f2[0], q2: f2[1], op: op, N: N, roh: zz_, z: zz_ / g, n: N / g, e1: f1[0] * N / f1[1], e2: f2[0] * N / f2[1],
            text: 'Berechne und kürze: \\(\\tfrac{' + f1[0] + '}{' + f1[1] + '} ' + op + ' \\tfrac{' + f2[0] + '}{' + f2[1] + '}\\) (ein Minus gehört in den Zähler)' }; },
        fehler: function(A){ var s = A.op === '+' ? 1 : -1, zs = A.p1 + s * A.p2, f = [];
          f.push([{ z: String(2 * A.z), n: String(2 * A.n) }, 'noch nicht gekürzt']);
          if (bruchPruefen({ z: zs, n: A.q1 + A.q2 }, A.z, A.n) === 'falsch') f.push([{ z: String(zs), n: String(A.q1 + A.q2) }, 'gleich grosse']);
          if (bruchPruefen({ z: zs, n: A.N }, A.z, A.n) === 'falsch') f.push([{ z: String(zs), n: String(A.N) }, 'auch der Zähler']);
          return f; },
        pruefen: function(A, e){
          var b = bruchPruefen(e, A.z, A.n), s = A.op === '+' ? 1 : -1, zs = A.p1 + s * A.p2;
          if (b === null) return null;
          if (b === 'null') return 'Der Nenner darf nicht \\(0\\) sein.';
          if (b === 'kuerzen') return 'Richtig gerechnet, aber noch nicht gekürzt: Teile Zähler und Nenner durch ihren grössten gemeinsamen Teiler.';
          if (gl(e.z, zs) && (gl(e.n, A.q1 + A.q2) || gl(e.n, Math.abs(A.q1 - A.q2)))) return 'Zähler und Nenner einzeln verrechnet? \\(' + A.q1 + '\\)-tel und \\(' + A.q2 + '\\)-tel sind verschieden grosse Stücke. Erst gleich grosse Stücke lassen sich zusammenzählen: Hauptnenner \\(' + A.N + '\\).';
          if (gl(e.z, zs) && (gl(e.n, A.N) || gl(e.n, A.q1 * A.q2))) return 'Der Nenner stimmt. Beim Erweitern ändert sich aber auch der Zähler: \\(\\tfrac{' + A.p1 + '}{' + A.q1 + '} = \\tfrac{' + A.e1 + '}{' + A.N + '}\\).';
          return 'Bring beide Brüche auf den Hauptnenner \\(' + A.N + '\\), dann die Zähler ' + (A.op === '+' ? 'addieren' : 'subtrahieren') + ' und kürzen.'; },
        loesung: function(A){ return '\\tfrac{' + A.p1 + '}{' + A.q1 + '} ' + A.op + ' \\tfrac{' + A.p2 + '}{' + A.q2 + '} = \\tfrac{' + A.e1 + '}{' + A.N + '} ' + A.op + ' \\tfrac{' + A.e2 + '}{' + A.N + '} = ' + bt(A.roh, A.N) + (A.n !== A.N ? ' = ' + btk(A.z, A.n) : ''); } },

      'bruch-punkt': { felder: ['z', 'n'], muster: 'Zähler {z} / Nenner {n}', schl: function(A){ return 'bp|' + A.p1 + '|' + A.q1 + '|' + A.op + '|' + A.p2 + '|' + A.q2; },
        neu: function(){
          var f1, f2, op = zufall(['*', ':']), zr, nr, g;
          do { f1 = echterBruch([2, 3, 4, 5, 6, 7, 8, 9, 10]); f2 = echterBruch([2, 3, 4, 5, 6, 7, 8, 9, 10]); if (Math.random() < 0.5) f2 = [f2[1], f2[0]];
            zr = op === '*' ? f1[0] * f2[0] : f1[0] * f2[1]; nr = op === '*' ? f1[1] * f2[1] : f1[1] * f2[0];
          } while (f1[0] * f2[1] === f1[1] * f2[0] || f2[0] === f2[1] || f2[1] === 1 || nr > 100 || zr > 100);
          g = ggT(zr, nr);
          return { p1: f1[0], q1: f1[1], p2: f2[0], q2: f2[1], op: op, zr: zr, nr: nr, z: zr / g, n: nr / g,
            text: 'Berechne und kürze: \\(\\tfrac{' + f1[0] + '}{' + f1[1] + '} ' + (op === '*' ? '\\cdot' : ':') + ' \\tfrac{' + f2[0] + '}{' + f2[1] + '}\\) (eine ganze Zahl als Bruch mit Nenner \\(1\\))' }; },
        kandidaten: function(A){   // [Zähler, Nenner, Stichwort, Meldung]
          var k = [];
          if (A.op === ':'){ k.push([A.p1 * A.p2, A.q1 * A.q2, 'Kehrwert', 'Das ist das Produkt. Dividieren heisst: mit dem Kehrwert des zweiten Bruchs multiplizieren, \\(\\tfrac{' + A.p1 + '}{' + A.q1 + '} \\cdot \\tfrac{' + A.q2 + '}{' + A.p2 + '}\\).']);
            k.push([A.q1 * A.p2, A.p1 * A.q2, 'Teiler', 'Umgekehrt wird der zweite Bruch, der Teiler, nicht der erste.']); }
          else k.push([A.p1 * A.q2, A.q1 * A.p2, 'Zähler mal Zähler', 'Beim Multiplizieren bleibt der zweite Bruch, wie er ist: Zähler mal Zähler, Nenner mal Nenner.']);
          return k.filter(function(c){ return bruchPruefen({ z: c[0], n: c[1] }, A.z, A.n) === 'falsch'; }); },
        fehler: function(A){ var f = [[{ z: String(2 * A.z), n: String(2 * A.n) }, 'noch nicht gekürzt']];
          this.kandidaten(A).forEach(function(c){ f.push([{ z: String(c[0]), n: String(c[1]) }, c[2]]); }); return f; },
        pruefen: function(A, e){
          var b = bruchPruefen(e, A.z, A.n);
          if (b === null) return null;
          if (b === 'null') return 'Der Nenner darf nicht \\(0\\) sein.';
          if (b === 'kuerzen') return 'Richtig gerechnet, aber noch nicht gekürzt: Teile Zähler und Nenner durch ihren grössten gemeinsamen Teiler.';
          var k = this.kandidaten(A);
          for (var i = 0; i < k.length; i++) if (bruchPruefen(e, k[i][0] / ggT(k[i][0], k[i][1]), k[i][1] / ggT(k[i][0], k[i][1])) !== 'falsch') return k[i][3];
          return A.op === '*' ? 'Zähler mal Zähler, Nenner mal Nenner, dann kürzen.' : 'Mit dem Kehrwert des zweiten Bruchs multiplizieren, dann kürzen.'; },
        loesung: function(A){ return '\\tfrac{' + A.p1 + '}{' + A.q1 + '} ' + (A.op === '*' ? '\\cdot \\tfrac{' + A.p2 + '}{' + A.q2 + '}' : ': \\tfrac{' + A.p2 + '}{' + A.q2 + '} = \\tfrac{' + A.p1 + '}{' + A.q1 + '} \\cdot \\tfrac{' + A.q2 + '}{' + A.p2 + '}')
          + ' = \\tfrac{' + A.zr + '}{' + A.nr + '}' + (A.nr !== A.n ? ' = ' + btk(A.z, A.n) : ''); } }
    };

    /* Eine Aufgabe ziehen, die keine feste Aufgabe trifft. Testhaken für sperre.mjs (Abgleich der Sperrliste). */
    function ziehen(T){ var A = T.neu(); for (var v = 0; v < 60 && gesperrt(T, A); v++) A = T.neu(); return A; }
    window.__sperre = { TYPEN: TYPEN, SPERRE: SPERRE, ziehen: ziehen };
    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false;
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = ziehen(T);
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">';
            return '<select aria-label="' + f + '" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w.replace(/</g, '&lt;').replace(/>/g, '&gt;') + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        setzen(auf);
      }
      function pruefen(){
        if (geloest) return;
        var e = {}, leer = false, kaputt = false, komma = false;
        ein.querySelectorAll('select').forEach(function(w){ e[w.dataset.f] = w.value; if (!w.value) leer = true; });
        ein.querySelectorAll('input').forEach(function(i){
          var r = zahl(i.value); e[i.dataset.f] = r.wert;
          if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; if (r.komma) komma = true;
          i.classList.toggle('falsch', !r.leer && isNaN(r.wert)); });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = 'Fülle alle Felder aus.'; return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>-3</code>, <code>0.5</code>, <code>1/2</code>.'; return; }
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

  /* ---------- Kleine Zahlengeraden in den Aufgaben: <svg class="zgmini" data-von data-bis> ----------
     data-schritt (Teilstriche), data-klein (feine Teilung), data-marken="-2,0,2" (beschriftete Stellen),
     data-punkte="A:-2.5;B:-1" (Punkte mit Namen), data-iv="a,b,1,0" (Intervall, 1 = Grenze gehört dazu;
     «-inf»/«inf» für kein Ende), data-pfeil="von,nach" (Schritt), data-titel. */
  document.querySelectorAll('svg.zgmini').forEach(function(svg){
    var d = svg.dataset, w = 340, h = d.pfeil ? 76 : 62, y = d.pfeil ? 46 : 32;
    svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h); svg.setAttribute('role', 'img');
    var marken = d.marken ? d.marken.split(',').map(Number) : [];
    var G = Gerade(svg, { w: w, y: y, x0: +d.von, x1: +d.bis, schritt: +d.schritt || 1, klein: +d.klein || 0, marken: marken, links: d.titel ? 46 : 16 });
    if (d.titel) el(svg, 'text', { x: 5, y: y + 5, 'class': 'mini-titel' }, d.titel);
    if (d.iv){
      var t = d.iv.split(','), aI = t[0] === '-inf', bI = t[1] === 'inf', a = aI ? +d.von - 0.45 : +t[0], b = bI ? +d.bis + 0.3 : +t[1];
      G.strich(a, b, 'iv');
      if (aI) el(G.ebene, 'polygon', { points: (G.X(a) - 7) + ',' + y + ' ' + G.X(a) + ',' + (y - 4.5) + ' ' + G.X(a) + ',' + (y + 4.5), 'class': 'iv-spitze' });
      if (!aI) G.klammer(a, t[2] === '1' ? '[' : ']', 'kl-n');
      if (!bI) G.klammer(b, t[3] === '1' ? ']' : '[', 'kl-n');
    }
    if (d.pfeil){ var p = d.pfeil.split(',').map(Number); G.pfeil(p[0], p[1], -22, 'pf-schritt'); G.punkt(p[0], 'p-a', null, null, 4.5); G.punkt(p[1], 'p-erg', null, null, 4.5); }
    if (d.punkte) d.punkte.split(';').forEach(function(s){ var q = s.split(':'); G.punkt(+q[1], 'p-n', q[0], -9, 4); });
    if (!svg.getAttribute('aria-label')) svg.setAttribute('aria-label', 'Zahlengerade' + (d.titel ? ' ' + d.titel : ''));
  });
})();
</script>
