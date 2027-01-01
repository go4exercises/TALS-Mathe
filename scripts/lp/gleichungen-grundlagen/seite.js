<script>
/* Leitprogramm Gleichungen: Grundlagen — Waage mit Regler (Kapitel 1), Umformer mit Waage (Kapitel 2), Umformer
   «Typ, Schritt, Probe» (Kapitel 3), Umformer «Ansatz» (Kapitel 4), Zahlenstrahl (Kapitel 5), je mit Aufgabenleiste;
   12 Übungstypen mit Rückmeldung; kleine Waagen und Zahlenstrahlen in den Aufgaben.
   Grundgerüst (Zahlen und Lösungsmengen lesen, Aufgabenleiste, Umformer, Übungsgerüst) wie im Leitprogramm Lineare
   Gleichungen (scripts/lp/lineare-gleichungen/seite.js). Notation wie auf der Themenseite 2.1: Lösungsmenge 𝕃 mit
   Strichpunkt, leere Menge {}, Grundmenge 𝔾, Definitionsmenge 𝔻, Intervalle ]a; b[.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Gleichung, linke Seite, Kisten (x) · orange = Umformung,
   rechte Seite, Grenze · grün = Lösungen · rot = Fehler, Scheinlösung · Tinte = Gewichte, Bezugslinien.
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
     Menge, «R» oder «ℝ» für alle Zahlen. Getrennt wird mit Strichpunkt; «0, 3» (Komma mit Leerschlag)
     gilt auch als Trenner. */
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
    var komma = /\d,\d/.test(t);
    t = t.replace(/^𝕃\s*=\s*/, '').replace(/^L\s*=\s*/i, '');
    if (/^(r|ℝ|\{\s*(r|ℝ)\s*\}|alle|alle zahlen)$/i.test(t)) return { alle: true, werte: [] };
    t = t.replace(/^\{/, '').replace(/\}$/, '').trim();
    if (!t || /^(leer|keine|∅)$/i.test(t)) return { werte: [], komma: komma };
    if (/^[a-z]\w*\s*=/i.test(t)) return { kaputt: true, xgleich: true };
    t = t.replace(/-\s+(?=[\d.])/g, '-');   // «- 3» wie «-3»
    var teile = t.split(/;|,\s+|\||\s+/), w = [];
    for (var i = 0; i < teile.length; i++){
      if (!teile[i].trim()) continue;
      var r = zahl(teile[i]); if (isNaN(r.wert)) return { kaputt: true };
      if (r.komma) komma = true;
      if (!w.some(function(v){ return gl(v, r.wert); })) w.push(r.wert);
    }
    return { werte: w, komma: komma };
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

  /* ---------- Waage ----------
     Tafelwaage als SVG (viewBox 0 0 300 150): je Schale Kisten (x, blau) und ein Gewichtsstück mit seiner Zahl (Tinte).
     zeichne([Kisten, Gewicht], [Kisten, Gewicht], neigung): neigung −1 … 1, positiv = rechte Schale sinkt.
     Unterschied zur Animation «Werkstatt-Waage» der Themenseite (eine feste Gleichung 4·x + 3 = 15): Hier wechseln die
     Gleichungen, x steht auch auf beiden Schalen, und in Kapitel 2 folgt die Waage jedem gewählten Umformungsschritt. */
  function Waage(svg){
    svg.setAttribute('viewBox', '0 0 300 150');
    var g = el(svg, 'g', {});
    function schale(cx, cy, last){
      el(g, 'line', { x1: cx, y1: cy + 12, x2: cx, y2: cy, 'class': 'wg-balken' });
      el(g, 'line', { x1: cx - 46, y1: cy, x2: cx + 46, y2: cy, 'class': 'wg-schale' });
      var n = last[0], gew = last[1], jeReihe = 3, reihen = Math.ceil(n / jeReihe);
      var breiteK = Math.min(n, jeReihe) * 20, breite = breiteK + (gew ? 34 : 0), x0 = cx - breite / 2, k;
      for (k = 0; k < n; k++){
        var sp_ = k % jeReihe, rh = Math.floor(k / jeReihe);
        var bx = x0 + sp_ * 20, by = cy - 19 - rh * 20;
        el(g, 'rect', { x: bx + 1, y: by, width: 17, height: 17, rx: 2, 'class': 'wg-kiste' });
        el(g, 'text', { x: bx + 9.5, y: by + 12.5, 'text-anchor': 'middle', 'class': 'wg-x' }, 'x');
      }
      if (gew){
        var gx = x0 + breiteK + 2;
        el(g, 'path', { d: 'M' + (gx + 4) + ' ' + (cy - 23) + ' H' + (gx + 26) + ' L' + (gx + 30) + ' ' + (cy - 2) + ' H' + gx + ' Z', 'class': 'wg-gewicht' });
        el(g, 'text', { x: gx + 15, y: cy - 8, 'text-anchor': 'middle', 'class': 'wg-zahl' }, z(gew));
      }
      if (!n && !gew) el(g, 'text', { x: cx, y: cy - 6, 'text-anchor': 'middle', 'class': 'wg-zahl' }, '0');
    }
    return function(links, rechts, neigung){
      while (g.firstChild) g.removeChild(g.firstChild);
      var w = Math.max(-1, Math.min(1, neigung || 0)) * 9 * Math.PI / 180, px = 150, py = 112, H = 98;
      var lx = px - H * Math.cos(w), ly = py - H * Math.sin(w), rx = px + H * Math.cos(w), ry = py + H * Math.sin(w);
      el(g, 'path', { d: 'M150 112 L138 141 H162 Z', 'class': 'wg-fuss' });
      el(g, 'line', { x1: 108, y1: 141, x2: 192, y2: 141, 'class': 'wg-balken' });
      el(g, 'line', { x1: lx, y1: ly, x2: rx, y2: ry, 'class': 'wg-balken' });
      el(g, 'circle', { cx: px, cy: py, r: 3.5, 'class': 'wg-achse' });
      schale(lx, ly - 12, links); schale(rx, ry - 12, rechts);
    };
  }
  function neigung(l, r){ return gl(l, r) ? 0 : Math.max(-1, Math.min(1, (r - l) / 6)) || (r > l ? 0.15 : -0.15); }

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
     Unterschied zur Themenseite («Äquivalenzumformungen Schritt für Schritt» in 2.1): Dort klickt man einen festen Weg
     durch. Hier wählen die Lernenden jeden Schritt selbst, füllen Lücken und geben am Schluss die Lösungsmenge ein;
     gültige andere Wege führen ebenfalls ans Ziel, Fehler bekommen eine eigene Rückmeldung (HOWTO-leitprogramme §8d).

     Eine Aufgabe ist ein kleiner Graph von Knoten:
       { z: 'LaTeX der Zeile' (fehlt bei reinen Frageknoten), frage: 'Text über den Knöpfen',
         wg: [Kisten links, Gewicht links, Kisten rechts, Gewicht rechts]            — Waage zu dieser Zeile (Kapitel 2)
         w: [[Knopftext, Ziel, Umformung, Hinweis] | [Knopftext, '!Rückmeldung', [Waage …, Neigung]] | [Knopftext, '?Umweg'], …]
         feld: { muster: 'x = «x»', soll: { x: 4 }, fehler: [[{…}, 'Text']], tipp: 'Text', nach: Ziel, op: Umformung }
         L: [Zahlen] | [] | 'R', probe: 'LaTeX', grund: 'Satz', antwort: 'Antwortsatz' } — Lösungsmenge eingeben
         dm: 'LaTeX' — Zeile ohne Umformung, die im Verlauf stehen bleibt (Definitionsmenge) }
     Die Umformung (z. B. '\\mid -4') steht wie im Heft rechts neben der Zeile, auf die sie wirkt. Platzhalter einer
     Lücke ist «f» (nicht {f}: geschweifte Klammern kommen in LaTeX vor). */
  function Umformer(fig, aufgaben){
    var verl = fig.querySelector('.uf-verlauf'), frage = fig.querySelector('.uf-frage'), wahl = fig.querySelector('.uf-wahl'),
        rueck = fig.querySelector('.uf-rueck'), zur = fig.querySelector('.uf-zurueck'), wsvg = fig.querySelector('svg.waage');
    var waage = wsvg ? Waage(wsvg) : null;
    var A = null, pfad = [], ops = [], fertig = false, pruefen = function(){};
    function knoten(id){ return A.k[id]; }
    function meldung(cls, html){ rueck.className = 'uf-rueck ' + cls; rueck.innerHTML = html; setzen(rueck); }
    function waageZeigen(kipp){
      if (!wsvg) return;
      var w = kipp || null;
      if (!w && A) for (var j = pfad.length - 1; j >= 0 && !w; j--) if (knoten(pfad[j]).wg) w = knoten(pfad[j]).wg;
      wsvg.style.display = w ? '' : 'none';
      wsvg.classList.toggle('gekippt', !!kipp);
      if (w) waage([w[0], w[1]], [w[2], w[3]], w[4] || 0);
    }
    function zeichnen(){
      if (!A){ verl.innerHTML = ''; frage.innerHTML = ''; wahl.innerHTML = ''; waageZeigen(); return; }
      var html = '', zeilen = [];
      // Die Umformung eines Frageknotens (ohne eigene Zeile) gehört zur letzten Zeile davor.
      // «dm» ist eine Zeile ohne Umformung (die Definitionsmenge): Sie bleibt im Verlauf stehen, die Umformung des
      // Knotens gehört weiterhin zur letzten Gleichungszeile davor.
      function letzteGl(){ for (var q = zeilen.length - 1; q >= 0; q--) if (!zeilen[q][2]) return zeilen[q]; return null; }
      pfad.forEach(function(id, j){
        if (knoten(id).z != null) zeilen.push([knoten(id).z, ops[j]]);
        else if (ops[j] && letzteGl()) letzteGl()[1] = ops[j];
        if (knoten(id).dm) zeilen.push([knoten(id).dm, '', true]);
      });
      zeilen.forEach(function(p){
        html += '<div class="uf-zeile"><span class="uf-gl">\\(' + p[0] + '\\)</span><span class="uf-op">' + (p[1] ? '\\(' + p[1] + '\\)' : '') + '</span></div>'; });
      verl.innerHTML = html;
      var K = knoten(pfad[pfad.length - 1]);
      zur.disabled = pfad.length < 2 || fertig;
      if (fertig){
        frage.innerHTML = '';
        wahl.innerHTML = '<div class="uf-loesung">\\(' + mengeTex(K.L) + '\\)</div>' + (K.probe ? '<p class="uf-probe">Probe: \\(' + K.probe + '\\)</p>' : '') + (K.grund ? '<p class="uf-probe">' + K.grund + '</p>' : '')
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
        frage.innerHTML = K.frage ? K.frage + ' <span class="uf-form">Schreibweise: Elemente mit Strichpunkt, leere Menge <code>{}</code>.</span>'
          : 'Gib die Lösungsmenge an — Elemente mit Strichpunkt, leere Menge {}, alle Zahlen R:';
        wahl.innerHTML = '<span class="uf-feld">\\(\\mathbb{L} = \\)<input type="text" class="uf-menge" inputmode="text" autocomplete="off" aria-label="Lösungsmenge" placeholder="{ … }"></span><button type="button" class="uf-pruefen">Prüfen</button>';
        wahl.querySelector('.uf-pruefen').addEventListener('click', mengePruefen);
        wahl.querySelector('input').addEventListener('keydown', function(ev){ if (ev.key === 'Enter') mengePruefen(); });
      }
      waageZeigen();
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
      if (typeof o[1] === 'string' && o[1].charAt(0) === '!'){
        waageZeigen(Array.isArray(o[2]) ? o[2] : null);      // einseitiger Eingriff: Die Waage kippt, bis neu gewählt wird
        return meldung('falsch', o[1].slice(1));
      }
      // '?': eine gültige Umformung, die hier ein Umweg ist — Hinweis (grau), kein Fehler
      if (typeof o[1] === 'string' && o[1].charAt(0) === '?'){ waageZeigen(); return meldung('hinweis', o[1].slice(1)); }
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
      if (e.kaputt) return meldung('hinweis', e.xgleich ? 'Gefragt ist die Lösungsmenge, zum Beispiel <code>{3}</code> statt <code>x = 3</code>.' : 'Trenne die Lösungen mit Strichpunkt: <code>{0; 3}</code>. Brüche als <code>1/3</code>.');
      if (mengeGleich(e, K.L)){
        fertig = true; meldung('richtig', '✓ Richtig' + (e.komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + '.'); zeichnen(); pruefen(); return;
      }
      var soll = K.L, t;
      // «{-4,4}» liest der Rechner als −4.4: bei mehreren Lösungen zuerst auf den Strichpunkt hinweisen (Prüfung M4)
      if (e.komma && soll !== 'R' && soll.length > 1) return meldung('hinweis', 'Das Komma wird als Dezimalzeichen gelesen. Trenne mehrere Lösungen mit Strichpunkt, zum Beispiel <code>{0; 3}</code>.');
      if (K.Lfalsch) for (var q = 0; q < K.Lfalsch.length; q++) if (mengeGleich(e, K.Lfalsch[q][0])) return meldung('falsch', K.Lfalsch[q][1]);
      if (soll === 'R') t = 'Die Aussage, die übrig bleibt, ist wahr — für <b>jede</b> Zahl. Schreib <code>R</code>.';
      else if (!soll.length) t = e.alle ? 'Nicht jede Zahl passt. Schau, was mit dem Kandidaten geschehen ist.' : 'Hat ein Kandidat die Probe bestanden und liegt er in der Definitionsmenge? Wenn nicht, bleibt keine Zahl übrig.';
      else if (e.alle) t = 'Nicht jede Zahl ist eine Lösung. Mach die Probe mit einer Zahl deiner Wahl.';
      else if (!e.werte.length) t = 'Die Lösungsmenge ist hier nicht leer. Welche Zahl hat die Probe bestanden?';
      else if (e.werte.length < soll.length && e.werte.every(function(w){ return soll.some(function(v){ return gl(v, w); }); })) t = 'Es fehlt eine Lösung: Insgesamt sind es ' + soll.length + '.';
      else if (K.z != null) t = 'Noch nicht. Lies die Lösung in der letzten Zeile ab und denk an das Vorzeichen.';
      else t = 'Noch nicht. Prüf jede Zahl deiner Menge mit der Probe.';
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
  var MAL0 = '!Das gibt \\(0 = 0\\), wahr für jede Zahl. Mit \\(0\\) multiplizieren ist keine Äquivalenzumformung: Aus der Gleichung mit genau einer Lösung würde eine, die jede Zahl erfüllt.';
  var DURCHX = '!Durch die Variable zu teilen ist keine Äquivalenzumformung, denn sie kann null sein: Dabei können Lösungen verloren gehen. Subtrahiere das Glied.';

  /* ---------- Kapitel 1: Waage mit Regler ----------
     Unterschied zur Animation «Werkstatt-Waage» der Themenseite: sechs Gleichungen statt einer, x auch auf beiden
     Schalen, eine Lösung zwischen zwei ganzen Zahlen und eine Gleichung ohne Lösung; die Zeile über dem Bild schreibt
     die Probe aus (beide Seiten getrennt). Startgleichung 4x + 3 = 15 wie im Clip; Start x = 0 löst keine Aufgabe
     (links b, rechts d, überall verschieden). Aufgabe 6 verlangt beide Enden des Reglers: Das linke gilt beim Start
     als besucht (der Regler steht dort), sonst gäbe das verlangte Ziehen von links nach rechts kein ✓ (Prüfung H1). Regler 0 … 8 in Schritten von 0.5: Lösungen 3, 5, 7, 3.5, 6 liegen darauf. */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var waage = Waage(fig.querySelector('svg.waage'));
    var xr = fig.querySelector('input[data-p="x"]');
    var bewegt = {}, besucht = {}, pruefen = function(){};
    var GL = [[4, 3, 0, 15], [3, 5, 0, 20], [2, 6, 1, 13], [5, 2, 3, 9], [1, 12, 3, 0], [2, 3, 2, 5]];   // a x + b = c x + d
    var nr = 0;
    xr.addEventListener('input', function(){ bewegt.x = true; besucht[xr.value] = true; zeichnen(); });
    function term(m, q){ var s = (m === 0 ? '' : m === 1 ? 'x' : z(m) + 'x'); if (q) s += s ? ' + ' + z(q) : z(q); return s || '0'; }
    function einsetzen(m, q, x){ var s = m === 0 ? '' : (m === 1 ? '' : z(m) + ' · ') + z(x); if (q) s += s ? ' + ' + z(q) : z(q); return s || '0'; }
    function zust(){
      var g = GL[nr], x = +xr.value, l = g[0] * x + g[1], r = g[2] * x + g[3];
      xr.parentNode.querySelector('.sl-val').textContent = z(x);
      return { nr: nr, x: x, l: l, r: r, gleich: gl(l, r), bewegt: bewegt, besucht: besucht };
    }
    var sim = { zustand: zust, zeichnen: zeichnen,
      aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; for (var j in besucht) delete besucht[j]; nr = 0; } };
    function zeichnen(){
      var s = zust(), g = GL[nr];
      waage([g[0], g[1]], [g[2], g[3]], neigung(s.l, s.r));
      var links = einsetzen(g[0], g[1], s.x), rechts = einsetzen(g[2], g[3], s.x);
      fig.querySelector('[data-rolle="formel"]').innerHTML = sp('tx-blau', term(g[0], g[1])) + ' = ' + sp('tx-orange', term(g[2], g[3]))
        + '<br><span class="nb">x = ' + z(s.x) + ' eingesetzt:</span> <span class="nb">links ' + links + (links === z(s.l) ? '' : ' = ' + z(s.l)) + ';</span> <span class="nb">rechts ' + rechts + (rechts === z(s.r) ? '' : ' = ' + z(s.r)) + ';</span> '
        + (s.gleich ? '<span class="nb">' + sp('tx-gruen', 'links = rechts:') + '</span> <span class="nb">' + sp('tx-gruen', 'Gleichgewicht') + '</span>'
          : s.l < s.r ? '<span class="nb">links &lt; rechts:</span> <span class="nb">links zu leicht</span>' : '<span class="nb">links &gt; rechts:</span> <span class="nb">links zu schwer</span>');
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde \\(4x + 3 = 15\\): Zieh an \\(x\\). Bei welchem Wert steht die Waage waagrecht?', ok: function(s){ return s.nr === 0 && s.bewegt.x; } },
      { text: 'Neue Gleichung \\(3x + 5 = 20\\): Stell \\(x\\) auf die Lösung.', setup: function(){ nr = 1; }, ok: function(s){ return s.nr === 1 && s.gleich; } },
      { text: 'Jetzt steht \\(x\\) auf beiden Seiten, \\(2x + 6 = x + 13\\): Stell \\(x\\) auf die Lösung.', setup: function(){ nr = 2; }, ok: function(s){ return s.nr === 2 && s.gleich; } },
      { text: 'Gleichung \\(5x + 2 = 3x + 9\\): Die Lösung ist keine ganze Zahl. Finde sie.', setup: function(){ nr = 3; }, ok: function(s){ return s.nr === 3 && s.gleich; } },
      { text: 'Gleichung \\(x + 12 = 3x\\): Stell \\(x\\) auf die Lösung.', setup: function(){ nr = 4; }, ok: function(s){ return s.nr === 4 && s.gleich; } },
      { text: 'Gleichung \\(2x + 3 = 2x + 5\\): Zieh \\(x\\) vom linken bis zum rechten Ende. Kommt die Waage je ins Gleichgewicht?', setup: function(){ nr = 5; besucht[xr.value] = true; }, ok: function(s){ return s.nr === 5 && s.besucht['0'] && s.besucht['8']; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Äquivalenzumformungen (Umformer mit Waage) ----------
     Startgleichungen sind nicht die Beispiele aus den Clips (4x + 3 = 15, x = 1 mal 0, x = 3 quadriert; x² = 16 und
     x² = 49 stehen in den Kontrollclips). Die ersten
     beiden Aufgaben laufen an der Waage mit; ein einseitiger Eingriff lässt sie kippen. */
  umformerSim('sim2', [
    { text: 'Löse \\(3x + 4 = 19\\). Die Waage macht jeden Schritt mit.', k: {
      a: { z: '3x + 4 = 19', wg: [3, 4, 0, 19], w: [['beidseitig \\(-4\\)', 'b', '\\mid -4'],
        ['nur links \\(-4\\)', '!Dann liegen links \\(3x\\) und rechts immer noch \\(19\\): Die Waage kippt. Die neue Gleichung \\(3x = 19\\) hat eine andere Lösung. Eine Äquivalenzumformung wirkt auf beide Seiten.', [3, 0, 0, 19, 1]],
        ['beidseitig \\(:3\\)', '?Erlaubt, gibt aber Brüche: \\(x + \\tfrac{4}{3} = \\tfrac{19}{3}\\). Einfacher: zuerst die Strichoperation rückgängig machen.']] },
      b: { z: '3x = 15', wg: [3, 0, 0, 15], w: [['beidseitig \\(:3\\)', 'c', '\\mid :3'],
        ['beidseitig \\(-3\\)', '?Erlaubt, aber es bringt nichts: Dann steht \\(3x - 3 = 12\\) da. \\(3x\\) heisst \\(3 \\cdot x\\): Die Gegenoperation ist \\(:3\\).']] },
      c: { z: 'x = 5', wg: [1, 0, 0, 5], L: [5], probe: '3 \\cdot 5 + 4 = 19\\ \\checkmark' } } },
    { text: 'Löse \\(2x + 5 = x + 9\\). Auch eine Kiste darf man von beiden Schalen nehmen.', k: {
      a: { z: '2x + 5 = x + 9', wg: [2, 5, 1, 9], w: [['beidseitig \\(-x\\)', 'b', '\\mid -x'], ['beidseitig \\(-5\\)', 'c', '\\mid -5'],
        ['beidseitig \\(:x\\)', DURCHX]] },
      b: { z: 'x + 5 = 9', wg: [1, 5, 0, 9], w: [['beidseitig \\(-5\\)', 'd', '\\mid -5'],
        ['nur rechts \\(-5\\)', '!Dann liegen links \\(x + 5\\) und rechts nur noch \\(4\\): Die Waage kippt nach links. Was du rechts wegnimmst, nimmst du auch links weg.', [1, 5, 0, 4, -1]]] },
      c: { z: '2x = x + 4', wg: [2, 0, 1, 4], w: [['beidseitig \\(-x\\)', 'd', '\\mid -x'],
        ['beidseitig \\(:2\\)', '?Erlaubt: \\(x = \\tfrac{x}{2} + 2\\). Aber rechts steht weiterhin ein Glied mit \\(x\\). Hol zuerst die Kiste von beiden Schalen.']] },
      d: { z: 'x = 4', wg: [1, 0, 0, 4], L: [4], probe: '2 \\cdot 4 + 5 = 13 \\text{ und } 4 + 9 = 13\\ \\checkmark' } } },
    { text: 'Löse \\(\\tfrac{x}{4} + 2 = 5\\).', k: {
      a: { z: '\\tfrac{x}{4} + 2 = 5', w: [['beidseitig \\(-2\\)', 'b', '\\mid -2'], ['beidseitig \\(\\cdot 4\\)', 'c', '\\mid \\cdot 4'],
        ['nur den Bruch mal \\(4\\): \\(x + 2 = 5\\)', '!Mal \\(4\\) heisst: die ganze linke und die ganze rechte Seite, also jedes Glied. Hier blieben die \\(2\\) und die \\(5\\) unverändert: keine Äquivalenzumformung.']] },
      b: { z: '\\tfrac{x}{4} = 3', w: [['beidseitig \\(\\cdot 4\\)', 'd', '\\mid \\cdot 4'],
        ['beidseitig \\(:4\\)', '?Erlaubt, aber dann steht \\(\\tfrac{x}{16} = \\tfrac{3}{4}\\) da. \\(\\tfrac{x}{4}\\) heisst \\(x : 4\\): Die Gegenoperation ist \\(\\cdot 4\\).']] },
      c: { z: 'x + 8 = 20', w: [['beidseitig \\(-8\\)', 'd', '\\mid -8'],
        ['beidseitig \\(+8\\)', '?Erlaubt, aber ein Umweg: Dann steht links \\(x + 16\\). Die Gegenoperation zu \\(+8\\) ist \\(-8\\).']] },
      d: { z: 'x = 12', L: [12], Lfalsch: [[[3], 'Das ist erst \\(\\tfrac{x}{4}\\). Gesucht ist \\(x\\).']], probe: '\\tfrac{12}{4} + 2 = 5\\ \\checkmark' } } },
    { text: 'Löse \\(6x - 9 = 15\\).', k: {
      a: { z: '6x - 9 = 15', w: [['beidseitig \\(+9\\)', 'b', '\\mid +9'], ['beidseitig \\(:3\\)', 'c', '\\mid :3'], ['beidseitig \\(\\cdot 0\\)', MAL0],
        ['beidseitig \\(-9\\)', '?Erlaubt, aber ein Umweg: Dann steht links \\(6x - 18\\). Die Gegenoperation zu \\(-9\\) ist \\(+9\\).']] },
      b: { z: '6x = 24', w: [['beidseitig \\(:6\\)', 'd', '\\mid :6'],
        ['beidseitig \\(-6\\)', '?Erlaubt, aber es bringt nichts: \\(6x\\) heisst \\(6 \\cdot x\\). Die Gegenoperation ist das Teilen.']] },
      c: { z: '2x - 3 = 5', w: [['beidseitig \\(+3\\)', 'c2', '\\mid +3']] },
      c2: { z: '2x = 8', w: [['beidseitig \\(:2\\)', 'd', '\\mid :2']] },
      d: { z: 'x = 4', L: [4], Lfalsch: [[[1], 'Rechne die Probe: \\(6 \\cdot 1 - 9\\) ist nicht \\(15\\).']], probe: '6 \\cdot 4 - 9 = 15\\ \\checkmark' } } },
    { text: 'Aus \\(x = 5\\) wird durch Quadrieren \\(x^2 = 25\\). Bleibt die Lösungsmenge gleich?', k: {
      a: { z: 'x = 5', frage: 'Beide Seiten werden quadriert. Ist das eine Äquivalenzumformung?',
        w: [['Ja: Auf beiden Seiten geschieht dasselbe.', '!Dasselbe auf beiden Seiten genügt nicht: Die Lösungsmenge muss gleich bleiben. Erfüllt \\(-5\\) die neue Gleichung \\(x^2 = 25\\)? Und die alte?'],
            ['Nein: Es kann eine Lösung dazukommen.', 'b', '\\mid \\text{quadrieren}']] },
      b: { z: 'x^2 = 25', frage: 'Mach die Probe mit \\(-5\\) in der neuen Gleichung:',
        feld: { muster: '\\((-5)^2 = \\) «q»', soll: { q: 25 }, nach: 'c',
          fehler: [[{ q: -25 }, 'Minus mal minus gibt plus: \\((-5) \\cdot (-5)\\).'], [{ q: -10 }, 'Quadrieren heisst mal sich selbst, nicht mal \\(2\\).'], [{ q: 10 }, 'Quadrieren heisst mal sich selbst, nicht mal \\(2\\).']],
          tipp: 'Rechne \\((-5) \\cdot (-5)\\).' } },
      c: { frage: 'Auch \\(-5\\) erfüllt die neue Gleichung. Gib die Lösungsmenge von \\(x^2 = 25\\) an:', L: [-5, 5],
        Lfalsch: [[[5], 'Auch \\(-5\\) erfüllt \\(x^2 = 25\\): Das hast du eben nachgerechnet.'], [[25], '\\(25\\) ist der Wert beider Seiten, nicht die Lösung.']] } } },
    { text: 'Aus \\(x + 1 = 5\\) wird nach «mal \\((x - 3)\\)» die Gleichung \\((x + 1)(x - 3) = 5(x - 3)\\). Bleibt die Lösungsmenge gleich?', k: {
      a: { z: 'x + 1 = 5', frage: 'Welche Lösung hat die Ausgangsgleichung?',
        feld: { muster: '\\(x = \\) «x»', soll: { x: 4 }, nach: 'b', op: '\\mid \\cdot (x - 3)',
          fehler: [[{ x: 6 }, 'Die Gegenoperation zu \\(+1\\) ist \\(-1\\).']], tipp: 'Beidseitig \\(-1\\).' } },
      b: { z: '(x + 1)(x - 3) = 5(x - 3)', frage: 'Die Ausgangsgleichung hat \\(\\mathbb{L} = \\{4\\}\\). Setz jetzt \\(x = 3\\) in die neue Gleichung ein:',
        feld: { muster: 'links: «l»; rechts: «r»', soll: { l: 0, r: 0 }, nach: 'c',
          fehler: [[{ l: 4, r: 5 }, 'Der Faktor \\((x - 3)\\) gehört auf beiden Seiten dazu: \\((3 + 1) \\cdot (3 - 3)\\) und \\(5 \\cdot (3 - 3)\\).']],
          tipp: 'Rechne \\((3 + 1) \\cdot (3 - 3)\\) und \\(5 \\cdot (3 - 3)\\).' } },
      c: { frage: 'Beide Seiten sind \\(0\\): Auch \\(3\\) erfüllt die neue Gleichung, und \\(4\\) erfüllt sie weiterhin (\\(5 \\cdot 1 = 5 \\cdot 1\\)). Gib ihre Lösungsmenge an:', L: [3, 4],
        Lfalsch: [[[4], 'Auch \\(x = 3\\) erfüllt die neue Gleichung: Beide Seiten werden \\(0\\).'], [[3], '\\(x = 4\\) bleibt Lösung: \\(5 \\cdot 1 = 5 \\cdot 1\\).']] } } }
  ]);

  /* ---------- Kapitel 3: Typ, erster Schritt, Probe ----------
     Nicht die Clip-Beispiele (3x + 5 = 14, 2/(x − 1) = 4, √(x + 3) = ±2, x² − 5x + 6 = 0). */
  var TYPFRAGE = 'Schau zuerst, wo die Variable steht. Welcher Typ ist das?';
  function typwahl(richtig){
    var T = [['linear', 'l', 'Linear heisst: \\(x\\) nur in der ersten Potenz, nicht im Nenner und nicht unter einer Wurzel. Schau, wo \\(x\\) hier steht.'],
             ['quadratisch', 'q', 'Quadratisch heisst: Die höchste Potenz von \\(x\\) ist \\(x^2\\). Siehst du hier ein \\(x^2\\)?'],
             ['Bruchgleichung', 'b', 'Eine Bruchgleichung hat \\(x\\) im Nenner. Wo steht \\(x\\) hier?'],
             ['Wurzelgleichung', 'w', 'Eine Wurzelgleichung hat \\(x\\) unter der Wurzel. Wo steht \\(x\\) hier?']];
    return T.map(function(t){ return t[1] === richtig ? [t[0], 'b'] : [t[0], '!' + t[2]]; });
  }
  var QUADR = ['beidseitig quadrieren', 'c', '\\mid \\text{quadrieren}', 'Quadrieren ist keine Äquivalenzumformung: Was jetzt herauskommt, ist erst ein Kandidat. Am Schluss entscheidet die Probe.'];
  umformerSim('sim3', [
    { text: 'Bestimme den Typ und löse \\(\\sqrt{x + 5} = 3\\).', k: {
      a: { z: '\\sqrt{x + 5} = 3', frage: TYPFRAGE, w: typwahl('w') },
      b: { frage: 'Welcher erste Schritt passt zu diesem Typ?', w: [QUADR,
        ['beidseitig \\(-5\\)', '?Erlaubt, aber die Wurzel bleibt: Die \\(5\\) steht unter der Wurzel, links stünde \\(\\sqrt{x + 5} - 5\\). Zuerst muss die Wurzel weg.'],
        ['aus beiden Seiten die Wurzel ziehen', '?Erlaubt, weil hier beide Seiten nicht negativ sind, aber dann stünde links eine Wurzel in der Wurzel. Die Gegenoperation zur Wurzel ist das Quadrieren.']] },
      c: { z: 'x + 5 = 9', w: [['beidseitig \\(-5\\)', 'd', '\\mid -5'],
        ['beidseitig \\(+5\\)', '?Erlaubt, aber ein Umweg: Dann steht links \\(x + 10\\). Die Gegenoperation zu \\(+5\\) ist \\(-5\\).']] },
      d: { z: 'x = 4', frage: 'Das ist erst ein Kandidat. Probe in der Ausgangsgleichung, linke Seite:',
        feld: { muster: '\\(\\sqrt{4 + 5} = \\) «l»', soll: { l: 3 }, nach: 'e', richtig: 'Links \\(3\\), rechts \\(3\\): Die Probe stimmt.',
          fehler: [[{ l: 9 }, 'Die Wurzel noch ziehen: \\(\\sqrt{9}\\).'], [{ l: -3 }, 'Die Wurzel ist die nicht negative Zahl, deren Quadrat \\(9\\) ist.']], tipp: 'Rechne zuerst unter der Wurzel, dann zieh die Wurzel.' } },
      e: { frage: 'Die Probe stimmt. Gib die Lösungsmenge an:', L: [4], probe: '\\sqrt{4 + 5} = 3\\ \\checkmark' } } },
    { text: 'Bestimme den Typ und löse \\(\\sqrt{2x + 1} = -3\\).', k: {
      a: { z: '\\sqrt{2x + 1} = -3', frage: TYPFRAGE, w: typwahl('w') },
      b: { frage: 'Welcher erste Schritt passt zu diesem Typ?', w: [QUADR,
        ['sofort entscheiden: Eine Wurzel ist nie negativ.', 'h', '', 'Gut gesehen: Links steht eine Wurzel, also nie eine negative Zahl. Rechts steht \\(-3\\).'],
        ['beidseitig \\(-1\\)', '?Erlaubt, aber die Wurzel bleibt: Die \\(1\\) steht unter der Wurzel, links stünde \\(\\sqrt{2x + 1} - 1\\). Schau zuerst auf die Wurzel.']] },
      c: { z: '2x + 1 = 9', w: [['beidseitig \\(-1\\)', 'd', '\\mid -1'], ['beidseitig \\(:2\\)', 'd2', '\\mid :2']] },
      d: { z: '2x = 8', w: [['beidseitig \\(:2\\)', 'e', '\\mid :2']] },
      d2: { z: 'x + 0.5 = 4.5', w: [['beidseitig \\(-0.5\\)', 'e', '\\mid -0.5']] },
      e: { z: 'x = 4', frage: 'Das ist erst ein Kandidat. Probe in der Ausgangsgleichung, linke Seite:',
        feld: { muster: '\\(\\sqrt{2 \\cdot 4 + 1} = \\) «l»', soll: { l: 3 }, nach: 'f',
          fehler: [[{ l: -3 }, 'Die Wurzel ist nie negativ: \\(\\sqrt{9}\\) ist die nicht negative Zahl, deren Quadrat \\(9\\) ist.'], [{ l: 9 }, 'Die Wurzel noch ziehen: \\(\\sqrt{9}\\).']],
          tipp: 'Rechne zuerst unter der Wurzel, dann zieh die Wurzel.' } },
      f: { frage: 'Links steht \\(3\\), rechts \\(-3\\). Was heisst das?', w: [
        ['\\(4\\) ist die Lösung.', '!Die Probe verlangt auf beiden Seiten denselben Wert: \\(3\\) und \\(-3\\) sind verschieden.'],
        ['\\(4\\) ist eine Scheinlösung.', 'g'],
        ['Die Lösung ist \\(-4\\).', '!Setz \\(-4\\) ein: Unter der Wurzel stünde \\(-7\\). Das ist in \\(\\mathbb{R}\\) nicht definiert.']] },
      g: { frage: 'Der einzige Kandidat fällt weg. Gib die Lösungsmenge an:', L: [],
        probe: '\\sqrt{2 \\cdot 4 + 1} = 3 \\neq -3', grund: '\\(4\\) ist eine Scheinlösung.',
        Lfalsch: [[[4], 'Die \\(4\\) hat die Probe nicht bestanden: Links steht \\(3\\), rechts \\(-3\\).']] },
      h: { frage: 'Keine Zahl macht eine Wurzel negativ. Gib die Lösungsmenge an:', L: [],
        grund: 'Eine Wurzel ist nie negativ, rechts steht \\(-3\\): Keine Zahl erfüllt die Gleichung.',
        Lfalsch: [[[4], 'Mach die Probe mit \\(4\\): Links steht \\(\\sqrt{9} = 3\\), rechts \\(-3\\).']] } } },
    { text: 'Bestimme den Typ und löse \\(\\dfrac{6}{x - 2} = 3\\).', k: {
      a: { z: '\\dfrac{6}{x - 2} = 3', frage: TYPFRAGE, w: typwahl('b') },
      b: { frage: 'Bei einer Bruchgleichung zuerst die Definitionsmenge: Für welches \\(x\\) wird der Nenner null?',
        feld: { muster: '\\(x = \\) «n»', soll: { n: 2 }, nach: 'c',
          fehler: [[{ n: -2 }, 'Setz \\(-2\\) ein: \\(-2 - 2 = -4\\), nicht null.'], [{ n: 0 }, 'Setz \\(0\\) ein: \\(0 - 2 = -2\\), nicht null.']], tipp: 'Löse \\(x - 2 = 0\\).' } },
      c: { dm: '\\mathbb{D} = \\mathbb{R} \\setminus \\{2\\}', frage: 'Also \\(\\mathbb{D} = \\mathbb{R} \\setminus \\{2\\}\\). Welcher Schritt schafft den Bruch weg?', w: [
        ['beidseitig \\(\\cdot (x - 2)\\)', 'd', '\\mid \\cdot (x - 2)', 'Mit einem Term multiplizieren ist nur erlaubt, wo er nicht null ist. Darum am Schluss: Liegt der Kandidat in \\(\\mathbb{D}\\)?'],
        ['beidseitig \\(\\cdot 2\\)', '?Erlaubt, aber der Bruch bleibt: Der Nenner ist \\(x - 2\\), nicht \\(2\\).'],
        ['beidseitig \\(+2\\)', '?Erlaubt, aber der Bruch bleibt: Die \\(2\\) steht im Nenner, addieren hebt sie nicht auf.']] },
      d: { z: '6 = 3(x - 2)', w: [['Klammer auflösen: \\(6 = 3x - 6\\)', 'e'], ['beidseitig \\(:3\\)', 'e2', '\\mid :3'],
        ['Klammer auflösen: \\(6 = 3x - 2\\)', '!Der Faktor \\(3\\) gilt für jedes Glied der Klammer: \\(3 \\cdot (-2) = -6\\).']] },
      e: { z: '6 = 3x - 6', w: [['beidseitig \\(+6\\)', 'f', '\\mid +6']] },
      f: { z: '12 = 3x', w: [['beidseitig \\(:3\\)', 'g', '\\mid :3']] },
      e2: { z: '2 = x - 2', w: [['beidseitig \\(+2\\)', 'g', '\\mid +2']] },
      g: { z: '4 = x', frage: 'Liegt der Kandidat in \\(\\mathbb{D} = \\mathbb{R} \\setminus \\{2\\}\\)? Gib die Lösungsmenge an:', L: [4],
        Lfalsch: [[[2], '\\(2\\) ist die ausgeschlossene Zahl. Der Kandidat steht in der letzten Zeile.'], [[], '\\(4\\) ist nicht ausgeschlossen: Nur \\(2\\) fehlt in \\(\\mathbb{D}\\).']],
        probe: '\\tfrac{6}{4 - 2} = 3\\ \\checkmark', grund: '\\(4 \\in \\mathbb{D}\\): Der Kandidat ist die Lösung.' } } },
    { text: 'Bestimme den Typ und löse \\(\\dfrac{x + 4}{x - 1} = \\dfrac{5}{x - 1}\\).', k: {
      a: { z: '\\dfrac{x + 4}{x - 1} = \\dfrac{5}{x - 1}', frage: TYPFRAGE, w: typwahl('b') },
      b: { frage: 'Zuerst die Definitionsmenge: Für welches \\(x\\) werden die Nenner null?',
        feld: { muster: '\\(x = \\) «n»', soll: { n: 1 }, nach: 'c',
          fehler: [[{ n: -1 }, 'Setz \\(-1\\) ein: \\(-1 - 1 = -2\\), nicht null.'], [{ n: -4 }, 'Dort wird der Zähler null, nicht der Nenner. Ein Zähler darf null sein.']], tipp: 'Löse \\(x - 1 = 0\\).' } },
      c: { dm: '\\mathbb{D} = \\mathbb{R} \\setminus \\{1\\}', frage: 'Also \\(\\mathbb{D} = \\mathbb{R} \\setminus \\{1\\}\\). Welcher Schritt schafft die Brüche weg?', w: [
        ['beidseitig \\(\\cdot (x - 1)\\)', 'd', '\\mid \\cdot (x - 1)'],
        ['beidseitig \\(+1\\)', '?Erlaubt, aber die Brüche bleiben: Die \\(1\\) steht im Nenner, addieren hebt sie nicht auf.']] },
      d: { z: 'x + 4 = 5', w: [['beidseitig \\(-4\\)', 'e', '\\mid -4']] },
      e: { z: 'x = 1', frage: 'Vergleiche den Kandidaten mit \\(\\mathbb{D} = \\mathbb{R} \\setminus \\{1\\}\\):', w: [
        ['\\(1\\) ist die Lösung.', '!Setz \\(1\\) in die Ausgangsgleichung ein: Im Nenner steht \\(1 - 1 = 0\\), und durch null kann man nicht teilen.'],
        ['\\(1\\) liegt nicht in \\(\\mathbb{D}\\): Scheinlösung.', 'f']] },
      f: { frage: 'Der einzige Kandidat fällt weg. Gib die Lösungsmenge an:', L: [],
        grund: '\\(1 \\notin \\mathbb{D}\\): Für \\(x = 1\\) wird der Nenner null. \\(1\\) ist eine Scheinlösung.',
        Lfalsch: [[[1], 'Die \\(1\\) ist ausgeschlossen: Dort ist die Gleichung nicht definiert.']] } } },
    { text: 'Bestimme den Typ und löse \\(8x - 9 = 5x + 12\\).', k: {
      a: { z: '8x - 9 = 5x + 12', frage: TYPFRAGE, w: typwahl('l') },
      b: { frage: 'Linear: Äquivalenzumformungen genügen. Wähle den nächsten Schritt:', w: [['beidseitig \\(-5x\\)', 'c', '\\mid -5x'], ['beidseitig \\(+9\\)', 'c2', '\\mid +9'],
        ['beidseitig quadrieren', '!Quadrieren braucht es nur, wenn eine Wurzel weg muss. Hier macht es die Gleichung schwieriger und kann Scheinlösungen bringen.']] },
      c: { z: '3x - 9 = 12', w: [['beidseitig \\(+9\\)', 'd', '\\mid +9']] },
      c2: { z: '8x = 5x + 21', w: [['beidseitig \\(-5x\\)', 'd', '\\mid -5x']] },
      d: { z: '3x = 21', w: [['beidseitig \\(:3\\)', 'e', '\\mid :3']] },
      e: { z: 'x = 7', L: [7], probe: '8 \\cdot 7 - 9 = 47 \\text{ und } 5 \\cdot 7 + 12 = 47\\ \\checkmark' } } },
    { text: 'Bestimme den Typ von \\(x^2 - 7x + 10 = 0\\) und prüfe die Kandidaten \\(2\\), \\(3\\) und \\(5\\).', k: {
      a: { z: 'x^2 - 7x + 10 = 0', frage: TYPFRAGE, w: typwahl('q') },
      b: { frage: 'Quadratisch: Die Lösungsverfahren folgen im Teilgebiet 2.2b. Hier prüfst du Kandidaten mit der Probe. Rechne die linke Seite aus:',
        feld: { muster: '\\(x = 2\\): «u»; \\(x = 3\\): «v»; \\(x = 5\\): «w»', soll: { u: 0, v: -2, w: 0 }, nach: 'c',
          tipp: 'Rechne \\(x^2 - 7x + 10\\) für jede Zahl einzeln, zum Beispiel \\(2^2 - 7 \\cdot 2 + 10\\).' } },
      c: { frage: 'Eine quadratische Gleichung hat höchstens zwei Lösungen. Gib die Lösungsmenge an:', L: [2, 5],
        Lfalsch: [[[2, 3, 5], 'Für \\(x = 3\\) ergibt die linke Seite \\(-2\\), nicht \\(0\\).'], [[0], '\\(0\\) ist der Wert der linken Seite. Gefragt sind die Zahlen, die ihn liefern.']] } } }
  ]);

  /* ---------- Kapitel 4: vom Sachverhalt zur Gleichung ----------
     Nicht die Clip-Beispiele (Werkstatt-Pakete 4x + 3 = 15, Mietkosten 12t + 50 = 170). Jede Aufgabe geht die drei
     Fragen der Themenseite durch: Variable festlegen, Gleichheit wählen, lösen — und endet mit dem Antwortsatz. */
  var GESUCHT = '① Was ist gesucht? Leg die Variable fest:';
  umformerSim('sim4', [
    { text: 'Aus einem 250 cm langen Profil werden 6 gleich lange Stücke gesägt; 10 cm bleiben übrig. Wie lang ist ein Stück?', k: {
      a: { frage: GESUCHT, w: [['\\(x\\) = Anzahl Stücke', '!Die Anzahl ist gegeben: \\(6\\). Gesucht ist, wonach die Frage fragt.'],
        ['\\(x\\) = Länge eines Stücks in cm', 'b'],
        ['\\(x\\) = das Profil', '!Eine Variable steht für eine Zahl: Welche Grösse ist gemeint, in welcher Einheit?']] },
      b: { z: 'x = \\text{Länge eines Stücks in cm}', frage: '② Gegeben: 6 Stücke, Rest 10 cm, ganze Länge 250 cm. ③ Welche Gleichheit gilt?', w: [
        ['\\(6 \\cdot x + 10 = 250\\)', 'c'],
        ['\\(6 \\cdot x - 10 = 250\\)', '!Stücke und Rest ergeben zusammen das ganze Profil: Der Rest kommt dazu.'],
        ['\\(6 \\cdot (x + 10) = 250\\)', '!So hätte jedes der \\(6\\) Stücke einen eigenen Rest von 10 cm. Es gibt nur einen.']] },
      c: { z: '6x + 10 = 250', w: [['beidseitig \\(-10\\)', 'd', '\\mid -10'],
        ['beidseitig \\(+10\\)', '?Erlaubt, aber ein Umweg: Dann steht links \\(6x + 20\\). Die Gegenoperation zu \\(+10\\) ist \\(-10\\).']] },
      d: { z: '6x = 240', w: [['beidseitig \\(:6\\)', 'e', '\\mid :6']] },
      e: { z: 'x = 40', L: [40], probe: '6 \\cdot 40 + 10 = 250\\ \\checkmark', antwort: 'Ein Stück ist 40 cm lang.' } } },
    { text: 'Ein Elektriker verrechnet 60 CHF Anfahrt und 85 CHF pro Stunde. Die Rechnung beträgt 400 CHF. Wie lange hat er gearbeitet?', k: {
      a: { frage: GESUCHT, w: [['\\(t\\) = Arbeitszeit in Stunden', 'b'],
        ['\\(t\\) = Rechnungsbetrag in CHF', '!Der Betrag ist gegeben: 400 CHF. Gesucht ist, wonach die Frage fragt.'],
        ['\\(t\\) = Stundenansatz in CHF', '!Der Stundenansatz ist gegeben: 85 CHF. Gesucht ist, wonach die Frage fragt.']] },
      b: { z: 't = \\text{Arbeitszeit in Stunden}', frage: '② Gegeben: 60 CHF einmal, 85 CHF je Stunde, zusammen 400 CHF. ③ Welche Gleichheit gilt?', w: [
        ['\\((85 + 60) \\cdot t = 400\\)', '!So würde die Anfahrt jede Stunde neu verrechnet. Sie fällt nur einmal an.'],
        ['\\(60 \\cdot t + 85 = 400\\)', '!Fest oder pro Stunde? Lies nochmals, welcher Betrag einmal anfällt und welcher für jede Stunde.'],
        ['\\(85 \\cdot t + 60 = 400\\)', 'c']] },
      c: { z: '85t + 60 = 400', w: [['beidseitig \\(-60\\)', 'd', '\\mid -60'], ['beidseitig \\(:85\\)', '?Erlaubt, gibt aber Brüche. Einfacher: zuerst die Strichoperation rückgängig machen.']] },
      d: { z: '85t = 340', w: [['beidseitig \\(:85\\)', 'e', '\\mid :85']] },
      e: { z: 't = 4', L: [4], probe: '85 \\cdot 4 + 60 = 400\\ \\checkmark', antwort: 'Er hat 4 Stunden gearbeitet.' } } },
    { text: 'Ein rechteckiges Blech ist 5 cm länger als breit. Sein Umfang beträgt 70 cm. Wie breit ist es?', k: {
      a: { frage: GESUCHT, w: [['\\(b\\) = Breite in cm, Länge \\(= 5 \\cdot b\\)', '!«5 cm länger» heisst plus \\(5\\), nicht mal \\(5\\).'],
        ['\\(b\\) = Umfang in cm', '!Der Umfang ist gegeben: 70 cm. Gesucht ist, wonach die Frage fragt.'],
        ['\\(b\\) = Breite in cm, Länge \\(= b + 5\\)', 'b']] },
      b: { z: 'b = \\text{Breite in cm}, \\quad \\text{Länge} = b + 5', frage: '② Gegeben: Länge \\(b + 5\\), Umfang 70 cm. ③ Welche Gleichheit gilt?', w: [
        ['\\(b + (b + 5) = 70\\)', '!Das ist nur der halbe Umfang: Ein Rechteck hat zwei Breiten und zwei Längen.'],
        ['\\(2 \\cdot b + 2 \\cdot (b + 5) = 70\\)', 'c'],
        ['\\(b \\cdot (b + 5) = 70\\)', '!Breite mal Länge ist der Flächeninhalt. Gegeben ist der Umfang.']] },
      c: { z: '2b + 2(b + 5) = 70', w: [['Klammer auflösen und zusammenfassen: \\(4b + 10 = 70\\)', 'd'],
        ['Klammer auflösen und zusammenfassen: \\(4b + 5 = 70\\)', '!Der Faktor \\(2\\) gilt für jedes Glied der Klammer, auch für die \\(5\\).']] },
      d: { z: '4b + 10 = 70', w: [['beidseitig \\(-10\\)', 'e', '\\mid -10']] },
      e: { z: '4b = 60', w: [['beidseitig \\(:4\\)', 'f', '\\mid :4']] },
      f: { z: 'b = 15', L: [15], Lfalsch: [[[20], '\\(20\\) ist die Länge. Die Variable \\(b\\) steht für die Breite.']],
        probe: '2 \\cdot 15 + 2 \\cdot 20 = 70\\ \\checkmark', antwort: 'Das Blech ist 15 cm breit (und 20 cm lang).' } } },
    { text: 'Ein Tank fasst 500 Liter und enthält 140 Liter. Eine Pumpe fördert 45 Liter pro Minute hinein. Nach wie vielen Minuten ist er voll?', k: {
      a: { frage: GESUCHT, w: [['\\(t\\) = Liter im Tank', '!Gefragt ist nach einer Zeit, nicht nach einer Menge.'],
        ['\\(t\\) = Pumpzeit in Minuten', 'b'],
        ['\\(t\\) = die Pumpe', '!Eine Variable steht für eine Zahl: Welche Grösse ist gemeint, in welcher Einheit?']] },
      b: { z: 't = \\text{Pumpzeit in Minuten}', frage: '② Gegeben: 140 Liter am Anfang, 45 Liter je Minute, voll bei 500 Litern. ③ Welche Gleichheit gilt?', w: [
        ['\\(140 + 45 \\cdot t = 500\\)', 'c'],
        ['\\(45 \\cdot t = 500\\)', '!Der Tank ist am Anfang nicht leer.'],
        ['\\(140 \\cdot t + 45 = 500\\)', '!Fest oder pro Minute? Lies nochmals, welche Menge am Anfang da ist und welche je Minute dazukommt.']] },
      c: { z: '140 + 45t = 500', w: [['beidseitig \\(-140\\)', 'd', '\\mid -140']] },
      d: { z: '45t = 360', w: [['beidseitig \\(:45\\)', 'e', '\\mid :45']] },
      e: { z: 't = 8', L: [8], probe: '140 + 45 \\cdot 8 = 500\\ \\checkmark', antwort: 'Nach 8 Minuten ist der Tank voll.' } } },
    { text: 'Angebot A: 30 CHF Grundgebühr und 4 CHF pro Stück. Angebot B: 6 CHF pro Stück, keine Grundgebühr. Bei welcher Stückzahl kosten beide gleich viel?', k: {
      a: { frage: GESUCHT, w: [['\\(n\\) = Preis eines Stücks in CHF', '!Die Stückpreise sind gegeben: 4 CHF und 6 CHF. Gesucht ist, wonach die Frage fragt.'],
        ['\\(n\\) = Stückzahl', 'b'],
        ['\\(n\\) = Grundgebühr in CHF', '!Die Grundgebühr ist gegeben: 30 CHF. Gesucht ist, wonach die Frage fragt.']] },
      b: { z: 'n = \\text{Stückzahl}', frage: '② Kosten A: \\(4 \\cdot n + 30\\). Kosten B: \\(6 \\cdot n\\). ③ Welche Gleichheit gilt?', w: [
        ['\\(4 \\cdot n + 30 + 6 \\cdot n = 0\\)', '!«Gleich viel» heisst: Kosten A gleich Kosten B. Eine Summe, die null ergibt, sagt etwas anderes.'],
        ['\\(4 \\cdot n + 30 = 6 \\cdot n\\)', 'c'],
        ['\\(4 \\cdot n = 6 \\cdot n + 30\\)', '!Die Grundgebühr gehört zu Angebot A, also auf die Seite mit \\(4 \\cdot n\\).']] },
      c: { z: '4n + 30 = 6n', w: [['beidseitig \\(-4n\\)', 'd', '\\mid -4n'], ['beidseitig \\(:n\\)', DURCHX]] },
      d: { z: '30 = 2n', w: [['beidseitig \\(:2\\)', 'e', '\\mid :2']] },
      e: { z: '15 = n', L: [15], probe: '4 \\cdot 15 + 30 = 90 \\text{ und } 6 \\cdot 15 = 90\\ \\checkmark', antwort: 'Bei 15 Stück kosten beide Angebote gleich viel, nämlich 90 CHF.' } } }
  ]);

  /* ---------- Zahlenstrahl ----------
     Lösungsmenge einer Ungleichung x ≤ g, x ≥ g, x < g, x > g als Strahl; an der Grenze dieselbe Klammer wie in der
     Intervallschreibweise (STYLEGUIDE §2.7): Sie öffnet zur Menge hin, wenn die Grenze dazugehört. */
  function Strahl(svg, o){
    var W = 300, y = o.y || 46, x0 = o.x0, x1 = o.x1;
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + (o.h || 84));
    function X(v){ return 22 + (v - x0) / (x1 - x0) * 256; }
    var fest = el(svg, 'g', {}), ebene = el(svg, 'g', {});
    el(fest, 'line', { x1: 8, y1: y, x2: 290, y2: y, 'class': 'zs-achse' });
    el(fest, 'polygon', { points: '296,' + y + ' 288,' + (y - 4) + ' 288,' + (y + 4), 'class': 'zs-pfeil' });
    for (var v = Math.ceil(x0 / o.strich) * o.strich; v <= x1 + 1e-9; v += o.strich){
      var gross = gl(v / o.zahl, Math.round(v / o.zahl));
      el(fest, 'line', { x1: X(v), y1: y - (gross ? 5 : 3), x2: X(v), y2: y + (gross ? 5 : 3), 'class': 'zs-achse' });
      if (gross) el(fest, 'text', { x: X(v), y: y + 21, 'text-anchor': 'middle', 'class': 'zs-zahl' }, z(v));
    }
    el(fest, 'text', { x: 292, y: y - 9, 'text-anchor': 'end', 'class': 'zs-name' }, 'x');
    return {
      X: X,
      zeichne: function(zeichen, g, pruef){
        while (ebene.firstChild) ebene.removeChild(ebene.firstChild);
        var nachRechts = zeichen === '≥' || zeichen === '>', dabei = zeichen === '≤' || zeichen === '≥';
        var xg = X(g), ende = nachRechts ? 284 : 10;
        el(ebene, 'line', { x1: xg, y1: y, x2: ende, y2: y, 'class': 'zs-menge' });
        el(ebene, 'polygon', { points: nachRechts ? '291,' + y + ' 281,' + (y - 6) + ' 281,' + (y + 6) : '3,' + y + ' 13,' + (y - 6) + ' 13,' + (y + 6), 'class': 'zs-spitze' });
        // Klammer: Die Haken zeigen zur Menge, wenn die Grenze dazugehört, sonst von ihr weg.
        var haken = (nachRechts ? 1 : -1) * (dabei ? 1 : -1) * 6;
        el(ebene, 'path', { d: 'M' + (xg + haken) + ' ' + (y - 13) + ' H' + xg + ' V' + (y + 13) + ' H' + (xg + haken), 'class': 'zs-klammer' });
        if (pruef != null){
          el(ebene, 'circle', { cx: X(pruef), cy: y, r: 4.5, 'class': 'zs-pruef' });
          el(ebene, 'text', { x: X(pruef), y: y - 20, 'text-anchor': 'middle', 'class': 'zs-pruef-text' }, 'x = ' + z(pruef));
        }
      }
    };
  }
  function erfuellt(zeichen, x, g){ return zeichen === '≤' ? x <= g : zeichen === '≥' ? x >= g : zeichen === '<' ? x < g : x > g; }
  function intervall(zeichen, g){
    return zeichen === '≤' ? ']−∞; ' + z(g) + ']' : zeichen === '<' ? ']−∞; ' + z(g) + '[' : zeichen === '≥' ? '[' + z(g) + '; +∞[' : ']' + z(g) + '; +∞[';
  }

  /* ---------- Kapitel 5: Ungleichung am Zahlenstrahl ----------
     Unterschied zur Animation «Ungleichungs-Zahlenstrahl» der Themenseite (vier Signalwort-Knöpfe, feste Prüfpunkte
     g − 1 und g + 1): Hier stellen die Lernenden zu einem Satz Zeichen und Grenze selbst ein und fahren mit einem
     Prüfwert x über die Grenze. Start wie im Clip: «höchstens 30», Prüfwert 20. Kein Ziel ist im Startzustand erfüllt. */
  (function(){
    var fig = document.getElementById('sim5'); if (!fig) return;
    var S = Strahl(fig.querySelector('svg.strahl'), { x0: 0, x1: 55, strich: 5, zahl: 10 });   // Achse bis 55: Bei 50 bleibt Platz für Klammer und Prüfwert
    var gr = fig.querySelector('input[data-p="g"]'), xr = fig.querySelector('input[data-p="x"]'), wahl = fig.querySelector('.sim-wahl');
    var bewegt = {}, seiten = {}, grund = '', pruefen = function(){};
    gr.addEventListener('input', function(){ bewegt.g = true; zeichnen(); });
    xr.addEventListener('input', function(){ bewegt.x = true; zeichnen(); });
    wahl.addEventListener('change', function(){ bewegt.zeichen = true; zeichnen(); });
    function zust(){
      var g = +gr.value, x = +xr.value, zc = wahl.value;
      gr.parentNode.querySelector('.sl-val').textContent = z(g); xr.parentNode.querySelector('.sl-val').textContent = z(x);
      if (bewegt.x) seiten[erfuellt(zc, x, g) ? 'ja' : 'nein'] = true;
      return { g: g, x: x, zeichen: zc, bewegt: bewegt, seiten: seiten };
    }
    var sim = { zustand: zust, zeichnen: zeichnen,
      aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; for (var j in seiten) delete seiten[j]; wahl.value = '≤'; grund = ''; } };
    /* Die Lösungsmenge hängt von der Grundmenge des Sachverhalts ab (Prüfung M8): Personen und Schrauben zählt man
       (𝔾 = ℕ, Menge aufgezählt), eine Tiefe oder ein Abstand ist grösser als null; ohne Sachverhalt gilt 𝔾 = ℝ. */
    function loesungsmenge(zc, g){
      if (grund === 'N'){
        if (zc === '≥' || zc === '>'){ var lo = zc === '≥' ? g : g + 1; return 'in ℕ: 𝕃 = {' + lo + '; ' + (lo + 1) + '; ' + (lo + 2) + '; …}'; }
        var hi = zc === '≤' ? g : g - 1;
        if (hi < 0) return 'in ℕ: 𝕃 = { }';
        if (hi <= 3){ var l = []; for (var v = 0; v <= hi; v++) l.push(v); return 'in ℕ: 𝕃 = {' + l.join('; ') + '}'; }
        return 'in ℕ: 𝕃 = {0; 1; …; ' + hi + '}';
      }
      if (grund === 'pos' && (zc === '≤' || zc === '<')) return g <= 0 ? '𝕃 = { }' : '𝕃 = ]0; ' + z(g) + (zc === '≤' ? ']' : '[');
      return '𝕃 = ' + intervall(zc, g);
    }
    function zeichnen(){
      var s = zust(), wahr = erfuellt(s.zeichen, s.x, s.g);
      S.zeichne(s.zeichen, s.g, s.x);
      fig.querySelector('[data-rolle="formel"]').innerHTML = sp('tx-blau', 'x') + ' ' + s.zeichen + ' ' + sp('tx-orange', z(s.g))
        + '; <span class="nb">' + sp('tx-gruen', loesungsmenge(s.zeichen, s.g)) + '</span>'
        + '<br><span class="nb">Prüfwert x = ' + z(s.x) + ':</span> <span class="nb">' + z(s.x) + ' ' + s.zeichen + ' ' + z(s.g) + ' ist ' + (wahr ? 'wahr' : 'falsch') + '</span>';
      pruefen();
    }
    function ist(zc, g){ return function(s){ return s.zeichen === zc && s.g === g; }; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde «höchstens 30», also \\(x \\le 30\\): Zieh den Prüfwert \\(x\\) über die Grenze. Ab wo wird die Aussage falsch?', ok: function(s){ return s.zeichen === '≤' && s.g === 30 && s.seiten.ja && s.seiten.nein; } },
      { text: 'Wechsle das Zeichen auf \\(\\lt\\) («weniger als 30») und setz den Prüfwert auf 30. Gehört die Grenze noch dazu?', ok: function(s){ return s.zeichen === '<' && s.g === 30 && s.x === 30; } },
      { text: '«Ein Lift trägt höchstens 12 Personen.» Stell Zeichen und Grenze ein. Personen zählt man: Die Grundmenge ist \\(\\mathbb{N}\\).', setup: function(){ grund = 'N'; }, ok: ist('≤', 12) },
      { text: '«Eine Bohrung muss mindestens 18 mm tief sein.» Stell Zeichen und Grenze ein.', setup: function(){ grund = 'pos'; }, ok: ist('≥', 18) },
      { text: '«Die Temperatur muss unter 45 °C bleiben.» Stell Zeichen und Grenze ein.', ok: ist('<', 45) },
      { text: '«Der Abstand ist grösser als 22 cm.» Stell Zeichen und Grenze ein.', setup: function(){ grund = 'pos'; }, ok: ist('>', 22) },
      { text: '«Nicht weniger als 36 Schrauben.» Stell Zeichen und Grenze ein. Schrauben zählt man: Die Grundmenge ist \\(\\mathbb{N}\\).', setup: function(){ grund = 'N'; }, ok: ist('≥', 36) },
      { text: 'Löse \\(3x + 6 \\le 48\\) nach \\(x\\) auf (beidseitig \\(-6\\), dann durch die positive Zahl \\(3\\)) und stell die Lösungsmenge ein.', ok: ist('≤', 14) }
    ], sim);
    zeichnen();
  })();

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function glied(c, v, erst){
      if (c === 0) return '';
      var s = Math.abs(c) === 1 && v ? '' : String(Math.abs(c));
      return (c < 0 ? (erst ? '-' : ' - ') : (erst ? '' : ' + ')) + s + v;
    }
    function lin(m, q){ var t = glied(m, 'x', true); t += glied(q, '', !t); return t || '0'; }
    function quad(p, q){ return 'x^2' + glied(p, 'x', false) + glied(q, '', false); }
    function xp(q){ return q < 0 ? 'x - ' + (-q) : 'x + ' + q; }   // x + q
    function zT(v){ return String(+v); }            // volle Genauigkeit: zahl() liest denselben Wert zurück

    /* Feste Aufgaben, die eine Zufallsübung nicht treffen darf (HOWTO §15): Clips · Simulationen · Festhalten ·
       Aufgaben der Kapitel · Vortest · Gesamttest · Beispiele der Themenseite. Die Schlüssel sind Normalformen, die
       mehrere Typen teilen (README, «Sperrliste»):
         li|a|b|c|d   a x + b = c x + d            (probe, umformung, loesen2, typ, ansatz)
         dv|n|b|c     x/n + b = c                  (umformung, loesen2, typ)
         qu|p|q       x² + p x + q = 0             (kandidaten, typ)
         wu|a|b       √(x + a) = b                 (wurzel, typ)
         br|a|p|b     a/(x − p) = b                (bruch, typ)
         re|d|U       Rechteck: d länger, Umfang U (rechteck)
         sw|Z|g       Signalwort mit Zeichen Z und Grenze g (signalwort)
         un|a|b|c     a n + b ≤ c bzw. ≥ c         (anzahl)
         sy|S|D       x + y = S, x − y = D         (system)
       scripts/lp/gleichungen-grundlagen/pruefe.mjs würfelt je Typ 20 000 Aufgaben und zählt Treffer (muss 0 sein). */
    var SPERRE = [
      /* SPERRE-AUTO:ANFANG — von sperrliste.py --schreiben aus Seite, Clips, PDFs und Themenseite gelesen, nicht von Hand ändern */
      'br|12|-1|4', 'br|2|1|4', 'br|3|5|1', 'br|5|-2|1', 'br|6|2|3', 'br|7|-4|2', 'dv|2|-3|5', 'dv|2|0|8',
      'dv|3|2|5', 'dv|4|0|3', 'dv|4|2|5', 'dv|5|0|4', 'dv|5|3|7', 'li|-1|2|0|0', 'li|-1|2|1|6', 'li|-1|3|2|15',
      'li|-25|560|15|0', 'li|-25|560|15|200', 'li|-2|3|-2|4', 'li|-3|4|1|12', 'li|-4|2|-4|9', 'li|-4|3|0|0', 'li|-5|0|0|15', 'li|-5|3|0|0',
      'li|-5|3|0|18', 'li|-5|6|0|0', 'li|-5|8|0|0', 'li|-5|8|2|-6', 'li|-65|0|0|-650', 'li|-65|900|0|250', 'li|-6|10|0|0', 'li|-6|8|0|0',
      'li|-7|12|0|0', 'li|0.05|0|0|60', 'li|0.05|40|0|100', 'li|0|-15|5|0', 'li|0|-1|1|0', 'li|0|-2|1|0', 'li|0|-36|1|0', 'li|0|-3|1|0',
      'li|0|-4|1|0', 'li|0|-5|1|0', 'li|0|-8|1|0', 'li|0|0.5|1|-1', 'li|0|0|10|30', 'li|0|0|1|-1', 'li|0|0|1|-2', 'li|0|0|1|-4',
      'li|0|0|1|-5', 'li|0|0|1|0', 'li|0|1.5|1|0', 'li|0|10|1|-3', 'li|0|10|1|-6', 'li|0|10|1|0', 'li|0|10|2|2', 'li|0|10|2|4',
      'li|0|10|2|7', 'li|0|10|3|2', 'li|0|10|4|0', 'li|0|110|3|20', 'li|0|11|2|-5', 'li|0|11|2|-7', 'li|0|11|2|5', 'li|0|11|5|-4',
      'li|0|1200|1|0', 'li|0|120|12|0', 'li|0|12|1|0', 'li|0|12|3|-3', 'li|0|12|3|-9', 'li|0|12|3|0', 'li|0|12|3|1', 'li|0|12|4|0',
      'li|0|132|8|60', 'li|0|13|1|0', 'li|0|14|1|0', 'li|0|14|2|4', 'li|0|14|3|2', 'li|0|14|3|5', 'li|0|150|18|-30', 'li|0|15|1|0',
      'li|0|15|3|0', 'li|0|15|4|0', 'li|0|15|4|3', 'li|0|15|6|-9', 'li|0|15|6|0', 'li|0|15|9|0', 'li|0|160|8|0', 'li|0|16|1|-1',
      'li|0|16|1|0', 'li|0|16|1|7', 'li|0|16|2|0', 'li|0|170|12|50', 'li|0|170|50|12', 'li|0|182|8|22', 'li|0|18|2|0', 'li|0|19|3|0',
      'li|0|19|3|4', 'li|0|19|5|4', 'li|0|1|1|0', 'li|0|20|1|0', 'li|0|20|1|8', 'li|0|20|3|5', 'li|0|20|4|0', 'li|0|21|3|0',
      'li|0|21|5|0', 'li|0|23|1|0', 'li|0|240|6|0', 'li|0|24|1|0', 'li|0|24|5|-6', 'li|0|24|6|0', 'li|0|250|6|-10', 'li|0|250|6|10',
      'li|0|25|2|7', 'li|0|2|1|-2', 'li|0|2|1|-7', 'li|0|2|1|0', 'li|0|2|3|10', 'li|0|2|4|-7', 'li|0|2|4|0', 'li|0|2|5|0',
      'li|0|3.75|1|0', 'li|0|30|1|0', 'li|0|30|2|0', 'li|0|30|5|0', 'li|0|340|85|0', 'li|0|35|5|0', 'li|0|360|40|0', 'li|0|360|45|0',
      'li|0|36|1|-4', 'li|0|36|3|0', 'li|0|3|1|-2', 'li|0|3|1|0', 'li|0|3|1|1', 'li|0|3|5|18', 'li|0|4.2|1|0', 'li|0|4.5|1|0.5',
      'li|0|400|1|0', 'li|0|400|60|85', 'li|0|400|85|60', 'li|0|40|1|0', 'li|0|40|6|4', 'li|0|41|1|0', 'li|0|44|3|8', 'li|0|45|9|0',
      'li|0|47.64705882|1|0', 'li|0|4|1|0', 'li|0|4|1|3', 'li|0|4|3|-2', 'li|0|500|140|45', 'li|0|500|45|0', 'li|0|500|45|140', 'li|0|560|1|0',
      'li|0|560|40|200', 'li|0|5|1|0', 'li|0|5|1|1', 'li|0|5|1|2', 'li|0|5|1|4', 'li|0|5|2|-3', 'li|0|5|2|7', 'li|0|600|1|0',
      'li|0|60|4|0', 'li|0|60|4|8', 'li|0|6|1|0', 'li|0|6|1|2', 'li|0|6|2|0', 'li|0|6|3|-2', 'li|0|6|3|-6', 'li|0|6|4|0',
      'li|0|70|25|9', 'li|0|70|4|10', 'li|0|70|4|5', 'li|0|70|9|25', 'li|0|7|1|0', 'li|0|7|2|0', 'li|0|7|2|1', 'li|0|800|35|120',
      'li|0|820|1|0', 'li|0|8|1|0', 'li|0|8|2|0', 'li|0|90|3|0', 'li|0|9|1|0', 'li|0|9|1|5', 'li|0|9|2|1', 'li|0|9|3|-6',
      'li|0|9|3|0', 'li|15|200|25|560', 'li|1|0|1|0', 'li|1|0|3|2', 'li|1|0|4|6', 'li|1|10|3|2', 'li|1|12|3|0', 'li|1|13|2|6',
      'li|1|4|2|0', 'li|1|6|1|6', 'li|1|6|2|1', 'li|1|9|2|5', 'li|200|15|560|-25', 'li|2|-6|4|-12', 'li|2|10|7|-5', 'li|2|1|3|-2',
      'li|2|20|3|10', 'li|2|2|4|-7', 'li|2|3|2|5', 'li|2|3|7|18', 'li|2|5|5|-7', 'li|2|8|5|-7', 'li|3|10|7|-6', 'li|3|9|5|2',
      'li|4|0|4|12', 'li|4|0|6|30', 'li|4|30|6|0', 'li|5|12|8|-9', 'li|5|21|8|0', 'qu|-1|0', 'qu|-5|1', 'qu|-5|6',
      'qu|-6|8', 'qu|-7|10', 'qu|0|-16', 'qu|0|-25', 'qu|0|-36', 'qu|0|-4', 'qu|0|-49', 'qu|0|-5',
      'qu|0|-64', 'qu|0|-9', 'qu|1|-6', 'qu|3|-10', 'wu|-1|4', 'wu|-4|6', 'wu|2|-3', 'wu|3|-2',
      'wu|3|2', 'wu|5|3', 'wu|7|-4',
      /* SPERRE-AUTO:ENDE */
      // Sachaufgaben (von Hand): Rechteck, Signalwörter, Anzahl, System
      're|5|70', 'sw|≤|30', 'sw|<|30', 'sw|>|30', 'sw|≥|30', 'sw|≤|12', 'sw|≥|18', 'sw|<|45',
      'sw|>|22', 'sw|≥|36', 'sw|≤|14', 'sw|≤|80', 'sw|>|20', 'sw|≥|16', 'sw|<|50', 'sw|>|3',
      'sw|≥|15', 'sw|≤|600', 'sw|≤|450', 'sw|≥|240', 'sw|>|35', 'sw|≤|8', 'sw|≥|10', 'sw|≥|800',
      'sw|<|10', 'sw|≥|4', 'un|75|0|600', 'un|18|25|450', 'un|3|6|48', 'un|5|10|60', 'un|30|0|500', 'un|40|350|1200',
      'un|35|120|800', 'sw|≤|20', 'sw|>|18', 'sw|<|12', 'un|75|90|240', 'un|80|0|480', 'sy|7|1', 'sy|50|8', 'sy|12|4', 'sy|40|6', 'sy|10|2'
    ];
    function gesperrt(T, A){ return T.schl && SPERRE.indexOf(T.schl(A)) >= 0; }
    // Die Seiten sind sortiert: «2x + 8 = 5x − 7» ist dieselbe Aufgabe wie «5x − 7 = 2x + 8» (Prüfung N1; sperrliste.py bildet denselben Schlüssel).
    function liSchl(A){ var l = A.a + '|' + A.b, r = A.c + '|' + A.d; return 'li|' + (l < r ? l + '|' + r : r + '|' + l); }

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      /* Probe: beide Seiten getrennt ausrechnen, dann vergleichen. v = 0 kommt nicht vor (dort wäre jede
         Vorzeichen-Diagnose leer); negative v verlangen die Klammer beim Einsetzen. */
      'probe': { felder: ['l', 'r', 'ist'], muster: 'links = {l}; rechts = {r}; Lösung? {ist:ja|nein}', schl: liSchl,
        neu: function(){
          var a, c, x0, b, d, v;
          do { a = zufallG(2, 7); c = zufallG(1, 6); } while (a === c);
          x0 = zufallG(-5, 6); b = zufallG(-9, 9); d = (a - c) * x0 + b;
          v = Math.random() < 0.5 ? x0 : x0 + zufall([-2, -1, 1, 2]);
          if (v === 0 || b === 0 || d === 0) return TYPEN['probe'].neu();
          var l = a * v + b, r = c * v + d;
          return { a: a, b: b, c: c, d: d, v: v, l: l, r: r, ist: l === r ? 'ja' : 'nein',
            text: 'Probe: Ist \\(x = ' + tz(v) + '\\) eine Lösung von \\(' + lin(a, b) + ' = ' + lin(c, d) + '\\)? Rechne beide Seiten aus.' }; },
        fehler: function(A){
          var f = [[{ l: String(A.l), r: String(A.r), ist: A.ist === 'ja' ? 'nein' : 'ja' }, 'Vergleiche']];
          if (A.v < 0) f.push([{ l: String(-A.a * A.v + A.b), r: String(A.r), ist: A.ist }, 'Klammer']);
          if (A.c !== 1) f.push([{ l: String(A.l), r: String(A.c + A.v + A.d), ist: A.ist }, 'heisst']);
          return f.filter(function(e){ return +e[0].l !== A.l || +e[0].r !== A.r || e[0].ist !== A.ist; }); },
        pruefen: function(A, e){
          var r = [];
          function seite(name, m, q, soll, ein){
            if (gl(ein, soll)) return;
            if (A.v < 0 && gl(ein, -m * A.v + q)) r.push('Die ' + name + ' Seite: Setz die negative Zahl in Klammern ein, \\(' + tz(m) + ' \\cdot ' + kl(A.v) + '\\).');
            else if (m !== 1 && gl(ein, m + A.v + q)) r.push('Die ' + name + ' Seite: \\(' + lin(m, 0) + '\\) heisst \\(' + tz(m) + ' \\cdot x\\), nicht \\(' + tz(m) + ' + x\\).');
            else r.push('Die ' + name + ' Seite stimmt noch nicht: Ersetz \\(x\\) durch \\(' + kl(A.v) + '\\) und rechne Punkt vor Strich.');
          }
          seite('linke', A.a, A.b, A.l, e.l); seite('rechte', A.c, A.d, A.r, e.r);
          if (!r.length && e.ist !== A.ist) r.push('Die Werte stimmen. Vergleiche sie: Eine Lösung liegt nur vor, wenn beide Seiten denselben Wert haben.');
          return r.length ? r.join(' ') : null; },
        loesung: function(A){ return tz(A.a) + ' \\cdot ' + kl(A.v) + (A.b < 0 ? ' - ' + (-A.b) : ' + ' + A.b) + ' = ' + tz(A.l) + ';\\quad ' + tz(A.c) + ' \\cdot ' + kl(A.v) + (A.d < 0 ? ' - ' + (-A.d) : ' + ' + A.d) + ' = ' + tz(A.r)
          + (A.ist === 'ja' ? '\\ \\checkmark' : ';\\quad ' + tz(A.l) + ' \\neq ' + tz(A.r)); } },

      /* Kandidaten einer quadratischen Gleichung x² + p x + q = 0 prüfen (gelöst wird sie in 2.2b). Unter den drei
         Kandidaten ist immer die Gegenzahl einer Lösung, die selbst keine ist: Dort kippt (−r)² zu −r². */
      'kandidaten': { felder: ['L'], muster: 'Lösungen darunter: {L}',
        schl: function(A){ return 'qu|' + A.p + '|' + A.q; },
        eingabe: function(A){ return { L: mengeText(A.L) }; },
        neu: function(){
          var r1, r2, k, kand;
          do { r1 = zufall([-5, -4, -3, -2, 2, 3, 4, 5]); r2 = zufallG(-6, 6); } while (r2 === 0 || r2 === r1 || r2 === -r1 || Math.abs(r2) === 1);
          var p = -(r1 + r2), q = r1 * r2;
          k = -r1;                                                   // Gegenzahl: keine Lösung, weil r2 ≠ −r1
          kand = Math.random() < 0.5 ? [r1, r2, k] : [r1, k, zufall([1, -1])];
          kand = kand.filter(function(v, i){ return kand.indexOf(v) === i; }).sort(function(u, v){ return u - v; });
          if (kand.length < 3) return TYPEN['kandidaten'].neu();
          var L = kand.filter(function(v){ return v * v + p * v + q === 0; });
          return { p: p, q: q, kand: kand, L: L, k: k,
            text: 'Welche der Zahlen \\(' + kand.map(tz).join(';\\ ') + '\\) lösen \\(' + quad(p, q) + ' = 0\\)? Mach für jede die Probe und gib die Lösungen als Menge an.' }; },
        wert: function(A, v){ return v * v + A.p * v + A.q; },
        fehler: function(A){ return [[{ L: mengeText(A.L.concat([A.k])) }, 'Probe mit'], [{ L: mengeText(A.L.slice(1)) }, 'fehlt']]; },
        pruefen: function(A, e){
          var m = menge(e.L), T = this;
          if (m.kaputt || m.alle) return 'Gib die Lösungen als Menge an, zum Beispiel <code>{-3; 2}</code>.';
          if (mengeGleich(m, A.L)) return null;
          var fremd = m.werte.filter(function(v){ return !A.kand.some(function(u){ return gl(u, v); }); });
          if (fremd.length) return 'Gefragt ist nur nach den drei genannten Zahlen.';
          var falsch = m.werte.filter(function(v){ return !A.L.some(function(u){ return gl(u, v); }); });
          if (falsch.length) return 'Mach die Probe mit \\(' + tz(falsch[0]) + '\\) nochmals: ' + (falsch[0] < 0 ? 'Beim Quadrieren einer negativen Zahl gehört sie in Klammern, und die' : 'Die') + ' linke Seite muss \\(0\\) ergeben.';
          return 'Es fehlt mindestens eine Lösung: Prüf jede der drei Zahlen einzeln. Eine negative Zahl setzt du in Klammern ein.'; },
        loesung: function(A){ var T = this; return A.kand.map(function(v){ var w = T.wert(A, v); return 'x = ' + tz(v) + ':\\ ' + tz(w) + (w === 0 ? '\\ \\checkmark' : ''); }).join(';\\quad ') + ';\\quad ' + mengeTex(A.L); } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      /* Welche Umformung führt von der ersten zur zweiten Gleichung? Gleichwertige Angaben zählen («+ −5» wie «− 5»,
         «· 0.25» wie «: 4»). b ≠ ±a und c ≠ a·n halten «Strich statt Punkt» unterscheidbar. */
      'umformung': { felder: ['op', 'z'], muster: 'beidseitig {op:+|−|·|:} {z}',
        schl: function(A){ return A.art === 'mal' ? 'dv|' + A.n + '|0|' + A.c : liSchl(A); },
        neu: function(){
          var art = zufall(['plus', 'minus', 'durch', 'mal']), a = zufall([2, 3, 4, 5, 6, 7, 8, 9]), x = zufall([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7]), b = zufallG(2, 12), A;
          if (b === a) b += 1;
          if (art === 'minus') A = { a: a, b: b, c: 0, d: a * x + b, op: '−', z: b, von: lin(a, b) + ' = ' + (a * x + b), nach: lin(a, 0) + ' = ' + (a * x) };
          else if (art === 'plus') A = { a: a, b: -b, c: 0, d: a * x - b, op: '+', z: b, von: lin(a, -b) + ' = ' + (a * x - b), nach: lin(a, 0) + ' = ' + (a * x) };
          else if (art === 'durch') A = { a: a, b: 0, c: 0, d: a * x, op: ':', z: a, von: lin(a, 0) + ' = ' + (a * x), nach: 'x = ' + x };
          else A = { n: a, c: x, op: '·', z: a, von: '\\tfrac{x}{' + a + '} = ' + x, nach: 'x = ' + (a * x) };
          A.art = art;
          A.text = 'Welche Umformung führt von \\(' + A.von + '\\) zu \\(' + A.nach + '\\)?';
          return A; },
        gegen: { '+': '−', '−': '+', '·': ':', ':': '·' },
        fehler: function(A){ return [[{ op: this.gegen[A.op], z: String(A.z) }, 'Gegenoperation'], [{ op: A.op, z: String(A.z + 1) }, 'Operation stimmt'],
          [{ op: (A.op === '+' || A.op === '−') ? ':' : '−', z: String(A.z) }, A.op === '+' || A.op === '−' ? 'Strich' : 'Punkt']]; },
        pruefen: function(A, e){
          var strich = A.op === '+' || A.op === '−', eStrich = e.op === '+' || e.op === '−';
          if (e.op === A.op && gl(e.z, A.z)) return null;
          if (strich && e.op === this.gegen[A.op] && gl(e.z, -A.z)) return null;                 // «+ −5» wie «− 5»
          if (!strich && e.op === this.gegen[A.op] && !gl(e.z, 0) && gl(e.z, 1 / A.z)) return null; // «· 0.25» wie «: 4»
          if (e.op === this.gegen[A.op] && gl(e.z, A.z)) return 'Das ist die Operation, die schon dasteht. Gesucht ist ihre Gegenoperation: Sie hebt sie auf.';
          if (strich !== eStrich) return strich ? 'Vergleiche die linken Seiten: Verschwunden ist ein Glied, das mit Strich angehängt war. Das hebt eine Strichoperation auf.'
            : 'Vergleiche die linken Seiten: Verschwunden ist ein Faktor oder ein Nenner bei \\(x\\). Das hebt eine Punktoperation auf.';
          if (e.op === A.op) return 'Die Operation stimmt. Vergleiche die Zahlen genau: Welche Zahl ist links verschwunden?';
          return 'Vergleiche die beiden Gleichungen: Was ist links verschwunden, und wie hat sich die rechte Seite verändert?'; },
        loesung: function(A){ return '\\mid ' + (A.op === '·' ? '\\cdot ' : A.op === '−' ? '-' : A.op) + A.z; } },

      /* In zwei Schritten lösen, Antwort als Lösungsmenge: a x + b = c oder x/n + b = c. */
      'loesen2': { felder: ['L'], muster: '𝕃 = {L}',
        schl: function(A){ return A.art === 'bruch' ? 'dv|' + A.n + '|' + A.b + '|' + A.d : liSchl(A); },
        eingabe: function(A){ return { L: '{' + zT(A.x) + '}' }; },
        neu: function(){
          var b, A;
          do { b = zufallG(-12, 12); } while (b === 0);
          if (Math.random() < 0.35){
            var n = zufall([2, 3, 4, 5, 6]), q = zufall([-4, -3, -2, 2, 3, 4, 5]);
            if (b === q || b === -q) b = q + 1;
            A = { art: 'bruch', n: n, b: b, d: q + b, x: n * q, q: q, text: 'Löse \\(\\tfrac{x}{' + n + '}' + (b < 0 ? ' - ' + (-b) : ' + ' + b) + ' = ' + (q + b) + '\\) und gib die Lösungsmenge an.' };
          } else {
            var a = zufall([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9]), x = zufallG(-7, 8);
            if (x === 0) x = 3;
            if (a % 2 === 0 && Math.random() < 0.2) x += 0.5;
            A = { art: 'lin', a: a, b: b, c: 0, d: a * x + b, x: x, text: 'Löse \\(' + lin(a, b) + ' = ' + tz(a * x + b) + '\\) und gib die Lösungsmenge an.' };
          }
          return A; },
        kandidaten: function(A){
          var k = A.art === 'bruch' ? [[(A.d + A.b) * A.n, 'Gegenoperation zu'], [A.q, 'erst'], [(A.d - A.b) / A.n, 'heisst']]
            : [[(A.d + A.b) / A.a, 'Gegenoperation zu'], [A.d - A.b - A.a, 'heisst'], [-A.x, 'Vorzeichen']];
          return k.filter(function(e, i){ return !gl(e[0], A.x) && !k.slice(0, i).some(function(f){ return gl(f[0], e[0]); }); }); },
        fehler: function(A){ return this.kandidaten(A).map(function(e){ return [{ L: '{' + zT(e[0]) + '}' }, e[1]]; }); },
        pruefen: function(A, e){
          var m = menge(e.L);
          if (m.kaputt) return m.xgleich ? 'Gefragt ist die Lösungsmenge, zum Beispiel <code>{3}</code> statt <code>x = 3</code>.' : 'Lösungsmenge wie <code>{3}</code> oder <code>{-2.5}</code>.';
          if (mengeGleich(m, [A.x])) return null;
          if (m.alle || m.werte.length !== 1) return 'Diese Gleichung hat genau eine Lösung. Mach \\(x\\) in zwei Schritten frei.';
          var k = this.kandidaten(A), w = m.werte[0], vb = (A.b < 0 ? '-' : '+') + Math.abs(A.b), gb = (A.b < 0 ? '+' : '-') + Math.abs(A.b);
          for (var i = 0; i < k.length; i++) if (gl(w, k[i][0])){
            if (k[i][1] === 'Gegenoperation zu') return 'Die Gegenoperation zu \\(' + vb + '\\) ist \\(' + gb + '\\), auf beiden Seiten.';
            if (k[i][1] === 'erst') return 'Das ist erst \\(\\tfrac{x}{' + A.n + '}\\). Noch ein Schritt bis \\(x\\).';
            if (k[i][1] === 'Vorzeichen') return 'Vorzeichen: Teil durch den ganzen Faktor vor \\(x\\), samt Vorzeichen. Mach die Probe.';
            return A.art === 'bruch' ? '\\(\\tfrac{x}{' + A.n + '}\\) heisst \\(x : ' + A.n + '\\): Die Gegenoperation ist mal, nicht durch.'
              : '\\(' + lin(A.a, 0) + '\\) heisst \\(' + tz(A.a) + ' \\cdot x\\): Die Gegenoperation ist teilen, nicht subtrahieren.';
          }
          return 'Zuerst die Strichoperation rückgängig machen, dann die Punktoperation. Mach die Probe in der Ausgangsgleichung.'; },
        loesung: function(A){ return (A.art === 'bruch' ? '\\tfrac{x}{' + A.n + '} = ' + tz(A.q) : lin(A.a, 0) + ' = ' + tz(A.d - A.b)) + '\\ \\Rightarrow\\ x = ' + texZahl(A.x) + ',\\ ' + mengeTex([A.x]); } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      /* Typ bestimmen. «x/n + b = c» ist die Falle: ein Bruch mit Zahlennenner macht keine Bruchgleichung. */
      'typ': { felder: ['typ'], muster: 'Typ: {typ:linear|quadratisch|Bruchgleichung|Wurzelgleichung}',
        schl: function(A){ return A.schl; },
        neu: function(){
          var art = zufall(['lin', 'lin', 'dv', 'qu', 'qu', 'br', 'br', 'wu', 'wu']), a, b, c, p, q, A;
          if (art === 'lin'){ do { a = zufallG(2, 9); c = zufallG(-4, 6); } while (a === c); b = zufallG(-9, 9) || 4; q = zufallG(-9, 12) || 5;
            A = { typ: 'linear', schl: liSchl({ a: a, b: b, c: c, d: q }), gl: lin(a, b) + ' = ' + lin(c, q) }; }
          else if (art === 'dv'){ a = zufall([2, 3, 4, 5, 6]); b = zufallG(1, 9); c = zufallG(-5, 9);
            A = { typ: 'linear', schl: 'dv|' + a + '|' + b + '|' + c, gl: '\\dfrac{x}{' + a + '} + ' + b + ' = ' + c, falle: true }; }
          else if (art === 'qu'){ p = zufallG(-9, 9) || 2; q = zufallG(-12, 12) || 7;
            A = { typ: 'quadratisch', schl: 'qu|' + p + '|' + q, gl: Math.random() < 0.5 ? quad(p, q) + ' = 0' : 'x^2 = ' + lin(-p, -q) }; }
          else if (art === 'br'){ a = zufallG(2, 12); p = zufallG(-7, 7) || 3; b = zufallG(2, 9);
            A = { typ: 'Bruchgleichung', schl: 'br|' + a + '|' + p + '|' + b, gl: '\\dfrac{' + a + '}{' + xp(-p) + '} = ' + b }; }
          else { a = zufallG(-9, 9) || 6; b = zufallG(2, 9);
            A = { typ: 'Wurzelgleichung', schl: 'wu|' + a + '|' + b, gl: '\\sqrt{' + xp(a) + '} = ' + b }; }
          A.text = 'Welcher Typ ist \\(' + A.gl + '\\)?';
          return A; },
        merkmal: { 'linear': 'Linear heisst: \\(x\\) nur in der ersten Potenz, nicht im Nenner und nicht unter einer Wurzel. Trifft das hier zu?',
          'quadratisch': 'Quadratisch heisst: Die höchste Potenz von \\(x\\) ist \\(x^2\\). Siehst du hier ein \\(x^2\\)?',
          'Bruchgleichung': 'Eine Bruchgleichung heisst so, weil \\(x\\) im Nenner steht. Ein Bruch mit einer Zahl im Nenner genügt nicht. Wo steht \\(x\\) hier?',
          'Wurzelgleichung': 'Eine Wurzelgleichung heisst so, weil \\(x\\) unter der Wurzel steht. Wo steht \\(x\\) hier?' },
        fehler: function(A){ return ['linear', 'quadratisch', 'Bruchgleichung', 'Wurzelgleichung'].filter(function(t){ return t !== A.typ; }).map(function(t){ return [{ typ: t }, 'heisst']; }); },
        pruefen: function(A, e){ return e.typ === A.typ ? null : this.merkmal[e.typ]; },
        loesung: function(A){ return '\\text{' + A.typ + (A.typ === 'linear' ? ': x nur in der ersten Potenz' + (A.falle ? ', im Nenner steht eine Zahl' : '') : A.typ === 'quadratisch' ? ': höchste Potenz ist x²'
          : A.typ === 'Bruchgleichung' ? ': x steht im Nenner' : ': x steht unter der Wurzel') + '}'; } },

      /* √(x + a) = b: quadrieren, Kandidat, Probe. |b| ≥ 3, damit «Quadrieren vergessen» (b), «verdoppelt» (2b) und der
         richtige Wert b² verschieden sind (bei b = 0, 1, 2 fielen sie zusammen). Bei b < 0 ist 𝕃 leer. */
      'wurzel': { felder: ['k', 'L'], muster: 'Kandidat: x = {k}; 𝕃 = {L}',
        schl: function(A){ return 'wu|' + A.a + '|' + A.b; },
        eingabe: function(A){ return { k: String(A.k), L: mengeText(A.L) }; },
        neu: function(){
          var b = zufall([3, 4, 5, 6, 7, 3, 4, 5, -3, -4, -5, -6]), a;
          do { a = zufallG(-9, 9); } while (a === 0);
          var k = b * b - a, fw = [b - a, b * b + a, 2 * b - a];      // die drei Fehlwerte: paarweise verschieden und nicht der Kandidat
          if (fw.indexOf(k) >= 0 || fw[0] === fw[1] || fw[0] === fw[2] || fw[1] === fw[2]) return TYPEN['wurzel'].neu();
          return { a: a, b: b, k: k, L: b > 0 ? [k] : [],
            text: 'Löse \\(\\sqrt{' + xp(a) + '} = ' + tz(b) + '\\): Bestimme den Kandidaten und entscheide mit der Probe.' }; },
        fehler: function(A){ var f = [[{ k: String(A.b - A.a), L: mengeText(A.L) }, 'auch die rechte'], [{ k: String(A.b * A.b + A.a), L: mengeText(A.L) }, 'Gegenoperation'],
            [{ k: String(2 * A.b - A.a), L: mengeText(A.L) }, 'mal sich selbst']];
          f.push(A.b < 0 ? [{ k: String(A.k), L: '{' + A.k + '}' }, 'Probe'] : [{ k: String(A.k), L: '{}' }, 'Probe']);
          return f; },
        pruefen: function(A, e){
          var m = menge(e.L), r = [];
          if (m.kaputt) return 'Lösungsmenge wie <code>{7}</code> oder <code>{}</code>.';
          if (!gl(e.k, A.k)){
            if (gl(e.k, A.b - A.a)) r.push('Quadriert wird auch die rechte Seite.');
            else if (gl(e.k, A.b * A.b + A.a)) r.push('Nach dem Quadrieren: Die Gegenoperation zu \\(' + (A.a < 0 ? '-' : '+') + Math.abs(A.a) + '\\) ist \\(' + (A.a < 0 ? '+' : '-') + Math.abs(A.a) + '\\).');
            else if (gl(e.k, 2 * A.b - A.a)) r.push('Quadrieren heisst mal sich selbst, nicht mal \\(2\\).');
            else r.push('Der Kandidat stimmt noch nicht: Quadriere beide Seiten, dann mach \\(x\\) frei.');
            return r.join(' ');
          }
          if (mengeGleich(m, A.L)) return null;
          return 'Der Kandidat stimmt. Mach die Probe in der Ausgangsgleichung: Was ergibt die Wurzel links, und was steht rechts?'; },
        loesung: function(A){ return xp(A.a) + ' = ' + (A.b * A.b) + '\\ \\Rightarrow\\ x = ' + tz(A.k) + ';\\quad \\sqrt{' + (A.b * A.b) + '} = ' + Math.abs(A.b)
          + (A.b > 0 ? ' = ' + A.b + '\\ \\checkmark' : ' \\neq ' + tz(A.b)) + ';\\quad ' + mengeTex(A.L); } },

      /* a/(x − p) = b mit ganzzahliger Lösung x = p + a/b. |b| ≥ 2 hält «mal statt durch» unterscheidbar. */
      'bruch': { felder: ['n', 'x'], muster: 'ausgeschlossen: x = {n}; Lösung: x = {x}',
        schl: function(A){ return 'br|' + A.a + '|' + A.p + '|' + A.b; },
        neu: function(){
          var b = zufall([2, 3, 4, 5, 6, -2, -3]), m = zufall([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5]), p;
          do { p = zufallG(-7, 7); } while (p === 0 || p === -m || 2 * p === -m);
          var falsch = [m, m - p, b * m * b + p], x = p + m;            // die drei Fehlwerte: paarweise verschieden und nicht die Lösung
          if (falsch.indexOf(x) >= 0 || falsch[0] === falsch[1] || falsch[0] === falsch[2] || falsch[1] === falsch[2]) return TYPEN['bruch'].neu();
          return { a: b * m, b: b, m: m, p: p, n: p, x: p + m,
            text: 'Gib an, welche Zahl aus der Definitionsmenge ausgeschlossen ist, und löse \\(\\dfrac{' + tz(b * m) + '}{' + xp(-p) + '} = ' + tz(b) + '\\).' }; },
        fehler: function(A){ var f = [[{ n: String(-A.p), x: String(A.x) }, 'Nenner'], [{ n: String(A.p), x: String(A.m) }, 'erst'],
            [{ n: String(A.p), x: String(A.m - A.p) }, 'Gegenoperation'], [{ n: String(A.p), x: String(A.a * A.b + A.p) }, 'teil']];
          return f; },
        pruefen: function(A, e){
          var r = [], vp = (A.p < 0 ? '+' : '-') + Math.abs(A.p), gp = (A.p < 0 ? '-' : '+') + Math.abs(A.p);
          if (!gl(e.n, A.n)) r.push('Ausgeschlossen ist die Zahl, für die der Nenner \\(' + xp(-A.p) + '\\) null wird. Setz deine Zahl ein und rechne nach.');
          if (!gl(e.x, A.x)){
            if (gl(e.x, A.m)) r.push('Das ist erst der Wert des Nenners \\(' + xp(-A.p) + '\\). Noch ein Schritt bis \\(x\\).');
            else if (gl(e.x, A.m - A.p)) r.push('Letzter Schritt: Die Gegenoperation zu \\(' + vp + '\\) ist \\(' + gp + '\\).');
            else if (gl(e.x, A.a * A.b + A.p)) r.push('Nach dem Multiplizieren mit dem Nenner steht \\(' + tz(A.a) + ' = ' + tz(A.b) + ' \\cdot (' + xp(-A.p) + ')\\): Jetzt teil durch \\(' + tz(A.b) + '\\), nicht mal.');
            else r.push('Multipliziere beide Seiten mit dem Nenner, dann mach \\(x\\) frei. Probe in der Ausgangsgleichung.');
          }
          return r.length ? r.join(' ') : null; },
        loesung: function(A){ return '\\mathbb{D} = \\mathbb{R} \\setminus \\{' + tz(A.p) + '\\};\\quad ' + tz(A.a) + ' = ' + tz(A.b) + '(' + xp(-A.p) + ')\\ \\Rightarrow\\ ' + xp(-A.p) + ' = ' + tz(A.m) + '\\ \\Rightarrow\\ x = ' + tz(A.x); } },

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      /* Sachverhalt «fest + pro Einheit = total» als a · x + b = c. Der feste und der Betrag pro Einheit sind nie gleich. */
      'ansatz': { felder: ['a', 'b', 'c', 'x'], muster: '{a} · x + {b} = {c}; x = {x}', schl: liSchl,
        neu: function(){
          var K = zufall([
            function(){ var p = zufall([65, 70, 75, 80, 90, 95, 110, 120]), G = zufall([30, 40, 45, 50, 55]), x = zufallG(2, 9);
              return [p, G, x, 'Eine Monteurin verrechnet ' + G + ' CHF Anfahrt und ' + p + ' CHF pro Stunde. Die Rechnung beträgt ' + (p * x + G) + ' CHF. Wie viele Stunden \\(x\\) hat sie gearbeitet?']; },
            function(){ var p = zufall([9, 12, 14, 15, 18, 24, 35]), G = zufall([20, 25, 30, 40, 60, 80]), x = zufallG(3, 14);
              return [p, G, x, 'Ein Baugerät kostet ' + G + ' CHF Grundgebühr und ' + p + ' CHF pro Tag. Die Miete beträgt ' + (p * x + G) + ' CHF. Wie viele Tage \\(x\\) wurde es gemietet?']; },
            function(){ var p = zufall([15, 20, 25, 30, 35, 50, 60]), G = zufall([80, 90, 120, 150, 180, 240]), x = zufallG(3, 12);
              return [p, G, x, 'Ein Becken enthält ' + G + ' Liter Wasser. Pro Minute fliessen ' + p + ' Liter dazu, bis ' + (p * x + G) + ' Liter drin sind. Wie viele Minuten \\(x\\) dauert das?']; },
            function(){ var n = zufallG(3, 9), r = zufall([4, 6, 8, 12, 14, 16]), x = zufall([15, 18, 22, 24, 25, 32, 35, 45]);
              return [n, r, x, 'Aus einer Stange von ' + (n * x + r) + ' cm werden ' + n + ' gleich lange Stücke gesägt; ' + r + ' cm bleiben übrig. Wie lang ist ein Stück (\\(x\\) in cm)?']; }
          ])();
          if (K[0] === K[1]) return TYPEN['ansatz'].neu();
          return { a: K[0], b: K[1], c: 0, d: K[0] * K[2] + K[1], x: K[2], text: K[3] + ' Stell die Gleichung auf und löse sie.' }; },
        eingabe: function(A){ return { a: String(A.a), b: String(A.b), c: String(A.d), x: String(A.x) }; },
        fehler: function(A){ return [[{ a: String(A.b), b: String(A.a), c: String(A.d), x: String(A.x) }, 'einmal'],
          [{ a: String(A.a), b: String(A.b), c: String(A.d), x: zT((A.d + A.b) / A.a) }, 'Gleichung stimmt'],
          [{ a: String(A.a), b: String(A.b), c: String(A.d + 1), x: String(A.x) }, 'rechts das Ganze']]; },
        pruefen: function(A, e){
          var glOk = gl(e.a, A.a) && gl(e.b, A.b) && gl(e.c, A.d);
          if (glOk && gl(e.x, A.x)) return null;
          if (glOk) return 'Die Gleichung stimmt. Löse sie: zuerst die Strichoperation rückgängig machen, dann die Punktoperation. Mach die Probe am Text.';
          if (gl(e.a, A.b) && gl(e.b, A.a)) return 'Fest oder pro Einheit? Vor \\(x\\) steht die Zahl, die für jede Einheit neu zählt; die andere kommt nur einmal vor.';
          if (!gl(e.c, A.d)) return 'In dieser Form steht rechts das Ganze, also die Zahl, die im Text alles zusammen angibt; was nur einmal zählt, steht links als zweites Glied.';
          return 'Geh die drei Fragen durch: Wofür steht \\(x\\)? Was zählt für jedes \\(x\\), was nur einmal? Was ergibt alles zusammen?'; },
        loesung: function(A){ return A.a + ' \\cdot x + ' + A.b + ' = ' + A.d + '\\ \\Rightarrow\\ ' + A.a + 'x = ' + (A.d - A.b) + '\\ \\Rightarrow\\ x = ' + A.x; } },

      /* Rechteck: d länger als breit, Umfang U = 4b + 2d. */
      'rechteck': { felder: ['b', 'l'], muster: 'Breite = {b} cm; Länge = {l} cm',
        schl: function(A){ return 're|' + A.d + '|' + A.U; },
        neu: function(){
          var b = zufallG(6, 40), d = zufall([2, 3, 4, 6, 7, 8, 9, 10, 12, 14, 15, 20]);
          return { b: b, d: d, l: b + d, U: 4 * b + 2 * d,
            text: zufall(['Ein rechteckiges Blech', 'Eine rechteckige Platte', 'Ein rechteckiger Rahmen']) + ' ist ' + d + ' cm länger als breit. Der Umfang beträgt ' + (4 * b + 2 * d) + ' cm. Wie breit und wie lang?' }; },
        fehler: function(A){ return [[{ b: zT((A.U - A.d) / 2), l: zT((A.U - A.d) / 2 + A.d) }, 'zwei Breiten'], [{ b: String(A.l), l: String(A.b) }, 'vertauscht'],
          [{ b: String(A.b), l: String(A.b) }, 'länger']]; },
        pruefen: function(A, e){
          if (gl(e.b, A.b) && gl(e.l, A.l)) return null;
          if (gl(e.b, A.l) && gl(e.l, A.b)) return 'Breite und Länge sind vertauscht: Die Länge ist die grössere Zahl.';
          if (gl(e.b, (A.U - A.d) / 2)) return 'Der Umfang besteht aus zwei Breiten und zwei Längen, nicht aus je einer.';
          if (gl(e.b, A.b)) return 'Die Breite stimmt. Die Länge ist ' + A.d + ' cm länger als die Breite.';
          if (gl(e.l - e.b, A.d)) return 'Der Unterschied stimmt, der Umfang nicht: Rechne \\(2 \\cdot \\text{Breite} + 2 \\cdot \\text{Länge}\\) mit deinen Zahlen nach.';
          return 'Setz \\(b\\) für die Breite, dann ist die Länge \\(b + ' + A.d + '\\). Der Umfang hat zwei Breiten und zwei Längen.'; },
        loesung: function(A){ return '2b + 2(b + ' + A.d + ') = ' + A.U + '\\ \\Rightarrow\\ 4b + ' + (2 * A.d) + ' = ' + A.U + '\\ \\Rightarrow\\ b = ' + A.b + ',\\ b + ' + A.d + ' = ' + A.l; } },

      /* ── Kapitel 5 ─────────────────────────────────────────────── */
      'signalwort': { felder: ['zeichen', 'dabei'], muster: 'x {zeichen:≤|≥|<|>} Grenze; die Grenze gehört dazu: {dabei:ja|nein}',
        schl: function(A){ return 'sw|' + A.zeichen + '|' + A.g; },
        neu: function(){
          var W = zufall([['höchstens', '≤', 'beträgt'], ['nicht mehr als', '≤', 'beträgt'], ['maximal', '≤', 'beträgt'],
            ['mindestens', '≥', 'beträgt'], ['nicht weniger als', '≥', 'beträgt'], ['wenigstens', '≥', 'beträgt'],
            ['weniger als', '<', 'beträgt'], ['unter', '<', 'liegt'], ['kleiner als', '<', 'ist'],
            ['mehr als', '>', 'beträgt'], ['über', '>', 'liegt'], ['grösser als', '>', 'ist']]);
          var G = zufall([['Die Last', 'kg', [120, 250, 320, 480, 750, 900]], ['Der Druck', 'bar', [2, 4, 6, 9, 11]], ['Die Temperatur', '°C', [25, 55, 60, 70, 95]],
            ['Die Bohrtiefe', 'mm', [8, 24, 28, 32, 42]], ['Die Spannung', 'V', [12, 24, 48, 230]], ['Die Wandstärke', 'mm', [5, 6, 7, 9, 13]]]);
          var g = zufall(G[2]);
          return { zeichen: W[1], dabei: (W[1] === '≤' || W[1] === '≥') ? 'ja' : 'nein', g: g, wort: W[0],
            text: '«' + G[0] + ' \\(x\\) ' + W[2] + ' ' + W[0] + ' ' + g + ' ' + G[1] + '.» Welches Zeichen passt, und gehört die Grenze ' + g + ' dazu?' }; },
        dreh: { '≤': '≥', '≥': '≤', '<': '>', '>': '<' }, streng: { '≤': '<', '≥': '>', '<': '≤', '>': '≥' },
        fehler: function(A){ return [[{ zeichen: this.dreh[A.zeichen], dabei: A.dabei }, 'Richtung'], [{ zeichen: this.streng[A.zeichen], dabei: A.dabei === 'ja' ? 'nein' : 'ja' }, 'Richtung stimmt'],
          [{ zeichen: A.zeichen, dabei: A.dabei === 'ja' ? 'nein' : 'ja' }, 'Zeichen stimmt']]; },
        pruefen: function(A, e){
          if (e.zeichen === A.zeichen && e.dabei === A.dabei) return null;
          var nachOben = function(zc){ return zc === '≥' || zc === '>'; };
          if (nachOben(e.zeichen) !== nachOben(A.zeichen)) return 'Richtung: Darf \\(x\\) nach diesem Satz grösser oder kleiner sein als ' + A.g + '? Setz eine Zahl ein, die sicher passt.';
          if (e.zeichen !== A.zeichen) return 'Die Richtung stimmt. Jetzt die Grenze: Setz \\(x = ' + A.g + '\\) in den Satz ein. Stimmt er dann noch?';
          return 'Das Zeichen stimmt. Was sagt es über die Grenze selbst? Ein Zeichen mit Gleichheitsstrich schliesst sie ein.'; },
        loesung: function(A){ return 'x ' + ({ '≤': '\\le', '≥': '\\ge', '<': '<', '>': '>' })[A.zeichen] + ' ' + A.g + ';\\quad \\text{die Grenze gehört ' + (A.dabei === 'ja' ? '' : 'nicht ') + 'dazu}'; } },

      /* Ungleichung mit Anzahl: a · n + b ≤ c («höchstens», abrunden) oder ≥ c («mindestens», aufrunden). In rund
         einem Viertel der Fälle ist die Grenze ganzzahlig — dann gehört sie selbst dazu. */
      'anzahl': { felder: ['a', 'b', 'zeichen', 'c', 'n'], muster: '{a} · n + {b} {zeichen:≤|≥} {c}; n = {n}',
        schl: function(A){ return 'un|' + A.a + '|' + A.b + '|' + A.c; },
        neu: function(){
          var oben = Math.random() < 0.6, a, b, c, n, text, ganz = Math.random() < 0.25;
          if (oben){
            a = zufall([12, 15, 16, 22, 24, 28, 35, 45]); b = zufall([20, 30, 50, 60, 85, 110]); n = zufallG(6, 24);
            c = a * n + b + (ganz ? 0 : zufallG(1, a - 1));
            if (Math.floor(c / a) <= n + 1) return TYPEN['anzahl'].neu();       // «b vergessen» ist weder richtig noch gleich «eins zu viel»
            text = zufall(['Ein Anhänger', 'Ein Warenlift', 'Eine Hebebühne']) + ' trägt höchstens ' + c + ' kg. Geladen sind schon ' + b + ' kg, dazu kommen Kisten zu je ' + a + ' kg. Wie viele Kisten \\(n\\) höchstens?';
          } else {
            a = zufall([45, 55, 65, 70, 85, 95]); b = zufall([40, 50, 60, 80, 90]); n = zufallG(3, 12);
            c = a * n + b - (ganz ? 0 : zufallG(1, a - 1));
            if (Math.ceil(c / a) === n || Math.ceil(c / a) === n - 1) return TYPEN['anzahl'].neu();
            text = 'Ein Auftrag bringt ' + b + ' CHF Pauschale und ' + a + ' CHF pro Stunde. Er soll mindestens ' + c + ' CHF einbringen. Wie viele ganze Stunden \\(n\\) mindestens?';
          }
          return { a: a, b: b, c: c, n: n, zeichen: oben ? '≤' : '≥', oben: oben, ganz: ganz, text: text + ' Stell die Ungleichung auf und gib \\(n\\) an.' }; },
        fehler: function(A){ return [[{ a: String(A.a), b: String(A.b), zeichen: A.zeichen, c: String(A.c), n: String(A.oben ? A.n + 1 : A.n - 1) }, 'Probe'],
          [{ a: String(A.a), b: String(A.b), zeichen: A.oben ? '≥' : '≤', c: String(A.c), n: String(A.n) }, 'Signalwort'],
          [{ a: String(A.b), b: String(A.a), zeichen: A.zeichen, c: String(A.c), n: String(A.n) }, 'einmal'],
          [{ a: String(A.a), b: String(A.b), zeichen: A.zeichen, c: String(A.c), n: String(A.oben ? Math.floor(A.c / A.a) : Math.ceil(A.c / A.a)) }, 'gehört']]; },
        pruefen: function(A, e){
          var r = [];
          if (gl(e.a, A.b) && gl(e.b, A.a)) r.push('Fest oder pro Einheit? Vor \\(n\\) steht die Zahl, die für jede Einheit neu zählt; die andere kommt nur einmal vor.');
          else if (!gl(e.a, A.a) || !gl(e.b, A.b) || !gl(e.c, A.c)) r.push('Die Ungleichung stimmt noch nicht: Links steht, was zusammenkommt, rechts die Grenze aus dem Text.');
          if (e.zeichen !== A.zeichen) r.push('Lies das Signalwort nochmals: Ist die Grenze eine obere oder eine untere?');
          if (r.length) return r.join(' ');
          if (gl(e.n, A.n)) return null;
          if (gl(e.n, A.oben ? Math.floor(A.c / A.a) : Math.ceil(A.c / A.a))) return 'Die Ungleichung stimmt. Beim Auflösen gehört auch die feste Zahl ' + A.b + ' hinüber.';
          return 'Die Ungleichung stimmt. Mach die Probe mit deinem \\(n\\) und mit der Nachbarzahl: Gesucht ist die ' + (A.oben ? 'grösste' : 'kleinste') + ' ganze Zahl, die die Ungleichung noch erfüllt.'; },
        loesung: function(A){ var g = (A.c - A.b) / A.a; return A.a + 'n + ' + A.b + (A.oben ? ' \\le ' : ' \\ge ') + A.c + '\\ \\Rightarrow\\ n ' + (A.oben ? '\\le ' : '\\ge ') + (gl(g, Math.round(g)) ? g : (Math.floor(g * 100) / 100) + '\\ldots') + '\\ \\Rightarrow\\ n = ' + A.n; } },

      /* Gleichungssystem aus «zusammen» und «um … mehr» aufstellen und ein Zahlenpaar in beiden Gleichungen prüfen. */
      'system': { felder: ['s', 'd', 'ist'], muster: 'x + y = {s}; x − y = {d}; ist das Paar eine Lösung? {ist:ja|nein}',
        schl: function(A){ return 'sy|' + A.s + '|' + A.d; },
        neu: function(){
          var y = zufallG(4, 30), d = zufallG(2, 15), x = y + d, s = x + y, art = zufall(['ja', 'summe', 'differenz']), u = x, v = y;
          if (s === d * 2 || d === s) return TYPEN['system'].neu();
          if (art === 'summe'){ var k = zufall([1, 2, 3]); u = x + k; v = y - k; }          // nur die Summe stimmt
          if (art === 'differenz'){ var j = zufall([1, 2, 3]); u = x + j; v = y + j; }       // nur die Differenz stimmt
          var K = zufall([['Zwei Kabel sind zusammen ', ' m lang. Das längere (\\(x\\)) ist ', ' m länger als das kürzere (\\(y\\)).'],
            ['Zwei Bleche wiegen zusammen ', ' kg. Das schwerere (\\(x\\)) ist ', ' kg schwerer als das leichtere (\\(y\\)).'],
            ['Zwei Behälter fassen zusammen ', ' Liter. Der grössere (\\(x\\)) fasst ', ' Liter mehr als der kleinere (\\(y\\)).']]);
          return { s: s, d: d, ist: art === 'ja' ? 'ja' : 'nein', u: u, v: v, art: art,
            text: K[0] + s + K[1] + d + K[2] + ' Stell das Gleichungssystem auf und prüfe das Paar \\((x \\mid y) = (' + u + ' \\mid ' + v + ')\\).' }; },
        fehler: function(A){ return [[{ s: String(A.d), d: String(A.s), ist: A.ist }, 'Summe'], [{ s: String(A.s), d: String(A.d), ist: A.ist === 'ja' ? 'nein' : 'ja' }, 'beide']]; },
        pruefen: function(A, e){
          if (gl(e.s, A.s) && gl(e.d, A.d) && e.ist === A.ist) return null;
          if (gl(e.s, A.d) && gl(e.d, A.s)) return '«Zusammen» ist die Summe \\(x + y\\), «um so viel mehr» die Differenz \\(x - y\\).';
          if (!gl(e.s, A.s) || !gl(e.d, A.d)) return 'Lies die zwei Aussagen einzeln: Eine nennt, was beide zusammen ergeben, die andere, um wie viel sie sich unterscheiden.';
          return 'Das System stimmt. Setz das Paar in beide Gleichungen ein: Eine Lösung muss beide erfüllen, nicht nur eine.'; },
        loesung: function(A){ return 'x + y = ' + A.s + ',\\ x - y = ' + A.d + ';\\quad ' + A.u + ' + ' + A.v + ' = ' + (A.u + A.v) + (A.u + A.v === A.s ? '\\ \\checkmark' : ' \\neq ' + A.s)
          + ',\\ ' + A.u + ' - ' + A.v + ' = ' + (A.u - A.v) + (A.u - A.v === A.d ? '\\ \\checkmark' : ' \\neq ' + A.d); } }
    };
    window.__lpTypen = TYPEN; window.__lpSperre = SPERRE;        // Testhaken (pruefe.mjs)

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false;
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        for (var v = 0; v < 60 && gesperrt(T, A); v++) A = T.neu();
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
        var e = {}, leer = false, kaputt = false, komma = false;
        ein.querySelectorAll('select').forEach(function(w){ e[w.dataset.f] = w.value; if (!w.value) leer = true; });
        ein.querySelectorAll('input').forEach(function(i){
          if (i.dataset.f === 'L'){ e.L = i.value; var mm = menge(i.value); if (mm.leer) leer = true; if (mm.komma) komma = true; return; }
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

  /* ---------- Bilder in den Aufgaben ----------
     <svg class="waage mini-waage" data-w="Kisten links, Gewicht links, Kisten rechts, Gewicht rechts"> — Waage im Gleichgewicht;
     <svg class="strahl mini-strahl" data-z="≥,15" data-bereich="0,30"> — Lösungsmenge am Zahlenstrahl. */
  document.querySelectorAll('svg.mini-waage[data-w]').forEach(function(svg){
    var w = svg.dataset.w.split(',').map(Number);
    Waage(svg)([w[0], w[1]], [w[2], w[3]], 0);
    svg.setAttribute('role', 'img');
  });
  document.querySelectorAll('svg.mini-strahl[data-z]').forEach(function(svg){
    var p = svg.dataset.z.split(','), b = (svg.dataset.bereich || '0,50').split(',').map(Number);
    Strahl(svg, { x0: b[0], x1: b[1], strich: +svg.dataset.strich || 5, zahl: +svg.dataset.zahl || 10 }).zeichne(p[0], +p[1], null);
    svg.setAttribute('role', 'img');
  });
})();
</script>
