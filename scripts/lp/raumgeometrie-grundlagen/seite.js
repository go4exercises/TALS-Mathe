<script>
/* Leitprogramm Raumgeometrie-Grundlagen — Geometrie-Arbeitsbereiche mit Aufgabenleiste, Übungen mit Rückmeldung, Figuren
   zu den Aufgaben. Gerüst (Flaeche, Leiste, arbeitsbereich, Übungsrahmen) wie im Leitprogramm Geometrie-Grundlagen
   (scripts/lp/geometrie-grundlagen/seite.js), Inhalte neu; dazu Raumbilder (Parallelprojektion, verdeckte Kanten).
   Notation wie auf der Themenseite 4.1: Quader ABCDEFGH (Boden ABCD, E über A), Gerade g = AB, Ebene ABCD; Winkel in
   Grad; Winkel Gerade–Ebene zur senkrechten Projektion, Winkel Ebene–Ebene zwischen den Senkrechten zur Schnittgeraden.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Körper · orange = Hilfsdreieck, Kandidaten und der Winkel, um
   den es geht · grün = Gesuchtes, Ergebnis · rot = Fehler · dunkel = die Gerade, um die es geht. Dezimalpunkt; gerundet
   mit «≈». */
(function(){
  'use strict';
  var NS = 'http://www.w3.org/2000/svg', PI = Math.PI;
  function z(n, st){ var f = Math.pow(10, st == null ? 2 : st), r = Math.round(n * f) / f; if (Object.is(r, -0)) r = 0; return (r < 0 ? '−' : '') + String(Math.abs(r)); }
  /* gerundete Werte mit «≈» und fester Stellenzahl, exakte mit «=» */
  function zz(v, st){ st = st == null ? 2 : st; var f = Math.pow(10, st), r = Math.round(v * f) / f;
    if (Math.abs(v - r) <= 1e-9) return '= ' + z(v, st);
    return '\\approx ' + (r < 0 ? '−' : '') + Math.abs(r).toFixed(st); }
  function el(eltern, name, attr, text){
    var e = document.createElementNS(NS, name);
    for (var k in attr) e.setAttribute(k, attr[k]);
    if (text != null) e.textContent = text;
    eltern.appendChild(e); return e;
  }
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  function gl(a, b){ return Math.abs(a - b) < 1e-9; }
  function zahl(s){
    var komma = /\d,\d/.test(s);
    s = String(s).trim().replace(/−/g, '-').replace(/(\d),(\d)/g, '$1.$2').replace(/\s+/g, '').replace(/^≈/, '').replace(/°$/, '');
    if (!s) return { wert: NaN, leer: true };
    var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(\d+(?:\.\d+)?)$/);
    if (m){ var qu = parseFloat(m[1]) / parseFloat(m[2]); return { wert: isFinite(qu) ? qu : NaN, komma: komma }; }   // 1/0 und 0/0 sind keine Zahlen
    return { wert: /^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN, komma: komma };
  }
  /* Vergleich gerundeter Ergebnisse: richtig auf zwei Dezimalen (Toleranz 0.006); «nah» heisst: richtig gerechnet,
     aber zu grob gerundet. */
  function stimmt(e, soll, tol){ return Math.abs(e - soll) <= (tol || 0.006) + 1e-9; }
  function nah(e, soll, tol){   // bei kleinen Sollwerten (q = 0.25) zählt 0.2 nicht als «fast»
    var t = Math.abs(soll) < 1.2 ? Math.abs(soll) * 0.05 : Math.max(0.06, Math.abs(soll) * 0.005);
    return !stimmt(e, soll, tol) && Math.abs(e - soll) <= t; }
  /* Formel und folgendes Satzzeichen zusammenhalten (wie in seite.py), damit keine Zeile mit «,» oder «;» beginnt */
  function nb(t){ return String(t || '').replace(/(\\\((?:(?!\\\)).)*\\\))([.,;:?!»)]+)(?=\s|<|$)/g, '<span class="nb">$1$2</span>'); }
  function abstPx(q, l){   // Abstand des Bildpunkts q von der Strecke l = [x1, y1, x2, y2], in Pixeln
    var dx = l[2] - l[0], dy = l[3] - l[1], t = Math.max(0, Math.min(1, ((q[0] - l[0]) * dx + (q[1] - l[1]) * dy) / (dx * dx + dy * dy || 1)));
    return Math.hypot(q[0] - l[0] - t * dx, q[1] - l[1] - t * dy); }
  var RUNDEN = 'Fast — runde auf zwei Dezimalen (Zwischenresultate ungerundet weiterverwenden).';
  function grad(w){ return w * PI / 180; }
  function sinG(w){ return Math.sin(grad(w)); } function cosG(w){ return Math.cos(grad(w)); }

  /* ---------- Geometrie ---------- */
  function lot(p, a, b){   // Fusspunkt des Lots von p auf die Gerade ab, dazu der Parameter t (0 … 1 = auf der Strecke)
    var dx = b[0] - a[0], dy = b[1] - a[1], t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy);
    return [a[0] + t * dx, a[1] + t * dy, t];
  }
  function abst(p, q){ return Math.hypot(p[0] - q[0], p[1] - q[1]); }
  function winkel(p, a, b){   // Innenwinkel bei p zwischen pa und pb, Grad
    var u = [a[0] - p[0], a[1] - p[1]], v = [b[0] - p[0], b[1] - p[1]];
    return Math.acos(Math.max(-1, Math.min(1, (u[0] * v[0] + u[1] * v[1]) / (Math.hypot(u[0], u[1]) * Math.hypot(v[0], v[1]))))) * 180 / PI;
  }
  function mitte(p, q){ return [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; }
  function richtung(p, q){ return Math.atan2(q[1] - p[1], q[0] - p[0]); }
  function schnitt(p, d, q, e){
    var det = d[0] * (-e[1]) - d[1] * (-e[0]);
    var s = ((q[0] - p[0]) * (-e[1]) - (q[1] - p[1]) * (-e[0])) / det;
    return [p[0] + s * d[0], p[1] + s * d[1]];
  }
  /* ---------- Zeichenfläche in Weltkoordinaten (1 Einheit = 1 cm, beide Achsen gleich) ---------- */
  function Flaeche(svg, o){
    var W = o.w, H = o.h, x0 = o.x0, x1 = o.x1, s = W / (x1 - x0), y1 = o.y0 + H / s, y0 = o.y0;
    function X(x){ return (x - x0) * s; }
    function Y(y){ return H - (y - y0) * s; }
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    var g = el(svg, 'g', {}), i, schritt = o.karo || 1;
    if (o.karo !== false){
      for (i = Math.ceil(x0 / schritt) * schritt; i <= x1; i += schritt) el(g, 'line', { x1: X(i), y1: 0, x2: X(i), y2: H, 'class': 'gitter' });
      for (i = Math.ceil(y0 / schritt) * schritt; i <= y1; i += schritt) el(g, 'line', { x1: 0, y1: Y(i), x2: W, y2: Y(i), 'class': 'gitter' });
    }
    var ebene = el(svg, 'g', {});
    var rot = 0, dreh = function(p){ if (!rot) return p; var c = Math.cos(rot), sn = Math.sin(rot), m = o.drehpunkt || [0, 0];
      return [m[0] + (p[0] - m[0]) * c - (p[1] - m[1]) * sn, m[1] + (p[0] - m[0]) * sn + (p[1] - m[1]) * c]; };
    function P(p){ p = dreh(p); return X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1); }
    var F = {
      s: s, ebene: ebene, x0: x0, x1: x1, y0: y0, y1: y1,
      drehen: function(w){ rot = w; },
      leeren: function(){ while (ebene.firstChild) ebene.removeChild(ebene.firstChild); },
      vieleck: function(pts, cls){ return el(ebene, 'polygon', { points: pts.map(P).join(' '), 'class': cls }); },
      strecke: function(a, b, cls){ var A = dreh(a), B = dreh(b); return el(ebene, 'line', { x1: X(A[0]), y1: Y(A[1]), x2: X(B[0]), y2: Y(B[1]), 'class': cls }); },
      gerade: function(a, b, cls){   // ganze Gerade durch a und b, am Bild abgeschnitten
        var dx = b[0] - a[0], dy = b[1] - a[1], L = 100 / Math.hypot(dx, dy);
        return F.strecke([a[0] - dx * L, a[1] - dy * L], [a[0] + dx * L, a[1] + dy * L], cls); },
      strahl: function(a, w, cls){ return F.strecke(a, [a[0] + 100 * Math.cos(w), a[1] + 100 * Math.sin(w)], cls); },
      kreis: function(m, r, cls){ var M = dreh(m); return el(ebene, 'circle', { cx: X(M[0]), cy: Y(M[1]), r: r * s, 'class': cls }); },
      /* Winkel um m von Richtung w0 bis w1 (Bogenmass, gegen den Uhrzeigersinn), Radius in Pixeln; gefüllt = Sektor */
      bogen: function(m, w0, w1, rpx, cls, gefuellt){
        var r = rpx / s, a = [m[0] + r * Math.cos(w0), m[1] + r * Math.sin(w0)], b = [m[0] + r * Math.cos(w1), m[1] + r * Math.sin(w1)];
        var A = dreh(a), B = dreh(b), M = dreh(m), gross = (w1 - w0) > PI ? 1 : 0;
        var d = (gefuellt ? 'M' + X(M[0]) + ' ' + Y(M[1]) + ' L' : 'M') + X(A[0]) + ' ' + Y(A[1]) + ' A' + rpx + ' ' + rpx + ' 0 ' + gross + ' 0 ' + X(B[0]) + ' ' + Y(B[1]) + (gefuellt ? ' Z' : '');
        return el(ebene, 'path', { d: d, 'class': cls }); },
      punkt: function(p, cls){ var A = dreh(p); return el(ebene, 'circle', { cx: X(A[0]), cy: Y(A[1]), r: 3.5, 'class': cls || 'g-pkt' }); },
      text: function(p, t, cls, dx, dy, anker){ var A = dreh(p);
        return el(ebene, 'text', { x: X(A[0]) + (dx || 0), y: Y(A[1]) + (dy || 0), 'text-anchor': anker || 'middle', 'class': 'g-text ' + (cls || '') }, t); },
      /* Name mit tiefgestelltem Index (h_c, M_U): ein text mit tspan */
      px: function(p){ p = dreh(p); return [X(p[0]), Y(p[1])]; },
      /* alle gezeichneten Linien als [x1, y1, x2, y2, Klasse] in Pixeln: Kanten, Strecken, Ränder getönter Flächen */
      linien: function(){ var aus = [];
        ebene.querySelectorAll('line').forEach(function(l){ var c = l.getAttribute('class') || '';
          if (/k-treffer|g-rechts3|verlaengerung/.test(c)) return;
          aus.push([+l.getAttribute('x1'), +l.getAttribute('y1'), +l.getAttribute('x2'), +l.getAttribute('y2'), c]); });
        ebene.querySelectorAll('polygon.r-ebene, polygon.r-hilfsdreieck').forEach(function(pg){
          var pts = pg.getAttribute('points').trim().split(/\s+/).map(function(t){ return t.split(',').map(Number); });
          pts.forEach(function(a, i){ var b = pts[(i + 1) % pts.length]; aus.push([a[0], a[1], b[0], b[1], pg.getAttribute('class')]); }); });
        return aus; },
      /* Beschriftung an die freieste von mehreren Stellen setzen: opt = [[p, dx, dy, anker], …]; breite in Pixeln;
         ohne: Klasse der Linie, an der die Beschriftung hängt (zählt nicht mit) */
      frei: function(opt, breite, ohne){ var L = F.linien().filter(function(l){ return !ohne || l[4].indexOf(ohne) < 0; }), best = opt[0], bd = -1;
        opt.forEach(function(o){ var q = F.px(o[0]), x_ = q[0] + (o[1] || 0), y_ = q[1] + (o[2] || 0) - 4, a_ = o[3] || 'middle';
          var xa = a_ === 'end' ? x_ - breite : a_ === 'start' ? x_ : x_ - breite / 2, d = 1e9, i, j;
          for (j = 0; j <= 4; j++) for (i = 0; i < L.length; i++) d = Math.min(d, abstPx([xa + breite * j / 4, y_], L[i]));
          if (d > bd + 0.5){ bd = d; best = o; } });
        return best; },
      name: function(p, t, idx, cls, dx, dy, anker){ var e = F.text(p, t, cls, dx, dy, anker);
        if (idx){ var ts = el(e, 'tspan', { dy: 4, 'font-size': '0.72em' }, idx); } return e; },
      rechts: function(fuss, r1, r2, cls){   // Zeichen für den rechten Winkel, Richtungen als Vektoren
        var q = 9 / s, n1 = Math.hypot(r1[0], r1[1]), n2 = Math.hypot(r2[0], r2[1]);
        var u = [r1[0] / n1 * q, r1[1] / n1 * q], v = [r2[0] / n2 * q, r2[1] / n2 * q];
        return el(ebene, 'polyline', { points: [P([fuss[0] + u[0], fuss[1] + u[1]]), P([fuss[0] + u[0] + v[0], fuss[1] + u[1] + v[1]]), P([fuss[0] + v[0], fuss[1] + v[1]])].join(' '), 'class': 'g-rechts ' + (cls || '') }); },
      /* Kandidat zum Antippen: sichtbare Linie plus breiter, unsichtbarer Treffstreifen. */
      kandidat: function(id, a, b, wahl, ganz){
        var gr = el(ebene, 'g', { 'class': 'kandidat', tabindex: 0, role: 'button', 'aria-label': 'Linie ' + id, 'data-id': id });
        var A = dreh(a), B = dreh(b);
        if (ganz){ var dx = B[0] - A[0], dy = B[1] - A[1], L = 100 / Math.hypot(dx, dy); A = [A[0] - dx * L, A[1] - dy * L]; B = [B[0] + dx * L, B[1] + dy * L]; }
        el(gr, 'line', { x1: X(A[0]), y1: Y(A[1]), x2: X(B[0]), y2: Y(B[1]), 'class': 'k-sicht' });
        el(gr, 'line', { x1: X(A[0]), y1: Y(A[1]), x2: X(B[0]), y2: Y(B[1]), 'class': 'k-treffer' });
        gr.addEventListener('click', function(){ wahl(id); });
        gr.addEventListener('keydown', function(ev){ if (ev.key === 'Enter' || ev.key === ' '){ ev.preventDefault(); wahl(id); } });
        return gr; },
      /* Winkel zum Antippen: sichtbarer Sektor plus grösserer, unsichtbarer Treffsektor (Grad, gegen den Uhrzeigersinn). */
      kandidatSektor: function(id, m, w0, w1, rpx, wahl){
        var gr = el(ebene, 'g', { 'class': 'kandidat', tabindex: 0, role: 'button', 'aria-label': 'Winkel ' + id, 'data-id': id });
        var sicht = F.bogen(m, w0 * PI / 180, w1 * PI / 180, rpx, 'k-sicht', true), M = dreh(m), r = rpx / s;
        // Endpunkte des Bogens als Attribute: pruef-geo.mjs misst daran, ob zwei Kandidaten aufeinanderliegen
        sicht.setAttribute('x1', X(M[0] + r * Math.cos(w0 * PI / 180 + rot))); sicht.setAttribute('y1', Y(M[1] + r * Math.sin(w0 * PI / 180 + rot)));
        sicht.setAttribute('x2', X(M[0] + r * Math.cos(w1 * PI / 180 + rot))); sicht.setAttribute('y2', Y(M[1] + r * Math.sin(w1 * PI / 180 + rot)));
        gr.appendChild(sicht);
        gr.appendChild(F.bogen(m, w0 * PI / 180, w1 * PI / 180, rpx + 14, 'k-treffer', true));
        gr.addEventListener('click', function(){ wahl(id); });
        gr.addEventListener('keydown', function(ev){ if (ev.key === 'Enter' || ev.key === ' '){ ev.preventDefault(); wahl(id); } });
        return gr; }
    };
    return F;
  }
  /* Winkel bei p zwischen den Richtungen zu a und zu b (der kleinere), Beschriftung auf der Winkelhalbierenden. */
  function winkelMarke(F, p, a, b, rpx, cls, text, tcls, gefuellt){
    var w0 = richtung(p, a), w1 = richtung(p, b);
    while (w1 < w0) w1 += 2 * PI;
    if (w1 - w0 > PI){ var t = w0; w0 = w1; w1 = t + 2 * PI; }
    F.bogen(p, w0, w1, rpx, cls, gefuellt);
    if (text){ var wm = (w0 + w1) / 2, r = (rpx + 12) / F.s;
      F.text([p[0] + r * Math.cos(wm), p[1] + r * Math.sin(wm)], text, tcls || 'winkel', 0, 4); }
  }

  /* ---------- Aufgabenleiste (wie in den anderen Leitprogrammen) ---------- */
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
        if (k === n){ nr.textContent = '✓'; tx.innerHTML = 'Alle ' + n + ' Aufgaben gelöst — weiter mit den Kontrollfragen.'; bt.textContent = 'nochmals'; bv.hidden = true; box.classList.add('fertig'); }
        else { nr.textContent = k + '/' + n; tx.innerHTML = k + ' von ' + n + ' gelöst, ' + (n - k) + ' übersprungen.'; bt.textContent = 'zu den offenen ▶'; bv.hidden = false; box.classList.remove('fertig'); }
        return;
      }
      box.classList.remove('fertig'); bv.hidden = true;
      nr.textContent = (i + 1) + '/' + n; tx.innerHTML = nb(aufgaben[i].text); setzen(tx);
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
    function gehe(j){
      i = j;
      fig.querySelectorAll('input[type=range]').forEach(function(inp){ inp.value = inp.defaultValue; inp.disabled = false; });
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

  /* ---------- Geometrie-Arbeitsbereich (wie im Leitprogramm Dreiecke) ----------
     Unterschied zu den Animationen der Themenseite 5.1: Dort zeigt eine Animation eine Beziehung, frei bedienbar.
     Hier trägt die Figur Aufgaben: Figur verändern (Regler), Linie oder Winkel antippen (Kandidaten mit eigener Rückmeldung),
     Grösse berechnen und eingeben. Gefragte Werte stehen nicht im Bild, bevor die Antwort stimmt.
     arbeitsbereich(id, { fenster, zeichnen(F, w, k), aufgaben }) — jede Aufgabe:
       text, setup(sim) (Regler setzen: sim.setze({ t: 10 }), sim.sperre('t')),
       wahl: { richtig, gut, rueck: { id: 'Text' } }            — Linie antippen
       frage: [{ name, label, einheit, soll, tol, fehler: [[wert, 'Text']], tipp }] — Grössen eingeben
       ziel: function(w) — Reglerzustand (w.bewegt); probe: ein Zustand, der es löst (für pruef-geo)
       fest: { … } — Werte, die die Figur statt der Regler zeigt; verdeckt: Regler, deren Wert «?» zeigt */
  function arbeitsbereich(id, o){
    var fig = document.getElementById(id); if (!fig) return;
    var F = Flaeche(fig.querySelector('svg'), o.fenster), regler = {}, bewegt = {}, aufgabe = null, gewaehlt = null, richtig = false, gemeldet = false, pruefen = function(){};
    var ein = fig.querySelector('.g-eingabe'), rueck = fig.querySelector('.g-rueck'), formel = fig.querySelector('[data-rolle="formel"]');
    fig.querySelectorAll('input[type=range]').forEach(function(inp){
      regler[inp.dataset.p] = inp;
      inp.addEventListener('input', function(){ bewegt[inp.dataset.p] = true; zeichnen(); });
    });
    function werte(){
      var w = { bewegt: bewegt };
      for (var k in regler) w[k] = +regler[k].value;
      return w;
    }
    function anzeigen(w){
      var verdeckt = (aufgabe && aufgabe.verdeckt) || [];
      for (var k in regler){ var sv = regler[k].parentNode.querySelector('.sl-val'); if (!sv) continue;
        sv.textContent = verdeckt.indexOf(k) >= 0 ? '?' : z(w[k]) + (regler[k].dataset.einheit || ''); }
    }
    function meldung(cls, html){ rueck.className = 'g-rueck ' + cls; rueck.innerHTML = nb(html); setzen(rueck); }
    function wahl(kid){
      if (!aufgabe || !aufgabe.wahl || richtig) return;
      gewaehlt = kid;
      if (kid === aufgabe.wahl.richtig){ richtig = true; meldung('richtig', '✓ ' + (aufgabe.wahl.gut || 'Richtig.')); }
      else meldung('falsch', (aufgabe.wahl.rueck || {})[kid] || 'Das ist nicht die gesuchte Strecke.');
      zeichnen();
    }
    function eingabeZeigen(){
      ein.innerHTML = '';
      if (!aufgabe || !aufgabe.frage){ ein.hidden = true; return; }
      ein.hidden = false;
      ein.innerHTML = aufgabe.frage.map(function(f){
        return '<label class="g-feld"><span>' + f.label + '</span><input type="text" inputmode="decimal" autocomplete="off" data-n="' + f.name + '" aria-label="' + f.name + '"><span>' + (f.einheit || '') + '</span></label>';
      }).join('') + '<button type="button" class="g-pruefen">Prüfen</button>';
      ein.querySelector('.g-pruefen').addEventListener('click', eingabePruefen);
      ein.querySelectorAll('input').forEach(function(i){ i.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') eingabePruefen(); }); });
      setzen(ein);
    }
    function eingabePruefen(){
      if (richtig) return;
      var r = [], alle = true, komma = false;
      for (var q = 0; q < aufgabe.frage.length; q++){
        var f = aufgabe.frage[q], inp = ein.querySelector('[data-n="' + f.name + '"]'), e = zahl(inp.value);
        if (e.leer) return meldung('hinweis', 'Fülle alle Felder aus.');
        if (isNaN(e.wert)) return meldung('hinweis', 'Eine Zahl wie <code>12</code> oder <code>4.8</code> — ohne Einheit, ohne Rechenzeichen.');
        if (e.komma) komma = true;
        if (stimmt(e.wert, f.soll, f.tol)) continue;
        alle = false;
        var t = null;
        (f.fehler || []).forEach(function(fe){ if (!t && stimmt(e.wert, fe[0], f.tol)) t = fe[1]; });
        r.push(t || (nah(e.wert, f.soll, f.tol) ? RUNDEN : f.tipp || 'Noch nicht. Rechne nach.'));
      }
      if (alle){ richtig = true; meldung('richtig', '✓ Richtig' + (komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + '.' + (aufgabe.loesung ? ' ' + aufgabe.loesung : '')); zeichnen(); }
      else meldung('falsch', r.join(' '));
    }
    var sim = {
      F: F,
      zustand: function(){ var w = werte(); w.gewaehlt = gewaehlt; w.richtig = richtig; return w; },
      zeichnen: zeichnen,
      setze: function(werteNeu){ for (var k in werteNeu) regler[k].value = werteNeu[k]; },
      sperre: function(){ for (var j = 0; j < arguments.length; j++) regler[arguments[j]].disabled = true; },
      aufgabe: function(a){ aufgabe = a; gewaehlt = null; richtig = false; gemeldet = false; rueck.className = 'g-rueck'; rueck.innerHTML = ''; eingabeZeigen(); zeichnen(); },
      aufraeumen: function(){ for (var bk in bewegt) delete bewegt[bk]; aufgabe = null; gewaehlt = null; richtig = false; gemeldet = false; F.drehen(0); rueck.className = 'g-rueck'; rueck.innerHTML = ''; eingabeZeigen(); }
    };
    function malen(w){ F.leeren(); F.__ecken = null; return o.zeichnen(F, w, { aufgabe: aufgabe, wahl: aufgabe && aufgabe.wahl ? wahl : null }); }
    function zeichnen(){
      var w = werte(); w.gewaehlt = gewaehlt; w.richtig = richtig;
      if (aufgabe && aufgabe.fest) for (var fk in aufgabe.fest) w[fk] = aufgabe.fest[fk];
      var zeile = fig.querySelector('.sl-row'); if (zeile) zeile.style.display = aufgabe && aufgabe.ohneRegler ? 'none' : '';
      var text = malen(w);
      /* Ansicht ausweichen lassen (Bildregel, README): Läuft im Bild eine Strecke durch eine fremde Ecke oder wird eine
         getönte Fläche zum Strich, dreht die Ansicht in Schritten von 0.5° weiter, bis das Bild frei ist (höchstens 8°).
         Der Regler zeigt die Ansicht, die wirklich gezeichnet ist. */
      if (regler.az && bildEng(F)){
        var az0 = w.az, lo = +regler.az.min, hi = +regler.az.max, echt, azn, frei = false, bw = -1, bz = az0, be, wert, m_;
        /* Was wirklich auf einer Strecke liegt (N auf BC), liegt in jeder Ansicht darauf: Solche Paare zählen nicht. */
        w.az = az0 + 13; malen(w); echt = bildPaare(F, 0.6); w.az = az0 - 11; malen(w); m_ = bildPaare(F, 0.6);
        for (var ek in echt) if (!(ek in m_)) delete echt[ek];
        /* Zuerst seitlich ausweichen (bis 10°), dann von weiter oben schauen: Flache Körper sind bei 20° Aufsicht in keiner
           Drehung frei, bei 30° bis 40° schon. */
        [undefined, 25, 30, 35, 40].some(function(elv){
          for (var sn = 0; sn <= 40; sn++){
            azn = az0 + (sn % 2 ? 1 : -1) * Math.ceil(sn / 2) * 0.5; if (azn < lo || azn > hi) continue;
            w.az = azn; w.el = elv; malen(w); m_ = bildMass(F, echt); wert = Math.min(m_.ecke / ECKE_MIN, m_.flaeche / FLAECHE_MIN);
            if (wert >= 1){ frei = true; return true; }
            if (wert > bw){ bw = wert; bz = azn; be = elv; } }
          return false; });
        if (!frei){ w.az = bz; w.el = be; }
        text = malen(w);
      }
      anzeigen(w);
      // Formeln nur neu setzen, wenn sich der Text geändert hat (Regler feuern viele Ereignisse)
      if (formel && formel.__text !== text){ formel.__text = text; formel.innerHTML = nb(text); setzen(formel); }
      pruefen();
      /* Einstellaufgaben mit einer Frage im Text: Die Auflösung erscheint, sobald das Ziel erreicht ist. */
      if (aufgabe && aufgabe.ziel && aufgabe.loesung && !gemeldet && aufgabe.ziel(w)){ gemeldet = true; meldung('richtig', '✓ ' + aufgabe.loesung); }
    }
    pruefen = Leiste(fig, o.aufgaben.map(function(a){
      return { text: a.text,
        setup: function(s){ if (a.setup) a.setup(s); s.aufgabe(a); },
        ok: function(w){ return (a.wahl || a.frage) ? w.richtig : a.ziel(w); } }; }), sim);
    /* Tipp auf die nächste Linie (aus dem Leitprogramm Dreiecke): Die Treffstreifen (±8 px) von Linien mit gemeinsamem
       Endpunkt überlappen dort; ohne Ausgleich gewinnt die zuletzt gezeichnete. Ein echter Tipp (isTrusted) auf
       irgendeinen Streifen zählt darum für die Linie, die dem Tippunkt am nächsten liegt. */
    var svgEl = fig.querySelector('svg');
    function streckeAbst(q, l){
      var x1 = +l.getAttribute('x1'), y1 = +l.getAttribute('y1'), dx = +l.getAttribute('x2') - x1, dy = +l.getAttribute('y2') - y1;
      var t = Math.max(0, Math.min(1, ((q.x - x1) * dx + (q.y - y1) * dy) / (dx * dx + dy * dy || 1)));
      return Math.hypot(q.x - x1 - t * dx, q.y - y1 - t * dy);
    }
    function naechste(clientX, clientY){
      var m = svgEl.getScreenCTM(); if (!m) return null;
      var pt = svgEl.createSVGPoint(); pt.x = clientX; pt.y = clientY; pt = pt.matrixTransform(m.inverse());
      var best = null, bd = Infinity;
      svgEl.querySelectorAll('.kandidat').forEach(function(k){ var d = streckeAbst(pt, k.querySelector('.k-sicht')); if (d < bd){ bd = d; best = k; } });
      return best;
    }
    svgEl.addEventListener('click', function(ev){
      if (!ev.isTrusted) return;
      var g = ev.target.closest && ev.target.closest('.kandidat'); if (!g) return;
      if (svgEl.querySelector('.kandidat path')) return;   // Winkel (Sektoren) überlappen nicht: der getroffene zählt
      var best = naechste(ev.clientX, ev.clientY);
      if (best && best !== g){ ev.stopPropagation(); best.dispatchEvent(new MouseEvent('click')); }
    }, true);
    fig.__naechste = naechste;                        // Testhaken (Messung der Tippflächen)
    fig.__sim = sim; fig.__aufgaben = o.aufgaben;     // Testhaken
    fig.__bild = function(){ return bildMass(F, bildPaare(F, 0.2)); };   // Testhaken (Bildregel); echte Inzidenzen (Abstand 0) zählen nicht
    zeichnen();
  }

  /* ---------- Raumbilder: Parallelprojektion (dieselbe Rechnung wie scripts/lp/raumgeometrie-grundlagen/raum.py) ----------
     Koordinaten: x nach rechts, y nach hinten, z nach oben. Sicht(az, el): drehbare senkrechte Parallelprojektion;
     Schraeg(al, q): Schrägbild (Front in wahrer Grösse, Tiefe unter α mit dem Faktor q). d zeigt zum Betrachter:
     Eine Fläche ist sichtbar, wenn ihre äussere Normale mit d einen spitzen Winkel bildet; eine Kante ist verdeckt
     (gestrichelt), wenn keine ihrer beiden Flächen sichtbar ist. */
  var EL = 20;
  function Sicht(az, elv){ elv = elv == null ? EL : elv;
    var ca = cosG(az), sa = sinG(az), ce = cosG(elv), se = sinG(elv);
    return { d: [sa * ce, -ca * ce, se], p: function(P){ return [P[0] * ca + P[1] * sa, P[2] * ce + (-P[0] * sa + P[1] * ca) * se]; } };
  }
  function Schraeg(al, q){ var c = q * cosG(al), s = q * sinG(al);
    return { d: [c, -1, s], p: function(P){ return [P[0] + P[1] * c, P[2] + P[1] * s]; } }; }
  function v3(a, b){ return [b[0] - a[0], b[1] - a[1], b[2] - a[2]]; }
  function kreuz(a, b){ return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function skal(a, b){ return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function norm3(a){ return Math.sqrt(skal(a, a)); }
  function plus(p, u, s, v, t){ return [p[0] + s * u[0] + (t || 0) * (v ? v[0] : 0), p[1] + s * u[1] + (t || 0) * (v ? v[1] : 0), p[2] + s * u[2] + (t || 0) * (v ? v[2] : 0)]; }
  function einheit(u){ var n = norm3(u); return [u[0] / n, u[1] / n, u[2] / n]; }
  /* Quader ABCDEFGH: Boden ABCD (A vorn links, B vorn rechts, C hinten rechts, D hinten links), E über A, F über B,
     G über C, H über D. zentriert: Mittelpunkt im Ursprung (für die drehbare Sicht). */
  function Quader(a, b, c, zentriert){
    var x = zentriert ? -a / 2 : 0, y = zentriert ? -b / 2 : 0, zt = zentriert ? -c / 2 : 0;
    return { P: { A: [x, y, zt], B: [x + a, y, zt], C: [x + a, y + b, zt], D: [x, y + b, zt], E: [x, y, zt + c], F: [x + a, y, zt + c], G: [x + a, y + b, zt + c], H: [x, y + b, zt + c] },
      FL: ['ADCB', 'EFGH', 'ABFE', 'BCGF', 'CDHG', 'DAEH'] };
  }
  /* Gerade quadratische Pyramide ABCDS: Grundfläche ABCD mit dem Mittelpunkt M, Spitze S über M; N ist die Mitte der
     Kante BC. */
  function Pyramide(a, h, boden){   // boden: z der Grundfläche (ohne Angabe: Körper um z = 0 zentriert)
    var r = a / 2, u = boden === undefined ? -h / 2 : boden;
    return { P: { A: [-r, -r, u], B: [r, -r, u], C: [r, r, u], D: [-r, r, u], S: [0, 0, u + h] }, FL: ['ADCB', 'ABS', 'BCS', 'CDS', 'DAS'],
      Z: { M: [0, 0, u], N: [r, 0, u] } };
  }
  function koerper(F, S, K, ohneFlaechen){
    var p2 = {}, k;
    F.__ecken = {};
    for (k in K.P){ p2[k] = S.p(K.P[k]); F.__ecken[k] = p2[k]; }
    for (k in (K.Z || {})){ p2[k] = S.p(K.Z[k]); F.__ecken[k] = p2[k]; }
    var sicht = K.FL.map(function(f){ return skal(kreuz(v3(K.P[f[0]], K.P[f[1]]), v3(K.P[f[0]], K.P[f[2]])), S.d) > 1e-9; });
    var kanten = {};
    K.FL.forEach(function(f, i){ for (var j = 0; j < f.length; j++){ var u = f[j], v = f[(j + 1) % f.length], key = u < v ? u + v : v + u; kanten[key] = kanten[key] || sicht[i]; } });
    if (!ohneFlaechen) K.FL.forEach(function(f, i){ if (sicht[i]) F.vieleck(f.split('').map(function(c){ return p2[c]; }), 'r-flaeche'); });
    Object.keys(kanten).sort().forEach(function(key){ F.strecke(p2[key[0]], p2[key[1]], kanten[key] ? 'figur-linie' : 'verdeckt'); });
    return p2;
  }
  /* Bildregel: Keine gezeichnete Strecke läuft näher als 8 px an einer fremden Ecke vorbei, keine getönte Fläche ist
     schmaler als 12 px (sonst sieht die Raumdiagonale wie eine Flächendiagonale aus, die Ebene wie ein Strich). */
  var ECKE_MIN = 8, FLAECHE_MIN = 12;
  function bildPaare(F, grenze){   // Paare «Linie i | Ecke k», deren Bildabstand kleiner als grenze ist
    var E = F.__ecken, aus = {}; if (!E) return aus;
    var L = F.linien(), k, i, q, l, d;
    for (k in E){ q = F.px(E[k]);
      for (i = 0; i < L.length; i++){ l = L[i];
        if (Math.hypot(q[0] - l[0], q[1] - l[1]) < 1.5 || Math.hypot(q[0] - l[2], q[1] - l[3]) < 1.5) continue;
        d = abstPx(q, l); if (d < grenze) aus[i + '|' + k] = d; } }
    return aus;
  }
  function bildMass(F, echt){
    var E = F.__ecken, aus = { ecke: 1e9, flaeche: 1e9 }; if (!E) return aus;
    var P = bildPaare(F, 1e9), k;
    for (k in P) if (!(echt && k in echt) && P[k] < aus.ecke){ aus.ecke = P[k]; aus.paar = k; }
    F.ebene.querySelectorAll('polygon.r-ebene, polygon.r-hilfsdreieck').forEach(function(pg){
      var pts = pg.getAttribute('points').trim().split(/\s+/).map(function(t){ return t.split(',').map(Number); }), fl = 0, lg = 0, a, b;
      for (a = 0; a < pts.length; a++){ b = (a + 1) % pts.length; fl += pts[a][0] * pts[b][1] - pts[b][0] * pts[a][1];
        for (b = a + 1; b < pts.length; b++) lg = Math.max(lg, Math.hypot(pts[a][0] - pts[b][0], pts[a][1] - pts[b][1])); }
      aus.flaeche = Math.min(aus.flaeche, Math.abs(fl) / (lg || 1)); });
    return aus;
  }
  function bildEng(F, echt){ var m = bildMass(F, echt); return m.ecke < ECKE_MIN || m.flaeche < FLAECHE_MIN; }
  /* Eckennamen: vom Schwerpunkt des Bildes weg nach aussen gesetzt — ausser dort läuft eine Linie durch: Dann rückt der
     Name um die Ecke herum an die erste freie Stelle (nach allen Linien aufrufen). */
  function ecken(F, p2, namen){
    var m = [0, 0], n = 0, k, L = F.linien();
    for (k in p2) if ('ABCDEFGHS'.indexOf(k) >= 0){ m[0] += p2[k][0]; m[1] += p2[k][1]; n++; }
    m = [m[0] / n, m[1] / n];
    (namen || 'ABCDEFGHS').split('').forEach(function(c){ if (!p2[c]) return;
      var u = [p2[c][0] - m[0], p2[c][1] - m[1]], l = Math.hypot(u[0], u[1]) || 1, w0 = Math.atan2(u[1] / l, u[0] / l), q = F.px(p2[c]);
      var best = null, bd = -1;
      [0, 30, -30, 60, -60, 90, -90, 125, -125, 180].some(function(dw){
        var w = w0 + dw * PI / 180, dx = 12 * Math.cos(w), dy = -12 * Math.sin(w), d = 1e9, i, e;
        for (i = 0; i < L.length; i++){ e = Math.hypot(q[0] - L[i][0], q[1] - L[i][1]) < 1.5 || Math.hypot(q[0] - L[i][2], q[1] - L[i][3]) < 1.5;
          d = Math.min(d, abstPx([q[0] + dx, q[1] + dy], L[i]) * (e ? 1.6 : 1)); }
        if (d > bd + 0.5){ bd = d; best = [dx, dy]; }
        return d >= 10; });
      F.text(p2[c], c, 'ecke', best[0], best[1] + 4); });
  }
  /* Winkel im Raum bei P zwischen den Richtungen zu Q1 und Q2: gefüllter Sektor in der Ebene der beiden Schenkel. */
  function raumWinkel(F, S, P, Q1, Q2, r, cls, text, tcls){
    var u = einheit(v3(P, Q1)), v = einheit(v3(P, Q2)), w = Math.acos(Math.max(-1, Math.min(1, skal(u, v))));
    if (w < 0.01) return;
    var e2 = einheit([v[0] - Math.cos(w) * u[0], v[1] - Math.cos(w) * u[1], v[2] - Math.cos(w) * u[2]]), pts = [S.p(P)], i, t;
    for (i = 0; i <= 16; i++){ t = w * i / 16; pts.push(S.p(plus(P, u, r * Math.cos(t), e2, r * Math.sin(t)))); }
    F.vieleck(pts, cls);
    if (text) F.text(S.p(plus(P, u, (r + 0.55 * 35 / F.s) * Math.cos(w / 2), e2, (r + 0.55 * 35 / F.s) * Math.sin(w / 2))), text, tcls || 'winkel', 0, 4);
  }
  /* Zeichen für den rechten Winkel bei P zwischen den Richtungen zu Q1 und Q2 (im Raum, darum im Bild ein Parallelogramm). */
  function raumRechts(F, S, P, Q1, Q2, q, cls){
    var u = einheit(v3(P, Q1)), v = einheit(v3(P, Q2)); q = q || 9 / F.s;
    var a = S.p(plus(P, u, q)), b = S.p(plus(P, u, q, v, q)), c = S.p(plus(P, v, q));
    F.strecke(a, b, 'g-rechts3 ' + (cls || '')); F.strecke(b, c, 'g-rechts3 ' + (cls || ''));
  }
  /* Kandidaten zum Antippen: Strecken zwischen benannten Punkten ('AF' = von A nach F); nach der richtigen Wahl bleibt nur
     die gesuchte Strecke, grün. */
  function kandidaten(F, p, a, w, k){
    if (!a.wahl) return;
    a.wahl.kand.forEach(function(id){
      if (w.richtig){ if (id === a.wahl.richtig) F.strecke(p[id[0]], p[id[1]], 'loes-linie'); }
      else F.kandidat(id, p[id[0]], p[id[1]], k.wahl); });
  }
  function r2(v){ return Math.round(v * 100) / 100; }
  function atanG(x){ return Math.atan(x) * 180 / PI; }

  /* ---------- Kapitel 1: Schrägbild ----------
     Unterschied zur Animation «Schrägbild» der Themenseite 4.1 und zur Schrägbild-Werkstatt: Dort stellt man frei ein und
     schaut zu. Hier ist der Quader fest (6 cm breit, 4 cm tief, 3 cm hoch, wie im Einführungsclip), die Leiste verlangt
     Zielbilder, lässt die Strecke in wahrer Länge antippen und Bild- und wahre Längen berechnen. Karoraster 1 cm: Im Bild
     misst man nur, was parallel zur Bildebene liegt. Startwert α = 45°, q = 0.5. */
  arbeitsbereich('sim1', {
    fenster: { w: 560, h: 420, x0: -1.2, x1: 10.8, y0: -1, karo: 1 },
    zeichnen: function(F, w, k){
      var a = k.aufgabe || {}, S = Schraeg(w.al, w.q), Q = Quader(6, 4, 3), p = koerper(F, S, Q);
      F.strecke(p.B, [p.B[0] + 1.5, p.B[1]], 'verlaengerung');
      F.bogen(p.B, 0, grad(w.al), 24, 'winkelbogen');
      F.text([p.B[0] + 38 / F.s * cosG(w.al / 2), p.B[1] + 38 / F.s * sinG(w.al / 2)], 'α', 'winkel', 0, 4);
      if (!a.wahl) F.strecke(p.B, p.C, 'hilfe');
      ecken(F, p);
      F.text(mitte(p.A, p.B), '6 cm', 'mass gross', 0, 15); F.text(mitte(p.A, p.E), '3 cm', 'mass gross', -8, 4, 'end');
      kandidaten(F, p, a, w, k);
      var zeigt = a.zeile === false && w.richtig;   // die Bildlänge steht erst da, wenn die Antwort stimmt
      return '\\(\\alpha = ' + w.al + '°\\), \\(q = ' + z(w.q) + '\\)' + (zeigt ? ' — Tiefenkante \\(BC\\): wahr \\(4\\,\\text{cm}\\), im Bild \\(4 \\cdot ' + z(w.q) + ' = ' + z(4 * w.q) + '\\,\\text{cm}\\)' : ' — Tiefenkante \\(BC\\): wahr \\(4\\,\\text{cm}\\)');
    },
    aufgaben: [
      { text: 'Das Schrägbild zeigt einen Quader: \\(6\\,\\text{cm}\\) breit, \\(4\\,\\text{cm}\\) tief, \\(3\\,\\text{cm}\\) hoch. Verändere \\(\\alpha\\) und \\(q\\) und beobachte, welche Kanten sich im Bild ändern. Stell dann \\(\\alpha = 60°\\) und \\(q = 1\\) ein.',
        probe: { al: 60, q: 1 }, ziel: function(w){ return w.al === 60 && w.q === 1; },
        loesung: 'Nur die Tiefenkanten ändern sich; Front und Rückwand bleiben, wie sie sind. Mit \\(q = 1\\) wirkt der Quader viel tiefer, als er ist — darum verkürzt man die Tiefe.' },
      { text: '\\(\\alpha = 45°\\), \\(q = 0.5\\). Vier Strecken sind orange gestrichelt. Tipp die an, die das Bild <b>sicher in wahrer Länge</b> zeigt.', setup: function(s){ s.setze({ al: 45, q: 0.5 }); s.sperre('al', 'q'); },
        wahl: { kand: ['AF', 'BC', 'AC', 'BG'], richtig: 'AF', gut: '\\(AF\\) liegt in der Frontfläche, parallel zur Bildebene: Dort stimmen alle Längen und Winkel — bei jedem \\(\\alpha\\) und jedem \\(q\\).',
          rueck: { BC: '\\(BC\\) ist eine Tiefenkante: Das Bild zeigt sie mit dem Faktor \\(q\\) verkürzt.', AC: '\\(AC\\) läuft im Boden schräg in die Tiefe, nicht parallel zur Bildebene. Auf die Bildlänge solcher Strecken ist kein Verlass: Hier misst \\(AC\\) im Bild rund \\(7.55\\,\\text{cm}\\), wahr sind rund \\(7.21\\,\\text{cm}\\).', BG: '\\(BG\\) liegt in der rechten Seitenfläche, nicht parallel zur Bildebene. Auf die Bildlänge solcher Strecken ist kein Verlass: Hier misst \\(BG\\) im Bild rund \\(4.64\\,\\text{cm}\\), wahr sind \\(5\\,\\text{cm}\\).' } } },
      { text: '\\(\\alpha = 45°\\), \\(q = 0.5\\). Wie lang ist die Tiefenkante \\(BC\\) im Bild?', zeile: false, setup: function(s){ s.setze({ al: 45, q: 0.5 }); s.sperre('al', 'q'); },
        frage: [{ name: 'Bildlänge', label: '\\(BC\\) im Bild \\(=\\)', einheit: 'cm', soll: 2, fehler: [[4, 'Das ist die wahre Länge. Im Bild wird die Tiefe mit \\(q\\) multipliziert.'], [8, 'Geteilt statt multipliziert? Im Bild wird die Tiefenkante kürzer, nicht länger.'], [3, 'Das ist die Höhe. Gefragt ist die Tiefenkante, in Wirklichkeit \\(4\\,\\text{cm}\\) lang.']], tipp: 'Bildlänge = wahre Länge mal \\(q\\).' }],
        loesung: '\\(4 \\cdot 0.5 = 2\\,\\text{cm}\\).' },
      { text: 'Stell \\(q\\) so ein, dass die Tiefenkante \\(BC\\) im Bild \\(3\\,\\text{cm}\\) lang ist.', zeile: false,
        probe: { q: 0.75 }, ziel: function(w){ return w.q === 0.75; }, loesung: '\\(q = 3 : 4 = 0.75\\): Bildlänge durch wahre Länge.' },
      { text: '\\(\\alpha = 45°\\): Im Bild schliessen \\(AB\\) und \\(BC\\) den Winkel \\(135°\\) ein. Wie gross ist der Winkel \\(\\angle ABC\\) am wirklichen Quader?', zeile: false, setup: function(s){ s.setze({ al: 45, q: 0.5 }); s.sperre('al', 'q'); },
        frage: [{ name: 'Winkel', label: '\\(\\angle ABC =\\)', einheit: '°', soll: 90, tol: 0.01, fehler: [[135, 'Das ist der Winkel im Bild. Am Quader stossen Breite und Tiefe anders aneinander.'], [45, 'Das ist \\(\\alpha\\), der Winkel der Tiefenkante gegen die Waagrechte im Bild.']], tipp: 'Welche Form hat der Boden eines Quaders?' }],
        loesung: 'Der Boden ist ein Rechteck. Er liegt nicht parallel zur Bildebene: Auf seine Winkel im Bild ist kein Verlass.' },
      { text: 'Wie lang ist die Bodendiagonale \\(AC\\) am wirklichen Quader? Rechne — aus dem Bild lässt sie sich nicht messen.', zeile: false, setup: function(s){ s.setze({ al: 45, q: 0.5 }); s.sperre('al', 'q'); },
        frage: [{ name: 'AC', label: '\\(\\overline{AC} \\approx\\)', einheit: 'cm', soll: 7.21, fehler: [[6.32, 'Du hast mit \\(2\\,\\text{cm}\\) gerechnet, der Bildlänge der Tiefenkante. Der Satz des Pythagoras braucht die wahre Tiefe.'], [10, 'Addiert? \\(AC\\) ist die Hypotenuse im rechtwinkligen Dreieck \\(ABC\\).'], [52, 'Das ist \\(\\overline{AC}^2\\). Zieh noch die Wurzel.'], [7.55, 'So lang ist \\(AC\\) im Bild. Die wahre Länge folgt aus den wahren Kanten.']], tipp: 'Im Boden liegt das rechtwinklige Dreieck \\(ABC\\) mit den Katheten \\(6\\,\\text{cm}\\) und \\(4\\,\\text{cm}\\).' }],
        loesung: '\\(\\sqrt{6^2 + 4^2} = \\sqrt{52} \\approx 7.21\\,\\text{cm}\\). Im Bild misst \\(AC\\) rund \\(7.55\\,\\text{cm}\\).' }
    ]
  });

  /* ---------- Kapitel 2: Lagen im Raum ----------
     Unterschied zur Animation «Lagen am Würfel» der Themenseite 4.1: Dort wählt man ein Paar und liest die Lage ab. Hier
     dreht man den Quader (Regler «Ansicht», 15° … 75°: In diesem Bereich bleiben dieselben drei Flächen sichtbar), tippt
     die Gerade mit der verlangten Lage an und begründet. Bezugsgerade dunkel und dick, Kandidaten orange gestrichelt,
     Ergebnis grün; die getönte Fläche ist die Ebene, um die es geht. Quader 7 × 5 × 4 (ohne Masse im Bild). */
  arbeitsbereich('sim2', {
    fenster: { w: 560, h: 380, x0: -6.2, x1: 6.2, y0: -4.2, karo: false },
    zeichnen: function(F, w, k){
      var a = k.aufgabe || {}, S = Sicht(w.az, w.el), Q = Quader(7, 5, 4, true), p;
      p = koerper(F, S, Q);
      if (a.ebene) F.vieleck(a.ebene.split('').map(function(c){ return p[c]; }), 'r-ebene');
      (a.bezug || []).forEach(function(id){ F.strecke(p[id[0]], p[id[1]], 'bezug'); });
      (a.orange || []).forEach(function(id){ F.strecke(p[id[0]], p[id[1]], 'hilfe'); });
      if (a.kreuz){   // scheinbarer Schnittpunkt zweier Bildstrecken
        var x = schnitt(p[a.kreuz[0][0]], [p[a.kreuz[0][1]][0] - p[a.kreuz[0][0]][0], p[a.kreuz[0][1]][1] - p[a.kreuz[0][0]][1]], p[a.kreuz[1][0]], [p[a.kreuz[1][1]][0] - p[a.kreuz[1][0]][0], p[a.kreuz[1][1]][1] - p[a.kreuz[1][0]][1]]);
        F.kreis(x, 6 / F.s, 'kreuzmarke');
      }
      kandidaten(F, p, a, w, k);
      ecken(F, p);
      return a.zeile || 'Quader \\(ABCDEFGH\\): Boden \\(ABCD\\), Deckfläche \\(EFGH\\). Verdeckte Kanten sind gestrichelt.';
    },
    aufgaben: [
      { text: 'Die dicke Linie ist die Gerade \\(g = AB\\). Tipp die Kante an, die zu \\(g\\) <b>windschief</b> ist.', bezug: ['AB'],
        wahl: { kand: ['DC', 'BF', 'CG', 'EF'], richtig: 'CG', gut: '\\(CG\\) und \\(AB\\) haben keinen gemeinsamen Punkt und sind nicht parallel: windschief. Es gibt keine Ebene, die beide enthält.',
          rueck: { DC: '\\(DC\\) hat dieselbe Richtung wie \\(AB\\): parallel.', BF: '\\(BF\\) und \\(AB\\) treffen sich in \\(B\\): schneidend.', EF: '\\(EF\\) hat dieselbe Richtung wie \\(AB\\): parallel.' } } },
      { text: 'Die dicke Linie ist die Raumdiagonale \\(AG\\). Tipp die Kante an, die \\(AG\\) <b>schneidet</b>.', bezug: ['AG'],
        wahl: { kand: ['BF', 'CG', 'DC', 'EH'], richtig: 'CG', gut: '\\(CG\\) und \\(AG\\) treffen sich in \\(G\\).',
          rueck: { BF: 'Im Bild kreuzt \\(BF\\) die Diagonale vielleicht. Dreh die Ansicht: Haben die beiden wirklich einen gemeinsamen Punkt?', DC: '\\(DC\\) geht weder durch \\(A\\) noch durch \\(G\\). Wo sollte der gemeinsame Punkt liegen?', EH: '\\(EH\\) geht weder durch \\(A\\) noch durch \\(G\\). Wo sollte der gemeinsame Punkt liegen?' } } },
      { text: 'Im Bild kreuzen sich die Bodendiagonale \\(AC\\) und die Kante \\(BF\\) (Kreis). Merk dir, wo der Kreis auf der Diagonale liegt: näher bei \\(A\\) oder näher bei \\(C\\)? Dreh dann die Ansicht auf mindestens \\(60°\\).', orange: ['AC', 'BF'], kreuz: ['AC', 'BF'],
        setup: function(s){ s.setze({ az: 25 }); },
        probe: { az: 65 }, ziel: function(w){ return w.az >= 60; },
        loesung: 'Der Kreis ist auf der Diagonale von \\(C\\) weg zu \\(A\\) hin gewandert. Ein wirklicher Schnittpunkt wäre ein fester Punkt des Quaders und bliebe auf beiden Strecken an seiner Stelle: Die Kreuzung gehört nur zum Bild. Und ohne Drehen: \\(AC\\) liegt im Boden, \\(BF\\) trifft den Boden nur in \\(B\\), und \\(B\\) liegt nicht auf \\(AC\\). Kein gemeinsamer Punkt, nicht parallel: windschief.' },
      { text: 'Wie viele der zwölf Kanten sind <b>windschief</b> zur Raumdiagonale \\(AG\\)?', bezug: ['AG'],
        frage: [{ name: 'Anzahl', label: 'Anzahl \\(=\\)', einheit: 'Kanten', soll: 6, tol: 0.01, fehler: [[12, 'Sechs Kanten gehen durch \\(A\\) oder \\(G\\): Sie schneiden die Diagonale.'], [0, 'Windschief heisst: kein gemeinsamer Punkt und nicht parallel. Prüf zum Beispiel die Kante \\(BF\\).'], [3, 'Zähl nochmals: Welche Kanten gehen weder durch \\(A\\) noch durch \\(G\\)?']], tipp: 'Zähl zuerst die Kanten, die \\(AG\\) schneiden. Ist eine Kante parallel zu \\(AG\\)?' }],
        loesung: 'Je drei Kanten gehen durch \\(A\\) und durch \\(G\\), sie schneiden \\(AG\\). Parallel zu \\(AG\\) ist keine Kante. Es bleiben \\(12 - 6 = 6\\) windschiefe.' },
      { text: 'Getönt ist die Bodenebene \\(ABCD\\). Tipp die Gerade an, die <b>parallel</b> zu dieser Ebene ist (und nicht in ihr liegt).', ebene: 'ABCD',
        wahl: { kand: ['FH', 'AC', 'AG', 'BF'], richtig: 'FH', gut: '\\(FH\\) liegt in der Deckfläche, überall gleich hoch über dem Boden: kein gemeinsamer Punkt mit der Bodenebene.',
          rueck: { AC: '\\(AC\\) verbindet zwei Punkte des Bodens: Die Gerade liegt in der Ebene.', AG: '\\(AG\\) trifft den Boden in \\(A\\) und steigt von dort: Sie durchstösst die Ebene.', BF: '\\(BF\\) trifft den Boden in \\(B\\): Sie durchstösst die Ebene, sogar senkrecht.' } } },
      { text: 'Getönt ist die Ebene \\(ABGH\\). Sie schneidet die Bodenebene \\(ABCD\\). Tipp die <b>Schnittgerade</b> an.', ebene: 'ABGH',
        wahl: { kand: ['AB', 'GH', 'BG', 'AC'], richtig: 'AB', gut: '\\(A\\) und \\(B\\) liegen in beiden Ebenen, also auch die ganze Gerade \\(AB\\).',
          rueck: { GH: '\\(GH\\) liegt in der getönten Ebene, aber in der Deckfläche, nicht im Boden.', BG: '\\(BG\\) liegt in der getönten Ebene, aber nur \\(B\\) liegt im Boden.', AC: '\\(AC\\) liegt im Boden, aber \\(C\\) liegt nicht in der getönten Ebene.' } } }
    ]
  });

  /* ---------- Kapitel 3: Hilfsdreieck, Raumdiagonale, Winkel Gerade–Ebene ----------
     Unterschied zur Animation «Winkel im Raum am Würfel» der Themenseite 4.1: Dort zieht man am Punkt und liest φ ab. Hier ist der
     Quader 8 cm × 6 cm × c (Regler «Höhe c», 2 … 12 cm), die Leiste lässt das Hilfsdreieck suchen und Strecke und Winkel
     berechnen; φ steht nie im Bild, bevor die Antwort stimmt. Das Hilfsdreieck ACG ist orange getönt, sobald die Aufgabe
     es nennt. Startwerte: c = 6, Ansicht 60°. */
  arbeitsbereich('sim3', {
    fenster: { w: 560, h: 460, x0: -10.5, x1: 10.5, y0: -8.6, karo: false },
    zeichnen: function(F, w, k){
      var a = k.aufgabe || {}, S = Sicht(w.az, w.el), Q = Quader(8, 6, w.c, true), p = koerper(F, S, Q), P = Q.P;
      var e = 10, d = Math.sqrt(100 + w.c * w.c), offen = !a.frage && !a.wahl && !a.verdeckt;
      var dr = a.dreieck || 'ACG';
      if (a.ebene) F.vieleck(a.ebene.split('').map(function(c){ return p[c]; }), 'r-ebene');
      if (a.dreieck !== false && (!a.wahl || w.richtig || a.getoent)){
        F.vieleck(dr.split('').map(function(c){ return p[c]; }), 'r-hilfsdreieck');
        if (!a.wahl || w.richtig) raumRechts(F, S, P[dr[1]], P[dr[0]], P[dr[2]], 0.55, 'hilfe');
        if (!a.wahl && (offen || w.richtig || a.winkel)) raumWinkel(F, S, P[dr[0]], P[dr[1]], P[dr[2]], 1.5, 'w-a', (offen || w.richtig) ? 'φ' : '?', 'winkel');
      }
      (a.bezug || []).forEach(function(id){ F.strecke(p[id[0]], p[id[1]], 'bezug'); });
      kandidaten(F, p, a, w, k);
      ecken(F, p);
      F.text(mitte(p.A, p.B), '8', 'mass gross', -4, 15); F.text(mitte(p.B, p.C), '6', 'mass gross', 12, 12); F.text(mitte(p.C, p.G), z(w.c), 'mass gross', 12, 4);
      if (a.zeile) return a.zeile + (w.richtig && a.nach ? ' ' + a.nach : '');
      return 'Bodendiagonale \\(\\overline{AC} = \\sqrt{8^2 + 6^2} = 10\\,\\text{cm}\\), Höhe \\(c = ' + z(w.c) + '\\,\\text{cm}\\)' + (offen ? ', Raumdiagonale \\(\\overline{AG} ' + zz(d) + '\\,\\text{cm}\\), \\(\\varphi ' + zz(atanG(w.c / e)) + '°\\)' : '');
    },
    aufgaben: [
      { text: 'Gesucht ist die Länge der Raumdiagonale \\(AG\\) (dick). Tipp die Strecke an, die mit \\(AG\\) und der Kante \\(CG\\) ein Dreieck bildet.', bezug: ['AG', 'CG'], zeile: 'Quader \\(8\\,\\text{cm} \\times 6\\,\\text{cm} \\times c\\); gesucht ist das Hilfsdreieck.',
        wahl: { kand: ['AC', 'AB', 'EG', 'BC'], richtig: 'AC', gut: 'Das Dreieck \\(ACG\\) ist rechtwinklig bei \\(C\\): Die Kante \\(CG\\) steht senkrecht auf dem Boden, also senkrecht auf jeder Geraden des Bodens durch \\(C\\) — auch auf \\(AC\\).',
          rueck: { AB: '\\(AB\\) und \\(CG\\) haben keinen gemeinsamen Punkt: Mit ihnen schliesst sich kein Dreieck.', EG: '\\(EG\\) trifft \\(AG\\) und \\(CG\\) beide in \\(G\\): Drei Strecken durch einen Punkt bilden kein Dreieck.', BC: '\\(BC\\) trifft \\(CG\\) in \\(C\\), aber \\(AG\\) nicht: Das Dreieck schliesst sich nicht.' } } },
      { text: 'Höhe \\(c = 5\\,\\text{cm}\\). Berechne die Bodendiagonale \\(AC\\) und damit die Raumdiagonale \\(AG\\).', setup: function(s){ s.setze({ c: 5 }); s.sperre('c'); }, zeile: 'gegeben \\(8\\,\\text{cm}\\), \\(6\\,\\text{cm}\\), \\(c = 5\\,\\text{cm}\\); rechter Winkel bei \\(C\\)',
        frage: [{ name: 'AC', label: '\\(\\overline{AC} =\\)', einheit: 'cm', soll: 10, fehler: [[14, 'Addiert? \\(AC\\) ist die Hypotenuse im rechtwinkligen Dreieck \\(ABC\\).'], [100, 'Das ist \\(\\overline{AC}^2\\). Zieh noch die Wurzel.']], tipp: 'Im Boden: Dreieck \\(ABC\\) mit dem rechten Winkel bei \\(B\\).' },
                { name: 'AG', label: '\\(\\overline{AG} \\approx\\)', einheit: 'cm', soll: 11.18, fehler: [[19, 'Das ist der Weg über drei Kanten. Die Diagonale ist der direkte Weg.'], [15, 'Addiert? \\(AG\\) ist die Hypotenuse im Dreieck \\(ACG\\).'], [9.43, 'Das ist \\(\\sqrt{8^2 + 5^2}\\), die Diagonale der Frontfläche. Die Katheten des Hilfsdreiecks sind \\(AC\\) und \\(CG\\).'], [125, 'Das ist \\(\\overline{AG}^2\\). Zieh noch die Wurzel.'], [10, 'Das ist die Bodendiagonale. Für \\(AG\\) kommt die Höhe dazu.']], tipp: 'Dreieck \\(ACG\\): Katheten \\(AC\\) und \\(CG\\).' }],
        loesung: '\\(\\overline{AG} = \\sqrt{10^2 + 5^2} = \\sqrt{125} \\approx 11.18\\,\\text{cm}\\) — oder in einem Schritt \\(\\sqrt{8^2 + 6^2 + 5^2}\\).' },
      { text: 'Jetzt eine andere Ebene: Getönt ist die Frontfläche \\(ABFE\\). Die Raumdiagonale \\(AG\\) (dick) trifft sie in \\(A\\). Tipp die <b>senkrechte Projektion</b> von \\(AG\\) in die Frontfläche an.', zeile: 'Welcher Punkt der Frontfläche liegt senkrecht vor \\(G\\)?', bezug: ['AG'], ebene: 'ABFE', dreieck: 'AFG',
        wahl: { kand: ['AF', 'AB', 'AC', 'FG'], richtig: 'AF', gut: 'Die Kante \\(FG\\) steht senkrecht auf der Frontfläche: \\(F\\) ist der Fusspunkt des Lots von \\(G\\). Die Projektion von \\(AG\\) ist darum \\(AF\\), und das Hilfsdreieck \\(AFG\\) hat den rechten Winkel bei \\(F\\).',
          rueck: { AB: '\\(AB\\) liegt in der Frontfläche, aber der Punkt senkrecht vor \\(G\\) liegt nicht auf \\(AB\\). Von \\(G\\) führt die Kante \\(GF\\) senkrecht zur Frontfläche.', AC: '\\(AC\\) ist die Projektion von \\(AG\\) in den <b>Boden</b>. Gefragt ist die Frontfläche.', FG: '\\(FG\\) ist das Lot von \\(G\\) auf die Frontfläche. Die Projektion verbindet \\(A\\) mit dem Fusspunkt dieses Lots.' } } },
      { text: 'Höhe \\(c = 9\\,\\text{cm}\\). Wie gross ist der Winkel \\(\\varphi\\) zwischen der Raumdiagonale \\(AG\\) und der Bodenebene?', setup: function(s){ s.setze({ c: 9 }); s.sperre('c'); }, winkel: true, zeile: 'gegeben \\(\\overline{AC} = 10\\,\\text{cm}\\), \\(c = 9\\,\\text{cm}\\); \\(AC\\) ist die senkrechte Projektion von \\(AG\\) in den Boden',
        frage: [{ name: 'phi', label: '\\(\\varphi \\approx\\)', einheit: '°', soll: 41.99, fehler: [[48.01, 'Das ist der Winkel bei \\(G\\), zwischen der Diagonale und der Kante \\(CG\\). Gefragt ist der Winkel bei \\(A\\), zwischen \\(AG\\) und \\(AC\\).'], [53.51, 'Das ist der Winkel zwischen \\(AG\\) und der Kante \\(AB\\). Der Winkel zur Ebene wird zur Projektion \\(AC\\) gemessen.'], [48.37, 'Mit \\(8\\,\\text{cm}\\) gerechnet? Die Ankathete ist die Projektion \\(AC\\), nicht die Kante \\(AB\\).'], [0.73, 'Das ist der Winkel in Radiant. Steht in der Kopfzeile des Rechners RAD statt DEG?']], tipp: 'Im Dreieck \\(ACG\\): Gegenkathete \\(CG\\), Ankathete \\(AC\\).' }],
        loesung: '\\(\\tan\\varphi = \\tfrac{9}{10}\\), \\(\\varphi \\approx 41.99°\\).' },
      { text: 'Stell die Höhe so ein, dass die Raumdiagonale den Boden unter \\(45°\\) trifft.', verdeckt: ['x'], winkel: true, zeile: 'gegeben \\(\\overline{AC} = 10\\,\\text{cm}\\); gesucht die Höhe \\(c\\) für \\(\\varphi = 45°\\)',
        probe: { c: 10 }, ziel: function(w){ return w.c === 10; }, loesung: '\\(\\tan 45° = 1\\): Die Höhe ist so gross wie die Bodendiagonale, \\(c = 10\\,\\text{cm}\\) — nicht so gross wie eine Bodenkante.' },
      { text: 'Höhe \\(c = 11\\,\\text{cm}\\). Jetzt die Flächendiagonale \\(BG\\) (dick): Wie gross ist ihr Winkel zur Bodenebene? Überleg zuerst, welche Strecke ihre Projektion in den Boden ist.', setup: function(s){ s.setze({ c: 11 }); s.sperre('c'); }, bezug: ['BG'], dreieck: 'BCG', winkel: true,
        zeile: 'gegeben \\(8\\,\\text{cm}\\), \\(6\\,\\text{cm}\\), \\(c = 11\\,\\text{cm}\\); gesucht der Winkel zwischen \\(BG\\) und dem Boden',
        frage: [{ name: 'phi', label: '\\(\\varphi \\approx\\)', einheit: '°', soll: 61.39, fehler: [[28.61, 'Das ist der Winkel bei \\(G\\). Gefragt ist der Winkel bei \\(B\\), zwischen \\(BG\\) und der Projektion \\(BC\\).'], [53.97, 'Mit \\(8\\,\\text{cm}\\) gerechnet? Die Projektion von \\(BG\\) in den Boden ist \\(BC\\), \\(6\\,\\text{cm}\\) lang.'], [47.73, 'Das ist der Winkel der Raumdiagonale \\(AG\\). Die Projektion von \\(BG\\) ist \\(BC\\), nicht \\(AC\\).'], [1.07, 'Das ist der Winkel in Radiant. Steht in der Kopfzeile des Rechners RAD statt DEG?']], tipp: 'Der Punkt \\(G\\) liegt senkrecht über \\(C\\): Die Projektion von \\(BG\\) ist \\(BC\\).' }],
        loesung: '\\(\\tan\\varphi = \\tfrac{11}{6}\\), \\(\\varphi \\approx 61.39°\\). Die Flächendiagonale steigt steiler als die Raumdiagonale: gleiche Höhe, kürzere Projektion.' }
    ]
  });

  /* ---------- Kapitel 4: Winkel zwischen zwei Ebenen ----------
     Eigene Figur (keine Animation der Themenseite): gerade quadratische Pyramide ABCDS, Grundkante 6 cm, Höhe h (Regler,
     2 … 10 cm), M Mittelpunkt der Grundfläche, N Mitte von BC. Die Leiste lässt Schnittgerade und die beiden Senkrechten
     antippen und die Winkel berechnen; der Vergleich «Seitenfläche gegen Seitenkante» ist der typische Fehler.
     Startwerte: h = 6, Ansicht 30°. Hilfsdreieck MNS orange getönt. */
  arbeitsbereich('sim4', {
    fenster: { w: 560, h: 460, x0: -7.4, x1: 7.4, y0: -6.5, karo: false },
    zeichnen: function(F, w, k){
      var a = k.aufgabe || {}, S = Sicht(w.az, w.el), Q = Pyramide(6, w.h, -4.9), p = koerper(F, S, Q), P = { A: Q.P.A, B: Q.P.B, C: Q.P.C, D: Q.P.D, S: Q.P.S, M: Q.Z.M, N: Q.Z.N };
      var offen = !a.frage && !a.wahl && !a.verdeckt, dr = a.dreieck || 'MNS';
      if (a.ebene) F.vieleck(a.ebene.split('').map(function(c){ return p[c]; }), 'r-ebene');
      if (a.dreieck !== false && (!a.wahl || w.richtig)){
        F.vieleck(dr.split('').map(function(c){ return p[c]; }), 'r-hilfsdreieck');
        raumRechts(F, S, P.M, P[dr[1]], P.S, 0.5, 'hilfe');
        if (offen || w.richtig || a.winkel) raumWinkel(F, S, P[dr[1]], P.M, P.S, 1.2, 'w-a', (offen || w.richtig) ? 'φ' : '?', 'winkel');
      }
      F.strecke(p.M, p.S, 'hoehe');
      (a.bezug || []).forEach(function(id){ F.strecke(p[id[0]], p[id[1]], 'bezug'); });
      kandidaten(F, p, a, w, k);
      F.punkt(p.M); F.punkt(p.N);
      ecken(F, p);
      F.text(p.M, 'M', 'ecke', -10, 13); F.text(p.N, 'N', 'ecke', 13, 9);
      F.text(mitte(p.A, p.B), '6', 'mass gross', -4, 15);
      /* Höhenangabe auf der Seite der Höhe, auf der keine Linie durch die Schrift läuft */
      var hm = mitte(p.M, p.S), ho = [p.M[0] + (p.S[0] - p.M[0]) * 0.72, p.M[1] + (p.S[1] - p.M[1]) * 0.72], hu = [p.M[0] + (p.S[0] - p.M[0]) * 0.3, p.M[1] + (p.S[1] - p.M[1]) * 0.3];
      var hw = F.frei([[hm, -7, 4, 'end'], [hm, 7, 4, 'start'], [ho, -7, 4, 'end'], [ho, 7, 4, 'start'], [hu, -7, 4, 'end'], [hu, 7, 4, 'start']], 46, 'hoehe');
      F.text(hw[0], 'h = ' + z(w.h), 'mass gross', hw[1], hw[2], hw[3]);
      if (a.zeile) return a.zeile;
      return 'Grundkante \\(6\\,\\text{cm}\\), \\(\\overline{MN} = 3\\,\\text{cm}\\), Höhe \\(h = ' + z(w.h) + '\\,\\text{cm}\\)' + (offen ? ', Seitenhöhe \\(\\overline{NS} ' + zz(Math.hypot(3, w.h)) + '\\,\\text{cm}\\), Neigung der Seitenfläche \\(\\varphi ' + zz(atanG(w.h / 3)) + '°\\)' : '');
    },
    aufgaben: [
      { text: 'Gesucht ist der Winkel zwischen der Seitenfläche \\(BCS\\) (getönt) und der Grundfläche. Tipp zuerst die <b>Schnittgerade</b> der beiden Ebenen an.', ebene: 'BCS', dreieck: false, zeile: 'Pyramide \\(ABCDS\\): \\(M\\) ist der Mittelpunkt der Grundfläche, \\(N\\) die Mitte von \\(BC\\).',
        wahl: { kand: ['BC', 'BS', 'AB', 'CD'], richtig: 'BC', gut: '\\(B\\) und \\(C\\) liegen in beiden Ebenen, also auch die ganze Gerade \\(BC\\).',
          rueck: { BS: '\\(BS\\) liegt in der Seitenfläche, aber nur \\(B\\) liegt in der Grundfläche.', AB: '\\(AB\\) liegt in der Grundfläche, aber \\(A\\) liegt nicht in der Seitenfläche \\(BCS\\).', CD: '\\(CD\\) liegt in der Grundfläche, aber \\(D\\) liegt nicht in der Seitenfläche \\(BCS\\).' } } },
      { text: 'Schnittgerade ist \\(BC\\) (dick). Tipp die Strecke an, die <b>in der Seitenfläche</b> \\(BCS\\) liegt und <b>senkrecht auf \\(BC\\)</b> steht.', ebene: 'BCS', bezug: ['BC'], dreieck: false, zeile: 'gesucht: der Schenkel des Winkels in der Seitenfläche',
        wahl: { kand: ['NS', 'BS', 'MS', 'CS'], richtig: 'NS', gut: 'Das Dreieck \\(BCS\\) ist gleichschenklig: Die Strecke von der Spitze zur Mitte \\(N\\) der Basis steht senkrecht auf \\(BC\\). \\(NS\\) heisst Seitenhöhe. In der Grundfläche steht \\(MN\\) senkrecht auf \\(BC\\) — der Winkel liegt bei \\(N\\).',
          rueck: { BS: '\\(BS\\) liegt in der Seitenfläche, trifft \\(BC\\) aber schräg: Im gleichschenkligen Dreieck \\(BCS\\) ist der Winkel bei \\(B\\) kein rechter.', CS: '\\(CS\\) liegt in der Seitenfläche, trifft \\(BC\\) aber schräg: Im gleichschenkligen Dreieck \\(BCS\\) ist der Winkel bei \\(C\\) kein rechter.', MS: 'Die Höhe \\(MS\\) liegt nicht in der Seitenfläche, und sie trifft \\(BC\\) gar nicht.' } } },
      { text: 'Höhe \\(h = 5\\,\\text{cm}\\). Wie gross ist der Winkel \\(\\varphi\\) zwischen der Seitenfläche und der Grundfläche?', setup: function(s){ s.setze({ h: 5 }); s.sperre('h'); }, winkel: true, zeile: 'Hilfsdreieck \\(MNS\\), rechter Winkel bei \\(M\\): \\(\\overline{MN} = 3\\,\\text{cm}\\), \\(h = 5\\,\\text{cm}\\)',
        frage: [{ name: 'phi', label: '\\(\\varphi \\approx\\)', einheit: '°', soll: 59.04, fehler: [[49.68, 'Das ist der Winkel der Seiten<b>kante</b> \\(BS\\) gegen die Grundfläche. Der Winkel zwischen den Ebenen liegt bei \\(N\\), im Dreieck \\(MNS\\).'], [30.96, 'Das ist der Winkel bei \\(S\\). Gefragt ist der Winkel bei \\(N\\), zwischen \\(NM\\) und \\(NS\\).'], [39.81, 'Mit \\(6\\,\\text{cm}\\) gerechnet? Von der Mitte \\(M\\) bis zur Kante ist es die halbe Grundkante.'], [1.03, 'Das ist der Winkel in Radiant. Steht in der Kopfzeile des Rechners RAD statt DEG?']], tipp: 'Im Dreieck \\(MNS\\): Gegenkathete \\(MS = h\\), Ankathete \\(MN\\).' }],
        loesung: '\\(\\tan\\varphi = \\tfrac{5}{3}\\), \\(\\varphi \\approx 59.04°\\).' },
      { text: 'Stell die Höhe so ein, dass die Seitenflächen um \\(45°\\) gegen die Grundfläche geneigt sind.', verdeckt: ['x'], winkel: true, zeile: 'gegeben \\(\\overline{MN} = 3\\,\\text{cm}\\); gesucht die Höhe \\(h\\) für \\(\\varphi = 45°\\)',
        probe: { h: 3 }, ziel: function(w){ return w.h === 3; }, loesung: '\\(\\tan 45° = 1\\): \\(h = \\overline{MN} = 3\\,\\text{cm}\\), die halbe Grundkante.' },
      { text: 'Höhe \\(h = 8\\,\\text{cm}\\). Berechne die Seitenhöhe \\(NS\\) und die Seitenkante \\(BS\\).', setup: function(s){ s.setze({ h: 8, az: 70 }); s.sperre('h'); }, bezug: ['BS'], zeile: 'gegeben Grundkante \\(6\\,\\text{cm}\\), \\(h = 8\\,\\text{cm}\\)',
        frage: [{ name: 'NS', label: '\\(\\overline{NS} \\approx\\)', einheit: 'cm', soll: 8.54, fehler: [[9.06, 'Das ist die Seitenkante \\(BS\\). Die Seitenhöhe führt zur Mitte \\(N\\) der Grundkante.'], [10, 'Mit \\(6\\,\\text{cm}\\) gerechnet? \\(\\overline{MN}\\) ist die halbe Grundkante.'], [11, 'Addiert? \\(NS\\) ist die Hypotenuse im Dreieck \\(MNS\\).'], [73, 'Das ist \\(\\overline{NS}^2\\). Zieh noch die Wurzel.']], tipp: 'Dreieck \\(MNS\\): Katheten \\(3\\,\\text{cm}\\) und \\(8\\,\\text{cm}\\).' },
                { name: 'BS', label: '\\(\\overline{BS} \\approx\\)', einheit: 'cm', soll: 9.06, fehler: [[8.54, 'Das ist die Seitenhöhe \\(NS\\). Die Seitenkante führt zur Ecke \\(B\\).'], [10, 'Mit \\(6\\,\\text{cm}\\) gerechnet? Von \\(M\\) zur Ecke \\(B\\) ist es die halbe Diagonale des Quadrats.'], [82, 'Das ist \\(\\overline{BS}^2\\). Zieh noch die Wurzel.']], tipp: 'Dreieck \\(MBS\\): \\(\\overline{MB}\\) ist die halbe Diagonale des Quadrats, \\(3\\sqrt{2}\\,\\text{cm}\\). Oder Dreieck \\(BNS\\) mit \\(\\overline{BN} = 3\\,\\text{cm}\\).' }],
        loesung: '\\(\\overline{NS} = \\sqrt{3^2 + 8^2} = \\sqrt{73} \\approx 8.54\\,\\text{cm}\\); \\(\\overline{BS} = \\sqrt{18 + 8^2} = \\sqrt{82} \\approx 9.06\\,\\text{cm}\\). Die Seitenkante ist länger als die Seitenhöhe.' },
      { text: 'Höhe \\(h = 7\\,\\text{cm}\\). Wie gross ist der Winkel zwischen der Seiten<b>kante</b> \\(BS\\) (dick) und der Grundfläche? Die Projektion von \\(BS\\) in die Grundfläche ist \\(BM\\).', setup: function(s){ s.setze({ h: 7, az: 70 }); s.sperre('h'); }, bezug: ['BS'], dreieck: 'MBS', winkel: true,
        zeile: 'Hilfsdreieck \\(MBS\\), rechter Winkel bei \\(M\\): \\(\\overline{MB} = 3\\sqrt{2}\\,\\text{cm}\\), \\(h = 7\\,\\text{cm}\\)',
        frage: [{ name: 'phi', label: '\\(\\varphi \\approx\\)', einheit: '°', soll: 58.78, fehler: [[66.8, 'Das ist die Neigung der Seiten<b>fläche</b> (mit \\(\\overline{MN} = 3\\,\\text{cm}\\)). Zur Ecke \\(B\\) ist es weiter: \\(\\overline{MB} = 3\\sqrt{2}\\,\\text{cm}\\).'], [31.22, 'Das ist der Winkel bei \\(S\\). Gefragt ist der Winkel bei \\(B\\), zwischen \\(BS\\) und \\(BM\\).'], [49.4, 'Mit \\(6\\,\\text{cm}\\) gerechnet? \\(\\overline{MB}\\) ist die halbe Diagonale des Quadrats.'], [1.03, 'Das ist der Winkel in Radiant. Steht in der Kopfzeile des Rechners RAD statt DEG?']], tipp: 'Im Dreieck \\(MBS\\): Gegenkathete \\(h\\), Ankathete \\(\\overline{MB} = 3\\sqrt{2}\\,\\text{cm}\\).' }],
        loesung: '\\(\\tan\\varphi = \\tfrac{7}{3\\sqrt{2}}\\), \\(\\varphi \\approx 58.78°\\). Die Kante ist flacher als die Fläche (\\(\\approx 66.80°\\)): gleiche Höhe, längere Projektion.' }
    ]
  });

  /* ---------- Kapitel 5: Plausibilität im Raum ----------
     Eigene Figur: Kiste 4 m × 3 m × c (Regler «Höhe c», 1 … 8 m, Schritt 0.5), Raumdiagonale AG und ihr Winkel φ zum
     Boden. Die Leiste verlangt Schranken und Grenzfälle, bevor gerechnet wird. Bodendiagonale 5 m. Startwert c = 4. */
  arbeitsbereich('sim5', {
    fenster: { w: 560, h: 460, x0: -6.6, x1: 6.6, y0: -5.45, karo: false },
    zeichnen: function(F, w, k){
      /* flache Kisten grösser zeichnen (stufenlos, Faktor 1 … 1.75): Bei c = 1 füllte die Kiste sonst einen Fünftel des Bilds */
      var kz = Math.max(1, Math.min(1.75, 8.5 / (w.c + 3.5)));
      var a = k.aufgabe || {}, S = Sicht(w.az, w.el), Q = Quader(4 * kz, 3 * kz, w.c * kz, true), p = koerper(F, S, Q), P = Q.P;
      var d = Math.sqrt(25 + w.c * w.c), offen = !a.frage && !a.verdeckt;
      F.vieleck([p.A, p.C, p.G], 'r-hilfsdreieck');
      raumRechts(F, S, P.C, P.A, P.G, 0.3, 'hilfe');
      raumWinkel(F, S, P.A, P.C, P.G, 0.9, 'w-a', (offen || w.richtig) ? 'φ' : '?', 'winkel');
      F.strecke(p.A, p.G, 'bezug');
      ecken(F, p);
      F.text(mitte(p.A, p.B), '4', 'mass gross', -4, 15); F.text(mitte(p.B, p.C), '3', 'mass gross', 12, 12); F.text(mitte(p.C, p.G), z(w.c), 'mass gross', 12, 4);
      if (a.zeile) return a.zeile;
      return 'Bodendiagonale \\(\\overline{AC} = 5\\,\\text{m}\\), Höhe \\(c = ' + z(w.c) + '\\,\\text{m}\\)' + (offen ? ', Raumdiagonale \\(d ' + zz(d) + '\\,\\text{m}\\), \\(\\varphi ' + zz(atanG(w.c / 5)) + '°\\)' : '');
    },
    aufgaben: [
      { text: 'Eine Kiste, \\(4\\,\\text{m}\\) breit und \\(3\\,\\text{m}\\) tief. Überleg zuerst: Ab welcher Höhe ist der Winkel \\(\\varphi\\) zwischen Raumdiagonale und Boden grösser als \\(45°\\)? Stell dann eine solche Höhe ein.', verdeckt: ['x'], zeile: 'Bodendiagonale \\(\\overline{AC} = \\sqrt{4^2 + 3^2} = 5\\,\\text{m}\\)',
        probe: { c: 6 }, ziel: function(w){ return w.c > 5; }, loesung: 'Bei \\(45°\\) ist die Höhe so gross wie die Bodendiagonale, \\(5\\,\\text{m}\\). Jede grössere Höhe gibt einen grösseren Winkel. Höher als die längste Kante (\\(4\\,\\text{m}\\)) reicht nicht.' },
      { text: 'Höhe \\(c = 3\\,\\text{m}\\). Noch ohne Wurzel: Zwischen welchen Schranken liegt die Raumdiagonale \\(d\\)? Nimm die engsten, die das Hilfsdreieck \\(ACG\\) liefert.', setup: function(s){ s.setze({ c: 3 }); s.sperre('c'); }, zeile: 'Hilfsdreieck \\(ACG\\): Katheten \\(\\overline{AC} = 5\\,\\text{m}\\) und \\(c = 3\\,\\text{m}\\)',
        frage: [{ name: 'unten', label: 'mehr als', einheit: 'm', soll: 5, tol: 0.01, fehler: [[4, 'Stimmt, aber es geht enger: \\(d\\) ist die Hypotenuse im Dreieck \\(ACG\\) und länger als dessen längere Kathete.'], [3, 'Stimmt, aber es geht enger: \\(d\\) ist länger als jede Kathete des Dreiecks \\(ACG\\).'], [8, 'Das ist die obere Schranke.']], tipp: 'Die Hypotenuse ist länger als jede Kathete.' },
                { name: 'oben', label: 'und weniger als', einheit: 'm', soll: 8, tol: 0.01, fehler: [[10, 'Stimmt, aber es geht enger: Der Umweg über \\(C\\) ist kürzer als der Weg über drei Kanten.'], [5, 'Das ist die untere Schranke.']], tipp: 'Der direkte Weg von \\(A\\) nach \\(G\\) ist kürzer als der Umweg über \\(C\\).' }],
        loesung: '\\(5 \\lt d \\lt 5 + 3 = 8\\). Gerechnet: \\(d = \\sqrt{34} \\approx 5.83\\,\\text{m}\\).' },
      { text: 'Höhe \\(c = 7\\,\\text{m}\\). Für die Raumdiagonale stehen drei Resultate zur Wahl: (1) \\(6.4\\,\\text{m}\\), (2) \\(8.6\\,\\text{m}\\), (3) \\(14.2\\,\\text{m}\\). Welches ist plausibel?', setup: function(s){ s.setze({ c: 7 }); s.sperre('c'); }, zeile: 'gegeben \\(4\\,\\text{m}\\), \\(3\\,\\text{m}\\), \\(c = 7\\,\\text{m}\\)',
        frage: [{ name: 'Nummer', label: 'Resultat Nummer', einheit: '', soll: 2, tol: 0.01, fehler: [[1, 'Die Raumdiagonale ist länger als jede Kante. Vergleich mit der Höhe.'], [3, 'Vergleich mit dem Weg von \\(A\\) nach \\(G\\) über drei Kanten.']], tipp: 'Gib 1, 2 oder 3 ein.' }],
        loesung: '\\(6.4\\,\\text{m}\\) wäre kürzer als die Höhe \\(7\\,\\text{m}\\); \\(14.2\\,\\text{m}\\) wäre länger als der Kantenweg \\(4 + 3 + 7 = 14\\,\\text{m}\\). Nachgerechnet: \\(\\sqrt{74} \\approx 8.60\\,\\text{m}\\).' },
      { text: 'Mach die Kiste so flach wie möglich und beobachte den Winkel.',
        probe: { c: 1 }, ziel: function(w){ return w.c === 1; }, loesung: 'Je flacher die Kiste, desto kleiner \\(\\varphi\\). Im Grenzfall Höhe \\(0\\) liegt die Diagonale im Boden: \\(0°\\). Bei sehr grosser Höhe geht \\(\\varphi\\) gegen \\(90°\\).' },
      /* c = 1.2 liegt zwischen den Rasten des Reglers (Schritt 0.5): Die Zeile der Aufgabe davor kann das Resultat nicht nennen. */
      { text: 'Höhe \\(c = 1.2\\,\\text{m}\\). Jemand erhält für \\(\\varphi\\) den Wert \\(76.50°\\). Das Bild zeigt eine flache Kiste. Wie gross ist \\(\\varphi\\) wirklich?', setup: function(s){ s.setze({ c: 1 }); s.sperre('c'); }, fest: { c: 1.2 }, zeile: 'gegeben \\(\\overline{AC} = 5\\,\\text{m}\\), \\(c = 1.2\\,\\text{m}\\); berechnet: \\(76.50°\\) — plausibel?',
        frage: [{ name: 'phi', label: '\\(\\varphi \\approx\\)', einheit: '°', soll: 13.5, fehler: [[76.5, 'Das ist das angezweifelte Resultat. Bei einer flachen Kiste steigt die Diagonale kaum: \\(\\varphi\\) muss kleiner als \\(45°\\) sein.'], [16.7, 'Mit \\(4\\,\\text{m}\\) gerechnet? Die Ankathete ist die Bodendiagonale \\(AC\\).'], [0.24, 'Das ist der Winkel in Radiant. Steht in der Kopfzeile des Rechners RAD statt DEG?']], tipp: '\\(\\tan\\varphi\\) ist Höhe durch Bodendiagonale, nicht umgekehrt.' }],
        loesung: '\\(\\tan\\varphi = \\tfrac{1.2}{5}\\), \\(\\varphi \\approx 13.50°\\). \\(76.50°\\) ist der andere spitze Winkel des Hilfsdreiecks (Quotient verkehrt).' }
    ]
  });

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function r1(v){ return Math.round(v * 10) / 10; }
    function mischen(l){ l = l.slice(); for (var i = l.length - 1; i > 0; i--){ var j = Math.floor(Math.random() * (i + 1)), t = l[i]; l[i] = l[j]; l[j] = t; } return l; }
    function sortiert(l){ return l.slice().sort(function(a, b){ return a - b; }); }
    /* Strecken am Quader ABCDEFGH: 12 Kanten, 12 Flächendiagonalen, 4 Raumdiagonalen. Die Lage zweier Geraden und die
       Lage einer Geraden zu einer Ebene hängen nicht von den Kantenlängen ab; gerechnet wird am Quader 5 × 4 × 3. */
    var QB = Quader(5, 4, 3), ECK = 'ABCDEFGH'.split(''), STRECKEN = [], KANTEN = [], FDIAG = [], RDIAG = [];
    (function(){
      for (var i = 0; i < 8; i++) for (var j = i + 1; j < 8; j++){
        var u = v3(QB.P[ECK[i]], QB.P[ECK[j]]), n = (u[0] !== 0) + (u[1] !== 0) + (u[2] !== 0), id = ECK[i] + ECK[j];
        STRECKEN.push(id); (n === 1 ? KANTEN : n === 2 ? FDIAG : RDIAG).push(id);
      }
    })();
    function ri(id){ return v3(QB.P[id[0]], QB.P[id[1]]); }
    /* Lage zweier Geraden: 'parallel', 'schneidend' oder 'windschief' */
    function lageGG(s, t){
      var n = kreuz(ri(s), ri(t));
      if (norm3(n) < 1e-9) return 'parallel';
      return Math.abs(skal(v3(QB.P[s[0]], QB.P[t[0]]), n)) < 1e-9 ? 'schneidend' : 'windschief';
    }
    /* Ebenen: sechs Flächen und sechs Diagonalebenen, je mit vier Ecken (im Umlauf) und Namen */
    var EBENEN = [['ABCD', 'Bodenebene'], ['EFGH', 'Deckfläche'], ['ABFE', 'Frontfläche'], ['BCGF', 'rechte Seitenfläche', 'rechten Seitenfläche'], ['DCGH', 'Rückwand'], ['ADHE', 'linke Seitenfläche', 'linken Seitenfläche'],
      ['ABGH', 'Ebene'], ['DCFE', 'Ebene'], ['BCHE', 'Ebene'], ['ADGF', 'Ebene'], ['ACGE', 'Ebene'], ['BDHF', 'Ebene']];
    EBENEN.forEach(function(e){ if (!e[2]) e[2] = e[1]; });   // [Ecken, Name im Akkusativ, Name im Dativ]
    function normale(e){ return kreuz(v3(QB.P[e[0]], QB.P[e[1]]), v3(QB.P[e[0]], QB.P[e[2]])); }
    function inEbene(e, pkt){ return Math.abs(skal(normale(e), v3(QB.P[e[0]], QB.P[pkt]))) < 1e-9; }
    function lageGE(s, e){
      if (Math.abs(skal(normale(e), ri(s))) > 1e-9) return 'durchstösst die Ebene';
      return inEbene(e, s[0]) ? 'liegt in der Ebene' : 'ist parallel zur Ebene';
    }
    var PAARE = { schneidend: [], parallel: [], windschief: [] }, GE = { 'liegt in der Ebene': [], 'ist parallel zur Ebene': [], 'durchstösst die Ebene': [] };
    STRECKEN.forEach(function(s, i){ STRECKEN.forEach(function(t, j){ if (j > i) PAARE[lageGG(s, t)].push([s, t]); });
      EBENEN.forEach(function(e){ GE[lageGE(s, e[0])].push([s, e]); }); });
    /* Ansicht für die Figuren der Übungen */
    var SICHTEN = [['s', 45, 0.5], ['s', 60, 0.5], ['o', 20], ['o', 35], ['o', 55], ['o', 70]];
    function sichtVon(q){ return q[0] === 's' ? Schraeg(q[1], q[2]) : Sicht(q[1]); }
    function quaderBild(svg, sicht, dims){
      var S = sichtVon(sicht), Q = Quader(dims[0], dims[1], dims[2], true), pp = [], k, x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
      for (k in Q.P){ var q = S.p(Q.P[k]); x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }
      var br = Math.max(x1 - x0, (y1 - y0) * 300 / 210) * 1.36, mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
      var F = Flaeche(svg, { w: 300, h: 210, x0: mx - br / 2, x1: mx + br / 2, y0: my - br * 210 / 300 / 2, karo: false });
      return { F: F, S: S, Q: Q, p: null };
    }
    function mittePkt(p, id){ return mitte(p[id[0]], p[id[1]]); }
    /* Bildregel für die Übungsbilder: Das Bild wird in der gewürfelten Ansicht gezeichnet; läuft darin eine Strecke näher
       als 8 px an einer fremden Ecke vorbei oder ist die getönte Ebene schmaler als 12 px, kommt die nächste Ansicht der
       Liste dran. Passt keine, bleibt die beste. svg.__mass hält das Ergebnis (Prüfwerkzeug). */
    function bildFrei(svg, sichten, bauen, malen){
      var best = null, bw = -1, i, B, m, wert;
      function eins(si){ while (svg.firstChild) svg.removeChild(svg.firstChild); B = bauen(si); malen(B); m = bildMass(B.F);
        svg.__mass = m; svg.__sicht = si; return Math.min(m.ecke / ECKE_MIN, m.flaeche / FLAECHE_MIN); }
      for (i = 0; i < sichten.length; i++){ wert = eins(sichten[i]); if (wert >= 1) return; if (wert > bw){ bw = wert; best = sichten[i]; } }
      eins(best);
    }
    /* dieselbe Regel ohne Zeichnen, für die Auswahl beim Würfeln: kleinster Abstand (in Pixeln des Übungsbilds) einer
       fremden Ecke von den zwölf Kanten und den Strecken segs */
    function engRein(sicht, dims, segs){
      var S = sichtVon(sicht), Q = Quader(dims[0], dims[1], dims[2], true), p = {}, k, x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9, m = 1e9;
      for (k in Q.P){ p[k] = S.p(Q.P[k]); x0 = Math.min(x0, p[k][0]); x1 = Math.max(x1, p[k][0]); y0 = Math.min(y0, p[k][1]); y1 = Math.max(y1, p[k][1]); }
      var px = 300 / (Math.max(x1 - x0, (y1 - y0) * 300 / 210) * 1.36);
      KANTEN.concat(segs).forEach(function(id){ for (k in p) if (id.indexOf(k) < 0) m = Math.min(m, abstPx(p[k], [p[id[0]][0], p[id[0]][1], p[id[1]][0], p[id[1]][1]]) * px); });
      return m;
    }
    function sichtenAb(erste, liste){ return [erste].concat(mischen((liste || SICHTEN).filter(function(q){ return q !== erste; }))); }
    function quaderFrei(svg, A, dims, malen, liste){ bildFrei(svg, sichtenAb(A.sicht, liste), function(si){ return quaderBild(svg, si, dims); }, malen); }

    /* Feste Aufgaben, die eine Zufallsübung nicht treffen darf (HOWTO §15): Clips · Arbeitsbereiche · Kapitelaufgaben ·
       Gesamttest · Beispiele und Aufgaben der Themenseite 4.1 · Gesamttests der vorausgesetzten Leitprogramme. Je Typ und
       Variante ein eigener Schlüssel; die Liste führt scripts/lp/raumgeometrie-grundlagen/README.md («Feste Aufgaben»),
       pruef-sperre.mjs prüft sie mit 20 000 Würfen je Typ. */
    var SPERRE = [];
    function perm(l){ if (l.length < 2) return [l]; var aus = []; l.forEach(function(x, i){ perm(l.slice(0, i).concat(l.slice(i + 1))).forEach(function(r){ aus.push([x].concat(r)); }); }); return aus; }
    /* Quader, die in festen Aufgaben vorkommen (Kanten sortiert): für jede Rechenübung in jeder Variante gesperrt */
    var FESTQ = [[3, 4, 6], [6, 7, 8], [5, 6, 8], [6, 8, 9], [3, 4, 12], [3, 3, 4], [3, 4, 7], [1.5, 3, 4], [2, 3, 4], [3, 7, 8], [3, 4, 5], [4, 5, 7], [4, 6, 8], [6, 8, 10], [6, 6, 8],
      [2, 6, 9], [5, 5, 5], [4, 4, 4], [6, 6, 6], [4, 4, 2], [5, 12, 9], [5, 9, 12], [2, 3, 6], [4, 6, 12], [2, 4, 4], [5, 10, 10], [6, 9, 12], [3, 5, 6], [4, 5, 20], [4, 12, 3],
      [4, 5, 8], [2, 4, 7], [1, 4, 8], [5, 12, 13], [0.8, 1, 1.6], [5, 6, 10], [8, 9, 12], [6, 8, 11], [1, 3, 4],
      [3, 4, 4], [1, 4, 4], [4, 4, 8], [4, 4, 5], [3, 3, 3], [7, 7, 7], [8, 8, 8], [9, 9, 9], [10, 10, 10], [11, 11, 11], [12, 12, 12], [2, 2, 2]].map(function(q){ return sortiert(q).join('|'); })
      .filter(function(q, i, l){ return l.indexOf(q) === i; });
    FESTQ.forEach(function(q){ ['d', 'c'].forEach(function(a){ SPERRE.push('rd|' + a + '|' + q); });
      ['rd', 'fd', 'front'].forEach(function(a){ SPERRE.push('wg|' + a + '|' + q); });
      SPERRE.push('ew|quader|' + q, 'pr|diag|' + q, 'pr|winkel|' + q, 'sr|k|' + q, 'w45|' + q); });
    [4, 5, 6].forEach(function(a){ SPERRE.push('rd|w|' + a); });
    /* Pyramiden (Grundkante|Höhe) und Dächer (Breite|Firsthöhe) der festen Aufgaben */
    ['6|4', '6|5', '6|8', '6|7', '6|3', '8|3', '10|12', '8|6', '4|6', '10|6', '12|8', '6|9', '6|6', '8|4', '10|5', '230|146', '10|8', '14|5', '8|5', '14|10', '8|10'].forEach(function(q){ SPERRE.push('wg|pyr|' + q, 'ew|pyr|' + q, 'pr|pyr|' + q); });
    ['8|4|45', '10|5|45', '6|3|45', '12|6|60', '8|4|60', '10|5|60'].forEach(function(q){ SPERRE.push('ew|pyrh|' + q); });
    ['6|1.5', '10|3.2', '9.6|3.6', '9|2.4', '8|3', '12|2.5', '16|6', '24|5', '7|2', '10|2.5', '8|2.5', '14|5', '8|5'].forEach(function(q){ SPERRE.push('ew|dach|' + q); });
    /* Schrägbild-Längen: bl|Art|Länge|q */
    ['bild|4|0.5', 'bild|4|0.75', 'bild|6|0.5', 'bild|6|0.33', 'bild|8|0.5', 'bild|5|0.5', 'bild|9|0.33', 'bild|4|0.25', 'bild|10|0.5', 'wahr|2|0.33', 'wahr|3|0.5', 'wahr|2|0.5', 'wahr|2.5|0.5', 'wahr|3|0.33', 'wahr|4|0.5',
      'q|4|3', 'q|4|2', 'q|6|3', 'q|8|2', 'q|10|4', 'front|6|0.5', 'front|3|0.5', 'front|8|0.5', 'front|4|0.5', 'front|5|0.5', 'front|7|0.5', 'front|10|0.5'].forEach(function(q){ SPERRE.push('bl|' + q); });
    /* wahre Länge antippen: Arbeitsbereich 1 (AF, BC, AC, BG), Kontrollclip (EF | FG | EG), Aufgabe 1b, Gesamttest G1 */
    [['AF', 'BC', 'AC'], ['AF', 'BC', 'BG'], ['AF', 'AC', 'BG'], ['EF', 'FG', 'EG'], ['BF', 'BC', 'BG'], ['CH', 'AD', 'AG'], ['DG', 'FG', 'AC']].forEach(function(t){ perm(t).forEach(function(r){ SPERRE.push('wl|' + r.join('|')); }); });
    /* Lage zweier Geraden (Paar sortiert) und Gerade–Ebene */
    ['AB|CG', 'AB|CD', 'AB|EF', 'AB|BF', 'AG|CG', 'AG|BF', 'AG|CD', 'AG|EH', 'AC|BF', 'AB|GH', 'AD|BC', 'AE|CG', 'AC|BD', 'AC|EG', 'AC|FH', 'AG|BH', 'BG|EH', 'AF|CH', 'AF|DG', 'BC|EF', 'AD|FG',
      'AH|BG', 'BD|FH', 'CE|DF', 'AB|FG', 'AE|FG', 'BG|DE', 'AC|DH', 'AG|DH', 'BF|EG', 'AG|BD', 'BC|EH', 'AF|BE', 'AB|DH', 'AH|CF', 'BE|CH', 'AE|BF', 'AD|EG', 'AG|CE', 'BH|DF', 'AD|EF', 'BF|DH', 'CG|EF', 'BH|CG', 'EF|FG', 'EF|GH', 'AD|BF'].forEach(function(q){ SPERRE.push('lg|' + q); });
    ['FH|ABCD', 'AC|ABCD', 'AG|ABCD', 'BF|ABCD', 'EG|ABCD', 'EF|ABCD', 'AB|ABGH', 'GH|ABGH', 'BG|ABGH', 'AC|ABGH', 'CD|ABGH', 'AG|ABGH', 'EG|ABGH', 'AE|BCGF', 'AG|BCGF', 'BG|BCGF', 'AG|ABFE', 'BH|ABCD', 'CG|ABFE', 'AD|BCGF',
      'DH|ABGH', 'EH|ABCD', 'BD|ACGE', 'BF|ACGE', 'AH|BCGF', 'DF|ABCD', 'AF|DCGH', 'CE|ABCD', 'CE|EFGH', 'EF|ABGH', 'AD|EFGH', 'FG|ABCD', 'AH|ABCD', 'CF|ABGH', 'DE|ABGH', 'BE|DCGH', 'DG|ABFE', 'AG|EFGH', 'CG|ABCD', 'DG|ABCD'].forEach(function(q){ SPERRE.push('le|' + q); });
    /* Projektion (Gerade|Ebene): jede Gerade, deren Projektion eine feste Aufgabe nennt */
    ['AG|ABCD', 'BG|ABCD', 'AG|ABFE', 'AG|BCGF', 'BH|ABCD', 'AF|ABCD', 'CE|ABCD', 'DF|ABCD', 'AG|ADHE', 'AG|EFGH', 'AH|ABCD', 'BH|ABFE', 'CF|ABCD', 'DG|ABCD', 'AG|DCGH', 'CE|ABFE', 'CE|BCGF', 'BE|ABCD', 'DE|ABCD', 'CH|ABCD'].forEach(function(q){ SPERRE.push('pj|' + q); });
    /* Schenkel des Ebenenwinkels: es|Körper|Schnittgerade */
    ['q|AB|ABCD|A', 'q|AB|ABCD|B', 'q|BC|ABCD|B', 'q|BC|ABCD|C', 'q|CD|ABCD|C', 'q|CD|ABCD|D', 'q|AB|ABFE|A', 'q|AB|ABFE|B', 'q|GH|EFGH|G', 'q|GH|EFGH|H', 'p|BC|B', 'p|BC|C', 'p|AB|A', 'p|AB|B'].forEach(function(q){ SPERRE.push('es|' + q); });
    /* Schranken mit gegebener Bodendiagonale: sr|e|Diagonale|Höhe */
    ['5|3', '13|5', '10|7', '5|7', '5|2', '10|5', '13|4', '10|9', '5|4', '13|9', '10|4', '15|8', '17|6'].forEach(function(q){ SPERRE.push('sr|e|' + q); });

    SPERRE = SPERRE.filter(function(q, i, l){ return l.indexOf(q) === i; });   // jeder Schlüssel einmal
    function gesperrt(T, A){ return T.schl && SPERRE.indexOf(T.schl(A)) >= 0; }
    function feld(A, f, e, soll, tipp, fehler, tol){
      if (stimmt(e[f], soll, tol)) return null;
      for (var j = 0; fehler && j < fehler.length; j++) if (!stimmt(fehler[j][0], soll, tol) && stimmt(e[f], fehler[j][0], tol)) return fehler[j][1];
      return nah(e[f], soll, tol) ? RUNDEN : tipp;
    }
    /* Gezielte Fehler für das Prüfwerkzeug: nur Werte, die sich vom Sollwert unterscheiden; gleiche Fehlwerte zählen einmal. */
    function fehlerListe(A, f, liste, tol){
      var aus = [], gesehen = [];
      liste.forEach(function(x){ var v = r2(x[0]);
        if (isFinite(v) && !stimmt(v, A.soll, tol) && Math.abs(v - A.soll) > 0.07 && !gesehen.some(function(g){ return stimmt(v, g, tol); })){
          gesehen.push(v); var o = {}; o[f] = String(v);
          var kw = String(x[1] || '').replace(/<[^>]+>/g, '').split('\\')[0].trim().slice(0, 24);
          aus.push([o, kw.length > 3 ? kw : null]); } });
      return aus;
    }
    function falschOhneSoll(A){ var gesehen = []; return A.falsch.filter(function(x){ var v = r2(x[0]);
      if (!isFinite(v) || Math.abs(v - A.soll) <= 0.07 || gesehen.some(function(g){ return stimmt(v, g); })) return false; gesehen.push(v); return true; }).map(function(x){ return [r2(x[0]), x[1]]; }); }
    function einh(box, A){ var e = box.querySelector('.ue-eingabe'); e.innerHTML = e.innerHTML.replace('{einh}', A.einh); }
    function andere(liste, wert){ return liste.filter(function(x){ return x !== wert; }); }
    var RADHINWEIS = 'Das ist der Winkel in Radiant. Steht in der Kopfzeile des Rechners RAD statt DEG?';
    var NUM = { fehler: function(A){ return fehlerListe(A, 'x', A.falsch); }, pruefen: function(A, e){ return feld(A, 'x', e, A.soll, A.tipp, falschOhneSoll(A)); } };

    var WL_SICHTEN = [['s', 30, 0.5], ['s', 45, 0.5], ['s', 60, 0.5]];
    var FREI = {};   // Paare, die keine feste Aufgabe belegt: Daraus würfeln die Lage-Übungen, damit jede Antwort gleich oft kommt
    function freie(name, quelle, schl){ if (!FREI[name]){ FREI[name] = {}; for (var k in quelle) FREI[name][k] = quelle[k].filter(function(x){ return SPERRE.indexOf(schl(x)) < 0; }); } return FREI[name]; }
    var TYPEN = {
      /* ── Kapitel 1 ── */
      /* Längen im Schrägbild: Tiefenkante mal q, Front unverkürzt, zurück zur wahren Länge, q bestimmen. */
      'bildlaenge': { felder: ['x'], muster: '{x} {einh}',
        schl: function(A){ return A.schl; }, eingabe: function(A){ return { x: String(A.soll) }; },
        neu: function(){
          var art = zufall(['bild', 'bild', 'wahr', 'wahr', 'front', 'q']), Q = zufall([[0.5, '\\tfrac{1}{2}'], [0.5, '0.5'], [1 / 3, '\\tfrac{1}{3}'], [0.75, '\\tfrac{3}{4}'], [0.25, '\\tfrac{1}{4}'], [2 / 3, '\\tfrac{2}{3}']]), q = Q[0], t, bl;
          var nenner = q === 0.5 ? 1 : q === 0.25 || q === 0.75 ? 4 : 3;
          if (art === 'bild'){ t = (q === 0.5 ? zufall([3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14]) : nenner * zufallG(1, 4));
            return { schl: 'bl|bild|' + t + '|' + r2(q), soll: r2(t * q), einh: 'cm', text: 'Ein Quader ist \\(' + t + '\\,\\text{cm}\\) tief. Sein Schrägbild hat den Verkürzungsfaktor \\(q = ' + Q[1] + '\\). Wie lang zeichnest du eine Tiefenkante?',
              falsch: [[t, 'Das ist die wahre Länge. In die Tiefe wird mit \\(q\\) verkürzt.'], [t / q, 'Geteilt statt multipliziert? Im Bild wird die Tiefenkante kürzer.']].concat(q === 0.5 ? [] : [[t * (1 - q), 'Das ist das Stück, das wegfällt. Gefragt ist, was bleibt.']]),
              tipp: 'Bildlänge = wahre Länge mal \\(q\\).', loes: t + ' \\cdot ' + Q[1] + ' = ' + r2(t * q) + '\\,\\text{cm}' }; }
          if (art === 'wahr'){ bl = q === 0.5 ? zufall([1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6]) : q === 0.25 ? zufall([1, 1.5, 2, 2.5]) : q === 0.75 ? zufall([3, 4.5, 6, 7.5]) : q < 0.5 ? zufall([1, 1.5, 2, 2.5, 3, 4]) : zufall([2, 3, 4, 5, 6]);
            return { schl: 'bl|wahr|' + bl + '|' + r2(q), soll: r2(bl / q), einh: 'cm', text: 'Im Schrägbild (\\(q = ' + Q[1] + '\\)) ist eine Tiefenkante \\(' + bl + '\\,\\text{cm}\\) lang gezeichnet. Wie lang ist die Kante in Wirklichkeit?',
              falsch: [[bl * q, 'Nochmals verkürzt? Die wahre Kante ist länger als ihr Bild.'], [bl, 'Das ist die Länge im Bild. Tiefenkanten sind in Wirklichkeit länger.']],
              tipp: 'Wahre Länge = Bildlänge durch \\(q\\).', loes: bl + ' : ' + Q[1] + ' = ' + r2(bl / q) + '\\,\\text{cm}' }; }
          if (art === 'front'){ t = zufall([3, 4, 5, 6, 7, 8, 9, 10, 12]); var was = zufall(['breit', 'hoch']);
            return { schl: 'bl|front|' + t + '|' + r2(q), soll: t, einh: 'cm', text: 'Ein Quader ist \\(' + t + '\\,\\text{cm}\\) ' + was + '. Sein Schrägbild hat den Verkürzungsfaktor \\(q = ' + Q[1] + '\\). Wie lang zeichnest du eine Kante der Frontfläche in dieser Richtung?',
              falsch: [[t * q, 'Verkürzt wird nur, was in die Tiefe läuft. Die Front liegt parallel zur Bildebene.'], [t / q, 'Die Front liegt parallel zur Bildebene. Was heisst das für ihre Längen?']],
              tipp: 'Die Frontfläche erscheint in wahrer Grösse.', loes: t + '\\,\\text{cm} \\text{ (unverkürzt)}' }; }
          var pq = zufall([[4, 1], [4, 3], [5, 2], [5, 3], [5, 4], [6, 1.5], [6, 4.5], [8, 6], [8, 4], [10, 2.5], [10, 6], [10, 7.5], [12, 3], [12, 9], [12, 6], [5, 1], [10, 8], [10, 5], [6, 3]]);
          return { schl: 'bl|q|' + pq[0] + '|' + pq[1], soll: r2(pq[1] / pq[0]), einh: '', text: 'Eine Kante ist in Wirklichkeit \\(' + pq[0] + '\\,\\text{cm}\\) tief. Im Schrägbild ist sie \\(' + pq[1] + '\\,\\text{cm}\\) lang. Wie gross ist der Verkürzungsfaktor \\(q\\)? (Dezimalzahl)',
            falsch: [[pq[0] / pq[1], 'Verkehrt herum: \\(q\\) ist kleiner als \\(1\\), denn das Bild ist kürzer.'], [pq[0] - pq[1], 'Das ist der Unterschied in Zentimetern. \\(q\\) ist ein Faktor: Bildlänge durch wahre Länge.']],
            tipp: '\\(q\\) = Bildlänge durch wahre Länge.', loes: 'q = ' + pq[1] + ' : ' + pq[0] + ' = ' + r2(pq[1] / pq[0]) }; },
        vorbereiten: einh, fehler: NUM.fehler, pruefen: NUM.pruefen, loesung: function(A){ return A.loes; } },

      /* Welche der drei nummerierten Strecken zeigt das Schrägbild in wahrer Länge? Wahr: alles parallel zur Bildebene
         (Kanten in Breite und Höhe, Diagonalen von Front und Rückwand). */
      'wahre-laenge': { felder: ['n'], muster: 'Strecke {n:1|2|3}',
        schl: function(A){ return 'wl|' + A.kand.join('|'); }, eingabe: function(A){ return { n: String(A.richtig) }; },
        neu: function(){
          function art(id){ var u = ri(id); return u[1] === 0 ? 'wahr' : (u[0] === 0 && u[2] === 0) ? 'tiefe' : 'schief'; }
          var sicht, dims = zufall([[5, 4, 3], [6, 4, 3], [4, 4, 4], [5, 5, 3], [7, 5, 4], [6, 5, 4]]), Q = Quader(dims[0], dims[1], dims[2], true), kand, ok;
          function m2(S, id){ return mitte(S.p(Q.P[id[0]]), S.p(Q.P[id[1]])); }
          /* Eine Strecke, die nicht parallel zur Bildebene liegt, kann im Bild zufällig ihre wahre Länge haben (Quader
             6 × 4 × 3, α = 60°: AC misst im Bild √52 wie am Körper). Solche Würfe fallen weg: In jeder der drei Ansichten,
             in denen das Bild erscheinen kann, weicht die Bildlänge jeder falschen Strecke um mindestens 5 % ab. */
          function fern(id){ var wahr = norm3(v3(Q.P[id[0]], Q.P[id[1]]));
            return WL_SICHTEN.every(function(si){ var S = sichtVon(si); return Math.abs(abst(S.p(Q.P[id[0]]), S.p(Q.P[id[1]])) - wahr) / wahr >= 0.05; }); }
          do {
            var w = zufall(STRECKEN.filter(function(s){ return art(s) === 'wahr'; })), f1 = zufall(STRECKEN.filter(function(s){ return art(s) === 'tiefe'; })), f2 = zufall(STRECKEN.filter(function(s){ return art(s) === 'schief'; }));
            if (Math.random() < 0.3) f1 = zufall(STRECKEN.filter(function(s){ return art(s) === 'schief' && s !== f2; }));
            kand = mischen([w, f1, f2]);
            ok = fern(f1) && fern(f2) && WL_SICHTEN.every(function(si){ var S = sichtVon(si);
              return abst(m2(S, kand[0]), m2(S, kand[1])) > 0.9 && abst(m2(S, kand[0]), m2(S, kand[2])) > 0.9 && abst(m2(S, kand[1]), m2(S, kand[2])) > 0.9; });
            sicht = mischen(WL_SICHTEN).filter(function(si){ return engRein(si, dims, kand) >= ECKE_MIN; })[0];   // eine Ansicht, in der keine Strecke durch eine fremde Ecke läuft
            ok = ok && !!sicht;
          } while (!ok);
          return { kand: kand, arten: kand.map(art), richtig: 1 + kand.map(art).indexOf('wahr'), sicht: sicht, dims: dims,
            text: 'Schrägbild eines Quaders. Welche der drei nummerierten Strecken zeigt das Bild <b>sicher in wahrer Länge</b>?' }; },
        zeichne: function(svg, A){
          quaderFrei(svg, A, A.dims, function(B){
            var p = koerper(B.F, B.S, B.Q);
            A.kand.forEach(function(id, i){ B.F.strecke(p[id[0]], p[id[1]], 'kandidat-linie'); });
            ecken(B.F, p);
            A.kand.forEach(function(id, i){ var m = mittePkt(p, id); B.F.kreis(m, 9 / B.F.s, 'nr-kreis'); B.F.text(m, String(i + 1), 'nummer', 0, 4.5); }); }, WL_SICHTEN); },
        fehler: function(A){ return A.arten.map(function(a, i){ return a !== 'wahr' ? [{ n: String(i + 1) }, null] : null; }).filter(Boolean); },
        pruefen: function(A, e){
          var a = A.arten[+e.n - 1], id = A.kand[+e.n - 1];
          if (a === 'wahr') return null;
          return a === 'tiefe' ? 'Strecke ' + (+e.n) + ' (\\(' + id + '\\)) ist eine Tiefenkante: Das Bild zeigt sie mit dem Faktor \\(q\\) verkürzt.'
            : 'Strecke ' + (+e.n) + ' (\\(' + id + '\\)) liegt nicht parallel zur Bildebene. Auf ihre Länge im Bild ist kein Verlass: Sicher wahr ist nur, was parallel zur Bildebene liegt.'; },
        loesung: function(A){ var id = A.kand[A.richtig - 1]; return '\\text{Strecke ' + A.richtig + ': } ' + id + ' \\text{ liegt parallel zur Bildebene}'; } },

      /* ── Kapitel 2 ── */
      /* Lage zweier Geraden am Quader; gewürfelt wird aus den Paaren, die keine feste Aufgabe belegt: Die drei Antworten
         kommen gleich oft vor. */
      'lage-geraden': { felder: ['l'], muster: 'Die Geraden sind {l:schneidend|parallel|windschief}',
        schl: function(A){ return 'lg|' + A.s + '|' + A.t; }, eingabe: function(A){ return { l: A.lage }; },
        neu: function(){
          var lage = zufall(['schneidend', 'parallel', 'windschief']), pr = zufall(freie('lg', PAARE, function(x){ return 'lg|' + x[0] + '|' + x[1]; })[lage]), dreh = Math.random() < 0.5;
          return { lage: lage, s: pr[0], t: pr[1], erst: dreh ? pr[1] : pr[0], zweit: dreh ? pr[0] : pr[1], sicht: zufall(SICHTEN),
            text: 'Quader \\(ABCDEFGH\\). Wie liegen die Geraden \\(' + (dreh ? pr[1] : pr[0]) + '\\) (dunkel) und \\(' + (dreh ? pr[0] : pr[1]) + '\\) (orange) zueinander?' }; },
        zeichne: function(svg, A){
          quaderFrei(svg, A, [5, 4, 3], function(B){ var p = koerper(B.F, B.S, B.Q);
            B.F.strecke(p[A.erst[0]], p[A.erst[1]], 'bezug'); B.F.strecke(p[A.zweit[0]], p[A.zweit[1]], 'hilfe'); ecken(B.F, p); }); },
        fehler: function(A){ return andere(['schneidend', 'parallel', 'windschief'], A.lage).map(function(l){ return [{ l: l }, null]; }); },
        pruefen: function(A, e){
          if (e.l === A.lage) return null;
          return { schneidend: 'Schneidend heisst: Es gibt einen gemeinsamen Punkt. Welcher Punkt liegt auf beiden Geraden? Im Bild kreuzen sich auch Linien, die im Raum aneinander vorbeilaufen.',
            parallel: 'Parallel heisst: gleiche Richtung. Vergleich die Richtungen am Körper, nicht im Bild.',
            windschief: 'Windschief heisst: kein gemeinsamer Punkt <b>und</b> nicht parallel. Prüf beides: Haben die Geraden dieselbe Richtung? Liegen die vier Punkte in einer gemeinsamen Ebene?' }[e.l]; },
        loesung: function(A){
          if (A.lage === 'parallel') return '\\text{parallel: gleiche Richtung}';
          if (A.lage === 'windschief') return '\\text{windschief: kein gemeinsamer Punkt, nicht parallel}';
          var g = A.s.split('').filter(function(c){ return A.t.indexOf(c) >= 0; })[0];
          return '\\text{schneidend: gemeinsamer Punkt } ' + (g || '\\text{in der Mitte der beiden Diagonalen}'); } },

      /* Lage einer Geraden zu einer Ebene (Fläche oder Diagonalebene, getönt). */
      'lage-ebene': { felder: ['l'], muster: 'Die Gerade {l:liegt in der Ebene|ist parallel zur Ebene|durchstösst die Ebene}',
        schl: function(A){ return 'le|' + A.s + '|' + A.e; }, eingabe: function(A){ return { l: A.lage }; },
        neu: function(){
          var lage = zufall(['liegt in der Ebene', 'ist parallel zur Ebene', 'durchstösst die Ebene']), pr = zufall(freie('le', GE, function(x){ return 'le|' + x[0] + '|' + x[1][0]; })[lage]);
          return { lage: lage, s: pr[0], e: pr[1][0], sicht: zufall(SICHTEN),
            text: 'Quader \\(ABCDEFGH\\). Wie liegt die Gerade \\(' + pr[0] + '\\) (dunkel) zur getönten ' + pr[1][2] + ' \\(' + pr[1][0] + '\\)?' }; },
        zeichne: function(svg, A){
          quaderFrei(svg, A, [5, 4, 3], function(B){ var p = koerper(B.F, B.S, B.Q);
            B.F.vieleck(A.e.split('').map(function(c){ return p[c]; }), 'r-ebene');
            B.F.strecke(p[A.s[0]], p[A.s[1]], 'bezug'); ecken(B.F, p); }); },
        fehler: function(A){ return andere(['liegt in der Ebene', 'ist parallel zur Ebene', 'durchstösst die Ebene'], A.lage).map(function(l){ return [{ l: l }, null]; }); },
        pruefen: function(A, e){
          if (e.l === A.lage) return null;
          return { 'liegt in der Ebene': 'In der Ebene liegt eine Gerade, wenn zwei ihrer Punkte in der Ebene liegen. Prüf die beiden Endpunkte.',
            'ist parallel zur Ebene': 'Parallel heisst: kein gemeinsamer Punkt mit der Ebene. Liegt ein Punkt der Geraden in der Ebene — oder läuft sie auf die Ebene zu?',
            'durchstösst die Ebene': 'Durchstossen heisst: genau ein gemeinsamer Punkt. Wo wäre er? Prüf, ob die Gerade überall gleich weit von der Ebene entfernt bleibt oder ganz in ihr liegt.' }[e.l]; },
        loesung: function(A){
          if (A.lage === 'liegt in der Ebene') return A.s[0] + ' \\text{ und } ' + A.s[1] + ' \\text{ liegen in der Ebene: Die Gerade liegt in der Ebene}';
          if (A.lage === 'ist parallel zur Ebene') return '\\text{parallel: kein gemeinsamer Punkt}';
          var g = A.s.split('').filter(function(c){ return inEbene(A.e, c); })[0];
          return '\\text{durchstösst die Ebene } ' + (g ? '\\text{in } ' + g : '\\text{in der Mitte der Strecke}'); } },

      /* ── Kapitel 3 ── */
      /* Raumdiagonale: Quader (d oder fehlende Kante), Würfel. */
      'raumdiagonale': { felder: ['x'], muster: '{x} cm',
        schl: function(A){ return A.schl; }, eingabe: function(A){ return { x: String(A.soll) }; },
        neu: function(){
          var art = zufall(['d', 'd', 'd', 'w', 'c']), a, b, c, d;
          if (art === 'w'){ a = zufallG(2, 12);
            return { schl: 'rd|w|' + a, soll: r2(a * Math.sqrt(3)), text: 'Ein Würfel hat die Kantenlänge \\(' + a + '\\,\\text{cm}\\). Wie lang ist seine Raumdiagonale?',
              falsch: [[a * Math.SQRT2, 'Das ist die Diagonale einer Fläche. Die Raumdiagonale führt durch den Würfel zur gegenüberliegenden Ecke.'], [3 * a, 'Das ist der Weg über drei Kanten. Die Diagonale ist der direkte Weg.'], [3 * a * a, 'Das ist das Quadrat der Diagonale. Zieh noch die Wurzel.'], [a * Math.SQRT2 + a, 'Flächendiagonale und Kante addiert? Sie sind die Katheten des Hilfsdreiecks.']],
              tipp: 'Hilfsdreieck: Flächendiagonale \\(' + a + '\\sqrt{2}\\) und Kante \\(' + a + '\\) sind die Katheten.', loes: '\\sqrt{' + a + '^2 + ' + a + '^2 + ' + a + '^2} = ' + a + '\\sqrt{3} \\approx ' + (a * Math.sqrt(3)).toFixed(2) + '\\,\\text{cm}' }; }
          if (art === 'c'){ var q = zufall([[1, 2, 2, 3], [2, 3, 6, 7], [1, 4, 8, 9], [4, 4, 7, 9], [2, 6, 9, 11], [6, 6, 7, 11], [3, 4, 12, 13], [2, 10, 11, 15], [2, 5, 14, 15], [8, 9, 12, 17], [1, 12, 12, 17], [2, 4, 4, 6], [4, 6, 12, 14], [6, 10, 15, 19], [3, 6, 6, 9], [4, 5, 20, 21], [4, 8, 19, 21], [6, 13, 18, 23], [3, 14, 18, 23]]), k, vz = 0;
            /* nicht so mischen, dass «nur eine Kante abgezogen» fast die gesuchte Höhe gibt (1, 12, 12, 17: √(17² − 12²) ≈ 12.04) */
            do { k = mischen([q[0], q[1], q[2]]); a = k[0]; b = k[1]; c = k[2]; d = q[3]; vz++; }
            while (vz < 40 && (Math.abs(Math.sqrt(d * d - a * a) - c) < 0.5 || Math.abs(Math.sqrt(d * d - b * b) - c) < 0.5));
            return { schl: 'rd|c|' + sortiert([a, b, c]).join('|'), soll: c, text: 'Ein Quader ist \\(' + a + '\\,\\text{cm}\\) breit und \\(' + b + '\\,\\text{cm}\\) tief. Seine Raumdiagonale misst \\(' + d + '\\,\\text{cm}\\). Wie hoch ist er?',
              falsch: [[Math.sqrt(d * d + a * a + b * b), 'Alles addiert? Die Raumdiagonale ist die Hypotenuse: Die Höhe ist kürzer als sie.'], [d - a - b, 'Längen abgezogen? Im Satz des Pythagoras stehen die Quadrate.'], [Math.sqrt(d * d - a * a), 'Du hast nur die Breite abgezogen. Die zweite Kathete des Hilfsdreiecks ist die Bodendiagonale.'], [d * d - a * a - b * b, 'Das ist das Quadrat der Höhe. Zieh noch die Wurzel.']],
              tipp: '\\(d^2 = a^2 + b^2 + c^2\\), nach \\(c\\) auflösen.', loes: '\\sqrt{' + d + '^2 - ' + a + '^2 - ' + b + '^2} = \\sqrt{' + (c * c) + '} = ' + c + '\\,\\text{cm}' }; }
          do { a = zufallG(2, 12); b = zufallG(2, 12); c = zufallG(2, 12); } while (a === b && b === c);
          d = Math.sqrt(a * a + b * b + c * c);
          return { schl: 'rd|d|' + sortiert([a, b, c]).join('|'), soll: r2(d), text: 'Ein Quader ist \\(' + a + '\\,\\text{cm}\\) breit, \\(' + b + '\\,\\text{cm}\\) tief und \\(' + c + '\\,\\text{cm}\\) hoch. Wie lang ist seine Raumdiagonale?',
            falsch: [[a + b + c, 'Das ist der Weg über drei Kanten. Die Diagonale ist der direkte Weg.'], [Math.hypot(a, b), 'Das ist die Bodendiagonale. Für die Raumdiagonale kommt die Höhe dazu.'], [a * a + b * b + c * c, 'Das ist das Quadrat der Diagonale. Zieh noch die Wurzel.'], [Math.hypot(a, b) + c, 'Bodendiagonale und Höhe addiert? Sie sind die Katheten des Hilfsdreiecks.'], [Math.hypot(a, c), 'Das ist die Diagonale der Frontfläche. Für die Raumdiagonale kommt die Tiefe dazu.']],
            tipp: 'Zuerst die Bodendiagonale, dann das Hilfsdreieck aus Bodendiagonale und Höhe.', loes: '\\sqrt{' + a + '^2 + ' + b + '^2 + ' + c + '^2} = \\sqrt{' + (a * a + b * b + c * c) + '} ' + zz(d) + '\\,\\text{cm}' }; },
        fehler: NUM.fehler, pruefen: NUM.pruefen, loesung: function(A){ return A.loes; } },

      /* Welche Strecke ist die senkrechte Projektion einer Diagonale in eine Fläche? */
      'projektion': { felder: ['n'], muster: 'Strecke {n:1|2|3}',
        schl: function(A){ return 'pj|' + A.s + '|' + A.e; }, eingabe: function(A){ return { n: String(A.richtig) }; },
        neu: function(){
          function name(u, v){ return u < v ? u + v : v + u; }
          function fuss(e, pkt){   // Fusspunkt des Lots von der Ecke pkt auf die Fläche e: die Ecke von e mit dem kleinsten Abstand
            var best = null, bd = 1e9; e.split('').forEach(function(c){ var d = norm3(v3(QB.P[c], QB.P[pkt])); if (d < bd){ bd = d; best = c; } }); return best; }
          for (;;){
            var s = zufall(FDIAG.concat(RDIAG).concat(RDIAG)), e = zufall(EBENEN.slice(0, 6));
            if (lageGE(s, e[0]) !== 'durchstösst die Ebene') continue;
            var innen = inEbene(e[0], s[0]) ? s[0] : s[1], aussen = innen === s[0] ? s[1] : s[0], f = fuss(e[0], aussen);
            var ok = name(innen, f), lotS = name(aussen, f);
            // eine Kante der Fläche durch den Durchstosspunkt, die nicht zum Fusspunkt führt
            var kanten = KANTEN.filter(function(k){ return k.indexOf(innen) >= 0 && inEbene(e[0], k[0]) && inEbene(e[0], k[1]) && k !== ok; });
            // Projektion in eine andere Fläche durch den Durchstosspunkt
            var e2 = zufall(EBENEN.slice(0, 6).filter(function(x){ return x[0] !== e[0] && inEbene(x[0], innen) && !inEbene(x[0], aussen); })), ok2 = name(innen, fuss(e2[0], aussen));
            var fa = mischen([[lotS, '\\(' + lotS + '\\) steht senkrecht auf der Ebene: Das ist das Lot von \\(' + aussen + '\\), nicht das Bild der Geraden in der Ebene.'],
              [zufall(kanten), null], [ok2, '\\(' + ok2 + '\\) liegt nicht in der ' + e[2] + '. Die Projektion liegt in der Ebene, in die projiziert wird.']]).slice(0, 2);
            fa.forEach(function(x){ if (x[1] === null) x[1] = '\\(' + x[0] + '\\) liegt zwar in der Ebene. Aber wohin fällt das Lot von \\(' + aussen + '\\) auf die Ebene? Dieser Fusspunkt liegt nicht auf \\(' + x[0] + '\\).'; });
            if (fa[0][0] === ok || fa[1][0] === ok || fa[0][0] === fa[1][0]) continue;
            var opt = mischen([[ok, null]].concat(fa));
            return { s: s, e: e[0], opt: opt, richtig: 1 + opt.findIndex(function(o){ return o[1] === null; }), aussen: aussen, f: f, sicht: zufall(SICHTEN),
              text: 'Quader \\(ABCDEFGH\\). Welche Strecke ist die senkrechte Projektion von \\(' + s + '\\) (dunkel) in die getönte ' + e[1] + ' \\(' + e[0] + '\\)? (1) \\(' + opt[0][0] + '\\), (2) \\(' + opt[1][0] + '\\), (3) \\(' + opt[2][0] + '\\)' };
          } },
        zeichne: function(svg, A){
          quaderFrei(svg, A, [5, 4, 3], function(B){ var p = koerper(B.F, B.S, B.Q);
            B.F.vieleck(A.e.split('').map(function(c){ return p[c]; }), 'r-ebene');
            B.F.strecke(p[A.s[0]], p[A.s[1]], 'bezug'); ecken(B.F, p); }); },
        fehler: function(A){ return A.opt.map(function(o, i){ return o[1] === null ? null : [{ n: String(i + 1) }, null]; }).filter(Boolean); },
        pruefen: function(A, e){ var o = A.opt[+e.n - 1]; return o[1]; },
        loesung: function(A){ return '\\text{Strecke ' + A.richtig + ': } ' + A.opt[A.richtig - 1][0] + ' \\text{ (das Lot von } ' + A.aussen + ' \\text{ trifft die Ebene in } ' + A.f + '\\text{)}'; } },

      /* Winkel zwischen Gerade und Ebene: Raumdiagonale–Boden, Flächendiagonale–Boden, Raumdiagonale–Frontfläche,
         Seitenkante einer Pyramide–Grundfläche. */
      'winkel-ge': { felder: ['x'], muster: '{x} °',
        schl: function(A){ return A.schl; }, eingabe: function(A){ return { x: String(A.soll) }; },
        neu: function(){
          var art = zufall(['rd', 'rd', 'fd', 'front', 'pyr']), a, b, c, e, phi;
          if (art === 'pyr'){ a = zufall([4, 5, 6, 8, 9, 10, 12, 14]); var h = zufallG(3, 15); e = a / Math.SQRT2; phi = atanG(h / e);
            return { schl: 'wg|pyr|' + a + '|' + h, soll: r2(phi), text: 'Eine gerade quadratische Pyramide hat die Grundkante \\(' + a + '\\,\\text{cm}\\) und die Höhe \\(' + h + '\\,\\text{cm}\\). Wie gross ist der Winkel zwischen einer Seitenkante und der Grundfläche?',
              falsch: [[atanG(h / (a / 2)), 'Mit der halben Grundkante gerechnet? Die Seitenkante endet in einer Ecke: Ihre Projektion ist die halbe Diagonale des Quadrats.'], [90 - phi, 'Das ist der Winkel bei der Spitze. Gefragt ist der Winkel an der Grundfläche.'], [atanG(h / a), 'Mit der ganzen Grundkante gerechnet? Die Projektion der Seitenkante ist die halbe Diagonale des Quadrats.'], [Math.atan(h / e), RADHINWEIS]],
              tipp: 'Hilfsdreieck: Höhe, halbe Diagonale der Grundfläche, Seitenkante.', loes: '\\tan\\varphi = \\tfrac{' + h + '}{' + (a % 2 ? '\\tfrac{' + a + '}{2}' : a / 2) + '\\sqrt{2}},\\ \\varphi ' + zz(phi) + '°' }; }
          /* Sonderwerte, bei denen eine falsche Rechnung den Sollwert trifft, fallen weg: «fd» mit a = b (mit AB statt BC
             gerechnet) oder b = c (45°, Winkel bei G gleich gross); «front» mit b = c (Winkel zum Boden statt zur Front),
             a = b oder a = c; Würfel überall (35.26° steht in der Lösung von Aufgabe 3b). */
          do { a = zufallG(2, 12); b = zufallG(2, 12); c = zufallG(2, 12); }
          while ((a === b && b === c) || (art === 'front' && (a === c || b === c || a === b)) || (art === 'fd' && (b === c || a === b)));
          if (art === 'rd' && Math.random() < 0.15){ var tr = zufall([[3, 4, 5], [6, 8, 10], [5, 12, 13]]); a = tr[0]; b = tr[1]; c = zufall([tr[2], tr[2], zufallG(2, 12)]); }
          var Qt = 'Ein Quader \\(ABCDEFGH\\) ist \\(' + a + '\\,\\text{cm}\\) breit (\\(AB\\)), \\(' + b + '\\,\\text{cm}\\) tief (\\(BC\\)) und \\(' + c + '\\,\\text{cm}\\) hoch. ', k3 = sortiert([a, b, c]).join('|');
          if (art === 'rd'){ e = Math.hypot(a, b); phi = atanG(c / e);
            return { schl: 'wg|rd|' + k3, soll: r2(phi), text: Qt + 'Wie gross ist der Winkel zwischen der Raumdiagonale \\(AG\\) und der Bodenebene?',
              falsch: [[90 - phi, 'Das ist der Winkel bei \\(G\\), zwischen der Diagonale und der Kante \\(CG\\). Gefragt ist der Winkel bei \\(A\\).'], [atanG(c / a), 'Mit der Kante \\(AB\\) gerechnet? Der Winkel zur Ebene wird zur Projektion gemessen, und die ist die Bodendiagonale.'], [atanG(c / b), 'Mit der Kante \\(BC\\) gerechnet? Die Projektion von \\(AG\\) in den Boden ist die Bodendiagonale \\(AC\\).'], [Math.atan(c / e), RADHINWEIS]],
              tipp: 'Hilfsdreieck \\(ACG\\): Gegenkathete \\(CG\\), Ankathete \\(AC\\).', loes: '\\tan\\varphi = \\tfrac{' + c + '}{\\sqrt{' + a + '^2 + ' + b + '^2}},\\ \\varphi ' + zz(phi) + '°' }; }
          if (art === 'fd'){ phi = atanG(c / b);
            return { schl: 'wg|fd|' + k3, soll: r2(phi), text: Qt + 'Wie gross ist der Winkel zwischen der Flächendiagonale \\(BG\\) und der Bodenebene?',
              falsch: [[90 - phi, 'Das ist der Winkel bei \\(G\\). Gefragt ist der Winkel bei \\(B\\).'], [atanG(c / Math.hypot(a, b)), 'Das ist der Winkel der Raumdiagonale \\(AG\\). Die Projektion von \\(BG\\) in den Boden ist \\(BC\\).'], [atanG(c / a), 'Mit der Kante \\(AB\\) gerechnet? Der Punkt \\(G\\) liegt über \\(C\\): Die Projektion von \\(BG\\) ist \\(BC\\).'], [Math.atan(c / b), RADHINWEIS]],
              tipp: 'Hilfsdreieck \\(BCG\\): Gegenkathete \\(CG\\), Ankathete \\(BC\\).', loes: '\\tan\\varphi = \\tfrac{' + c + '}{' + b + '},\\ \\varphi ' + zz(phi) + '°' }; }
          e = Math.hypot(a, c); phi = atanG(b / e);
          return { schl: 'wg|front|' + k3, soll: r2(phi), text: Qt + 'Wie gross ist der Winkel zwischen der Raumdiagonale \\(AG\\) und der Frontfläche \\(ABFE\\)?',
            falsch: [[atanG(c / Math.hypot(a, b)), 'Das ist der Winkel zur Bodenebene. In die Frontfläche fällt das Lot von \\(G\\) auf \\(F\\): Die Projektion ist \\(AF\\).'], [90 - phi, 'Das ist der Winkel bei \\(G\\). Gefragt ist der Winkel bei \\(A\\), zwischen \\(AG\\) und der Projektion.'], [atanG(b / a), 'Mit der Kante \\(AB\\) gerechnet? Der Winkel zur Ebene wird zur Projektion gemessen: zur Diagonale \\(AF\\) der Frontfläche.'], [Math.atan(b / e), RADHINWEIS]],
            tipp: 'Das Lot von \\(G\\) auf die Frontfläche ist die Kante \\(GF\\). Hilfsdreieck \\(AFG\\) mit dem rechten Winkel bei \\(F\\).', loes: '\\tan\\varphi = \\tfrac{' + b + '}{\\sqrt{' + a + '^2 + ' + c + '^2}},\\ \\varphi ' + zz(phi) + '°' }; },
        fehler: NUM.fehler, pruefen: NUM.pruefen, loesung: function(A){ return A.loes; } },

      /* ── Kapitel 4 ── */
      /* Welche zwei Strecken schliessen den Winkel zwischen zwei Ebenen ein? Quader: Diagonalebene gegen Boden;
         Pyramide: Seitenfläche gegen Grundfläche. */
      'ebenen-schenkel': { felder: ['n'], muster: 'Paar {n:1|2|3}',
        schl: function(A){ return A.schl; }, eingabe: function(A){ return { n: String(A.richtig) }; },
        neu: function(){
          var KO = { A: [0, 0, 0], B: [1, 0, 0], C: [1, 1, 0], D: [0, 1, 0], E: [0, 0, 1], F: [1, 0, 1], G: [1, 1, 1], H: [0, 1, 1] };
          var FN = [[['ADHE', 'linke Seitenfläche', 'linken Seitenfläche'], ['BCGF', 'rechte Seitenfläche', 'rechten Seitenfläche']], [['ABFE', 'Frontfläche', 'Frontfläche'], ['DCGH', 'Rückwand', 'Rückwand']], [['ABCD', 'Bodenebene', 'Bodenebene'], ['EFGH', 'Deckfläche', 'Deckfläche']]];
          function bu(k){ for (var c in KO) if (KO[c][0] === k[0] && KO[c][1] === k[1] && KO[c][2] === k[2]) return c; }
          function fl(X, ax){ var k = KO[X].slice(); ax.forEach(function(i){ k[i] = 1 - k[i]; }); return bu(k); }
          function nm(u, v){ return u < v ? u + v : v + u; }
          function paar(x, y){ return '\\(' + x + '\\) und \\(' + y + '\\)'; }
          var opt, kopf, koerper_, s, schl;
          if (Math.random() < 0.7){ koerper_ = 'q';
            /* Kante XW in Richtung i; die Diagonalebene durch XW enthält die gegenüberliegende Kante X′W′ (Richtungen j und
               k gewechselt); die Fläche f enthält XW und die Richtung j. Schenkel bei X: XY in f, XX′ in der Diagonalebene. */
            var i = zufallG(0, 2), jk = mischen([0, 1, 2].filter(function(x){ return x !== i; })), j = jk[0], k = jk[1];
            var X = zufall(ECK), W = fl(X, [i]), Y = fl(X, [j]), Z = fl(X, [k]), X1 = fl(X, [j, k]), W1 = fl(W, [j, k]), f = FN[k][KO[X][k]], eb = X + W + W1 + X1;
            /* Name der Ebene in fester Reihenfolge, wie im Festhalten: ABGH, DCFE, BCHE, ADGF, ACGE, BDHF */
            eb = EBENEN.slice(6).map(function(e){ return e[0]; }).filter(function(e){ return e.split('').sort().join('') === eb.split('').sort().join(''); })[0];
            s = nm(X, W); schl = 'es|q|' + s + '|' + f[0] + '|' + X;
            kopf = 'Quader \\(ABCDEFGH\\). Die getönte Ebene \\(' + eb + '\\) schneidet die ' + f[1] + ' \\(' + f[0] + '\\) in der Geraden \\(' + s + '\\) (dick).';
            opt = [[[nm(X, Y), nm(X, X1)], null]].concat(mischen([
              [[nm(X, fl(X, [i, j])), nm(X, fl(X, [i, j, k]))], '\\(' + nm(X, fl(X, [i, j])) + '\\) trifft die Schnittgerade \\(' + s + '\\) schräg. Die Schenkel stehen beide senkrecht auf der Schnittgeraden.'],
              [[s, nm(X, X1)], '\\(' + s + '\\) ist die Schnittgerade selbst. Die Schenkel stehen senkrecht auf ihr, einer in jeder Ebene.'],
              [[nm(X, Y), nm(Y, X1)], '\\(' + nm(Y, X1) + '\\) liegt nicht in der Ebene \\(' + eb + '\\), und die beiden Strecken treffen sich nicht auf der Schnittgeraden.'],
              [[nm(X, Z), nm(X, X1)], '\\(' + nm(X, Z) + '\\) liegt nicht in der ' + f[2] + '. In jeder der beiden Ebenen liegt ein Schenkel.']]).slice(0, 2));
          } else { koerper_ = 'p';
            var n_ = zufallG(0, 3), P = 'ABCD'[n_], Q = 'ABCD'[(n_ + 1) % 4];
            s = nm(P, Q); schl = 'es|p|' + s + '|' + zufall([P, Q]);
            var E_ = schl.slice(-1);
            kopf = 'Gerade quadratische Pyramide \\(ABCDS\\): \\(M\\) ist der Mittelpunkt der Grundfläche, \\(N\\) die Mitte der Kante \\(' + s + '\\). Die getönte Seitenfläche \\(' + s + 'S\\) schneidet die Grundfläche in der Geraden \\(' + s + '\\) (dick).';
            opt = [[['NM', 'NS'], null]].concat(mischen([
              [[E_ + 'M', E_ + 'S'], 'Die Seitenkante \\(' + E_ + 'S\\) trifft die Schnittgerade \\(' + s + '\\) schräg. Die Schenkel stehen beide senkrecht auf der Schnittgeraden.'],
              [[s, 'NS'], '\\(' + s + '\\) ist die Schnittgerade selbst. Die Schenkel stehen senkrecht auf ihr, einer in jeder Ebene.'],
              [['NM', 'MS'], 'Die Höhe \\(MS\\) liegt nicht in der Seitenfläche. In jeder der beiden Ebenen liegt ein Schenkel, und beide gehen vom selben Punkt der Schnittgeraden aus.']]).slice(0, 2));
            eb = null;
          }
          opt = mischen(opt);
          return { koerper: koerper_, s: s, schl: schl, opt: opt, richtig: 1 + opt.findIndex(function(o){ return o[1] === null; }), eb: eb, f: f && f[0], sicht: zufall(SICHTEN),
            text: kopf + ' Welche zwei Strecken schliessen den Winkel zwischen den beiden Ebenen ein? (1) ' + paar(opt[0][0][0], opt[0][0][1]) + ', (2) ' + paar(opt[1][0][0], opt[1][0][1]) + ', (3) ' + paar(opt[2][0][0], opt[2][0][1]) }; },
        /* Bild: Quader mit den beiden Ebenen (Diagonalebene getönt) und der Schnittgeraden (dick) — oder die Pyramide mit
           der getönten Seitenfläche, M und N. Die Schenkel selbst zeigt das Bild nicht. */
        zeichne: function(svg, A){
          if (A.koerper === 'q') return quaderFrei(svg, A, [5, 4, 3], function(B){ var p = koerper(B.F, B.S, B.Q);
            B.F.vieleck(A.eb.split('').map(function(c){ return p[c]; }), 'r-ebene');
            B.F.strecke(p[A.s[0]], p[A.s[1]], 'bezug'); ecken(B.F, p); });
          var K = Pyramide(6, 5), Nn = [(K.P[A.s[0]][0] + K.P[A.s[1]][0]) / 2, (K.P[A.s[0]][1] + K.P[A.s[1]][1]) / 2, K.P.A[2]];
          K.Z = { M: K.Z.M, N: Nn };
          bildFrei(svg, mischen([20, 30, 60, 70]).concat([25, 35, 55, 65]), function(az){ var S = Sicht(az);
            return { F: Flaeche(svg, { w: 300, h: 210, x0: -6.6, x1: 6.6, y0: -4.3, karo: false }), S: S }; }, function(B){
            var p = koerper(B.F, B.S, K), echt;
            B.F.vieleck([p[A.s[0]], p[A.s[1]], p.S], 'r-ebene'); B.F.strecke(p[A.s[0]], p[A.s[1]], 'bezug');
            B.F.punkt(p.M); B.F.punkt(p.N); ecken(B.F, p);
            delete B.F.__ecken.N;   // N liegt wirklich auf der Schnittgeraden
            var L = B.F.linien(), qm = B.F.px(p.M), qn = B.F.px(p.N), best = [0, 13], bd = -1;
            [[0, 13], [-11, 4], [11, 4], [0, -8]].forEach(function(o){ var d = 1e9; L.forEach(function(l){ d = Math.min(d, abstPx([qm[0] + o[0], qm[1] + o[1] - 4], l)); }); if (d > bd){ bd = d; best = o; } });
            B.F.text(p.M, 'M', 'ecke', best[0], best[1]);
            var u = [qn[0] - qm[0], qn[1] - qm[1]], ul = Math.hypot(u[0], u[1]) || 1;
            B.F.text(p.N, 'N', 'ecke', 12 * u[0] / ul, 12 * u[1] / ul + 4); });
        },
        fehler: function(A){ return A.opt.map(function(o, i){ return o[1] === null ? null : [{ n: String(i + 1) }, null]; }).filter(Boolean); },
        pruefen: function(A, e){ return A.opt[+e.n - 1][1]; },
        loesung: function(A){ var o = A.opt[A.richtig - 1][0]; return '\\text{Paar ' + A.richtig + ': } ' + o[0] + ' \\text{ und } ' + o[1] + ' \\text{ stehen beide senkrecht auf } ' + A.s; } },

      /* Winkel zwischen zwei Ebenen: Seitenfläche einer Pyramide, Dachfläche, Diagonalebene im Quader; rückwärts die Höhe. */
      'ebenenwinkel': { felder: ['x'], muster: '{x} {einh}',
        schl: function(A){ return A.schl; }, eingabe: function(A){ return { x: String(A.soll) }; },
        neu: function(){
          var art = zufall(['pyr', 'pyr', 'dach', 'quader', 'pyrh']), a, b, c, h, phi;
          if (art === 'pyr'){ a = zufall([4, 5, 6, 8, 9, 10, 12, 14, 16]); h = zufallG(2, 15); if (Math.random() < 0.12 && a % 2 === 0) h = a / 2; phi = atanG(h / (a / 2));
            return { schl: 'ew|pyr|' + a + '|' + h, soll: r2(phi), einh: '°', text: 'Eine gerade quadratische Pyramide hat die Grundkante \\(' + a + '\\,\\text{cm}\\) und die Höhe \\(' + h + '\\,\\text{cm}\\). Wie gross ist der Winkel zwischen einer Seitenfläche und der Grundfläche?',
              falsch: [[atanG(h / (a / Math.SQRT2)), 'Das ist der Winkel der Seiten<b>kante</b> gegen die Grundfläche. Der Schenkel in der Seitenfläche ist die Seitenhöhe: Sie führt zur Mitte der Grundkante.'], [atanG(h / a), 'Mit der ganzen Grundkante gerechnet? Vom Mittelpunkt der Grundfläche bis zur Kante ist es die Hälfte.'], [90 - phi, 'Das ist der Winkel bei der Spitze. Gefragt ist der Winkel an der Grundkante.'], [Math.atan(h / (a / 2)), RADHINWEIS]],
              tipp: 'Hilfsdreieck: Höhe, halbe Grundkante, Seitenhöhe.', loes: '\\tan\\varphi = \\tfrac{' + h + '}{' + a / 2 + '},\\ \\varphi ' + zz(phi) + '°' }; }
          if (art === 'pyrh'){ a = zufall([4, 6, 8, 10, 12, 14, 16, 20]); phi = zufall([30, 35, 40, 45, 50, 55, 60, 65, 70, 75]); h = a / 2 * Math.tan(grad(phi));
            return { schl: 'ew|pyrh|' + a + '|' + a / 2 + '|' + phi, soll: r2(h), einh: 'cm', text: 'Die Seitenflächen einer geraden quadratischen Pyramide mit der Grundkante \\(' + a + '\\,\\text{cm}\\) sind um \\(' + phi + '°\\) gegen die Grundfläche geneigt. Wie hoch ist die Pyramide?',
              falsch: [[a * Math.tan(grad(phi)), 'Mit der ganzen Grundkante gerechnet? Die Ankathete reicht vom Mittelpunkt bis zur Kante.'], [a / 2 / Math.tan(grad(phi)), 'Verkehrt herum: Die Höhe ist die Gegenkathete, also Ankathete <b>mal</b> Tangens.'], [a / Math.SQRT2 * Math.tan(grad(phi)), 'Mit der halben Diagonale gerechnet? Das gälte für die Neigung der Seitenkante. Für die Seitenfläche zählt die halbe Grundkante.'], [a / 2 * Math.tan(phi), 'Der Rechner hat \\(' + phi + '\\) als Radiant gelesen. Steht in seiner Kopfzeile RAD statt DEG?']],
              tipp: '\\(\\tan\\varphi\\) = Höhe durch halbe Grundkante.', loes: 'h = ' + a / 2 + ' \\cdot \\tan ' + phi + '° ' + zz(h) + '\\,\\text{cm}' }; }
          if (art === 'dach'){ b = zufall([6, 7, 8, 9, 10, 11, 12, 14]); h = zufall([1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5]); phi = atanG(h / (b / 2));
            return { schl: 'ew|dach|' + b + '|' + h, soll: r2(phi), einh: '°', text: 'Ein Satteldach ist \\(' + b + '\\,\\text{m}\\) breit, der First liegt in der Mitte, \\(' + h + '\\,\\text{m}\\) über dem Dachboden. Wie gross ist der Winkel zwischen einer Dachfläche und dem Dachboden?',
              falsch: [[atanG(h / b), 'Mit der ganzen Breite gerechnet? Der First liegt in der Mitte: Die Ankathete ist die halbe Breite.'], [90 - phi, 'Das ist der Winkel am First, zwischen Dachfläche und der Senkrechten. Gefragt ist der Winkel an der Traufe.'], [Math.atan(h / (b / 2)), RADHINWEIS]],
              tipp: 'Querschnitt senkrecht zum First: rechtwinkliges Dreieck mit halber Breite und Firsthöhe.', loes: '\\tan\\varphi = \\tfrac{' + h + '}{' + b / 2 + '},\\ \\varphi ' + zz(phi) + '°' }; }
          do { a = zufallG(2, 12); b = zufallG(2, 12); c = zufallG(2, 12); } while (a === b);
          phi = atanG(c / b);
          return { schl: 'ew|quader|' + sortiert([a, b, c]).join('|'), soll: r2(phi), einh: '°', text: 'Ein Quader \\(ABCDEFGH\\) ist \\(' + a + '\\,\\text{cm}\\) breit (\\(AB\\)), \\(' + b + '\\,\\text{cm}\\) tief (\\(BC\\)) und \\(' + c + '\\,\\text{cm}\\) hoch. Wie gross ist der Winkel zwischen der Ebene \\(ABGH\\) und der Bodenebene?',
            falsch: [[atanG(c / a), 'Mit der Kante \\(AB\\) gerechnet? \\(AB\\) ist die Schnittgerade. Die Schenkel stehen senkrecht auf ihr: \\(BC\\) und \\(BG\\).'], [atanG(c / Math.hypot(a, b)), 'Das ist der Winkel der Raumdiagonale \\(AG\\) gegen den Boden. \\(AG\\) trifft die Schnittgerade \\(AB\\) schräg.'], [90 - phi, 'Das ist der Winkel bei \\(G\\). Gefragt ist der Winkel bei \\(B\\), zwischen \\(BC\\) und \\(BG\\).'], [Math.atan(c / b), RADHINWEIS]],
            tipp: 'Schnittgerade \\(AB\\); senkrecht darauf \\(BC\\) im Boden und \\(BG\\) in der Ebene \\(ABGH\\).', loes: '\\tan\\varphi = \\tfrac{' + c + '}{' + b + '},\\ \\varphi ' + zz(phi) + '°' }; },
        vorbereiten: einh, fehler: NUM.fehler, pruefen: NUM.pruefen, loesung: function(A){ return A.loes; } },

      /* ── Kapitel 5 ── */
      /* Drei Resultate, eines plausibel: Raumdiagonale (Schranken), Winkel der Raumdiagonale einer flachen Kiste,
         Seitenkante einer Pyramide. Das plausible Resultat ist das richtige; die beiden anderen verletzen eine Schranke. */
      'plausibel-raum': { felder: ['n'], muster: 'plausibel ist Resultat {n:1|2|3}',
        schl: function(A){ return A.schl; }, eingabe: function(A){ return { n: String(A.richtig) }; },
        neu: function(){
          var art = zufall(['diag', 'diag', 'winkel', 'pyr']), a, b, c, opt, kopf, schl;
          if (art === 'diag'){ do { a = zufallG(2, 14); b = zufallG(2, 14); c = zufallG(2, 14); } while (a === b && b === c);
            var mx = Math.max(a, b, c), d = Math.sqrt(a * a + b * b + c * c);
            kopf = 'Ein Quader ist \\(' + a + '\\,\\text{cm}\\) breit, \\(' + b + '\\,\\text{cm}\\) tief und \\(' + c + '\\,\\text{cm}\\) hoch. Für die Raumdiagonale stehen drei Resultate zur Wahl:'; schl = 'pr|diag|' + sortiert([a, b, c]).join('|');
            opt = [[d.toFixed(1) + '\\,\\text{cm}', null],
              [r1(mx - zufall([0.4, 0.9, 1.6])).toFixed(1) + '\\,\\text{cm}', 'Die Raumdiagonale ist die Hypotenuse eines Hilfsdreiecks. Vergleich mit der längsten Kante.'],
              [r1(a + b + c + zufall([0.3, 1.2, 2.6])).toFixed(1) + '\\,\\text{cm}', 'Die Raumdiagonale ist der direkte Weg zwischen zwei Ecken. Vergleich mit dem Weg über drei Kanten.']]; }
          else if (art === 'winkel'){ var tr = zufall([[3, 4, 5], [6, 8, 10], [5, 12, 13], [8, 15, 17], [9, 12, 15], [12, 16, 20]]); a = tr[1]; b = tr[0];
            c = zufall([1, 1.5, 2, 2.5, 3, 4, 5, 6].filter(function(x){ return x <= 0.55 * tr[2]; })); var phi = atanG(c / tr[2]);
            kopf = 'Eine flache Kiste ist \\(' + a + '\\,\\text{dm}\\) breit, \\(' + b + '\\,\\text{dm}\\) tief und nur \\(' + c + '\\,\\text{dm}\\) hoch. Für den Winkel zwischen Raumdiagonale und Boden stehen drei Resultate zur Wahl:'; schl = 'pr|winkel|' + sortiert([a, b, c]).join('|');
            opt = [[phi.toFixed(1) + '°', null], [(90 - phi).toFixed(1) + '°', 'Vergleich Höhe und Bodendiagonale: Bei \\(45°\\) wären sie gleich lang. Wie ist es hier?'],
              [(90 + phi).toFixed(1) + '°', 'Der Winkel zwischen einer Geraden und einer Ebene ist der Winkel zur Projektion. Wie gross kann er höchstens sein?']]; }
          else { a = zufall([4, 6, 8, 10, 12]); var h = zufallG(3, 14), e = a / Math.SQRT2, sk = Math.hypot(h, e);
            kopf = 'Eine gerade quadratische Pyramide hat die Grundkante \\(' + a + '\\,\\text{cm}\\) und die Höhe \\(' + h + '\\,\\text{cm}\\). Für die Länge einer Seitenkante stehen drei Resultate zur Wahl:'; schl = 'pr|pyr|' + a + '|' + h;
            opt = [[sk.toFixed(1) + '\\,\\text{cm}', null],
              [r1(h - zufall([0.3, 0.8, 1.4])).toFixed(1) + '\\,\\text{cm}', 'Die Seitenkante ist die Hypotenuse im Hilfsdreieck aus Höhe und halber Diagonale. Vergleich mit der Höhe.'],
              [r1(h + e + zufall([0.4, 1.1, 2.3])).toFixed(1) + '\\,\\text{cm}', 'Die Seitenkante ist der direkte Weg von der Ecke zur Spitze. Vergleich mit dem Umweg über den Mittelpunkt der Grundfläche.']]; }
          opt = mischen(opt.map(function(o){ return { t: o[0], msg: o[1], ok: o[1] === null }; }));
          return { schl: schl, opt: opt, richtig: 1 + opt.findIndex(function(o){ return o.ok; }),
            text: kopf + ' (1) \\(' + opt[0].t + '\\), (2) \\(' + opt[1].t + '\\), (3) \\(' + opt[2].t + '\\). Welches ist plausibel?' }; },
        fehler: function(A){ return A.opt.map(function(o, i){ return o.ok ? null : [{ n: String(i + 1) }, null]; }).filter(Boolean); },
        pruefen: function(A, e){ var o = A.opt[+e.n - 1]; return o.ok ? null : o.msg; },
        loesung: function(A){ return '\\text{Resultat ' + A.richtig + ': } ' + A.opt[A.richtig - 1].t; } },

      /* Schranken für die Raumdiagonale: längste Kante und Kantenweg — oder, wenn die Bodendiagonale bekannt ist, die
         längere Kathete des Hilfsdreiecks und der Umweg über die Bodendiagonale. */
      'schranken-raum': { felder: ['u', 'o'], muster: 'mehr als {u} und weniger als {o} cm',
        schl: function(A){ return A.schl; }, eingabe: function(A){ return { u: String(A.u), o: String(A.o) }; },
        neu: function(){
          if (Math.random() < 0.4){ var tr = zufall([[3, 4, 5], [6, 8, 10], [5, 12, 13], [8, 15, 17], [9, 12, 15], [7, 24, 25]]), c; do { c = zufallG(2, 20); } while (c === tr[2]);
            return { art: 'e', schl: 'sr|e|' + tr[2] + '|' + c, u: Math.max(tr[2], c), o: tr[2] + c, kl: Math.min(tr[2], c), e: tr[2], c: c, mx: Math.max(tr[0], tr[1], c), sum: tr[0] + tr[1] + c,
              text: 'Ein Quader ist \\(' + tr[1] + '\\,\\text{cm}\\) breit, \\(' + tr[0] + '\\,\\text{cm}\\) tief und \\(' + c + '\\,\\text{cm}\\) hoch; seine Bodendiagonale misst \\(' + tr[2] + '\\,\\text{cm}\\). Gib ohne weitere Wurzel die engsten Schranken für die Raumdiagonale an, die das Hilfsdreieck aus Bodendiagonale und Höhe liefert.' }; }
          var a, b, c2; do { a = zufallG(2, 15); b = zufallG(2, 15); c2 = zufallG(2, 15); } while (a === b || b === c2 || a === c2);
          return { art: 'k', schl: 'sr|k|' + sortiert([a, b, c2]).join('|'), u: Math.max(a, b, c2), o: a + b + c2, kl: Math.min(a, b, c2),
            text: 'Ein Quader ist \\(' + a + '\\,\\text{cm}\\) breit, \\(' + b + '\\,\\text{cm}\\) tief und \\(' + c2 + '\\,\\text{cm}\\) hoch. Gib ohne Rechnung zwei Schranken für die Raumdiagonale an: die längste Kante und den Weg über drei Kanten.' }; },
        fehler: function(A){
          var f = [[{ u: String(A.kl), o: String(A.o) }, null], [{ u: String(A.u), o: String(A.o + 1) }, null], [{ u: String(A.o), o: String(A.u) }, 'vertauscht']];
          if (A.art === 'e' && A.mx !== A.u) f.push([{ u: String(A.mx), o: String(A.o) }, 'enger']);
          if (A.art === 'e') f.push([{ u: String(A.u), o: String(A.sum) }, 'enger']);
          return f; },
        pruefen: function(A, e){
          if (stimmt(e.u, A.u) && stimmt(e.o, A.o)) return null;
          if (stimmt(e.u, A.o) && stimmt(e.o, A.u)) return 'Die beiden Schranken sind vertauscht: zuerst die kleinere.';
          var r = [];
          if (!stimmt(e.u, A.u)){
            if (A.art === 'e' && stimmt(e.u, A.mx)) r.push('Die untere Schranke stimmt, es geht aber enger: Die Raumdiagonale ist die Hypotenuse im Hilfsdreieck. Vergleich mit dessen längerer Kathete.');
            else r.push(A.art === 'e' ? 'Untere Schranke: Die Hypotenuse des Hilfsdreiecks ist länger als jede seiner Katheten. Welche ist die längere?' : 'Untere Schranke: Die Raumdiagonale ist länger als jede Kante. Welche ist die längste?');
          }
          if (!stimmt(e.o, A.o)){
            if (A.art === 'e' && stimmt(e.o, A.sum)) r.push('Die obere Schranke stimmt, es geht aber enger: Der Umweg über die Bodendiagonale ist kürzer als der Weg über drei Kanten.');
            else r.push(A.art === 'e' ? 'Obere Schranke: Der direkte Weg ist kürzer als der Umweg über Bodendiagonale und Höhe zusammen.' : 'Obere Schranke: Der direkte Weg ist kürzer als der Weg über drei Kanten zusammen.');
          }
          return r.join(' '); },
        loesung: function(A){ return A.art === 'e' ? A.u + ' \\lt d \\lt ' + A.e + ' + ' + A.c + ' = ' + A.o : A.u + ' \\lt d \\lt ' + A.o; } },

      /* Winkel der Raumdiagonale gegen den Boden: kleiner, genau oder grösser als 45°? Entscheidend ist der Vergleich
         der Höhe mit der Bodendiagonale — nicht mit den Bodenkanten. */
      'winkel-45': { felder: ['l'], muster: 'Der Winkel ist {l:kleiner als 45°|genau 45°|grösser als 45°}',
        schl: function(A){ return 'w45|' + sortiert([A.a, A.b, A.c]).join('|'); }, eingabe: function(A){ return { l: A.lage }; },
        neu: function(){
          var lage = zufall(['kleiner als 45°', 'kleiner als 45°', 'genau 45°', 'grösser als 45°']), a, b, c, e, tr;
          if (lage === 'genau 45°'){ tr = zufall([[3, 4, 5], [6, 8, 10], [5, 12, 13], [8, 15, 17], [9, 12, 15], [12, 16, 20], [7, 24, 25]]); a = tr[1]; b = tr[0]; c = tr[2]; }
          else for (;;){ a = zufallG(2, 12); b = zufallG(2, 12); e = Math.hypot(a, b);
            if (lage === 'grösser als 45°') c = Math.ceil(e + 0.2) + zufallG(0, 4);
            else c = Math.random() < 0.6 ? Math.max(a, b) + zufallG(0, 3) : zufallG(2, Math.max(a, b));   // oft höher als beide Bodenkanten, aber niedriger als die Bodendiagonale
            if (lage === 'kleiner als 45°' && c > e - 0.2) continue;
            if (Math.abs(c - e) < 0.2) continue;
            break; }
          e = Math.hypot(a, b);
          return { lage: lage, a: a, b: b, c: c, e: e, falle: c > Math.max(a, b) && c < e,
            text: 'Ein Quader ist \\(' + a + '\\,\\text{cm}\\) breit, \\(' + b + '\\,\\text{cm}\\) tief und \\(' + c + '\\,\\text{cm}\\) hoch. Entscheide ohne Winkelfunktion: Wie gross ist der Winkel zwischen seiner Raumdiagonale und dem Boden?' }; },
        fehler: function(A){ return andere(['kleiner als 45°', 'genau 45°', 'grösser als 45°'], A.lage).map(function(l){ return [{ l: l }, null]; }); },
        pruefen: function(A, e){
          if (e.l === A.lage) return null;
          if (A.falle && e.l === 'grösser als 45°') return 'Die Höhe ist zwar grösser als beide Bodenkanten. Verglichen wird aber mit der Ankathete des Hilfsdreiecks — und das ist keine Kante.';
          return 'Bei \\(45°\\) sind Gegenkathete und Ankathete gleich lang. Welche zwei Strecken sind das im Hilfsdreieck? Vergleich ihre Längen.'; },
        loesung: function(A){ var gl_ = Math.abs(A.c - A.e) < 1e-9; return '\\overline{AC} = \\sqrt{' + A.a + '^2 + ' + A.b + '^2} ' + zz(A.e) + ';\\ c = ' + A.c + (gl_ ? ' = ' : A.c < A.e ? ' \\lt ' : ' \\gt ') + '\\overline{AC}'; } }
    };

    /* Sonderwerte: Ein Wurf, bei dem eine der hinterlegten falschen Rechnungen den Sollwert selbst liefert (45°: Quotient
       verkehrt herum gibt wieder 45°; fehlende Kante 1: «Wurzel vergessen» gibt wieder 1), verdeckt den Denkfehler — die
       falsche Rechnung zählte als richtig. Solche Würfe fallen weg. Der Vergleich mit 45° hat seinen eigenen Typ. */
    ['raumdiagonale', 'winkel-ge', 'ebenenwinkel'].forEach(function(n){ var t = TYPEN[n], roh = t.neu;
      t.neu = function(){ var A, v = 0;
        do { A = roh.call(t); } while (v++ < 200 && A.falsch && A.falsch.some(function(x){ var w = r2(x[0]); return isFinite(w) && Math.abs(w - A.soll) <= 0.07; }));
        return A; }; });

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false, gesehen = [];
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'), zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        for (var v = 0; v < 40 && (gesperrt(T, A) || (T.schl && gesehen.indexOf(T.schl(A)) >= 0)); v++) A = T.neu();
        if (T.schl){ gesehen.push(T.schl(A)); if (gesehen.length > 12) gesehen.shift(); }   // keine Aufgabe zweimal in der laufenden Serie
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T; box.__sperre = SPERRE;
        auf.innerHTML = A.text;
        var html = T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="decimal" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">';
            return '<select aria-label="' + f + '" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        if (T.vorbereiten) T.vorbereiten(box, A);
        var bild = box.querySelector('.ue-bild');
        if (bild){ while (bild.firstChild) bild.removeChild(bild.firstChild); if (T.zeichne) T.zeichne(bild, A); }
        setzen(auf);
      }
      function pruefen(){
        if (geloest) return;
        var e = {}, leer = false, kaputt = false, komma = false;
        ein.querySelectorAll('select').forEach(function(w){ e[w.dataset.f] = w.value; if (!w.value) leer = true; });
        ein.querySelectorAll('input').forEach(function(i){ var r = zahl(i.value); e[i.dataset.f] = r.wert; if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; if (r.komma) komma = true; i.classList.toggle('falsch', !r.leer && isNaN(r.wert)); });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = 'Fülle alle Felder aus.'; return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>12</code> oder <code>4.8</code> — ohne Einheit, ohne Rechenzeichen.'; return; }
        versuche++;
        var f = T.pruefen(A, e);
        if (f === null){
          serie = versuche === 1 ? serie + 1 : 0; geloest = true;
          rueck.className = 'ue-rueck richtig';
          rueck.innerHTML = '✓ Richtig' + (komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + (T.gut ? '. ' + T.gut(A) : '') + ' <button type="button" class="ue-weiter">Nächste</button>';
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

  /* ---------- Figuren zu den Aufgaben: <svg class="geo-mini" data-fig='[…]' data-fenster="x0,x1,y0">
       Einträge: ["v", [[x,y],…], cls] Vieleck · ["s", [x,y], [x,y], cls] Strecke · ["g", [x,y], [x,y], cls] Gerade ·
       ["k", [x,y], r, cls] Kreis · ["t", [x,y], "Text", cls, dx, dy, anker] · ["p", [x,y]] Punkt ·
       ["r", [x,y], [dx,dy], [dx,dy]] rechter Winkel · ["w", Scheitel, [x,y], [x,y], "Text", rpx, cls] Winkelbogen
       (mit cls gefüllt, z. B. "w-a") · ["f", [[x,y],…], cls] Fläche ohne Rand (Raumbild) · ["n", [x,y], "1"] Nummer im Kreis.
       Raumbilder rechnet seite.py mit raum.py in Bildkoordinaten um. ---------- */
  document.querySelectorAll('svg.geo-mini[data-fig]').forEach(function(svg){
    var fe = (svg.dataset.fenster || '-1,9,-1').split(',').map(Number), b = +(svg.dataset.breite || 220), h = +(svg.dataset.hoehe || 150);
    var F = Flaeche(svg, { w: b, h: h, x0: fe[0], x1: fe[1], y0: fe[2], karo: svg.dataset.karo === 'ja' ? 1 : false });
    JSON.parse(svg.dataset.fig).forEach(function(e){
      var t = e[0];
      if (t === 'v') F.vieleck(e[1], e[2] || 'figur');
      else if (t === 's') F.strecke(e[1], e[2], e[3] || 'hilfe');
      else if (t === 'g') F.gerade(e[1], e[2], e[3] || 'hilfe2');
      else if (t === 'k') F.kreis(e[1], e[2], e[3] || 'umkreis');
      else if (t === 't') F.text(e[1], e[2], e[3] || 'mass', e[4], e[5], e[6]);
      else if (t === 'p') F.punkt(e[1]);
      else if (t === 'r') F.rechts(e[1], e[2], e[3], '');
      else if (t === 'f') F.vieleck(e[1], e[2] || 'r-flaeche');
      else if (t === 'n'){ F.kreis(e[1], 9 / F.s, 'nr-kreis'); F.text(e[1], e[2], 'nummer', 0, 4.5); }
      else if (t === 'w') winkelMarke(F, e[1], e[2], e[3], e[5] || 20, e[6] || 'winkelbogen', e[4], 'winkel klein', !!e[6]);
    });
    svg.setAttribute('role', 'img');
  });
})();
</script>
