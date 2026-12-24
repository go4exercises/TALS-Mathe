<script>
/* Leitprogramm Struktur-Blick (Schwerpunktfach 1.1) — Regel-Prüfstand (Kapitel 1) und Flächen-Umbau (Kapitel 3) mit
   Aufgabenleiste, Term-Umformer mit Wertprobe (Kapitel 2 und 4), Übungen mit Rückmeldung.
   Termkern (lesen, exakt vergleichen, Form prüfen), Aufgabenleiste, Umformer und Übungsgerüst sind aus dem
   Leitprogramm Algebraische Terme übernommen (scripts/lp/algebraische-terme/seite.js); neu sind die beiden
   Simulationen, das Feld für eine Zahl als Bruch (Doppelbrüche), die Zahlen-Typen der Übungen und die Sperrliste
   mit zwei Vergleichsarten (Terme nach Wert, Zahlenaufgaben nach Schreibweise).
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = der Term, linke Seite, erster Baustein a · orange = die
   Regel, der Schritt, rechte Seite, zweiter Baustein b · grün = Ergebnis · rot = Fehler. */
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
    /* Jeder Faktor muss selbst fertig sein: «((x + 2) + 5)((x + 2) − 5)» ist die Zwischenzeile, nicht das Ergebnis (Prüfung 24.12.2026, M2). */
    if (f.some(function(q){ return (q.t === 'add' || q.t === 'sub') && summenformK(q) !== null; })) return 'Gleichwertig, aber die Klammern sind noch nicht fertig: Löse die inneren Klammern auf und fass gleichartige Glieder zusammen.';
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
      if (!vars.length){ regler.disabled = true; rName.textContent = 'x'; rWert.textContent = '–';
        probe.innerHTML = 'Wertprobe: Dieser Term enthält keine Variable — hier gibt es nichts einzusetzen.'; return; }
      regler.disabled = false;
      vars.forEach(function(v, j){ env[v] = j === 0 ? +regler.value : j + 2; if (j) fest.push(v + ' = ' + (j + 2)); });
      rName.textContent = vars[0]; rWert.textContent = z(+regler.value);
      var w0 = num(start, env), w1 = num(lies(letzterTerm()).baum, env);
      var gleichW = w0 !== null && w1 !== null && w0[0] === w1[0] && w0[1] === w1[1];
      probe.innerHTML = 'Wertprobe mit <span class="tx-blau">' + vars[0] + ' = ' + z(+regler.value) + '</span>' + (fest.length ? ' (' + fest.join(', ') + ')' : '') +
        ': Ausgangsterm <b>' + ratText(w0) + '</b>; letzte Zeile <b>' + ratText(w1) + '</b>' +
        (w0 === null ? ' — hier ist der Ausgangsterm nicht definiert: Ein Nenner wird null.' : gleichW ? ' — gleicher Wert ✓' : '');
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
        wahl.innerHTML = '<div class="uf-loesung">\\(' + tx(knoten(pfad[0]).t) + ' = ' + tx(K.t) + '\\)' + (A.bed ? ' &nbsp; ' + A.bed : '') + '</div>';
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

  /* QF: eine Zahl als gekürzter Bruch «p/q» oder ganze Zahl in einem Feld (Doppelbrüche aus Zahlen). */
  function bruchZahl(s){
    s = String(s).trim().replace(/\u2212/g, '-').replace(/\s+/g, '');
    var m = s.match(/^(-?\d+)(?:\/(\d+))?$/);
    if (!m) return null;
    var p = parseInt(m[1], 10), q = m[2] ? parseInt(m[2], 10) : 1;
    if (q === 0) return null;
    return { p: p, q: q, gekuerzt: ggT(p, q) === 1 };
  }
  function bruchZahlPruefen(text, P, Q, fehler, tipp){
    if (!String(text).trim()) return '~Gib eine Zahl ein.';
    var b = bruchZahl(text);
    if (!b) return '~Schreib eine ganze Zahl oder einen Bruch mit Schrägstrich, zum Beispiel <code>5</code> oder <code>3/4</code>.';
    if (b.p * Q !== P * b.q){
      for (var i = 0; fehler && i < fehler.length; i++) if (b.p * fehler[i][1] === fehler[i][0] * b.q) return fehler[i][2];
      return tipp || 'Noch nicht richtig. Rechne Zähler und Nenner des grossen Bruchs einzeln nach.';
    }
    if (!b.gekuerzt) return 'Der Wert stimmt, aber der Bruch ist noch nicht vollständig gekürzt.';
    return null;
  }
  function QF(P, Q, nach, o){
    o = o || {};
    return { muster: '\\(=\\) «q»', beispiel: { q: Q === 1 ? String(P) : P + '/' + Q }, nach: nach, op: o.op, schmal: true, namen: { q: 'Zahl oder Bruch' },
      pruef: function(e){ return bruchZahlPruefen(e.q, P, Q, o.fehler, o.tipp); } };
  }

  var R = { b1: '1. binomische Formel', b2: '2. binomische Formel', b3: '3. binomische Formel', aus: 'ausklammern', zus: 'zusammenfassen',
    fakt: 'faktorisieren', kuerz: 'kürzen', kehr: 'mal Kehrwert', erw: 'erweitern', zks: 'Zweiklammersatz' };
  var AUS_SUMMEN = '!Aus Summen kürzt man nicht: Gekürzt werden nur Faktoren, die den <b>ganzen</b> Zähler und den <b>ganzen</b> Nenner teilen. ';

  /* ---------- Kapitel 1: Regel-Prüfstand ----------
     Fünf «Regeln», je eine linke und eine rechte Seite; zwei Regler setzen a und b ein. Die Aufgabe wählt die Regel
     und den Bereich der Regler. Bei den Wurzelregeln (quad) springen die Regler von Quadratzahl zu Quadratzahl.
     Massstab der Balken: grösster Betrag beider Seiten über den ganzen Bereich der Regler dieser Aufgabe (Prüfung
     24.12.2026, H2/M10: mit einem festen Massstab liefen die Balken aus dem Bild oder blieben unsichtbar).
     Nicht die Zahlen der Clips (2 und 3; 25 und 144; 36 und 64). */
  (function(){
    var fig = document.getElementById('sim1'); if (!fig) return;
    var svg = fig.querySelector('svg'), ra = fig.querySelector('[data-p=a]'), rb = fig.querySelector('[data-p=b]'),
        va = fig.querySelector('[data-v=a]'), vb = fig.querySelector('[data-v=b]'), formel = fig.querySelector('div.sim-formel'),
        kopf = fig.querySelector('.pb-regel');
    svg.setAttribute('viewBox', '0 0 420 132');
    function r3(v){ return Math.round(v * 1000) / 1000; }
    var REGELN = {
      'q+': { tex: '(a + b)^2 \\;\\overset{?}{=}\\; a^2 + b^2', l: function(a, b){ return (a + b) * (a + b); }, r: function(a, b){ return a * a + b * b; },
              lt: function(a, b){ return '(' + a + ' + ' + b + ')² = ' + (a + b) + '²'; }, rt: function(a, b){ return a + '² + ' + b + '² = ' + a * a + ' + ' + b * b; } },
      'q-': { tex: '(a - b)^2 \\;\\overset{?}{=}\\; a^2 - b^2', l: function(a, b){ return (a - b) * (a - b); }, r: function(a, b){ return a * a - b * b; },
              lt: function(a, b){ return '(' + a + ' − ' + b + ')² = ' + (a - b < 0 ? '(' + z(a - b) + ')' : a - b) + '²'; }, rt: function(a, b){ return a + '² − ' + b + '² = ' + a * a + ' − ' + b * b; } },
      'q*': { tex: '(a \\cdot b)^2 \\;\\overset{?}{=}\\; a^2 \\cdot b^2', l: function(a, b){ return a * b * a * b; }, r: function(a, b){ return a * a * b * b; },
              lt: function(a, b){ return '(' + a + ' · ' + b + ')² = ' + a * b + '²'; }, rt: function(a, b){ return a + '² · ' + b + '² = ' + a * a + ' · ' + b * b; } },
      'w+': { tex: '\\sqrt{a + b} \\;\\overset{?}{=}\\; \\sqrt{a} + \\sqrt{b}', quad: true, l: function(a, b){ return Math.sqrt(a + b); }, r: function(a, b){ return Math.sqrt(a) + Math.sqrt(b); },
              lt: function(a, b){ return '√(' + a + ' + ' + b + ') = √' + (a + b); }, rt: function(a, b){ return '√' + a + ' + √' + b; } },
      'w*': { tex: '\\sqrt{a \\cdot b} \\;\\overset{?}{=}\\; \\sqrt{a} \\cdot \\sqrt{b}', quad: true, l: function(a, b){ return Math.sqrt(a * b); }, r: function(a, b){ return Math.sqrt(a) * Math.sqrt(b); },
              lt: function(a, b){ return '√(' + a + ' · ' + b + ') = √' + a * b; }, rt: function(a, b){ return '√' + a + ' · √' + b; } }
    };
    var regel = 'q+', merk = { lo: null, hi: null }, gross = 1;
    function w_(r){ var v = +r.value; return REGELN[regel].quad ? v * v : v; }     // Reglerstand → eingesetzte Zahl
    function zust(){
      var a = w_(ra), b = w_(rb), G = REGELN[regel];
      return { regel: regel, a: a, b: b, l: r3(G.l(a, b)), r: r3(G.r(a, b)), lo: merk.lo, hi: merk.hi };
    }
    function setzeRegel(k, a, b, amax, bmax){
      regel = k; var G = REGELN[k], i, j, f = function(v){ return G.quad ? v * v : v; };
      [[ra, a, amax], [rb, b, bmax]].forEach(function(p){ var v = G.quad ? Math.round(Math.sqrt(p[1])) : p[1]; p[0].max = p[2]; p[0].value = v; p[0].defaultValue = v; });
      gross = 1;
      for (i = 0; i <= amax; i++) for (j = 0; j <= bmax; j++) gross = Math.max(gross, Math.abs(G.l(f(i), f(j))), Math.abs(G.r(f(i), f(j))));
      kopf.innerHTML = 'Auf dem Prüfstand: \\(' + G.tex + '\\)'; setzen(kopf);
      merk.lo = null; merk.hi = null;
      zeichnen();
    }
    function balken(y, w, klasse, name, wert){
      el(svg, 'text', { x: 6, y: y + 17, 'class': 'pb-t' }, name);
      el(svg, 'rect', { x: 66, y: y, width: Math.max(w, 1.5), height: 24, rx: 3, 'class': klasse });
      el(svg, 'text', { x: 66 + Math.max(w, 1.5) + 7, y: y + 17, 'class': 'pb-t pb-zahl' }, wert);
    }
    function zeichnen(){
      var s = zust(), G = REGELN[regel];
      if (merk.lo === null || s.b < merk.lo) merk.lo = s.b;
      if (merk.hi === null || s.b > merk.hi) merk.hi = s.b;
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      var B = 280;
      var gleichS = gl(s.l, s.r);
      balken(18, Math.abs(s.l) / gross * B, 'pb-l', 'links', z(s.l));
      balken(60, Math.abs(s.r) / gross * B, s.r < 0 ? 'pb-neg' : 'pb-r', 'rechts', z(s.r));
      el(svg, 'text', { x: 66, y: 118, 'class': 'pb-t ' + (gleichS ? 'pb-gleich' : 'pb-ungleich') },
        gleichS ? 'beide Seiten gleich' : 'Unterschied: ' + z(r3(Math.abs(s.l - s.r))));
      va.textContent = s.a; vb.textContent = s.b;
      formel.innerHTML = 'links: <span class="tx-blau">' + G.lt(s.a, s.b) + ' = ' + z(s.l) + '</span><br>rechts: <span class="tx-orange">' + G.rt(s.a, s.b) + ' = ' + z(s.r) + '</span>';
      pr();
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ merk.lo = null; merk.hi = null; }, danach: 'dem Kontrollclip' };
    var pr = function(){};
    function auf(k, a, b, amax, bmax, text, ok){ return { text: text, setup: function(){ setzeRegel(k, a, b, amax, bmax); }, ok: function(s){ return s.regel === k && ok(s); } }; }
    pr = Leiste(fig, [
      auf('q+', 2, 1, 10, 10, 'Stell \\(a\\) und \\(b\\) so ein, dass links \\(64\\) steht und der Unterschied der beiden Seiten \\(30\\) beträgt.',
        function(s){ return s.l === 64 && Math.abs(s.l - s.r) === 30; }),
      auf('q+', 4, 3, 10, 10, 'Gibt es Einstellungen, bei denen beide Seiten gleich sind? Finde eine.',
        function(s){ return s.l === s.r; }),
      auf('q*', 4, 2, 4, 10, 'Jetzt ein Produkt in der Klammer. Zieh \\(b\\) einmal über den ganzen Bereich von \\(0\\) bis \\(10\\). Achte auf die beiden Balken.',
        function(s){ return s.a >= 1 && s.lo === 0 && s.hi === 10; }),
      auf('w+', 16, 16, 15, 15, 'Wurzel aus einer Summe. Die Regler springen jetzt von Quadratzahl zu Quadratzahl. Stell ein, dass links genau \\(17\\) steht und rechts genau \\(23\\).',
        function(s){ return s.l === 17 && s.r === 23; }),
      auf('w*', 25, 25, 6, 6, 'Wurzel aus einem Produkt: Beide Seiten sollen \\(6\\) zeigen, und \\(a\\) und \\(b\\) sollen verschieden sein.',
        function(s){ return s.a !== s.b && s.l === 6 && s.r === 6; }),
      auf('q-', 5, 2, 10, 10, 'Lass \\(a = 5\\) stehen. Für welches \\(b\\) grösser als \\(0\\) zeigen beide Seiten dasselbe? Stell es ein. Beweist dieser Treffer die Regel?',
        function(s){ return s.a === 5 && s.b > 0 && s.l === s.r; })
    ], sim);
    ra.addEventListener('input', zeichnen); rb.addEventListener('input', zeichnen);
  })();

  /* ---------- Kapitel 2: Bausteine sehen (Umformer) ----------
     Nicht die Terme der Clips (4x² + 12xy + 9y², 9a² − 4b², (x + 1)² − 9; Kontrolle: x² + 10xy + 25y², 49a² − 4b², (x + 3)² − 16).
     Aufgaben 4 bis 6 variieren den Baustein «Klammer» (Prüfung 24.12.2026, M7): Klammer hinten, zwei Klammern, Klammer im Quadrat einer Summe. */
  umformerSim('sim2', [
    { text: 'Faktorisiere \\(25x^2 - 20xy + 4y^2\\).', k: {
      a: { t: '25x^2-20xy+4y^2', w: [['als Quadrat lesen: Bausteine \\(5x\\) und \\(2y\\), Mittelglied prüfen', 'b', R.b2],
        ['als \\((5x - 2y)(5x + 2y)\\) schreiben', '!Das ist die 3. binomische Formel. Sie ergibt \\(25x^2 - 4y^2\\): kein Mittelglied und ein Minus vor \\(4y^2\\).'],
        ['einen gemeinsamen Faktor ausklammern', '!Die drei Glieder haben keinen gemeinsamen Faktor: \\(25\\), \\(20\\) und \\(4\\) haben nur den Teiler \\(1\\) gemeinsam, und im ersten Glied fehlt \\(y\\).']] },
      b: { frage: 'Bausteine: \\(25x^2 = (5x)^2\\) und \\(4y^2 = (2y)^2\\). Prüfe das Mittelglied \\(2 \\cdot 5x \\cdot 2y\\) und schreib das Quadrat:',
        feld: TF('(5x-2y)^2', 'produkt', 'c', { fehler: [['(5x+2y)^2', 'Das Mittelglied \\(-20xy\\) ist negativ: In der Klammer steht ein Minus.'], ['(25x-4y)^2', 'Die Bausteine sind die Wurzeln der äusseren Glieder: \\(5x\\) und \\(2y\\), nicht \\(25x\\) und \\(4y\\).']] }) },
      c: { t: '(5x-2y)^2', L: 'T' } } },
    { text: 'Faktorisiere \\(16a^2 - 49b^2\\).', k: {
      a: { t: '16a^2-49b^2', w: [['Differenz zweier Quadrate: Bausteine \\(4a\\) und \\(7b\\)', 'b', R.b3],
        ['als \\((4a - 7b)^2\\) schreiben', '!\\((4a - 7b)^2\\) hätte ein Mittelglied \\(-56ab\\) und \\(+49b^2\\). Hier stehen nur zwei Glieder mit einem Minus dazwischen.'],
        ['als \\((16a + 49b)(16a - 49b)\\) schreiben', '!Die Bausteine sind die Wurzeln: \\(16a^2 = (4a)^2\\), \\(49b^2 = (7b)^2\\).']] },
      b: { frage: 'Schreib \\((u + v)(u - v)\\) mit den Bausteinen \\(u = 4a\\), \\(v = 7b\\):',
        feld: TF('(4a+7b)(4a-7b)', 'produkt', 'c', { fehler: [['(4a-7b)^2', 'Einmal Plus, einmal Minus: \\((u + v)(u - v)\\).'], ['(4a+7b)^2', 'Einmal Plus, einmal Minus: \\((u + v)(u - v)\\).']] }) },
      c: { t: '(4a+7b)(4a-7b)', L: 'T' } } },
    { text: 'Multipliziere aus: \\((3x + 4y)^2\\).', k: {
      a: { t: '(3x+4y)^2', w: [['1. binomische Formel mit den Bausteinen \\(3x\\) und \\(4y\\)', 'b', R.b1],
        ['jedes Glied quadrieren: \\(9x^2 + 16y^2\\)', '!Das Quadrat verteilt sich nicht über eine Summe. Probe mit \\(x = 2\\), \\(y = 1\\): \\(10^2 = 100\\), aber \\(36 + 16 = 52\\).'],
        ['\\(3x^2 + 24xy + 4y^2\\)', '!Der Baustein ist \\(3x\\), also \\((3x)^2 = 9x^2\\): Im Produkt \\(3 \\cdot x\\) wird jeder Faktor quadriert. Ebenso \\((4y)^2 = 16y^2\\).']] },
      b: { t: '(3x)^2+2*3x*4y+(4y)^2', feld: TF('9x^2+24xy+16y^2', 'summe', 'c', { fehler: [['9x^2+12xy+16y^2', 'Das Mittelglied ist das <b>doppelte</b> Produkt der Bausteine.'], ['9x^2+16y^2', 'Es fehlt das doppelte Produkt der Bausteine.']] }) },
      c: { t: '9x^2+24xy+16y^2', L: 'T' } } },
    { text: 'Faktorisiere \\(25 - (x + 2)^2\\).', k: {
      a: { t: '25-(x+2)^2', w: [['die Klammer als <b>einen</b> Baustein lesen: \\(5^2 - u^2\\) mit \\(u = x + 2\\)', 'b', R.b3],
        ['zuerst ausmultiplizieren', 'd', R.b1, 'Geht auch. Es ist der längere Weg: Danach musst du neu faktorisieren.'],
        ['als \\((5 - (x + 2))^2\\) schreiben', '!Zwei Quadrate mit einem Minus dazwischen sind \\((u + v)(u - v)\\), nicht \\((u - v)^2\\).']] },
      b: { t: '(5+(x+2))(5-(x+2))', feld: TF('(x+7)(3-x)', 'produkt', 'e', { op: 'in den Klammern ' + R.zus,
        fehler: [['(x+7)(x+3)', 'Minusklammer: \\(5 - (x + 2) = 5 - x - 2\\).'], ['(x+7)(7-x)', 'Minusklammer: \\(5 - (x + 2) = 5 - x - 2\\).']] }) },
      d: { t: '25-(x^2+4x+4)', feld: TF('-x^2-4x+21', 'summe', 'd2', { op: 'Minusklammer, ' + R.zus,
        fehler: [['-x^2+4x+29', 'Das Minus kehrt jedes Vorzeichen in der Klammer.'], ['-x^2-4x+29', 'Aus \\(+4\\) in der Minusklammer wird \\(-4\\): \\(25 - 4 = 21\\).']] }) },
      d2: { t: '-x^2-4x+21', feld: TF('(x+7)(3-x)', 'produkt', 'e', { op: '\\(-1\\) ' + R.aus + ', ' + R.zks, tipp: 'Klammere zuerst \\(-1\\) aus: \\(-(x^2 + 4x - 21)\\). Gesucht sind dann zwei Zahlen mit dem Produkt \\(-21\\) und der Summe \\(4\\).' }) },
      e: { t: '(x+7)(3-x)', L: 'T' } } },
    { text: 'Vereinfache \\((2a + b)^2 - (a - b)^2\\) zu einem Produkt.', k: {
      a: { t: '(2a+b)^2-(a-b)^2', w: [['als Differenz zweier Quadrate lesen: \\(u^2 - v^2 = (u + v)(u - v)\\) mit zwei Klammern als Bausteinen', 'b', R.b3],
        ['beide Quadrate ausmultiplizieren', 'd', R.b1 + ', ' + R.b2, 'Geht auch. Achte auf die Minusklammer.'],
        ['\\(4a^2 + b^2 - a^2 - b^2 = 3a^2\\) rechnen', '!Beide Mittelglieder fehlen. Probe mit \\(a = 3\\), \\(b = 1\\): \\(7^2 - 2^2 = 45\\), aber \\(3 \\cdot 3^2 = 27\\).']] },
      b: { t: '((2a+b)+(a-b))((2a+b)-(a-b))', feld: TF('3a(a+2b)', 'produkt', 'e', { op: 'in den Klammern ' + R.zus,
        fehler: [['3a^2', 'In der zweiten Klammer steht eine Minusklammer: \\(b - (-b) = 2b\\).'], ['3a(a+b)', 'In der zweiten Klammer steht eine Minusklammer: \\(b - (-b) = 2b\\).']] }) },
      d: { t: '4a^2+4ab+b^2-(a^2-2ab+b^2)', feld: TF('3a^2+6ab', 'summe', 'd2', { op: 'Minusklammer, ' + R.zus,
        fehler: [['3a^2+2ab', 'Aus \\(-2ab\\) in der Minusklammer wird \\(+2ab\\).'], ['3a^2+6ab+2b^2', 'Das Minus kehrt jedes Vorzeichen in der Klammer: \\(b^2 - b^2 = 0\\).']] }) },
      d2: { t: '3a^2+6ab', feld: TF('3a(a+2b)', 'produkt', 'e', { op: R.aus }) },
      e: { t: '3a(a+2b)', L: 'T' } } },
    { text: 'Faktorisiere \\((x + y)^2 + 2(x + y) + 1\\).', k: {
      a: { t: '(x+y)^2+2(x+y)+1', w: [['die Klammer als <b>einen</b> Baustein lesen: \\(u^2 + 2u + 1\\) mit \\(u = x + y\\)', 'b', R.b1],
        ['als \\((x + y + 1)(x + y - 1)\\) schreiben', '!Das wäre \\(u^2 - 1\\). Hier stehen drei Glieder mit einem Mittelglied.'],
        ['\\((x + y)\\) ausklammern: \\((x + y)(x + y + 2)\\), fertig', '!Die \\(+1\\) am Schluss gehört zum Term: \\((x + y)(x + y + 2)\\) ist nur der Anfang \\(u^2 + 2u\\).']] },
      b: { frage: 'Mit \\(u = x + y\\) steht da \\(u^2 + 2u + 1\\). Die Bausteine sind \\(u\\) und \\(1\\), das Mittelglied \\(2 \\cdot u \\cdot 1\\) passt. Schreib das Quadrat mit \\(x\\) und \\(y\\):',
        feld: TF('(x+y+1)^2', 'produkt', 'c', { fehler: [['(x+y)^2+1', 'Gesucht ist das Quadrat der Summe \\(u + 1\\), also eine einzige Klammer im Quadrat.'], ['(x+y-1)^2', 'Das Mittelglied \\(+2(x + y)\\) ist positiv: In der Klammer steht ein Plus.']] }) },
      c: { t: '(x+y+1)^2', L: 'T' } } }
  ]);

  /* ---------- Kapitel 3: Flächen-Umbau a² − b² = (a + b)(a − b) ----------
     Aus dem Quadrat a² fehlt oben rechts das Quadrat b². Der obere Streifen dreht sich und legt sich rechts an:
     Rechteck (a + b) mal (a − b). Nicht die Zahlen der Clips (17 · 23, 65² − 35², 28 · 32, 47 · 53). */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var svg = fig.querySelector('svg'), ra = fig.querySelector('[data-p=a]'), rb = fig.querySelector('[data-p=b]'), ru = fig.querySelector('[data-p=u]'),
        va = fig.querySelector('[data-v=a]'), vb = fig.querySelector('[data-v=b]'), vu = fig.querySelector('[data-v=u]'), formel = fig.querySelector('.sim-formel');
    svg.setAttribute('viewBox', '0 0 420 300');
    function zust(){ var a = +ra.value, b = +rb.value; return { a: a, b: b, u: +ru.value, flaeche: a * a - b * b }; }
    function zeichnen(){
      var s = zust(), a = s.a, b = s.b, u = s.u / 100, e = 200 / a, x0 = 44, y0 = 262;      // e = Pixel je Einheit; y0 = Grundlinie
      function P(x, y){ return (x0 + x * e).toFixed(1) + ',' + (y0 - y * e).toFixed(1); }
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      // fehlendes Quadrat b² (nur vor dem Umbau angedeutet)
      if (u < 0.02) el(svg, 'polygon', { points: [P(a - b, a - b), P(a, a - b), P(a, a), P(a - b, a)].join(' '), 'class': 'um-loch' });
      // unteres Rechteck a mal (a − b)
      el(svg, 'polygon', { points: [P(0, 0), P(a, 0), P(a, a - b), P(0, a - b)].join(' '), 'class': 'fl-a' });
      // Streifen (a − b) mal b: Drehung um (a − b | a − b) im Uhrzeigersinn um 90°·u, dazu Verschiebung (b | −(a − b))·u
      var w = u * Math.PI / 2, c = Math.cos(w), sn = Math.sin(w), cx = a - b, cy = a - b;
      function T(x, y){ var dx = x - cx, dy = y - cy; return P(cx + dx * c + dy * sn + u * b, cy - dx * sn + dy * c - u * (a - b)); }
      el(svg, 'polygon', { points: [T(0, a - b), T(a - b, a - b), T(a - b, a), T(0, a)].join(' '), 'class': 'fl-b' });
      if (u > 0.98){
        el(svg, 'text', { x: x0 + (a + b) * e / 2, y: y0 + 18, 'text-anchor': 'middle', 'class': 'fl-t fl-tn' }, 'a + b = ' + (a + b));
        el(svg, 'text', { x: x0 - 6, y: y0 - (a - b) * e / 2 + 4, 'text-anchor': 'end', 'class': 'fl-t fl-tn' }, a - b);
        el(svg, 'text', { x: x0 - 6, y: y0 - (a - b) * e / 2 - 12, 'text-anchor': 'end', 'class': 'fl-t fl-tn' }, 'a − b');
      } else {
        el(svg, 'text', { x: x0 + a * e / 2, y: y0 + 18, 'text-anchor': 'middle', 'class': 'fl-t fl-ta' }, 'a = ' + a);
        el(svg, 'text', { x: x0 - 6, y: y0 - a * e / 2 + 4, 'text-anchor': 'end', 'class': 'fl-t fl-ta' }, 'a');
        if (u < 0.02) el(svg, 'text', { x: x0 + (a - b / 2) * e, y: y0 - a * e - 7, 'text-anchor': 'middle', 'class': 'fl-t fl-tb' }, 'b = ' + b);
      }
      va.textContent = a; vb.textContent = b; vu.textContent = s.u === 0 ? 'Quadrat mit Lücke' : s.u === 100 ? 'Rechteck' : '…';
      formel.innerHTML = 'Quadrat mit Lücke: <span class="tx-blau">' + a + '²</span> − <span class="tx-orange">' + b + '²</span> = ' + a * a + ' − ' + b * b + ' = <span class="tx-gruen">' + s.flaeche + '</span>' +
        (s.u === 100 ? '<br>Rechteck: (' + a + ' + ' + b + ') · (' + a + ' − ' + b + ') = ' + (a + b) + ' · ' + (a - b) + ' = <span class="tx-gruen">' + s.flaeche + '</span>'
                     : '<br><span class="um-warte">Rechteck: erst nach dem Umbau</span>');
      pr();
    }
    var sim = { zustand: zust, zeichnen: zeichnen, danach: 'dem Kontrollclip' };
    var pr = function(){};
    pr = Leiste(fig, [
      { text: 'Schieb den Regler «umbauen» ganz nach rechts. Aus dem Quadrat mit Lücke wird ein Rechteck. Lies seine Seiten ab.',
        ok: function(s){ return s.u === 100; } },
      { text: 'Bau das Rechteck mit den Seiten \\(22\\) und \\(18\\). Lies ab, was \\(18 \\cdot 22\\) gibt.',
        ok: function(s){ return s.u === 100 && s.a === 20 && s.b === 2; } },
      { text: 'Stell die Rechnung \\(900 - 16\\) als Quadrat mit Lücke ein und bau um. Welches Produkt ist das?',
        ok: function(s){ return s.u === 100 && s.a === 30 && s.b === 4; } },
      { text: 'Lass \\(a = 50\\) stehen. Die Fläche soll \\(2496\\) messen. Stell \\(b\\) ein und bau um.',
        ok: function(s){ return s.u === 100 && s.a === 50 && s.flaeche === 2496; } },
      { text: 'Die Zahl \\(221\\) ist ein Produkt zweier Zahlen, die nahe beieinanderliegen. Finde \\(a\\) und \\(b\\) mit der Fläche \\(221\\) und bau um.',
        ok: function(s){ return s.u === 100 && s.flaeche === 221; } }
    ].map(function(A, i){ if (i === 3) A.setup = function(){ ra.value = 50; zeichnen(); }; return A; }), sim);
    [ra, rb, ru].forEach(function(r){ r.addEventListener('input', zeichnen); });
    zeichnen();
  })();

  /* ---------- Kapitel 4: Struktur-Fahrplan bei Bruchtermen und Doppelbrüchen (Umformer) ----------
     Nicht die Terme der Clips ((6x + 9)/3, (x + 6)/6, (x² − 4)/(2x − 4), (1/2 + 1/3)/(1/6); Kontrolle: (4x + 8)/4,
     (x + 5)/(y + 5), (2/3 + 1/6)/(5/12), (x² − 4x)/(x − 4)). */
  umformerSim('sim4', [
    { text: 'Kürze \\(\\dfrac{4x^2 - 12xy + 9y^2}{4x^2 - 9y^2}\\) vollständig.', k: {
      a: { t: '(4x^2-12xy+9y^2)/(4x^2-9y^2)', w: [['Struktur bestimmen: oben und unten stehen Summen, also zuerst faktorisieren', 'b', R.fakt],
        ['\\(4x^2\\) oben und unten streichen', AUS_SUMMEN + 'Probe mit \\(x = 2\\), \\(y = 1\\): Der Bruch hat den Wert \\(\\tfrac{1}{7}\\); nach dem Streichen stünde \\(\\tfrac{-24 + 9}{-9} = \\tfrac{5}{3}\\).'],
        ['\\(9y^2\\) oben und unten streichen', AUS_SUMMEN + '\\(9y^2\\) ist oben und unten ein Summand, kein Faktor.']] },
      b: { t: '((2x-3y)^2)/((2x+3y)(2x-3y))', feld: BF('2x-3y', '2x+3y', 'c', { op: R.kuerz + ' mit \\(2x - 3y\\)',
        fehler: [['2x+3y', '2x-3y', 'Zähler und Nenner sind vertauscht: Oben steht \\((2x - 3y)\\) zweimal, einer davon bleibt.'], ['1', '2x+3y', 'Der Faktor \\((2x - 3y)\\) steht im Zähler <b>zweimal</b>. Einer wird gekürzt, einer bleibt.']] }) },
      c: { t: '(2x-3y)/(2x+3y)', L: 'T' } } },
    { text: 'Kürze \\(\\dfrac{6a + 9b}{4a^2 - 9b^2}\\) vollständig.', k: {
      a: { t: '(6a+9b)/(4a^2-9b^2)', w: [['oben ausklammern, unten die Differenz zweier Quadrate zerlegen', 'b', R.aus + ', ' + R.b3],
        ['\\(9b\\) oben mit \\(9b^2\\) unten kürzen', AUS_SUMMEN + 'Probe mit \\(a = 2\\), \\(b = 1\\): Der Bruch hat den Wert \\(\\tfrac{21}{7} = 3\\); nach dem Streichen stünde \\(\\tfrac{12 + 1}{16 - 1}\\).'],
        ['nur oben ausklammern: \\(\\tfrac{3(2a + 3b)}{4a^2 - 9b^2}\\), fertig', '!Solange unten eine Differenz steht, siehst du nicht, ob sich etwas kürzen lässt. \\(4a^2 - 9b^2\\) ist eine Differenz zweier Quadrate.']] },
      b: { t: '(3(2a+3b))/((2a+3b)(2a-3b))', feld: BF('3', '2a-3b', 'c', { op: R.kuerz + ' mit \\(2a + 3b\\)',
        fehler: [['3', '2a+3b', 'Gekürzt wird der gemeinsame Faktor \\((2a + 3b)\\). Im Nenner bleibt der andere Faktor.']] }) },
      c: { t: '3/(2a-3b)', L: 'T' } } },
    { text: 'Berechne den Doppelbruch \\(\\dfrac{\\frac{3}{4} - \\frac{1}{2}}{\\frac{3}{8}}\\).', k: {
      a: { t: '(3/4-1/2)/(3/8)', w: [['Struktur: Quotient, der Zähler ist eine Differenz. Zuerst den Zähler ausrechnen', 'b', 'Zähler auf einen Bruchstrich'],
        ['Zähler und Nenner des grossen Bruchs mit \\(8\\) erweitern', 'd', R.erw + ' mit 8', 'Der zweite Weg: \\(8\\) ist der Hauptnenner aller drei kleinen Brüche. Aus \\(\\tfrac{3}{4}\\) wird \\(6\\), aus \\(\\tfrac{1}{2}\\) wird \\(4\\), aus \\(\\tfrac{3}{8}\\) wird \\(3\\).'],
        ['die \\(3\\) oben und unten streichen', AUS_SUMMEN + 'Im Zähler des grossen Bruchs steht eine Differenz.'],
        ['im Zähler \\(\\tfrac{3 - 1}{4 - 2}\\) rechnen', '!Brüche subtrahiert man nicht «Zähler minus Zähler, Nenner minus Nenner». Bring beide auf den Hauptnenner \\(4\\).']] },
      b: { t: '(1/4)/(3/8)', w: [['mit dem Kehrwert des Nenners multiplizieren', 'c', R.kehr],
        ['\\(\\tfrac{1}{4} \\cdot \\tfrac{3}{8}\\) rechnen', '!Durch einen Bruch teilen heisst: mit seinem <b>Kehrwert</b> multiplizieren.']] },
      c: { t: '(1/4)*(8/3)', feld: QF(2, 3, 'e', { op: 'multiplizieren, ' + R.kuerz, fehler: [[3, 32, 'Mit dem Kehrwert multiplizieren, nicht mit dem Bruch selbst.']] }) },
      d: { t: '(6-4)/3', feld: QF(2, 3, 'e', { op: 'ausrechnen' }) },
      e: { t: '2/3', L: 'T' } } },
    { text: 'Vereinfache \\(\\dfrac{(x + 2)^2 - 4}{x}\\) für \\(x \\neq 0\\).', k: {
      a: { t: '((x+2)^2-4)/x', w: [['den Zähler als Differenz zweier Quadrate zerlegen: \\((x + 2)^2 - 2^2\\)', 'b', R.b3],
        ['den Zähler ausmultiplizieren und zusammenfassen', 'd', R.b1],
        ['das \\(x\\) in der Klammer mit dem Nenner kürzen', AUS_SUMMEN + 'Das \\(x\\) im Zähler ist ein Summand in der Klammer.']] },
      b: { t: '((x+2+2)(x+2-2))/x', feld: TF('x+4', 'summe', 'e', { op: 'Klammern ' + R.zus + ', mit \\(x\\) ' + R.kuerz,
        fehler: [['x', 'Die erste Klammer ist \\(x + 4\\), die zweite \\(x\\). Gekürzt wird die zweite.']] }) },
      d: { t: '(x^2+4x+4-4)/x', feld: TF('x+4', 'summe', 'e', { op: R.zus + ', \\(x\\) ' + R.aus + ', ' + R.kuerz,
        fehler: [['x^2+4', 'Der Nenner \\(x\\) teilt <b>jedes</b> Glied des Zählers: \\(x^2 : x = x\\) und \\(4x : x = 4\\).'], ['4x', 'Der Nenner \\(x\\) teilt <b>jedes</b> Glied des Zählers: \\(x^2 : x = x\\) und \\(4x : x = 4\\).']] }) },
      e: { t: 'x+4', L: 'T' } } },
    { text: 'Vertiefung: Vereinfache den Doppelbruch \\(\\dfrac{1 + \\frac{1}{x}}{1 - \\frac{1}{x}}\\) für \\(x \\neq 0\\) und \\(x \\neq 1\\).', k: {
      a: { t: '(1+1/x)/(1-1/x)', w: [['Zähler und Nenner des grossen Bruchs mit \\(x\\) erweitern', 'b', R.erw + ' mit x'],
        ['Zähler und Nenner je auf einen Bruchstrich bringen', 'd', 'auf einen Bruchstrich'],
        ['\\(\\tfrac{1}{x}\\) oben und unten streichen', AUS_SUMMEN + 'Probe mit \\(x = 2\\): Der Doppelbruch hat den Wert \\(\\tfrac{3}{2} : \\tfrac{1}{2} = 3\\), nach dem Streichen stünde \\(1\\).']] },
      b: { frage: 'Multipliziere oben und unten jedes Glied mit \\(x\\):',
        feld: BF('x+1', 'x-1', 'e', { fehler: [['x+1', '1-x', 'Im Nenner steht \\(1 - \\tfrac{1}{x}\\): mal \\(x\\) gibt \\(x - 1\\).']] }) },
      d: { t: '((x+1)/x)/((x-1)/x)', feld: BF('x+1', 'x-1', 'e', { op: R.kehr + ', \\(x\\) ' + R.kuerz }) },
      e: { t: '(x+1)/(x-1)', L: 'T' } } }
  ]);

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function ohne0(a, b){ var v; do { v = zufallG(a, b); } while (v === 0); return v; }
    /* Summe aus Gliedern [[Koeffizient, 'x^2'], [Koeffizient, 'xy'], [Zahl, '']] als Termtext. */
    function summe(glieder){
      var s = '';
      glieder.forEach(function(g){
        var c = g[0], v = g[1]; if (c === 0) return;
        var betrag = Math.abs(c) === 1 && v ? '' : String(Math.abs(c));
        s += (c < 0 ? (s ? ' - ' : '-') : (s ? ' + ' : '')) + betrag + v;
      });
      return s || '0';
    }
    function xp(q){ return summe([[1, 'x'], [q, '']]); }                    // x + q
    function zw(p, u, q, v){ return summe([[p, u], [q, v]]); }             // p·u + q·v
    function kl(n){ return n < 0 ? '(' + n + ')' : String(n); }

    /* Feste Aufgaben, die eine Zufallsübung nicht stellen darf (HOWTO §15): Clips · Simulationen · Umformer ·
       Festhalten · Aufgaben der Kapitel · Vortest · Gesamttest. Terme mit Variablen werden nach ihrem Wert verglichen
       (Variablen in der Reihenfolge ihres Auftretens auf x, y umgeschrieben), reine Zahlenaufgaben nach ihrer
       Schreibweise ohne Leerzeichen und Klammern. Nachgeführt mit scripts/lp/terme-strukturen/pruefe_sperre.mjs. */
    var SPERRE_T = [/*SPERRE_T*/ '(3x)^3', '(2xy)^3', '(4x)^2', '(-7x)^2', '(-4x)^2', '(5xy)^2', '(7x)^2', '(6xy)^2', '(5x)^2', '(-6xy)^2', '(3x)^2', '(-5x)^2', '(-5xy)^2', '(-3x)^2', '36x^2-25y^2', '4x^2+12xy+9y^2', '25x^2-y^2', '9x^2+12xy+4y^2', '25x^2-4y^2', '49x^2-4y^2', 'x^2+6xy+9y^2', 'x^2-25y^2', '9x^2+30xy+25y^2', '4x^2-9y^2', '9x^2-30xy+25y^2', '49x^2+28xy+4y^2', '16x^2-49y^2', '9x^2+24xy+16y^2', '4x^2-20xy+25y^2', '9x^2-25y^2', '49x^2-28xy+4y^2', '4x^2-28xy+49y^2', 'x^2+10xy+25y^2', '25x^2-20xy+4y^2', '9x^2-4y^2', '16x^2-56xy+49y^2', '(x-4)^2-9y^2', '(x+1)^2-9', '(x+3)^2-16', '(6x+9y)/(4x^2-9y^2)'];
    var SPERRE_Z = [/*SPERRE_Z*/ '(2/3+1/6)/(5/12)', '(1/2+1/3)/(1/6)', '(2/3+1/2)/(7/9)', '(3/4-1/2)/(3/8)', '(3/4+1/8)/(7/16)', 'W(25+144)', 'W(144+81)', 'W(36+64)', '(3+2)^2', '(6-5)^2', 'W(100-36)', 'W(25-9)', 'W(9*16)', 'W(49*81)', 'W(25*16)', 'W(36*121)', '38*42', '47*53', '199*201', '17*23', '29*31', '69*71', '28*32', '94*106', '18*22', '52^2', '103^2', '61^2', '98^2', '79^2', '65^2-35^2', '75^2-25^2'];
    function aufXY(t){
      var b = String(t).match(/[a-z]/g) || [], e = b.filter(function(c, i){ return b.indexOf(c) === i; });
      if (e.length > 2) return String(t);
      return String(t).replace(/[a-z]/g, function(c){ return e.indexOf(c) === 0 ? 'x' : 'y'; });
    }
    function zkey(t){
      var d = String(t).replace(/[\s()]/g, '').match(/^(\d+\/\d+)([+-])(\d+\/\d+)\/(\d+\/\d+)$/);      // Doppelbruch: Summanden sortiert
      if (d) return (d[2] === '+' ? [d[1], d[3]].sort().join('+') : d[1] + '-' + d[3]) + '//' + d[4];
      return String(t).replace(/[\s()]/g, '').replace(/(\d+)([+*])(\d+)/g, function(m, a, o, b){ return Math.min(+a, +b) + o + Math.max(+a, +b); });
    }
    var SPERRE_TW = SPERRE_T.map(function(s){ var L = lies(aufXY(s)); if (!L.w) throw new Error('SPERRE unlesbar: ' + s); return L.w; });
    var SPERRE_ZK = SPERRE_Z.map(zkey);
    function gesperrtTerm(t){
      if (!/[a-z]/.test(t)) return SPERRE_ZK.indexOf(zkey(t)) >= 0;
      var w = lies(aufXY(t)).w; return SPERRE_TW.some(function(s){ return gleich(s, w); });
    }
    function gesperrt(A){ return A.term ? gesperrtTerm(A.term) : false; }
    window.__lpTerme = { lies: lies, gleich: gleich, aufXY: aufXY, zkey: zkey, gesperrt: gesperrtTerm };   // Testhaken (pruefe_sperre.mjs)

    /* Typen mit Termeingabe: neu() liefert { term, text, soll, form, falsch: [[Term, Meldung, Stichwort]], tipp, weg }. */
    function kandidaten(A){
      var S = lies(A.soll).w, aus = [];
      A.falsch.forEach(function(k){
        var w = lies(k[0]).w;
        if (!gleich(w, S) && !aus.some(function(q){ return gleich(lies(q[0]).w, w); })) aus.push(k);
      });
      return aus;
    }
    function termTyp(neu){
      return { felder: ['t'], muster: '\\(=\\) {t}', neu: neu,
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
      return { felder: ['z', 'n'], muster: '\\(=\\) Zähler {z} &nbsp;durch Nenner {n}', neu: neu,
        eingabe: function(A){ return { z: A.z, n: A.n }; },
        fehler: function(A){ return bruchKandidaten(A).map(function(k){ return [{ z: k[0], n: k[1] }, k[3]]; }); },
        pruefen: function(A, e){ return bruchPruefen(String(e.z), String(e.n), A.z, A.n, bruchKandidaten(A), A.tipp); },
        loesung: function(A){ return A.weg; } };
    }
    /* Typen mit Zahlenfeldern: neu() liefert { term, text, soll: {Feld: Zahl}, falsch: [[{Feld: Zahl}, Meldung, Stichwort]], tipp, weg }. */
    function zahlTyp(felder, muster, neu){
      function trifft(e, w){ return felder.every(function(f){ return gl(zahl(e[f]).wert, w[f]); }); }
      function kand(A){ var aus = []; (A.falsch || []).forEach(function(k){
        if (felder.every(function(f){ return gl(k[0][f], A.soll[f]); })) return;
        if (aus.some(function(q){ return felder.every(function(f){ return gl(k[0][f], q[0][f]); }); })) return;
        aus.push(k); }); return aus; }
      return { felder: felder, muster: muster, neu: neu, schmal: true,
        eingabe: function(A){ var o = {}; felder.forEach(function(f){ o[f] = String(A.soll[f]); }); return o; },
        fehler: function(A){
          var k = kand(A).map(function(q){ var o = {}; felder.forEach(function(f){ o[f] = String(q[0][f]); }); return [o, q[2]]; });
          var o2 = {}; felder.forEach(function(f){ o2[f] = String(A.soll[f] + 1000); }); k.push([o2, null]);
          return k;
        },
        pruefen: function(A, e){
          for (var i = 0; i < felder.length; i++) if (isNaN(zahl(e[felder[i]]).wert)) return '~Gib in jedes Feld eine Zahl ein, zum Beispiel <code>49</code> oder <code>-7</code>.';
          if (trifft(e, A.soll)) return null;
          var k = kand(A);
          for (var j = 0; j < k.length; j++) if (trifft(e, k[j][0])) return k[j][1];
          return A.tipp;
        },
        loesung: function(A){ return A.weg; } };
    }
    /* Typ mit einer Zahl als gekürztem Bruch in einem Feld: neu() liefert { term, text, P, Q, falsch: [[p, q, Meldung, Stichwort]], tipp, weg }. */
    function bruchZahlTyp(neu){
      function kand(A){ var aus = []; (A.falsch || []).forEach(function(k){
        if (k[0] * A.Q === A.P * k[1] || aus.some(function(q){ return k[0] * q[1] === q[0] * k[1]; })) return;
        aus.push(k); }); return aus; }
      function txt(p, q){ var g = ggT(p, q) || 1; p /= g; q /= g; return q === 1 ? String(p) : p + '/' + q; }
      return { felder: ['q'], muster: '\\(=\\) {q}', neu: neu, schmal: true,
        eingabe: function(A){ return { q: txt(A.P, A.Q) }; },
        fehler: function(A){ return kand(A).map(function(k){ return [{ q: txt(k[0], k[1]) }, k[3]]; }).concat([[{ q: txt(A.P + 7 * A.Q, A.Q) }, null]]); },
        pruefen: function(A, e){ return bruchZahlPruefen(e.q, A.P, A.Q, kand(A).map(function(k){ return [k[0], k[1], k[2]]; }), A.tipp); },
        loesung: function(A){ return A.weg; } };
    }
    var QUADRATSUMMEN = [[36, 64], [64, 36], [25, 144], [144, 25], [81, 144], [144, 81], [64, 225], [225, 64], [49, 576], [576, 49], [144, 256], [256, 144]];
    var QUADRATDIFF = [[25, 9], [25, 16], [100, 36], [100, 64], [169, 25], [169, 144], [289, 64], [289, 225], [225, 81], [225, 144], [400, 144], [400, 256]];
    function w2(n){ return Math.round(Math.sqrt(n)); }

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      'gegenbeispiel': zahlTyp(['l', 'r'], 'linke Seite: {l} &nbsp; rechte Seite: {r}', function(){
        var art = zufall(['q+', 'q-', 'w+', 'w-']), a, b, P, beh, l, r, term, lw, rw, falsch;
        if (art === 'q+' || art === 'q-'){
          do { a = zufallG(2, 9); b = zufallG(2, 9); } while (a === b || (art === 'q-' && a < b));
          if (art === 'q+'){ beh = '(a + b)^2 = a^2 + b^2'; l = (a + b) * (a + b); r = a * a + b * b; term = '(' + a + '+' + b + ')^2';
            lw = '(' + a + ' + ' + b + ')^2 = ' + (a + b) + '^2 = ' + l; rw = a + '^2 + ' + b + '^2 = ' + a * a + ' + ' + b * b + ' = ' + r; }
          else { beh = '(a - b)^2 = a^2 - b^2'; l = (a - b) * (a - b); r = a * a - b * b; term = '(' + a + '-' + b + ')^2';
            lw = '(' + a + ' - ' + b + ')^2 = ' + (a - b) + '^2 = ' + l; rw = a + '^2 - ' + b + '^2 = ' + a * a + ' - ' + b * b + ' = ' + r; }
          falsch = [[{ l: r, r: r }, 'Links geht die Klammer vor: zuerst \\(a ' + (art === 'q+' ? '+' : '-') + ' b\\) ausrechnen, dann quadrieren.', 'Klammer'],
                    [{ l: l, r: l }, 'Rechts wird jede Zahl einzeln quadriert, erst dann ' + (art === 'q+' ? 'addiert' : 'subtrahiert') + '.', 'einzeln']];
        } else {
          P = zufall(art === 'w+' ? QUADRATSUMMEN : QUADRATDIFF); a = P[0]; b = P[1];
          if (art === 'w+'){ beh = '\\sqrt{a + b} = \\sqrt{a} + \\sqrt{b}'; l = w2(a + b); r = w2(a) + w2(b); term = 'W(' + a + '+' + b + ')';
            lw = '\\sqrt{' + a + ' + ' + b + '} = \\sqrt{' + (a + b) + '} = ' + l; rw = '\\sqrt{' + a + '} + \\sqrt{' + b + '} = ' + w2(a) + ' + ' + w2(b) + ' = ' + r; }
          else { beh = '\\sqrt{a - b} = \\sqrt{a} - \\sqrt{b}'; l = w2(a - b); r = w2(a) - w2(b); term = 'W(' + a + '-' + b + ')';
            lw = '\\sqrt{' + a + ' - ' + b + '} = \\sqrt{' + (a - b) + '} = ' + l; rw = '\\sqrt{' + a + '} - \\sqrt{' + b + '} = ' + w2(a) + ' - ' + w2(b) + ' = ' + r; }
          falsch = [[{ l: r, r: r }, 'Links steht die Rechnung unter der Wurzel: zuerst \\(a ' + (art === 'w+' ? '+' : '-') + ' b\\) ausrechnen, dann die Wurzel ziehen.', 'unter der Wurzel'],
                    [{ l: l, r: l }, 'Rechts wird aus jeder Zahl einzeln die Wurzel gezogen, erst dann ' + (art === 'w+' ? 'addiert' : 'subtrahiert') + '.', 'einzeln']];
        }
        return { term: term, text: 'Behauptung: \\(' + beh + '\\). Prüfe mit \\(a = ' + a + '\\) und \\(b = ' + b + '\\): Rechne beide Seiten aus.',
          soll: { l: l, r: r }, falsch: falsch, tipp: 'Setz die Zahlen ein und rechne jede Seite für sich aus: Was wird zuletzt gerechnet?',
          weg: lw + ';\\quad ' + rw + '.\\ \\text{Die Seiten sind verschieden: ein Gegenbeispiel.}' };
      }),
      'wurzel-struktur': zahlTyp(['w'], '\\(=\\) {w}', function(){
        var art = zufall(['*', '*', '+', '-']), a, b, P;
        if (art === '*'){
          do { a = zufallG(2, 12); b = zufallG(2, 12); } while (a === b || a * b > 110);
          return { term: 'W(' + a * a + '*' + b * b + ')', text: 'Berechne ohne Taschenrechner: \\(\\sqrt{' + a * a + ' \\cdot ' + b * b + '}\\).',
            soll: { w: a * b }, falsch: [[{ w: a * a * b * b }, 'Das ist das Produkt unter der Wurzel. Die Wurzel fehlt noch.', 'Wurzel fehlt']],
            tipp: 'Unter der Wurzel steht ein Produkt aus zwei Quadratzahlen: Die Wurzel darfst du aus jedem Faktor einzeln ziehen.',
            weg: '\\sqrt{' + a * a + ' \\cdot ' + b * b + '} = \\sqrt{' + a * a + '} \\cdot \\sqrt{' + b * b + '} = ' + a + ' \\cdot ' + b + ' = ' + a * b };
        }
        P = zufall(art === '+' ? QUADRATSUMMEN : QUADRATDIFF); a = P[0]; b = P[1];
        var innen = art === '+' ? a + b : a - b, f = art === '+' ? w2(a) + w2(b) : w2(a) - w2(b);
        return { term: 'W(' + a + art + b + ')', text: 'Berechne ohne Taschenrechner: \\(\\sqrt{' + a + ' ' + art + ' ' + b + '}\\).',
          soll: { w: w2(innen) }, falsch: [[{ w: f }, 'Unter der Wurzel steht eine ' + (art === '+' ? 'Summe' : 'Differenz') + ': Die Wurzel lässt sich nicht einzeln ziehen. Rechne zuerst unter der Wurzel.', 'einzeln']],
          tipp: 'Bestimme zuerst die Struktur unter der Wurzel: Produkt oder ' + (art === '+' ? 'Summe' : 'Differenz') + '?',
          weg: '\\sqrt{' + a + ' ' + art + ' ' + b + '} = \\sqrt{' + innen + '} = ' + w2(innen) };
      }),
      'potenz-produkt': termTyp(function(){
        var k, n, v = zufall(['x', 'a', 'y', 'xy', 'ab']), s = zufall([1, 1, -1]);
        do { n = zufall([2, 2, 3]); k = zufallG(2, n === 2 ? 12 : 5); } while (k === 2 && n === 2);
        var kk = s * k, term = '(' + kk + v + ')^' + n, hoch = v.split('').map(function(c){ return c + '^' + n; }).join('');
        var wert_ = Math.pow(kk, n), soll = wert_ + hoch;
        var falsch = [[kk + hoch, 'Die Klammer enthält ein Produkt: Die Potenz gilt für <b>jeden</b> Faktor, auch für die Zahl.', 'jeden'],
          [(kk * n) + hoch, 'Potenzieren ist nicht Malnehmen mit dem Exponenten: \\(' + kl(kk) + '^' + n + '\\) heisst \\(' + kl(kk) + '\\) ' + n + '-mal als Faktor.', 'Faktor']];
        if (s < 0) falsch.push([(-wert_) + hoch, 'Vorzeichen: \\(' + kl(kk) + '^' + n + '\\) hat ' + n + ' negative Faktoren.', 'Vorzeichen']);
        return { term: term, text: 'Schreib ohne Klammer: \\(' + tx(term) + '\\).', soll: soll, form: 'summe', falsch: falsch,
          tipp: 'Die Klammer enthält ein Produkt. Potenziere jeden Faktor einzeln.',
          weg: tx(term) + ' = ' + kl(kk) + '^' + n + ' \\cdot ' + v.split('').map(function(c){ return c + '^' + n; }).join(' \\cdot ') + ' = ' + tx(soll) };
      }),
      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      'baustein-binom': termTyp(function(){
        var p, q, V = zufall([['x', 'y'], ['a', 'b'], ['u', 'v']]), u = V[0], v = V[1], art = zufall(['b1', 'b2', 'b3']);
        do { p = zufallG(1, 7); q = zufallG(1, 7); } while (ggT(p, q) !== 1 || (p === 1 && q === 1));
        var term, soll, falsch, weg, plus = '(' + zw(p, u, q, v) + ')', minus = '(' + zw(p, u, -q, v) + ')';
        var bau = '\\text{Bausteine } ' + tx(summe([[p, u]])) + ' \\text{ und } ' + tx(summe([[q, v]])) + ':\\quad ';
        if (art === 'b3'){
          term = summe([[p * p, u + '^2'], [-q * q, v + '^2']]); soll = plus + minus;
          falsch = [[minus + '^2', 'Der Term hat kein Mittelglied: Das ist keine 2. binomische Formel. Zwei Quadrate mit einem Minus dazwischen passen zur 3. Formel.', 'Mittelglied'],
            ['(' + zw(p * p, u, q * q, v) + ')(' + zw(p * p, u, -q * q, v) + ')', 'Die Bausteine sind die Wurzeln der beiden Glieder, nicht die Glieder selbst.', 'Wurzeln']];
        } else {
          var s = art === 'b1' ? 1 : -1;
          term = summe([[p * p, u + '^2'], [s * 2 * p * q, u + v], [q * q, v + '^2']]); soll = (s > 0 ? plus : minus) + '^2';
          falsch = [[(s > 0 ? minus : plus) + '^2', 'Das Vorzeichen in der Klammer ist das Vorzeichen des Mittelglieds.', 'Vorzeichen'],
            ['(' + zw(p * p, u, s * q * q, v) + ')^2', 'Die Bausteine sind die Wurzeln der äusseren Glieder, nicht die Glieder selbst.', 'Wurzeln'],
            [plus + minus, 'Der Term hat ein Mittelglied: Zur 3. binomischen Formel passt er nicht.', 'Mittelglied']];
        }
        return { term: term, text: 'Faktorisiere: \\(' + tx(term) + '\\).', soll: soll, form: 'produkt', falsch: falsch,
          tipp: 'Zieh die Wurzel aus den beiden Quadratgliedern: Das sind die Bausteine. Dann entscheide, welche binomische Formel passt.',
          weg: bau + tx(term) + ' = ' + tx(soll) };
      }),
      'mittelglied': zahlTyp(['k'], 'Zahl im Kästchen: {k}', function(){
        var p, q, V = zufall([['x', 'y'], ['a', 'b'], ['u', 'v']]), u = V[0], v = V[1];
        do { p = zufallG(1, 9); q = zufallG(2, 9); } while (p === q);
        return { term: summe([[p * p, u + '^2'], [2 * p * q, u + v], [q * q, v + '^2']]),
          text: 'Der Term \\(' + tx(summe([[p * p, u + '^2']])) + ' + \\square \\cdot ' + u + v + ' + ' + tx(summe([[q * q, v + '^2']])) + '\\) soll das Quadrat einer Summe sein. Welche Zahl gehört ins Kästchen?',
          soll: { k: 2 * p * q },
          falsch: [[{ k: p * q }, 'Das ist das einfache Produkt der Bausteine. Im Quadrat einer Summe steht es doppelt.', 'doppelt'],
                   [{ k: p * p + q * q }, 'Das Mittelglied entsteht aus dem Produkt der beiden Bausteine, nicht aus der Summe der Quadratzahlen.', 'Produkt'],
                   [{ k: 2 * p * p * q * q }, 'Die Bausteine sind die Wurzeln der äusseren Glieder.', 'Wurzeln']],
          tipp: 'Bestimme die beiden Bausteine (Wurzeln der äusseren Glieder). Das Mittelglied ist ihr doppeltes Produkt.',
          weg: '\\text{Bausteine } ' + tx(summe([[p, u]])) + ' \\text{ und } ' + tx(summe([[q, v]])) + ':\\quad 2 \\cdot ' + p + ' \\cdot ' + q + ' = ' + 2 * p * q + ',\\quad ' + tx('(' + zw(p, u, q, v) + ')^2') };
      }),
      'klammer-baustein': termTyp(function(){
        /* Zwei Arten (Prüfung 24.12.2026, M7: nicht nur das eine Rezept): (x + p)² − q² und (x + p)² − q²y². */
        var p, q, art = zufall(['zahl', 'y']), v, term, soll, falsch;
        do { p = ohne0(-6, 6); q = zufallG(2, 7); } while (Math.abs(p) === q);
        if (art === 'zahl'){
          v = String(q); term = '(' + xp(p) + ')^2 - ' + q * q; soll = '(' + xp(p + q) + ')(' + xp(p - q) + ')';
          falsch = [['(' + xp(p - q) + ')^2', 'Zwei Quadrate mit einem Minus dazwischen: Das ist \\(u^2 - v^2 = (u + v)(u - v)\\), nicht \\((u - v)^2\\).', 'Minus dazwischen'],
            ['(' + xp(p + q * q) + ')(' + xp(p - q * q) + ')', 'Der zweite Baustein ist die Wurzel von \\(' + q * q + '\\).', 'Wurzel']];
        } else {
          v = q + 'y'; term = '(' + xp(p) + ')^2 - ' + q * q + 'y^2';
          soll = '(' + summe([[1, 'x'], [q, 'y'], [p, '']]) + ')(' + summe([[1, 'x'], [-q, 'y'], [p, '']]) + ')';
          falsch = [['(' + summe([[1, 'x'], [-q, 'y'], [p, '']]) + ')^2', 'Zwei Quadrate mit einem Minus dazwischen: Das ist \\(u^2 - v^2 = (u + v)(u - v)\\), nicht \\((u - v)^2\\).', 'Minus dazwischen'],
            ['(' + summe([[1, 'x'], [q * q, 'y'], [p, '']]) + ')(' + summe([[1, 'x'], [-q * q, 'y'], [p, '']]) + ')', 'Der zweite Baustein ist die Wurzel von \\(' + q * q + 'y^2\\).', 'Wurzel']];
        }
        return { term: term, text: 'Faktorisiere: \\(' + tx(term) + '\\). Lies die Klammer als einen Baustein.', soll: soll, form: 'produkt', falsch: falsch,
          tipp: 'Lies \\(u^2 - v^2\\) mit \\(u = ' + tx(xp(p)) + '\\) und \\(v = ' + tx(v) + '\\). Dann \\((u + v)(u - v)\\) und in jeder Klammer zusammenfassen.',
          weg: tx(term) + ' = \\bigl(' + tx(xp(p)) + ' + ' + tx(v) + '\\bigr)\\bigl(' + tx(xp(p)) + ' - ' + tx(v) + '\\bigr) = ' + tx(soll) };
      }),
      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      'binom3-kopf': zahlTyp(['w'], '\\(=\\) {w}', function(){
        var m = zufall([20, 30, 40, 50, 60, 70, 80, 90, 100, 200]), d = zufallG(1, 6), a = m - d, b = m + d, t = Math.random() < 0.5;
        return { term: a + '*' + b, text: 'Rechne geschickt, ohne Taschenrechner: \\(' + (t ? a : b) + ' \\cdot ' + (t ? b : a) + '\\).',
          soll: { w: m * m - d * d },
          falsch: [[{ w: m * m }, 'Das ist das Quadrat der Mitte. Die beiden Faktoren liegen aber um gleich viel darunter und darüber: Etwas wird noch abgezogen.', 'abgezogen'],
                   [{ w: m * m + d * d }, 'Plus mal Minus: Das Quadrat der Abweichung wird abgezogen, nicht dazugezählt.', 'abgezogen'],
                   [{ w: m * m - d }, 'Abgezogen wird das <b>Quadrat</b> der Abweichung von der Mitte.', 'Quadrat']],
          tipp: 'Welche runde Zahl liegt genau in der Mitte? Schreib das Produkt als \\((m - d)(m + d)\\).',
          weg: '(' + m + ' - ' + d + ')(' + m + ' + ' + d + ') = ' + m + '^2 - ' + d + '^2 = ' + m * m + ' - ' + d * d + ' = ' + (m * m - d * d) };
      }),
      'quadrat-kopf': zahlTyp(['w'], '\\(=\\) {w}', function(){
        var m = zufall([20, 30, 40, 50, 60, 70, 80, 90, 100]), d = zufallG(1, 4), s = zufall([1, -1]), n = m + s * d;
        return { term: n + '^2', text: 'Berechne mit einer binomischen Formel, ohne Taschenrechner: \\(' + n + '^2\\).',
          soll: { w: n * n },
          falsch: [[{ w: m * m + d * d }, 'Es fehlt das doppelte Produkt der beiden Bausteine.', 'doppelte Produkt'],
                   [{ w: m * m + s * d * d }, 'Es fehlt das doppelte Produkt der beiden Bausteine, und \\(b^2\\) ist immer positiv.', 'doppelte Produkt'],
                   [{ w: m * m + s * m * d + d * d }, 'Das Mittelglied ist das <b>doppelte</b> Produkt.', 'doppelte'],
                   [{ w: m * m + s * 2 * m * d - d * d }, 'Das letzte Glied \\(b^2\\) ist das Quadrat des zweiten Bausteins und darum positiv.', 'positiv']],
          tipp: 'Zerlege \\(' + n + ' = ' + m + (s > 0 ? ' + ' : ' - ') + d + '\\) und wende die ' + (s > 0 ? '1.' : '2.') + ' binomische Formel an.',
          weg: '(' + m + (s > 0 ? ' + ' : ' - ') + d + ')^2 = ' + m * m + (s > 0 ? ' + ' : ' - ') + 2 * m * d + ' + ' + d * d + ' = ' + n * n };
      }),
      'diff-quadrate': zahlTyp(['w'], '\\(=\\) {w}', function(){
        var S = zufall([50, 100, 100, 200]), D, a, b;
        do { D = 2 * zufallG(1, 30); a = (S + D) / 2; b = (S - D) / 2; } while (b < 6 || D === 2 || a % 10 === 0);
        return { term: a + '^2-' + b + '^2', text: 'Berechne geschickt, ohne Taschenrechner: \\(' + a + '^2 - ' + b + '^2\\).',
          soll: { w: S * D },
          falsch: [[{ w: D * D }, 'Das ist \\((' + a + ' - ' + b + ')^2\\). Das Quadrat verteilt sich nicht über die Differenz: Es fehlt der zweite Faktor.', 'zweite Faktor'],
                   [{ w: S + D }, 'Summe und Differenz der Bausteine werden multipliziert, nicht addiert.', 'multipliziert']],
          tipp: 'Differenz zweier Quadrate: \\(a^2 - b^2 = (a + b)(a - b)\\). Rechne zuerst Summe und Differenz aus.',
          weg: '(' + a + ' + ' + b + ')(' + a + ' - ' + b + ') = ' + S + ' \\cdot ' + D + ' = ' + S * D };
      }),
      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      'doppelbruch': bruchZahlTyp(function(){
        var N = [2, 3, 4, 5, 6, 8, 10, 12], a, b, c, d, e, f, s, zp, zq, P, Q, g, n = 0;
        do {
          n++;
          b = zufall(N); d = zufall(N); f = zufall(N); a = zufallG(1, b - 1); c = zufallG(1, d - 1); e = zufallG(1, f + 3); s = zufall([1, -1]);
          zp = a * d + s * c * b; zq = b * d; P = zp * f; Q = zq * e; g = ggT(P, Q) || 1; P /= g; Q /= g;
        } while (b === d || ggT(a, b) !== 1 || ggT(c, d) !== 1 || ggT(e, f) !== 1 || e === f || zp <= 0 || Q > 12 || P > 40 || (b * d) / ggT(b, d) > 24);
        var hn = (b * d) / ggT(b, d), z1 = a * hn / b, z2 = c * hn / d, zs = z1 + s * z2, gz = ggT(zs, hn), zk = zs / gz, nk = hn / gz;
        var term = '(' + a + '/' + b + (s > 0 ? '+' : '-') + c + '/' + d + ')/(' + e + '/' + f + ')';
        var fr = function(p, q){ return '\\tfrac{' + p + '}{' + q + '}'; };
        return { term: term, text: 'Berechne den Doppelbruch: \\(\\dfrac{\\frac{' + a + '}{' + b + '} ' + (s > 0 ? '+' : '-') + ' \\frac{' + c + '}{' + d + '}}{\\frac{' + e + '}{' + f + '}}\\). Gib das Ergebnis als gekürzten Bruch (<code>3/4</code>) oder als ganze Zahl an.',
          P: P, Q: Q,
          falsch: [[zp * e, zq * f, 'Durch einen Bruch teilen heisst: mit seinem <b>Kehrwert</b> multiplizieren.', 'Kehrwert']].concat(
                   a + s * c > 0 && b + s * d > 0 ? [[(a + s * c) * f, (b + s * d) * e, 'Im Zähler des grossen Bruchs steht eine ' + (s > 0 ? 'Summe' : 'Differenz') + ' von Brüchen: Die brauchen zuerst einen Hauptnenner.', 'Hauptnenner']] : []),
          tipp: 'Struktur: ein Quotient, dessen Zähler eine ' + (s > 0 ? 'Summe' : 'Differenz') + ' ist. Rechne zuerst den Zähler aus (Hauptnenner \\(' + hn + '\\)), dann mal Kehrwert.',
          weg: '\\text{Zähler: } ' + fr(z1, hn) + (s > 0 ? ' + ' : ' - ') + fr(z2, hn) + ' = ' + fr(zs, hn) + (gz > 1 ? ' = ' + fr(zk, nk) : '') + ';\\quad ' + fr(zk, nk) + ' \\cdot ' + fr(f, e) + ' = ' + (Q === 1 ? P : fr(P, Q)) };
      }),
      'kuerzen-struktur': bruchTyp(function(){
        var art = zufall(['quad', 'aus']), p, q, k, s, term, z_, n_, falsch, weg, tipp;
        if (art === 'quad'){
          p = zufallG(2, 7); s = zufall([1, -1]);
          var A_ = '(' + zw(1, 'x', s * p, 'y') + ')', B_ = '(' + zw(1, 'x', -s * p, 'y') + ')';
          term = '(' + summe([[1, 'x^2'], [s * 2 * p, 'xy'], [p * p, 'y^2']]) + ')/(' + summe([[1, 'x^2'], [-p * p, 'y^2']]) + ')';
          z_ = zw(1, 'x', s * p, 'y'); n_ = zw(1, 'x', -s * p, 'y');
          falsch = [[n_, z_, 'Zähler und Nenner sind vertauscht: Im Zähler steht der Faktor \\(' + tx(A_) + '\\) zweimal, einer bleibt oben.', 'vertauscht'],
            ['1', n_, 'Im Zähler steht der Faktor \\(' + tx(A_) + '\\) zweimal. Einer wird gekürzt, einer bleibt.', 'zweimal'],
            [(s * 2 * p) + 'xy', '-1', 'Aus Summen kürzt man nicht. Faktorisiere zuerst Zähler und Nenner.', 'Summen']];
          weg = tx(term) + ' = ' + tx('(' + A_ + '^2)/(' + A_ + B_ + ')') + ' = ' + tx('(' + z_ + ')/(' + n_ + ')');
          tipp = 'Struktur zuerst: Oben steht ein vollständiges Quadrat, unten eine Differenz zweier Quadrate. Faktorisiere beide, dann kürze.';
        } else {
          do { p = zufallG(1, 5); q = zufallG(1, 5); } while (ggT(p, q) !== 1 || (p === 1 && q === 1));
          k = zufallG(2, 5); s = zufall([1, -1]);
          var F = '(' + zw(p, 'a', s * q, 'b') + ')', G = '(' + zw(p, 'a', -s * q, 'b') + ')';
          term = '(' + zw(k * p, 'a', s * k * q, 'b') + ')/(' + summe([[p * p, 'a^2'], [-q * q, 'b^2']]) + ')';
          z_ = String(k); n_ = zw(p, 'a', -s * q, 'b');
          falsch = [[String(k), zw(p, 'a', s * q, 'b'), 'Gekürzt wird der gemeinsame Faktor \\(' + tx(F) + '\\). Im Nenner bleibt der andere Faktor übrig.', 'übrig']];
          weg = tx(term) + ' = ' + tx('(' + k + F + ')/(' + F + G + ')') + ' = ' + tx('(' + z_ + ')/(' + n_ + ')');
          tipp = 'Struktur zuerst: Oben lässt sich ein Faktor ausklammern, unten steht eine Differenz zweier Quadrate. Faktorisiere beide, dann kürze.';
        }
        return { term: term, text: 'Kürze vollständig: \\(' + tx(term) + '\\).', z: z_, n: n_, falsch: falsch, tipp: tipp, weg: weg };
      })
    };

    var NAMEN = { t: 'Term', z: 'Zähler', n: 'Nenner', l: 'linke Seite', r: 'rechte Seite', w: 'Ergebnis', k: 'Zahl im Kästchen', q: 'Zahl oder Bruch' };
    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false;
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        for (var v = 0; v < 60 && gesperrt(A); v++) A = T.neu();
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '\\}'), '<input type="text" inputmode="text" autocomplete="off" autocapitalize="off" spellcheck="false"' + (T.schmal ? ' class="ue-schmal"' : '') + ' aria-label="' + NAMEN[f] + '" data-f="' + f + '">'); });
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
