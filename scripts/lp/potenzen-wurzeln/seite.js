<script>
/* Leitprogramm Potenzen und Wurzeln (SP 1.2) — Simulationen mit Aufgabenleiste (Kapitel 1: Kacheln am Bruchstrich,
   Kapitel 2: Faktor-Kette, Kapitel 3: Exponenten-Leiter), Umformer (Kapitel 4: Wurzelterme, Kapitel 5: «Was zuerst?»),
   Übungen mit Rückmeldung. Grundgerüst (Zahlen lesen, Aufgabenleiste, Umformer, Übungsrahmen) wie im Leitprogramm
   Zehnerpotenzen und Quadratwurzeln (scripts/lp/zehnerpotenzen-quadratwurzeln/seite.js). Notation wie auf der
   Themenseite SP 1.2: fünf Potenzgesetze, a^(m/n) nur für a > 0, Dezimalpunkt.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = Basis, Faktor · orange = Exponent (auch Wurzelexponent) ·
   grün = Ergebnis, Ziel · rot = Fehler. */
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
    /* Nenner 0 ist keine Zahl: 1/0 gäbe Infinity, und rel(Infinity, b) wäre für jedes b wahr (Prüfung 25.12.2026). */
    if (m) { var q = parseFloat(m[1]) / parseFloat(m[2]); return { wert: isFinite(q) ? q : NaN, komma: komma }; }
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
     Übernommen aus dem Leitprogramm Zehnerpotenzen und Quadratwurzeln (dort aus Lineare Gleichungen), hier für
     Terme (Kapitel 4 und 5): In jedem Schritt wählt man, was als Nächstes geschieht, füllt am Schluss die Lücke
     (Exponent oder Wert) und landet auf einem Endknoten. Unterschied zur Themenseite (vorgerechnete Beispiele): Die
     Lernenden entscheiden jeden Schritt selbst; jeder falsche Weg hat eine eigene Rückmeldung (HOWTO §8d).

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
  function rel(a, b){ return isFinite(a) && isFinite(b) && Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b)); }
  /* Dreiergruppen wie auf der Themenseite: 10 000. trenner: schmales Leerzeichen bzw. '\\,' für LaTeX. */
  function gruppen(s, trenner){
    var t = s.split('.'), g = t[0].length > 4 ? t[0].replace(/\B(?=(\d{3})+$)/g, trenner) : t[0];
    return g + (t[1] ? '.' + t[1] : '');
  }
  function hoch(n){ return '<sup>' + (typeof n === 'number' ? z(n) : n) + '</sup>'; }
  function ggT(a, b){ a = Math.abs(a); b = Math.abs(b); while (b){ var t = a % b; a = b; b = t; } return a; }
  /* Brüche als [Zähler, Nenner], gekürzt, Nenner positiv. */
  function br(a, b){ if (b < 0){ a = -a; b = -b; } var g = ggT(a, b) || 1; return [a / g, b / g]; }
  function brPlus(p, q){ return br(p[0] * q[1] + q[0] * p[1], p[1] * q[1]); }
  function brMinus(p, q){ return br(p[0] * q[1] - q[0] * p[1], p[1] * q[1]); }
  function brMal(p, q){ return br(p[0] * q[0], p[1] * q[1]); }
  function brWert(p){ return p[0] / p[1]; }
  function brText(p){ return p[1] === 1 ? String(p[0]) : p[0] + '/' + p[1]; }                       // für Eingabefelder
  function brTex(p){ return p[1] === 1 ? String(p[0]) : (p[0] < 0 ? '-' : '') + '\\frac{' + Math.abs(p[0]) + '}{' + p[1] + '}'; }
  function brHtml(p){ return p[1] === 1 ? z(p[0]) : (p[0] < 0 ? '−' : '') + Math.abs(p[0]) + '/' + p[1]; }

  /* ---------- Kapitel 1: Kacheln am Bruchstrich — negative Exponenten wechseln die Seite ----------
     Unterschied zur Animation «Faktor-Kacheln» der Themenseite 1.4 und zur Simulation im Leitprogramm GF 1.4 (dort
     n und m von 1 bis 6, drei Modi): Hier sind beide Exponenten des Bruchs a^p / a^q auch negativ einstellbar. Eine
     Potenz mit negativem Exponenten legt ihre Kacheln auf die andere Seite des Bruchstrichs (gestrichelter Rand);
     gekürzt wird erst danach. Start a³ / a² löst keine Aufgabe. Regler p und q von −4 bis 4: höchstens 8 Kacheln je
     Reihe, alles im Bild. */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var svg = fig.querySelector('svg'), pR = fig.querySelector('input[data-p="p"]'), qR = fig.querySelector('input[data-p="q"]'),
        bewegt = {}, pruefen = function(){};
    pR.addEventListener('input', function(){ bewegt.p = true; zeichnen(); });
    qR.addEventListener('input', function(){ bewegt.q = true; zeichnen(); });
    function zust(){
      var p = +pR.value, q = +qR.value;
      pR.parentNode.querySelector('.sl-val').textContent = z(p);
      qR.parentNode.querySelector('.sl-val').textContent = z(q);
      return { p: p, q: q, e: p - q, bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; } };
    function kachel(x, y, cls, weg, gewandert){
      var g = 60;
      el(svg, 'rect', { x: x, y: y, width: g, height: g, rx: 5, 'class': 'ka ' + cls + (weg ? ' ka-weg' : '') + (gewandert ? ' ka-gew' : '') });
      el(svg, 'text', { x: x + g / 2, y: y + g / 2 + g * 0.16, 'text-anchor': 'middle', 'font-size': g * 0.5, 'class': 'ka-text' + (weg ? ' ka-weg' : '') }, 'a');
      if (weg) el(svg, 'line', { x1: x + 3, y1: y + g - 3, x2: x + g - 3, y2: y + 3, 'class': 'ka-strich' });
    }
    function zeichnen(){
      var s = zust(), i;
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      // oben: p Kacheln (p > 0) und −q Kacheln (q < 0); unten: q Kacheln (q > 0) und −p Kacheln (p < 0)
      var ob = [], un = [];
      for (i = 0; i < s.p; i++) ob.push(['ka-n', false]);
      for (i = 0; i < -s.q; i++) ob.push(['ka-m', true]);
      for (i = 0; i < s.q; i++) un.push(['ka-m', false]);
      for (i = 0; i < -s.p; i++) un.push(['ka-n', true]);
      var kurz = Math.min(ob.length, un.length), w = Math.max(ob.length, un.length, 1) * 66, x0 = (600 - w) / 2 + 3;
      for (i = 0; i < ob.length; i++) kachel(x0 + i * 66, 8, ob[i][0], i < kurz, ob[i][1]);
      el(svg, 'line', { x1: x0 - 12, y1: 80, x2: x0 + w + 6, y2: 80, 'class': 'ka-bruch' });
      for (i = 0; i < un.length; i++) kachel(x0 + i * 66, 92, un[i][0], i < kurz, un[i][1]);
      if (!ob.length) el(svg, 'text', { x: 300, y: 52, 'text-anchor': 'middle', 'class': 'ka-zeichen' }, '1');
      if (!un.length) el(svg, 'text', { x: 300, y: 134, 'text-anchor': 'middle', 'class': 'ka-zeichen' }, '1');
      var t1 = s.p < 0 ? 'Zähler a' + hochT(s.p) + ': ' + anz(-s.p) + ' unten' : s.p === 0 ? 'Zähler a⁰ = 1: keine Kachel' : '';
      var t2 = s.q < 0 ? 'Nenner a' + hochT(s.q) + ': ' + anz(-s.q) + ' oben' : s.q === 0 ? 'Nenner a⁰ = 1: keine Kachel' : '';
      var n1 = [t1, t2].filter(Boolean).join(' · ') || 'beide Exponenten positiv: nichts wechselt die Seite';
      var n2 = (kurz ? kurz + (kurz === 1 ? ' Paar' : ' Paare') + ' gekürzt; ' : '') + 'übrig: ' + (s.e > 0 ? anz(s.e) + ' oben' : s.e < 0 ? anz(-s.e) + ' unten' : 'nichts, also 1');
      fig.querySelector('[data-rolle="formel"]').innerHTML = '<span class="nb"><i>a</i>' + sp('tx-blau', hoch(s.p)) + ' / <i>a</i>' + sp('tx-orange', hoch(s.q)) + '</span> = <span class="nb"><i>a</i><sup>' + sp('tx-blau', z(s.p)) + ' − ' + sp('tx-orange', s.q < 0 ? '(' + z(s.q) + ')' : z(s.q)) + '</sup></span> = <span class="nb">'
        + sp('tx-gruen', '<i>a</i>' + hoch(s.e)) + (s.e < 0 ? ' = ' + sp('tx-gruen', '1 / <i>a</i>' + hoch(-s.e)) : s.e === 0 ? ' = ' + sp('tx-gruen', '1') : '') + '</span>'
        + '<span class="sim-notiz">' + n1 + '<br>' + n2 + '</span>';
      pruefen();
    }
    function hochT(n){ return (n < 0 ? '⁻' : '') + '⁰¹²³⁴⁵⁶⁷⁸⁹'.charAt(Math.abs(n)); }
    function anz(k){ return k + (k === 1 ? ' Kachel' : ' Kacheln'); }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh \\(p\\) und \\(q\\) auch ins Negative. Was geschieht mit den Kacheln einer Potenz, wenn ihr Exponent negativ wird?', ok: function(s){ return s.bewegt.p && s.bewegt.q && (s.p < 0 || s.q < 0); } },
      { text: 'Leg \\(\\dfrac{a^{-2}}{a^{3}}\\). Auf welcher Seite des Bruchstrichs liegen jetzt alle Kacheln?', ok: function(s){ return s.p === -2 && s.q === 3; } },
      { text: 'Leg \\(\\dfrac{a^{2}}{a^{-3}}\\). Vergleich mit der vorigen Aufgabe: Was hat sich geändert?', ok: function(s){ return s.p === 2 && s.q === -3; } },
      { text: 'Stell \\(p = -3\\) ein und wähl \\(q\\) so, dass der Bruch den Wert \\(1\\) hat.', ok: function(s){ return s.p === -3 && s.e === 0; } },
      { text: 'Beide Exponenten negativ: Stell \\(p\\) und \\(q\\) so ein, dass \\(a^{1}\\) entsteht.', ok: function(s){ return s.p < 0 && s.q < 0 && s.e === 1; } },
      { text: 'Stell \\(p\\) negativ und \\(q\\) positiv so ein, dass \\(a^{-6}\\) entsteht. Gibt es mehr als eine Möglichkeit?', ok: function(s){ return s.p < 0 && s.q > 0 && s.e === -6; } },
      { text: 'Leg \\(\\dfrac{a^{4}}{a^{-4}}\\). Wie viele Faktoren stehen im Ergebnis, und wo?', ok: function(s){ return s.p === 4 && s.q === -4; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 2: Faktor-Kette — n gleiche Faktoren gesucht ----------
     Die Themenseite hat dazu keine Animation (ihre Exponenten-Treppe zeigt fertige Werte von 16^x). Hier sucht man
     die n-te Wurzel selbst: n gleiche Faktoren x sollen die Zahl A ergeben. Die Anzeige nennt x und x^n, nie die
     Wurzel. x in Zehnteln (0.1 bis 10), n von 2 bis 6. Start A = 64 wie im Clip, x = 1, n = 2: löst keine Aufgabe.
     Der Balken zeigt x^n im Verhältnis zu A (Ziel in der Mitte, rechts abgeschnitten beim Doppelten). */
  (function(){
    var fig = document.getElementById('sim2'); if (!fig) return;
    var svg = fig.querySelector('svg'), xR = fig.querySelector('input[data-p="x"]'), nR = fig.querySelector('input[data-p="n"]'),
        bewegt = {}, pruefen = function(){};
    var ZIEL = [64, 125, 64, 256, 243, 0.008, 20], zi = 0;
    xR.addEventListener('input', function(){ bewegt.x = true; zeichnen(); });
    nR.addEventListener('input', function(){ bewegt.n = true; zeichnen(); });
    /* Feinknöpfe: 100 Zehntelstufen auf einem schmalen Regler sind mit dem Finger kaum zu treffen (Prüfung 25.12.2026). */
    Array.prototype.forEach.call(fig.querySelectorAll('.sl-fein button'), function(b){
      b.addEventListener('click', function(){
        var X = Math.round(+xR.value * 10) + (+b.getAttribute('data-d'));
        xR.value = String(Math.max(1, Math.min(100, X)) / 10); bewegt.x = true; zeichnen();
      });
    });
    function zust(){
      var X = Math.round(+xR.value * 10), n = +nR.value, v = Math.pow(X, n) / Math.pow(10, n), A = ZIEL[zi];
      xR.parentNode.querySelector('.sl-val').textContent = (X / 10).toFixed(1);
      nR.parentNode.querySelector('.sl-val').textContent = String(n);
      return { zi: zi, X: X, n: n, v: v, A: A, treffer: rel(v, A), bewegt: bewegt };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; zi = 0; } };
    function wert(v){ var r = Math.round(v * 1e6) / 1e6; return gruppen(String(r), '\u202f'); }
    function zeichnen(){
      var s = zust(), i, g = 62, w = s.n * g + (s.n - 1) * 22, x0 = (600 - w) / 2, xs = (s.X / 10).toFixed(1).replace(/\.0$/, '');
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      for (i = 0; i < s.n; i++){
        el(svg, 'rect', { x: x0 + i * (g + 22), y: 8, width: g, height: 46, rx: 6, 'class': 'ka ka-n' });
        el(svg, 'text', { x: x0 + i * (g + 22) + g / 2, y: 39, 'text-anchor': 'middle', 'class': 'fk-zahl' }, xs);
        if (i) el(svg, 'text', { x: x0 + i * (g + 22) - 11, y: 40, 'text-anchor': 'middle', 'class': 'ka-zeichen' }, '·');
      }
      // Balken: 40 … 560, Ziel A bei 300
      var b = Math.min(s.v / s.A, 2) / 2 * 520;
      el(svg, 'rect', { x: 40, y: 78, width: 520, height: 24, rx: 5, 'class': 'fk-bahn' });
      el(svg, 'rect', { x: 40, y: 78, width: Math.max(b, 2), height: 24, rx: 5, 'class': 'fk-balken' + (s.treffer ? ' fk-treffer' : '') });
      el(svg, 'line', { x1: 300, y1: 70, x2: 300, y2: 110, 'class': 'fk-ziel' });
      el(svg, 'text', { x: 300, y: 132, 'text-anchor': 'middle', 'class': 'fk-zieltext' }, 'Ziel ' + wert(s.A));
      fig.querySelector('[data-rolle="formel"]').innerHTML = '<span class="nb">' + sp('tx-blau', xs) + sp('tx-orange', hoch(s.n)) + ' = ' + (s.treffer ? sp('tx-gruen', wert(s.A)) : wert(s.v)) + '</span>'
        + (s.treffer ? '' : ' <span class="nb">' + (s.v < s.A ? '&lt; ' : '&gt; ') + wert(s.A) + '</span>')
        + '<span class="sim-notiz">' + (s.treffer ? 'getroffen' : s.v < s.A ? 'noch zu klein' : 'zu gross') + '</span>';
      fig.classList.toggle('treffer', s.treffer);
      pruefen();
    }
    function ziel(i, n){ return { setup: function(){ zi = i; }, ok: function(s){ return s.zi === i && s.n === n && s.treffer; } }; }
    function auf(text, o){ o.text = text; return o; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh am Faktor \\(x\\) und an der Anzahl \\(n\\). Wie verändert sich das Produkt, wenn \\(n\\) wächst?', ok: function(s){ return s.zi === 0 && s.bewegt.x && s.bewegt.n; } },
      auf('Neues Ziel \\(125\\): Stell \\(n = 3\\) ein und such den Faktor \\(x\\), der dreimal genommen \\(125\\) gibt.', ziel(1, 3)),
      auf('Neues Ziel \\(64\\) mit \\(n = 6\\): Welcher Faktor gibt sechsmal genommen \\(64\\)?', ziel(2, 6)),
      auf('Neues Ziel \\(256\\) mit \\(n = 4\\): Such die vierte Wurzel aus \\(256\\).', ziel(3, 4)),
      auf('Neues Ziel \\(243\\) mit \\(n = 5\\): Such die fünfte Wurzel aus \\(243\\).', ziel(4, 5)),
      auf('Neues Ziel \\(0.008\\) mit \\(n = 3\\): Der gesuchte Faktor ist kleiner als \\(1\\).', ziel(5, 3)),
      { text: 'Neues Ziel \\(20\\) mit \\(n = 3\\): Kein Zehntel trifft genau. Stell das grösste \\(x\\) ein, dessen dritte Potenz noch unter \\(20\\) liegt.',
        setup: function(){ zi = 6; }, ok: function(s){ return s.zi === 6 && s.n === 3 && s.X === 27; } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Exponenten-Leiter — der Exponent m/n ----------
     Unterschied zur «Exponenten-Treppe» der Themenseite (Basis 16, Schieber über fertige Stufen): Hier stellt man
     Zähler m und Nenner n getrennt ein — der Nenner teilt die Leiter in n Sprossen je Einheit, der Zähler zählt die
     Sprossen —, und die Basis wechselt je Aufgabe. Fenster: Exponenten von −2 bis 2; liegt m/n ausserhalb, zeigt ein
     Pfeil am Rand dorthin (m von −8 bis 8, n von 1 bis 6). Start 8^(1/1) = 8 löst keine Aufgabe. Werte, die eine
     ganze Zahl oder ein Stammbruch sind, werden exakt angezeigt, alle anderen mit «≈». */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var svg = fig.querySelector('svg'), mR = fig.querySelector('input[data-p="m"]'), nR = fig.querySelector('input[data-p="n"]'),
        bewegt = {}, merk = {}, pruefen = function(){};
    var BASEN = [8, 8, 16, 16, 27, 32, 64, 100], bi = 0;
    mR.addEventListener('input', function(){ bewegt.m = true; zeichnen(); });
    nR.addEventListener('input', function(){ bewegt.n = true; zeichnen(); });
    /* B^(m/n): exakt, wenn die n'-te Wurzel (gekürzter Nenner n') ganzzahlig ist. */
    function potenz(B, m, n){
      var k = br(m, n), r = Math.round(Math.pow(B, 1 / k[1])), exakt = Math.pow(r, k[1]) === B;
      return { k: k, r: r, exakt: exakt, v: exakt ? Math.pow(r, k[0]) : Math.pow(B, k[0] / k[1]), N: exakt ? Math.pow(r, Math.abs(k[0])) : null };
    }
    function zust(){
      var m = +mR.value, n = +nR.value, B = BASEN[bi], P = potenz(B, m, n);
      mR.parentNode.querySelector('.sl-val').textContent = z(m);
      nR.parentNode.querySelector('.sl-val').textContent = String(n);
      if (bi === 6 && m === 3 && n === 6) merk.sechstel = true;
      return { bi: bi, B: B, m: m, n: n, k: P.k, P: P, v: P.v, bewegt: bewegt, merk: merk };
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ var k; for (k in bewegt) delete bewegt[k]; for (k in merk) delete merk[k]; bi = 0; } };
    /* Anzeige des Werts (Prüfung 25.12.2026): Was exakt ist, steht exakt da — ganze Zahlen bis neun Stellen
       ausgeschrieben, reine Zehnerpotenzen als 10^k, Kehrwerte als 1/N bzw. 10^(−k). Alles andere trägt «≈» und
       mindestens drei geltende Ziffern; nie eine gerundete Mantisse hinter «=». hochF setzt den Exponenten: im
       Formelkasten als <sup>, im SVG mit Hochziffern. */
    function hochU(e){ return String(e).replace(/-/g, '⁻').replace(/\d/g, function(c){ return '⁰¹²³⁴⁵⁶⁷⁸⁹'.charAt(+c); }); }
    function zehner(v, hochF){
      var e = Math.floor(Math.log(v) / Math.LN10 + 1e-9), mt = (v / Math.pow(10, e)).toPrecision(3);
      if (mt === '10.0'){ mt = '1.00'; e += 1; }
      return mt + ' · 10' + hochF(e);
    }
    function naehe(v, hochF){
      if (v >= 1e9 || v < 0.001) return zehner(v, hochF);
      return v >= 1000 ? gruppen(String(Math.round(v)), '\u202f') : v.toPrecision(4);   // 5.800: die Null ist eine geltende Ziffer
    }
    function wert(P, hochF){
      hochF = hochF || function(e){ return '<sup>' + String(e).replace('-', '−') + '</sup>'; };
      if (!P.exakt) return { exakt: false, t: '≈ ' + naehe(P.v, hochF) };
      var neg = P.k[0] < 0, N = P.N, lg = Math.round(Math.log(N) / Math.LN10);
      if (N < 1e9) return { exakt: true, t: (neg ? '1/' : '') + gruppen(String(N), '\u202f') };
      if (Math.pow(10, lg) === N) return { exakt: true, t: '10' + hochF(neg ? -lg : lg) };
      return { exakt: false, t: '≈ ' + zehner(neg ? 1 / N : N, hochF) };
    }
    function xe(e){ return 300 + e * 115; }
    function zeichnen(){
      var s = zust(), k, e = s.m / s.n, Y = 100;
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      el(svg, 'line', { x1: 52, y1: Y, x2: 548, y2: Y, 'class': 'el-achse' });
      for (k = -2 * s.n; k <= 2 * s.n; k++) if (k % s.n) el(svg, 'line', { x1: xe(k / s.n), y1: Y - 7, x2: xe(k / s.n), y2: Y + 7, 'class': 'el-sprosse' });
      for (k = -2; k <= 2; k++){
        el(svg, 'line', { x1: xe(k), y1: Y - 13, x2: xe(k), y2: Y + 13, 'class': 'el-achse' });
        el(svg, 'text', { x: xe(k), y: Y + 38, 'text-anchor': 'middle', 'class': 'el-exp' }, z(k));
        var t = el(svg, 'text', { x: xe(k), y: Y + 66, 'text-anchor': 'middle', 'class': 'st-kopf' });
        t.textContent = k >= 0 ? gruppen(String(Math.pow(s.B, k)), '\u202f') : '1/' + gruppen(String(Math.pow(s.B, -k)), '\u202f');
      }
      var innen = Math.abs(e) <= 2 + 1e-9;
      if (innen){
        el(svg, 'circle', { cx: xe(e), cy: Y, r: 9, 'class': 'el-punkt' });
        el(svg, 'line', { x1: xe(e), y1: Y - 12, x2: xe(e), y2: Y - 40, 'class': 'el-zeiger' });
        var tx = Math.max(90, Math.min(510, xe(e)));
        el(svg, 'text', { x: tx, y: Y - 74, 'text-anchor': 'middle', 'class': 'el-exp' }, 'Exponent ' + brHtml([s.m, s.n]));
        var tw = el(svg, 'text', { x: tx, y: Y - 48, 'text-anchor': 'middle', 'class': 'el-wert' }); tw.textContent = wert(s.P, hochU).t;
      } else {
        var r = e > 0 ? 1 : -1, xr = e > 0 ? 592 : 8;
        el(svg, 'polygon', { points: xr + ',' + (Y - 60) + ' ' + (xr - r * 16) + ',' + (Y - 69) + ' ' + (xr - r * 16) + ',' + (Y - 51), 'class': 'el-punkt' });
        el(svg, 'text', { x: xr - r * 24, y: Y - 55, 'text-anchor': e > 0 ? 'end' : 'start', 'class': 'el-exp' }, 'Exponent ' + brHtml([s.m, s.n]) + ' liegt ausserhalb');
      }
      var gek = s.k[0] !== s.m, ex = brHtml(s.k);
      var txt = '<span class="nb">' + sp('tx-blau', String(s.B)) + sp('tx-orange', hoch(brHtml([s.m, s.n]))) + '</span>'
        + (gek ? ' = <span class="nb">' + sp('tx-blau', String(s.B)) + sp('tx-orange', hoch(ex)) + '</span>' : '');
      if (s.P.exakt && s.k[1] > 1) {
        var wz = (s.k[1] === 2 ? '' : hoch(s.k[1]).replace('sup', 'sup class="el-wexp"')) + '√' + s.B;
        /* Zähler 1: kein «hoch 1» — (√64)¹ = 8¹ = 8 hatte zwei überflüssige Glieder. */
        txt += s.k[0] === 1 ? ' = <span class="nb">' + wz + '</span>'
          : ' = <span class="nb">(' + wz + ')' + hoch(z(s.k[0])) + '</span> = <span class="nb">' + s.P.r + hoch(z(s.k[0])) + '</span>';
      }
      var W = wert(s.P); txt += ' <span class="nb">' + (W.exakt ? '= ' : '') + sp('tx-gruen', W.t) + '</span>';
      fig.querySelector('[data-rolle="formel"]').innerHTML = txt + '<span class="sim-notiz">auf der Leiter: orange der Exponent, darunter der Wert der Potenz</span>';
      pruefen();
    }
    function basis(i){ return function(){ bi = i; }; }
    function expo(i, M, N){ return { setup: basis(i), ok: function(s){ return s.bi === i && s.m * N === s.n * M; } }; }
    function auf(text, o){ o.text = text; return o; }
    pruefen = Leiste(fig, [
      { text: 'Erkunde mit der Basis \\(8\\): Zieh am Zähler \\(m\\) und am Nenner \\(n\\). Was macht der Nenner mit der Leiter, was der Zähler?', ok: function(s){ return s.bi === 0 && s.bewegt.m && s.bewegt.n; } },
      { text: 'Basis \\(8\\): Stell den Exponenten \\(\\tfrac{4}{3}\\) ein. Lies ab, wie der Wert entsteht.', setup: basis(1), ok: function(s){ return s.bi === 1 && s.m === 4 && s.n === 3; } },
      auf('Neue Basis \\(16\\): Stell \\(m\\) und \\(n\\) so ein, dass der Wert \\(32\\) ist.', expo(2, 5, 4)),
      auf('Basis \\(16\\): Welcher Exponent gibt den Wert \\(\\tfrac{1}{2}\\)?', expo(3, -1, 4)),
      auf('Neue Basis \\(27\\): Stell den Exponenten so ein, dass der Wert \\(81\\) ist.', expo(4, 4, 3)),
      { text: 'Neue Basis \\(32\\): Stell den Exponenten \\(\\tfrac{3}{5}\\) ein. Welche Wurzel wird gezogen, und was geschieht danach?', setup: basis(5), ok: function(s){ return s.bi === 5 && s.m === 3 && s.n === 5; } },
      { text: 'Neue Basis \\(64\\): Stell zuerst den Exponenten \\(\\tfrac{3}{6}\\) ein. Stell danach denselben Wert mit einem kleineren Nenner ein.', setup: basis(6), ok: function(s){ return s.bi === 6 && s.merk.sechstel && s.n < 6 && s.m * 2 === s.n; } },
      auf('Neue Basis \\(100\\): Welcher Exponent gibt den Wert \\(\\tfrac{1}{1000}\\)?', expo(7, -3, 2))
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4 und 5: Umformer ----------
     In jedem Schritt wählt man, was als Nächstes geschieht (falsche Wege bekommen eine eigene Rückmeldung), am
     Schluss füllt man die Lücke: in Kapitel 4 den Exponenten (Bruch als 3/4), in Kapitel 5 den Wert. Die Startterme
     sind nicht die Beispiele der Themenseite und der Clips. */
  var WAS = 'Was rechnest du zuerst?', DANN = 'Und dann?', WERT = 'Gib den Wert an:', EXPO = 'Gib den Exponenten an (Bruch als 3/4):';
  function ende(w, text){ return { z: '= ' + w, L: 'ENDE', ende: (text || 'Wert') + ': \\(' + w + '\\)' }; }
  function wert(w, fehler, tipp){ return { muster: '= {w}', soll: { w: w }, fehler: fehler || [], tipp: tipp || 'Noch nicht. Rechne die letzte Zeile nach.', nach: 'z' }; }
  function expo(B, e, fehler, tipp){ return { muster: '= ' + B + ' hoch {e}', soll: { e: e }, fehler: fehler || [], tipp: tipp || 'Noch nicht. Mach die Brüche gleichnamig und rechne nach.', nach: 'z' }; }
  var PVS = 'Punkt vor Strich: Zuerst wird multipliziert oder dividiert, erst danach addiert oder subtrahiert.';
  var SPR = 'Schreib zuerst jede Wurzel als Potenz. Dann siehst du, welches Potenzgesetz passt.';
  /* Die richtige Wahl steht nicht immer zuvorderst: Die Knöpfe jedes Knotens werden fest gedreht (um die Länge der
     Zeile, also bei jedem Laden gleich). */
  function gedreht(aufgaben){
    aufgaben.forEach(function(A){ for (var id in A.k){ var K = A.k[id]; if (K.w && K.w.length > 1){ var d = K.z.length % K.w.length; K.w = K.w.slice(d).concat(K.w.slice(0, d)); } } });
    return aufgaben;
  }
  /* Kapitel 4: Wurzelterme mit Potenzgesetzen. Unterschied zur Themenseite (Beispiel √a · ³√a und Aufgabe A2,
     vorgerechnet): Die Lernenden wählen das Gesetz selbst. */
  umformerSim('sim4', gedreht([
    { text: 'Schreib \\(\\sqrt[3]{x} \\cdot \\sqrt[6]{x}\\) als eine Potenz von \\(x\\) \\((x \\gt 0)\\).', k: {
      a: { z: '\\sqrt[3]{x} \\cdot \\sqrt[6]{x}', frage: 'Was tust du zuerst?', w: [['beide Wurzeln als Potenzen schreiben', 'b', '\\text{als Potenzen}'],
        ['die Wurzelexponenten addieren: \\(\\sqrt[9]{x}\\)', '!Dafür gibt es kein Gesetz. ' + SPR],
        ['die Radikanden multiplizieren: \\(\\sqrt[3]{x^2}\\)', '!Radikanden darfst du nur bei gleichem Wurzelexponenten multiplizieren. Hier stehen \\(3\\) und \\(6\\).']] },
      b: { z: '= x^{\\frac{1}{3}} \\cdot x^{\\frac{1}{6}}', frage: 'Was geschieht mit den Exponenten?', w: [['addieren', 'c', '\\text{1. Potenzgesetz}'],
        ['multiplizieren', '!Multipliziert werden Exponenten bei der Potenz einer Potenz. Hier werden zwei Potenzen mit gleicher Basis multipliziert.'],
        ['nichts: die Basen multiplizieren', '!Die Basen fasst man bei gleichem Exponenten zusammen. Hier ist die Basis gleich, die Exponenten sind verschieden.']] },
      c: { z: '= x^{\\frac{1}{3} + \\frac{1}{6}}', frage: EXPO, feld: expo('x', 1 / 2, [[{ e: 2 / 9 }, 'Brüche addiert man nicht Zähler plus Zähler und Nenner plus Nenner. Mach sie gleichnamig: Sechstel.'], [{ e: 1 / 18 }, 'Das ist das Produkt der Exponenten. Gefragt ist ihre Summe.']]) },
      z: ende('x^{\\frac{1}{2}} = \\sqrt{x}', 'Ergebnis') } },
    { text: 'Schreib \\(\\dfrac{x}{\\sqrt[4]{x}}\\) als eine Potenz von \\(x\\) \\((x \\gt 0)\\).', k: {
      a: { z: '\\dfrac{x}{\\sqrt[4]{x}}', frage: 'Was tust du zuerst?', w: [['Zähler und Nenner als Potenzen schreiben', 'b', '\\text{als Potenzen}'],
        ['\\(x\\) gegen \\(x\\) kürzen', '!Im Nenner steht nicht der Faktor \\(x\\), sondern \\(\\sqrt[4]{x}\\). ' + SPR]] },
      b: { z: '= \\dfrac{x^{1}}{x^{\\frac{1}{4}}}', frage: 'Was geschieht mit den Exponenten?', w: [['subtrahieren: oben minus unten', 'c', '\\text{2. Potenzgesetz}'],
        ['addieren', '!Addiert wird beim Multiplizieren. Hier wird dividiert.'],
        ['dividieren: \\(1 : \\tfrac{1}{4}\\)', '!Beim Dividieren von Potenzen werden die Exponenten subtrahiert, nicht dividiert.']] },
      c: { z: '= x^{1 - \\frac{1}{4}}', frage: EXPO, feld: expo('x', 3 / 4, [[{ e: 5 / 4 }, 'Das ist die Summe. Beim Dividieren wird subtrahiert.'], [{ e: -3 / 4 }, 'Reihenfolge: Exponent oben minus Exponent unten.']]) },
      z: ende('x^{\\frac{3}{4}} = \\sqrt[4]{x^3}', 'Ergebnis') } },
    { text: 'Schreib \\(\\left(\\sqrt[4]{a}\\right)^6\\) als eine Potenz von \\(a\\) \\((a \\gt 0)\\).', k: {
      a: { z: '\\left(\\sqrt[4]{a}\\right)^6', frage: 'Was tust du zuerst?', w: [['die Wurzel als Potenz schreiben', 'b', '\\text{als Potenz}'],
        ['\\(6 - 4 = 2\\) rechnen: \\(a^2\\)', '!Wurzelexponent und Exponent werden nicht subtrahiert. ' + SPR]] },
      b: { z: '= \\left(a^{\\frac{1}{4}}\\right)^6', frage: 'Was geschieht mit den Exponenten?', w: [['multiplizieren', 'c', '\\text{3. Potenzgesetz}'],
        ['addieren', '!Addiert wird beim Multiplizieren zweier Potenzen mit gleicher Basis. Hier steht eine Potenz einer Potenz.']] },
      c: { z: '= a^{\\frac{1}{4} \\cdot 6}', frage: 'Gib den Exponenten an (Bruch als 3/4):', feld: expo('a', 3 / 2, [[{ e: 25 / 4 }, 'Das ist die Summe. Bei der Potenz einer Potenz wird multipliziert.'], [{ e: 2 / 3 }, 'Zähler und Nenner sind vertauscht: \\(\\tfrac{1}{4} \\cdot 6 = \\tfrac{6}{4}\\).']]) },
      z: ende('a^{\\frac{3}{2}}', 'Ergebnis') } },
    { text: 'Schreib \\(\\sqrt{a \\cdot \\sqrt{a}}\\) als eine Potenz von \\(a\\) \\((a \\gt 0)\\).', k: {
      a: { z: '\\sqrt{a \\cdot \\sqrt{a}}', frage: 'Wo beginnst du?', w: [['innen: \\(a \\cdot \\sqrt{a}\\) als eine Potenz schreiben', 'b', '\\text{von innen}'],
        ['aussen: die Wurzel auf beide Faktoren verteilen', '?Erlaubt, denn die Wurzel eines Produkts ist das Produkt der Wurzeln. Kürzer ist es von innen nach aussen — nur dieser Weg ist hier ausgeführt.'],
        ['die beiden Wurzelzeichen streichen', '!Zwei Wurzeln heben sich nicht auf. Aufheben würden sich Wurzel und Quadrat.']] },
      b: { z: '= \\sqrt{a^{1} \\cdot a^{\\frac{1}{2}}}', frage: 'Was geschieht mit den Exponenten unter der Wurzel?', w: [['addieren', 'c', '\\text{1. Potenzgesetz}'],
        ['multiplizieren', '!Unter der Wurzel steht ein Produkt zweier Potenzen mit gleicher Basis: Die Exponenten werden addiert.']] },
      c: { z: '= \\sqrt{a^{\\frac{3}{2}}}', frage: 'Was macht die äussere Wurzel mit dem Exponenten?', w: [['mal \\(\\tfrac{1}{2}\\)', 'd', '\\text{3. Potenzgesetz}'],
        ['minus \\(\\tfrac{1}{2}\\)', '!Die Wurzel ist der Exponent \\(\\tfrac{1}{2}\\) auf einer Potenz: Potenz einer Potenz, also multiplizieren.'],
        ['mal \\(2\\)', '!Mal \\(2\\) wäre das Quadrat. Die Quadratwurzel ist der Exponent \\(\\tfrac{1}{2}\\).']] },
      d: { z: '= a^{\\frac{3}{2} \\cdot \\frac{1}{2}}', frage: EXPO, feld: expo('a', 3 / 4, [[{ e: 2 }, 'Das ist die Summe. Hier wird multipliziert: Zähler mal Zähler, Nenner mal Nenner.'], [{ e: 3 }, 'Das wäre \\(\\tfrac{3}{2} \\cdot 2\\). Der zweite Faktor ist \\(\\tfrac{1}{2}\\).']]) },
      z: ende('a^{\\frac{3}{4}}', 'Ergebnis') } },
    { text: 'Schreib \\(\\dfrac{\\sqrt[3]{x^2} \\cdot \\sqrt{x}}{x}\\) als eine Potenz von \\(x\\) \\((x \\gt 0)\\).', k: {
      a: { z: '\\dfrac{\\sqrt[3]{x^2} \\cdot \\sqrt{x}}{x}', frage: 'Was tust du zuerst?', w: [['alles als Potenzen schreiben', 'b', '\\text{als Potenzen}'],
        ['\\(x^2\\) gegen \\(x\\) kürzen', '!\\(x^2\\) steht unter einer dritten Wurzel und ist darum kein Faktor \\(x^2\\) des Zählers. ' + SPR]] },
      b: { z: '= \\dfrac{x^{\\frac{2}{3}} \\cdot x^{\\frac{1}{2}}}{x^{1}}', frage: 'Welche Rechnung gibt den Exponenten?', w: [['\\(\\tfrac{2}{3} + \\tfrac{1}{2} - 1\\)', 'c', '\\text{1. und 2. Potenzgesetz}'],
        ['\\(\\tfrac{2}{3} \\cdot \\tfrac{1}{2} : 1\\)', '!Die Exponenten machen die Rechnung eine Stufe tiefer mit: Aus mal wird plus, aus geteilt wird minus.'],
        ['\\(\\tfrac{2}{3} + \\tfrac{1}{2} + 1\\)', '!Die Potenz \\(x^1\\) steht im Nenner: Ihr Exponent wird subtrahiert.']] },
      c: { z: '= x^{\\frac{2}{3} + \\frac{1}{2} - 1}', frage: EXPO, feld: expo('x', 1 / 6, [[{ e: 7 / 6 }, 'Das ist erst \\(\\tfrac{2}{3} + \\tfrac{1}{2}\\). Der Exponent des Nenners fehlt noch.'], [{ e: -2 / 5 }, 'Brüche addiert man nicht Zähler plus Zähler und Nenner plus Nenner. Mach sie gleichnamig: Sechstel.']]) },
      z: ende('x^{\\frac{1}{6}} = \\sqrt[6]{x}', 'Ergebnis') } },
    { text: 'Berechne \\(\\sqrt[4]{2} \\cdot \\sqrt[4]{8}\\).', k: {
      a: { z: '\\sqrt[4]{2} \\cdot \\sqrt[4]{8}', frage: 'Welcher Weg passt?', w: [['gleicher Wurzelexponent: die Radikanden multiplizieren', 'b', '\\text{4. Potenzgesetz}'],
        ['\\(8 = 2^3\\) schreiben, dann gleiche Basis', 'c', '8 = 2^3'],
        ['die Exponenten \\(\\tfrac{1}{4} + \\tfrac{1}{4}\\) addieren', '!Addieren darfst du die Exponenten nur bei gleicher Basis. Hier stehen die Basen \\(2\\) und \\(8\\).'],
        ['die Wurzelexponenten multiplizieren: \\(\\sqrt[16]{16}\\)', '!Wurzelexponenten werden bei einer Wurzel aus einer Wurzel multipliziert. Hier stehen zwei Wurzeln nebeneinander.']] },
      b: { z: '= \\sqrt[4]{16}', frage: WERT, feld: wert(2, [[{ w: 4 }, 'Das ist die Quadratwurzel aus \\(16\\). Gefragt ist die vierte Wurzel.'], [{ w: 8 }, 'Der Wurzelexponent ist kein Teiler. Welche Zahl gibt viermal als Faktor \\(16\\)?']]) },
      c: { z: '= 2^{\\frac{1}{4}} \\cdot 2^{\\frac{3}{4}}', frage: WERT, feld: wert(2, [[{ w: 1 }, 'Der Exponent ist \\(\\tfrac{1}{4} + \\tfrac{3}{4} = 1\\). Gefragt ist der Wert \\(2^1\\).']], 'Addiere die Exponenten und rechne die Potenz aus.') },
      z: ende('2') } }
  ]));

  /* Kapitel 5: Was zuerst? Unterschied zur Themenseite (Rangordnung und Beispiel 3, vorgerechnet) und zum Umformer
     im Leitprogramm GF 1.4 (ganze Exponenten, Quadratwurzeln): Hier stehen negative und gebrochene Exponenten und
     Potenztürme in den Termen. */
  umformerSim('sim5', gedreht([
    { text: 'Berechne \\(3 \\cdot 2^{3^2 - 7}\\).', k: {
      a: { z: '3 \\cdot 2^{3^2 - 7}', frage: WAS, w: [['im Exponenten die Potenz \\(3^2\\)', 'b', '\\text{Exponent: Potenz}'],
        ['das Produkt \\(3 \\cdot 2\\)', '!Potenz vor Punkt: Zuerst wird die Potenz ausgerechnet, und dafür zuerst ihr Exponent.'],
        ['die Potenz \\(2^3\\)', '!Der Exponent ist alles, was hochgestellt ist: \\(3^2 - 7\\). Er wird zuerst als Ganzes ausgerechnet.']] },
      b: { z: '= 3 \\cdot 2^{9 - 7}', frage: DANN, w: [['im Exponenten die Differenz \\(9 - 7\\)', 'c', '\\text{Exponent: Strich}'],
        ['die Potenz \\(2^9\\)', '!Der Exponent ist \\(9 - 7\\), nicht \\(9\\). Rechne ihn zuerst fertig aus.']] },
      c: { z: '= 3 \\cdot 2^{2}', frage: DANN, w: [['die Potenz \\(2^2\\)', 'd', '\\text{Potenz}'],
        ['das Produkt \\(3 \\cdot 2\\)', '!Potenz vor Punkt: Der Exponent gehört nur zur \\(2\\). \\((3 \\cdot 2)^2\\) wäre \\(36\\).']] },
      d: { z: '= 3 \\cdot 4', frage: WERT, feld: wert(12) },
      z: ende(12) } },
    { text: 'Berechne \\(-2^4 + (-2)^3\\).', k: {
      a: { z: '-2^4 + (-2)^3', frage: WAS, w: [['die Potenzen \\(2^4\\) und \\((-2)^3\\)', 'b', '\\text{Potenzen}'],
        ['\\((-2)^4\\) und \\((-2)^3\\)', '!Ohne Klammer gehört das Minus nicht zur Basis: \\(-2^4 = -(2^4)\\).'],
        ['die Summe \\(4 + (-2)\\)', '!Die \\(4\\) ist ein Exponent, kein Summand. Zuerst die Potenzen.']] },
      b: { z: '= -16 + (-8)', frage: WERT, feld: wert(-24, [[{ w: 8 }, 'Vorzeichen: \\(-2^4 = -16\\), nicht \\(16\\).'], [{ w: -8 }, 'Drei negative Faktoren: \\((-2)^3 = -8\\), nicht \\(8\\).'], [{ w: 24 }, 'Beide Summanden sind negativ, also auch die Summe.']]) },
      z: ende(-24) } },
    { text: 'Berechne \\(4 \\cdot 9^{\\frac{1}{2}} - 2^{-1} \\cdot 6\\).', k: {
      a: { z: '4 \\cdot 9^{\\frac{1}{2}} - 2^{-1} \\cdot 6', frage: WAS, w: [['die Potenzen \\(9^{\\frac{1}{2}}\\) und \\(2^{-1}\\)', 'b', '\\text{Potenzen}'],
        ['das Produkt \\(4 \\cdot 9\\)', '!Potenz vor Punkt: Der Exponent \\(\\tfrac{1}{2}\\) gehört nur zur \\(9\\).'],
        ['das Produkt \\(2 \\cdot 6\\), dann hoch \\(-1\\)', '!Der Exponent \\(-1\\) gehört nur zur \\(2\\). Für das ganze Produkt müsste eine Klammer stehen.']] },
      b: { z: '= 4 \\cdot 3 - \\tfrac{1}{2} \\cdot 6', frage: DANN, w: [['die beiden Produkte', 'c', '\\text{Punkt}'],
        ['die Differenz \\(3 - \\tfrac{1}{2}\\)', '!' + PVS]] },
      c: { z: '= 12 - 3', frage: WERT, feld: wert(9, [[{ w: 15 }, 'Zwischen den Produkten steht ein Minus.']]) },
      z: ende(9) } },
    { text: 'Berechne \\((1 + 2 \\cdot 4)^{\\frac{1}{2}} \\cdot 5\\).', k: {
      a: { z: '(1 + 2 \\cdot 4)^{\\frac{1}{2}} \\cdot 5', frage: WAS, w: [['in der Klammer das Produkt \\(2 \\cdot 4\\)', 'b', '\\text{Klammer: Punkt}'],
        ['in der Klammer die Summe \\(1 + 2\\)', '!Die Rangordnung gilt auch in der Klammer: Punkt vor Strich.'],
        ['die Potenz \\(4^{\\frac{1}{2}}\\)', '!Der Exponent gehört zur ganzen Klammer, nicht zur \\(4\\). Zuerst wird die Klammer fertig ausgerechnet.']] },
      b: { z: '= (1 + 8)^{\\frac{1}{2}} \\cdot 5', frage: DANN, w: [['die Summe \\(1 + 8\\)', 'c', '\\text{Klammer: Strich}'],
        ['die Potenzen \\(1^{\\frac{1}{2}}\\) und \\(8^{\\frac{1}{2}}\\)', '!Für Summen gibt es kein Potenzgesetz: Die Klammer wird zuerst ausgerechnet.']] },
      c: { z: '= 9^{\\frac{1}{2}} \\cdot 5', frage: DANN, w: [['die Potenz \\(9^{\\frac{1}{2}}\\)', 'd', '\\text{Potenz}'],
        ['das Produkt \\(\\tfrac{1}{2} \\cdot 5\\)', '!Der Exponent ist kein Faktor. Zuerst die Potenz \\(9^{\\frac{1}{2}}\\), dann mal \\(5\\).'],
        ['das Produkt \\(9 \\cdot 5\\), dann die Wurzel', '!Potenz vor Punkt: Der Exponent gehört nur zur \\(9\\).']] },
      d: { z: '= 3 \\cdot 5', frage: WERT, feld: wert(15) },
      z: ende(15) } },
    { text: 'Berechne \\(2 \\cdot 8^{\\frac{2}{3}} - (5 - 7)^2\\).', k: {
      a: { z: '2 \\cdot 8^{\\frac{2}{3}} - (5 - 7)^2', frage: WAS, w: [['die Klammer \\(5 - 7\\)', 'b', '\\text{Klammer}'],
        ['das Produkt \\(2 \\cdot 8\\)', '!Potenz vor Punkt: Der Exponent \\(\\tfrac{2}{3}\\) gehört nur zur \\(8\\). Und zuerst kommt die Klammer.'],
        ['die Quadrate \\(5^2\\) und \\(7^2\\)', '!Die Klammer kommt zuerst: \\((5 - 7)^2\\) ist \\((-2)^2\\), aber \\(5^2 - 7^2 = -24\\).']] },
      b: { z: '= 2 \\cdot 8^{\\frac{2}{3}} - (-2)^2', frage: DANN, w: [['die Potenzen \\(8^{\\frac{2}{3}}\\) und \\((-2)^2\\)', 'c', '\\text{Potenzen}'],
        ['das Produkt \\(2 \\cdot 8\\)', '!Potenz vor Punkt: Der Exponent \\(\\tfrac{2}{3}\\) gehört nur zur \\(8\\).']] },
      c: { z: '= 2 \\cdot 4 - 4', frage: DANN, w: [['das Produkt \\(2 \\cdot 4\\)', 'd', '\\text{Punkt}'], ['die Differenz \\(4 - 4\\)', '!' + PVS]] },
      d: { z: '= 8 - 4', frage: WERT, feld: wert(4) },
      z: ende(4) } },
    { text: 'Berechne \\(10^{2^3} : \\left(10^2\\right)^3\\).', k: {
      a: { z: '10^{2^3} : \\left(10^2\\right)^3', frage: 'Wie liest du den Turm \\(10^{2^3}\\)?', w: [['von oben: zuerst \\(2^3\\)', 'b', '\\text{Turm von oben}'],
        ['von unten: zuerst \\(10^2\\)', '!Ohne Klammer wird ein Turm von oben ausgewertet. Von unten gerechnet wäre es \\((10^2)^3\\), und das steht rechts.']] },
      b: { z: '= 10^{8} : \\left(10^2\\right)^3', frage: 'Und die Klammer rechts?', w: [['Potenz einer Potenz: \\(2 \\cdot 3\\)', 'c', '\\text{3. Potenzgesetz}'],
        ['auch hier \\(2^3 = 8\\)', '!Mit Klammer ist es kein Turm: \\((10^2)^3 = 10^2 \\cdot 10^2 \\cdot 10^2\\).']] },
      c: { z: '= 10^{8} : 10^{6}', frage: WERT, feld: wert(100, [[{ w: 2 }, 'Das ist der Exponent. Gefragt ist der Wert \\(10^2\\).'], [{ w: 1 }, 'Die Exponenten sind verschieden: \\(8 - 6 = 2\\).']], 'Gleiche Basis: Subtrahiere die Exponenten, dann rechne die Potenz aus.') },
      z: ende(100) } }
  ]));

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function zT(v){ return String(+v); }
    function kl(v){ return v < 0 ? '(' + v + ')' : String(v); }             // negative Zahl in Klammern
    function ganz(v){ return Math.abs(v - Math.round(v)) < 1e-9; }
    function pot(B, n){ return n === 1 ? B : B + '^{' + n + '}'; }
    function wz(n, rad){ return n === 2 ? '\\sqrt{' + rad + '}' : '\\sqrt[' + n + ']{' + rad + '}'; }
    function eindeutig(k, soll){   // Kandidaten [Eingabe, Stichwort]: keine, die der Lösung gleicht, keine doppelt
      return k.filter(function(e, i){ return e[0] !== soll && k.slice(0, i).every(function(f){ return f[0] !== e[0]; }); });
    }
    function trifft(e, s){ return rel(e, zahl(s).wert); }

    /* Feste Aufgaben, die eine Zufallsübung nicht treffen darf (HOWTO §15): Clips · Simulationen · Umformer · Aufgaben
       der Kapitel · Vortest · Gesamttest · Themenseiten-Beispiele im Festhalten. Je Typ ein eigener Schlüssel (T.schl).
       Maschinell geprüft mit scripts/lp/potenzen-wurzeln/pruefe_sperre.mjs (20 000 Würfe je Typ). */
    var SPERRE = [
      // te|a|b|c|d — Bruch mit zwei Basen
      'te|6|1|4|-2', 'te|6|3|1|5', 'te|6|-3|-1|2',
      // kp|c|p|n — Klammer potenzieren
      'kp|2|3|4', 'kp|3|2|2',
      // ge|op|a|b|n — gleicher Exponent
      'ge|durch|12|4|3', 'ge|mal|0.5|6|4', 'ge|mal|1.5|4|3', 'ge|mal|4|1.5|3', 'ge|mal|5|2|3', 'ge|mal|2|5|3',
      // wn|n|k — n-te Wurzel
      'wn|3|4', 'wn|4|3', 'wn|3|3', 'wn|4|2', 'wn|3|5', 'wn|6|2', 'wn|4|4', 'wn|4|5', 'wn|5|3', 'wn|3|0.2', 'wn|6|10', 'wn|4|0.2', 'wn|3|7', 'wn|3|0.3',
      // en|n|N — einschachteln
      'en|3|10', 'en|3|20', 'en|3|50', 'en|3|100', 'en|4|50', 'en|3|686', 'en|4|300',
      // rw|B|m|n — rationale Exponenten
      'rw|8|2|3', 'rw|16|-1|2', 'rw|16|3|4', 'rw|4|3|2', 'rw|25|-1|2', 'rw|1000|2|3', 'rw|81|3|4', 'rw|27|2|3',
      'rw|8|4|3', 'rw|16|5|4', 'rw|16|-1|4', 'rw|27|4|3', 'rw|32|3|5', 'rw|100|-3|2',
      'rw|9|3|2', 'rw|32|2|5', 'rw|8|5|3', 'rw|10000|3|4', 'rw|27|-2|3', 'rw|125|2|3', 'rw|8|-1|3',
      'rw|49|3|2', 'rw|64|-2|3', 'rw|64|2|3', 'rw|4|5|2', 'rw|25|3|2', 'rw|216|2|3', 'rw|32|4|5',
      // es|Kehrwert|m|n — Wurzel als Potenz schreiben
      'es|0|3|4', 'es|1|1|2', 'es|0|2|5', 'es|0|4|3', 'es|1|3|2', 'es|0|5|6', 'es|1|3|4', 'es|0|2|3', 'es|0|5|3', 'es|0|3|5', 'es|1|1|4',
      // er|op|p|q — Gesetze mit Bruchexponenten
      'er|mal|1/2|1/4', 'er|mal|1/4|1/2', 'er|mal|1/2|1/3', 'er|mal|1/3|1/2', 'er|hoch|3/4|2', 'er|mal|2/3|1/6', 'er|mal|1/6|2/3', 'er|durch|3/4|1/2', 'er|durch|5/6|1/2', 'er|mal|1/2|2/3', 'er|mal|2/3|1/2',
      'er|mal|2/3|1/3', 'er|mal|1/3|2/3', 'er|mal|1/3|1/6', 'er|mal|1/6|1/3', 'er|hoch|1/4|6', 'er|hoch|3/2|1/2', 'er|hoch|1/3|1/2', 'er|hoch|1/2|1/2', 'er|mal|1/4|1/4', 'er|hoch|1/2|2', 'er|hoch|2/3|1/2', 'er|hoch|1/3|3', 'er|hoch|1/6|6', 'er|hoch|1/4|4', 'er|hoch|3/2|2/3', 'er|hoch|2/3|3/2', 'er|mal|1/4|1/6', 'er|mal|1/6|1/4',
      // wz|op|m|n — zwei Wurzeln
      'wz|mal|2|4', 'wz|mal|4|2', 'wz|in|2|3', 'wz|in|2|2', 'wz|mal|3|6', 'wz|mal|6|3', 'wz|mal|2|3', 'wz|mal|3|2', 'wz|mal|4|6', 'wz|mal|6|4',
      // hr|Vorlage|Zahlen — Hierarchie
      'hr|4|18|3|2',
      // tm|Form|a|b|c — Turm, Klammer, Minus
      'tm|1|2|3|2', 'tm|1|5|2|3', 'tm|1|10|2|3', 'tm|1|3|2|3', 'tm|1|10|3|2', 'tm|2|10|3|2', 'tm|2|2|3|2', 'tm|2|10|2|3', 'tm|2|3|2|3', 'tm|3|4|0|0', 'tm|4|10|2|0'
    ];
    function gesperrt(T, A){ return T.schl && SPERRE.indexOf(T.schl(A)) >= 0; }
    var BRUCH = 'Gib eine Zahl ein, einen Bruch als 3/4.';

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      /* Bruch aus Potenzen zweier Basen: jede Basis für sich, Exponent oben minus Exponent unten. Fehlermuster:
         addiert statt subtrahiert, unten minus oben. */
      'term-exponenten': { felder: ['e', 'f'], muster: 'e = {e}, f = {f}',
        schl: function(A){ return 'te|' + A.a + '|' + A.b + '|' + A.c + '|' + A.d; },
        neu: function(){
          var L = [-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6], a, b, c, d;
          do { a = zufall(L); b = zufall(L); c = zufall(L); d = zufall(L); } while ((a > 0 && b > 0 && c > 0 && d > 0) || (a === c && b === d));
          var term = '\\dfrac{' + pot('x', a) + ' \\cdot ' + pot('y', b) + '}{' + pot('x', c) + ' \\cdot ' + pot('y', d) + '}';
          return { a: a, b: b, c: c, d: d, e: a - c, f: b - d, term: term,
            text: 'Vereinfache \\(' + term + '\\) zu \\(x^{e} \\cdot y^{f}\\) \\((x, y \\neq 0)\\). Gib die Exponenten \\(e\\) und \\(f\\) an.' }; },
        kandidaten: function(A){
          return eindeutig([[(A.a + A.c) + '|' + (A.b + A.d), 'addiert'], [(A.c - A.a) + '|' + (A.d - A.b), 'Reihenfolge']], A.e + '|' + A.f); },
        fehler: function(A){ return this.kandidaten(A).map(function(k){ var t = k[0].split('|'); return [{ e: t[0], f: t[1] }, k[1]]; }); },
        pruefen: function(A, e){
          if (!ganz(e.e) || !ganz(e.f)) return 'Beide Exponenten sind ganze Zahlen.';
          if (e.e === A.e && e.f === A.f) return null;
          var k = this.kandidaten(A), ich = e.e + '|' + e.f;
          for (var i = 0; i < k.length; i++) if (ich === k[i][0]){
            if (k[i][1] === 'addiert') return 'Beim Dividieren gleicher Basen werden die Exponenten subtrahiert, nicht addiert.';
            return 'Reihenfolge: Exponent oben minus Exponent unten, nicht umgekehrt.';
          }
          if (e.e === A.e) return 'Der Exponent von \\(x\\) stimmt. Rechne den von \\(y\\) nach: oben minus unten, mit den Vorzeichen.';
          if (e.f === A.f) return 'Der Exponent von \\(y\\) stimmt. Rechne den von \\(x\\) nach: oben minus unten, mit den Vorzeichen.';
          return 'Rechne jede Basis für sich: Exponent oben minus Exponent unten. Achte auf minus minus.'; },
        loesung: function(A){ return A.term + ' = x^{' + A.a + ' - ' + kl(A.c) + '} \\cdot y^{' + A.b + ' - ' + kl(A.d) + '} = x^{' + A.e + '} \\cdot y^{' + A.f + '}'; } },

      /* (c · a^p)^n = K · a^e. Fehlermuster: Zahl nicht potenziert, Zahl mal n, Exponenten addiert. Gewürfelt werden
         nur Fälle, in denen jedes Muster einen eigenen Wert gibt (2² = 2 · 2 und 2 · 2 = 2 + 2 fallen weg). */
      'klammer-potenz': { felder: ['K', 'e'], muster: '{K} · a<sup>{e}</sup>',
        schl: function(A){ return 'kp|' + A.c + '|' + A.p + '|' + A.n; },
        neu: function(){
          var c, p, n;
          do { c = zufall([2, 3, 4, 5, 10]); n = zufall([2, 3, 4]); p = zufall([-4, -3, -2, 2, 3, 4, 5]); }
          while (Math.pow(c, n) > 1000 || Math.pow(c, n) === c * n || p * n === p + n);
          var term = '\\left(' + c + 'a^{' + p + '}\\right)^{' + n + '}';
          return { c: c, p: p, n: n, K: Math.pow(c, n), e: p * n, term: term,
            text: 'Vereinfache \\(' + term + '\\) zu \\(K \\cdot a^{e}\\)' + (p < 0 ? ' \\((a \\neq 0)\\)' : '') + '. Gib \\(K\\) und \\(e\\) an.' }; },
        kandidaten: function(A){
          return eindeutig([[A.c + '|' + A.e, 'Zahl'], [(A.c * A.n) + '|' + A.e, 'heisst'], [A.K + '|' + (A.p + A.n), 'multipliziert']], A.K + '|' + A.e); },
        fehler: function(A){ return this.kandidaten(A).map(function(k){ var t = k[0].split('|'); return [{ K: t[0], e: t[1] }, k[1]]; }); },
        pruefen: function(A, e){
          if (e.K === A.K && e.e === A.e) return null;
          var k = this.kandidaten(A), ich = e.K + '|' + e.e;
          for (var i = 0; i < k.length; i++) if (ich === k[i][0]){
            if (k[i][1] === 'Zahl') return 'Der Exponent \\(' + A.n + '\\) gilt für jeden Faktor in der Klammer, auch für die Zahl \\(' + A.c + '\\).';
            if (k[i][1] === 'heisst') return '\\(' + A.c + '^{' + A.n + '}\\) heisst \\(' + A.c + '\\) als Faktor ' + A.n + '-mal, nicht \\(' + A.c + ' \\cdot ' + A.n + '\\).';
            return 'Bei der Potenz einer Potenz werden die Exponenten multipliziert, nicht addiert.';
          }
          if (e.K === A.K) return 'Die Zahl stimmt. Rechne den Exponenten nach: Potenz einer Potenz.';
          if (e.e === A.e) return 'Der Exponent stimmt. Rechne die Zahl nach: \\(' + A.c + '^{' + A.n + '}\\).';
          return 'Potenzier jeden Faktor der Klammer einzeln: die Zahl und die Potenz von \\(a\\).'; },
        loesung: function(A){ return A.term + ' = ' + A.c + '^{' + A.n + '} \\cdot a^{' + kl(A.p) + ' \\cdot ' + A.n + '} = ' + A.K + 'a^{' + A.e + '}'; } },

      /* Gleicher Exponent: Basen zuerst zusammenfassen. Feste Paare mit glattem Produkt oder Quotienten. */
      'gleicher-exponent': { felder: ['x'], muster: '= {x}',
        schl: function(A){ return 'ge|' + A.op + '|' + A.a + '|' + A.b + '|' + A.n; },
        neu: function(){
          var op, p, n, r;
          do {
            op = zufall(['mal', 'durch']);
            p = op === 'mal' ? zufall([[2, 5], [5, 2], [4, 2.5], [0.5, 6], [0.5, 8], [1.5, 2], [0.25, 8], [5, 0.4], [20, 0.5], [0.2, 15], [1.5, 4], [2.5, 2], [0.5, 4], [25, 0.4]])
              : zufall([[12, 4], [18, 6], [20, 5], [14, 7], [24, 12], [30, 3], [36, 9], [45, 9], [16, 8], [50, 5], [21, 7], [60, 6], [35, 7], [32, 8], [27, 9]]);
            n = zufall([2, 3, 4]); r = Math.round((op === 'mal' ? p[0] * p[1] : p[0] / p[1]) * 1000) / 1000;
          } while (Math.pow(r, n) === r * n || Math.pow(r, n) > 10000);
          var term = op === 'mal' ? p[0] + '^{' + n + '} \\cdot ' + p[1] + '^{' + n + '}' : '\\dfrac{' + p[0] + '^{' + n + '}}{' + p[1] + '^{' + n + '}}';
          return { op: op, a: p[0], b: p[1], n: n, r: r, x: Math.pow(r, n), term: term, text: 'Berechne ohne Taschenrechner: \\(' + term + '\\).' }; },
        kandidaten: function(A){ return eindeutig([[zT(A.r), 'gehört noch dazu'], [zT(A.r * A.n), 'heisst']], zT(A.x)); },
        fehler: function(A){ return this.kandidaten(A).map(function(k){ return [{ x: k[0] }, k[1]]; }); },
        pruefen: function(A, e){
          if (rel(e.x, A.x)) return null;
          if (rel(e.x, A.r)) return 'Das ist erst ' + (A.op === 'mal' ? 'das Produkt' : 'der Quotient') + ' der Basen. Der Exponent \\(' + A.n + '\\) gehört noch dazu.';
          if (rel(e.x, A.r * A.n)) return '\\(' + zT(A.r) + '^{' + A.n + '}\\) heisst \\(' + zT(A.r) + '\\) als Faktor ' + A.n + '-mal, nicht \\(' + zT(A.r) + ' \\cdot ' + A.n + '\\).';
          return 'Gleicher Exponent: Fass zuerst die Basen zusammen (\\(' + A.a + (A.op === 'mal' ? ' \\cdot ' : ' : ') + A.b + '\\)), dann potenziere.'; },
        loesung: function(A){ return A.term + ' = ' + (A.op === 'mal' ? '(' + A.a + ' \\cdot ' + A.b + ')^{' + A.n + '}' : '\\left(\\dfrac{' + A.a + '}{' + A.b + '}\\right)^{' + A.n + '}') + ' = ' + zT(A.r) + '^{' + A.n + '} = ' + A.x; } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      /* n-te Wurzel und Exponent 1/n mit glattem Wert. Fehlermuster: durch n geteilt, Quadratwurzel statt vierter. */
      'wurzel-n': { felder: ['x'], muster: '= {x}',
        schl: function(A){ return 'wn|' + A.n + '|' + A.ks; },
        neu: function(){
          var n = zufall([3, 3, 3, 3, 4, 4, 4, 5, 6]), f = zufall(['w', 'p']), k, ks, As;
          if (n <= 4 && Math.random() < 0.4){ k = n === 3 ? zufallG(1, 9) : zufall([1, 2, 3, 5]); ks = '0.' + k; As = (Math.pow(k, n) / Math.pow(10, n)).toFixed(n).replace(/0+$/, ''); k = k / 10; }
          /* Im Kopf rechenbar: Radikand höchstens 1000 oder eine reine Zehnerpotenz (kein 11³, 12³, 6⁴). */
          else { k = n === 3 ? zufallG(2, 10) : n === 4 ? zufall([2, 3, 4, 5, 10]) : zufall([2, 3, 10]); ks = String(k); As = String(Math.pow(k, n)); }
          var Ag = gruppen(As, '\\,'), term = f === 'w' ? wz(n, Ag) : Ag + '^{\\frac{1}{' + n + '}}';
          return { n: n, f: f, k: k, ks: ks, As: Ag, A: +As, term: term, text: 'Berechne \\(' + term + '\\).' }; },
        eingabe: function(A){ return { x: A.ks }; },
        kandidaten: function(A){
          var k = [[zT(Math.round(A.A / A.n * 1e6) / 1e6), A.f === 'w' ? 'Division' : 'kein Faktor']];
          if (A.n === 4) k.push([zT(A.k * A.k), 'Quadratwurzel']);
          return eindeutig(k, A.ks); },
        fehler: function(A){ return this.kandidaten(A).map(function(k){ return [{ x: k[0] }, k[1]]; }); },
        pruefen: function(A, e){
          if (rel(e.x, A.k)) return null;
          if (Math.abs(e.x - A.A / A.n) < 1e-5) return A.f === 'w' ? 'Die Wurzel ist keine Division durch \\(' + A.n + '\\): Gesucht ist die Zahl, die ' + A.n + '-mal als Faktor \\(' + A.As + '\\) gibt.' : 'Der Exponent \\(\\tfrac{1}{' + A.n + '}\\) ist kein Faktor: Er steht für die ' + A.n + '. Wurzel.';
          if (A.n === 4 && rel(e.x, A.k * A.k)) return 'Das ist die Quadratwurzel. Gefragt ist die vierte Wurzel: die Zahl, die viermal als Faktor \\(' + A.As + '\\) gibt.';
          if (e.x < 0) return 'Die Wurzel ist nie negativ.';
          return 'Mach die Probe: Dein Ergebnis hoch \\(' + A.n + '\\) muss \\(' + A.As + '\\) geben.'; },
        loesung: function(A){ return A.term + ' = ' + A.ks + ',\\ \\text{denn } ' + A.ks + '^{' + A.n + '} = ' + A.As; } },

      /* Dritte oder vierte Wurzel zwischen zwei aufeinanderfolgenden ganzen Zahlen. */
      'einschachteln-n': { felder: ['u', 'o'], muster: 'untere Zahl {u}, obere Zahl {o}',
        schl: function(A){ return 'en|' + A.n + '|' + A.N; },
        neu: function(){
          var n = zufall([3, 3, 4]), N, u;
          do { N = zufallG(3, n === 3 ? 900 : 600); u = Math.floor(Math.pow(N, 1 / n) + 1e-9); } while (Math.pow(u, n) === N || u < 1);
          return { n: n, N: N, u: u, o: u + 1, term: wz(n, N), text: 'Zwischen welchen aufeinanderfolgenden ganzen Zahlen liegt \\(' + wz(n, N) + '\\)?' }; },
        fehler: function(A){
          var q = Math.floor(Math.sqrt(A.N)), k = [[{ u: String(Math.pow(A.u, A.n)), o: String(Math.pow(A.o, A.n)) }, 'Potenzen'], [{ u: String(A.u), o: String(A.u + 2) }, 'aufeinanderfolgend']];
          if (q !== A.u + 1) k.push([{ u: String(A.u + 1), o: String(A.u + 2) }, 'schon grösser']);
          if (q !== A.u && q * q !== A.N) k.push([{ u: String(q), o: String(q + 1) }, 'Quadratwurzel']);
          if (A.u > 1) k.push([{ u: String(A.u - 1), o: String(A.u) }, 'noch kleiner']);
          return k; },
        pruefen: function(A, e){
          var P = function(v){ return Math.pow(v, A.n); }, q = Math.floor(Math.sqrt(A.N));
          if (e.u === A.u && e.o === A.o) return null;
          if (e.u === P(A.u) && e.o === P(A.o)) return 'Das sind die benachbarten Potenzen. Gefragt sind ihre Wurzeln: \\(' + P(A.u) + ' = ' + A.u + '^{' + A.n + '}\\) und \\(' + P(A.o) + ' = ' + A.o + '^{' + A.n + '}\\).';
          if (!ganz(e.u) || !ganz(e.o)) return 'Gefragt sind zwei ganze Zahlen.';
          if (e.u > e.o) return 'Die kleinere Zahl steht links, die grössere rechts.';
          if (q !== A.u && e.u === q && e.o === q + 1) return 'Das gilt für die Quadratwurzel. Gefragt ist die ' + A.n + '. Wurzel: Vergleich mit den Potenzen hoch \\(' + A.n + '\\).';
          if (P(e.u) > A.N) return 'Zu weit oben: \\(' + kl(e.u) + '^{' + A.n + '} = ' + P(e.u) + '\\) ist schon grösser als \\(' + A.N + '\\).';
          if (P(e.o) < A.N) return 'Zu weit unten: \\(' + kl(e.o) + '^{' + A.n + '} = ' + P(e.o) + '\\) ist noch kleiner als \\(' + A.N + '\\).';
          return 'Die Zahlen sollen aufeinanderfolgend sein: Die obere ist um \\(1\\) grösser als die untere.'; },
        loesung: function(A){ var P = function(v){ return Math.pow(v, A.n); };
          return A.u + '^{' + A.n + '} = ' + P(A.u) + ' \\lt ' + A.N + ' \\lt ' + P(A.o) + ' = ' + A.o + '^{' + A.n + '}\\ \\Rightarrow\\ ' + A.u + ' \\lt ' + wz(A.n, A.N) + ' \\lt ' + A.o; } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      /* B^(m/n) mit glatter Wurzel. Fehlermuster: Exponent als Faktor, negativ statt Kehrwert, nur die Wurzel,
         Kehrwert vergessen. */
      'rational-wert': { felder: ['x'], muster: '= {x}',
        schl: function(A){ return 'rw|' + A.B + '|' + A.m + '|' + A.n; },
        neu: function(){
          /* Im Kopf rechenbar: Basis höchstens 1000 (Quadrate bis 12², Kuben bis 9³, vierte Potenzen bis 5⁴, 2⁵ und 3⁵)
             oder eine reine Zehnerpotenz; Wert bzw. Nenner des Ergebnisses höchstens 1000. */
          var T = [[4, 2, 2], [9, 2, 3], [16, 2, 4], [25, 2, 5], [36, 2, 6], [49, 2, 7], [64, 2, 8], [81, 2, 9], [100, 2, 10], [121, 2, 11], [144, 2, 12],
                   [8, 3, 2], [27, 3, 3], [64, 3, 4], [125, 3, 5], [216, 3, 6], [343, 3, 7], [512, 3, 8], [729, 3, 9], [1000, 3, 10],
                   [16, 4, 2], [81, 4, 3], [256, 4, 4], [625, 4, 5], [10000, 4, 10], [32, 5, 2], [243, 5, 3]], t, m, A;
          for (;;){
            t = zufall(T); m = zufall([-3, -2, -1, 2, 2, 3, 3, 4, 5]);
            if (ggT(m, t[1]) !== 1 || Math.pow(t[2], Math.abs(m)) > 1000) continue;
            A = { B: t[0], n: t[1], r: t[2], m: m, N: Math.pow(t[2], Math.abs(m)) };
            A.x = m > 0 ? A.N : 1 / A.N; A.xs = m > 0 ? String(A.N) : '1/' + A.N;
            A.k = this.kand(A); if (A.k.length) break;
          }
          A.term = gruppen(String(A.B), '\\,') + '^{' + brTex([A.m, A.n]) + '}';
          A.text = 'Berechne \\(' + A.term + '\\)' + (m < 0 ? ' (Bruch als 1/8).' : '.');
          return A; },
        kand: function(A){
          var k = [[brText(br(A.B * A.m, A.n)), 'Faktor']];
          if (A.m < 0) k.push(['-' + A.N, 'negativ'], [String(A.N), 'Kehrwert']);
          if (Math.abs(A.m) > 1) k.push([A.m > 0 ? String(A.r) : '1/' + A.r, 'Zähler']);
          return eindeutig(k, A.xs); },
        eingabe: function(A){ return { x: A.xs }; },
        fehler: function(A){ return A.k.map(function(k){ return [{ x: k[0] }, k[1]]; }); },
        pruefen: function(A, e){
          if (rel(e.x, A.x)) return null;
          for (var i = 0; i < A.k.length; i++) if (trifft(e.x, A.k[i][0])){
            var s = A.k[i][1];
            if (s === 'Faktor') return 'Der Exponent ist kein Faktor. Der Nenner \\(' + A.n + '\\) steht für die ' + (A.n === 2 ? 'Quadratwurzel' : A.n + '. Wurzel') + ', der Zähler für die Potenz.';
            if (s === 'negativ') return 'Ein negativer Exponent macht die Zahl nicht negativ. Wofür steht das Minus im Exponenten?';
            if (s === 'Kehrwert') return 'Das ist der Wert ohne das Minus im Exponenten. Das Minus steht für den Kehrwert.';
            return 'Das ist erst die Wurzel. Der Zähler \\(' + Math.abs(A.m) + '\\) des Exponenten gehört noch dazu.';
          }
          return 'Zuerst die Wurzel (Nenner \\(' + A.n + '\\)), dann die Potenz (Zähler \\(' + Math.abs(A.m) + '\\))' + (A.m < 0 ? ', am Schluss der Kehrwert.' : '.'); },
        loesung: function(A){ var w = wz(A.n, A.B), M = Math.abs(A.m);
          return A.term + ' = ' + (A.m < 0 ? '\\dfrac{1}{' + (M > 1 ? '\\left(' + w + '\\right)^{' + M + '}' : w) + '} = \\dfrac{1}{' + (M > 1 ? A.r + '^{' + M + '}} = \\dfrac{1}{' : '') + A.N + '}'
            : '\\left(' + w + '\\right)^{' + M + '} = ' + A.r + '^{' + M + '} = ' + A.N); } },

      /* Wurzelschreibweise → Potenz x^e. Fehlermuster: Zähler und Nenner vertauscht, Kehrwert-Minus vergessen oder
         zu viel, multipliziert. */
      'exponent-schreiben': { felder: ['e'], muster: 'e = {e}',
        schl: function(A){ return 'es|' + A.kehr + '|' + A.m + '|' + A.n; },
        neu: function(){
          var n, m, kehr;
          do { n = zufallG(2, 8); m = zufallG(1, 7); kehr = Math.random() < 0.4 ? 1 : 0; } while (ggT(m, n) !== 1 || (m === 1 && !kehr));   // ⁿ√x allein ist Kapitel 2
          var w = wz(n, pot('x', m)), term = kehr ? '\\dfrac{1}{' + w + '}' : w, e = br(kehr ? -m : m, n);
          return { n: n, m: m, kehr: kehr, e: e, ev: brWert(e), term: term, text: 'Schreib \\(' + term + '\\) als Potenz \\(x^{e}\\) \\((x \\gt 0)\\). Gib \\(e\\) an (Bruch als 2/3).' }; },
        eingabe: function(A){ return { e: brText(A.e) }; },
        kandidaten: function(A){
          var s = A.kehr ? -1 : 1;
          return eindeutig([[brText(br(s * A.n, A.m)), 'vertauscht'], [brText(br(-s * A.m, A.n)), 'Der Exponent'], [String(s * A.m * A.n), 'ultipliziert']], brText(A.e)); },
        fehler: function(A){ return this.kandidaten(A).map(function(k){ return [{ e: k[0] }, k[1]]; }); },
        pruefen: function(A, e){
          if (rel(e.e, A.ev)) return null;
          var k = this.kandidaten(A);
          for (var i = 0; i < k.length; i++) if (trifft(e.e, k[i][0])){
            if (k[i][1] === 'vertauscht') return 'Zähler und Nenner sind vertauscht: Der Wurzelexponent kommt in den Nenner.';
            if (k[i][1] === 'Der Exponent') return A.kehr ? 'Die Wurzel steht im Nenner: Der Exponent wird negativ.' : 'Hier steht kein Bruch: Der Exponent ist positiv.';
            return 'Multipliziert werden Exponenten bei der Potenz einer Potenz. Eine Wurzel ist ein Exponent mit Nenner.';
          }
          return 'Der Wurzelexponent kommt in den Nenner, der Exponent des Radikanden in den Zähler' + (A.kehr ? ', und der Kehrwert gibt das Minus.' : '.'); },
        loesung: function(A){ return A.term + ' = ' + (A.kehr ? '\\dfrac{1}{x^{' + brTex([A.m, A.n]) + '}} = ' : '') + 'x^{' + brTex(A.e) + '}'; } },

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      /* Potenzgesetze 1 bis 3 mit gebrochenen Exponenten. Fehlermuster: falsches Gesetz, Brüche «Zähler plus Zähler,
         Nenner plus Nenner», Reihenfolge. Gewürfelt werden nur Fälle mit mindestens einem eigenen Fehlerwert. */
      'exp-rechnen': { felder: ['e'], muster: 'e = {e}',
        schl: function(A){ return 'er|' + A.op + '|' + brText(A.p) + '|' + brText(A.q); },
        neu: function(){
          var L = [[1, 2], [1, 3], [2, 3], [1, 4], [3, 4], [3, 2], [1, 6], [5, 6], [4, 3], [5, 2], [2, 5], [1, 5]], G = [[2, 1], [3, 1], [4, 1], [6, 1]], A;
          for (;;){
            var op = zufall(['mal', 'mal', 'durch', 'durch', 'hoch']), p = zufall(L), q = op === 'hoch' ? zufall(L.concat(G)) : zufall(L.concat([[1, 1], [2, 1]]));
            if (op !== 'hoch' && p[0] === q[0] && p[1] === q[1]) continue;
            A = { op: op, p: p, q: q, e: op === 'mal' ? brPlus(p, q) : op === 'durch' ? brMinus(p, q) : brMal(p, q) };
            if (A.e[1] > 30) continue;
            if (this.kandidaten(A).length) break;
          }
          var P = brTex(A.p), Q = brTex(A.q);
          A.term = A.op === 'mal' ? 'x^{' + P + '} \\cdot x^{' + Q + '}' : A.op === 'durch' ? '\\dfrac{x^{' + P + '}}{x^{' + Q + '}}' : '\\left(x^{' + P + '}\\right)^{' + Q + '}';
          A.ev = brWert(A.e);
          A.text = 'Schreib \\(' + A.term + '\\) als eine Potenz \\(x^{e}\\) \\((x \\gt 0)\\). Gib \\(e\\) an (Bruch als 2/3).';
          return A; },
        eingabe: function(A){ return { e: brText(A.e) }; },
        kandidaten: function(A){
          var p = A.p, q = A.q, k;
          if (A.op === 'mal') k = [[brText(brMal(p, q)), 'addiert'], [brText(br(p[0] + q[0], p[1] + q[1])), 'gleichnamig']];
          else if (A.op === 'durch') k = [[brText(brPlus(p, q)), 'subtrahiert'], [brText(brMinus(q, p)), 'Reihenfolge'], [brText(br(p[0] * q[1], p[1] * q[0])), 'dividiert']];
          else k = [[brText(brPlus(p, q)), 'multipliziert']];
          return eindeutig(k, brText(A.e)); },
        fehler: function(A){ return this.kandidaten(A).map(function(k){ return [{ e: k[0] }, k[1]]; }); },
        pruefen: function(A, e){
          if (rel(e.e, A.ev)) return null;
          var k = this.kandidaten(A);
          for (var i = 0; i < k.length; i++) if (trifft(e.e, k[i][0])){
            var s = k[i][1];
            if (s === 'addiert') return 'Beim Multiplizieren gleicher Basen werden die Exponenten addiert, nicht multipliziert.';
            if (s === 'gleichnamig') return 'Brüche addiert man nicht Zähler plus Zähler und Nenner plus Nenner. Mach sie zuerst gleichnamig.';
            if (s === 'subtrahiert') return 'Beim Dividieren gleicher Basen werden die Exponenten subtrahiert, nicht addiert.';
            if (s === 'Reihenfolge') return 'Reihenfolge: Exponent oben minus Exponent unten.';
            if (s === 'dividiert') return 'Die Exponenten werden subtrahiert, nicht dividiert.';
            return 'Bei der Potenz einer Potenz werden die Exponenten multipliziert, nicht addiert.';
          }
          return A.op === 'mal' ? 'Gleiche Basis, mal: Exponenten addieren. Mach die Brüche gleichnamig.' : A.op === 'durch' ? 'Gleiche Basis, geteilt: Exponenten subtrahieren. Mach die Brüche gleichnamig.' : 'Potenz einer Potenz: Exponenten multiplizieren, dann kürzen.'; },
        loesung: function(A){ return A.term + ' = x^{' + brTex(A.p) + (A.op === 'mal' ? ' + ' : A.op === 'durch' ? ' - ' : ' \\cdot ') + brTex(A.q) + '} = x^{' + brTex(A.e) + '}'; } },

      /* Zwei Wurzeln aus x: Produkt, Quotient oder ineinander. Fehlermuster: Wurzelexponenten addiert, multipliziert
         oder subtrahiert statt als Brüche verrechnet. */
      'wurzel-zu-potenz': { felder: ['e'], muster: 'e = {e}',
        schl: function(A){ return 'wz|' + A.op + '|' + A.m + '|' + A.n; },
        neu: function(){
          var op, m, n, A;
          for (;;){
            op = zufall(['mal', 'durch', 'in']); m = zufallG(2, 6); n = zufallG(2, 6);
            if (op !== 'in' && m === n) continue;
            A = { op: op, m: m, n: n, e: op === 'mal' ? br(m + n, m * n) : op === 'durch' ? br(n - m, m * n) : br(1, m * n) };
            if (this.kandidaten(A).length) break;
          }
          A.term = op === 'mal' ? wz(m, 'x') + ' \\cdot ' + wz(n, 'x') : op === 'durch' ? '\\dfrac{' + wz(m, 'x') + '}{' + wz(n, 'x') + '}' : wz(m, wz(n, 'x'));
          A.ev = brWert(A.e);
          A.text = 'Schreib \\(' + A.term + '\\) als eine Potenz \\(x^{e}\\) \\((x \\gt 0)\\). Gib \\(e\\) an (Bruch als 2/3).';
          return A; },
        eingabe: function(A){ return { e: brText(A.e) }; },
        kandidaten: function(A){
          var m = A.m, n = A.n, k;
          if (A.op === 'mal') k = [[brText(br(1, m + n)), 'Wurzelexponenten'], [brText(br(1, m * n)), 'aus einer Wurzel'], [brText(br(2, m + n)), 'gleichnamig']];
          else if (A.op === 'durch') k = [[brText(br(m - n, m * n)), 'Reihenfolge'], [brText(br(m + n, m * n)), 'subtrahiert'], [brText(br(1, m - n)), 'Wurzelexponenten']];
          else k = [[brText(br(m + n, m * n)), 'nebeneinander'], [brText(br(1, m + n)), 'Wurzelexponenten']];
          return eindeutig(k, brText(A.e)); },
        fehler: function(A){ return this.kandidaten(A).map(function(k){ return [{ e: k[0] }, k[1]]; }); },
        pruefen: function(A, e){
          if (rel(e.e, A.ev)) return null;
          var k = this.kandidaten(A);
          for (var i = 0; i < k.length; i++) if (trifft(e.e, k[i][0])){
            var s = k[i][1];
            if (s === 'Wurzelexponenten') return 'Die Wurzelexponenten selbst werden nicht verrechnet. Schreib jede Wurzel als Potenz (\\(\\sqrt[n]{x} = x^{\\frac{1}{n}}\\)) und rechne mit diesen Brüchen.';
            if (s === 'aus einer Wurzel') return 'Multipliziert werden die Exponenten bei einer Wurzel aus einer Wurzel. Hier stehen die Wurzeln nebeneinander: Die Exponenten werden addiert.';
            if (s === 'gleichnamig') return 'Brüche addiert man nicht Zähler plus Zähler und Nenner plus Nenner. Mach sie zuerst gleichnamig.';
            if (s === 'Reihenfolge') return 'Reihenfolge: Exponent oben minus Exponent unten.';
            if (s === 'subtrahiert') return 'Beim Dividieren werden die Exponenten subtrahiert, nicht addiert.';
            return 'Addiert werden die Exponenten bei Wurzeln nebeneinander. Hier steht eine Wurzel aus einer Wurzel: Potenz einer Potenz.';
          }
          return 'Schreib jede Wurzel als Potenz: \\(\\sqrt[n]{x} = x^{\\frac{1}{n}}\\). Dann gilt das passende Potenzgesetz.'; },
        loesung: function(A){ var a = '\\frac{1}{' + A.m + '}', b = '\\frac{1}{' + A.n + '}';
          return A.term + ' = ' + (A.op === 'mal' ? 'x^{' + a + '} \\cdot x^{' + b + '} = x^{' + a + ' + ' + b + '}' : A.op === 'durch' ? '\\dfrac{x^{' + a + '}}{x^{' + b + '}} = x^{' + a + ' - ' + b + '}' : '\\left(x^{' + b + '}\\right)^{' + a + '} = x^{' + b + ' \\cdot ' + a + '}') + ' = x^{' + brTex(A.e) + '}'; } },

      /* ── Kapitel 5 ─────────────────────────────────────────────── */
      /* Vier Vorlagen mit gebrochenen und negativen Exponenten; jede falsche Reihenfolge hat ihren eigenen Wert und
         ihre eigene Rückmeldung. */
      'hierarchie-rational': { felder: ['w'], muster: '= {w}',
        schl: function(A){ return 'hr|' + A.t + '|' + A.p.join('|'); },
        neu: function(){
          /* Ohne die Basis 4: 4 · 1/2 = 2 = √4 — «Exponent als Faktor» gäbe dort das richtige Ergebnis (Prüfung 25.12.2026). */
          var W = [[9, 2, 3], [16, 2, 4], [25, 2, 5], [36, 2, 6], [49, 2, 7], [8, 3, 2], [27, 3, 3], [64, 3, 4], [125, 3, 5], [16, 4, 2], [81, 4, 3]], t, p, w, term, weg, k, ws;
          for (;;){
            t = zufallG(1, 4);
            if (t === 1){ var r1 = zufall(W), a = zufallG(2, 6), b = zufallG(2, 5); p = [a, r1[0], r1[1], b]; w = a * r1[2] - b * b;
              term = a + ' \\cdot ' + r1[0] + '^{\\frac{1}{' + r1[1] + '}} - ' + b + '^2'; weg = a + ' \\cdot ' + r1[2] + ' - ' + (b * b) + ' = ' + (a * r1[2]) + ' - ' + (b * b);
              k = [[(a * r1[2] - b) * (a * r1[2] - b), 'Potenz vor Strich'], [Math.round((a * r1[0] / r1[1] - b * b) * 1000) / 1000, 'kein Faktor']]; }
            else if (t === 2){ var pr = zufall([[9, 16], [16, 9], [5, 4], [7, 9], [11, 25], [20, 16], [64, 36], [45, 4], [40, 9], [13, 36]]), c = zufallG(2, 6), s = Math.round(Math.sqrt(pr[0] + pr[1])); p = [pr[0], pr[1], c]; w = s * c;
              term = '(' + pr[0] + ' + ' + pr[1] + ')^{\\frac{1}{2}} \\cdot ' + c; weg = (pr[0] + pr[1]) + '^{\\frac{1}{2}} \\cdot ' + c + ' = ' + s + ' \\cdot ' + c;
              k = [[(pr[0] + pr[1]) * c / 2, 'kein Faktor']];
              var s1 = Math.sqrt(pr[0]), s2 = Math.sqrt(pr[1]); if (ganz(s1) && ganz(s2)) k.push([(s1 + s2) * c, 'Klammer zuerst']); }
            else if (t === 3){ var c3 = zufall([2, 3, 4, 5]), b3 = c3 * zufallG(2, 5), a3 = zufallG(5, 30); p = [a3, b3, c3]; w = a3 - b3 / c3;
              term = a3 + ' - ' + b3 + ' \\cdot ' + c3 + '^{-1}'; weg = a3 + ' - ' + b3 + ' \\cdot \\tfrac{1}{' + c3 + '} = ' + a3 + ' - ' + (b3 / c3);
              k = [[a3 + b3 * c3, 'negativer Exponent'], [a3 - b3 * c3, 'Kehrwert'], [Math.round((a3 - b3) / c3 * 1000) / 1000, 'Punkt vor Strich']]; }
            else { var b4 = zufall([2, 3, 4, 5]), c4 = zufallG(2, 6), a4 = b4 * b4 * zufallG(2, 6); p = [a4, b4, c4]; w = a4 / (b4 * b4) * c4;
              term = a4 + ' : ' + b4 + '^2 \\cdot ' + c4; weg = a4 + ' : ' + (b4 * b4) + ' \\cdot ' + c4 + ' = ' + (a4 / (b4 * b4)) + ' \\cdot ' + c4;
              k = [[Math.round(a4 / (b4 * b4 * c4) * 1000) / 1000, 'links nach rechts'], [(a4 / b4) * (a4 / b4) * c4, 'Potenz vor Punkt']]; }
            k = eindeutig(k.map(function(e){ return [zT(e[0]), e[1]]; }), zT(w));
            if (k.length) break;
          }
          return { t: t, p: p, w: w, term: term, weg: weg, k: k, text: 'Berechne \\(' + term + '\\).' }; },
        fehler: function(A){ return A.k.map(function(k){ return [{ w: k[0] }, k[1]]; }); },
        pruefen: function(A, e){
          if (rel(e.w, A.w)) return null;
          for (var i = 0; i < A.k.length; i++) if (Math.abs(e.w - (+A.k[i][0])) < 2e-3){
            var s = A.k[i][1];
            if (s === 'Potenz vor Strich') return 'Potenz vor Strich: Das Quadrat gehört nur zur letzten Zahl, nicht zur ganzen Differenz.';
            if (s === 'kein Faktor') return 'Der Exponent ist kein Faktor: Ein Bruch \\(\\tfrac{1}{n}\\) im Exponenten steht für die \\(n\\)-te Wurzel.';
            if (s === 'Klammer zuerst') return 'Klammer zuerst: Für Summen gibt es kein Potenzgesetz. Rechne die Summe aus, dann die Potenz.';
            if (s === 'negativer Exponent') return 'Ein negativer Exponent macht die Zahl nicht negativ. Wofür steht der Exponent \\(-1\\)?';
            if (s === 'Kehrwert') return 'Der Exponent \\(-1\\) fehlt in deiner Rechnung: Er steht für den Kehrwert.';
            if (s === 'Punkt vor Strich') return 'Punkt vor Strich: Zuerst die Potenz, dann das Produkt, erst am Schluss die Differenz.';
            if (s === 'links nach rechts') return 'Division und Multiplikation stehen auf derselben Stufe: von links nach rechts.';
            return 'Potenz vor Punkt: Der Exponent gehört nur zu der Zahl direkt vor ihm.';
          }
          return 'Reihenfolge: Klammern, dann Potenzen und Wurzeln, dann Punkt, dann Strich. Schreib jeden Schritt auf.'; },
        loesung: function(A){ return A.term + ' = ' + A.weg + ' = ' + zT(A.w); } },

      /* Turm, Klammer, Minus: a^(b^c) und (a^b)^c als eine Potenz (Exponent gefragt), −k^(1/2) und −b^(−n) als Wert.
         Bei Turm und Klammer fällt b = c = 2 weg (2² = 2 · 2). */
      'turm-minus': { felder: ['w'], muster: 'Antwort: {w}',
        schl: function(A){ return 'tm|' + A.f + '|' + A.a + '|' + A.b + '|' + A.c; },
        neu: function(){
          var f = zufallG(1, 4), a, b = 0, c = 0, w, ws, term, text, k;
          if (f <= 2){
            a = zufall(['2', '3', '5', '10', 'a', 'x']);
            do { b = zufallG(2, 4); c = zufallG(2, 3); } while (Math.pow(b, c) === b * c);
            if (f === 1){ w = Math.pow(b, c); term = a + '^{' + b + '^{' + c + '}}'; k = [[String(b * c), 'Turm']]; }
            else { w = b * c; term = '\\left(' + a + '^{' + b + '}\\right)^{' + c + '}'; k = [[String(Math.pow(b, c)), 'Klammer'], [String(b + c), 'addiert']]; }
            ws = String(w); text = 'Schreib \\(' + term + '\\) als eine Potenz \\(' + a + '^{e}\\). Gib den Exponenten \\(e\\) an.';
          } else if (f === 3){
            var r = zufallG(2, 12); a = r * r; w = -r; ws = String(w); term = '-' + a + '^{\\frac{1}{2}}'; k = [[String(r), 'Vorzeichen'], [zT(-a / 2), 'kein Faktor']];
            text = 'Berechne \\(' + term + '\\).';
          } else {
            a = zufall([2, 3, 4, 5, 10]); b = zufallG(1, 3); var N = Math.pow(a, b); w = -1 / N; ws = '-1/' + N; term = '-' + a + '^{-' + b + '}';
            k = [['1/' + N, 'Vorzeichen'], [String(-N), 'Kehrwert'], [String(N), 'Zweierlei']];
            text = 'Berechne \\(' + term + '\\) (als Bruch, z. B. -1/8).';
          }
          return { f: f, a: a, b: b, c: c, w: w, ws: ws, term: term, k: eindeutig(k, ws), text: text }; },
        eingabe: function(A){ return { w: A.ws }; },
        fehler: function(A){ return A.k.map(function(k){ return [{ w: k[0] }, k[1]]; }); },
        pruefen: function(A, e){
          if (rel(e.w, A.w)) return null;
          for (var i = 0; i < A.k.length; i++) if (trifft(e.w, A.k[i][0])){
            var s = A.k[i][1];
            if (s === 'Turm') return 'Ohne Klammer wird ein Turm von oben ausgewertet: Rechne zuerst \\(' + A.b + '^{' + A.c + '}\\).';
            if (s === 'Klammer') return 'Mit Klammer ist es kein Turm: Bei der Potenz einer Potenz werden die Exponenten multipliziert.';
            if (s === 'addiert') return 'Bei der Potenz einer Potenz werden die Exponenten multipliziert, nicht addiert.';
            if (s === 'kein Faktor') return 'Der Exponent \\(\\tfrac{1}{2}\\) ist kein Faktor: Er steht für die Quadratwurzel.';
            if (s === 'Kehrwert') return 'Der negative Exponent fehlt in deiner Rechnung: Er steht für den Kehrwert.';
            if (s === 'Zweierlei') return 'Zweierlei: Der negative Exponent steht für den Kehrwert, und das Minus vor der Potenz bleibt stehen.';
            return A.f === 3 ? 'Vorzeichen: Ohne Klammer gehört das Minus nicht zur Basis. Es bleibt vor der Potenz stehen.' : 'Vorzeichen: Das Minus vor der Potenz bleibt stehen. Der negative Exponent ändert das Vorzeichen nicht.';
          }
          return A.f <= 2 ? 'Turm ohne Klammer: von oben. Mit Klammer: Exponenten multiplizieren.' : 'Rechne zuerst die Potenz aus, dann setz das Minus davor.'; },
        loesung: function(A){
          if (A.f === 1) return A.term + ' = ' + A.a + '^{\\left(' + A.b + '^{' + A.c + '}\\right)} = ' + A.a + '^{' + A.w + '}';
          if (A.f === 2) return A.term + ' = ' + A.a + '^{' + A.b + ' \\cdot ' + A.c + '} = ' + A.a + '^{' + A.w + '}';
          if (A.f === 3) return A.term + ' = -\\sqrt{' + A.a + '} = ' + A.w;
          return A.term + ' = -\\dfrac{1}{' + A.a + '^{' + A.b + '}} = -\\dfrac{1}{' + Math.pow(A.a, A.b) + '}'; } }
    };

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false, zuletzt = [];
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        /* Keine gesperrte Aufgabe und keine der letzten vier nochmals (keine Dublette in einer Serie). */
        for (var v = 0; v < 80 && (gesperrt(T, A) || zuletzt.indexOf(A.text) >= 0); v++) A = T.neu();
        zuletzt.push(A.text); if (zuletzt.length > 4) zuletzt.shift();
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
        var e = {}, leer = false, kaputt = false, komma = false, kurz = '';
        ein.querySelectorAll('input').forEach(function(i){
          var r = zahl(i.value); e[i.dataset.f] = r.wert;
          if (r.leer) leer = true; else if (isNaN(r.wert)) kaputt = true; if (r.komma) komma = true;
          /* Ungekürzter Bruch: richtig, aber mit Hinweis auf die gekürzte Form. */
          var bm = String(i.value).replace(/\u2212/g, '-').replace(/\s+/g, '').match(/^(-?\d+)\/(\d+)$/);
          if (bm && +bm[2] !== 0 && ggT(Math.abs(+bm[1]), +bm[2]) > 1) kurz = ' (Gekürzt: ' + brText(br(+bm[1], +bm[2])) + '.)';
          i.classList.toggle('falsch', !r.leer && isNaN(r.wert)); });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = 'Fülle alle Felder aus.'; return; }
        if (kaputt){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = 'Zahlen wie <code>-3</code>, <code>0.5</code>, <code>1/2</code>.'; return; }
        versuche++;
        var f = T.pruefen(A, e);
        if (f === null){
          serie = versuche === 1 ? serie + 1 : 0; geloest = true;
          rueck.className = 'ue-rueck richtig';
          rueck.innerHTML = '✓ Richtig' + kurz + (komma ? ' (Hier schreibt man den Dezimalpunkt.)' : '') + ' <button type="button" class="ue-weiter">Nächste</button>';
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
