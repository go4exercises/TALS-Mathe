
  function regler(fig, namen){ var R = {}; namen.forEach(function(p){ R[p] = fig.querySelector('[data-p=' + p + ']'); }); return R; }
  function werte(fig, o){ for (var p in o){ var e = fig.querySelector('[data-v=' + p + ']'); if (e) e.textContent = o[p]; } }
  function alle(pts, si){ return pts.map(si.p); }
  function quadrat(a){ return [[-a / 2, -a / 2], [a / 2, -a / 2], [a / 2, a / 2], [-a / 2, a / 2]]; }
  /* «= 5» für Werte, die auf zwei Dezimalen aufgehen, sonst «≈ 5.83» (Endnullen bleiben). */
  function gz(x){ return gl(x, rund(x, 2)) ? '= ' + fz(x) : '≈ ' + f2(x); }
  /* Beschriftung mit tiefgestelltem Zeichen (h_s) */
  function tief(B, q, haupt, unten, kl, anker, dx, dy){
    var t = B.text(q, haupt, kl, anker, dx, dy), ts = document.createElementNS(NS, 'tspan');
    ts.setAttribute('dy', '5'); ts.setAttribute('font-size', '70%'); ts.textContent = unten; t.appendChild(ts); return t;
  }
  /* Massstab für kleine Körper: höchstens k Pixel je Zentimeter, aber so viel, dass der Körper MINB Pixel breit oder hoch
     wird — sonst liegen die Beschriftungen aufeinander. */
  var MINB = 170;
  function gross(punkte, k){
    var x = punkte.map(function(q){ return q[0]; }), y = punkte.map(function(q){ return q[1]; });
    return Math.max(k, MINB / Math.max(Math.max.apply(null, x) - Math.min.apply(null, x), Math.max.apply(null, y) - Math.min.apply(null, y)));
  }
  function mitteP(a, b){ return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; }
  /* rechter Winkel bei P zwischen den Raumrichtungen u und v (Länge q) */
  function rechterWinkel(B, si, P, u, v, q){
    function pl(a, b, f){ return [a[0] + f * b[0], a[1] + f * b[1], a[2] + f * b[2]]; }
    B.zug([si.p(pl(P, u, q)), si.p(pl(pl(P, u, q), v, q)), si.p(pl(P, v, q))], 'rk-rw');
  }
  function einheit(v){ var n = Math.hypot(v[0], v[1], v[2]); return [v[0] / n, v[1] / n, v[2] / n]; }

  /* ---------- Kapitel 1: Pyramide mit Stützdreiecken ----------
     Gerade quadratische Pyramide (a, h), drehbar; zwei Stützdreiecke lassen sich einblenden: Höhe – halbe Grundkante –
     Seitenhöhe und Höhe – halbe Diagonale – Seitenkante. Anders als das Kegel-Labor der Themenseite (Querschnitt mit
     allen Werten): ein Raumbild, in dem die Hilfsdreiecke gesucht werden, mit Aufträgen.
     Nicht die Zahlen der Clips (a = 6, h = 4; Kontrolle: 10/12, 8/2, 16/6), des Festhaltens (14/24) und der Aufgaben.
     Das Dreieck zur Ecke liegt für Drehwinkel ≥ 0 links vorn, sonst rechts vorn: So wird seine Ebene nie zum Strich. */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var B = Bild(fig.querySelector('svg'), 440, 330), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['a', 'h', 'w', 'd1', 'd2']);
    var merk = { lo: null, hi: null };
    function zust(){
      var a = +R.a.value, h = +R.h.value, w = +R.w.value;
      if (R.d1.checked && R.d2.checked){
        if (merk.lo === null || w < merk.lo) merk.lo = w;
        if (merk.hi === null || w > merk.hi) merk.hi = w;
      }
      var hs = Math.sqrt(h * h + a * a / 4), s = Math.sqrt(h * h + a * a / 2);
      return { a: a, h: h, hs: hs, s: s, M: 2 * a * hs, O: a * a + 2 * a * hs, d1: R.d1.checked, d2: R.d2.checked, lo: merk.lo, hi: merk.hi };
    }
    function zeichnen(){
      var s = zust(); pr();
      var az = +R.w.value, K = spitz(quadrat(s.a), s.h), si = Sicht(az, 20), v = az >= 0 ? 1 : -1;
      B.leer(); B.passen(alle(K.E, si), [56, 40], gross(alle(K.E, si), 32));
      koerper(B, K, si);
      var M0 = [0, 0, 0], S = [0, 0, s.h], Km = [v * s.a / 2, 0, 0], Ek = [-v * s.a / 2, -s.a / 2, 0];
      var pM = si.p(M0), pS = si.p(S), pK = si.p(Km), pE = si.p(Ek), q = Math.min(s.a, s.h) / 7;
      if (s.d2){
        B.flaeche([pM, pE, pS], 'rk-st2');
        B.linie(pM, pE, 'rk-hilf'); B.linie(pE, pS, 'rk-sk');
        rechterWinkel(B, si, M0, einheit(Ek), [0, 0, 1], q);
        B.text(mitteP(pM, pE), 'd/2', 'rk-var', 'middle', -6 * v, 20);
        B.text(mitteP(pE, pS), 's', 'rk-var', v > 0 ? 'end' : 'start', -10 * v, 0);
      }
      if (s.d1){
        B.flaeche([pM, pK, pS], 'rk-st1');
        B.linie(pM, pK, 'rk-r'); B.linie(pK, pS, 'rk-u');
        rechterWinkel(B, si, M0, [v, 0, 0], [0, 0, 1], q);
        B.text(mitteP(pM, pK), 'a/2', 'rk-blau rk-var', 'middle', 4 * v, 19);
        tief(B, mitteP(pK, pS), 'h', 's', 'rk-orange rk-var', v > 0 ? 'start' : 'end', 10 * v, 0);
      }
      B.linie(pM, pS, 'rk-h rk-hg'); B.punkt(pM, 'rk-p');
      B.text(mitteP(pM, pS), 'h', 'rk-gruen rk-var', v > 0 ? 'end' : 'start', -7 * v, -8);
      var P = K.E.map(si.p);
      // mit dem Dreieck zur Ecke rückt «a» von dieser Ecke weg, sonst liegt es auf «d/2»
      var ta = s.d2 ? 0.5 + 0.2 * v : 0.5;
      B.text([P[0][0] + (P[1][0] - P[0][0]) * ta, P[0][1] + (P[1][1] - P[0][1]) * ta], 'a', 'rk-blau rk-var', 'middle', 0, s.d2 ? 24 : 20);
      werte(fig, { a: s.a + ' cm', h: s.h + ' cm', w: az + '°' });
      formel.innerHTML = '<span class="nb"><span class="tx-orange">h<sub>s</sub></span> = √(<span class="tx-gruen">h</span>² + (<span class="tx-blau">a</span>/2)²) ' + lv(sim, 'hs', gz(s.hs) + ' cm') + '</span> &nbsp; ' +
        '<span class="nb">s = √(<span class="tx-gruen">h</span>² + (d/2)²) ' + lv(sim, 's', gz(s.s) + ' cm') + '</span><br>' +
        '<span class="nb"><span class="tx-orange">M</span> = 2 · <span class="tx-blau">a</span> · <span class="tx-orange">h<sub>s</sub></span> ' + lv(sim, 'M', gz(s.M) + ' cm²') + '</span> &nbsp; ' +
        '<span class="nb">O = <span class="tx-blau">a</span>² + <span class="tx-orange">M</span> ' + lv(sim, 'O', gz(s.O) + ' cm²') + '</span>';
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.lo = null; merk.hi = null; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Blende beide Stützdreiecke ein und dreh die Pyramide von ganz links bis ganz rechts. In welchem Punkt liegt der rechte Winkel der beiden Dreiecke, und welche Strecke gehört zu beiden?',
        aufl: 'Der rechte Winkel liegt bei beiden im Fusspunkt der Höhe, in der Mitte der Grundfläche. Die Höhe \\(h\\) gehört zu beiden, als Kathete. Die zweite Kathete ist \\(\\tfrac{a}{2}\\) oder \\(\\tfrac{d}{2}\\), die Hypotenuse \\(h_s\\) oder \\(s\\).',
        ok: function(s){ return s.d1 && s.d2 && s.lo <= -60 && s.hi >= 60; } },
      { text: 'Eine Pyramide hat die Grundkante \\(a = 5\\ \\text{cm}\\) und die Seitenhöhe \\(h_s = 6.5\\ \\text{cm}\\). Stell sie ein.',
        aufl: 'Im Stützdreieck mit der halben Grundkante: \\(h = \\sqrt{6.5^2 - 2.5^2}\\ \\text{cm} = \\sqrt{36}\\ \\text{cm} = 6\\ \\text{cm}\\).',
        verb: { hs: 1, M: 1, O: 1 }, ok: function(s){ return s.a === 5 && s.h === 6; } },
      { text: 'Eine Pyramide ist \\(7\\ \\text{cm}\\) hoch, ihre Seitenkanten messen \\(s = 9\\ \\text{cm}\\). Stell sie ein.',
        aufl: 'Im Stützdreieck mit der halben Diagonale: \\(\\tfrac{d}{2} = \\sqrt{9^2 - 7^2}\\ \\text{cm} = \\sqrt{32}\\ \\text{cm}\\). Aus \\(\\tfrac{d}{2} = \\tfrac{a\\sqrt{2}}{2}\\) folgt \\(a = \\sqrt{2} \\cdot \\sqrt{32}\\ \\text{cm} = 8\\ \\text{cm}\\).',
        verb: { s: 1 }, ok: function(s){ return s.a === 8 && s.h === 7; } },
      { text: 'Die Grundkante misst \\(a = 9\\ \\text{cm}\\), der Mantel \\(M = 135\\ \\text{cm}^2\\). Stell die Pyramide ein.',
        aufl: '\\(h_s = M : (2a) = 135 : 18\\ \\text{cm} = 7.5\\ \\text{cm}\\), dann \\(h = \\sqrt{7.5^2 - 4.5^2}\\ \\text{cm} = 6\\ \\text{cm}\\).',
        verb: { hs: 1, M: 1, O: 1 }, ok: function(s){ return s.a === 9 && s.h === 6; } },
      { text: 'Eine Pyramide mit der Grundkante \\(a = 3\\ \\text{cm}\\) hat die Oberfläche \\(O = 24\\ \\text{cm}^2\\). Stell sie ein.',
        aufl: 'Mantel: \\(M = 24 - 3^2 = 15\\ \\text{cm}^2\\), also \\(h_s = 15 : 6\\ \\text{cm} = 2.5\\ \\text{cm}\\) und \\(h = \\sqrt{2.5^2 - 1.5^2}\\ \\text{cm} = 2\\ \\text{cm}\\).',
        verb: { hs: 1, M: 1, O: 1 }, ok: function(s){ return s.a === 3 && s.h === 2; } }
    ], sim);
    ['a', 'h', 'w'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    R.d1.addEventListener('change', zeichnen); R.d2.addEventListener('change', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 2: ein Drittel — Treppenkörper ----------
     Eine äussere Treppe aus n gleich dicken Schichten umschliesst die Pyramide (den Kegel), eine innere liegt in ihr.
     Beide nähern sich einem Drittel des Prismas (Zylinders). Anders als das Füll-Experiment der Themenseite (Regler
     «Füllungen», Querschnitt): Hier wird das Drittel begründet, nicht ausgegossen.
     Startwert a = 6, h = 5 (in keiner Aufgabe das Ziel). Die Schichtzahlen sind eine feste Auswahl
     (zwölf Stufen: am Handy gut zu treffen). */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var svg = fig.querySelector('svg'), B = Bild(svg, 440, 330), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['n', 'a', 'h', 'w', 'form']);
    var STUFEN = [1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 40], merk = { lo: null, hi: null };
    function zust(){
      var i = +R.n.value, n = STUFEN[i], a = +R.a.value, h = +R.h.value, ke = R.form.value === 'kegel';
      if (merk.lo === null || n < merk.lo) merk.lo = n;
      if (merk.hi === null || n > merk.hi) merk.hi = n;
      var G = ke ? Math.PI * a * a / 4 : a * a;
      return { n: n, a: a, h: h, kegel: ke, G: G, P: G * h, V: G * h / 3, aussen: (n + 1) * (2 * n + 1) / (6 * n * n), innen: (n - 1) * (2 * n - 1) / (6 * n * n), lo: merk.lo, hi: merk.hi };
    }
    function pz(x){ var p = 100 * x; return (gl(p, rund(p, 1)) ? '= ' : '≈ ') + rund(p, 1).toFixed(1) + ' %'; }
    function zeichnen(){
      var s = zust(); pr();
      var az = +R.w.value, si = Sicht(s.kegel ? 0 : az, 22), i, rahmen = prisma(quadrat(s.a), s.h);
      B.leer(); B.passen(alle(rahmen.E, si), [40, 34], 26);
      for (i = 0; i < s.n; i++){
        var f = 1 - i / s.n, Gp = s.kegel ? vieleck(36, s.a / 2 * f) : quadrat(s.a * f);
        koerper(B, prisma(Gp, s.h / s.n, [0, 0], i * s.h / s.n), si, { glatt: s.kegel, ohne: true });
      }
      // viele Schichten: Kantenstriche so dünn, dass zwischen ihnen die Farbe der Schicht bleibt
      var strich = Math.min(1.8, 0.16 * B.k * s.h / s.n);
      svg.querySelectorAll('.rk-k,.rk-m,.rk-g').forEach(function(e){ if (!e.classList.contains('rk-ohne')) e.style.strokeWidth = strich.toFixed(2); });
      // die Pyramide (der Kegel) selbst, gestrichelt: Sie liegt in der äusseren Treppe
      var S = si.p([0, 0, s.h]);
      (s.kegel ? [[-s.a / 2, 0], [s.a / 2, 0]] : quadrat(s.a)).forEach(function(g){ B.linie(si.p([g[0], g[1], 0]), S, 'rk-hilf'); });
      // Höhenmarke rechts neben dem Körper, vom Mittelpunkt der Grundfläche bis zur Spitze
      var ux = Math.max.apply(null, alle(rahmen.E, si).map(function(q){ return q[0]; })) + 14 / B.k, u = si.p([0, 0, 0])[1], o = S[1];
      B.linie([ux, u], [ux, o], 'rk-h'); B.text([ux, (u + o) / 2], 'h', 'rk-gruen rk-var', 'start', 7, 5);
      werte(fig, { n: s.n, a: s.a + ' cm', h: s.h + ' cm', w: az + '°' });
      var Gt = s.kegel ? 'π · ' + fz(s.a / 2) + '² cm² ' + gz(s.G) : s.a + ' · ' + s.a + ' cm² = ' + fz(s.G);
      formel.innerHTML = '<span class="nb"><span class="tx-blau">G</span> = ' + Gt + ' cm²</span> &nbsp; ' +
        '<span class="nb">' + (s.kegel ? 'Zylinder' : 'Prisma') + ': <span class="tx-blau">G</span> · <span class="tx-gruen">h</span> ' + lv(sim, 'P', gz(s.P) + ' cm³') + '</span><br>' +
        '<span class="nb">äussere Treppe ' + pz(s.aussen) + '</span> &nbsp; <span class="nb">innere Treppe ' + pz(s.innen) + '</span> &nbsp; ' +
        '<span class="nb">' + (s.kegel ? 'Kegel' : 'Pyramide') + ': V = ⅓ · <span class="tx-blau">G</span> · <span class="tx-gruen">h</span> ' + lv(sim, 'V', gz(s.V) + ' cm³') + '</span>';
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.lo = null; merk.hi = null; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Zieh die Zahl der Schichten von \\(1\\) bis \\(40\\). Welchem Anteil des Prismas nähern sich die beiden Treppen?',
        aufl: 'Beide nähern sich einem Drittel, also \\(33.3\\ldots\\ \\%\\): die äussere von oben, die innere von unten. Die Pyramide liegt immer dazwischen, also fasst sie genau ein Drittel des Prismas.',
        ok: function(s){ return s.lo === 1 && s.hi === 40; } },
      { text: 'Stell die kleinste Schichtzahl der Auswahl ein, bei der die äussere Treppe weniger als \\(40\\ \\%\\) des Prismas füllt.',
        aufl: 'Bei \\(8\\) Schichten sind es rund \\(39.8\\ \\%\\), bei \\(6\\) Schichten noch rund \\(42.1\\ \\%\\).',
        ok: function(s){ return s.n === 8; } },
      { text: 'Schalte auf den Kegel und stell \\(10\\) Schichten ein. Vergleiche die beiden Anteile mit denen der Pyramide bei \\(10\\) Schichten.',
        aufl: 'Sie sind gleich: \\(38.5\\ \\%\\) und \\(28.5\\ \\%\\). Jede Scheibe ist im selben Verhältnis kleiner als die unterste; das Drittel hängt nicht von der Form der Grundfläche ab.',
        ok: function(s){ return s.kegel && s.n === 10; } },
      { text: 'Eine Pyramide mit der Grundkante \\(a = 5\\ \\text{cm}\\) soll \\(50\\ \\text{cm}^3\\) fassen. Stell sie ein.',
        aufl: 'Aus \\(V = \\tfrac{1}{3} \\cdot G \\cdot h\\) folgt \\(h = \\dfrac{3V}{G} = \\dfrac{150}{25}\\ \\text{cm} = 6\\ \\text{cm}\\).',
        verb: { V: 1, P: 1 }, ok: function(s){ return !s.kegel && s.a === 5 && s.h === 6; } },
      { text: 'Schalte auf den Kegel. Er hat den Durchmesser \\(6\\ \\text{cm}\\) und soll rund \\(65.97\\ \\text{cm}^3\\) fassen. Stell ihn ein.',
        aufl: '\\(r = 3\\ \\text{cm}\\), \\(G = 9\\pi\\ \\text{cm}^2\\), also \\(h = \\dfrac{3V}{G} = \\dfrac{3 \\cdot 65.97}{9\\pi}\\ \\text{cm} \\approx 7.00\\ \\text{cm}\\).',
        verb: { V: 1, P: 1 }, ok: function(s){ return s.kegel && s.a === 6 && s.h === 7; } },
      { text: 'Eine Pyramide mit der Grundkante \\(a = 3\\ \\text{cm}\\) soll gleich viel fassen wie ein Würfel mit der Kante \\(3\\ \\text{cm}\\). Stell sie ein.',
        aufl: 'Bei gleicher Grundfläche muss die Pyramide dreimal so hoch sein wie der Würfel: \\(h = 9\\ \\text{cm}\\). Probe: \\(\\tfrac{1}{3} \\cdot 9 \\cdot 9 = 27 = 3^3\\).',
        verb: { V: 1, P: 1 }, ok: function(s){ return !s.kegel && s.a === 3 && s.h === 9; } }
    ], sim);
    ['n', 'a', 'h', 'w'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    R.form.addEventListener('change', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Kegel, der Mantel rollt zum Kreissektor ab ----------
     Beim Abrollen (t = 0 … 1) liegt der Mantel auf einem immer flacheren Kegel mit derselben Mantellinie m und dem
     Grundradius ρ = r + (m − r) · t; er überdeckt davon den Anteil r/ρ des Umfangs. Bei t = 1 ist ρ = m: ein flacher
     Sektor mit dem Winkel α = r/m · 360°. Der Blick dreht dabei von schräg nach senkrecht von oben.
     Anders als das Kegel-Labor der Themenseite (Querschnitt): Hier rollt der Mantel wirklich ab.
     Startwert r = 3, h = 4 wie im Clip (keine Aufgabe). */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var B = Bild(fig.querySelector('svg'), 440, 330), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['r', 'h', 't', 'seite']);
    var N = 48, EL = 22, merk = { auf: false, zu: false };
    function zust(){
      var r = +R.r.value, h = +R.h.value, t = +R.t.value / 100, m = Math.hypot(r, h);
      if (t === 1) merk.auf = true;
      if (merk.auf && t === 0) merk.zu = true;
      return { r: r, h: h, t: t, m: m, alpha: 360 * r / m, M: Math.PI * r * m, O: Math.PI * r * (r + m), w: 2 * Math.asin(r / m) * 180 / Math.PI,
               seite: R.seite.checked, auf: merk.auf, zu: merk.zu };
    }
    /* Mantel und Grundkreis zum Abrollstand t */
    function abroll(s, t){
      var rho = s.r + (s.m - s.r) * t, ht = Math.sqrt(Math.max(0, s.m * s.m - rho * rho)), phi = Math.PI * s.r / rho, j, bogen = [], kreis = [];
      for (j = 0; j <= 2 * N; j++){ var w = Math.PI / 2 - phi + 2 * phi * j / (2 * N); bogen.push([rho * Math.cos(w), rho * Math.sin(w), 0]); }
      var cy = rho + s.r * (2 * t - 1);
      for (j = 0; j < N; j++) kreis.push([s.r * Math.cos(2 * Math.PI * j / N), cy + s.r * Math.sin(2 * Math.PI * j / N), 0]);
      return { spitze: [0, 0, ht], bogen: bogen, kreis: kreis, phi: phi, rho: rho };
    }
    function zeichnen(){
      var s = zust(); pr();
      var el0 = s.seite ? 0 : EL, si0 = Sicht(0, el0), K = spitz(vieleck(N, s.r), s.h);
      B.leer();
      var e1 = abroll(s, 1), s1 = Sicht(0, 90);
      B.passen(alle(e1.bogen.concat(e1.kreis, [e1.spitze]), s1), [26, 26], 30); var k1 = B.k;
      B.passen(alle(K.E, si0), [60, 40], gross(alle(K.E, si0), 34)); var k0 = B.k;
      if (s.t === 0){
        koerper(B, K, si0, { glatt: true });
        var pM = si0.p([0, 0, 0]), pR = si0.p([s.r, 0, 0]), pL = si0.p([-s.r, 0, 0]), pS = si0.p([0, 0, s.h]);
        B.linie(pM, pS, 'rk-h rk-hg'); B.linie(pM, pR, 'rk-r'); B.linie(pR, pS, 'rk-u'); B.punkt(pM, 'rk-p');
        rechterWinkel(B, si0, [0, 0, 0], [1, 0, 0], [0, 0, 1], Math.min(s.r, s.h) / 6);
        B.text(mitteP(pM, pR), 'r', 'rk-blau rk-var', 'middle', 0, 19);
        B.text(mitteP(pM, pS), 'h', 'rk-gruen rk-var', 'end', -7, 0);
        B.text(mitteP(pR, pS), 'm', 'rk-orange rk-var', 'start', 9, -2);
        if (s.seite){
          var w0 = Math.atan2(pL[1] - pS[1], pL[0] - pS[0]), w1 = Math.atan2(pR[1] - pS[1], pR[0] - pS[0]), rb = Math.min(1.1, s.h * 0.4), bg = [], j;
          for (j = 0; j <= 20; j++){ var ww = w0 + (w1 - w0) * j / 20; bg.push([pS[0] + rb * Math.cos(ww), pS[1] + rb * Math.sin(ww)]); }
          B.zug(bg, 'rk-rw'); B.text(pS, 'w', 'rk-var', 'middle', 0, -8);
        }
      } else {
        var e = abroll(s, s.t), si = Sicht(0, el0 + (90 - el0) * s.t), pts = alle(e.bogen.concat(e.kreis, [e.spitze]), si);
        B.passen(pts, [26, 26], k0 + (k1 - k0) * s.t);
        B.flaeche(alle(e.kreis, si), 'rk-g rk-fest');
        B.flaeche(alle([e.spitze].concat(e.bogen), si), 'rk-m rk-fest');
        if (s.t === 1){
          var A = si.p(e.spitze), E0 = si.p(e.bogen[0]), E1 = si.p(e.bogen[e.bogen.length - 1]), bm = si.p(e.bogen[N]), ab = [], q;
          B.linie(A, E0, 'rk-u'); B.text(mitteP(A, E0), 'm', 'rk-orange rk-var', 'start', 9, 14);
          for (q = 0; q <= 40; q++){ var wq = Math.PI / 2 - e.phi + 2 * e.phi * q / 40; ab.push([A[0] + 0.9 * Math.cos(wq), A[1] + 0.9 * Math.sin(wq)]); }
          B.zug(ab, 'rk-rw'); B.text([A[0], A[1] + 0.9], 'α', 'rk-var', 'middle', 0, -8);
          B.text(bm, 'Bogen = 2πr', 'rk-orange', 'middle', 0, s.r < 1.5 ? -44 : 20);
          var km = si.p([0, e.rho + s.r, 0]), kr = si.p([s.r, e.rho + s.r, 0]);
          B.linie(km, kr, 'rk-r'); B.punkt(km, 'rk-p'); B.text(mitteP(km, kr), 'r', 'rk-blau rk-var', 'middle', 0, -6);
        }
      }
      werte(fig, { r: s.r + ' cm', h: s.h + ' cm', t: Math.round(s.t * 100) + ' %' });
      formel.innerHTML = '<span class="nb"><span class="tx-orange">m</span> = √(<span class="tx-blau">r</span>² + <span class="tx-gruen">h</span>²) ' + lv(sim, 'm', gz(s.m) + ' cm') + '</span> &nbsp; ' +
        '<span class="nb">α = <span class="tx-blau">r</span>/<span class="tx-orange">m</span> · 360° ' + lv(sim, 'alpha', gz(s.alpha) + '°') + '</span> &nbsp; ' +
        '<span class="nb">w ' + lv(sim, 'w', gz(s.w) + '°') + '</span><br>' +
        '<span class="nb"><span class="tx-orange">M</span> = π · <span class="tx-blau">r</span> · <span class="tx-orange">m</span> ' + lv(sim, 'M', '≈ ' + f2(s.M) + ' cm²') + '</span> &nbsp; ' +
        '<span class="nb">O = π · <span class="tx-blau">r</span> · (<span class="tx-blau">r</span> + <span class="tx-orange">m</span>) ' + lv(sim, 'O', '≈ ' + f2(s.O) + ' cm²') + '</span>';
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.auf = merk.zu = false; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Roll den Mantel ganz ab und wieder auf. Welche Form hat der abgerollte Mantel, und welche Strecken des Kegels findest du darin wieder?',
        aufl: 'Ein Kreissektor. Sein Radius ist die Mantellinie \\(m\\), sein Bogen ist der Umfang \\(2\\pi r\\) des Grundkreises.',
        ok: function(s){ return s.auf && s.zu; } },
      { text: 'Stell einen Kegel ein, dessen abgerollter Mantel fast ein Halbkreis ist (\\(\\alpha\\) zwischen \\(177^\\circ\\) und \\(183^\\circ\\)), und roll ihn ganz ab.',
        aufl: '\\(\\alpha = 180^\\circ\\) heisst \\(\\tfrac{r}{m} = \\tfrac{1}{2}\\): Die Mantellinie ist doppelt so lang wie der Radius, zum Beispiel \\(r = 4\\ \\text{cm}\\), \\(h = 7\\ \\text{cm}\\) mit \\(m \\approx 8.06\\ \\text{cm}\\).',
        ok: function(s){ return Math.abs(s.alpha - 180) < 3 && s.t === 1; } },
      { text: 'Ein Kegelmantel ist abgerollt ein Sektor mit dem Radius \\(7.5\\ \\text{cm}\\) und dem Winkel \\(288^\\circ\\). Stell den Kegel ein.',
        aufl: 'Der Bogen wird zum Umfang: \\(r = m \\cdot \\dfrac{\\alpha}{360^\\circ} = 7.5 \\cdot \\dfrac{288}{360}\\ \\text{cm} = 6\\ \\text{cm}\\). Dann \\(h = \\sqrt{7.5^2 - 6^2}\\ \\text{cm} = 4.5\\ \\text{cm}\\).',
        verb: { m: 1, alpha: 1, M: 1, O: 1, w: 1 }, ok: function(s){ return s.r === 6 && s.h === 4.5; } },
      { text: 'Stell einen Kegel mit dem Öffnungswinkel \\(w = 90^\\circ\\) ein. Schau ihn dazu «von der Seite» an.',
        aufl: 'Die Achse halbiert den Öffnungswinkel. Bei \\(\\tfrac{w}{2} = 45^\\circ\\) ist das Stützdreieck gleichschenklig: \\(r = h\\).',
        verb: { w: 1, alpha: 1 }, ok: function(s){ return s.r === s.h; } },
      { text: 'Ein Kegel hat den Radius \\(r = 4\\ \\text{cm}\\) und den Mantel \\(M \\approx 62.83\\ \\text{cm}^2\\). Stell ihn ein.',
        aufl: '\\(m = \\dfrac{M}{\\pi r} = \\dfrac{62.83}{4\\pi}\\ \\text{cm} \\approx 5.00\\ \\text{cm}\\), dann \\(h = \\sqrt{5^2 - 4^2}\\ \\text{cm} = 3\\ \\text{cm}\\).',
        verb: { m: 1, alpha: 1, M: 1, O: 1, w: 1 }, ok: function(s){ return s.r === 4 && s.h === 3; } },
      { text: 'Ein Kegel hat den Radius \\(r = 2\\ \\text{cm}\\) und die Oberfläche \\(O \\approx 28.27\\ \\text{cm}^2\\). Stell ihn ein.',
        aufl: 'Aus \\(O = \\pi r (r + m)\\) folgt \\(r + m = \\dfrac{28.27}{2\\pi}\\ \\text{cm} \\approx 4.50\\ \\text{cm}\\), also \\(m = 2.5\\ \\text{cm}\\) und \\(h = \\sqrt{2.5^2 - 2^2}\\ \\text{cm} = 1.5\\ \\text{cm}\\).',
        verb: { m: 1, alpha: 1, M: 1, O: 1, w: 1 }, ok: function(s){ return s.r === 2 && s.h === 1.5; } }
    ], sim);
    ['r', 'h', 't'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    R.seite.addEventListener('change', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 4: köpfen — die k-Kopie ----------
     Ein Kegel (r = 4, h = 8) oder eine quadratische Pyramide (a = 6, h = 9) wird parallel zur Grundfläche geschnitten;
     die Spitze ist eine Kopie des Ganzen mit dem Faktor k und lässt sich abheben. Anders als die Animation der
     Themenseite (Querschnitt mit Balken): ein Raumbild mit abhebbarer Kopie und Zielaufgaben.
     Startwert k = 0.7 (in keiner Aufgabe das Ziel; das Beispiel k = 0.5 des Clips ist die Schnittflächen-Aufgabe an
     der Pyramide, nicht das Achtel des Kegels). */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var B = Bild(fig.querySelector('svg'), 440, 330), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['k', 'd', 'form']);
    var merk = { lo: null, hi: null };
    function nah(a, b){ return Math.abs(a - b) < 1e-9; }
    function zust(){
      var k = +R.k.value, ke = R.form.value === 'kegel';
      if (merk.lo === null || k < merk.lo) merk.lo = k;
      if (merk.hi === null || k > merk.hi) merk.hi = k;
      var G = ke ? Math.PI * 16 : 36, h = ke ? 8 : 9, V = G * h / 3;
      return { k: k, kegel: ke, G: G, h: h, V: V, Vk: V * k * k * k, Vs: V * (1 - k * k * k), Ak: G * k * k, lo: merk.lo, hi: merk.hi };
    }
    function zeichnen(){
      var s = zust(); pr();
      var d = +R.d.value, si = Sicht(s.kegel ? 0 : 25, 18), Gp = s.kegel ? vieleck(48, 4) : quadrat(6), halb = s.kegel ? 4 : 3;
      var St = spitz(Gp, s.h * (1 - s.k), s.k), Kl = spitz(Gp.map(function(g){ return [g[0] * s.k, g[1] * s.k]; }), s.h * s.k, 0, s.h * (1 - s.k) + d);
      B.leer(); B.passen(alle(spitz(Gp, s.h + 3).E, si), [70, 30], 22);
      koerper(B, St, si, { glatt: s.kegel });
      koerper(B, Kl, si, { glatt: s.kegel, klasse: 'rk-kl' });
      var z0 = s.h * (1 - s.k) + d, pm = si.p([0, 0, z0]), ps = si.p([0, 0, z0 + s.h * s.k]), pr_ = si.p([halb * s.k, 0, z0]);
      B.linie(pm, ps, 'rk-h rk-hg'); B.linie(pm, pr_, 'rk-r');
      B.text(mitteP(pm, ps), 'k · h', 'rk-gruen', 'end', -8, 0);
      var ux = Math.max.apply(null, St.E.map(function(P){ return si.p(P)[0]; })) + 16 / B.k, u0 = si.p([0, 0, 0])[1], u1 = si.p([0, 0, s.h])[1];
      B.linie([ux, u0], [ux, u1], 'rk-h');
      B.text([ux, (u0 + u1) / 2], 'h = ' + s.h + ' cm', 'rk-gruen', 'start', 7, 5);
      werte(fig, { k: s.k.toFixed(2), d: d + ' cm' });
      var name = s.kegel ? 'Kegel' : 'Pyramide', k2 = fz(s.k * s.k, 4), k3 = fz(s.k * s.k * s.k, 6);
      formel.innerHTML = '<span class="nb">Längen: · k = ' + fz(s.k) + '</span> &nbsp; <span class="nb">Flächen: · k² = ' + lv(sim, 'k2', k2) + '</span> &nbsp; <span class="nb">Volumen: · k³ = ' + lv(sim, 'k3', k3) + '</span><br>' +
        '<span class="nb">' + (s.kegel ? 'Radius oben ' + lv(sim, 'rk', '= ' + fz(4 * s.k) + ' cm') : 'Schnittfläche ' + lv(sim, 'A', '= ' + fz(s.Ak, 4) + ' cm²')) + '</span> &nbsp; ' +
        '<span class="nb">' + (s.kegel ? 'kleiner Kegel ' : 'kleine Pyramide ') + lv(sim, 'Vk', (s.kegel ? '≈ ' + f2(s.Vk) : '= ' + fz(s.Vk, 6)) + ' cm³') + '</span> &nbsp; ' +
        '<span class="nb">Stumpf ' + lv(sim, 'Vs', (s.kegel ? '≈ ' + f2(s.Vs) : '= ' + fz(s.Vs, 6)) + ' cm³ (' + rund(100 * (1 - s.k * s.k * s.k), 1).toFixed(1) + ' %)') + '</span>';
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.lo = null; merk.hi = null; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Zieh \\(k\\) von \\(0.1\\) bis \\(0.9\\) und heb die Spitze ab. Vergleiche die drei Faktoren: Welcher wird am schnellsten klein?',
        aufl: 'Der Faktor \\(k^3\\) für das Volumen. Die Spitze ist eine verkleinerte Kopie des ganzen Kegels: Längen mal \\(k\\), Flächen mal \\(k^2\\), Volumen mal \\(k^3\\).',
        ok: function(s){ return s.lo <= 0.1 + 1e-9 && s.hi >= 0.9 - 1e-9; } },
      { text: 'Der kleine Kegel soll \\(21.6\\ \\%\\) des ganzen Volumens haben. Stell \\(k\\) ein.',
        aufl: '\\(k^3 = 0.216\\), also \\(k = \\sqrt[3]{0.216} = 0.6\\). Der kleine Kegel ist \\(0.6 \\cdot 8\\ \\text{cm} = 4.8\\ \\text{cm}\\) hoch.',
        verb: { k3: 1, Vk: 1, Vs: 1 }, ok: function(s){ return s.kegel && nah(s.k, 0.6); } },
      { text: 'Schneide den Kegel so, dass die Spitze und der Stumpf fast gleich viel fassen: je zwischen \\(45\\ \\%\\) und \\(55\\ \\%\\) des Ganzen.',
        aufl: 'Bei \\(k = 0.8\\) hat die Spitze \\(51.2\\ \\%\\). Genau die Hälfte gäbe \\(k = \\sqrt[3]{0.5} \\approx 0.79\\): Der Schnitt liegt weit unten, nicht in halber Höhe.',
        ok: function(s){ return s.kegel && s.k * s.k * s.k > 0.45 && s.k * s.k * s.k < 0.55; } },
      { text: 'Wähle die Pyramide (Grundfläche \\(36\\ \\text{cm}^2\\)). Die Schnittfläche soll \\(9\\ \\text{cm}^2\\) messen.',
        aufl: '\\(k^2 = \\tfrac{9}{36} = \\tfrac{1}{4}\\), also \\(k = \\tfrac{1}{2}\\). Nur die positive Lösung zählt: \\(k\\) ist ein Verhältnis von Längen.',
        verb: { k2: 1, A: 1 }, ok: function(s){ return !s.kegel && nah(s.k, 0.5); } },
      { text: 'Wähle die Pyramide (Volumen \\(108\\ \\text{cm}^3\\)). Die kleine Pyramide soll \\(6.912\\ \\text{cm}^3\\) fassen.',
        aufl: '\\(k^3 = \\dfrac{6.912}{108} = 0.064\\), also \\(k = \\sqrt[3]{0.064} = 0.4\\).',
        verb: { k3: 1, Vk: 1, Vs: 1 }, ok: function(s){ return !s.kegel && nah(s.k, 0.4); } },
      { text: 'Der Kegel hat unten den Radius \\(4\\ \\text{cm}\\). Der Stumpf soll oben den Radius \\(1\\ \\text{cm}\\) haben. Wie hoch wird der Stumpf? Stell ihn ein.',
        aufl: '\\(k = \\tfrac{1}{4}\\): Die Spitze ist \\(\\tfrac{1}{4} \\cdot 8\\ \\text{cm} = 2\\ \\text{cm}\\) hoch, der Stumpf \\(8\\ \\text{cm} - 2\\ \\text{cm} = 6\\ \\text{cm}\\).',
        verb: { rk: 1 }, ok: function(s){ return s.kegel && nah(s.k, 0.25); } }
    ], sim);
    ['k', 'd'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    R.form.addEventListener('change', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 5: Kegelstumpf mit Ergänzungskegel ----------
     Kegelstumpf (R, r, h); der Ergänzungskegel (die abgeschnittene Spitze) lässt sich einblenden. Die Zeile rechnet
     «gross minus klein». Der obere Radius bleibt kleiner als der untere (der Regler wird zurückgestellt, bevor
     gezeichnet wird). Startwert R = 5, r = 3, h = 6 wie im Clip (keine Aufgabe). Die Themenseite hat dazu keine
     Animation. */
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var B = Bild(fig.querySelector('svg'), 440, 330), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['R', 'r', 'h', 'erg']);
    var merk = { lo: null, hi: null };
    function ohneGleich(){ if (+R.r.value >= +R.R.value) R.r.value = +R.R.value - 0.5; }
    function zust(){
      var Rr = +R.R.value, r = +R.r.value, h = +R.h.value, erg = R.erg.checked;
      if (erg){ if (merk.lo === null || r < merk.lo) merk.lo = r; if (merk.hi === null || r > merk.hi) merk.hi = r; }
      var x = h * r / (Rr - r), m = Math.hypot(h, Rr - r);
      return { R: Rr, r: r, h: h, erg: erg, x: x, H: x + h, m: m, Vg: Math.PI * Rr * Rr * (x + h) / 3, Vk: Math.PI * r * r * x / 3,
               V: Math.PI * h / 3 * (Rr * Rr + Rr * r + r * r), M: Math.PI * (Rr + r) * m, lo: merk.lo, hi: merk.hi };
    }
    function zeichnen(){
      ohneGleich();
      var s = zust(); pr();
      var si = Sicht(0, 18), K = spitz(vieleck(48, s.R), s.h, s.r / s.R), HO = Math.min(s.H, 24);
      var pk = alle(K.E.concat(s.erg ? [[0, 0, HO]] : []), si);
      B.leer(); B.passen(pk, [60, 36], gross(pk, 22));
      koerper(B, K, si, { glatt: true });
      var pM = si.p([0, 0, 0]), pR = si.p([s.R, 0, 0]), pm = si.p([0, 0, s.h]), pr_ = si.p([s.r, 0, s.h]), pl = si.p([-s.r, 0, s.h]), pS = null;
      if (s.erg){
        // sehr hohe Spitzen (r nahe bei R) werden oben abgeschnitten gezeichnet
        var rO = s.H > HO ? s.R * (1 - HO / s.H) : 0, pO = si.p([0, 0, HO]);
        B.linie(pr_, si.p([rO, 0, HO]), 'rk-hilf'); B.linie(pl, si.p([-rO, 0, HO]), 'rk-hilf'); B.linie(pm, pO, 'rk-h rk-hg');
        var px = si.p([0, 0, (s.h + HO) / 2]);
        B.text(px, 'x', 'rk-gruen rk-var', 'end', -7, 4);
      }
      B.linie(pM, pm, 'rk-h rk-hg'); B.linie(pM, pR, 'rk-r'); B.linie(pm, pr_, 'rk-r'); B.linie(pR, pr_, 'rk-u');
      B.punkt(pM, 'rk-p'); B.punkt(pm, 'rk-p');
      B.text(mitteP(pM, pR), 'R', 'rk-blau rk-var', 'middle', 0, 19);
      B.text(mitteP(pm, pr_), 'r', 'rk-blau rk-var', 'middle', 0, -7);
      B.text(mitteP(pM, pm), 'h', 'rk-gruen rk-var', 'end', -7, 4);
      B.text(mitteP(pR, pr_), 'm', 'rk-orange rk-var', 'start', 10, 0);
      werte(fig, { R: s.R + ' cm', r: s.r + ' cm', h: s.h + ' cm' });
      formel.innerHTML = '<span class="nb"><span class="tx-gruen">x</span> = <span class="tx-gruen">h</span> · <span class="tx-blau">r</span> / (<span class="tx-blau">R</span> − <span class="tx-blau">r</span>) ' + lv(sim, 'x', gz(s.x) + ' cm') + '</span> &nbsp; ' +
        '<span class="nb">ganzer Kegel ' + lv(sim, 'Vg', '≈ ' + f2(s.Vg) + ' cm³') + '</span> <span class="nb">− Spitze ' + lv(sim, 'Vk', '≈ ' + f2(s.Vk) + ' cm³') + '</span> &nbsp; ' +
        '<span class="nb">V ' + lv(sim, 'V', '≈ ' + f2(s.V) + ' cm³') + '</span><br>' +
        '<span class="nb"><span class="tx-orange">m</span> = √(<span class="tx-gruen">h</span>² + (<span class="tx-blau">R</span> − <span class="tx-blau">r</span>)²) ' + lv(sim, 'm', gz(s.m) + ' cm') + '</span> &nbsp; ' +
        '<span class="nb"><span class="tx-orange">M</span> = π · (<span class="tx-blau">R</span> + <span class="tx-blau">r</span>) · <span class="tx-orange">m</span> ' + lv(sim, 'M', '≈ ' + f2(s.M) + ' cm²') + '</span>';
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.lo = null; merk.hi = null; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Blende den Ergänzungskegel ein und zieh den oberen Radius \\(r\\) vom kleinsten Wert bis knapp unter \\(R\\). Was geschieht mit der Spitze?',
        aufl: 'Je näher \\(r\\) an \\(R\\) liegt, desto steiler ist der Mantel und desto höher liegt die Spitze. Bei \\(r = R\\) gäbe es keine Spitze mehr: Der Körper wäre ein Zylinder.',
        ok: function(s){ return s.erg && s.lo <= 1 && s.hi >= s.R - 0.5; } },
      { text: 'Ein Kegelstumpf mit \\(R = 6\\ \\text{cm}\\) ist \\(4\\ \\text{cm}\\) hoch. Der ganze Kegel, aus dem er geschnitten ist, war \\(12\\ \\text{cm}\\) hoch. Stell den Stumpf ein.',
        aufl: 'Die Spitze ist \\(12 - 4 = 8\\ \\text{cm}\\) hoch und eine Kopie des ganzen Kegels mit \\(k = \\tfrac{8}{12} = \\tfrac{2}{3}\\). Also \\(r = \\tfrac{2}{3} \\cdot 6\\ \\text{cm} = 4\\ \\text{cm}\\).',
        verb: { x: 1, Vg: 1, Vk: 1, V: 1 }, ok: function(s){ return s.R === 6 && s.h === 4 && s.r === 4; } },
      { text: 'Ein Kegelstumpf hat die Radien \\(R = 5\\ \\text{cm}\\) und \\(r = 2\\ \\text{cm}\\) und die Mantellinie \\(m = 5\\ \\text{cm}\\). Stell ihn ein.',
        aufl: 'Stützdreieck mit den Katheten \\(h\\) und \\(R - r = 3\\ \\text{cm}\\): \\(h = \\sqrt{5^2 - 3^2}\\ \\text{cm} = 4\\ \\text{cm}\\).',
        verb: { m: 1, M: 1 }, ok: function(s){ return s.R === 5 && s.r === 2 && s.h === 4; } },
      { text: 'Ein Kegelstumpf mit \\(R = 4\\ \\text{cm}\\) und \\(r = 2\\ \\text{cm}\\) fasst rund \\(205.25\\ \\text{cm}^3\\). Stell ihn ein.',
        aufl: 'Aus \\(V = \\dfrac{\\pi h}{3} \\cdot (R^2 + Rr + r^2) = \\dfrac{28\\pi}{3} \\cdot h\\) folgt \\(h = \\dfrac{3 \\cdot 205.25}{28\\pi}\\ \\text{cm} \\approx 7.00\\ \\text{cm}\\).',
        verb: { V: 1, Vg: 1, Vk: 1 }, ok: function(s){ return s.R === 4 && s.r === 2 && s.h === 7; } },
      { text: 'Ein Kegelstumpf mit \\(R = 6\\ \\text{cm}\\) und \\(r = 3\\ \\text{cm}\\) hat den Mantel \\(M \\approx 164.87\\ \\text{cm}^2\\). Stell ihn ein.',
        aufl: '\\(m = \\dfrac{M}{\\pi (R + r)} = \\dfrac{164.87}{9\\pi}\\ \\text{cm} \\approx 5.83\\ \\text{cm}\\), dann \\(h = \\sqrt{m^2 - 3^2}\\ \\text{cm} \\approx 5.00\\ \\text{cm}\\) (mit dem ungerundeten \\(m\\)).',
        verb: { m: 1, M: 1 }, ok: function(s){ return s.R === 6 && s.r === 3 && s.h === 5; } }
    ], sim);
    ['R', 'r', 'h'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    R.erg.addEventListener('change', zeichnen);
    zeichnen();
  })();
