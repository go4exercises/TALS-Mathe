
  function regler(fig, namen){ var R = {}; namen.forEach(function(p){ R[p] = fig.querySelector('[data-p=' + p + ']'); }); return R; }
  function werte(fig, o){ for (var p in o){ var e = fig.querySelector('[data-v=' + p + ']'); if (e) e.textContent = o[p]; } }
  var PI = Math.PI;
  /* Die Live-Zeile wird beim Ziehen nie wieder niedriger: Sonst springen die Regler darunter am Handy bei jedem anderen
     Umbruch. Neu gemessen wird, wenn sich die Breite ändert und wenn die Schriften geladen sind. */
  function ruhig(formel){
    if (formel.__breite !== formel.clientWidth){ formel.__breite = formel.clientWidth; formel.__hoch = 0; formel.style.minHeight = ''; }
    if (formel.offsetHeight > formel.__hoch){ formel.__hoch = formel.offsetHeight; formel.style.minHeight = formel.__hoch + 'px'; }
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function(){
    document.querySelectorAll('.sim-formel').forEach(function(f){ f.__breite = null; ruhig(f); });
  });
  /* Live-Zeile: nb() hält ein Stück zusammen; zwischen zwei Stücken darf die Zeile umbrechen (am Handy fasst der
     Kasten rund 30 Zeichen). */
  function nb(x){ return '<span class="nb">' + x + '</span>'; }
  var RB = '<span class="tx-blau">r</span>', HG = '<span class="tx-gruen">h</span>', AO = '<span class="tx-orange">a</span>',
      D13 = '<sup>1</sup>⁄<sub>3</sub>', D23 = '<sup>2</sup>⁄<sub>3</sub>', D43 = '<sup>4</sup>⁄<sub>3</sub>';
  /* Vielfaches von π als gerundete Zahl: «≈ 65.97», bei 0 «= 0». */
  function pim(x){ return x === 0 ? '= 0' : '≈ ' + f2(PI * x); }
  /* Wurzel: «= 4», wenn sie aufgeht, sonst «≈ 4.58». */
  function wz(q){ var w = Math.sqrt(q); return gl(w, rund(w, 2)) ? '= ' + fz(w) : '≈ ' + f2(w); }
  /* Bild in Bildpunkten, y nach oben; jede Figur rechnet selbst von cm in Bildpunkte um. */
  function flach(svg, W, H){ var B = Bild(svg, W, H); B.k = 1; B.cu = W / 2; B.cv = H / 2; return B; }
  /* Rotationskörper in der Ansicht von schräg oben (Blickhöhe EL): Ein waagrechter Kreis mit Radius q in der Höhe z
     wird zur Ellipse mit der Mitte (0 | z · cos EL) und den Halbachsen q und q · sin EL; der Umriss einer Kugel
     bleibt ein Kreis. O(cx, by, k) rechnet (x, v) in cm in Bildpunkte um. */
  /* Massstab (Bildpunkte je cm) für Kugeln bis 6.5 cm: voll bei r = 6.5, kleinere Kugeln sind vergrössert gezeichnet,
     bleiben im Bild aber kleiner als grosse. Mit festem Massstab lägen die Beschriftungen bei r = 2 aufeinander. */
  function massstab(voll, r){ return voll * (0.55 * 6.5 / r + 0.45); }
  function Ort(cx, by, k){ return function(q){ return [cx + k * q[0], by + k * q[1]]; }; }
  function kreisE(z, q, se, ce, w0, w1){ return ell(0, z * ce, q, q * se, w0, w1, 48); }

  /* ---------- Kapitel 1: Halbkugel gegen Zylinder ohne Kegel (Cavalieri) ----------
     Anders als die Animation der Themenseite (Kugel im Zylinder, nur das Verhältnis 2 : 3): Hier wandert ein Schnitt
     durch Halbkugel und Vergleichskörper, und die zwei Schnittflächen liegen in wahrer Form nebeneinander.
     Nicht die Zahlen der Clips (r = 5 mit h = 3 und h = 4; r = 12; Kontrolle: r = 10, h = 6; d = 3). */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var W = 560, H = 442, B = flach(fig.querySelector('svg'), W, H), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['r', 'h']);
    var EL = 20, SE = Math.sin(rad(EL)), CE = Math.cos(rad(EL)), merk = { unten: false, oben: false };
    function zust(){
      var r = +R.r.value; R.h.max = r; if (+R.h.value > r) R.h.value = r;
      var h = +R.h.value;
      if (h === 0) merk.unten = true;
      if (h === r) merk.oben = true;
      return { r: r, h: h, q: r * r - h * h, a: Math.sqrt(r * r - h * h), unten: merk.unten, oben: merk.oben };
    }
    function zeichnen(){
      var s = zust(); pr();
      var r = s.r, h = s.h, a = s.a, by = 258, K = massstab(17, r), KD = massstab(11, r), L = Ort(150, by, K), Z = Ort(410, by, K), m = function(O, pts){ return pts.map(O); };
      B.leer();
      B.text([150, 420], 'Halbkugel', '', 'middle'); B.text([410, 420], 'Zylinder ohne Kegel', '', 'middle');
      // Halbkugel: Umriss (Halbkreis und vordere Hälfte der Grundellipse), hintere Hälfte gestrichelt
      B.flaeche(m(L, ell(0, 0, r, r, 0, 180).concat(kreisE(0, r, SE, CE, 180, 360))), 'kg-kugel');
      B.zug(m(L, kreisE(0, r, SE, CE, 0, 180)), 'rk-v');
      if (a > 0) B.flaeche(m(L, kreisE(h, a, SE, CE, 0, 360)), 'kg-schnitt');
      var M = L([0, 0]), F = L([0, h * CE]), P = L([a, h * CE]);
      if (h > 0){ B.linie(M, F, 'rk-h'); B.text([M[0], (M[1] + F[1]) / 2], 'h', 'rk-gruen rk-var', 'end', -7, 5); }
      if (a > 0){ B.linie(F, P, 'kg-a'); B.text([(F[0] + P[0]) / 2, F[1]], 'a', 'rk-orange rk-var', 'middle', 0, -7); }
      B.linie(M, P, 'rk-r'); B.text([(M[0] + P[0]) / 2, (M[1] + P[1]) / 2], 'r', 'rk-blau rk-var', 'start', 8, 14);
      B.punkt(M, 'rk-p');
      // Vergleichskörper: Zylinder mit Radius r und Höhe r, daraus ein Kegel mit der Spitze unten herausgenommen
      B.zug(m(Z, kreisE(0, r, SE, CE, 0, 180)), 'rk-v');
      B.flaeche(m(Z, kreisE(0, r, SE, CE, 180, 360).concat(kreisE(r, r, SE, CE, 0, 180))), 'kg-neutral');
      B.flaeche(m(Z, kreisE(r, r, SE, CE, 0, 360)), 'kg-loch');
      if (a > 0) B.ring([m(Z, kreisE(h, r, SE, CE, 0, 360)), m(Z, kreisE(h, h, SE, CE, 0, 360))], 'kg-schnitt');   // bei h = r ist die Fläche null, wie der Kreis links
      // der herausgenommene Kegel: Spitze unten in der Mitte, Umrisslinien bis zum oberen Rand (verdeckt, gestrichelt)
      var t = -Math.asin(SE / CE) * 180 / PI, T1 = Z([r * Math.cos(rad(t)), r * CE + r * SE * Math.sin(rad(t))]), T2 = [2 * 410 - T1[0], T1[1]], A0 = Z([0, 0]);
      B.linie(A0, T1, 'kg-kegel'); B.linie(A0, T2, 'kg-kegel'); B.punkt(A0, 'kg-spitze');
      var F2 = Z([0, h * CE]), P2 = Z([r, h * CE]), I2 = Z([-h, h * CE]);
      B.linie(F2, P2, 'rk-r'); B.text([(F2[0] + P2[0]) / 2, F2[1]], 'r', 'rk-blau rk-var', 'middle', 0, -7);
      if (h > 0){ B.linie(F2, I2, 'rk-h'); B.text([(F2[0] + I2[0]) / 2, F2[1]], 'h', 'rk-gruen rk-var', 'middle', 0, -7); }
      var q0 = Z([r + 14 / K, 0]), q1 = Z([r + 14 / K, h * CE]);
      if (h > 0){ B.linie(q0, q1, 'rk-h'); B.text([q0[0], (q0[1] + q1[1]) / 2], 'h', 'rk-gruen rk-var', 'start', 7, 5); }
      // die zwei Schnittflächen von oben gesehen, im selben Massstab
      B.text([280, 194], 'Die Schnittflächen von oben:', '', 'middle');
      if (a > 0) B.kreis([150, 110], a * KD, 'kg-schnitt');
      if (a > 0) B.ring([ell(410, 110, r * KD, r * KD), ell(410, 110, h * KD, h * KD)], 'kg-schnitt');
      B.text([150, 14], 'Kreis mit Radius a', 'rk-orange', 'middle'); B.text([410, 14], 'Ring: aussen r, innen h', 'rk-orange', 'middle');
      werte(fig, { r: r + ' cm', h: h + ' cm' });
      formel.innerHTML = nb(AO + ' = √(' + RB + '² − ' + HG + '²)') + ' ' + nb(lv(sim, 'a', '= √' + fz(s.q, 4) + ' cm')) + ' ' + nb(lv(sim, 'a', wz(s.q) + ' cm')) + '<br>' +
        nb('Kreis: π · ' + AO + '²') + ' ' + nb('= ' + lv(sim, 'A', 'π · ' + fz(s.q, 4) + ' cm²')) + ' ' + nb(lv(sim, 'A', pim(s.q) + ' cm²')) + '<br>' +
        nb('Ring: π · ' + RB + '² − π · ' + HG + '²') + ' ' + nb('= ' + lv(sim, 'A', 'π · ' + fz(s.q, 4) + ' cm²')) + ' ' + nb(lv(sim, 'A', pim(s.q) + ' cm²')) + '<br>' +
        nb('Kugel: V = ' + D43 + ' · π · ' + RB + '³') + ' ' + nb(lv(sim, 'VK', pim(4 / 3 * r * r * r) + ' cm³')) + '<br>' +
        nb('Zylinder um die ganze Kugel:') + ' ' + nb('2 · π · ' + RB + '³ ' + lv(sim, 'VZ', pim(2 * r * r * r) + ' cm³'));
      ruhig(formel);
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.unten = merk.oben = false; R.h.max = R.r.value; R.h.value = R.h.defaultValue; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Zieh die Schnitthöhe \\(h\\) ganz nach unten und ganz nach oben. Vergleiche dabei die zwei Schnittflächen.',
        aufl: 'In jeder Höhe sind Kreis und Ring gleich gross: \\(\\pi a^2 = \\pi (r^2 - h^2) = \\pi r^2 - \\pi h^2\\). Unten sind beide der volle Kreis, oben sind beide null.',
        ok: function(s){ return s.unten && s.oben; } },
      { text: 'Stell \\(r = 6.5\\ \\text{cm}\\) ein. In welcher Höhe hat der Schnittkreis der Halbkugel den Radius \\(a = 2.5\\ \\text{cm}\\)?',
        aufl: 'Im Hilfsdreieck ist \\(r\\) die Hypotenuse: \\(h = \\sqrt{6.5^2 - 2.5^2}\\ \\text{cm} = \\sqrt{36}\\ \\text{cm} = 6\\ \\text{cm}\\).',
        verb: { a: 1, A: 1 }, ok: function(s){ return s.r === 6.5 && s.h === 6; } },
      { text: 'Stell \\(r = 4\\ \\text{cm}\\) ein und schneide so, dass der Ring innen den Radius \\(1.5\\ \\text{cm}\\) hat. Wie gross ist die Ringfläche?',
        aufl: 'Der Kegel ist so hoch wie sein Radius, also ist der innere Radius des Rings gleich der Höhe: \\(h = 1.5\\ \\text{cm}\\). Ring: \\(\\pi \\cdot 4^2 - \\pi \\cdot 1.5^2 = 13.75\\pi\\ \\text{cm}^2 \\approx 43.20\\ \\text{cm}^2\\).',
        verb: { A: 1, a: 1 }, ok: function(s){ return s.r === 4 && s.h === 1.5; } },
      { text: 'Stell eine Höhe ein, in der die Schnittfläche genau drei Viertel der Grundfläche \\(\\pi r^2\\) misst.',
        aufl: 'Dann fehlt ein Viertel: \\(\\pi h^2 = \\tfrac{1}{4} \\pi r^2\\), also \\(h = \\tfrac{r}{2}\\).',
        ok: function(s){ return s.h > 0 && s.h === s.r / 2; } },
      { text: 'Eine Kugel hat den Durchmesser \\(13\\ \\text{cm}\\). Stell sie ein. Wie gross ist ihr Volumen?',
        aufl: 'Der Regler stellt den Radius: \\(r = 6.5\\ \\text{cm}\\). \\(V = \\tfrac{4}{3}\\pi \\cdot 6.5^3\\ \\text{cm}^3 \\approx 1150.35\\ \\text{cm}^3\\).',
        verb: { VK: 1, VZ: 1 }, ok: function(s){ return s.r === 6.5; } },
      { text: 'Der Zylinder um die ganze Kugel (Radius \\(r\\), Höhe \\(2r\\)) soll rund \\(1357.17\\ \\text{cm}^3\\) fassen. Stell die Kugel ein. Wie viel fasst sie?',
        aufl: 'Bei \\(r = 6\\ \\text{cm}\\): \\(2\\pi \\cdot 6^3 = 432\\pi \\approx 1357.17\\). Die Kugel füllt zwei Drittel des Zylinders: \\(\\tfrac{2}{3} \\cdot 432\\pi\\ \\text{cm}^3 = 288\\pi\\ \\text{cm}^3 \\approx 904.78\\ \\text{cm}^3\\).',
        verb: { VK: 1 }, ok: function(s){ return s.r === 6; } }
    ], sim);
    ['r', 'h'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    zeichnen();
  })();

  /* ---------- Kapitel 2: Kugel im engsten Zylinder (Oberfläche, rückwärts) ----------
     Anders als die Animation der Themenseite (Querschnitt, Verhältnis der Volumen): Hier steht die Oberfläche neben
     dem Mantel des Zylinders, und die Aufgaben geben O oder V vor — der Radius ist gesucht.
     Nicht die Zahlen der Clips (r = 10; V = 500; O = 300; Kontrolle: r = 2, O = 64π, V = 36π). */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var W = 440, H = 330, B = flach(fig.querySelector('svg'), W, H), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['r', 'zyl']);
    var EL = 18, SE = Math.sin(rad(EL)), CE = Math.cos(rad(EL)), K = 20, merk = { lo: null, hi: null };
    function zust(){
      var r = +R.r.value, zy = R.zyl.checked;
      if (zy){ if (merk.lo === null || r < merk.lo) merk.lo = r; if (merk.hi === null || r > merk.hi) merk.hi = r; }
      return { r: r, zyl: zy, lo: merk.lo, hi: merk.hi };
    }
    function zeichnen(){
      var s = zust(); pr();
      var r = s.r, O = Ort(205, 165, K), m = function(pts){ return pts.map(O); };
      B.leer();
      if (s.zyl){
        B.zug(m(kreisE(-r, r, SE, CE, 0, 180)), 'rk-v');
        B.flaeche(m(kreisE(-r, r, SE, CE, 180, 360).concat(kreisE(r, r, SE, CE, 0, 180))), 'kg-mantel');
      }
      B.kreis(O([0, 0]), r * K, 'kg-kugel');
      B.zug(m(kreisE(0, r, SE, CE, 180, 360)), 'rk-s'); B.zug(m(kreisE(0, r, SE, CE, 0, 180)), 'rk-v');
      var M = O([0, 0]), P = O([r, 0]);
      B.linie(M, P, 'rk-r'); B.punkt(M, 'rk-p'); B.text([(M[0] + P[0]) / 2, M[1]], 'r', 'rk-blau rk-var', 'middle', 0, -7);
      if (s.zyl){
        B.zug(m(kreisE(r, r, SE, CE, 0, 360)), 'kg-rand'); B.zug(m(kreisE(-r, r, SE, CE, 180, 360)), 'kg-rand');
        var u = O([r + 0.7, -r * CE]), o = O([r + 0.7, r * CE]);
        B.linie(u, o, 'rk-h'); B.text([u[0], (u[1] + o[1]) / 2], 'h = 2r', 'rk-gruen', 'start', 7, 5);
      }
      werte(fig, { r: r + ' cm' });
      formel.innerHTML = nb('Kugel: O = 4 · π · ' + RB + '²') + ' ' + nb(lv(sim, 'O', pim(4 * r * r) + ' cm²')) + '<br>' +
        nb('V = ' + D43 + ' · π · ' + RB + '³') + ' ' + nb(lv(sim, 'V', pim(4 / 3 * r * r * r) + ' cm³')) + '<br>' +
        (s.zyl ? nb('Zylinder: Mantel = 2 · π · ' + RB + ' · ' + '<span class="tx-gruen">2r</span>') + ' ' + nb(lv(sim, 'M', pim(4 * r * r) + ' cm²')) + '<br>' +
                 nb('V = π · ' + RB + '² · ' + '<span class="tx-gruen">2r</span>') + ' ' + nb(lv(sim, 'V', pim(2 * r * r * r) + ' cm³'))
               : nb('Zylinder: ausgeblendet'));
      ruhig(formel);
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.lo = merk.hi = null; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Blende den Zylinder ein und zieh \\(r\\) von \\(1\\ \\text{cm}\\) bis \\(6\\ \\text{cm}\\). Vergleiche die Oberfläche der Kugel mit dem Mantel des Zylinders.',
        aufl: 'Sie sind bei jedem Radius gleich gross: \\(2\\pi r \\cdot 2r = 4\\pi r^2\\).',
        ok: function(s){ return s.zyl && s.lo === 1 && s.hi === 6; } },
      { text: 'Eine Kugel hat die Oberfläche \\(O = 121\\pi\\ \\text{cm}^2 \\approx 380.13\\ \\text{cm}^2\\). Stell sie ein.',
        aufl: '\\(r^2 = \\dfrac{O}{4\\pi} = \\dfrac{121\\pi}{4\\pi} = 30.25\\), also \\(r = \\sqrt{30.25}\\ \\text{cm} = 5.5\\ \\text{cm}\\).',
        verb: { O: 1, M: 1, V: 1 }, ok: function(s){ return s.r === 5.5; } },
      { text: 'Eine Kugel fasst rund \\(65.45\\ \\text{cm}^3\\). Stell sie ein.',
        aufl: '\\(r^3 = \\dfrac{3V}{4\\pi} = \\dfrac{3 \\cdot 65.45}{4\\pi} \\approx 15.63\\), also \\(r \\approx \\sqrt[3]{15.63}\\ \\text{cm} \\approx 2.50\\ \\text{cm}\\).',
        verb: { O: 1, M: 1, V: 1 }, ok: function(s){ return s.r === 2.5; } },
      { text: 'Blende den Zylinder ein. Sein Mantel soll \\(9\\pi\\ \\text{cm}^2 \\approx 28.27\\ \\text{cm}^2\\) messen. Welche Kugel passt genau hinein?',
        aufl: 'Der Mantel ist so gross wie die Kugeloberfläche: \\(4\\pi r^2 = 9\\pi\\), also \\(r^2 = 2.25\\) und \\(r = 1.5\\ \\text{cm}\\).',
        verb: { O: 1, M: 1, V: 1 }, ok: function(s){ return s.zyl && s.r === 1.5; } },
      { text: 'Ein Grosskreis einer Kugel hat die Fläche \\(25\\pi\\ \\text{cm}^2 \\approx 78.54\\ \\text{cm}^2\\). Stell die Kugel ein. Wie gross ist ihre Oberfläche?',
        aufl: '\\(\\pi r^2 = 25\\pi\\), also \\(r = 5\\ \\text{cm}\\). Die Oberfläche ist so gross wie vier Grosskreise: \\(100\\pi\\ \\text{cm}^2 \\approx 314.16\\ \\text{cm}^2\\).',
        verb: { O: 1, M: 1, V: 1 }, ok: function(s){ return s.r === 5; } },
      { text: 'Die gewölbte Fläche einer Halbkugel misst rund \\(76.97\\ \\text{cm}^2\\). Stell die ganze Kugel dazu ein.',
        aufl: 'Die ganze Kugel hat das Doppelte: \\(4\\pi r^2 \\approx 153.94\\ \\text{cm}^2\\), also \\(r = \\sqrt{\\dfrac{153.94}{4\\pi}}\\ \\text{cm} \\approx 3.50\\ \\text{cm}\\).',
        verb: { O: 1, M: 1, V: 1 }, ok: function(s){ return s.r === 3.5; } }
    ], sim);
    R.r.addEventListener('input', zeichnen); R.zyl.addEventListener('change', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Kugelteile im Querschnitt, mit Hilfsdreieck ----------
     Anders als die Animation der Themenseite (r = 5 fest, drei Anteilsbalken): Hier lässt sich auch der Radius
     stellen, das Hilfsdreieck für den Schnittkreisradius ist eingezeichnet, und je ein Kugelteil ist hervorgehoben.
     Nicht die Zahlen der Clips (r = 13, h = 8; Kontrolle: r = 17, h = 2) und nicht das Beispiel der Themenseite
     (r = 5, h = 2). */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var W = 440, H = 330, B = flach(fig.querySelector('svg'), W, H), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['r', 'h', 'teil', 'dreieck']);
    var merk = { unten: false, oben: false };
    function zust(){
      var r = +R.r.value; R.h.max = 2 * r; if (+R.h.value > 2 * r) R.h.value = 2 * r;
      var h = +R.h.value;
      if (h === 0) merk.unten = true;
      if (h === 2 * r) merk.oben = true;
      return { r: r, h: h, q: h * (2 * r - h), a: Math.sqrt(h * (2 * r - h)), teil: R.teil.value, dreieck: R.dreieck.checked, unten: merk.unten, oben: merk.oben };
    }
    function zeichnen(){
      var s = zust(); pr();
      var r = s.r, h = s.h, a = s.a, K = massstab(20, r), O = Ort(230, 165, K), m = function(pts){ return pts.map(O); };
      var zs = r - h, phi = Math.acos(Math.max(-1, Math.min(1, zs / r))) * 180 / PI;   // halber Öffnungswinkel am Mittelpunkt
      B.leer();
      B.kreis(O([0, 0]), r * K, 'kg-umriss');
      var bogen = ell(0, 0, r, r, 90 - phi, 90 + phi, 60);
      if (h > 0){
        if (s.teil === 'sektor') B.flaeche(m((h < 2 * r ? [[0, 0]] : []).concat(bogen)), 'kg-sektor');
        if (s.teil !== 'kappe') B.flaeche(m(bogen), 'kg-segment');
        B.zug(m(bogen), s.teil === 'kappe' ? 'kg-kappe' : 'kg-kappe kg-duenn');
      }
      if (h > 0 && h < 2 * r){
        B.zug(m(ell(0, zs, a, a * 0.16, 180, 360)), 'kg-a kg-duenn'); B.zug(m(ell(0, zs, a, a * 0.16, 0, 180)), 'rk-v');
        B.linie(O([-a, zs]), O([a, zs]), 'kg-a kg-duenn');
      }
      var M = O([0, 0]), F = O([0, zs]), P = O([a, zs]), N = O([0, r]);
      if (s.dreieck && h > 0 && h < 2 * r){
        B.linie(M, P, 'rk-r'); B.text([(M[0] + P[0]) / 2, (M[1] + P[1]) / 2], 'r', 'rk-blau rk-var', 'start', 8, zs >= 0 ? 14 : -6);
        B.linie(F, P, 'kg-a'); B.text([(F[0] + P[0]) / 2, F[1]], 'a', 'rk-orange rk-var', 'middle', 0, zs >= 0 ? -7 : 18);
        if (h !== r){
          B.linie(M, F, 'rk-k'); B.text([M[0], (M[1] + F[1]) / 2], h < r ? 'r − h' : 'h − r', '', 'end', -8, 5);
          var d = 9 * (zs > 0 ? -1 : 1); B.zug([[F[0], F[1] + d], [F[0] + 9, F[1] + d], [F[0] + 9, F[1]]], 'rk-rw');
        }
      }
      B.punkt(M, 'rk-p'); B.text(M, 'M', '', 'end', -7, h > r ? -8 : 16);
      var x0 = 230 - r * K - 16;
      if (h > 0){ B.linie([x0, N[1]], [x0, F[1]], 'rk-h'); B.linie([x0 - 5, N[1]], [x0 + 5, N[1]], 'rk-h'); B.linie([x0 - 5, F[1]], [x0 + 5, F[1]], 'rk-h');
        B.text([x0, (N[1] + F[1]) / 2], 'h', 'rk-gruen rk-var', 'end', -8, 5); }
      B.text([230, N[1]], 'Pol', '', 'middle', 0, -8);
      werte(fig, { r: r + ' cm', h: h + ' cm' });
      formel.innerHTML = nb(AO + ' = √(' + RB + '² − (' + RB + ' − ' + HG + ')²)') + ' ' + nb(lv(sim, 'a', '= √' + fz(s.q, 4) + ' cm')) + ' ' + nb(lv(sim, 'a', wz(s.q) + ' cm')) + '<br>' +
        nb('Kappe: A = 2 · π · ' + RB + ' · ' + HG) + ' ' + nb(lv(sim, 'A', pim(2 * r * h) + ' cm²')) + '<br>' +
        nb('Segment: V = ' + D13 + ' · π · ' + HG + '² · (3' + RB + ' − ' + HG + ')') + ' ' + nb(lv(sim, 'Vseg', pim(h * h * (3 * r - h) / 3) + ' cm³')) + '<br>' +
        nb('Sektor: V = ' + D23 + ' · π · ' + RB + '² · ' + HG) + ' ' + nb(lv(sim, 'Vsek', pim(2 * r * r * h / 3) + ' cm³'));
      ruhig(formel);
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.unten = merk.oben = false; R.h.max = 2 * R.r.value; R.h.value = R.h.defaultValue; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Zieh die Kappenhöhe \\(h\\) vom Pol (\\(h = 0\\)) bis zum Gegenpol (\\(h = 2r\\)). Wo ist der Schnittkreis am grössten?',
        aufl: 'In der Mitte, bei \\(h = r\\): Dort ist \\(a = r\\), der Schnittkreis ist ein Grosskreis. Am Pol und am Gegenpol ist \\(a = 0\\).',
        ok: function(s){ return s.unten && s.oben; } },
      { text: 'Stell \\(r = 6.5\\ \\text{cm}\\) ein. Der Schnittkreis soll den Radius \\(a = 6\\ \\text{cm}\\) haben, und die Kappe soll kleiner sein als die halbe Kugel.',
        aufl: 'Im Hilfsdreieck: \\(r - h = \\sqrt{6.5^2 - 6^2}\\ \\text{cm} = 2.5\\ \\text{cm}\\), also \\(h = 4\\ \\text{cm}\\). (Bei \\(h = 9\\ \\text{cm}\\) ist \\(a\\) auch \\(6\\ \\text{cm}\\), aber die Kappe grösser als die halbe Kugel.)',
        verb: { a: 1 }, ok: function(s){ return s.r === 6.5 && s.h === 4; } },
      { text: 'Stell \\(r = 4\\ \\text{cm}\\) ein. Die Kugelkappe soll die Fläche \\(A = 24\\pi\\ \\text{cm}^2 \\approx 75.40\\ \\text{cm}^2\\) haben.',
        aufl: '\\(h = \\dfrac{A}{2\\pi r} = \\dfrac{24\\pi}{8\\pi}\\ \\text{cm} = 3\\ \\text{cm}\\).',
        verb: { A: 1 }, ok: function(s){ return s.r === 4 && s.h === 3; } },
      { text: 'Stell ein Kugelsegment ein, das genau die halbe Kugel ist, und wähle dann «Sektor». Was fällt auf?',
        aufl: 'Bei \\(h = r\\) geht der Schnitt durch den Mittelpunkt. Der Kegel des Sektors hat die Höhe null: Segment und Sektor sind beide die Halbkugel.',
        ok: function(s){ return s.h === s.r && s.teil === 'sektor'; } },
      { text: 'Stell \\(r = 2.5\\ \\text{cm}\\) und \\(h = 1\\ \\text{cm}\\) ein. Rechne zuerst selbst: Wie gross ist das Volumen des Kugelsegments?',
        aufl: '\\(V = \\tfrac{1}{3}\\pi \\cdot 1^2 \\cdot (3 \\cdot 2.5 - 1)\\ \\text{cm}^3 = \\tfrac{6.5}{3}\\pi\\ \\text{cm}^3 \\approx 6.81\\ \\text{cm}^3\\).',
        verb: { Vseg: 1 }, ok: function(s){ return s.r === 2.5 && s.h === 1; } },
      { text: 'Stell \\(r = 6\\ \\text{cm}\\) ein. Der Kugelsektor soll genau ein Viertel der ganzen Kugel sein.',
        aufl: 'Der Sektor wächst gleichmässig mit \\(h\\): Sein Anteil an der Kugel ist \\(\\tfrac{h}{2r}\\). Ein Viertel heisst \\(h = \\tfrac{2r}{4} = 3\\ \\text{cm}\\); dann ist \\(V = 72\\pi\\ \\text{cm}^3\\) von \\(288\\pi\\ \\text{cm}^3\\).',
        verb: { Vsek: 1 }, ok: function(s){ return s.r === 6 && s.h === 3; } }
    ], sim);
    ['r', 'h'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    R.teil.addEventListener('change', zeichnen); R.dreieck.addEventListener('change', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 4: zusammengesetzte Körper zerlegen ----------
     Die Themenseite hat dazu keine Animation. Drei Körper aus Zylinder, Kegel und Halbkugeln; «zerlegen» zieht die
     Teile auseinander und zeigt rot die Flächen, die im zusammengesetzten Körper innen liegen.
     Nicht die Zahlen der Clips (Silo r = 5, h = 12; Würfel mit Mulde; Kontrolle: Kegel 3/5, Hohlkugel 5/4). Kein Ziel
     mit r = 2 (Mantel und Volumen des Zylinders wären dieselbe Zahl) oder r = 3 (Halbkugel: Volumen = Fläche). */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var W = 440, H = 360, B = flach(fig.querySelector('svg'), W, H), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['r', 'h', 't', 'form']);
    var EL = 15, SE = Math.sin(rad(EL)), CE = Math.cos(rad(EL)), merk = { auf: false, zu: false };
    function zust(){
      var r = +R.r.value, h = +R.h.value, t = +R.t.value / 100;
      if (t === 1) merk.auf = true;
      if (merk.auf && t === 0) merk.zu = true;
      return { r: r, h: h, t: t, form: R.form.value, auf: merk.auf, zu: merk.zu };
    }
    function zeichnen(){
      var s = zust(); pr();
      var r = s.r, h = s.h, G = 0.8 + 0.4 * r, g = s.t * G, kap = s.form === 'kapsel';
      // Massstab: der ganz zerlegte Körper passt ins Bild
      var hoch = (h + r + G + (kap ? r + G : 0)) * CE + 2 * r * SE, k = Math.min(24, (H - 40) / hoch, (W - 150) / (2 * r));
      var unten = kap ? -G * CE - r * SE - (r - r * CE) : -r * SE, O = Ort(205, 20 - unten * k, k), m = function(pts){ return pts.map(O); };
      var z0 = kap ? r : 0, zt = z0 + h;   // der Zylinder oder Kegel reicht von z0 bis zt
      B.leer();
      function scheibe(z, innen){ B.flaeche(m(kreisE(z, r, SE, CE, 0, 360)), innen ? 'kg-innen' : 'kg-loch'); }
      if (kap){   // untere Halbkugel: die ebene Fläche zeigt nach oben
        B.flaeche(m(ell(0, (z0 - g) * CE, r, r, 180, 360).concat(kreisE(z0 - g, r, SE, CE, 0, 180))), 'kg-kugel');
        if (g > 0) scheibe(z0 - g, true); else B.zug(m(kreisE(z0, r, SE, CE, 180, 360)), 'kg-rand');
      }
      if (s.form === 'tuete'){
        var c = h * CE, b = r * SE, w = -Math.asin(b / c) * 180 / PI;
        B.flaeche(m([[0, 0]].concat(kreisE(h, r, SE, CE, w, 180 - w))), 'kg-neutral');
      } else {
        if (!kap || g > 0) B.zug(m(kreisE(z0, r, SE, CE, 0, 180)), 'rk-v');
        B.flaeche(m(kreisE(z0, r, SE, CE, 180, 360).concat(kreisE(zt, r, SE, CE, 0, 180))), 'kg-neutral');
      }
      if (g > 0) scheibe(zt, true);
      // obere Halbkugel: die ebene Fläche zeigt nach unten, sichtbar ist nur ihr vorderer Rand
      B.flaeche(m(ell(0, (zt + g) * CE, r, r, 0, 180).concat(kreisE(zt + g, r, SE, CE, 180, 360))), 'kg-kugel');
      if (g > 0) B.zug(m(kreisE(zt + g, r, SE, CE, 180, 360)), 'kg-innenrand');
      var u = O([r + 0.5, z0 * CE]), o = O([r + 0.5, zt * CE]);
      B.linie(u, o, 'rk-h'); B.text([u[0], (u[1] + o[1]) / 2], 'h', 'rk-gruen rk-var', 'start', 7, 5);
      var Mo = O([0, (zt + g) * CE]), Po = O([r, (zt + g) * CE]);
      B.linie(Mo, Po, 'rk-r kg-strich'); B.text([(Mo[0] + Po[0]) / 2, Mo[1]], 'r', 'rk-blau rk-var', 'middle', 0, -6);
      if (g > 0) B.text([W - 8, 14], 'rot: liegt im ganzen Körper innen', 'rk-rot', 'end');
      werte(fig, { r: r + ' cm', h: h + ' cm', t: Math.round(s.t * 100) + ' %' });
      var r2 = r * r, r3 = r2 * r, zeile;
      if (s.form === 'silo') zeile = nb('V = π · ' + RB + '² · ' + HG + ' + ' + D23 + ' · π · ' + RB + '³') + ' ' + nb(lv(sim, 'V', pim(r2 * h + 2 / 3 * r3) + ' cm³')) + '<br>' +
        nb('ohne Boden: 2π' + RB + HG + ' + 2π' + RB + '²') + ' ' + nb(lv(sim, 'O', pim(2 * r * h + 2 * r2) + ' cm²')) + '<br>' +
        nb('mit Boden: 2π' + RB + HG + ' + 3π' + RB + '²') + ' ' + nb(lv(sim, 'O', pim(2 * r * h + 3 * r2) + ' cm²'));
      else if (kap) zeile = nb('V = π · ' + RB + '² · ' + HG + ' + ' + D43 + ' · π · ' + RB + '³') + ' ' + nb(lv(sim, 'V', pim(r2 * h + 4 / 3 * r3) + ' cm³')) + '<br>' +
        nb('O = 2π' + RB + HG + ' + 4π' + RB + '²') + ' ' + nb(lv(sim, 'O', pim(2 * r * h + 4 * r2) + ' cm²')) + '<br>' +
        nb('ganze Länge = ' + HG + ' + 2' + RB + ' ' + lv(sim, 'L', '= ' + fz(h + 2 * r) + ' cm'));
      else zeile = nb('V = ' + D13 + ' · π · ' + RB + '² · ' + HG) + ' ' + nb('+ ' + D23 + ' · π · ' + RB + '³') + ' ' + nb(lv(sim, 'V', pim(r2 * h / 3 + 2 / 3 * r3) + ' cm³')) + '<br>' +
        nb('Kegel ' + lv(sim, 'V', pim(r2 * h / 3) + ' cm³')) + ' &nbsp; ' + nb('Halbkugel ' + lv(sim, 'V', pim(2 / 3 * r3) + ' cm³')) + '<br>' +
        nb('O = Kegelmantel + Halbkugelfläche');
      formel.innerHTML = zeile;
      ruhig(formel);
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.auf = merk.zu = false; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Zieh «zerlegen» ganz auf und wieder ganz zu. Welche Flächen der Teile liegen im ganzen Körper innen?',
        aufl: 'Die zwei Kreise, mit denen sich die Teile berühren: der Deckkreis des Zylinders und der ebene Kreis der Halbkugel. Sie liegen innen und gehören nicht zur Oberfläche.',
        ok: function(s){ return s.auf && s.zu; } },
      { text: 'Silo: Ein Modell mit \\(r = 2.5\\ \\text{cm}\\) soll rund \\(150.53\\ \\text{cm}^3\\) fassen. Wie hoch ist der Zylinder?',
        aufl: 'Halbkugel: \\(\\tfrac{2}{3}\\pi \\cdot 2.5^3 \\approx 32.72\\ \\text{cm}^3\\). Für den Zylinder bleiben rund \\(117.81\\ \\text{cm}^3\\), also \\(h \\approx \\dfrac{117.81}{\\pi \\cdot 2.5^2}\\ \\text{cm} \\approx 6.00\\ \\text{cm}\\).',
        verb: { V: 1 }, ok: function(s){ return s.form === 'silo' && s.r === 2.5 && s.h === 6; } },
      { text: 'Kapsel: Wähle die Kapsel. Sie hat den Radius \\(1.5\\ \\text{cm}\\) und ist im Ganzen \\(10\\ \\text{cm}\\) lang. Stell sie ein.',
        aufl: 'Die zwei Halbkugeln brauchen zusammen \\(2r = 3\\ \\text{cm}\\) der Länge, der Zylinder ist \\(h = 7\\ \\text{cm}\\) lang. \\(V = 15.75\\pi + 4.5\\pi = 20.25\\pi \\approx 63.62\\ \\text{cm}^3\\); \\(O = 21\\pi + 9\\pi = 30\\pi \\approx 94.25\\ \\text{cm}^2\\).',
        verb: { V: 1, O: 1, L: 1 }, ok: function(s){ return s.form === 'kapsel' && s.r === 1.5 && s.h === 7; } },
      { text: 'Eistüte: Wähle die Eistüte mit \\(r = 4\\ \\text{cm}\\). Stell die Höhe so ein, dass Kegel und Halbkugel gleich viel fassen.',
        aufl: '\\(\\tfrac{1}{3}\\pi r^2 h = \\tfrac{2}{3}\\pi r^3\\) gilt für \\(h = 2r\\): Der Kegel muss doppelt so hoch sein wie der Radius, hier \\(h = 8\\ \\text{cm}\\). Beide fassen dann \\(\\tfrac{128}{3}\\pi\\ \\text{cm}^3 \\approx 134.04\\ \\text{cm}^3\\).',
        ok: function(s){ return s.form === 'tuete' && s.r === 4 && s.h === 8; } },
      { text: 'Silo: Bei \\(r = 3.5\\ \\text{cm}\\) soll die Aussenfläche ohne Boden rund \\(186.92\\ \\text{cm}^2\\) messen. Stell die Höhe ein.',
        aufl: 'Halbkugelfläche: \\(2\\pi \\cdot 3.5^2\\ \\text{cm}^2 = 24.5\\pi\\ \\text{cm}^2 \\approx 76.97\\ \\text{cm}^2\\). Für den Mantel bleiben rund \\(186.92 - 76.97 = 109.95\\ \\text{cm}^2\\). Aus \\(2\\pi \\cdot 3.5 \\cdot h \\approx 109.95\\) folgt \\(h \\approx 5.00\\ \\text{cm}\\).',
        verb: { O: 1 }, ok: function(s){ return s.form === 'silo' && s.r === 3.5 && s.h === 5; } }
    ], sim);
    ['r', 'h', 't'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    R.form.addEventListener('change', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 5: ähnliche Kugeln und Dichte ----------
     Die Themenseite zeigt die Ähnlichkeit nur nebenbei (Animation «Kugel im Zylinder»). Hier stehen zwei Kugeln
     nebeneinander: die Ausgangskugel und eine mit dem Faktor k gestreckte, dazu die Masse für drei Dichten der
     Themenseite (Stahl 7.85 g/cm³, Beton 2.4 t/m³ = 2.4 g/cm³, Wasser 1 kg/L = 1 g/cm³).
     Nicht die Zahlen der Clips (k = 2; Kugeln 10 → 1; Stahlkugel r = 2; Betonkugel d = 1 m; Kontrolle: k = 5, 1000, k = 3). */
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var W = 440, H = 330, B = flach(fig.querySelector('svg'), W, H), formel = fig.querySelector('.sim-formel'), R = regler(fig, ['r', 'k', 'stoff']);
    var RHO = { stahl: 7.85, beton: 2.4, wasser: 1 }, NAME = { stahl: 'Stahl', beton: 'Beton', wasser: 'Wasser' }, merk = { lo: null, hi: null };
    function zust(){
      var r = +R.r.value, k = +R.k.value;
      if (merk.lo === null || k < merk.lo) merk.lo = k;
      if (merk.hi === null || k > merk.hi) merk.hi = k;
      return { r: r, k: k, stoff: R.stoff.value, rho: RHO[R.stoff.value], lo: merk.lo, hi: merk.hi };
    }
    function gramm(m){ return m >= 1000 ? f2(m) + ' g ≈ ' + f2(m / 1000) + ' kg' : f2(m) + ' g'; }
    function zeichnen(){
      var s = zust(); pr();
      var r = s.r, r2 = s.k * r, y0 = 44;
      // Massstab: beide Kugeln füllen das Bild, so gut es geht; verglichen wird ihr Verhältnis
      var K = Math.min(64, (H - y0 - 16) / (2 * Math.max(r, r2)), (W - 90) / (2 * r + 2 * r2)), x1 = 30 + r * K, x2 = W - 30 - r2 * K;
      B.leer();
      B.linie([10, y0], [W - 10, y0], 'rk-s');
      [[x1, r, 'r'], [x2, r2, 'k · r']].forEach(function(q){
        var O = Ort(q[0], y0 + q[1] * K, K), M = O([0, 0]), P = O([q[1], 0]);
        B.kreis(M, q[1] * K, 'kg-kugel');
        B.zug(ell(0, 0, q[1], q[1] * 0.3, 180, 360).map(O), 'rk-s'); B.zug(ell(0, 0, q[1], q[1] * 0.3, 0, 180).map(O), 'rk-v');
        B.linie(M, P, 'rk-r'); B.punkt(M, 'rk-p'); B.text([q[0], y0], q[2], 'rk-blau rk-var', 'middle', 0, 17);
      });
      werte(fig, { r: r + ' cm', k: fz(s.k) });
      var V1 = 4 / 3 * PI * r * r * r, V2 = 4 / 3 * PI * r2 * r2 * r2;
      formel.innerHTML = nb('Ausgangskugel: ' + RB + ' = ' + r + ' cm') + '<br>' +
        nb('O ' + pim(4 * r * r) + ' cm²') + ' &nbsp; ' + nb('V ' + pim(4 / 3 * r * r * r) + ' cm³') + ' &nbsp; ' + nb('m = ρ · V ' + lv(sim, 'm1', '≈ ' + gramm(s.rho * V1))) + '<br>' +
        nb('zweite Kugel: k · ' + RB + ' = ' + fz(r2, 3) + ' cm') + '<br>' +
        nb('O ' + lv(sim, 'gr', pim(4 * r2 * r2) + ' cm²')) + ' &nbsp; ' + nb('V ' + lv(sim, 'gr', pim(4 / 3 * r2 * r2 * r2) + ' cm³')) + ' &nbsp; ' + nb('m ' + lv(sim, 'gr', '≈ ' + gramm(s.rho * V2))) + '<br>' +
        nb('Oberflächen: k² = ' + lv(sim, 'f', fz(s.k * s.k, 4))) + ' &nbsp; ' + nb('Volumen, Massen: k³ = ' + lv(sim, 'f', fz(s.k * s.k * s.k, 6))) + '<br>' +
        nb(NAME[s.stoff] + ': ρ = ' + s.rho + ' g/cm³');
      ruhig(formel);
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.lo = merk.hi = null; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Zieh den Streckfaktor \\(k\\) von \\(0.5\\) bis \\(3\\). Wie ändern sich Oberfläche und Volumen der zweiten Kugel, verglichen mit der Ausgangskugel?',
        aufl: 'Die Oberfläche ändert sich mit dem Faktor \\(k^2\\), das Volumen mit \\(k^3\\). Bei \\(k = 3\\): neunfache Oberfläche, \\(27\\)-faches Volumen.',
        verb: { f: 1 }, ok: function(s){ return s.lo === 0.5 && s.hi === 3; } },
      { text: 'Die zweite Kugel soll \\(6.25\\)-mal so viel Oberfläche haben wie die Ausgangskugel. Stell \\(k\\) ein.',
        aufl: '\\(k^2 = 6.25\\), also \\(k = \\sqrt{6.25} = 2.5\\). Ihr Volumen ist dann \\(2.5^3 = 15.625\\)-mal so gross.',
        verb: { f: 1, gr: 1 }, ok: function(s){ return s.k === 2.5; } },
      { text: 'Die zweite Kugel soll nur einen Achtel des Volumens der Ausgangskugel haben. Stell \\(k\\) ein.',
        aufl: '\\(k^3 = \\tfrac{1}{8}\\), also \\(k = \\tfrac{1}{2}\\): halber Radius. Die Oberfläche ist dann ein Viertel.',
        verb: { f: 1, gr: 1 }, ok: function(s){ return s.k === 0.5; } },
      { text: 'Die Ausgangskugel ist aus Stahl und hat \\(r = 1.5\\ \\text{cm}\\). Wie schwer ist sie? Die zweite Kugel soll \\(3.375\\)-mal so schwer sein. Stell beides ein.',
        aufl: '\\(m = \\rho \\cdot V = 7.85 \\cdot \\tfrac{4}{3}\\pi \\cdot 1.5^3\\ \\text{g} \\approx 110.98\\ \\text{g}\\). Die Masse wächst wie das Volumen mit \\(k^3 = 3.375\\), also \\(k = 1.5\\): rund \\(374.55\\ \\text{g}\\).',
        verb: { m1: 1, f: 1, gr: 1 }, ok: function(s){ return s.stoff === 'stahl' && s.r === 1.5 && s.k === 1.5; } },
      { text: 'Wähle Beton und \\(r = 2.5\\ \\text{cm}\\). Die zweite Kugel soll rund \\(1.26\\ \\text{kg}\\) wiegen. Stell \\(k\\) ein.',
        aufl: 'Die Ausgangskugel wiegt \\(2.4 \\cdot \\tfrac{4}{3}\\pi \\cdot 2.5^3\\ \\text{g} \\approx 157.08\\ \\text{g}\\). Gesucht: \\(1.26\\ \\text{kg} = 1260\\ \\text{g}\\). \\(1260 : 157.08 \\approx 8.02\\), also \\(k^3 = 8\\) und \\(k = 2\\).',
        verb: { f: 1, gr: 1 }, ok: function(s){ return s.stoff === 'beton' && s.r === 2.5 && s.k === 2; } }
    ], sim);
    ['r', 'k'].forEach(function(p){ R[p].addEventListener('input', zeichnen); });
    R.stoff.addEventListener('change', zeichnen);
    zeichnen();
  })();
