
  function regler(fig, namen){ var R = {}; namen.forEach(function(p){ R[p] = fig.querySelector('[data-p=' + p + ']'); }); return R; }
  function werte(fig, o){ for (var p in o){ var e = fig.querySelector('[data-v=' + p + ']'); if (e) e.textContent = o[p]; } }
  function alle(pts, si){ return pts.map(si.p); }
  function grenzen(q){ var x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    q.forEach(function(p){ x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); });
    return { x0: x0, x1: x1, y0: y0, y1: y1 }; }
  /* Netz in Malerreihenfolge zeichnen (hinten zuerst). glatt: die Seitenflächen ohne Fugen (abrollender Mantel). */
  function netzMalen(B, fl, si, glatt, n){
    var rechts = Math.floor((n - 1) / 2) + (n - 1) % 2;
    var liste = fl.map(function(f, idx){
      var t = 0; f.P.forEach(function(P){ t += si.tiefe(P); });
      return { f: f, idx: idx, t: t / f.P.length, q: f.P.map(si.p) };
    }).sort(function(a, b){ return a.t - b.t; });
    liste.forEach(function(o){
      if (o.f.art !== 'seite'){ B.flaeche(o.q, 'rk-g rk-fest'); return; }
      if (!glatt){ B.flaeche(o.q, 'rk-m rk-fest'); return; }
      B.flaeche(o.q, 'rk-m rk-fuge');
      B.linie(o.q[0], o.q[1], 'rk-mk'); B.linie(o.q[3], o.q[2], 'rk-mk');
      if (o.idx === rechts) B.linie(o.q[1], o.q[2], 'rk-mk');
      if (o.idx === fl.filter(function(f){ return f.art === 'seite'; }).length - 1) B.linie(o.q[0], o.q[3], 'rk-mk');
      if (n === 1 || (o.idx === 0 && rechts === 0)) B.linie(o.q[1], o.q[2], 'rk-mk');
    });
    return liste;
  }

  /* ---------- Kapitel 1: Prisma mit Netz ----------
     Regelmässiges n-Eck als Grundfläche (n = 3 … 8), Seite a, Höhe h; das Netz klappt auf, der Körper dreht sich.
     Nicht die Zahlen der Clips (Dreieck a = 6, h = 10; Quader 4 × 3 × 2; Kontrolle: Fünfeck, 4.5 × 2.5 × 5, 3-4-5);
     kein Würfel mit O = 150 (Kontrollclip Kapitel 5) oder O = 96, 216 (Clip Kapitel 5). */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var B = Bild(fig.querySelector('svg'), 440, 330), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['n', 'a', 'h', 't', 'w']);
    var merk = { auf: false, zu: false };
    function zust(){
      var n = +R.n.value, a = +R.a.value, h = +R.h.value, t = +R.t.value / 100;
      if (t === 1) merk.auf = true;
      if (merk.auf && t === 0) merk.zu = true;
      var G = n * a * a / (4 * Math.tan(Math.PI / n));
      return { n: n, a: a, h: h, t: t, U: n * a, M: n * a * h, G: G, O: 2 * G + n * a * h, auf: merk.auf, zu: merk.zu };
    }
    function zeichnen(){
      var s = zust(); pr();
      var Gp = vieleck(s.n, umkreis(s.n, s.a)), az = +R.w.value, K = prisma(Gp, s.h), si0 = Sicht(az, 22);
      B.leer();
      B.passen(alle(K.E, si0), [40, 34], 30); var k0 = B.k;
      var flach = netz(Gp, s.h, 1, true, true), pf = [], sf = Sicht(0, 0);
      flach.forEach(function(f){ pf = pf.concat(alle(f.P, sf)); });
      B.passen(pf, [26, 30], 30); var k1 = B.k;
      if (s.t === 0){
        B.mitte(alle(K.E, si0)); B.k = k0;
        var P = koerper(B, K, si0), g = grenzen(P), vis = sichtbar(K, si0), best = -1, i;
        for (i = 0; i < s.n; i++) if (vis[2 + i] && (best < 0 || P[i][1] + P[(i + 1) % s.n][1] < P[best][1] + P[(best + 1) % s.n][1])) best = i;
        if (best >= 0) B.text([(P[best][0] + P[(best + 1) % s.n][0]) / 2, (P[best][1] + P[(best + 1) % s.n][1]) / 2], 'a', 'rk-blau rk-var', 'middle', 0, 17);
        var re = 0; for (i = 1; i < s.n; i++) if (P[i][0] > P[re][0]) re = i;
        B.linie(P[re], P[s.n + re], 'rk-h');
        B.text([P[re][0], (P[re][1] + P[s.n + re][1]) / 2], 'h', 'rk-gruen rk-var', 'start', 9, 5);
      } else {
        var si = Sicht(az * (1 - s.t), 22 * (1 - s.t)), fl = netz(Gp, s.h, s.t, true, true), pts = [];
        fl.forEach(function(f){ pts = pts.concat(alle(f.P, si)); });
        // Massstab zwischen Körper und Netz, aber nie grösser, als das Zwischenbild in den Rahmen passt
        B.passen(pts, [26, 30], k0 + (k1 - k0) * s.t);
        netzMalen(B, fl, si, false, s.n);
        if (s.t === 1){
          var sp = []; fl.forEach(function(f){ if (f.art === 'seite') sp = sp.concat(alle(f.P, si)); });
          var gs = grenzen(sp), d = 7 / B.k;
          B.linie([gs.x0, gs.y0 - d], [gs.x1, gs.y0 - d], 'rk-u');
          B.text([gs.x1, gs.y0 - d], 'U = ' + s.n + ' · a', 'rk-orange', 'end', 0, 17);
          B.linie([gs.x1 + d, gs.y0], [gs.x1 + d, gs.y1], 'rk-h');
          B.text([gs.x1 + d, (gs.y0 + gs.y1) / 2], 'h', 'rk-gruen rk-var', 'start', 6, 5);
        }
      }
      werte(fig, { n: s.n, a: s.a + ' cm', h: s.h + ' cm', t: Math.round(s.t * 100) + ' %', w: az + '°' });
      formel.innerHTML = '<span class="nb"><span class="tx-orange">U</span> = ' + s.n + ' · ' + s.a + ' cm = ' + lv(sim, 'U', s.U + ' cm') + '</span> &nbsp; ' +
        '<span class="nb"><span class="tx-orange">M</span> = <span class="tx-orange">U</span> · <span class="tx-gruen">h</span> = ' + lv(sim, 'M', s.M + ' cm²') + '</span> &nbsp; ' +
        '<span class="nb"><span class="tx-blau">G</span> ' + (s.n === 4 ? '= ' : '≈ ') + lv(sim, 'G', (s.n === 4 ? fz(s.G) : f2(s.G)) + ' cm²') + '</span> &nbsp; ' +
        '<span class="nb">O = 2 · <span class="tx-blau">G</span> + <span class="tx-orange">M</span> ' + (s.n === 4 ? '= ' : '≈ ') + lv(sim, 'O', (s.n === 4 ? fz(s.O) : f2(s.O)) + ' cm²') + '</span>';
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.auf = false; merk.zu = false; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Klapp das Netz ganz auf und wieder ganz zu. Zähl im Netz die Flächen: Wie viele sind es bei diesem Prisma?',
        aufl: 'Über jeder Seite der Grundfläche steht eine Seitenfläche, dazu kommen Grundfläche und Deckfläche: bei \\(n\\) Ecken \\(n + 2\\) Flächen. Beim Quadrat sind es \\(6\\).',
        ok: function(s){ return s.auf && s.zu; } },
      { text: 'Stell ein Prisma mit \\(12\\) Ecken ein. Dreh es, damit du nachzählen kannst.',
        aufl: 'Jede Ecke der Grundfläche kommt in der Deckfläche nochmals vor: \\(2 \\cdot 6 = 12\\) Ecken.',
        ok: function(s){ return s.n === 6; } },
      { text: 'Stell ein Prisma mit \\(21\\) Kanten ein.',
        aufl: 'Ein Prisma über einem \\(n\\)-Eck hat \\(3n\\) Kanten: \\(n\\) unten, \\(n\\) oben und \\(n\\) Seitenkanten. \\(3 \\cdot 7 = 21\\).',
        ok: function(s){ return s.n === 7; } },
      { text: 'Der abgewickelte Mantel soll ein Rechteck von \\(24\\ \\text{cm}\\) Breite und \\(5\\ \\text{cm}\\) Höhe sein. Stell ein solches Prisma ein und klapp es ganz auf.',
        aufl: 'Die Breite ist der Umfang \\(U = n \\cdot a = 24\\ \\text{cm}\\). Es gibt mehrere Lösungen: \\(4 \\cdot 6\\), \\(6 \\cdot 4\\) oder \\(8 \\cdot 3\\).',
        verb: { U: 1, M: 1, O: 1 }, ok: function(s){ return s.U === 24 && s.h === 5 && s.t === 1; } },
      { text: 'Ein Prisma mit einem gleichseitigen Dreieck als Grundfläche hat den Mantel \\(M = 60\\ \\text{cm}^2\\) und die Höhe \\(h = 5\\ \\text{cm}\\). Stell es ein.',
        aufl: '\\(U = M : h = 12\\ \\text{cm}\\), also \\(a = 12\\ \\text{cm} : 3 = 4\\ \\text{cm}\\).',
        verb: { U: 1, M: 1, O: 1 }, ok: function(s){ return s.n === 3 && s.a === 4 && s.h === 5; } },
      { text: 'Ein Prisma hat ein Quadrat mit der Seite \\(a = 4\\ \\text{cm}\\) als Grundfläche und die Oberfläche \\(O = 128\\ \\text{cm}^2\\). Stell es ein.',
        aufl: 'Grundfläche und Deckfläche: \\(2 \\cdot 16\\ \\text{cm}^2 = 32\\ \\text{cm}^2\\). Für den Mantel bleiben \\(96\\ \\text{cm}^2 = U \\cdot h = 16\\ \\text{cm} \\cdot h\\), also \\(h = 6\\ \\text{cm}\\).',
        verb: { M: 1, O: 1 }, ok: function(s){ return s.n === 4 && s.a === 4 && s.h === 6; } }
    ], sim);
    for (var p in R) R[p].addEventListener('input', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Schichten ----------
     Quader oder Prisma über einem rechtwinkligen Dreieck, aus Schichten von 1 cm; stehend oder liegend.
     Nicht die Zahlen der Clips (4 × 3 × 2; Dach 6 / 1.5 / 10; Kontrolle: Katheten 9 und 4, h = 5). */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var B = Bild(fig.querySelector('svg'), 440, 330), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['a', 'b', 'h', 'w', 'form', 'lieg']);
    var merk = { lo: null, hi: null };
    function zust(){
      var a = +R.a.value, b = +R.b.value, h = +R.h.value, tri = R.form.value === 'dreieck';
      if (merk.lo === null || h < merk.lo) merk.lo = h;
      if (merk.hi === null || h > merk.hi) merk.hi = h;
      var G = tri ? a * b / 2 : a * b;
      return { a: a, b: b, h: h, tri: tri, lieg: R.lieg.checked, G: G, V: G * h, lo: merk.lo, hi: merk.hi };
    }
    function zeichnen(){
      var s = zust(); pr();
      var az = +R.w.value, Gp = s.tri ? [[-s.a / 3, -s.b / 3], [2 * s.a / 3, -s.b / 3], [-s.a / 3, 2 * s.b / 3]]
                                      : [[-s.a / 2, -s.b / 2], [s.a / 2, -s.b / 2], [s.a / 2, s.b / 2], [-s.a / 2, s.b / 2]];
      var K = prisma(Gp, s.h), si = Sicht(s.lieg ? az - 75 : az, 24);
      if (s.lieg) liegend(K);
      // Massstab je Aufgabe (so gross, wie ihr Zielkörper Platz hat); wer grösser stellt, bekommt ihn kleiner gezeichnet
      B.leer(); B.passen(alle(K.E, si), [36, 30], sim.aufgabe == null ? 24 : [28, 34, 36, 30, 40, 34][sim.aufgabe] || 24);
      var P = koerper(B, K, si, s.tri || s.lieg ? { schichten: s.h } : { schichten: s.h, karo: [s.a, s.b], streifen: [s.a, s.b, s.a, s.b] });
      werte(fig, { a: s.a + ' cm', b: s.b + ' cm', h: s.h + ' cm', w: az + '°' });
      formel.innerHTML = '<span class="nb"><span class="tx-blau">G</span> = ' + (s.tri ? '½ · ' : '') + s.a + ' · ' + s.b + ' cm² = ' + lv(sim, 'G', fz(s.G) + ' cm²') + '</span> &nbsp; ' +
        '<span class="nb"><span class="tx-gruen">h</span> = ' + s.h + ' cm' + (s.lieg ? ' (Länge)' : '') + '</span> &nbsp; ' +
        '<span class="nb">V = <span class="tx-blau">G</span> · <span class="tx-gruen">h</span> = ' + lv(sim, 'V', fz(s.V) + ' cm³') + '</span>';
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.lo = null; merk.hi = null; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Zieh die Höhe \\(h\\) von \\(1\\ \\text{cm}\\) bis \\(8\\ \\text{cm}\\). Um wie viel wächst das Volumen mit jeder Schicht?',
        aufl: 'Jede Schicht bringt so viele Kubikzentimeter, wie die Grundfläche Quadratzentimeter hat: bei \\(G = 12\\ \\text{cm}^2\\) sind es \\(12\\ \\text{cm}^3\\).',
        ok: function(s){ return s.lo === 1 && s.hi === 8; } },
      { text: 'Stell einen Quader mit der Grundfläche \\(G = 10\\ \\text{cm}^2\\) und dem Volumen \\(V = 60\\ \\text{cm}^3\\) ein.',
        aufl: '\\(h = V : G = 60\\ \\text{cm}^3 : 10\\ \\text{cm}^2 = 6\\ \\text{cm}\\).',
        verb: { G: 1, V: 1 }, ok: function(s){ return !s.tri && s.G === 10 && s.h === 6; } },
      { text: 'Wähle das Dreieck als Grundfläche. Gesucht ist ein Prisma mit \\(G = 14\\ \\text{cm}^2\\) und \\(V = 56\\ \\text{cm}^3\\).',
        aufl: 'Beim rechtwinkligen Dreieck ist \\(G = \\tfrac{1}{2} \\cdot a \\cdot b\\), also \\(a \\cdot b = 28\\ \\text{cm}^2\\): \\(a = 7\\ \\text{cm}\\), \\(b = 4\\ \\text{cm}\\). Die Höhe ist \\(56 : 14 = 4\\ \\text{cm}\\).',
        verb: { G: 1, V: 1 }, ok: function(s){ return s.tri && s.G === 14 && s.h === 4; } },
      { text: 'Ein Quader mit \\(a = 6\\ \\text{cm}\\), \\(b = 4\\ \\text{cm}\\) und \\(h = 5\\ \\text{cm}\\) fasst \\(120\\ \\text{cm}^3\\). Stell ein gleich hohes Prisma mit dreieckiger Grundfläche ein, das gleich viel fasst.',
        aufl: 'Das Dreieck braucht dieselbe Fläche \\(24\\ \\text{cm}^2\\): \\(\\tfrac{1}{2} \\cdot 8 \\cdot 6 = 24\\).',
        verb: { G: 1, V: 1 }, ok: function(s){ return s.tri && s.G === 24 && s.h === 5; } },
      { text: 'Ein Dach liegt: Schalte auf «liegend». Der Giebel ist ein rechtwinkliges Dreieck mit \\(a = 4\\ \\text{cm}\\) und \\(b = 3\\ \\text{cm}\\), das Volumen soll \\(36\\ \\text{cm}^3\\) sein.',
        aufl: '\\(G = \\tfrac{1}{2} \\cdot 4 \\cdot 3 = 6\\ \\text{cm}^2\\). Die Höhe des Prismas ist seine Länge: \\(36 : 6 = 6\\ \\text{cm}\\).',
        verb: { V: 1 }, ok: function(s){ return s.tri && s.lieg && s.a === 4 && s.b === 3 && s.h === 6; } },
      { text: 'Ein Quader mit der Grundfläche \\(6\\ \\text{cm} \\times 5\\ \\text{cm}\\) soll \\(0.15\\ \\text{L}\\) fassen. Stell ihn ein.',
        aufl: '\\(0.15\\ \\text{L} = 0.15\\ \\text{dm}^3 = 150\\ \\text{cm}^3\\), also \\(h = 150 : 30 = 5\\ \\text{cm}\\).',
        verb: { V: 1 }, ok: function(s){ return !s.tri && s.G === 30 && (s.a === 6 || s.a === 5) && s.h === 5; } }
    ], sim);
    ['a', 'b', 'h', 'w'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    R.form.addEventListener('change', zeichnen); R.lieg.addEventListener('change', zeichnen);
    zeichnen(); setTimeout(zeichnen, 0);   // nochmals, sobald die Leiste die erste Aufgabe gesetzt hat (Massstab)
  })();

  /* ---------- Kapitel 3: Zylinder, der Mantel rollt ab ----------
     Nicht die Zahlen der Clips (r = 3, h = 8 ist der Startwert, keine Aufgabe; d = 80; Kontrolle: d = 10, h = 12;
     r = 4; r = 3, h = 10; r = 4, h = 3 gegen r = 3, h = 4). Kein Ziel mit r = 2: Dort sind Mantel und Volumen
     dieselbe Zahl (2πrh = πr²h). */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var B = Bild(fig.querySelector('svg'), 440, 330), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['r', 'h', 't', 'e', 'deckel']);
    var N = 36, merk = { auf: false, zu: false, erst: false, dann: false };
    function zust(){
      var r = +R.r.value, h = +R.h.value, t = +R.t.value / 100, dk = R.deckel.checked;
      if (t === 1) merk.auf = true;
      if (merk.auf && t === 0) merk.zu = true;
      if (r === 1.5 && h === 5) merk.erst = true;
      if (merk.erst && r === 3 && h === 5) merk.dann = true;
      var G = Math.PI * r * r, M = 2 * Math.PI * r * h;
      return { r: r, h: h, t: t, deckel: dk, U: 2 * Math.PI * r, M: M, G: G, O: (dk ? 2 : 1) * G + M, V: G * h,
               auf: merk.auf, zu: merk.zu, erst: merk.erst, dann: merk.dann };
    }
    function zeichnen(){
      var s = zust(); pr();
      var elv = +R.e.value, Gp = vieleck(N, s.r), K = prisma(Gp, s.h), si0 = Sicht(0, elv);
      B.leer();
      var flach = netz(Gp, s.h, 1, s.deckel, true), pf = [], sf = Sicht(0, 0);
      flach.forEach(function(f){ pf = pf.concat(alle(f.P, sf)); });
      B.passen(pf, [24, 30], 21); var k1 = B.k, k0 = 21;
      if (s.t === 0){
        B.mitte(alle(K.E, si0)); B.k = k0;
        koerper(B, K, si0, { glatt: true, offen: !s.deckel });
        var m = si0.p([0, 0, s.h]), q = si0.p([s.r, 0, s.h]), u = si0.p([s.r, 0, 0]);
        B.linie(m, q, 'rk-r'); B.punkt(m, 'rk-p');
        B.text([(m[0] + q[0]) / 2, m[1]], 'r', 'rk-blau rk-var', 'middle', 0, -6);
        B.linie(u, q, 'rk-h'); B.text([q[0], (u[1] + q[1]) / 2], 'h', 'rk-gruen rk-var', 'start', 8, 5);
        if (!s.deckel) B.text([m[0], m[1]], 'offen', '', 'middle', 0, 22);
      } else {
        var si = Sicht(0, elv * (1 - s.t)), fl = netz(Gp, s.h, s.t, s.deckel, true), pts = [];
        fl.forEach(function(f){ pts = pts.concat(alle(f.P, si)); });
        B.passen(pts, [24, 30], k0 + (k1 - k0) * s.t);   // nie grösser, als das Zwischenbild in den Rahmen passt
        netzMalen(B, fl, si, true, N);
        if (s.t === 1){
          var sp = []; fl.forEach(function(f){ if (f.art === 'seite') sp = sp.concat(alle(f.P, si)); });
          var gs = grenzen(sp), d = 7 / B.k;
          B.linie([gs.x0, gs.y0 - d], [gs.x1, gs.y0 - d], 'rk-u');
          B.text([gs.x1, gs.y0 - d], 'U = 2πr', 'rk-orange', 'end', 0, 17);
          B.linie([gs.x1 + d, gs.y0], [gs.x1 + d, gs.y1], 'rk-h');
          B.text([gs.x1 + d, (gs.y0 + gs.y1) / 2], 'h', 'rk-gruen rk-var', 'start', 6, 5);
        }
      }
      werte(fig, { r: s.r + ' cm', h: s.h + ' cm', t: Math.round(s.t * 100) + ' %', e: elv + '°' });
      formel.innerHTML = '<span class="nb"><span class="tx-orange">U</span> = 2π · ' + s.r + ' cm ≈ ' + lv(sim, 'U', f2(s.U) + ' cm') + '</span> &nbsp; ' +
        '<span class="nb"><span class="tx-orange">M</span> = <span class="tx-orange">U</span> · <span class="tx-gruen">h</span> ≈ ' + lv(sim, 'M', f2(s.M) + ' cm²') + '</span> &nbsp; ' +
        '<span class="nb"><span class="tx-blau">G</span> = π · ' + s.r + '² cm² ≈ ' + lv(sim, 'G', f2(s.G) + ' cm²') + '</span><br>' +
        '<span class="nb">' + (s.deckel ? 'O = 2 · <span class="tx-blau">G</span> + <span class="tx-orange">M</span>' : 'Aussenfläche = <span class="tx-blau">G</span> + <span class="tx-orange">M</span>') + ' ≈ ' + lv(sim, 'O', f2(s.O) + ' cm²') + '</span> &nbsp; ' +
        '<span class="nb">V = <span class="tx-blau">G</span> · <span class="tx-gruen">h</span> ≈ ' + lv(sim, 'V', f2(s.V) + ' cm³') + '</span>';
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.auf = merk.zu = merk.erst = merk.dann = false; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Roll den Mantel ganz ab und wieder auf. Welche Form hat der abgerollte Mantel, und woher kommt seine Breite?',
        aufl: 'Ein Rechteck. Seine Breite ist der Umfang des Kreises, \\(U = 2\\pi r\\).',
        ok: function(s){ return s.auf && s.zu; } },
      { text: 'Der abgerollte Mantel soll rund \\(15.71\\ \\text{cm}\\) breit und \\(6\\ \\text{cm}\\) hoch sein. Stell den Zylinder ein und roll ihn ganz ab.',
        aufl: '\\(r = U : (2\\pi) = 15.71\\ \\text{cm} : (2\\pi) \\approx 2.50\\ \\text{cm}\\).',
        verb: { U: 1, M: 1, O: 1 }, ok: function(s){ return s.r === 2.5 && s.h === 6 && s.t === 1; } },
      { text: 'Stell \\(r = 1.5\\ \\text{cm}\\) und \\(h = 5\\ \\text{cm}\\) ein und merk dir das Volumen. Verdopple dann den Radius. Wie ändert sich das Volumen?',
        aufl: 'Von \\(11.25\\pi \\approx 35.34\\ \\text{cm}^3\\) auf \\(45\\pi \\approx 141.37\\ \\text{cm}^3\\): viermal so viel, denn \\(r\\) steht im Quadrat.',
        ok: function(s){ return s.erst && s.dann && s.r === 3 && s.h === 5; } },
      { text: 'Ein Becher ohne Deckel: Nimm den Deckel weg und stell \\(r = 3.5\\ \\text{cm}\\), \\(h = 9\\ \\text{cm}\\) ein. Woraus besteht jetzt die Aussenfläche?',
        aufl: 'Aus einem Kreis und dem Mantel: \\(\\pi \\cdot 3.5^2 + 2\\pi \\cdot 3.5 \\cdot 9 = 75.25\\pi \\approx 236.40\\ \\text{cm}^2\\).',
        verb: { O: 1 }, ok: function(s){ return !s.deckel && s.r === 3.5 && s.h === 9; } },
      { text: 'Stell einen Zylinder ein, dessen abgerollter Mantel fast ein Quadrat ist: Breite und Höhe unterscheiden sich um weniger als \\(0.5\\ \\text{cm}\\). Prüf es, indem du ganz abrollst.',
        aufl: 'Die Höhe muss etwa \\(2\\pi r \\approx 6.28 \\cdot r\\) sein, zum Beispiel \\(r = 1\\ \\text{cm}\\), \\(h = 6\\ \\text{cm}\\).',
        verb: { U: 1 }, ok: function(s){ return Math.abs(s.U - s.h) < 0.5 && s.t === 1; } },
      { text: 'Eine Dose hat den Durchmesser \\(9\\ \\text{cm}\\) und die Höhe \\(5\\ \\text{cm}\\). Stell sie ein.',
        aufl: 'Der Regler stellt den Radius: \\(r = 9\\ \\text{cm} : 2 = 4.5\\ \\text{cm}\\). \\(V = \\pi \\cdot 4.5^2 \\cdot 5 = 101.25\\pi \\approx 318.09\\ \\text{cm}^3\\).',
        verb: { V: 1, G: 1, U: 1, M: 1, O: 1 }, ok: function(s){ return s.r === 4.5 && s.h === 5; } }
    ], sim);
    ['r', 'h', 't', 'e'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    R.deckel.addEventListener('change', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 4: schiefer Stapel (Cavalieri) ----------
     Ein Stapel aus Schichten von 0.5 cm; die Deckfläche wird um v nach rechts geschoben. Quader mit quadratischer
     Grundfläche (a = 3 cm) oder Zylinder (r = 1.5 cm; nicht r = 2 wie im Clip: Dort sind Mantel und Volumen dieselbe Zahl).
     Nicht die Zahlen der Clips (Stapel h = 6, v = 2.5 → s = 6.5; s = 10, 60°; Kontrolle: 20 / 13 / 12; 10 / 6 / 8) und
     nicht die der Aufgabe 4a (s = 8.5, v = 4). Kein Ziel liegt auf dem Startwert h = 6. */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var B = Bild(fig.querySelector('svg'), 440, 330), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['h', 'v', 'form']);
    var merk = { ganz: false, zurueck: false };
    function zust(){
      var h = +R.h.value, v = +R.v.value, zy = R.form.value === 'zylinder';
      if (v === 6) merk.ganz = true;
      if (merk.ganz && v === 0) merk.zurueck = true;
      var G = zy ? Math.PI * 2.25 : 9;
      return { h: h, v: v, zyl: zy, G: G, V: G * h, s: Math.sqrt(h * h + v * v), ganz: merk.ganz, zurueck: merk.zurueck };
    }
    function zeichnen(){
      var s = zust(); pr();
      var si = Sicht(s.zyl ? 0 : 14, 16), N = Math.round(s.h / 0.5), i, rr = 1.5;
      var Gp = s.zyl ? vieleck(36, 1.5) : [[-1.5, -1.5], [1.5, -1.5], [1.5, 1.5], [-1.5, 1.5]];
      B.leer(); B.k = 23;
      var rahmen = prisma(Gp, 8, [6, 0]).E.concat(prisma(Gp, 8).E);
      B.mitte(alle(rahmen, si)); B.cv -= 0.4;
      for (i = 0; i < N; i++){
        var dx = s.v * (i + 0.5) / N;
        koerper(B, prisma(Gp.map(function(q){ return [q[0] + dx, q[1]]; }), 0.5, [0, 0], i * 0.5), si, { glatt: s.zyl, ohne: true });
      }
      var y0 = s.zyl ? 0 : -1.5, U = si.p([rr, y0, 0]), T = si.p([rr + s.v, y0, s.h]), F = si.p([rr + s.v, y0, 0]);
      if (s.v > 0){
        B.linie(U, F, 'rk-hilf'); B.text([(U[0] + F[0]) / 2, U[1]], 'v', 'rk-var', 'middle', 0, 17);
        B.linie(U, T, 'rk-u'); B.text([(U[0] + T[0]) / 2, (U[1] + T[1]) / 2], 's', 'rk-orange rk-var', 'end', -8, -2);
      }
      // «h» rechts der gestrichelten Linie, bei v = 0 so weit draussen, dass es nicht auf dem Stapel steht
      B.linie(F, T, 'rk-h rk-hg'); B.text([F[0], (F[1] + T[1]) / 2], 'h', 'rk-gruen rk-var', 'start', s.zyl ? 10 : Math.max(10, 28 - 23 * s.v), 5);
      werte(fig, { h: s.h + ' cm', v: s.v + ' cm' });
      formel.innerHTML = '<span class="nb"><span class="tx-blau">G</span> ' + (s.zyl ? '= π · 1.5² cm² ≈ ' + f2(s.G) : '= 3 · 3 cm² = 9') + ' cm²</span> &nbsp; ' +
        '<span class="nb"><span class="tx-gruen">h</span> = ' + lv(sim, 'h', s.h + ' cm') + '</span> &nbsp; ' +
        '<span class="nb"><span class="tx-orange">s</span> = √(h² + v²) ' + (gl(s.s, rund(s.s, 2)) ? '= ' : '≈ ') + lv(sim, 's', (gl(s.s, rund(s.s, 2)) ? fz(s.s) : f2(s.s)) + ' cm') + '</span> &nbsp; ' +
        '<span class="nb">V = <span class="tx-blau">G</span> · <span class="tx-gruen">h</span> ' + (s.zyl ? '≈ ' : '= ') + lv(sim, 'V', (s.zyl ? f2(s.V) : fz(s.V)) + ' cm³') + '</span>';
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.ganz = merk.zurueck = false; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Schieb die Deckfläche ganz nach rechts und wieder zurück. Welche Grössen in der Zeile unter dem Bild ändern sich, welche nicht?',
        aufl: '\\(G\\), \\(h\\) und damit \\(V\\) bleiben. Nur die Seitenkante \\(s\\) wird länger.',
        ok: function(s){ return s.ganz && s.zurueck; } },
      { text: 'Der Stapel soll \\(4\\ \\text{cm}\\) hoch sein und Seitenkanten von \\(5\\ \\text{cm}\\) haben. Wie weit musst du schieben?',
        aufl: 'Pythagoras: \\(v = \\sqrt{5^2 - 4^2}\\ \\text{cm} = 3\\ \\text{cm}\\).',
        verb: { s: 1 }, ok: function(s){ return s.h === 4 && s.v === 3; } },
      { text: 'Ein schiefes Prisma hat Seitenkanten von \\(7.5\\ \\text{cm}\\); die Deckfläche ist um \\(6\\ \\text{cm}\\) verschoben. Stell es ein.',
        aufl: '\\(h = \\sqrt{7.5^2 - 6^2}\\ \\text{cm} = \\sqrt{20.25}\\ \\text{cm} = 4.5\\ \\text{cm}\\). Das Volumen ist \\(9 \\cdot 4.5 = 40.5\\ \\text{cm}^3\\).',
        verb: { s: 1, h: 1, V: 1 }, ok: function(s){ return !s.zyl && s.h === 4.5 && s.v === 6; } },
      { text: 'Wähle den Zylinder. Er soll rund \\(49.48\\ \\text{cm}^3\\) fassen, und seine Deckfläche soll um \\(2\\ \\text{cm}\\) verschoben sein.',
        aufl: '\\(h = V : G = 49.48 : (2.25\\pi) \\approx 7.00\\ \\text{cm}\\). Die Verschiebung ändert daran nichts.',
        verb: { V: 1, h: 1 }, ok: function(s){ return s.zyl && s.h === 7 && s.v === 2; } },
      { text: 'Ein schiefes Prisma mit der Grundfläche \\(9\\ \\text{cm}^2\\) fasst \\(72\\ \\text{cm}^3\\). Seine Seitenkanten sind \\(10\\ \\text{cm}\\) lang. Stell es ein.',
        aufl: '\\(h = 72 : 9 = 8\\ \\text{cm}\\), dann \\(v = \\sqrt{10^2 - 8^2}\\ \\text{cm} = 6\\ \\text{cm}\\).',
        verb: { V: 1, s: 1, h: 1 }, ok: function(s){ return !s.zyl && s.h === 8 && s.v === 6; } }
    ], sim);
    ['h', 'v'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    R.form.addEventListener('change', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 5: rückwärts rechnen ----------
     Ein Körper mit einer unbekannten Grösse; der Wert wird eingetippt und geprüft. */
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var B = Bild(fig.querySelector('svg'), 440, 300), feld = fig.querySelector('[data-p=x]'), knopf = fig.querySelector('.rw-pruefen'),
        rueck = fig.querySelector('.rw-rueck'), lab = fig.querySelector('.rw-label'), einh = fig.querySelector('.rw-einheit');
    var stand = { gut: false };
    function quader(a, b, c, ta, tb, tc, info){
      return function(){
        var K = prisma([[-a / 2, -b / 2], [a / 2, -b / 2], [a / 2, b / 2], [-a / 2, b / 2]], c), si = Sicht(30, 24);
        B.passen(alle(K.E, si), [70, 50], 24); var P = koerper(B, K, si);
        B.text([(P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2], ta, '', 'middle', -4, 18);
        B.text([(P[1][0] + P[2][0]) / 2, (P[1][1] + P[2][1]) / 2], tb, '', 'start', 8, 12);
        B.text([P[0][0], (P[0][1] + P[4][1]) / 2], tc, 'rk-gruen', 'end', -8, 5);
        B.text([B.cu, B.cv], info, '', 'middle', 0, -B.H / 2 + 20);
      };
    }
    function zylinder(r, h, tr, th, info){
      return function(){
        var K = prisma(vieleck(36, r), h), si = Sicht(0, 20);
        B.passen(alle(K.E, si), [70, 50], 22); koerper(B, K, si, { glatt: true });
        var m = si.p([0, 0, h]), q = si.p([r, 0, h]), u = si.p([r, 0, 0]);
        B.linie(m, q, 'rk-r'); B.punkt(m, 'rk-p'); B.text([(m[0] + q[0]) / 2, m[1]], tr, 'rk-blau', 'middle', 0, -6);
        B.text([q[0], (u[1] + q[1]) / 2], th, 'rk-gruen', 'start', 8, 5);
        B.text([B.cu, B.cv], info, '', 'middle', 0, -B.H / 2 + 20);
      };
    }
    function dreieck(a, b, h, ta, tb, th, info){
      return function(){
        var K = prisma([[-a / 3, -b / 3], [2 * a / 3, -b / 3], [-a / 3, 2 * b / 3]], h), si = Sicht(-25, 26);
        B.passen(alle(K.E, si), [84, 54], 24); var P = koerper(B, K, si), q = Math.min(a, b) / 5;
        // die Katheten aussen an den zwei sichtbaren Kanten der Grundfläche, der rechte Winkel in der Deckfläche
        B.text([(P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2], ta, '', 'middle', 6, 20);
        B.text([(P[0][0] + P[2][0]) / 2, (P[0][1] + P[2][1]) / 2], tb, '', 'end', -8, 12);
        B.zug([si.p([-a / 3 + q, -b / 3, h]), si.p([-a / 3 + q, -b / 3 + q, h]), si.p([-a / 3, -b / 3 + q, h])], 'rk-rw');
        B.text([P[1][0], (P[1][1] + P[4][1]) / 2], th, 'rk-gruen', 'start', 8, 5);
        B.text([B.cu, B.cv], info, '', 'middle', 0, -B.H / 2 + 20);
      };
    }
    var A = [
      { text: 'Ein Quader hat die Grundfläche \\(8\\ \\text{cm} \\times 5\\ \\text{cm}\\) und das Volumen \\(280\\ \\text{cm}^3\\). Wie hoch ist er?',
        aufl: '\\(h = \\dfrac{V}{G} = \\dfrac{280}{8 \\cdot 5}\\ \\text{cm} = 7\\ \\text{cm}\\).',
        name: 'h', einheit: 'cm', soll: 7, dez: 0, bild: function(g){ return quader(8, 5, 7, '8 cm', '5 cm', g ? 'h = 7 cm' : 'h = ?', 'V = 280 cm³'); },
        falsch: [[35, 'Geteilt wird durch die ganze Grundfläche \\(8 \\cdot 5\\), nicht nur durch eine Kante.'], [56, 'Geteilt wird durch die ganze Grundfläche \\(8 \\cdot 5\\), nicht nur durch eine Kante.']],
        tipp: 'Löse \\(V = G \\cdot h\\) nach \\(h\\) auf.' },
      { text: 'Ein Zylinder ist \\(9\\ \\text{cm}\\) hoch und fasst \\(400\\ \\text{cm}^3\\). Wie gross ist sein Radius? Runde auf zwei Dezimalen.',
        aufl: '\\(r = \\sqrt{\\dfrac{V}{\\pi h}} = \\sqrt{\\dfrac{400}{9\\pi}}\\ \\text{cm} \\approx 3.76\\ \\text{cm}\\). Nur die positive Lösung zählt: Ein Radius ist eine Länge.',
        name: 'r', einheit: 'cm', soll: Math.sqrt(400 / (9 * Math.PI)), dez: 2, bild: function(g){ return zylinder(3.76, 9, g ? 'r ≈ 3.76 cm' : 'r = ?', '9 cm', 'V = 400 cm³'); },
        falsch: [[400 / (9 * Math.PI), 'Das ist \\(r^2\\). Zieh noch die Wurzel.'], [2 * Math.sqrt(400 / (9 * Math.PI)), 'Das ist der Durchmesser. Gesucht ist der Radius.'], [Math.sqrt(400 / 9), 'Im Nenner fehlt \\(\\pi\\): \\(r^2 = \\dfrac{V}{\\pi h}\\).']],
        tipp: 'Löse \\(V = \\pi r^2 h\\) zuerst nach \\(r^2\\) auf, dann zieh die Wurzel.' },
      { text: 'Ein Würfel hat die Oberfläche \\(486\\ \\text{cm}^2\\). Wie lang ist seine Kante?',
        aufl: '\\(a^2 = 486\\ \\text{cm}^2 : 6 = 81\\ \\text{cm}^2\\), also \\(a = 9\\ \\text{cm}\\).',
        name: 'a', einheit: 'cm', soll: 9, dez: 0, bild: function(g){ return quader(9, 9, 9, g ? 'a = 9 cm' : 'a = ?', '', '', 'O = 486 cm²'); },
        falsch: [[81, 'Das ist \\(a^2\\), die Fläche eines Quadrats. Zieh noch die Wurzel.'], [Math.sqrt(486 / 4), 'Der Würfel hat sechs Flächen, nicht vier.'], [121.5, 'Der Würfel hat sechs Flächen, nicht vier. Und danach kommt noch die Wurzel.'], [Math.sqrt(486), 'Teile zuerst durch \\(6\\): Die Oberfläche besteht aus sechs Quadraten.']],
        tipp: 'Die Oberfläche besteht aus sechs gleichen Quadraten: \\(O = 6a^2\\).' },
      { text: 'Der Mantel eines Zylinders mit Radius \\(4\\ \\text{cm}\\) misst \\(300\\ \\text{cm}^2\\). Wie hoch ist der Zylinder? Runde auf zwei Dezimalen.',
        aufl: '\\(h = \\dfrac{M}{2\\pi r} = \\dfrac{300}{8\\pi}\\ \\text{cm} \\approx 11.94\\ \\text{cm}\\).',
        name: 'h', einheit: 'cm', soll: 300 / (8 * Math.PI), dez: 2, bild: function(g){ return zylinder(4, 11.94, '4 cm', g ? 'h ≈ 11.94 cm' : 'h = ?', 'M = 300 cm²'); },
        falsch: [[300 / (4 * Math.PI), 'Der Umfang ist \\(2\\pi r\\), nicht \\(\\pi r\\).'], [300 / (16 * Math.PI), 'Geteilt wird durch den Umfang \\(2\\pi r\\), nicht durch die Kreisfläche \\(\\pi r^2\\).']],
        tipp: 'Löse \\(M = 2\\pi r \\cdot h\\) nach \\(h\\) auf.' },
      { text: 'Ein Prisma hat als Grundfläche ein rechtwinkliges Dreieck mit den Katheten \\(6\\ \\text{cm}\\) und \\(5\\ \\text{cm}\\). Es fasst \\(180\\ \\text{cm}^3\\). Wie hoch ist es?',
        aufl: '\\(G = \\tfrac{1}{2} \\cdot 6 \\cdot 5\\ \\text{cm}^2 = 15\\ \\text{cm}^2\\), also \\(h = 180 : 15 = 12\\ \\text{cm}\\).',
        name: 'h', einheit: 'cm', soll: 12, dez: 0, bild: function(g){ return dreieck(6, 5, 12, '6 cm', '5 cm', g ? 'h = 12 cm' : 'h = ?', 'V = 180 cm³'); },
        falsch: [[6, 'Die Grundfläche ist ein Dreieck: \\(G = \\tfrac{1}{2} \\cdot 6 \\cdot 5\\), nicht \\(6 \\cdot 5\\).']],
        tipp: 'Bestimme zuerst die Grundfläche, dann \\(h = V : G\\).' }
    ];
    function aktuell(){ return sim.aufgabe == null ? null : A[sim.aufgabe]; }
    function zeichnen(){
      pr();
      var a = aktuell(); B.leer();
      fig.querySelector('.rw-zeile').hidden = !a;
      if (!a){ quader(6, 4, 3, '', '', '', '')(); return; }
      a.bild(stand.gut)();
      lab.textContent = a.name + ' ='; einh.textContent = a.einheit; feld.setAttribute('aria-label', 'Wert für ' + a.name + ' in ' + a.einheit);
    }
    function pruefen(){
      var a = aktuell(); if (!a || stand.gut) return;
      var e = zahl(feld.value), tol = (a.dez ? 0.5 * Math.pow(10, -a.dez) : 1e-6) + 1e-9, m = null, i;   // ganze Zahlen genau
      if (e.leer){ rueck.className = 'rw-rueck hinweis'; rueck.textContent = 'Gib eine Zahl ein.'; return; }
      if (e.komma){ rueck.className = 'rw-rueck hinweis'; rueck.textContent = 'Schreib Dezimalzahlen mit Punkt, nicht mit Komma.'; return; }
      if (isNaN(e.wert)){ rueck.className = 'rw-rueck hinweis'; rueck.textContent = 'Gib nur die Zahl ein, ohne Einheit und ohne Rechnung.'; return; }
      if (Math.abs(e.wert - a.soll) <= tol){ stand.gut = true; rueck.className = 'rw-rueck richtig'; rueck.textContent = '✓ Richtig.'; zeichnen(); return; }
      if (Math.abs(e.wert + a.soll) <= tol) m = 'Der Betrag stimmt. Aber ' + (a.name === 'r' ? 'ein Radius' : a.name === 'a' ? 'eine Kante' : 'eine Höhe') + ' ist eine Länge: Hier zählt nur die positive Lösung.';
      for (i = 0; !m && i < a.falsch.length; i++) if (Math.abs(e.wert - a.falsch[i][0]) <= 0.006 + tol) m = a.falsch[i][1];
      if (!m && a.dez && (Math.abs(e.wert - rund(a.soll, 1)) < 1e-9 || Math.abs(e.wert - rund(a.soll, 0)) < 1e-9)) m = 'Richtig gerechnet, aber zu grob gerundet: Gefragt sind zwei Dezimalen.';
      if (!m && a.dez && Math.abs(e.wert - a.soll) < 0.06) m = 'Knapp daneben: Rechne mit der π-Taste und ohne Zwischenrunden; gerundet wird erst am Schluss.';
      rueck.className = 'rw-rueck falsch'; rueck.innerHTML = m || a.tipp; setzen(rueck);
    }
    var sim = { zustand: function(){ return stand; }, zeichnen: zeichnen,
                aufraeumen: function(){ stand.gut = false; rueck.className = 'rw-rueck'; rueck.textContent = ''; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, A.map(function(a){ return { text: a.text, aufl: a.aufl, ok: function(s){ return s.gut; } }; }), sim);
    knopf.addEventListener('click', pruefen);
    feld.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') pruefen(); });
    setTimeout(zeichnen, 0);
  })();
