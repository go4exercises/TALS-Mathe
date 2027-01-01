<script>
/* Leitprogramm Logarithmen (Schwerpunktfach 1.3) — Potenz-Leiter (Kapitel 1), Einschachteln (Kapitel 2),
   Rechenschieber (Kapitel 3) und Basiswechsel (Kapitel 5) mit Aufgabenleiste, Umformer für Logarithmen (Kapitel 4),
   Übungen mit Rückmeldung.
   Aufgabenleiste und Übungsgerüst sind aus dem Leitprogramm Struktur-Blick auf Terme übernommen
   (scripts/lp/terme-strukturen/seite.js); der Umformer ist dessen Umformer ohne Termkern: Jede Zeile steht als
   LaTeX im Knoten, die Lücken sind Zahlenfelder. Neu sind die vier Simulationen, die fünfzehn Übungstypen und die
   Sperrliste aus Schlüsseln «Basis|Argument».
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = die Basis · orange = der Exponent, also der Wert des
   Logarithmus (die Schritte) · grün = das Argument (die Potenz) · rot = Fehler. */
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
  function leeren(svg){ while (svg.firstChild) svg.removeChild(svg.firstChild); }
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  function gl(a, b){ return Math.abs(a - b) < 1e-9; }
  function ggT(a, b){ a = Math.abs(a); b = Math.abs(b); while (b){ var t = a % b; a = b; b = t; } return a; }
  function r3(v){ var r = Math.round(v * 1000) / 1000; return Object.is(r, -0) ? 0 : r; }
  function r2(v){ var r = Math.round(v * 100) / 100; return Object.is(r, -0) ? 0 : r; }
  /* Zahl für Text im Bild: ab fünf Stellen mit schmalem Abstand gegliedert (100 000). */
  function fz(n){
    var t = String(Math.abs(n)).split('.');
    if (t[0].length > 4) t[0] = t[0].replace(/\B(?=(\d{3})+(?!\d))/g, '\u2009');
    return (n < 0 ? '−' : '') + t.join('.');
  }
  /* dasselbe für LaTeX */
  function fzT(n){
    var t = String(Math.abs(n)).split('.');
    if (t[0].length > 4) t[0] = t[0].replace(/\B(?=(\d{3})+(?!\d))/g, '\\,');
    return (n < 0 ? '-' : '') + t.join('.');
  }
  function zahl(s){
    s = String(s).trim().replace(/\u2212/g, '-').replace(/\s+/g, '').replace(/^\+/, '');
    if (!s) return { wert: NaN, leer: true };
    var m = s.match(/^(-?\d+)\/(-?\d+)$/);
    if (m) return { wert: parseInt(m[1], 10) / parseInt(m[2], 10) };
    return { wert: /^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN };
  }
  /* Eine Zahl als gekürzter Bruch «p/q», als ganze Zahl oder als Dezimalzahl («1.5») in einem Feld. */
  function bruchZahl(s){
    s = String(s).trim().replace(/\u2212/g, '-').replace(/\s+/g, '');
    var m = s.match(/^(-?\d+)(?:\/(\d+))?$/), p, q;
    if (m){
      p = parseInt(m[1], 10); q = m[2] ? parseInt(m[2], 10) : 1;
      if (q === 0) return null;
      return { p: p, q: q, gekuerzt: ggT(p, q) === 1 };
    }
    m = s.match(/^(-?)(\d*)\.(\d{1,4})$/);
    if (!m) return null;
    q = Math.pow(10, m[3].length); p = parseInt((m[2] || '0') + m[3], 10) * (m[1] ? -1 : 1);
    var g = ggT(p, q) || 1;
    return { p: p / g, q: q / g, gekuerzt: true };
  }
  function bruchZahlPruefen(text, P, Q, fehler, tipp, streng){
    if (!String(text).trim()) return '~Gib eine Zahl ein.';
    var b = bruchZahl(text);
    if (!b) return '~Schreib eine ganze Zahl, einen Bruch mit Schrägstrich oder eine Dezimalzahl, zum Beispiel <code>-2</code>, <code>3/4</code> oder <code>1.5</code>.';
    if (b.p * Q !== P * b.q){
      if (/\./.test(String(text)) && Q !== 1 && Math.abs(b.p / b.q - P / Q) < 0.006) return '~Fast: Das ist ein gerundeter Wert. Gib den exakten Wert als Bruch an, zum Beispiel <code>1/3</code> statt <code>0.33</code>.';
      for (var i = 0; fehler && i < fehler.length; i++) if (b.p * fehler[i][1] === fehler[i][0] * b.q) return fehler[i][2];
      return tipp || 'Noch nicht richtig.';
    }
    // Ein richtiger, ungekürzter Bruch zählt (mit Hinweis, siehe zusatz) — ausser die Aufgabe verlangt «gekürzt».
    if (!b.gekuerzt && streng) return '~Der Wert stimmt. Verlangt ist hier der vollständig gekürzte Bruch.';
    return null;
  }
  /* Logarithmus in LaTeX: Basis 10 als lg, sonst log mit Basis. */
  function lgT(a, arg){ return (a === 10 ? '\\lg' : '\\log_{' + a + '}') + '(' + arg + ')'; }
  /* … und als HTML für die Live-Zeilen der Simulationen (Basis blau, Argument grün). */
  function lgH(a, arg){ return (a === 10 ? 'lg' : a === 'e' ? 'ln' : 'log<sub class="tx-blau">' + (a === 0.5 ? '1/2' : a) + '</sub>') + '(<span class="tx-gruen">' + arg + '</span>)'; }

  /* ---------- Aufgabenleiste (wie in den anderen Leitprogrammen) ----------
     Eine Aufgabe nach der anderen; ✓ sobald der Zustand stimmt. «überspringen» geht immer. */
  function Leiste(fig, aufgaben, sim){
    var box = fig.querySelector('.leiste'); if (!box) return function(){};
    var n = aufgaben.length, i = 0, erledigt = {};
    box.innerHTML = '<span class="ls-nr"></span><span class="ls-text"></span><span class="ls-ok" aria-live="polite"></span><button type="button" class="ls-weiter"></button><button type="button" class="ls-neu" hidden>von vorn</button>';
    var nr = box.querySelector('.ls-nr'), tx_ = box.querySelector('.ls-text'), ok = box.querySelector('.ls-ok'),
        bt = box.querySelector('.ls-weiter'), bv = box.querySelector('.ls-neu');
    function anzahl(){ var k = 0; for (var j = 0; j < n; j++) if (erledigt[j]) k++; return k; }
    function offen(ab){ for (var j = ab; j < n; j++) if (!erledigt[j]) return j; return n; }
    function zeigen(){
      if (i >= n){
        var k = anzahl();
        ok.textContent = ''; box.classList.remove('geloest');
        if (k === n){ nr.textContent = '✓'; tx_.innerHTML = 'Alle ' + n + ' Aufgaben gelöst — weiter mit ' + (sim.danach || 'dem Kontrollclip') + '.'; bt.textContent = 'nochmals'; bv.hidden = true; box.classList.add('fertig'); }
        else { nr.textContent = k + '/' + n; tx_.innerHTML = k + ' von ' + n + ' gelöst, ' + (n - k) + ' übersprungen.'; bt.textContent = 'zu den offenen ▶'; bv.hidden = false; box.classList.remove('fertig'); }
        if (sim.ende) sim.ende();
        return;
      }
      box.classList.remove('fertig'); bv.hidden = true;
      nr.textContent = (i + 1) + '/' + n; tx_.innerHTML = aufgaben[i].text; setzen(tx_);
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

  /* ---------- Kapitel 1: Potenz-Leiter ----------
     Neun Sprossen für die Exponenten −3 … 5; die Basis wählt der blaue Regler, die Sprosse der orange.
     Die Stellung ganz links ist die Basis 1/2 (Aufgabe 7: eine Basis zwischen 0 und 1), sonst 2 … 10.
     Nicht die Zahlen der Clips (2⁵ = 32, 3⁴ = 81, 10⁴, 6², ¼; Kontrolle: 4² = 16, 7² = 49, ⅛, log₃, log zur Basis ½ von 4). */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var svg = fig.querySelector('svg'), ra = fig.querySelector('[data-p=a]'), rx = fig.querySelector('[data-p=x]'),
        va = fig.querySelector('[data-v=a]'), vx = fig.querySelector('[data-v=x]'), formel = fig.querySelector('.sim-formel');
    svg.setAttribute('viewBox', '0 0 440 150');
    var merk = { lo: null, hi: null };
    function pot(a, x){ if (a < 1) return pot(Math.round(1 / a), -x); return x >= 0 ? fz(Math.pow(a, x)) : '1/' + fz(Math.pow(a, -x)); }
    function zust(){ var a = +ra.value === 1 ? 0.5 : +ra.value, x = +rx.value; return { a: a, x: x, b: Math.pow(a, x), lo: merk.lo, hi: merk.hi }; }
    function zeichnen(){
      var s = zust(), k, X, e, an, aT = s.a === 0.5 ? '1/2' : String(s.a);
      if (merk.lo === null || s.x < merk.lo) merk.lo = s.x;
      if (merk.hi === null || s.x > merk.hi) merk.hi = s.x;
      leeren(svg);
      el(svg, 'text', { x: 220, y: 18, 'text-anchor': 'middle', 'class': 'pl-t pl-basis' }, 'nach rechts: mal ' + aT + '      nach links: durch ' + aT);
      el(svg, 'line', { x1: 14, y1: 58, x2: 426, y2: 58, 'class': 'pl-holm' });
      el(svg, 'line', { x1: 14, y1: 88, x2: 426, y2: 88, 'class': 'pl-holm' });
      for (k = 0; k < 9; k++){
        e = k - 3; X = 40 + k * 45; an = e === s.x;
        el(svg, 'line', { x1: X, y1: 58, x2: X, y2: 88, 'class': 'pl-sprosse' + (an ? ' an' : '') });
        el(svg, 'text', { x: X, y: 46, 'text-anchor': 'middle', 'class': 'pl-t pl-exp' + (an ? ' an' : '') }, z(e));
        el(svg, 'text', { x: X, y: k % 2 ? 122 : 106, 'text-anchor': 'middle', 'class': 'pl-t pl-pot' + (an ? ' an' : '') }, pot(s.a, e));
      }
      el(svg, 'text', { x: 4, y: 30, 'class': 'pl-t pl-exp pl-klein' }, 'Exponent');
      el(svg, 'text', { x: 4, y: 142, 'class': 'pl-t pl-pot pl-klein' }, 'Potenz');
      va.textContent = aT; vx.textContent = z(s.x);
      var p = pot(s.a, s.x);
      formel.innerHTML = (s.a === 0.5 ? '(<span class="tx-blau">1/2</span>)' : '<span class="tx-blau">' + s.a + '</span>') + '<sup class="tx-orange">' + z(s.x) + '</sup> = <span class="tx-gruen">' + p + '</span>' +
        ' &nbsp;⟺&nbsp; <span class="nb">' + lgH(s.a, p) + ' = <span class="tx-orange">' + z(s.x) + '</span></span>';
      pr();
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.lo = null; merk.hi = null; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Zieh den Exponenten \\(x\\) einmal über den ganzen Bereich von \\(-3\\) bis \\(5\\). Achte darauf, was eine Sprosse nach rechts und eine nach links mit der Potenz macht.',
        ok: function(s){ return s.lo === -3 && s.hi === 5; } },
      { text: 'Die Leiter soll \\(\\log_4(64)\\) zeigen: Wähle die Basis und such die Sprosse mit der Potenz \\(64\\).',
        ok: function(s){ return s.a === 4 && s.x === 3; } },
      { text: 'Welcher Exponent \\(x\\) gehört zu \\(6^x = 1296\\)? Wähle die Basis und such die Sprosse.',
        ok: function(s){ return s.a === 6 && s.x === 4; } },
      { text: 'Für welche Basis \\(a\\) ist \\(\\log_a(243) = 5\\)? Stell die Basis und die Sprosse \\(5\\) ein.',
        ok: function(s){ return s.a === 3 && s.x === 5; } },
      { text: 'Jetzt unter \\(1\\): Die Leiter soll \\(\\log_7\\!\\left(\\tfrac{1}{343}\\right)\\) zeigen.',
        ok: function(s){ return s.a === 7 && s.x === -3; } },
      { text: 'Bei der Basis \\(4\\) liegt \\(64\\) auf der Sprosse \\(3\\). Finde auf dieser Leiter eine andere Basis, bei der \\(64\\) auch auf einer Sprosse liegt. Was ist dort der Logarithmus?',
        ok: function(s){ return s.a !== 4 && s.b === 64; } },
      { text: 'Eine Basis zwischen \\(0\\) und \\(1\\): Schieb den Regler der Basis ganz nach links auf \\(\\tfrac{1}{2}\\) und such die Sprosse mit der Potenz \\(8\\). Vergleiche mit \\(\\log_2(8) = 3\\): Was ist anders?',
        ok: function(s){ return s.a === 0.5 && s.x === -3; } }
    ], sim);
    ra.addEventListener('input', zeichnen); rx.addEventListener('input', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Einschachteln ----------
     Die Aufgabe gibt Basis a und Argument b vor. Der Streifen zeigt die Potenzen zwischen aⁿ und aⁿ⁺¹ (linear in der
     Potenz); der erste Regler wählt n, der zweite die Zehntel. Liegt b im Streifen, steht dort die grüne Marke.
     Nicht die Zahlen der Clips (log₂(20); Kontrolle: log₃(40)). */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var svg = fig.querySelector('svg'), rn = fig.querySelector('[data-p=n]'), rz = fig.querySelector('[data-p=z]'),
        vn = fig.querySelector('[data-v=n]'), vz = fig.querySelector('[data-v=z]'), formel = fig.querySelector('.sim-formel');
    svg.setAttribute('viewBox', '0 0 440 132');
    var A = 2, B = 50;
    function sig(v){ return +v.toPrecision(4); }
    /* Ganze Potenzen der Basis stehen exakt da (längste: 10 000 000 und 0.015625); gerundet wird nur mit «≈». */
    function exaktT(n){ return fz(+Math.pow(A, n).toPrecision(12)); }
    function zust(){
      var n = +rn.value, zz = +rz.value, x = r3(n + zz / 10), p = Math.pow(A, x);
      return { a: A, b: B, n: n, z: zz, x: x, p: p, genau: Math.abs(p - B) < 1e-9 * B };
    }
    function zeichnen(){
      var s = zust(), lo = Math.pow(A, s.n), hi = Math.pow(A, s.n + 1), x0 = 46, x1 = 394, k, X;
      function px(v){ return x0 + (v - lo) / (hi - lo) * (x1 - x0); }
      leeren(svg);
      el(svg, 'line', { x1: x0, y1: 70, x2: x1, y2: 70, 'class': 'es-achse' });
      for (k = 0; k <= 10; k++){
        X = px(Math.pow(A, s.n + k / 10));
        el(svg, 'line', { x1: X, y1: k % 10 ? 64 : 58, x2: X, y2: k % 10 ? 76 : 82, 'class': 'es-strich' });
      }
      el(svg, 'text', { x: 4, y: 100, 'class': 'es-t' }, A + ' hoch ' + z(s.n));
      el(svg, 'text', { x: 4, y: 118, 'class': 'es-t es-zahl' }, '= ' + exaktT(s.n));
      el(svg, 'text', { x: 436, y: 100, 'text-anchor': 'end', 'class': 'es-t' }, A + ' hoch ' + z(s.n + 1));
      el(svg, 'text', { x: 436, y: 118, 'text-anchor': 'end', 'class': 'es-t es-zahl' }, '= ' + exaktT(s.n + 1));
      // das Argument b: grüne Marke im Streifen oder ein Hinweis, auf welcher Seite es liegt
      if (B >= lo * (1 - 1e-12) && B <= hi * (1 + 1e-12)){
        X = px(B);
        el(svg, 'path', { d: 'M' + X + ' 56 l-7 -12 h14 z', 'class': 'es-ziel' });
        el(svg, 'text', { x: Math.min(Math.max(X, 70), 370), y: 36, 'text-anchor': 'middle', 'class': 'es-t es-zielt' }, 'b = ' + fz(B));
      } else {
        el(svg, 'text', { x: 220, y: 36, 'text-anchor': 'middle', 'class': 'es-t es-zielt' },
          B > hi ? 'b = ' + fz(B) + ' liegt weiter rechts  →' : '←  b = ' + fz(B) + ' liegt weiter links');
      }
      el(svg, 'circle', { cx: px(s.p), cy: 70, r: 6.5, 'class': 'es-punkt' });
      vn.textContent = z(s.n); vz.textContent = s.z;
      // exakt ist die Potenz bei ganzem Exponenten und bei 4 hoch n.5 (eine Zweierpotenz); alles andere ist gerundet
      var ganz = s.z === 0 || (A === 4 && s.z === 5), imStreifen = B > lo * (1 + 1e-12) && B < hi * (1 - 1e-12);
      var zeile = '<span class="tx-blau">' + A + '</span><sup class="tx-orange">' + z(s.x) + '</sup> ' + (s.genau ? '= ' + fz(B) : ganz ? '= ' + fz(+s.p.toPrecision(12)) : '≈ ' + fz(sig(s.p))) + ': ';
      zeile += s.genau ? '<b>genau</b> <span class="tx-gruen">' + fz(B) + '</span>'
        : (s.p < B ? 'kleiner als ' : 'grösser als ') + '<span class="tx-gruen">' + fz(B) + '</span>';
      if (s.genau) zeile += '<br><span class="nb">' + lgH(A, fz(B)) + ' = <span class="tx-orange">' + z(s.x) + '</span></span>';
      else if (s.p < B && Math.pow(A, s.x + 0.1) > B * (1 + 1e-12))
        zeile += '<br><span class="nb"><span class="tx-orange">' + z(s.x) + '</span> &lt; ' + lgH(A, fz(B)) + ' &lt; <span class="tx-orange">' + z(r3(s.x + 0.1)) + '</span></span>';
      else if (imStreifen)
        zeile += '<br><span class="nb"><span class="tx-orange">' + z(s.n) + '</span> &lt; ' + lgH(A, fz(B)) + ' &lt; <span class="tx-orange">' + z(s.n + 1) + '</span></span>';
      else zeile += '<br><span class="um-warte">noch nicht eingeschachtelt</span>';
      formel.innerHTML = zeile;
      pr();
    }
    var sim = { zustand: zust, zeichnen: zeichnen, danach: 'dem Kontrollclip' };
    var pr = function(){};
    function auf(a, b, text, ok, start){ return { text: text, setup: function(){ A = a; B = b; if (start != null) rn.value = start; zeichnen(); }, ok: function(s){ return s.a === a && s.b === b && ok(s); } }; }
    pr = Leiste(fig, [
      auf(2, 50, 'Die Basis ist \\(2\\), das Argument \\(50\\). Stell zuerst nur die ganzen Schritte so ein, dass \\(50\\) im Streifen liegt.',
        function(s){ return s.n === 5 && s.z === 0; }),
      auf(2, 50, 'Verfeinere mit den Zehnteln: Gesucht ist der grösste Exponent mit einer Dezimalen, dessen Potenz noch unter \\(50\\) liegt.',
        function(s){ return gl(s.x, 5.6); }, 5),
      auf(10, 7000, 'Schachtle \\(\\lg(7000)\\) genauso auf Zehntel ein: Stell den grössten Exponenten mit einer Dezimalen ein, dessen Potenz unter \\(7000\\) bleibt.',
        function(s){ return gl(s.x, 3.8); }),
      auf(4, 32, 'Basis \\(4\\), Argument \\(32\\): Hier trifft ein Exponent genau. Finde ihn.',
        function(s){ return gl(s.x, 2.5); }),
      auf(5, 100, 'Schachtle \\(\\log_5(100)\\) auf Zehntel ein: Stell die untere Grenze ein, also den grössten Exponenten mit einer Dezimalen, dessen Potenz unter \\(100\\) bleibt. Ist das auch der gerundete Wert? Schau, welchem der beiden Striche die grüne Marke näher liegt.',
        function(s){ return gl(s.x, 2.8); })
    ], sim);
    rn.addEventListener('input', zeichnen); rz.addEventListener('input', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Rechenschieber ----------
     Skala der Zehnerlogarithmen. Der erste Pfeil hat die Länge lg(u), der zweite lg(v); beim Produkt wird er
     angehängt, beim Quotienten zeigt er zurück. Die Aufgabe wählt den Modus und ob der rote Punkt lg(u + v) erscheint.
     Nicht die Zahlen der Clips (4 · 8, 32 : 4, 4 · 9, 54 : 2, 10 + 90; Kontrolle: 9 · 27, 2 · 50, 100 : 10; Kapitel 4: 8 · 125). */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var svg = fig.querySelector('svg'), ru = fig.querySelector('[data-p=u]'), rv = fig.querySelector('[data-p=v]'),
        vu = fig.querySelector('[data-v=u]'), vv = fig.querySelector('[data-v=v]'), formel = fig.querySelector('.sim-formel'),
        kopf = fig.querySelector('.rs-modus');
    svg.setAttribute('viewBox', '0 0 440 150');
    var LISTE = [1, 2, 4, 5, 8, 10, 20, 25, 40, 50, 100, 125, 200, 250, 500, 1000];
    var modus = '*', rot = false, merk = { lo: null, hi: null };
    function lg(v){ return Math.log(v) / Math.LN10; }
    function glatt(v){ var l = lg(v); return Math.abs(l - Math.round(l)) < 1e-9; }
    function zust(){
      var u = LISTE[+ru.value], v = LISTE[+rv.value];
      return { modus: modus, u: u, v: v, w: modus === '*' ? u * v : u / v, lo: merk.lo, hi: merk.hi, rot: rot };
    }
    function pfeil(xa, xb, y, klasse){
      el(svg, 'line', { x1: xa, y1: y, x2: xb, y2: y, 'class': 'rs-pfeil ' + klasse });
      if (Math.abs(xb - xa) > 2){ var d = xb > xa ? -1 : 1;
        el(svg, 'path', { d: 'M' + xb + ' ' + y + ' l' + 8 * d + ' -5 v10 z', 'class': 'rs-spitze ' + klasse }); }
    }
    function zeichnen(){
      var s = zust(), e0 = modus === '*' ? 0 : -3, x0 = 56, dx = 60, k, X;
      function px(l){ return x0 + (l - e0) * dx; }
      if (merk.lo === null || +rv.value < merk.lo) merk.lo = +rv.value;
      if (merk.hi === null || +rv.value > merk.hi) merk.hi = +rv.value;
      leeren(svg);
      el(svg, 'line', { x1: x0 - 12, y1: 96, x2: x0 + 6 * dx + 12, y2: 96, 'class': 'es-achse' });
      for (k = 0; k <= 6; k++){
        X = px(e0 + k);
        el(svg, 'line', { x1: X, y1: 88, x2: X, y2: 104, 'class': 'es-strich' });
        el(svg, 'text', { x: X, y: 120, 'text-anchor': 'middle', 'class': 'es-t rs-zahl' }, e0 + k < 0 ? String(+Math.pow(10, e0 + k).toFixed(3)) : e0 + k > 3 ? '10' + '⁴⁵⁶'.charAt(e0 + k - 4) : String(Math.pow(10, e0 + k)));
        el(svg, 'text', { x: X, y: 138, 'text-anchor': 'middle', 'class': 'es-t rs-lg' }, z(e0 + k));
      }
      el(svg, 'text', { x: 2, y: 120, 'class': 'es-t rs-zahl pl-klein' }, 'Zahl');
      el(svg, 'text', { x: 2, y: 138, 'class': 'es-t rs-lg pl-klein' }, 'lg');
      var a = px(0), b = px(lg(s.u)), c = px(lg(s.w));
      pfeil(a, b, 64, 'p1'); pfeil(b, c, 44, 'p2');
      el(svg, 'line', { x1: c, y1: 44, x2: c, y2: 96, 'class': 'rs-lot' });
      el(svg, 'text', { x: Math.max((a + b) / 2, 62), y: 82, 'text-anchor': 'middle', 'class': 'es-t rs-lg' }, 'lg(' + s.u + ')');
      el(svg, 'text', { x: Math.min(Math.max((b + c) / 2, 56), 384), y: 36, 'text-anchor': 'middle', 'class': 'es-t rs-lg' }, (modus === '*' ? '+ ' : '− ') + 'lg(' + s.v + ')');
      el(svg, 'circle', { cx: c, cy: 96, r: 6, 'class': 'rs-ziel' });
      if (rot){
        X = px(lg(s.u + s.v));
        el(svg, 'circle', { cx: X, cy: 96, r: 4.5, 'class': 'rs-rot' });
        el(svg, 'text', { x: Math.min(Math.max(X, 70), 370), y: 19, 'text-anchor': 'middle', 'class': 'es-t rs-rott' }, 'u + v = ' + (s.u + s.v));
        el(svg, 'line', { x1: X, y1: 24, x2: X, y2: 92, 'class': 'rs-rotlot' });
      }
      vu.textContent = fz(s.u); vv.textContent = fz(s.v);
      kopf.innerHTML = modus === '*' ? 'Modus: <b>multiplizieren</b> — der zweite Pfeil wird angehängt.' : 'Modus: <b>dividieren</b> — der zweite Pfeil zeigt zurück.';
      // «=» nur, wo nichts gerundet ist: lg einer Zehnerpotenz ist exakt, alles andere steht mit «≈»
      var w = r3(s.w), summe = r3(modus === '*' ? lg(s.u) + lg(s.v) : lg(s.u) - lg(s.v)), o = modus === '*' ? '+' : '−';
      var ex = glatt(s.u) && glatt(s.v) ? '=' : '≈';
      formel.innerHTML = '<span class="nb">lg(<span class="tx-gruen">' + s.u + '</span>) ' + o + ' lg(<span class="tx-gruen">' + s.v + '</span>)</span> ' + ex + ' <span class="nb"><span class="tx-orange">' + z(r3(lg(s.u))) + '</span> ' + o + ' <span class="tx-orange">' + z(r3(lg(s.v))) + '</span></span> ' + ex + ' <span class="tx-orange">' + z(summe) + '</span>' +
        '<br>Die Spitze zeigt auf <span class="tx-gruen nb">' + fz(w) + '</span>: <span class="nb">lg(<span class="tx-gruen">' + s.u + (modus === '*' ? ' · ' : ' : ') + s.v + '</span>) ' + (glatt(s.w) ? '=' : '≈') + ' <span class="tx-orange">' + z(summe) + '</span></span>' +
        (rot ? '<br><span class="tx-rot">roter Punkt: lg(' + s.u + ' + ' + s.v + ') = lg(' + (s.u + s.v) + ') ' + (glatt(s.u + s.v) ? '= ' : '≈ ') + z(r3(lg(s.u + s.v))) + '</span>' : '');
      pr();
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.lo = null; merk.hi = null; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    function auf(m, r, text, ok){ return { text: text, setup: function(){ modus = m; rot = r; zeichnen(); }, ok: function(s){ return s.modus === m && s.rot === r && ok(s); } }; }
    pr = Leiste(fig, [
      auf('*', false, 'Lass \\(u = 2\\) stehen und zieh \\(v\\) über den ganzen Bereich von \\(1\\) bis \\(1000\\). Achte auf den zweiten Pfeil: Um wie viel wächst er, wenn \\(v\\) sich verzehnfacht?',
        function(s){ return s.lo === 0 && s.hi === LISTE.length - 1; }),
      auf('*', false, 'Die beiden Pfeile sollen zusammen genau bei \\(1000\\) enden, und \\(u\\) soll \\(40\\) sein. Welches \\(v\\) gehört dazu?',
        function(s){ return s.u === 40 && s.v === 25; }),
      auf('*', false, 'Finde zwei Zahlen \\(u\\) und \\(v\\), beide grösser als \\(10\\), mit \\(\\lg(u) + \\lg(v) = 4\\).',
        function(s){ return s.u > 10 && s.v > 10 && s.u * s.v === 10000; }),
      auf('/', false, 'Jetzt wird dividiert: Der zweite Pfeil zeigt zurück. Stell \\(u = 500\\) ein und wähle \\(v\\) so, dass die Spitze bei \\(100\\) landet.',
        function(s){ return s.u === 500 && s.v === 5; }),
      auf('/', false, 'Stell \\(u = 1\\) und \\(v = 1000\\) ein. Lies \\(\\lg\\!\\left(\\tfrac{1}{1000}\\right)\\) ab und vergleiche mit \\(\\lg(1000)\\).',
        function(s){ return s.u === 1 && s.v === 1000; }),
      auf('*', true, 'Der rote Punkt zeigt \\(\\lg(u + v)\\), die Pfeilspitze \\(\\lg(u \\cdot v)\\). Finde \\(u\\) und \\(v\\), beide grösser als \\(1\\), bei denen die zwei zusammenfallen. Beweist dieser Treffer, dass \\(\\lg(u + v) = \\lg(u) + \\lg(v)\\) gilt?',
        function(s){ return s.u > 1 && s.v > 1 && s.u + s.v === s.u * s.v; })
    ], sim);
    ru.addEventListener('input', zeichnen); rv.addEventListener('input', zeichnen);
    zeichnen();
  })();

  /* ---------- Umformer für Logarithmen: jeden Schritt selbst wählen ----------
     Wie der Term-Umformer der anderen Leitprogramme (HOWTO-leitprogramme §8d), aber ohne Termkern: Eine Aufgabe ist
     ein kleiner Graph von Knoten
       { t: 'LaTeX der Zeile' (fehlt bei reinen Eingabeknoten), frage: 'Text über den Knöpfen',
         w: [[Knopftext, Ziel | '!Fehler' | '?Umweg', Regel (steht orange neben der Zeile), Hinweis], …]
         feld: { muster, pruef(e) → null | Meldung ('~…' = grauer Hinweis), beispiel: { Feld: richtige Eingabe }, nach, op }
         L: 'T' — Endknoten: fertig umgeformt. }
     Das Feld L hält die Schnittstelle des Prüfwerkzeugs .claude/tools/pruef-umformer.mjs ein (Endknoten = Knoten mit L). */
  function Umformer(fig){
    var verl = fig.querySelector('.uf-verlauf'), frage = fig.querySelector('.uf-frage'), wahl = fig.querySelector('.uf-wahl'),
        rueck = fig.querySelector('.uf-rueck'), zur = fig.querySelector('.uf-zurueck');
    var A = null, pfad = [], ops = [], fertig = false, pruefen = function(){};
    function knoten(id){ return A.k[id]; }
    function meldung(cls, html){ rueck.className = 'uf-rueck ' + cls; rueck.innerHTML = html; setzen(rueck); }
    function zeichnen(){
      if (!A){ verl.innerHTML = ''; frage.innerHTML = ''; wahl.innerHTML = ''; return; }
      var html = '', erste = true;
      pfad.forEach(function(id, j){
        var K = knoten(id); if (!K.t) return;
        html += '<div class="uf-zeile"><span class="uf-gl">\\(' + (erste ? '' : '= ') + K.t + '\\)</span><span class="uf-op">' + (ops[j] ? ops[j] : '') + '</span></div>';
        erste = false;
      });
      verl.innerHTML = html;
      var K = knoten(pfad[pfad.length - 1]);
      zur.disabled = pfad.length < 2 || fertig;
      if (fertig){
        frage.innerHTML = '';
        wahl.innerHTML = '<div class="uf-loesung">\\(' + knoten(pfad[0]).t + ' = ' + K.t + '\\)' + (A.bed ? ' &nbsp; ' + A.bed : '') + '</div>';
      } else if (K.w){
        frage.innerHTML = K.frage || 'Wähle den nächsten Schritt:';
        wahl.innerHTML = K.w.map(function(o, j){ return '<button type="button" class="uf-knopf" data-j="' + j + '">' + o[0] + '</button>'; }).join('');
        wahl.querySelectorAll('.uf-knopf').forEach(function(b){ b.addEventListener('click', function(){ waehle(+b.dataset.j); }); });
      } else if (K.feld){
        frage.innerHTML = K.frage || 'Schreib die Zahlen der nächsten Zeile:';
        wahl.innerHTML = '<span class="uf-feld">' + K.feld.muster.replace(/«(\w+)»/g, function(m, f){
          return '<input type="text" inputmode="text" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="' + (K.feld.namen && K.feld.namen[f] || 'Zahl') + '" data-f="' + f + '" class="uf-schmal">'; })
          + '</span><button type="button" class="uf-pruefen">Prüfen</button>';
        wahl.querySelector('.uf-pruefen').addEventListener('click', feldPruefen);
        wahl.querySelectorAll('input').forEach(function(i){ i.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') feldPruefen(); }); });
      }
      setzen(verl); setzen(frage); setzen(wahl);
    }
    function weiter(ziel, op, hinweis){
      ops[pfad.length - 1] = op || '';
      pfad.push(ziel); ops.push('');
      if (knoten(ziel).L != null) fertig = true;
      if (fertig) meldung('richtig', '✓ Fertig' + (hinweis ? ' — ' + hinweis : '.'));
      else if (hinweis) meldung('hinweis', hinweis); else { rueck.className = 'uf-rueck'; rueck.innerHTML = ''; }
      zeichnen();
      if (fertig) pruefen();
    }
    function waehle(j){
      var o = knoten(pfad[pfad.length - 1]).w[j];
      if (typeof o[1] === 'string' && o[1].charAt(0) === '!') return meldung('falsch', o[1].slice(1));
      if (typeof o[1] === 'string' && o[1].charAt(0) === '?') return meldung('hinweis', o[1].slice(1));
      weiter(o[1], o[2], o[3]);
    }
    function feldPruefen(){
      var F = knoten(pfad[pfad.length - 1]).feld, e = {}, leer = false;
      wahl.querySelectorAll('input').forEach(function(i){ e[i.dataset.f] = i.value; if (!i.value.trim()) leer = true; });
      if (leer) return meldung('hinweis', 'Fülle alle Felder aus.');
      var f = F.pruef(e);
      if (f === null) return weiter(F.nach, F.op, F.richtig);
      if (f.charAt(0) === '~') return meldung('hinweis', f.slice(1));
      meldung('falsch', f);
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
  function umformerSim(id, aufgaben){
    var fig = document.getElementById(id); if (!fig) return;
    var U = Umformer(fig);
    fig.__aufgaben = aufgaben; fig.__U = U;      // Testhaken (.claude/tools/pruef-umformer.mjs)
    var sim = { zustand: U.zustand, aufraeumen: function(){}, ende: U.leeren, danach: 'dem Kontrollclip' };
    var pr = Leiste(fig, aufgaben.map(function(a){
      return { text: a.text, setup: function(){ U.laden(a); }, ok: function(s){ return s.fertig && s.aufgabe === a; } }; }), sim);
    U.setPruefen(pr);
  }
  /* NF: Zahlenfelder «p», «q», … in einer vorgegebenen Zeile. soll = { Feld: 'Zahl oder Bruch' };
     o.fehler = [[{ Feld: Zahl }, Meldung], …] für typische falsche Zahlen. */
  function NF(muster, soll, nach, o){
    o = o || {};
    var felder = Object.keys(soll);
    function trifft(e, w){ return felder.every(function(f){ return gl(zahl(e[f]).wert, typeof w[f] === 'number' ? w[f] : zahl(w[f]).wert); }); }
    return { muster: muster, beispiel: soll, nach: nach, op: o.op, richtig: o.richtig, namen: o.namen,
      pruef: function(e){
        for (var i = 0; i < felder.length; i++) if (isNaN(zahl(e[felder[i]]).wert)) return '~Gib in jedes Feld eine Zahl ein, zum Beispiel <code>3</code>, <code>-2</code> oder <code>1/2</code>.';
        if (trifft(e, soll)) return null;
        for (var q = 0; o.fehler && q < o.fehler.length; q++) if (trifft(e, o.fehler[q][0])) return o.fehler[q][1];
        return o.tipp || 'Noch nicht richtig. Rechne jeden Logarithmus einzeln nach: Basis hoch was gibt das Argument?';
      } };
  }
  var R = { prod: 'Produktregel', quot: 'Quotientenregel', pot: 'Potenzregel', aus: 'ausrechnen' };

  /* ---------- Kapitel 4: zerlegen und zusammenfassen (Umformer) ----------
     Nicht die Terme der Clips (log₂(8²), lg(√1000), lg(100x³/y), 3 · log₆(2) + log₆(27), 2 · lg(5) + lg(4) und dessen Zahlen;
     Kontrolle: log₃(9⁵), lg(∛100), log₂(8x⁵), 3 · lg(2) + lg(125)). */
  umformerSim('sim4', [
    { text: 'Zerlege \\(\\lg(1000\\,x^2)\\) für \\(x \\gt 0\\).', bed: '(\\(x \\gt 0\\))', k: {
      a: { t: '\\lg(1000\\,x^2)', w: [['Produktregel: \\(\\lg(1000) + \\lg(x^2)\\)', 'b', R.prod],
        ['den Exponenten \\(2\\) nach vorn: \\(2 \\cdot \\lg(1000\\,x)\\)', '!Der Exponent \\(2\\) gehört nur zu \\(x\\), nicht zum ganzen Produkt \\(1000\\,x\\). Zerlege zuerst das Produkt.'],
        ['\\(\\lg(1000) \\cdot \\lg(x^2)\\)', '!Aus einem Produkt im Argument wird eine <b>Summe</b> von Logarithmen, kein Produkt.']] },
      b: { t: '\\lg(1000) + \\lg(x^2)', frage: 'Rechne \\(\\lg(1000)\\) aus und hol den Exponenten nach vorn:',
        feld: NF('\\(=\\) «p» \\(+\\) «q» \\(\\cdot\\ \\lg(x)\\)', { p: '3', q: '2' }, 'c', { op: R.aus + ', ' + R.pot,
          fehler: [[{ p: 1000, q: 2 }, 'Die \\(1000\\) steht noch im Logarithmus: \\(\\lg(1000) = 3\\), denn \\(10^3 = 1000\\).'],
                   [{ p: 3, q: 1 }, 'Der Exponent \\(2\\) von \\(x^2\\) kommt als Faktor vor \\(\\lg(x)\\).'],
                   [{ p: 4, q: 2 }, '\\(1000 = 10^3\\): Zähl die Nullen, nicht die Stellen.']] }) },
      c: { t: '3 + 2 \\cdot \\lg(x)', L: 'T' } } },
    { text: 'Zerlege \\(\\log_3\\!\\left(\\dfrac{9a}{b^2}\\right)\\) für \\(a, b \\gt 0\\).', bed: '(\\(a, b \\gt 0\\))', k: {
      a: { t: '\\log_3\\!\\left(\\dfrac{9a}{b^2}\\right)', w: [['Quotientenregel: \\(\\log_3(9a) - \\log_3(b^2)\\)', 'b', R.quot],
        ['\\(\\dfrac{\\log_3(9a)}{\\log_3(b^2)}\\)', '!Aus einem Quotienten im Argument wird eine <b>Differenz</b> von Logarithmen, kein Quotient von Logarithmen.'],
        ['\\(\\log_3(9a) - 2\\)', '!\\(\\log_3(b^2)\\) ist keine feste Zahl: Der Exponent \\(2\\) wird zum Faktor, \\(\\log_3(b)\\) bleibt stehen.']] },
      b: { t: '\\log_3(9a) - \\log_3(b^2)', w: [['Produktregel auf \\(\\log_3(9a)\\), Potenzregel auf \\(\\log_3(b^2)\\)', 'c', R.prod + ', ' + R.pot],
        ['\\(9 \\cdot \\log_3(a) - 2 \\cdot \\log_3(b)\\)', '!Die \\(9\\) ist ein Faktor im Argument, kein Exponent: \\(\\log_3(9a) = \\log_3(9) + \\log_3(a)\\).']] },
      c: { t: '\\log_3(9) + \\log_3(a) - 2 \\cdot \\log_3(b)', frage: 'Rechne \\(\\log_3(9)\\) aus:',
        feld: NF('\\(=\\) «p» \\(+\\ \\log_3(a) - 2 \\cdot \\log_3(b)\\)', { p: '2' }, 'd', { op: R.aus,
          fehler: [[{ p: 9 }, 'Die \\(9\\) steht noch im Logarithmus: \\(3\\) hoch was gibt \\(9\\)?'],
                   [{ p: 3 }, '\\(3^2 = 9\\): Der Logarithmus ist der Exponent \\(2\\), nicht die Basis \\(3\\).']] }) },
      d: { t: '2 + \\log_3(a) - 2 \\cdot \\log_3(b)', L: 'T' } } },
    { text: 'Fasse zusammen und rechne aus: \\(2 \\cdot \\lg(4) + \\lg(625)\\).', k: {
      a: { t: '2 \\cdot \\lg(4) + \\lg(625)', w: [['den Faktor \\(2\\) als Exponent ins Argument: \\(\\lg(4^2) + \\lg(625)\\)', 'b', R.pot],
        ['\\(2 \\cdot \\lg(4 \\cdot 625)\\)', '!Der Faktor \\(2\\) gehört nur zu \\(\\lg(4)\\). Bring ihn zuerst als Exponent ins Argument.'],
        ['\\(\\lg(2 \\cdot 4 + 625)\\)', '!Ein Faktor vor dem Logarithmus wird zum <b>Exponenten</b> im Argument, und aus der Summe der Logarithmen wird ein Produkt.']] },
      b: { t: '\\lg(16) + \\lg(625)', w: [['Produktregel: \\(\\lg(16 \\cdot 625)\\)', 'c', R.prod],
        ['\\(\\lg(16 + 625)\\)', '!Für eine Summe im Argument gibt es kein Gesetz. Aus der Summe zweier Logarithmen wird ein <b>Produkt</b> im Argument.']] },
      c: { t: '\\lg(10\\,000)', feld: NF('\\(=\\) «w»', { w: '4' }, 'd', { op: R.aus,
        fehler: [[{ w: 10000 }, 'Das ist das Argument. Gesucht ist sein Zehnerlogarithmus: \\(10\\) hoch was gibt \\(10\\,000\\)?'],
                 [{ w: 5 }, '\\(10\\,000 = 10^4\\): Zähl die Nullen, nicht die Stellen.']] }) },
      d: { t: '4', L: 'T' } } },
    { text: 'Fasse zu einem einzigen Logarithmus zusammen: \\(3 \\cdot \\log_2(x) - \\tfrac{1}{2} \\cdot \\log_2(y)\\) für \\(x, y \\gt 0\\).', bed: '(\\(x, y \\gt 0\\))', k: {
      a: { t: '3 \\cdot \\log_2(x) - \\tfrac{1}{2} \\cdot \\log_2(y)', w: [['beide Faktoren als Exponenten ins Argument', 'b', R.pot],
        ['\\(\\log_2(3x) - \\log_2\\!\\left(\\tfrac{y}{2}\\right)\\)', '!Ein Faktor vor dem Logarithmus wird zum <b>Exponenten</b>, nicht zum Faktor im Argument.'],
        ['\\(\\left(3 - \\tfrac{1}{2}\\right) \\cdot \\log_2(x - y)\\)', '!Die beiden Logarithmen haben verschiedene Argumente. Die Faktoren lassen sich nicht zusammenziehen, und für eine Differenz im Argument gibt es kein Gesetz.']] },
      b: { frage: 'Welche Exponenten bekommen \\(x\\) und \\(y\\)?',
        feld: NF('\\(= \\log_2\\!\\left(x^{m}\\right) - \\log_2\\!\\left(y^{n}\\right)\\) &nbsp;mit \\(m =\\) «m» und \\(n =\\) «n»', { m: '3', n: '1/2' }, 'c', {
          tipp: 'Noch nicht richtig. Jeder Faktor vor einem Logarithmus wird unverändert zum Exponenten in dessen Argument.',
          fehler: [[{ m: 3, n: 2 }, 'Der Faktor \\(\\tfrac{1}{2}\\) wird unverändert zum Exponenten: \\(y^{1/2}\\), nicht \\(y^2\\).'],
                   [{ m: 3, n: -0.5 }, 'Das Minus bleibt vor dem Logarithmus stehen. Der Exponent ist \\(\\tfrac{1}{2}\\).']] }) },
      c: { t: '\\log_2(x^3) - \\log_2\\!\\left(\\sqrt{y}\\right)', w: [['Quotientenregel: \\(\\log_2\\!\\left(\\dfrac{x^3}{\\sqrt{y}}\\right)\\)', 'd', R.quot],
        ['\\(\\log_2\\!\\left(x^3 - \\sqrt{y}\\right)\\)', '!Aus der Differenz zweier Logarithmen wird ein <b>Quotient</b> im Argument, keine Differenz.'],
        ['\\(\\dfrac{\\log_2(x^3)}{\\log_2(\\sqrt{y})}\\)', '!Der Quotient gehört <b>ins</b> Argument: Gesucht ist ein einziger Logarithmus.']] },
      d: { t: '\\log_2\\!\\left(\\dfrac{x^3}{\\sqrt{y}}\\right)', L: 'T' } } },
    { text: 'Zerlege \\(\\lg\\!\\left(\\sqrt{10x}\\right)\\) für \\(x \\gt 0\\).', bed: '(\\(x \\gt 0\\))', k: {
      a: { t: '\\lg\\!\\left(\\sqrt{10x}\\right)', w: [['die Wurzel als Exponent \\(\\tfrac{1}{2}\\) lesen und nach vorn holen', 'b', R.pot],
        ['\\(\\sqrt{\\lg(10x)}\\)', '!Die Wurzel im Argument wird zum <b>Faktor</b> \\(\\tfrac{1}{2}\\) vor dem Logarithmus, nicht zur Wurzel aus dem Logarithmus. Probe mit \\(x = 10\\): \\(\\lg(\\sqrt{100}) = 1\\), aber \\(\\sqrt{\\lg(100)} = \\sqrt{2}\\).'],
        ['\\(\\lg(\\sqrt{10}) + \\lg(\\sqrt{x})\\)', 'c2', R.prod, 'Geht auch: Die Wurzel verteilt sich über das Produkt. Jetzt braucht jeder Teil die Potenzregel.']] },
      b: { t: '\\tfrac{1}{2} \\cdot \\lg(10x)', w: [['Produktregel in der Klammer: \\(\\tfrac{1}{2} \\cdot \\big(\\lg(10) + \\lg(x)\\big)\\)', 'c', R.prod],
        ['\\(\\tfrac{1}{2} \\cdot \\lg(10) + \\lg(x)\\)', '!Der Faktor \\(\\tfrac{1}{2}\\) gilt für den ganzen Logarithmus, also für beide Summanden.']] },
      c: { t: '\\tfrac{1}{2} \\cdot \\big(\\lg(10) + \\lg(x)\\big)',
        feld: NF('\\(=\\) «p» \\(+\\) «q» \\(\\cdot\\ \\lg(x)\\)', { p: '1/2', q: '1/2' }, 'd', { op: R.aus,
          fehler: [[{ p: 1, q: 0.5 }, '\\(\\lg(10) = 1\\), und der Faktor \\(\\tfrac{1}{2}\\) gilt auch für diesen Summanden.'],
                   [{ p: 0.5, q: 1 }, 'Der Faktor \\(\\tfrac{1}{2}\\) gilt für beide Summanden in der Klammer.'],
                   [{ p: 5, q: 0.5 }, '\\(\\lg(10) = 1\\), denn \\(10^1 = 10\\). Die Hälfte davon ist \\(\\tfrac{1}{2}\\).']] }) },
      c2: { t: '\\lg(\\sqrt{10}) + \\lg(\\sqrt{x})',
        feld: NF('\\(=\\) «p» \\(+\\) «q» \\(\\cdot\\ \\lg(x)\\)', { p: '1/2', q: '1/2' }, 'd', { op: R.pot,
          fehler: [[{ p: 1, q: 0.5 }, '\\(\\sqrt{10} = 10^{1/2}\\): Der Zehnerlogarithmus ist \\(\\tfrac{1}{2}\\).'],
                   [{ p: 0.5, q: 2 }, 'Die Wurzel ist der Exponent \\(\\tfrac{1}{2}\\), nicht \\(2\\).']] }) },
      d: { t: '\\tfrac{1}{2} + \\tfrac{1}{2} \\cdot \\lg(x)', L: 'T' } } }
  ]);

  /* ---------- Kapitel 5: Basiswechsel ----------
     Zwei Balken: log_c(b) (grün, Zähler) und log_c(a) (blau, Nenner). Die Hilfsbasis c ändert beide Balken, der
     Quotient bleibt. Fester Massstab (grösster Wert: log₂(1000) ≈ 9.97), damit man die Balken mit c wachsen sieht.
     Nicht die Zahlen der Clips (log₂(20), log₄(8), log₈(4); Kontrolle: log₅(12), log₉(243), log₂(7), log₂(80)). */
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var svg = fig.querySelector('svg'), ra = fig.querySelector('[data-p=a]'), rb = fig.querySelector('[data-p=b]'), rc = fig.querySelector('[data-p=c]'),
        va = fig.querySelector('[data-v=a]'), vb = fig.querySelector('[data-v=b]'), vc = fig.querySelector('[data-v=c]'), formel = fig.querySelector('.sim-formel');
    svg.setAttribute('viewBox', '0 0 440 112');
    var ZL = [2, 3, 4, 5, 8, 9, 10, 16, 25, 27, 32, 64, 81, 100, 125, 1000];
    var CL = [[2, 'log₂', 2], [3, 'log₃', 3], [10, 'lg', 10], [Math.E, 'ln', 'e']];
    var gesehen = {};
    function zust(){
      var a = ZL[+ra.value], b = ZL[+rb.value], ci = +rc.value, k = 0, j;
      for (j in gesehen) k++;
      return { a: a, b: b, ci: ci, wert: Math.log(b) / Math.log(a), gesehen: k };
    }
    function balken(y, w, klasse, name, wert){
      el(svg, 'text', { x: 4, y: y + 17, 'class': 'es-t ' + klasse + '-t' }, name);
      el(svg, 'rect', { x: 92, y: y, width: Math.max(w, 1.5), height: 24, rx: 3, 'class': klasse });
      el(svg, 'text', { x: 92 + Math.max(w, 1.5) + 7, y: y + 17, 'class': 'es-t' }, wert);
    }
    function zeichnen(){
      var s = zust(), C = CL[s.ci], zb = Math.log(s.b) / Math.log(C[0]), za = Math.log(s.a) / Math.log(C[0]), B = 27;
      gesehen[s.ci] = 1;
      leeren(svg);
      // gerundete Werte tragen «≈»; ein Quotient aus gerundeten Werten wird nicht mit «=» vorgerechnet
      var nah = function(v){ return gl(v, r3(v)); };
      balken(14, zb * B, 'bw-z', C[1] + '(' + s.b + ')', (nah(zb) ? '' : '≈ ') + z(r3(zb)));
      balken(56, za * B, 'bw-n', C[1] + '(' + s.a + ')', (nah(za) ? '' : '≈ ') + z(r3(za)));
      el(svg, 'text', { x: 92, y: 104, 'class': 'es-t bw-q' }, 'oben durch unten' + (nah(zb) && nah(za) ? ': ' + z(r3(zb)) + ' : ' + z(r3(za)) + (nah(s.wert) ? ' = ' : ' ≈ ') : nah(s.wert) ? ': genau ' : ' ≈ ') + z(r3(s.wert)));
      va.textContent = s.a; vb.textContent = fz(s.b); vc.textContent = C[2] + ' (' + C[1] + ')';
      var name = function(arg){ return C[2] === 10 ? 'lg(' + arg + ')' : C[2] === 'e' ? 'ln(' + arg + ')' : 'log<sub>' + C[2] + '</sub>(' + arg + ')'; };
      formel.innerHTML = '<span class="nb">' + lgH(s.a, s.b) + '</span> = <span class="nb">' + name('<span class="tx-gruen">' + s.b + '</span>') + ' : ' + name('<span class="tx-blau">' + s.a + '</span>') + '</span>' +
        (gl(s.wert, r3(s.wert)) ? ' = ' : ' ≈ ') + '<span class="tx-orange">' + z(r3(s.wert)) + '</span>';
      pr();
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var j in gesehen) delete gesehen[j]; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Eingestellt ist \\(\\log_2(10)\\). Schalte die Hilfsbasis \\(c\\) durch alle vier Stellungen. Was ändert sich, was bleibt gleich?',
        ok: function(s){ return s.a === 2 && s.b === 10 && s.gesehen === 4; } },
      { text: 'Stell \\(\\log_8(32)\\) ein und wähle die Hilfsbasis so, dass oben und unten ganze Zahlen stehen.',
        ok: function(s){ return s.a === 8 && s.b === 32 && s.ci === 0; } },
      { text: 'Eingestellt ist \\(\\log_5(25) = 2\\). Vertausche Basis und Argument. Was geschieht mit dem Wert?',
        setup: function(){ ra.value = ZL.indexOf(5); rb.value = ZL.indexOf(25); zeichnen(); },
        ok: function(s){ return s.a === 25 && s.b === 5; } },
      { text: 'Finde eine Basis \\(a\\) und ein Argument \\(b\\) mit \\(\\log_a(b) = \\tfrac{4}{5}\\).',
        ok: function(s){ return gl(s.wert, 4 / 5); } },
      { text: 'Das Argument steht jetzt auf \\(1000\\). Für welche Basis \\(a\\) ist \\(\\log_a(1000) = 1.5\\)? Stell sie ein.',
        setup: function(){ rb.value = ZL.indexOf(1000); zeichnen(); },
        ok: function(s){ return s.b === 1000 && gl(s.wert, 1.5); } }
    ], sim);
    [ra, rb, rc].forEach(function(r){ r.addEventListener('input', zeichnen); });
    zeichnen();
  })();

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function istPotenz(b, a){ var v = 1; while (v < b) v *= a; return v === b; }

    /* Feste Aufgaben, die eine Zufallsübung nicht stellen darf (HOWTO §15): was in Clips (Beispiele, Fragen),
       Simulationen (Leistenziele), Umformer, Festhalten, Kapitelaufgaben, Vortest und Gesamttest als Aufgabe oder
       Beispiel GESTELLT ist — nicht jeder Zwischenschritt einer Lösung, sonst blieben den Übungen nur die schweren
       Fälle (Prüfung 25.12.2026). Jeder Logarithmus hat den Schlüssel «Basis|Argument»
       (Argument als Zahl, neun gültige Stellen); Summen und Differenzen mehrerer Logarithmen hängen die Schlüssel
       aneinander («6|4+6|9», «2*10|5+10|40»), Potenzen und Wurzeln im Argument tragen zusätzlich ihre Bauart
       («P:2:8:2» für log₂(8²), «W:10:1000:2» für lg(√1000)). Die Liste füllt und prüft
       scripts/lp/logarithmen/pruefe_sperre.mjs aus Seite, Clips und PDFs; SPERRE_HAND sind Terme mit Variablen,
       die der Prüfer nicht ausrechnen kann. */
    var SPERRE = ['-10|4', '-10|6', '-2|3', '-3|2', '-3|4', '-5|2', '-5|8', '0.25|16', '0.3333333333333333|9', '0.5|0.25', '0.5|4', '0.5|8', '100|0.1', '100|1000', '10|0.000001', '10|0.001', '10|0.01', '10|0.1', '10|0.3', '10|10', '10|100', '10|1000', '10|10000', '10|100000', '10|1000000', '10|14', '10|2+10|50', '10|20', '10|25', '10|25+10|4', '10|25+10|40', '10|250', '10|250+10|4', '10|30', '10|350', '10|4', '10|40', '10|48', '10|48-10|6', '10|5', '10|50', '10|500-10|5', '10|6', '10|70', '10|7000', '10|78', '10|80', '10|90', '11|121', '125|25', '12|3', '12|3+12|48', '12|48', '16|4', '16|8', '2*10|5+10|4', '2*3|6-3|4', '25|5', '27|81', '2|0.03125', '2|0.125', '2|0.25', '2|1', '2|10', '2|100', '2|12', '2|20', '2|24', '2|25', '2|3', '2|32', '2|36', '2|36-2|3', '2|4', '2|49', '2|5', '2|50', '2|64', '2|7', '2|8', '3*6|2+6|27', '32|16', '36|6', '3|0.012345679', '3|0.037037037', '3|0.111111111', '3|1', '3|2', '3|243', '3|27', '3|4', '3|40', '3|50', '3|54', '3|54-3|2', '3|6', '3|7', '3|729', '3|81', '3|9', '49|7', '4|1024', '4|16', '4|2', '4|2+4|8', '4|256', '4|32', '4|5', '4|64', '4|8', '5|0.0016', '5|100', '5|1000', '5|1000-5|8', '5|12', '5|125', '5|2', '5|25', '5|50', '5|50-5|2', '5|6', '5|6+5|7', '5|625', '5|7', '5|8', '5|9', '6|1296', '6|18', '6|2', '6|216', '6|27', '6|36', '6|4', '6|4+6|9', '6|40', '6|8', '6|9', '7|0.0029154519', '7|2', '7|3', '7|300', '7|343', '7|49', '8|1', '8|2', '8|32', '8|4', '8|64', '9|243', '9|27', '9|3', '9|7', '9|81', 'P:10:1000:2', 'P:2:4:7', 'P:2:8:2', 'P:3:27:4', 'P:3:9:5', 'P:5:5:-4', 'U:11|121', 'U:3|243', 'U:7|343', 'W:10:1000:2', 'W:10:100:3', 'W:10:10:2', 'W:5:25:3', 'W:7:7:2'];
    var SPERRE_HAND = ['Z:10:100:3:/1', 'Z:3:9:1:/2', 'Z:2:16:1:/4', 'Z:10:1000:2:/0.5'];
    function atom(a, b){ return a + '|' + (+(+b).toPrecision(9)); }
    function gesperrtTerm(t){ return SPERRE.indexOf(t) >= 0 || SPERRE_HAND.indexOf(t) >= 0; }
    function gesperrt(A){ return A.term ? gesperrtTerm(A.term) : false; }
    window.__lpLog = { atom: atom, gesperrt: gesperrtTerm, sperre: SPERRE };   // Testhaken (pruefe_sperre.mjs)

    /* Typen mit Zahlenfeldern: neu() liefert { term, text, soll: {Feld: Zahl}, falsch: [[{Feld: Zahl}, Meldung, Stichwort]], tipp, weg }. */
    function zahlTyp(felder, muster, neu){
      function trifft(e, w){ return felder.every(function(f){ return gl(zahl(e[f]).wert, w[f]); }); }
      function kand(A){ var aus = []; (A.falsch || []).forEach(function(k){
        if (felder.every(function(f){ return gl(k[0][f], A.soll[f]); })) return;
        if (aus.some(function(q){ return felder.every(function(f){ return gl(k[0][f], q[0][f]); }); })) return;
        aus.push(k); }); return aus; }
      return { felder: felder, muster: muster, neu: neu, schmal: true,
        eingabe: function(A){ var o = {}; felder.forEach(function(f){ o[f] = String(A.soll[f]); }); return o; },
        fehler: function(A){
          var k = kand(A).map(function(q){ var o = {}; felder.forEach(function(f){ o[f] = String(q[0][f]); }); return [o, q[2]]; });
          var o2 = {}; felder.forEach(function(f){ o2[f] = String(A.soll[f] + 1000); }); k.push([o2, null]);
          return k;
        },
        pruefen: function(A, e){
          for (var i = 0; i < felder.length; i++) if (isNaN(zahl(e[felder[i]]).wert)) return '~Gib in jedes Feld eine Zahl ein, zum Beispiel <code>49</code> oder <code>-7</code>.';
          if (trifft(e, A.soll)) return null;
          var k = kand(A);
          for (var j = 0; j < k.length; j++) if (trifft(e, k[j][0])) return k[j][1];
          return A.tipp;
        },
        loesung: function(A){ return A.weg; } };
    }
    /* Typ mit einer Zahl als gekürztem Bruch in einem Feld: neu() liefert { term, text, P, Q, falsch: [[p, q, Meldung, Stichwort]], tipp, weg }. */
    function bruchZahlTyp(neu){
      function kand(A){ var aus = []; (A.falsch || []).forEach(function(k){
        if (k[0] * A.Q === A.P * k[1] || aus.some(function(q){ return k[0] * q[1] === q[0] * k[1]; })) return;
        aus.push(k); }); return aus; }
      function txt(p, q){ var g = ggT(p, q) || 1; p /= g; q /= g; if (q < 0){ p = -p; q = -q; } return q === 1 ? String(p) : p + '/' + q; }
      return { felder: ['q'], muster: '\\(=\\) {q}', neu: neu, schmal: true,
        eingabe: function(A){ return { q: txt(A.P, A.Q) }; },
        fehler: function(A){ return kand(A).map(function(k){ return [{ q: txt(k[0], k[1]) }, k[3]]; }).concat([[{ q: txt(A.P + 7 * A.Q, A.Q) }, null]]); },
        pruefen: function(A, e){ return bruchZahlPruefen(e.q, A.P, A.Q, kand(A).map(function(k){ return [k[0], k[1], k[2]]; }), A.tipp, A.streng); },
        zusatz: function(A, e){ var b = bruchZahl(e.q); return b && !b.gekuerzt ? ' Gekürzt: \\(' + bruchT(A.P, A.Q) + '\\).' : ''; },
        loesung: function(A){ return A.weg; } };
    }

    function bruchT(p, q){ var g = ggT(p, q) || 1; p /= g; q /= g; if (q < 0){ p = -p; q = -q; } return q === 1 ? String(p) : (p < 0 ? '-' : '') + '\\tfrac{' + Math.abs(p) + '}{' + q + '}'; }
    function potT(a, n){ return n >= 0 ? fzT(Math.pow(a, n)) : '\\tfrac{1}{' + fzT(Math.pow(a, -n)) + '}'; }
    function wurzT(k, innen){ return k === 2 ? '\\sqrt{' + innen + '}' : '\\sqrt[' + k + ']{' + innen + '}'; }
    /* Zahlen, mit denen «lg(2) ≈ 0.301, lg(3) ≈ 0.477» zerlegt werden kann: [LaTeX, Zähler, Nenner] aus 2, 3, 10, 100. */
    var ZERLEGBAR = [['6', [2, 3], []], ['20', [2, 10], []], ['30', [3, 10], []], ['60', [2, 3, 10], []], ['200', [2, 100], []],
      ['300', [3, 100], []], ['600', [2, 3, 100], []], ['5', [10], [2]], ['50', [100], [2]], ['1.5', [3], [2]], ['15', [3, 10], [2]],
      ['150', [3, 100], [2]], ['0.2', [2], [10]], ['0.3', [3], [10]], ['0.6', [2, 3], [10]], ['\\tfrac{2}{3}', [2], [3]],
      ['\\tfrac{1}{2}', [], [2]], ['\\tfrac{1}{3}', [], [3]], ['\\tfrac{10}{3}', [10], [3]], ['0.02', [2], [100]], ['0.03', [3], [100]],
      ['4', [2, 2], []], ['9', [3, 3], []], ['12', [2, 2, 3], []], ['18', [2, 3, 3], []], ['40', [2, 2, 10], []], ['90', [3, 3, 10], []],
      ['120', [2, 2, 3, 10], []], ['180', [2, 3, 3, 10], []], ['400', [2, 2, 100], []], ['4.5', [3, 3], [2]], ['0.06', [2, 3], [100]],
      ['0.4', [2, 2], [10]], ['0.9', [3, 3], [10]], ['2000', [2, 10, 100], []], ['3000', [3, 10, 100], []], ['\\tfrac{100}{3}', [100], [3]]];
    var LGW = { 2: 0.301, 3: 0.477, 10: 1, 100: 2 };
    /* k · log_a(u) ± log_a(v) mit ganzzahligem Ergebnis n — alle Fälle einmal vorab gesucht. */
    var FAKTOR = (function(){
      var aus = [];
      [2, 3, 4, 5, 6, 10, 12].forEach(function(a){
        [2, 3].forEach(function(k){
          for (var u = 2; u <= 12; u++){
            if (istPotenz(u, a)) continue;
            for (var n = 1; n <= 4; n++){
              var an = Math.pow(a, n), uk = Math.pow(u, k);
              if (uk > 216) continue;                    // im Kopf: u hoch k höchstens 216, der zweite Logarithmus höchstens von 100
              if (an % uk === 0 && an / uk >= 2 && an / uk <= 100 && !istPotenz(an / uk, a)) aus.push([a, k, u, '+', an / uk, n]);
              if (uk % an === 0 && uk / an >= 2 && uk / an <= 100 && !istPotenz(uk / an, a)) aus.push([a, k, u, '-', uk / an, n]);
            }
          }
        });
      });
      return aus;
    })();

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      'uebersetzen': zahlTyp(['a', 'b', 'x'], '', function(){
        var a, x, b, hin = Math.random() < 0.5;
        do { a = zufallG(2, 12); x = zufall([-3, -2, -1, 2, 3, 4, 5, 6]); } while (Math.pow(a, Math.abs(x)) > 10000);
        b = Math.pow(a, x);
        var pot = a + '^{' + x + '} = ' + potT(a, x), log = '\\log_{' + a + '}\\!\\left(' + potT(a, x) + '\\right) = ' + x;
        return { term: atom(a, b), schl: atom(a, b) + (hin ? ':hin' : ':zurück'), soll: { a: a, b: b, x: x },
          text: hin ? 'Schreib als Logarithmusgleichung: \\(' + pot + '\\).' : 'Schreib als Potenzgleichung: \\(' + log + '\\).',
          muster: hin ? 'Logarithmus zur Basis {a} von {b} \\(=\\) {x}' : '{a} hoch {x} \\(=\\) {b}',
          falsch: [[{ a: b, b: a, x: x }, 'Basis und Argument sind vertauscht: Die Basis der Potenz bleibt die Basis des Logarithmus.', 'vertauscht'],
                   [{ a: x, b: b, x: a }, 'Basis und Exponent sind vertauscht: Der Logarithmus ist der <b>Exponent</b>.', 'Exponent'],
                   [{ a: a, b: x, x: b }, 'Argument und Wert sind vertauscht: Der Wert des Logarithmus ist der Exponent, das Argument ist das Ergebnis der Potenz.', 'Wert']],
          tipp: 'Lies die Gleichung als «Basis hoch Exponent gleich Potenz». Die Basis bleibt die Basis, der Logarithmus ist der Exponent.',
          weg: pot + ' \\;\\Longleftrightarrow\\; ' + log };
      }),
      'log-ganz': zahlTyp(['w'], '\\(=\\) {w}', function(){
        var art = zufall(['pot', 'pot', 'pot', 'pot', 'kehr', 'kehr', 'eins', 'selbst', 'bruch', 'bruch']), a, n, b, falsch, weg, q;
        // im Kopf rechenbar: Basis bis 12, Potenz bis 1024
        do { a = zufallG(2, 12); n = zufallG(2, 6); } while (Math.pow(a, n) > 1024);
        if (art === 'bruch'){
          // Basis zwischen 0 und 1: log zur Basis 1/q von qⁿ ist −n, von 1/qⁿ ist n
          do { q = zufall([2, 3, 4, 5, 10]); n = zufallG(1, 4); } while (Math.pow(q, n) > 130);
          var bq = '\\log_{\\frac{1}{' + q + '}}', gross = Math.random() < 0.6;
          if (gross)
            return { term: atom(1 / q, Math.pow(q, n)), text: 'Bestimme ohne Rechner: \\(' + bq + '(' + Math.pow(q, n) + ')\\).', soll: { w: -n },
              falsch: [[{ w: n }, 'Die Basis \\(\\tfrac{1}{' + q + '}\\) liegt zwischen \\(0\\) und \\(1\\): Mit einem positiven Exponenten wird die Potenz kleiner als \\(1\\). Für ein Argument über \\(1\\) braucht es einen negativen Exponenten.', 'negativen'],
                       [{ w: Math.pow(q, n) * q }, 'Gesucht ist ein Exponent: \\(\\tfrac{1}{' + q + '}\\) hoch was gibt \\(' + Math.pow(q, n) + '\\)?', 'Exponent']],
              tipp: 'Schreib die Basis als \\(' + q + '^{-1}\\). Welcher Exponent macht daraus \\(' + Math.pow(q, n) + '\\)?',
              weg: '\\left(\\tfrac{1}{' + q + '}\\right)^{-' + n + '} = ' + q + '^{' + n + '} = ' + Math.pow(q, n) + ',\\quad ' + bq + '(' + Math.pow(q, n) + ') = -' + n };
          return { term: atom(1 / q, Math.pow(q, -n)), text: 'Bestimme ohne Rechner: \\(' + bq + '\\!\\left(' + potT(q, -n) + '\\right)\\).', soll: { w: n },
            falsch: [[{ w: -n }, 'Hier ist schon die Basis ein Bruch: \\(\\left(\\tfrac{1}{' + q + '}\\right)^{' + n + '} = ' + potT(q, -n) + '\\). Der Exponent ist positiv.', 'positiv'],
                     [{ w: Math.pow(q, n) }, 'Gesucht ist der Exponent, nicht der Nenner.', 'Exponent']],
            tipp: 'Wie oft musst du \\(\\tfrac{1}{' + q + '}\\) mit sich selbst multiplizieren, bis \\(' + potT(q, -n) + '\\) dasteht?',
            weg: '\\left(\\tfrac{1}{' + q + '}\\right)^{' + n + '} = ' + potT(q, -n) + ',\\quad ' + bq + '\\!\\left(' + potT(q, -n) + '\\right) = ' + n };
        }
        if (art === 'pot'){ b = Math.pow(a, n);
          falsch = [[{ w: b / a }, 'Das ist das Argument geteilt durch die Basis. Gesucht ist der Exponent: \\(' + a + '\\) hoch was gibt \\(' + fzT(b) + '\\)?', 'Exponent'],
                    [{ w: -n }, 'Basis und Argument sind grösser als \\(1\\): Der Exponent ist positiv.', 'positiv']];
          weg = fzT(b) + ' = ' + a + '^{' + n + '},\\quad \\log_{' + a + '}(' + fzT(b) + ') = ' + n;
          return { term: atom(a, b), text: 'Bestimme ohne Rechner: \\(\\log_{' + a + '}(' + fzT(b) + ')\\).', soll: { w: n }, falsch: falsch,
            tipp: 'Schreib \\(' + fzT(b) + '\\) als Potenz von \\(' + a + '\\): \\(' + a + ' \\cdot ' + a + ' \\cdot \\ldots\\) Wie viele Faktoren braucht es?', weg: weg };
        }
        if (art === 'kehr'){ b = Math.pow(a, -n);
          return { term: atom(a, b), text: 'Bestimme ohne Rechner: \\(\\log_{' + a + '}\\!\\left(' + potT(a, -n) + '\\right)\\).', soll: { w: -n },
            falsch: [[{ w: n }, 'Das Argument liegt zwischen \\(0\\) und \\(1\\): Bei einer Basis über \\(1\\) braucht es dafür einen negativen Exponenten.', 'negativen'],
                     [{ w: -Math.pow(a, n) }, 'Gesucht ist der Exponent, nicht der Nenner: \\(' + fzT(Math.pow(a, n)) + ' = ' + a + '^{' + n + '}\\).', 'Exponent']],
            tipp: 'Schreib zuerst den Nenner als Potenz von \\(' + a + '\\). Ein Kehrwert gehört zu einem negativen Exponenten.',
            weg: potT(a, -n) + ' = ' + a + '^{-' + n + '},\\quad \\log_{' + a + '}\\!\\left(' + potT(a, -n) + '\\right) = -' + n };
        }
        if (art === 'eins')
          return { term: atom(a, 1), text: 'Bestimme ohne Rechner: \\(\\log_{' + a + '}(1)\\).', soll: { w: 0 },
            falsch: [[{ w: 1 }, '\\(' + a + '^1 = ' + a + '\\), nicht \\(1\\). Welcher Exponent macht aus jeder Basis eine \\(1\\)?', 'Exponent']],
            tipp: 'Welcher Exponent macht aus jeder Basis eine \\(1\\)?', weg: a + '^0 = 1,\\quad \\log_{' + a + '}(1) = 0' };
        return { term: atom(a, a), text: 'Bestimme ohne Rechner: \\(\\log_{' + a + '}(' + a + ')\\).', soll: { w: 1 },
          falsch: [[{ w: 0 }, '\\(' + a + '^0 = 1\\), nicht \\(' + a + '\\). Mit welchem Exponenten bleibt die Basis, was sie ist?', 'Exponenten']],
          tipp: 'Mit welchem Exponenten bleibt die Basis, was sie ist?', weg: a + '^1 = ' + a + ',\\quad \\log_{' + a + '}(' + a + ') = 1' };
      }),
      'unbekannte': zahlTyp(['w'], '', function(){
        var a, n, b, basis = Math.random() < 0.5;
        // im Kopf rechenbar: Basis bis 12, Potenz bis 1024 (keine dritte Wurzel aus 6859)
        // Eigene Schlüssel «U:…»: Gesperrt sind die festen Aufgaben mit unbekannter Basis oder unbekanntem Argument
        // (1c, Potenz-Leiter 4, Gesamttest G1), nicht jede Potenz, die irgendwo als log_a(b) vorkommt — sonst blieben vier Aufgaben.
        do { a = zufallG(2, 12); n = zufallG(2, 5); } while (Math.pow(a, n) > 1024 || (basis && a === n));
        b = Math.pow(a, n);
        if (basis)
          return { term: 'U:' + atom(a, b), schl: atom(a, b) + ':a', text: 'Für welche Basis \\(a\\) gilt \\(\\log_a(' + fzT(b) + ') = ' + n + '\\)?', muster: '\\(a =\\) {w}', soll: { w: a },
            falsch: [[{ w: b / n }, 'Das ist \\(' + fzT(b) + ' : ' + n + '\\). Gesucht ist die Zahl, die hoch \\(' + n + '\\) genau \\(' + fzT(b) + '\\) gibt.', 'hoch'],
                     [{ w: n }, 'Das ist der Exponent. Gesucht ist die Basis: \\(a^{' + n + '} = ' + fzT(b) + '\\).', 'Basis']],
            tipp: 'Übersetze in eine Potenzgleichung: \\(a^{' + n + '} = ' + fzT(b) + '\\). Welche Zahl hoch \\(' + n + '\\) gibt \\(' + fzT(b) + '\\)?',
            weg: 'a^{' + n + '} = ' + fzT(b) + ',\\quad a = ' + a };
        return { term: 'U:' + atom(a, b), schl: atom(a, b) + ':b', text: 'Für welches Argument \\(b\\) gilt \\(\\log_{' + a + '}(b) = ' + n + '\\)?', muster: '\\(b =\\) {w}', soll: { w: b },
          falsch: [[{ w: a * n }, 'Das ist \\(' + a + ' \\cdot ' + n + '\\). Der Logarithmus ist ein Exponent: Rechne \\(' + a + '\\) <b>hoch</b> \\(' + n + '\\).', 'hoch'],
                   [{ w: Math.pow(n, a) }, 'Basis und Exponent sind vertauscht: Die Basis ist \\(' + a + '\\), der Exponent \\(' + n + '\\).', 'vertauscht']],
          tipp: 'Übersetze in eine Potenzgleichung: \\(b = ' + a + '^{' + n + '}\\).',
          weg: 'b = ' + a + '^{' + n + '} = ' + fzT(b) };
      }),
      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      'wurzel-log': bruchZahlTyp(function(){
        var art = zufall(['basis', 'basis', 'wurzel', 'wurzel', 'kehr']), g, m, a;
        if (art === 'basis'){
          do { g = zufall([2, 3, 4, 5, 6, 7, 10]); m = zufallG(2, 4); } while (Math.pow(g, m) > 1000);
          a = Math.pow(g, m);
          return { term: atom(a, g), text: 'Bestimme ohne Rechner: \\(\\log_{' + a + '}(' + g + ')\\). Gib das Ergebnis als Bruch an, zum Beispiel <code>1/2</code>.', P: 1, Q: m,
            falsch: [[m, 1, 'Das wäre \\(\\log_{' + g + '}(' + a + ')\\). Hier ist \\(' + a + '\\) die Basis: \\(' + a + '\\) hoch was gibt \\(' + g + '\\)?', 'Basis'],
                     [a, g, 'Das ist \\(' + a + ' : ' + g + '\\). Gesucht ist ein Exponent.', 'Exponent'], [g, a, 'Das ist \\(' + g + ' : ' + a + '\\). Gesucht ist ein Exponent.', 'Exponent']],
            tipp: '\\(' + g + '\\) ist eine Wurzel aus \\(' + a + '\\). Welche? Die \\(n\\)-te Wurzel ist der Exponent \\(\\tfrac{1}{n}\\).',
            weg: g + ' = ' + wurzT(m, a) + ' = ' + a + '^{\\frac{1}{' + m + '}},\\quad \\log_{' + a + '}(' + g + ') = \\tfrac{1}{' + m + '}' };
        }
        g = zufall([2, 3, 5, 6, 7, 10]); m = zufallG(2, 5);
        if (art === 'wurzel')
          return { term: 'W:' + g + ':' + g + ':' + m, text: 'Bestimme ohne Rechner: \\(' + lgT(g, wurzT(m, g)) + '\\). Gib das Ergebnis als Bruch an, zum Beispiel <code>1/2</code>.', P: 1, Q: m,
            falsch: [[m, 1, 'Die ' + (m === 2 ? 'Quadratwurzel' : m + '-te Wurzel') + ' ist der Exponent \\(\\tfrac{1}{' + m + '}\\), nicht \\(' + m + '\\).', 'Exponent'],
                     [-1, m, 'Eine Wurzel aus einer Zahl über \\(1\\) ist grösser als \\(1\\): Bei einer Basis über \\(1\\) ist der Exponent dann positiv.', 'positiv']],
            tipp: 'Schreib die Wurzel als Potenz mit gebrochenem Exponenten.',
            weg: wurzT(m, g) + ' = ' + g + '^{\\frac{1}{' + m + '}},\\quad ' + lgT(g, wurzT(m, g)) + ' = \\tfrac{1}{' + m + '}' };
        return { term: 'K:' + g + ':' + m, text: 'Bestimme ohne Rechner: \\(' + (g === 10 ? '\\lg' : '\\log_{' + g + '}') + '\\!\\left(\\dfrac{1}{' + wurzT(m, g) + '}\\right)\\). Gib das Ergebnis als Bruch an, zum Beispiel <code>-1/2</code>.', P: -1, Q: m,
          falsch: [[1, m, 'Das Argument ist ein Kehrwert und liegt zwischen \\(0\\) und \\(1\\): Bei einer Basis über \\(1\\) ist der Exponent dann negativ.', 'negativ'],
                   [-m, 1, 'Die ' + (m === 2 ? 'Quadratwurzel' : m + '-te Wurzel') + ' ist der Exponent \\(\\tfrac{1}{' + m + '}\\), nicht \\(' + m + '\\).', 'Exponent']],
          tipp: 'Schreib zuerst die Wurzel als Potenz, dann den Kehrwert mit einem negativen Exponenten.',
          weg: '\\dfrac{1}{' + wurzT(m, g) + '} = ' + g + '^{-\\frac{1}{' + m + '}},\\quad \\text{also } -\\tfrac{1}{' + m + '}' };
      }),
      'lg-zehner': zahlTyp(['w'], '\\(=\\) {w}', function(){
        var n, a;
        if (Math.random() < 0.5){
          // zweite Form: das Argument steht schon als Potenz der Basis da — log_a(aⁿ) = n
          a = zufall([2, 3, 5, 6, 7, 10]); n = zufall([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9]);
          return { term: 'P:' + a + ':' + a + ':' + n, text: 'Bestimme ohne Rechner: \\(' + lgT(a, a + '^{' + n + '}') + '\\).', soll: { w: n },
            falsch: [[{ w: a * n }, 'Das ist \\(' + a + ' \\cdot ' + (n < 0 ? '(' + n + ')' : n) + '\\). Gesucht ist der Exponent, mit dem aus der Basis das Argument wird, und der steht schon da.', 'Exponent'],
                     [{ w: -n }, 'Das Vorzeichen stimmt nicht: Der Exponent im Argument ist \\(' + n + '\\).', 'Vorzeichen'],
                     [{ w: a }, 'Das ist die Basis. Gesucht ist der Exponent.', 'Basis']],
            tipp: 'Das Argument ist schon eine Potenz der Basis. Der Logarithmus ist ihr Exponent.',
            weg: lgT(a, a + '^{' + n + '}') + ' = ' + n };
        }
        do { n = zufallG(-6, 8); } while (n === 1);
        var t = n >= 0 ? fzT(Math.pow(10, n)) : (1 / Math.pow(10, -n)).toFixed(-n), falsch;
        if (n > 1) falsch = [[{ w: n + 1 }, 'Das ist die Anzahl der Stellen. Der Exponent ist die Anzahl der Nullen: \\(' + t + ' = 10^{' + n + '}\\).', 'Nullen'],
                             [{ w: -n }, 'Zahlen über \\(1\\) haben einen positiven Zehnerlogarithmus.', 'positiven']];
        else if (n === 0) falsch = [[{ w: 1 }, '\\(10^1 = 10\\), nicht \\(1\\). Welcher Exponent gibt \\(1\\)?', 'Exponent'], [{ w: 10 }, 'Gesucht ist der Exponent: \\(10\\) hoch was gibt \\(1\\)?', 'Exponent']];
        else falsch = [[{ w: -n }, 'Zahlen zwischen \\(0\\) und \\(1\\) haben einen negativen Zehnerlogarithmus.', 'negativen'],
                       [{ w: n + 1 }, 'Das ist die Anzahl der Nullen nach dem Punkt. Zähl die Stellen nach dem Punkt: \\(' + t + ' = 10^{' + n + '}\\).', 'Stellen'],
                       [{ w: -n - 1 }, 'Zähl die Stellen nach dem Punkt, und denk an das Vorzeichen.', 'Vorzeichen']];
        return { term: atom(10, Math.pow(10, n)), text: 'Bestimme ohne Rechner: \\(\\lg(' + t + ')\\).', soll: { w: n }, falsch: falsch,
          tipp: 'Schreib \\(' + t + '\\) als Zehnerpotenz. Der Exponent ist der Zehnerlogarithmus.',
          weg: t + ' = 10^{' + n + '},\\quad \\lg(' + t + ') = ' + n };
      }),
      'einschachteln': zahlTyp(['u', 'o'], '', function(){
        var a = zufall([2, 2, 3, 3, 5, 10]), n, b, lo, hi;
        do { n = zufallG(1, a === 2 ? 9 : a === 3 ? 5 : a === 5 ? 4 : 4); lo = Math.pow(a, n); hi = lo * a;
             b = zufallG(lo + 1, hi - 1); if (b > 100) b = Math.round(b / 10) * 10; if (b > 2000) b = Math.round(b / 500) * 500;
        } while (b <= lo || b >= hi);
        return { term: atom(a, b), text: 'Zwischen welchen zwei aufeinanderfolgenden ganzen Zahlen liegt \\(' + lgT(a, fzT(b)) + '\\)?',
          muster: '{u} \\(\\lt ' + lgT(a, fzT(b)) + ' \\lt\\) {o}', soll: { u: n, o: n + 1 },
          falsch: [[{ u: n + 1, o: n + 2 }, '\\(' + a + '^{' + (n + 1) + '} = ' + fzT(hi) + '\\) ist schon grösser als \\(' + fzT(b) + '\\): Der Logarithmus ist kleiner als \\(' + (n + 1) + '\\).', 'grösser'],
                   [{ u: n - 1, o: n }, '\\(' + a + '^{' + n + '} = ' + fzT(lo) + '\\) ist noch kleiner als \\(' + fzT(b) + '\\): Der Logarithmus ist grösser als \\(' + n + '\\).', 'kleiner'],
                   [{ u: lo, o: hi }, 'Das sind die beiden Potenzen. Gesucht sind ihre Exponenten.', 'Exponenten']],
          tipp: 'Geh die Potenzen von \\(' + a + '\\) durch, bis \\(' + fzT(b) + '\\) dazwischenliegt. Die beiden Exponenten sind gesucht.',
          weg: a + '^{' + n + '} = ' + fzT(lo) + ' \\lt ' + fzT(b) + ' \\lt ' + fzT(hi) + ' = ' + a + '^{' + (n + 1) + '}' };
      }),
      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      'zusammen-zahl': zahlTyp(['w'], '\\(=\\) {w}', function(){
        var a, n, u, v, an, plus, teiler, d;
        for (;;){
          a = zufall([2, 3, 4, 5, 6, 10, 12]); n = zufallG(1, 4); an = Math.pow(a, n); if (an > (a === 10 ? 10000 : 1024)) continue;
          plus = Math.random() < 0.5;
          if (plus){
            teiler = [];
            for (d = 2; d * d < an; d++) if (an % d === 0 && !istPotenz(d, a) && !istPotenz(an / d, a)) teiler.push(d);
            if (!teiler.length) continue;
            u = zufall(teiler); v = an / u; if (Math.random() < 0.5){ d = u; u = v; v = d; }
          } else {
            v = zufallG(2, 9); if (istPotenz(v, a)) continue; u = an * v; if (u > (a === 10 ? 90000 : 5000)) continue;
          }
          break;
        }
        var op = plus ? '+' : '-', arg = plus ? fzT(u) + ' \\cdot ' + fzT(v) : '\\tfrac{' + fzT(u) + '}{' + fzT(v) + '}';
        return { term: plus ? [atom(a, u), atom(a, v)].sort().join('+') : atom(a, u) + '-' + atom(a, v),
          text: 'Berechne ohne Rechner: \\(' + lgT(a, fzT(u)) + ' ' + op + ' ' + lgT(a, fzT(v)) + '\\).', soll: { w: n },
          falsch: [[{ w: an }, 'Das ist das Argument nach dem Zusammenfassen. Gesucht ist sein Logarithmus: \\(' + a + '\\) hoch was gibt \\(' + fzT(an) + '\\)?', 'Logarithmus'],
                   [{ w: plus ? u + v : u - v }, 'Aus der ' + (plus ? 'Summe' : 'Differenz') + ' zweier Logarithmen wird ein ' + (plus ? '<b>Produkt</b>' : '<b>Quotient</b>') + ' im Argument.', plus ? 'Produkt' : 'Quotient']],
          tipp: 'Fasse zuerst zu einem Logarithmus zusammen: ' + (plus ? 'Aus der Summe wird ein Produkt im Argument.' : 'Aus der Differenz wird ein Quotient im Argument.'),
          weg: lgT(a, arg) + ' = ' + lgT(a, fzT(an)) + ' = ' + n };
      }),
      'ein-log': zahlTyp(['w'], '', function(){
        var art = zufall(['+', '+', '-', '-', 'neg']), a = zufall([2, 3, 5, 7, 10]), u, v;
        do { u = zufallG(2, 12); v = zufallG(2, 9); } while (u === v || istPotenz(u, a) || istPotenz(v, a) || istPotenz(u * v, a));
        var kopf = a === 10 ? '\\lg' : '\\log_{' + a + '}', muster = '\\(= ' + kopf + '\\big(\\) {w} \\(\\big)\\)';
        if (art === '+')
          return { term: [atom(a, u), atom(a, v)].sort().join('+'), text: 'Schreib als einen einzigen Logarithmus: \\(' + lgT(a, u) + ' + ' + lgT(a, v) + '\\).', muster: muster, soll: { w: u * v },
            falsch: [[{ w: u + v }, 'Für eine Summe im Argument gibt es kein Gesetz. Aus der Summe zweier Logarithmen wird ein <b>Produkt</b> im Argument.', 'Produkt']],
            tipp: 'Aus der Summe zweier Logarithmen wird ein Produkt im Argument.', weg: lgT(a, u + ' \\cdot ' + v) + ' = ' + lgT(a, u * v) };
        if (art === '-')
          return { term: atom(a, u * v) + '-' + atom(a, v), text: 'Schreib als einen einzigen Logarithmus: \\(' + lgT(a, u * v) + ' - ' + lgT(a, v) + '\\).', muster: muster, soll: { w: u },
            falsch: [[{ w: u * v - v }, 'Für eine Differenz im Argument gibt es kein Gesetz. Aus der Differenz zweier Logarithmen wird ein <b>Quotient</b> im Argument.', 'Quotient'],
                     [{ w: u * v * v }, 'Bei einem Minus zwischen den Logarithmen wird dividiert, nicht multipliziert.', 'dividiert']],
            tipp: 'Aus der Differenz zweier Logarithmen wird ein Quotient im Argument.', weg: lgT(a, '\\tfrac{' + u * v + '}{' + v + '}') + ' = ' + lgT(a, u) };
        return { term: '-' + atom(a, u), text: 'Schreib ohne Minuszeichen als einen Logarithmus: \\(-' + lgT(a, u) + '\\). Gib das Argument als Bruch an, zum Beispiel <code>1/4</code>.', muster: muster, soll: { w: 1 / u },
          falsch: [[{ w: -u }, 'Ein negatives Argument gibt es nicht. Das Minus vor dem Logarithmus gehört zum <b>Kehrwert</b> im Argument.', 'Kehrwert'],
                   [{ w: u }, 'Das Minus ist verschwunden. Es gehört zum Kehrwert im Argument.', 'Kehrwert']],
          tipp: 'Das Minus vor dem Logarithmus gehört zum Kehrwert im Argument.', weg: '-' + lgT(a, u) + ' = ' + lgT(a, '\\tfrac{1}{' + u + '}') };
      }),
      'zerlegen-zahl': zahlTyp(['w'], '\\(\\approx\\) {w}', function(){
        var Z = zufall(ZERLEGBAR), oben = Z[1], unten = Z[2], soll = 0, teile = [], zahlen = [], i;
        oben.forEach(function(f, j){ soll += LGW[f]; teile.push((j ? '+ ' : '') + '\\lg(' + f + ')'); zahlen.push((j ? '+ ' : '') + LGW[f]); });
        unten.forEach(function(f){ soll -= LGW[f]; teile.push('- \\lg(' + f + ')'); zahlen.push('- ' + LGW[f]); });
        soll = r3(soll);
        var wert = 1; oben.forEach(function(f){ wert *= f; }); unten.forEach(function(f){ wert /= f; });
        var zer = (oben.length ? oben.join(' \\cdot ') : '1'); if (unten.length) zer = '\\tfrac{' + zer + '}{' + unten.join(' \\cdot ') + '}';
        var falsch = [[{ w: -soll }, 'Das Vorzeichen stimmt nicht: Zahlen über \\(1\\) haben einen positiven, Zahlen zwischen \\(0\\) und \\(1\\) einen negativen Zehnerlogarithmus.', 'Vorzeichen']];
        var alleplus = 0; oben.concat(unten).forEach(function(f){ alleplus += LGW[f]; });
        if (unten.length) falsch.push([{ w: r3(alleplus) }, 'Was im Nenner steht, wird <b>abgezogen</b>: Aus einem Quotienten wird eine Differenz.', 'abgezogen']);
        if (oben.length === 2 && !unten.length) falsch.push([{ w: r3(LGW[oben[0]] * LGW[oben[1]]) }, 'Die Logarithmen werden <b>addiert</b>, nicht multipliziert.', 'addiert']);
        return { term: atom(10, wert), text: 'Gegeben sind \\(\\lg(2) \\approx 0.301\\) und \\(\\lg(3) \\approx 0.477\\). Berechne damit ohne Rechner \\(\\lg\\!\\left(' + Z[0] + '\\right)\\) auf drei Dezimalen.',
          soll: { w: soll }, falsch: falsch,
          tipp: 'Schreib \\(' + Z[0] + '\\) als Produkt oder Quotienten aus \\(2\\), \\(3\\) und Zehnerpotenzen: \\(' + Z[0] + ' = ' + zer + '\\).',
          weg: '\\lg\\!\\left(' + zer + '\\right) = ' + teile.join(' ').replace(/^- /, '-') + ' \\approx ' + zahlen.join(' ').replace(/^- /, '-') + ' = ' + soll };
      }),
      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      'potenz-zahl': bruchZahlTyp(function(){
        var a, m, k, u, wurzel = Math.random() < 0.45;
        do { a = zufall([2, 3, 5, 10]); m = zufallG(1, 3); } while (Math.pow(a, m) > 1000 || (a === 10 && m === 1 && !wurzel));
        u = Math.pow(a, m);
        if (!wurzel){
          k = zufallG(2, 9);
          return { term: 'P:' + a + ':' + u + ':' + k, text: 'Berechne ohne Rechner: \\(' + lgT(a, fzT(u) + '^{' + k + '}') + '\\).', P: m * k, Q: 1,
            falsch: [[m + k, 1, 'Der Exponent \\(' + k + '\\) wird zum <b>Faktor</b>, nicht zum Summanden.', 'Faktor'],
                     [u * k, 1, 'Der Faktor \\(' + k + '\\) gehört vor den Logarithmus von \\(' + fzT(u) + '\\), nicht vor \\(' + fzT(u) + '\\) selbst.', 'Logarithmus'],
                     [Math.pow(m, k), 1, 'Der Exponent im Argument wird zum Faktor: \\(' + k + ' \\cdot ' + m + '\\), nicht \\(' + m + '^{' + k + '}\\).', 'Faktor']],
            tipp: 'Hol den Exponenten \\(' + k + '\\) als Faktor nach vorn. Dann bleibt \\(' + lgT(a, fzT(u)) + '\\).',
            weg: k + ' \\cdot ' + lgT(a, fzT(u)) + ' = ' + k + ' \\cdot ' + m + ' = ' + m * k };
        }
        k = zufallG(2, 4);
        return { term: 'W:' + a + ':' + u + ':' + k, text: 'Berechne ohne Rechner: \\(' + lgT(a, wurzT(k, fzT(u))) + '\\). Gib das Ergebnis als Bruch oder ganze Zahl an.', P: m, Q: k,
          falsch: [[m * k, 1, 'Die ' + (k === 2 ? 'Quadratwurzel' : k + '-te Wurzel') + ' ist der Exponent \\(\\tfrac{1}{' + k + '}\\), nicht \\(' + k + '\\).', 'Exponent'],
                   [k, m, 'Zähler und Nenner sind vertauscht: \\(\\tfrac{1}{' + k + '} \\cdot ' + m + '\\).', 'vertauscht'],
                   [1, k, 'Das ist nur der Faktor. Er steht vor \\(' + lgT(a, fzT(u)) + ' = ' + m + '\\).', 'Faktor']],
          tipp: 'Schreib die Wurzel als Exponent \\(\\tfrac{1}{' + k + '}\\) und hol ihn als Faktor nach vorn.',
          weg: '\\tfrac{1}{' + k + '} \\cdot ' + lgT(a, fzT(u)) + ' = \\tfrac{1}{' + k + '} \\cdot ' + m + ' = ' + bruchT(m, k) };
      }),
      'zerlegen-koeff': zahlTyp(['p', 'm', 's'], '', function(){
        var a, n, m, s, V = zufall([['x', 'y'], ['a', 'b'], ['u', 'v']]), quot = Math.random() < 0.6, x = V[0], y = V[1];
        do { a = zufall([2, 3, 5, 10]); n = zufallG(1, 4); } while (Math.pow(a, n) > 10000);
        do { m = zufallG(1, 5); s = zufallG(1, 4); } while (m === 1 && s === 1);
        var c = Math.pow(a, n), hoch = function(v, e){ return e === 1 ? v : v + '^{' + e + '}'; }, kopf = a === 10 ? '\\lg' : '\\log_{' + a + '}';
        var arg = quot ? '\\dfrac{' + fzT(c) + '\\,' + hoch(x, m) + '}{' + hoch(y, s) + '}' : fzT(c) + '\\,' + hoch(x, m) + '\\,' + hoch(y, s);
        return { term: 'Z:' + a + ':' + c + ':' + m + ':' + (quot ? '/' : '*') + s,
          text: 'Zerlege für \\(' + x + ', ' + y + ' \\gt 0\\): \\(' + kopf + '\\!\\left(' + arg + '\\right)\\).',
          muster: '\\(=\\) {p} \\(+\\) {m} \\(\\cdot\\ ' + kopf + '(' + x + ')\\ ' + (quot ? '-' : '+') + '\\) {s} \\(\\cdot\\ ' + kopf + '(' + y + ')\\)', soll: { p: n, m: m, s: s },
          falsch: [[{ p: c, m: m, s: s }, 'Die Zahl \\(' + fzT(c) + '\\) steht noch im Logarithmus: \\(' + kopf + '(' + fzT(c) + ') = ' + n + '\\).', 'Logarithmus'],
                   [{ p: n, m: 1, s: 1 }, 'Die Exponenten von \\(' + x + '\\) und \\(' + y + '\\) kommen als Faktoren vor ihre Logarithmen.', 'Faktoren'],
                   [{ p: n, m: s, s: m }, 'Die beiden Faktoren sind vertauscht: Jeder Exponent gehört zu seiner Variablen.', 'vertauscht']],
          tipp: 'Zuerst ' + (quot ? 'Quotient und Produkt' : 'das Produkt') + ' auflösen, dann jeden Exponenten als Faktor nach vorn holen. Rechne \\(' + kopf + '(' + fzT(c) + ')\\) aus.',
          weg: kopf + '(' + fzT(c) + ') + ' + kopf + '(' + hoch(x, m) + ') ' + (quot ? '-' : '+') + ' ' + kopf + '(' + hoch(y, s) + ') = ' + n + ' + ' + m + ' \\cdot ' + kopf + '(' + x + ') ' + (quot ? '-' : '+') + ' ' + s + ' \\cdot ' + kopf + '(' + y + ')' };
      }),
      'faktor-hinein': zahlTyp(['w'], '\\(=\\) {w}', function(){
        var F = zufall(FAKTOR), a = F[0], k = F[1], u = F[2], op = F[3], v = F[4], n = F[5], uk = Math.pow(u, k);
        return { term: k + '*' + atom(a, u) + op + atom(a, v),
          text: 'Fasse zusammen und berechne ohne Rechner: \\(' + k + ' \\cdot ' + lgT(a, u) + ' ' + op + ' ' + lgT(a, fzT(v)) + '\\).', soll: { w: n },
          falsch: [[{ w: Math.pow(a, n) }, 'Das ist das Argument nach dem Zusammenfassen. Gesucht ist sein Logarithmus.', 'Logarithmus']],
          tipp: 'Zuerst den Faktor \\(' + k + '\\) als Exponent ins Argument: \\(' + u + '^{' + k + '} = ' + uk + '\\). Dann ' + (op === '+' ? 'Produktregel' : 'Quotientenregel') + '.',
          weg: lgT(a, uk) + ' ' + op + ' ' + lgT(a, fzT(v)) + ' = ' + lgT(a, op === '+' ? uk + ' \\cdot ' + fzT(v) : '\\tfrac{' + uk + '}{' + fzT(v) + '}') + ' = ' + lgT(a, fzT(Math.pow(a, n))) + ' = ' + n };
      }),
      /* ── Kapitel 5 ─────────────────────────────────────────────── */
      'basiswechsel-exakt': bruchZahlTyp(function(){
        var g, m, n, a, b;
        do { g = zufall([2, 2, 3, 3, 5, 10]); m = zufallG(2, 5); n = zufall([-3, -2, -1, 1, 2, 3, 4, 5, 6, 7]); }
        while (Math.pow(g, m) > 1024 || Math.pow(g, Math.abs(n)) > 1024 || n % m === 0);
        a = Math.pow(g, m); b = Math.pow(g, n);
        var arg = potT(g, n), kopf = g === 10 ? '\\lg' : '\\log_{' + g + '}';
        return { term: atom(a, b), text: 'Bestimme ohne Rechner mit einem Basiswechsel: \\(\\log_{' + fzT(a) + '}\\!\\left(' + arg + '\\right)\\). Gib das Ergebnis als gekürzten Bruch an.', P: n, Q: m, streng: true,
          falsch: [[m, n, 'Zähler und Nenner sind vertauscht: Der Logarithmus des <b>Arguments</b> steht oben, der Logarithmus der alten Basis unten.', 'Arguments'],
                   [-n, m, 'Das Vorzeichen stimmt nicht: Bei einer Basis über \\(1\\) hat ein Argument ' + (n < 0 ? 'zwischen \\(0\\) und \\(1\\) einen negativen' : 'über \\(1\\) einen positiven') + ' Logarithmus.', 'Vorzeichen'],
                   [n, 1, 'Das ist erst der Zähler \\(' + kopf + '\\!\\left(' + arg + '\\right)\\). Teile noch durch \\(' + kopf + '(' + fzT(a) + ') = ' + m + '\\).', 'Zähler']],
          tipp: 'Basis und Argument sind Potenzen von \\(' + g + '\\). Wähle \\(' + g + '\\) als neue Basis: Argument oben, alte Basis unten.',
          weg: '\\dfrac{' + kopf + '\\!\\left(' + arg + '\\right)}{' + kopf + '(' + fzT(a) + ')} = \\dfrac{' + n + '}{' + m + '}' + (ggT(n, m) > 1 ? ' = ' + bruchT(n, m) : '') };
      }),
      'basiswechsel-rechner': (function(){
        function exakt(A){ return Math.log(A.b) / Math.log(A.a); }
        function nah(v, w){ return Math.abs(v - w) < 0.00501; }
        function kand(A){ var aus = [], x = exakt(A); A.falsch.forEach(function(k){
          if (Math.abs(k[0] - x) < 0.03 || aus.some(function(q){ return Math.abs(q[0] - k[0]) < 0.011; })) return; aus.push(k); }); return aus; }
        return { felder: ['w'], muster: '\\(\\approx\\) {w}', schmal: true,
          neu: function(){
            var a, b, x;
            do { a = zufall([2, 3, 4, 5, 6, 7, 8, 9, 12, 15]); b = zufallG(2, 999); x = Math.log(b) / Math.log(a); }
            while (a === b || Math.abs(x - Math.round(x)) < 0.03 || Math.abs(x * 2 - Math.round(x * 2)) < 0.02 || Math.abs(x * 1000 - Math.floor(x * 1000) - 0.5) < 0.02 || Math.abs(x * 100 - Math.floor(x * 100) - 0.5) < 0.02);
            return { term: atom(a, b), a: a, b: b, text: 'Berechne mit dem Taschenrechner auf zwei Dezimalen: \\(\\log_{' + a + '}(' + b + ')\\).', soll: { w: r2(x) },
              falsch: [[r2(1 / x), 'Zähler und Nenner sind vertauscht: Das <b>Argument</b> \\(' + b + '\\) gehört nach oben, die Basis \\(' + a + '\\) nach unten.', 'Argument'],
                       [r2(Math.log(b / a) / Math.LN10), 'Das ist \\(\\lg(' + b + ' : ' + a + ')\\). Gebraucht wird der <b>Quotient zweier Logarithmen</b>: \\(\\lg(' + b + ') : \\lg(' + a + ')\\).', 'Quotient'],
                       [r2(Math.log(b / a)), 'Das ist \\(\\ln(' + b + ' : ' + a + ')\\). Gebraucht wird der <b>Quotient zweier Logarithmen</b>: \\(\\ln(' + b + ') : \\ln(' + a + ')\\).', 'Quotient'],
                       [r2(b / a), 'Das ist \\(' + b + ' : ' + a + '\\). Gebraucht werden die Logarithmen der beiden Zahlen.', 'Logarithmen']],
              tipp: 'Basiswechsel: \\(\\log_{' + a + '}(' + b + ') = \\lg(' + b + ') : \\lg(' + a + ')\\). Kontrolle im Kopf: Zwischen welchen Potenzen von \\(' + a + '\\) liegt \\(' + b + '\\)?',
              // der Quotient wird als ein Ausdruck eingetippt: keine gerundeten Zwischenwerte vormachen (Prüfung 25.12.2026)
              weg: '\\log_{' + a + '}(' + b + ') = \\dfrac{\\lg(' + b + ')}{\\lg(' + a + ')} \\approx ' + r2(x) + '\\quad \\text{(als einen Ausdruck eintippen, erst das Ergebnis runden)}' };
          },
          eingabe: function(A){ return { w: String(A.soll.w) }; },
          fehler: function(A){ return kand(A).map(function(k){ return [{ w: String(k[0]) }, k[2]]; }).concat([[{ w: String(A.soll.w + 1000) }, null]]); },
          pruefen: function(A, e){
            var v = zahl(e.w).wert;
            if (isNaN(v)) return '~Gib eine Dezimalzahl mit Punkt ein, zum Beispiel <code>2.73</code>.';
            if (nah(v, exakt(A))) return null;
            if (Math.abs(v - Math.floor(exakt(A) * 100) / 100) < 1e-9) return 'Abgeschnitten statt gerundet: Die dritte Dezimale entscheidet, ob die zweite aufgerundet wird.';
            if (Math.abs(v - exakt(A)) < 0.03) return 'Knapp daneben. Tipp den Quotienten als einen Ausdruck ein und runde erst das Ergebnis, nicht die Zwischenwerte.';
            var k = kand(A);
            for (var j = 0; j < k.length; j++) if (nah(v, k[j][0])) return k[j][1];
            return A.tipp;
          },
          loesung: function(A){ return A.weg; } };
      })(),
      'ln-e': bruchZahlTyp(function(){
        var art = zufall(['pot', 'pot', 'pot', 'kehr', 'kehr', 'wurzel', 'wurzel', 'wurzel', 'eins']), k, m;
        if (art === 'eins'){ k = zufall([0, 1]);
          return { term: 'e|' + k, text: 'Bestimme ohne Rechner: \\(\\ln(' + (k ? 'e' : '1') + ')\\).', P: k, Q: 1,
            falsch: [[1 - k, 1, k ? '\\(e^0 = 1\\), nicht \\(e\\). Mit welchem Exponenten bleibt \\(e\\), was es ist?' : '\\(e^1 = e\\), nicht \\(1\\). Welcher Exponent macht aus jeder Basis eine \\(1\\)?', 'Exponent']],
            tipp: '\\(\\ln\\) ist der Logarithmus zur Basis \\(e\\): \\(e\\) hoch was gibt das Argument?', weg: k ? 'e^1 = e,\\quad \\ln(e) = 1' : 'e^0 = 1,\\quad \\ln(1) = 0' }; }
        if (art === 'pot'){ k = zufallG(2, 9);
          return { term: 'e|' + k, text: 'Bestimme ohne Rechner: \\(\\ln\\!\\left(e^{' + k + '}\\right)\\).', P: k, Q: 1,
            falsch: [[-k, 1, 'Das Argument ist grösser als \\(1\\): Der Logarithmus ist positiv.', 'positiv'], [1, k, 'Der Exponent ist \\(' + k + '\\), nicht \\(\\tfrac{1}{' + k + '}\\).', 'Exponent']],
            tipp: '\\(\\ln\\) ist der Logarithmus zur Basis \\(e\\). Das Argument ist schon eine Potenz von \\(e\\).', weg: '\\ln\\!\\left(e^{' + k + '}\\right) = ' + k + ' \\cdot \\ln(e) = ' + k }; }
        if (art === 'kehr'){ k = zufallG(1, 6);
          return { term: 'e|-' + k, text: 'Bestimme ohne Rechner: \\(\\ln\\!\\left(\\dfrac{1}{e' + (k > 1 ? '^{' + k + '}' : '') + '}\\right)\\).', P: -k, Q: 1,
            falsch: [[k, 1, 'Das Argument ist ein Kehrwert und liegt zwischen \\(0\\) und \\(1\\): Der Logarithmus ist negativ.', 'negativ'], [1, k, 'Ein Kehrwert gehört zu einem negativen Exponenten, nicht zu einem Bruch als Exponenten.', 'negativen']].filter(function(q){ return !(k === 1 && q[1] === 1 && q[0] === 1); }),
            tipp: 'Schreib den Kehrwert als Potenz von \\(e\\) mit negativem Exponenten.', weg: '\\dfrac{1}{e' + (k > 1 ? '^{' + k + '}' : '') + '} = e^{-' + k + '},\\quad \\text{also } -' + k }; }
        do { k = zufallG(2, 4); m = zufallG(1, 5); } while (m % k === 0);
        return { term: 'e|' + m + '/' + k, text: 'Bestimme ohne Rechner: \\(\\ln\\!\\left(' + wurzT(k, m === 1 ? 'e' : 'e^{' + m + '}') + '\\right)\\). Gib das Ergebnis als Bruch an.', P: m, Q: k,
          falsch: [[m * k, 1, 'Die ' + (k === 2 ? 'Quadratwurzel' : k + '-te Wurzel') + ' ist der Exponent \\(\\tfrac{1}{' + k + '}\\), nicht \\(' + k + '\\).', 'Exponent'],
                   [k, m, 'Zähler und Nenner sind vertauscht: \\(\\tfrac{1}{' + k + '} \\cdot ' + m + '\\).', 'vertauscht']],
          tipp: 'Schreib die Wurzel als Potenz von \\(e\\) mit gebrochenem Exponenten.',
          weg: wurzT(k, m === 1 ? 'e' : 'e^{' + m + '}') + ' = e^{\\frac{' + m + '}{' + k + '}},\\quad \\text{also } ' + bruchT(m, k) };
      })
    };

    var NAMEN = { a: 'Basis', b: 'Argument oder Potenz', x: 'Exponent', w: 'Ergebnis', u: 'kleinere ganze Zahl', o: 'grössere ganze Zahl',
      p: 'Zahl ohne Logarithmus', m: 'Faktor vor dem ersten Logarithmus', s: 'Faktor vor dem zweiten Logarithmus', q: 'Zahl oder Bruch' };
    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false, gestellt = {};
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      // Keine Aufgabe kommt in einer Serie zweimal: gestellt[] merkt sich die Schlüssel, bis der Vorrat erschöpft ist.
      function neu(){
        var v;
        for (v = 0; v < 400; v++){ A = T.neu(); if (!gesperrt(A) && !gestellt[A.schl || A.term]) break; }
        if (v === 400){ for (var q in gestellt) delete gestellt[q]; for (v = 0; v < 400; v++){ A = T.neu(); if (!gesperrt(A)) break; } }
        gestellt[A.schl || A.term] = 1;
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = A.muster || T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '\\}'), '<input type="text" inputmode="text" autocomplete="off" autocapitalize="off" spellcheck="false"' + (T.schmal ? ' class="ue-schmal"' : '') + ' aria-label="' + NAMEN[f] + '" data-f="' + f + '">'); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        setzen(auf); setzen(ein);
      }
      function pruefen(){
        if (geloest) return;
        var e = {}, leer = false;
        ein.querySelectorAll('input').forEach(function(i){ e[i.dataset.f] = i.value; if (!i.value.trim()) leer = true; });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = 'Fülle alle Felder aus.'; return; }
        var f = T.pruefen(A, e);
        if (f !== null && f.charAt(0) === '~'){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = f.slice(1); return; }
        versuche++;
        if (f === null){
          serie = versuche === 1 ? serie + 1 : 0; geloest = true;
          rueck.className = 'ue-rueck richtig';
          rueck.innerHTML = '✓ Richtig.' + (T.zusatz ? T.zusatz(A, e) : '') + ' <button type="button" class="ue-weiter">Nächste</button>';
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
