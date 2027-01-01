<script>
/* Leitprogramm Ebenen im Raum — Arbeitsbereiche mit Aufgabenleiste (Ebenen im drehbaren Raumbild), Übungen mit
   Rückmeldung, Figuren zu den Aufgaben. Gerüst (Flaeche, Leiste, arbeitsbereich, Raumbild, Übungsrahmen) wie im
   Leitprogramm Raumgeometrie-Grundlagen (scripts/lp/raumgeometrie-grundlagen/seite.js), Inhalte neu.
   Notation wie auf der Themenseite 4.3d: E: r = r_A + s·u + t·v (Stützpunkt A, Spannvektoren u und v, Parameter s, t),
   Gerade g mit dem Parameter r; Vektoren als Spalten, Punkte als (x | y | z).
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Spannvektor u und Parameter s · orange = Spannvektor v und
   Parameter t · grün = der gesuchte Punkt, das Ergebnis · violett getönt = die Ebene · dunkel = die Gerade g und
   gegebene Punkte · rot = Fehler. Dezimalpunkt; gerundet mit «≈». */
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
    s = s.replace(/^(-?\d+)\.$/, '$1');      // «3.» gilt als 3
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
     Unterschied zu den Animationen der Themenseite 4.3d: Dort zeigt eine Animation eine Beziehung, frei bedienbar.
     Hier trägt die Figur Aufgaben: Figur verändern (Regler) oder Grösse berechnen und eingeben. Gefragte Werte stehen
     nicht im Bild, bevor die Antwort stimmt.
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
        if (f.optionen) return '<label class="g-feld"><span>' + f.label + '</span><select data-n="' + f.name + '" aria-label="' + f.name + '"><option value="">?</option>'
          + f.optionen.map(function(o){ return '<option value="' + o[0] + '">' + o[1] + '</option>'; }).join('') + '</select></label>';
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
    function malen(w){ F.leeren(); F.__ecken = null; var t = o.zeichnen(F, w, { aufgabe: aufgabe, wahl: aufgabe && aufgabe.wahl ? wahl : null }); entzerren(F, o.fenster.w, o.fenster.h); return t; }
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
    /* Ansicht auch durch horizontales Ziehen im Bild drehen (Maus und Finger); das Bild folgt dem Regler «Ansicht drehen».
       touch-action: pan-y (seite.css, .drehbar) lässt dem Finger das vertikale Scrollen der Seite. */
    if (regler.az){
      svgEl.classList.add('drehbar');
      var zug = null;
      svgEl.addEventListener('pointerdown', function(ev){ if (ev.button) return; zug = { x: ev.clientX, az: +regler.az.value, id: ev.pointerId };
        if (svgEl.setPointerCapture) try { svgEl.setPointerCapture(ev.pointerId); } catch (e){} });
      svgEl.addEventListener('pointermove', function(ev){ if (!zug || ev.pointerId !== zug.id) return;
        var a = regler.az, st = +a.step || 1, neu = zug.az - (ev.clientX - zug.x) * 0.3;
        neu = Math.max(+a.min, Math.min(+a.max, Math.round(neu / st) * st));
        if (neu === +a.value) return;
        a.value = neu; a.dispatchEvent(new Event('input', { bubbles: true })); });
      ['pointerup', 'pointercancel'].forEach(function(n){ svgEl.addEventListener(n, function(){ zug = null; }); });
    }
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

  /* ---------- Ebenen im Raumbild: gemeinsame Helfer ----------
     Koordinaten wie auf der Themenseite 4.3d: x nach rechts, y in die Tiefe, z nach oben. Senkrechte Parallelprojektion
     Sicht(az, 30°); bei 30° Aufsicht wird in keinem der fünf Arbeitsbereiche eine Ebene zum Strich (zahlen.py rechnet
     es für jede Reglerstellung nach). Eine Farbe, eine Bedeutung — auf der Seite wie in den Clips:
     blau = Spannvektor u und Parameter s · orange = Spannvektor v und Parameter t · grün = der gesuchte Punkt, das
     Ergebnis · violett getönt = die Ebene · dunkel = die Gerade g und gegebene Punkte · rot = Fehler. */
  var ELV = 30;
  function vek(v){ return '\\begin{pmatrix} ' + z(v[0]) + ' \\\\ ' + z(v[1]) + ' \\\\ ' + z(v[2]) + ' \\end{pmatrix}'; }
  function pkt(v){ return '(' + z(v[0]) + ' \\mid ' + z(v[1]) + ' \\mid ' + z(v[2]) + ')'; }
  /* Ebenengleichung mit farbigen Gliedern: Die Farbe hängt am HTML-Rahmen, nicht an der Formel (hell und dunkel). */
  function glE(A, u, v, name){
    return '\\(' + (name || 'E') + '\\!:\\ \\vec r = ' + vek(A) + ' +\\) <span class="tx-blau">\\(s\\,' + vek(u) + '\\)</span> \\(+\\) <span class="tx-orange">\\(t\\,' + vek(v) + '\\)</span>'; }
  function glG(Q, d, name){ return '\\(' + (name || 'g') + '\\!:\\ \\vec r = ' + vek(Q) + ' + r\\,' + vek(d) + '\\)'; }
  function pfeil(F, a, b, cls){
    F.strecke(a, b, cls);
    var A = F.px(a), B = F.px(b), L = Math.hypot(B[0] - A[0], B[1] - A[1]); if (L < 7) return;
    var ux = (B[0] - A[0]) / L, uy = (B[1] - A[1]) / L, sp = 10, q = 0.4;
    el(F.ebene, 'polygon', { 'class': 'spitze ' + cls, points: [[B[0] + ux * 2, B[1] + uy * 2], [B[0] - ux * sp - uy * sp * q, B[1] - uy * sp + ux * sp * q], [B[0] - ux * sp + uy * sp * q, B[1] - uy * sp - ux * sp * q]]
      .map(function(p){ return p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join(' ') });
  }
  /* Vektorname mit Pfeil darüber (u, v), an der Stelle p um (dx, dy) Pixel versetzt */
  function vname(F, p, t, cls, dx, dy){
    var e = F.text(p, t, 'vname ' + cls, dx, dy), x = +e.getAttribute('x'), y = +e.getAttribute('y');
    el(F.ebene, 'path', { 'class': 'vpfeil ' + cls, d: 'M' + (x - 5) + ' ' + (y - 12) + ' h10 m-3.2 -2.6 l3.2 2.6 l-3.2 2.6' });
  }
  function achsen3(F, S, L){
    var o = S.p([0, 0, 0]);
    [['x', [L[0], 0, 0]], ['y', [0, L[1], 0]], ['z', [0, 0, L[2]]]].forEach(function(a, i){
      var q = S.p(a[1]), dx = q[0] - o[0], dy = q[1] - o[1], l = Math.hypot(dx, dy) || 1, j, e;
      pfeil(F, o, q, 'achse3');
      for (j = 1; j < L[i] - 0.3; j++){ e = [0, 0, 0]; e[i] = j; F.kreis(S.p(e), 1.7 / F.s, 'tick3'); }
      F.text(q, a[0], 'achsname3', 11 * dx / l, -11 * dy / l + 4);
    });
  }
  /* Ebenenstück A + s·u + t·v für s0 ≤ s ≤ s1, t0 ≤ t ≤ t1 als getöntes Parallelogramm mit Gitterlinien bei ganzen s, t */
  function ebene3(F, S, A, u, v, b, cls){
    function P(s, t){ return S.p(plus(A, u, s, v, t)); }
    var i;
    F.vieleck([P(b[0], b[2]), P(b[1], b[2]), P(b[1], b[3]), P(b[0], b[3])], cls || 'r-ebene');
    for (i = Math.ceil(b[0] + 1e-9); i < b[1] - 1e-9; i++) F.strecke(P(i, b[2]), P(i, b[3]), 'e-gitter');
    for (i = Math.ceil(b[2] + 1e-9); i < b[3] - 1e-9; i++) F.strecke(P(b[0], i), P(b[1], i), 'e-gitter');
    return P;
  }
  /* Schilder entzerren: Zuerst stehen Masse und Vektornamen, dann die Punktnamen, zuletzt x, y, z. Überdeckt ein Schild ein
     schon gesetztes oder einen fremden Punkt oder ragt es aus dem Bild, rückt es an die nächste freie Stelle (höchstens
     30 Bildeinheiten). Die Kästen kommen aus getBBox, passen also zur grösseren Schrift am Handy. */
  function entzerren(F, W, H){
    var T = [].slice.call(F.ebene.querySelectorAll('text')); if (!T.length || !T[0].getBBox) return;
    var pkte = [].slice.call(F.ebene.querySelectorAll('circle.g-pkt')).map(function(c){ var x = +c.getAttribute('cx'), y = +c.getAttribute('cy'); return [x - 4, y - 4, x + 4, y + 4]; });
    function rang(e){ var c = e.getAttribute('class'); return /achsname3/.test(c) ? 3 : /ecke/.test(c) ? (/loes/.test(c) ? 1 : 2) : 0; }
    function schnitt_(a, b){ return a[0] < b[2] - 0.5 && a[2] > b[0] + 0.5 && a[1] < b[3] - 0.5 && a[3] > b[1] + 0.5; }
    var wege = [[0, 0]], r, w; for (r = 4; r <= 30; r += 3) for (w = 0; w < 360; w += 30) wege.push([r * cosG(w), r * sinG(w)]);
    var fest = [];
    T.map(function(e, i){ return [rang(e), i, e]; }).sort(function(a, b){ return a[0] - b[0] || a[1] - b[1]; }).forEach(function(q){
      var e = q[2], b; try { b = e.getBBox(); } catch (x){ return; }
      if (!b.width) return;
      var y = +e.getAttribute('y'), h = b.height, v = /vname/.test(e.getAttribute('class')), i, k, d, box;
      var K0 = [b.x, y - h * 0.58 - (v ? 5 : 0), b.x + b.width, y + h * 0.06];      // Buchstabenhöhe statt Zeilenhöhe
      for (i = 0; i < wege.length; i++){ d = wege[i]; box = [K0[0] + d[0], K0[1] + d[1], K0[2] + d[0], K0[3] + d[1]];
        if (box[0] < 2 || box[1] < 2 || box[2] > W - 2 || box[3] > H - 2) continue;
        if (fest.some(function(f){ return schnitt_(box, f); }) || pkte.some(function(f){ return schnitt_(box, f); })) continue;
        break; }
      if (i === wege.length){ i = 0; d = wege[0]; box = K0; }
      fest.push(box);
      if (i){ k = 'translate(' + d[0].toFixed(1) + ' ' + d[1].toFixed(1) + ')'; e.setAttribute('transform', k);
        if (v && e.nextSibling && /vpfeil/.test(e.nextSibling.getAttribute('class'))) e.nextSibling.setAttribute('transform', k); }
    });
  }
  /* Liegt der Raumpunkt P vom Betrachter aus hinter dem Ebenenstück A + s·u + t·v (b = [s0, s1, t0, t1])? */
  function hinterStueck(S, A, u, v, b, P){
    var n = kreuz(u, v), nd = skal(n, S.d); if (Math.abs(nd) < 1e-9) return false;
    var l = -skal(n, v3(A, P)) / nd; if (l < 1e-9) return false;      // l > 0: Die Sehlinie trifft die Ebene vor P
    var w = v3(A, plus(P, S.d, l)), uu = skal(u, u), vv = skal(v, v), uv = skal(u, v), D = uu * vv - uv * uv;
    var s = (skal(w, u) * vv - skal(w, v) * uv) / D, t = (skal(w, v) * uu - skal(w, u) * uv) / D;
    return s >= b[0] && s <= b[1] && t >= b[2] && t <= b[3];
  }
  function kollinear(u, v){ return norm3(kreuz(u, v)) < 1e-9; }
  /* Punkt mit Namen; der Name weicht vom Schwerpunkt m (Bildkoordinaten) weg nach aussen */
  function punktName(F, p, name, cls, dx, dy){ F.punkt(p, 'g-pkt ' + (cls || '')); if (name) F.text(p, name, 'ecke ' + (cls || ''), dx == null ? 10 : dx, dy == null ? -8 : dy); }

  /* ---------- Kapitel 1: die Ebene aufspannen ----------
     Unterschied zur Animation «Dachfläche» der Themenseite 4.3d: Dort führen zwei Regler einen Punkt über ein Pultdach,
     gezeigt im Grundriss. Hier steht eine allgemeine Ebene im Raumbild; die Leiste verlangt Punkte zu gegebenen
     Parametern und umgekehrt, und ein dritter Regler dreht v in die Richtung von u, bis vom Gitter nur eine Gerade
     bleibt. Start: E: r = (0|1|1) + s(2|0|1) + t(0|2|0), s = 1, t = 1. */
  arbeitsbereich('sim1', {
    fenster: { w: 560, h: 330, x0: -4.5, x1: 11.0, y0: -2.8, karo: false },
    zeichnen: function(F, w, k){
      var a = k.aufgabe || {}, S = Sicht(w.az, ELV), A = [0, 1, 1], u = [2, 0, 1], v = [2 * w.k, 2 - w.k, w.k], ko = kollinear(u, v);
      achsen3(F, S, [5, 4.5, 4]);
      var P = ebene3(F, S, A, u, v, [-1, 3, -1, w.k > 1 ? 1 : 2]), X = plus(A, u, w.s, v, w.t);
      F.strecke(P(0, 0), P(w.s, 0), 'weg-s'); F.strecke(P(w.s, 0), P(w.s, w.t), 'weg-t');
      pfeil(F, P(0, 0), P(1, 0), 'vek-u'); pfeil(F, P(0, 0), P(0, 1), 'vek-v');
      vname(F, P(1, 0), 'u', 'vek-u', 4, 18); vname(F, P(0, 1), 'v', 'vek-v', -12, -6);
      punktName(F, P(0, 0), 'A', '', -11, 14);
      punktName(F, P(w.s, w.t), 'P', 'loes', 11, -9);
      var text = glE(A, u, v) + '<br>\\(s = ' + z(w.s) + '\\), \\(t = ' + z(w.t) + '\\): ';
      if (a.zeile === false && !w.richtig) text += 'Punkt \\(P\\) — berechne ihn.';
      else text += '\\(P' + pkt(X) + '\\)';
      if (ko) text += ' — <b>\\(\\vec v = 2\\,\\vec u\\): kollinear, es bleibt nur eine Gerade.</b>';
      return text;
    },
    aufgaben: [
      { text: 'Zieh an \\(s\\) und \\(t\\): Der grüne Punkt \\(P\\) geht von \\(A\\) aus \\(s\\) Schritte entlang \\(\\vec u\\) und \\(t\\) Schritte entlang \\(\\vec v\\). Stell \\(s = 2\\) und \\(t = 1\\) ein.',
        setup: function(s){ s.sperre('k'); }, probe: { s: 2, t: 1 }, ziel: function(w){ return w.s === 2 && w.t === 1; },
        loesung: 'Zwei Schritte \\(\\vec u\\), ein Schritt \\(\\vec v\\): \\(P(0 + 4 + 0 \\mid 1 + 0 + 2 \\mid 1 + 2 + 0) = P(4 \\mid 3 \\mid 3)\\). Gerechnet wird Komponente für Komponente.' },
      { text: 'Berechne den Punkt für \\(s = 3\\) und \\(t = -1\\) — erst rechnen, dann mit den Reglern nachsehen.', zeile: false, setup: function(s){ s.sperre('k'); },
        frage: [{ name: 'x', label: '\\(P(\\)', einheit: '\\(\\mid\\)', soll: 6, tol: 0.001, fehler: [[-2, '\\(s\\) und \\(t\\) vertauscht? \\(s = 3\\) gehört zu \\(\\vec u\\): \\(x = 0 + 3 \\cdot 2 + (-1) \\cdot 0\\).']], tipp: '\\(x = 0 + 3 \\cdot 2 + (-1) \\cdot 0\\).' },
                { name: 'y', label: '', einheit: '\\(\\mid\\)', soll: -1, tol: 0.001, fehler: [[3, 'Vorzeichen: \\(t = -1\\), also \\(1 + 3 \\cdot 0 + (-1) \\cdot 2\\).'], [-2, 'Der Stützpunkt gehört dazu: \\(y = 1 + \\dots\\)']], tipp: '\\(y = 1 + 3 \\cdot 0 + (-1) \\cdot 2\\).' },
                { name: 'z', label: '', einheit: '\\()\\)', soll: 4, tol: 0.001, fehler: [[3, 'Der Stützpunkt gehört dazu: \\(z = 1 + 3 \\cdot 1 + \\dots\\)']], tipp: '\\(z = 1 + 3 \\cdot 1 + (-1) \\cdot 0\\).' }],
        loesung: '\\(P(6 \\mid -1 \\mid 4)\\). Ein negativer Parameter heisst: gegen die Richtung des Vektors.' },
      { text: 'Führe \\(P\\) auf den Punkt \\((-2 \\mid 4 \\mid 0)\\). Welche Parameter gehören dazu?', setup: function(s){ s.sperre('k'); },
        probe: { s: -1, t: 1.5 }, ziel: function(w){ return w.s === -1 && w.t === 1.5; },
        loesung: '\\(s = -1\\), \\(t = 1.5\\). Probe: \\((0 - 2 + 0 \\mid 1 + 0 + 3 \\mid 1 - 1 + 0) = (-2 \\mid 4 \\mid 0)\\). Auch halbe Schritte sind erlaubt: \\(s\\) und \\(t\\) dürfen jede reelle Zahl sein.' },
      { text: 'Führe \\(P\\) genau auf den Stützpunkt \\(A\\).', setup: function(s){ s.sperre('k'); },
        probe: { s: 0, t: 0 }, ziel: function(w){ return w.s === 0 && w.t === 0; },
        loesung: '\\(s = 0\\) und \\(t = 0\\): kein Schritt, es bleibt der Stützpunkt \\(A(0 \\mid 1 \\mid 1)\\).' },
      { text: 'Jetzt der dritte Regler: Er dreht \\(\\vec v\\). Dreh so weit, dass vom Gitter nur noch eine Gerade bleibt.',
        probe: { k: 2 }, ziel: function(w){ return w.k === 2; },
        loesung: 'Jetzt ist \\(\\vec v = 2 \\cdot \\vec u\\): Beide Vektoren liegen auf derselben Geraden, sie sind kollinear. Schritte entlang \\(\\vec v\\) führen nicht mehr aus der Geraden hinaus — es entsteht keine Ebene.' },
      { text: 'Welcher Vektor spannt mit \\(\\vec u = ' + vek([2, 0, 1]) + '\\) <b>keine</b> Ebene auf? (1) \\(' + vek([1, 0, 2]) + '\\), (2) \\(' + vek([-4, 0, -2]) + '\\), (3) \\(' + vek([2, 1, 1]) + '\\)', setup: function(s){ s.sperre('k'); },
        frage: [{ name: 'Nummer', label: 'Vektor Nummer', einheit: '', soll: 2, tol: 0.001, fehler: [[1, 'Die Komponenten sind vertauscht, nicht vervielfacht: Aus \\(2\\) wird \\(1\\) (Faktor \\(\\tfrac{1}{2}\\)), aus \\(1\\) wird \\(2\\) (Faktor \\(2\\)). Kollinear verlangt denselben Faktor in jeder Komponente.'], [3, 'Die zweite Komponente ist \\(1\\), bei \\(\\vec u\\) ist sie \\(0\\): Kein Faktor macht aus \\(0\\) eine \\(1\\).']], tipp: 'Gib 1, 2 oder 3 ein. Gesucht ist ein Vielfaches von \\(\\vec u\\).' }],
        loesung: '\\(' + vek([-4, 0, -2]) + ' = -2 \\cdot \\vec u\\): kollinear, auch mit negativem Faktor.' }
    ]
  });

  /* ---------- Kapitel 2: Ebene durch drei Punkte ----------
     Eigene Figur (keine Animation der Themenseite): A(1|1|1) und B(3|2|2) sind fest, C(5|3|c) fährt am Regler auf und
     ab. Die Leiste lässt die Spannvektoren AB und AC berechnen und sucht die Stellung, in der die drei Punkte auf einer
     Geraden liegen (c = 3). Start: c = 1. */
  arbeitsbereich('sim2', {
    fenster: { w: 560, h: 440, x0: -3.5, x1: 12.8, y0: -3.2, karo: false },
    zeichnen: function(F, w, k){
      var a = k.aufgabe || {}, S = Sicht(w.az, ELV), A = [1, 1, 1], B = [3, 2, 2], C = [5, 3, w.c], u = v3(A, B), v = v3(A, C), ko = kollinear(u, v);
      achsen3(F, S, [6, 4.5, 5.5]);
      var P = ebene3(F, S, A, u, v, [-0.25, 1.25, -0.25, 1.25]);
      pfeil(F, P(0, 0), P(1, 0), 'vek-u'); pfeil(F, P(0, 0), P(0, 1), 'vek-v');
      if (a.vier) { F.strecke(P(1, 0), P(1, 1), 'hilfe2'); F.strecke(P(0, 1), P(1, 1), 'hilfe2'); punktName(F, P(1, 1), 'D', w.richtig ? 'loes' : '', 10, -8); }
      punktName(F, P(0, 0), 'A', '', -11, 13); punktName(F, P(1, 0), 'B', '', -4, -11); punktName(F, P(0, 1), 'C', '', 12, 4);
      var text = '\\(A' + pkt(A) + '\\), \\(B' + pkt(B) + '\\), \\(C' + pkt(C) + '\\)<br>';
      if (a.zeile === false && !w.richtig) text += 'Spannvektoren: <span class="tx-blau">\\(\\vec u = \\overrightarrow{AB}\\)</span>, <span class="tx-orange">\\(\\vec v = \\overrightarrow{AC}\\)</span>';
      else text += '<span class="tx-blau">\\(\\overrightarrow{AB} = ' + vek(u) + '\\)</span>, <span class="tx-orange">\\(\\overrightarrow{AC} = ' + vek(v) + '\\)</span>' + (ko ? ' — <b>kollinear: keine Ebene</b>' : '');
      return text;
    },
    aufgaben: [
      { text: 'Drei Punkte: \\(A\\) und \\(B\\) sind fest, \\(C\\) fährt am Regler auf und ab. Beobachte, wie die Ebene mitschwenkt, und stell \\(C\\) auf die Höhe \\(5\\).', zeile: false,
        probe: { c: 5 }, ziel: function(w){ return w.c === 5; },
        loesung: 'Die Ebene geht in jeder Stellung durch alle drei Punkte. Aufgespannt wird sie hier von \\(\\overrightarrow{AB}\\) und \\(\\overrightarrow{AC}\\), den Verbindungsvektoren vom Stützpunkt \\(A\\) zu den beiden anderen Punkten.' },
      { text: 'Berechne den Spannvektor \\(\\vec u = \\overrightarrow{AB}\\) aus \\(A(1 \\mid 1 \\mid 1)\\) und \\(B(3 \\mid 2 \\mid 2)\\).', zeile: false,
        frage: [{ name: 'ux', label: '\\(\\overrightarrow{AB} = (\\)', einheit: '\\(\\mid\\)', soll: 2, tol: 0.001, fehler: [[-2, 'Das ist \\(\\overrightarrow{BA}\\). Gerechnet wird Spitze minus Fuss: \\(B - A\\).'], [3, 'Das ist die Koordinate von \\(B\\). Der Vektor von \\(A\\) nach \\(B\\) ist die Differenz \\(B - A\\).'], [4, 'Addiert? Der Vektor von \\(A\\) nach \\(B\\) ist die Differenz \\(B - A\\).']], tipp: 'Spitze minus Fuss: \\(3 - 1\\).' },
                { name: 'uy', label: '', einheit: '\\(\\mid\\)', soll: 1, tol: 0.001, fehler: [[-1, 'Das ist \\(\\overrightarrow{BA}\\). Gerechnet wird Spitze minus Fuss: \\(B - A\\).'], [2, 'Das ist die Koordinate von \\(B\\). Gesucht ist die Differenz \\(B - A\\).'], [3, 'Addiert? Gesucht ist die Differenz \\(B - A\\).']], tipp: 'Spitze minus Fuss: \\(2 - 1\\).' },
                { name: 'uz', label: '', einheit: '\\()\\)', soll: 1, tol: 0.001, fehler: [[-1, 'Das ist \\(\\overrightarrow{BA}\\). Gerechnet wird Spitze minus Fuss: \\(B - A\\).'], [2, 'Das ist die Koordinate von \\(B\\). Gesucht ist die Differenz \\(B - A\\).'], [3, 'Addiert? Gesucht ist die Differenz \\(B - A\\).']], tipp: 'Spitze minus Fuss: \\(2 - 1\\).' }],
        loesung: '\\(\\overrightarrow{AB} = ' + vek([2, 1, 1]) + '\\).' },
      { text: '\\(C\\) steht auf der Höhe \\(0\\): \\(C(5 \\mid 3 \\mid 0)\\). Berechne \\(\\vec v = \\overrightarrow{AC}\\).', zeile: false, setup: function(s){ s.setze({ c: 0 }); s.sperre('c'); },
        frage: [{ name: 'vx', label: '\\(\\overrightarrow{AC} = (\\)', einheit: '\\(\\mid\\)', soll: 4, tol: 0.001, fehler: [[-4, 'Das ist \\(\\overrightarrow{CA}\\). Gerechnet wird \\(C - A\\).'], [5, 'Das ist die Koordinate von \\(C\\). Gesucht ist die Differenz \\(C - A\\).'], [2, 'Das ist \\(\\overrightarrow{BC} = C - B\\). Auch dieser Vektor liegt in der Ebene — verlangt ist hier aber \\(\\overrightarrow{AC} = C - A\\).']], tipp: '\\(5 - 1\\).' },
                { name: 'vy', label: '', einheit: '\\(\\mid\\)', soll: 2, tol: 0.001, fehler: [[-2, 'Das ist \\(\\overrightarrow{CA}\\). Gerechnet wird \\(C - A\\).'], [3, 'Das ist die Koordinate von \\(C\\). Gesucht ist die Differenz \\(C - A\\).'], [1, 'Das ist \\(\\overrightarrow{BC} = C - B\\). Auch dieser Vektor liegt in der Ebene — verlangt ist hier aber \\(\\overrightarrow{AC} = C - A\\).']], tipp: '\\(3 - 1\\).' },
                { name: 'vz', label: '', einheit: '\\()\\)', soll: -1, tol: 0.001, fehler: [[1, 'Vorzeichen: \\(0 - 1\\). Gerechnet wird \\(C - A\\), nicht \\(A - C\\).'], [0, 'Das ist die Koordinate von \\(C\\). Gesucht ist die Differenz \\(C - A\\).'], [-2, 'Das ist \\(\\overrightarrow{BC} = C - B\\). Auch dieser Vektor liegt in der Ebene — verlangt ist hier aber \\(\\overrightarrow{AC} = C - A\\).']], tipp: '\\(0 - 1\\).' }],
        loesung: '\\(\\overrightarrow{AC} = ' + vek([4, 2, -1]) + '\\), und damit \\(E\\!:\\ \\vec r = ' + vek([1, 1, 1]) + ' + s\\,' + vek([2, 1, 1]) + ' + t\\,' + vek([4, 2, -1]) + '\\).' },
      { text: 'Schieb \\(C\\) so, dass die drei Punkte <b>keine</b> Ebene mehr festlegen.',
        probe: { c: 3 }, ziel: function(w){ return w.c === 3; },
        loesung: 'Bei \\(C(5 \\mid 3 \\mid 3)\\) ist \\(\\overrightarrow{AC} = ' + vek([4, 2, 2]) + ' = 2 \\cdot \\overrightarrow{AB}\\): Die drei Punkte liegen auf einer Geraden. Durch eine Gerade gehen unendlich viele Ebenen — festgelegt ist keine.' },
      { text: '\\(C(5 \\mid 3 \\mid 5)\\). Der Punkt \\(D\\) gehört zu \\(s = 1\\) und \\(t = 1\\): Er ergänzt \\(A\\), \\(B\\), \\(C\\) zum Parallelogramm. Berechne \\(D\\).', zeile: false, vier: true, setup: function(s){ s.setze({ c: 5 }); s.sperre('c'); },
        frage: [{ name: 'x', label: '\\(D(\\)', einheit: '\\(\\mid\\)', soll: 7, tol: 0.001, fehler: [[6, 'Der Stützpunkt gehört dazu: \\(D = A + \\overrightarrow{AB} + \\overrightarrow{AC}\\).'], [9, 'Die Ortsvektoren von \\(A\\), \\(B\\), \\(C\\) addiert? Addiert werden \\(A\\) und die beiden <b>Spann</b>vektoren.']], tipp: '\\(x = 1 + 2 + 4\\).' },
                { name: 'y', label: '', einheit: '\\(\\mid\\)', soll: 4, tol: 0.001, fehler: [[3, 'Der Stützpunkt gehört dazu: \\(D = A + \\overrightarrow{AB} + \\overrightarrow{AC}\\).'], [6, 'Die Ortsvektoren von \\(A\\), \\(B\\), \\(C\\) addiert? Addiert werden \\(A\\) und die beiden <b>Spann</b>vektoren.']], tipp: '\\(y = 1 + 1 + 2\\).' },
                { name: 'z', label: '', einheit: '\\()\\)', soll: 6, tol: 0.001, fehler: [[5, 'Der Stützpunkt gehört dazu: \\(D = A + \\overrightarrow{AB} + \\overrightarrow{AC}\\).'], [8, 'Die Ortsvektoren von \\(A\\), \\(B\\), \\(C\\) addiert? Addiert werden \\(A\\) und die beiden <b>Spann</b>vektoren.']], tipp: '\\(z = 1 + 1 + 4\\).' }],
        loesung: '\\(\\overrightarrow{AC} = ' + vek([4, 2, 4]) + '\\), also \\(D(1 + 2 + 4 \\mid 1 + 1 + 2 \\mid 1 + 1 + 4) = D(7 \\mid 4 \\mid 6)\\).' },
      { text: 'Dieselbe Ebene, aber mit \\(B\\) als Stützpunkt und \\(C(5 \\mid 3 \\mid 5)\\): Berechne den Spannvektor \\(\\overrightarrow{BC}\\).', zeile: false, setup: function(s){ s.setze({ c: 5 }); s.sperre('c'); },
        frage: [{ name: 'x', label: '\\(\\overrightarrow{BC} = (\\)', einheit: '\\(\\mid\\)', soll: 2, tol: 0.001, fehler: [[-2, 'Das ist \\(\\overrightarrow{CB}\\). Gerechnet wird \\(C - B\\).'], [4, 'Das ist \\(\\overrightarrow{AC}\\). Auch dieser Vektor liegt in der Ebene — verlangt ist hier aber \\(\\overrightarrow{BC} = C - B\\).']], tipp: '\\(5 - 3\\).' },
                { name: 'y', label: '', einheit: '\\(\\mid\\)', soll: 1, tol: 0.001, fehler: [[-1, 'Das ist \\(\\overrightarrow{CB}\\). Gerechnet wird \\(C - B\\).'], [2, 'Das ist \\(\\overrightarrow{AC}\\). Auch dieser Vektor liegt in der Ebene — verlangt ist hier aber \\(\\overrightarrow{BC} = C - B\\).']], tipp: '\\(3 - 2\\).' },
                { name: 'z', label: '', einheit: '\\()\\)', soll: 3, tol: 0.001, fehler: [[-3, 'Das ist \\(\\overrightarrow{CB}\\). Gerechnet wird \\(C - B\\).'], [4, 'Das ist \\(\\overrightarrow{AC}\\). Auch dieser Vektor liegt in der Ebene — verlangt ist hier aber \\(\\overrightarrow{BC} = C - B\\).']], tipp: '\\(5 - 2\\).' }],
        loesung: '\\(\\overrightarrow{BC} = ' + vek([2, 1, 3]) + '\\). Mit \\(\\overrightarrow{BA} = ' + vek([-2, -1, -1]) + '\\) gibt das \\(\\vec r = ' + vek([3, 2, 2]) + ' + s\\,' + vek([-2, -1, -1]) + ' + t\\,' + vek([2, 1, 3]) + '\\): eine andere Gleichung für dieselbe Ebene. Die Parametergleichung ist nicht eindeutig.' }
    ]
  });

  /* ---------- Kapitel 3: Punktprobe ----------
     Eigene Figur: E: r = (1|1|0) + s(2|0|1) + t(0|2|1). Zwei Regler führen den Ebenenpunkt X (grün), ein dritter hebt
     und senkt den Punkt P(5|3|h) (dunkel). Das Lot von P auf X (senkrecht, gestrichelt) zeigt, ob P über, unter oder in
     der Ebene liegt. Die Leiste führt von «x und y legen s und t fest» zu «die dritte Gleichung entscheidet». */
  arbeitsbereich('sim3', {
    fenster: { w: 560, h: 450, x0: -3.7, x1: 12.2, y0: -3.8, karo: false },
    zeichnen: function(F, w, k){
      var a = k.aufgabe || {}, S = Sicht(w.az, ELV), A = [1, 1, 0], u = [2, 0, 1], v = [0, 2, 1];
      var Pp = a.P || [5, 3, w.h], X = plus(A, u, w.s, v, w.t), drin = gl(X[0], Pp[0]) && gl(X[1], Pp[1]) && gl(X[2], Pp[2]), ueber = gl(X[0], Pp[0]) && gl(X[1], Pp[1]);
      achsen3(F, S, [7.5, 7.5, 6]);
      var P = ebene3(F, S, A, u, v, [-1, 3, -1, 3]);
      F.strecke(P(0, 0), P(w.s, 0), 'weg-s'); F.strecke(P(w.s, 0), P(w.s, w.t), 'weg-t');
      pfeil(F, P(0, 0), P(1, 0), 'vek-u'); pfeil(F, P(0, 0), P(0, 1), 'vek-v');
      vname(F, P(1, 0), 'u', 'vek-u', 2, 18); vname(F, P(0, 1), 'v', 'vek-v', -13, -3);
      punktName(F, P(0, 0), 'A', '', -11, 13);
      if (!a.ohneP){
        /* P im Raum verankern: dünne Senkrechte vom Boden (z = 0) bis P, mit Fusspunkt */
        F.strecke(S.p([Pp[0], Pp[1], 0]), S.p(Pp), 'strahl'); F.kreis(S.p([Pp[0], Pp[1], 0]), 2 / F.s, 'tick3');
        if (ueber && !drin) F.strecke(S.p(X), S.p(Pp), 'hoehe');
        punktName(F, S.p(X), 'X', 'loes', -12, -8);
        var verd = hinterStueck(S, A, u, v, [-1, 3, -1, 3], Pp);
        F.punkt(S.p(Pp), 'g-pkt' + (verd ? ' offen' : '')); F.text(S.p(Pp), a.pname || 'P', 'ecke', 12, -8);
      } else punktName(F, S.p(X), 'X', 'loes', -12, -8);
      var text = glE(A, u, v) + '<br>';
      var hinweis = verd ? '<br><span class="klein-zeile">offener Punkt: von der Ebene verdeckt</span>' : '';
      if (a.zeile) return text + a.zeile + hinweis;
      text += '\\(s = ' + z(w.s) + '\\), \\(t = ' + z(w.t) + '\\): \\(X' + pkt(X) + '\\)';
      text += drin ? ' — <b>\\(P\\) liegt in \\(E\\)</b>' : ueber ? ' — \\(P\\) liegt ' + (Pp[2] > X[2] ? 'über' : 'unter') + ' \\(X\\)' : '';
      return text + hinweis;
    },
    aufgaben: [
      { text: 'Der dunkle Punkt ist \\(P(5 \\mid 3 \\mid 1)\\). Führe den grünen Ebenenpunkt \\(X\\) mit \\(s\\) und \\(t\\) senkrecht über \\(P\\): gleiche \\(x\\)- und gleiche \\(y\\)-Koordinate.', setup: function(s){ s.sperre('h'); },
        probe: { s: 2, t: 1 }, ziel: function(w){ return w.s === 2 && w.t === 1; },
        loesung: 'Die \\(x\\)-Gleichung \\(1 + 2s = 5\\) gibt \\(s = 2\\), die \\(y\\)-Gleichung \\(1 + 2t = 3\\) gibt \\(t = 1\\). Damit sind beide Parameter verbraucht — die Höhe von \\(X\\) liegt fest: \\(z = 0 + 2 + 1 = 3\\). \\(P\\) liegt auf der Höhe \\(1\\), also unter der Ebene.' },
      { text: '\\(X\\) steht über \\(P\\). Heb \\(P\\) mit dem dritten Regler so weit, dass \\(P\\) in der Ebene liegt.', setup: function(s){ s.setze({ s: 2, t: 1 }); s.sperre('s', 't'); },
        probe: { h: 3 }, ziel: function(w){ return w.h === 3; },
        loesung: 'Nur bei \\(z = 3\\) geht auch die dritte Gleichung auf: \\(0 + s + t = 2 + 1 = 3\\). Zwei Gleichungen bestimmen \\(s\\) und \\(t\\), die dritte ist der Test.' },
      { text: 'Punktprobe für \\(P(7 \\mid 5 \\mid 5)\\): Bestimme \\(s\\) und \\(t\\) aus zwei Gleichungen, teste in der dritten. Liegt \\(P\\) in \\(E\\)?', P: [7, 5, 5], zeile: 'Liegt \\(P(7 \\mid 5 \\mid 5)\\) in \\(E\\)? Die Regler helfen beim Nachsehen.', setup: function(s){ s.sperre('h'); },
        frage: [{ name: 's', label: '\\(s =\\)', einheit: '', soll: 3, tol: 0.001, fehler: [[3.5, 'Der Stützpunkt gehört in die Gleichung: \\(1 + 2s = 7\\).'], [2, 'Das ist \\(t\\). \\(s\\) folgt aus der \\(x\\)-Gleichung \\(1 + 2s = 7\\).']], tipp: '\\(x\\)-Gleichung: \\(1 + 2s = 7\\).' },
                { name: 't', label: '\\(t =\\)', einheit: '', soll: 2, tol: 0.001, fehler: [[2.5, 'Der Stützpunkt gehört in die Gleichung: \\(1 + 2t = 5\\).'], [3, 'Das ist \\(s\\). \\(t\\) folgt aus der \\(y\\)-Gleichung \\(1 + 2t = 5\\).']], tipp: '\\(y\\)-Gleichung: \\(1 + 2t = 5\\).' },
                { name: 'liegt', label: '\\(P\\)', optionen: [['1', 'liegt in E'], ['0', 'liegt nicht in E']], einheit: '', soll: 1, tol: 0.001, fehler: [[0, 'Setz \\(s\\) und \\(t\\) in die \\(z\\)-Gleichung ein: \\(0 + s + t\\). Stimmt das mit der \\(z\\)-Koordinate von \\(P\\) überein?']], tipp: 'Prüf die \\(z\\)-Gleichung.' }],
        loesung: '\\(s = 3\\), \\(t = 2\\); Test in der \\(z\\)-Gleichung: \\(0 + 3 + 2 = 5\\). Das ist die \\(z\\)-Koordinate von \\(P\\): \\(P \\in E\\).' },
      { text: 'Punktprobe für \\(Q(3 \\mid 7 \\mid 5)\\). Liegt \\(Q\\) in \\(E\\)?', P: [3, 7, 5], pname: 'Q', zeile: 'Liegt \\(Q(3 \\mid 7 \\mid 5)\\) in \\(E\\)?', setup: function(s){ s.sperre('h'); },
        frage: [{ name: 's', label: '\\(s =\\)', einheit: '', soll: 1, tol: 0.001, fehler: [[1.5, 'Der Stützpunkt gehört in die Gleichung: \\(1 + 2s = 3\\).'], [3, 'Das ist \\(t\\). \\(s\\) folgt aus der \\(x\\)-Gleichung.']], tipp: '\\(x\\)-Gleichung: \\(1 + 2s = 3\\).' },
                { name: 't', label: '\\(t =\\)', einheit: '', soll: 3, tol: 0.001, fehler: [[3.5, 'Der Stützpunkt gehört in die Gleichung: \\(1 + 2t = 7\\).'], [1, 'Das ist \\(s\\). \\(t\\) folgt aus der \\(y\\)-Gleichung.']], tipp: '\\(y\\)-Gleichung: \\(1 + 2t = 7\\).' },
                { name: 'liegt', label: '\\(Q\\)', optionen: [['1', 'liegt in E'], ['0', 'liegt nicht in E']], einheit: '', soll: 0, tol: 0.001, fehler: [[1, 'Die zwei Gleichungen, aus denen du \\(s\\) und \\(t\\) berechnet hast, gehen natürlich auf. Entscheidend ist die dritte: Was gibt \\(0 + s + t\\)?']], tipp: 'Prüf die \\(z\\)-Gleichung.' }],
        loesung: '\\(s = 1\\), \\(t = 3\\); Test: \\(0 + 1 + 3 = 4 \\neq 5\\). \\(Q \\notin E\\): \\(Q\\) liegt eine Einheit über dem Ebenenpunkt \\((3 \\mid 7 \\mid 4)\\).' },
      { text: 'Der Punkt \\(R(-1 \\mid 3 \\mid z)\\) soll in \\(E\\) liegen. Welche \\(z\\)-Koordinate muss er haben?', ohneP: true, zeile: 'Gesucht: \\(z\\) so, dass \\(R(-1 \\mid 3 \\mid z)\\) in \\(E\\) liegt.', setup: function(s){ s.sperre('h'); },
        frage: [{ name: 'z', label: '\\(z =\\)', einheit: '', soll: 0, tol: 0.001, fehler: [[2, 'Vorzeichen: Die \\(x\\)-Gleichung \\(1 + 2s = -1\\) gibt \\(s = -1\\), nicht \\(1\\).'], [1, 'Aus \\(1 + 2s = -1\\) folgt \\(s = -1\\), aus \\(1 + 2t = 3\\) folgt \\(t = 1\\). Setz beide in \\(z = 0 + s + t\\) ein.'], [3, 'Das ist die \\(y\\)-Koordinate. Gesucht ist \\(z = 0 + s + t\\) mit den Parametern aus der \\(x\\)- und der \\(y\\)-Gleichung.']], tipp: 'Zuerst \\(s\\) und \\(t\\) aus der \\(x\\)- und der \\(y\\)-Gleichung, dann \\(z = 0 + s + t\\).' }],
        loesung: '\\(s = -1\\), \\(t = 1\\), also \\(z = 0 - 1 + 1 = 0\\). Hier ist die dritte Gleichung nicht der Test, sie liefert die fehlende Koordinate. So berechnest du in Kapitel 5 die Höhe eines Dachs.' }
    ]
  });

  /* ---------- Kapitel 4: Gerade trifft Ebene ----------
     Unterschied zur Animation «Pultdach im Schrägbild» der Themenseite 4.3d: Dort verschiebt man eine senkrechte Gerade.
     Hier schwenkt die Gerade g: r = (3|0|h) + r(0|1|c) (Regler c: Steigung, Regler h: Höhe des Stützpunkts) vor der
     Ebene E: r = (0|0|4) + s(1|0|−1) + t(0|2|0). Der Durchstosspunkt wandert; bei c = 0 gibt es keinen (echt parallel)
     oder unendlich viele (h = 1: g liegt in E). Start: c = −1, h = 3: D(3|2|1). */
  arbeitsbereich('sim4', {
    fenster: { w: 560, h: 460, x0: -3.6, x1: 8.3, y0: -2.8, karo: false },
    zeichnen: function(F, w, k){
      var a = k.aufgabe || {}, S = Sicht(w.az, ELV), A = [0, 0, 4], u = [1, 0, -1], v = [0, 2, 0];
      var Q = a.Q || [3, 0, w.h], d = a.d || [0, 1, w.c], zE = 4 - Q[0];
      achsen3(F, S, [5, 5.5, 5.5]);
      if (a.F) ebene3(F, S, a.F, u, v, [0, 4, -1, 2.5], 'r-ebene zwei');
      var P = ebene3(F, S, A, u, v, [0, 4, -1, 2.5]);
      pfeil(F, P(0, 0), P(1, 0), 'vek-u'); pfeil(F, P(0, 0), P(0, 1), 'vek-v');
      vname(F, P(1, 0), 'u', 'vek-u', 6, 16); vname(F, P(0, 1), 'v', 'vek-v', 2, -9);
      punktName(F, P(0, 0), 'A', '', -11, 4);
      var par = gl(d[2], 0), drin = par && gl(Q[2], zE), r, D, text = glE(A, u, v) + '<br>' + glG(Q, d) + '<br>';
      if (!a.ohneG){
        /* Der Teil von g hinter der Ebene (vom Betrachter aus) ist gestrichelt: So sieht man, wo g durchstösst. */
        var nE = kreuz(u, v), vorn = skal(nE, S.d) > 0 ? 1 : -1, R0 = -2.5, R1 = 5.5, rD = par ? null : (zE - Q[2]) / d[2];
        var hinten = function(rr){ return skal(nE, v3(A, plus(Q, d, rr))) * vorn < -1e-9; };
        if (rD === null || rD <= R0 || rD >= R1) F.strecke(S.p(plus(Q, d, R0)), S.p(plus(Q, d, R1)), 'bezug' + (hinten((R0 + R1) / 2) ? ' hinten' : ''));
        else { F.strecke(S.p(plus(Q, d, R0)), S.p(plus(Q, d, rD)), 'bezug' + (hinten((R0 + rD) / 2) ? ' hinten' : ''));
          F.strecke(S.p(plus(Q, d, rD)), S.p(plus(Q, d, R1)), 'bezug' + (hinten((rD + R1) / 2) ? ' hinten' : '')); }
        punktName(F, S.p(Q), '', '', 0, 0);
        if (drin) text += '<b>\\(g\\) liegt in \\(E\\): Jeder Punkt von \\(g\\) ist ein gemeinsamer Punkt.</b>';
        else if (par) text += '<b>kein Durchstosspunkt: \\(g\\) ist echt parallel zu \\(E\\).</b>';
        else { r = (zE - Q[2]) / d[2]; D = plus(Q, d, r);
          if (r >= R0 && r <= R1) punktName(F, S.p(D), 'D', 'loes', 12, -8);
          if (a.zeile === false && !w.richtig) text += 'Durchstosspunkt \\(D\\) — berechne ihn.';
          else text += 'Durchstosspunkt für \\(r ' + zz(r) + '\\): \\(D' + (Math.abs(r - r2(r)) < 1e-9 ? '' : ' \\approx ') + '(' + z(D[0]) + ' \\mid ' + z(D[1]) + ' \\mid ' + z(D[2]) + ')\\)'
            + (r >= R0 && r <= R1 ? '' : ' — \\(D\\) liegt ausserhalb des Bildes'); }
      } else text = glE(A, u, v) + '<br>' + (a.zeile || '');
      return text;
    },
    aufgaben: [
      { text: 'Die dunkle Gerade \\(g\\) durchstösst die Ebene im grünen Punkt \\(D\\). Schwenke \\(g\\) mit dem Regler \\(c\\) und beobachte, wie \\(D\\) wandert. Stell \\(g\\) so ein, dass \\(D = (3 \\mid 1 \\mid 1)\\) ist.', setup: function(s){ s.sperre('h'); },
        probe: { c: -2 }, ziel: function(w){ return w.c === -2 && w.h === 3; },
        loesung: 'Mit \\(c = -2\\) fällt \\(g\\) steiler und trifft die Ebene schon nach einem Schritt: \\(r = 1\\), \\(D(3 \\mid 0 + 1 \\mid 3 - 2) = D(3 \\mid 1 \\mid 1)\\). Je flacher \\(g\\) läuft, desto weiter weg liegt \\(D\\).' },
      { text: 'Eine andere Gerade: \\(g\\!:\\ \\vec r = ' + vek([1, 0, 5]) + ' + r\\,' + vek([0, 1, -1]) + '\\). Setz gleich, lös das System und berechne den Durchstosspunkt \\(D\\).', Q: [1, 0, 5], d: [0, 1, -1], zeile: false, ohneRegler: false, setup: function(s){ s.sperre('h', 'c'); },
        frage: [{ name: 'r', label: '\\(r =\\)', einheit: '', soll: 2, tol: 0.001, fehler: [[-2, 'Vorzeichen: Die \\(z\\)-Gleichung lautet \\(4 - s = 5 - r\\), mit \\(s = 1\\).'], [1, 'Das ist \\(s\\) (aus der \\(x\\)-Gleichung). \\(r\\) folgt aus der \\(z\\)-Gleichung \\(4 - s = 5 - r\\).'], [4, 'Zuerst \\(s\\) aus der \\(x\\)-Gleichung: \\(s = 1\\). Dann \\(4 - 1 = 5 - r\\).']], tipp: '\\(x\\): \\(s = 1\\). \\(z\\): \\(4 - s = 5 - r\\).' },
                { name: 'x', label: '\\(D(\\)', einheit: '\\(\\mid\\)', soll: 1, tol: 0.001, tipp: 'Setz \\(r\\) in die Geradengleichung ein.' },
                { name: 'y', label: '', einheit: '\\(\\mid\\)', soll: 2, tol: 0.001, fehler: [[1, 'Das ist \\(t\\). Der Punkt entsteht, wenn du \\(r\\) in die Geradengleichung einsetzt: \\(y = 0 + r \\cdot 1\\).']], tipp: '\\(y = 0 + r \\cdot 1\\).' },
                { name: 'z', label: '', einheit: '\\()\\)', soll: 3, tol: 0.001, fehler: [[7, 'Vorzeichen: \\(z = 5 + r \\cdot (-1)\\).'], [5, 'Das ist der Stützpunkt von \\(g\\). Setz \\(r\\) ein: \\(z = 5 - r\\).']], tipp: '\\(z = 5 + r \\cdot (-1)\\).' }],
        loesung: 'Gleichsetzen: \\(s = 1\\); \\(2t = r\\); \\(4 - s = 5 - r\\). Aus der ersten und dritten: \\(r = 2\\), dann \\(t = 1\\). \\(D(1 \\mid 2 \\mid 3)\\); Kontrolle mit der Ebene: \\((0 + 1 + 0 \\mid 0 + 0 + 2 \\mid 4 - 1 + 0) = (1 \\mid 2 \\mid 3)\\). ✓' },
      { text: 'Zurück zur Geraden mit den Reglern. Stell sie so ein, dass es <b>keinen</b> Durchstosspunkt gibt.',
        probe: { c: 0 }, ziel: function(w){ return w.c === 0 && w.h !== 1; },
        loesung: 'Mit \\(c = 0\\) ist der Richtungsvektor \\(' + vek([0, 1, 0]) + ' = \\tfrac{1}{2}\\,\\vec v\\): \\(g\\) läuft in einer Richtung der Ebene. Die \\(x\\)-Gleichung gibt \\(s = 3\\); damit wird die \\(z\\)-Gleichung \\(4 - s = h\\) zu \\(4 - 3 = h\\). Sie enthält kein \\(r\\) mehr und ist für \\(h \\neq 1\\) falsch — ein Widerspruch. \\(g\\) ist echt parallel zu \\(E\\).' },
      { text: 'Lass \\(c = 0\\) und verschieb \\(g\\) mit dem Regler \\(h\\) in die Ebene hinein.', setup: function(s){ s.setze({ c: 0 }); s.sperre('c'); },
        probe: { h: 1 }, ziel: function(w){ return w.c === 0 && w.h === 1; },
        loesung: 'Bei \\(h = 1\\) liegt der Stützpunkt \\((3 \\mid 0 \\mid 1)\\) in \\(E\\). Die \\(z\\)-Gleichung wird zu \\(1 = 1\\): wahr für jedes \\(r\\). Das System hat unendlich viele Lösungen — \\(g\\) liegt in \\(E\\).' },
      { text: 'Hellgrau getönt ist eine zweite Ebene \\(F\\!:\\ \\vec r = ' + vek([0, 0, 5]) + ' + s\\,' + vek([1, 0, -1]) + ' + t\\,' + vek([0, 2, 0]) + '\\). Wie liegen \\(E\\) und \\(F\\) zueinander?', F: [0, 0, 5], ohneG: true, zeile: 'Zweite Ebene \\(F\\) mit denselben Spannvektoren und dem Stützpunkt \\((0 \\mid 0 \\mid 5)\\).', setup: function(s){ s.sperre('h', 'c'); },
        frage: [{ name: 'Lage', label: '\\(E\\) und \\(F\\)', optionen: [['1', 'sind identisch'], ['2', 'sind echt parallel'], ['3', 'schneiden sich in einer Geraden']], einheit: '', soll: 2, tol: 0.001, fehler: [[1, 'Gleiche Spannvektoren heisst: parallel <b>oder</b> identisch. Das entscheidet die Punktprobe: Liegt der Stützpunkt \\((0 \\mid 0 \\mid 5)\\) von \\(F\\) in \\(E\\)?'], [3, 'Beide Ebenen haben dieselben Spannvektoren, also dieselbe Stellung im Raum. Können sie sich dann schneiden?']], tipp: 'Vergleich die Spannvektoren, dann mach die Punktprobe.' }],
        loesung: 'Gleiche Spannvektoren: parallel oder identisch. Punktprobe für \\((0 \\mid 0 \\mid 5)\\) in \\(E\\): \\(s = 0\\), \\(t = 0\\), aber \\(z = 4 \\neq 5\\). Der Stützpunkt von \\(F\\) liegt nicht in \\(E\\): echt parallel.' }
    ]
  });

  /* ---------- Kapitel 5: Flächen modellieren ----------
     Unterschied zu den Animationen «Dachfläche» und «Pultdach im Schrägbild» der Themenseite 4.3d: Dort führen s und t
     bzw. die Tiefe y den Punkt. Hier gibt man den Grundrisspunkt (x | y) vor — die Frage, wie sie sich am Bau stellt —
     und liest s, t und die Höhe ab; ein dritter Regler hebt die Hinterkante. Pultdach der Themenseite:
     E: r = (0|0|4) + s(6|0|0) + t(0|5|2), 0 ≤ s, t ≤ 1 (Meter). Start: Grundrisspunkt (1 | 1), Hinterkante 6 m. */
  arbeitsbereich('sim5', {
    fenster: { w: 560, h: 440, x0: -3.6, x1: 13.6, y0: -4.3, karo: false },
    zeichnen: function(F, w, k){
      var a = k.aufgabe || {}, S = Sicht(w.az, ELV), hk = w.hk, vz = hk - 4;
      var K = { P: { A: [0, 0, 0], B: [6, 0, 0], C: [6, 5, 0], D: [0, 5, 0], E: [0, 0, 4], F: [6, 0, 4], G: [6, 5, hk], H: [0, 5, hk] }, FL: ['ADCB', 'EFGH', 'ABFE', 'BCGF', 'CDHG', 'DAEH'] };
      achsen3(F, S, [8.6, 6.8, 7.6]);
      var p = koerper(F, S, K, true); F.__ecken = null;
      F.vieleck([p.E, p.F, p.G, p.H], 'r-ebene');
      var s_ = w.x / 6, t_ = w.y / 5, drauf = s_ <= 1 + 1e-9 && t_ <= 1 + 1e-9, zh = 4 + vz * t_, G0 = [w.x, w.y, 0];
      pfeil(F, p.E, p.F, 'vek-u'); pfeil(F, p.E, p.H, 'vek-v');
      vname(F, mitte(p.E, p.F), 'u', 'vek-u', 0, -8); vname(F, mitte(p.E, p.H), 'v', 'vek-v', -13, 0);
      F.text(p.E, '4 m', 'mass gross', -8, 4, 'end'); F.text(p.H, z(hk) + ' m', 'mass gross', -8, 0, 'end');
      F.text(mitte(p.A, p.B), '6 m', 'mass gross', 0, 16); F.text(mitte(p.B, p.C), '5 m', 'mass gross', 14, 10);
      F.strecke(S.p(G0), S.p([w.x, w.y, drauf ? zh : 0.01]), 'hoehe');
      punktName(F, S.p(G0), 'G', '', 11, 12);
      if (drauf) punktName(F, S.p([w.x, w.y, zh]), 'P', 'loes', 11, -8);
      var text = '\\(E\\!:\\ \\vec r = ' + vek([0, 0, 4]) + ' +\\) <span class="tx-blau">\\(s\\,' + vek([6, 0, 0]) + '\\)</span> \\(+\\) <span class="tx-orange">\\(t\\,' + vek([0, 5, vz]) + '\\)</span>, \\(0 \\leq s, t \\leq 1\\)<br>Grundrisspunkt \\(G(' + z(w.x) + ' \\mid ' + z(w.y) + ')\\): ';
      if (a.zeile === false && !w.richtig) return text + 'Dachhöhe darüber — berechne sie.';
      if (!drauf) return text + '\\(s ' + zz(s_) + '\\), \\(t ' + zz(t_) + '\\) — <b>nicht unter dem Dach</b> (ein Parameter ist grösser als \\(1\\))';
      return text + '\\(s ' + zz(s_) + '\\), \\(t ' + zz(t_) + '\\), Dachhöhe \\(z = 4 + ' + z(vz) + ' \\cdot ' + z(t_) + ' = ' + z(zh) + '\\,\\text{m}\\)';
    },
    aufgaben: [
      { text: 'Ein Pultdach, Masse in Metern. Schieb den Grundrisspunkt \\(G\\) mit den Reglern \\(x\\) und \\(y\\) unter die Dachmitte \\((3 \\mid 2.5)\\) und lies ab, wie hoch das Dach dort ist.', setup: function(s){ s.sperre('hk'); },
        probe: { x: 3, y: 2.5 }, ziel: function(w){ return w.x === 3 && w.y === 2.5; },
        loesung: '\\(6s = 3\\) gibt \\(s = 0.5\\), \\(5t = 2.5\\) gibt \\(t = 0.5\\). Höhe: \\(z = 4 + 2 \\cdot 0.5 = 5\\,\\text{m}\\). Die Grundrisskoordinaten legen die Parameter fest, die \\(z\\)-Gleichung liefert die Höhe.' },
      { text: 'Wie hoch ist das Dach über dem Grundrisspunkt \\((1.5 \\mid 3.5)\\)?', zeile: false, setup: function(s){ s.setze({ x: 1.5, y: 3.5 }); s.sperre('x', 'y', 'hk'); },
        frage: [{ name: 'Höhe', label: '\\(z =\\)', einheit: 'm', soll: 5.4, tol: 0.001, fehler: [[11, 'Du hast \\(y = 3.5\\) für \\(t\\) eingesetzt. \\(t\\) ist der Anteil an der Schräge: \\(5t = 3.5\\).'], [4.5, 'Mit \\(s\\) gerechnet? In der \\(z\\)-Gleichung steht nur \\(t\\): \\(z = 4 + 2t\\).'], [1.4, 'Das ist der Anstieg seit der Vorderkante. Dazu kommt die Höhe der Vorderkante.'], [0.7, 'Das ist \\(t\\). Setz es in \\(z = 4 + 2t\\) ein.']], tipp: '\\(y\\)-Gleichung: \\(5t = 3.5\\). Dann \\(z = 4 + 2t\\).' }],
        loesung: '\\(t = 0.7\\), \\(z = 4 + 2 \\cdot 0.7 = 5.4\\,\\text{m}\\). Die \\(x\\)-Koordinate spielt für die Höhe keine Rolle: \\(\\vec u\\) hat die \\(z\\)-Komponente \\(0\\).' },
      { text: 'Schieb \\(G\\) an eine Stelle unter dem Dach, über der das Dach genau \\(4.8\\,\\text{m}\\) hoch ist.', setup: function(s){ s.sperre('hk'); },
        probe: { x: 1, y: 2 }, ziel: function(w){ return w.y === 2 && w.x <= 6; },
        loesung: '\\(4 + 2t = 4.8\\) gibt \\(t = 0.4\\), also \\(y = 5 \\cdot 0.4 = 2\\). Jede Stelle mit \\(y = 2\\) passt: Alle Punkte gleicher Tiefe liegen beim Pultdach gleich hoch.' },
      { text: 'Schieb \\(G\\) an eine Stelle, die <b>nicht</b> unter dem Dach liegt. Woran erkennst du das an den Parametern?', setup: function(s){ s.sperre('hk'); },
        probe: { x: 7, y: 1 }, ziel: function(w){ return w.x > 6 || w.y > 5; },
        loesung: 'Die Ebene geht in alle Richtungen weiter, das Dach nicht: Es gehört nur zu \\(0 \\leq s \\leq 1\\) und \\(0 \\leq t \\leq 1\\). Ausserhalb ist \\(s = \\tfrac{x}{6} \\gt 1\\) oder \\(t = \\tfrac{y}{5} \\gt 1\\).' },
      { text: 'Die Hinterkante wird angehoben (dritter Regler). Stell sie so ein, dass das Dach über der Mitte \\((3 \\mid 2.5)\\) genau \\(5.5\\,\\text{m}\\) hoch ist.', setup: function(s){ s.setze({ x: 3, y: 2.5 }); s.sperre('x', 'y'); },
        probe: { hk: 7 }, ziel: function(w){ return w.hk === 7; },
        loesung: 'Über der Mitte ist \\(t = 0.5\\): \\(4 + v_z \\cdot 0.5 = 5.5\\) gibt \\(v_z = 3\\). Die Hinterkante liegt auf \\(4 + 3 = 7\\,\\text{m}\\), der zweite Spannvektor heisst jetzt \\(' + vek([0, 5, 3]) + '\\).' },
      { text: 'Hinterkante auf \\(7\\,\\text{m}\\). Ein Kaminrohr steht senkrecht über dem Grundrisspunkt \\((2 \\mid 4)\\). In welcher Höhe durchstösst es das Dach?', zeile: false, setup: function(s){ s.setze({ x: 2, y: 4, hk: 7 }); s.sperre('x', 'y', 'hk'); },
        frage: [{ name: 'Höhe', label: '\\(z =\\)', einheit: 'm', soll: 6.4, tol: 0.001, fehler: [[5.6, 'Das wäre die Höhe beim alten Dach mit \\(v_z = 2\\). Jetzt steigt die Schräge um \\(3\\,\\text{m}\\).'], [16, 'Du hast \\(y = 4\\) für \\(t\\) eingesetzt. \\(t\\) folgt aus \\(5t = 4\\).'], [2.4, 'Das ist der Anstieg seit der Vorderkante. Dazu kommt die Höhe der Vorderkante.'], [5, 'Mit \\(s\\) gerechnet? In der \\(z\\)-Gleichung steht nur \\(t\\).']], tipp: '\\(5t = 4\\), dann \\(z = 4 + 3t\\).' }],
        loesung: '\\(t = 0.8\\), \\(z = 4 + 3 \\cdot 0.8 = 6.4\\,\\text{m}\\). Das Rohr ist die Gerade \\(\\vec r = ' + vek([2, 4, 0]) + ' + r\\,' + vek([0, 0, 1]) + '\\); ihr Durchstosspunkt ist \\((2 \\mid 4 \\mid 6.4)\\).' }
    ]
  });

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function nichtNull(a, b){ var x; do { x = zufallG(a, b); } while (!x); return x; }
    function andere(l, x){ return l.filter(function(y){ return y !== x; }); }
    function vgleich(a, b){ return gl(a[0], b[0]) && gl(a[1], b[1]) && gl(a[2], b[2]); }
    function mal(u, k){ return [u[0] * k, u[1] * k, u[2] * k]; }
    function ganz(v){ return v.every(function(x){ return gl(x, Math.round(x)); }); }
    function null3(v){ return v[0] === 0 && v[1] === 0 && v[2] === 0; }
    function det3(a, b, c){ return skal(kreuz(a, b), c); }
    /* Zufallsvektor mit ganzen Komponenten, höchstens eine davon 0 */
    function vek3(lo, hi){ for (;;){ var v = [zufallG(lo, hi), zufallG(lo, hi), zufallG(lo, hi)]; if ((v[0] === 0) + (v[1] === 0) + (v[2] === 0) <= 1) return v; } }
    /* Schreibweisen für LaTeX: Zahl mit Klammer, wenn negativ; gekürzter Bruch; Summe c + a·p + b·q */
    function kl(n){ return n < 0 ? '(' + z(n) + ')' : z(n); }
    function ggt(a, b){ a = Math.abs(a); b = Math.abs(b); while (b){ var t = a % b; a = b; b = t; } return a || 1; }
    function bruch(n, d){ var g = ggt(n, d), vz = (n < 0) !== (d < 0) && n !== 0 ? '-' : ''; n = Math.abs(n) / g; d = Math.abs(d) / g;
      return d === 1 ? vz + n : vz + '\\tfrac{' + n + '}{' + d + '}'; }
    function summe(c, glieder){   // glieder: [[Faktor, 'Name'], …]; Glieder mit Faktor 0 fallen weg
      var t = '', erst = true;
      if (c !== 0 || !glieder.some(function(g){ return g[0] !== 0; })){ t = z(c); erst = false; }
      glieder.forEach(function(g){ if (!g[0]) return; var a = Math.abs(g[0]), k = (a === 1 ? '' : z(a)) + g[1];
        t += erst ? (g[0] < 0 ? '−' : '') + k : (g[0] < 0 ? ' − ' : ' + ') + k; erst = false; });
      return t; }
    function txtE(A, u, v, name){ return '\\(' + (name || 'E') + '\\!:\\ \\vec r = ' + vek(A) + ' + s\\,' + vek(u) + ' + t\\,' + vek(v) + '\\)'; }
    function txtG(Q, d){ return '\\(g\\!:\\ \\vec r = ' + vek(Q) + ' + r\\,' + vek(d) + '\\)'; }
    function drei(v){ return { x: String(v[0]), y: String(v[1]), z: String(v[2]) }; }
    /* Schlüssel der Sperrliste (dieselbe Normalform bildet sperre.py): Paar der Spannvektoren bzw. Punktetripel, sortiert */
    function vs(v){ return v.map(String).join(','); }
    function uvKey(u, v){ return 'uv:' + [vs(u), vs(v)].sort().join('|'); }
    function p3Key(a, b, c){ return 'p3:' + [vs(a), vs(b), vs(c)].sort().join('|'); }
    /* Ebene, in der die x- und die y-Gleichung s und t liefern und die z-Gleichung übrig bleibt:
       'd': u = (a|0|c), v = (0|b|d) · 't1': u = (a|e|c), v = (0|b|d) · 't2': u = (a|0|c), v = (e|b|d) */
    function ebeneXY(formen, ab){
      var form = zufall(formen || ['d', 't1', 't2']), a = zufall(ab || [1, 2, -1, 3, -2]), b = zufall(ab || [1, 2, -1, 3, -2]);
      return { form: form, A: [zufallG(-3, 4), zufallG(-3, 4), zufallG(-3, 4)],
        u: [a, form === 't1' ? nichtNull(-2, 2) : 0, nichtNull(-3, 3)], v: [form === 't2' ? nichtNull(-2, 2) : 0, b, nichtNull(-3, 3)] };
    }
    /* Die drei Gleichungen der Punktprobe für P, als LaTeX */
    function glProbe(E, P, zname){ return ['x', 'y', 'z'].map(function(n, i){
      return n + '{:}\\ ' + summe(E.A[i], [[E.u[i], 's'], [E.v[i], 't']]) + ' = ' + (i === 2 && zname ? zname : z(P[i])); }); }

    /* Feste Aufgaben, die eine Zufallsübung nicht treffen darf (HOWTO §15): maschinell erzeugt von
       scripts/lp/ebenen-im-raum/sperre.py aus seite.py, seite.js (ausserhalb der Übungstypen), den Clips s4-3d-lp-*,
       gesamttest.tex, bewertungspaket.tex, der Themenseite 4.3d und den Gesamttests der anderen Leitprogramme.
       seite.py setzt die Liste hier ein; pruef-sperre.mjs prüft sie mit 20 000 Würfen je Typ. */
    var SPERRE = [/*FEST*/];
    function gesperrt(T, A){ return T.sperr && SPERRE.indexOf(T.sperr(A)) >= 0; }

    var LAGE_SA = ['spannen eine Ebene auf', 'sind kollinear'], LAGE_3P = ['legen genau eine Ebene fest', 'liegen auf einer Geraden'],
        LAGE_PP = ['liegt in E', 'liegt nicht in E'], LAGE_GE = ['durchstösst E in einem Punkt', 'ist echt parallel zu E', 'liegt in E'],
        LAGE_EE = ['sind identisch', 'sind echt parallel', 'schneiden sich in einer Geraden'],
        LAGE_UD = ['liegt auf der Dachfläche', 'liegt in der Ebene, aber neben dem Dach', 'liegt nicht in der Ebene'],
        LAGE_SG = ['liegt auf der Fläche', 'liegt neben der Fläche'];
    /* Faktoren Komponente für Komponente (Lösungstext «nicht kollinear») */
    function faktoren(u, v){ return ['x', 'y', 'z'].map(function(n, i){
      if (u[i] === 0) return n + '{:}\\ ' + z(v[i]) + ' = k \\cdot 0\\ \\text{' + (v[i] === 0 ? '(stimmt für jedes k)' : '(unmöglich)') + '}';
      return n + '{:}\\ k = ' + bruch(v[i], u[i]); }).join(';\\ ') + '\\ \\Rightarrow\\ \\text{kein gemeinsamer Faktor}'; }
    function faktor(u, v){ for (var i = 0; i < 3; i++) if (u[i] !== 0) return bruch(v[i], u[i]); }

    var TYPEN = {
      /* K1: Punkt zu gegebenen Parametern. Fehlerbilder: Stützpunkt vergessen, s und t vertauscht, Vorzeichen eines
         negativen Parameters verloren. Würfe, bei denen eine dieser Rechnungen den richtigen Punkt gäbe, fallen weg. */
      'ebenenpunkt': { felder: ['x', 'y', 'z'], muster: '<span class="ue-teil">P( {x} | {y} | {z} )</span>',
        sperr: function(A){ return uvKey(A.u, A.v); }, schl: function(A){ return 'ep|' + vs(A.A) + '|' + vs(A.u) + '|' + vs(A.v) + '|' + A.s + '|' + A.t; },
        eingabe: function(A){ return drei(A.P); },
        neu: function(){
          for (;;){
            var A = [zufallG(-3, 4), zufallG(-3, 4), zufallG(-3, 4)], u = vek3(-3, 3), v = vek3(-3, 3), s = nichtNull(-3, 4), t = nichtNull(-3, 4);
            if (kollinear(u, v) || null3(A) || s === t) continue;
            var P = plus(A, u, s, v, t), falsch = [
              [plus([0, 0, 0], u, s, v, t), 'Der Stützpunkt gehört dazu: Die Schritte entlang \\(\\vec u\\) und \\(\\vec v\\) beginnen im Stützpunkt, nicht im Ursprung.'],
              [plus(A, u, t, v, s), 'Die Parameter sind vertauscht: \\(s\\) gehört zu \\(\\vec u\\), \\(t\\) zu \\(\\vec v\\).']];
            if (s < 0 || t < 0) falsch.push([plus(A, u, Math.abs(s), v, Math.abs(t)), 'Vorzeichen: Ein negativer Parameter heisst, dass der Schritt gegen die Richtung des Vektors geht.']);
            if (falsch.some(function(f){ return vgleich(f[0], P); })) continue;
            return { A: A, u: u, v: v, s: s, t: t, P: P, falsch: falsch,
              text: 'Gegeben ist die Ebene ' + txtE(A, u, v) + '. Welcher Punkt \\(P\\) gehört zu \\(s = ' + z(s) + '\\) und \\(t = ' + z(t) + '\\)?' };
          } },
        fehler: function(A){ return A.falsch.map(function(f){ return [drei(f[0]), null]; }).concat([[drei([A.P[0] + 1, A.P[1], A.P[2]]), null]]); },
        pruefen: function(A, e){
          var ev = [e.x, e.y, e.z], i, n = [];
          if (vgleich(ev, A.P)) return null;
          for (i = 0; i < A.falsch.length; i++) if (vgleich(ev, A.falsch[i][0])) return A.falsch[i][1];
          ['x', 'y', 'z'].forEach(function(k, j){ if (!gl(ev[j], A.P[j])) n.push('\\(' + k + '\\)'); });
          return 'Prüf die Koordinate ' + n.join(' und ') + '. Jede Koordinate für sich: Stützpunkt plus \\(s\\) mal Komponente von \\(\\vec u\\) plus \\(t\\) mal Komponente von \\(\\vec v\\).'; },
        loesung: function(A){ return 'P = (' + [0, 1, 2].map(function(i){ return z(A.A[i]) + ' + ' + kl(A.s) + ' \\cdot ' + kl(A.u[i]) + ' + ' + kl(A.t) + ' \\cdot ' + kl(A.v[i]); }).join('\\ \\mid\\ ') + ')\\) \\(= ' + pkt(A.P); } },

      /* K1: Spannen zwei Vektoren eine Ebene auf? Fallen: fast ein Vielfaches (eine Komponente weicht ab), Komponenten
         vertauscht, ein Vorzeichen gedreht; kollinear auch mit negativem oder gebrochenem Faktor. */
      'spannt-auf': { felder: ['l'], muster: 'Die beiden Vektoren {l:' + LAGE_SA.join('|') + '}',
        sperr: function(A){ return uvKey(A.u, A.v); }, schl: function(A){ return 'sa|' + vs(A.u) + '|' + vs(A.v); }, eingabe: function(A){ return { l: A.lage }; },
        neu: function(){
          var koll = Math.random() < 0.5;     // vor der Schleife gewürfelt: Verworfene Würfe verschieben die Anteile nicht
          for (;;){
            var u = vek3(-4, 4), v, k, i, art;
            if (koll){ k = zufall([-3, -2, -1, 2, 3, 0.5, -0.5, 1.5]); v = mal(u, k); if (!ganz(v)) continue; }
            else { art = zufall(['frei', 'fast', 'fast', 'tausch', 'zeichen']);
              if (art === 'frei') v = vek3(-4, 4);
              else if (art === 'tausch'){ i = zufallG(0, 2); v = u.slice(); k = v[i]; v[i] = v[(i + 1) % 3]; v[(i + 1) % 3] = k; }
              else { k = zufall([-2, 2, 3, -1]); v = mal(u, k); i = zufallG(0, 2);
                if (art === 'fast') v[i] += zufall([-1, 1, 2]); else v[i] = -v[i]; }
              if (kollinear(u, v)) continue; }
            v = v.map(Math.round);
            if (null3(v) || Math.max(Math.abs(v[0]), Math.abs(v[1]), Math.abs(v[2])) > 12) continue;
            return { u: u, v: v, lage: LAGE_SA[koll ? 1 : 0], koll: koll,
              text: 'Gegeben sind \\(\\vec u = ' + vek(u) + '\\) und \\(\\vec v = ' + vek(v) + '\\). Spannen sie eine Ebene auf, oder sind sie kollinear?' };
          } },
        fehler: function(A){ return andere(LAGE_SA, A.lage).map(function(l){ return [{ l: l }, null]; }); },
        pruefen: function(A, e){
          if (e.l === A.lage) return null;
          return A.koll ? 'Vergleich Komponente für Komponente: Mit welchem Faktor wird aus der Komponente von \\(\\vec u\\) die von \\(\\vec v\\)? Ist es überall derselbe?'
            : 'Kollinear heisst \\(\\vec v = k \\cdot \\vec u\\) mit <b>einem</b> Faktor \\(k\\) für alle drei Komponenten. Rechne den Faktor für jede Komponente einzeln aus.'; },
        loesung: function(A){ return A.koll ? '\\vec v = ' + faktor(A.u, A.v) + ' \\cdot \\vec u\\ \\Rightarrow\\ \\text{kollinear, keine Ebene}' : faktoren(A.u, A.v) + '\\text{: eine Ebene}'; } },

      /* K2: Spannvektoren aus drei Punkten. Fehlerbilder: Richtung (A − B), Ortsvektoren statt Differenzen, BC statt AC,
         Felder vertauscht, addiert. */
      'spannvektoren': { felder: ['a', 'b', 'c', 'd', 'e', 'f'], muster: '<span class="ue-teil">AB = ( {a} | {b} | {c} )</span> <span class="ue-teil">AC = ( {d} | {e} | {f} )</span>',
        sperr: function(A){ return p3Key(A.A, A.B, A.C); }, schl: function(A){ return p3Key(A.A, A.B, A.C); },
        eingabe: function(A){ return { a: String(A.AB[0]), b: String(A.AB[1]), c: String(A.AB[2]), d: String(A.AC[0]), e: String(A.AC[1]), f: String(A.AC[2]) }; },
        neu: function(){
          for (;;){
            var A = [zufallG(-4, 6), zufallG(-4, 6), zufallG(-4, 6)], B = [zufallG(-4, 6), zufallG(-4, 6), zufallG(-4, 6)], C = [zufallG(-4, 6), zufallG(-4, 6), zufallG(-4, 6)];
            var AB = v3(A, B), AC = v3(A, C);
            if (kollinear(AB, AC) || null3(A) || gl(det3(A, B, C), 0)) continue;   // Ebene durch den Ursprung: dort lägen auch Ortsvektoren in der Ebene
            var falsch = [
              [v3(B, A), v3(C, A), 'Das sind \\(\\overrightarrow{BA}\\) und \\(\\overrightarrow{CA}\\). Auch sie spannen die Ebene auf — verlangt sind hier aber \\(\\overrightarrow{AB}\\) und \\(\\overrightarrow{AC}\\): Spitze minus Fuss, also \\(B - A\\) und \\(C - A\\).'],
              [B, C, 'Das sind die Ortsvektoren von \\(B\\) und \\(C\\). Spannvektoren sind <b>Differenzen</b>: von \\(A\\) aus zu \\(B\\) und zu \\(C\\).'],
              [AB, v3(B, C), 'Der zweite Vektor ist \\(\\overrightarrow{BC}\\). Auch \\(\\overrightarrow{AB}\\) und \\(\\overrightarrow{BC}\\) spannen die Ebene auf — verlangt ist hier aber \\(\\overrightarrow{AC} = C - A\\).'],
              [AC, AB, 'Die Vektoren stimmen, stehen aber in den falschen Feldern: zuerst \\(\\overrightarrow{AB}\\), dann \\(\\overrightarrow{AC}\\).'],
              [plus(A, B, 1), plus(A, C, 1), 'Addiert statt subtrahiert: Der Vektor von \\(A\\) nach \\(B\\) ist \\(B - A\\).']];
            if (falsch.some(function(f){ return vgleich(f[0], AB) && vgleich(f[1], AC); })) continue;
            return { A: A, B: B, C: C, AB: AB, AC: AC, falsch: falsch,
              text: 'Die Ebene \\(E\\) geht durch \\(A' + pkt(A) + '\\), \\(B' + pkt(B) + '\\) und \\(C' + pkt(C) + '\\). Berechne die Spannvektoren \\(\\overrightarrow{AB}\\) und \\(\\overrightarrow{AC}\\).' };
          } },
        fehler: function(A){ return A.falsch.map(function(f){ return [{ a: String(f[0][0]), b: String(f[0][1]), c: String(f[0][2]), d: String(f[1][0]), e: String(f[1][1]), f: String(f[1][2]) }, null]; }); },
        pruefen: function(A, e){
          var p = [e.a, e.b, e.c], q = [e.d, e.e, e.f], i, ok1 = vgleich(p, A.AB), ok2 = vgleich(q, A.AC);
          if (ok1 && ok2) return null;
          for (i = 0; i < A.falsch.length; i++) if (vgleich(p, A.falsch[i][0]) && vgleich(q, A.falsch[i][1])) return A.falsch[i][2];
          if (ok1) return '\\(\\overrightarrow{AB}\\) stimmt. Rechne \\(\\overrightarrow{AC}\\) nach: \\(C - A\\), Komponente für Komponente.';
          if (ok2) return '\\(\\overrightarrow{AC}\\) stimmt. Rechne \\(\\overrightarrow{AB}\\) nach: \\(B - A\\), Komponente für Komponente.';
          return 'Spitze minus Fuss: \\(\\overrightarrow{AB} = B - A\\) und \\(\\overrightarrow{AC} = C - A\\), Komponente für Komponente. Achte auf die Vorzeichen.'; },
        loesung: function(A){ return '\\overrightarrow{AB} = ' + vek(A.AB) + ',\\ \\overrightarrow{AC} = ' + vek(A.AC) + '\\); \\(E\\!:\\ \\vec r = ' + vek(A.A) + ' + s\\,' + vek(A.AB) + ' + t\\,' + vek(A.AC); } },

      /* K2: Legen drei Punkte eine Ebene fest? Falle: C liegt fast auf der Geraden AB (eine Koordinate weicht ab). */
      'drei-punkte': { felder: ['l'], muster: 'Die drei Punkte {l:' + LAGE_3P.join('|') + '}',
        sperr: function(A){ return p3Key(A.A, A.B, A.C); }, schl: function(A){ return p3Key(A.A, A.B, A.C); }, eingabe: function(A){ return { l: A.lage }; },
        neu: function(){
          var koll = Math.random() < 0.5;
          for (;;){
            var A = [zufallG(-4, 5), zufallG(-4, 5), zufallG(-4, 5)], d = vek3(-3, 3), B = plus(A, d, 1), k = zufall([2, 3, -1, -2, 0.5, 1.5, -0.5]), C, i;
            if (koll || Math.random() < 0.6){ C = plus(A, d, k); if (!ganz(C)) continue; C = C.map(Math.round);
              if (!koll){ i = zufallG(0, 2); C[i] += zufall([-1, 1, 2]); } }
            else C = [zufallG(-4, 6), zufallG(-4, 6), zufallG(-4, 6)];
            var AB = v3(A, B), AC = v3(A, C);
            if (null3(AC) || vgleich(B, C) || kollinear(AB, AC) !== koll || Math.max(Math.abs(C[0]), Math.abs(C[1]), Math.abs(C[2])) > 12) continue;
            return { A: A, B: B, C: C, AB: AB, AC: AC, koll: koll, lage: LAGE_3P[koll ? 1 : 0],
              text: 'Gegeben sind \\(A' + pkt(A) + '\\), \\(B' + pkt(B) + '\\) und \\(C' + pkt(C) + '\\). Legen sie genau eine Ebene fest?' };
          } },
        fehler: function(A){ return andere(LAGE_3P, A.lage).map(function(l){ return [{ l: l }, null]; }); },
        pruefen: function(A, e){
          if (e.l === A.lage) return null;
          return A.koll ? 'Bilde \\(\\overrightarrow{AB}\\) und \\(\\overrightarrow{AC}\\) und vergleich sie Komponente für Komponente: Gibt es einen gemeinsamen Faktor?'
            : 'Auf einer Geraden liegen die Punkte nur, wenn \\(\\overrightarrow{AC}\\) ein Vielfaches von \\(\\overrightarrow{AB}\\) ist — mit demselben Faktor in allen drei Komponenten. Rechne jeden Faktor einzeln aus.'; },
        loesung: function(A){ var kopf = '\\overrightarrow{AB} = ' + vek(A.AB) + ',\\ \\overrightarrow{AC} = ' + vek(A.AC) + '\\); \\(';
          return kopf + (A.koll ? '\\overrightarrow{AC} = ' + faktor(A.AB, A.AC) + ' \\cdot \\overrightarrow{AB}\\ \\Rightarrow\\ \\text{eine Gerade, keine Ebene festgelegt}' : faktoren(A.AB, A.AC) + '\\text{: genau eine Ebene}'); } },

      /* K3: Punktprobe. s und t aus der x- und der y-Gleichung, Test in der z-Gleichung (so sind s und t auch dann
         eindeutig, wenn P nicht in E liegt). */
      'punktprobe': { felder: ['s', 't', 'l'], muster: '<span class="ue-teil">s = {s},</span> <span class="ue-teil">t = {t};</span> <span class="ue-teil">P {l:' + LAGE_PP.join('|') + '}</span>',
        sperr: function(A){ return uvKey(A.u, A.v); }, schl: function(A){ return 'pp|' + vs(A.A) + '|' + vs(A.u) + '|' + vs(A.v) + '|' + vs(A.P); },
        eingabe: function(A){ return { s: String(A.s), t: String(A.t), l: A.lage }; },
        neu: function(){
          for (;;){
            var E = ebeneXY(), s = zufallG(-3, 4), t = zufallG(-3, 4), drin = Math.random() < 0.5;
            if (s === t) continue;
            var X = plus(E.A, E.u, s, E.v, t), P = X.slice(); if (!drin) P[2] += zufall([-2, -1, 1, 2]);
            return { A: E.A, u: E.u, v: E.v, form: E.form, s: s, t: t, P: P, X: X, drin: drin, lage: LAGE_PP[drin ? 0 : 1],
              text: 'Gegeben ist ' + txtE(E.A, E.u, E.v) + '. Punktprobe für \\(P' + pkt(P) + '\\): Bestimme \\(s\\) und \\(t\\) aus der \\(x\\)- und der \\(y\\)-Gleichung und teste mit der \\(z\\)-Gleichung.' };
          } },
        fehler: function(A){ return [[{ s: String(A.t), t: String(A.s), l: A.lage }, null], [{ s: String(A.s), t: String(A.t), l: andere(LAGE_PP, A.lage)[0] }, null], [{ s: String(A.s + 1), t: String(A.t), l: A.lage }, null]]; },
        pruefen: function(A, e){
          var okS = gl(e.s, A.s), okT = gl(e.t, A.t);
          if (okS && okT) return e.l === A.lage ? null : 'Deine Parameter stimmen. Setz sie in die \\(z\\)-Gleichung ein und vergleich das Ergebnis mit der \\(z\\)-Koordinate von \\(P\\).';
          if (gl(e.s, A.t) && gl(e.t, A.s)) return '\\(s\\) und \\(t\\) sind vertauscht: \\(s\\) steht beim ersten Spannvektor, \\(t\\) beim zweiten.';
          if (okS) return '\\(s\\) stimmt. Rechne \\(t\\) nach — setz \\(s\\) in die Gleichung ein, in der beide Parameter vorkommen, oder nimm die Gleichung, in der nur \\(t\\) steht.';
          if (okT) return '\\(t\\) stimmt. Rechne \\(s\\) nach — setz \\(t\\) in die Gleichung ein, in der beide Parameter vorkommen, oder nimm die Gleichung, in der nur \\(s\\) steht.';
          return 'Schreib die \\(x\\)- und die \\(y\\)-Gleichung auf: Stützpunkt plus \\(s\\) mal Komponente von \\(\\vec u\\) plus \\(t\\) mal Komponente von \\(\\vec v\\) gleich Koordinate von \\(P\\). Beginn mit der Gleichung, in der nur ein Parameter steht.'; },
        loesung: function(A){ var g = glProbe(A, A.P), w = A.X[2];
          return g[0] + ';\\ ' + g[1] + '\\ \\Rightarrow\\ s = ' + z(A.s) + ',\\ t = ' + z(A.t) + '\\); \\(z{:}\\ ' + z(A.A[2]) + ' + ' + kl(A.u[2]) + ' \\cdot ' + kl(A.s) + ' + ' + kl(A.v[2]) + ' \\cdot ' + kl(A.t) + ' = ' + z(w) +
            (A.drin ? ' \\ \\Rightarrow\\ P \\in E' : ' \\neq ' + z(A.P[2]) + '\\ \\Rightarrow\\ P \\notin E'); } },

      /* K3: fehlende Koordinate. Fehlerbilder: Stützpunkt vergessen, Parameter vertauscht, nur ein Parameter eingesetzt. */
      'komponente': { felder: ['z'], muster: 'z = {z}',
        sperr: function(A){ return uvKey(A.u, A.v); }, schl: function(A){ return 'ko|' + vs(A.A) + '|' + vs(A.u) + '|' + vs(A.v) + '|' + vs(A.P); },
        eingabe: function(A){ return { z: String(A.soll) }; },
        neu: function(){
          for (;;){
            var E = ebeneXY(), s = zufallG(-3, 4), t = zufallG(-3, 4);
            if (s === t || s === 0 || t === 0) continue;
            var P = plus(E.A, E.u, s, E.v, t), soll = P[2], falsch = [
              [E.u[2] * s + E.v[2] * t, 'Der Stützpunkt gehört dazu: Auch die \\(z\\)-Gleichung beginnt mit seiner Koordinate.'],
              [E.A[2] + E.u[2] * t + E.v[2] * s, '\\(s\\) und \\(t\\) sind vertauscht: \\(s\\) steht beim ersten Spannvektor, \\(t\\) beim zweiten.'],
              [E.A[2] + E.u[2] * s, 'Es fehlt der Schritt entlang \\(\\vec v\\): In der \\(z\\)-Gleichung stehen beide Parameter.'],
              [E.A[2] + E.v[2] * t, 'Es fehlt der Schritt entlang \\(\\vec u\\): In der \\(z\\)-Gleichung stehen beide Parameter.']];
            if (falsch.some(function(f){ return gl(f[0], soll); })) continue;
            return { A: E.A, u: E.u, v: E.v, s: s, t: t, P: P, soll: soll, falsch: falsch,
              text: 'Der Punkt \\(P(' + z(P[0]) + ' \\mid ' + z(P[1]) + ' \\mid z)\\) liegt in der Ebene ' + txtE(E.A, E.u, E.v) + '. Bestimme die fehlende Koordinate \\(z\\).' };
          } },
        fehler: function(A){ var g = []; return A.falsch.filter(function(f){ if (g.indexOf(f[0]) >= 0) return false; g.push(f[0]); return true; }).map(function(f){ return [{ z: String(f[0]) }, null]; }); },
        pruefen: function(A, e){
          if (gl(e.z, A.soll)) return null;
          for (var i = 0; i < A.falsch.length; i++) if (gl(e.z, A.falsch[i][0])) return A.falsch[i][1];
          return 'Bestimme zuerst \\(s\\) und \\(t\\) aus der \\(x\\)- und der \\(y\\)-Gleichung. Die \\(z\\)-Gleichung liefert dann die fehlende Koordinate.'; },
        loesung: function(A){ var g = glProbe(A, A.P);
          return g[0] + ';\\ ' + g[1] + '\\ \\Rightarrow\\ s = ' + z(A.s) + ',\\ t = ' + z(A.t) + '\\); \\(z = ' + z(A.A[2]) + ' + ' + kl(A.u[2]) + ' \\cdot ' + kl(A.s) + ' + ' + kl(A.v[2]) + ' \\cdot ' + kl(A.t) + ' = ' + z(A.soll); } },

      /* K4: Durchstosspunkt. Die Ebene hat in u und in v je eine Null an verschiedenen Stellen: Zwei Gleichungen enthalten
         nur zwei Parameter, das System lässt sich durch Einsetzen lösen. Alle drei Parameter ganzzahlig, r ≠ 0. */
      'durchstoss': { felder: ['r', 'x', 'y', 'z'], muster: '<span class="ue-teil">r = {r};</span> <span class="ue-teil">D( {x} | {y} | {z} )</span>',
        sperr: function(A){ return uvKey(A.u, A.v); }, schl: function(A){ return 'ds|' + vs(A.A) + '|' + vs(A.u) + '|' + vs(A.v) + '|' + vs(A.Q) + '|' + vs(A.d); },
        eingabe: function(A){ var e = drei(A.D); e.r = String(A.r); return e; },
        neu: function(){
          for (;;){
            var i = zufallG(0, 2), j = (i + zufallG(1, 2)) % 3, k = 3 - i - j, u = [0, 0, 0], v = [0, 0, 0];
            u[j] = zufall([1, -1, 2]); u[k] = nichtNull(-2, 3); v[i] = zufall([1, -1, 2]); v[k] = nichtNull(-2, 3);
            var A = [zufallG(-2, 4), zufallG(-2, 4), zufallG(-2, 4)], d = [zufallG(-2, 2), zufallG(-2, 2), zufallG(-2, 2)], r = zufall([-2, -1, 1, 2, 3]), s = zufallG(-2, 3), t = zufallG(-2, 3);
            if (null3(d) || Math.abs(det3(u, v, d)) < 1e-9) continue;
            var D = plus(A, u, s, v, t), Q = plus(D, d, -r);
            if (Math.max.apply(null, D.concat(Q).map(Math.abs)) > 12) continue;
            return { A: A, u: u, v: v, Q: Q, d: d, r: r, s: s, t: t, D: D,
              text: 'Die Gerade ' + txtG(Q, d) + ' durchstösst die Ebene ' + txtE(A, u, v) + '. Berechne den Parameter \\(r\\) und den Durchstosspunkt \\(D\\).' };
          } },
        fehler: function(A){ var a = drei(A.D), b = drei(A.Q), c = drei([A.D[0] + 1, A.D[1], A.D[2]]); a.r = String(-A.r); b.r = String(A.r); c.r = String(A.r); return [[a, null], [b, null], [c, null]]; },
        pruefen: function(A, e){
          var ev = [e.x, e.y, e.z];
          if (!gl(e.r, A.r)){
            if ((A.s !== A.r && gl(e.r, A.s)) || (A.t !== A.r && gl(e.r, A.t))) return 'Das ist ein Parameter der Ebene. Gesucht ist \\(r\\), der Parameter der Geraden.';
            if (gl(e.r, -A.r)) return 'Vorzeichen: Bring beim Auflösen alle Glieder mit \\(r\\) auf dieselbe Seite und rechne nach.';
            return 'Setz Ebene und Gerade gleich: drei Gleichungen für \\(r\\), \\(s\\), \\(t\\). Beginn mit einer Gleichung, in der nur zwei Parameter stehen, und setz in die anderen ein.'; }
          if (vgleich(ev, A.D)) return null;
          if (vgleich(ev, A.Q)) return 'Das ist der Stützpunkt der Geraden. Setz \\(r\\) in die Geradengleichung ein.';
          if (vgleich(ev, plus(A.Q, A.d, -A.r))) return 'Vorzeichen: \\(D\\) ist Stützpunkt <b>plus</b> \\(r\\) mal Richtungsvektor.';
          return '\\(r\\) stimmt. Setz \\(r\\) in die Geradengleichung ein — Komponente für Komponente.'; },
        loesung: function(A){ var N = ['x', 'y', 'z'], iu = A.u.indexOf(0), jv = A.v.indexOf(0), k = 3 - iu - jv;   // Zeile iu enthält nur t und r, Zeile jv nur s und r
          function linR(c, m, den){ var t = c !== 0 || m === 0 ? bruch(c, den) : '', a = bruch(Math.abs(m), Math.abs(den)), neg = (m < 0) !== (den < 0);
            if (m !== 0) t += (t ? (neg ? ' - ' : ' + ') : (neg ? '-' : '')) + (a === '1' ? '' : a) + 'r';
            return t; }
          return N.map(function(n, i){ return n + '{:}\\ ' + summe(A.A[i], [[A.u[i], 's'], [A.v[i], 't']]) + ' = ' + summe(A.Q[i], [[A.d[i], 'r']]); }).join('\\); \\(') +
          '\\); \\(\\text{aus } ' + N[jv] + '{:}\\ s = ' + linR(A.Q[jv] - A.A[jv], A.d[jv], A.u[jv]) + '\\); \\(\\text{aus } ' + N[iu] + '{:}\\ t = ' + linR(A.Q[iu] - A.A[iu], A.d[iu], A.v[iu]) +
          '\\); \\(\\text{beides in } ' + N[k] + ' \\text{ eingesetzt:}\\) \\(r = ' + z(A.r) + ',\\ s = ' + z(A.s) + ',\\ t = ' + z(A.t) + '\\); \\(D = ' + pkt(A.D); } },

      /* K4: Lage Gerade–Ebene. Die Richtung der Geraden ist α·u + β·v (+ γ in z-Richtung beim Durchstossen), ihr Stützpunkt
         liegt in E oder um δ darüber. Falle: Der Stützpunkt liegt in E, die Gerade durchstösst trotzdem. */
      'lage-ge': { felder: ['l'], muster: 'Die Gerade g {l:' + LAGE_GE.join('|') + '}',
        sperr: function(A){ return uvKey(A.u, A.v); }, schl: function(A){ return 'lg|' + vs(A.A) + '|' + vs(A.u) + '|' + vs(A.v) + '|' + vs(A.Q) + '|' + vs(A.d); },
        eingabe: function(A){ return { l: A.lage }; },
        neu: function(){
          for (;;){
            var E = ebeneXY(['d'], [1, -1, 2, -2]), nr = zufallG(0, 2), ab = zufall([[1, 0], [0, 1], [1, 1], [1, -1], [2, 1], [-1, 2], [1, 2]]), ga = 0, de = 0, si = zufallG(-2, 3), ta = zufallG(-2, 3);
            if (nr === 0){ ga = zufall([-2, -1, 1, 2]); de = Math.random() < 0.3 ? 0 : zufall([-2, -1, 1, 2, 3]); if (Math.random() < 0.3) ab = [0, 0]; }
            else if (nr === 1) de = zufall([-2, -1, 1, 2, 3]);
            var d = plus([0, 0, ga], E.u, ab[0], E.v, ab[1]), Q = plus([0, 0, de], E.u, si, E.v, ta); Q = [Q[0] + E.A[0], Q[1] + E.A[1], Q[2] + E.A[2]];
            if (null3(d) || Math.max.apply(null, d.concat(Q).map(Math.abs)) > 12) continue;
            var L = E.A[2] + E.u[2] * si + E.v[2] * ta, m = E.u[2] * ab[0] + E.v[2] * ab[1];
            return { A: E.A, u: E.u, v: E.v, Q: Q, d: d, nr: nr, lage: LAGE_GE[nr], ab: ab, ga: ga, de: de, si: si, ta: ta, L: L, m: m,
              text: 'Gegeben sind die Ebene ' + txtE(E.A, E.u, E.v) + ' und die Gerade ' + txtG(Q, d) + '. Setz gleich und lies die Lage am Ergebnis ab.' };
          } },
        fehler: function(A){ return andere(LAGE_GE, A.lage).map(function(l){ return [{ l: l }, null]; }); },
        pruefen: function(A, e){
          if (e.l === A.lage) return null;
          if (A.nr === 0) return 'Setz gleich, drück \\(s\\) und \\(t\\) durch \\(r\\) aus und setz in die dritte Gleichung ein. Fällt \\(r\\) dabei wirklich heraus?';
          if (e.l === LAGE_GE[0]) return 'Lös das System zu Ende: Bleibt in der letzten Gleichung ein \\(r\\) stehen, mit dem sich ein Punkt berechnen lässt?';
          return 'Die Richtung passt: \\(r\\) fällt heraus. Entscheidend ist, was übrig bleibt — eine wahre Aussage oder ein Widerspruch?'; },
        loesung: function(A){ var a = A.u[0], b = A.v[1], Q = A.Q, E = A.A;
          return 'x{:}\\ ' + summe(E[0], [[a, 's']]) + ' = ' + summe(Q[0], [[A.d[0], 'r']]) + '\\ \\Rightarrow\\ s = ' + summe(A.si, [[A.ab[0], 'r']]) + '\\); \\(y{:}\\ ' + summe(E[1], [[b, 't']]) + ' = ' + summe(Q[1], [[A.d[1], 'r']]) + '\\ \\Rightarrow\\ t = ' + summe(A.ta, [[A.ab[1], 'r']]) +
            '\\); \\(\\text{in } z{:}\\ ' + summe(A.L, [[A.m, 'r']]) + ' = ' + summe(Q[2], [[A.d[2], 'r']]) + '\\); \\(' +
            (A.nr === 0 ? '\\Rightarrow\\ r = ' + bruch(-A.de, A.ga) + '\\text{: genau eine Lösung, } g \\text{ durchstösst } E'
              : A.nr === 1 ? '\\Rightarrow\\ ' + z(A.L) + ' = ' + z(Q[2]) + '\\text{: Widerspruch, keine Lösung — echt parallel}'
              : '\\Rightarrow\\ ' + z(A.L) + ' = ' + z(Q[2]) + '\\text{: wahr für jedes } r \\text{ — } g \\text{ liegt in } E'); } },

      /* K4: Lage zweier Ebenen. F hat als Spannvektoren Kombinationen von u und v (parallel oder identisch) oder einen
         Vektor, der aus der Ebene herausführt (Schnittgerade). Der Stützpunkt von F entscheidet per Punktprobe. */
      'lage-ee': { felder: ['l'], muster: 'Die Ebenen E und F {l:' + LAGE_EE.join('|') + '}',
        sperr: function(A){ return uvKey(A.u, A.v); }, schl: function(A){ return 'le|' + vs(A.A) + '|' + vs(A.u) + '|' + vs(A.v) + '|' + vs(A.B) + '|' + vs(A.p) + '|' + vs(A.q); },
        eingabe: function(A){ return { l: A.lage }; },
        neu: function(){
          for (;;){
            var E = ebeneXY(['d'], [1, -1, 2, -2]), nr = zufallG(0, 2), u = E.u, v = E.v;
            var K = zufall([[[1, 0], [0, 1], '\\vec u', '\\vec v'], [[0, 1], [1, 0], '\\vec v', '\\vec u'], [[2, 0], [0, 1], '2\\,\\vec u', '\\vec v'], [[1, 0], [0, -1], '\\vec u', '-\\vec v'],
              [[1, 1], [0, 1], '\\vec u + \\vec v', '\\vec v'], [[1, 0], [1, -1], '\\vec u', '\\vec u - \\vec v'], [[-1, 0], [0, 2], '-\\vec u', '2\\,\\vec v']]);
            var p = plus([0, 0, 0], u, K[0][0], v, K[0][1]), q = plus([0, 0, 0], u, K[1][0], v, K[1][1]), ga = 0, de = 0, si = zufallG(-2, 3), ta = zufallG(-2, 3);
            if (nr === 2){ ga = zufall([-2, -1, 1, 2]); q = [q[0], q[1], q[2] + ga]; de = zufallG(-2, 2); }
            else if (nr === 1) de = zufall([-3, -2, -1, 1, 2, 3]);
            else if (si === 0 && ta === 0 && Math.random() < 0.7) continue;
            var B = plus(E.A, u, si, v, ta); B[2] += de;
            if (Math.max.apply(null, B.concat(p, q).map(Math.abs)) > 12) continue;
            return { A: E.A, u: u, v: v, B: B, p: p, q: q, K: K, nr: nr, lage: LAGE_EE[nr], ga: ga, de: de, si: si, ta: ta,
              text: 'Gegeben sind ' + txtE(E.A, u, v) + ' und ' + txtE(B, p, q, 'F') + '. Vergleich die Spannvektoren und mach, wenn nötig, die Punktprobe. Wie liegen die Ebenen zueinander?' };
          } },
        fehler: function(A){ return andere(LAGE_EE, A.lage).map(function(l){ return [{ l: l }, null]; }); },
        pruefen: function(A, e){
          if (e.l === A.lage) return null;
          if (A.nr === 2) return 'Prüf beide Spannvektoren von \\(F\\): Lässt sich wirklich <b>jeder</b> aus \\(\\vec u\\) und \\(\\vec v\\) kombinieren? Die \\(x\\)- und die \\(y\\)-Komponente legen die Kombination fest — passt dann auch \\(z\\)?';
          if (e.l === LAGE_EE[2]) return 'Vergleich die Spannvektoren: Lassen sich die von \\(F\\) aus \\(\\vec u\\) und \\(\\vec v\\) kombinieren (Vielfaches, Summe, Differenz)? Dann haben beide Ebenen dieselbe Stellung.';
          return 'Die Stellung der Ebenen ist dieselbe. Ob sie zusammenfallen, entscheidet die Punktprobe: Liegt der Stützpunkt von \\(F\\) in \\(E\\)?'; },
        loesung: function(A){ var g = glProbe(A, A.B), w = A.A[2] + A.u[2] * A.si + A.v[2] * A.ta, al, be, zw;
          if (A.nr === 2){ al = A.q[0] / A.u[0]; be = A.q[1] / A.v[1]; zw = A.u[2] * al + A.v[2] * be;
            return '\\text{2. Spannvektor von } F{:}\\ x \\text{ und } y \\text{ verlangen } ' + summe(0, [[al, '\\vec u'], [be, '\\vec v']]) + '\\); \\(\\text{das gäbe } z = ' + z(zw) + ' \\neq ' + z(A.q[2]) + '\\text{: keine Kombination}\\); \\(\\Rightarrow\\ \\text{verschiedene Stellung, Schnittgerade}'; }
          return '\\text{Spannvektoren von } F{:}\\ ' + A.K[2] + '\\ \\text{und}\\ ' + A.K[3] + '\\text{: gleiche Stellung}\\); \\(\\text{Punktprobe } ' + pkt(A.B) + '{:}\\ s = ' + z(A.si) + ',\\ t = ' + z(A.ta) + ';\\ z{:}\\ ' + z(w) +
            (A.nr === 0 ? ' = ' + z(A.B[2]) + '\\ \\Rightarrow\\ \\text{identisch}' : ' \\neq ' + z(A.B[2]) + '\\ \\Rightarrow\\ \\text{echt parallel}'); } },

      /* K5: Höhe über einem Grundrisspunkt (Pultdach, Vordach, Rampe). Fehlerbilder: y statt t eingesetzt, mit s statt t
         gerechnet, Höhe der Vorderkante vergessen, Parameter t als Höhe angegeben, Höhe der Hinterkante. */
      'dachhoehe': { felder: ['z'], muster: 'z = {z} m',
        sperr: function(A){ return uvKey(A.u, A.v); }, schl: function(A){ return 'dh|' + vs(A.u) + '|' + vs(A.v) + '|' + A.h0 + '|' + A.x + '|' + A.y; },
        eingabe: function(A){ return { z: String(A.soll) }; },
        neu: function(){
          for (;;){
            var D = dach(true), s = zufall([0.2, 0.25, 0.4, 0.5, 0.6, 0.75, 0.8]), t = zufall([0.1, 0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9]);
            var x = r2(D.b * s), y = r2(D.l * t), soll = Math.round((D.h0 + D.dz * t) * 1000) / 1000, falsch = [
              [D.h0 + D.dz * y, 'Du hast \\(y\\) für \\(t\\) eingesetzt. \\(t\\) ist der Anteil an der Schräge: Er folgt aus der \\(y\\)-Gleichung.'],
              [D.h0 + D.dz * s, 'Mit \\(s\\) gerechnet? In der \\(z\\)-Gleichung steht nur \\(t\\) — \\(\\vec u\\) hat die \\(z\\)-Komponente \\(0\\).'],
              [t, 'Das ist der Parameter \\(t\\). Setz ihn in die \\(z\\)-Gleichung ein.'],
              [D.h0 + D.dz, 'Das ist die Höhe der Hinterkante (\\(t = 1\\)). Gesucht ist die Höhe über dem Grundrisspunkt.']];
            if (D.h0) falsch.push([D.dz * t, 'Das ist der Anstieg seit der Vorderkante. Dazu kommt die Höhe des Stützpunkts.']);
            if (r2(soll) !== soll || falsch.some(function(f){ return Math.abs(f[0] - soll) <= 0.07; })) continue;
            return { u: D.u, v: D.v, h0: D.h0, dz: D.dz, b: D.b, l: D.l, s: s, t: t, x: x, y: y, soll: soll, falsch: falsch,
              text: D.satz + ' Wie hoch liegt ' + D.den + ' über dem Grundrisspunkt \\((' + z(x) + ' \\mid ' + z(y) + ')\\)?' };
          } },
        fehler: function(A){ return fehlerListe(A, 'z', A.falsch); },
        pruefen: function(A, e){ return feld(A, 'z', e, A.soll, 'Die Grundrisskoordinaten legen \\(s\\) und \\(t\\) fest (\\(x\\)- und \\(y\\)-Gleichung). Die Höhe liefert dann die \\(z\\)-Gleichung.', A.falsch); },
        loesung: function(A){ return 'y{:}\\ ' + z(A.l) + '\\,t = ' + z(A.y) + '\\ \\Rightarrow\\ t = ' + z(A.t) + '\\); \\(z = ' + z(A.h0) + ' + ' + z(A.dz) + ' \\cdot ' + z(A.t) + ' = ' + z(A.soll) + '\\,\\text{m}'; } },

      /* K5: Liegt ein Punkt auf dem Dach? Punktprobe und Parameterbereich 0 ≤ s, t ≤ 1 (Ränder zählen dazu). */
      'unter-dach': { felder: ['l'], muster: 'Der Punkt {l:' + LAGE_UD.join('|') + '}',
        sperr: function(A){ return uvKey(A.u, A.v); }, schl: function(A){ return 'ud|' + vs(A.u) + '|' + vs(A.v) + '|' + A.h0 + '|' + vs(A.P); },
        eingabe: function(A){ return { l: A.lage }; },
        neu: function(){
          for (;;){
            var D = dach(false), nr = zufallG(0, 2), IN = [0, 0.2, 0.25, 0.4, 0.5, 0.6, 0.75, 0.8, 1], AUS = [1.2, 1.25, 1.5, -0.2, -0.25, -0.5];
            var s = zufall(IN), t = zufall(IN), ab = 0;
            if (nr === 1 || (nr === 2 && Math.random() < 0.3)){ if (Math.random() < 0.5) s = zufall(AUS); else t = zufall(AUS); }
            if (nr === 2) ab = zufall([-1, -0.5, -0.4, 0.4, 0.5, 1]);
            var zE = Math.round((D.h0 + D.dz * t) * 1000) / 1000, P = [r2(D.b * s), r2(D.l * t), r2(zE + ab)];
            if (r2(zE) !== zE || (s === 0 && t === 0)) continue;
            return { u: D.u, v: D.v, h0: D.h0, dz: D.dz, b: D.b, l: D.l, s: s, t: t, P: P, zE: zE, nr: nr, lage: LAGE_UD[nr], drin: s >= 0 && s <= 1 && t >= 0 && t <= 1,
              text: D.satz + ' Liegt der Punkt \\(P' + pkt(P) + '\\) auf der Dachfläche?' };
          } },
        fehler: function(A){ return andere(LAGE_UD, A.lage).map(function(l){ return [{ l: l }, null]; }); },
        pruefen: function(A, e){
          if (e.l === A.lage) return null;
          if (A.nr === 2) return 'Bestimme \\(t\\) aus der \\(y\\)-Gleichung und setz es in die \\(z\\)-Gleichung ein. Vergleich mit der \\(z\\)-Koordinate von \\(P\\).';
          if (e.l === LAGE_UD[2]) return 'Rechne die \\(z\\)-Gleichung mit deinem \\(t\\) nochmals nach und vergleich mit der \\(z\\)-Koordinate von \\(P\\).';
          return 'Die Ebene geht in alle Richtungen weiter, das Dach nicht: Es gehört zu \\(0 \\leq s \\leq 1\\) und \\(0 \\leq t \\leq 1\\), die Ränder zählen dazu. Wie gross sind \\(s\\) und \\(t\\) hier?'; },
        loesung: function(A){ return 's = \\tfrac{' + z(A.P[0]) + '}{' + z(A.b) + '} = ' + z(A.s) + ',\\ t = \\tfrac{' + z(A.P[1]) + '}{' + z(A.l) + '} = ' + z(A.t) + '\\); \\(z{:}\\ ' + z(A.h0) + ' + ' + z(A.dz) + ' \\cdot ' + kl(A.t) + ' = ' + z(A.zE) +
          (A.nr === 2 ? ' \\neq ' + z(A.P[2]) + '\\ \\Rightarrow\\ \\text{nicht in der Ebene}' : A.nr === 1 ? '\\text{ (passt)};\\ ' + (A.s < 0 || A.s > 1 ? 's' : 't') + ' \\text{ liegt nicht zwischen } 0 \\text{ und } 1\\ \\Rightarrow\\ \\text{neben dem Dach}' : '\\text{ (passt)};\\ 0 \\leq s, t \\leq 1\\ \\Rightarrow\\ \\text{auf der Dachfläche}'); } },

      /* K5: Eine schräge Gerade trifft die Fläche (verbindet Kapitel 4 und 5). Die Gerade ist selbst aufzustellen: Sie
         beginnt am Boden in Q und läuft in Richtung d. Gleichsetzen gibt drei Gleichungen; x enthält nur s und r, y nur
         t und r, z nur t und r — Einsetzen genügt. Danach entscheidet der Bereich 0 ≤ s, t ≤ 1 (Ränder kommen nicht vor).
         Die Antwort (auf der Fläche oder daneben) wird vor der Wurfschleife gewürfelt. */
      'schraeg': { felder: ['x', 'y', 'z', 'l'], muster: '<span class="ue-teil">T( {x} | {y} | {z} );</span> <span class="ue-teil">T {l:' + LAGE_SG.join('|') + '}</span>',
        sperr: function(A){ return uvKey(A.u, A.v); }, schl: function(A){ return 'sg|' + vs(A.u) + '|' + vs(A.v) + '|' + A.h0 + '|' + vs(A.Q) + '|' + vs(A.d); },
        eingabe: function(A){ var e = drei(A.T); e.l = A.lage; return e; },
        neu: function(){
          var drin = Math.random() < 0.5, IN = [0.2, 0.25, 0.4, 0.5, 0.6, 0.75, 0.8], AUS = [1.2, 1.25, 1.5, -0.2, -0.25, -0.5];
          var RICHT = [[1, 1, 1], [1, 0, 1], [0, 1, 1], [1, 1, 2], [-1, 1, 1], [1, -1, 1], [2, 1, 2], [1, 2, 2], [-1, 1, 2], [1, -1, 2], [2, 1, 1], [1, 2, 1], [-1, 0, 1], [0, -1, 1]];
          var DING = [['Ein Seil ist am Boden im Punkt', 'verankert und läuft gespannt', 'des Seils'], ['Eine Stange steht am Boden im Punkt', 'und zeigt', 'der Stange'], ['Ein Laserstrahl beginnt am Boden im Punkt', 'und läuft', 'des Strahls']];
          for (;;){
            var D = dach(false), s = zufall(IN), t = zufall(IN), d = zufall(RICHT), ding = zufall(DING);
            if (!drin){ if (Math.random() < 0.5) s = zufall(AUS); else t = zufall(AUS); }
            var T = [r2(D.b * s), r2(D.l * t), r2(D.h0 + D.dz * t)], r = T[2] / d[2], Q = [r2(T[0] - r * d[0]), r2(T[1] - r * d[1]), 0];
            var halb = function(w){ return gl(w * 2, Math.round(w * 2)); };
            if (!T.concat(Q, [r]).every(halb) || Math.max.apply(null, Q.map(Math.abs)) > 12) continue;
            if (gl(D.l * d[2] - D.dz * d[1], 0)) continue;                    // Gerade parallel zur Ebene
            if (gl(Q[0], T[0]) && gl(Q[1], T[1])) continue;
            var senk = [Q[0], Q[1], r2(D.h0 + D.dz * Q[1] / D.l)];           // Fehlbild: senkrecht über Q statt schräg
            if (vgleich(senk, T)) continue;
            return { u: D.u, v: D.v, h0: D.h0, dz: D.dz, b: D.b, l: D.l, s: s, t: t, r: r, Q: Q, d: d, T: T, senk: senk, drin: drin, lage: LAGE_SG[drin ? 0 : 1],
              text: D.satz + ' ' + ding[0] + ' \\(Q' + pkt(Q) + '\\) ' + ding[1] + ' in Richtung \\(' + vek(d) + '\\). Stell die Gleichung der Geraden auf, berechne den Punkt \\(T\\), in dem sie die Ebene trifft, und entscheide, ob \\(T\\) auf der Fläche liegt.' };
          } },
        fehler: function(A){ var a = drei(A.T), b = drei(A.Q), c = drei(A.senk); a.l = andere(LAGE_SG, A.lage)[0]; b.l = A.lage; c.l = A.lage; return [[a, null], [b, null], [c, null]]; },
        pruefen: function(A, e){
          var ev = [e.x, e.y, e.z];
          if (vgleich(ev, A.T)) return e.l === A.lage ? null : 'Der Treffpunkt stimmt. Auf der Fläche liegt er nur, wenn \\(s\\) und \\(t\\) beide zwischen \\(0\\) und \\(1\\) liegen. Wie gross sind sie hier?';
          if (vgleich(ev, A.Q)) return 'Das ist der Startpunkt am Boden. Gesucht ist der Punkt, in dem die Gerade die Ebene trifft: Setz \\(r\\) in die Geradengleichung ein.';
          if (vgleich(ev, A.senk)) return 'Das ist der Flächenpunkt senkrecht über \\(Q\\). Die Gerade läuft aber schräg: \\(\\vec r = \\vec r_Q + r \\cdot \\vec d\\). Setz sie mit der Ebene gleich.';
          if (gl(e.z, A.T[2]) || gl(e.x, A.T[0]) || gl(e.y, A.T[1])) return 'Ein Teil stimmt. Setz dein \\(r\\) nochmals in alle drei Zeilen der Geradengleichung ein.';
          return 'Geradengleichung: \\(\\vec r = \\vec r_Q + r \\cdot \\vec d\\). Gleichsetzen mit der Ebene gibt drei Gleichungen für \\(r\\), \\(s\\), \\(t\\). Die \\(y\\)- und die \\(z\\)-Gleichung enthalten nur \\(t\\) und \\(r\\): Beginn dort.'; },
        loesung: function(A){
          return 'x{:}\\ ' + z(A.b) + 's = ' + summe(A.Q[0], [[A.d[0], 'r']]) + '\\); \\(y{:}\\ ' + z(A.l) + 't = ' + summe(A.Q[1], [[A.d[1], 'r']]) + '\\); \\(z{:}\\ ' + summe(A.h0, [[A.dz, 't']]) + ' = ' + summe(0, [[A.d[2], 'r']]) +
            '\\); \\(\\Rightarrow\\ r = ' + z(A.r) + ',\\ s = ' + z(A.s) + ',\\ t = ' + z(A.t) + '\\); \\(T' + pkt(A.T) + '\\); \\(' +
            (A.drin ? '0 \\leq s, t \\leq 1\\ \\Rightarrow\\ \\text{auf der Fläche}' : (A.s < 0 || A.s > 1 ? 's' : 't') + ' \\text{ liegt nicht zwischen } 0 \\text{ und } 1\\ \\Rightarrow\\ \\text{neben der Fläche}'); } }
    };

    /* Pultdach, Vordach oder Rampe: E: r = (0|0|h0) + s(b|0|0) + t(0|l|dz), Masse in Metern. mitRampe: auch Rampen (h0 = 0). */
    function dach(mitRampe){
      var art = zufall(mitRampe ? ['Pultdach', 'Pultdach', 'Vordach', 'Rampe'] : ['Pultdach', 'Pultdach', 'Vordach']);
      var b = zufall([4, 5, 6, 8, 10, 12]), l = zufall([4, 5, 8, 10]), h0 = art === 'Rampe' ? 0 : zufall([2.5, 3, 3.5, 4, 4.5, 5]), dz = art === 'Rampe' ? zufall([0.5, 0.8, 1, 1.2, 1.5]) : zufall([1, 1.5, 2, 2.5, 3]);
      var u = [b, 0, 0], v = [0, l, dz];
      return { art: art, b: b, l: l, h0: h0, dz: dz, u: u, v: v, den: art === 'Rampe' ? 'die Rampe' : 'das Dach',
        satz: (art === 'Rampe' ? 'Eine Rampe' : 'Ein ' + art) + ' wird beschrieben durch ' + txtE([0, 0, h0], u, v) + ' mit \\(0 \\leq s, t \\leq 1\\) (Masse in Metern).' };
    }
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
          gesehen.push(v); var o = {}; o[f] = String(v); aus.push([o, null]); } });
      return aus;
    }

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false, gesehen = [];
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'), zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        for (var v = 0; v < 40 && (gesperrt(T, A) || (T.schl && gesehen.indexOf(T.schl(A)) >= 0)); v++) A = T.neu();
        if (T.schl){ gesehen.push(T.schl(A)); if (gesehen.length > 12) gesehen.shift(); }   // keine Aufgabe zweimal in der laufenden Serie
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T; box.__sperre = SPERRE;
        auf.innerHTML = nb(A.text);
        var html = T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="decimal" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">';
            return '<select aria-label="' + f + '" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        setzen(auf);
      }
      function pruefen(){
        if (geloest) return;
        var e = {}, leer = false, kaputt = false, komma = false;
        ein.querySelectorAll('select').forEach(function(w){ e[w.dataset.f] = w.value; if (!w.value) leer = true; });
        ein.querySelectorAll('input').forEach(function(i){ var r = zahl(i.value); e[i.dataset.f] = r.wert; if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; if (r.komma) komma = true; i.classList.toggle('falsch', !r.leer && isNaN(r.wert)); });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = 'Fülle alle Felder aus.'; return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>12</code>, <code>-3</code> oder <code>4.8</code> — ohne Einheit, ohne Rechenzeichen.'; return; }
        versuche++;
        var f = T.pruefen(A, e);
        if (f === null){
          serie = versuche === 1 ? serie + 1 : 0; geloest = true;
          rueck.className = 'ue-rueck richtig';
          rueck.innerHTML = '✓ Richtig' + (komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + ' <button type="button" class="ue-weiter">Nächste</button>';
          rueck.querySelector('.ue-weiter').addEventListener('click', neu);
        } else {
          serie = 0; rueck.className = 'ue-rueck falsch';
          rueck.innerHTML = nb(f) + (versuche >= 2 ? ' <details class="ue-loes"><summary>Lösung</summary>\\(' + T.loesung(A) + '\\)</details>' : '');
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
       (mit cls gefüllt, z. B. "w-a") · ["f", [[x,y],…], cls] Fläche ohne Rand (Raumbild) · ["n", [x,y], "1"] Nummer im Kreis ·
       ["a", [x,y], [x,y], cls] Pfeil · ["p", [x,y], cls] Punkt mit Klasse.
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
      else if (t === 'p') F.punkt(e[1], e[2] ? 'g-pkt ' + e[2] : undefined);
      else if (t === 'a'){ pfeil(F, e[1], e[2], e[3]); if (e[4]) vname(F, e[4][0], e[4][1], e[3], e[4][2], e[4][3]); }
      else if (t === 'r') F.rechts(e[1], e[2], e[3], '');
      else if (t === 'f') F.vieleck(e[1], e[2] || 'r-flaeche');
      else if (t === 'n'){ F.kreis(e[1], 9 / F.s, 'nr-kreis'); F.text(e[1], e[2], 'nummer', 0, 4.5); }
      else if (t === 'w') winkelMarke(F, e[1], e[2], e[3], e[5] || 20, e[6] || 'winkelbogen', e[4], 'winkel klein', !!e[6]);
    });
    svg.setAttribute('role', 'img');
  });
})();
</script>
