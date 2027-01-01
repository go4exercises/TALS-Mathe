<script>
/* Leitprogramm Betragsgleichungen, Polynomgleichungen, Ungleichungen — Umformer mit Aufgabenleiste (Kapitel 1–3),
   Testwert am Zahlenstrahl (Kapitel 4), Vorzeichentabelle zum Ausfüllen (Kapitel 5), Übungen mit Rückmeldung,
   Minigrafen und Zahlenstrahlen (25.12.2026). Grundgerüst (Zahlen und Mengen lesen, Achsen, Aufgabenleiste,
   Umformer) aus dem Leitprogramm «Quadratische Gleichungen»; die Leiste zeigt hier zusätzlich nach dem ✓ eine
   Auflösung (aufl). Notation: Lösungsmenge 𝕃 mit Strichpunkt, leere Menge {}, Intervalle mit eckigen Klammern
   (]a; b[ offen), am Zahlenstrahl dieselbe Klammer wie in der Schreibweise.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Gleichung, Ungleichung · orange = Umformung,
   Fallbedingung · grün = Lösungen · rot = Fehler, verworfen. Zahlen mit Dezimalpunkt und echtem Minus. */
(function(){
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  function z(n){ var r = Math.round(n * 1000) / 1000; if (Object.is(r, -0)) r = 0; return (r < 0 ? '−' : '') + String(Math.abs(r)); }
  /* Breite, in der ein Bild wirklich erscheint (280 … 520 px): viewBox danach setzen, damit Schrift nicht schrumpft. */
  function echteBreite(svg, hoehe, nurMessen){
    var b = svg.getBoundingClientRect().width;          // width:100 %, max-width 520 px — hängt nicht vom viewBox ab
    var W = Math.max(280, Math.min(520, Math.round(b) || 520));
    if (!nurMessen) svg.setAttribute('viewBox', '0 0 ' + W + ' ' + hoehe);
    return W;
  }
  function el(eltern, name, attr, text){
    var e = document.createElementNS(NS, name);
    for (var k in attr) e.setAttribute(k, attr[k]);
    if (text != null) e.textContent = text;
    eltern.appendChild(e); return e;
  }
  function sp(cls, s){ return '<span class="' + cls + '">' + s + '</span>'; }
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  function zz(v){ var r = Math.round(v * 1000) / 1000; return (Math.abs(v - r) > 1e-9 ? '≈\u00a0' : '') + z(v); }
  function gl(a, b){ return Math.abs(a - b) < 1e-9; }
  /* Reihenfolge so drehen, dass die richtige Wahl (zweites Element true) nicht zuoberst steht. */
  /* Die richtige Wahl steht nie zuoberst und wandert von Aufgabe zu Aufgabe reihum über die übrigen Plätze. */
  function reihum(folge, liste, nr){
    var r = folge.filter(function(j){ return liste[j][1] !== true; }), w = folge.filter(function(j){ return liste[j][1] === true; });
    if (w.length !== 1 || !r.length) return folge;
    r.splice(1 + nr % r.length, 0, w[0]); return r;
  }
  /* Knöpfe einer Auswahl in fester, aber von Frage zu Frage verschiedener Reihenfolge — sonst stünde der richtige
     Schritt immer zuoberst. Gibt die Indizes in Anzeige-Reihenfolge zurück; data-j bleibt der Index in der Liste. */
  function gemischt(liste, salz){
    var h = 7, s = String(salz) + '|' + liste.length, i;
    for (i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 9973;
    var k = h % liste.length, r = [];
    for (i = 0; i < liste.length; i++) r.push((i + k) % liste.length);
    if (liste.length > 2 && (h >> 3) % 2){ var x = r[1]; r[1] = r[2]; r[2] = x; }
    return r;
  }

  /* ---------- Zahlen und Lösungsmengen lesen ----------
     Zahl: -3, 0.5, 1/2, -2/3, Dezimalkomma wird verstanden (und angemerkt).
     Menge: «{0; 3}», «0; 3», «3;0;0» (Reihenfolge und Doppelte egal), «{}» oder «leer» für die leere
     Menge, «R» oder «ℝ» für alle Zahlen. Getrennt wird mit Strichpunkt. Ein Komma in einer Menge wird
     nie gedeutet (weder als Trenner noch als Dezimalzeichen): «{-8,4}» könnte beides heissen — es gibt
     immer denselben Formathinweis, ohne Wertung (Prüfung H1). */
  var KOMMA_HINWEIS = 'Elemente mit Strichpunkt trennen, Dezimalpunkt schreiben: <code>{-8; 4}</code>, <code>{0.5}</code>.';
  function mengeHinweis(e){
    return e.komma ? KOMMA_HINWEIS
      : e.xgleich ? 'Gefragt ist die Lösungsmenge, zum Beispiel <code>{3}</code> statt <code>x = 3</code>.'
      : 'Lösungsmenge wie <code>{-2; 3}</code>, <code>{}</code> oder <code>R</code> — Elemente mit Strichpunkt, Brüche als <code>1/3</code>.';
  }
  function zahl(s){
    var komma = /\d,\d/.test(s);
    s = String(s).trim().replace(/\u2212/g, '-').replace(/(\d),(\d)/g, '$1.$2').replace(/\s+/g, '').replace(/^\+/, '');
    if (!s) return { wert: NaN, leer: true };
    var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(-?\d+(?:\.\d+)?)$/);
    if (m){ var q = parseFloat(m[1]) / parseFloat(m[2]); return { wert: isFinite(q) ? q : NaN, komma: komma }; }   // «1/0» ist keine Zahl
    return { wert: /^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN, komma: komma };
  }
  function menge(s){
    var t = String(s).trim().replace(/\u2212/g, '-');
    if (!t) return { leer: true };
    if (t.indexOf(',') >= 0) return { kaputt: true, komma: true };
    t = t.replace(/^𝕃\s*=\s*/, '').replace(/^L\s*=\s*/i, '');
    if (/^(r|ℝ|\{\s*(r|ℝ)\s*\}|alle|alle zahlen)$/i.test(t)) return { alle: true, werte: [] };
    t = t.replace(/^\{/, '').replace(/\}$/, '').trim();
    if (!t || /^(leer|keine|∅)$/i.test(t)) return { werte: [] };
    if (/^[a-z]\w*\s*=/i.test(t)) return { kaputt: true, xgleich: true };
    t = t.replace(/-\s+(?=[\d.])/g, '-');   // «- 3» wie «-3»
    var teile = t.split(/;|\s+/), w = [];
    for (var i = 0; i < teile.length; i++){
      if (!teile[i].trim()) continue;
      var r = zahl(teile[i]); if (isNaN(r.wert)) return { kaputt: true };
      if (!w.some(function(v){ return gl(v, r.wert); })) w.push(r.wert);
    }
    return { werte: w };
  }
  /* Vergleich mit der Soll-Menge: soll = Zahlenliste, [] (leer) oder 'R' (alle). */
  function mengeGleich(e, soll){
    if (soll === 'R') return !!e.alle;
    if (e.alle) return false;
    if (e.werte.length !== soll.length) return false;
    return soll.every(function(v){ return e.werte.some(function(w){ return gl(v, w); }); });
  }
  function mengeTex(soll){
    if (soll === 'R') return '\\mathbb{L} = \\mathbb{R}';
    if (!soll.length) return '\\mathbb{L} = \\{\\,\\}';
    return '\\mathbb{L} = \\{' + soll.slice().sort(function(a, b){ return a - b; }).map(function(v){ return '{' + texZahl(v) + '}'; }).join(';\\ ') + '\\}';
  }
  /* Zahl in LaTeX: ganze und Dezimalzahlen direkt, Drittel und Sechstel als Bruch. */
  function texZahl(v){
    if (gl(v, Math.round(v))) return tz(Math.round(v));
    for (var d of [2, 3, 4, 5, 6, 8, 9, 10, 12]){
      var n = Math.round(v * d);
      if (gl(v * d, n)){
        if (d === 2 || d === 4 || d === 5 || d === 8 || d === 10) return tz(Math.round(v * 1000) / 1000);
        return (n < 0 ? '-' : '') + '\\tfrac{' + Math.abs(n) + '}{' + d + '}';
      }
    }
    return tz(Math.round(v * 1000) / 1000);
  }
  function tz(n){ return n < 0 ? '-' + Math.abs(n) : String(n); }

  /* ---------- Koordinatensystem (wie in den anderen Leitprogrammen) ---------- */
  function Achsen(svg, o){
    var W = o.w, H = o.h, x0 = o.x0, x1 = o.x1, y0 = o.y0, y1 = o.y1;
    var id = 'k' + Math.random().toString(36).slice(2, 8);
    function X(x){ return (x - x0) / (x1 - x0) * W; }
    function Y(y){ return H - (y - y0) / (y1 - y0) * H; }
    var g = el(svg, 'g', {});
    var cp = el(g, 'clipPath', { id: id }); el(cp, 'rect', { x: 0, y: 0, width: W, height: H });
    var sx = o.sx || 1, sy = o.sy || 1, i;
    for (i = Math.ceil(x0 / sx) * sx; i <= x1 + 1e-9; i += sx) el(g, 'line', { x1: X(i), y1: 0, x2: X(i), y2: H, 'class': 'gitter' });
    for (i = Math.ceil(y0 / sy) * sy; i <= y1 + 1e-9; i += sy) el(g, 'line', { x1: 0, y1: Y(i), x2: W, y2: Y(i), 'class': 'gitter' });
    if (y0 <= 0 && y1 >= 0) el(g, 'line', { x1: 0, y1: Y(0), x2: W, y2: Y(0), 'class': 'achse' });
    if (x0 <= 0 && x1 >= 0) el(g, 'line', { x1: X(0), y1: 0, x2: X(0), y2: H, 'class': 'achse' });
    var pf = o.pfeil || 7, namen = [];
    if (y0 <= 0 && y1 >= 0){
      el(g, 'polygon', { points: W + ',' + Y(0) + ' ' + (W - pf) + ',' + (Y(0) - pf / 2) + ' ' + (W - pf) + ',' + (Y(0) + pf / 2), 'class': 'pfeil' });
      namen.push([W - 3, Y(0) - pf, 'end', o.xname || 'x']);
    }
    if (x0 <= 0 && x1 >= 0){
      el(g, 'polygon', { points: X(0) + ',0 ' + (X(0) - pf / 2) + ',' + pf + ' ' + (X(0) + pf / 2) + ',' + pf, 'class': 'pfeil' });
      namen.push([X(0) + pf, pf + 3, 'start', o.yname || 'y']);
    }
    (o.xm || []).forEach(function(t){ el(g, 'text', { x: X(t), y: Y(Math.max(0, y0)) + 13, 'text-anchor': 'middle', 'class': 'skala' }, z(t)); });
    (o.ym || []).forEach(function(t){ el(g, 'text', { x: X(Math.max(0, x0)) - 5, y: Y(t) + 4, 'text-anchor': 'end', 'class': 'skala' }, z(t)); });
    var ebene = el(svg, 'g', {}), schilder = el(svg, 'g', {});
    namen.forEach(function(n){ el(schilder, 'text', { x: n[0], y: n[1], 'text-anchor': n[2], 'class': 'achsname' }, n[3]); });
    return {
      X: X, Y: Y, ebene: ebene,
      leeren: function(){ while (ebene.firstChild) ebene.removeChild(ebene.firstChild); },
      kurve: function(f, cls){
        var d = '', an = false, Hh = y1 - y0;
        for (var k = 0; k <= 400; k++){
          var x = x0 + (x1 - x0) * k / 400, y = f(x);
          if (y == null || !isFinite(y)){ an = false; continue; }
          y = Math.max(y0 - 3 * Hh, Math.min(y1 + 3 * Hh, y));
          d += (an ? ' L' : 'M') + X(x).toFixed(1) + ' ' + Y(y).toFixed(1); an = true;
        }
        return el(ebene, 'path', { d: d, 'class': cls, 'clip-path': 'url(#' + id + ')' });
      },
      punkt: function(x, y, cls, text, dx, dy, anker){
        if (x < x0 || x > x1 || y < y0 || y > y1) return;
        el(ebene, 'circle', { cx: X(x), cy: Y(y), r: o.r || 4.5, 'class': cls });
        if (text) el(ebene, 'text', { x: X(x) + (dx == null ? 8 : dx), y: Y(y) + (dy == null ? -8 : dy), 'text-anchor': anker || 'start', 'class': 'p-text ' + cls }, text);
      }
    };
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
      // Auflösung: erscheint erst mit dem ✓ (die Antwort auf die Frage in der Aufgabe).
      if (erledigt[i] && aufgaben[i].aufl && !tx.querySelector('.ls-aufl')){
        var a = document.createElement('span'); a.className = 'ls-aufl'; a.innerHTML = aufgaben[i].aufl; tx.appendChild(a); setzen(a);
      }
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

  /* ---------- Umformer: Lösungswege selbst wählen ----------
     Unterschied zur Themenseite («Schrittweise» in 2.2a, Faktorisieren in 2.2b): Dort klickt man
     einen festen Weg durch. Hier wählen die Lernenden jeden Schritt selbst, füllen Lücken und
     geben am Schluss die Lösungsmenge ein; gültige andere Wege führen ebenfalls ans Ziel, Fehler
     bekommen eine eigene Rückmeldung (HOWTO-GleichungLP, Abschnitt 2).

     Eine Aufgabe ist ein kleiner Graph von Knoten:
       { z: 'LaTeX der Zeile', frage: 'Text über den Knöpfen',
         w: [[Knopftext, Ziel | '!Rückmeldung', Umformung, Hinweis], …]   — Schritt wählen
         feld: { muster: 'D = {D}', soll: { D: 49 } | pruef: function(e){ … }, fehler: [[{…}, 'Text']],
                 tipp: 'Text', nach: Ziel }                               — Lücke füllen
         L: [Zahlen] | [] | 'R', probe: 'LaTeX' }                         — Lösungsmenge eingeben
     Die Umformung (z. B. '\\mid -2x') steht wie im Heft rechts neben der Zeile, auf die sie wirkt. */
  function Umformer(fig, aufgaben){
    var verl = fig.querySelector('.uf-verlauf'), frage = fig.querySelector('.uf-frage'), wahl = fig.querySelector('.uf-wahl'),
        rueck = fig.querySelector('.uf-rueck'), zur = fig.querySelector('.uf-zurueck');
    var A = null, pfad = [], ops = [], fertig = false, pruefen = function(){};
    function knoten(id){ return A.k[id]; }
    function zeile(id, op){
      var K = knoten(id);
      return '<div class="uf-zeile"><span class="uf-gl">\\(' + K.z + '\\)</span><span class="uf-op">' + (op ? '\\(' + op + '\\)' : '') + '</span></div>';
    }
    function meldung(cls, html){ rueck.className = 'uf-rueck ' + cls; rueck.innerHTML = html; setzen(rueck); }
    function zeichnen(){
      if (!A){ verl.innerHTML = ''; frage.innerHTML = ''; wahl.innerHTML = ''; return; }
      var html = '', zeilen = [];
      pfad.forEach(function(id, j){ if (knoten(id).z != null) zeilen.push([id, ops[j]]); });
      zeilen.forEach(function(p){ html += zeile(p[0], p[1]); });
      verl.innerHTML = html;
      var K = knoten(pfad[pfad.length - 1]);
      zur.disabled = pfad.length < 2 || fertig;
      if (fertig){
        frage.innerHTML = '';
        wahl.innerHTML = '<div class="uf-loesung">\\(' + mengeTex(K.L) + '\\)</div>' + (K.probe ? '<p class="uf-probe">Probe: \\(' + K.probe + '\\)</p>' : '');
      } else if (K.w){
        frage.innerHTML = K.frage || 'Wähle den nächsten Schritt:';
        wahl.innerHTML = K.w.map(function(o, j){ return '<button type="button" class="uf-knopf" data-j="' + j + '">' + o[0] + '</button>'; }).join('');
        wahl.querySelectorAll('.uf-knopf').forEach(function(b){ b.addEventListener('click', function(){ waehle(+b.dataset.j); }); });
      } else if (K.feld){
        frage.innerHTML = K.frage || 'Fülle die Lücke:';
        wahl.innerHTML = '<span class="uf-feld">' + K.feld.muster.replace(/\{(\w+)\}/g, function(m, f){
          return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">'; })
          + '</span><button type="button" class="uf-pruefen">Prüfen</button>';
        wahl.querySelector('.uf-pruefen').addEventListener('click', feldPruefen);
        wahl.querySelectorAll('input').forEach(function(i){ i.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') feldPruefen(); }); });
      } else if (K.L != null){
        frage.innerHTML = K.frage || 'Gib die Lösungsmenge an — Elemente mit Strichpunkt, leere Menge {}, alle Zahlen R:';
        wahl.innerHTML = '<span class="uf-feld">\\(\\mathbb{L} = \\)<input type="text" class="uf-menge" inputmode="text" autocomplete="off" aria-label="Lösungsmenge" placeholder="{ … }"></span><button type="button" class="uf-pruefen">Prüfen</button>';
        wahl.querySelector('.uf-pruefen').addEventListener('click', mengePruefen);
        wahl.querySelector('input').addEventListener('keydown', function(ev){ if (ev.key === 'Enter') mengePruefen(); });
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
      // '?': eine gültige Umformung, die hier ein Umweg ist — Hinweis (grau), kein Fehler (Prüfung 06.10.2026, M5)
      if (typeof o[1] === 'string' && o[1].charAt(0) === '?') return meldung('hinweis', o[1].slice(1));
      weiter(o[1], o[2], o[3]);
    }
    function feldPruefen(){
      var F = knoten(pfad[pfad.length - 1]).feld, e = {}, leer = false, kaputt = false;
      wahl.querySelectorAll('input').forEach(function(i){ var r = zahl(i.value); e[i.dataset.f] = r.wert; if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; });
      if (leer) return meldung('hinweis', 'Fülle alle Lücken aus.');
      if (kaputt) return meldung('hinweis', 'Zahlen wie <code>-3</code>, <code>0.5</code> oder <code>1/2</code>.');
      var f = F.pruef ? F.pruef(e) : (function(){
        for (var k in F.soll) if (!gl(e[k], F.soll[k])) return 'x';
        return null; })();
      if (f === null) return weiter(F.nach, F.op, F.richtig);
      for (var q = 0; F.fehler && q < F.fehler.length; q++){
        var pass = true; for (var kk in F.fehler[q][0]) if (!gl(e[kk], F.fehler[q][0][kk])) pass = false;
        if (pass) return meldung('falsch', F.fehler[q][1]);
      }
      meldung('falsch', f !== 'x' ? f : (F.tipp || 'Noch nicht. Rechne nach.'));
    }
    function mengePruefen(){
      var K = knoten(pfad[pfad.length - 1]), i = wahl.querySelector('input'), e = menge(i.value);
      if (e.leer) return meldung('hinweis', 'Gib die Lösungsmenge ein, zum Beispiel <code>{2; -1}</code>, <code>{}</code> oder <code>R</code>.');
      if (e.kaputt) return meldung('hinweis', mengeHinweis(e));
      if (mengeGleich(e, K.L)){
        fertig = true; meldung('richtig', '✓ Richtig.'); zeichnen(); pruefen(); return;
      }
      var soll = K.L, t;
      if (K.Lfalsch) for (var q = 0; q < K.Lfalsch.length; q++) if (mengeGleich(e, K.Lfalsch[q][0])) return meldung('falsch', K.Lfalsch[q][1]);
      if (soll === 'R') t = e.werte.length ? 'Die Aussage, die übrig bleibt, ist wahr — für <b>jedes</b> \\(x\\). Schreib <code>R</code>.' : 'Die Aussage ist wahr, nicht falsch: Jede Zahl ist Lösung.';
      else if (!soll.length) t = e.alle ? 'Die Aussage, die übrig bleibt, ist falsch — keine Zahl erfüllt die Gleichung.' : 'Schau auf die letzte Zeile: Gibt es überhaupt eine Zahl, die passt?';
      else if (!e.alle && e.werte.length && e.werte.length < soll.length && e.werte.every(function(w){ return soll.some(function(v){ return gl(v, w); }); })) t = 'Es fehlt eine Lösung — schau auf die letzte Zeile: Dort stehen ' + soll.length + '.';
      else if (e.alle) t = 'Nicht jede Zahl ist Lösung. Lies die Lösungen in der letzten Zeile ab.';
      else if (!e.werte.length) t = 'Die Menge ist nicht leer: In der letzten Zeile stehen Lösungen.';
      else t = 'Noch nicht. Lies die Lösungen in der letzten Zeile ab.';
      meldung('falsch', t);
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
  /* Eine Umformer-Simulation: Die Leiste lädt Aufgabe für Aufgabe; ✓, sobald die Lösungsmenge stimmt. */
  var DREH = {};
  function umformerSim(id, aufgaben){
    var fig = document.getElementById(id); if (!fig) return;
    var U = Umformer(fig, aufgaben);
    // Die Wahlmöglichkeiten jedes Knotens einmal mischen (in der Liste selbst: Das Prüfskript klickt nach Listenplatz).
    aufgaben.forEach(function(a){ Object.keys(a.k).forEach(function(n){ var K = a.k[n];
      if (K.w){ var alt = K.w, m = alt.length, d = (DREH[m] = (DREH[m] || 0) + 1) % m;      // reihum: jeder Platz gleich oft
        K.w = alt.map(function(o, j){ return alt[(j + d) % m]; }); } }); });
    fig.__aufgaben = aufgaben; fig.__U = U;      // Testhaken (Prüfskript des Umformers)
    var sim = { zustand: U.zustand, aufraeumen: function(){}, ende: U.leeren };
    var pr = Leiste(fig, aufgaben.map(function(a){
      return { text: a.text, setup: function(){ U.laden(a); }, ok: function(s){ return s.fertig && s.aufgabe === a; } }; }), sim);
    U.setPruefen(pr);
  }
  var ODER = '\\;\\text{ oder }\\;';
  function klamT(v){ return v < 0 ? '(' + tz(v) + ')' : tz(v); }
  var EINFALL = '!Das ist nur einer von zwei Fällen: Der Term im Betrag kann auch die Gegenzahl sein.';
  var ISOL = '!Die zwei Fälle gehören zum Betrag allein, nicht zur ganzen linken Seite. Stell zuerst den Betrag allein.';

  /* ---------- Kapitel 1: Betragsgleichungen |T(x)| = c ----------
     Startgleichungen sind nicht die Beispiele aus dem Clip (|x − 1| = 4, |2x + 1| = 7, 3|x − 2| − 4 = 11). */
  umformerSim('sim1', [
    { text: 'Löse \\(|x + 2| = 6\\).', k: {
      a: { z: '|x + 2| = 6', w: [['zwei Fälle: \\(x + 2 = 6\\) oder \\(x + 2 = -6\\)', 'b'],
        ['Betragsstriche weglassen: \\(x + 2 = 6\\)', EINFALL],
        ['zwei Fälle: \\(x + 2 = 6\\) oder \\(x - 2 = 6\\)', '!Das Vorzeichen wechselt auf der rechten Seite, nicht im Term: Der Term \\(x + 2\\) ist \\(6\\) oder \\(-6\\).']] },
      b: { z: 'x + 2 = 6' + ODER + 'x + 2 = -6', w: [['beidseitig \\(-2\\)', 'c', '\\mid -2'], ['beidseitig \\(+2\\)', '!Die Gegenoperation zu \\(+2\\) ist \\(-2\\).']] },
      c: { z: 'x = 4' + ODER + 'x = -8', L: [4, -8],
        Lfalsch: [[[4], 'Es fehlt die Lösung aus dem zweiten Fall.'], [[4, 8], 'Vorzeichen: \\(-6 - 2\\) ist nicht \\(8\\).'], [[-4, 8], 'Prüf \\(8\\): \\(|8 + 2| = 10\\), nicht \\(6\\).']],
        probe: '|4 + 2| = 6;\\ \\ |-8 + 2| = |-6| = 6' } } },
    { text: 'Löse \\(|4x - 8| = 12\\).', k: {
      a: { z: '|4x - 8| = 12', w: [['zwei Fälle: \\(4x - 8 = 12\\) oder \\(4x - 8 = -12\\)', 'b'],
        ['Betragsstriche weglassen: \\(4x - 8 = 12\\)', EINFALL],
        ['beidseitig \\(:4\\): \\(|x - 2| = 3\\)', 'a2', '\\mid :4', 'Geht auch: \\(4\\) ist positiv, darum ist \\(|4x - 8| = 4 \\cdot |x - 2|\\).']] },
      a2: { z: '|x - 2| = 3', w: [['zwei Fälle: \\(x - 2 = 3\\) oder \\(x - 2 = -3\\)', 'b2'], ['Betragsstriche weglassen: \\(x - 2 = 3\\)', EINFALL]] },
      b2: { z: 'x - 2 = 3' + ODER + 'x - 2 = -3', w: [['beidseitig \\(+2\\)', 'd', '\\mid +2'], ['beidseitig \\(-2\\)', '!Die Gegenoperation zu \\(-2\\) ist \\(+2\\).']] },
      b: { z: '4x - 8 = 12' + ODER + '4x - 8 = -12', w: [['beidseitig \\(+8\\)', 'c', '\\mid +8'], ['beidseitig \\(-8\\)', '!Die Gegenoperation zu \\(-8\\) ist \\(+8\\).']] },
      c: { z: '4x = 20' + ODER + '4x = -4', w: [['beidseitig \\(:4\\)', 'd', '\\mid :4'], ['beidseitig \\(-4\\)', '!\\(4x\\) heisst \\(4 \\cdot x\\): Die Gegenoperation ist \\(:4\\).']] },
      d: { z: 'x = 5' + ODER + 'x = -1', L: [5, -1],
        Lfalsch: [[[5], 'Es fehlt die Lösung aus dem zweiten Fall.'], [[5, 1], 'Prüf \\(1\\): \\(|4 - 8| = 4\\), nicht \\(12\\). Vorzeichen im zweiten Fall?']],
        probe: '|20 - 8| = 12;\\ \\ |-4 - 8| = |-12| = 12' } } },
    { text: 'Löse \\(|2x - 5| + 4 = 1\\).', k: {
      a: { z: '|2x - 5| + 4 = 1', w: [['beidseitig \\(-4\\)', 'b', '\\mid -4'],
        ['zwei Fälle: \\(2x - 5 + 4 = 1\\) oder \\(2x - 5 + 4 = -1\\)', ISOL]] },
      b: { z: '|2x - 5| = -3', frage: 'Kann ein Betrag negativ sein? Gib die Lösungsmenge an:', L: [],
        Lfalsch: [[[1, 4], 'Prüf \\(4\\): \\(|8 - 5| + 4 = 7\\), nicht \\(1\\). Ein Betrag ist nie negativ.'], [[4], 'Prüf \\(4\\): \\(|8 - 5| + 4 = 7\\), nicht \\(1\\). Ein Betrag ist nie negativ.'],
                  [[1], 'Prüf \\(1\\): \\(|2 - 5| + 4 = 7\\), nicht \\(1\\). Ein Betrag ist nie negativ.'], ['R', 'Kein \\(x\\) erfüllt \\(|2x - 5| = -3\\) — ein Betrag ist nie negativ.']] } } },
    { text: 'Löse \\(2\\,|x - 1| - 3 = 7\\).', k: {
      a: { z: '2\\,|x - 1| - 3 = 7', w: [['beidseitig \\(+3\\)', 'b', '\\mid +3'],
        ['zwei Fälle: \\(2\\,(x - 1) - 3 = 7\\) oder \\(2\\,(x - 1) - 3 = -7\\)', '!Das \\(\\pm\\) gehört zum Betrag, nicht zur ganzen linken Seite. Der zweite Fall gäbe \\(x = -1\\) — Probe: \\(2 \\cdot |-2| - 3 = 1\\), nicht \\(7\\). Stell zuerst den Betrag allein.']] },
      b: { z: '2\\,|x - 1| = 10', w: [['beidseitig \\(:2\\)', 'c', '\\mid :2'],
        ['zwei Fälle: \\(2\\,(x - 1) = 10\\) oder \\(2\\,(x - 1) = -10\\)', 'c2', '', 'Geht auch: Der Faktor \\(2\\) ist positiv.'],
        ['beidseitig \\(-2\\)', '!\\(2\\,|x - 1|\\) heisst \\(2 \\cdot |x - 1|\\): Die Gegenoperation ist \\(:2\\).']] },
      c2: { z: '2\\,(x - 1) = 10' + ODER + '2\\,(x - 1) = -10', w: [['beidseitig \\(:2\\)', 'd', '\\mid :2']] },
      c: { z: '|x - 1| = 5', w: [['zwei Fälle: \\(x - 1 = 5\\) oder \\(x - 1 = -5\\)', 'd'], ['Betragsstriche weglassen: \\(x - 1 = 5\\)', EINFALL]] },
      d: { z: 'x - 1 = 5' + ODER + 'x - 1 = -5', w: [['beidseitig \\(+1\\)', 'e', '\\mid +1'], ['beidseitig \\(-1\\)', '!Die Gegenoperation zu \\(-1\\) ist \\(+1\\).']] },
      e: { z: 'x = 6' + ODER + 'x = -4', L: [6, -4],
        Lfalsch: [[[6], 'Es fehlt die Lösung aus dem zweiten Fall.'], [[4, -6], 'Vorzeichen: Zu beiden Seiten \\(1\\) addieren: \\(5 + 1\\) und \\(-5 + 1\\).']],
        probe: '2 \\cdot |5| - 3 = 7;\\ \\ 2 \\cdot |-5| - 3 = 7' } } },
    { text: 'Löse \\(|4x + 2| = 0\\).', k: {
      a: { z: '|4x + 2| = 0', w: [['eine Bedingung: \\(4x + 2 = 0\\)', 'b'],
        ['zwei Fälle: \\(4x + 2 = 0\\) oder \\(4x - 2 = 0\\)', '!\\(+0\\) und \\(-0\\) sind dieselbe Zahl: Es gibt nur eine Bedingung, der Term im Betrag ist null.'],
        ['keine Lösung: Ein Betrag ist nie null', '!Ein Betrag ist nie <b>negativ</b> — null kann er sein: \\(|0| = 0\\).']] },
      b: { z: '4x + 2 = 0', w: [['beidseitig \\(-2\\)', 'c', '\\mid -2'], ['beidseitig \\(+2\\)', '!Die Gegenoperation zu \\(+2\\) ist \\(-2\\).']] },
      c: { z: '4x = -2', w: [['beidseitig \\(:4\\)', 'd', '\\mid :4'], ['beidseitig \\(-4\\)', '!\\(4x\\) heisst \\(4 \\cdot x\\): Die Gegenoperation ist \\(:4\\).']] },
      d: { z: 'x = -0.5', L: [-0.5],
        Lfalsch: [[[-0.5, 0.5], 'Prüf \\(0.5\\): \\(|2 + 2| = 4\\), nicht \\(0\\).'], [[-2], '\\(-2 : 4\\) ist nicht \\(-2\\).'], [[0.5], 'Vorzeichen: \\(-2 : 4\\) ist negativ.']],
        probe: '|4 \\cdot (-0.5) + 2| = |0| = 0' } } }
  ]);

  /* ---------- Kapitel 2: Fallunterscheidung mit Bedingung ----------
     Eine Aufgabe = Wechselstelle wählen → Fall 1 lösen → Kandidat gegen die Bedingung prüfen → Gleichung für Fall 2
     wählen → lösen → prüfen → Lösungsmenge. Startgleichungen sind nicht die des Clips (|x − 3| = 2x, |2x − 4| = x + 1). */
  function fall(o){
    var k = {}, ge = '\\geq ' + tz(o.w), lt = '\\lt ' + tz(o.w);
    function pruefKnoten(x, ok, bed, nach, probe){
      return { z: 'x = ' + texZahl(x), frage: 'Erfüllt der Kandidat die Bedingung \\(x ' + bed + '\\) seines Falls?',
        w: ok ? [['ja: \\(' + texZahl(x) + ' ' + bed + '\\) stimmt — Lösung', nach, '\\checkmark'],
                 ['nein: verwerfen', '!Vergleiche nochmals: \\(' + texZahl(x) + ' ' + bed + '\\) ist eine wahre Aussage.']]
               : [['nein: \\(' + texZahl(x) + ' ' + bed + '\\) ist falsch — verwerfen', nach, '\\text{verworfen}'],
                  ['ja: Lösung', '!\\(' + texZahl(x) + ' ' + bed + '\\) ist falsch. Mach die Probe: ' + probe]] };
    }
    k.a = { z: o.gl, frage: 'Wo wechselt der Term im Betrag sein Vorzeichen?', w: [['bei \\(x = ' + tz(o.w) + '\\)', 'b']].concat(o.wfalsch) };
    if (o.x1 == null) k.b = { z: '\\text{Fall 1 } (x ' + ge + '):\\quad ' + o.f1, frage: o.f1frage, w: o.f1wahl };
    else {
      k.b = { z: '\\text{Fall 1 } (x ' + ge + '):\\quad ' + o.f1, frage: 'Löse die Gleichung von Fall 1:',
        feld: { muster: '\\(x = \\) {x}', soll: { x: o.x1 }, nach: 'c', tipp: 'Noch nicht. Bring die \\(x\\)-Glieder auf eine Seite, die Zahlen auf die andere.' } };
      k.c = pruefKnoten(o.x1, o.ok1, ge, 'd', o.probe1);
    }
    k.d = { z: '\\text{Fall 2 } (x ' + lt + ')', frage: 'Im Fall 2 ist der Term im Betrag negativ. Wie heisst die Gleichung ohne Betragsstriche?',
      w: [['\\(' + o.f2 + '\\)', 'e'], ['\\(' + o.f2falsch + '\\)', '!Das Minus steht vor dem <b>ganzen</b> Term im Betrag — auch das zweite Glied wechselt das Vorzeichen.'],
          ['\\(' + o.f1 + '\\)', '!Das ist die Gleichung von Fall 1. Im Fall 2 ist der Term negativ: Der Betrag macht daraus die Gegenzahl.']] };
    k.e = { z: o.f2, frage: 'Löse die Gleichung von Fall 2:',
      feld: { muster: '\\(x = \\) {x}', soll: { x: o.x2 }, nach: 'f', tipp: 'Noch nicht. Bring die \\(x\\)-Glieder auf eine Seite, die Zahlen auf die andere.' } };
    k.f = pruefKnoten(o.x2, o.ok2, lt, 'g', o.probe2);
    k.g = { frage: 'Nur geprüfte Kandidaten sind Lösungen. Gib die Lösungsmenge an (leere Menge {}):', L: o.L, Lfalsch: o.Lfalsch, probe: o.probe };
    return { text: 'Löse \\(' + o.gl + '\\) mit Fallunterscheidung.', k: k };
  }
  umformerSim('sim2', [
    fall({ gl: '|x - 2| = 3x', w: 2,
      wfalsch: [['bei \\(x = 0\\)', '!Dort wird die rechte Seite null. Gefragt ist der Term im Betrag: Wann ist \\(x - 2 = 0\\)?'], ['bei \\(x = -2\\)', '!Setz ein: \\(-2 - 2 = -4\\), nicht \\(0\\).']],
      f1: 'x - 2 = 3x', x1: -1, ok1: false, probe1: 'links \\(|-1 - 2| = 3\\), rechts \\(3 \\cdot (-1) = -3\\).',
      f2: '-x + 2 = 3x', f2falsch: '-x - 2 = 3x', x2: 0.5, ok2: true,
      L: [0.5], Lfalsch: [[[-1, 0.5], 'Prüf \\(-1\\) in der Ausgangsgleichung: links \\(|-1 - 2| = 3\\), rechts \\(-3\\).'], [[-1], 'Du hast die Kandidaten vertauscht: Welcher hat seine Bedingung erfüllt?'], [[], 'Ein Kandidat hat seine Bedingung erfüllt.']],
      probe: '|0.5 - 2| = 1.5 = 3 \\cdot 0.5' }),
    fall({ gl: '|x + 4| = 2x - 1', w: -4,
      wfalsch: [['bei \\(x = 4\\)', '!Setz ein: \\(4 + 4 = 8\\), nicht \\(0\\).'], ['bei \\(x = 0.5\\)', '!Dort wird die rechte Seite null. Gefragt ist der Term im Betrag: Wann ist \\(x + 4 = 0\\)?']],
      f1: 'x + 4 = 2x - 1', x1: 5, ok1: true,
      f2: '-x - 4 = 2x - 1', f2falsch: '-x + 4 = 2x - 1', x2: -1, ok2: false, probe2: 'links \\(|-1 + 4| = 3\\), rechts \\(2 \\cdot (-1) - 1 = -3\\).',
      L: [5], Lfalsch: [[[-1, 5], 'Prüf \\(-1\\) in der Ausgangsgleichung: links \\(|-1 + 4| = 3\\), rechts \\(-3\\).'], [[-1], 'Du hast die Kandidaten vertauscht: Welcher hat seine Bedingung erfüllt?'], [[], 'Ein Kandidat hat seine Bedingung erfüllt.']],
      probe: '|5 + 4| = 9 = 2 \\cdot 5 - 1' }),
    fall({ gl: '|2x - 6| = x', w: 3,
      wfalsch: [['bei \\(x = 6\\)', '!Setz ein: \\(2 \\cdot 6 - 6 = 6\\), nicht \\(0\\).'], ['bei \\(x = 0\\)', '!Dort wird die rechte Seite null. Gefragt ist der Term im Betrag: Wann ist \\(2x - 6 = 0\\)?']],
      f1: '2x - 6 = x', x1: 6, ok1: true,
      f2: '-2x + 6 = x', f2falsch: '-2x - 6 = x', x2: 2, ok2: true,
      L: [2, 6], Lfalsch: [[[6], 'Auch der Kandidat aus Fall 2 hat seine Bedingung erfüllt.'], [[2], 'Auch der Kandidat aus Fall 1 hat seine Bedingung erfüllt.']],
      probe: '|4 - 6| = 2;\\ \\ |12 - 6| = 6' }),
    fall({ gl: '|x - 1| = x - 5', w: 1,
      wfalsch: [['bei \\(x = 5\\)', '!Dort wird die rechte Seite null. Gefragt ist der Term im Betrag: Wann ist \\(x - 1 = 0\\)?'], ['bei \\(x = -1\\)', '!Setz ein: \\(-1 - 1 = -2\\), nicht \\(0\\).']],
      f1: 'x - 1 = x - 5', x1: null, f1frage: 'Zieh beidseitig \\(x\\) ab. Was bleibt?',
      f1wahl: [['\\(-1 = -5\\): eine falsche Aussage — Fall 1 liefert keinen Kandidaten', 'd', '\\text{kein Kandidat}'],
               ['\\(x = 3\\)', '!Rechne nach: Zieh beidseitig \\(x\\) ab — bleibt überhaupt ein \\(x\\) übrig?'],
               ['jedes \\(x \\geq 1\\) ist Lösung', '!Das gälte bei einer wahren Aussage wie \\(-1 = -1\\). Hier bleibt \\(-1 = -5\\).']],
      f2: '-x + 1 = x - 5', f2falsch: '-x - 1 = x - 5', x2: 3, ok2: false, probe2: 'links \\(|3 - 1| = 2\\), rechts \\(3 - 5 = -2\\).',
      L: [], Lfalsch: [[[3], 'Prüf \\(3\\) in der Ausgangsgleichung: links \\(|3 - 1| = 2\\), rechts \\(-2\\).'], ['R', 'Kein Kandidat hat seine Bedingung erfüllt: Dann gibt es keine Lösung.']] })
  ]);

  /* ---------- Kapitel 3: Polynomgleichungen, Nullprodukt ----------
     Startgleichungen sind nicht die des Clips ((x + 1)(x − 2)(x² − 9) = 0, x³ = 49x, x³ − x² − 6x = 0). */
  var TEILEN = '!Teilen durch einen Term mit \\(x\\) setzt voraus, dass er nicht null ist — genau dort liegt aber eine Lösung. Sie ginge verloren. Klammere aus.';
  var UMWEG = '?Erlaubt, aber ein Umweg: Die Produktform ist genau das, was der Satz vom Nullprodukt braucht.';
  function zk(vor, p, q, nach){
    var w = Math.sqrt(p * p - 4 * q);
    return { muster: '\\(' + vor + '(x - \\) {m} \\()(x - \\) {n} \\() = 0\\)', nach: nach, beispiel: { m: (-p - w) / 2, n: (-p + w) / 2 },
      pruef: function(e){
        if (gl(e.m + e.n, -p) && gl(e.m * e.n, q)) return null;
        if (gl(e.m * e.n, q) && gl(e.m + e.n, p)) return 'Das Produkt stimmt, die Summe hat das falsche Vorzeichen. Die Lösungen haben die Summe \\(' + tz(-p) + '\\) und das Produkt \\(' + tz(q) + '\\).';
        if (gl(e.m + e.n, -p)) return 'Die Summe stimmt, das Produkt nicht: \\(' + tz(e.m) + ' \\cdot ' + klamT(e.n) + ' \\neq ' + tz(q) + '\\).';
        return 'Gesucht sind die Lösungen des quadratischen Faktors: Summe \\(' + tz(-p) + '\\), Produkt \\(' + tz(q) + '\\).';
      } };
  }
  umformerSim('sim3', [
    { text: 'Löse \\((x - 4)(x + 1)(2x - 3) = 0\\).', k: {
      a: { z: '(x - 4)(x + 1)(2x - 3) = 0', w: [['Nullprodukt: jeden Faktor einzeln null setzen', 'b'], ['ausmultiplizieren', UMWEG],
        ['beidseitig \\(: (x - 4)\\)', TEILEN]] },
      b: { z: 'x - 4 = 0' + ODER + 'x + 1 = 0' + ODER + '2x - 3 = 0', frage: 'Löse jede der drei Gleichungen:',
        w: [['\\(x = 4\\) oder \\(x = -1\\) oder \\(x = 1.5\\)', 'c'],
            ['\\(x = -4\\) oder \\(x = 1\\) oder \\(x = -1.5\\)', '!Vorzeichen: Setz \\(-4\\) in den ersten Faktor ein — wird er null?'],
            ['\\(x = 4\\) oder \\(x = -1\\) oder \\(x = 3\\)', '!\\(2x - 3 = 0\\) heisst \\(2x = 3\\). Teile noch durch \\(2\\).']] },
      c: { z: 'x = 4' + ODER + 'x = -1' + ODER + 'x = 1.5', L: [4, -1, 1.5],
        Lfalsch: [[[4, -1], 'Es fehlt die Lösung aus dem dritten Faktor.'], [[-4, 1, -1.5], 'Vorzeichen: Lies die Lösungen in der letzten Zeile ab.']] } } },
    { text: 'Löse \\((x + 2)(x^2 - 16)(x^2 + 9) = 0\\).', k: {
      a: { z: '(x + 2)(x^2 - 16)(x^2 + 9) = 0', w: [['Nullprodukt: jeden Faktor einzeln null setzen', 'b'], ['ausmultiplizieren', UMWEG]] },
      b: { z: 'x + 2 = 0' + ODER + 'x^2 - 16 = 0' + ODER + 'x^2 + 9 = 0', frage: 'Was liefert \\(x^2 + 9 = 0\\)?',
        w: [['nichts: \\(x^2 = -9\\) hat keine reelle Lösung', 'c'],
            ['\\(x = 3\\) oder \\(x = -3\\)', '!Probe: \\(3^2 + 9 = 18\\), nicht \\(0\\). Ein Quadrat ist nie negativ.'],
            ['dann hat die ganze Gleichung keine Lösung', '!Es genügt, dass <b>ein</b> Faktor null ist. Die anderen Faktoren liefern ihre Lösungen trotzdem.']] },
      c: { z: 'x = -2' + ODER + 'x^2 = 16', frage: 'Was liefert \\(x^2 = 16\\)?',
        w: [['\\(x = 4\\) oder \\(x = -4\\)', 'd'], ['nur \\(x = 4\\)', '!Auch \\((-4)^2 = 16\\).'], ['\\(x = 8\\) oder \\(x = -8\\)', '!Gesucht sind die Zahlen, deren Quadrat \\(16\\) ist — nicht die Hälfte von \\(16\\).']] },
      d: { z: 'x = -2' + ODER + 'x = 4' + ODER + 'x = -4', L: [-2, 4, -4],
        Lfalsch: [[[-2, 4], 'Es fehlt \\(-4\\): Auch \\((-4)^2 = 16\\).'], [[-4, 4], 'Es fehlt die Lösung aus dem Faktor \\(x + 2\\).'], [[-4, -3, -2, 3, 4], '\\(x^2 + 9\\) wird nie null: \\(3^2 + 9 = 18\\).']] } } },
    { text: 'Löse \\(x^3 = 4x^2\\).', k: {
      a: { z: 'x^3 = 4x^2', w: [['beidseitig \\(-4x^2\\)', 'b', '\\mid -4x^2'], ['beidseitig \\(: x^2\\)', TEILEN],
        ['dritte Wurzel ziehen', '!Rechts steht keine Zahl, sondern ein Term mit \\(x\\). Bring zuerst alles auf eine Seite.']] },
      b: { z: 'x^3 - 4x^2 = 0', w: [['\\(x^2\\) ausklammern', 'c'], ['\\(x\\) ausklammern', 'c1', '', 'Erlaubt — im Faktor \\(x^2 - 4x\\) steckt aber noch ein \\(x\\).'],
        ['beidseitig \\(: x^2\\)', TEILEN]] },
      c1: { z: 'x\\,(x^2 - 4x) = 0', w: [['nochmals \\(x\\) ausklammern', 'c']] },
      c: { z: 'x^2\\,(x - 4) = 0', w: [['Nullprodukt: \\(x^2 = 0\\) oder \\(x - 4 = 0\\)', 'd'], ['nur \\(x - 4 = 0\\)', '!Auch der Faktor \\(x^2\\) kann null werden.']] },
      d: { z: 'x = 0' + ODER + 'x = 4', L: [0, 4],
        Lfalsch: [[[4], 'Es fehlt \\(x = 0\\): \\(0^3 = 4 \\cdot 0^2\\).'], [[-4, 0], 'Vorzeichen: \\(x - 4 = 0\\) gibt \\(x = 4\\).']],
        probe: '0^3 = 4 \\cdot 0^2;\\ \\ 4^3 = 64 = 4 \\cdot 4^2' } } },
    { text: 'Löse \\(x^3 + 2x^2 - 15x = 0\\).', k: {
      a: { z: 'x^3 + 2x^2 - 15x = 0', w: [['\\(x\\) ausklammern', 'b'], ['beidseitig \\(: x\\)', TEILEN]] },
      b: { z: 'x\\,(x^2 + 2x - 15) = 0', frage: 'Zerlege den quadratischen Faktor mit dem Zweiklammersatz. In die Lücken gehören seine Lösungen:', feld: zk('x\\,', 2, -15, 'c') },
      c: { z: 'x\\,(x + 5)(x - 3) = 0', L: [0, -5, 3],
        Lfalsch: [[[-5, 3], 'Es fehlt \\(x = 0\\): Auch der Faktor \\(x\\) kann null sein.'], [[-3, 0, 5], 'Vorzeichen: \\(x + 5 = 0\\) gibt \\(x = -5\\).']] } } },
    { text: 'Löse \\(x\\,(x + 1)^2\\,(x^2 + x - 2) = 0\\).', k: {
      a: { z: 'x\\,(x + 1)^2\\,(x^2 + x - 2) = 0', frage: 'Der Faktor \\((x + 1)^2\\) steht im Quadrat. Welche Lösungen liefert er?',
        w: [['eine: \\(x = -1\\)', 'b'], ['zwei: \\(x = -1\\) und \\(x = 1\\)', '!Probe: \\((1 + 1)^2 = 4\\), nicht \\(0\\). Ein Quadrat ist nur null, wenn die Klammer null ist.'],
            ['keine: Ein Quadrat ist nie null', '!Ein Quadrat ist nie <b>negativ</b> — null wird es, wenn die Klammer null ist.']] },
      b: { z: 'x = 0' + ODER + 'x = -1' + ODER + 'x^2 + x - 2 = 0', frage: 'Zerlege den quadratischen Faktor mit dem Zweiklammersatz. In die Lücken gehören seine Lösungen:', feld: zk('', 1, -2, 'c') },
      c: { z: 'x = 0' + ODER + 'x = -1' + ODER + '(x + 2)(x - 1) = 0', L: [0, -1, -2, 1],
        Lfalsch: [[[-2, 1], 'Es fehlen die Lösungen aus den Faktoren \\(x\\) und \\((x + 1)^2\\).'], [[-2, -1, 1], 'Es fehlt \\(x = 0\\): Auch der Faktor \\(x\\) kann null sein.'], [[-1, 0, 2], 'Vorzeichen: \\(x + 2 = 0\\) gibt \\(x = -2\\).']] } } }
  ]);

  /* ---------- Kapitel 4: Testwert am Zahlenstrahl ----------
     Unterschied zur Animation «Toleranzband» der Themenseite (ein festes Band |d − 12| ≤ 0.05 mit V-Kurve): hier
     vier Ungleichungen, zwei lineare mit negativem Faktor vor x und zwei Betragsungleichungen. Der Testwert wandert,
     jede geprüfte Stelle bleibt grün (wahr) oder rot (falsch) stehen — die Lösungsmenge entsteht aus den Testwerten,
     nicht aus einer Formel. Die Leiste wählt die Ungleichung. Fenster −7 … 7 in halben Schritten (29 Stufen):
     Alle Grenzen (3; −3; −1.5 und 3.5; −5 und 1) liegen auf einer Stufe und im Bild. */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var svg = fig.querySelector(':scope > svg'), xr = fig.querySelector('input[data-p="x"]'), formel = fig.querySelector('[data-rolle="formel"]');
    var W = 520, X0 = 30, X1 = 490, YA = 72;
    function X(x){ return X0 + (x + 7) / 14 * (X1 - X0); }
    /* Das Bild wird in seiner echten Breite gezeichnet (280 … 520 px), nicht verkleinert: Am Handy blieben von den
       Zahlen sonst 6 px. */
    function breite(){ W = echteBreite(svg, 120); X1 = W - 30; }
    var FAM = {
      A: { txt: '4 − 3x > −5', li: function(x){ return 4 - 3 * x; }, re: function(){ return -5; }, rel: '>', lt: function(x){ return '4 − 3 · ' + kz(x); } },
      B: { txt: '2x − 3 ≥ 5x + 6', li: function(x){ return 2 * x - 3; }, re: function(x){ return 5 * x + 6; }, rel: '≥', lt: function(x){ return '2 · ' + kz(x) + ' − 3'; }, rt: function(x){ return '5 · ' + kz(x) + ' + 6'; } },
      C: { txt: '|x − 1| ≤ 2.5', li: function(x){ return Math.abs(x - 1); }, re: function(){ return 2.5; }, rel: '≤', lt: function(x){ return '|' + z(x) + ' − 1|'; } },
      D: { txt: '|x + 2| > 3', li: function(x){ return Math.abs(x + 2); }, re: function(){ return 3; }, rel: '>', lt: function(x){ return '|' + z(x) + ' + 2|'; } }
    };
    function kz(x){ return x < 0 ? '(' + z(x) + ')' : z(x); }
    function gilt(F, x){ var l = F.li(x), r = F.re(x); return F.rel === '>' ? l > r : F.rel === '≥' ? l >= r : F.rel === '≤' ? l <= r : l < r; }
    var fam = 'A', spur = {}, merk = { min: 0, max: 0, fest: false }, pruefen = function(){};
    /* fest: Der Regler ist losgelassen (change). Aufgaben mit einem Zielwert zählen erst dann — sonst löste sie schon
       das Durchziehen über den Wert. */
    function zust(){ var x = +xr.value; return { fam: fam, x: x, wahr: gilt(FAM[fam], x), min: merk.min, max: merk.max, fest: merk.fest, stufen: Object.keys(spur).length }; }
    function zeichnen(){
      var s = zust(), F = FAM[fam], x = s.x, i;
      spur[x] = s.wahr; merk.min = Math.min(merk.min, x); merk.max = Math.max(merk.max, x);
      xr.parentNode.querySelector('.sl-val').textContent = z(x);
      breite();
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      el(svg, 'line', { x1: X0 - 16, y1: YA, x2: X1 + 16, y2: YA, 'class': 'zs-achse' });
      el(svg, 'polygon', { points: (X1 + 24) + ',' + YA + ' ' + (X1 + 15) + ',' + (YA - 4) + ' ' + (X1 + 15) + ',' + (YA + 4), 'class': 'pfeil' });
      el(svg, 'text', { x: X1 + 22, y: YA - 8, 'text-anchor': 'end', 'class': 'achsname' }, 'x');
      for (i = -7; i <= 7; i++){
        el(svg, 'line', { x1: X(i), y1: YA - 4, x2: X(i), y2: YA + 4, 'class': 'zs-strich' });
        if (i % 2 === 0 || (W >= 420 && (i === -7 || i === 7))) el(svg, 'text', { x: X(i), y: YA + 19, 'text-anchor': 'middle', 'class': 'zs-zahl' }, z(i));
      }
      Object.keys(spur).forEach(function(k){ el(svg, 'circle', { cx: X(+k), cy: YA, r: 4.6, 'class': spur[k] ? 'zs-wahr' : 'zs-falsch' }); });
      el(svg, 'path', { d: 'M' + X(x) + ' ' + (YA - 9) + ' l-7 -13 h14 z', 'class': 'zs-zeiger' });
      el(svg, 'text', { x: Math.max(40, Math.min(W - 40, X(x))), y: YA - 28, 'text-anchor': 'middle', 'class': 'zs-zeiger-t' }, 'x = ' + z(x));
      el(svg, 'circle', { cx: X0 - 6, cy: 108, r: 4.6, 'class': 'zs-wahr' }); el(svg, 'text', { x: X0 + 4, y: 112, 'class': 'zs-legende' }, 'Aussage wahr');
      el(svg, 'circle', { cx: X0 + 114, cy: 108, r: 4.6, 'class': 'zs-falsch' }); el(svg, 'text', { x: X0 + 124, y: 112, 'class': 'zs-legende' }, 'Aussage falsch');
      var l = F.li(x), r = F.re(x);
      formel.innerHTML = sp('tx-blau', F.txt) + '<br>mit x = ' + z(x) + ': links ' + F.lt(x) + ' = ' + z(l) + ', rechts ' + (F.rt ? F.rt(x) + ' = ' : '') + z(r)
        + '<br>' + z(l) + ' ' + F.rel + ' ' + z(r) + ' ist ' + (s.wahr ? sp('tx-gruen', '<b>wahr</b>') : sp('tx-rot', '<b>falsch</b>'));
      pruefen();
    }
    xr.addEventListener('input', function(){ merk.fest = false; zeichnen(); });
    window.addEventListener('resize', function(){ if (echteBreite(svg, 120, true) !== W) zeichnen(); });
    /* Erst wenn der Wert kurz stehen bleibt: Mit den Pfeiltasten löst jeder Schritt ein «change» aus — ohne die Wartezeit
       gälte ein Zielwert schon beim Vorbeigehen. */
    var warte = null;
    xr.addEventListener('change', function(){ var v = xr.value; clearTimeout(warte);
      warte = setTimeout(function(){ if (xr.value === v){ merk.fest = true; zeichnen(); } }, 400); });
    function setze(f){ return function(){ fam = f; }; }
    var sim = { zustand: zust, zeichnen: zeichnen,
      aufraeumen: function(){ for (var k in spur) delete spur[k]; merk.min = 0; merk.max = 0; merk.fest = false; } };
    function ganz(s){ return s.min <= -7 && s.max >= 7 && s.stufen >= 20; }   // nicht nur die zwei Enden antippen: mindestens 20 der 29 Stufen
    var AUFG = [
      { text: 'Ungleichung \\(4 - 3x \\gt -5\\): Zieh den Testwert über den ganzen Bereich. Wo ist die Aussage wahr?', setup: setze('A'), ok: ganz,
        aufl: 'Wahr ist sie für alle \\(x \\lt 3\\) — obwohl in der Ungleichung «\\(\\gt\\)» steht: Beim Teilen durch \\(-3\\) dreht das Zeichen.' },
      { text: 'Stell die grösste <b>ganze</b> Zahl ein, die \\(4 - 3x \\gt -5\\) erfüllt.', setup: setze('A'), ok: function(s){ return s.fest && s.x === 2; },
        aufl: 'Bei \\(3\\) sind beide Seiten gleich: \\(3\\) gehört nicht mehr dazu, \\(\\mathbb{L} = \\,]{-\\infty};\\ 3[\\).' },
      { text: '\\(2x - 3 \\geq 5x + 6\\): Stell die grösste Zahl ein, die die Ungleichung erfüllt.', setup: setze('B'), ok: function(s){ return s.fest && s.x === -3; },
        aufl: 'Umgeformt: \\(-3x \\geq 9\\), also \\(x \\leq -3\\). Bei \\(-3\\) sind beide Seiten gleich, und «\\(\\geq\\)» lässt das zu: \\(\\mathbb{L} = \\,]{-\\infty};\\ {-}3]\\).' },
      { text: '\\(|x - 1| \\leq 2.5\\): Stell den <b>linken</b> Rand der Lösungsmenge ein.', setup: setze('C'), ok: function(s){ return s.fest && s.x === -1.5; },
        aufl: '\\(\\mathbb{L} = [-1.5;\\ 3.5]\\): alle Zahlen, die von \\(1\\) höchstens \\(2.5\\) entfernt sind.' },
      { text: '\\(|x + 2| \\gt 3\\): Stell eine Lösung ein, die <b>kleiner</b> als \\(-2\\) ist.', setup: setze('D'), ok: function(s){ return s.fest && s.x < -5; },
        aufl: 'Links von \\(-5\\) ist der Abstand zu \\(-2\\) grösser als \\(3\\). Bei \\(-5\\) selbst ist er genau \\(3\\) — das genügt nicht.' },
      { text: 'Zieh nun über den ganzen Bereich: Aus wie vielen Stücken besteht die Lösungsmenge von \\(|x + 2| \\gt 3\\)?', setup: setze('D'), ok: ganz,
        aufl: 'Aus zwei: \\(\\mathbb{L} = \\,]{-\\infty};\\ {-}5[\\ \\cup\\ ]1;\\ {+\\infty}[\\).' }
    ];
    fig.__sim4 = { aufgaben: AUFG, zustand: zust };
    pruefen = Leiste(fig, AUFG, sim);
    zeichnen();
  })();

  /* ---------- Zahlenstrahl mit Intervallklammern (Kapitel 5 und Aufgabe 4f) ----------
     Die Klammer am Strahl ist dieselbe wie in der Schreibweise (STYLEGUIDE §2.7): Sie öffnet zur Menge hin, wenn die
     Grenze dazugehört, und von ihr weg, wenn nicht. */
  function klammer(svg, x, y, oeffnetRechts){
    var d = oeffnetRechts ? 5 : -5;
    el(svg, 'path', { d: 'M' + (x + d) + ' ' + (y - 9) + ' H' + x + ' V' + (y + 9) + ' H' + (x + d), 'class': 'zs-klammer' });
  }
  /* stuecke: [[a, b, linksDabei, rechtsDabei], …] mit ±Infinity; loecher: einzelne ausgeschlossene Stellen. */
  function mengeZeichnen(svg, X, y, xa, xb, stuecke, loecher){
    stuecke.forEach(function(s){
      var a = Math.max(s[0], xa), b = Math.min(s[1], xb);
      el(svg, 'line', { x1: X(a), y1: y, x2: X(b), y2: y, 'class': 'zs-menge' });
      if (isFinite(s[0])) klammer(svg, X(s[0]), y, !!s[2]);
      if (isFinite(s[1])) klammer(svg, X(s[1]), y, !s[3]);
    });
    (loecher || []).forEach(function(v){ el(svg, 'circle', { cx: X(v), cy: y, r: 4.5, 'class': 'zs-loch' }); });
  }
  document.querySelectorAll('svg.strahl').forEach(function(svg){
    var a = +svg.dataset.von, b = +svg.dataset.bis, xa = a - 3, xb = b + 3;
    svg.setAttribute('viewBox', '0 0 300 60');
    function X(x){ return 14 + (x - xa) / (xb - xa) * 266; }
    el(svg, 'line', { x1: 6, y1: 28, x2: 290, y2: 28, 'class': 'zs-achse' });
    el(svg, 'polygon', { points: '296,28 288,24 288,32', 'class': 'pfeil' });
    for (var i = Math.ceil(xa); i <= xb; i++) el(svg, 'line', { x1: X(i), y1: 25, x2: X(i), y2: 31, 'class': 'zs-strich' });
    svg.dataset.zahlen.split(',').forEach(function(t){ el(svg, 'text', { x: X(+t), y: 50, 'text-anchor': 'middle', 'class': 'zs-zahl' }, z(+t)); });
    mengeZeichnen(svg, X, 28, xa, xb, [[a, b, svg.dataset.links === 'zu', svg.dataset.rechts === 'zu']]);
  });

  /* ---------- Kapitel 5: Vorzeichentabelle zum Ausfüllen ----------
     Unterschied zum «Vorzeichentabellen-Labor» der Themenseite (zwei verschiebbare Nullstellen, die Tabelle füllt sich
     selbst): Hier füllen die Lernenden jede Zelle selbst, wählen die Lösungsmenge samt Klammern und sehen sie erst
     danach am Zahlenstrahl. Dazu drei Faktoren, ein Faktor im Quadrat und zwei Bruchungleichungen — eine davon muss
     zuerst auf «… ≤ 0» gebracht werden. */
  var IU = ']{-\\infty};\\ ', IO = ';\\ {+\\infty}[', VER = '\\ \\cup\\ ';
  var VZ = [
    { text: 'Fülle die Vorzeichentabelle aus und löse \\((x + 1)(x - 3) \\lt 0\\).', ungl: '(x + 1)(x - 3) \\lt 0', name: 'Produkt',
      fakt: [['x + 1', function(x){ return x + 1; }], ['x - 3', function(x){ return x - 3; }]], st: [-1, 3],
      wahl: [[']{-1};\\ 3[', true], ['[-1;\\ 3]', 'Bei \\(-1\\) und \\(3\\) ist das Produkt \\(0\\) — und \\(0 \\lt 0\\) ist falsch.'],
             [IU + '{-}1[' + VER + ']3' + IO, 'In diesen Abschnitten steht in deiner Tabelle ein Plus. Gesucht ist «\\(\\lt 0\\)».']],
      menge: [[-1, 3, false, false]] },
    { text: 'Löse \\(x^2 \\geq 4x\\).', ungl: 'x^2 \\geq 4x', name: 'Produkt',
      vor: { frage: 'Wie beginnst du?', w: [['alles auf eine Seite, dann \\(x\\) ausklammern', true],
        ['beidseitig \\(: x\\)', 'Das Vorzeichen von \\(x\\) ist unbekannt: Für negative \\(x\\) müsste das Zeichen drehen — und durch \\(0\\) darf man gar nicht teilen.'],
        ['Wurzel ziehen: \\(x \\geq 2\\sqrt{x}\\)', 'Das führt weg vom Ziel. Bring alles auf eine Seite und schreib die linke Seite als Produkt.']],
        dann: 'x\\,(x - 4) \\geq 0' },
      fakt: [['x', function(x){ return x; }], ['x - 4', function(x){ return x - 4; }]], st: [0, 4],
      wahl: [[IU + '0]' + VER + '[4' + IO, true], ['[4' + IO, 'Das käme beim Teilen durch \\(x\\) heraus. Prüf \\(x = -1\\): \\(1 \\geq -4\\) stimmt.'],
             ['[0;\\ 4]', 'In diesem Abschnitt steht in deiner Tabelle ein Minus. Gesucht ist «\\(\\geq 0\\)».'],
             [IU + '0[' + VER + ']4' + IO, 'Bei \\(0\\) und \\(4\\) ist das Produkt \\(0\\) — und \\(0 \\geq 0\\) stimmt.']],
      menge: [[-Infinity, 0, false, true], [4, Infinity, true, false]] },
    { text: 'Löse \\((x + 3)(x + 1)(x - 2) \\leq 0\\).', ungl: '(x + 3)(x + 1)(x - 2) \\leq 0', name: 'Produkt',
      fakt: [['x + 3', function(x){ return x + 3; }], ['x + 1', function(x){ return x + 1; }], ['x - 2', function(x){ return x - 2; }]], st: [-3, -1, 2],
      wahl: [[IU + '{-}3]' + VER + '[-1;\\ 2]', true], ['[-3;\\ {-}1]' + VER + '[2' + IO, 'In diesen Abschnitten steht in deiner Tabelle ein Plus. Gesucht ist «\\(\\leq 0\\)».'],
             [IU + '{-}3[' + VER + ']{-1};\\ 2[', 'An den Nullstellen ist das Produkt \\(0\\) — und \\(0 \\leq 0\\) stimmt.']],
      menge: [[-Infinity, -3, false, true], [-1, 2, true, true]] },
    { text: 'Löse \\((x - 2)^2\\,(x + 1) \\gt 0\\). Achte auf den Faktor im Quadrat.', ungl: '(x - 2)^2\\,(x + 1) \\gt 0', name: 'Produkt',
      fakt: [['x + 1', function(x){ return x + 1; }], ['(x - 2)^2', function(x){ return (x - 2) * (x - 2); }]], st: [-1, 2],
      wahl: [[']{-1};\\ 2[' + VER + ']2' + IO, true], [']{-1}' + IO, 'Bei \\(x = 2\\) ist das Produkt \\(0\\) — und \\(0 \\gt 0\\) ist falsch.'],
             [']{-1};\\ 2[', 'Sieh in deine Tabelle: Auch rechts von \\(2\\) steht ein Plus.'],
             [IU + '{-}1[' + VER + ']2' + IO, 'Links von \\(-1\\) steht in deiner Tabelle ein Minus.']],
      menge: [[-1, Infinity, false, false]], loch: [2] },
    { text: 'Löse \\(\\dfrac{x - 3}{x + 2} \\leq 0\\). Der Bruch hat das Vorzeichen von Zähler mal Nenner.', ungl: '\\dfrac{x - 3}{x + 2} \\leq 0', name: 'Bruch',
      fakt: [['x + 2', function(x){ return x + 2; }], ['x - 3', function(x){ return x - 3; }]], st: [-2, 3],
      wahl: [[']{-2};\\ 3]', true], ['[-2;\\ 3]', 'Bei \\(x = -2\\) ist der Nenner null: Der Bruch ist dort nicht definiert.'],
             [']{-2};\\ 3[', 'Bei \\(x = 3\\) ist der Zähler null, der Bruch also \\(0\\) — und \\(0 \\leq 0\\) stimmt.'],
             [IU + '{-}2[' + VER + '[3' + IO, 'In diesen Abschnitten steht in deiner Tabelle ein Plus. Gesucht ist «\\(\\leq 0\\)».']],
      menge: [[-2, 3, false, true]], loch: [-2] },
    { text: 'Löse \\(\\dfrac{x + 3}{x - 1} \\leq 2\\).', ungl: '\\dfrac{x + 3}{x - 1} \\leq 2', name: 'Bruch',
      vor: { frage: 'Rechts steht nicht \\(0\\). Wie beginnst du?', w: [['beidseitig \\(-2\\), dann links auf einen Bruch bringen', true],
        ['beidseitig mal \\((x - 1)\\)', 'Das Vorzeichen von \\(x - 1\\) ist unbekannt: Für \\(x \\lt 1\\) müsste das Zeichen drehen, für \\(x \\gt 1\\) nicht.'],
        ['nur den Zähler ansehen: \\(x + 3 \\leq 2\\)', 'Der Nenner zählt mit: Bei \\(x = 0\\) ist der Zähler \\(3\\), der Bruch aber \\(-3\\).']],
        dann: '\\dfrac{x + 3 - 2\\,(x - 1)}{x - 1} \\leq 0 \\;\\Rightarrow\\; \\dfrac{5 - x}{x - 1} \\leq 0' },
      fakt: [['x - 1', function(x){ return x - 1; }], ['5 - x', function(x){ return 5 - x; }]], st: [1, 5],
      wahl: [[IU + '1[' + VER + '[5' + IO, true], ['[5' + IO, 'Das käme bei «mal \\((x - 1)\\)» heraus. Prüf \\(x = 0\\): \\(\\tfrac{3}{-1} = -3 \\leq 2\\) stimmt.'],
             [IU + '1]' + VER + '[5' + IO, 'Bei \\(x = 1\\) ist der Nenner null: Der Bruch ist dort nicht definiert.'],
             [']1;\\ 5]', 'In diesem Abschnitt steht in deiner Tabelle ein Plus. Gesucht ist «\\(\\leq 0\\)».']],
      menge: [[-Infinity, 1, false, false], [5, Infinity, true, false]], loch: [1] }
  ];
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var ungl = fig.querySelector('.vz-ungl'), tab = fig.querySelector('.vz-tabelle'), wahl = fig.querySelector('.vz-wahl'),
        rueck = fig.querySelector('.vz-rueck'), svg = fig.querySelector(':scope > svg');
    var A = null, nr = -1, phase = '', zellen = [], pruefen = function(){};
    function meldung(cls, html){ rueck.className = 'uf-rueck vz-rueck ' + cls; rueck.innerHTML = html; setzen(rueck); }
    function mitten(){ var s = A.st, m = [s[0] - 1]; for (var i = 1; i < s.length; i++) m.push((s[i - 1] + s[i]) / 2); m.push(s[s.length - 1] + 1); return m; }
    function kopf(j){ var s = A.st; return j === 0 ? 'x \\lt ' + tz(s[0]) : j === s.length ? 'x \\gt ' + tz(s[j - 1]) : tz(s[j - 1]) + ' \\lt x \\lt ' + tz(s[j]); }
    function soll(i, j){ var x = mitten()[j], v;
      if (i < A.fakt.length) v = A.fakt[i][1](x); else { v = 1; A.fakt.forEach(function(f){ v *= f[1](x); }); }
      return v > 0 ? '+' : '−'; }
    function strahl(){
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      if (!A) return;
      var xa = A.st[0] - 3, xb = A.st[A.st.length - 1] + 3, y = 46, W = echteBreite(svg, 78);
      function X(x){ return 30 + (x - xa) / (xb - xa) * (W - 60); }
      el(svg, 'line', { x1: 14, y1: y, x2: W - 14, y2: y, 'class': 'zs-achse' });
      el(svg, 'polygon', { points: (W - 6) + ',' + y + ' ' + (W - 15) + ',' + (y - 4) + ' ' + (W - 15) + ',' + (y + 4), 'class': 'pfeil' });
      el(svg, 'text', { x: W - 8, y: y - 8, 'text-anchor': 'end', 'class': 'achsname' }, 'x');
      for (var i = Math.ceil(xa); i <= xb; i++) el(svg, 'line', { x1: X(i), y1: y - 3, x2: X(i), y2: y + 3, 'class': 'zs-strich' });
      A.st.forEach(function(s){ el(svg, 'line', { x1: X(s), y1: y - 7, x2: X(s), y2: y + 7, 'class': 'zs-achse' });
        el(svg, 'text', { x: X(s), y: y + 24, 'text-anchor': 'middle', 'class': 'zs-zahl' }, z(s)); });
      if (phase === 'wahl' || phase === 'fertig'){
        var m = mitten(), n = A.fakt.length;
        m.forEach(function(x, j){ var xm = j === 0 ? (X(xa) + X(A.st[0])) / 2 : j === A.st.length ? (X(A.st[j - 1]) + X(xb)) / 2 : X(x);
          el(svg, 'text', { x: xm, y: y - 18, 'text-anchor': 'middle', 'class': 'zs-vz' }, soll(n, j)); });
      }
      if (phase === 'fertig') mengeZeichnen(svg, X, y, xa, xb, A.menge, A.loch);
    }
    window.addEventListener('resize', strahl);
    function zeigeUngl(){
      ungl.innerHTML = A ? '\\(' + A.ungl + '\\)' + (A.vor && phase !== 'vor' ? '<br>\\(' + A.vor.dann + '\\)' : '') : '';
      setzen(ungl);
    }
    function tabelle(){
      var n = A.fakt.length, m = A.st.length + 1, h = '<table><tr><th></th>', i, j;
      for (j = 0; j < m; j++) h += '<th>\\(' + kopf(j) + '\\)</th>';
      h += '</tr>';
      for (i = 0; i <= n; i++){
        h += '<tr' + (i === n ? ' class="vz-prod"' : '') + '><td class="vz-faktor">' + (i < n ? '\\(' + A.fakt[i][0] + '\\)' : A.name) + '</td>';
        for (j = 0; j < m; j++) h += '<td><button type="button" class="vz-zelle" data-i="' + i + '" data-j="' + j + '" aria-label="Vorzeichen, Zeile ' + (i + 1) + ', Spalte ' + (j + 1) + '">?</button></td>';
        h += '</tr>';
      }
      tab.innerHTML = h + '</table>';
      zellen = Array.prototype.slice.call(tab.querySelectorAll('.vz-zelle'));
      zellen.forEach(function(b){ b.addEventListener('click', function(){
        b.textContent = b.textContent === '+' ? '−' : '+'; b.classList.remove('falsch'); }); });
      setzen(tab);
    }
    function schritt(){
      zeigeUngl(); strahl();
      if (!A){ tab.innerHTML = ''; wahl.innerHTML = ''; return; }
      if (phase === 'vor'){
        tab.innerHTML = '';
        wahl.innerHTML = '<p class="vz-frage">' + A.vor.frage + '</p>' + gemischt(A.vor.w, A.ungl).map(function(j){ return '<button type="button" class="uf-knopf" data-j="' + j + '">' + A.vor.w[j][0] + '</button>'; }).join('');
        wahl.querySelectorAll('.uf-knopf').forEach(function(b){ b.addEventListener('click', function(){
          var o = A.vor.w[+b.dataset.j];
          if (o[1] === true){ phase = 'tabelle'; meldung('', ''); tabelle(); schritt(); } else meldung('falsch', o[1]); }); });
      } else if (phase === 'tabelle'){
        wahl.innerHTML = '<p class="vz-frage">Tippe jedes Feld an, bis das richtige Vorzeichen dasteht. Die letzte Zeile folgt aus den Zeilen darüber.</p><button type="button" class="uf-pruefen vz-pruefen">Tabelle prüfen</button>';
        wahl.querySelector('.vz-pruefen').addEventListener('click', tabPruefen);
      } else if (phase === 'wahl'){
        wahl.innerHTML = '<p class="vz-frage">Die Tabelle stimmt. Welche Lösungsmenge gehört dazu? Achte auf die Klammern.</p>' + reihum(gemischt(A.wahl, A.ungl + 'L'), A.wahl, nr).map(function(j){ return '<button type="button" class="uf-knopf" data-j="' + j + '">\\(' + A.wahl[j][0] + '\\)</button>'; }).join('');
        wahl.querySelectorAll('.uf-knopf').forEach(function(b){ b.addEventListener('click', function(){
          var o = A.wahl[+b.dataset.j];
          if (o[1] === true){ phase = 'fertig'; meldung('richtig', '✓ Richtig.'); schritt(); pruefen(); } else meldung('falsch', o[1]); }); });
      } else {
        var r = A.wahl.filter(function(o){ return o[1] === true; })[0];
        wahl.innerHTML = '<div class="uf-loesung">\\(\\mathbb{L} = \\,' + r[0] + '\\)</div>';
      }
      setzen(wahl);
    }
    function tabPruefen(){
      var leer = false, erst = null;
      zellen.forEach(function(b){
        var i = +b.dataset.i, j = +b.dataset.j, gut = b.textContent === soll(i, j);
        if (b.textContent === '?') leer = true;
        b.classList.toggle('falsch', !gut && b.textContent !== '?');
        if (!gut && b.textContent !== '?' && !erst) erst = [i, j];
      });
      if (leer) return meldung('hinweis', 'Fülle alle Felder aus: Tippen wechselt zwischen \\(+\\) und \\(-\\).');
      if (!erst){
        zellen.forEach(function(b){ b.disabled = true; b.classList.add('gut'); });
        phase = 'wahl'; meldung('', ''); schritt(); return;
      }
      var n = A.fakt.length, tv = mitten()[erst[1]];
      if (erst[0] < n) meldung('falsch', 'Rot markiert: Prüf \\(' + A.fakt[erst[0]][0] + '\\) mit einem Testwert aus dem Abschnitt, zum Beispiel \\(x = ' + tz(tv) + '\\).');
      else meldung('falsch', 'Die Zeilen der Faktoren stimmen. Das Vorzeichen in der letzten Zeile folgt aus der Spalte darüber: Zähl die Minuszeichen.');
    }
    function laden(a){ A = a; nr++; phase = a.vor ? 'vor' : 'tabelle'; meldung('', ''); if (phase === 'tabelle') tabelle(); schritt(); }
    var sim = { zustand: function(){ return { fertig: phase === 'fertig', aufgabe: A, phase: phase }; },
      aufraeumen: function(){}, ende: function(){ A = null; phase = ''; meldung('', ''); schritt(); } };
    fig.__vz = { aufgaben: VZ, soll: soll, zustand: sim.zustand };
    pruefen = Leiste(fig, VZ.map(function(a){ return { text: a.text, setup: function(){ laden(a); }, ok: function(s){ return s.fertig && s.aufgabe === a; } }; }), sim);
  })();

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function ohne0(a, b){ var v = 0; while (v === 0) v = zufallG(a, b); return v; }
    /* Terme in LaTeX ohne «1x» und «+ −». */
    function glied(c, v, erst){
      if (c === 0) return '';
      var s = Math.abs(c) === 1 && v ? '' : String(Math.abs(c));
      return (c < 0 ? (erst ? '-' : ' - ') : (erst ? '' : ' + ')) + s + v;
    }
    function lin(m, q){ var t = glied(m, 'x', true); t += glied(q, '', !t); return t || '0'; }
    function kub(a, b, c){ var t = glied(a, 'x^3', true); t += glied(b, 'x^2', !t); t += glied(c, 'x', !t); return t || '0'; }
    function quad(a, b, c){ var t = glied(a, 'x^2', true); t += glied(b, 'x', !t); t += glied(c, '', !t); return t || '0'; }
    function zx(v){ return v === 0 ? 'x' : 'x ' + (v < 0 ? '+ ' + tz(-v) : '- ' + tz(v)); }      // x − v
    function fk(v){ return v === 0 ? 'x' : '(' + zx(v) + ')'; }                                    // Faktor (x − v) bzw. x
    function sortiert(l){ return l.slice().sort(function(a, b){ return a - b; }); }
    function eind(l){ var w = []; l.forEach(function(v){ if (!w.some(function(u){ return gl(u, v); })) w.push(v); }); return w; }
    function zText(v){
      for (var d of [1, 3, 6]){ var n = Math.round(v * d); if (gl(v * d, n)) return d === 1 ? String(n) : (d === 6 && n % 2 === 0 ? (n / 2) + '/3' : n + '/' + d); }
      return String(Math.round(v * 1000) / 1000);
    }
    function mText(L){ return L === 'R' ? 'R' : '{' + L.map(zText).join('; ') + '}'; }
    function mengeOk(e){ var m = menge(e); return m.kaputt ? null : m; }
    var MENGE = 'Lösungsmenge wie <code>{-2; 3}</code> oder <code>{}</code>.';
    function teil(m, L){ return !m.alle && m.werte.length < L.length && m.werte.every(function(w){ return L.some(function(v){ return gl(v, w); }); }); }
    function ivTex(a, b, lz, rz){ return (lz ? '[' : ']') + '{' + tz(a) + '};\\ {' + tz(b) + '}' + (rz ? ']' : '['); }
    function aussenTex(a, b, zu){ return ']{-\\infty};\\ ' + '{' + tz(a) + '}' + (zu ? ']' : '[') + '\\ \\cup\\ ' + (zu ? '[' : ']') + '{' + tz(b) + '}' + ';\\ {+\\infty}['; }
    var RELTEX = { '<': '\\lt', '≤': '\\leq', '>': '\\gt', '≥': '\\geq' };
    var DREH = { '<': '>', '≤': '≥', '>': '<', '≥': '≤' };
    var STRIKT = { '<': '≤', '≤': '<', '>': '≥', '≥': '>' };
    var RELWAHL = '&lt;|≤|&gt;|≥';

    /* Feste Aufgaben, die keine Zufallsübung treffen darf (HOWTO §15). Die Liste schreibt feste.py aus seiner
       Tabelle aller festen Aufgaben (Seite, Simulationen, Clips, Vortest, Gesamttest, Themenseite) — nicht von Hand
       ändern; pruefe_sperre.mjs weist mit 20 000 Würfen je Typ nach, dass keine fällt. Jeder Typ nennt seinen
       Schlüssel in derselben Normalform (schl). */
    /*FESTE:ANFANG*/
    var FESTE = [
      'BU|-1.5|≤|2.5', 'BU|-1|<|2', 'BU|-1|>|4', 'BU|-1|≥|2', 'BU|-2|<|6', 'BU|-2|>|3',
      'BU|-3|<|5', 'BU|0|>|4', 'BU|10|≤|0.2', 'BU|1|≤|2.5', 'BU|1|≤|3', 'BU|1|≥|4',
      'BU|20|≤|15', 'BU|25|≤|0.4', 'BU|25|≤|0.8', 'BU|2|>|3', 'BU|2|≤|3', 'BU|2|≤|4',
      'BU|30|<|20', 'BU|3|≤|2', 'B|-0.5|0', 'B|-0.5|3.5', 'B|-1|4', 'B|-2|3.5',
      'B|-2|6', 'B|-2|9', 'B|-3|2', 'B|-3|4', 'B|-4|-2', 'B|-4|1.5',
      'B|-4|6', 'B|0|-1', 'B|0|-3', 'B|0|7', 'B|1.5|4.5', 'B|1|2',
      'B|1|4', 'B|1|5', 'B|2.5|-1.5', 'B|2.5|3.5', 'B|2|-3', 'B|2|3',
      'B|2|4', 'B|2|5', 'B|3|0', 'B|3|4', 'B|3|5', 'B|3|8',
      'B|4|3', 'B|4|7', 'B|6|2', 'F|1|-1|1|-5', 'F|1|-2|3|0', 'F|1|-3|2|0',
      'F|1|-4|2|1', 'F|1|-4|3|0', 'F|1|-7|3|3', 'F|1|0|1|-2', 'F|1|1|2|-4', 'F|1|4|2|-1',
      'F|1|5|3|-1', 'F|1|8|2|1', 'F|2|-2|1|2', 'F|2|-4|1|1', 'F|2|-6|1|0', 'F|3|-3|1|5',
      'F|3|3|1|7', 'P|-0.333333,2', 'P|-1,1.5,4', 'P|-1,2', 'P|-1,2,5', 'P|-2,-1,0,1',
      'P|-2,0,2', 'P|-2,0,3', 'P|-2,0,5', 'P|-2,1,4', 'P|-2,2', 'P|-3,-1,2',
      'P|-3,-1,2,3', 'P|-3,0,3', 'P|-3,0,5', 'P|-3,1', 'P|-3,1,4', 'P|-3,2',
      'P|-3,3', 'P|-4,-1.5,6', 'P|-4,-2,4', 'P|-4,0,4', 'P|-4,1,6', 'P|-5,0,2',
      'P|-5,0,3', 'P|-5,0,5', 'P|-6', 'P|-6,-2,0', 'P|-6,0,2', 'P|-7,-2.5,7',
      'P|-7,0,2', 'P|-7,0,5', 'P|-7,0,7', 'P|-7,2', 'P|-7,7', 'P|-8,-3,7',
      'P|0,2,6', 'P|0,4', 'P|0,5', 'P|1,3', 'P|4', 'P|6',
      'U|-1|-1|<|0|-2', 'U|-1|-3|≥|0|-2', 'U|-1|7|≥|0|2', 'U|-2|-1|>|0|-7', 'U|-2|2|>|-5|-7', 'U|-2|3|≤|-5|-6',
      'U|-2|5|<|0|11', 'U|-3|-2|≥|0|-14', 'U|-3|2|≥|0|-10', 'U|-3|4|>|0|-5', 'U|-3|4|≤|0|19', 'U|-3|8|≤|0|20',
      'U|-4|7|≥|0|-5', 'U|-4|7|≥|0|19', 'VB|-1|2|≥', 'VB|-5|2|≤', 'VB|1|-1|>', 'VB|1|-3|≥',
      'VB|3|-2|≤', 'VB|5|-2|≥', 'VB|5|1|≥', 'VB|7|4|>', 'VB|8|3|≤', 'V|-1|3|<',
      'V|-1|3|>', 'V|-1|3|≤', 'V|-1|4|<', 'V|-1|4|>', 'V|-2|1|<', 'V|-2|1|>',
      'V|-2|2|>', 'V|-2|5|≥', 'V|-3|1|<', 'V|-3|2|≥', 'V|-3|3|≥', 'V|-4|1|<',
      'V|-4|2|<', 'V|-5|3|<', 'V|0|4|≥', 'Z|-1^2,4^1', 'Z|-2^1,1^1,4^1', 'Z|-2^1,4^2',
      'Z|-3^1,-1^1,2^1', 'Z|-3^1,1^1,4^1', 'Z|-3^1,2^1,4^1', 'Z|-4^1,1^1,6^1', 'Z|-6^1,0^1,1^1'
    ];
    /*FESTE:ENDE*/
    function gesperrt(T, A){ var s = T.sperr(A); return (Array.isArray(s) ? s : [s]).some(function(k){ return FESTE.indexOf(k) >= 0; }); }
    /* Normalform |a·x + b| mit a > 0 (|−T| = |T|). */
    function bKern(a, b){ return a < 0 ? (-a) + '|' + (-b) : a + '|' + b; }

    /* Fallunterscheidung |m·x − m·w| = a·x + b mit ganzzahligen Kandidaten: x1 aus Fall 1 (x ≥ w), x2 aus Fall 2 (x < w).
       Steile Gerade (m = 1, |a| ≥ 2): immer genau eine Lösung. Flache Gerade (m > |a|): zwei oder keine. Das Ziel wird
       zuerst gewürfelt, damit zwei, eine und keine Lösung gleich oft vorkommen (Prüfung M4). */
    function fallNeu(){
      var ziel = zufallG(0, 2);                                               // einmal würfeln, dann suchen — sonst gewänne «eine Lösung», weil sie leichter zu finden ist
      for (;;){
        var m, a, w = ohne0(-5, 6), b = ohne0(-12, 12);
        if (ziel === 1){ m = 1; a = zufall([2, 3, -2, -3]); }
        else { m = zufall([2, 3]); a = m === 2 ? zufall([1, -1]) : zufall([1, -1, 2, -2]); }
        var x1 = (b + m * w) / (m - a), x2 = (m * w - b) / (m + a);
        if (!gl(x1, Math.round(x1)) || !gl(x2, Math.round(x2))) continue;
        x1 = Math.round(x1); x2 = Math.round(x2);
        if (x1 === x2 || x1 === w || x2 === w || Math.abs(x1) > 12 || Math.abs(x2) > 12) continue;
        var ok1 = x1 >= w, ok2 = x2 < w, L = [];
        if (ok2) L.push(x2); if (ok1) L.push(x1);
        if (L.length !== ziel) continue;
        var xm = (-m * w - b) / (a + m);                                     // Fehler «Minus nur vor dem ersten Glied»
        if (gl(xm, x1) || gl(xm, x2)) continue;                              // sonst zeigte die Diagnose in die falsche Richtung
        return { m: m, a: a, b: b, w: w, x1: x1, x2: x2, ok1: ok1, ok2: ok2, L: L, xm: xm, gl: '|' + lin(m, -m * w) + '| = ' + lin(a, b),
                 k1: ok1 ? 'Lösung' : 'verwerfen', k2: ok2 ? 'Lösung' : 'verwerfen' };
      }
    }
    function fallSchl(A){ return 'F|' + A.m + '|' + (-A.m * A.w) + '|' + A.a + '|' + A.b; }
    function num(v){ return String(Math.round(v * 1e6) / 1e6); }
    /* Normalform einer linearen Ungleichung a·x + b rel c·x + d: gekürzt; von den vier gleichwertigen Schreibweisen
       (Seiten getauscht, mit −1 multipliziert) die kleinste Zeichenkette. Gleich gerechnet in feste.py (U). */
    function uNorm(a, b, rel, c, d){
      function ggt(u, v){ u = Math.abs(u); v = Math.abs(v); while (v){ var t = u % v; u = v; v = t; } return u; }
      var g = ggt(ggt(a, b), ggt(c, d)) || 1, dr = { '<': '>', '≤': '≥', '>': '<', '≥': '≤' };
      a /= g; b /= g; c /= g; d /= g;
      return [[a, b, rel, c, d], [c, d, dr[rel], a, b], [-a, -b, dr[rel], -c, -d], [-c, -d, rel, -a, -b]]
        .map(function(t){ return 'U|' + t.map(function(v){ return v === 0 ? 0 : v; }).join('|'); }).sort()[0];
    }

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      'betrag-c': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'B|' + bKern(A.a, A.b) + '|=|' + A.c; },
        sperr: function(A){ return 'B|' + num(-A.b / A.a) + '|' + num(A.c / A.a); },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            var a = zufall([1, 1, 1, 2, 2, 3, 4, 5]), x1 = zufallG(-8, 8), los = Math.random(), c, b, L;
            if (los < 0.15){ c = -zufallG(1, 9); b = ohne0(-9, 9); L = []; }
            else if (los < 0.27){ c = 0; b = -a * x1; L = [x1]; }
            else { c = zufallG(1, 12); if ((2 * c) % a !== 0) continue; b = c - a * x1; L = [x1 - 2 * c / a, x1]; }
            if (b === 0 || Math.abs(b) > 15) continue;
            return { a: a, b: b, c: c, x1: x1, L: L, text: 'Löse \\(|' + lin(a, b) + '| = ' + tz(c) + '\\).' };
          } },
        fehler: function(A){
          if (A.c < 0) return [[{ L: mText([(-A.c - A.b) / A.a, (A.c - A.b) / A.a]) }, 'nie negativ'], [{ L: 'R' }, 'nie negativ']];
          if (A.c === 0) return A.x1 === 0 ? [[{ L: '{}' }, null]] : [[{ L: mText([A.x1, -A.x1]) }, null], [{ L: '{}' }, null]];
          var f = [[{ L: mText([A.x1]) }, 'zwei']], neg = A.L.map(function(v){ return -v; });
          if (!mengeGleich({ werte: neg }, A.L)) f.push([{ L: mText(neg) }, null]);
          return f; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (mengeGleich(m, A.L)) return null;
          if (A.c < 0) return 'Sieh dir die rechte Seite an: Ein Betrag ist nie negativ.';
          if (A.c === 0) return 'Ein Betrag ist genau dann null, wenn sein Term null ist: eine einzige Bedingung.';
          if (teil(m, A.L)) return 'Es gibt zwei Fälle: Der Term im Betrag kann \\(' + tz(A.c) + '\\) oder \\(' + tz(-A.c) + '\\) sein.';
          return 'Stell beide Fälle auf, \\(' + lin(A.a, A.b) + ' = ' + tz(A.c) + '\\) und \\(' + lin(A.a, A.b) + ' = ' + tz(-A.c) + '\\), und löse jeden nach \\(x\\) auf.'; },
        loesung: function(A){ return A.c < 0 ? '\\text{Betrag nie negativ}:\\ \\mathbb{L} = \\{\\,\\}' : A.c === 0 ? lin(A.a, A.b) + ' = 0:\\ ' + mengeTex(A.L) : lin(A.a, A.b) + ' = \\pm ' + A.c + ':\\ ' + mengeTex(A.L); } },

      'betrag-isol': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'BI|' + A.k + '|' + A.m + '|' + A.d + '|' + A.e; },
        sperr: function(A){ return 'B|' + num(A.m) + '|' + num(A.r); },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          var k = zufall([2, 3, 4, 5, -2, -3]), m = ohne0(-6, 6), r = Math.random() < 0.14 ? -zufallG(1, 4) : zufallG(2, 8), j = ohne0(-3, 3), d = k * j, e = k * r + d;
          if (e === 0) return TYPEN['betrag-isol'].neu();                     // rechte Seite 0: zwei Fehlerbilder fielen zusammen
          var t = (k === -1 ? '-' : tz(k)) + '\\,|' + zx(m) + '|' + (d < 0 ? ' - ' + (-d) : ' + ' + d) + ' = ' + tz(e);
          return { k: k, m: m, r: r, d: d, e: e, j: j, L: r > 0 ? [m - r, m + r] : [], text: 'Löse \\(' + t + '\\).' }; },
        /* «Fälle vor dem Isolieren»: k(x − m) + d = ±e gibt m + r und m − r − 2j — nie die richtige Menge, weil j ≠ 0. */
        frueh: function(A){ return eind([A.m + A.r, A.m - A.r - 2 * A.j]); },
        fehler: function(A){
          if (A.r < 0) return [[{ L: mText([A.m + A.r, A.m - A.r]) }, 'nie negativ'], [{ L: 'R' }, 'nie negativ']];
          return [[{ L: mText(TYPEN['betrag-isol'].frueh(A)) }, 'allein'], [{ L: mText([A.m + A.r]) }, 'zwei']]; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (mengeGleich(m, A.L)) return null;
          if (A.r < 0) return 'Stell den Betrag allein und sieh dir die rechte Seite an: Ein Betrag ist nie negativ.';
          if (mengeGleich(m, TYPEN['betrag-isol'].frueh(A))) return 'Die zwei Fälle gehören zum Betrag allein, nicht zur ganzen linken Seite. Stell zuerst den Betrag allein.';
          if (teil(m, A.L)) return 'Es gibt zwei Fälle: Der Term im Betrag kann auch die Gegenzahl sein.';
          return 'Erst den Betrag allein stellen (Zahl hinüber, dann durch den Faktor teilen), danach die zwei Fälle.'; },
        loesung: function(A){ return '|' + zx(A.m) + '| = ' + tz(A.r) + ':\\ ' + mengeTex(A.L); } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      'fall-pruefen': { felder: ['k1', 'k2'], muster: 'Fall 1: {k1:Lösung|verwerfen}; Fall 2: {k2:Lösung|verwerfen}',
        schl: fallSchl, sperr: fallSchl,
        neu: function(){ var A = fallNeu();
          A.text = 'Die Fallunterscheidung für \\(' + A.gl + '\\) liefert: Fall 1 (\\(x \\geq ' + tz(A.w) + '\\)): \\(x = ' + tz(A.x1) + '\\). Fall 2 (\\(x \\lt ' + tz(A.w) + '\\)): \\(x = ' + tz(A.x2) + '\\). Welche Kandidaten sind Lösungen?';
          return A; },
        pruefen: function(A, e){
          var r = [];
          if (e.k1 !== A.k1) r.push('Fall 1 gilt nur für \\(x \\geq ' + tz(A.w) + '\\): Vergleiche \\(' + tz(A.x1) + '\\) mit \\(' + tz(A.w) + '\\).');
          if (e.k2 !== A.k2) r.push('Fall 2 gilt nur für \\(x \\lt ' + tz(A.w) + '\\): Vergleiche \\(' + tz(A.x2) + '\\) mit \\(' + tz(A.w) + '\\).');
          return r.length ? r.join(' ') : null; },
        loesung: function(A){ return mengeTex(A.L); } },

      'fall-loesen': { felder: ['L'], muster: '𝕃 = {L}',
        schl: fallSchl, sperr: fallSchl,
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){ var A = fallNeu(); A.text = 'Löse \\(' + A.gl + '\\) mit Fallunterscheidung.'; return A; },
        /* «Minus nur vor dem ersten Glied»: −x − w = a·x + b */
        minus: function(A){ return A.xm; },
        fehler: function(A){
          var f = [];
          if (!(A.ok1 && A.ok2)) f.push([{ L: mText([A.x1, A.x2]) }, 'Bedingung']);
          if (A.L.length) f.push([{ L: '{}' }, null]);
          if (A.L.length === 2) f.push([{ L: mText([A.x1]) }, 'Bedingung']);
          return f; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (mengeGleich(m, A.L)) return null;
          var kand = [A.x1, A.x2], nurKand = !m.alle && m.werte.every(function(v){ return kand.some(function(u){ return gl(u, v); }); });
          if (!m.alle && !m.werte.length) return 'Mindestens ein Kandidat besteht die Prüfung. Stell beide Fälle auf und prüf jeden Kandidaten gegen die Bedingung seines Falls.';
          if (nurKand) return 'Die Kandidaten stimmen. Prüf jeden gegen die Bedingung seines Falls (\\(x \\geq ' + tz(A.w) + '\\) bzw. \\(x \\lt ' + tz(A.w) + '\\)) oder mit der Probe.';
          var xm = TYPEN['fall-loesen'].minus(A);
          if (!m.alle && m.werte.some(function(v){ return gl(v, xm); })) return 'Im Fall 2 steht das Minus vor dem <b>ganzen</b> Term: \\(-(' + lin(A.m, -A.m * A.w) + ') = ' + lin(-A.m, A.m * A.w) + '\\).';
          return 'Wechselstelle \\(' + tz(A.w) + '\\): Fall 1 (\\(x \\geq ' + tz(A.w) + '\\)) ohne Betragsstriche, Fall 2 (\\(x \\lt ' + tz(A.w) + '\\)) mit Minus vor dem ganzen Term. Dann jeden Kandidaten prüfen.'; },
        loesung: function(A){ return '\\text{Fall 1: } x = ' + tz(A.x1) + (A.ok1 ? '\\ \\checkmark' : '\\ \\text{(verworfen)}') + ';\\ \\text{Fall 2: } x = ' + tz(A.x2) + (A.ok2 ? '\\ \\checkmark' : '\\ \\text{(verworfen)}') + ';\\ ' + mengeTex(A.L); } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      'produktform': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return A.art === 'lin' ? 'P|' + sortiert(A.r.concat([A.q])).join(',') + '|lin' : 'P|' + sortiert(A.r).join(',') + '|' + A.art + '|' + A.q; },
        sperr: function(A){ return 'P|' + sortiert(A.L).join(','); },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            var r1 = zufallG(-9, 9), r2 = zufallG(-9, 9), art = zufall(['diff', 'summe', 'lin', 'quadrat']), q, t, L, v = Math.random() < 0.25 ? zufall([2, 3, 5]) + '\\,' : '';
            if (r1 === r2) continue;
            if (art === 'diff'){ q = zufallG(1, 9); t = '(x^2 - ' + q * q + ')'; L = [r1, r2, -q, q]; }
            else if (art === 'summe'){ q = zufallG(1, 12); t = '(x^2 + ' + q + ')'; L = [r1, r2]; }
            else if (art === 'lin'){ q = zufallG(-9, 9); t = fk(q); L = [r1, r2, q]; }
            else { q = ohne0(-9, 9); t = '(' + zx(q) + ')^2'; L = [r1, r2, q]; }
            L = eind(L);
            if (L.length !== (art === 'diff' ? 4 : art === 'summe' ? 2 : 3)) continue;      // keine zusammenfallenden Lösungen (dafür: «Wie viele Lösungen?»)
            if (L.every(function(x){ return L.some(function(y){ return gl(x, -y); }); })) continue;   // symmetrische Menge: der Vorzeichenfehler bliebe unsichtbar
            var teile = Math.random() < 0.5 ? [fk(r1), fk(r2), t] : [fk(r1), t, fk(r2)];
            if (teile[0] === 'x' && v) v = v.replace('\\,', '');
            return { r: [r1, r2], art: art, q: q, L: L, text: 'Löse \\(' + v + teile.join('') + ' = 0\\).' };
          } },
        fehler: function(A){
          var f = [[{ L: mText(A.L.map(function(v){ return -v; })) }, 'Vorzeichen'], [{ L: mText(A.L.slice(1)) }, 'jeden']];
          if (A.art === 'summe') f.push([{ L: mText(A.L.concat([99])) }, null]);
          return f; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (mengeGleich(m, A.L)) return null;
          if (mengeGleich(m, A.L.map(function(v){ return -v; }))) return 'Vorzeichen: Der Faktor \\((x - a)\\) wird bei \\(x = a\\) null, der Faktor \\((x + a)\\) bei \\(x = -a\\).';
          if (teil(m, A.L)) return 'Es fehlt mindestens eine Lösung: Setz jeden Faktor einzeln null' + (A.art === 'diff' ? ' — auch \\(x^2 = ' + A.q * A.q + '\\) hat zwei Lösungen.' : '.');
          if (A.art === 'summe' && !m.alle && A.L.every(function(v){ return m.werte.some(function(w){ return gl(v, w); }); })) return 'Zu viel: Ein Faktor wird für kein \\(x\\) null. Welcher?';
          return 'Satz vom Nullprodukt: Setz jeden Faktor einzeln null und löse nach \\(x\\) auf.'; },
        loesung: function(A){ return mengeTex(A.L); } },

      'ausklammern': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'A|' + (A.form === 'kubR' ? 'kub' : A.form) + '|' + A.p + '|' + A.q; },
        sperr: function(A){ return 'P|' + sortiert(A.L).join(','); },
        eingabe: function(A){ return { L: mText(A.L) }; },
        neu: function(){
          for (;;){
            var form = zufall(['kub', 'kub', 'kubR', 'x3kx', 'x3ax2', 'x4kx2']), p = 0, q = 0, L, t;
            if (form === 'kub' || form === 'kubR'){
              var u = ohne0(-7, 7), v = ohne0(-7, 7); if (u === v || u === -v) continue;
              p = -(u + v); q = u * v; L = [0, u, v];
              t = form === 'kub' ? kub(1, p, q) + ' = 0' : kub(1, p, 0) + ' = ' + glied(-q, 'x', true);
            } else if (form === 'x3kx'){ p = zufallG(2, 12); L = [-p, 0, p]; t = 'x^3 = ' + p * p + 'x'; }
            else if (form === 'x3ax2'){ p = ohne0(-9, 9); if (Math.abs(p) === 1) continue; L = [0, p]; t = 'x^3 = ' + tz(p) + 'x^2'; }
            else { p = zufallG(2, 12); L = [-p, 0, p]; t = 'x^4 = ' + p * p + 'x^2'; }
            return { form: form, p: p, q: q, L: L, text: 'Löse \\(' + t + '\\).' };
          } },
        fehler: function(A){
          var f = [[{ L: mText(A.L.filter(function(v){ return v !== 0; })) }, 'x = 0']], neg = A.L.map(function(v){ return -v; });
          if (!mengeGleich({ werte: neg }, A.L)) f.push([{ L: mText(neg) }, 'Vorzeichen']);
          return f; },
        pruefen: function(A, e){
          var m = mengeOk(e.L); if (!m) return MENGE;
          if (mengeGleich(m, A.L)) return null;
          if (mengeGleich(m, A.L.filter(function(v){ return v !== 0; }))) return 'Es fehlt \\(x = 0\\): Nicht durch \\(x\\) teilen, sondern ausklammern — der Faktor \\(x\\) kann null sein.';
          if (mengeGleich(m, A.L.map(function(v){ return -v; }))) return 'Vorzeichen: Prüf eine deiner Zahlen in der Ausgangsgleichung.';
          if (teil(m, A.L)) return 'Es fehlt mindestens eine Lösung: Nach dem Ausklammern jeden Faktor null setzen.';
          return 'Alles auf eine Seite, die höchste gemeinsame Potenz von \\(x\\) ausklammern, den Rest faktorisieren, jeden Faktor null setzen.'; },
        loesung: function(A){
          var s = A.form === 'kub' || A.form === 'kubR' ? 'x\\,' + fk(A.L[1]) + fk(A.L[2]) + ' = 0'
                : A.form === 'x3kx' ? 'x\\,(x - ' + A.p + ')(x + ' + A.p + ') = 0' : A.form === 'x3ax2' ? 'x^2\\,' + fk(A.p) + ' = 0' : 'x^2\\,(x - ' + A.p + ')(x + ' + A.p + ') = 0';
          return s + ':\\ ' + mengeTex(A.L); } },

      'anzahl': { felder: ['n'], muster: 'Anzahl verschiedener reeller Lösungen: {n}',
        schl: function(A){ return 'N|' + A.key; },
        sperr: function(A){ return 'P|' + sortiert(A.L).join(','); },
        neu: function(){
          for (;;){
            var teile = [], L = [], mitV = 0, mitS = 0, key = [], i, arten = [zufall(['lin', 'lin2', 'null']), zufall(['diff', 'summe', 'lin']), zufall(['diff', 'summe', 'lin2', 'lin'])];
            for (i = 0; i < 3; i++){
              var a = arten[i], q;
              if (a === 'lin'){ q = ohne0(-6, 6); teile.push(fk(q)); L.push(q); mitV += 1; mitS += 1; }
              else if (a === 'lin2'){ q = ohne0(-6, 6); teile.push('(' + zx(q) + ')^2'); L.push(q); mitV += 2; mitS += 1; }
              else if (a === 'null'){ q = 0; teile.push('x'); L.push(0); mitV += 1; mitS += 1; }
              else if (a === 'diff'){ q = zufallG(1, 6); teile.push('(x^2 - ' + q * q + ')'); L.push(q, -q); mitV += 2; mitS += 2; }
              else { q = zufallG(1, 9); teile.push('(x^2 + ' + q + ')'); mitS += 2; }
              key.push(a + q);
            }
            if (teile[0] !== 'x'){ var s = zufallG(0, 2), tt = teile[0]; teile[0] = teile[s]; teile[s] = tt; }
            var n = eind(L).length;
            if (key[0] === key[1] || key[1] === key[2] || key[0] === key[2]) continue;
            if (key.some(function(k){ return k.indexOf('lin2') === 0 && key.indexOf('lin' + k.slice(4)) >= 0; })) continue;   // nie (x − 4)(x − 4)²
            return { n: n, mitV: mitV, mitS: mitS, key: key.slice().sort().join(','), L: sortiert(eind(L)),
                     text: 'Wie viele verschiedene reelle Lösungen hat \\(' + teile.join('') + ' = 0\\)?' };
          } },
        fehler: function(A){
          var f = [[{ n: String(A.n + 1) }, null]];
          if (A.mitV !== A.n && A.mitV !== A.n + 1) f.push([{ n: String(A.mitV) }, 'einmal']);
          return f; },
        pruefen: function(A, e){
          if (gl(e.n, A.n)) return null;
          if (gl(e.n, A.mitV) && A.mitV !== A.n) return 'Jede Lösung zählt nur einmal — auch wenn ihr Faktor im Quadrat steht oder dieselbe Zahl in zwei Faktoren steckt.';
          if (e.n > A.n) return 'Zu viele: Liefert jeder Faktor eine reelle Lösung? Und kommt eine Lösung doppelt vor?';
          return 'Zu wenige: Setz jeden Faktor einzeln null. \\(x^2 = q^2\\) hat zwei Lösungen.'; },
        loesung: function(A){ return mengeTex(A.L) + ',\\ \\text{also } ' + A.n; } },

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      'lin-ungl': { felder: ['rel', 'g'], muster: '\\(x\\) {rel:' + RELWAHL + '} {g}',
        schl: function(A){ return 'U|' + A.a + '|' + A.b + '|' + A.r0 + '|' + A.c + '|' + A.d; },
        sperr: function(A){ return uNorm(A.a, A.b, A.r0, A.c, A.d); },
        neu: function(){
          for (;;){
            var k = Math.random() < 0.65 ? -zufallG(2, 5) : zufallG(2, 5), g = ohne0(-8, 8), c = zufall([0, 0, 0, 1, 2, 3, -1, -2]), a = c + k, b = ohne0(-9, 9), d = k * g + b;
            if (a === 0 || Math.abs(d) > 30 || (c === 0 && d === 0)) continue;
            var r0 = zufall(['<', '≤', '>', '≥']), rel = k < 0 ? DREH[r0] : r0;
            return { a: a, b: b, c: c, d: d, k: k, g: g, r0: r0, rel: rel,
                     text: 'Löse \\(' + (Math.random() < 0.5 ? lin(a, b) : (glied(b, '', true) + glied(a, 'x', false))) + ' ' + RELTEX[r0] + ' ' + lin(c, d) + '\\).' };
          } },
        fehler: function(A){
          var f = [[{ rel: A.rel, g: String(-A.g) }, null]];
          f.push([{ rel: DREH[A.rel], g: String(A.g) }, A.k < 0 ? 'dreht' : 'bleibt']);
          return f; },
        pruefen: function(A, e){
          if (e.rel === A.rel && gl(e.g, A.g)) return null;
          if (!gl(e.g, A.g)) return 'Die Grenze stimmt noch nicht: \\(x\\)-Glieder auf eine Seite, Zahlen auf die andere. Prüf dein Ergebnis mit einem Testwert.';
          if (e.rel === DREH[A.rel]) return A.k < 0 ? 'Die Grenze stimmt. Aber: Beim Teilen durch eine negative Zahl dreht das Relationszeichen.'
                                                    : 'Die Grenze stimmt. Hier teilst du durch eine positive Zahl: Das Relationszeichen bleibt.';
          if (e.rel === STRIKT[DREH[A.rel]]) return 'Die Grenze stimmt, zwei Dinge noch nicht: ' + (A.k < 0 ? 'Beim Teilen durch eine negative Zahl dreht das Relationszeichen.' : 'Beim Teilen durch eine positive Zahl bleibt das Relationszeichen.') + ' Und ob die Grenze dazugehört, ändert sich beim Umformen nicht.';
          return 'Die Grenze stimmt. Ob sie dazugehört, ändert sich beim Umformen nicht: Aus «strikt» wird nie «oder gleich» und umgekehrt.'; },
        loesung: function(A){ return glied(A.k, 'x', true) + ' ' + RELTEX[A.r0] + ' ' + tz(A.k * A.g) + ' \\;\\Rightarrow\\; x ' + RELTEX[A.rel] + ' ' + tz(A.g); } },

      'betrag-ungl': { felder: ['typ', 'a', 'b', 'rand'], muster: '\\(x\\) liegt {typ:zwischen|ausserhalb von} {a} und {b}; die Ränder gehören {rand:dazu|nicht dazu}',
        schl: function(A){ return 'B|' + bKern(1, -A.m) + '|' + A.rel + '|' + A.r; },
        sperr: function(A){ return 'BU|' + num(A.m) + '|' + A.rel + '|' + num(A.r); },
        neu: function(){
          var m = zufallG(-8, 8), r = zufall([1, 2, 3, 4, 5, 6, 7, 0.5, 1.5, 2.5]), rel = zufall(['<', '≤', '>', '≥']);
          return { m: m, r: r, rel: rel, typ: rel === '<' || rel === '≤' ? 'zwischen' : 'ausserhalb von', a: m - r, b: m + r, rand: rel === '≤' || rel === '≥' ? 'dazu' : 'nicht dazu',
                   text: 'Löse \\(|' + zx(m) + '| ' + RELTEX[rel] + ' ' + r + '\\): Wo liegt \\(x\\)?' }; },
        fehler: function(A){
          var f = [[{ typ: A.typ === 'zwischen' ? 'ausserhalb von' : 'zwischen', a: String(A.a), b: String(A.b), rand: A.rand }, 'Abstand'],
                   [{ typ: A.typ, a: String(A.a), b: String(A.b), rand: A.rand === 'dazu' ? 'nicht dazu' : 'dazu' }, 'Rand']];
          if (A.m !== 0) f.push([{ typ: A.typ, a: String(-A.m - A.r), b: String(-A.m + A.r), rand: A.rand }, 'Mitte']);
          return f; },
        pruefen: function(A, e){
          var lo = Math.min(e.a, e.b), hi = Math.max(e.a, e.b), r = [];
          if (!gl(lo, A.a) || !gl(hi, A.b)) return (gl(lo, -A.m - A.r) && gl(hi, -A.m + A.r) ? 'Mitte: \\(|' + zx(A.m) + '|\\) misst den Abstand zu \\(' + tz(A.m) + '\\), nicht zu \\(' + tz(-A.m) + '\\).'
            : 'Die Ränder liegen im Abstand \\(' + A.r + '\\) links und rechts der Mitte. Wo ist die Mitte?');
          if (e.typ !== A.typ) r.push('Lies die Ungleichung als Abstand zur Mitte: Soll er klein bleiben oder gross sein?');
          if (e.rand !== A.rand) r.push('Rand: Dort ist der Abstand genau \\(' + A.r + '\\). Lässt das Relationszeichen Gleichheit zu?');
          return r.length ? r.join(' ') : null; },
        loesung: function(A){ var zu = A.rand === 'dazu'; return '\\mathbb{L} = \\,' + (A.typ === 'zwischen' ? ivTex(A.a, A.b, zu, zu) : aussenTex(A.a, A.b, zu)); } },

      'intervall-betrag': { felder: ['m', 'r'], muster: '\\(m = \\) {m}; \\(r = \\) {r}',
        schl: function(A){ return 'I|' + A.a + '|' + A.b; },
        sperr: function(A){ return 'BU|' + num(A.m) + '|≤|' + num(A.r); },
        neu: function(){
          for (;;){
            var m = zufall([-8, -7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 20, 2.5, 7.5, -1.5]), r = zufall([1, 2, 3, 4, 5, 6, 0.5, 1.5, 2.5, 0.2, 0.4]);
            if (gl(Math.abs(m), r) || gl(Math.abs(m), 2 * r)) continue;       // sonst sind «vertauscht» oder «ganze Länge» nicht zu unterscheiden
            var a = Math.round((m - r) * 10) / 10, b = Math.round((m + r) * 10) / 10;
            return { m: m, r: r, a: a, b: b, text: 'Schreib das Intervall \\(' + ivTex(a, b, true, true) + '\\) als Betragsungleichung \\(|x - m| \\leq r\\).' };
          } },
        fehler: function(A){ return [[{ m: String(A.m), r: String(Math.round(2 * A.r * 10) / 10) }, 'halbe'], [{ m: String(-A.m), r: String(A.r) }, 'Mitte'], [{ m: String(A.r), r: String(A.m) }, null]]; },
        pruefen: function(A, e){
          if (gl(e.m, A.m) && gl(e.r, A.r)) return null;
          if (gl(e.m, A.m) && gl(e.r, 2 * A.r)) return '\\(m\\) stimmt. \\(r\\) ist der Abstand von der Mitte zum Rand, also die halbe Länge des Intervalls.';
          if (gl(e.m, A.m)) return '\\(m\\) stimmt. \\(r\\) ist der Abstand von der Mitte zum Rand.';
          if (gl(e.m, -A.m)) return 'Vorzeichen der Mitte: \\(m\\) liegt genau zwischen \\(' + tz(A.a) + '\\) und \\(' + tz(A.b) + '\\).';
          return '\\(m\\) ist die Mitte des Intervalls: der Mittelwert der beiden Ränder.'; },
        loesung: function(A){ return 'm = \\tfrac{' + tz(A.a) + ' + ' + klamT(A.b) + '}{2} = ' + tz(A.m) + ',\\ r = ' + tz(A.b) + ' - ' + klamT(A.m) + ' = ' + tz(A.r) + ':\\ |' + zx(A.m) + '| \\leq ' + tz(A.r); } },

      /* ── Kapitel 5 ─────────────────────────────────────────────── */
      'vz-quadr': { felder: ['typ', 'a', 'b', 'rand'], muster: '\\(x\\) liegt {typ:zwischen|ausserhalb von} {a} und {b}; die Ränder gehören {rand:dazu|nicht dazu}',
        schl: function(A){ return 'V|' + A.a + '|' + A.b + '|' + A.rel; },
        sperr: function(A){ return 'V|' + A.a + '|' + A.b + '|' + A.rel; },
        neu: function(){
          for (;;){
            var u = zufallG(-8, 7), v = zufallG(u + 1, 8), rel = zufall(['<', '≤', '>', '≥']), prod = Math.random() < 0.5;
            if (u === -v) continue;                                   // symmetrisch: der Vorzeichenfehler bliebe unsichtbar
            var t = prod ? fk(u) + fk(v) : quad(1, -(u + v), u * v);
            return { a: u, b: v, rel: rel, typ: rel === '<' || rel === '≤' ? 'zwischen' : 'ausserhalb von', rand: rel === '≤' || rel === '≥' ? 'dazu' : 'nicht dazu',
                     text: 'Löse \\(' + t + ' ' + RELTEX[rel] + ' 0\\) mit der Vorzeichentabelle: Wo liegt \\(x\\)?' };
          } },
        fehler: function(A){
          return [[{ typ: A.typ === 'zwischen' ? 'ausserhalb von' : 'zwischen', a: String(A.a), b: String(A.b), rand: A.rand }, 'Vorzeichentabelle'],
                  [{ typ: A.typ, a: String(A.a), b: String(A.b), rand: A.rand === 'dazu' ? 'nicht dazu' : 'dazu' }, 'Rand'],
                  [{ typ: A.typ, a: String(-A.b), b: String(-A.a), rand: A.rand }, 'Nullstellen']]; },
        pruefen: function(A, e){
          var lo = Math.min(e.a, e.b), hi = Math.max(e.a, e.b), r = [];
          if (!gl(lo, A.a) || !gl(hi, A.b)) return (gl(lo, -A.b) && gl(hi, -A.a) ? 'Vorzeichen der Nullstellen: Der Faktor \\((x - a)\\) wird bei \\(x = a\\) null, der Faktor \\((x + a)\\) bei \\(x = -a\\).'
            : 'Bestimme zuerst die Nullstellen: Schreib die linke Seite als Produkt und setz jeden Faktor null.');
          if (e.typ !== A.typ) r.push('Stell die Vorzeichentabelle auf: Welches Vorzeichen hat das Produkt zwischen den Nullstellen, welches aussen?');
          if (e.rand !== A.rand) r.push('Rand: An den Nullstellen ist das Produkt \\(0\\). Erfüllt \\(0\\) die Ungleichung?');
          return r.length ? r.join(' ') : null; },
        loesung: function(A){ var zu = A.rand === 'dazu'; return fk(A.a) + fk(A.b) + ' ' + RELTEX[A.rel] + ' 0:\\ \\mathbb{L} = \\,' + (A.typ === 'zwischen' ? ivTex(A.a, A.b, zu, zu) : aussenTex(A.a, A.b, zu)); } },

      'vz-zeichen': { felder: ['v'], muster: 'Das Produkt ist dort {v:positiv|negativ}',
        schl: function(A){ return 'Z|' + A.r.join(',') + '|' + A.ex.join(',') + '|' + A.j; },
        sperr: function(A){ return 'Z|' + A.r.map(function(v, i){ return v + '^' + A.ex[i]; }).join(','); },
        neu: function(){
          for (;;){
            var r = eind([zufallG(-7, 7), zufallG(-7, 7), zufallG(-7, 7)]); if (r.length < 3) continue;
            r = sortiert(r);
            var ex = [1, 1, 1], q = zufallG(0, 3); if (q < 3) ex[q] = 2;
            var j = zufallG(0, 3), tv = j === 0 ? r[0] - 1 : j === 3 ? r[2] + 1 : (r[j - 1] + r[j]) / 2, neg = 0;
            r.forEach(function(v, i){ if (ex[i] === 1 && tv < v) neg++; });
            var wo = j === 0 ? 'x \\lt ' + tz(r[0]) : j === 3 ? 'x \\gt ' + tz(r[2]) : tz(r[j - 1]) + ' \\lt x \\lt ' + tz(r[j]);
            var t = r.map(function(v, i){ return ex[i] === 2 ? (v === 0 ? 'x^2' : '(' + zx(v) + ')^2') : fk(v); }).join('');
            if (t.charAt(0) !== 'x' && t.charAt(0) !== '(') continue;
            return { r: r, ex: ex, j: j, v: neg % 2 ? 'negativ' : 'positiv', tv: tv, text: 'Welches Vorzeichen hat \\(' + t + '\\) im Abschnitt \\(' + wo + '\\)?' };
          } },
        pruefen: function(A, e){
          if (e.v === A.v) return null;
          return 'Setz einen Testwert aus dem Abschnitt in jeden Faktor ein, zum Beispiel \\(x = ' + tz(A.tv) + '\\), und zähl die negativen Faktoren. Ein Faktor im Quadrat ist nie negativ.'; },
        loesung: function(A){ return '\\text{' + A.v + '}'; } },

      'vz-bruch': { felder: ['typ', 'a', 'b', 'zr', 'nr'],
        muster: function(A){ return '\\(x\\) liegt {typ:zwischen|ausserhalb von} {a} und {b}; \\(x = ' + tz(A.z) + '\\) gehört {zr:dazu|nicht dazu}, \\(x = ' + tz(A.n) + '\\) gehört {nr:dazu|nicht dazu}'; },
        schl: function(A){ return 'VB|' + A.z + '|' + A.n + '|' + A.rel; },
        sperr: function(A){ return 'VB|' + A.z + '|' + A.n + '|' + A.rel; },
        neu: function(){
          for (;;){
            var zs = zufallG(-8, 8), n = zufallG(-8, 8), rel = zufall(['<', '≤', '>', '≥']);
            if (zs === n || zs === -n) continue;
            return { z: zs, n: n, rel: rel, a: Math.min(zs, n), b: Math.max(zs, n), typ: rel === '<' || rel === '≤' ? 'zwischen' : 'ausserhalb von',
                     zr: rel === '≤' || rel === '≥' ? 'dazu' : 'nicht dazu', nr: 'nicht dazu',
                     text: 'Löse \\(\\dfrac{' + zx(zs) + '}{' + zx(n) + '} ' + RELTEX[rel] + ' 0\\) mit der Vorzeichentabelle.' };
          } },
        fehler: function(A){
          var basis = { typ: A.typ, a: String(A.a), b: String(A.b), zr: A.zr, nr: A.nr };
          function mit(o){ var c = {}; for (var k in basis) c[k] = basis[k]; for (k in o) c[k] = o[k]; return c; }
          return [[mit({ nr: 'dazu' }), 'Nenner'], [mit({ zr: A.zr === 'dazu' ? 'nicht dazu' : 'dazu' }), 'Zähler'],
                  [mit({ typ: A.typ === 'zwischen' ? 'ausserhalb von' : 'zwischen' }), 'Vorzeichentabelle'], [mit({ a: String(-A.b), b: String(-A.a) }), 'Nullstelle']]; },
        pruefen: function(A, e){
          var lo = Math.min(e.a, e.b), hi = Math.max(e.a, e.b), r = [];
          if (!gl(lo, A.a) || !gl(hi, A.b)) return 'Gesucht sind die Nullstelle des Zählers und die Nullstelle des Nenners — achte auf die Vorzeichen.';
          if (e.typ !== A.typ) r.push('Stell die Vorzeichentabelle auf: Welches Vorzeichen hat der Bruch zwischen den beiden Stellen, welches aussen?');
          if (e.nr !== A.nr) r.push('Bei \\(x = ' + tz(A.n) + '\\) ist der Nenner null: Ist der Bruch dort überhaupt definiert?');
          if (e.zr !== A.zr) r.push('Bei \\(x = ' + tz(A.z) + '\\) ist der Zähler null, der Bruch also \\(0\\). Erfüllt \\(0\\) die Ungleichung?');
          return r.length ? r.join(' ') : null; },
        loesung: function(A){
          var zu = A.zr === 'dazu', zl = A.z < A.n;      // Zählernullstelle links?
          return '\\mathbb{L} = \\,' + (A.typ === 'zwischen' ? ivTex(A.a, A.b, zu && zl, zu && !zl)
            : ']{-\\infty};\\ ' + '{' + tz(A.a) + '}' + (zu && zl ? ']' : '[') + '\\ \\cup\\ ' + (zu && !zl ? '[' : ']') + '{' + tz(A.b) + '}' + ';\\ {+\\infty}['); } }
    };
    window.__lpTypen = TYPEN; window.__lpFeste = FESTE;      // Testhaken für pruefe_sperre.mjs

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false, gehabt = [];      // gehabt: Schlüssel der letzten Aufgaben (keine Dublette in einer Serie)
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        for (var v = 0; v < 200 && (gesperrt(T, A) || gehabt.indexOf(String(T.schl(A))) >= 0); v++) A = T.neu();
        gehabt.push(String(T.schl(A))); if (gehabt.length > 8) gehabt.shift();
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = typeof T.muster === 'function' ? T.muster(A) : T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '"' + (f === 'L' ? ' class="menge" placeholder="{ … }"' : '') + '>';
            return '<select aria-label="' + f + '" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        setzen(auf); setzen(ein);
      }
      function pruefen(){
        if (geloest) return;
        var e = {}, leer = false, kaputt = false, komma = false, format = null;
        ein.querySelectorAll('select').forEach(function(w){ e[w.dataset.f] = w.value; if (!w.value) leer = true; });
        ein.querySelectorAll('input').forEach(function(i){
          if (i.dataset.f === 'L'){ e.L = i.value; var mm = menge(i.value); if (mm.leer) leer = true; else if (mm.kaputt) format = mengeHinweis(mm); return; }
          var r = zahl(i.value); e[i.dataset.f] = r.wert;
          if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; if (r.komma) komma = true;
          i.classList.toggle('falsch', !r.leer && isNaN(r.wert)); });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = 'Fülle alle Felder aus.'; return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>-3</code>, <code>0.5</code>, <code>1/2</code>.'; return; }
        if (format){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = format; return; }   // reiner Formathinweis: kein Versuch, die Serie bleibt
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

  /* ---------- Minigrafen: <svg class="mini" data-k="…;…">, Teile durch «;» getrennt:
       g,m,q → m x + q (Gerade)   q,a,b,c → a x² + b x + c (Parabel)   b,m,q → |m x + q| (V)   p,a,b,c,d → a x³ + b x² + c x + d
     dazu data-fenster="x0,x1,y0,y1", data-punkte="x,y;…", data-xm/data-ym, data-titel. ---------- */
  document.querySelectorAll('svg.mini[data-k]').forEach(function(svg){
    var fe = (svg.dataset.fenster || '-5,5,-5,5').split(',').map(Number);
    svg.setAttribute('viewBox', '0 0 170 170'); svg.setAttribute('role', 'img');
    var liste = function(t, d){ return t ? t.split(',').map(Number) : d; };
    var K = Achsen(svg, { w: 170, h: 170, x0: fe[0], x1: fe[1], y0: fe[2], y1: fe[3], r: 3, sy: +svg.dataset.sy || 1, sx: +svg.dataset.sx || 1, pfeil: 6,
      xm: liste(svg.dataset.xm, []), ym: liste(svg.dataset.ym, []) });
    svg.dataset.k.split(';').filter(Boolean).forEach(function(s, i){
      var p = s.split(','), art = p[0], q = p.slice(1).map(Number);
      var f = art === 'g' ? function(x){ return q[0] * x + q[1]; } : art === 'b' ? function(x){ return Math.abs(q[0] * x + q[1]); }
            : art === 'p' ? function(x){ return ((q[0] * x + q[1]) * x + q[2]) * x + q[3]; } : function(x){ return q[0] * x * x + q[1] * x + q[2]; };
      K.kurve(f, 'kurve' + (i ? ' k' + i : ''));
    });
    if (svg.dataset.punkte) svg.dataset.punkte.split(';').forEach(function(p){ var a = p.split(',').map(Number); K.punkt(a[0], a[1], 'p-loes'); });
    if (svg.dataset.titel) el(svg, 'text', { x: 6, y: 14, 'class': 'mini-titel' }, svg.dataset.titel);
    if (!svg.getAttribute('aria-label')) svg.setAttribute('aria-label', 'Graph' + (svg.dataset.titel ? ' ' + svg.dataset.titel : ''));
  });
})();
</script>
