<script>
/* Leitprogramm Zehnerpotenzen und Quadratwurzeln (GF 1.4) — Simulationen mit Aufgabenleiste (Kapitel 1: Stellentafel,
   Kapitel 2: Faktor-Kacheln, Kapitel 3: Quadrat einschachteln, Kapitel 4: Quadrat zerlegen), Umformer «Was zuerst?»
   (Kapitel 5), Übungen mit Rückmeldung. Grundgerüst (Zahlen lesen, Aufgabenleiste, Umformer, Übungsrahmen) wie im
   Leitprogramm Lineare Gleichungen (scripts/lp/lineare-gleichungen/seite.js). Notation wie auf der Themenseite 1.4:
   wissenschaftliche Notation a · 10^n mit 1 ≤ |a| < 10, Dezimalpunkt, √a nichtnegativ.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Basis, Mantisse, erste Potenz, Seite · orange = Exponent,
   zweite Potenz, Teilquadrat · grün = Ergebnis, Ziel · rot = Fehler. */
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
  function zz(v){ var r = Math.round(v * 1000) / 1000; return (Math.abs(v - r) > 1e-9 ? '≈ ' : '') + z(v); }
  function gl(a, b){ return Math.abs(a - b) < 1e-9; }

  /* ---------- Zahlen und Lösungsmengen lesen ----------
     Zahl: -3, 0.5, 1/2, -2/3, Dezimalkomma wird verstanden (und angemerkt).
     Menge: «{0; 3}», «0; 3», «3;0;0» (Reihenfolge und Doppelte egal), «{}» oder «leer» für die leere
     Menge, «R» oder «ℝ» für alle Zahlen. Getrennt wird mit Strichpunkt; «0, 3» (Komma mit Leerschlag)
     gilt auch als Trenner. */
  function zahl(s){
    var komma = /\d,\d/.test(s);
    s = String(s).trim().replace(/\u2212/g, '-').replace(/(\d)['\u2019](?=\d{3})/g, '$1').replace(/(\d),(\d)/g, '$1.$2').replace(/\s+/g, '').replace(/^\+/, '');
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

  /* ---------- Umformer: Schritte selbst wählen ----------
     Übernommen aus dem Leitprogramm Lineare Gleichungen, hier für Terme (Kapitel 5): In jedem Schritt wählt man, was
     als Nächstes gerechnet wird, füllt am Schluss die Lücke (den Wert) und landet auf einem Endknoten.
     Unterschied zur Themenseite 1.4 (Abschnitt Hierarchie: Merksatz und ein vorgerechnetes Beispiel): Die Lernenden
     entscheiden die Reihenfolge selbst; jede falsche Reihenfolge hat eine eigene Rückmeldung (HOWTO-leitprogramme §8d).

     Eine Aufgabe ist ein kleiner Graph von Knoten:
       { z: 'LaTeX der Zeile', frage: 'Text über den Knöpfen',
         w: [[Knopftext, Ziel | '!Rückmeldung' | '?Hinweis', Schritt (rechts neben der Zeile)], …]   — Schritt wählen
         feld: { muster: '= {w}', soll: { w: 28 }, fehler: [[{…}, 'Text']], tipp: 'Text', nach: Ziel }  — Lücke füllen
         ende: 'Text' }                                                         — Endknoten: gelöst
     Der Endknoten trägt zusätzlich L: 'ENDE', weil .claude/tools/pruef-umformer.mjs einen Knoten ohne w, feld und L
     als Sackgasse meldet; ausgewertet wird L hier nie (ende geht vor). Die Zweige für Lösungsmengen (L, probe) sind
     vom Vorbild geblieben und werden in diesem Leitprogramm nicht benutzt. */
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
        wahl.innerHTML = K.ende != null ? '<div class="uf-loesung">' + K.ende + '</div>'
          : '<div class="uf-loesung">\\(' + mengeTex(K.L) + '\\)</div>' + (K.probe ? '<p class="uf-probe">Probe: \\(' + K.probe + '\\)</p>' : '');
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
      // Endknoten eines Terms (ende): Der Wert ist eingegeben, die Aufgabe ist gelöst — ohne Lösungsmenge.
      if (knoten(ziel).ende != null){ fertig = true; meldung('richtig', '✓ Richtig.'); zeichnen(); pruefen(); return; }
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
      if (kaputt) return meldung('hinweis', 'Gib eine Zahl ein, zum Beispiel <code>-3</code> oder <code>0.5</code>.');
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
      if (e.kaputt) return meldung('hinweis', e.xgleich ? 'Gefragt ist die Lösungsmenge, zum Beispiel <code>{3}</code> statt <code>x = 3</code>.' : 'Trenne die Lösungen mit Strichpunkt: <code>{0; 3}</code>. Brüche als <code>1/3</code>.');
      if (mengeGleich(e, K.L)){
        fertig = true; meldung('richtig', '✓ Richtig' + (e.komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + '.'); zeichnen(); pruefen(); return;
      }
      var soll = K.L, t;
      if (K.Lfalsch) for (var q = 0; q < K.Lfalsch.length; q++) if (mengeGleich(e, K.Lfalsch[q][0])) return meldung('falsch', K.Lfalsch[q][1]);
      if (soll === 'R') t = e.werte.length ? 'Die Aussage, die übrig bleibt, ist wahr — für <b>jedes</b> \\(x\\). Schreib <code>R</code>.' : 'Die Aussage ist wahr, nicht falsch: Jede Zahl ist Lösung.';
      else if (!soll.length) t = e.alle ? 'Die Aussage, die übrig bleibt, ist falsch — keine Zahl erfüllt die Gleichung.' : 'Schau auf die letzte Zeile: Gibt es überhaupt eine Zahl, die passt?';
      else if (e.werte.length < soll.length && e.werte.every(function(w){ return soll.some(function(v){ return gl(v, w); }); })) t = 'Es fehlt eine Lösung — schau auf die letzte Zeile: Dort stehen ' + soll.length + '.';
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
  function umformerSim(id, aufgaben){
    var fig = document.getElementById(id); if (!fig) return;
    var U = Umformer(fig, aufgaben);
    fig.__aufgaben = aufgaben; fig.__U = U;      // Testhaken (Prüfskript des Umformers)
    var sim = { zustand: U.zustand, aufraeumen: function(){}, ende: U.leeren };
    var pr = Leiste(fig, aufgaben.map(function(a){
      return { text: a.text, setup: function(){ U.laden(a); }, ok: function(s){ return s.fertig && s.aufgabe === a; } }; }), sim);
    U.setPruefen(pr);
  }

  /* ---------- gemeinsame Helfer der Simulationen ---------- */
  function rel(a, b){ return Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b)); }
  /* Ziffernfolge D (ohne führende Null) mal 10^k als Dezimalzahl, exakt (kein Gleitkomma): dez('46', 3) = '46000',
     dez('38', -4) = '0.0038'. */
  function dez(D, k){
    if (k >= 0) return D + new Array(k + 1).join('0');
    var L = D.length;
    if (-k < L) return D.slice(0, L + k) + '.' + D.slice(L + k);
    return '0.' + new Array(-k - L + 1).join('0') + D;
  }
  /* Dreiergruppen wie auf der Themenseite: 46 000, 0.000 047. trenner: schmales Leerzeichen bzw. '\\,' für LaTeX. */
  function gruppen(s, trenner){
    var t = s.split('.'), g = t[0].replace(/\B(?=(\d{3})+$)/g, trenner);
    if (t[1] && t[1].length > 4) return g + '.' + t[1].replace(/(\d{3})(?=\d)/g, '$1' + trenner);
    return g + (t[1] ? '.' + t[1] : '');
  }
  function hoch(n){ return '<sup>' + z(n) + '</sup>'; }

  /* ---------- Kapitel 1: Stellentafel — der Exponent nennt die Spalte ----------
     Unterschied zur Themenseite: Dort zeigt die Zoom-Skala Objekte je Zehnerpotenz, und der Umrechner «Probier selbst»
     gibt die wissenschaftliche Notation sofort aus. Hier wählt man den Exponenten n selbst: Die Zahl steht in einer
     Stellentafel, n markiert eine Spalte, und der Punkt der Mantisse steht direkt hinter dieser Spalte. Normiert ist
     die Zahl, wenn die markierte Spalte die erste Ziffer trägt. Startzahl 46 000 wie im Clip und in der Tabelle der
     Themenseite; Start n = 0 löst keine Aufgabe (alle Ziele haben n ≠ 0). Spalten 10^6 … 10^-8 decken jede Zahl und
     jeden Reglerwert (n von −8 bis 6). */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var svg = fig.querySelector('svg'), nr = fig.querySelector('input[data-p="n"]'), bewegt = {}, pruefen = function(){};
    var ZAHLEN = [['46', 3], ['725', 3], ['38', -4], ['61', -8], ['34', 5], ['5', -1]];   // Ziffern, Stellenwert der letzten Ziffer
    var zi = 0, S0 = 6, S1 = -8, B = 40, Y0 = 46, H = 58;
    nr.addEventListener('input', function(){ bewegt.n = true; zeichnen(); });
    function zust(){
      var Z = ZAHLEN[zi], n = +nr.value, oben = Z[1] + Z[0].length - 1;
      nr.parentNode.querySelector('.sl-val').textContent = z(n);
      return { zi: zi, n: n, D: Z[0], e: Z[1], oben: oben, norm: n === oben, bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; zi = 0; } };
    function xs(p){ return (S0 - p) * B; }                 // linker Rand der Spalte 10^p
    function zeichnen(){
      var s = zust(), p, i;
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      for (p = S0; p >= S1; p--){
        el(svg, 'rect', { x: xs(p) + 1, y: Y0, width: B - 2, height: H, rx: 4, 'class': 'st-zelle' + (p === s.n ? ' st-aktiv' : '') });
        if (p % 3 === 0 && p !== s.n){
          var t = el(svg, 'text', { x: xs(p) + B / 2, y: Y0 - 8, 'text-anchor': 'middle', 'class': 'st-kopf' }, p === 0 ? '1' : '10');
          if (p !== 0) el(t, 'tspan', { dy: -6, 'class': 'st-hoch' }, z(p));
        }
      }
      var k = el(svg, 'text', { x: xs(s.n) + B / 2, y: Y0 - 10, 'text-anchor': 'middle', 'class': 'st-kopf st-kopf-aktiv' }, '10');
      el(k, 'tspan', { dy: -8, 'class': 'st-hoch' }, z(s.n));
      // Ziffern der Zahl: von der höchsten Stelle (mindestens Einer) bis zur letzten Ziffer (höchstens Einer)
      var von = Math.max(s.oben, 0), bis = Math.min(s.e, 0);
      for (p = von; p >= bis; p--){
        i = s.oben - p;
        var zif = (i >= 0 && i < s.D.length) ? s.D.charAt(i) : '0', echt = i >= 0 && i < s.D.length;
        el(svg, 'text', { x: xs(p) + B / 2, y: Y0 + 40, 'text-anchor': 'middle', 'class': 'st-ziffer' + (echt ? '' : ' st-null') }, zif);
      }
      // Dezimalpunkt der Zahl (fest, hinter den Einern) und Punkt der Mantisse (hinter der Spalte 10^n)
      var xp = xs(-1), xm = xs(s.n - 1);
      if (s.e < 0) el(svg, 'circle', { cx: xp, cy: Y0 + 42, r: 3.2, 'class': 'st-punkt' });
      el(svg, 'polygon', { points: xm + ',' + (Y0 + H + 4) + ' ' + (xm - 7) + ',' + (Y0 + H + 17) + ' ' + (xm + 7) + ',' + (Y0 + H + 17), 'class': 'st-marke' });
      el(svg, 'line', { x1: xm, y1: Y0 + 4, x2: xm, y2: Y0 + H - 4, 'class': 'st-mlinie' });
      if (s.n !== 0){
        var yy = Y0 + H + 34, r = xm < xp ? 1 : -1;
        el(svg, 'line', { x1: xp, y1: yy, x2: xm + r * 9, y2: yy, 'class': 'st-pfeil' });
        el(svg, 'polygon', { points: xm + ',' + yy + ' ' + (xm + r * 10) + ',' + (yy - 5) + ' ' + (xm + r * 10) + ',' + (yy + 5), 'class': 'st-marke' });
        el(svg, 'text', { x: Math.max(60, Math.min(540, (xp + xm) / 2)), y: yy + 18, 'text-anchor': 'middle', 'class': 'st-kopf' },
          Math.abs(s.n) + (Math.abs(s.n) === 1 ? ' Stelle nach ' : ' Stellen nach ') + (s.n > 0 ? 'links' : 'rechts'));
      }
      var a = dez(s.D, s.e - s.n);
      fig.querySelector('[data-rolle="formel"]').innerHTML = '<span class="nb">' + gruppen(dez(s.D, s.e), '\u202f') + '</span> = <span class="nb">' + sp('tx-blau', gruppen(a, '\u202f')) + ' · 10' + sp('tx-orange', hoch(s.n)) + '</span><br>'
        + (s.norm ? sp('tx-gruen', 'normiert: genau eine Ziffer, nicht null, vor dem Punkt') : '<span class="nb">nicht normiert:</span> die Mantisse <span class="nb">' + gruppen(a, '\u202f') + '</span> liegt nicht zwischen 1 und 10');
      fig.classList.toggle('treffer', s.norm);
      pruefen();
    }
    function ziel(i){ return { setup: function(){ zi = i; }, ok: function(s){ return s.zi === i && s.norm; } }; }
    function auf(text, o){ o.text = text; return o; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde \\(46\\,000\\): Zieh am Exponenten \\(n\\). Was passiert mit dem Punkt der Mantisse?', ok: function(s){ return s.zi === 0 && s.bewegt.n; } },
      auf('Neue Zahl \\(725\\,000\\): Stell \\(n\\) so ein, dass die Zahl normiert ist — genau eine Ziffer, nicht null, vor dem Punkt.', ziel(1)),
      auf('Die Zahl \\(0.0038\\) ist kleiner als \\(1\\): Stell \\(n\\) so ein, dass sie normiert ist.', ziel(2)),
      auf('Normiere \\(0.000\\,000\\,61\\).', ziel(3)),
      auf('Normiere \\(3\\,400\\,000\\).', ziel(4)),
      auf('Normiere \\(0.5\\).', ziel(5))
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Faktor-Kacheln — der Exponent zählt Faktoren ----------
     Unterschied zur Animation «Faktor-Kacheln» der Themenseite (P1 und P2, frei): Hier führt die Leiste durch drei
     Modi (mal, durch, hoch), und die Ziele sind Zustände — auch der Exponent null und ein negativer Exponent, die
     beim Kürzen sichtbar entstehen. Start a³ · a⁴ wie im Beispiel P1 der Themenseite (2³ · 2⁴) und im Clip.
     Regler n und m von 1 bis 6: Höchstens 12 Kacheln in einer Reihe, höchstens 6 Reihen — alles im Bild. */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var svg = fig.querySelector('svg'), nR = fig.querySelector('input[data-p="n"]'), mR = fig.querySelector('input[data-p="m"]'),
        mod = fig.querySelector('.sim-wahl'), bewegt = {}, pruefen = function(){};
    nR.addEventListener('input', function(){ bewegt.n = true; zeichnen(); });
    mR.addEventListener('input', function(){ bewegt.m = true; zeichnen(); });
    mod.addEventListener('change', zeichnen);
    function zust(){
      var n = +nR.value, m = +mR.value, o = mod.value;
      nR.parentNode.querySelector('.sl-val').textContent = z(n);
      mR.parentNode.querySelector('.sl-val').textContent = z(m);
      return { n: n, m: m, op: o, e: o === 'mal' ? n + m : o === 'durch' ? n - m : n * m, bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; mod.value = 'mal'; } };
    function kachel(x, y, g, cls, weg){
      el(svg, 'rect', { x: x, y: y, width: g, height: g, rx: 5, 'class': 'ka ' + cls + (weg ? ' ka-weg' : '') });
      el(svg, 'text', { x: x + g / 2, y: y + g / 2 + g * 0.16, 'text-anchor': 'middle', 'font-size': g * 0.5, 'class': 'ka-text' + (weg ? ' ka-weg' : '') }, 'a');
      if (weg) el(svg, 'line', { x1: x + 3, y1: y + g - 3, x2: x + g - 3, y2: y + 3, 'class': 'ka-strich' });
    }
    function zeichnen(){
      var s = zust(), i, j, g, x0, txt, E = function(v, cls){ return cls ? sp(cls, hoch(v)) : hoch(v); };
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      if (s.op === 'mal'){
        g = 40; x0 = (600 - (s.n + s.m) * 46 - 24) / 2;
        for (i = 0; i < s.n; i++) kachel(x0 + i * 46, 80, g, 'ka-n');
        el(svg, 'text', { x: x0 + s.n * 46 + 9, y: 108, 'text-anchor': 'middle', 'class': 'ka-zeichen' }, '·');
        for (i = 0; i < s.m; i++) kachel(x0 + s.n * 46 + 24 + i * 46, 80, g, 'ka-m');
        el(svg, 'text', { x: 300, y: 160, 'text-anchor': 'middle', 'class': 'st-kopf' }, s.n + ' + ' + s.m + ' = ' + (s.n + s.m) + ' Faktoren');
        txt = 'a' + E(s.n, 'tx-blau') + ' · a' + E(s.m, 'tx-orange') + ' = a<sup>' + sp('tx-blau', s.n) + ' + ' + sp('tx-orange', s.m) + '</sup> = ' + sp('tx-gruen', 'a' + hoch(s.e));
      } else if (s.op === 'durch'){
        g = 40; var w = Math.max(s.n, s.m) * 46; x0 = (600 - w) / 2; var kurz = Math.min(s.n, s.m);
        for (i = 0; i < s.n; i++) kachel(x0 + i * 46, 44, g, 'ka-n', i < kurz);
        el(svg, 'line', { x1: x0 - 8, y1: 97, x2: x0 + w + 2, y2: 97, 'class': 'ka-bruch' });
        for (i = 0; i < s.m; i++) kachel(x0 + i * 46, 110, g, 'ka-m', i < kurz);
        el(svg, 'text', { x: 300, y: 182, 'text-anchor': 'middle', 'class': 'st-kopf' },
          kurz + (kurz === 1 ? ' Paar' : ' Paare') + ' gekürzt; übrig: ' + (s.e > 0 ? s.e + (s.e === 1 ? ' Faktor' : ' Faktoren') + ' oben' : s.e < 0 ? (-s.e) + (s.e === -1 ? ' Faktor' : ' Faktoren') + ' unten' : 'nichts, also 1'));
        txt = 'a' + E(s.n, 'tx-blau') + ' : a' + E(s.m, 'tx-orange') + ' = a<sup>' + sp('tx-blau', s.n) + ' − ' + sp('tx-orange', s.m) + '</sup> = ' + sp('tx-gruen', 'a' + hoch(s.e))
          + (s.e < 0 ? ' = ' + sp('tx-gruen', '1 / a' + hoch(-s.e)) : s.e === 0 ? ' = ' + sp('tx-gruen', '1') : '');
      } else {
        g = 26; x0 = (600 - s.n * 30) / 2; var y0 = (196 - s.m * 32) / 2;
        for (j = 0; j < s.m; j++){
          el(svg, 'rect', { x: x0 - 5, y: y0 + j * 32 - 3, width: s.n * 30 + 6, height: 32, rx: 6, 'class': 'ka-reihe' });
          for (i = 0; i < s.n; i++) kachel(x0 + i * 30, y0 + j * 32, g, 'ka-n');
        }
        el(svg, 'text', { x: 300, y: 216, 'text-anchor': 'middle', 'class': 'st-kopf' }, s.m + (s.m === 1 ? ' Reihe' : ' Reihen') + ' zu je ' + s.n + (s.n === 1 ? ' Faktor' : ' Faktoren') + ': ' + s.m + ' · ' + s.n + ' = ' + s.e + ' Faktoren');
        txt = '(a' + E(s.n, 'tx-blau') + ')' + E(s.m, 'tx-orange') + ' = a<sup>' + sp('tx-blau', s.n) + ' · ' + sp('tx-orange', s.m) + '</sup> = ' + sp('tx-gruen', 'a' + hoch(s.e));
      }
      fig.querySelector('[data-rolle="formel"]').innerHTML = '<span class="nb">' + txt + '</span>';
      pruefen();
    }
    function modus(o){ return function(){ mod.value = o; }; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh \\(n\\) und \\(m\\) im Modus «mal». Wie entsteht der Exponent des Ergebnisses?', ok: function(s){ return s.op === 'mal' && s.bewegt.n && s.bewegt.m; } },
      { text: 'Modus «mal»: Leg \\(a^2 \\cdot a^6\\). Wie viele Faktoren sind es zusammen?', ok: function(s){ return s.op === 'mal' && s.n === 2 && s.m === 6; } },
      { text: 'Modus «durch»: Leg \\(a^6 : a^3\\). Was bleibt nach dem Kürzen?', setup: modus('durch'), ok: function(s){ return s.op === 'durch' && s.n === 6 && s.m === 3; } },
      { text: 'Modus «durch»: Stell \\(n\\) und \\(m\\) so ein, dass \\(a^0\\) entsteht. Welchen Wert hat der Bruch?', setup: modus('durch'), ok: function(s){ return s.op === 'durch' && s.e === 0; } },
      { text: 'Modus «durch»: Stell \\(n\\) und \\(m\\) so ein, dass \\(a^{-2}\\) entsteht. Wo liegen die übrigen Faktoren?', setup: modus('durch'), ok: function(s){ return s.op === 'durch' && s.e === -2; } },
      { text: 'Modus «hoch»: Leg \\((a^3)^2\\). Wie viele Faktoren sind es?', setup: modus('hoch'), ok: function(s){ return s.op === 'hoch' && s.n === 3 && s.m === 2; } },
      { text: 'Modus «hoch»: Stell \\(n\\) und \\(m\\) so ein, dass \\(a^{10}\\) entsteht.', setup: modus('hoch'), ok: function(s){ return s.op === 'hoch' && s.e === 10; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Quadrat einschachteln — die Seite zur Fläche ----------
     Unterschied zur Animation «√n einschachteln» der Themenseite: Dort klickt man fertige Halbierungsschritte durch.
     Hier sucht man die Seite s selbst, Stelle für Stelle: Das blaue Quadrat mit Seite s soll das gestrichelte Quadrat
     mit Fläche A gerade nicht überragen. Die Anzeige nennt s und s², nie √A. Gerechnet wird in ganzen Hundertsteln
     (s) und Zehntausendsteln (s²) — keine Rundung. Startfläche A = 30 wie in der Animation der Themenseite und im
     Clip; Start s = 1 löst keine Aufgabe. Der Regler reicht je Fläche bis zum Bildrand (max = Fenster). */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var svg = fig.querySelector('svg'), sR = fig.querySelector('input[data-p="s"]'), hR = fig.querySelector('input[data-p="h"]'),
        bewegt = {}, pruefen = function(){};
    var FL = [[3000, 7], [3600, 7], [2000, 6], [2000, 6], [2000, 6], [200, 3], [49, 1]];   // Fläche in Hundertsteln, Fenster
    var fi = 0;
    sR.addEventListener('input', function(){ bewegt.s = true; zeichnen(); });
    hR.addEventListener('input', function(){ bewegt.h = true; zeichnen(); });
    function zust(){
      var S = Math.round(+sR.value * 10) * 10 + (+hR.value), q = S * S, A = FL[fi][0] * 100;   // q und A in Zehntausendsteln
      sR.parentNode.querySelector('.sl-val').textContent = (Math.round(+sR.value * 10) / 10).toFixed(1);
      hR.parentNode.querySelector('.sl-val').textContent = '+ 0.0' + hR.value;
      return { fi: fi, S: S, q: q, A: A, bewegt: bewegt };
    }
    function fest(v, st){ return (v < 0 ? '−' : '') + Math.abs(v).toFixed(st); }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; fi = 0; sR.max = FL[0][1]; } };
    function zeichnen(){
      var s = zust(), W = FL[fi][1], M = 24, G = 252, f = G / W, i, x, sv = s.S / 100, wa = Math.sqrt(s.A / 10000);
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      var id = 'q' + Math.random().toString(36).slice(2, 8), cp = el(svg, 'clipPath', { id: id });
      el(cp, 'rect', { x: M, y: M - 6, width: G + 6, height: G + 6 });
      for (i = 0; i <= W; i++){
        x = M + i * f;
        el(svg, 'line', { x1: x, y1: M, x2: x, y2: M + G, 'class': 'gitter' });
        el(svg, 'line', { x1: M, y1: M + G - i * f, x2: M + G, y2: M + G - i * f, 'class': 'gitter' });
        if (W <= 8) el(svg, 'text', { x: x, y: M + G + 14, 'text-anchor': 'middle', 'class': 'skala' }, String(i));
      }
      el(svg, 'rect', { x: M, y: M + G - sv * f, width: sv * f, height: sv * f, 'class': 'qu-s', 'clip-path': 'url(#' + id + ')' });
      el(svg, 'rect', { x: M, y: M + G - wa * f, width: wa * f, height: wa * f, 'class': 'qu-a' });
      var klein = s.q < s.A, gleich = s.q === s.A;
      var st = s.S % 10 ? 2 : 1, stq = s.S % 10 ? 4 : 2, Atxt = z(s.A / 10000);
      fig.querySelector('[data-rolle="formel"]').innerHTML = '<span class="nb">Fläche ' + sp('tx-gruen', 'A = ' + Atxt) + ';</span> <span class="nb">Seite ' + sp('tx-blau', 's = ' + fest(sv, st)) + ';</span> '
        + '<span class="nb">s² = ' + fest(s.q / 10000, stq) + ' ' + (gleich ? '= ' + Atxt : klein ? '< ' + Atxt + ': zu klein' : '> ' + Atxt + ': zu gross') + '</span>'
        + (gleich ? '<br>' + sp('tx-gruen', '√' + Atxt + ' = ' + z(sv)) : '');
      fig.classList.toggle('treffer', gleich);
      pruefen();
    }
    function fl(i){ return function(){ fi = i; sR.max = FL[i][1]; }; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde \\(A = 30\\): Zieh an \\(s\\), bis das blaue Quadrat das gestrichelte gerade noch nicht überragt.', ok: function(s){ return s.fi === 0 && s.bewegt.s; } },
      { text: 'Neue Fläche \\(A = 36\\): Stell \\(s\\) so ein, dass \\(s^2 = 36\\) gilt.', setup: fl(1), ok: function(s){ return s.fi === 1 && s.q === s.A; } },
      { text: 'Fläche \\(A = 20\\): Stell \\(s\\) auf die grösste ganze Zahl, deren Quadrat kleiner als \\(20\\) ist.', setup: fl(2), ok: function(s){ return s.fi === 2 && s.S === 400; } },
      { text: 'Fläche \\(A = 20\\): Stell \\(s\\) auf die grösste Zahl mit einer Stelle nach dem Punkt, deren Quadrat kleiner als \\(20\\) ist.', setup: fl(3), ok: function(s){ return s.fi === 3 && s.S === 440; } },
      { text: 'Fläche \\(A = 20\\): Nimm den Hundertstel-Regler dazu und finde die grösste Zahl mit zwei Stellen nach dem Punkt, deren Quadrat kleiner als \\(20\\) ist.', setup: fl(4), ok: function(s){ return s.fi === 4 && s.S === 447; } },
      { text: 'Fläche \\(A = 2\\): Schachtle \\(\\sqrt{2}\\) auf zwei Stellen nach dem Punkt ein — die grösste Zahl, deren Quadrat kleiner als \\(2\\) ist.', setup: fl(5), ok: function(s){ return s.fi === 5 && s.S === 141; } },
      { text: 'Fläche \\(A = 0.49\\): Stell \\(s\\) so ein, dass \\(s^2 = 0.49\\) gilt. Ist die Wurzel hier kleiner oder grösser als die Zahl darunter?', setup: fl(6), ok: function(s){ return s.fi === 6 && s.q === s.A; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4: Quadrat zerlegen — teilweise die Wurzel ziehen ----------
     Unterschied zur Themenseite (Tabelle «Teilweises Wurzelziehen», kein Bild): Ein Quadrat mit Fläche N hat die Seite
     √N. Der Regler k teilt es in k · k gleiche Teilquadrate; jedes hat die Fläche N : k² und die Seite √(N : k²). Also
     √N = k · √(N : k²) — brauchbar, wenn N : k² eine ganze Zahl ist, fertig, wenn sie möglichst klein ist. Die Anzeige
     nennt nur ganze Teilflächen (nichts wird gerundet). Start √72 wie auf der Themenseite und im Clip, k = 1 löst
     keine Aufgabe. k von 1 bis 10: Das Quadrat bleibt gleich gross, nur das Gitter ändert sich. */
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var svg = fig.querySelector('svg'), kR = fig.querySelector('input[data-p="k"]'), bewegt = {}, besucht = {}, pruefen = function(){};
    var RAD = [72, 12, 45, 48, 200, 98, 30], ri = 0;
    kR.addEventListener('input', function(){ bewegt.k = true; besucht[kR.value] = true; zeichnen(); });
    function zust(){
      var k = +kR.value, N = RAD[ri], ganz = N % (k * k) === 0;
      kR.parentNode.querySelector('.sl-val').textContent = z(k);
      return { ri: ri, k: k, N: N, ganz: ganz, r: ganz ? N / (k * k) : null, bewegt: bewegt, besucht: besucht };
    }
    var sim = { zustand: zust, zeichnen: zeichnen,
      aufraeumen: function(){ for (var a in bewegt) delete bewegt[a]; for (var b in besucht) delete besucht[b]; ri = 0; } };
    function zeichnen(){
      var s = zust(), M = 30, G = 240, f = G / s.k, i;
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      el(svg, 'rect', { x: M, y: M, width: G, height: G, 'class': 'qz-gross' });
      el(svg, 'rect', { x: M, y: M + G - f, width: f, height: f, 'class': 'qz-teil' + (s.ganz ? '' : ' qz-krumm') });
      for (i = 1; i < s.k; i++){
        el(svg, 'line', { x1: M + i * f, y1: M, x2: M + i * f, y2: M + G, 'class': 'qz-linie' });
        el(svg, 'line', { x1: M, y1: M + i * f, x2: M + G, y2: M + i * f, 'class': 'qz-linie' });
      }
      el(svg, 'text', { x: M + G / 2, y: M - 9, 'text-anchor': 'middle', 'class': 'qz-text' }, 'Fläche ' + s.N + ', Seite √' + s.N);
      el(svg, 'text', { x: M + G / 2, y: M + G + 19, 'text-anchor': 'middle', 'class': 'qz-text' }, s.k + (s.k === 1 ? ' Teilquadrat' : ' Teilquadrate') + ' nebeneinander');
      if (s.ganz && f >= 22) el(svg, 'text', { x: M + f / 2, y: M + G - f / 2 + 5, 'text-anchor': 'middle', 'class': 'qz-text qz-o' }, String(s.r));
      var t = s.ganz
        ? '<span class="nb">' + s.N + ' = ' + sp('tx-blau', s.k * s.k) + ' · ' + sp('tx-orange', s.r) + ':</span> <span class="nb">' + (s.k * s.k) + (s.k === 1 ? ' Teilquadrat</span> <span class="nb">mit der Fläche ' : ' Teilquadrate</span> <span class="nb">mit je der Fläche ') + s.r + '</span><br><span class="nb">√' + s.N + ' = ' + sp('tx-blau', s.k) + ' · ' + sp('tx-orange', '√' + s.r) + '</span>'
        : '<span class="nb">' + s.N + ' : ' + (s.k * s.k) + ' ist keine ganze Zahl:</span> <span class="nb">Diese Teilung hilft nicht.</span>';
      fig.querySelector('[data-rolle="formel"]').innerHTML = t;
      pruefen();
    }
    function rad(i){ return function(){ ri = i; }; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde \\(\\sqrt{72}\\): Zieh an \\(k\\). Bei welchen \\(k\\) haben die Teilquadrate eine ganze Fläche?', ok: function(s){ return s.ri === 0 && s.bewegt.k; } },
      { text: 'Neue Wurzel \\(\\sqrt{12}\\): Stell ein \\(k \\gt 1\\) so ein, dass die Teilquadrate eine ganze Fläche haben.', setup: rad(1), ok: function(s){ return s.ri === 1 && s.k === 2; } },
      { text: 'Zieh bei \\(\\sqrt{45}\\) teilweise die Wurzel: Welches \\(k\\) passt?', setup: rad(2), ok: function(s){ return s.ri === 2 && s.k === 3; } },
      { text: 'Bei \\(\\sqrt{48}\\) gibt es zwei passende \\(k \\gt 1\\). Stell das ein, bei dem unter der Wurzel die kleinere Zahl bleibt.', setup: rad(3), ok: function(s){ return s.ri === 3 && s.k === 4; } },
      { text: 'Bei \\(\\sqrt{200}\\) passen drei \\(k \\gt 1\\). Stell das ein, bei dem unter der Wurzel die kleinste Zahl bleibt.', setup: rad(4), ok: function(s){ return s.ri === 4 && s.k === 10; } },
      { text: 'Vereinfache \\(\\sqrt{98}\\) so weit wie möglich.', setup: rad(5), ok: function(s){ return s.ri === 5 && s.k === 7; } },
      { text: 'Lässt sich bei \\(\\sqrt{30}\\) teilweise die Wurzel ziehen? Zieh \\(k\\) von \\(1\\) bis \\(10\\) durch.', setup: rad(6), ok: function(s){ return s.ri === 6 && s.besucht['10'] && s.besucht['2']; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 5: Was zuerst? — die Hierarchie Schritt für Schritt ----------
     Der Umformer dieses Leitprogramms formt Terme um: In jedem Schritt wählt man, was als Nächstes gerechnet wird
     (falsche Reihenfolgen bekommen eine eigene Rückmeldung), am Schluss gibt man den Wert ein. Die Startterme sind
     nicht die Beispiele der Themenseite und der Clips (3 + 2·√16 − (5 − 1)², −3², 2·(5 − 1)², 3·√25 − 2²). */
  var WAS = 'Was rechnest du zuerst?', DANN = 'Und dann?', WERT = 'Gib den Wert an:';
  function ende(w){ return { z: '= ' + w, L: 'ENDE', ende: 'Wert: \\(' + w + '\\)' }; }
  function wert(w, fehler, tipp){ return { muster: '= {w}', soll: { w: w }, fehler: fehler || [], tipp: tipp || 'Noch nicht. Rechne die letzte Zeile nach.', nach: 'z' }; }
  var PVS = 'Punkt vor Strich: Zuerst wird multipliziert oder dividiert, erst danach addiert oder subtrahiert.';
  /* Die richtige Wahl steht nicht immer zuvorderst: Die Knöpfe jedes Knotens werden fest gedreht (um die Länge der
     Zeile, also bei jedem Laden gleich). */
  function gedreht(aufgaben){
    aufgaben.forEach(function(A){ for (var id in A.k){ var K = A.k[id]; if (K.w && K.w.length > 1){ var d = K.z.length % K.w.length; K.w = K.w.slice(d).concat(K.w.slice(0, d)); } } });
    return aufgaben;
  }
  umformerSim('sim5', gedreht([
    { text: 'Berechne \\(4 + 3 \\cdot 2^3\\).', k: {
      a: { z: '4 + 3 \\cdot 2^3', frage: WAS, w: [['die Potenz \\(2^3\\)', 'b', '\\text{Potenz}'],
        ['die Summe \\(4 + 3\\)', '!' + PVS + ' Und vorher kommt noch die Potenz.'],
        ['das Produkt \\(3 \\cdot 2\\)', '!Potenz vor Punkt: Der Exponent \\(3\\) gehört nur zur \\(2\\). Zuerst \\(2^3\\), dann mal \\(3\\).']] },
      b: { z: '= 4 + 3 \\cdot 8', frage: DANN, w: [['das Produkt \\(3 \\cdot 8\\)', 'c', '\\text{Punkt}'], ['die Summe \\(4 + 3\\)', '!' + PVS]] },
      c: { z: '= 4 + 24', frage: WERT, feld: wert(28, [[{ w: 56 }, PVS + ' \\((4 + 3) \\cdot 8\\) wäre \\(56\\).']]) },
      z: ende(28) } },
    { text: 'Berechne \\((9 - 5)^2 \\cdot 3\\).', k: {
      a: { z: '(9 - 5)^2 \\cdot 3', frage: WAS, w: [['die Klammer \\(9 - 5\\)', 'b', '\\text{Klammer}'],
        ['die Quadrate \\(9^2\\) und \\(5^2\\)', '!Die Klammer kommt zuerst: \\((9 - 5)^2\\) ist \\(4^2 = 16\\), aber \\(9^2 - 5^2 = 56\\).'],
        ['das Produkt \\(5 \\cdot 3\\)', '!Die \\(5\\) steht in der Klammer, und die Klammer wird zuerst ausgerechnet.']] },
      b: { z: '= 4^2 \\cdot 3', frage: DANN, w: [['die Potenz \\(4^2\\)', 'c', '\\text{Potenz}'],
        ['das Produkt \\(2 \\cdot 3\\)', '!Der Exponent ist kein Faktor: \\(4^2 \\cdot 3\\) heisst \\(4 \\cdot 4 \\cdot 3\\). Zuerst die Potenz.']] },
      c: { z: '= 16 \\cdot 3', frage: WERT, feld: wert(48, [[{ w: 144 }, 'Potenz vor Punkt: \\(4^2 \\cdot 3 = 16 \\cdot 3\\). \\((4 \\cdot 3)^2\\) wäre \\(144\\).']]) },
      z: ende(48) } },
    { text: 'Berechne \\(\\sqrt{36 + 64} - 4\\).', k: {
      a: { z: '\\sqrt{36 + 64} - 4', frage: WAS, w: [['die Summe \\(36 + 64\\) unter der Wurzel', 'b', '\\text{unter der Wurzel}'],
        ['die Wurzeln \\(\\sqrt{36}\\) und \\(\\sqrt{64}\\)', '!Das Wurzelzeichen wirkt wie eine Klammer: zuerst die Summe darunter. \\(\\sqrt{36} + \\sqrt{64} = 14\\), aber \\(\\sqrt{100} = 10\\).'],
        ['die Differenz \\(64 - 4\\)', '!Die \\(64\\) steht unter der Wurzel. Was unter der Wurzel steht, wird zuerst zusammengerechnet.']] },
      b: { z: '= \\sqrt{100} - 4', frage: DANN, w: [['die Wurzel \\(\\sqrt{100}\\)', 'c', '\\text{Wurzel}'],
        ['die Differenz \\(100 - 4\\)', '!Wurzel vor Strich: Unter der Wurzel steht nur die \\(100\\).']] },
      c: { z: '= 10 - 4', frage: WERT, feld: wert(6) },
      z: ende(6) } },
    { text: 'Berechne \\(-5^2 + 30\\).', k: {
      a: { z: '-5^2 + 30', frage: WAS, w: [['die Potenz \\(5^2\\), dann das Minus davor', 'b', '\\text{Potenz}'],
        ['\\((-5) \\cdot (-5)\\)', '!Ohne Klammer gehört das Minus nicht zur Basis: \\(-5^2 = -(5^2)\\). Für \\((-5) \\cdot (-5)\\) müsste \\((-5)^2\\) dastehen.'],
        ['die Summe \\(2 + 30\\)', '!Die \\(2\\) ist ein Exponent, kein Summand. Zuerst die Potenz.']] },
      b: { z: '= -25 + 30', frage: WERT, feld: wert(5, [[{ w: 55 }, 'Vorzeichen: \\(-5^2 = -25\\), nicht \\(25\\).'], [{ w: -55 }, 'Das Minus gehört nur zu \\(25\\): \\(-25 + 30\\).']]) },
      z: ende(5) } },
    { text: 'Berechne \\(40 - 3 \\cdot (2 + 1)^2\\).', k: {
      a: { z: '40 - 3 \\cdot (2 + 1)^2', frage: WAS, w: [['die Klammer \\(2 + 1\\)', 'b', '\\text{Klammer}'],
        ['die Differenz \\(40 - 3\\)', '!' + PVS + ' Und zuerst kommt die Klammer.'],
        ['das Produkt \\(3 \\cdot 2\\)', '!Die \\(2\\) steht in der Klammer, und die Klammer wird zuerst ausgerechnet.']] },
      b: { z: '= 40 - 3 \\cdot 3^2', frage: DANN, w: [['die Potenz \\(3^2\\)', 'c', '\\text{Potenz}'],
        ['das Produkt \\(3 \\cdot 3\\)', '!Potenz vor Punkt: Der Exponent gehört nur zur zweiten \\(3\\). \\((3 \\cdot 3)^2\\) wäre \\(81\\).'],
        ['die Differenz \\(40 - 3\\)', '!' + PVS]] },
      c: { z: '= 40 - 3 \\cdot 9', frage: DANN, w: [['das Produkt \\(3 \\cdot 9\\)', 'd', '\\text{Punkt}'], ['die Differenz \\(40 - 3\\)', '!' + PVS]] },
      d: { z: '= 40 - 27', frage: WERT, feld: wert(13, [[{ w: 333 }, PVS + ' \\((40 - 3) \\cdot 9\\) wäre \\(333\\).']]) },
      z: ende(13) } },
    { text: 'Berechne \\(2 \\cdot \\sqrt{49} - (-2)^3\\).', k: {
      a: { z: '2 \\cdot \\sqrt{49} - (-2)^3', frage: WAS, w: [['die Wurzel \\(\\sqrt{49}\\)', 'b', '\\text{Wurzel}'], ['die Potenz \\((-2)^3\\)', 'c', '\\text{Potenz}'],
        ['das Produkt \\(2 \\cdot 49\\)', '!Wurzel vor Punkt: Zuerst \\(\\sqrt{49}\\), dann mal \\(2\\).']] },
      b: { z: '= 2 \\cdot 7 - (-2)^3', frage: DANN, w: [['die Potenz \\((-2)^3\\)', 'd', '\\text{Potenz}'], ['das Produkt \\(2 \\cdot 7\\)', '?Erlaubt, denn die Potenz steht in einem anderen Summanden. Die Reihenfolge der Hierarchie ist aber: zuerst alle Potenzen und Wurzeln, dann die Punktrechnungen.'],
        ['die Differenz \\(7 - (-2)\\)', '!' + PVS + ' Und vorher kommt die Potenz.']] },
      c: { z: '= 2 \\cdot \\sqrt{49} - (-8)', frage: DANN, w: [['die Wurzel \\(\\sqrt{49}\\)', 'd', '\\text{Wurzel}'], ['das Produkt \\(2 \\cdot 49\\)', '!Wurzel vor Punkt: Zuerst \\(\\sqrt{49}\\), dann mal \\(2\\).']] },
      d: { z: '= 2 \\cdot 7 - (-8)', frage: DANN, w: [['das Produkt \\(2 \\cdot 7\\)', 'e', '\\text{Punkt}'], ['die Differenz \\(7 - (-8)\\)', '!' + PVS]] },
      e: { z: '= 14 - (-8)', frage: WERT, feld: wert(22, [[{ w: 6 }, 'Minus mal minus: \\(14 - (-8) = 14 + 8\\).']]) },
      z: ende(22) } }
  ]));

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function zT(v){ return String(+v); }
    function kl(v){ return v < 0 ? '(' + v + ')' : String(v); }             // negative Zahl in Klammern
    function mant(D){ return D.charAt(0) + (D.length > 1 ? '.' + D.slice(1) : ''); }
    function ganz(v){ return Math.abs(v - Math.round(v)) < 1e-9; }
    function ggT(a, b){ a = Math.abs(a); b = Math.abs(b); while (b){ var t = a % b; a = b; b = t; } return a; }
    function eindeutig(k, soll){   // Kandidaten [Eingabe, Stichwort]: keine, die der Lösung gleicht, keine doppelt
      return k.filter(function(e, i){ return e[0] !== soll && k.slice(0, i).every(function(f){ return f[0] !== e[0]; }); });
    }
    function ziffern(){
      var D = String(zufallG(1, 9)); if (Math.random() < 0.85) D += String(zufallG(0, 9)); if (Math.random() < 0.3) D += String(zufallG(1, 9));
      return D.replace(/0+$/, '');
    }

    /* Feste Aufgaben, die eine Zufallsübung nicht treffen darf (HOWTO §15): Clips · Simulationen · Aufgaben der Kapitel ·
       Vortest · Gesamttest · Themenseiten-Beispiele im Festhalten. Je Typ ein eigener Schlüssel (T.schl). */
    var SPERRE = [
      // ws|Ziffern|n — wissenschaftliche Notation, beide Richtungen
      'ws|46|4', 'ws|23|-3', 'ws|725|5', 'ws|38|-3', 'ws|61|-7', 'ws|34|6', 'ws|5|-1', 'ws|83|4', 'ws|56|-4', 'ws|704|6', 'ws|29|3',
      'ws|405|-3', 'ws|72|-4', 'ws|49|-5', 'ws|603|5', 'ws|47|4', 'ws|42|-4', 'ws|58|4', 'ws|42|-3', 'ws|314|5', 'ws|65|-4',
      'ws|91|-6', 'ws|15|3', 'ws|6|-3', 'ws|26|5', 'ws|87|-2', 'ws|32|-4', 'ws|89|-5', 'ws|11|-3', 'ws|7|-3', 'ws|2|-2', 'ws|99|-4', 'ws|31|5', 'ws|98|4', 'ws|64|4', 'ws|27|-4', 'ws|37|3', 'ws|45|-4', 'ws|12|-3', 'ws|35|-4',
      // pe|op|n|m — Potenzgesetze P1–P3
      'pe|mal|3|4', 'pe|mal|2|6', 'pe|durch|5|2', 'pe|hoch|2|3', 'pe|mal|3|2', 'pe|durch|6|4', 'pe|hoch|2|4', 'pe|mal|3|-5', 'pe|mal|4|-1',
      'pe|durch|7|3', 'pe|hoch|3|2', 'pe|mal|-1|3', 'pe|mal|2|5', 'pe|durch|2|5', 'pe|hoch|4|3', 'pe|mal|6|-2', 'pe|durch|3|3', 'pe|hoch|5|2', 'pe|mal|4|2', 'pe|durch|2|2', 'pe|durch|6|3',
      // wr|op|a1|n1|b1|n2 — Rechnen in wissenschaftlicher Notation
      'wr|mal|2.4|3|8|9', 'wr|mal|3|4|5|-9', 'wr|durch|8.4|7|2|-3', 'wr|mal|6|5|4|-12', 'wr|durch|1.5|11|3|8', 'wr|mal|4|6|5|-2', 'wr|durch|9|8|3|-2',
      'wr|durch|2|12|5|6', 'wr|durch|1.2|5|4|-2',
      // ww|Art|Wert — Wurzelwerte
      'ww|g|4', 'ww|g|11', 'ww|g|7', 'ww|g|14', 'ww|g|9', 'ww|g|13', 'ww|g|15', 'ww|g|12', 'ww|g|6', 'ww|g|3', 'ww|d|6', 'ww|d|9', 'ww|d|15', 'ww|d|5', 'ww|b|5|8', 'ww|b|3|4', 'ww|n|7', 'ww|n|3', 'ww|n|6', 'ww|n|4', 'ww|n|5',
      // es|n — einschachteln
      'es|30', 'es|20', 'es|2', 'es|70', 'es|150', 'es|11', 'es|40', 'es|50', 'es|90', 'es|10', 'es|60',
      // tw|N — teilweise die Wurzel ziehen
      'tw|72', 'tw|12', 'tw|45', 'tw|48', 'tw|200', 'tw|98', 'tw|28', 'tw|63', 'tw|180', 'tw|108', 'tw|18', 'tw|50', 'tw|75', 'tw|20', 'tw|32', 'tw|147', 'tw|162', 'tw|90',
      // wp|op|a|b — Wurzeln multiplizieren und dividieren
      'wp|mal|2|8', 'wp|mal|8|2', 'wp|durch|50|2', 'wp|mal|3|12', 'wp|mal|12|3', 'wp|durch|75|3', 'wp|mal|5|20', 'wp|mal|20|5', 'wp|mal|8|18', 'wp|mal|18|8',
      'wp|mal|2|18', 'wp|mal|18|2', 'wp|durch|48|3', 'wp|mal|3|27', 'wp|mal|27|3', 'wp|durch|72|2', 'wp|durch|80|5',
      // nr|k|a — Nenner rational machen
      'nr|1|2', 'nr|6|3', 'nr|10|5', 'nr|3|6', 'nr|12|3', 'nr|4|2', 'nr|9|3',
      // hi|Vorlage|Zahlen — Hierarchie
      'hi|1|2|3|4', 'hi|1|5|2|3', 'hi|1|4|2|5', 'hi|2|9|5|3', 'hi|2|4|1|2', 'hi|5|20|2|1|2', 'hi|5|30|2|1|3', 'hi|5|40|3|2|1',
      // mq|Form|a|b — Minus und Potenz
      // Nachtrag aus dem maschinellen Abgleich (24.12.2026): auch Faktoren, Zwischenzeilen und Fehlerwerte der festen Aufgaben
      'ws|12|5', 'ws|15|-4', 'ws|15|11', 'ws|192|13', 'ws|24|-3', 'ws|24|-6', 'ws|24|-8', 'ws|24|3', 'ws|2|12', 'ws|3|4', 'ws|3|6', 'ws|3|8', 'ws|45|19', 'ws|49|-4', 'ws|49|5', 'ws|4|-12', 'ws|4|-2', 'ws|4|-4', 'ws|4|-7', 'ws|4|17', 'ws|4|5', 'ws|4|6', 'ws|5|-5', 'ws|5|-9', 'ws|5|2', 'ws|5|4', 'ws|5|6', 'ws|6|-10', 'ws|6|5', 'ws|72|-3', 'ws|8|9', 'ws|92|12', 'ws|9|-6', 'pe|mal|2|3', 'pe|mal|3|3', 'pe|mal|6|-4', 'pe|durch|6|7', 'pe|hoch|3|4', 'tw|40', 'tw|80', 'tw|150', 'ww|d|7',
      'mq|1|3|0', 'mq|2|3|0', 'mq|1|5|0', 'mq|2|5|0', 'mq|1|4|0', 'mq|4|2|0', 'mq|1|6|0', 'mq|2|6|0', 'mq|2|4|0', 'mq|1|7|0', 'mq|2|7|0'
    ];
    function gesperrt(T, A){ return T.schl && SPERRE.indexOf(T.schl(A)) >= 0; }
    var GANZ = 'Der Exponent ist eine ganze Zahl.';

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      /* Zahl → a · 10^n. Fehlermuster: Vorzeichen des Exponenten, Wert richtig, aber nicht normiert, Nullen statt
         Stellen gezählt (Exponent um eins daneben). */
      'wiss-schreiben': { felder: ['a', 'n'], muster: '{a} · 10<sup>{n}</sup>',
        schl: function(A){ return 'ws|' + A.D + '|' + A.n; },
        neu: function(){
          var D = ziffern(), n; do { n = zufallG(-7, 8); } while (n === 0);
          return { D: D, n: n, a: +mant(D), text: 'Schreib \\(' + gruppen(dez(D, n - D.length + 1), '\\,') + '\\) in wissenschaftlicher Notation \\(a \\cdot 10^n\\).' }; },
        eingabe: function(A){ return { a: mant(A.D), n: String(A.n) }; },
        fehler: function(A){
          var a10 = A.D.length > 1 ? A.D.slice(0, 2) + (A.D.length > 2 ? '.' + A.D.slice(2) : '') : A.D + '0';
          return [[{ a: mant(A.D), n: String(-A.n) }, 'Vorzeichen'], [{ a: a10, n: String(A.n - 1) }, 'normiert'], [{ a: mant(A.D), n: String(A.n + 1) }, 'Stellen']]; },
        pruefen: function(A, e){
          if (!ganz(e.n)) return GANZ;
          if (rel(e.a, A.a) && e.n === A.n) return null;
          if (rel(e.a * Math.pow(10, e.n - A.n), A.a)) return 'Der Wert stimmt, aber die Zahl ist nicht normiert: Vor dem Punkt der Mantisse steht genau eine Ziffer, und zwar nicht die Null (\\(1 \\leq a \\lt 10\\)).';
          if (rel(e.a, A.a) && e.n === -A.n) return 'Vorzeichen des Exponenten: ' + (A.n > 0 ? 'Die Zahl ist grösser als \\(10\\), also ist der Exponent positiv.' : 'Die Zahl ist kleiner als \\(1\\), also ist der Exponent negativ.');
          if (rel(e.a, A.a) && Math.abs(e.n - A.n) === 1) return 'Der Exponent ist um eins daneben. Zähl die Stellen, um die der Punkt wandert: vom Punkt der Zahl bis hinter die erste Ziffer, die nicht null ist.';
          if (!rel(e.a, A.a)) return 'Die Mantisse hat dieselben Ziffern wie die Zahl, mit dem Punkt hinter der ersten Ziffer, die nicht null ist.';
          return 'Die Mantisse stimmt. Zähl nach, um wie viele Stellen der Punkt gewandert ist, und in welche Richtung.'; },
        loesung: function(A){ return gruppen(dez(A.D, A.n - A.D.length + 1), '\\,') + ' = ' + mant(A.D) + ' \\cdot 10^{' + A.n + '}'; } },

      /* a · 10^n → Dezimalzahl. Fehlermuster: Punkt in die falsche Richtung, eine Stelle zu viel, negative Zahl. */
      'wiss-lesen': { felder: ['x'], muster: '= {x}',
        schl: function(A){ return 'ws|' + A.D + '|' + A.n; },
        neu: function(){
          var D = ziffern(), n; do { n = zufallG(-5, 6); } while (n === 0);
          var xs = dez(D, n - D.length + 1);
          return { D: D, n: n, xs: xs, x: +xs, text: 'Schreib \\(' + mant(D) + ' \\cdot 10^{' + n + '}\\) als Dezimalzahl.' }; },
        eingabe: function(A){ return { x: A.xs }; },
        fehler: function(A){
          return [[{ x: dez(A.D, -A.n - A.D.length + 1) }, 'Richtung'], [{ x: dez(A.D, A.n - A.D.length + 2) }, 'Stellen'], [{ x: '-' + A.xs }, 'negativ']]; },
        pruefen: function(A, e){
          if (rel(e.x, A.x)) return null;
          if (e.x < 0) return (A.n < 0 ? 'Ein negativer Exponent macht die Zahl klein, nicht negativ' : 'Die Zahl ist nicht negativ') + ': \\(10^{' + A.n + '}\\) ist positiv.';
          if (rel(e.x, +dez(A.D, -A.n - A.D.length + 1))) return 'Richtung: Bei \\(10^{' + A.n + '}\\) wandert der Punkt nach ' + (A.n > 0 ? 'rechts, die Zahl wird grösser.' : 'links, die Zahl wird kleiner.');
          var q = e.x / A.x;
          if (rel(q, 10) || rel(q, 0.1) || rel(q, 100) || rel(q, 0.01)) return 'Zähl die Stellen: Der Punkt wandert genau ' + Math.abs(A.n) + (Math.abs(A.n) === 1 ? ' Stelle' : ' Stellen') + ' nach ' + (A.n > 0 ? 'rechts' : 'links') + '.';
          return 'Verschieb den Punkt der Mantisse um ' + Math.abs(A.n) + (Math.abs(A.n) === 1 ? ' Stelle' : ' Stellen') + ' nach ' + (A.n > 0 ? 'rechts' : 'links') + ' und füll mit Nullen auf.'; },
        loesung: function(A){ return mant(A.D) + ' \\cdot 10^{' + A.n + '} = ' + gruppen(A.xs, '\\,'); } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      /* P1, P2, P3 mit ganzen Exponenten. Gewürfelt werden nur Fälle, in denen die verwechselte Regel ein anderes
         Ergebnis gibt (2 + 2 = 2 · 2 fällt weg). */
      'potenz-exponent': { felder: ['e'], muster: 'e = {e}',
        schl: function(A){ return 'pe|' + A.op + '|' + A.n + '|' + A.m; },
        neu: function(){
          var op = zufall(['mal', 'mal', 'durch', 'durch', 'hoch']), B = zufall(['2', '3', '5', '10', 'a', 'x']), n, m, e, f;
          for (;;){
            if (op === 'hoch'){ n = zufall([-4, -3, -2, 2, 3, 4, 5, 6]); m = zufall([-2, 2, 3, 4, 5]); e = n * m; f = [n + m]; }
            else { n = zufall([-5, -4, -3, -2, -1, 2, 3, 4, 5, 6, 7, 8]); m = zufall([-5, -4, -3, -2, -1, 2, 3, 4, 5, 6, 7, 8]);
              e = op === 'mal' ? n + m : n - m; f = op === 'mal' ? [n * m] : [n + m, m - n]; }
            if (f[0] !== e && (op !== 'durch' || n !== m || Math.random() < 0.3)) break;
          }
          var term = op === 'mal' ? B + '^{' + n + '} \\cdot ' + B + '^{' + m + '}' : op === 'durch' ? '\\dfrac{' + B + '^{' + n + '}}{' + B + '^{' + m + '}}' : '\\left(' + B + '^{' + n + '}\\right)^{' + m + '}';
          return { op: op, B: B, n: n, m: m, e: e, term: term, text: 'Schreib \\(' + term + '\\) als eine Potenz \\(' + B + '^{e}\\)' + (/[a-z]/.test(B) && (op === 'durch' || n < 0 || m < 0) ? ' (\\(' + B + ' \\neq 0\\))' : '') + '. Gib den Exponenten \\(e\\) an.' }; },
        kandidaten: function(A){
          var k = A.op === 'mal' ? [[A.n * A.m, 'addiert']] : A.op === 'durch' ? [[A.n + A.m, 'subtrahiert'], [A.m - A.n, 'Reihenfolge']] : [[A.n + A.m, 'multipliziert']];
          return eindeutig(k, A.e); },
        fehler: function(A){ return this.kandidaten(A).map(function(k){ return [{ e: String(k[0]) }, k[1]]; }); },
        pruefen: function(A, e){
          if (e.e === A.e) return null;
          var k = this.kandidaten(A);
          for (var i = 0; i < k.length; i++) if (e.e === k[i][0]){
            if (k[i][1] === 'addiert') return 'Beim Multiplizieren gleicher Basen werden die Exponenten addiert, nicht multipliziert: Die Faktoren kommen zusammen.';
            if (k[i][1] === 'subtrahiert') return 'Beim Dividieren gleicher Basen werden die Exponenten subtrahiert: Faktoren werden weggekürzt.';
            if (k[i][1] === 'Reihenfolge') return 'Reihenfolge: Exponent oben minus Exponent unten, also \\(' + A.n + ' - ' + kl(A.m) + '\\).';
            return 'Bei der Potenz einer Potenz werden die Exponenten multipliziert, nicht addiert: \\(' + kl(A.n) + ' \\cdot ' + kl(A.m) + '\\)' + (A.n > 0 && A.m > 0 ? ' — \\(' + A.m + '\\) Mal stehen je \\(' + A.n + '\\) Faktoren da.' : '.');
          }
          return A.op === 'mal' ? 'Gleiche Basis, mal: Exponenten addieren. Achte auf die Vorzeichen.' : A.op === 'durch' ? 'Gleiche Basis, geteilt: Exponenten subtrahieren. Achte auf die Vorzeichen.' : 'Potenz einer Potenz: Exponenten multiplizieren. Achte auf die Vorzeichen.'; },
        loesung: function(A){ return A.term + ' = ' + A.B + '^{' + A.n + (A.op === 'mal' ? ' + ' : A.op === 'durch' ? ' - ' : ' \\cdot ') + kl(A.m) + '} = ' + A.B + '^{' + A.e + '}'; } },

      /* Produkt und Quotient in wissenschaftlicher Notation, Ergebnis normiert. Mantissen aus festen Paaren mit
         glattem Ergebnis; die Hälfte der Fälle muss normiert werden. */
      'wiss-rechnen': { felder: ['a', 'n'], muster: '{a} · 10<sup>{n}</sup>',
        schl: function(A){ return 'wr|' + A.op + '|' + A.a1 + '|' + A.n1 + '|' + A.b1 + '|' + A.n2; },
        neu: function(){
          var op = zufall(['mal', 'durch']), p, n1, n2, roh, rohN, sh = 0;
          for (;;){
            p = op === 'mal' ? zufall([[2.4, 8], [2.5, 6], [4, 5], [3, 7], [1.5, 8], [6, 7], [2, 3.5], [1.2, 3], [2, 4.5], [5, 5], [2.5, 2], [3, 3], [4, 2.5], [8, 9], [1.5, 4], [7, 5], [1.5, 6], [2.2, 4]])
              : zufall([[8, 2], [9, 3], [6, 4], [3, 4], [1.2, 4], [2.4, 8], [4.5, 9], [7.2, 9], [6, 5], [3, 6], [1, 4], [2, 5], [9, 2], [1, 8], [7.5, 3], [4.8, 6]]);
            n1 = zufall([-9, -8, -7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9]); n2 = zufall([-9, -8, -7, -6, -5, -4, -3, -2, 2, 3, 4, 5, 6, 7, 8, 9]);
            if (op === 'mal' ? n1 * n2 !== n1 + n2 : true) break;
          }
          roh = Math.round((op === 'mal' ? p[0] * p[1] : p[0] / p[1]) * 10000) / 10000; rohN = op === 'mal' ? n1 + n2 : n1 - n2;
          if (roh >= 10) sh = 1; else if (roh < 1) sh = -1;
          var a = Math.round(roh / Math.pow(10, sh) * 10000) / 10000;
          var t1 = '(' + p[0] + ' \\cdot 10^{' + n1 + '})', t2 = '(' + p[1] + ' \\cdot 10^{' + n2 + '})';
          return { op: op, a1: p[0], b1: p[1], n1: n1, n2: n2, roh: roh, rohN: rohN, sh: sh, a: a, n: rohN + sh, term: t1 + (op === 'mal' ? ' \\cdot ' : ' : ') + t2,
            text: 'Berechne \\(' + t1 + (op === 'mal' ? ' \\cdot ' : ' : ') + t2 + '\\) und gib das Ergebnis normiert an.' }; },
        kandidaten: function(A){
          var k = [];
          if (A.sh) k.push([zT(A.roh) + '|' + A.rohN, 'normiert']);
          k.push([zT(A.a) + '|' + ((A.op === 'mal' ? A.n1 * A.n2 : A.n1 + A.n2) + A.sh), A.op === 'mal' ? 'addiert' : 'subtrahiert']);
          if (A.sh) k.push([zT(A.a) + '|' + (A.rohN - A.sh), 'Richtung']);
          return eindeutig(k, zT(A.a) + '|' + A.n); },
        fehler: function(A){ return this.kandidaten(A).map(function(k){ var t = k[0].split('|'); return [{ a: t[0], n: t[1] }, k[1]]; }); },
        pruefen: function(A, e){
          if (!ganz(e.n)) return GANZ;
          if (rel(e.a, A.a) && e.n === A.n) return null;
          if (rel(e.a * Math.pow(10, e.n - A.n), A.a)) return 'Der Wert stimmt, aber das Ergebnis ist nicht normiert: Die Mantisse liegt zwischen \\(1\\) und \\(10\\).';
          var k = this.kandidaten(A), ich = zT(Math.round(e.a * 10000) / 10000) + '|' + e.n;
          for (var i = 0; i < k.length; i++) if (ich === k[i][0]){
            if (k[i][1] === 'addiert') return 'Beim Multiplizieren werden die Exponenten addiert, nicht multipliziert: \\(' + A.n1 + ' + ' + kl(A.n2) + '\\).';
            if (k[i][1] === 'subtrahiert') return 'Beim Dividieren werden die Exponenten subtrahiert: \\(' + A.n1 + ' - ' + kl(A.n2) + '\\).';
            return 'Richtung beim Normieren: ' + (A.sh > 0 ? 'Die Mantisse wird zehnmal kleiner, also wird der Exponent um \\(1\\) grösser.' : 'Die Mantisse wird zehnmal grösser, also wird der Exponent um \\(1\\) kleiner.');
          }
          return 'Rechne getrennt: zuerst die Mantissen (\\(' + A.a1 + (A.op === 'mal' ? ' \\cdot ' : ' : ') + A.b1 + '\\)), dann die Zehnerpotenzen. Am Schluss normieren.'; },
        loesung: function(A){ return A.term + ' = ' + zT(A.roh) + ' \\cdot 10^{' + A.rohN + '}' + (A.sh ? ' = ' + zT(A.a) + ' \\cdot 10^{' + A.n + '}' : ''); } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      /* Wurzeln aus Quadratzahlen, Dezimalzahlen, Brüchen und aus (−k)². Die 4 fällt weg (4 : 2 = √4). */
      'wurzel-wert': { felder: ['x'], muster: '= {x}',
        schl: function(A){ return 'ww|' + A.art + '|' + A.k + (A.art === 'b' ? '|' + A.q : ''); },
        neu: function(){
          var art = zufall(['g', 'g', 'd', 'b', 'n']), k, q, rad, x, xs;
          if (art === 'g'){ k = zufallG(3, 20); rad = String(k * k); x = k; xs = String(k); }
          else if (art === 'd'){ k = zufall([2, 3, 5, 6, 7, 8, 9, 11, 12, 13, 15, 25]); rad = dez(String(k * k), -2); x = k / 10; xs = dez(String(k), -1); }
          else if (art === 'b'){ do { k = zufallG(1, 12); q = zufallG(2, 12); } while (k === q || ggT(k, q) > 1); rad = '\\dfrac{' + (k * k) + '}{' + (q * q) + '}'; x = k / q; xs = k + '/' + q; }
          else { k = zufallG(2, 15); rad = '(-' + k + ')^2'; x = k; xs = String(k); }
          return { art: art, k: k, q: q, x: x, xs: xs, rad: rad, text: 'Berechne \\(\\sqrt{' + rad + '}\\)' + (art === 'b' ? ' (als Bruch, z. B. 3/4).' : '.') }; },
        eingabe: function(A){ return { x: A.xs }; },
        kandidaten: function(A){
          var k = [];
          if (A.art === 'g') k = [[zT(A.k * A.k / 2), 'halbieren'], ['-' + A.k, 'nie negativ']];
          else if (A.art === 'd') k = [[dez(String(A.k), -2), 'Probe'], [zT(A.k * A.k / 200), 'halbieren']];
          else if (A.art === 'b') k = [[A.k + '/' + (A.q * A.q), 'Zähler und Nenner'], [(A.k * A.k) + '/' + A.q, 'Zähler und Nenner']];
          else k = [['-' + A.k, 'Betrag']];
          return eindeutig(k, A.xs); },
        fehler: function(A){ return this.kandidaten(A).map(function(k){ return [{ x: k[0] }, k[1]]; }); },
        pruefen: function(A, e){
          if (rel(e.x, A.x)) return null;
          var k = this.kandidaten(A);
          for (var i = 0; i < k.length; i++) if (rel(e.x, zahl(k[i][0]).wert)){
            if (k[i][1] === 'halbieren') return 'Wurzelziehen ist nicht halbieren: Gesucht ist die Zahl, die mit sich selbst multipliziert den Radikanden gibt.';
            if (k[i][1] === 'nie negativ') return 'Die Quadratwurzel ist nie negativ: Sie ist die nichtnegative Zahl, deren Quadrat den Radikanden gibt.';
            if (k[i][1] === 'Probe') return 'Mach die Probe: \\(' + k[i][0] + '^2 = ' + dez(String(A.k * A.k), -4) + '\\). Beim Quadrieren verdoppelt sich die Zahl der Stellen nach dem Punkt.';
            if (k[i][1] === 'Betrag') return 'Betrag: \\(\\sqrt{(-' + A.k + ')^2} = \\sqrt{' + (A.k * A.k) + '}\\), und die Wurzel ist nie negativ.';
            return 'Such den Bruch, dessen Quadrat den Radikanden gibt: Zähler und Nenner sind beide Quadratzahlen.';
          }
          return 'Mach die Probe: Dein Ergebnis im Quadrat muss den Radikanden geben.'; },
        loesung: function(A){ return A.art === 'b' ? '\\sqrt{' + A.rad + '} = \\dfrac{' + A.k + '}{' + A.q + '}' : A.art === 'n' ? '\\sqrt{' + A.rad + '} = \\sqrt{' + (A.k * A.k) + '} = ' + A.k : '\\sqrt{' + A.rad + '} = ' + A.xs + ',\\ \\text{denn } ' + A.xs + '^2 = ' + A.rad; } },

      /* √n zwischen zwei aufeinanderfolgenden ganzen Zahlen. */
      'einschachteln': { felder: ['u', 'o'], muster: 'untere Zahl {u}, obere Zahl {o}',
        schl: function(A){ return 'es|' + A.n; },
        neu: function(){
          var n, u; do { n = zufallG(3, 200); u = Math.floor(Math.sqrt(n)); } while (u * u === n);
          return { n: n, u: u, o: u + 1, text: 'Zwischen welchen aufeinanderfolgenden ganzen Zahlen liegt \\(\\sqrt{' + n + '}\\)?' }; },
        fehler: function(A){
          return [[{ u: String(A.u * A.u), o: String(A.o * A.o) }, 'Quadratzahlen'], [{ u: String(A.u + 1), o: String(A.u + 2) }, 'schon grösser'], [{ u: String(A.u - 1), o: String(A.u) }, 'noch kleiner'], [{ u: String(A.u), o: String(A.u + 2) }, 'aufeinanderfolgend']]; },
        pruefen: function(A, e){
          if (e.u === A.u && e.o === A.o) return null;
          if (e.u === A.u * A.u && e.o === A.o * A.o) return 'Das sind die benachbarten Quadratzahlen. Gefragt sind ihre Wurzeln: \\(' + (A.u * A.u) + ' = ' + A.u + '^2\\) und \\(' + (A.o * A.o) + ' = ' + A.o + '^2\\).';
          if (!ganz(e.u) || !ganz(e.o)) return 'Gefragt sind zwei ganze Zahlen.';
          if (e.u > e.o) return 'Die kleinere Zahl steht links, die grössere rechts.';
          if (e.u * e.u > A.n) return 'Zu weit oben: \\(' + kl(e.u) + '^2 = ' + (e.u * e.u) + '\\) ist schon grösser als \\(' + A.n + '\\).';
          if (e.o * e.o < A.n) return 'Zu weit unten: \\(' + kl(e.o) + '^2 = ' + (e.o * e.o) + '\\) ist noch kleiner als \\(' + A.n + '\\).';
          return 'Die Zahlen sollen aufeinanderfolgend sein: Die obere ist um \\(1\\) grösser als die untere.'; },
        loesung: function(A){ return A.u + '^2 = ' + (A.u * A.u) + ' \\lt ' + A.n + ' \\lt ' + (A.o * A.o) + ' = ' + A.o + '^2\\ \\Rightarrow\\ ' + A.u + ' \\lt \\sqrt{' + A.n + '} \\lt ' + A.o; } },

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      /* √N = k · √m mit möglichst kleinem m. */
      'teilwurzel': { felder: ['k', 'm'], muster: '{k} · √ {m}',
        schl: function(A){ return 'tw|' + A.N; },
        neu: function(){
          var k, m; do { k = zufallG(2, 10); m = zufall([2, 3, 5, 6, 7, 10]); } while (k === m || k * k * m > 700);
          return { k: k, m: m, N: k * k * m, text: 'Zieh teilweise die Wurzel: \\(\\sqrt{' + (k * k * m) + '} = k \\cdot \\sqrt{m}\\) mit möglichst kleinem \\(m\\).' }; },
        fehler: function(A){ return [[{ k: '1', m: String(A.N) }, 'Quadratzahl'], [{ k: String(A.m), m: String(A.k) }, 'vertauscht'], [{ k: String(A.k * A.k), m: String(A.m) }, 'Wurzel aus']]; },
        pruefen: function(A, e){
          if (e.k === A.k && e.m === A.m) return null;
          if (!ganz(e.k) || !ganz(e.m) || e.k < 1 || e.m < 1) return 'Gefragt sind zwei natürliche Zahlen.';
          if (e.k * e.k * e.m === A.N) return 'Der Wert stimmt, aber in \\(' + e.m + '\\) steckt noch eine Quadratzahl als Faktor. Zieh auch daraus die Wurzel.';
          if (e.k === A.m && e.m === A.k) return 'Die beiden Zahlen sind vertauscht: Vor der Wurzel steht die Wurzel aus dem Quadratfaktor.';
          if (e.k === A.k * A.k && e.m === A.m) return 'Die Zerlegung \\(' + A.N + ' = ' + (A.k * A.k) + ' \\cdot ' + A.m + '\\) stimmt. Vor die Wurzel kommt aber die Wurzel aus \\(' + (A.k * A.k) + '\\).';
          return 'Probe: \\(k^2 \\cdot m\\) muss \\(' + A.N + '\\) geben. Deine Eingabe gibt \\(' + (e.k * e.k * e.m) + '\\). Such die grösste Quadratzahl, die \\(' + A.N + '\\) teilt.'; },
        loesung: function(A){ return '\\sqrt{' + A.N + '} = \\sqrt{' + (A.k * A.k) + ' \\cdot ' + A.m + '} = ' + A.k + '\\sqrt{' + A.m + '}'; } },

      /* √a · √b und √a : √b mit ganzem Ergebnis (Produkt- und Quotientenwurzel). */
      'wurzel-rechnen': { felder: ['x'], muster: '= {x}',
        schl: function(A){ return 'wp|' + A.op + '|' + A.a + '|' + A.b; },
        neu: function(){
          var op = zufall(['mal', 'durch']), m = zufall([2, 3, 5, 6, 7]), s, t, a, b, x;
          if (op === 'mal'){ do { s = zufallG(1, 4); t = zufallG(1, 4); } while (s === t); a = m * s * s; b = m * t * t; x = m * s * t; }
          else { do { t = zufallG(1, 3); s = t * zufallG(2, 5); a = m * s * s; } while (a > 600); b = m * t * t; x = s / t; }
          return { op: op, a: a, b: b, x: x, term: op === 'mal' ? '\\sqrt{' + a + '} \\cdot \\sqrt{' + b + '}' : '\\dfrac{\\sqrt{' + a + '}}{\\sqrt{' + b + '}}',
            text: 'Berechne \\(' + (op === 'mal' ? '\\sqrt{' + a + '} \\cdot \\sqrt{' + b + '}' : '\\dfrac{\\sqrt{' + a + '}}{\\sqrt{' + b + '}}') + '\\).' }; },
        fehler: function(A){ return [[{ x: String(A.op === 'mal' ? A.a * A.b : A.a / A.b) }, 'noch die Wurzel']]; },
        pruefen: function(A, e){
          if (rel(e.x, A.x)) return null;
          var r = A.op === 'mal' ? A.a * A.b : A.a / A.b;
          if (rel(e.x, r)) return 'Du hast die Radikanden richtig ' + (A.op === 'mal' ? 'multipliziert' : 'dividiert') + '. Jetzt noch die Wurzel ziehen: \\(\\sqrt{' + r + '}\\).';
          return 'Schreib beides unter eine Wurzel: \\(\\sqrt{' + A.a + (A.op === 'mal' ? ' \\cdot ' : ' : ') + A.b + '}\\). Dann die Wurzel ziehen.'; },
        loesung: function(A){ var r = A.op === 'mal' ? A.a * A.b : A.a / A.b; return A.term + ' = \\sqrt{' + r + '} = ' + A.x; } },

      /* k / √a = c · √a: mit √a erweitern. */
      'nenner-rational': { felder: ['c'], muster: 'c = {c}',
        schl: function(A){ return 'nr|' + A.k + '|' + A.a; },
        neu: function(){
          var a = zufall([2, 3, 5, 6, 7, 10]), k = Math.random() < 0.6 ? a * zufallG(1, 5) : zufallG(1, 12), g = ggT(k, a);
          return { k: k, a: a, c: k / a, cs: k % a === 0 ? String(k / a) : (k / g) + '/' + (a / g),
            text: 'Mach den Nenner rational: \\(\\dfrac{' + k + '}{\\sqrt{' + a + '}} = c \\cdot \\sqrt{' + a + '}\\). Gib \\(c\\) an (ein Bruch als 1/2).' }; },
        eingabe: function(A){ return { c: A.cs }; },
        fehler: function(A){ return [[{ c: String(A.k) }, 'Erweitere'], [{ c: String(A.k * A.a) }, 'Erweitere']]; },
        pruefen: function(A, e){
          if (rel(e.c, A.c)) return null;
          return 'Erweitere mit \\(\\sqrt{' + A.a + '}\\): Im Zähler steht dann \\(' + A.k + '\\sqrt{' + A.a + '}\\), im Nenner \\(\\sqrt{' + A.a + '} \\cdot \\sqrt{' + A.a + '} = ' + A.a + '\\). Teile \\(' + A.k + '\\) durch \\(' + A.a + '\\).'; },
        loesung: function(A){ var g = ggT(A.k, A.a); return '\\dfrac{' + A.k + '}{\\sqrt{' + A.a + '}} = \\dfrac{' + A.k + '\\sqrt{' + A.a + '}}{' + A.a + '} = ' + (A.k % A.a === 0 ? (A.k / A.a === 1 ? '' : A.k / A.a) : '\\dfrac{' + (A.k / g) + '}{' + (A.a / g) + '}') + '\\sqrt{' + A.a + '}'; } },

      /* ── Kapitel 5 ─────────────────────────────────────────────── */
      /* Fünf Vorlagen; jede falsche Reihenfolge hat ihren eigenen Wert und ihre eigene Rückmeldung. */
      'hierarchie-wert': { felder: ['w'], muster: '= {w}',
        schl: function(A){ return 'hi|' + A.t + '|' + A.p.join('|'); },
        neu: function(){
          var t = zufallG(1, 5), p, w, term, weg, k;
          if (t === 1){ p = [zufallG(1, 9), zufallG(2, 5), zufallG(3, 5)]; w = p[0] + p[1] * p[2] * p[2];
            term = p[0] + ' + ' + p[1] + ' \\cdot ' + p[2] + '^2'; weg = p[0] + ' + ' + p[1] + ' \\cdot ' + (p[2] * p[2]) + ' = ' + p[0] + ' + ' + (p[1] * p[2] * p[2]);
            k = [[(p[0] + p[1]) * p[2] * p[2], 'Punkt vor Strich'], [p[0] + p[1] * p[1] * p[2] * p[2], 'Potenz vor Punkt']]; }
          else if (t === 2){ var a = zufallG(4, 9), b = zufallG(1, a - 3), c = zufallG(2, 5); p = [a, b, c]; w = (a - b) * (a - b) * c;
            term = '(' + a + ' - ' + b + ')^2 \\cdot ' + c; weg = (a - b) + '^2 \\cdot ' + c + ' = ' + ((a - b) * (a - b)) + ' \\cdot ' + c;
            k = [[(a * a - b * b) * c, 'Klammer zuerst'], [(a - b) * c * (a - b) * c, 'Potenz vor Punkt']]; }
          else if (t === 3){ var q = zufall([3, 4, 5, 6, 7, 8, 9, 10]), a3 = zufallG(2, 5), b3 = zufallG(3, 6); p = [a3, q * q, b3]; w = a3 * q - b3 * b3;
            term = a3 + ' \\cdot \\sqrt{' + (q * q) + '} - ' + b3 + '^2'; weg = a3 + ' \\cdot ' + q + ' - ' + (b3 * b3) + ' = ' + (a3 * q) + ' - ' + (b3 * b3);
            k = [[(a3 * q - b3) * (a3 * q - b3), 'Potenz vor Strich'], [a3 * q * q - b3 * b3, 'Wurzel']]; }
          else if (t === 4){ var pr = zufall([[36, 64], [64, 36], [25, 144], [144, 25], [81, 144], [144, 81], [64, 225], [225, 64]]), a4 = zufallG(2, 6), b4 = zufallG(2, 6), s = Math.round(Math.sqrt(pr[0] + pr[1]));
            p = [pr[0], pr[1], a4, b4]; w = s + a4 * b4;
            term = '\\sqrt{' + pr[0] + ' + ' + pr[1] + '} + ' + a4 + ' \\cdot ' + b4; weg = '\\sqrt{' + (pr[0] + pr[1]) + '} + ' + (a4 * b4) + ' = ' + s + ' + ' + (a4 * b4);
            k = [[Math.round(Math.sqrt(pr[0]) + Math.sqrt(pr[1])) + a4 * b4, 'unter der Wurzel'], [(s + a4) * b4, 'Punkt vor Strich']]; }
          else { var b5 = zufallG(2, 3), c5 = zufallG(1, 3), d5 = zufallG(c5 === 1 ? 2 : 1, 3), a5 = zufallG(20, 60); p = [a5, b5, c5, d5]; w = a5 - b5 * (c5 + d5) * (c5 + d5);
            term = a5 + ' - ' + b5 + ' \\cdot (' + c5 + ' + ' + d5 + ')^2'; weg = a5 + ' - ' + b5 + ' \\cdot ' + (c5 + d5) + '^2 = ' + a5 + ' - ' + b5 + ' \\cdot ' + ((c5 + d5) * (c5 + d5)) + ' = ' + a5 + ' - ' + (b5 * (c5 + d5) * (c5 + d5));
            k = [[(a5 - b5) * (c5 + d5) * (c5 + d5), 'Punkt vor Strich'], [a5 - b5 * (c5 + d5) * b5 * (c5 + d5), 'Potenz vor Punkt'], [a5 - b5 * (c5 * c5 + d5 * d5), 'Klammer zuerst']]; }
          return { t: t, p: p, w: w, term: term, weg: weg, k: eindeutig(k, w), text: 'Berechne \\(' + term + '\\).' }; },
        fehler: function(A){ return A.k.map(function(k){ return [{ w: String(k[0]) }, k[1]]; }); },
        pruefen: function(A, e){
          if (rel(e.w, A.w)) return null;
          for (var i = 0; i < A.k.length; i++) if (rel(e.w, A.k[i][0])){
            var s = A.k[i][1];
            if (s === 'Punkt vor Strich') return 'Punkt vor Strich: Zuerst multiplizieren, erst am Schluss addieren oder subtrahieren.';
            if (s === 'Potenz vor Punkt') return 'Potenz vor Punkt: Der Exponent gehört nur zu dem, was direkt vor ihm steht — zur Zahl oder zur Klammer —, nicht zum ganzen Produkt.';
            if (s === 'Potenz vor Strich') return 'Potenz vor Strich: Das Quadrat gehört nur zur letzten Zahl, nicht zur ganzen Differenz.';
            if (s === 'Klammer zuerst') return 'Klammer zuerst: Rechne die Klammer aus, bevor du quadrierst. Das Quadrat einer Summe oder Differenz ist nicht die Summe oder Differenz der Quadrate.';
            if (s === 'unter der Wurzel') return 'Zuerst die Summe unter der Wurzel — das Wurzelzeichen wirkt wie eine Klammer. Die Wurzel einer Summe ist nicht die Summe der Wurzeln.';
            return 'Wurzel vor Punkt: Zieh zuerst die Wurzel, dann multipliziere.';
          }
          return 'Reihenfolge: Klammern, dann Potenzen und Wurzeln, dann Punkt, dann Strich. Schreib jeden Schritt auf.'; },
        loesung: function(A){ return A.term + ' = ' + A.weg + ' = ' + A.w; } },

      /* Minus und Potenz: −a², (−a)², −(−a)², (−a)³, b − a². Die 2 fällt bei den Quadraten weg (2² = 2 · 2). */
      'minus-quadrat': { felder: ['w'], muster: '= {w}',
        schl: function(A){ return 'mq|' + A.f + '|' + A.a + '|' + A.b; },
        neu: function(){
          var f = zufallG(1, 5), a = f === 4 ? zufallG(2, 5) : zufallG(3, 12), b = 0, w, term, k;
          if (f === 1){ w = -a * a; term = '-' + a + '^2'; k = [[a * a, 'Vorzeichen'], [-2 * a, 'heisst']]; }
          else if (f === 2){ w = a * a; term = '(-' + a + ')^2'; k = [[-a * a, 'Vorzeichen'], [-2 * a, 'heisst']]; }
          else if (f === 3){ w = -a * a; term = '-(-' + a + ')^2'; k = [[a * a, 'Vorzeichen']]; }
          else if (f === 4){ w = -a * a * a; term = '(-' + a + ')^3'; k = [[a * a * a, 'Vorzeichen'], [-3 * a, 'heisst']]; }
          else { do { b = zufallG(1, 20); } while (b === 2 * a + 1); w = b - a * a; term = b + ' - ' + a + '^2'; k = [[b + a * a, 'Vorzeichen'], [(b - a) * (b - a), 'Potenz vor Strich']]; }
          return { f: f, a: a, b: b, w: w, term: term, k: eindeutig(k, w), text: 'Berechne \\(' + term + '\\).' }; },
        fehler: function(A){ return A.k.map(function(k){ return [{ w: String(k[0]) }, k[1]]; }); },
        pruefen: function(A, e){
          if (rel(e.w, A.w)) return null;
          for (var i = 0; i < A.k.length; i++) if (rel(e.w, A.k[i][0])){
            var s = A.k[i][1], a = A.a;
            if (s === 'heisst') return A.f === 4 ? '\\((-' + a + ')^3\\) heisst \\((-' + a + ') \\cdot (-' + a + ') \\cdot (-' + a + ')\\), nicht \\((-' + a + ') \\cdot 3\\).' : '\\(' + a + '^2\\) heisst \\(' + a + ' \\cdot ' + a + '\\), nicht \\(' + a + ' \\cdot 2\\).';
            if (s === 'Potenz vor Strich') return 'Potenz vor Strich: Das Quadrat gehört nur zur \\(' + a + '\\), nicht zur ganzen Differenz.';
            if (A.f === 1) return 'Vorzeichen: Die Potenz bindet stärker als das Minus davor, \\(-' + a + '^2 = -(' + a + '^2)\\).';
            if (A.f === 2) return 'Vorzeichen: Die Klammer gehört zur Basis, \\((-' + a + ') \\cdot (-' + a + ')\\) ist positiv.';
            if (A.f === 3) return 'Vorzeichen: Zuerst \\((-' + a + ')^2 = ' + (a * a) + '\\), dann das Minus davor.';
            if (A.f === 4) return 'Vorzeichen: Drei negative Faktoren geben ein negatives Produkt.';
            return 'Vorzeichen: Das Minus ist hier ein Rechenzeichen. Zuerst \\(' + a + '^2 = ' + (a * a) + '\\), dann von \\(' + A.b + '\\) abziehen.';
          }
          return 'Schreib die Potenz als Produkt aus und achte darauf, ob das Minus in einer Klammer steht.'; },
        loesung: function(A){ var a = A.a;
          return A.term + ' = ' + (A.f === 1 ? '-(' + a + ' \\cdot ' + a + ')' : A.f === 2 ? '(-' + a + ') \\cdot (-' + a + ')' : A.f === 3 ? '-' + (a * a) : A.f === 4 ? '(-' + a + ') \\cdot (-' + a + ') \\cdot (-' + a + ')' : A.b + ' - ' + (a * a)) + (A.f === 3 ? '' : ' = ' + A.w); } }
    };

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false;
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        for (var v = 0; v < 40 && gesperrt(T, A); v++) A = T.neu();
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '\\}'), '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">');
        });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        setzen(auf);
      }
      function pruefen(){
        if (geloest) return;
        var e = {}, leer = false, kaputt = false, komma = false;
        ein.querySelectorAll('input').forEach(function(i){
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
})();
</script>
