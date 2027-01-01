<script>
/* Leitprogramm Gleichungen: Typ und Strategie (SP 2.1) — Typ-Baukasten (Kapitel 1), Umformer «Schicht um Schicht»
   (Kapitel 2), verschiebbare Gerade mit gespiegeltem Ast und verlorene Lösung (Kapitel 3), Bild mit Wertetabelle
   (Kapitel 4), je mit Aufgabenleiste; 10 Übungstypen mit Rückmeldung; kleine Bilder in den Aufgaben.
   Grundgerüst (Zahlen und Lösungsmengen lesen, Aufgabenleiste, Umformer, Übungsgerüst) wie im Leitprogramm
   Gleichungen: Grundlagen (scripts/lp/gleichungen-grundlagen/seite.js), Koordinatensystem wie im Leitprogramm
   Polynomfunktionen. Notation: Lösungsmenge 𝕃 mit Strichpunkt, leere Menge {}, Definitionsmenge 𝔻.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = linke Seite, x · orange = rechte Seite, Umformung ·
   grün = Lösungen · rot = Fehler, Scheinlösung, verlorene Lösung · Tinte = Bezugslinien.
   Zahlen mit Dezimalpunkt. */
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

  /* ---------- Zahlen und Lösungsmengen lesen ----------
     Zahl: -3, 0.5, 1/2, -2/3, Dezimalkomma wird verstanden (und angemerkt).
     Menge: «{0; 3}», «0; 3», «3;0;0» (Reihenfolge und Doppelte egal), «{}» oder «leer» für die leere
     Menge, «R» oder «ℝ» für alle Zahlen. Getrennt wird mit Strichpunkt. Ein Komma in einer Menge wird nie still
     gedeutet («{0,5}» könnte 0.5 oder 0 und 5 meinen): Es löst den Hinweis KOMMA aus und zählt weder als richtig
     noch als falsch (Prüfung 26.12.2026, M3; gelöst wie im Leitprogramm Gleichungen: Grundlagen, hier strenger). */
  var KOMMA = 'Trenn die Elemente mit Strichpunkt und schreib Dezimalzahlen mit Punkt: <code>{0; 5}</code> für zwei Elemente, <code>{0.5}</code> für eines.';
  function zahl(s){
    var komma = /\d,\d/.test(s);
    s = String(s).trim().replace(/\u2212/g, '-').replace(/(\d),(\d)/g, '$1.$2').replace(/\s+/g, '').replace(/^\+/, '');
    if (!s) return { wert: NaN, leer: true };
    var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(-?\d+(?:\.\d+)?)$/);
    if (m) return { wert: parseFloat(m[1]) / parseFloat(m[2]), komma: komma };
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
    var teile = t.split(/;|\||\s+/), w = [];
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
    return '\\mathbb{L} = \\{' + soll.slice().sort(function(a, b){ return a - b; }).map(texZahl).join(';\\ ') + '\\}';
  }
  function mengeText(soll){ return '{' + soll.slice().sort(function(a, b){ return a - b; }).join('; ') + '}'; }
  function texZahl(v){ return tz(Math.round(v * 1000) / 1000); }
  function tz(n){ return n < 0 ? '-' + Math.abs(n) : String(n); }
  function kl(n){ return n < 0 ? '(' + tz(n) + ')' : String(n); }          // negative Zahl in Klammern (beim Einsetzen)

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
    // Pfeil in positiver Richtung, Achsenname am Pfeil; bei Anwendungen mit Grösse und Einheit
    var pf = o.pfeil || 7, xn = o.xname || 'x', yn = o.yname || 'y';
    var namen = [];
    if (y0 <= 0 && y1 >= 0){
      el(g, 'polygon', { points: W + ',' + Y(0) + ' ' + (W - pf) + ',' + (Y(0) - pf / 2) + ' ' + (W - pf) + ',' + (Y(0) + pf / 2), 'class': 'pfeil' });
      namen.push([W - 3, Y(0) - pf, 'end', xn]);
    }
    if (x0 <= 0 && x1 >= 0){
      el(g, 'polygon', { points: X(0) + ',0 ' + (X(0) - pf / 2) + ',' + pf + ' ' + (X(0) + pf / 2) + ',' + pf, 'class': 'pfeil' });
      namen.push([X(0) + pf, pf + 3, 'start', yn]);
    }
    (o.xm || []).forEach(function(t){ el(g, 'text', { x: X(t), y: Y(Math.max(0, y0)) + 13, 'text-anchor': 'middle', 'class': 'skala' }, z(t)); });
    (o.ym || []).forEach(function(t){ el(g, 'text', { x: X(Math.max(0, x0)) - 5, y: Y(t) + 4, 'text-anchor': 'end', 'class': 'skala' }, z(t)); });
    var ebene = el(svg, 'g', {});
    var schilder = el(svg, 'g', {});      // Achsennamen über allem, mit Hof
    namen.forEach(function(n){ el(schilder, 'text', { x: n[0], y: n[1], 'text-anchor': n[2], 'class': 'achsname' }, n[3]); });
    return {
      X: X, Y: Y,
      leeren: function(){ while (ebene.firstChild) ebene.removeChild(ebene.firstChild); },
      kurve: function(f, cls, a, b){
        var d = '', an = false, A = a == null ? x0 : a, B = b == null ? x1 : b;
        for (var k = 0; k <= 400; k++){
          var x = A + (B - A) * k / 400, y = f(x);
          if (y == null || isNaN(y) || !isFinite(y)){ an = false; continue; }
          y = Math.max(y0 - 3 * (y1 - y0), Math.min(y1 + 3 * (y1 - y0), y));
          d += (an ? ' L' : 'M') + X(x).toFixed(1) + ' ' + Y(y).toFixed(1); an = true;
        }
        return el(ebene, 'path', { d: d, 'class': cls, 'clip-path': 'url(#' + id + ')' });
      },
      senkrecht: function(x, cls){ return el(ebene, 'line', { x1: X(x), y1: 0, x2: X(x), y2: H, 'class': cls }); },
      punkt: function(x, y, cls, text, dx, dy, anker){
        if (x < x0 || x > x1 || y < y0 || y > y1) return;
        el(ebene, 'circle', { cx: X(x), cy: Y(y), r: o.r || 4.5, 'class': cls });
        if (text){
          // Die Beschriftung klappt nach innen, wenn sie sonst aus dem Bild liefe (Prüfung 26.12.2026, M1); Breite geschätzt
          // (7 px je Zeichen bei 11.5 px halbfett), im Browser nachgemessen.
          var a = anker || 'start', d = dx == null ? 8 : dx, br = text.length * 7 + 4, px = X(x), py = Y(y) + (dy == null ? -8 : dy);
          if (a === 'start' && px + d + br > W){ a = 'end'; d = -Math.abs(d); }
          else if (a === 'end' && px + d - br < 0){ a = 'start'; d = Math.abs(d); }
          if (py < 11) py = Y(y) + 16; else if (py > H - 3) py = Y(y) - 8;
          el(ebene, 'text', { x: px + d, y: py, 'text-anchor': a, 'class': 'p-text ' + cls }, text);
        }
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
     Die Lernenden wählen jeden Schritt selbst, füllen Lücken und geben am Schluss die Lösungsmenge ein; gültige
     andere Wege führen ebenfalls ans Ziel, Fehler bekommen eine eigene Rückmeldung (HOWTO-leitprogramme §8d).

     Eine Aufgabe ist ein kleiner Graph von Knoten:
       { z: 'LaTeX der Zeile' (fehlt bei reinen Frageknoten), frage: 'Text über den Knöpfen',
         w: [[Knopftext, Ziel, Umformung, Hinweis] | [Knopftext, '!Rückmeldung'] | [Knopftext, '?Umweg'], …]
         feld: { muster: 'x = «x»', soll: { x: 4 }, fehler: [[{…}, 'Text']], tipp: 'Text', nach: Ziel, op: Umformung }
         L: [Zahlen] | [] | 'R', probe: 'LaTeX', antwort: 'Antwortsatz' }            — Lösungsmenge eingeben
     Die Umformung (z. B. '\\mid -4') steht wie im Heft rechts neben der Zeile, auf die sie wirkt. Platzhalter einer
     Lücke ist «f» (nicht {f}: geschweifte Klammern kommen in LaTeX vor). */
  function Umformer(fig, aufgaben){
    var verl = fig.querySelector('.uf-verlauf'), frage = fig.querySelector('.uf-frage'), wahl = fig.querySelector('.uf-wahl'),
        rueck = fig.querySelector('.uf-rueck'), zur = fig.querySelector('.uf-zurueck');
    var A = null, pfad = [], ops = [], fertig = false, pruefen = function(){};
    function knoten(id){ return A.k[id]; }
    function meldung(cls, html){ rueck.className = 'uf-rueck ' + cls; rueck.innerHTML = html; setzen(rueck); }
    function zeichnen(){
      if (!A){ verl.innerHTML = ''; frage.innerHTML = ''; wahl.innerHTML = ''; return; }
      var html = '', zeilen = [];
      // Die Umformung eines Frageknotens (ohne eigene Zeile) gehört zur letzten Zeile davor.
      pfad.forEach(function(id, j){
        if (knoten(id).z != null) zeilen.push([knoten(id).z, ops[j]]);
        else if (ops[j] && zeilen.length) zeilen[zeilen.length - 1][1] = ops[j];
      });
      zeilen.forEach(function(p){
        html += '<div class="uf-zeile"><span class="uf-gl">\\(' + p[0] + '\\)</span><span class="uf-op">' + (p[1] ? '\\(' + p[1] + '\\)' : '') + '</span></div>'; });
      verl.innerHTML = html;
      var K = knoten(pfad[pfad.length - 1]);
      zur.disabled = pfad.length < 2 || fertig;
      if (fertig){
        frage.innerHTML = '';
        wahl.innerHTML = '<div class="uf-loesung">\\(' + mengeTex(K.L) + '\\)</div>' + (K.probe ? '<p class="uf-probe">Probe: \\(' + K.probe + '\\)</p>' : '')
          + (K.antwort ? '<p class="uf-probe">Antwort: ' + K.antwort + '</p>' : '');
      } else if (K.w){
        frage.innerHTML = K.frage || 'Wähle den nächsten Schritt:';
        wahl.innerHTML = K.w.map(function(o, j){ return '<button type="button" class="uf-knopf" data-j="' + j + '">' + o[0] + '</button>'; }).join('');
        wahl.querySelectorAll('.uf-knopf').forEach(function(b){ b.addEventListener('click', function(){ waehle(+b.dataset.j); }); });
      } else if (K.feld){
        frage.innerHTML = K.frage || 'Fülle die Lücke:';
        wahl.innerHTML = '<span class="uf-feld">' + K.feld.muster.replace(/«(\w+)»/g, function(m, f){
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
      // '?': eine gültige Umformung, die hier ein Umweg ist — Hinweis (grau), kein Fehler
      if (typeof o[1] === 'string' && o[1].charAt(0) === '?')return meldung('hinweis', o[1].slice(1));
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
        if (pass) return meldung('falsch', F.fehler[q][1]);
      }
      meldung('falsch', F.tipp || 'Noch nicht. Rechne nach.');
    }
    function mengePruefen(){
      var K = knoten(pfad[pfad.length - 1]), i = wahl.querySelector('input'), e = menge(i.value);
      if (e.leer) return meldung('hinweis', 'Gib die Lösungsmenge ein, zum Beispiel <code>{2; -1}</code>, <code>{}</code> oder <code>R</code>.');
      if (e.komma) return meldung('hinweis', KOMMA);
      if (e.kaputt) return meldung('hinweis', e.xgleich ? 'Gefragt ist die Lösungsmenge, zum Beispiel <code>{3}</code> statt <code>x = 3</code>.' : 'Trenne die Lösungen mit Strichpunkt: <code>{0; 3}</code>. Brüche als <code>1/3</code>.');
      if (mengeGleich(e, K.L)){
        fertig = true; meldung('richtig', '✓ Richtig.'); zeichnen(); pruefen(); return;
      }
      var soll = K.L, t;
      if (K.Lfalsch) for (var q = 0; q < K.Lfalsch.length; q++) if (mengeGleich(e, K.Lfalsch[q][0])) return meldung('falsch', K.Lfalsch[q][1]);
      if (soll === 'R') t = 'Die Aussage, die übrig bleibt, ist wahr — für <b>jede</b> Zahl. Schreib <code>R</code>.';
      else if (!soll.length) t = e.alle ? 'Nicht jede Zahl passt. Schau, was mit dem Kandidaten geschehen ist.' : 'Hat ein Kandidat die Probe bestanden und liegt er in der Definitionsmenge? Wenn nicht, bleibt keine Zahl übrig.';
      else if (e.alle) t = 'Nicht jede Zahl ist eine Lösung. Lies die Lösungen in der letzten Zeile ab.';
      else if (!e.werte.length) t = 'Die Gleichung hat ' + (soll.length === 1 ? 'eine Lösung' : soll.length + ' Lösungen') + ': Lies sie in der letzten Zeile ab.';
      else if (e.werte.length < soll.length && e.werte.every(function(w){ return soll.some(function(v){ return gl(v, w); }); })) t = 'Es fehlt eine Lösung: Insgesamt sind es ' + soll.length + '.';
      else if (e.werte.length > soll.length && soll.every(function(v){ return e.werte.some(function(w){ return gl(v, w); }); })) t = 'Da ist ein Element zu viel: Insgesamt ' + (soll.length === 1 ? 'ist es eine Lösung' : 'sind es ' + soll.length + ' Lösungen') + '.';
      else t = 'Noch nicht. Lies die Lösung in der letzten Zeile ab und denk an das Vorzeichen.';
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
  function umformerSim(id, aufgaben){
    var fig = document.getElementById(id); if (!fig) return;
    var U = Umformer(fig, aufgaben);
    fig.__aufgaben = aufgaben; fig.__U = U;      // Testhaken (Prüfskript des Umformers)
    var sim = { zustand: U.zustand, aufraeumen: function(){}, ende: U.leeren };
    var pr = Leiste(fig, aufgaben.map(function(a){
      return { text: a.text, setup: function(){ U.laden(a); }, ok: function(s){ return s.fertig && s.aufgabe === a; } }; }), sim);
    U.setPruefen(pr);
  }

  function rolle(fig, n){ return fig.querySelector('[data-rolle="' + n + '"]'); }
  function rund(v, n){ var p = Math.pow(10, n == null ? 3 : n), r = Math.round(v * p) / p; return Object.is(r, -0) ? 0 : r; }
  function leeren(e){ while (e.firstChild) e.removeChild(e.firstChild); }
  /* Menge als Text für die Live-Zeilen: gerundete Werte bekommen «≈». */
  function mengeZeile(L){
    var ungefaehr = L.some(function(v){ return !gl(v, rund(v, 3)); });
    return '<b>𝕃 ' + (ungefaehr ? '≈' : '=') + ' {' + (L.length ? L.slice().sort(function(a, b){ return a - b; }).map(function(v){ return z(rund(v, 3)); }).join('; ') : ' ') + '}</b>';
  }
  function bruch(o, u){ return '<span class="bruch"><span>' + o + '</span><span>' + u + '</span></span>'; }

  /* ---------- Kapitel 1: Typ-Baukasten ----------
     Unterschied zur Animation «Typen-Bestimmer» der Themenseite (sechs feste Gleichungen, je ein Knopf): Hier setzen
     die Lernenden x selbst an eine von fünf Stellen, verändern die Zahlen n und c und sehen beide Seiten als Kurven;
     die Zeile darunter nennt Typ, Methode und Lösungsmenge. Start x² = 4 wie im Clip. Jede Aufgabe beginnt wieder
     dort; keine ist im Startzustand erfüllt. */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var svg = fig.querySelector('svg'), wahl = fig.querySelector('.sim-wahl');
    var nr = fig.querySelector('input[data-p="n"]'), cr = fig.querySelector('input[data-p="c"]');
    var K = null, stand = '', gesehen = { basis: true }, pruefen = function(){};
    var FENSTER = {            // x0, x1, Gitter x, Zahlen an der x-Achse
      basis: [-3, 3, 1, [-2, -1, 1, 2]], expo: [-3, 3, 1, [-2, -1, 1, 2]], radikand: [-6, 15, 3, [-3, 3, 6, 9, 12]],
      nenner: [-6, 6, 2, [-4, -2, 2, 4]], betrag: [-3, 10, 1, [-2, 2, 4, 6, 8]] };
    var TYP = {
      basis: ['in der Basis', 'Potenzgleichung'], expo: ['im Exponenten', 'Exponentialgleichung'], radikand: ['unter der Wurzel', 'Wurzelgleichung'],
      nenner: ['im Nenner', 'rationale Gleichung'], betrag: ['zwischen Betragsstrichen', 'Betragsgleichung'] };
    function loes(st, n, c){
      var w;
      if (st === 'basis'){ w = Math.pow(Math.abs(c), 1 / n); return n % 2 ? [c < 0 ? -w : w] : c > 0 ? [-w, w] : c === 0 ? [0] : []; }
      if (st === 'expo') return c > 0 ? [Math.log(c) / Math.log(n)] : [];
      if (st === 'radikand') return c >= 0 ? [c * c - n] : [];
      if (st === 'nenner') return c !== 0 ? [n / c] : [];
      return c > 0 ? [n - c, n + c] : c === 0 ? [n] : [];
    }
    function links(st, n){
      if (st === 'basis') return function(x){ return Math.pow(x, n); };
      if (st === 'expo') return function(x){ return Math.pow(n, x); };
      if (st === 'radikand') return function(x){ return x + n < 0 ? NaN : Math.sqrt(x + n); };
      if (st === 'nenner') return function(x){ return n / x; };
      return function(x){ return Math.abs(x - n); };
    }
    function linksText(st, n){
      return st === 'basis' ? 'x<sup>' + n + '</sup>' : st === 'expo' ? n + '<sup>x</sup>' : st === 'radikand' ? '√(x + ' + n + ')'
        : st === 'nenner' ? bruch(n, 'x') : '|x − ' + n + '|';
    }
    function methode(st, n){
      return st === 'basis' ? (n === 2 ? 'Wurzel ziehen' : n + '. Wurzel ziehen') : st === 'expo' ? 'Exponenten vergleichen oder logarithmieren'
        : st === 'radikand' ? 'quadrieren, dann Probe' : st === 'nenner' ? '𝔻 = ℝ ohne 0 notieren, mit dem Nenner multiplizieren' : 'zwei Fälle';
    }
    function grund(st, n, c){
      return st === 'basis' ? 'eine gerade Potenz ist nie negativ' : st === 'expo' ? 'eine Potenz von ' + n + ' ist immer positiv'
        : st === 'radikand' ? 'eine Wurzel ist nie negativ' : st === 'nenner' ? 'ein Bruch mit dem Zähler ' + n + ' wird nie null' : 'ein Betrag ist nie negativ';
    }
    function zust(){
      var st = wahl.value, n = +nr.value, c = +cr.value;
      nr.parentNode.querySelector('.sl-val').textContent = z(n); cr.parentNode.querySelector('.sl-val').textContent = z(c);
      return { st: st, n: n, c: c, L: loes(st, n, c), gesehen: gesehen };
    }
    function zeichnen(){
      var s = zust(), f = links(s.st, s.n), F = FENSTER[s.st];
      if (stand !== s.st){
        leeren(svg);
        K = Achsen(svg, { w: 300, h: 270, x0: F[0], x1: F[1], y0: -4, y1: 5, sx: F[2], sy: 1, xm: F[3], ym: [-3, -2, -1, 1, 2, 3, 4] });
        stand = s.st;
      }
      K.leeren();
      if (s.st === 'nenner'){ K.kurve(f, 'kurve', F[0], -0.02); K.kurve(f, 'kurve', 0.02, F[1]); }
      else if (s.st === 'radikand') K.kurve(f, 'kurve', -s.n, F[1]);
      else K.kurve(f, 'kurve');
      K.kurve(function(){ return s.c; }, 'kurve k-orange');
      s.L.forEach(function(x, i){ K.punkt(x, s.c, 'p-gruen', 'x' + (gl(x, rund(x, 2)) ? ' = ' : ' ≈ ') + z(rund(x, 2)), i === 0 && s.L.length > 1 ? -8 : 8, s.c > 3.5 ? 16 : -9, i === 0 && s.L.length > 1 ? 'end' : 'start'); });
      rolle(fig, 'formel').innerHTML = '<span class="nb sim-gl">' + sp('tx-blau', linksText(s.st, s.n)) + ' = ' + sp('tx-orange', z(s.c)) + '</span>'
        + '<br><span class="nb">x steht ' + TYP[s.st][0] + ':</span> <span class="nb"><b>' + TYP[s.st][1] + '</b></span>'
        + '<br>Methode: ' + methode(s.st, s.n)
        + '<br><span class="nb">' + sp('tx-gruen', mengeZeile(s.L)) + '</span>' + (s.L.length ? '' : ' <span class="nb">— ' + grund(s.st, s.n, s.c) + '</span>');
      pruefen();
    }
    wahl.addEventListener('change', function(){ gesehen[wahl.value] = true; zeichnen(); });
    nr.addEventListener('input', zeichnen); cr.addEventListener('input', zeichnen);
    var sim = { zustand: zust, zeichnen: zeichnen,
      aufraeumen: function(){ for (var k in gesehen) delete gesehen[k]; gesehen.basis = true; wahl.value = 'basis'; } };
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Wähl nacheinander alle fünf Stellen für \\(x\\). Wie ändern sich Typ, Methode und Bild?', ok: function(s){ return Object.keys(s.gesehen).length === 5; } },
      { text: 'Bau eine Exponentialgleichung mit der Lösung \\(1\\).', ok: function(s){ return s.st === 'expo' && s.c === s.n; } },
      { text: 'Bau eine Potenzgleichung ohne Lösung.', ok: function(s){ return s.st === 'basis' && s.L.length === 0; } },
      { text: 'Bau eine Potenzgleichung mit genau einer Lösung, und zwar einer negativen.', ok: function(s){ return s.st === 'basis' && s.L.length === 1 && s.L[0] < 0; } },
      { text: 'Bau eine Wurzelgleichung ohne Lösung.', ok: function(s){ return s.st === 'radikand' && s.L.length === 0; } },
      { text: 'Bau eine Betragsgleichung mit genau einer Lösung.', ok: function(s){ return s.st === 'betrag' && s.L.length === 1; } },
      { text: 'Bau eine rationale Gleichung (\\(x\\) im Nenner) mit der Lösung \\(-2\\).', ok: function(s){ return s.st === 'nenner' && s.L.length === 1 && gl(s.L[0], -2); } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Umkehren, Schicht um Schicht (Umformer) ----------
     Nicht die Clip-Beispiele (3 · 2^x + 1 = 25, x⁴ = 81, x³ = −27, |x − 4| = 9, lg(x + 3) = 2, x(x − 3)(x + 2) = 0) und
     nicht die Kontrollfragen. Jede Aufgabe hat mindestens einen Fehlknopf mit eigener Rückmeldung. */
  var W3 = '\\mid \\sqrt[3]{\\phantom{x}}';
  umformerSim('sim2', [
    { text: 'Löse \\(2x^3 = 54\\).', k: {
      a: { z: '2x^3 = 54', frage: 'Um \\(x\\) liegen zwei Schichten: «hoch 3» und «mal 2». Welche liegt aussen?', w: [
        ['beidseitig \\(:2\\)', 'b', '\\mid :2'],
        ['3. Wurzel ziehen', '?Erlaubt, aber unhandlich: Dann steht \\(\\sqrt[3]{2} \\cdot x = \\sqrt[3]{54}\\) da. Trag zuerst die äussere Schicht ab, den Faktor \\(2\\).'],
        ['beidseitig \\(-2\\)', '?Erlaubt, aber es bringt nichts: Dann steht \\(2x^3 - 2 = 52\\) da. Die \\(2\\) ist ein Faktor: Die Umkehrung ist das Teilen.']] },
      b: { z: 'x^3 = 27', frage: 'Jetzt steht der Typ rein da. Welche Umkehrung passt?', w: [
        ['3. Wurzel ziehen', 'c', W3],
        ['beidseitig \\(:3\\)', '!\\(x^3\\) heisst \\(x \\cdot x \\cdot x\\), nicht \\(3 \\cdot x\\). Die Umkehrung von «hoch 3» ist die 3. Wurzel.'],
        ['Quadratwurzel ziehen', '!Die Quadratwurzel kehrt «hoch 2» um. Hier steht «hoch 3».']] },
      c: { z: 'x = 3', frage: 'Der Exponent ist ungerade. Gib die Lösungsmenge an:', L: [3],
        Lfalsch: [[[-3, 3], 'Rechne \\((-3)^3\\) nach: Das gibt \\(-27\\), nicht \\(27\\). Bei ungeradem Exponenten gibt es genau eine Lösung.'], [[9], '\\(9\\) wäre \\(27 : 3\\). Gesucht ist die Zahl, die hoch \\(3\\) genau \\(27\\) ergibt.']],
        probe: '2 \\cdot 3^3 = 2 \\cdot 27 = 54\\ \\checkmark' } } },
    { text: 'Löse \\(x^4 - 5 = 11\\).', k: {
      a: { z: 'x^4 - 5 = 11', w: [
        ['beidseitig \\(+5\\)', 'b', '\\mid +5'],
        ['4. Wurzel ziehen', '?Erlaubt, aber es hilft nicht: Dann steht \\(\\sqrt[4]{x^4 - 5} = \\sqrt[4]{11}\\) da, und die Wurzel einer Differenz lässt sich nicht gliedweise ziehen. Trag zuerst die äussere Schicht ab, das \\(-5\\).'],
        ['beidseitig \\(-5\\)', '?Erlaubt, aber ein Umweg: Dann steht links \\(x^4 - 10\\). Die Umkehrung von \\(-5\\) ist \\(+5\\).']] },
      b: { z: 'x^4 = 16', frage: 'Der Exponent ist gerade, die rechte Seite positiv. Wie viele Lösungen hat die Gleichung?', w: [
        ['eine', '!Rechne \\((-2)^4\\) nach: Auch das gibt \\(16\\).'],
        ['zwei', 'c', '\\mid \\pm\\sqrt[4]{\\phantom{x}}'],
        ['vier', '!Der Exponent zählt die Lösungen nicht. Nur \\(2\\) und \\(-2\\) geben hoch \\(4\\) genau \\(16\\).']] },
      c: { z: 'x = \\pm 2', L: [-2, 2],
        Lfalsch: [[[2], 'Auch \\(-2\\) ist eine Lösung: \\((-2)^4 = 16\\).'], [[-4, 4], 'Rechne nach: \\(4^4 = 256\\). Gesucht sind die Zahlen, die hoch \\(4\\) genau \\(16\\) ergeben.']],
        probe: '(\\pm 2)^4 - 5 = 16 - 5 = 11\\ \\checkmark' } } },
    { text: 'Löse \\(4 \\cdot 3^x = 108\\).', k: {
      a: { z: '4 \\cdot 3^x = 108', w: [
        ['beidseitig \\(:4\\)', 'b', '\\mid :4'],
        ['zusammenfassen: \\(12^x = 108\\)', '!Potenz vor Punkt: \\(4 \\cdot 3^x\\) ist nicht \\((4 \\cdot 3)^x\\). Mit \\(x = 2\\): \\(4 \\cdot 9 = 36\\), aber \\(12^2 = 144\\).'],
        ['beidseitig \\(-4\\)', '?Erlaubt, aber es bringt nichts: Die \\(4\\) ist ein Faktor. Die Umkehrung ist das Teilen.']] },
      b: { z: '3^x = 27', frage: '\\(x\\) steht im Exponenten. Schreib die rechte Seite als Potenz von \\(3\\): \\(27 = 3^n\\) mit',
        feld: { muster: '\\(n = \\) «n»', soll: { n: 3 }, nach: 'c', op: '\\mid 27 = 3^3',
          fehler: [[{ n: 9 }, '\\(3 \\cdot 9 = 27\\), aber gefragt ist: \\(3\\) hoch wie viel gibt \\(27\\)?']], tipp: 'Rechne \\(3 \\cdot 3 \\cdot 3\\).' } },
      c: { z: '3^x = 3^3', frage: 'Links und rechts steht dieselbe Basis. Wie weiter?', w: [
        ['Exponenten vergleichen', 'd', '\\mid \\text{Exponenten vergleichen}'],
        ['beidseitig \\(:3\\)', '!Die \\(3\\) ist hier die Basis, kein Faktor: \\(3^x : 3\\) ist \\(3^{x - 1}\\), nicht \\(x\\).']] },
      d: { z: 'x = 3', L: [3],
        Lfalsch: [[[9], '\\(9\\) wäre \\(27 : 3\\). Gesucht ist der Exponent: \\(3\\) hoch wie viel gibt \\(27\\)?'], [[27], '\\(27\\) ist der Wert der Potenz. Gesucht ist der Exponent.']],
        probe: '4 \\cdot 3^3 = 4 \\cdot 27 = 108\\ \\checkmark' } } },
    { text: 'Löse \\(|x - 3| + 2 = 9\\).', k: {
      a: { z: '|x - 3| + 2 = 9', w: [
        ['beidseitig \\(-2\\)', 'b', '\\mid -2'],
        ['Betragsstriche weglassen: \\(x - 3 + 2 = 9\\)', '!So geht der Fall verloren, in dem \\(x - 3\\) negativ ist. Stell zuerst den Betrag allein, dann unterscheide zwei Fälle.'],
        ['beidseitig \\(+3\\)', '?Erlaubt, aber es bringt nichts: Dann steht \\(|x - 3| + 5 = 12\\) da. Die \\(3\\) steht zwischen den Betragsstrichen; zuerst muss die äussere Schicht weg, das \\(+2\\).']] },
      b: { z: '|x - 3| = 7', frage: 'Der Betrag ist \\(7\\). Was kann zwischen den Betragsstrichen stehen?', w: [
        ['nur \\(7\\)', '!Auch \\(-7\\) hat den Betrag \\(7\\). So fehlt eine Lösung.'],
        ['\\(7\\) oder \\(-7\\)', 'c', '\\mid \\text{zwei Fälle}'],
        ['nur \\(-7\\)', '!Auch \\(7\\) hat den Betrag \\(7\\). So fehlt eine Lösung.']] },
      c: { z: 'x - 3 = 7 \\quad\\text{oder}\\quad x - 3 = -7', frage: 'Löse beide Fälle:',
        feld: { muster: 'Fall 1: \\(x = \\) «u»; Fall 2: \\(x = \\) «v»', soll: { u: 10, v: -4 }, nach: 'd', op: '\\mid +3',
          fehler: [[{ u: 4, v: -10 }, 'Die Umkehrung von \\(-3\\) ist \\(+3\\), in beiden Fällen.'], [{ u: 10, v: 4 }, 'Zweiter Fall: \\(-7 + 3 = -4\\), nicht \\(4\\).'], [{ u: 10, v: -10 }, 'Zweiter Fall: \\(-7 + 3 = -4\\). Die Lösungen liegen gleich weit von \\(3\\) entfernt, nicht von \\(0\\).']],
          tipp: 'Beidseitig \\(+3\\), in jedem Fall einzeln.' } },
      d: { z: 'x = 10 \\quad\\text{oder}\\quad x = -4', L: [-4, 10],
        Lfalsch: [[[10], 'Der zweite Fall gehört dazu: Auch \\(-4\\) erfüllt die Gleichung.'], [[-4], 'Der erste Fall gehört dazu: Auch \\(10\\) erfüllt die Gleichung.']],
        probe: '|10 - 3| + 2 = 9 \\text{ und } |-4 - 3| + 2 = 9\\ \\checkmark' } } },
    { text: 'Löse \\(\\log_2(x - 1) = 3\\).', k: {
      a: { z: '\\log_2(x - 1) = 3', frage: 'Zuerst die Definitionsmenge: Das Argument \\(x - 1\\) muss positiv sein. Das gilt für alle \\(x\\), die grösser sind als',
        feld: { muster: '«g»', soll: { g: 1 }, nach: 'b',
          fehler: [[{ g: -1 }, 'Setz \\(x = 0\\) ein: \\(0 - 1 = -1\\) ist nicht positiv.'], [{ g: 0 }, 'Setz \\(x = 0.5\\) ein: \\(0.5 - 1\\) ist negativ.']], tipp: 'Löse \\(x - 1 \\gt 0\\).' } },
      b: { frage: 'Also \\(\\mathbb{D} = \\,]1;\\ \\infty[\\). Welcher Schritt entfernt den Logarithmus?', w: [
        ['als Potenz schreiben: \\(x - 1 = 2^3\\)', 'c', '\\mid 2^{(\\ldots)}'],
        ['als Potenz schreiben: \\(x - 1 = 3^2\\)', '!Basis und Exponent sind vertauscht: \\(\\log_2\\) fragt «\\(2\\) hoch wie viel?». Die Basis ist \\(2\\), der Exponent \\(3\\).'],
        ['beidseitig \\(+1\\)', '?Erlaubt, aber es bringt nichts: Dann steht \\(\\log_2(x - 1) + 1 = 4\\) da. Die \\(1\\) steht im Argument des Logarithmus; zuerst muss die äussere Schicht weg, der Logarithmus.']] },
      c: { z: 'x - 1 = 8', w: [['beidseitig \\(+1\\)', 'd', '\\mid +1'],
        ['beidseitig \\(-1\\)', '?Erlaubt, aber ein Umweg: Dann steht links \\(x - 2\\). Die Umkehrung von \\(-1\\) ist \\(+1\\).']] },
      d: { z: 'x = 9', frage: 'Liegt \\(9\\) in \\(\\mathbb{D}\\)? Gib die Lösungsmenge an:', L: [9],
        Lfalsch: [[[7], 'Die Umkehrung von \\(-1\\) ist \\(+1\\): \\(8 + 1\\).'], [[], '\\(9\\) ist grösser als \\(1\\), liegt also in \\(\\mathbb{D}\\).']],
        probe: '\\log_2(9 - 1) = \\log_2 8 = 3\\ \\checkmark' } } },
    { text: 'Löse \\(x\\,(x - 4)(2x + 6) = 0\\).', k: {
      a: { z: 'x\\,(x - 4)(2x + 6) = 0', frage: 'Links steht ein Produkt, rechts null. Wie weiter?', w: [
        ['jeden Faktor einzeln null setzen', 'b', '\\mid \\text{Nullprodukt}'],
        ['beidseitig \\(:x\\)', '!Durch einen Term mit \\(x\\) zu teilen ist keine Äquivalenzumformung, denn er kann null sein: Die Lösung \\(0\\) ginge verloren.'],
        ['ausmultiplizieren', '?Erlaubt, aber dann steht \\(2x^3 - 2x^2 - 24x = 0\\) da, und die Faktoren, die du brauchst, sind weg.']] },
      b: { z: '\\begin{array}{l} x = 0 \\ \\text{ oder}\\\\ x - 4 = 0 \\ \\text{ oder}\\\\ 2x + 6 = 0 \\end{array}', frage: 'Löse den zweiten und den dritten Fall:',
        feld: { muster: '\\(x - 4 = 0\\): \\(x = \\) «u»; \\(2x + 6 = 0\\): \\(x = \\) «v»', soll: { u: 4, v: -3 }, nach: 'c',
          fehler: [[{ u: -4, v: 3 }, 'Vorzeichen: \\(x - 4 = 0\\) gilt für \\(x = 4\\), und \\(2x + 6 = 0\\) für \\(x = -3\\). Setz ein und prüf.'], [{ u: 4, v: 3 }, 'Dritter Fall: \\(2x = -6\\), also ist \\(x\\) negativ.'], [{ u: 4, v: -6 }, 'Dritter Fall: \\(2x = -6\\). Jetzt noch durch \\(2\\) teilen.']],
          tipp: 'Jeden Faktor einzeln gleich null setzen und nach \\(x\\) auflösen.' } },
      c: { z: '\\begin{array}{l} x = 0 \\ \\text{ oder}\\\\ x = 4 \\ \\text{ oder}\\\\ x = -3 \\end{array}', L: [-3, 0, 4],
        Lfalsch: [[[-3, 4], 'Auch der erste Faktor kann null sein: \\(x = 0\\) ist eine Lösung.']],
        probe: '\\begin{array}{l} x = 0:\\ 0 \\cdot (-4) \\cdot 6 = 0\\ \\checkmark\\\\ x = 4:\\ 4 \\cdot 0 \\cdot 14 = 0\\ \\checkmark\\\\ x = -3:\\ (-3) \\cdot (-7) \\cdot 0 = 0\\ \\checkmark \\end{array}' } } }
  ]);

  /* ---------- Kapitel 3: gefährliche Umformungen ----------
     Unterschied zur «Scheinlösungs-Grafik» der Themenseite (festes Beispiel √x = x − 2, Knopf «Ausgangsgleichung /
     quadriert»): Hier ist die Gerade verschiebbar; der gespiegelte Ast zeigt, woher der zweite Kandidat kommt, und
     die Zeile schreibt die Probe aus. Zweite Familie x² = k·x: was das Teilen durch x kostet.
     Familie A: 2√x = x − b — bewusst nicht das Clip-Beispiel √x = x − 2 und nicht √x = x aus dem Festhalten
     (Prüfung 26.12.2026, M6). Quadriert 4x = (x − b)², also x² − (2b + 4)x + b² = 0, Kandidaten b + 2 ± 2√(b + 1).
     Echt ist ein Kandidat genau dann, wenn x − b ≥ 0: der grössere immer, der kleinere für b ≤ 0. Für −1 < b ≤ 0
     sind beide echt (vier Reglerwerte: −0.75, −0.5, −0.25, 0), bei b = −1 berührt die Gerade die Kurve, darunter
     gibt es keinen Kandidaten (vier Reglerwerte). Start b = 3 (Kandidaten 1 und 9); Start k = 3. */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var svg = fig.querySelector('svg'), br = fig.querySelector('input[data-p="b"]'), kr = fig.querySelector('input[data-p="k"]');
    var fam = 'A', stand = '', K = null, besucht = {}, pruefen = function(){};
    function kandidaten(b){
      var D = b + 1;
      if (D < -1e-9) return [];
      if (Math.abs(D) < 1e-9) return [b + 2];
      return [b + 2 - 2 * Math.sqrt(D), b + 2 + 2 * Math.sqrt(D)];
    }
    function echt(x, b){ return x - b >= -1e-9; }
    function zust(){
      var b = +br.value, k = +kr.value;
      br.parentNode.querySelector('.sl-val').textContent = z(b); kr.parentNode.querySelector('.sl-val').textContent = z(k);
      var kand = kandidaten(b);
      return { fam: fam, b: b, k: k, kand: kand, L: kand.filter(function(x){ return echt(x, b); }), besucht: besucht };
    }
    function gerade(b){ return b === 0 ? 'x' : b > 0 ? 'x − ' + z(b) : 'x + ' + z(-b); }
    function zw(v){ return (gl(v, rund(v, 3)) ? '' : '≈ ') + z(rund(v, 3)); }
    function zeichnen(){
      var s = zust(), html;
      fig.querySelectorAll('[data-fam]').forEach(function(g){ g.hidden = g.dataset.fam !== fam; });
      if (stand !== fam){
        leeren(svg);
        if (fam === 'A'){ svg.setAttribute('viewBox', '0 0 330 270');
          K = Achsen(svg, { w: 330, h: 270, x0: -1, x1: 10, y0: -3, y1: 7, sx: 1, sy: 1, xm: [2, 4, 6, 8], ym: [-2, 2, 4, 6] }); }
        else { svg.setAttribute('viewBox', '0 0 300 264');
          K = Achsen(svg, { w: 300, h: 264, x0: -5, x1: 5, y0: -4, y1: 18, sx: 1, sy: 2, xm: [-4, -2, 2, 4], ym: [4, 8, 12, 16] }); }
        stand = fam;
      }
      K.leeren();
      if (fam === 'A'){
        K.kurve(function(x){ return x < 0 ? NaN : -2 * Math.sqrt(x); }, 'kurve k-strich', 0, 10);
        K.kurve(function(x){ return x < 0 ? NaN : 2 * Math.sqrt(x); }, 'kurve', 0, 10);
        K.kurve(function(x){ return x - s.b; }, 'kurve k-orange');
        s.kand.forEach(function(x){
          if (echt(x, s.b)) K.punkt(x, x - s.b, 'p-gruen', 'x ' + (gl(x, rund(x, 2)) ? '= ' : '≈ ') + z(rund(x, 2)), -8, -9, 'end');
          else K.punkt(x, x - s.b, 'p-rot', 'x ' + (gl(x, rund(x, 2)) ? '= ' : '≈ ') + z(rund(x, 2)), 9, 15, 'start');
        });
        html = '<span class="nb sim-gl">' + sp('tx-blau', '2√x') + ' = ' + sp('tx-orange', gerade(s.b)) + '</span><br><span class="nb">quadriert: 4x = ' + (s.b === 0 ? 'x²' : '(' + gerade(s.b) + ')²') + '</span><br>';
        if (!s.kand.length) html += 'Die Gerade trifft weder die Kurve noch ihr Spiegelbild: kein Kandidat.';
        else html += s.kand.map(function(x){
          var l = 2 * Math.sqrt(Math.max(0, x)), r = x - s.b;
          return '<span class="nb">Probe x ' + (gl(x, rund(x, 3)) ? '= ' : '≈ ') + z(rund(x, 3)) + ':</span> <span class="nb">links ' + zw(l) + ', rechts ' + zw(r) + (echt(x, s.b) ? ' ' + sp('tx-gruen', '✓') : ' ' + sp('tx-rot', '✗ Scheinlösung')) + '</span>'; }).join('<br>');
        html += '<br><span class="nb">' + sp('tx-gruen', mengeZeile(s.L)) + '</span>';
      } else {
        // Der Punkt (0 | 0) ist eine echte Lösung (grün gefüllt); der rote Rand sagt nur, dass das Teilen sie verliert.
        K.kurve(function(x){ return x * x; }, 'kurve');
        K.kurve(function(x){ return s.k * x; }, 'kurve k-orange');
        if (s.k !== 0){ K.punkt(s.k, s.k * s.k, 'p-gruen', 'x = ' + z(s.k), s.k > 0 ? -9 : 9, -6, s.k > 0 ? 'end' : 'start'); K.punkt(0, 0, 'p-gruen p-verloren', 'x = 0 (verloren)', 9, 16, 'start'); }
        else K.punkt(0, 0, 'p-gruen', 'x = 0', 9, 16, 'start');
        var kx = s.k === 1 ? 'x' : s.k === -1 ? '−x' : s.k === 0 ? '0 · x' : z(s.k) + 'x';
        html = '<span class="nb sim-gl">' + sp('tx-blau', 'x²') + ' = ' + sp('tx-orange', kx) + '</span><br>'
          + '<span class="nb">durch x geteilt: x = ' + z(s.k) + '</span> <span class="nb">' + (s.k !== 0 ? sp('tx-rot', '— die Lösung 0 geht verloren') : '— zufällig dieselbe Menge; erlaubt ist das Teilen trotzdem nicht') + '</span><br>'
          + '<span class="nb">ausgeklammert: ' + (s.k === 0 ? 'x · x = 0' : 'x · (' + gerade(s.k) + ') = 0') + '</span><br><span class="nb">' + sp('tx-gruen', mengeZeile(s.k === 0 ? [0] : [0, s.k])) + '</span>';
      }
      rolle(fig, 'formel').innerHTML = html;
      pruefen();
    }
    br.addEventListener('input', function(){ besucht[br.value] = true; zeichnen(); });
    kr.addEventListener('input', zeichnen);
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in besucht) delete besucht[k]; fam = 'A'; } };
    function A(f){ return function(s){ return s.fam === 'A' && f(s); }; }
    function B(f){ return function(s){ return s.fam === 'B' && f(s); }; }
    function nachB(){ fam = 'B'; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde \\(2\\sqrt{x} = x - b\\): Schieb die Gerade mit \\(b\\) nach ganz links und wieder nach ganz rechts. Wann erscheint ein roter Punkt?', ok: A(function(s){ return s.besucht[br.min] && s.besucht[br.max]; }) },
      { text: 'Stell \\(b\\) so ein, dass die Kandidaten \\(0.25\\) und \\(6.25\\) heissen. Welcher besteht die Probe?', ok: A(function(s){ return s.b === 1.25; }) },
      { text: 'Stell \\(b\\) so ein, dass es zwei verschiedene Kandidaten gibt und beide echte Lösungen sind.', ok: A(function(s){ return s.kand.length === 2 && s.L.length === 2; }) },
      { text: 'Stell \\(b\\) so ein, dass es gar keinen Kandidaten gibt.', ok: A(function(s){ return s.kand.length === 0; }) },
      { text: 'Jetzt \\(x^2 = k \\cdot x\\). Wer durch \\(x\\) teilt, erhält nur \\(x = k\\). Stell \\(k = -2\\) ein und vergleiche: Was liefert das Teilen, was das Ausklammern?', setup: nachB, ok: B(function(s){ return s.k === -2; }) },
      { text: 'Stell \\(k\\) so ein, dass nach dem Teilen durch \\(x\\) ausnahmsweise dieselbe Lösungsmenge dasteht.', setup: nachB, ok: B(function(s){ return s.k === 0; }) }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4: Lösungen zählen und einkreisen ----------
     Bild beider Seiten und darunter die Wertetabelle von f(x) = linke Seite − rechte Seite, mit Start und Step wie in
     der Tabellenfunktion des Rechners. Ein Vorzeichenwechsel zwischen zwei Nachbarzeilen kreist eine Lösung ein; ein
     Tipp auf eine Zeile macht ihr x zum neuen Start. Gleichung 3 (4/x = 2^x) zeigt die Grenze des Verfahrens: Über
     die Stelle x = 0, an der die linke Seite nicht definiert ist, wechselt das Vorzeichen ohne Lösung.
     Gleichung 1 ist x² = 2^x — bewusst nicht 2^x = x + 2 aus Clip und Festhalten (Prüfung 26.12.2026, M6).
     Lösungen (pruefe_zahlen.py): x² = 2^x: −0.766665, 2 und 4 · x³ = 3x + 1: −1.532089, −0.347296, 1.879385 ·
     4/x = 2^x: 1.457.
     Anzeige (Prüfung 26.12.2026, H1): Die Tabelle rundet auf 3 Nachkommastellen, ab Step 0.01 auf 5. Eine «0» steht
     nur da, wo der Wert genau null ist; sonst kommen so viele Stellen dazu, bis eine Ziffer bleibt, und links und
     rechts unterscheiden sich in jeder Zeile sichtbar, in der f(x) nicht null ist. Der Testhaken fig.__tabelle
     stellt jede Lage ein (pruefe_tabelle.mjs zählt alle durch). */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var svg = fig.querySelector('svg'), tb = fig.querySelector('table.wt tbody');
    var GLN = [
      { l: function(x){ return x * x; }, r: function(x){ return Math.pow(2, x); }, lt: 'x²', rt: '2<sup>x</sup>', ft: 'x² − 2<sup>x</sup>',
        fen: { x0: -3, x1: 5, y0: -2, y1: 18, sx: 1, sy: 2, xm: [-2, -1, 1, 2, 3, 4], ym: [4, 8, 12, 16] } },
      { l: function(x){ return x * x * x; }, r: function(x){ return 3 * x + 1; }, lt: 'x³', rt: '3x + 1', ft: 'x³ − (3x + 1)',
        fen: { x0: -3, x1: 3, y0: -9, y1: 9, sx: 1, sy: 3, xm: [-2, -1, 1, 2], ym: [-6, -3, 3, 6] } },
      { l: function(x){ return x === 0 ? NaN : 4 / x; }, r: function(x){ return Math.pow(2, x); }, lt: bruch(4, 'x'), rt: '2<sup>x</sup>', ft: bruch(4, 'x') + ' − 2<sup>x</sup>', pol: 0,
        fen: { x0: -4, x1: 4, y0: -9, y1: 9, sx: 1, sy: 3, xm: [-3, -2, -1, 1, 2, 3], ym: [-6, -3, 3, 6] } }
    ];
    var g = 0, start = -3, step = 1, stand = -1, K = null, pruefen = function(){}, ZEILEN = 11;
    function zeilen(){
      var G = GLN[g], aus = [];
      for (var i = 0; i < ZEILEN; i++){ var x = rund(start + i * step, 6), l = G.l(x), r = G.r(x); aus.push({ x: x, l: l, r: r, f: l - r }); }
      return aus;
    }
    function zust(){
      var R = zeilen(), wechsel = [], nullen = [];
      R.forEach(function(q, i){
        if (isNaN(q.f)) return;
        if (Math.abs(q.f) < 1e-9){ nullen.push(q.x); return; }
        var n = R[i + 1];
        if (n && !isNaN(n.f) && Math.abs(n.f) >= 1e-9 && q.f * n.f < 0) wechsel.push([q.x, n.x]);
      });
      return { g: g, start: start, step: step, zeilen: R, wechsel: wechsel, nullen: nullen };
    }
    /* Eine Zahl mit d Nachkommastellen, ohne Nullen am Ende; nie «0» für einen Wert, der nicht null ist. */
    function fest(v, d){
      if (Math.abs(v) < 1e-9) return '0';
      var r = rund(v, d);
      while (r === 0 && d < 12){ d++; r = rund(v, d); }
      var t = Math.abs(r).toFixed(d);
      if (t.indexOf('.') >= 0) t = t.replace(/0+$/, '').replace(/\.$/, '');
      return (r < 0 ? '−' : '') + t;
    }
    function zellen(q){                      // [links, rechts, f(x)] als Text
      if (isNaN(q.f)) return [isNaN(q.l) ? 'nicht definiert' : fest(q.l, 3), isNaN(q.r) ? 'nicht definiert' : fest(q.r, 3), 'nicht definiert'];
      var d = step < 0.05 ? 5 : 3;
      if (Math.abs(q.f) >= 1e-9) while (fest(q.l, d) === fest(q.r, d) && d < 12) d++;
      return [fest(q.l, d), fest(q.r, d), fest(q.f, d)];
    }
    function zeichnen(){
      var s = zust(), G = GLN[g], F = G.fen;
      if (stand !== g){
        leeren(svg);
        K = Achsen(svg, { w: 300, h: 240, x0: F.x0, x1: F.x1, y0: F.y0, y1: F.y1, sx: F.sx, sy: F.sy, xm: F.xm, ym: F.ym });
        stand = g;
      }
      K.leeren();
      var a = Math.max(F.x0, s.zeilen[0].x), b = Math.min(F.x1, s.zeilen[ZEILEN - 1].x);
      if (b > a) el(svg.lastChild.previousSibling, 'rect', { x: K.X(a), y: 0, width: K.X(b) - K.X(a), height: 240, 'class': 'tb-band' });
      if (G.pol != null){ K.kurve(G.l, 'kurve', F.x0, G.pol - 0.03); K.kurve(G.l, 'kurve', G.pol + 0.03, F.x1); } else K.kurve(G.l, 'kurve');
      K.kurve(G.r, 'kurve k-orange');
      s.wechsel.forEach(function(w){ if (w[0] >= F.x0 && w[1] <= F.x1){ K.senkrecht(w[0], 'tb-grenze'); K.senkrecht(w[1], 'tb-grenze'); } });
      s.nullen.forEach(function(x){ K.punkt(x, G.l(x), 'p-gruen', 'x = ' + z(x), 9, 14, 'start'); });
      var inW = {}, inN = {};
      s.wechsel.forEach(function(w){ inW[w[0]] = inW[w[1]] = true; }); s.nullen.forEach(function(x){ inN[x] = true; });
      tb.innerHTML = s.zeilen.map(function(q){
        var c = zellen(q);
        return '<tr class="' + (inN[q.x] ? 'wt-null' : inW[q.x] ? 'wt-wechsel' : '') + '" data-x="' + q.x + '" title="als neuen Start nehmen"><td><button type="button" class="wt-x" data-x="' + q.x + '">' + z(q.x) + '</button></td><td>'
          + c[0] + '</td><td>' + c[1] + '</td><td class="wt-f">' + c[2] + '</td></tr>'; }).join('');
      fig.querySelectorAll('[data-step]').forEach(function(bt){ bt.classList.toggle('aktiv', +bt.dataset.step === step); });
      var html = '<span class="nb sim-gl">' + sp('tx-blau', G.lt) + ' = ' + sp('tx-orange', G.rt) + '</span><br><span class="nb">f(x) = ' + G.ft + '</span><br><span class="nb">Start ' + z(start) + ', Step ' + z(step) + ':</span> ';
      var teile = s.nullen.map(function(x){ return '<span class="nb">' + sp('tx-gruen', 'f(' + z(x) + ') = 0: Lösung x = ' + z(x)) + '</span>'; })
        .concat(s.wechsel.map(function(w){ return '<span class="nb">Vorzeichenwechsel zwischen ' + z(w[0]) + ' und ' + z(w[1]) + '</span>'; }));
      rolle(fig, 'formel').innerHTML = html + (teile.length ? teile.join('; ') : 'kein Vorzeichenwechsel in diesen Zeilen');
      pruefen();
    }
    function setzeStart(v){ start = rund(Math.max(-8, Math.min(8, v)), 6); zeichnen(); }
    // Die ganze Zeile ist die Tippfläche (Prüfung 26.12.2026, M14); der Knopf in der ersten Zelle bleibt für die Tastatur.
    tb.addEventListener('click', function(ev){ var tr = ev.target.closest('tr[data-x]'); if (tr) setzeStart(+tr.dataset.x); });
    fig.querySelectorAll('[data-step]').forEach(function(bt){ bt.addEventListener('click', function(){ step = +bt.dataset.step; zeichnen(); }); });
    fig.querySelector('[data-a="zurueck"]').addEventListener('click', function(){ setzeStart(start - step); });
    fig.querySelector('[data-a="vor"]').addEventListener('click', function(){ setzeStart(start + step); });
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ g = 0; start = -3; step = 1; } };
    fig.__tabelle = function(nr, st, sp_){ g = nr; start = st; step = sp_; zeichnen(); return zust(); };     // Testhaken
    function lade(nr, st, sp_){ return function(){ g = nr; start = st; step = sp_; }; }
    function eing(nr, wurzel, fein){ return function(s){ return s.g === nr && s.step <= fein + 1e-9 && s.wechsel.some(function(w){ return w[0] < wurzel && wurzel < w[1]; }); }; }
    pruefen = Leiste(fig, [
      { text: 'Gleichung \\(x^2 = 2^x\\): In der Spalte \\(f(x)\\) steht zweimal genau \\(0\\); das sind zwei Lösungen. Einmal wechselt das Vorzeichen: Dort liegt die dritte. Tipp auf die Zeile vor dem Wechsel und wähl Step 0.1: Zwischen welchen Zehnteln liegt sie?', setup: lade(0, -3, 1), ok: eing(0, -0.766665, 0.1) },
      { text: 'Kreise dieselbe Lösung auf Hundertstel ein: Tipp wieder auf die Zeile vor dem Wechsel, dann Step 0.01.', setup: lade(0, -1, 0.1), ok: eing(0, -0.766665, 0.01) },
      { text: 'Gleichung \\(x^3 = 3x + 1\\): Zähl die Vorzeichenwechsel und vergleiche mit den Schnittpunkten im Bild. Kreise die grösste Lösung auf Zehntel ein.', setup: lade(1, -3, 1), ok: eing(1, 1.879385, 0.1) },
      { text: 'Gleichung \\(x^3 = 3x + 1\\): Kreise die kleinste Lösung auf Hundertstel ein.', setup: lade(1, -3, 1), ok: eing(1, -1.532089, 0.01) },
      { text: 'Gleichung \\(\\tfrac{4}{x} = 2^x\\): Die Tabelle zeigt zwei Vorzeichenwechsel, das Bild nur einen Schnittpunkt. Bei \\(x = 0\\) ist die linke Seite nicht definiert; dort springt \\(f\\), ohne null zu werden. Kreise die echte Lösung auf Zehntel ein.', setup: lade(2, -2.5, 1), ok: eing(2, 1.457, 0.1) }
    ], sim);
    zeichnen();
  })();

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function xp(q){ return q === 0 ? 'x' : q < 0 ? 'x - ' + (-q) : 'x + ' + q; }       // x + q
    function vz(q){ return q < 0 ? ' - ' + (-q) : ' + ' + q; }
    function lin(m, q){ return (m === 1 ? '' : m === -1 ? '-' : tz(m)) + 'x' + (q ? vz(q) : ''); }
    function zT(v){ return String(+v); }            // volle Genauigkeit: zahl() liest denselben Wert zurück
    function wurzel(n, r){ return (n === 2 ? '\\sqrt{' : '\\sqrt[' + n + ']{') + r + '}'; }
    function mT(L){ return L.length ? mengeText(L) : '{}'; }

    /* Feste Aufgaben, die eine Zufallsübung nicht treffen darf (HOWTO §15): Clips · Simulationen · Festhalten ·
       Aufgaben der Kapitel · Vortest · Gesamttest · Beispiele der Themenseite. Schlüssel sind Normalformen:
         po|a|n|c      a · xⁿ = c                    (typ, methode, potenz)
         ex|k|b|d|e    k · bˣ + d = e                (typ, methode, schichten)
         wz|a|c        √(x + a) = c                  (typ, methode)
         ra|a|p|c      a/(x − p) = c                 (typ, methode)
         be|a|c        |x + a| = c                   (typ, methode, betrag)
         lg|b|a|c      log_b(x + a) = c              (typ, methode)
         pr|p|q        (x − p)(x + q) = 0            (methode)
         lb|a|n|c      (x + a)/n = c                 (typ, Falle)
         le|b|n|c      bⁿ · x = c                    (typ, Falle)
         dm|art|m|q    Term mit m x + q im Nenner (n), unter der Wurzel (w), im Logarithmus (l)   (dmenge)
         ws|art|a|b    √(x + a) = x − b (art 1) bzw. = b − x (art 2)                               (schein)
         vl|2|p|q|r · vl|3|a|b   (x − p)(x + q) = r (x − p) · x (x + a) = b x                    (verlust)
         ek|p|q        x³ + p x = q                  (einkreisen)
         re|d|A        Rechteck: d länger als breit, Fläche A   (plausibel)
       scripts/lp/gleichungen-strategie/pruefe_sperre.mjs würfelt je Typ 20 000 Aufgaben und zählt Treffer (muss 0 sein). */
    var SPERRE = [
      /* SPERRE-AUTO:ANFANG — von sperre_fuellen.py aus Seite, Clips, PDFs und Themenseite gelesen, nicht von Hand ändern */
      'lg|10|-4|1', 'wz|5|3', 'wz|3|2', 'ex|1|7|0|49', 'be|-1|3', 'be|-6|4', 'ex|1|2|0|8', 'lg|10|3|2',
      'ex|1|5|0|125', 'ex|1|3|0|9', 'be|7|2', 'lb|4|7|2', 'po|1|2|64', 'ra|2|1|4', 'lg|3|0|2', 'ra|12|-4|3',
      'ex|4|3|0|108', 'ex|1|3|0|81', 'lb|1|4|3', 'po|1|2|16', 'ex|1|2|0|32', 'ex|1|2|0|4', 'le|5|2|75', 'po|1|6|50',
      'lg|2|-1|3', 'le|4|2|48', 'ra|9|2|3', 'lg|10|0|3', 'lg|3|0|4', 'wz|-4|6', 'po|1|2|49', 'le|2|3|40',
      'be|-4|9', 'po|1|7|49', 'be|-3|2', 'ra|6|2|3', 'po|1|2|36', 'po|1|3|64', 'be|2|6', 'po|2|2|18',
      'po|1|2|4', 'po|1|4|81', 'ra|6|-1|2', 'ra|8|-3|2', 'ra|7|-4|2', 'po|1|6|64', 'po|1|3|81', 'po|1|5|32',
      'po|3|4|48', 'po|1|2|25', 'lb|-5|3|2', 'po|1|2|9', 'pr|4|3', 'pr|3|1', 'pr|4|5', 'pr|3|3',
      'pr|5|3', 'ex|1|4|0|81', 'po|1|6|729', 'po|1|3|-27', 'po|1|3|-8', 'po|1|5|-243', 'po|2|3|54', 'be|3|-2',
      'ex|2|5|4|54', 'dm|l|1|-3', 'dm|w|1|-3', 'dm|w|-1|5', 'dm|w|2|-6', 'dm|w|-2|6', 'dm|l|2|8', 'ws|1|3|3',
      'ws|1|5|1', 'ws|1|7|5', 'vl|3|-6|2', 'vl|2|4|3|5', 'ra|12|-1|4', 'ra|10|1|2', 'lg|2|-5|4', 'be|2|7',
      'ra|12|1|4',
      /* SPERRE-AUTO:ENDE */
      // von Hand: Sachaufgaben, Leistenziele und Zwischenzeilen, die das Skript nicht als Aufgabengleichung liest
      // (Prüfung 26.12.2026, M4). Clip «Umkehren» und Festhalten 2: 3 · 2^x + 1 = 25 · Simulation 1, Aufgabe 6:
      // |x − n| = 0 · Umformer: |x − 3| = 7, x³ = 27, 3^x = 27, x⁴ = 16 · Festhalten 3 und Gesamttest: Wurzelgleichungen.
      're|1|20', 're|3|40', 'ek|1|5', 'ek|2|20', 'ex|3|2|1|25', 'be|-2|0', 'be|-3|0', 'be|-4|0', 'be|-5|0', 'be|-3|7',
      'po|1|3|27', 'ex|1|3|0|27', 'po|1|4|16', 'dm|n|1|2', 'dm|n|1|-3', 'dm|n|1|1', 'dm|n|1|-2', 'dm|n|1|5', 'dm|n|1|3', 'dm|n|1|-1', 'dm|n|1|-5'   /* Nenner fester Aufgaben: Der Schlüssel kennt den Zähler nicht, der Abgleich trifft sie darum nur selten */
    ];
    function gesperrt(T, A){ return T.schl && SPERRE.indexOf(T.schl(A)) >= 0; }

    /* Eine Gleichung eines Typs, an der nur der Typ abgelesen wird (die Zahlen müssen nicht «aufgehen»). */
    /* Lassen sich b und c als Potenzen derselben ganzen Basis schreiben (2^x = 8, 4^x = 8)? Dann genügt der Vergleich
       der Exponenten; sonst hilft nur der Logarithmus (Prüfung 26.12.2026, H2). */
    function gemBasis(b, c){
      for (var g = 2; g <= b; g++){
        var i = Math.log(b) / Math.log(g), j = Math.log(c) / Math.log(g);
        if (Math.round(i) >= 1 && Math.round(j) >= 1 && gl(i, Math.round(i)) && gl(j, Math.round(j))) return true;
      }
      return false;
    }
    var METHODE = { po: 'Wurzel ziehen', wz: 'quadrieren, dann Probe', ra: '𝔻 notieren, mal Nenner', be: 'zwei Fälle',
      lg: 'als Potenz schreiben', pr: 'Faktoren einzeln null setzen' };
    function gleichung(art){
      var a, b, c, n, p, q;
      if (art === 'po'){ n = zufallG(2, 7); c = zufallG(2, 99); a = zufall([1, 1, 2, 3, 5]);
        return { art: art, typ: 'Potenzgleichung', gl: (a > 1 ? a : '') + 'x^' + n + ' = ' + (a * c), schl: 'po|' + a + '|' + n + '|' + (a * c) }; }
      if (art === 'ex'){ b = zufallG(2, 9); a = zufall([1, 1, 3, 4, 6]);
        // je zur Hälfte: rechte Seite ist eine Potenz der Basis (pot = Exponent) oder mit ihr nicht vergleichbar (pot = 0)
        if (Math.random() < 0.5){ n = b <= 3 ? zufallG(2, 5) : b <= 5 ? zufallG(2, 3) : 2; c = Math.pow(b, n); }
        else { n = 0; do { c = zufallG(2, 200); } while (gemBasis(b, c)); }
        return { art: art, typ: 'Exponentialgleichung', pot: n, b: b, a: a, c: c, gl: (a > 1 ? a + ' \\cdot ' : '') + b + '^x = ' + (a * c), schl: 'ex|' + a + '|' + b + '|0|' + (a * c) }; }
      if (art === 'wz'){ a = zufallG(-9, 9) || 4; c = zufallG(2, 9);
        return { art: art, typ: 'Wurzelgleichung', gl: '\\sqrt{' + xp(a) + '} = ' + c, schl: 'wz|' + a + '|' + c }; }
      if (art === 'ra'){ a = zufallG(2, 24); p = zufallG(-8, 8) || 5; c = zufallG(2, 9);
        return { art: art, typ: 'rationale Gleichung', gl: '\\dfrac{' + a + '}{' + xp(-p) + '} = ' + c, schl: 'ra|' + a + '|' + p + '|' + c }; }
      if (art === 'be'){ a = zufallG(-9, 9) || 7; c = zufallG(1, 12);
        return { art: art, typ: 'Betragsgleichung', gl: '|' + xp(a) + '| = ' + c, schl: 'be|' + a + '|' + c }; }
      if (art === 'lg'){ b = zufall([10, 10, 2, 3, 5]); a = zufallG(-6, 9); c = zufallG(1, 4);
        return { art: art, typ: 'Logarithmusgleichung', gl: (b === 10 ? '\\lg' : '\\log_' + b) + '(' + xp(a) + ') = ' + c, schl: 'lg|' + b + '|' + a + '|' + c }; }
      if (art === 'pr'){ p = zufallG(1, 9); q = zufallG(1, 9);
        return { art: art, typ: 'Produktform', gl: '(' + xp(-p) + ')(' + xp(q) + ') = 0', schl: 'pr|' + p + '|' + q }; }
      if (art === 'lb'){ a = zufallG(-9, 9) || 2; n = zufallG(2, 9); c = zufallG(2, 9);
        return { art: art, typ: 'linear', falle: 'rationale Gleichung', gl: '\\dfrac{' + xp(a) + '}{' + n + '} = ' + c, schl: 'lb|' + a + '|' + n + '|' + c }; }
      b = zufallG(2, 5); n = zufallG(2, 3); c = Math.pow(b, n) * zufallG(2, 9);
      return { art: 'le', typ: 'linear', falle: 'Exponentialgleichung', gl: b + '^' + n + ' \\cdot x = ' + c, schl: 'le|' + b + '|' + n + '|' + c };
    }

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      /* Typ bestimmen. Zwei Fallen: ein Bruch mit Zahlennenner und eine Potenz ohne x machen die Gleichung nicht
         rational bzw. exponentiell; sie bleibt linear. */
      'typ': { felder: ['typ'], muster: 'Typ: {typ:linear|Potenzgleichung|Exponentialgleichung|Wurzelgleichung|rationale Gleichung|Betragsgleichung|Logarithmusgleichung}',
        schl: function(A){ return A.schl; },
        neu: function(){
          var A = gleichung(zufall(['po', 'po', 'ex', 'ex', 'wz', 'wz', 'ra', 'ra', 'be', 'be', 'lg', 'lg', 'lb', 'lb', 'le']));
          A.text = 'Wo steht \\(x\\)? Bestimme den Typ von \\(' + A.gl + '\\).';
          return A; },
        merkmal: { 'linear': 'Linear heisst: \\(x\\) steht nur in der ersten Potenz, nicht im Exponenten, im Nenner, unter einer Wurzel, zwischen Betragsstrichen oder im Logarithmus. Wo steht \\(x\\) hier?',
          'Potenzgleichung': 'Bei einer Potenzgleichung steht \\(x\\) in der Basis einer Potenz mit einem Exponenten grösser als \\(1\\). Wo steht \\(x\\) hier?',
          'Exponentialgleichung': 'Bei einer Exponentialgleichung steht \\(x\\) im Exponenten. Eine Potenz ohne \\(x\\) ist nur eine Zahl. Wo steht \\(x\\) hier?',
          'Wurzelgleichung': 'Bei einer Wurzelgleichung steht \\(x\\) unter der Wurzel. Wo steht \\(x\\) hier?',
          'rationale Gleichung': 'Bei einer rationalen Gleichung steht \\(x\\) im Nenner. Ein Bruch mit einer Zahl im Nenner genügt nicht. Wo steht \\(x\\) hier?',
          'Betragsgleichung': 'Bei einer Betragsgleichung steht \\(x\\) zwischen Betragsstrichen. Wo steht \\(x\\) hier?',
          'Logarithmusgleichung': 'Bei einer Logarithmusgleichung steht \\(x\\) im Argument eines Logarithmus. Wo steht \\(x\\) hier?' },
        fehler: function(A){ var M = this.merkmal; return Object.keys(M).filter(function(t){ return t !== A.typ; }).map(function(t){ return [{ typ: t }, 'steht']; }); },
        pruefen: function(A, e){ return e.typ === A.typ ? null : this.merkmal[e.typ]; },
        wo: { po: 'x steht in der Basis', ex: 'x steht im Exponenten', wz: 'x steht unter der Wurzel', ra: 'x steht im Nenner', be: 'x steht zwischen Betragsstrichen',
          lg: 'x steht im Argument des Logarithmus', lb: 'im Nenner steht nur eine Zahl', le: 'die Potenz enthält kein x' },
        loesung: function(A){ return '\\text{' + A.typ + ': ' + this.wo[A.art] + '}'; } },

      /* Zur Gleichung die Methode wählen (ohne die Fallen, dafür mit der Produktform). Bei der Exponentialgleichung
         entscheidet die rechte Seite: Potenz der Basis → Exponenten vergleichen, sonst logarithmieren. */
      'methode': { felder: ['m'], muster: 'Methode: {m:Wurzel ziehen|Exponenten vergleichen|logarithmieren|quadrieren, dann Probe|𝔻 notieren, mal Nenner|zwei Fälle|als Potenz schreiben|Faktoren einzeln null setzen}',
        schl: function(A){ return A.schl; },
        neu: function(){
          var A = gleichung(zufall(['po', 'ex', 'ex', 'wz', 'ra', 'be', 'lg', 'pr']));
          A.m = A.art === 'ex' ? (A.pot ? 'Exponenten vergleichen' : 'logarithmieren') : METHODE[A.art];
          A.text = 'Welche Methode passt zu \\(' + A.gl + '\\)?';
          return A; },
        wann: { 'Wurzel ziehen': '\\(x\\) in der Basis einer Potenz steht', 'Exponenten vergleichen': '\\(x\\) im Exponenten steht und die rechte Seite eine Potenz derselben Basis ist',
          'logarithmieren': '\\(x\\) im Exponenten steht und die rechte Seite keine Potenz der Basis ist', 'quadrieren, dann Probe': '\\(x\\) unter einer Wurzel steht',
          '𝔻 notieren, mal Nenner': '\\(x\\) im Nenner steht', 'zwei Fälle': '\\(x\\) zwischen Betragsstrichen steht', 'als Potenz schreiben': '\\(x\\) im Argument eines Logarithmus steht',
          'Faktoren einzeln null setzen': 'links ein Produkt und rechts null steht' },
        exp: function(m){ return m === 'Exponenten vergleichen' || m === 'logarithmieren'; },
        fehler: function(A){ var T = this; return Object.keys(this.wann).filter(function(m){ return m !== A.m; }).map(function(m){
          return [{ m: m }, A.art === 'ex' && T.exp(m) ? (A.pot ? 'ohne Logarithmus' : 'keine Potenz von') : 'passt, wenn']; }); },
        pruefen: function(A, e){
          if (e.m === A.m) return null;
          if (A.art === 'ex' && this.exp(e.m)){
            var vor = A.a > 1 ? 'Teil zuerst durch \\(' + A.a + '\\): \\(' + A.b + '^x = ' + A.c + '\\). ' : '';
            if (A.pot) return vor + 'Hier geht es ohne Logarithmus: \\(' + A.c + ' = ' + A.b + '^{' + A.pot + '}\\). Stehen links und rechts Potenzen derselben Basis, vergleichst du die Exponenten.';
            var p = Math.floor(Math.log(A.c) / Math.log(A.b) + 1e-9);
            return vor + '\\(' + A.c + '\\) ist keine Potenz von \\(' + A.b + '\\): \\(' + A.b + '^{' + p + '} = ' + Math.pow(A.b, p) + '\\) und \\(' + A.b + '^{' + (p + 1) + '} = ' + Math.pow(A.b, p + 1) + '\\). Die Exponenten lassen sich nicht vergleichen; hier hilft der Logarithmus.';
          }
          return 'Diese Methode passt, wenn ' + this.wann[e.m] + '. Schau nochmals hin: Wo steht \\(x\\) hier?'; },
        loesung: function(A){
          if (A.art === 'ex') return '\\text{Exponentialgleichung, }' + (A.pot ? A.c + ' = ' + A.b + '^{' + A.pot + '}\\text{: Exponenten vergleichen}' : A.c + '\\text{ ist keine Potenz von }' + A.b + '\\text{: logarithmieren}');
          return '\\text{' + (A.art === 'pr' ? 'Produkt gleich null' : A.typ) + ': ' + A.m.replace('𝔻', '}\\mathbb{D}\\text{') + '}'; } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      /* k · xⁿ = k · c mit c = ±aⁿ (k = 1 oder ein Vorfaktor 2, 3, 5: zuerst teilen). Gerader Exponent: zwei Lösungen
         (c > 0) oder keine (c < 0); ungerader: genau eine. Der Vorfaktor hält den Wurfraum gross, obwohl die Sperrliste
         die kleinen Potenzen wegnimmt (Prüfung 26.12.2026, M5). Mit Vorfaktor ist a ≥ 3 bei n = 2, sonst fiele der
         Fehlwert c : n mit a zusammen. */
      'potenz': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'po|' + A.k + '|' + A.n + '|' + (A.k * A.c); },
        eingabe: function(A){ return { L: mT(A.L) }; },
        neu: function(){
          var n = zufall([2, 3, 3, 4, 4, 5, 6, 6]), k = zufall([1, 1, 2, 3, 5]), a;
          if (k === 1) a = n === 2 ? zufallG(4, 15) : n === 3 ? zufallG(2, 10) : n === 4 ? zufallG(2, 6) : n === 5 ? zufallG(2, 5) : zufallG(2, 4);
          else a = n === 2 ? zufallG(3, 12) : n === 3 ? zufallG(2, 6) : n === 4 ? zufallG(2, 4) : n === 5 ? zufallG(2, 3) : zufallG(2, 3);
          var neg = Math.random() < 0.4, c = (neg ? -1 : 1) * Math.pow(a, n);
          var L = n % 2 ? [neg ? -a : a] : neg ? [] : [-a, a];
          return { n: n, a: a, k: k, c: c, L: L, text: 'Löse \\(' + (k > 1 ? k : '') + 'x^' + n + ' = ' + tz(k * c) + '\\) und gib die Lösungsmenge an.' }; },
        fehler: function(A){
          var f = [[{ L: '{' + zT(A.c / A.n) + '}' }, 'Faktor']];
          if (A.n % 2 === 0 && A.c > 0) f.push([{ L: '{' + A.a + '}' }, 'gerade']);
          if (A.n % 2 === 0 && A.c < 0) f.push([{ L: '{' + (-A.a) + '}' }, 'gerade'], [{ L: mT([-A.a, A.a]) }, 'gerade']);
          if (A.n % 2 === 1) f.push([{ L: mT([-A.a, A.a]) }, 'ungerade'], [{ L: '{' + (-A.L[0]) + '}' }, 'Vorzeichen']);
          if (A.n % 2 === 1 && A.c < 0) f.push([{ L: '{}' }, 'ungerade']);
          return f; },
        pruefen: function(A, e){
          var m = menge(e.L), n = A.n;
          if (m.kaputt || m.alle) return m.xgleich ? 'Gefragt ist die Lösungsmenge, zum Beispiel <code>{-2; 2}</code> statt <code>x = 2</code>.' : 'Lösungsmenge wie <code>{-2; 2}</code>, <code>{3}</code> oder <code>{}</code>.';
          if (mengeGleich(m, A.L)) return null;
          var vor = A.k > 1 ? 'Teil zuerst durch \\(' + A.k + '\\): \\(x^' + n + ' = ' + tz(A.c) + '\\). ' : '';
          if (mengeGleich(m, [A.c / n])) return vor + '\\(x^' + n + '\\) heisst: \\(x\\) steht ' + n + '-mal als Faktor da, nicht \\(' + n + ' \\cdot x\\). Die Umkehrung ist die ' + (n === 2 ? 'Wurzel' : n + '. Wurzel') + '.';
          if (n % 2 === 0 && A.c > 0) return vor + (mengeGleich(m, [A.a]) ? 'Der Exponent ist gerade: Auch \\((' + (-A.a) + ')^' + n + '\\) gibt \\(' + A.c + '\\). Es sind zwei Lösungen.'
            : 'Der Exponent ist gerade, die rechte Seite positiv: Gesucht sind die zwei Zahlen, die hoch \\(' + n + '\\) genau \\(' + A.c + '\\) ergeben.');
          if (n % 2 === 0) return vor + 'Der Exponent ist gerade: Eine gerade Potenz ist nie negativ. Rechne \\((' + (-A.a) + ')^' + n + '\\) nach.';
          if (mengeGleich(m, [-A.a, A.a])) return vor + 'Der Exponent ist ungerade: Rechne \\(' + kl(-A.L[0]) + '^' + n + '\\) nach. Das Vorzeichen bleibt erhalten, es gibt genau eine Lösung.';
          if (mengeGleich(m, [-A.L[0]])) return vor + 'Vorzeichen: \\(' + kl(-A.L[0]) + '^' + n + ' = ' + tz(-A.c) + '\\), nicht \\(' + tz(A.c) + '\\).';
          if (!m.werte.length) return vor + 'Der Exponent ist ungerade: Eine negative Zahl hoch \\(' + n + '\\) bleibt negativ. Es gibt genau eine Lösung.';
          return vor + 'Gesucht ist die Zahl, die hoch \\(' + n + '\\) genau \\(' + tz(A.c) + '\\) ergibt. Probier kleine ganze Zahlen.'; },
        loesung: function(A){
          var n = A.n, vor = A.k > 1 ? 'x^' + n + ' = ' + tz(A.c) + ';\\quad ' : '';
          if (n % 2 === 0 && A.c < 0) return vor + '\\text{gerader Exponent, rechte Seite negativ: }' + mengeTex([]);
          return vor + (n % 2 ? 'x = ' + (A.c < 0 ? '-' : '') : 'x = \\pm') + wurzel(n, Math.abs(A.c)) + ' = ' + (n % 2 ? tz(A.L[0]) : '\\pm ' + A.a) + ';\\quad ' + mengeTex(A.L); } },

      /* |x + a| = c: zwei Fälle (c > 0), ein Fall (c = 0), keine Lösung (c < 0). */
      'betrag': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'be|' + A.a + '|' + A.c; },
        eingabe: function(A){ return { L: mT(A.L) }; },
        neu: function(){
          var a = zufall([-9, -8, -7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8, 9]), art = zufall(['pos', 'pos', 'pos', 'pos', 'null', 'neg']);
          var c = art === 'pos' ? zufallG(1, 12) : art === 'null' ? 0 : -zufallG(1, 9);
          var L = c > 0 ? [-a - c, -a + c] : c === 0 ? [-a] : [];
          return { a: a, c: c, L: L, text: 'Löse \\(|' + xp(a) + '| = ' + tz(c) + '\\) und gib die Lösungsmenge an.' }; },
        fehler: function(A){
          var a = A.a, c = A.c, f = [];
          if (c > 0){ f.push([{ L: '{' + (-a + c) + '}' }, 'Fall'], [{ L: mT([a - c, a + c]) }, 'Vorzeichen']);
            if (c !== Math.abs(a)) f.push([{ L: mT([c - a, a - c]) }, 'entfernt']); }
          else if (c === 0) f.push([{ L: '{}' }, 'null'], [{ L: '{' + a + '}' }, 'Vorzeichen']);
          else f.push([{ L: mT([-a - c, -a + c]) }, 'nie negativ'], [{ L: '{' + (-a) + '}' }, 'nie negativ']);
          return f; },
        pruefen: function(A, e){
          var m = menge(e.L), a = A.a, c = A.c;
          if (m.kaputt || m.alle) return m.xgleich ? 'Gefragt ist die Lösungsmenge, zum Beispiel <code>{-5; 3}</code>.' : 'Lösungsmenge wie <code>{-5; 3}</code>, <code>{2}</code> oder <code>{}</code>.';
          if (mengeGleich(m, A.L)) return null;
          if (c < 0) return 'Ein Betrag ist nie negativ: Keine Zahl macht die linke Seite zu \\(' + tz(c) + '\\).';
          if (c === 0){
            if (!m.werte.length) return 'Ein Betrag kann null sein: genau dann, wenn zwischen den Strichen null steht. Löse \\(' + xp(a) + ' = 0\\).';
            if (mengeGleich(m, [a])) return 'Vorzeichen: Löse \\(' + xp(a) + ' = 0\\). Die Umkehrung von \\(' + (a < 0 ? '-' : '+') + Math.abs(a) + '\\) ist \\(' + (a < 0 ? '+' : '-') + Math.abs(a) + '\\).';
            return 'Zwischen den Strichen muss null stehen: Löse \\(' + xp(a) + ' = 0\\). Bei \\(0\\) fallen beide Fälle zusammen.';
          }
          if (m.werte.length === 1 && (gl(m.werte[0], -a + c) || gl(m.werte[0], -a - c))) return 'Das ist erst ein Fall. Zwischen den Strichen kann \\(' + c + '\\) stehen oder \\(' + (-c) + '\\).';
          if (mengeGleich(m, [a - c, a + c])) return 'Vorzeichen: Löse \\(' + xp(a) + ' = ' + c + '\\) und \\(' + xp(a) + ' = ' + (-c) + '\\). Die Umkehrung von \\(' + (a < 0 ? '-' : '+') + Math.abs(a) + '\\) ist \\(' + (a < 0 ? '+' : '-') + Math.abs(a) + '\\).';
          if (mengeGleich(m, [c - a, a - c])) return 'Die zwei Lösungen liegen gleich weit von \\(' + tz(-a) + '\\) entfernt, nicht von \\(0\\). Löse beide Fälle einzeln.';
          return 'Zwei Fälle: \\(' + xp(a) + ' = ' + c + '\\) oder \\(' + xp(a) + ' = ' + (-c) + '\\). Löse beide und mach die Probe.'; },
        loesung: function(A){
          if (A.c < 0) return '\\text{Ein Betrag ist nie negativ: }' + mengeTex([]);
          if (A.c === 0) return xp(A.a) + ' = 0;\\quad ' + mengeTex(A.L);
          return xp(A.a) + ' = ' + A.c + ' \\text{ oder } ' + xp(A.a) + ' = ' + (-A.c) + ';\\quad ' + mengeTex(A.L); } },

      /* k · bˣ + d = e: von aussen nach innen abtragen, dann den Exponenten bestimmen. */
      'schichten': { felder: ['p', 'x'], muster: 'Wert der Potenz: {p}; x = {x}',
        schl: function(A){ return 'ex|' + A.k + '|' + A.b + '|' + A.d + '|' + A.e; },
        eingabe: function(A){ return { p: String(A.p), x: String(A.x) }; },
        neu: function(){
          var b = zufall([2, 2, 3, 3, 4, 5, 10]), x = b === 2 ? zufallG(2, 6) : b === 3 ? zufallG(2, 4) : zufallG(2, 3);
          var k = zufallG(2, 6), d = zufall([-9, -8, -7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8, 9]), p = Math.pow(b, x);
          return { b: b, x: x, k: k, d: d, p: p, e: k * p + d,
            text: 'Löse \\(' + k + ' \\cdot ' + b + '^x' + vz(d) + ' = ' + (k * p + d) + '\\): Stell zuerst die Potenz \\(' + b + '^x\\) allein, dann bestimme \\(x\\).' }; },
        fehler: function(A){
          var f = [[{ p: zT((A.e + A.d) / A.k), x: String(A.x) }, 'Umkehrung'], [{ p: zT(A.e / A.k - A.d), x: String(A.x) }, 'aussen']];
          if (!gl(A.p / A.b, A.x)) f.push([{ p: String(A.p), x: zT(A.p / A.b) }, 'hoch']);
          return f; },
        pruefen: function(A, e){
          var g = (A.d < 0 ? '-' : '+') + Math.abs(A.d), u = (A.d < 0 ? '+' : '-') + Math.abs(A.d);
          if (!gl(e.p, A.p)){
            if (gl(e.p, (A.e + A.d) / A.k)) return 'Erste Schicht: Die Umkehrung von \\(' + g + '\\) ist \\(' + u + '\\).';
            if (gl(e.p, A.e / A.k - A.d)) return 'Von aussen nach innen: zuerst \\(' + u + '\\) auf beiden Seiten, erst dann \\(:' + A.k + '\\).';
            return 'Trag die Schichten von aussen nach innen ab: zuerst \\(' + u + '\\), dann \\(:' + A.k + '\\). Was bleibt für \\(' + A.b + '^x\\)?';
          }
          if (gl(e.x, A.x)) return null;
          if (gl(e.x, A.p / A.b)) return 'Der Wert der Potenz stimmt. \\(x\\) steht im Exponenten: Gesucht ist, \\(' + A.b + '\\) hoch wie viel \\(' + A.p + '\\) ergibt, nicht \\(' + A.p + ' : ' + A.b + '\\).';
          return 'Der Wert der Potenz stimmt. Schreib \\(' + A.p + '\\) als Potenz von \\(' + A.b + '\\): \\(' + A.b + '\\) hoch wie viel gibt \\(' + A.p + '\\)?'; },
        loesung: function(A){ return A.k + ' \\cdot ' + A.b + '^x = ' + (A.e - A.d) + '\\ \\Rightarrow\\ ' + A.b + '^x = ' + A.p + ' = ' + A.b + '^{' + A.x + '}\\ \\Rightarrow\\ x = ' + A.x; } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      /* Definitionsbedingung: Nenner ≠ 0, Radikand ≥ 0, Argument des Logarithmus > 0. Innen steht m x + q. */
      'dmenge': { felder: ['z', 'g'], muster: 'x {z:≠|≥|>|≤|<} {g}',
        schl: function(A){ return 'dm|' + A.art + '|' + A.m + '|' + A.q; },
        eingabe: function(A){ return { z: A.z, g: String(A.g) }; },
        neu: function(){
          var art = zufall(['n', 'w', 'w', 'l', 'l']), m = zufall([1, 1, 1, 2, 3, -1, -1, -2]), g = zufall([-9, -8, -7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8, 9]), q = -m * g;
          var innen = m < 0 ? q + ' - ' + (m === -1 ? '' : -m) + 'x' : lin(m, q);
          var term = art === 'n' ? '\\dfrac{' + zufallG(2, 9) + '}{' + innen + '}' : art === 'w' ? '\\sqrt{' + innen + '}' : '\\lg(' + innen + ')';
          var zc = art === 'n' ? '≠' : art === 'w' ? (m > 0 ? '≥' : '≤') : (m > 0 ? '>' : '<');
          return { art: art, m: m, q: q, g: g, z: zc, innen: innen, term: term, text: 'Für welche \\(x\\) ist \\(' + term + '\\) definiert?' }; },
        streng: { '≥': '>', '≤': '<', '>': '≥', '<': '≤' }, dreh: { '≥': '≤', '≤': '≥', '>': '<', '<': '>' },
        fehler: function(A){
          var f = [[{ z: A.z, g: String(-A.g) }, 'Löse']];
          if (A.art === 'n') f.push([{ z: '>', g: String(A.g) }, 'Nenner'], [{ z: '≥', g: String(A.g) }, 'Nenner']);
          else { f.push([{ z: this.streng[A.z], g: String(A.g) }, A.art === 'w' ? 'Wurzel' : 'Argument'], [{ z: this.dreh[A.z], g: String(A.g) }, 'Richtung'], [{ z: '≠', g: String(A.g) }, 'mehr weg']); }
          return f; },
        pruefen: function(A, e){
          if (e.z === A.z && gl(e.g, A.g)) return null;
          if (!gl(e.g, A.g)) return 'Die Grenze stimmt noch nicht: Löse \\(' + A.innen + ' = 0\\). Setz deine Zahl ein und prüf, ob wirklich \\(0\\) herauskommt.';
          if (A.art === 'n') return 'Ein Nenner darf nur nicht null sein; positiv und negativ sind beide erlaubt. Es fällt genau eine Zahl weg.';
          if (e.z === '≠') return 'Hier fällt mehr weg als eine Zahl: ' + (A.art === 'w' ? 'Der Radikand darf nicht negativ sein.' : 'Das Argument muss positiv sein.') + ' Auf welcher Seite der Grenze gilt das?';
          var strengE = e.z === '>' || e.z === '<', obenE = e.z === '>' || e.z === '≥', obenA = A.z === '>' || A.z === '≥';
          if (obenE !== obenA) return 'Richtung: Setz eine Zahl von deiner Seite der Grenze in \\(' + A.innen + '\\) ein. Ist das Ergebnis ' + (A.art === 'w' ? 'nicht negativ' : 'positiv') + '?';
          return A.art === 'w' ? 'Setz die Grenze \\(' + tz(A.g) + '\\) ein: Unter der Wurzel steht dann \\(0\\), und \\(\\sqrt{0} = 0\\) ist erlaubt. Die Grenze gehört dazu.'
            : 'Setz die Grenze \\(' + tz(A.g) + '\\) ein: Das Argument wäre \\(0\\), und \\(\\lg 0\\) gibt es nicht. Die Grenze gehört nicht dazu.'; },
        tex: { '≠': '\\neq', '≥': '\\geq', '≤': '\\leq', '>': '\\gt', '<': '\\lt' },
        loesung: function(A){ return A.innen + ' ' + (A.art === 'n' ? '\\neq' : A.art === 'w' ? '\\geq' : '\\gt') + ' 0\\ \\Rightarrow\\ x ' + this.tex[A.z] + ' ' + tz(A.g); } },

      /* √(x + a) = x − b (art 1) oder = b − x (art 2): Kandidaten sind gegeben, die Probe entscheidet.
         art 1: echte Lösung s = b + r mit √(s + a) = r, zweiter Kandidat t = b + 1 − r; t ist echt genau für r ≤ 1.
         art 2: echte Lösung s = b − r (r ≥ 2), zweiter Kandidat t = b + r + 1 ist immer Scheinlösung. */
      'schein': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return 'ws|' + A.art + '|' + A.a + '|' + A.b; },
        eingabe: function(A){ return { L: mT(A.L) }; },
        neu: function(){
          var art = zufall([1, 1, 2]), b = zufallG(-3, 6), r, s, t, a, L;
          if (art === 1){ r = zufall([1, 1, 2, 2, 3, 3, 4, 5]); s = b + r; a = r * r - s; t = b + 1 - r; L = r <= 1 ? [s, t] : [s]; }
          else { r = zufallG(2, 5); s = b - r; a = r * r - s; t = b + r + 1; L = [s]; }
          if (a === 0 || b === 0) return TYPEN['schein'].neu();
          var rechts = art === 1 ? xp(-b) : tz(b) + ' - x', kand = [s, t].sort(function(u, v){ return u - v; });
          return { art: art, a: a, b: b, s: s, t: t, r: r, L: L, kand: kand, rechts: rechts,
            text: 'Quadrieren von \\(\\sqrt{' + xp(a) + '} = ' + rechts + '\\) führt auf die Kandidaten \\(' + tz(kand[0]) + '\\) und \\(' + tz(kand[1]) + '\\). Mach für beide die Probe in der Ausgangsgleichung und gib die Lösungsmenge an.' }; },
        seiten: function(A, x){ return [Math.sqrt(x + A.a), A.art === 1 ? x - A.b : A.b - x]; },
        fehler: function(A){
          var f = [[{ L: '{}' }, 'besteht']];
          if (A.L.length === 1) f.push([{ L: mT([A.s, A.t]) }, 'Probe mit'], [{ L: '{' + A.t + '}' }, 'Probe mit']);
          else f.push([{ L: '{' + A.s + '}' }, 'Auch'], [{ L: '{' + A.t + '}' }, 'Auch']);
          return f; },
        pruefen: function(A, e){
          var m = menge(e.L), T = this;
          if (m.kaputt || m.alle) return m.xgleich ? 'Gefragt ist die Lösungsmenge, zum Beispiel <code>{4}</code>.' : 'Lösungsmenge wie <code>{4}</code>, <code>{1; 4}</code> oder <code>{}</code>.';
          if (mengeGleich(m, A.L)) return null;
          var fremd = m.werte.filter(function(v){ return !gl(v, A.s) && !gl(v, A.t); });
          if (fremd.length) return 'In Frage kommen nur die beiden Kandidaten \\(' + tz(A.kand[0]) + '\\) und \\(' + tz(A.kand[1]) + '\\).';
          if (!m.werte.length) return 'Mindestens ein Kandidat besteht die Probe. Setz beide in die Ausgangsgleichung ein, links und rechts getrennt.';
          var falsch = m.werte.filter(function(v){ return !A.L.some(function(u){ return gl(u, v); }); });
          if (falsch.length) return 'Probe mit \\(' + tz(falsch[0]) + '\\): Links steht eine Wurzel, also keine negative Zahl. Was steht rechts?';
          var fehlt = A.L.filter(function(v){ return !m.werte.some(function(u){ return gl(u, v); }); })[0], w = T.seiten(A, fehlt);
          return 'Auch \\(' + tz(fehlt) + '\\) besteht die Probe: links \\(' + tz(w[0]) + '\\), rechts \\(' + tz(w[1]) + '\\). Quadrieren bringt nicht immer eine Scheinlösung.'; },
        loesung: function(A){ var T = this; return A.kand.map(function(x){ var w = T.seiten(A, x); return 'x = ' + tz(x) + ':\\ ' + tz(w[0]) + (gl(w[0], w[1]) ? ' = ' + tz(w[1]) + '\\ \\checkmark' : ' \\neq ' + tz(w[1])); }).join(';\\quad ') + ';\\quad ' + mengeTex(A.L); } },

      /* Verlorene Lösung: Jemand hat durch einen Term mit x geteilt. Gesucht ist die vollständige Lösungsmenge.
         Zwei Bauarten; x² = k x fehlt hier mit Absicht (Clip, Simulation 3 und Festhalten zeigen es schon). */
      'verlust': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return A.schl; },
        eingabe: function(A){ return { L: mT(A.L) }; },
        neu: function(){
          var art = zufall([2, 3]), p, q, r, a, b;
          if (art === 2){ p = zufallG(1, 8); q = zufallG(1, 8); r = zufallG(2, 9);
            if (r - q === p || r - q === -p || r === q) return TYPEN['verlust'].neu();
            return { art: 2, schl: 'vl|2|' + p + '|' + q + '|' + r, rest: r - q, weg: p, L: [p, r - q], durch: '(x - ' + p + ')', gl: '(x - ' + p + ')(x + ' + q + ') = ' + r + '(x - ' + p + ')',
              text: 'Jemand löst \\((x - ' + p + ')(x + ' + q + ') = ' + r + '(x - ' + p + ')\\), teilt durch \\((x - ' + p + ')\\) und erhält \\(x = ' + tz(r - q) + '\\). Gib die vollständige Lösungsmenge an.' }; }
          a = zufall([-8, -7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8]); b = zufallG(2, 9);
          if (b === a) return TYPEN['verlust'].neu();
          return { art: 3, schl: 'vl|3|' + a + '|' + b, rest: b - a, weg: 0, L: [0, b - a], durch: 'x', gl: 'x\\,(' + xp(a) + ') = ' + b + 'x',
            text: 'Jemand löst \\(x\\,(' + xp(a) + ') = ' + b + 'x\\), teilt durch \\(x\\) und erhält \\(x = ' + tz(b - a) + '\\). Gib die vollständige Lösungsmenge an.' }; },
        fehler: function(A){
          var f = [[{ L: '{' + A.rest + '}' }, 'übrig'], [{ L: '{' + A.weg + '}' }, 'weiterhin']];
          if (A.art === 2) f.push([{ L: mT([-A.weg, A.rest]) }, 'Vorzeichen']);
          return f; },
        pruefen: function(A, e){
          var m = menge(e.L);
          if (m.kaputt || m.alle) return m.xgleich ? 'Gefragt ist die Lösungsmenge, zum Beispiel <code>{0; 5}</code>.' : 'Lösungsmenge wie <code>{0; 5}</code>.';
          if (mengeGleich(m, A.L)) return null;
          if (mengeGleich(m, [A.rest])) return 'Das ist nur, was nach dem Teilen übrig bleibt. Für welches \\(x\\) ist der Term \\(' + A.durch + '\\) null? Setz diese Zahl in die Ausgangsgleichung ein.';
          if (mengeGleich(m, [A.weg])) return 'Das ist die verlorene Lösung. Die Lösung \\(x = ' + tz(A.rest) + '\\) gilt weiterhin: Beide gehören in die Menge.';
          if (A.art === 2 && mengeGleich(m, [-A.weg, A.rest])) return 'Vorzeichen: \\(' + A.durch + '\\) wird null für \\(x = ' + A.weg + '\\), nicht für \\(x = ' + (-A.weg) + '\\).';
          return 'Geteilt wurde durch \\(' + A.durch + '\\). Dieser Term kann null sein: Für welches \\(x\\)? Diese Zahl und \\(' + tz(A.rest) + '\\) bilden zusammen die Lösungsmenge.'; },
        loesung: function(A){ return (A.art === 2 ? '(x - ' + A.weg + ')(x ' + (A.rest < 0 ? '+ ' + (-A.rest) : '- ' + A.rest) + ') = 0' : 'x\\,(' + xp(-A.rest) + ') = 0') + ';\\quad ' + mengeTex(A.L); } },

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      /* x³ + p x = q mit p > 0 (genau eine Lösung): In der Tabelle von f(x) = x³ + p x − q den Vorzeichenwechsel finden.
         Step 1 oder Step 0.1; sechs Zeilen. */
      'einkreisen': { felder: ['u', 'v'], muster: 'zwischen x = {u} und x = {v}',
        schl: function(A){ return 'ek|' + A.p + '|' + A.q; },
        eingabe: function(A){ return { u: zT(A.u), v: zT(A.v) }; },
        neu: function(){
          var p = zufallG(1, 4), u0 = zufallG(-2, 3), lo = u0 * u0 * u0 + p * u0, hi = (u0 + 1) * (u0 + 1) * (u0 + 1) + p * (u0 + 1);
          var q = zufallG(lo + 1, hi - 1), fein = Math.random() < 0.5, step = fein ? 0.1 : 1, u = u0, start, rows = [], i;
          function f(x){ return x * x * x + p * x - q; }
          if (q === 0) return TYPEN['einkreisen'].neu();
          if (fein){ for (i = 0; i < 10; i++) if (f(rund(u0 + i / 10, 1)) < 0 && f(rund(u0 + (i + 1) / 10, 1)) > 0){ u = rund(u0 + i / 10, 1); break; }
            if (i === 10) return TYPEN['einkreisen'].neu(); }                                 // Lösung genau auf einem Zehntel
          start = rund(u - zufallG(1, 3) * step, 1);
          for (i = 0; i < 6; i++){ var x = rund(start + i * step, 1); rows.push([x, rund(f(x), 3)]); }
          var fu = rund(f(u), 3), fv = rund(f(u + step), 3), xs = rows.map(function(r){ return r[0]; }).concat([rund(start - step, 1), rund(start + 6 * step, 1)]);
          function istX(w){ return xs.some(function(x){ return gl(x, w); }); }
          if (istX(fu) && istX(fv)) return TYPEN['einkreisen'].neu();                      // die f-Werte sähen aus wie zwei x-Werte der Tabelle
          var tab = '<table class="wt wt-klein"><tr><th>\\(x\\)</th><th>\\(f(x)\\)</th></tr>' + rows.map(function(r){ return '<tr><td>' + z(r[0]) + '</td><td>' + z(r[1]) + '</td></tr>'; }).join('') + '</table>';
          return { p: p, q: q, step: step, start: start, u: u, v: rund(u + step, 1), fu: rund(f(u), 3), fv: rund(f(u + step), 3),
            text: 'Gesucht ist die Lösung von \\(x^3 + ' + lin(p, 0) + ' = ' + tz(q) + '\\). Die Tabelle zeigt \\(f(x) = x^3 + ' + lin(p, 0) + vz(-q) + '\\) mit Start \\(' + tz(start) + '\\) und Step \\(' + step + '\\). Zwischen welchen zwei Nachbarzeilen liegt die Lösung?' + tab }; },
        fehler: function(A){ return [[{ u: zT(A.fu), v: zT(A.fv) }, 'x-Werte'], [{ u: zT(A.v), v: zT(rund(A.v + A.step, 1)) }, 'Vorzeichen'], [{ u: zT(rund(A.u - A.step, 1)), v: zT(A.v) }, 'enger']]; },
        pruefen: function(A, e){
          var lo = Math.min(e.u, e.v), hi = Math.max(e.u, e.v);
          if (gl(lo, A.u) && gl(hi, A.v)) return null;
          if (gl(lo, Math.min(A.fu, A.fv)) && gl(hi, Math.max(A.fu, A.fv))) return 'Das sind die Werte von \\(f\\). Gefragt sind die x-Werte der beiden Zeilen.';
          if (lo <= A.u + 1e-9 && hi >= A.v - 1e-9) return 'Die Lösung liegt in diesem Bereich, aber es geht enger: Nimm die zwei Nachbarzeilen, zwischen denen das Vorzeichen von \\(f(x)\\) wechselt.';
          return 'Zwischen diesen Zeilen wechselt das Vorzeichen von \\(f(x)\\) nicht. Such die Stelle, an der die Werte von negativ zu positiv springen.'; },
        loesung: function(A){ return 'f(' + tz(A.u) + ') = ' + tz(A.fu) + ' \\lt 0,\\quad f(' + tz(A.v) + ') = ' + tz(A.fv) + ' \\gt 0\\ \\Rightarrow\\ ' + tz(A.u) + ' \\lt x \\lt ' + tz(A.v); } },

      /* Plausibilität: Die Gleichung x (x + d) = A hat zwei Lösungen, nur eine ist eine Breite. */
      'plausibel': { felder: ['b', 'l'], muster: 'Breite = {b} m; Länge = {l} m',
        schl: function(A){ return 're|' + A.d + '|' + A.A; },
        eingabe: function(A){ return { b: String(A.b), l: String(A.l) }; },
        neu: function(){
          var b = zufallG(3, 15), d = zufallG(1, 9), F = b * (b + d);
          return { b: b, d: d, l: b + d, A: F,
            text: zufall(F < 45 ? ['Ein rechteckiges Beet', 'Ein rechteckiges Zimmer'] : F < 160 ? ['Ein rechteckiger Garten', 'Ein rechteckiger Saal'] : ['Ein rechteckiger Platz', 'Eine rechteckige Halle']) + ' ist ' + d + ' m länger als breit und hat ' + F + ' m² Fläche. Mit der Breite \\(x\\) gilt \\(x\\,(x + ' + d + ') = ' + F
              + '\\); die Gleichung hat die Lösungen \\(' + b + '\\) und \\(' + (-(b + d)) + '\\). Gib Breite und Länge an.' }; },
        fehler: function(A){ return [[{ b: String(-A.l), l: String(-A.b) }, 'negativ'], [{ b: String(A.l), l: String(A.b) }, 'vertauscht'], [{ b: String(A.b), l: String(A.b) }, 'länger'], [{ b: String(A.b), l: String(A.l + A.d) }, 'länger']]; },
        pruefen: function(A, e){
          if (gl(e.b, A.b) && gl(e.l, A.l)) return null;
          if (e.b < 0 || e.l < 0) return 'Eine Breite ist nicht negativ: Die Lösung \\(' + (-A.l) + '\\) erfüllt die Gleichung, passt aber nicht zur Aufgabe.';
          if (gl(e.b, A.l) && gl(e.l, A.b)) return 'Breite und Länge sind vertauscht: \\(x\\) steht für die Breite, die Länge ist grösser.';
          if (gl(e.b, A.b)) return 'Die Breite stimmt. Die Länge ist ' + A.d + ' m länger als die Breite: \\(x + ' + A.d + '\\).';
          return '\\(x\\) steht für die Breite. Welche der beiden Lösungen kann eine Breite sein? Die Länge ist dann \\(x + ' + A.d + '\\).'; },
        loesung: function(A){ return 'x = ' + A.b + '\\ (' + (-A.l) + ' \\text{ ist keine Breite});\\quad ' + A.b + ' \\text{ m} \\cdot ' + A.l + ' \\text{ m} = ' + A.A + ' \\text{ m}^2\\ \\checkmark'; } }
    };
    function wurf(T, nicht){                         // eine Aufgabe, die keiner festen Aufgabe und nicht der vorigen gleicht
      var A = T.neu();
      for (var v = 0; v < 200 && (gesperrt(T, A) || nicht != null && T.schl(A) === nicht); v++) A = T.neu();
      return A;
    }
    window.__lpTypen = TYPEN; window.__lpSperre = SPERRE; window.__lpWurf = wurf;        // Testhaken (pruefe_sperre.mjs)

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false;
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = wurf(T, A && T.schl ? T.schl(A) : null);
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '"' + (f === 'L' ? ' class="menge" placeholder="{ … }"' : '') + '>';
            return '<select aria-label="' + f + '" data-f="' + f + '"><option value="">?</option>' + wahl.split('|').map(function(w){ return '<option>' + w + '</option>'; }).join('') + '</select>';
          }); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        setzen(auf);
      }
      function pruefen(){
        if (geloest) return;
        var e = {}, leer = false, kaputt = false, komma = false, kommaL = false;
        ein.querySelectorAll('select').forEach(function(w){ e[w.dataset.f] = w.value; if (!w.value) leer = true; });
        ein.querySelectorAll('input').forEach(function(i){
          if (i.dataset.f === 'L'){ e.L = i.value; var mm = menge(i.value); if (mm.leer) leer = true; if (mm.komma) kommaL = true; return; }
          var r = zahl(i.value); e[i.dataset.f] = r.wert;
          if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; if (r.komma) komma = true;
          i.classList.toggle('falsch', !r.leer && isNaN(r.wert)); });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = 'Fülle alle Felder aus.'; return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>-3</code>, <code>0.5</code>, <code>1/2</code>.'; return; }
        if (kommaL){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = KOMMA; return; }   // weder richtig noch falsch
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

  /* ---------- Bilder in den Aufgaben ----------
     <svg class="mini" data-bild="name"> — beide Seiten einer Gleichung als Kurven, linke Seite blau, rechte orange.
     Gezeigt wird nur das Gegebene: keine markierten Schnittpunkte; der gespiegelte Ast nur, wo die Aufgabe ihn nennt (3b).
     Ohne «h» sind beide Achsen gleich skaliert; «potenz-2e» streckt die x-Achse (y reicht bis ±10) und schreibt den
     Wert der Waagrechten an («marke»), weil die Achsenzahl dort unter der Linie läge. */
  var BILDER = {
    'betrag-1d': { x0: -2, x1: 8, y0: -2, y1: 5, xm: [2, 4, 6], ym: [1, 3, 4], k: [function(x){ return Math.abs(x - 3); }, function(){ return 2; }] },
    'potenz-2e': { x0: -4, x1: 4, y0: -10, y1: 10, h: 200, sy: 2, xm: [-2, 2], ym: [-4, 4, 8], marke: [[3.85, -7.2, '−8']], k: [function(x){ return x * x * x; }, function(){ return -8; }] },
    'wurzel-3b': { x0: -3, x1: 5, y0: -3, y1: 4, xm: [-2, 2, 4], ym: [-2, 2], von: -1.5, k: [function(x){ return x < -1.5 ? NaN : Math.sqrt(2 * x + 3); }, function(x){ return x; }],
                   strich: function(x){ return x < -1.5 ? NaN : -Math.sqrt(2 * x + 3); } },
    'wurzel-4c': { x0: -6, x1: 8, y0: -3, y1: 5, xm: [-4, -2, 2, 4, 6], ym: [-2, 2, 4], von: -5, k: [function(x){ return x < -5 ? NaN : Math.sqrt(x + 5); }, function(x){ return x - 1; }] }
  };
  document.querySelectorAll('svg.mini[data-bild]').forEach(function(svg){
    var B = BILDER[svg.dataset.bild]; if (!B) return;
    var w = 220, h = B.h || Math.round(220 * (B.y1 - B.y0) / (B.x1 - B.x0));
    svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h); svg.setAttribute('role', 'img');
    var K = Achsen(svg, { w: w, h: h, x0: B.x0, x1: B.x1, y0: B.y0, y1: B.y1, sx: 1, sy: B.sy || 1, xm: B.xm, ym: B.ym, pfeil: 6 });
    if (B.strich) K.kurve(B.strich, 'kurve k-strich', B.von, B.x1);
    if (B.von != null) K.kurve(B.k[0], 'kurve', B.von, B.x1); else K.kurve(B.k[0], 'kurve');
    K.kurve(B.k[1], 'kurve k-orange');
    (B.marke || []).forEach(function(m){ el(svg, 'text', { x: K.X(m[0]), y: K.Y(m[1]), 'text-anchor': 'end', 'class': 'skala' }, m[2]); });
  });
})();
</script>
