<script>
/* Leitprogramm Geometrie-Grundlagen — Geometrie-Arbeitsbereiche mit Aufgabenleiste, Übungen mit Rückmeldung, Figuren zu
   den Aufgaben. Gerüst (Flaeche, Leiste, arbeitsbereich, Übungsrahmen) wie im Leitprogramm Dreiecke
   (scripts/lp/dreiecke/seite.js), Inhalte neu. Notation wie auf der Themenseite 5.1: Winkel in Grad mit Gradzeichen,
   in Radiant als Vielfaches von π oder als Dezimalzahl mit «rad»; 180° = π rad; Neben-, Scheitel-, Stufen- und
   Wechselwinkel, Komplement- und Supplementwinkel.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Figur · orange = Hilfslinie und der Winkel, um den es geht ·
   grün = Gesuchtes, Ergebnis · rot = Fehler. Dezimalpunkt; gerundet mit «≈». */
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
    if (m) return { wert: parseFloat(m[1]) / parseFloat(m[2]), komma: komma };
    return { wert: /^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN, komma: komma };
  }
  /* Vergleich gerundeter Ergebnisse: richtig auf zwei Dezimalen (Toleranz 0.006); «nah» heisst: richtig gerechnet,
     aber zu grob gerundet. */
  function stimmt(e, soll, tol){ return Math.abs(e - soll) <= (tol || 0.006) + 1e-9; }
  function nah(e, soll, tol){ return !stimmt(e, soll, tol) && Math.abs(e - soll) <= Math.max(0.06, Math.abs(soll) * 0.005); }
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
        if (k === n){ nr.textContent = '✓'; tx.innerHTML = 'Alle ' + n + ' Aufgaben gelöst — weiter mit dem Kontrollclip.'; bt.textContent = 'nochmals'; bv.hidden = true; box.classList.add('fertig'); }
        else { nr.textContent = k + '/' + n; tx.innerHTML = k + ' von ' + n + ' gelöst, ' + (n - k) + ' übersprungen.'; bt.textContent = 'zu den offenen ▶'; bv.hidden = false; box.classList.remove('fertig'); }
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
    var F = Flaeche(fig.querySelector('svg'), o.fenster), regler = {}, bewegt = {}, aufgabe = null, gewaehlt = null, richtig = false, pruefen = function(){};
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
    function meldung(cls, html){ rueck.className = 'g-rueck ' + cls; rueck.innerHTML = html; setzen(rueck); }
    function wahl(kid){
      if (!aufgabe || !aufgabe.wahl || richtig) return;
      gewaehlt = kid;
      if (kid === aufgabe.wahl.richtig){ richtig = true; meldung('richtig', '✓ ' + (aufgabe.wahl.gut || 'Richtig.')); }
      else meldung('falsch', (aufgabe.wahl.rueck || {})[kid] || 'Das ist nicht die gesuchte Linie.');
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
        if (isNaN(e.wert)) return meldung('hinweis', 'Eine Zahl wie <code>12</code> oder <code>4.8</code> — ohne Einheit.');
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
      aufgabe: function(a){ aufgabe = a; gewaehlt = null; richtig = false; rueck.className = 'g-rueck'; rueck.innerHTML = ''; eingabeZeigen(); zeichnen(); },
      aufraeumen: function(){ for (var bk in bewegt) delete bewegt[bk]; aufgabe = null; gewaehlt = null; richtig = false; F.drehen(0); rueck.className = 'g-rueck'; rueck.innerHTML = ''; eingabeZeigen(); }
    };
    function zeichnen(){
      var w = werte(); w.gewaehlt = gewaehlt; w.richtig = richtig;
      if (aufgabe && aufgabe.fest) for (var fk in aufgabe.fest) w[fk] = aufgabe.fest[fk];
      anzeigen(w);
      var zeile = fig.querySelector('.sl-row'); if (zeile) zeile.style.display = aufgabe && aufgabe.ohneRegler ? 'none' : '';
      F.leeren();
      var text = o.zeichnen(F, w, { aufgabe: aufgabe, wahl: aufgabe && aufgabe.wahl ? wahl : null });
      // Formeln nur neu setzen, wenn sich der Text geändert hat (Regler feuern viele Ereignisse)
      if (formel && formel.__text !== text){ formel.__text = text; formel.innerHTML = text || ''; setzen(formel); }
      pruefen();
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
    zeichnen();
  }

  /* ---------- Helfer für Winkel in Grad ---------- */
  function pol(m, r, w){ return [m[0] + r * cosG(w), m[1] + r * sinG(w)]; }
  /* gefüllter Winkel bei m von w0 bis w1 (Grad, gegen den Uhrzeigersinn), Beschriftung auf der Winkelhalbierenden */
  function sektor(F, m, w0, w1, rpx, cls, text, tcls, rText){
    if (w1 - w0 < 0.5) return;
    if (w1 - w0 > 359.5) F.kreis(m, rpx / F.s, cls); else F.bogen(m, grad(w0), grad(w1), rpx, cls, true);
    if (text) F.text(pol(m, (rText || rpx + 13) / F.s, (w0 + w1) / 2), text, tcls || 'winkel', 0, 4);
  }
  function ggT(a, b){ a = Math.abs(a); b = Math.abs(b); while (b){ var t = a % b; a = b; b = t; } return a || 1; }
  function kuerze(zl, nn){ var g = ggT(zl, nn); return [zl / g, nn / g]; }
  /* Vielfaches von π als LaTeX: piB(5, 12) → \tfrac{5\pi}{12} */
  function piB(zl, nn){
    if (zl === 0) return '0';
    var kopf = (zl === 1 ? '' : zl) + '\\pi';
    return nn === 1 ? kopf : '\\tfrac{' + kopf + '}{' + nn + '}';
  }
  function piGrad(g){ var q = kuerze(Math.round(g), 180); return piB(q[0], q[1]); }

  /* ---------- Kapitel 1: Winkel und Winkelpaare ----------
     Unterschied zu den Animationen «Winkelpaare» und «Stufen- und Wechselwinkel an Parallelen» der Themenseite 5.1:
     Dort zieht man frei und liest ab. Hier stellt man α ein (Schritt 5°), die Leiste verlangt Zielwerte, lässt den
     Scheitel-, Stufen- und Wechselwinkel in der Figur antippen und Winkel berechnen; der zweite Regler dreht h aus der
     Parallelen. g waagrecht durch P, h durch Q; die Schneidende geht unter dem Winkel α durch P und Q.
     Die vier Winkel bei P heissen p1 (= α, zwischen g nach rechts und der Schneidenden nach oben), p2, p3, p4 gegen den
     Uhrzeigersinn, bei Q entsprechend q1 … q4: q1 ist der Stufenwinkel, q3 der Wechselwinkel von α.
     Startwert α = 55° wie im Einführungsclip. Farben: α orange, gleich grosse Winkel orange, Ergebnis grün. */
  arbeitsbereich('sim1', {
    fenster: { w: 320, h: 230, x0: 0, x1: 10, y0: 0, karo: false },
    zeichnen: function(F, w, k){
      var Au = k.aufgabe || {}, al = w.al, d = w.d, v = 1.3 / Math.tan(grad(al)), P = [5 - v, 2.3], Q = [5 + v, 4.9];
      var W = { p1: [P, 0, al], p2: [P, al, 180], p3: [P, 180, 180 + al], p4: [P, 180 + al, 360],
                q1: [Q, d, al], q2: [Q, al, 180 + d], q3: [Q, 180 + d, 180 + al], q4: [Q, 180 + al, 360 + d] };
      F.strecke([-1, 2.3], [11, 2.3], 'figur-linie');
      F.strecke(pol(Q, -12, d), pol(Q, 12, d), 'figur-linie');
      F.strecke(pol(P, -12, al), pol(P, 12, al), 'hilfe2');
      F.text([9.55, 2.3], 'g', 'seite', 0, -6);
      var hs = Q[0] > 5.6 ? -1 : 1, hp = pol(Q, hs * 2.6, d);   // «h» nahe bei Q, auf der Seite mit mehr Platz: bleibt an allen Reglerenden im Bild
      F.text(hp, 'h', 'seite', 0, -6);
      function zeig(id, cls, text, tcls){ var q = W[id]; sektor(F, q[0], q[1], q[2], 26, cls, text, tcls); }
      if (k.wahl){
        zeig('p1', 'w-a', 'α');
        ['p2', 'p3', 'p4', 'q1', 'q2', 'q3', 'q4'].forEach(function(id){
          if (w.richtig && id === Au.wahl.richtig) return;
          var q = W[id]; F.kandidatSektor(id, q[0], q[1], q[2], 26, k.wahl); });
        if (w.richtig) zeig(Au.wahl.richtig, 'w-b', '✓', 'winkel gruen');
        return Au.zeile || '';
      }
      if (Au.frage){
        zeig('p1', 'w-a', z(al) + '°'); zeig('q2', 'w-c', w.richtig ? 'β = ' + z(180 - al) + '°' : 'β', 'winkel tinte', 46);
        zeig('q3', 'w-b', w.richtig ? 'γ = ' + z(al) + '°' : 'γ', 'winkel gruen', 46);
        return Au.zeile || '';
      }
      var par = d === 0;
      zeig('p1', 'w-a', 'α'); zeig('p3', 'w-a'); zeig('p2', 'w-c', 'β', 'winkel tinte'); zeig('p4', 'w-c');
      zeig('q1', par ? 'w-a' : 'w-b', 'α′', par ? 'winkel' : 'winkel gruen'); zeig('q3', par ? 'w-a' : 'w-b'); zeig('q2', 'w-c'); zeig('q4', 'w-c');
      return '\\(\\alpha = ' + z(al) + '°\\); Nebenwinkel \\(\\beta = ' + z(180 - al) + '°\\); Stufenwinkel \\(\\alpha^{\\prime} = ' + z(al - d) + '°\\) — '
        + (par ? '\\(g \\parallel h\\)' : '\\(g\\) und \\(h\\) sind nicht parallel');
    },
    aufgaben: [
      { text: 'Erkunde: Zieh an \\(\\alpha\\). Welche der acht Winkel sind immer so gross wie \\(\\alpha\\)?', probe: { al: 80 }, ziel: function(w){ return w.bewegt.al; } },
      { text: 'Wähl \\(\\alpha\\) so, dass der Nebenwinkel \\(\\beta\\) doppelt so gross ist wie \\(\\alpha\\).', probe: { al: 60 }, ziel: function(w){ return w.al === 60; } },
      { text: 'Wähl \\(\\alpha\\) so, dass alle acht Winkel gleich gross sind.', probe: { al: 90 }, ziel: function(w){ return w.al === 90 && w.d === 0; } },
      { text: 'Tipp den Scheitelwinkel von \\(\\alpha\\) an.', setup: function(s){ s.setze({ al: 65, d: 0 }); s.sperre('al', 'd'); }, zeile: '\\(g \\parallel h\\). Sieben Winkel stehen zur Wahl.',
        wahl: { richtig: 'p3', gut: 'Scheitelwinkel liegen sich am selben Scheitel gegenüber. Sie sind gleich gross.', rueck: {
          p2: 'Das ist ein Nebenwinkel von \\(\\alpha\\): Er liegt neben \\(\\alpha\\) und ergänzt ihn zu \\(180°\\).',
          p4: 'Das ist ein Nebenwinkel von \\(\\alpha\\): Er liegt neben \\(\\alpha\\) und ergänzt ihn zu \\(180°\\).',
          q1: 'Dieser Winkel liegt am anderen Schnittpunkt. Der Scheitelwinkel hat denselben Scheitel wie \\(\\alpha\\).',
          q2: 'Dieser Winkel liegt am anderen Schnittpunkt. Der Scheitelwinkel hat denselben Scheitel wie \\(\\alpha\\).',
          q3: 'Dieser Winkel liegt am anderen Schnittpunkt. Der Scheitelwinkel hat denselben Scheitel wie \\(\\alpha\\).',
          q4: 'Dieser Winkel liegt am anderen Schnittpunkt. Der Scheitelwinkel hat denselben Scheitel wie \\(\\alpha\\).' } } },
      { text: 'Tipp den Stufenwinkel von \\(\\alpha\\) an.', setup: function(s){ s.setze({ al: 115, d: 0 }); s.sperre('al', 'd'); }, zeile: '\\(g \\parallel h\\). Sieben Winkel stehen zur Wahl.',
        wahl: { richtig: 'q1', gut: 'Der Stufenwinkel liegt am anderen Schnittpunkt an der gleichen Stelle wie \\(\\alpha\\). An Parallelen ist er gleich gross.', rueck: {
          p2: 'Dieser Winkel hat denselben Scheitel wie \\(\\alpha\\). Der Stufenwinkel liegt am anderen Schnittpunkt.',
          p3: 'Das ist der Scheitelwinkel: Er hat denselben Scheitel wie \\(\\alpha\\). Der Stufenwinkel liegt am anderen Schnittpunkt.',
          p4: 'Dieser Winkel hat denselben Scheitel wie \\(\\alpha\\). Der Stufenwinkel liegt am anderen Schnittpunkt.',
          q2: 'Richtiger Schnittpunkt, aber die falsche Seite der Schneidenden. Wo liegt \\(\\alpha\\) an seinem Schnittpunkt?',
          q3: 'Das ist der Wechselwinkel: Er liegt auf der anderen Seite der Schneidenden und der Parallelen. Wo liegt \\(\\alpha\\) an seinem Schnittpunkt?',
          q4: 'Richtiger Schnittpunkt, aber die falsche Seite der Parallelen. Wo liegt \\(\\alpha\\) an seinem Schnittpunkt?' } } },
      { text: 'Tipp den Wechselwinkel von \\(\\alpha\\) an.', setup: function(s){ s.setze({ al: 70, d: 0 }); s.sperre('al', 'd'); }, zeile: '\\(g \\parallel h\\). Sieben Winkel stehen zur Wahl.',
        wahl: { richtig: 'q3', gut: 'Der Wechselwinkel liegt am anderen Schnittpunkt, auf der anderen Seite der Schneidenden und zwischen den Parallelen wie \\(\\alpha\\). An Parallelen ist er gleich gross.', rueck: {
          p2: 'Dieser Winkel hat denselben Scheitel wie \\(\\alpha\\). Der Wechselwinkel liegt am anderen Schnittpunkt.',
          p3: 'Das ist der Scheitelwinkel: gleicher Scheitel. Der Wechselwinkel liegt am anderen Schnittpunkt.',
          p4: 'Dieser Winkel hat denselben Scheitel wie \\(\\alpha\\). Der Wechselwinkel liegt am anderen Schnittpunkt.',
          q1: 'Das ist der Stufenwinkel: gleiche Seite der Schneidenden wie \\(\\alpha\\). Beim Wechselwinkel wechselt die Seite.',
          q2: 'Dieser Winkel liegt ausserhalb der Parallelen. \\(\\alpha\\) und sein Wechselwinkel liegen beide dazwischen.',
          q4: 'Dieser Winkel liegt zwischen den Parallelen, aber auf derselben Seite der Schneidenden wie \\(\\alpha\\). Beim Wechselwinkel wechselt die Seite.' } } },
      { text: 'Dreh \\(h\\) mit dem zweiten Regler aus der Parallelen. Vergleiche \\(\\alpha\\) und den Stufenwinkel \\(\\alpha^{\\prime}\\) in der Zeile.', probe: { d: 10 },
        ziel: function(w){ return w.bewegt.d && w.d !== 0; } },
      { text: '\\(g \\parallel h\\) und \\(\\alpha = 40°\\). Wie gross sind \\(\\beta\\) und \\(\\gamma\\)?', setup: function(s){ s.setze({ al: 40, d: 0 }); s.sperre('al', 'd'); },
        zeile: 'gegeben \\(g \\parallel h\\) und der orange Winkel \\(40°\\); gesucht \\(\\beta\\) und \\(\\gamma\\)',
        frage: [{ name: 'b', label: '\\(\\beta =\\)', einheit: '°', soll: 140, fehler: [[40, '\\(\\beta\\) ist nicht der Stufenwinkel, sondern dessen Nebenwinkel.'], [50, 'Das ergänzt \\(40°\\) zu \\(90°\\). Nebenwinkel ergänzen sich zu \\(180°\\).']], tipp: 'Der Stufenwinkel von \\(40°\\) liegt direkt neben \\(\\beta\\).' },
                { name: 'c', label: '\\(\\gamma =\\)', einheit: '°', soll: 40, fehler: [[140, '\\(\\gamma\\) ist der Wechselwinkel des orangen Winkels. An Parallelen sind Wechselwinkel gleich gross.'], [50, 'Das ergänzt \\(40°\\) zu \\(90°\\). Welches Winkelpaar bilden \\(\\gamma\\) und der orange Winkel?']], tipp: 'Welches Winkelpaar bilden \\(\\gamma\\) und der orange Winkel?' }] }
    ]
  });

  /* ---------- Kapitel 2: Grad und Radiant ----------
     Unterschied zum «Winkel-Visualisierer» der Themenseite 5.1 (frei drehen, beide Masse ablesen): Hier dreht der Regler
     in Schritten von 15°; die Leiste blendet je nach Aufgabe ein Mass aus, sodass man umrechnen muss, um das Ziel zu
     treffen, und fragt drei Werte ab, die nicht auf dem Raster liegen (1.5 rad, 50°, 2.5 rad). Einheitskreis, Radius 1:
     Der orange Bogen ist so lang wie der Winkel in Radiant. Startwert 60° (einer der Winkel aus dem Einführungsclip). */
  arbeitsbereich('sim2', {
    fenster: { w: 320, h: 290, x0: -1.65, x1: 1.65, y0: -1.45, karo: false },
    zeichnen: function(F, w, k){
      var Au = k.aufgabe || {}, phi = w.phi, M = [0, 0], i, E = pol(M, 1, phi), rad = phi * PI / 180;
      F.strecke([-1.3, 0], [1.3, 0], 'verlaengerung'); F.strecke([0, -1.3], [0, 1.3], 'verlaengerung');
      F.kreis(M, 1, 'einheitskreis');
      for (i = 0; i < 360; i += 15) F.strecke(pol(M, i % 90 === 0 ? 0.9 : 0.95, i), pol(M, 1, i), 'teilstrich');
      sektor(F, M, 0, phi, 28, 'w-a');
      if (phi > 359.5) F.kreis(M, 1, 'bogen'); else if (phi > 0.5) F.bogen(M, 0, grad(phi), F.s, 'bogen');
      F.strecke(M, [1, 0], 'schenkel'); F.strecke(M, E, 'schenkel'); F.punkt(E);
      F.text([0.55, 0], 'r = 1', 'mass', 0, 13);
      if (Au.frage) return Au.zeile || '';
      if (Au.zeig === 'grad') return '\\(\\varphi = ' + z(phi) + '°\\)';
      if (Au.zeig === 'rad') return '\\(\\varphi = ' + piGrad(phi) + '\\)';
      return '\\(\\varphi = ' + z(phi) + '° = ' + piGrad(phi) + (phi === 0 ? '' : ' \\approx ' + rad.toFixed(3)) + '\\,\\text{rad}\\) — der orange Bogen ist \\(' + rad.toFixed(3) + '\\) Radien lang';
    },
    aufgaben: [
      { text: 'Erkunde: Zieh an \\(\\varphi\\). Vergleiche den Winkel in Grad, in Radiant und die Länge des orangen Bogens.', probe: { phi: 150 }, ziel: function(w){ return w.bewegt.phi; } },
      { text: 'Wähl den Winkel so, dass der orange Bogen genau ein Viertel des Kreises ist. Lies ab, wie viel Radiant das sind.', probe: { phi: 90 }, ziel: function(w){ return w.phi === 90; } },
      { text: 'Die Zeile zeigt nur noch Grad. Stell \\(\\varphi = \\tfrac{3\\pi}{4}\\) ein.', zeig: 'grad', probe: { phi: 135 }, ziel: function(w){ return w.phi === 135; } },
      { text: 'Dreh den Zeiger auf \\(\\varphi = \\tfrac{11\\pi}{6}\\).', zeig: 'grad', probe: { phi: 330 }, ziel: function(w){ return w.phi === 330; } },
      { text: 'Jetzt zeigt die Zeile nur Radiant. Stell \\(\\varphi = 240°\\) ein.', zeig: 'rad', verdeckt: ['phi'], probe: { phi: 240 }, ziel: function(w){ return w.phi === 240; } },
      { text: 'Zwei Winkel, \\(\\tfrac{\\pi}{3}\\) und \\(45°\\), werden aneinandergelegt. Stell ihre Summe ein.', zeig: 'grad', probe: { phi: 105 }, ziel: function(w){ return w.phi === 105; } },
      { text: 'Der orange Bogen ist jetzt anderthalbmal so lang wie der Radius: \\(\\varphi = 1.5\\,\\text{rad}\\). Wie viel Grad sind das (zwei Dezimalen)?', fest: { phi: 1.5 * 180 / PI }, verdeckt: ['phi'],
        setup: function(s){ s.sperre('phi'); }, zeile: 'gegeben \\(\\varphi = 1.5\\,\\text{rad}\\) (Bogen = 1.5 Radien); gesucht \\(\\varphi\\) in Grad',
        frage: [{ name: 'g', label: '\\(\\varphi \\approx\\)', einheit: '°', soll: 85.94, fehler: [[90, 'Knapp daneben: \\(90°\\) wären \\(\\tfrac{\\pi}{2} \\approx 1.57\\,\\text{rad}\\). Rechne genau.'], [0.03, 'Verkehrt herum: Von Radiant zu Grad wird mit \\(\\tfrac{180°}{\\pi}\\) multipliziert.'], [270, 'Das ist \\(1.5 \\cdot 180\\). Hier steht kein \\(\\pi\\) im Winkel: Teile noch durch \\(\\pi\\).'], [171.89, 'Das ist das Doppelte: \\(\\pi\\,\\text{rad}\\) entsprechen \\(180°\\), nicht \\(360°\\).']], tipp: '\\(\\pi\\,\\text{rad} = 180°\\), also \\(1.5\\,\\text{rad} = 1.5 \\cdot \\tfrac{180°}{\\pi}\\).' }] },
      { text: '\\(\\varphi = 50°\\). Wie viel Radiant sind das (zwei Dezimalen)?', fest: { phi: 50 }, verdeckt: ['phi'], setup: function(s){ s.sperre('phi'); }, zeile: 'gegeben \\(\\varphi = 50°\\); gesucht \\(\\varphi\\) in Radiant',
        frage: [{ name: 'r', label: '\\(\\varphi \\approx\\)', einheit: 'rad', soll: 0.87, fehler: [[2864.79, 'Verkehrt herum: Von Grad zu Radiant wird mit \\(\\tfrac{\\pi}{180°}\\) multipliziert. Ein Winkel unter \\(180°\\) hat weniger als \\(3.15\\,\\text{rad}\\).'], [0.28, 'Das ist \\(\\tfrac{50}{180}\\), der Anteil am gestreckten Winkel. Der gestreckte Winkel hat \\(\\pi\\,\\text{rad}\\): multipliziere noch mit \\(\\pi\\).'], [0.44, 'Das ist die Hälfte: Du hast durch \\(360°\\) geteilt. \\(\\pi\\,\\text{rad}\\) entsprechen \\(180°\\).']], tipp: '\\(50° \\cdot \\tfrac{\\pi}{180°}\\).' }] },
      { text: '\\(\\varphi = 2.5\\,\\text{rad}\\). Wie viel Grad sind das (zwei Dezimalen)?', fest: { phi: 2.5 * 180 / PI }, verdeckt: ['phi'], setup: function(s){ s.sperre('phi'); }, zeile: 'gegeben \\(\\varphi = 2.5\\,\\text{rad}\\); gesucht \\(\\varphi\\) in Grad',
        frage: [{ name: 'g', label: '\\(\\varphi \\approx\\)', einheit: '°', soll: 143.24, fehler: [[0.04, 'Verkehrt herum: Von Radiant zu Grad wird mit \\(\\tfrac{180°}{\\pi}\\) multipliziert. Die Figur zeigt einen stumpfen Winkel.'], [450, 'Das ist \\(2.5 \\cdot 180\\). Teile noch durch \\(\\pi\\) — die Figur zeigt weniger als einen gestreckten Winkel.'], [71.62, 'Das ist die Hälfte: \\(\\pi\\,\\text{rad}\\) entsprechen \\(180°\\), nicht \\(90°\\).']], tipp: '\\(2.5 \\cdot \\tfrac{180°}{\\pi}\\).' }] }
    ]
  });

  /* ---------- Kapitel 3: Vom Text zur Skizze ----------
     Unterschied zur Animation «Skizzieren in vier Schritten» der Themenseite 5.1 (eine Leiter, Schritt für Schritt):
     Hier trägt die Skizze Aufgaben. Szene 1, das Boot: Es fährt 4 km geradeaus, dreht um δ nach links und fährt 3 km
     weiter — der Drehwinkel liegt an der Verlängerung, der Winkel im Dreieck ist sein Nebenwinkel. Szene 2, zwei Masten
     (2 m und 6.5 m hoch, 6 m auseinander): die Hilfslinie finden, die ein rechtwinkliges Dreieck erzeugt, seine Katheten
     und die Seillänge. Massstab Szene 1: 1 Einheit = 1 km; Szene 2: 0.75 Einheiten = 1 m. Startwert δ = 60°. */
  function kleiner(w0, w1){ w0 = ((w0 % 360) + 360) % 360; w1 = ((w1 % 360) + 360) % 360; var d = ((w1 - w0) % 360 + 360) % 360; return d <= 180 ? [w0, w0 + d] : [w1, w1 + 360 - d]; }
  arbeitsbereich('sim3', {
    fenster: { w: 320, h: 240, x0: -0.5, x1: 9, y0: -0.8, karo: false },
    zeichnen: function(F, w, k){
      var Au = k.aufgabe || {};
      if (Au.form === 'masten'){
        var A = [1.5, 0.6], TA = [1.5, 2.1], B = [6, 0.6], TB = [6, 5.475], H = [6, 2.1];
        F.strecke([0.3, 0.6], [8, 0.6], 'boden');
        F.strecke(A, TA, 'mast'); F.strecke(B, TB, 'mast');
        F.strecke(TA, TB, 'loes-linie');
        if (k.wahl && !w.richtig){
          F.kandidat('waag', TA, H, k.wahl); F.kandidat('boden', A, B, k.wahl);
          F.kandidat('diagA', A, TB, k.wahl); F.kandidat('diagB', TA, B, k.wahl);
        }
        if ((Au.wahl && w.richtig) || Au.hilfe){ F.strecke(TA, H, 'hilfe'); F.rechts(H, [-1, 0], [0, 1], 'hilfe'); }
        if (Au.katheten){ F.text(mitte(TA, H), '6 m', 'hilfe', 0, 14); F.text(mitte(H, TB), '4.5 m', 'hilfe', -7, 4, 'end'); }
        F.text(mitte(A, TA), '2 m', 'mass', -7, 4, 'end'); F.strecke([6.75, 0.6], [6.75, 5.475], 'zs-achse'); F.strecke([6.6, 0.6], [6.9, 0.6], 'zs-achse'); F.strecke([6.6, 5.475], [6.9, 5.475], 'zs-achse');
        F.text([6.75, 3.04], '6.5 m', 'mass', 8, 4, 'start'); F.text(mitte(A, B), '6 m', 'mass', 0, 15);
        F.text(mitte(TA, TB), w.richtig && Au.seil ? 'Seil = 7.5 m' : 'Seil = ?', 'loes', -8, -4, 'end');
        return Au.zeile || '';
      }
      var de = w.de, S = [0.6, 1.8], K = [4.6, 1.8], Z = pol(K, 3, de), wz, ws;
      F.strecke(K, [8.7, 1.8], 'verlaengerung');
      F.strecke(S, K, 'weg'); F.strecke(K, Z, 'weg'); F.strecke(S, Z, 'loes-linie');
      F.punkt(S); F.punkt(K); F.punkt(Z);
      F.text(S, 'Start', 'ecke', 0, 16); F.text(K, 'K', 'ecke', 0, 16); F.text(Z, 'Ziel', 'ecke', 0, -9);
      F.text(mitte(S, K), '4 km', 'mass', 0, 14);
      var mk = pol(K, 2.15, de); F.text([mk[0] + 0.45 * sinG(de), mk[1] - 0.45 * cosG(de)], '3 km', 'mass', 0, 4);
      if (k.wahl){
        if (w.richtig) sektor(F, K, 0, de, 30, 'w-a', '60°');
        else {
          F.kandidatSektor('dreh', K, 0, de, 30, k.wahl); F.kandidatSektor('innen', K, de, 180, 30, k.wahl);
          ws = kleiner(0, richtung(S, Z) * 180 / PI); F.kandidatSektor('start', S, ws[0], ws[1], 44, k.wahl);
          wz = kleiner(richtung(Z, S) * 180 / PI, de + 180); F.kandidatSektor('ziel', Z, wz[0], wz[1], 30, k.wahl);
        }
        return Au.zeile || '';
      }
      if (Au.frage){
        sektor(F, K, 0, de, 30, 'w-a', z(de) + '°'); sektor(F, K, de, 180, 24, 'w-b', w.richtig ? z(180 - de) + '°' : '?', 'winkel gruen');
        return Au.zeile || '';
      }
      sektor(F, K, 0, de, 30, 'w-a', 'δ');
      if (!Au.ohneInnen) sektor(F, K, de, 180, 24, 'w-c', z(180 - de) + '°', 'winkel tinte');
      else sektor(F, K, de, 180, 24, 'w-c');
      return '\\(\\delta = ' + z(de) + '°\\) (Drehwinkel)' + (Au.ohneInnen ? '' : '; Winkel im Dreieck bei \\(K\\): \\(' + z(180 - de) + '°\\)');
    },
    aufgaben: [
      { text: 'Ein Boot fährt \\(4\\,\\text{km}\\) geradeaus, dreht bei \\(K\\) um den Winkel \\(\\delta\\) nach links und fährt \\(3\\,\\text{km}\\) weiter. Zieh an \\(\\delta\\): Wo liegt der Drehwinkel in der Skizze, wo der Winkel im Dreieck?', probe: { de: 100 }, ziel: function(w){ return w.bewegt.de; } },
      { text: 'Das Boot dreht um \\(60°\\). Tipp in der Skizze den Winkel an, der \\(60°\\) misst.', setup: function(s){ s.setze({ de: 60 }); s.sperre('de'); }, zeile: 'Vier Winkel stehen zur Wahl.',
        wahl: { richtig: 'dreh', gut: 'Gedreht wird gegenüber der bisherigen Fahrtrichtung: Der Drehwinkel liegt zwischen der Verlängerung des ersten Wegstücks und dem zweiten.', rueck: {
          innen: 'Das ist der Winkel im Dreieck bei \\(K\\). Er liegt zwischen dem Rückweg zum Start und dem neuen Kurs. Gedreht wird gegenüber der Fahrtrichtung, also gegenüber der Verlängerung.',
          start: 'Dieser Winkel liegt beim Start, zwischen dem ersten Wegstück und der Luftlinie. Gedreht wird bei \\(K\\).',
          ziel: 'Dieser Winkel liegt beim Ziel. Gedreht wird bei \\(K\\).' } } },
      { text: 'Jetzt dreht das Boot um \\(75°\\). Wie gross ist der Winkel im Dreieck bei \\(K\\)?', setup: function(s){ s.setze({ de: 75 }); s.sperre('de'); }, zeile: 'gegeben der Drehwinkel \\(75°\\); gesucht der grüne Winkel im Dreieck',
        frage: [{ name: 'i', label: 'Winkel bei \\(K\\) \\(=\\)', einheit: '°', soll: 105, fehler: [[75, 'Das ist der Drehwinkel. Er liegt ausserhalb des Dreiecks, an der Verlängerung.'], [15, 'Das ergänzt \\(75°\\) zu \\(90°\\). Drehwinkel und Dreieckswinkel liegen zusammen an einer Geraden.'], [285, 'Zusammen an einer Geraden heisst: zusammen \\(180°\\), nicht \\(360°\\).']], tipp: 'Drehwinkel und Dreieckswinkel sind Nebenwinkel.' }] },
      { text: 'Der Winkel im Dreieck bei \\(K\\) soll \\(40°\\) messen. Stell den Drehwinkel passend ein.', ohneInnen: true, probe: { de: 140 }, ziel: function(w){ return w.de === 140; } },
      { text: 'Neue Skizze: Zwei senkrechte Masten, \\(2\\,\\text{m}\\) und \\(6.5\\,\\text{m}\\) hoch, stehen \\(6\\,\\text{m}\\) auseinander. Gesucht ist die Länge des Seils zwischen den Spitzen. Tipp die Hilfslinie an, die ein rechtwinkliges Dreieck mit dem Seil erzeugt.',
        form: 'masten', ohneRegler: true, verdeckt: ['de'], setup: function(s){ s.sperre('de'); }, zeile: 'Vier Linien stehen zur Wahl.',
        wahl: { richtig: 'waag', gut: 'Die Waagrechte durch die niedrigere Spitze steht senkrecht auf dem hohen Mast: Mit dem Seil und dem oberen Maststück entsteht ein rechtwinkliges Dreieck.', rueck: {
          boden: 'Der Boden bildet mit den beiden Masten und dem Seil ein Viereck, kein Dreieck.',
          diagA: 'Diese Linie bildet mit Boden und hohem Mast ein rechtwinkliges Dreieck — aber das Seil ist keine Seite davon.',
          diagB: 'Diese Linie bildet mit dem Boden und dem niedrigen Mast ein rechtwinkliges Dreieck — aber das Seil ist keine Seite davon.' } } },
      { text: 'Wie lang sind die beiden Katheten des Hilfsdreiecks?', form: 'masten', hilfe: true, ohneRegler: true, verdeckt: ['de'], setup: function(s){ s.sperre('de'); }, zeile: 'Masten \\(2\\,\\text{m}\\) und \\(6.5\\,\\text{m}\\), Abstand \\(6\\,\\text{m}\\)',
        frage: [{ name: 'w', label: 'waagrecht \\(=\\)', einheit: 'm', soll: 6, fehler: [[4.5, 'Das ist der Höhenunterschied, die senkrechte Kathete.']], tipp: 'Die Hilfslinie ist so lang wie der Abstand der Masten.' },
                { name: 's', label: 'senkrecht \\(=\\)', einheit: 'm', soll: 4.5, fehler: [[6.5, 'Das ist die ganze Höhe des hohen Masts. Die Kathete reicht nur von der Hilfslinie bis zur Spitze.'], [8.5, 'Addiert? Die Kathete ist der Teil des hohen Masts über der Hilfslinie.'], [2, 'Das ist der Teil des hohen Masts unter der Hilfslinie.']], tipp: 'Wie viel höher ist der hohe Mast?' }] },
      { text: 'Berechne die Länge des Seils.', form: 'masten', hilfe: true, katheten: true, seil: true, ohneRegler: true, verdeckt: ['de'], setup: function(s){ s.sperre('de'); }, zeile: 'Hilfsdreieck mit den Katheten \\(6\\,\\text{m}\\) und \\(4.5\\,\\text{m}\\)',
        frage: [{ name: 'l', label: 'Seil \\(=\\)', einheit: 'm', soll: 7.5, fehler: [[10.5, 'Das ist \\(6 + 4.5\\), der Umweg über die Ecke. Das Seil ist die Hypotenuse.'], [8.85, 'Du hast mit der ganzen Masthöhe \\(6.5\\,\\text{m}\\) gerechnet. Die Kathete ist nur der Höhenunterschied.'], [56.25, 'Das ist das Quadrat der Seillänge. Zieh noch die Wurzel.']], tipp: 'Satz des Pythagoras im Hilfsdreieck: \\(\\sqrt{6^2 + 4.5^2}\\).' }] }
    ]
  });

  /* ---------- Kapitel 4: Plausibilität prüfen ----------
     Unterschied zur Animation «Pythagoras live mit Schranken» der Themenseite 5.1 (zwei Katheten, rechter Winkel fest):
     Hier ist der Winkel beweglich. Ein Weg aus zwei Stücken, a = 4 km fest, b und der Drehwinkel δ einstellbar; die
     Luftlinie d erscheint auf einem Zahlenstrahl zwischen den Schranken «Unterschied» und «Summe». Die Leiste lässt die
     Schranken erreichen (Spezialfälle δ = 0° und δ = 180°), ein Resultat rechnen und unplausible Resultate aussortieren.
     1 Einheit = 1 km; Zahlenstrahl: Wert v liegt bei x = 1 + v. Startwert b = 3, δ = 60°. */
  arbeitsbereich('sim4', {
    fenster: { w: 320, h: 270, x0: -0.5, x1: 12.5, y0: -2.8, karo: false },
    zeichnen: function(F, w, k){
      var Au = k.aufgabe || {}, a = 4, b = w.b, de = w.de, S = [2, 0.6], K = [6, 0.6], Z = pol(K, b, de), d = abst(S, Z), i, y = -1.7;
      F.strecke(K, [K[0] + 2.4, 0.6], 'verlaengerung');
      F.strecke(S, K, 'weg'); F.strecke(K, Z, 'weg');
      if (d > 0.02) F.strecke(S, Z, 'loes-linie');
      if (de === 90 && Au.frage) F.rechts(K, [-1, 0], [0, 1], ''); else sektor(F, K, 0, de, 20, 'w-a', de >= 15 ? 'δ' : null);
      F.punkt(S); F.punkt(K); F.punkt(Z);
      F.text(S, 'Start', 'ecke', -4, 16); F.text(K, 'K', 'ecke', de > 0.5 && de < 40 ? -9 : 0, 16);
      if (d > 0.6){ if (de > 0.5 && de < 179.5) F.text(Z, 'Ziel', 'ecke', 0, -9); else if (de < 90) F.text(Z, 'Ziel', 'ecke', 0, 16); else F.text(Z, 'Ziel', 'ecke', -6, -12, 'end'); }
      F.text(mitte(S, K), 'a = 4', 'mass', 0, de > 179.5 ? 27 : 14);
      var mk = pol(K, b >= 2.5 ? 0.7 * b : b / 2, de), au = de > 0.5 && de < 179.5;
      F.text(au ? [mk[0] + 0.62 * sinG(de), mk[1] - 0.62 * cosG(de)] : mitte(K, Z), 'b = ' + z(b), 'mass', 0, au ? 4 : -9);
      // Zahlenstrahl
      F.strecke([1, y], [12.2, y], 'zs-achse');
      for (i = 0; i <= 11; i++){ F.strecke([1 + i, y - 0.14], [1 + i, y + 0.14], 'zs-achse'); if (i % 2 === 0) F.text([1 + i, y], String(i), 'mass', 0, 17); }
      F.text([12.2, y], 'km', 'mass', 0, 17);
      var band = !Au.ohneBand || w.richtig;
      if (band && Math.abs(a - b) < a + b) F.strecke([1 + Math.abs(a - b), y], [1 + a + b, y], 'zs-band');
      if (k.wahl){
        Au.kand.forEach(function(q){ var g = F.kandidat(q[0], [1 + q[1], y - 0.42], [1 + q[1], y + 0.42], k.wahl); g.querySelector('.k-sicht').classList.add('tick');
          // Tippfläche (gemessen bei 390 px): Strich und Zahl darüber, 36 px breit — der Tipp auf die Zahl zählt
          var tr = g.querySelector('.k-treffer'); tr.classList.add('tick'); tr.setAttribute('y2', +tr.getAttribute('y2') - 22);
          g.appendChild(F.text([1 + q[1], y], z(q[1]), 'mass gross', 0, -16)); });
        if (w.richtig) F.kreis([1 + d, y], 5 / F.s, 'zs-marke');
        return Au.zeile || '';
      }
      if (!Au.frage || w.richtig){ F.kreis([1 + d, y], 5 / F.s, 'zs-marke'); F.text([1 + d, y], 'd', 'loes', 0, -10); }
      if (Au.frage) return Au.zeile || '';
      return 'Luftlinie \\(d ' + zz(d) + '\\,\\text{km}\\) — Unterschied der Wegstücke \\(' + z(Math.abs(a - b)) + '\\,\\text{km}\\), Summe \\(' + z(a + b) + '\\,\\text{km}\\)';
    },
    aufgaben: [
      { text: 'Ein Weg aus zwei Stücken: \\(a = 4\\,\\text{km}\\), dann Drehung um \\(\\delta\\), dann \\(b\\). Zieh an \\(\\delta\\) und beobachte die Luftlinie \\(d\\) auf dem Zahlenstrahl. Verlässt sie je das orange Band?', probe: { de: 120 }, ziel: function(w){ return w.bewegt.de; } },
      { text: 'Mach die Luftlinie so lang wie möglich, ohne \\(b\\) zu ändern.', probe: { de: 0 }, ziel: function(w){ return w.de === 0 && w.b === 3; } },
      { text: 'Mach die Luftlinie so kurz wie möglich, ohne \\(b\\) zu ändern.', probe: { de: 180 }, ziel: function(w){ return w.de === 180 && w.b === 3; } },
      { text: 'Wähl \\(b\\) und \\(\\delta\\) so, dass der Weg wieder am Start endet.', probe: { de: 180, b: 4 }, ziel: function(w){ return w.de === 180 && w.b === 4; } },
      { text: 'Drehung um \\(90°\\), \\(b = 1.5\\,\\text{km}\\). Berechne die Luftlinie (zwei Dezimalen) und prüf dein Resultat am orangen Band.', setup: function(s){ s.setze({ de: 90, b: 1.5 }); s.sperre('de', 'b'); },
        zeile: 'gegeben \\(a = 4\\,\\text{km}\\), \\(b = 1.5\\,\\text{km}\\), rechter Winkel bei \\(K\\); gesucht \\(d\\)',
        frage: [{ name: 'd', label: '\\(d \\approx\\)', einheit: 'km', soll: 4.27, fehler: [[5.5, 'Das ist \\(a + b\\), die obere Schranke. So lang ist die Luftlinie nur, wenn der Weg geradeaus weitergeht.'], [18.25, 'Weit über der oberen Schranke \\(5.5\\,\\text{km}\\): Das ist \\(d^2\\). Zieh noch die Wurzel.'], [3.71, 'Kürzer als \\(a\\)? Die Luftlinie liegt dem rechten Winkel gegenüber, sie ist die längste Seite. Die Quadrate werden addiert.'], [2.5, 'Das ist \\(a - b\\), die untere Schranke. So kurz ist die Luftlinie nur nach einer Kehrtwende.']], tipp: 'Rechter Winkel bei \\(K\\): \\(d = \\sqrt{a^2 + b^2}\\).' }] },
      { text: '\\(b = 6\\,\\text{km}\\), Drehung um \\(120°\\). Für die Luftlinie stehen drei Resultate zur Wahl (in km). Tipp auf dem Zahlenstrahl das einzige an, das plausibel ist.', ohneBand: true,
        kand: [['t1', 1.8], ['t2', 5.3], ['t3', 10.4]], setup: function(s){ s.setze({ de: 120, b: 6 }); s.sperre('de', 'b'); }, zeile: 'gegeben \\(a = 4\\,\\text{km}\\), \\(b = 6\\,\\text{km}\\); zur Wahl: \\(1.8\\), \\(5.3\\), \\(10.4\\)',
        wahl: { richtig: 't2', gut: 'Nur \\(5.3\\,\\text{km}\\) liegt zwischen dem Unterschied \\(2\\,\\text{km}\\) und der Summe \\(10\\,\\text{km}\\) der Wegstücke.', rueck: {
          t1: 'Selbst nach einer Kehrtwende wäre das Ziel noch \\(6 - 4 = 2\\,\\text{km}\\) vom Start entfernt. Näher geht es nicht.',
          t3: 'Der ganze Weg ist \\(4 + 6 = 10\\,\\text{km}\\) lang. Die Luftlinie ist nie länger als der Weg.' } } },
      { text: '\\(b = 5.5\\,\\text{km}\\), der Drehwinkel ist unbekannt. Zwischen welchen Schranken liegt die Luftlinie sicher?', ohneBand: true, verdeckt: ['de'], setup: function(s){ s.setze({ b: 5.5, de: 75 }); s.sperre('de', 'b'); },
        zeile: 'gegeben \\(a = 4\\,\\text{km}\\), \\(b = 5.5\\,\\text{km}\\); gesucht die Schranken für \\(d\\)',
        frage: [{ name: 'u', label: 'mindestens', einheit: 'km', soll: 1.5, fehler: [[0, 'Null wäre nur möglich, wenn beide Wegstücke gleich lang sind.'], [4, 'Das ist \\(a\\). Nach einer Kehrtwende kommt das Boot dem Start näher als das.'], [9.5, 'Das ist die obere Schranke.']], tipp: 'Kehrtwende: Wie weit ist das Ziel dann noch vom Start entfernt?' },
                { name: 'o', label: 'höchstens', einheit: 'km', soll: 9.5, fehler: [[5.5, 'Das ist \\(b\\). Geradeaus weiter kommt mehr zusammen.'], [1.5, 'Das ist die untere Schranke.']], tipp: 'Geradeaus weiter: Wie lang ist der ganze Weg?' }] }
    ]
  });

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function r2(v){ return Math.round(v * 100) / 100; }
    function r1(v){ return Math.round(v * 10) / 10; }
    function mischen(l){ l = l.slice(); for (var i = l.length - 1; i > 0; i--){ var j = Math.floor(Math.random() * (i + 1)), t = l[i]; l[i] = l[j]; l[j] = t; } return l; }
    /* Feste Aufgaben, die eine Zufallsübung nicht treffen darf (HOWTO §15): Clips · Arbeitsbereiche · Kapitelaufgaben ·
       Gesamttest · Beispiele und Aufgaben der Themenseite. Je Typ und Variante ein eigener Schlüssel; die Liste führt
       scripts/lp/geometrie-grundlagen/README.md («Feste Aufgaben»). */
    var SPERRE = [];
    // paar-figur: pf|Frage|α|Schnittpunkt|Stelle — die Antipp-Aufgaben von Clip, Arbeitsbereich 1 und Kontrollclip (α unten, Stelle 0)
    SPERRE.push('pf|scheitel|55|0|0', 'pf|neben|55|0|0', 'pf|stufen|55|0|0', 'pf|wechsel|55|0|0', 'pf|scheitel|65|0|0', 'pf|stufen|115|0|0',
      'pf|wechsel|70|0|0', 'pf|scheitel|75|0|0', 'pf|wechsel|60|0|0');
    // winkelpaar: art|x — die Winkel aller festen Aufgaben, für jede Variante gesperrt
    [55, 125, 64, 116, 37, 53, 60, 40, 140, 65, 115, 70, 38, 142, 112, 68, 34, 56, 146, 104, 74, 76, 122, 58, 32, 27, 73, 47, 45].forEach(function(x){
      ['neb', 'sch', 'stu', 'wec', 'stn', 'kom', 'sup'].forEach(function(a){ SPERRE.push('wp|' + a + '|' + x); }); });
    // in-radiant: ir|Grad
    [72, 75, 30, 45, 60, 90, 270, 135, 330, 240, 105, 50, 20, 150, 252, 84, 120, 315, 225, 54, 108, 165, 117, 63, 36, 144, 80, 18, 10, 100, 40, 15, 35, 22.5, 157.5, 95, 100, 210].forEach(function(g){ SPERRE.push('ir|' + g); });
    // in-grad: ig|Zähler|Nenner (Vielfache von π), igd|Dezimalwert
    ['2|5', '2|3', '1|10', '3|4', '11|6', '4|3', '7|12', '3|10', '5|4', '11|12', '5|6', '7|5', '1|9', '1|5', '4|5', '7|4', '1|3', '1|4', '1|6', '1|2', '3|2', '7|6', '3|8', '4|9', '1|18', '5|9', '13|20', '7|20', '7|15', '3|5', '7|8', '1|8', '5|12', '19|36'].forEach(function(q){ SPERRE.push('ig|' + q); });
    [1, 1.5, 2.5, 1.2, 2, 4, 2.2, 0.5, 0.51, 1.05].forEach(function(x){ SPERRE.push('igd|' + x); });
    // winkel-mischen: wm|Art|Grad|Zähler|Nenner
    SPERRE.push('wm|sum|45|1|3', 'wm|sum|50|1|4', 'wm|neb|0|1|5', 'wm|neb|0|1|8', 'wm|neb|0|13|20', 'wm|neb|0|4|9', 'wm|kom|0|4|9', 'wm|neb|0|2|3', 'wm|neb|0|1|3');
    // skizze-seite: ss|Kontext|erste Zahl|zweite Zahl
    SPERRE.push('ss|leiter|5|3', 'ss|leiter|6.5|2.5', 'ss|leiter|6|2', 'ss|leiter|4.5|1.2', 'ss|seil|12|3.5', 'ss|leiter|3|3.4');
    // skizze-groesse: sg|dreh|δ, sg|mast|h1|h2|d, sg|dach|b|h
    SPERRE.push('sg|dreh|60', 'sg|dreh|75', 'sg|dreh|140', 'sg|dreh|40', 'sg|dreh|50', 'sg|dreh|120', 'sg|dreh|30', 'sg|dreh|110', 'sg|dreh|35', 'sg|mast|2|6.5|6', 'sg|mast|3|11|15', 'sg|mast|2|5|7', 'sg|dach|9|2.4', 'sg|dach|16|6', 'sg|dach|24|5');
    // plausibel: pl|hyp|kleiner|grösser, pl|kat|c|p, pl|weg|kleiner|grösser, pl|rad|Art|Wert, pl|fl|kleiner|grösser
    SPERRE.push('pl|hyp|20|21', 'pl|hyp|20|48', 'pl|hyp|21|48', 'pl|hyp|35|62', 'pl|hyp|5|12', 'pl|hyp|6|8', 'pl|hyp|3|4', 'pl|kat|5|3', 'pl|kat|13|5',
      'pl|weg|2|5', 'pl|weg|3|8', 'pl|weg|4|6', 'pl|weg|4|7', 'pl|weg|4|9', 'pl|weg|3|4', 'pl|fl|19|31', 'pl|fl|21|48', 'pl|kat|3|3.4', 'pl|rad|stumpf|2.2', 'pl|rad|spitz|0.5', 'pl|rad|spitz|0.51', 'pl|rad|spitz|1.05');
    // schranken: sc|weg|kleiner|grösser, sc|hyp|kleiner|grösser
    SPERRE.push('sc|weg|2|5', 'sc|weg|3|8', 'sc|weg|4|6', 'sc|weg|4|7', 'sc|weg|4|9', 'sc|weg|4|5.5', 'sc|weg|3|4', 'sc|weg|1.5|4', 'sc|weg|1.6|3',
      'sc|hyp|20|21', 'sc|hyp|20|48', 'sc|hyp|21|48', 'sc|hyp|35|62', 'sc|hyp|3|4', 'sc|hyp|6|8', 'sc|hyp|5|12', 'sc|hyp|1.6|3', 'sc|hyp|1.5|4');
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
    function falschOhneSoll(A){ return A.falsch.filter(function(x){ return Math.abs(r2(x[0]) - A.soll) > 0.07; }); }
    function einh(box, A){ var e = box.querySelector('.ue-eingabe'); e.innerHTML = e.innerHTML.replace('{einh}', A.einh); }

    var TYPEN = {
      /* ── Kapitel 1 ── */
      /* Winkelpaare an der Figur: zwei Parallelen mit Schneidender in wechselnder Lage, α an einer von acht Stellen,
         drei nummerierte Winkel. Stellen 0 … 3 gegen den Uhrzeigersinn am Punkt P, ebenso am Punkt Q. */
      'paar-figur': { felder: ['n'], muster: 'Winkel {n:1|2|3}',
        eingabe: function(A){ return { n: String(A.richtig) }; },
        schl: function(A){ return 'pf|' + A.frage + '|' + A.al + '|' + A.pt + '|' + A.pos; },
        neu: function(){
          var al = zufall([40, 45, 50, 55, 60, 65, 70, 75, 105, 110, 115, 120, 125, 130, 135, 140]);
          var frage = zufall(['scheitel', 'stufen', 'wechsel', 'neben']), pt = zufall([0, 1]), pos = zufallG(0, 3);
          // Wechselwinkel nur für Winkel zwischen den Parallelen: bei P die Stellen 0 und 1, bei Q die Stellen 2 und 3
          if (frage === 'wechsel') pos = pt === 0 ? zufall([0, 1]) : zufall([2, 3]);
          var innen = pt === 0 ? pos < 2 : pos > 1;
          var K = { scheitel: [pt, (pos + 2) % 4], neben: [pt, (pos + zufall([1, 3])) % 4], stufen: [1 - pt, pos], wechsel: [1 - pt, (pos + 2) % 4], oneben: [1 - pt, (pos + 1) % 4] };
          // Liegt α ausserhalb der Parallelen, gibt es keinen Wechselwinkel (Festhalten: «zwischen den beiden Geraden»): dann auch nicht als falsches Angebot
          var andere = mischen(['scheitel', 'stufen', 'wechsel', 'neben', 'oneben'].filter(function(x){ return x !== frage && (innen || x !== 'wechsel'); })).slice(0, 2);
          var kand = mischen([frage].concat(andere)).map(function(art){ return { art: art, pt: K[art][0], pos: K[art][1] }; });
          var NAME = { scheitel: 'Scheitelwinkel', stufen: 'Stufenwinkel', wechsel: 'Wechselwinkel', neben: 'Nebenwinkel' };
          return { al: al, pt: pt, pos: pos, innen: innen, frage: frage, kand: kand, richtig: 1 + kand.findIndex(function(q){ return q.art === frage; }),
            dreh: zufall([0, 20, 70, 110, 160, 200, 290, 340]),
            text: 'Die beiden blauen Geraden sind parallel. Welcher der nummerierten Winkel ist ' + (frage === 'neben' ? 'ein' : 'der') + ' <b>' + NAME[frage] + '</b> von \\(\\alpha\\)?' }; },
        zeichne: function(svg, A){
          var F = Flaeche(svg, { w: 280, h: 230, x0: -5, x1: 5, y0: -4.107, drehpunkt: [0, 0], karo: false });
          var v = 1.3 / Math.tan(grad(A.al)), P = [-v, -1.3], Q = [v, 1.3], al = A.al;
          function sek(pt, pos){ var m = pt === 0 ? P : Q, g = [[0, al], [al, 180], [180, 180 + al], [180 + al, 360]][pos]; return [m, g[0], g[1]]; }
          F.drehen(grad(A.dreh));
          F.strecke([-4.2, -1.3], [4.2, -1.3], 'figur-linie'); F.strecke([-4.2, 1.3], [4.2, 1.3], 'figur-linie');
          F.strecke(pol(P, -1.6, al), pol(Q, 1.6, al), 'hilfe2');
          var q = sek(A.pt, A.pos); sektor(F, q[0], q[1], q[2], 22, 'w-a', 'α', 'winkel', 34);
          A.kand.forEach(function(c, i){ var s = sek(c.pt, c.pos); sektor(F, s[0], s[1], s[2], 22, 'w-neutral', String(i + 1), 'nummer', 34); });
          F.drehen(0); },
        fehler: function(A){ return A.kand.map(function(c, i){ return c.art !== A.frage ? [{ n: String(i + 1) }, null] : null; }).filter(Boolean); },
        pruefen: function(A, e){
          var c = A.kand[+e.n - 1];
          if (c.art === A.frage) return null;
          var was = { scheitel: 'Dieser Winkel liegt \\(\\alpha\\) am selben Scheitel gegenüber: der Scheitelwinkel.',
            neben: 'Dieser Winkel liegt am selben Scheitel direkt neben \\(\\alpha\\): ein Nebenwinkel.',
            stufen: 'Dieser Winkel liegt am anderen Schnittpunkt an der gleichen Stelle wie \\(\\alpha\\): der Stufenwinkel.',
            wechsel: 'Dieser Winkel liegt am anderen Schnittpunkt, auf der anderen Seite der Schneidenden, und beide liegen zwischen den Parallelen: der Wechselwinkel.',
            oneben: 'Dieser Winkel liegt am anderen Schnittpunkt, aber weder an der gleichen Stelle wie \\(\\alpha\\) noch ihr gegenüber.' }[c.art];
          var ziel = { scheitel: 'Gesucht ist ein Winkel mit demselben Scheitel wie \\(\\alpha\\).', neben: 'Gesucht ist ein Winkel, der \\(\\alpha\\) zu \\(180°\\) ergänzt und denselben Scheitel hat.',
            stufen: 'Gesucht: anderer Schnittpunkt, gleiche Stelle wie \\(\\alpha\\).', wechsel: 'Gesucht: anderer Schnittpunkt, andere Seite der Schneidenden, zwischen den Parallelen.' }[A.frage];
          return was + ' ' + ziel; },
        loesung: function(A){ return '\\text{Winkel ' + A.richtig + '}'; } },

      /* Winkelpaare rechnen: Neben-, Scheitel-, Stufen-, Wechselwinkel, Komplement und Supplement. */
      'winkelpaar': { felder: ['w'], muster: '{w} °',
        schl: function(A){ return A.schl; },
        eingabe: function(A){ return { w: String(A.soll) }; },
        neu: function(){
          var art = zufall(['neb', 'neb', 'sch', 'stu', 'wec', 'stn', 'stn', 'kom', 'kom', 'sup', 'vier']), x;
          if (art === 'vier'){ var kf = zufall([3, 4, 5, 8])   /* nicht 2: «doppelt so gross» stellt der Arbeitsbereich (Aufgabe 2) */, kl = 180 / (kf + 1), wort = { 3: 'dreimal', 4: 'viermal', 5: 'fünfmal', 8: 'achtmal' }[kf];
            return { art: art, schl: 'wp|vier|' + kf, soll: kl, text: 'Zwei Geraden schneiden sich. Ein Winkel ist ' + wort + ' so gross wie sein Nebenwinkel. Wie gross ist der kleinere der beiden?',
              falsch: [[180 / kf, 'Durch \\(' + kf + '\\) geteilt? Beide Winkel zusammen sind \\(' + (kf + 1) + '\\) gleiche Teile.', 'Teile'], [180 - kl, 'Das ist der grössere der beiden. Gefragt ist der kleinere.', 'grössere'], [90 / (kf + 1), 'Nebenwinkel ergänzen sich zu \\(180°\\), nicht zu \\(90°\\).', '180']],
              tipp: 'Kleiner Winkel \\(x\\), grosser \\(' + kf + 'x\\): zusammen \\(180°\\).', loes: (kf + 1) + 'x = 180°,\\ x = ' + kl + '°' }; }
          if (art === 'kom'){ do { x = zufallG(8, 82); } while (x === 45);
            return { art: art, schl: 'wp|kom|' + x, soll: 90 - x, text: 'Ein Winkel misst \\(' + x + '°\\). Wie gross ist sein Komplementwinkel?',
              falsch: [[180 - x, 'Das ist der Supplementwinkel: die Ergänzung zu \\(180°\\). Der Komplementwinkel ergänzt zu \\(90°\\).', 'Supplement'], [x, 'Der Komplementwinkel ist die Ergänzung zu \\(90°\\), nicht der Winkel selbst.', 'Ergänzung']],
              tipp: 'Komplementwinkel ergänzen sich zu \\(90°\\).', loes: '90° - ' + x + '° = ' + (90 - x) + '°' }; }
          do { x = zufallG(12, 168); } while (x === 90 || x === 45 || x === 135);
          if (art === 'sup') return { art: art, schl: 'wp|sup|' + x, soll: 180 - x, text: 'Ein Winkel misst \\(' + x + '°\\). Wie gross ist sein Supplementwinkel?',
              falsch: [[Math.abs(90 - x), 'Der Supplementwinkel ergänzt zu \\(180°\\). Zu \\(90°\\) ergänzt der Komplementwinkel.', 'Komplement'], [360 - x, 'Supplementwinkel ergänzen sich zu \\(180°\\), nicht zu \\(360°\\).', '360'], [x, 'Gleich gross wäre er nur bei \\(90°\\). Der Supplementwinkel ist die Ergänzung zu \\(180°\\).', 'Ergänzung']],
              tipp: 'Supplementwinkel ergänzen sich zu \\(180°\\).', loes: '180° - ' + x + '° = ' + (180 - x) + '°' };
          if (art === 'neb') return { art: art, schl: 'wp|neb|' + x, soll: 180 - x, text: 'Ein Winkel misst \\(' + x + '°\\). Wie gross ist sein Nebenwinkel?',
              falsch: [[x, 'Gleich gross sind Scheitelwinkel. Nebenwinkel liegen zusammen an einer Geraden.', 'Scheitelwinkel'], [360 - x, 'Nebenwinkel ergänzen sich zu \\(180°\\), nicht zu \\(360°\\).', '360'], [Math.abs(90 - x), 'Nebenwinkel ergänzen sich zu \\(180°\\), nicht zu \\(90°\\).', '90']],
              tipp: 'Nebenwinkel ergänzen sich zu \\(180°\\).', loes: '180° - ' + x + '° = ' + (180 - x) + '°' };
          if (art === 'sch') return { art: art, schl: 'wp|sch|' + x, soll: x, text: 'Zwei Geraden schneiden sich. Einer der vier Winkel misst \\(' + x + '°\\). Wie gross ist der Winkel, der ihm gegenüberliegt?',
              falsch: [[180 - x, 'Das ist ein Nebenwinkel. Gegenüber liegt der Scheitelwinkel.', 'Nebenwinkel'], [360 - x, 'Die vier Winkel zusammen ergeben \\(360°\\). Gefragt ist nur der gegenüberliegende.', 'vier']],
              tipp: 'Gegenüber liegt der Scheitelwinkel.', loes: '\\text{Scheitelwinkel: } ' + x + '°' };
          if (art === 'stn') return { art: art, schl: 'wp|stn|' + x, soll: 180 - x, text: 'Zwei Parallelen werden von einer Geraden geschnitten. Ein Winkel misst \\(' + x + '°\\). Wie gross ist der Nebenwinkel seines Stufenwinkels?',
              falsch: [[x, 'Das ist der Stufenwinkel selbst. Gefragt ist dessen Nebenwinkel.', 'Stufenwinkel selbst'], [360 - x, 'Nebenwinkel ergänzen sich zu \\(180°\\), nicht zu \\(360°\\).', '360']],
              tipp: 'Zuerst der Stufenwinkel (gleich gross), dann dessen Nebenwinkel.', loes: '180° - ' + x + '° = ' + (180 - x) + '°' };
          var nm = art === 'stu' ? 'Stufenwinkel' : 'Wechselwinkel';
          return { art: art, schl: 'wp|' + art + '|' + x, soll: x, text: 'Zwei Parallelen werden von einer Geraden geschnitten. Ein Winkel misst \\(' + x + '°\\). Wie gross ist sein ' + nm + '?',
            falsch: [[180 - x, 'Das wäre ein Nebenwinkel. Was gilt für ' + nm + ' an Parallelen?', 'Nebenwinkel'], [Math.abs(90 - x), 'Das ergänzt zu \\(90°\\). Was gilt für ' + nm + ' an Parallelen?', 'ergänzt']],
            tipp: 'An Parallelen sind ' + nm + ' gleich gross.', loes: '\\text{' + nm + ': } ' + x + '°' }; },
        fehler: function(A){ return fehlerListe(A, 'w', A.falsch); },
        pruefen: function(A, e){ return feld(A, 'w', e, A.soll, A.tipp, falschOhneSoll(A)); },
        loesung: function(A){ return A.loes; } },

      /* ── Kapitel 2 ── */
      /* Grad → Radiant, exakt als gekürztes Vielfaches von π (Zähler und Nenner). */
      'in-radiant': { felder: ['z', 'n'], muster: '{z} π / {n}',
        schl: function(A){ return 'ir|' + A.g; },
        eingabe: function(A){ return { z: String(A.zl), n: String(A.nn) }; },
        neu: function(){
          var liste = [], g;
          for (g = 10; g <= 350; g++) if ((g % 10 === 0 || g % 12 === 0 || g % 15 === 0 || g % 18 === 0) && g !== 180) liste.push(g);
          g = zufall(liste); var q = kuerze(g, 180), h = kuerze(g, 360);
          return { g: g, zl: q[0], nn: q[1], halb: h, text: 'Schreib \\(' + g + '°\\) in Radiant, als gekürztes Vielfaches von \\(\\pi\\). (Zähler \\(1\\) hinschreiben.)' }; },
        fehler: function(A){
          var f = [[{ z: String(A.g), n: '180' }, 'gekürzt'], [{ z: String(A.halb[0]), n: String(A.halb[1]) }, 'Hälfte']];
          if (A.zl !== A.nn) f.push([{ z: String(A.nn), n: String(A.zl) }, 'Verkehrt']);
          f.push([{ z: String(A.zl + 1), n: String(A.nn) }, null]);
          return f; },
        pruefen: function(A, e){
          if (!(e.n > 0) || e.z !== Math.round(e.z) || e.n !== Math.round(e.n)) return 'Zähler und Nenner sind ganze Zahlen, der Nenner ist nicht null.';
          if (e.z * A.nn === A.zl * e.n) return e.n === A.nn ? null : 'Der Wert stimmt, aber der Bruch ist noch nicht gekürzt.';
          if (e.z * A.halb[1] === A.halb[0] * e.n) return 'Das ist die Hälfte: Du hast durch \\(360°\\) geteilt. \\(\\pi\\) entspricht \\(180°\\), der volle Winkel ist \\(2\\pi\\).';
          if (e.z * A.zl === A.nn * e.n) return 'Verkehrt herum: Der Winkel in Grad steht im Zähler, \\(180°\\) im Nenner.';
          return 'Noch nicht. Teile die Gradzahl durch \\(180°\\) und kürze: Das gibt den Faktor vor \\(\\pi\\).'; },
        loesung: function(A){ return A.g + '° = \\tfrac{' + A.g + '}{180}\\,\\pi = ' + piB(A.zl, A.nn); } },

      /* Radiant → Grad: Vielfache von π (exakt) und Dezimalwerte (zwei Dezimalen). */
      'in-grad': { felder: ['w'], muster: '{w} °',
        schl: function(A){ return A.schl; },
        eingabe: function(A){ return { w: String(A.soll) }; },
        neu: function(){
          if (Math.random() < 0.3){ var x = zufall([0.4, 0.5, 0.8, 1, 1.2, 1.5, 1.8, 2, 2.4, 3, 3.5, 4, 4.5, 5, 6]), sd = r2(x * 180 / PI);
            return { schl: 'igd|' + x, soll: sd, text: 'Wie viel Grad sind \\(' + x + '\\,\\text{rad}\\)? Runde auf zwei Dezimalen.',
              falsch: [[x * PI / 180, 'Verkehrt herum: Von Radiant zu Grad wird mit \\(\\tfrac{180°}{\\pi}\\) multipliziert.', 'Verkehrt'], [x * 180, 'Das ist \\(' + x + ' \\cdot 180\\). Hier steht kein \\(\\pi\\) im Winkel: Teile noch durch \\(\\pi\\).', 'Teile'], [x * 360 / PI, 'Das ist das Doppelte: \\(\\pi\\,\\text{rad}\\) entsprechen \\(180°\\), nicht \\(360°\\).', 'Doppelte']],
              tipp: '\\(' + x + ' \\cdot \\tfrac{180°}{\\pi}\\).', loes: x + ' \\cdot \\tfrac{180°}{\\pi} \\approx ' + sd.toFixed(2) + '°' }; }
          var nn, zl;
          do { nn = zufall([2, 3, 4, 5, 6, 9, 10, 12, 15, 18, 20]); zl = zufallG(1, 2 * nn - 1); } while (ggT(zl, nn) !== 1 || zl === nn);
          var s = 180 * zl / nn;
          return { schl: 'ig|' + zl + '|' + nn, soll: s, text: 'Wie viel Grad sind \\(' + piB(zl, nn) + '\\)?',
            falsch: [[2 * s, 'Das ist das Doppelte: \\(\\pi\\) entspricht \\(180°\\), nicht \\(360°\\).', 'Doppelte'], [zl * PI / nn, 'Das ist derselbe Winkel als Dezimalzahl in Radiant. Für Grad: ersetze \\(\\pi\\) durch \\(180°\\).', 'Dezimalzahl'], [180 * nn / zl, 'Verkehrt herum: \\(180°\\) mal Zähler, geteilt durch Nenner.', 'Verkehrt']],
            tipp: 'Ersetze \\(\\pi\\) durch \\(180°\\).', loes: '\\tfrac{' + zl + ' \\cdot 180°}{' + nn + '} = ' + s + '°' }; },
        fehler: function(A){ return fehlerListe(A, 'w', A.falsch); },
        pruefen: function(A, e){ return feld(A, 'w', e, A.soll, A.tipp, falschOhneSoll(A)); },
        loesung: function(A){ return A.loes; } },

      /* Grad und Radiant gemischt: erst in ein gemeinsames Mass bringen, dann rechnen. Antwort in Grad. */
      'winkel-mischen': { felder: ['w'], muster: '{w} °',
        schl: function(A){ return A.schl; },
        eingabe: function(A){ return { w: String(A.soll) }; },
        neu: function(){
          var art = zufall(['sum', 'sum', 'neb', 'kom', 'dreh']), nn, zl, gr, a;
          for (;;){
            nn = zufall([3, 4, 5, 6, 9, 10, 12]); zl = zufallG(1, nn - 1); if (ggT(zl, nn) !== 1) continue;
            gr = 180 * zl / nn;
            if (art === 'kom' && gr >= 90) continue;
            a = art === 'sum' ? zufallG(2, 30) * 5 : art === 'dreh' ? gr + zufallG(2, 24) * 5 : 0;
            if (art === 'sum' && a + gr > 350) continue;
            break;
          }
          var rd = zl * PI / nn, w = '\\(' + piB(zl, nn) + '\\)', MISCH = 'Grad und Radiant gemischt: Bring zuerst beide Winkel ins gleiche Mass.';
          if (art === 'sum') return { schl: 'wm|sum|' + a + '|' + zl + '|' + nn, soll: a + gr, text: 'Zwei Winkel, \\(' + a + '°\\) und ' + w + ', werden aneinandergelegt. Wie gross ist der ganze Winkel in Grad?',
            falsch: [[a + rd, MISCH, 'gemischt'], [a + 2 * gr, '\\(\\pi\\) entspricht \\(180°\\), nicht \\(360°\\).', 'entspricht'], [gr, 'Das ist nur der zweite Winkel in Grad. Zähl den ersten dazu.', 'zweite']],
            tipp: 'Zuerst ' + w + ' in Grad umrechnen, dann addieren.', loes: piB(zl, nn) + ' = ' + gr + '°;\\ ' + a + '° + ' + gr + '° = ' + (a + gr) + '°' };
          if (art === 'dreh') return { schl: 'wm|dreh|' + a + '|' + zl + '|' + nn, soll: a - gr, text: 'Ein Zeiger dreht zuerst um \\(' + a + '°\\) vorwärts, dann um ' + w + ' zurück. Um wie viel Grad steht er jetzt vor seiner Ausgangslage?',
            falsch: [[a - rd, MISCH, 'gemischt'], [a + gr, 'Zurück heisst: abziehen.', 'abziehen'], [gr, 'Das ist nur die Rückdrehung in Grad. Zieh sie von \\(' + a + '°\\) ab.', 'Rückdrehung']],
            tipp: 'Zuerst ' + w + ' in Grad umrechnen, dann abziehen.', loes: piB(zl, nn) + ' = ' + gr + '°;\\ ' + a + '° - ' + gr + '° = ' + (a - gr) + '°' };
          if (art === 'neb') return { schl: 'wm|neb|0|' + zl + '|' + nn, soll: 180 - gr, text: 'Ein Winkel misst ' + w + '. Wie gross ist sein Nebenwinkel in Grad?',
            falsch: [[gr, 'Das ist der Winkel selbst in Grad. Gefragt ist sein Nebenwinkel.', 'selbst'], [180 - rd, MISCH, 'gemischt'], [Math.abs(90 - gr), 'Nebenwinkel ergänzen sich zu \\(180°\\), also zu \\(\\pi\\).', 'ergänzen']],
            tipp: 'Nebenwinkel ergänzen sich zu \\(180° = \\pi\\).', loes: '180° - ' + gr + '° = ' + (180 - gr) + '°' };
          return { schl: 'wm|kom|0|' + zl + '|' + nn, soll: 90 - gr, text: 'Ein Winkel misst ' + w + '. Wie gross ist sein Komplementwinkel in Grad?',
            falsch: [[gr, 'Das ist der Winkel selbst in Grad. Gefragt ist sein Komplementwinkel.', 'selbst'], [90 - rd, MISCH, 'gemischt'], [180 - gr, 'Das ist der Supplementwinkel. Der Komplementwinkel ergänzt zu \\(90° = \\tfrac{\\pi}{2}\\).', 'Supplement']],
            tipp: 'Komplementwinkel ergänzen sich zu \\(90° = \\tfrac{\\pi}{2}\\).', loes: '90° - ' + gr + '° = ' + (90 - gr) + '°' }; },
        fehler: function(A){ return fehlerListe(A, 'w', A.falsch); },
        pruefen: function(A, e){ return feld(A, 'w', e, A.soll, A.tipp, falschOhneSoll(A)); },
        loesung: function(A){ return A.loes; } },

      /* ── Kapitel 3 ── */
      /* Beschriften: Zu einem Text gehört eine Skizze (rechtwinkliges Dreieck, bewusst nicht massstäblich); an welche der
         drei nummerierten Seiten gehört eine Angabe oder das Gesuchte? */
      'skizze-seite': { felder: ['n'], muster: 'Seite {n:1|2|3}',
        schl: function(A){ return A.schl; },
        eingabe: function(A){ return { n: String(A.richtig) }; },
        neu: function(){
          var K = zufall(['leiter', 'rampe', 'drachen', 'schatten', 'seil']), L, d, h, C;
          if (K === 'leiter'){ L = zufall([3, 3.5, 4, 5, 6, 6.5, 7.5]); d = zufall([0.8, 1, 1.2, 1.5, 2, 2.5].filter(function(x){ return x < L / 2; }));
            C = { text: 'Eine \\(' + L + '\\,\\text{m}\\) lange Leiter lehnt an einer senkrechten Wand. Ihr Fuss steht \\(' + d + '\\,\\text{m}\\) von der Wand entfernt. Gesucht ist die Höhe, in der sie anlehnt.',
              nm: { senk: 'die Wand', waag: 'der Boden', schraeg: 'die Leiter' }, geg: [['schraeg', L + '\\,\\text{m}'], ['waag', d + '\\,\\text{m}']], ges: ['senk', 'die gesuchte Höhe'], z1: L, z2: d }; }
          else if (K === 'rampe'){ L = zufall([4, 5, 6, 8, 9, 12]); h = zufall([0.5, 0.6, 0.8, 1, 1.2, 1.5]);
            C = { text: 'Eine Rampe ist \\(' + L + '\\,\\text{m}\\) lang und überwindet \\(' + h + '\\,\\text{m}\\) Höhe. Gesucht ist, wie weit sie waagrecht reicht.',
              nm: { senk: 'der Höhenunterschied', waag: 'die waagrechte Strecke am Boden', schraeg: 'die Rampe' }, geg: [['schraeg', L + '\\,\\text{m}'], ['senk', h + '\\,\\text{m}']], ges: ['waag', 'die gesuchte Strecke'], z1: L, z2: h }; }
          else if (K === 'drachen'){ L = zufall([40, 50, 60, 75, 80]); h = zufall([25, 30, 35, 45].filter(function(x){ return x < L - 4; }));
            C = { text: 'Ein Drachen fliegt \\(' + h + '\\,\\text{m}\\) über dem Boden. Die gespannte Schnur ist \\(' + L + '\\,\\text{m}\\) lang. Gesucht ist, wie weit der Drachen waagrecht entfernt ist.',
              nm: { senk: 'die Flughöhe', waag: 'die waagrechte Entfernung am Boden', schraeg: 'die Schnur' }, geg: [['schraeg', L + '\\,\\text{m}'], ['senk', h + '\\,\\text{m}']], ges: ['waag', 'die gesuchte Entfernung'], z1: L, z2: h }; }
          else if (K === 'schatten'){ h = zufall([6, 8, 9, 10, 12, 15]); d = zufall([4, 5, 7, 11, 14, 18].filter(function(x){ return x !== h; }));
            C = { text: 'Ein \\(' + h + '\\,\\text{m}\\) hoher Mast wirft einen \\(' + d + '\\,\\text{m}\\) langen Schatten auf den ebenen Boden. Gesucht ist die Entfernung von der Mastspitze zum Ende des Schattens.',
              nm: { senk: 'der Mast', waag: 'der Schatten', schraeg: 'die Verbindung von der Spitze zum Schattenende' }, geg: [['senk', h + '\\,\\text{m}'], ['waag', d + '\\,\\text{m}']], ges: ['schraeg', 'die gesuchte Entfernung'], z1: h, z2: d }; }
          else { h = zufall([7, 9, 10, 12, 14, 16]); d = zufall([3.5, 4, 5, 6, 7.5, 8].filter(function(x){ return x !== h; }));
            C = { text: 'Ein Seil führt von der Spitze eines \\(' + h + '\\,\\text{m}\\) hohen Masts zu einem Pflock im Boden, \\(' + d + '\\,\\text{m}\\) vom Mastfuss entfernt. Gesucht ist die Länge des Seils.',
              nm: { senk: 'der Mast', waag: 'der Boden zwischen Mastfuss und Pflock', schraeg: 'das Seil' }, geg: [['senk', h + '\\,\\text{m}'], ['waag', d + '\\,\\text{m}']], ges: ['schraeg', 'die gesuchte Länge'], z1: h, z2: d }; }
          var wahl = zufall([0, 1, 2]), ziel = wahl < 2 ? C.geg[wahl] : C.ges, seiten = mischen(['senk', 'waag', 'schraeg']);
          return { schl: 'ss|' + K + '|' + C.z1 + '|' + C.z2, gesucht: wahl === 2, nm: C.nm, seiten: seiten, ziel: ziel[0], richtig: 1 + seiten.indexOf(ziel[0]),
            bw: zufall([3, 4, 5, 6]), bh: zufall([2.5, 3.5, 4.5]), spiegel: Math.random() < 0.5,
            text: C.text + ' Die Skizze ist nicht massstäblich. An welche Seite gehört ' + (wahl < 2 ? 'die Angabe \\(' + ziel[1] + '\\)' : ziel[1] + ' (das Fragezeichen)') + '?' }; },
        zeichne: function(svg, A){
          var F = Flaeche(svg, { w: 280, h: 200, x0: -1.5, x1: 8.5, y0: -1.2, karo: false }), sx = A.spiegel ? -1 : 1, ox = A.spiegel ? 3.5 + A.bw / 2 : 3.5 - A.bw / 2;
          var E = [ox, 0], Wd = [ox + sx * A.bw, 0], O = [ox + sx * A.bw, A.bh], S = [(E[0] + Wd[0] + O[0]) / 3, A.bh / 3];
          F.strecke([-1.2, 0], [8.2, 0], 'boden');
          F.vieleck([E, Wd, O], 'figur'); F.rechts(Wd, [-sx, 0], [0, 1], '');
          var L = { waag: [E, Wd], senk: [Wd, O], schraeg: [E, O] };
          A.seiten.forEach(function(art, i){ var m = mitte(L[art][0], L[art][1]), dd = [m[0] - S[0], m[1] - S[1]], n = Math.hypot(dd[0], dd[1]) || 1;
            F.text([m[0] + dd[0] / n * 0.6, m[1] + dd[1] / n * 0.6], String(i + 1), 'nummer', 0, 5); }); },
        fehler: function(A){ return A.seiten.map(function(s, i){ return s !== A.ziel ? [{ n: String(i + 1) }, null] : null; }).filter(Boolean); },
        pruefen: function(A, e){
          var s = A.seiten[+e.n - 1];
          if (s === A.ziel) return null;
          var lage = { senk: 'steht senkrecht', waag: 'liegt waagrecht', schraeg: 'liegt schräg' }[s];
          return 'Seite ' + (+e.n) + ' ' + lage + ': In der Skizze ist das ' + A.nm[s] + '. Lies den Text nochmals: ' + (A.gesucht ? 'Was ist gesucht?' : 'Wozu gehört die Angabe?'); },
        loesung: function(A){ return '\\text{Seite ' + A.richtig + ' (' + A.nm[A.ziel] + ')}'; } },

      /* Grössen für die Skizze: Dreieckswinkel aus dem Drehwinkel, Katheten eines
         Hilfsdreiecks (zwei Masten, Giebeldach). */
      'skizze-groesse': { felder: ['x'], muster: '{x} {einh}',
        schl: function(A){ return A.schl; },
        eingabe: function(A){ return { x: String(A.soll) }; },
        neu: function(){
          var art = zufall(['dreh', 'dreh', 'mast', 'mast', 'dach']);
          if (art === 'dreh'){ var de; do { de = zufallG(4, 32) * 5; } while (de === 90);
            var ri = zufall(['links', 'rechts']), wer = zufall(['Ein Schiff', 'Eine Wanderin', 'Ein Flugzeug', 'Ein Velofahrer']);
            return { schl: 'sg|dreh|' + de, soll: 180 - de, einh: '°', text: wer + ' bewegt sich geradeaus, dreht um \\(' + de + '°\\) nach ' + ri + ' und bewegt sich geradeaus weiter. Start, Wendepunkt und Ziel bilden in der Skizze ein Dreieck. Wie gross ist dessen Winkel am Wendepunkt?',
              falsch: [[de, 'Das ist der Drehwinkel. Er liegt ausserhalb des Dreiecks, zwischen der Verlängerung des ersten Wegstücks und dem zweiten.', 'Drehwinkel'], [Math.abs(90 - de), 'Drehwinkel und Dreieckswinkel liegen zusammen an einer Geraden, nicht an einem rechten Winkel.', 'Geraden'], [360 - de, 'Zusammen an einer Geraden heisst: zusammen \\(180°\\).', '180']],
              tipp: 'Skizziere die Verlängerung des ersten Wegstücks: Drehwinkel und Dreieckswinkel sind Nebenwinkel.', loes: '180° - ' + de + '° = ' + (180 - de) + '°' }; }
          if (art === 'mast'){ var h1 = zufall([2, 2.5, 3, 4, 5, 6]), dh = zufall([1.5, 2, 2.5, 3, 4.5, 6]), h2 = h1 + dh, ab; do { ab = zufall([3, 4, 5, 6, 7, 8, 10]); } while (ab === dh || ab === h2 || ab === h1);
            return { schl: 'sg|mast|' + h1 + '|' + h2 + '|' + ab, soll: dh, einh: 'm', text: 'Zwei senkrechte Masten sind \\(' + h1 + '\\,\\text{m}\\) und \\(' + h2 + '\\,\\text{m}\\) hoch und stehen \\(' + ab + '\\,\\text{m}\\) auseinander. Ein Seil verbindet die Spitzen. Die Hilfslinie verläuft waagrecht durch die niedrigere Spitze. Wie lang ist die senkrechte Kathete des Hilfsdreiecks?',
              falsch: [[h2, 'Das ist die ganze Höhe des hohen Masts. Die Kathete beginnt erst bei der Hilfslinie.', 'ganze'], [h1 + h2, 'Addiert? Die Kathete ist das Stück des hohen Masts über der Hilfslinie.', 'Addiert'], [ab, 'Das ist die waagrechte Kathete: der Abstand der Masten.', 'waagrechte'], [h1, 'Das ist das Stück unter der Hilfslinie.', 'unter']],
              tipp: 'Gesucht ist der Höhenunterschied der beiden Spitzen.', loes: h2 + ' - ' + h1 + ' = ' + dh + '\\,\\text{m}' }; }
          var b = zufall([6, 7, 8, 10, 11, 12, 14]), hh = zufall([1.8, 2, 2.5, 3, 3.2, 4.5]);
          return { schl: 'sg|dach|' + b + '|' + hh, soll: b / 2, einh: 'm', text: 'Ein Giebel hat die Form eines gleichschenkligen Dreiecks, \\(' + b + '\\,\\text{m}\\) breit und \\(' + hh + '\\,\\text{m}\\) hoch. Gesucht ist die Länge einer Dachschräge. Die Hilfslinie ist die Höhe in der Mitte. Wie lang ist die waagrechte Kathete eines der beiden Hilfsdreiecke?',
            falsch: [[b, 'Das ist die ganze Breite. Die Höhe in der Mitte teilt sie in zwei gleiche Stücke.', 'ganze'], [hh, 'Das ist die senkrechte Kathete: die Höhe des Giebels.', 'senkrechte'], [2 * b, 'Die Höhe teilt die Breite, sie verdoppelt sie nicht.', 'teilt']],
            tipp: 'Die Höhe in der Mitte halbiert die Breite.', loes: b + ' : 2 = ' + b / 2 + '\\,\\text{m}' }; },
        vorbereiten: einh,
        fehler: function(A){ return fehlerListe(A, 'x', A.falsch); },
        pruefen: function(A, e){ return feld(A, 'x', e, A.soll, A.tipp, falschOhneSoll(A)); },
        loesung: function(A){ return A.loes; } },

      /* ── Kapitel 4 ── */
      /* Drei Resultate, eines plausibel: Schranken (Hypotenuse, Kathete, Luftlinie), Winkel in Radiant gegen die Skizze,
         Überschlag einer Fläche. */
      'plausibel': { felder: ['n'], muster: 'plausibel ist Resultat {n:1|2|3}',
        schl: function(A){ return A.schl; },
        eingabe: function(A){ return { n: String(A.richtig) }; },
        neu: function(){
          var art = zufall(['hyp', 'kat', 'weg', 'weg', 'rad', 'fl']), opt, kopf, schl, p, q;
          if (art === 'hyp'){ do { p = zufallG(5, 40); q = zufallG(5, 40); } while (Math.abs(p - q) < 3);
            var mx = Math.max(p, q);
            kopf = 'Ein rechtwinkliges Dreieck hat die Katheten \\(' + p + '\\,\\text{cm}\\) und \\(' + q + '\\,\\text{cm}\\). Für die Hypotenuse stehen drei Resultate zur Wahl:'; schl = 'pl|hyp|' + Math.min(p, q) + '|' + mx;
            opt = [[r1(Math.hypot(p, q)) + '\\,\\text{cm}', null],
              [r1(p + q + zufall([0, 1.4, 3.5])) + '\\,\\text{cm}', 'Die Hypotenuse ist der direkte Weg zwischen zwei Ecken. Vergleiche mit dem Umweg über die beiden Katheten.'],
              [r1(mx - zufall([0.6, 1.5, 2.8])) + '\\,\\text{cm}', 'Die Hypotenuse liegt dem rechten Winkel gegenüber, dem grössten Winkel. Vergleiche mit der längeren Kathete.']]; }
          else if (art === 'kat'){ var c = zufall([10, 13, 15, 17, 20, 25, 26, 30]); p = zufall([4, 5, 6, 7, 8, 9].filter(function(x){ return x < c / 2 + 1; }));
            kopf = 'Ein rechtwinkliges Dreieck hat die Hypotenuse \\(' + c + '\\,\\text{cm}\\) und eine Kathete von \\(' + p + '\\,\\text{cm}\\). Für die andere Kathete stehen drei Resultate zur Wahl:'; schl = 'pl|kat|' + c + '|' + p;
            opt = [[r1(Math.sqrt(c * c - p * p)) + '\\,\\text{cm}', null],
              [r1(Math.hypot(c, p)) + '\\,\\text{cm}', 'Vergleiche mit der Hypotenuse: Sie ist die längste Seite.'],
              [r1(c * c - p * p) + '\\,\\text{cm}', 'Vergleiche die Grössenordnung mit der Hypotenuse: Eine Kathete ist kürzer als sie.']]; }
          else if (art === 'weg'){ do { p = zufall([2, 3, 4, 5, 6, 7, 8, 9]); q = zufall([2, 2.5, 3, 4, 4.5, 6, 7.5, 9, 11]); } while (Math.abs(p - q) < 1.5);
            var un = Math.abs(p - q), ob = p + q;
            kopf = 'Eine Wanderin geht \\(' + p + '\\,\\text{km}\\) geradeaus, ändert die Richtung und geht \\(' + q + '\\,\\text{km}\\) weiter. Für die Luftlinie zum Start stehen drei Resultate zur Wahl:'; schl = 'pl|weg|' + Math.min(p, q) + '|' + Math.max(p, q);
            opt = [[r1(un + (ob - un) * zufall([0.3, 0.45, 0.6, 0.8])) + '\\,\\text{km}', null],
              [r1(ob + zufall([0.4, 1.2, 2.5])) + '\\,\\text{km}', 'Vergleiche mit der Länge des ganzen Wegs: Die Luftlinie ist nie länger.'],
              [r1(un - zufall([0.3, 0.6, 0.9])) + '\\,\\text{km}', 'Denk an die Kehrtwende: Näher als dann kommt die Wanderin dem Start nicht.']]; }
          else if (art === 'rad'){ var sp = zufall([0.3, 0.5, 0.6, 0.9, 1.05, 1.2, 1.4]), st = zufall([1.8, 2.1, 2.2, 2.4, 2.8, 3]), ue = zufall([3.5, 4, 4.5, 5.2]), was = zufall(['spitz', 'stumpf']);
            kopf = 'Aus der Aufgabe steht fest: Ein Winkel ist <b>' + was + '</b>' + (was === 'spitz' ? ' (kleiner als \\(90°\\))' : ' (zwischen \\(90°\\) und \\(180°\\))') + '. Für seine Grösse stehen drei Resultate in Radiant zur Wahl:'; schl = 'pl|rad|' + was + '|' + (was === 'spitz' ? sp : st);
            var gradText = function(x){ return '\\(' + x + '\\,\\text{rad}\\) sind rund \\(' + Math.round(x * 180 / PI) + '°\\). Ist das ' + was + '?'; };
            opt = [[sp + '\\,\\text{rad}', was === 'spitz' ? null : gradText(sp)], [st + '\\,\\text{rad}', was === 'stumpf' ? null : gradText(st)], [ue + '\\,\\text{rad}', gradText(ue)]]; }
          else { p = zufall([19, 21, 29, 31, 38, 42, 48, 52]); q = zufall([11, 19, 22, 28, 31, 39]); if (p === q) q += 3;
            var fl = p * q, ue_ = Math.round(p / 10) * 10 + ' \\cdot ' + Math.round(q / 10) * 10;
            kopf = 'Ein rechteckiger Platz ist \\(' + p + '\\,\\text{m}\\) lang und \\(' + q + '\\,\\text{m}\\) breit. Für die Fläche stehen drei Resultate zur Wahl:'; schl = 'pl|fl|' + Math.min(p, q) + '|' + Math.max(p, q);
            opt = [[fl + '\\,\\text{m}^2', null], [fl * 10 + '\\,\\text{m}^2', 'Überschlage mit runden Zahlen: \\(' + ue_ + '\\). Vergleiche die Grössenordnung.'], [r1(fl / 10) + '\\,\\text{m}^2', 'Überschlage mit runden Zahlen: \\(' + ue_ + '\\). Vergleiche die Grössenordnung.']]; }
          opt = mischen(opt.map(function(o, i){ return { t: o[0], msg: o[1], ok: o[1] === null }; }));
          return { schl: schl, opt: opt, richtig: 1 + opt.findIndex(function(o){ return o.ok; }),
            text: kopf + ' (1) \\(' + opt[0].t + '\\), (2) \\(' + opt[1].t + '\\), (3) \\(' + opt[2].t + '\\). Welches ist plausibel?' }; },
        fehler: function(A){ return A.opt.map(function(o, i){ return o.ok ? null : [{ n: String(i + 1) }, null]; }).filter(Boolean); },
        pruefen: function(A, e){ var o = A.opt[+e.n - 1]; return o.ok ? null : o.msg; },
        loesung: function(A){ return '\\text{Resultat ' + A.richtig + ': } ' + A.opt[A.richtig - 1].t; } },

      /* Schranken angeben: Luftlinie zwischen Unterschied und Summe; Hypotenuse (oder Diagonale im Rechteck) zwischen der
         längeren Kathete und der Summe. */
      'schranken': { felder: ['u', 'o'], muster: 'mehr als {u} und weniger als {o} {einh}',
        schl: function(A){ return A.schl; },
        eingabe: function(A){ return { u: String(A.u), o: String(A.o) }; },
        neu: function(){
          var art = zufall(['weg', 'weg', 'hyp', 'diag']), p, q;
          do { p = zufall([2, 3, 4, 5, 6, 7, 8, 9, 12]); q = zufall([1.5, 2, 2.5, 3, 4, 4.5, 6, 7.5, 10, 11]); } while (Math.abs(p - q) < 1 || Math.max(p, q) === Math.abs(p - q) * 2);
          var kl = Math.min(p, q), gr = Math.max(p, q);
          if (art === 'weg') return { art: art, schl: 'sc|weg|' + kl + '|' + gr, u: r2(gr - kl), o: r2(p + q), kl: kl, gr: gr, einh: 'km',
            text: 'Ein Schiff fährt \\(' + p + '\\,\\text{km}\\), ändert den Kurs um einen unbekannten Winkel (weder \\(0°\\) noch \\(180°\\)) und fährt \\(' + q + '\\,\\text{km}\\) weiter. Zwischen welchen Schranken liegt die Luftlinie zum Start?' };
          if (art === 'hyp') return { art: art, schl: 'sc|hyp|' + kl + '|' + gr, u: gr, o: r2(p + q), kl: kl, gr: gr, einh: 'cm',
            text: 'Ein rechtwinkliges Dreieck hat die Katheten \\(' + p + '\\,\\text{cm}\\) und \\(' + q + '\\,\\text{cm}\\). Gib ohne Rechnung mit Pythagoras die engsten Schranken für die Hypotenuse an.' };
          return { art: 'hyp', schl: 'sc|hyp|' + kl + '|' + gr, u: gr, o: r2(p + q), kl: kl, gr: gr, einh: 'm',
            text: 'Ein Rechteck ist \\(' + p + '\\,\\text{m}\\) lang und \\(' + q + '\\,\\text{m}\\) breit. Gib ohne Rechnung mit Pythagoras die engsten Schranken für die Diagonale an.' }; },
        vorbereiten: einh,
        fehler: function(A){
          var f = [[{ u: String(A.kl), o: String(A.o) }, null], [{ u: String(A.u), o: String(A.gr + 0.5) }, null], [{ u: String(A.o), o: String(A.u) }, 'vertauscht']];
          if (A.art === 'hyp') f.push([{ u: String(r2(A.gr - A.kl)), o: String(A.o) }, 'enger']);
          else f.push([{ u: '0', o: String(A.o) }, 'Null']);
          return f; },
        pruefen: function(A, e){
          if (stimmt(e.u, A.u) && stimmt(e.o, A.o)) return null;
          if (stimmt(e.u, A.o) && stimmt(e.o, A.u)) return 'Die beiden Schranken sind vertauscht: zuerst die kleinere.';
          var r = [];
          if (!stimmt(e.u, A.u)){
            if (A.art === 'hyp' && stimmt(e.u, A.gr - A.kl)) r.push('Die untere Schranke stimmt für jedes Dreieck, hier geht es enger: Die Hypotenuse liegt dem rechten Winkel gegenüber.');
            else if (A.art === 'weg' && stimmt(e.u, 0)) r.push('Untere Schranke: Null wäre nur möglich, wenn beide Wegstücke gleich lang sind.');
            else r.push(A.art === 'hyp' ? 'Untere Schranke: Welche Seite ist im rechtwinkligen Dreieck die längste?' : 'Untere Schranke: Denk an die Kehrtwende. Wie weit ist das Ziel dann noch vom Start entfernt?');
          }
          if (!stimmt(e.o, A.o)) r.push('Obere Schranke: Der direkte Weg ist kürzer als der Umweg über beide Strecken zusammen.');
          return r.join(' '); },
        loesung: function(A){ return A.art === 'weg' ? A.gr + ' - ' + A.kl + ' = ' + A.u + ' \\lt d \\lt ' + A.gr + ' + ' + A.kl + ' = ' + A.o : A.u + ' \\lt d \\lt ' + A.gr + ' + ' + A.kl + ' = ' + A.o; } }
    };

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false;
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'), zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        for (var v = 0; v < 40 && gesperrt(T, A); v++) A = T.neu();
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
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>12</code> oder <code>4.8</code> — ohne Einheit.'; return; }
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
       (mit cls gefüllt, z. B. "w-a"). ---------- */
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
      else if (t === 'w') winkelMarke(F, e[1], e[2], e[3], e[5] || 20, e[6] || 'winkelbogen', e[4], 'winkel klein', !!e[6]);
    });
    svg.setAttribute('role', 'img');
  });
})();
</script>
