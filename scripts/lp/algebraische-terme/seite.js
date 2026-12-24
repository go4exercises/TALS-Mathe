<script>
/* Leitprogramm Algebraische Terme — Term-Umformer mit Wertprobe (Kapitel 1–5), Flächenmodell (Kapitel 2) mit
   Aufgabenleiste, Übungen mit Rückmeldung. Grundgerüst (Aufgabenleiste, Umformer, Übungen) wie im Leitprogramm
   Lineare Gleichungen (scripts/lp/lineare-gleichungen/seite.js); neu ist der Termkern: Eingaben wie
   «3x^2 - 2x + 1», «2x(x + 3)(x - 3)» werden gelesen, exakt als Quotient zweier Polynome verglichen und in ihrer
   Form geprüft (ausmultipliziert, vollständig faktorisiert, gekürzt) — Idee wie im Termtrainer
   (werkzeuge/termtrainer.html), hier eigenständig und knapp.
   Notation wie auf der Themenseite 1.3: Definitionsmenge D = ℝ \ {…} mit Strichpunkt, Dezimalpunkt.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = der Term (im Flächenmodell: a) · orange = die Regel, der
   Schritt (im Flächenmodell: b) · grün = Ergebnis (im Flächenmodell: die gemischten Rechtecke 2ab) · rot = Fehler. */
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
  function setzen(e){ if (window.MathJax && MathJax.typesetPromise) MathJax.typesetPromise([e]).catch(function(){}); }
  function gl(a, b){ return Math.abs(a - b) < 1e-9; }
  function ggT(a, b){ a = Math.abs(a); b = Math.abs(b); while (b){ var t = a % b; a = b; b = t; } return a; }

  /* ---------- Zahlen und Mengen lesen (für die Definitionsmenge) ---------- */
  function zahl(s){
    s = String(s).trim().replace(/\u2212/g, '-').replace(/\s+/g, '').replace(/^\+/, '');
    if (!s) return { wert: NaN, leer: true };
    var m = s.match(/^(-?\d+)\/(-?\d+)$/);
    if (m) return { wert: parseInt(m[1], 10) / parseInt(m[2], 10) };
    return { wert: /^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN };
  }
  function menge(s){
    var t = String(s).trim().replace(/\u2212/g, '-');
    if (!t) return { leer: true };
    t = t.replace(/^\{/, '').replace(/\}$/, '').trim();
    if (!t || /^(leer|keine)$/i.test(t)) return { werte: [] };
    if (/^[a-z]\w*\s*=/i.test(t)) return { kaputt: true };
    t = t.replace(/-\s+(?=[\d.])/g, '-');
    var teile = t.split(/;|,\s+|\||\s+/), w = [];
    for (var i = 0; i < teile.length; i++){
      if (!teile[i].trim()) continue;
      var r = zahl(teile[i]); if (isNaN(r.wert)) return { kaputt: true };
      if (!w.some(function(v){ return gl(v, r.wert); })) w.push(r.wert);
    }
    return { werte: w };
  }
  function mengeGleich(e, soll){
    if (e.werte.length !== soll.length) return false;
    return soll.every(function(v){ return e.werte.some(function(w){ return gl(v, w); }); });
  }
  function tz(n){ return n < 0 ? '-' + Math.abs(n) : String(n); }
  function dTex(liste){ return 'D = \\mathbb{R} \\setminus \\{' + liste.slice().sort(function(a, b){ return a - b; }).map(tz).join(';\\ ') + '\\}'; }
  function dText(liste){ return liste.slice().sort(function(a, b){ return a - b; }).join('; '); }

  /* ---------- Termkern ----------
     Polynome als Objekt Monom → ganzzahliger Koeffizient («a2,x1» für a²x, «» für die Zahl). Ein Term hat den
     Wert { z, n }: Zählerpolynom durch Nennerpolynom. Zwei Terme sind gleichwertig, wenn z₁·n₂ = z₂·n₁. */
  function pAdd(a, b, s){
    var r = {}, k; s = s || 1;
    for (k in a) r[k] = a[k];
    for (k in b){ r[k] = (r[k] || 0) + s * b[k]; if (r[k] === 0) delete r[k]; }
    return r;
  }
  function kMul(k1, k2){
    var m = {};
    (k1 ? k1.split(',') : []).concat(k2 ? k2.split(',') : []).forEach(function(t){ m[t[0]] = (m[t[0]] || 0) + (+t.slice(1)); });
    return Object.keys(m).sort().map(function(v){ return v + m[v]; }).join(',');
  }
  function pMul(a, b){
    var r = {};
    for (var i in a) for (var j in b){ var k = kMul(i, j); r[k] = (r[k] || 0) + a[i] * b[j]; if (r[k] === 0) delete r[k]; }
    return r;
  }
  function pNull(a){ return Object.keys(a).length === 0; }
  function pGleich(a, b){ return pNull(pAdd(a, b, -1)); }
  function pKonst(a){ for (var k in a) if (k) return false; return true; }
  function pInhalt(a){ var g = 0; for (var k in a) g = ggT(g, a[k]); return g; }
  var EINS = { '': 1 };
  function wert(k){
    var a, b, i, r;
    switch (k.t){
      case 'num': return { z: k.v ? { '': k.v } : {}, n: EINS };
      case 'var': r = {}; r[k.n + '1'] = 1; return { z: r, n: EINS };
      case 'par': return wert(k.a);
      case 'neg': a = wert(k.a); return { z: pAdd({}, a.z, -1), n: a.n };
      case 'pow': a = wert(k.a); r = { z: EINS, n: EINS };
        for (i = 0; i < k.n; i++) r = { z: pMul(r.z, a.z), n: pMul(r.n, a.n) };
        return r;
    }
    a = wert(k.a); b = wert(k.b);
    if (k.t === 'mul') return { z: pMul(a.z, b.z), n: pMul(a.n, b.n) };
    if (k.t === 'div'){ if (pNull(b.z)) throw new Error('durch0'); return { z: pMul(a.z, b.n), n: pMul(a.n, b.z) }; }
    return { z: pAdd(pMul(a.z, b.n), pMul(b.z, a.n), k.t === 'add' ? 1 : -1), n: pMul(a.n, b.n) };
  }
  function gleich(u, v){ return pGleich(pMul(u.z, v.n), pMul(v.z, u.n)); }
  var UNLESBAR = 'Diese Eingabe kann ich nicht lesen. Schreib zum Beispiel <code>3x^2 - 2x + 1</code> oder <code>2(x + 3)(x - 3)</code>.';
  /* Termtext → { baum, w } oder { leer } oder { fehler }. Punktrechnung und Bruchstrich von links nach rechts;
     «2x/(x^2 - 4)» ist darum (2x)/(x² − 4). «:» ist die Division als Rechenzeichen (bleibt im Formelsatz ein Doppelpunkt). */
  function lies(s){
    var t = String(s).replace(/[\u2212\u2013]/g, '-').replace(/[·×⋅]/g, '*').replace(/²/g, '^2').replace(/³/g, '^3')
      .replace(/\[/g, '(').replace(/\]/g, ')').replace(/\s+/g, '').toLowerCase();
    if (!t) return { leer: true };
    if (/[.,]/.test(t)) return { fehler: 'Schreib Brüche mit Schrägstrich, zum Beispiel <code>1/2</code>, nicht als Dezimalzahl.' };
    var i = 0;
    function halt(m){ throw new Error(m); }
    function expr(){
      var a;
      if (t[i] === '-'){ i++; a = { t: 'neg', a: term() }; } else { if (t[i] === '+') i++; a = term(); }
      while (t[i] === '+' || t[i] === '-'){ var o = t[i++]; a = { t: o === '+' ? 'add' : 'sub', a: a, b: term() }; }
      return a;
    }
    function term(){
      var a = faktor();
      for (;;){
        var c = t[i];
        if (c === '*'){ i++; a = { t: 'mul', a: a, b: faktor() }; }
        else if (c === '/' || c === ':'){ i++; a = { t: 'div', a: a, b: faktor(), kol: c === ':' }; }
        else if (c !== undefined && /[a-z0-9(]/.test(c)) a = { t: 'mul', a: a, b: faktor(), imp: true };
        else return a;
      }
    }
    function faktor(){
      var b = basis();
      if (t[i] === '^'){ i++; var m = /^\d+/.exec(t.slice(i)); if (!m || +m[0] > 6) halt('hoch'); i += m[0].length; b = { t: 'pow', a: b, n: +m[0] }; }
      return b;
    }
    function basis(){
      var c = t[i];
      if (c === '('){ i++; var a = expr(); if (t[i] !== ')') halt('klammer'); i++; return { t: 'par', a: a }; }
      var m = /^\d+/.exec(t.slice(i));
      if (m){ i += m[0].length; return { t: 'num', v: +m[0] }; }
      if (c !== undefined && /[a-z]/.test(c)){ i++; return { t: 'var', n: c }; }
      halt('zeichen');
    }
    try { var b = expr(); if (i < t.length) halt('rest'); return { baum: b, w: wert(b) }; }
    catch (e){ return { fehler: e.message === 'durch0' ? 'Durch null kann man nicht teilen.' : UNLESBAR }; }
  }
  /* Termtext → LaTeX, so wie er dasteht (nichts wird vereinfacht). */
  function istBruch(k){ return k.t === 'div' && !k.kol; }
  function bruchig(k){ return istBruch(k) || (k.t === 'par' && istBruch(k.a)); }
  function ohnePar(k){ return k.t === 'par' ? k.a : k; }
  function texB(k){
    switch (k.t){
      case 'num': return String(k.v);
      case 'var': return k.n;
      case 'par': return istBruch(k.a) ? texB(k.a) : '(' + texB(k.a) + ')';
      case 'neg': return '-' + texB(k.a);
      case 'pow': return (bruchig(k.a) ? '\\left(' + texB(ohnePar(k.a)) + '\\right)' : texB(k.a)) + '^{' + k.n + '}';
      case 'add': return texB(k.a) + ' + ' + texB(k.b);
      case 'sub': return texB(k.a) + ' - ' + texB(k.b);
      case 'div':
        if (k.kol) return texB(k.a) + ' : ' + texB(k.b);
        return '\\dfrac{' + texB(ohnePar(k.a)) + '}{' + texB(ohnePar(k.b)) + '}';
    }
    var l = texB(k.a), r = texB(k.b);
    var punkt = !k.imp || (/\d$/.test(l) && /^\d/.test(r)) || bruchig(k.a) || bruchig(k.b) || (k.a.t === 'mul' && bruchig(k.a.b));
    return l + (punkt ? ' \\cdot ' : '') + r;
  }
  function tx(s){ var L = lies(s); if (!L.baum) throw new Error('Term unlesbar: ' + s); return texB(L.baum); }
  function mx(s){ return '\\(' + tx(s) + '\\)'; }
  /* Formprüfung am Baum */
  function summanden(k, aus){
    if (k.t === 'add' || k.t === 'sub'){ summanden(k.a, aus); summanden(k.b, aus); }
    else if (k.t === 'neg') summanden(k.a, aus);
    else aus.push(k);
    return aus;
  }
  function hatKlammerSumme(k){
    if (k.t === 'par' && (k.a.t === 'add' || k.a.t === 'sub')) return true;
    return !!((k.a && hatKlammerSumme(k.a)) || (k.b && hatKlammerSumme(k.b)));
  }
  /* Ein Summand ist ausgerechnet, wenn er höchstens eine Zahl und jede Variable höchstens einmal enthält (als x oder
     x^n). Erlaubt ist ein gekürzter Zahlbruch als Koeffizient («x/2», «3x/4»). Nicht erlaubt: «2·4», «3x·3x»,
     «(3x)^2», «5^2», «22x/2» — das ist noch auszurechnen. */
  function monomFertig(k){
    var zahlen = [], nenner = [], vars = {}, ok = true;
    (function geh(q, unten){
      if (q.t === 'mul'){ geh(q.a, unten); geh(q.b, unten); }
      else if (q.t === 'par' || q.t === 'neg') geh(q.a, unten);
      else if (q.t === 'num') (unten ? nenner : zahlen).push(q.v);
      else if (q.t === 'var' || (q.t === 'pow' && q.a.t === 'var')){
        var v = q.t === 'var' ? q.n : q.a.n;
        if (unten || vars[v]) ok = false;
        vars[v] = 1;
      }
      else if (q.t === 'div' && !unten){ geh(q.a, false); geh(q.b, true); }
      else ok = false;
    })(k, false);
    if (!ok || zahlen.length > 1 || nenner.length > 1) return false;
    if (nenner.length && (nenner[0] < 2 || ggT(zahlen.length ? zahlen[0] : 1, nenner[0]) !== 1)) return false;
    return true;
  }
  function summenformK(k){
    while (k.t === 'par') k = k.a;                       // eine Klammer um den ganzen Term stört nicht
    if (hatKlammerSumme(k)) return 'Gleichwertig, aber es stehen noch Klammern da. Löse sie auf.';
    var gl_ = summanden(k, []), w = wert(k);
    if (!gl_.every(monomFertig)) return 'Gleichwertig, aber noch nicht ausgerechnet: Rechne die Produkte und Potenzen aus.';
    if (gl_.length > (Object.keys(w.z).length || 1)) return 'Gleichwertig, aber noch nicht zusammengefasst: Es stehen noch gleichartige Glieder da.';
    return null;
  }
  function summenform(L){ return summenformK(L.baum); }
  /* Zähler oder Nenner eines Ergebnisbruchs: eine zusammengefasste Summe oder ein Produkt aus solchen Summen. */
  function teilFertig(k){
    while (k.t === 'par') k = k.a;
    if (k.t === 'add' || k.t === 'sub') return summenformK(k) === null;
    return faktoren(k, []).every(function(q){ return summenformK(q) === null; });
  }
  function faktoren(k, aus){
    if (k.t === 'mul'){ faktoren(k.a, aus); faktoren(k.b, aus); }
    else if (k.t === 'par') faktoren(k.a, aus);
    else if (k.t === 'pow'){ for (var i = 0; i < k.n; i++) faktoren(k.a, aus); }
    else if (k.t === 'neg'){ aus.push({ t: 'num', v: -1 }); faktoren(k.a, aus); }
    else aus.push(k);
    return aus;
  }
  function nichtKonst(L){ return faktoren(L.baum, []).filter(function(q){ return !pKonst(wert(q).z); }).length; }
  function produktform(L, S){
    var f = faktoren(L.baum, []), soll = nichtKonst(S), anz = 0, zahlDrin = false;
    f.forEach(function(q){ var w = wert(q); if (!pKonst(w.z)){ anz++; if (Object.keys(w.z).length > 1 && pInhalt(w.z) > 1) zahlDrin = true; } });
    if (f.length === 1 && faktoren(S.baum, []).length > 1) return 'Gleichwertig, aber das ist noch eine Summe. Gesucht ist ein Produkt.';
    if (f.some(function(q){ return !pGleich(wert(q).n, EINS); })) return 'Gleichwertig, aber in einer Klammer steht ein Bruch. Klammere so aus, dass in der Klammer nur ganze Zahlen stehen.';
    if (anz < soll) return 'Gleichwertig, aber noch nicht vollständig zerlegt: Ein Faktor lässt sich weiter zerlegen.';
    if (zahlDrin) return 'Gleichwertig, aber in einer Klammer steckt noch ein gemeinsamer Zahlfaktor. Klammere ihn aus.';
    return null;
  }
  /* Zahlenwert eines Terms für die Wertprobe: exakter Bruch [p, q] oder null (nicht definiert). */
  function rat(p, q){ if (q < 0){ p = -p; q = -q; } var g = ggT(p, q) || 1; return [p / g, q / g]; }
  function num(k, env){
    var a, b;
    switch (k.t){
      case 'num': return [k.v, 1];
      case 'var': return [env[k.n], 1];
      case 'par': return num(k.a, env);
      case 'neg': a = num(k.a, env); return a && [-a[0], a[1]];
      case 'pow': a = num(k.a, env); return a && rat(Math.pow(a[0], k.n), Math.pow(a[1], k.n));
    }
    a = num(k.a, env); b = num(k.b, env);
    if (!a || !b) return null;
    if (k.t === 'mul') return rat(a[0] * b[0], a[1] * b[1]);
    if (k.t === 'div') return b[0] === 0 ? null : rat(a[0] * b[1], a[1] * b[0]);
    return rat(a[0] * b[1] + (k.t === 'add' ? 1 : -1) * b[0] * a[1], a[1] * b[1]);
  }
  function ratText(r){ return r === null ? 'nicht definiert' : r[1] === 1 ? z(r[0]) : (r[0] < 0 ? '−' : '') + Math.abs(r[0]) + '/' + r[1]; }
  function variablen(k, aus){ if (k.t === 'var'){ if (aus.indexOf(k.n) < 0) aus.push(k.n); } if (k.a) variablen(k.a, aus); if (k.b) variablen(k.b, aus); return aus.sort(); }

  /* ---------- Aufgabenleiste (wie in den anderen Leitprogrammen) ----------
     Eine Aufgabe nach der anderen; ✓ sobald der Zustand stimmt. «überspringen» geht immer. */
  function Leiste(fig, aufgaben, sim){
    var box = fig.querySelector('.leiste'); if (!box) return function(){};
    var n = aufgaben.length, i = 0, erledigt = {};
    box.innerHTML = '<span class="ls-nr"></span><span class="ls-text"></span><span class="ls-ok" aria-live="polite"></span><button type="button" class="ls-weiter"></button><button type="button" class="ls-neu" hidden>von vorn</button>';
    var nr = box.querySelector('.ls-nr'), tx_ = box.querySelector('.ls-text'), ok = box.querySelector('.ls-ok'),
        bt = box.querySelector('.ls-weiter'), bv = box.querySelector('.ls-neu');
    function anzahl(){ var k = 0; for (var j = 0; j < n; j++) if (erledigt[j]) k++; return k; }
    function offen(ab){ for (var j = ab; j < n; j++) if (!erledigt[j]) return j; return n; }
    function zeigen(){
      if (i >= n){
        var k = anzahl();
        ok.textContent = ''; box.classList.remove('geloest');
        if (k === n){ nr.textContent = '✓'; tx_.innerHTML = 'Alle ' + n + ' Aufgaben gelöst — weiter mit ' + (sim.danach || 'dem Kontrollclip') + '.'; bt.textContent = 'nochmals'; bv.hidden = true; box.classList.add('fertig'); }
        else { nr.textContent = k + '/' + n; tx_.innerHTML = k + ' von ' + n + ' gelöst, ' + (n - k) + ' übersprungen.'; bt.textContent = 'zu den offenen ▶'; bv.hidden = false; box.classList.remove('fertig'); }
        if (sim.ende) sim.ende();
        return;
      }
      box.classList.remove('fertig'); bv.hidden = true;
      nr.textContent = (i + 1) + '/' + n; tx_.innerHTML = aufgaben[i].text; setzen(tx_);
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

  /* ---------- Term-Umformer: jeden Schritt selbst wählen ----------
     Wie der Umformer der Gleichungs-Leitprogramme (HOWTO-leitprogramme §8d), aber für Terme: Eine Aufgabe ist ein
     kleiner Graph von Knoten
       { t: 'Termtext der Zeile' (fehlt bei reinen Eingabeknoten), frage: 'Text über den Knöpfen',
         w: [[Knopftext, Ziel | '!Fehler' | '?Umweg', Regel (steht orange neben der Zeile), Hinweis], …]
         feld: { muster, pruef(e) → null | Meldung ('~…' = grauer Hinweis), beispiel: { Feld: richtige Eingabe }, nach, op }
         L: 'T' — Endknoten: Der Term ist fertig umgeformt. }
     Wer an einem Endknoten ankommt, ist fertig (die Leiste zeigt ✓). Das Feld L hält die Schnittstelle des
     Prüfwerkzeugs .claude/tools/pruef-umformer.mjs ein (Endknoten = Knoten mit L).
     Wertprobe: Der Regler setzt eine Zahl ein. Ausgangsterm und letzte Zeile müssen denselben Wert haben —
     ausser dort, wo der Ausgangsterm nicht definiert ist (Bruchterme). */
  function Umformer(fig){
    var verl = fig.querySelector('.uf-verlauf'), frage = fig.querySelector('.uf-frage'), wahl = fig.querySelector('.uf-wahl'),
        rueck = fig.querySelector('.uf-rueck'), zur = fig.querySelector('.uf-zurueck'), regler = fig.querySelector('input[type=range]'),
        rName = fig.querySelector('.sl-grp .var'), rWert = fig.querySelector('.sl-val'), probe = fig.querySelector('.uf-wert');
    var A = null, pfad = [], ops = [], fertig = false, pruefen = function(){};
    function knoten(id){ return A.k[id]; }
    function meldung(cls, html){ rueck.className = 'uf-rueck ' + cls; rueck.innerHTML = html; setzen(rueck); }
    function letzterTerm(){ for (var j = pfad.length - 1; j >= 0; j--) if (knoten(pfad[j]).t) return knoten(pfad[j]).t; return null; }
    function wertprobe(){
      if (!A){ probe.textContent = ''; return; }
      // Bruchterme: Solange die Definitionsmenge gefragt und noch nicht bestimmt ist, bleibt die Wertprobe zu —
      // sonst liest man D am Regler ab, statt den Nenner zu faktorisieren (HOWTO §15: Die Live-Zeile verrät keine Antwort).
      var dFrage = false, dFertig = false, id_;
      for (id_ in A.k) if (A.k[id_].feld && A.k[id_].feld.istD) dFrage = true;
      for (var q_ = 0; q_ < pfad.length - 1; q_++) if (knoten(pfad[q_]).feld && knoten(pfad[q_]).feld.istD) dFertig = true;
      regler.disabled = dFrage && !dFertig;
      if (regler.disabled){
        probe.innerHTML = 'Wertprobe: Bestimme zuerst die Definitionsmenge. Danach prüfst du sie hier mit dem Regler.';
        rWert.textContent = '–'; return;
      }
      var start = lies(knoten(pfad[0]).t).baum, vars = variablen(start, []), env = {}, fest = [];
      vars.forEach(function(v, j){ env[v] = j === 0 ? +regler.value : j + 2; if (j) fest.push(v + ' = ' + (j + 2)); });
      rName.textContent = vars[0]; rWert.textContent = z(+regler.value);
      var w0 = num(start, env), w1 = num(lies(letzterTerm()).baum, env);
      var gleichW = w0 !== null && w1 !== null && w0[0] === w1[0] && w0[1] === w1[1];
      probe.innerHTML = 'Wertprobe mit <span class="tx-blau">' + vars[0] + ' = ' + z(+regler.value) + '</span>' + (fest.length ? ' (' + fest.join(', ') + ')' : '') +
        ': Ausgangsterm <b>' + ratText(w0) + '</b>; letzte Zeile <b>' + ratText(w1) + '</b>' +
        (w0 === null ? ' — hier ist der Ausgangsterm nicht definiert: Diese Zahl gehört nicht zu \\(D\\).' : gleichW ? ' — gleicher Wert ✓' : '');
      setzen(probe);
    }
    function zeichnen(){
      if (!A){ verl.innerHTML = ''; frage.innerHTML = ''; wahl.innerHTML = ''; probe.textContent = ''; return; }
      var html = '', erste = true;
      pfad.forEach(function(id, j){
        var K = knoten(id); if (!K.t) return;
        html += '<div class="uf-zeile"><span class="uf-gl">\\(' + (erste ? '' : '= ') + tx(K.t) + '\\)</span><span class="uf-op">' + (ops[j] ? ops[j] : '') + '</span></div>';
        erste = false;
      });
      verl.innerHTML = html;
      var K = knoten(pfad[pfad.length - 1]);
      zur.disabled = pfad.length < 2 || fertig;
      if (fertig){
        frage.innerHTML = '';
        wahl.innerHTML = '<div class="uf-loesung">\\(' + tx(knoten(pfad[0]).t) + ' = ' + tx(K.t) + '\\)' + (A.D ? ' &nbsp; mit \\(' + dTex(A.D) + '\\)' : '') + '</div>';
      } else if (K.w){
        frage.innerHTML = K.frage || 'Wähle den nächsten Schritt:';
        wahl.innerHTML = K.w.map(function(o, j){ return '<button type="button" class="uf-knopf" data-j="' + j + '">' + o[0] + '</button>'; }).join('');
        wahl.querySelectorAll('.uf-knopf').forEach(function(b){ b.addEventListener('click', function(){ waehle(+b.dataset.j); }); });
      } else if (K.feld){
        frage.innerHTML = K.frage || 'Schreib die nächste Zeile:';
        wahl.innerHTML = '<span class="uf-feld">' + K.feld.muster.replace(/«(\w+)»/g, function(m, f){
          return '<input type="text" inputmode="text" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="' + (K.feld.namen && K.feld.namen[f] || 'Eingabe') + '" data-f="' + f + '"' + (K.feld.schmal ? ' class="uf-schmal"' : '') + '>'; })
          + '</span><button type="button" class="uf-pruefen">Prüfen</button>';
        wahl.querySelector('.uf-pruefen').addEventListener('click', feldPruefen);
        wahl.querySelectorAll('input').forEach(function(i){ i.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') feldPruefen(); }); });
      }
      setzen(verl); setzen(frage); setzen(wahl);
      wertprobe();
    }
    function weiter(ziel, op, hinweis){
      ops[pfad.length - 1] = op || '';
      pfad.push(ziel); ops.push('');
      if (knoten(ziel).L != null) fertig = true;
      if (fertig) meldung('richtig', '✓ Fertig' + (hinweis ? ' — ' + hinweis : '.'));
      else if (hinweis) meldung('hinweis', hinweis); else { rueck.className = 'uf-rueck'; rueck.innerHTML = ''; }
      zeichnen();
      if (fertig) pruefen();
    }
    function waehle(j){
      var o = knoten(pfad[pfad.length - 1]).w[j];
      if (typeof o[1] === 'string' && o[1].charAt(0) === '!') return meldung('falsch', o[1].slice(1));
      if (typeof o[1] === 'string' && o[1].charAt(0) === '?') return meldung('hinweis', o[1].slice(1));
      weiter(o[1], o[2], o[3]);
    }
    function feldPruefen(){
      var F = knoten(pfad[pfad.length - 1]).feld, e = {}, leer = false;
      wahl.querySelectorAll('input').forEach(function(i){ e[i.dataset.f] = i.value; if (!i.value.trim()) leer = true; });
      if (leer) return meldung('hinweis', 'Fülle alle Felder aus.');
      var f = F.pruef(e);
      if (f === null) return weiter(F.nach, F.op, F.richtig);
      if (f.charAt(0) === '~') return meldung('hinweis', f.slice(1));
      meldung('falsch', f);
    }
    zur.addEventListener('click', function(){ if (pfad.length > 1 && !fertig){ pfad.pop(); ops.pop(); ops[pfad.length - 1] = ''; rueck.className = 'uf-rueck'; rueck.innerHTML = ''; zeichnen(); } });
    regler.addEventListener('input', wertprobe);
    return {
      laden: function(a){ A = a; pfad = [a.start || 'a']; ops = ['']; fertig = false; rueck.className = 'uf-rueck'; rueck.innerHTML = ''; zeichnen(); },
      leeren: function(){ A = null; pfad = []; ops = []; fertig = false; rueck.className = 'uf-rueck'; rueck.innerHTML = ''; zeichnen(); },
      zustand: function(){ return { fertig: fertig, aufgabe: A }; },
      knoten: function(){ return pfad[pfad.length - 1]; },
      setPruefen: function(f){ pruefen = f; }
    };
  }
  function umformerSim(id, aufgaben){
    var fig = document.getElementById(id); if (!fig) return;
    var U = Umformer(fig);
    fig.__aufgaben = aufgaben; fig.__U = U;      // Testhaken (.claude/tools/pruef-umformer.mjs)
    var sim = { zustand: U.zustand, aufraeumen: function(){}, ende: U.leeren };
    var pr = Leiste(fig, aufgaben.map(function(a){
      return { text: a.text, setup: function(){ U.laden(a); }, ok: function(s){ return s.fertig && s.aufgabe === a; } }; }), sim);
    U.setPruefen(pr);
  }
  /* Felder des Umformers.
     TF: ein Term, exakt verglichen; form 'summe' (ausmultipliziert und zusammengefasst), 'produkt' (vollständig
     faktorisiert) oder 'frei'. o.fehler = [[Termtext, Meldung], …] für typische falsche Ergebnisse. */
  function TF(soll, form, nach, o){
    o = o || {};
    var S = lies(soll);
    return { muster: o.muster || '\\(=\\) «t»', beispiel: { t: soll }, nach: nach, op: o.op, richtig: o.richtig, namen: { t: 'Term' },
      pruef: function(e){
        var E = lies(e.t);
        if (E.leer) return '~Gib einen Term ein.';
        if (E.fehler) return '~' + E.fehler;
        if (!gleich(E.w, S.w)){
          for (var q = 0; o.fehler && q < o.fehler.length; q++) if (gleich(E.w, lies(o.fehler[q][0]).w)) return o.fehler[q][1];
          return o.tipp || 'Noch nicht gleichwertig: Die Wertprobe ergäbe verschiedene Werte. Rechne Glied für Glied nach.';
        }
        return form === 'summe' ? summenform(E) : form === 'produkt' ? produktform(E, S) : null;
      } };
  }
  /* BF: ein Bruch in zwei Feldern (Zähler, Nenner), gleichwertig und vollständig gekürzt. */
  function bruchPruefen(ez, en, Z, N, fehler, tipp){
    var z_ = lies(ez), n_ = lies(en);
    if (z_.leer || n_.leer) return '~Fülle Zähler und Nenner aus.';
    if (z_.fehler || n_.fehler) return '~' + (z_.fehler || n_.fehler);
    if (pNull(n_.w.z)) return '~Der Nenner darf nicht null sein.';
    var E = lies('(' + ez + ')/(' + en + ')'), S = lies('(' + Z + ')/(' + N + ')'), zs = lies(Z).w.z;
    if (!gleich(E.w, S.w)){
      for (var q = 0; fehler && q < fehler.length; q++) if (gleich(E.w, lies('(' + fehler[q][0] + ')/(' + fehler[q][1] + ')').w)) return fehler[q][2];
      return tipp || 'Noch nicht gleichwertig. Rechne Zähler und Nenner einzeln nach.';
    }
    if (!pKonst(z_.w.n) || !pKonst(n_.w.n)) return 'Schreib Zähler und Nenner ohne weitere Bruchstriche.';
    if (!teilFertig(z_.baum)) return 'Gleichwertig, aber der Zähler ist noch nicht ausmultipliziert und zusammengefasst.';
    if (!teilFertig(n_.baum)) return 'Gleichwertig, aber der Nenner ist noch nicht ausgerechnet: Schreib ihn als Produkt oder ausmultipliziert, ohne offene Rechnungen.';
    if (!(pGleich(z_.w.z, zs) || pGleich(z_.w.z, pAdd({}, zs, -1)))) return 'Gleichwertig, aber noch nicht vollständig gekürzt: Zähler und Nenner haben noch einen gemeinsamen Faktor.';
    return null;
  }
  function BF(Z, N, nach, o){
    o = o || {};
    return { muster: '\\(=\\) Zähler «z» &nbsp;durch Nenner «n»', beispiel: { z: Z, n: N }, nach: nach, op: o.op, richtig: o.richtig, namen: { z: 'Zähler', n: 'Nenner' },
      pruef: function(e){ return bruchPruefen(e.z, e.n, Z, N, o.fehler, o.tipp); } };
  }
  /* DF: die ausgeschlossenen Stellen der Definitionsmenge. */
  function DF(soll, nach, o){
    o = o || {};
    return { istD: true, muster: '\\(D = \\mathbb{R} \\setminus\\) { «d» }', beispiel: { d: dText(soll) }, nach: nach, op: o.op, richtig: o.richtig, namen: { d: 'ausgeschlossene Zahlen' },
      pruef: function(e){
        var m = menge(e.d);
        if (m.leer || m.kaputt) return '~Gib die ausgeschlossenen Zahlen mit Strichpunkt getrennt ein, zum Beispiel <code>-3; 0</code>.';
        if (mengeGleich(m, soll)) return null;
        if (mengeGleich(m, soll.map(function(v){ return -v; }))) return 'Vorzeichen: Ein Faktor \\(x + a\\) wird null bei \\(x = -a\\), nicht bei \\(a\\). Setz jeden Faktor gleich null und löse nach \\(x\\) auf.';
        if (m.werte.length < soll.length && m.werte.every(function(w){ return soll.some(function(v){ return gl(v, w); }); })) return 'Es fehlt eine Zahl: Jeder Faktor, durch den geteilt wird, kann null werden — auch einer, der sich später wegkürzt.';
        return o.tipp || 'Setz jeden Faktor des Nenners gleich null. Diese Zahlen sind ausgeschlossen.';
      } };
  }
  /* ZF: zwei Zahlen ohne Reihenfolge (Zweiklammersatz). */
  function ZF(r, s, summe, produkt, nach){
    return { muster: 'Die beiden Zahlen: «r» und «s»', beispiel: { r: r, s: s }, nach: nach, schmal: true, namen: { r: 'erste Zahl', s: 'zweite Zahl' },
      pruef: function(e){
        var a = zahl(e.r).wert, b = zahl(e.s).wert;
        if (isNaN(a) || isNaN(b)) return '~Gib zwei ganze Zahlen ein, zum Beispiel <code>-4</code> und <code>3</code>.';
        if ((a === r && b === s) || (a === s && b === r)) return null;
        if (a * b === produkt && a + b === -summe) return 'Das Produkt stimmt, aber die Summe ist \\(' + tz(a + b) + '\\) statt \\(' + tz(summe) + '\\): Kehr beide Vorzeichen.';
        if (a + b === summe) return 'Die Summe stimmt, aber das Produkt ist \\(' + tz(a * b) + '\\) statt \\(' + tz(produkt) + '\\).';
        if (a * b === produkt) return 'Das Produkt stimmt, aber die Summe ist \\(' + tz(a + b) + '\\) statt \\(' + tz(summe) + '\\). Probier ein anderes Teilerpaar.';
        return 'Gesucht: Summe \\(' + tz(summe) + '\\) und Produkt \\(' + tz(produkt) + '\\). Geh die Teilerpaare von \\(' + tz(produkt) + '\\) durch.';
      } };
  }
  var R = { ord: 'ordnen', zus: 'zusammenfassen', plus: 'Plusklammer', minus: 'Minusklammer', dist: 'Faktor mal jedes Glied', jmj: 'jedes mit jedem',
    b1: '1. binomische Formel', b2: '2. binomische Formel', b3: '3. binomische Formel', aus: 'ausklammern', zks: 'Zweiklammersatz',
    fakt: 'faktorisieren', kuerz: 'kürzen', kehr: 'mal Kehrwert', erw: 'erweitern', ein: 'auf einen Bruchstrich' };
  var NUR_GLEICHARTIG = '!Nur gleichartige Glieder lassen sich zusammenfassen: gleiche Variable, gleicher Exponent. ';

  /* ---------- Kapitel 1: Zusammenfassen und Klammern auflösen ----------
     Die Terme sind nicht die Beispiele aus den Clips (5x + 3 − 2x + 7, 9 − (4x − 6), 3(2x − 5)). */
  umformerSim('sim1', [
    { text: 'Vereinfache \\(7x + 4 - 3x + 9\\).', k: {
      a: { t: '7x+4-3x+9', w: [['gleichartige Glieder nebeneinanderstellen', 'b', R.ord],
        ['\\(7x + 4 = 11x\\) rechnen', NUR_GLEICHARTIG + '\\(7x\\) und \\(4\\) sind nicht gleichartig. Probe mit \\(x = 2\\): \\(7 \\cdot 2 + 4 = 18\\), aber \\(11 \\cdot 2 = 22\\).'],
        ['alle Zahlen addieren: \\(7 + 4 - 3 + 9 = 17\\), also \\(17x\\)', NUR_GLEICHARTIG + 'Die Zahlen \\(4\\) und \\(9\\) haben kein \\(x\\).']] },
      b: { t: '7x-3x+4+9', feld: TF('4x+13', 'summe', 'c', { op: R.zus, fehler: [['10x+13', 'Vorzeichen: Vor \\(3x\\) steht ein Minus, \\(7x - 3x = 4x\\).'], ['4x+5', 'Vorzeichen: \\(+4 + 9 = 13\\).']] }) },
      c: { t: '4x+13', L: 'T' } } },
    { text: 'Vereinfache \\(3a^2 + 5a - a^2 + 2a - 6\\).', k: {
      a: { t: '3a^2+5a-a^2+2a-6', w: [['nach Potenzen ordnen: \\(a^2\\)-Glieder, \\(a\\)-Glieder, Zahl', 'b', R.ord],
        ['\\(3a^2 + 5a = 8a^3\\) rechnen', NUR_GLEICHARTIG + '\\(a^2\\) und \\(a\\) sind verschiedene Glieder — wie Quadratmeter und Meter.'],
        ['\\(5a + 2a = 7a^2\\) rechnen', '!Beim Addieren bleibt die Variable, wie sie ist: \\(5a + 2a = 7a\\). Exponenten ändern sich nur beim Multiplizieren.']] },
      b: { t: '3a^2-a^2+5a+2a-6', feld: TF('2a^2+7a-6', 'summe', 'c', { op: R.zus, fehler: [['3a^2+7a-6', '\\(-a^2\\) heisst \\(-1 \\cdot a^2\\): \\(3a^2 - a^2 = 2a^2\\).'], ['4a^2+7a-6', 'Vorzeichen: Vor \\(a^2\\) steht ein Minus.']] }) },
      c: { t: '2a^2+7a-6', L: 'T' } } },
    { text: 'Löse die Klammer auf und vereinfache: \\(8 - (3x - 5)\\).', k: {
      a: { t: '8-(3x-5)', w: [['Minusklammer: Klammer weg, jedes Vorzeichen darin kehren', 'b', R.minus],
        ['Klammer weglassen: \\(8 - 3x - 5\\)', '!Das Minus gilt für die ganze Klammer, also auch für \\(-5\\): Aus \\(-5\\) wird \\(+5\\). Probe mit \\(x = 1\\): \\(8 - (3 - 5) = 10\\), aber \\(8 - 3 - 5 = 0\\).'],
        ['zuerst \\(8 - 3x = 5x\\) rechnen', '!Die Klammer geht vor, und \\(8\\) und \\(3x\\) sind nicht gleichartig.']] },
      b: { t: '8-3x+5', feld: TF('13-3x', 'summe', 'c', { op: R.zus, fehler: [['3-3x', 'In der Zeile steht \\(+5\\): \\(8 + 5 = 13\\).']] }) },
      c: { t: '13-3x', L: 'T' } } },
    { text: 'Löse die Klammer auf und vereinfache: \\(2(3x - 4) + 5x\\).', k: {
      a: { t: '2(3x-4)+5x', w: [['den Faktor \\(2\\) mit jedem Glied der Klammer multiplizieren', 'b', R.dist],
        ['\\(2 \\cdot 3x = 6x\\), die \\(-4\\) bleibt: \\(6x - 4 + 5x\\)', '!Der Faktor multipliziert <b>jedes</b> Glied der Klammer (Distributivgesetz): \\(2 \\cdot (-4) = -8\\).'],
        ['zuerst \\(3x - 4 + 5x\\) in der Klammer zusammenfassen', '!\\(5x\\) steht nicht in der Klammer und wird nicht mit \\(2\\) multipliziert.']] },
      b: { t: '6x-8+5x', feld: TF('11x-8', 'summe', 'c', { op: R.zus }) },
      c: { t: '11x-8', L: 'T' } } },
    { text: 'Löse die Klammern auf und vereinfache: \\(4x - 3(x - 2) + (2x - 1)\\).', k: {
      a: { t: '4x-3(x-2)+(2x-1)', w: [['\\(-3\\) mit jedem Glied multiplizieren, die Plusklammer weglassen', 'b', R.dist],
        ['\\(-3 \\cdot x = -3x\\) und \\(-3 \\cdot 2 = -6\\): \\(4x - 3x - 6 + 2x - 1\\)', '!In der Klammer steht \\(-2\\): \\((-3) \\cdot (-2) = +6\\). Minus mal Minus gibt Plus.'],
        ['zuerst \\(4x - 3 = 1x\\) rechnen', '!Punkt vor Strich: \\(3\\) gehört als Faktor zur Klammer. Und \\(4x\\) und \\(3\\) sind nicht gleichartig.']] },
      b: { t: '4x-3x+6+2x-1', feld: TF('3x+5', 'summe', 'c', { op: R.zus, fehler: [['3x-7', 'Vorzeichen: \\(+6 - 1 = 5\\).']] }) },
      c: { t: '3x+5', L: 'T' } } },
    { text: 'Verschachtelt: Vereinfache \\(5a - (2a - (a - 3))\\).', k: {
      a: { t: '5a-(2a-(a-3))', w: [['die innere Klammer zuerst auflösen', 'b', R.minus],
        ['die äussere Klammer zuerst auflösen', 'd', R.minus, 'Geht auch: Die innere Klammer wird dabei wie ein einziges Glied behandelt, und aus \\(-(a - 3)\\) wird \\(+(a - 3)\\).'],
        ['alle Klammern weglassen: \\(5a - 2a - a - 3\\)', '!Vor beiden Klammern steht ein Minus. Jedes kehrt die Vorzeichen in seiner Klammer.']] },
      b: { t: '5a-(2a-a+3)', w: [['in der Klammer zusammenfassen', 'c', R.zus], ['Klammer weglassen: \\(5a - 2a - a + 3\\)', '!Vor der Klammer steht ein Minus: Alle drei Vorzeichen kehren, auch \\(-a\\) und \\(+3\\).']] },
      c: { t: '5a-(a+3)', feld: TF('4a-3', 'summe', 'e', { op: R.minus, fehler: [['4a+3', 'Minusklammer: Aus \\(+3\\) wird \\(-3\\).']] }) },
      d: { t: '5a-2a+(a-3)', feld: TF('4a-3', 'summe', 'e', { op: R.plus + ', ' + R.zus, fehler: [['2a-3', 'Vor \\((a - 3)\\) steht jetzt ein Plus: \\(5a - 2a + a = 4a\\).']] }) },
      e: { t: '4a-3', L: 'T' } } }
  ]);

  /* ---------- Kapitel 2: Ausmultiplizieren und binomische Formeln ----------
     Nicht die Terme der Clips ((x + 2)(x + 3), (x + 3)², (2x − 5)², (3a + 4)(3a − 4)). */
  umformerSim('sim2', [
    { text: 'Multipliziere aus: \\((x + 3)(x + 5)\\).', k: {
      a: { t: '(x+3)(x+5)', w: [['jedes Glied der ersten Klammer mit jedem der zweiten multiplizieren', 'b', R.jmj],
        ['erste mal erste, zweite mal zweite: \\(x^2 + 15\\)', '!Es fehlen die gemischten Produkte \\(x \\cdot 5\\) und \\(3 \\cdot x\\). Zwei Glieder mal zwei Glieder gibt vier Produkte.'],
        ['die Klammern addieren: \\(2x + 8\\)', '!Zwischen den Klammern steht kein Plus: Sie werden multipliziert.']] },
      b: { t: 'x^2+5x+3x+15', feld: TF('x^2+8x+15', 'summe', 'c', { op: R.zus }) },
      c: { t: 'x^2+8x+15', L: 'T' } } },
    { text: 'Multipliziere aus: \\((2x - 3)(x + 4)\\).', k: {
      a: { t: '(2x-3)(x+4)', w: [['jedes mit jedem, die Vorzeichen gehören zum Glied', 'b', R.jmj],
        ['\\(2x^2 + 8x - 3x + 12\\)', '!Vorzeichen: \\((-3) \\cdot 4 = -12\\). Das Minus gehört zur \\(3\\).'],
        ['\\(2x^2 - 12\\)', '!Es fehlen die gemischten Produkte \\(2x \\cdot 4\\) und \\((-3) \\cdot x\\).']] },
      b: { t: '2x^2+8x-3x-12', feld: TF('2x^2+5x-12', 'summe', 'c', { op: R.zus, fehler: [['2x^2+11x-12', 'Vorzeichen: \\(8x - 3x = 5x\\).']] }) },
      c: { t: '2x^2+5x-12', L: 'T' } } },
    { text: 'Multipliziere aus: \\((x + 6)^2\\).', k: {
      a: { t: '(x+6)^2', w: [['1. binomische Formel mit \\(a = x\\), \\(b = 6\\)', 'b', R.b1],
        ['als \\((x + 6)(x + 6)\\) schreiben und jedes mit jedem multiplizieren', 'c', R.jmj, 'Das geht immer. Die binomische Formel ist die Abkürzung dafür.'],
        ['jedes Glied quadrieren: \\(x^2 + 36\\)', '!Es fehlt das doppelte Produkt \\(2 \\cdot x \\cdot 6\\). Probe mit \\(x = 1\\): \\(7^2 = 49\\), aber \\(1 + 36 = 37\\).']] },
      b: { frage: 'Schreib \\(a^2 + 2ab + b^2\\) mit \\(a = x\\), \\(b = 6\\):', feld: TF('x^2+12x+36', 'summe', 'e', { fehler: [['x^2+6x+36', 'Das mittlere Glied ist das <b>doppelte</b> Produkt: \\(2 \\cdot x \\cdot 6 = 12x\\).'], ['x^2+36', 'Es fehlt das doppelte Produkt \\(2 \\cdot x \\cdot 6\\).'], ['x^2+12x+12', '\\(b^2 = 6^2 = 36\\), nicht \\(2 \\cdot 6\\).']] }) },
      c: { t: 'x^2+6x+6x+36', feld: TF('x^2+12x+36', 'summe', 'e', { op: R.zus }) },
      e: { t: 'x^2+12x+36', L: 'T' } } },
    { text: 'Multipliziere aus: \\((3x - 2)^2\\).', k: {
      a: { t: '(3x-2)^2', w: [['2. binomische Formel mit \\(a = 3x\\), \\(b = 2\\)', 'b', R.b2],
        ['3. binomische Formel: \\(9x^2 - 4\\)', '!Die 3. Formel gilt für \\((a + b)(a - b)\\). Hier steht zweimal dieselbe Klammer \\((3x - 2)\\).'],
        ['\\(3x^2 - 12x + 4\\)', '!\\(a = 3x\\), also \\(a^2 = (3x)^2 = 9x^2\\): Auch die \\(3\\) wird quadriert.']] },
      b: { t: '(3x)^2-2*3x*2+2^2', feld: TF('9x^2-12x+4', 'summe', 'c', { fehler: [['9x^2-12x-4', '\\(b^2 = 2^2 = 4\\) ist positiv. Das Minus steht nur vor dem doppelten Produkt.'], ['9x^2-6x+4', 'Doppeltes Produkt: \\(2 \\cdot 3x \\cdot 2 = 12x\\).'], ['3x^2-12x+4', '\\((3x)^2 = 9x^2\\).']] }) },
      c: { t: '9x^2-12x+4', L: 'T' } } },
    { text: 'Multipliziere aus: \\((4a + 5)(4a - 5)\\).', k: {
      a: { t: '(4a+5)(4a-5)', w: [['3. binomische Formel: gleiche Glieder, einmal Plus, einmal Minus', 'b', R.b3],
        ['2. binomische Formel: \\(16a^2 - 40a + 25\\)', '!Die 2. Formel gilt für \\((a - b)^2\\), also zweimal dieselbe Klammer. Hier unterscheiden sich die Klammern im Vorzeichen: Die gemischten Produkte \\(-20a\\) und \\(+20a\\) heben sich auf.'],
        ['jedes mit jedem multiplizieren', 'c', R.jmj, 'Geht immer — und zeigt, warum das mittlere Glied wegfällt.']] },
      b: { frage: 'Schreib \\(a^2 - b^2\\) für diesen Term:', feld: TF('16a^2-25', 'summe', 'e', { fehler: [['4a^2-25', '\\((4a)^2 = 16a^2\\): Auch die \\(4\\) wird quadriert.'], ['16a^2+25', 'Plus mal Minus: \\(5 \\cdot (-5) = -25\\).']] }) },
      c: { t: '16a^2-20a+20a-25', feld: TF('16a^2-25', 'summe', 'e', { op: R.zus }) },
      e: { t: '16a^2-25', L: 'T' } } },
    { text: 'Vereinfache \\((x + 2)^2 - (x - 1)(x + 1)\\).', k: {
      a: { t: '(x+2)^2-(x-1)(x+1)', w: [['beide Produkte ausmultiplizieren, das zweite in einer Klammer lassen', 'b', R.b1 + ', ' + R.b3],
        ['\\(x^2 + 4x + 4 - x^2 - 1\\)', '!Das Minus gilt für das ganze Produkt \\((x - 1)(x + 1) = x^2 - 1\\). Setz es in eine Klammer: \\(-(x^2 - 1)\\).'],
        ['\\(x^2 + 4 - (x^2 - 1)\\)', '!\\((x + 2)^2 = x^2 + 4x + 4\\): Das doppelte Produkt \\(2 \\cdot x \\cdot 2\\) fehlt.']] },
      b: { t: 'x^2+4x+4-(x^2-1)', w: [['Minusklammer auflösen', 'c', R.minus], ['\\(x^2 + 4x + 4 - x^2 - 1\\)', '!Minusklammer: Aus \\(-1\\) wird \\(+1\\).']] },
      c: { t: 'x^2+4x+4-x^2+1', feld: TF('4x+5', 'summe', 'e', { op: R.zus }) },
      e: { t: '4x+5', L: 'T' } } }
  ]);

  /* ---------- Kapitel 2: Flächenmodell (a + b)² ----------
     Quadrat mit Seite a + b, zerlegt in a², zwei Rechtecke a·b und b². Die Leiste stellt vier Aufgaben. */
  (function(){
    var fig = document.getElementById('sim2f'); if (!fig) return;
    var svg = fig.querySelector('svg'), ra = fig.querySelector('[data-p=a]'), rb = fig.querySelector('[data-p=b]'),
        va = fig.querySelector('[data-v=a]'), vb = fig.querySelector('[data-v=b]'), formel = fig.querySelector('.sim-formel');
    svg.setAttribute('viewBox', '0 0 330 330');
    function zust(){ return { a: +ra.value, b: +rb.value }; }
    function zeichnen(){
      var s = zust(), a = s.a, b = s.b, u = 24, x0 = 171 - (a + b) * 12, y0 = x0;   // Quadrat in der Bildmitte
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      el(svg, 'rect', { x: x0, y: y0, width: a * u, height: a * u, 'class': 'fl-a' });
      el(svg, 'rect', { x: x0 + a * u, y: y0, width: b * u, height: a * u, 'class': 'fl-ab' });
      el(svg, 'rect', { x: x0, y: y0 + a * u, width: a * u, height: b * u, 'class': 'fl-ab' });
      el(svg, 'rect', { x: x0 + a * u, y: y0 + a * u, width: b * u, height: b * u, 'class': 'fl-b' });
      // Bei a = 1 oder b = 1 ist das Feld schmaler als die Beschriftung: dann vom Trennstrich weg setzen.
      el(svg, 'text', a === 1 ? { x: x0 + a * u - 3, y: y0 - 8, 'text-anchor': 'end', 'class': 'fl-t fl-ta' } : { x: x0 + a * u / 2, y: y0 - 8, 'text-anchor': 'middle', 'class': 'fl-t fl-ta' }, 'a = ' + a);
      el(svg, 'text', b === 1 ? { x: x0 + a * u + 3, y: y0 - 8, 'text-anchor': 'start', 'class': 'fl-t fl-tb' } : { x: x0 + a * u + b * u / 2, y: y0 - 8, 'text-anchor': 'middle', 'class': 'fl-t fl-tb' }, 'b = ' + b);
      el(svg, 'text', { x: x0 - 6, y: y0 + a * u / 2 + 4, 'text-anchor': 'end', 'class': 'fl-t fl-ta' }, 'a');
      el(svg, 'text', { x: x0 - 6, y: y0 + a * u + b * u / 2 + 4, 'text-anchor': 'end', 'class': 'fl-t fl-tb' }, 'b');
      el(svg, 'text', { x: x0 + a * u / 2, y: y0 + a * u / 2 + 5, 'text-anchor': 'middle', 'class': 'fl-t fl-ta' }, a === 1 ? String(a * a) : 'a² = ' + a * a);
      el(svg, 'text', { x: x0 + a * u + b * u / 2, y: y0 + a * u / 2 + 5, 'text-anchor': 'middle', 'class': 'fl-t fl-tab' }, b === 1 ? String(a * b) : 'ab = ' + a * b);
      el(svg, 'text', { x: x0 + a * u / 2, y: y0 + a * u + b * u / 2 + 5, 'text-anchor': 'middle', 'class': 'fl-t fl-tab' }, a === 1 || b === 1 ? String(a * b) : 'ab = ' + a * b);
      el(svg, 'text', { x: x0 + a * u + b * u / 2, y: y0 + a * u + b * u / 2 + 5, 'text-anchor': 'middle', 'class': 'fl-t fl-tb' }, b === 1 ? String(b * b) : 'b² = ' + b * b);
      va.textContent = a; vb.textContent = b;
      formel.innerHTML = '(<span class="tx-blau">' + a + '</span> + <span class="tx-orange">' + b + '</span>)² = ' + (a + b) * (a + b) +
        ' &nbsp;=&nbsp; <span class="tx-blau">' + a * a + '</span> + <span class="tx-gruen">2 · ' + a * b + '</span> + <span class="tx-orange">' + b * b + '</span>' +
        '<br>ohne die Rechtecke: <span class="tx-blau">' + a * a + '</span> + <span class="tx-orange">' + b * b + '</span> = ' + (a * a + b * b) + ' — es fehlen <span class="tx-gruen">' + 2 * a * b + '</span>';
      pr();
    }
    var sim = { zustand: zust, zeichnen: zeichnen, danach: 'dem Umformer' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Stell \\(a\\) und \\(b\\) so ein, dass das ganze Quadrat die Fläche \\(49\\) hat und die beiden Rechtecke zusammen \\(24\\) messen.',
        ok: function(s){ return (s.a + s.b) * (s.a + s.b) === 49 && 2 * s.a * s.b === 24; } },
      { text: 'Wer \\((a + b)^2 = a^2 + b^2\\) rechnet, vergisst die Rechtecke. Stell ein: \\(a^2 + b^2 = 20\\), und es fehlen \\(16\\).',
        ok: function(s){ return s.a * s.a + s.b * s.b === 20 && 2 * s.a * s.b === 16; } },
      { text: 'Stell \\(a = 5\\) ein. Für welches \\(b\\) (von \\(1\\) bis \\(6\\)) ist der Fehler von «\\(a^2 + b^2\\)» am kleinsten? Stell auch dieses \\(b\\) ein.',
        ok: function(s){ return s.a === 5 && s.b === 1; } },
      { text: 'Alle vier Teile sollen gleich gross sein, und das ganze Quadrat hat die Fläche \\(64\\).',
        ok: function(s){ return s.a === s.b && (s.a + s.b) * (s.a + s.b) === 64; } }
    ], sim);
    ra.addEventListener('input', zeichnen); rb.addEventListener('input', zeichnen);
    zeichnen();
  })();

  /* ---------- Kapitel 3: Faktorisieren ----------
     Nicht die Terme der Clips (6x + 9, x² + 5x + 6, x² − 49 kommt im Clip nicht vor; 2x³ − 18x ist Clip). */
  var NICHT_FERTIG = '!Noch nicht fertig: Ein Faktor lässt sich weiter zerlegen. Vollständig faktorisiert ist der Term erst, wenn kein Faktor mehr zerfällt.';
  umformerSim('sim3', [
    { text: 'Faktorisiere \\(6x^2 + 9x\\).', k: {
      a: { t: '6x^2+9x', w: [['den grössten gemeinsamen Faktor \\(3x\\) ausklammern', 'b', R.aus],
        ['nur \\(3\\) ausklammern: \\(3(2x^2 + 3x)\\)', '?Richtig, aber nicht vollständig: In beiden Gliedern der Klammer steckt noch \\(x\\). Nimm gleich den grössten gemeinsamen Faktor.'],
        ['3. binomische Formel', '!Dafür bräuchte es eine Differenz zweier Quadrate. Hier steht eine Summe, und \\(6x^2\\) ist kein Quadrat. Erster Blick: gemeinsamer Faktor?']] },
      b: { frage: 'Schreib das Produkt: \\(3x\\) mal Klammer.', feld: TF('3x(2x+3)', 'produkt', 'c', { fehler: [['3x(2x+9)', 'Auch das zweite Glied wird durch \\(3x\\) geteilt: \\(9x : 3x = 3\\).'], ['3x(2x^2+3)', '\\(6x^2 : 3x = 2x\\): Ein \\(x\\) geht nach vorn.'], ['3x(2x+3x)', '\\(9x : 3x = 3\\), ohne \\(x\\).']], tipp: 'Kontrolle durch Ausmultiplizieren: Es muss wieder \\(6x^2 + 9x\\) entstehen.' }) },
      c: { t: '3x(2x+3)', L: 'T' } } },
    { text: 'Faktorisiere \\(x^2 - 64\\).', k: {
      a: { t: 'x^2-64', w: [['3. binomische Formel rückwärts: Differenz zweier Quadrate', 'b', R.b3],
        ['2. binomische Formel rückwärts: \\((x - 8)^2\\)', '!\\((x - 8)^2 = x^2 - 16x + 64\\) hat drei Glieder. Hier stehen zwei Glieder mit Minus dazwischen.'],
        ['\\(x\\) ausklammern', '!\\(64\\) enthält kein \\(x\\): Die beiden Glieder haben keinen gemeinsamen Faktor.']] },
      b: { frage: '\\(x^2 - 64 = x^2 - 8^2\\). Schreib das Produkt:', feld: TF('(x+8)(x-8)', 'produkt', 'c', { fehler: [['(x-8)^2', '\\((x - 8)^2\\) gibt \\(x^2 - 16x + 64\\). Du brauchst einmal Plus und einmal Minus.'], ['(x+32)(x-32)', '\\(64 = 8^2\\): Gesucht ist die Zahl, deren Quadrat \\(64\\) ist, nicht die Hälfte.']] }) },
      c: { t: '(x+8)(x-8)', L: 'T' } } },
    { text: 'Faktorisiere \\(x^2 + 14x + 49\\).', k: {
      a: { t: 'x^2+14x+49', w: [['1. binomische Formel rückwärts prüfen: \\(49 = 7^2\\) und \\(14x = 2 \\cdot x \\cdot 7\\)', 'b', R.b1],
        ['3. binomische Formel rückwärts: \\((x + 7)(x - 7)\\)', '!\\((x + 7)(x - 7) = x^2 - 49\\) hat zwei Glieder. Hier stehen drei.'],
        ['\\(x\\) ausklammern: \\(x(x + 14) + 49\\)', '!Das ist kein Produkt: Am Schluss steht noch \\(+ 49\\). Ausklammern geht nur mit einem Faktor, der in <b>allen</b> Gliedern steckt.']] },
      b: { frage: 'Schreib das Quadrat:', feld: TF('(x+7)^2', 'produkt', 'c', { fehler: [['(x+7)(x-7)', 'Das gibt \\(x^2 - 49\\).'], ['(x+49)^2', '\\(49 = 7^2\\): In die Klammer kommt \\(7\\).']] }) },
      c: { t: '(x+7)^2', L: 'T' } } },
    { text: 'Faktorisiere \\(x^2 + 7x + 10\\).', k: {
      a: { t: 'x^2+7x+10', w: [['Zweiklammersatz: zwei Zahlen mit Summe \\(7\\) und Produkt \\(10\\) suchen', 'b', R.zks],
        ['binomische Formel rückwärts', '!\\(10\\) ist keine Quadratzahl — eine binomische Formel passt nicht. Für drei Glieder bleibt der Zweiklammersatz.'],
        ['\\(x\\) ausklammern', '!\\(10\\) enthält kein \\(x\\).']] },
      b: { frage: '\\(x^2 + 7x + 10 = (x + r)(x + s)\\) mit \\(r + s = 7\\) und \\(r \\cdot s = 10\\).', feld: ZF(2, 5, 7, 10, 'c') },
      c: { frage: 'Schreib das Produkt:', feld: TF('(x+2)(x+5)', 'produkt', 'd') },
      d: { t: '(x+2)(x+5)', L: 'T' } } },
    { text: 'Faktorisiere \\(x^2 - x - 12\\).', k: {
      a: { t: 'x^2-x-12', w: [['Zweiklammersatz: Summe \\(-1\\), Produkt \\(-12\\)', 'b', R.zks],
        ['Zweiklammersatz: Summe \\(1\\), Produkt \\(12\\)', '!Die Vorzeichen gehören dazu: Vor \\(x\\) steht \\(-1\\), am Schluss \\(-12\\).'],
        ['3. binomische Formel rückwärts', '!Dafür dürfte es kein \\(x\\)-Glied geben, und \\(12\\) ist keine Quadratzahl.']] },
      b: { frage: 'Das Produkt ist negativ: Die Zahlen haben verschiedene Vorzeichen. Die Summe ist negativ: Die Zahl mit dem grösseren Betrag ist negativ.', feld: ZF(3, -4, -1, -12, 'c') },
      c: { frage: 'Schreib das Produkt:', feld: TF('(x+3)(x-4)', 'produkt', 'd', { fehler: [['(x-3)(x+4)', 'Das gibt \\(x^2 + x - 12\\): Summe \\(+1\\) statt \\(-1\\).']] }) },
      d: { t: '(x+3)(x-4)', L: 'T' } } },
    { text: 'Faktorisiere vollständig: \\(3x^2 - 12\\).', k: {
      a: { t: '3x^2-12', w: [['zuerst den gemeinsamen Faktor \\(3\\) ausklammern', 'b', R.aus],
        ['3. binomische Formel: \\((3x + 12)(3x - 12)\\)', '!\\((3x)^2 = 9x^2\\), nicht \\(3x^2\\). Weder \\(3x^2\\) noch \\(12\\) ist ein Quadrat — zuerst ausklammern.'],
        ['geht nicht weiter', '!Erster Blick: Gibt es einen gemeinsamen Faktor? \\(3\\) steckt in \\(3x^2\\) und in \\(12\\).']] },
      b: { t: '3(x^2-4)', w: [['in der Klammer: 3. binomische Formel rückwärts', 'c', R.b3], ['fertig', NICHT_FERTIG + ' \\(x^2 - 4 = x^2 - 2^2\\).']] },
      c: { frage: 'Schreib das vollständige Produkt:', feld: TF('3(x+2)(x-2)', 'produkt', 'd', { fehler: [['(x+2)(x-2)', 'Der ausgeklammerte Faktor \\(3\\) bleibt stehen.'], ['3(x-2)^2', '\\(x^2 - 4\\) ist eine Differenz zweier Quadrate: einmal Plus, einmal Minus.']] }) },
      d: { t: '3(x+2)(x-2)', L: 'T' } } },
    { text: 'Faktorisiere vollständig: \\(2x^3 + 12x^2 + 18x\\).', k: {
      a: { t: '2x^3+12x^2+18x', w: [['den gemeinsamen Faktor \\(2x\\) ausklammern', 'b', R.aus],
        ['nur \\(x\\) ausklammern: \\(x(2x^2 + 12x + 18)\\)', '?Richtig, aber in der Klammer steckt noch der Faktor \\(2\\). Nimm gleich \\(2x\\).'],
        ['Zweiklammersatz', '!Der Zweiklammersatz braucht die Form \\(x^2 + px + q\\). Erster Blick: gemeinsamer Faktor.']] },
      b: { t: '2x(x^2+6x+9)', w: [['in der Klammer: 1. binomische Formel rückwärts (\\(9 = 3^2\\), \\(6x = 2 \\cdot x \\cdot 3\\))', 'c', R.b1], ['fertig', NICHT_FERTIG]] },
      c: { frage: 'Schreib das vollständige Produkt:', feld: TF('2x(x+3)^2', 'produkt', 'd', { fehler: [['2x(x+3)(x-3)', 'Das gäbe in der Klammer \\(x^2 - 9\\). Hier steht \\(x^2 + 6x + 9\\).'], ['(x+3)^2', 'Der ausgeklammerte Faktor \\(2x\\) bleibt stehen.']] }) },
      d: { t: '2x(x+3)^2', L: 'T' } } }
  ]);

  /* ---------- Kapitel 4: Bruchterme — Definitionsmenge, kürzen, multiplizieren, dividieren ---------- */
  var AUS_SUMMEN = '!Aus Summen kürzt man nicht: Gekürzt werden nur Faktoren, die den <b>ganzen</b> Zähler und den <b>ganzen</b> Nenner teilen. Zuerst faktorisieren.';
  umformerSim('sim4', [
    { text: 'Bestimme \\(D\\) und kürze: \\(\\dfrac{x^2 - 9}{x^2 + 3x}\\).', D: [-3, 0], k: {
      a: { t: '(x^2-9)/(x^2+3x)', w: [['Zähler und Nenner faktorisieren', 'b', R.fakt],
        ['\\(x^2\\) oben und unten streichen', AUS_SUMMEN + ' Probe mit \\(x = 1\\): Der Term hat den Wert \\(-2\\), nach dem Streichen stünde \\(\\tfrac{-9}{3} = -3\\).'],
        ['\\(D = \\mathbb{R}\\), denn der Nenner ist nicht \\(0\\)', '!Der Nenner \\(x^2 + 3x\\) kann null werden. Faktorisiere ihn, dann siehst du, wo.']] },
      b: { t: '((x+3)(x-3))/(x(x+3))', frage: 'Für welche \\(x\\) wird der Nenner null? Diese Zahlen sind ausgeschlossen.', feld: DF([-3, 0], 'c') },
      c: { w: [['den gemeinsamen Faktor \\((x + 3)\\) kürzen', 'd', R.kuerz], ['\\(x\\) kürzen', '!\\(x\\) ist im Nenner ein Faktor, im Zähler aber nicht: Dort steht \\(x\\) nur in den Klammern, als Summand.']] },
      d: { frage: 'Schreib den gekürzten Bruch:', feld: BF('x-3', 'x', 'e', { op: R.kuerz }) },
      e: { t: '(x-3)/x', L: 'T' } } },
    { text: 'Bestimme \\(D\\) und kürze: \\(\\dfrac{4x - 8}{x^2 - 4}\\).', D: [-2, 2], k: {
      a: { t: '(4x-8)/(x^2-4)', w: [['Zähler und Nenner faktorisieren', 'b', R.fakt],
        ['\\(4\\) und \\(-4\\) kürzen', AUS_SUMMEN],
        ['zuerst kürzen, dann \\(D\\) bestimmen', '!\\(D\\) gehört zum ursprünglichen Term. Nach dem Kürzen sieht man eine ausgeschlossene Zahl nicht mehr.']] },
      b: { t: '(4(x-2))/((x+2)(x-2))', frage: 'Für welche \\(x\\) wird der Nenner null?', feld: DF([-2, 2], 'c') },
      c: { frage: 'Kürze mit \\((x - 2)\\) und schreib den Bruch:', feld: BF('4', 'x+2', 'e', { op: R.kuerz, fehler: [['4', 'x-2', 'Gekürzt wird der Faktor \\((x - 2)\\). Im Nenner bleibt \\((x + 2)\\).']] }) },
      e: { t: '4/(x+2)', L: 'T' } } },
    { text: 'Bestimme \\(D\\) und kürze: \\(\\dfrac{x^2 + 10x + 25}{x^2 - 25}\\).', D: [-5, 5], k: {
      a: { t: '(x^2+10x+25)/(x^2-25)', w: [['Zähler: 1. binomische Formel, Nenner: 3. binomische Formel', 'b', R.fakt],
        ['\\(x^2\\) und \\(25\\) kürzen, es bleibt \\(10x\\)', AUS_SUMMEN],
        ['Zähler und Nenner sind beide \\((x + 5)(x - 5)\\)', '!Im Zähler stehen drei Glieder: \\(x^2 + 10x + 25 = (x + 5)^2\\).']] },
      b: { t: '((x+5)^2)/((x+5)(x-5))', frage: 'Für welche \\(x\\) wird der Nenner null?', feld: DF([-5, 5], 'c') },
      c: { frage: 'Kürze und schreib den Bruch:', feld: BF('x+5', 'x-5', 'e', { op: R.kuerz, fehler: [['1', 'x-5', '\\((x + 5)^2\\) hat den Faktor \\((x + 5)\\) zweimal. Einer wird gekürzt, einer bleibt.']] }) },
      e: { t: '(x+5)/(x-5)', L: 'T' } } },
    { text: 'Multipliziere und kürze: \\(\\dfrac{x + 2}{x - 1} \\cdot \\dfrac{3x - 3}{x^2 - 4}\\).', D: [-2, 1, 2], k: {
      a: { t: '((x+2)/(x-1))*((3x-3)/(x^2-4))', w: [['zuerst faktorisieren, dann kürzen, dann multiplizieren', 'b', R.fakt],
        ['zuerst alles ausmultiplizieren', '?Erlaubt, aber dann stehen oben \\(3x^2 + 3x - 6\\) und unten \\(x^3 - x^2 - 4x + 4\\), und du müsstest beides wieder zerlegen. Zuerst faktorisieren und kürzen.'],
        ['Hauptnenner suchen', '!Einen Hauptnenner braucht es nur bei Plus und Minus. Beim Multiplizieren gilt: Zähler mal Zähler, Nenner mal Nenner.']] },
      b: { t: '((x+2)/(x-1))*((3(x-1))/((x+2)(x-2)))', frage: 'Für welche \\(x\\) wird einer der Nenner null?', feld: DF([-2, 1, 2], 'c') },
      c: { frage: 'Kürze über Kreuz mit \\((x + 2)\\) und \\((x - 1)\\) und schreib das Ergebnis:', feld: BF('3', 'x-2', 'e', { op: R.kuerz }) },
      e: { t: '3/(x-2)', L: 'T' } } },
    { text: 'Dividiere und kürze: \\(\\dfrac{x^2 - 1}{2x} : \\dfrac{x + 1}{4x^2}\\).', D: [-1, 0], k: {
      a: { t: '((x^2-1)/(2x)):((x+1)/(4x^2))', w: [['mit dem Kehrwert des zweiten Bruchs multiplizieren', 'b', R.kehr],
        ['beide Brüche umkehren', '!Nur der Divisor (der zweite Bruch) wird umgekehrt.'],
        ['nur den Doppelpunkt durch einen Malpunkt ersetzen: \\(\\dfrac{x^2 - 1}{2x} \\cdot \\dfrac{x + 1}{4x^2}\\)', '!Aus dem Doppelpunkt wird nur dann ein Malpunkt, wenn du den zweiten Bruch umkehrst.']] },
      b: { t: '((x^2-1)/(2x))*((4x^2)/(x+1))', frage: 'Ausgeschlossen ist jede Zahl, für die ein Nenner null wird — und auch der Zähler \\(x + 1\\) des Divisors, denn durch null teilt man nicht.', feld: DF([-1, 0], 'c') },
      c: { w: [['\\(x^2 - 1 = (x + 1)(x - 1)\\) zerlegen, dann \\((x + 1)\\) und \\(2x\\) kürzen', 'd', R.fakt + ', ' + R.kuerz], ['\\(x^2\\) mit \\(x^2\\) kürzen', AUS_SUMMEN]] },
      d: { frage: 'Schreib das Ergebnis (ein Produkt ohne Bruch):', feld: TF('2x(x-1)', 'frei', 'e', { fehler: [['2x(x+1)', 'Gekürzt wird \\((x + 1)\\), es bleibt \\((x - 1)\\).'], ['x(x-1)', '\\(4x^2 : 2x = 2x\\).'], ['2(x-1)', '\\(4x^2 : 2x = 2x\\): Ein \\(x\\) bleibt.']] }) },
      e: { t: '2x(x-1)', L: 'T' } } }
  ]);

  /* ---------- Kapitel 5: Bruchterme addieren und subtrahieren ---------- */
  var ZPLUSZ = '!So rechnet man nicht einmal mit Zahlen: \\(\\tfrac{1}{2} + \\tfrac{1}{3}\\) ist nicht \\(\\tfrac{2}{5}\\). Addieren geht nur mit gleichen Nennern — zuerst auf den Hauptnenner erweitern.';
  umformerSim('sim5', [
    { text: 'Addiere: \\(\\dfrac{2}{x} + \\dfrac{3}{x + 1}\\).', D: [-1, 0], k: {
      a: { t: '2/x+3/(x+1)', w: [['Hauptnenner \\(x(x + 1)\\): jeden Bruch mit dem fehlenden Faktor erweitern', 'b', R.erw],
        ['Zähler plus Zähler, Nenner plus Nenner: \\(\\dfrac{5}{2x + 1}\\)', ZPLUSZ],
        ['Hauptnenner \\(x + 1\\): nur den ersten Bruch erweitern', '!\\(x + 1\\) ist kein Vielfaches von \\(x\\). Die Nenner haben keinen gemeinsamen Faktor: Der Hauptnenner ist ihr Produkt.']] },
      b: { t: '(2(x+1))/(x(x+1))+(3x)/(x(x+1))', w: [['auf einen Bruchstrich schreiben und den Zähler ausmultiplizieren', 'c', R.ein], ['\\((x + 1)\\) im ersten Bruch gleich wieder kürzen', '?Erlaubt, aber dann stehst du wieder am Anfang. Jetzt haben beide Brüche denselben Nenner: Addiere die Zähler.']] },
      c: { frage: 'Zähler: \\(2(x + 1) + 3x\\). Fass zusammen:', feld: BF('5x+2', 'x(x+1)', 'e', { fehler: [['5x+1', 'x(x+1)', '\\(2 \\cdot (x + 1) = 2x + 2\\): Auch die \\(1\\) wird mit \\(2\\) multipliziert.'], ['5', 'x(x+1)', 'Die Zähler wurden erweitert: \\(2(x + 1) + 3x\\), nicht \\(2 + 3\\).']] }) },
      e: { t: '(5x+2)/(x(x+1))', L: 'T' } } },
    { text: 'Subtrahiere: \\(\\dfrac{5}{x - 3} - \\dfrac{2}{x + 3}\\).', D: [-3, 3], k: {
      a: { t: '5/(x-3)-2/(x+3)', w: [['Hauptnenner \\((x - 3)(x + 3)\\), beide Brüche erweitern', 'b', R.erw],
        ['Zähler minus Zähler, Nenner minus Nenner', ZPLUSZ],
        ['Hauptnenner \\(x^2 + 9\\)', '!\\((x - 3)(x + 3) = x^2 - 9\\) (3. binomische Formel). Lass den Hauptnenner am besten als Produkt stehen.']] },
      b: { t: '(5(x+3))/((x-3)(x+3))-(2(x-3))/((x-3)(x+3))', w: [['auf einen Bruchstrich, den zweiten Zähler in Klammern: \\(5(x + 3) - 2(x - 3)\\)', 'c', R.ein],
        ['auf einen Bruchstrich: \\(5x + 15 - 2x - 6\\)', '!Das Minus gilt für den ganzen zweiten Zähler: \\(-2 \\cdot (-3) = +6\\). Der Bruchstrich wirkt wie eine Klammer.']] },
      c: { frage: 'Zähler: \\(5(x + 3) - 2(x - 3)\\). Multipliziere aus und fass zusammen:', feld: BF('3x+21', '(x-3)(x+3)', 'e', { fehler: [['3x+9', '(x-3)(x+3)', 'Vorzeichen: \\(-2 \\cdot (-3) = +6\\), also \\(15 + 6 = 21\\).']] }) },
      e: { t: '(3x+21)/((x-3)(x+3))', L: 'T' } } },
    { text: 'Addiere und kürze: \\(\\dfrac{6}{x^2 - 9} + \\dfrac{1}{x + 3}\\).', D: [-3, 3], k: {
      a: { t: '6/(x^2-9)+1/(x+3)', w: [['zuerst den Nenner \\(x^2 - 9\\) faktorisieren', 'b', R.fakt],
        ['Hauptnenner \\((x^2 - 9)(x + 3)\\)', '?Das geht, ist aber nicht der kleinste gemeinsame Nenner: \\(x + 3\\) steckt schon in \\(x^2 - 9\\). Faktorisiere zuerst.'],
        ['Zähler plus Zähler: \\(\\dfrac{7}{x^2 + x - 6}\\)', ZPLUSZ]] },
      b: { t: '6/((x+3)(x-3))+1/(x+3)', w: [['Hauptnenner \\((x + 3)(x - 3)\\): nur den zweiten Bruch mit \\((x - 3)\\) erweitern', 'c', R.erw],
        ['beide Brüche mit \\((x - 3)\\) erweitern', '?Erlaubt, aber unnötig: Der erste Bruch hat den Hauptnenner schon, und der gemeinsame Nenner würde grösser als nötig. Erweitert wird nur, was fehlt.']] },
      c: { t: '6/((x+3)(x-3))+(x-3)/((x+3)(x-3))', frage: 'Zähler: \\(6 + x - 3\\). Fass zusammen und kürze, wenn es geht:', feld: BF('1', 'x-3', 'e', { op: R.ein + ', ' + R.kuerz }) },
      e: { t: '1/(x-3)', L: 'T' } } },
    { text: 'Addiere: \\(\\dfrac{1}{2x} + \\dfrac{3}{x^2}\\).', D: [0], k: {
      a: { t: '1/(2x)+3/(x^2)', w: [['Hauptnenner \\(2x^2\\): den ersten Bruch mit \\(x\\), den zweiten mit \\(2\\) erweitern', 'b', R.erw],
        ['Hauptnenner \\(2x \\cdot x^2 = 2x^3\\)', '?Das geht, aber \\(2x^3\\) ist nicht das kleinste gemeinsame Vielfache: \\(x\\) steckt schon in \\(x^2\\). Am Schluss müsstest du wieder kürzen.'],
        ['Hauptnenner \\(x^2\\)', '!\\(x^2\\) ist kein Vielfaches von \\(2x\\): Es fehlt der Faktor \\(2\\).']] },
      b: { t: 'x/(2x^2)+6/(2x^2)', feld: BF('x+6', '2x^2', 'e', { op: R.ein }) },
      e: { t: '(x+6)/(2x^2)', L: 'T' } } },
    { text: 'Subtrahiere: \\(\\dfrac{x + 1}{x} - \\dfrac{x - 2}{x - 1}\\).', D: [0, 1], k: {
      a: { t: '(x+1)/x-(x-2)/(x-1)', w: [['Hauptnenner \\(x(x - 1)\\), beide Brüche erweitern', 'b', R.erw],
        ['\\(x\\) kürzen: \\(\\dfrac{x + 1}{x} = 1 + 1\\)', AUS_SUMMEN],
        ['Zähler minus Zähler, Nenner minus Nenner', ZPLUSZ]] },
      b: { t: '((x+1)(x-1))/(x(x-1))-(x(x-2))/(x(x-1))', w: [['Zähler ausmultiplizieren, den zweiten in Klammern: \\(x^2 - 1 - (x^2 - 2x)\\)', 'c', R.ein],
        ['Zähler: \\(x^2 - 1 - x^2 - 2x\\)', '!Minus vor dem ganzen zweiten Zähler: \\(-(x^2 - 2x) = -x^2 + 2x\\).']] },
      c: { frage: 'Zähler: \\(x^2 - 1 - (x^2 - 2x)\\). Fass zusammen:', feld: BF('2x-1', 'x(x-1)', 'e', { fehler: [['-2x-1', 'x(x-1)', 'Minusklammer: Aus \\(-2x\\) wird \\(+2x\\).']] }) },
      e: { t: '(2x-1)/(x(x-1))', L: 'T' } } }
  ]);

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function ohne0(a, b){ var v; do { v = zufallG(a, b); } while (v === 0); return v; }
    /* Summe aus Gliedern [[Koeffizient, 'x^2'], [Koeffizient, 'x'], [Zahl, '']] als Termtext: «3x^2 - 2x + 1». */
    function summe(glieder){
      var s = '';
      glieder.forEach(function(g){
        var c = g[0], v = g[1]; if (c === 0) return;
        var betrag = Math.abs(c) === 1 && v ? '' : String(Math.abs(c));
        s += (c < 0 ? (s ? ' - ' : '-') : (s ? ' + ' : '')) + betrag + v;
      });
      return s || '0';
    }
    function lin(m, q, v){ return summe([[m, v || 'x'], [q, '']]); }
    function quad(a, b, c){ return summe([[a, 'x^2'], [b, 'x'], [c, '']]); }
    function xp(q){ return lin(1, q); }                    // x + q
    function mischen(l){ for (var i = l.length - 1; i > 0; i--){ var j = Math.floor(Math.random() * (i + 1)), t = l[i]; l[i] = l[j]; l[j] = t; } return l; }

    /* Feste Terme, die eine Zufallsübung nicht stellen darf (HOWTO §15): Clips · Umformer · Aufgaben der Kapitel ·
       Vortest · Gesamttest. Verglichen wird der Wert des Aufgabenterms, nicht die Schreibweise. */
    var SPERRE = [
      '5x+3-2x+7', '7x+4-3x+9', '3a^2+5a-a^2+2a-6', '4x^2+3x-x^2+2x-5', '6x-5+2x+9', '9x+4-5x-11', '2x^2+7x-5x^2-x+4',
      '9-(4x-6)', '8-(3x-5)', '5-(3x-2)', '7-(2x-3)', '12-(5x+4)', '6x-(2x-7)',
      '3(2x-5)', '2(3x-4)+5x', '3(x+2)-2(x-5)', '4(2x-1)-3(x+2)', '5(x-2)-2(3x-4)', '2(3x+1)-4(x-2)', '3(2x-5)+4(x+2)',
      '(x+2)(x+3)', '(x+3)(x+5)', '(2x-3)(x+4)', '(x+4)(x-6)', '(3x+2)(x-5)', '(2x+1)(x-3)', '(x-2)(x+7)',
      '(x+3)^2', '(2x-5)^2', '(3a+4)(3a-4)', '(x+6)^2', '(3x-2)^2', '(4a+5)(4a-5)', '(x-7)^2', '(5x+2)^2', '(2x+7)(2x-7)', '(x+5)^2', '(3x-4)^2', '(x+4)^2', '(2x+3)^2', '(x-5)^2',
      '6x+9', '6x^2+9x', '4x^3-2x^2+6x', '12x^2-8x', '8x^2+12x', '10x^3-15x^2', '9x^2-6x',
      'x^2+5x+6', 'x^2-7x+12', 'x^2+2x-15', 'x^2+7x+10', 'x^2-x-12', 'x^2+7x+12', 'x^2-x-6', 'x^2+9x+20', 'x^2-3x-10', 'x^2-8x+15', 'x^2+3x-18', 'x^2+8x+12', 'x^2-2x-8', 'x^2+x-20',
      'x^2-49', 'x^2-64', 'x^2+14x+49', 'x^2+10x+25', '4y^2-12y+9', 'x^2+6x+9', '9a^2-16', 'x^2-81', '3x^2-12', '2x^3-18x', '3a^2-27', 'x^2-36', '4x^2-25', 'x^2-12x+36', '5x^2-45', 'x^2-16x+64', '2x^2-50', 'x^2-25', 'x^2-9', 'x^2+8x+16',
      '(x^2-9)/(x^2+3x)', '(4x-8)/(x^2-4)', '(x^2+10x+25)/(x^2-25)', '(x^2-9)/(x^2+6x+9)', '(3x^2-12)/(x^2+4x+4)', '(x^2-16)/(x^2+4x)', '(x^2-4)/(x^2-4x+4)', '(2x+6)/(x^2-9)', '(x^2+5x)/(x^2-25)', '(x^2-4)/(x^2+2x)', '(3x+6)/(x^2-4)', '(x^2-6x+9)/(x^2-9)',
      '3/(x-2)+2/(x+2)', '2/x+3/(x+1)', '5/(x-3)-2/(x+3)', '6/(x^2-9)+1/(x+3)', '4/(x^2-4)+1/(x+2)', '2x/(x^2-4)-1/(x-2)', '3/(x+1)+2/(x-2)', '4/(x-1)-3/(x+2)', '2/(x+3)+1/(x-1)', '3/(x-4)-1/(x+1)', '8/(x^2-16)+1/(x+4)', '2/(x+2)+3/(x-1)', '2/(x-1)+3/(x+2)', '4/(x+1)-2/(x-3)', '4/(x^2-4)+3/(x+2)',
      /* Clips und Gesamttest, soweit oben nicht schon genannt */
      '2x+3+x+1', '3x+5+4x-2', '6-(2x-4)', '3(x+2)', '-2(x-5)', '4(x+3)', '2(x+3)', '(x+1)(x+4)', '(3x-1)^2', '(x+5)(x-5)', '5/(x+1)-2/(x-1)', '(2x-3)(x+5)', '3(2x-1)-(4x-5)',
      /* nach der Prüfung vom 24.12.2026 (maschineller Abgleich, pruefe_sperre.mjs) */
      '(x+1)/(x^2-9)', '(x+1)/(x^2-16)', 'x^2-100', 'x^2+10x+16', '(2x+1)^2', '(2x+1)(2x-1)', '2/(x-3)-12/(x^2-9)', '(2x-3)^2',
      '2x-(3x-3)', '5(x+3)-2(x-3)', '(x-3)(x+1)', '(x-3)(x+4)', '(x-2)(x+4)', '(x+2)(x-1)', '(x+2)(x+4)', '(3x-6)(x-2)',
      '(3x-3)(x+2)', '(x+4)(x-4)', '(x+1)(x-1)', '(x+1)^2', '(x-2)^2', '(4x-5)^2', '(x-9)^2', '(2x+3)(2x-3)', '(x+2)(x-2)',
      '(x+2)^2', '(3x+2)(3x-2)', '3x+9', '2x^2-2x', '5x-5', '2x-6', '8x-4', '2x+4', '6x-3', '2x+8', '4x+2', '2x-8', '3x+3',
      '2x^2+6x', '6x-8', '3x-3', '8x+2', '3x+21', '2x-2', '6x-4', '(x-1)/(x^2-1)', '(2x)/(x^2+2x)', '(x+4)/(x^2+5x+4)',
      '(x^2-4)/(x^2+4x+4)', '(x^2+4x+4)/(2x+4)', '(2x-4)/(x^2-4)', '4/(x+3)-2/(x-3)'
    ].map(function(s){ var L = lies(aufX(s)); if (!L.w) throw new Error('SPERRE unlesbar: ' + s); return L.w; });
    /* Verglichen wird der Wert, und zwar unabhängig vom Namen der Variablen: (y + 2)(y − 2) ist dieselbe Aufgabe
       wie (x + 2)(x − 2). Terme mit genau einem Buchstaben werden darum vor dem Vergleich auf x umgeschrieben. */
    function aufX(t){ var b = String(t).match(/[a-z]/g) || [], e = b.filter(function(c, i){ return b.indexOf(c) === i; }); return e.length === 1 ? String(t).replace(/[a-z]/g, 'x') : String(t); }
    function gesperrt(A){ if (!A.term) return false; var w = lies(aufX(A.term)).w; return SPERRE.some(function(s){ return gleich(s, w); }); }
    window.__lpTerme = { lies: lies, gleich: gleich, aufX: aufX, gesperrt: function(t){ return gesperrt({ term: t }); }, fertig: function(t){ return summenform(lies(t)) === null; } };   // Testhaken (pruefe_sperre.mjs)

    /* Typen mit Termeingabe: neu() liefert { term (Aufgabenterm), text, soll, form, falsch: [[Term, Meldung, Stichwort]], tipp, weg }. */
    function kandidaten(A){
      var S = lies(A.soll).w, aus = [];
      A.falsch.forEach(function(k){
        var w = lies(k[0]).w;
        if (!gleich(w, S) && !aus.some(function(q){ return gleich(lies(q[0]).w, w); })) aus.push(k);
      });
      return aus;
    }
    function termTyp(neu){
      return { felder: ['t'], muster: '\\(=\\) {t}', roh: true, neu: neu,
        eingabe: function(A){ return { t: A.soll }; },
        fehler: function(A){ return kandidaten(A).map(function(k){ return [{ t: k[0] }, k[2]]; }); },
        pruefen: function(A, e){
          var E_ = lies(String(e.t)), S = lies(A.soll);
          if (E_.leer) return '~Gib einen Term ein.';
          if (E_.fehler) return '~' + E_.fehler;
          if (!gleich(E_.w, S.w)){
            var k = kandidaten(A);
            for (var i = 0; i < k.length; i++) if (gleich(E_.w, lies(k[i][0]).w)) return k[i][1];
            return A.tipp;
          }
          return A.form === 'summe' ? summenform(E_) : A.form === 'produkt' ? produktform(E_, S) : null;
        },
        loesung: function(A){ return A.weg; } };
    }
    /* Typen mit Bruch in zwei Feldern: neu() liefert { term, text, z, n, falsch: [[Zähler, Nenner, Meldung, Stichwort]], tipp, weg }. */
    function bruchKandidaten(A){
      var S = lies('(' + A.z + ')/(' + A.n + ')').w, aus = [];
      A.falsch.forEach(function(k){
        var w = lies('(' + k[0] + ')/(' + k[1] + ')').w;
        if (!gleich(w, S) && !aus.some(function(q){ return gleich(lies('(' + q[0] + ')/(' + q[1] + ')').w, w); })) aus.push(k);
      });
      return aus;
    }
    function bruchTyp(neu){
      return { felder: ['z', 'n'], muster: '\\(=\\) Zähler {z} &nbsp;durch Nenner {n}', roh: true, neu: neu,
        eingabe: function(A){ return { z: A.z, n: A.n }; },
        fehler: function(A){ return bruchKandidaten(A).map(function(k){ return [{ z: k[0], n: k[1] }, k[3]]; }); },
        pruefen: function(A, e){
          var f = bruchPruefen(String(e.z), String(e.n), A.z, A.n, bruchKandidaten(A), A.tipp);
          return f;
        },
        loesung: function(A){ return A.weg; } };
    }

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      'zusammenfassen': termTyp(function(){
        var a, b, c, d, e, glieder, soll, falsch, v = zufall(['x', 'x', 'a', 'y']);
        if (Math.random() < 0.5){
          do { a = ohne0(-9, 9); c = ohne0(-9, 9); b = ohne0(-12, 12); d = ohne0(-12, 12); } while (a + c === 0 || b + d === 0 || a + c === 1 && b + d === 1);
          glieder = [[a, v], [b, ''], [c, v], [d, '']]; if (Math.random() < 0.5) glieder = [[a, v], [c, v], [b, ''], [d, '']].reverse();
          if (glieder[0][0] < 0 && Math.random() < 0.6) glieder.reverse();
          soll = summe([[a + c, v], [b + d, '']]);
          falsch = [[summe([[a + b + c + d, v]]), 'Nur gleichartige Glieder lassen sich zusammenfassen: Die Zahlen ohne \\(' + v + '\\) bleiben für sich.', 'gleichartige'],
            [summe([[Math.abs(a) + Math.abs(c), v], [b + d, '']]), 'Vorzeichen: Das Zeichen vor einem Glied gehört zu ihm. Rechne \\(' + tz(a) + ' ' + (c < 0 ? '-' : '+') + ' ' + Math.abs(c) + '\\) für die \\(' + v + '\\)-Glieder.', 'Vorzeichen']];
        } else {
          do { a = ohne0(-6, 6); c = ohne0(-6, 6); b = ohne0(-9, 9); d = ohne0(-9, 9); e = ohne0(-9, 9); } while (a + c === 0 || b + d === 0);
          glieder = [[a, v + '^2'], [b, v], [c, v + '^2'], [d, v], [e, '']];
          if (glieder[0][0] < 0){ glieder = [[b, v], [a, v + '^2'], [e, ''], [d, v], [c, v + '^2']]; if (b < 0) glieder = [[e, ''], [b, v], [a, v + '^2'], [d, v], [c, v + '^2']]; }
          soll = summe([[a + c, v + '^2'], [b + d, v], [e, '']]);
          falsch = [[summe([[a + b + c + d, v + '^2'], [e, '']]), '\\(' + v + '^2\\) und \\(' + v + '\\) sind nicht gleichartige Glieder. Fass sie getrennt zusammen.', 'gleichartige'],
            [summe([[a + c, v + '^4'], [b + d, v + '^2'], [e, '']]), 'Beim Addieren bleibt die Potenz, wie sie ist: \\(' + v + '^2 + ' + v + '^2 = 2' + v + '^2\\), nicht \\(' + v + '^4\\).', 'bleibt die Potenz']];
        }
        var term = summe(glieder);
        return { term: term, text: 'Vereinfache \\(' + tx(term) + '\\).', soll: soll, form: 'summe', falsch: falsch,
          tipp: 'Ordne zuerst: gleichartige Glieder nebeneinander, jedes mit seinem Vorzeichen. Dann fass sie zusammen.', weg: tx(term) + ' = ' + tx(soll) };
      }),
      'minusklammer': termTyp(function(){
        var p = ohne0(2, 12), b = ohne0(-6, 6), c = ohne0(-9, 9), vorn, soll, falsch, term, q = 0;
        if (b === 1 || b === -1) b = 2 * b;
        if (Math.random() < 0.5){ vorn = String(p); soll = summe([[-b, 'x'], [p - c, '']]); if (p - c === 0){ p += 1; vorn = String(p); soll = summe([[-b, 'x'], [p - c, '']]); }
          falsch = [[summe([[-b, 'x'], [p + c, '']]), 'Das Minus vor der Klammer kehrt <b>jedes</b> Vorzeichen in der Klammer, auch das von \\(' + tz(c) + '\\).', 'jedes'],
            [summe([[b, 'x'], [p + c, '']]), 'Minus vor der Klammer: Beim Auflösen kehren alle Vorzeichen in der Klammer. Aus \\(' + tx(lin(b, c)) + '\\) wird \\(' + tx(lin(-b, -c)) + '\\).', 'kehren']];
        } else { q = p; if (q === b) q += 1; vorn = q + 'x'; soll = summe([[q - b, 'x'], [-c, '']]);
          falsch = [[summe([[q - b, 'x'], [c, '']]), 'Das Minus vor der Klammer kehrt <b>jedes</b> Vorzeichen in der Klammer, auch das von \\(' + tz(c) + '\\).', 'jedes'],
            [summe([[q + b, 'x'], [c, '']]), 'Minus vor der Klammer: Beim Auflösen kehren alle Vorzeichen in der Klammer. Aus \\(' + tx(lin(b, c)) + '\\) wird \\(' + tx(lin(-b, -c)) + '\\).', 'kehren']];
        }
        term = vorn + ' - (' + lin(b, c) + ')';
        return { term: term, text: 'Löse die Klammer auf und vereinfache: \\(' + tx(term) + '\\).', soll: soll, form: 'summe', falsch: falsch,
          tipp: 'Schreib zuerst die Zeile ohne Klammer hin — jedes Vorzeichen in der Klammer gekehrt — und fass dann zusammen.',
          weg: tx(term) + ' = ' + tx(vorn + (b > 0 ? ' - ' : ' + ') + Math.abs(b) + 'x' + (c > 0 ? ' - ' : ' + ') + Math.abs(c)) + ' = ' + tx(soll) };
      }),
      'faktor-klammer': termTyp(function(){
        var a, b, c, d, e, f;
        do { a = zufallG(2, 5); b = zufallG(1, 4); c = ohne0(-6, 6); d = zufallG(2, 5); e = zufallG(1, 3); f = ohne0(-6, 6); } while (a * b === d * e || a * c === d * f);
        var term = a + '(' + lin(b, c) + ') - ' + d + '(' + lin(e, f) + ')';
        var soll = summe([[a * b - d * e, 'x'], [a * c - d * f, '']]);
        return { term: term, text: 'Löse die Klammern auf und vereinfache: \\(' + tx(term) + '\\).', soll: soll, form: 'summe',
          falsch: [[summe([[a * b - d * e, 'x'], [a * c + d * f, '']]), 'Vorzeichen bei der zweiten Klammer: \\(-' + d + ' \\cdot ' + (f < 0 ? '(' + f + ')' : f) + ' = ' + tz(-d * f) + '\\). Das Minus gehört zum Faktor.', 'Vorzeichen'],
            [summe([[a * b - d * e, 'x'], [c - f, '']]), 'Der Faktor multipliziert <b>jedes</b> Glied der Klammer, auch die Zahl: \\(' + a + ' \\cdot ' + (c < 0 ? '(' + c + ')' : c) + ' = ' + tz(a * c) + '\\).', 'jedes'],
            [summe([[a * b - d * e, 'x'], [a * c - f, '']]), 'Auch in der zweiten Klammer wird jedes Glied multipliziert: \\(-' + d + ' \\cdot ' + (f < 0 ? '(' + f + ')' : f) + ' = ' + tz(-d * f) + '\\).', 'jedes']],
          tipp: 'Multipliziere zuerst jede Klammer aus (vier Produkte), dann fass zusammen.',
          weg: tx(term) + ' = ' + tx(summe([[a * b, 'x'], [a * c, ''], [-d * e, 'x'], [-d * f, '']])) + ' = ' + tx(soll) };
      }),
      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      'ausmultiplizieren': termTyp(function(){
        var a, b, c, d;
        do { a = zufall([1, 1, 1, 2, 3]); c = zufall([1, 1, 2]); b = ohne0(-7, 7); d = ohne0(-7, 7); } while (a * d + b * c === 0 || (a === c && b === d));
        var term = '(' + lin(a, b) + ')(' + lin(c, d) + ')', soll = quad(a * c, a * d + b * c, b * d);
        return { term: term, text: 'Multipliziere aus und fass zusammen: \\(' + tx(term) + '\\).', soll: soll, form: 'summe',
          falsch: [[quad(a * c, 0, b * d), 'Es fehlen die gemischten Produkte: jedes Glied der ersten Klammer mit jedem der zweiten — das gibt vier Produkte.', 'jedes Glied'],
            [quad(a * c, a * d + b * c, -b * d), 'Vorzeichen beim letzten Glied: \\(' + (b < 0 ? '(' + b + ')' : b) + ' \\cdot ' + (d < 0 ? '(' + d + ')' : d) + ' = ' + tz(b * d) + '\\).', 'Vorzeichen'],
            [quad(a * c, Math.abs(a * d) + Math.abs(b * c), b * d), 'Vorzeichen bei den gemischten Produkten: \\(' + tx(summe([[a * d, 'x'], [b * c, 'x']])) + ' = ' + tx(summe([[a * d + b * c, 'x']])) + '\\).', 'Vorzeichen']],
          tipp: 'Schreib alle vier Produkte hin, bevor du zusammenfasst.',
          weg: tx(term) + ' = ' + tx(summe([[a * c, 'x^2'], [a * d, 'x'], [b * c, 'x'], [b * d, '']])) + ' = ' + tx(soll) };
      }),
      'binom': termTyp(function(){
        var art = zufall([1, 2, 2, 3]), a = zufall([1, 1, 2, 3, 4, 5]), b = zufallG(1, 9), v = zufall(['x', 'x', 'a', 'y']), term, soll, falsch, weg;
        var av = (a === 1 ? '' : a) + v, a2 = a * a, m = 2 * a * b, b2 = b * b;
        function q(p, r, s){ return summe([[p, v + '^2'], [r, v], [s, '']]); }
        if (art === 3){
          term = '(' + av + ' + ' + b + ')(' + av + ' - ' + b + ')'; soll = q(a2, 0, -b2);
          falsch = [[q(a2, 0, b2), 'Plus mal Minus: \\(' + b + ' \\cdot (-' + b + ') = -' + b2 + '\\). Die 3. binomische Formel gibt eine <b>Differenz</b> \\(a^2 - b^2\\).', 'Differenz'],
            [q(a2, -m, b2), 'Das wäre \\((' + av + ' - ' + b + ')^2\\). Hier unterscheiden sich die Klammern im Vorzeichen: Die gemischten Produkte heben sich auf.', 'heben sich auf'],
            [q(a, 0, -b2), 'Auch der Faktor vor \\(' + v + '\\) wird quadriert: \\((' + av + ')^2 = ' + a2 + v + '^2\\).', 'quadriert']];
          weg = tx(term) + ' = ' + (a === 1 ? v + '^2' : '(' + av + ')^2') + ' - ' + b + '^2 = ' + tx(soll);
        } else {
          var s = art === 1 ? 1 : -1;
          term = '(' + av + (s > 0 ? ' + ' : ' - ') + b + ')^2'; soll = q(a2, s * m, b2);
          falsch = [[q(a2, 0, b2), 'Es fehlt das doppelte Produkt \\(2 \\cdot ' + av + ' \\cdot ' + b + '\\) — das mittlere Glied.', 'mittlere'],
            [q(a2, 0, s * b2), 'Es fehlt das doppelte Produkt \\(2 \\cdot ' + av + ' \\cdot ' + b + '\\) — das mittlere Glied. Und \\(b^2\\) ist immer positiv.', 'mittlere'],
            [q(a2, s * m / 2, b2), 'Das mittlere Glied ist das <b>doppelte</b> Produkt: \\(2 \\cdot ' + av + ' \\cdot ' + b + ' = ' + m + v + '\\).', 'doppelte'],
            [q(a2, s * m, -b2), '\\(b^2 = ' + b + '^2 = ' + b2 + '\\) ist positiv; das Minus steht nur vor dem doppelten Produkt.', 'positiv'],
            [q(a, s * m, b2), 'Auch der Faktor vor \\(' + v + '\\) wird quadriert: \\((' + av + ')^2 = ' + a2 + v + '^2\\).', 'quadriert'],
            [q(a2, s * m, 2 * b), '\\(b^2 = ' + b + ' \\cdot ' + b + ' = ' + b2 + '\\), nicht \\(2 \\cdot ' + b + '\\).', 'nicht']];
          weg = tx(term) + ' = ' + (a === 1 ? v + '^2 ' : '(' + av + ')^2 ') + (s > 0 ? '+' : '-') + ' 2 \\cdot ' + av + ' \\cdot ' + b + ' + ' + b + '^2 = ' + tx(soll);
        }
        return { term: term, text: 'Multipliziere mit der passenden binomischen Formel aus: \\(' + tx(term) + '\\).', soll: soll, form: 'summe', falsch: falsch,
          tipp: 'Welche Formel passt? Bestimme zuerst \\(a\\) und \\(b\\), dann setz ein.', weg: weg };
      }),
      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      'ausklammern': termTyp(function(){
        var k, m, a, b;
        do { k = zufallG(2, 6); m = zufall([0, 1, 1, 2]); a = zufallG(1, 5); b = ohne0(-7, 7); } while (ggT(a, b) !== 1);
        var xm = m === 0 ? '' : m === 1 ? 'x' : 'x^2', hoch = function(e){ return e === 0 ? '' : e === 1 ? 'x' : 'x^' + e; };
        var term = summe([[k * a, hoch(m + 1)], [k * b, hoch(m)]]), soll = k + xm + '(' + lin(a, b) + ')';
        return { term: term, text: 'Klammere den grössten gemeinsamen Faktor aus: \\(' + tx(term) + '\\).', soll: soll, form: 'produkt',
          falsch: [[k + xm + '(' + lin(a, k * b) + ')', 'Auch das zweite Glied wird durch den ausgeklammerten Faktor geteilt: \\(' + tz(k * b) + ' : ' + k + ' = ' + tz(b) + '\\).', 'zweite Glied'],
            [k + xm + '(' + lin(k * a, b) + ')', 'Auch das erste Glied wird durch den ausgeklammerten Faktor geteilt: \\(' + k * a + ' : ' + k + ' = ' + a + '\\).', 'erste Glied']],
          tipp: 'Kontrolle durch Ausmultiplizieren: Es muss wieder der Ausgangsterm entstehen.', weg: tx(term) + ' = ' + tx(soll) };
      }),
      'zweiklammer': termTyp(function(){
        var r, s;
        do { r = ohne0(-9, 9); s = ohne0(-9, 9); } while (r + s === 0 || r === s || Math.abs(r * s) > 40);
        var term = quad(1, r + s, r * s), soll = '(' + xp(r) + ')(' + xp(s) + ')';
        return { term: term, text: 'Faktorisiere mit dem Zweiklammersatz: \\(' + tx(term) + '\\).', soll: soll, form: 'produkt',
          falsch: [['(' + xp(-r) + ')(' + xp(-s) + ')', 'Das Produkt der beiden Zahlen stimmt, aber ihre Summe ist \\(' + tz(-r - s) + '\\) statt \\(' + tz(r + s) + '\\): Kehr beide Vorzeichen.', 'Summe'],
            ['(' + xp(-r) + ')(' + xp(s) + ')', 'Multiplizier zur Kontrolle aus: Das Produkt der beiden Zahlen muss \\(' + tz(r * s) + '\\) sein, bei dir ist es \\(' + tz(-r * s) + '\\).', 'Produkt'],
            ['(' + xp(r) + ')(' + xp(-s) + ')', 'Multiplizier zur Kontrolle aus: Das Produkt der beiden Zahlen muss \\(' + tz(r * s) + '\\) sein, bei dir ist es \\(' + tz(-r * s) + '\\).', 'Produkt']],
          tipp: 'Gesucht sind zwei Zahlen mit Summe \\(' + tz(r + s) + '\\) und Produkt \\(' + tz(r * s) + '\\). Geh die Teilerpaare von \\(' + tz(r * s) + '\\) durch.',
          weg: tz(r) + ' + ' + (s < 0 ? '(' + s + ')' : s) + ' = ' + tz(r + s) + ',\\ ' + tz(r) + ' \\cdot ' + (s < 0 ? '(' + s + ')' : s) + ' = ' + tz(r * s) + ':\\quad ' + tx(term) + ' = ' + tx(soll) };
      }),
      'binom-rueck': termTyp(function(){
        /* Wurfraum (Prüfung 24.12.2026, M8): b bis 12, bei der Differenz zweier Quadrate a bis 5; a und b teilerfremd
           (sonst wäre zuerst auszuklammern). Statt bei gemeinsamem Teiler auf a = 1 zurückzufallen — das häufte
           x² − b² —, wird b neu gewürfelt. Rund 115 verschiedene Aufgaben vor Abzug der Sperrliste. */
        var art = zufall([1, 2, 3, 3, 4]), a = zufall([1, 1, 2, 3]), b, k = zufall([2, 3, 5, 7]), term, soll, falsch;
        if (art === 3) a = zufall([1, 2, 3, 4, 5]);
        do { b = zufallG(2, 12); } while (ggT(a, b) !== 1);
        var ax = (a === 1 ? '' : a) + 'x';
        if (art === 1 || art === 2){
          var s = art === 1 ? 1 : -1, kl = '(' + ax + (s > 0 ? ' + ' : ' - ') + b + ')';
          term = quad(a * a, s * 2 * a * b, b * b); soll = kl + '^2';
          falsch = [['(' + ax + ' + ' + b + ')(' + ax + ' - ' + b + ')', 'Das gibt \\(' + tx(quad(a * a, 0, -b * b)) + '\\) — nur zwei Glieder. Hier stehen drei Glieder: ein Quadrat einer Klammer.', 'drei Glieder'],
            ['(' + ax + (s > 0 ? ' - ' : ' + ') + b + ')^2', 'Vorzeichen: Das mittlere Glied \\(' + tx(summe([[s * 2 * a * b, 'x']])) + '\\) bestimmt das Zeichen in der Klammer.', 'Vorzeichen']];
        } else if (art === 3){
          term = quad(a * a, 0, -b * b); soll = '(' + ax + ' + ' + b + ')(' + ax + ' - ' + b + ')';
          falsch = [['(' + ax + ' - ' + b + ')^2', 'Das gibt ein mittleres Glied: \\(' + tx(quad(a * a, -2 * a * b, b * b)) + '\\). Eine Differenz zweier Quadrate zerfällt in \\((a + b)(a - b)\\).', 'mittleres Glied'],
            ['(' + ax + ' + ' + b + ')^2', 'Das gibt ein mittleres Glied: \\(' + tx(quad(a * a, 2 * a * b, b * b)) + '\\). Eine Differenz zweier Quadrate zerfällt in \\((a + b)(a - b)\\).', 'mittleres Glied']];
        } else {
          b = zufallG(2, 8);
          term = quad(k, 0, -k * b * b); soll = k + '(x + ' + b + ')(x - ' + b + ')';
          falsch = [['(x + ' + b + ')(x - ' + b + ')', 'Der ausgeklammerte Faktor \\(' + k + '\\) bleibt vor dem Produkt stehen.', 'bleibt'],
            [k + '(x - ' + b + ')^2', 'In der Klammer steht nach dem Ausklammern \\(x^2 - ' + b * b + '\\): eine Differenz zweier Quadrate, also \\((x + ' + b + ')(x - ' + b + ')\\).', 'Differenz']];
        }
        return { term: term, text: 'Faktorisiere vollständig: \\(' + tx(term) + '\\).', soll: soll, form: 'produkt', falsch: falsch,
          tipp: 'Erster Blick: gemeinsamer Faktor? Dann: zwei Glieder → Differenz zweier Quadrate, drei Glieder → Quadrat einer Klammer. Kontrolle durch Ausmultiplizieren.',
          weg: tx(term) + ' = ' + tx(soll) };
      }),
      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      'defmenge': { felder: ['d'], muster: '\\(D = \\mathbb{R} \\setminus\\) { {d} }', roh: true,
        neu: function(){
          var art = zufall([1, 2, 3]), p = zufallG(1, 9), q, nenner, d, fakt, zaehler = zufall(['x + 1', '2x', '3', 'x - 1', '5x', 'x + 4']);
          if (art === 1){ nenner = quad(1, 0, -p * p); d = [-p, p]; fakt = '(x + ' + p + ')(x - ' + p + ')'; }
          else if (art === 2){ p = ohne0(-9, 9); nenner = quad(1, p, 0); d = [0, -p]; fakt = 'x(' + xp(p) + ')'; }
          else { do { p = ohne0(-7, 7); q = ohne0(-7, 7); } while (p === q || p + q === 0); nenner = quad(1, -(p + q), p * q); d = [p, q]; fakt = '(' + xp(-p) + ')(' + xp(-q) + ')'; }
          var term = '(' + zaehler + ')/(' + nenner + ')';
          return { term: term, art: art, dsoll: d, fakt: fakt, text: 'Bestimme die Definitionsmenge von \\(' + tx(term) + '\\). Gib die ausgeschlossenen Zahlen an.' }; },
        eingabe: function(A){ return { d: dText(A.dsoll) }; },
        fehler: function(A){
          var k = [[{ d: String(A.dsoll[0]) }, 'jeder Faktor'], [{ d: dText(A.dsoll.map(function(v){ return -v; })) }, 'Vorzeichen']];
          if (A.art === 1) k.pop();
          if (A.art === 2) k[1] = [{ d: dText([0, -A.dsoll[1]]) }, 'Vorzeichen'];
          return k; },
        pruefen: function(A, e){
          var m = menge(String(e.d));
          if (m.leer || m.kaputt) return '~Gib die ausgeschlossenen Zahlen mit Strichpunkt getrennt ein, zum Beispiel <code>-3; 0</code>.';
          if (mengeGleich(m, A.dsoll)) return null;
          if (m.werte.length < A.dsoll.length && m.werte.every(function(w){ return A.dsoll.some(function(v){ return gl(v, w); }); })) return 'Es fehlt eine Zahl: Der Nenner ist \\(' + tx(A.fakt) + '\\), und jeder Faktor kann null werden.';
          if (m.werte.every(function(w){ return A.dsoll.some(function(v){ return gl(Math.abs(v), Math.abs(w)); }); })) return 'Vorzeichen: Der Nenner ist \\(' + tx(A.fakt) + '\\). Setz jeden Faktor gleich null und löse nach \\(x\\) auf.';
          return 'Faktorisiere den Nenner: \\(' + tx(A.fakt) + '\\). Wo wird ein Faktor null?'; },
        loesung: function(A){ return tx(A.term.split('/')[1].replace(/^\(|\)$/g, '')) + ' = ' + tx(A.fakt) + ' = 0 \\ \\Rightarrow\\ ' + dTex(A.dsoll); } },
      'kuerzen': bruchTyp(function(){
        var art = zufall([1, 2, 3, 4]), p = zufallG(2, 9), k = zufallG(2, 6), s = zufall([1, -1]), term, z_, n_, falsch, weg;
        var plus = '(x + ' + p + ')', minus = '(x - ' + p + ')', A_ = s > 0 ? plus : minus, B_ = s > 0 ? minus : plus;
        if (art === 1){        // (x² − p²)/(x² ± 2px + p²)
          term = '(' + quad(1, 0, -p * p) + ')/(' + quad(1, s * 2 * p, p * p) + ')'; z_ = xp(-s * p); n_ = xp(s * p);
          falsch = [['-' + p * p, summe([[s * 2 * p, 'x'], [p * p, '']]), 'Aus Summen kürzt man nicht: \\(x^2\\) ist oben und unten nur ein Summand. Zuerst faktorisieren, dann gemeinsame Faktoren kürzen.', 'Faktoren'],
            ['1', '1', 'Zähler und Nenner sind verschieden: oben eine Differenz zweier Quadrate, unten das Quadrat einer Klammer. Es bleibt ein Bruch.', 'verschieden']];
          weg = tx(term) + ' = ' + tx('(' + plus + minus + ')/(' + A_ + '^2)') + ' = ' + tx('(' + z_ + ')/(' + n_ + ')');
        } else if (art === 2){ // (kx ± kp)/(x² − p²)
          term = '(' + lin(k, s * k * p) + ')/(' + quad(1, 0, -p * p) + ')'; z_ = String(k); n_ = xp(-s * p);
          falsch = [[String(k), xp(s * p), 'Gekürzt wird der Faktor \\(' + tx(A_) + '\\); im Nenner bleibt \\(' + tx(B_) + '\\).', 'bleibt'],
            [lin(k, s * k), summe([[1, 'x^2'], [-p, '']]), 'Aus Summen kürzt man nicht. Klammere oben \\(' + k + '\\) aus und zerlege den Nenner in \\((x + ' + p + ')(x - ' + p + ')\\).', 'Summen']];
          weg = tx(term) + ' = ' + tx('(' + k + A_ + ')/(' + plus + minus + ')') + ' = ' + tx(z_ + '/(' + n_ + ')');
        } else if (art === 3){ // (x² ± px)/(x² − p²)
          term = '(' + quad(1, s * p, 0) + ')/(' + quad(1, 0, -p * p) + ')'; z_ = 'x'; n_ = xp(-s * p);
          falsch = [['x', xp(s * p), 'Gekürzt wird der Faktor \\(' + tx(A_) + '\\); im Nenner bleibt \\(' + tx(B_) + '\\).', 'bleibt'],
            [summe([[s * p, 'x']]), String(-p * p), 'Aus Summen kürzt man nicht: \\(x^2\\) ist oben und unten nur ein Summand. Klammere oben \\(x\\) aus.', 'Summen']];
          weg = tx(term) + ' = ' + tx('(x' + A_ + ')/(' + plus + minus + ')') + ' = ' + tx('x/(' + n_ + ')');
        } else {               // (x² ± 2px + p²)/(kx ± kp)
          term = '(' + quad(1, s * 2 * p, p * p) + ')/(' + lin(k, s * k * p) + ')'; z_ = xp(s * p); n_ = String(k);
          falsch = [['1', String(k), 'Im Zähler steht der Faktor \\(' + tx(A_) + '\\) zweimal. Einer wird gekürzt, einer bleibt.', 'zweimal'],
            [xp(s * 2 * p), String(k), 'Aus Summen kürzt man nicht. Zerlege den Zähler in \\(' + tx(A_ + '^2') + '\\) und klammere unten \\(' + k + '\\) aus.', 'Summen']];
          weg = tx(term) + ' = ' + tx('(' + A_ + '^2)/(' + k + A_ + ')') + ' = ' + tx('(' + z_ + ')/' + n_);
        }
        return { term: term, text: 'Kürze vollständig: \\(' + tx(term) + '\\).', z: z_, n: n_, falsch: falsch,
          tipp: 'Faktorisiere Zähler und Nenner und kürze dann die gemeinsamen Faktoren.', weg: weg };
      }),
      /* ── Kapitel 5 ─────────────────────────────────────────────── */
      'bruch-add': bruchTyp(function(){
        var a, b, p, q, s = zufall([1, -1, -1]);
        do { a = zufallG(1, 6); b = zufallG(1, 6); p = ohne0(-6, 6); q = ohne0(-6, 6); } while (p === q || a + s * b === 0 || a * q + s * b * p === 0);
        var term = a + '/(' + xp(p) + ') ' + (s > 0 ? '+' : '-') + ' ' + b + '/(' + xp(q) + ')';
        var z_ = lin(a + s * b, a * q + s * b * p), n_ = '(' + xp(p) + ')(' + xp(q) + ')';
        var falsch = [[String(a + s * b), n_, 'Die Zähler müssen mit erweitert werden: Der erste Bruch wird mit \\(' + tx('(' + xp(q) + ')') + '\\) erweitert, der zweite mit \\(' + tx('(' + xp(p) + ')') + '\\).', 'erweitert'],
          [String(a + s * b), lin(2, p + q), 'Brüche ' + (s > 0 ? 'addiert man nicht «Zähler plus Zähler, Nenner plus Nenner»' : 'subtrahiert man nicht, indem man Zähler und Nenner einzeln verrechnet') + '. Bring beide auf den Hauptnenner \\(' + tx(n_) + '\\).', 'Hauptnenner']];
        if (s < 0) falsch.push([String(a - b), String(p - q), 'Brüche subtrahiert man nicht «Zähler minus Zähler, Nenner minus Nenner». Bring beide auf den Hauptnenner \\(' + tx(n_) + '\\).', 'Hauptnenner']);
        if (s < 0) falsch.push([lin(a - b, a * q + b * p), n_, 'Vorzeichen: Das Minus gilt für den ganzen zweiten Zähler \\(' + b + tx('(' + xp(p) + ')') + '\\), also \\(-' + b + ' \\cdot ' + (p < 0 ? '(' + p + ')' : p) + ' = ' + tz(-b * p) + '\\).', 'Vorzeichen']);
        return { term: term, text: (s > 0 ? 'Addiere' : 'Subtrahiere') + ': \\(' + tx(term) + '\\). Den Nenner kannst du als Produkt stehen lassen.', z: z_, n: n_, falsch: falsch,
          tipp: 'Hauptnenner \\(' + tx(n_) + '\\): Erweitere jeden Bruch mit dem fehlenden Faktor, dann fass die Zähler zusammen.',
          weg: tx(term) + ' = \\dfrac{' + a + tx('(' + xp(q) + ')') + (s > 0 ? ' + ' : ' - ') + b + tx('(' + xp(p) + ')') + '}{' + tx(n_) + '} = ' + tx('(' + z_ + ')/(' + n_ + ')') };
      }),
      'bruch-hn': bruchTyp(function(){
        var a, b, p, s = zufall([1, -1]), v = zufall([1, 1, -1]);       // a/(x² − p²) ± b/(x + s·p)
        a = zufallG(1, 9); b = zufallG(1, 4); p = zufallG(1, 6);
        // Zähler: a ± b(x − s·p) = ±b·x + (a ∓ b·s·p). Kürzbar wäre der Bruch, wenn der Zähler bei x = ±p null würde — dann a erhöhen.
        var c1 = v * b, c0 = a - v * b * s * p;
        while (c1 * (-s * p) + c0 === 0 || c1 * (s * p) + c0 === 0){ a += 1; c0 = a - v * b * s * p; }
        var term = a + '/(' + quad(1, 0, -p * p) + ') ' + (v > 0 ? '+' : '-') + ' ' + b + '/(' + xp(s * p) + ')';
        var z_ = lin(c1, c0), n_ = '(x + ' + p + ')(x - ' + p + ')';
        var falsch = [[String(a + v * b), n_, 'Der zweite Bruch muss mit \\(' + tx('(' + xp(-s * p) + ')') + '\\) erweitert werden — auch sein Zähler.', 'erweitert'],
          // Bei der Subtraktion fallen zwei Fehler auf denselben Zähler: falscher Erweiterungsfaktor und Minus nur
          // auf das erste Glied. Die Meldung nennt dann beide.
          [lin(c1, a + v * b * s * p), n_, v > 0
            ? 'Erweitert wird mit dem Faktor, der dem zweiten Nenner <b>fehlt</b>: \\(' + tx('(' + xp(-s * p) + ')') + '\\), nicht \\(' + tx('(' + xp(s * p) + ')') + '\\).'
            : 'Zwei mögliche Ursachen. Entweder gilt das Minus nicht für den ganzen zweiten Zähler \\(' + (b === 1 ? '' : b) + tx('(' + xp(-s * p) + ')') + '\\): \\(-' + b + ' \\cdot ' + (-s * p < 0 ? '(' + (-s * p) + ')' : -s * p) + ' = ' + tz(b * s * p) + '\\). Oder du hast mit \\(' + tx('(' + xp(s * p) + ')') + '\\) erweitert statt mit dem Faktor, der dem zweiten Nenner <b>fehlt</b>: \\(' + tx('(' + xp(-s * p) + ')') + '\\).', 'fehlt']];
        return { term: term, text: (v > 0 ? 'Addiere' : 'Subtrahiere') + ': \\(' + tx(term) + '\\). Den Nenner kannst du als Produkt stehen lassen.', z: z_, n: n_, falsch: falsch,
          tipp: 'Faktorisiere zuerst \\(' + tx(quad(1, 0, -p * p)) + ' = ' + tx(n_) + '\\). Das ist der Hauptnenner; nur der zweite Bruch wird erweitert.',
          weg: tx(term) + ' = \\dfrac{' + a + (v > 0 ? ' + ' : ' - ') + (b === 1 ? '' : b) + tx('(' + xp(-s * p) + ')') + '}{' + tx(n_) + '} = ' + tx('(' + z_ + ')/(' + n_ + ')') };
      })
    };

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false;
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        for (var v = 0; v < 40 && gesperrt(A); v++) A = T.neu();
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '\\}'), '<input type="text" inputmode="text" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="' +
            ({ t: 'Term', z: 'Zähler', n: 'Nenner', d: 'ausgeschlossene Zahlen' })[f] + '" data-f="' + f + '">'); });
        ein.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        setzen(auf); setzen(ein);
      }
      function pruefen(){
        if (geloest) return;
        var e = {}, leer = false;
        ein.querySelectorAll('input').forEach(function(i){ e[i.dataset.f] = i.value; if (!i.value.trim()) leer = true; });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = 'Fülle alle Felder aus.'; return; }
        var f = T.pruefen(A, e);
        if (f !== null && f.charAt(0) === '~'){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = f.slice(1); return; }
        versuche++;
        if (f === null){
          serie = versuche === 1 ? serie + 1 : 0; geloest = true;
          rueck.className = 'ue-rueck richtig';
          rueck.innerHTML = '✓ Richtig <button type="button" class="ue-weiter">Nächste</button>';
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
