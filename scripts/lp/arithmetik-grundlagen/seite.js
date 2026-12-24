<script>
/* Leitprogramm Arithmetik/Algebra: Grundlagen (GF 1.1) — Termbaum (lesen, setzen, auswerten), Auswerter (Kapitel 1),
   Strukturbaum zum Bauen und Benennen (Kapitel 2), Termpaare am Zahlenstrahl (Kapitel 3), Flächenmodell (Kapitel 4),
   je mit Aufgabenleiste; Übungen mit Rückmeldung; feste Bäume und Flächenbilder der Aufgaben.
   Aufgabenleiste und Übungsgerüst wie im Leitprogramm Lineare Gleichungen (scripts/lp/lineare-gleichungen/seite.js).
   Notation wie auf der Themenseite 1.1: Malpunkt ausgeschrieben, Dezimalpunkt, Hauptoperation = zuletzt ausgeführt.
   Eine Farbe, eine Bedeutung (wie in den Clips): blau = erster Baustein (linker Term), orange = zweiter Baustein
   (rechter Term) · grün = Ergebnis, Zwischenergebnis · rot = Fehler. Die Hauptoperation steht ungefärbt zwischen
   ihren beiden farbigen Bausteinen. */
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
  function tz(n){ var r = Math.round(n * 1000) / 1000; return r < 0 ? '-' + Math.abs(r) : String(r); }
  /* Zahl lesen: -3, 0.5, 1/2; Dezimalkomma wird verstanden (und angemerkt). */
  function zahl(s){
    var komma = /\d,\d/.test(s);
    s = String(s).trim().replace(/\u2212/g, '-').replace(/(\d),(\d)/g, '$1.$2').replace(/\s+/g, '').replace(/^\+/, '');
    if (!s) return { wert: NaN, leer: true };
    var m = s.match(/^(-?(?:\d+(?:\.\d+)?|\.\d+))\/(-?\d+(?:\.\d+)?)$/);
    if (m) return { wert: parseFloat(m[1]) / parseFloat(m[2]), komma: komma };
    return { wert: /^-?(\d+(\.\d+)?|\.\d+)$/.test(s) ? parseFloat(s) : NaN, komma: komma };
  }

  /* ---------- Termbaum ----------
     Knoten: { t: 'n', v } Zahl · { t: 'v', n } Variable · { t: '+' | '-' | '*' | ':' | '/' | '^', a, b } ·
     { t: 'neg', a } Vorzeichen · { t: 'w', a } Quadratwurzel. '/' ist der Bruchstrich, ':' das Divisionszeichen.
     lies('3*(x+2)^2-5') baut den Baum nach den Vorrangregeln: Klammer, Potenz, Punkt, Strich; gleiche Stufe von
     links nach rechts; das Vorzeichen bindet schwächer als die Potenz (−x² = −(x²)). */
  function lies(s){
    var i = 0; s = s.replace(/\s+/g, '');
    function atom(){
      var c = s[i];
      if (c === '('){ i++; var e = summe(); i++; return e; }
      if (c === 'w'){ i += 2; var r = summe(); i++; return { t: 'w', a: r }; }
      if (/[0-9]/.test(c)){ var j = i; while (i < s.length && /[0-9.]/.test(s[i])) i++; return { t: 'n', v: parseFloat(s.slice(j, i)) }; }
      i++; return { t: 'v', n: c };
    }
    function potenz(){ var b = atom(); if (s[i] === '^'){ i++; return { t: '^', a: b, b: atom() }; } return b; }
    function bruch(){ var a = potenz(); while (s[i] === '/'){ i++; a = { t: '/', a: a, b: potenz() }; } return a; }
    function vorz(){ if (s[i] === '-'){ i++; return { t: 'neg', a: vorz() }; } return bruch(); }
    function produkt(){ var a = vorz(); while (s[i] === '*' || s[i] === ':'){ var o = s[i++]; a = { t: o, a: a, b: vorz() }; } return a; }
    function summe(){ var a = produkt(); while (s[i] === '+' || s[i] === '-'){ var o = s[i++]; a = { t: o, a: a, b: produkt() }; } return a; }
    return summe();
  }
  var RANG = { '+': 1, '-': 1, '*': 2, ':': 2, 'neg': 2, '^': 4, '/': 9, 'w': 9, 'n': 9, 'v': 9 };
  var ZEICHEN = { '+': '+', '-': '−', '*': '·', ':': ':' };
  var OPNAME = { '+': 'Addition', '-': 'Subtraktion', '*': 'Multiplikation', ':': 'Division', '/': 'Division', '^': 'Potenz', 'neg': 'Vorzeichen', 'w': 'Wurzel' };
  var TERMNAME = { '+': 'eine Summe', '-': 'eine Differenz', '*': 'ein Produkt', ':': 'ein Quotient', '/': 'ein Quotient (Bruch)', '^': 'eine Potenz', 'neg': 'eine Gegenzahl', 'w': 'eine Wurzel' };
  var KURZ = { '+': 'Summe', '-': 'Differenz', '*': 'Produkt', ':': 'Quotient', '/': 'Bruch', '^': 'Potenz', 'neg': 'Gegenzahl', 'w': 'Wurzel' };
  var ROLLE = { '+': ['ein Summand', 'ein Summand'], '-': ['der Minuend', 'der Subtrahend'], '*': ['ein Faktor', 'ein Faktor'],
    ':': ['der Dividend', 'der Divisor'], '/': ['der Zähler', 'der Nenner'], '^': ['die Basis', 'der Exponent'],
    'neg': ['die Zahl hinter dem Vorzeichen'], 'w': ['der Term unter der Wurzel'] };
  function blatt(k){ return k.t === 'n' || k.t === 'v'; }
  /* Braucht das Kind als Operand von «eltern» eine Klammer? Bruchstrich und Wurzel klammern selbst. */
  function klammer(eltern, kind, rechts){
    var e = eltern.t;
    if (e === '/' || e === 'w') return false;
    if (kind.t === 'n') return kind.v < 0 && !(e === '^' && rechts) && !(!rechts && (e === '+' || e === '-'));
    if (kind.t === 'v') return false;
    if (e === '^') return !rechts;
    if (e === 'neg') return RANG[kind.t] < 4;
    if (kind.t === 'neg') return rechts;
    if (RANG[kind.t] < RANG[e]) return true;
    return rechts && RANG[kind.t] === RANG[e];
  }
  /* Term als HTML; mit klick = true sind die Operationen Knöpfe mit ihrem Pfad ('' = Wurzel, '0' links, '1' rechts). */
  function termHtml(k, p, klick){
    function op(inh, cls, name){
      return klick ? '<button type="button" class="t-op' + (cls ? ' ' + cls : '') + '" data-p="' + p + '" aria-label="' + name + '">' + inh + '</button>'
                   : '<span class="t-op' + (cls ? ' ' + cls : '') + '">' + inh + '</span>';
    }
    function kind(c, rechts, pfad){ var h = termHtml(c, pfad, klick); return klammer(k, c, rechts) ? '<span class="t-kl">(</span>' + h + '<span class="t-kl">)</span>' : h; }
    switch (k.t){
      case 'n': return '<span class="t-z' + (k.neu ? ' neu' : '') + '">' + z(k.v) + '</span>';
      case 'v': return '<i class="t-v">' + k.n + '</i>';
      case 'neg': return op('−', 't-vz', OPNAME.neg) + kind(k.a, true, p + '0');
      case 'w': return '<span class="t-wurzel">' + op('√', 't-wz', OPNAME.w) + '<span class="t-rad">' + termHtml(k.a, p + '0', klick) + '</span></span>';
      case '^': return kind(k.a, false, p + '0') + '<sup>' + op(termHtml(k.b, p + '1', false), 't-hoch', OPNAME['^']) + '</sup>';
      case '/': return '<span class="t-bruch"><span class="t-zae">' + termHtml(k.a, p + '0', klick) + '</span>' + op('', 't-strich', 'Bruchstrich') + '<span class="t-nen">' + termHtml(k.b, p + '1', klick) + '</span></span>';
      default: return kind(k.a, false, p + '0') + ' ' + op(ZEICHEN[k.t], '', OPNAME[k.t]) + ' ' + kind(k.b, true, p + '1');
    }
  }
  /* Term als LaTeX; «mark» ist der Pfad eines Bausteins, der unterstrichen wird. */
  function tex(k, eltern, rechts, p, mark){
    var s; p = p || '';
    switch (k.t){
      case 'n': s = tz(k.v); break;
      case 'v': s = k.n; break;
      case 'neg': s = '-' + tex(k.a, k, true, p + '0', mark); break;
      case 'w': s = '\\sqrt{' + tex(k.a, k, false, p + '0', mark) + '}'; break;
      case '^': s = tex(k.a, k, false, p + '0', mark) + '^{' + tex(k.b, k, true, p + '1', mark) + '}'; break;
      case '/': s = '\\dfrac{' + tex(k.a, k, false, p + '0', mark) + '}{' + tex(k.b, k, true, p + '1', mark) + '}'; break;
      default: s = tex(k.a, k, false, p + '0', mark) + ({ '+': ' + ', '-': ' - ', '*': ' \\cdot ', ':': ' : ' })[k.t] + tex(k.b, k, true, p + '1', mark);
    }
    if (eltern && klammer(eltern, k, rechts)) s = '(' + s + ')';
    return mark != null && mark === p ? '\\underline{' + s + '}' : s;
  }
  function wert(k, env){
    switch (k.t){
      case 'n': return k.v;
      case 'v': return env[k.n];
      case 'neg': return -wert(k.a, env);
      case 'w': return Math.sqrt(wert(k.a, env));
      case '+': return wert(k.a, env) + wert(k.b, env);
      case '-': return wert(k.a, env) - wert(k.b, env);
      case '*': return wert(k.a, env) * wert(k.b, env);
      case '^': return Math.pow(wert(k.a, env), wert(k.b, env));
      default: return wert(k.a, env) / wert(k.b, env);
    }
  }
  function setzeEin(k, env){
    if (k.t === 'v') return k.n in env ? { t: 'n', v: env[k.n] } : k;
    if (k.t === 'n') return { t: 'n', v: k.v };
    var r = { t: k.t, a: setzeEin(k.a, env) }; if (k.b) r.b = setzeEin(k.b, env); return r;
  }
  function hol(k, p){ for (var i = 0; i < p.length; i++) k = p[i] === '0' ? k.a : k.b; return k; }
  function ersetze(k, p, neu){
    if (!p.length) return neu;
    var r = { t: k.t, a: k.a }; if (k.b) r.b = k.b; if (k.v != null) r.v = k.v; if (k.n) r.n = k.n;
    if (p[0] === '0') r.a = ersetze(k.a, p.slice(1), neu); else r.b = ersetze(k.b, p.slice(1), neu);
    return r;
  }
  function ohneNeu(k){ if (k.neu) delete k.neu; if (k.a) ohneNeu(k.a); if (k.b) ohneNeu(k.b); }
  function bereit(k){ return !blatt(k) && k.a.t === 'n' && (!k.b || k.b.t === 'n'); }
  function stufe(k){ return k.t === '^' || k.t === 'w' ? 2 : (k.t === '+' || k.t === '-') ? 4 : 3; }
  /* Alle Operationen mit Pfad und Klammertiefe (Zähler, Nenner und Radikand zählen als Klammer). */
  function alleOps(k, p, tiefe, aus){
    if (blatt(k)) return aus;
    aus.push([p, k, tiefe]);
    function kt(c, r){ return tiefe + ((k.t === '/' || k.t === 'w' || klammer(k, c, r)) ? 1 : 0); }
    alleOps(k.a, p + '0', kt(k.a, k.t === 'neg'), aus);
    if (k.b) alleOps(k.b, p + '1', kt(k.b, true), aus);
    return aus;
  }
  /* Die Operation, die nach der Regel als Nächstes dran ist: innerste Klammer, dann Stufe, dann von links. */
  function ueblich(k){
    var r = alleOps(k, '', 0, []).filter(function(e){ return bereit(e[1]); });
    r.sort(function(a, b){ return b[2] - a[2] || stufe(a[1]) - stufe(b[1]) || (a[0] < b[0] ? -1 : 1); });
    return r[0];
  }
  /* Rechenkette: jede Zeile ein Zustand, bis nur noch eine Zahl dasteht. */
  function kette(k, als){
    var aus = [als(k)], g = 0, neutral = tex(k);
    while (k.t !== 'n' && g++ < 40){
      var u = ueblich(k); if (!u) break;
      k = ersetze(k, u[0], { t: 'n', v: wert(u[1], {}) });
      var s = als(k), n = tex(k); if (n !== neutral){ aus.push(s); neutral = n; }   // Vergleich über tex(): «−9» als Vorzeichen-Knoten und als Zahl sehen gleich aus
    }
    return aus;
  }
  /* Warum die angetippte Operation noch nicht dran ist. */
  function warumNicht(k){
    var c = k.a.t !== 'n' ? k.a : k.b, rechts = c !== k.a || k.t === 'neg';
    if (k.t === '/') return 'Der Bruchstrich wirkt wie eine Klammer um Zähler und Nenner: Zuerst ausrechnen, was oben und unten steht.';
    if (k.t === 'w') return 'Die Wurzel klammert, was unter ihr steht: Zuerst \\(' + tex(c) + '\\) ausrechnen.';
    if (klammer(k, c, rechts)) return 'Klammer zuerst: \\(' + tex(c) + '\\) ist noch nicht ausgerechnet.';
    var sc = stufe(c), sk = stufe(k);
    if (k.t === 'neg' && sc === 2) return 'Potenz vor Vorzeichen: \\(' + tex(k) + '\\) heisst \\(-(' + tex(c) + ')\\). Zuerst die Potenz.';
    if (sc === 2) return (c.t === 'w' ? 'Wurzel' : 'Potenz') + (sk === 3 ? ' vor Punkt' : ' vor Strich') + ': Zuerst \\(' + tex(c) + '\\).';
    if (sc === 3 && sk === 4) return 'Punkt vor Strich: Zuerst \\(' + tex(c) + '\\).';
    return 'Gleiche Stufe: von links nach rechts. Zuerst \\(' + tex(c) + '\\).';
  }
  /* Der Term mit gefärbten Bausteinen der Hauptoperation: erster blau, zweiter orange. */
  function gefaerbt(k){
    if (blatt(k)) return termHtml(k, '', false);
    function teil(c, rechts, cls){ var h = termHtml(c, '', false); return sp(cls, klammer(k, c, rechts) ? '(' + h + ')' : h); }
    switch (k.t){
      case 'neg': return '−' + teil(k.a, true, 'tx-blau');
      case 'w': return '<span class="t-wurzel"><span class="t-op t-wz">√</span><span class="t-rad tx-blau">' + termHtml(k.a, '', false) + '</span></span>';
      case '^': return teil(k.a, false, 'tx-blau') + '<sup class="tx-orange">' + termHtml(k.b, '', false) + '</sup>';
      case '/': return '<span class="t-bruch"><span class="t-zae tx-blau">' + termHtml(k.a, '', false) + '</span><span class="t-op t-strich"></span><span class="t-nen tx-orange">' + termHtml(k.b, '', false) + '</span></span>';
      default: return teil(k.a, false, 'tx-blau') + ' <b class="t-haupt">' + ZEICHEN[k.t] + '</b> ' + teil(k.b, true, 'tx-orange');
    }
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
  function meldung(rueck, cls, html){ rueck.className = 'tb-rueck' + (cls ? ' ' + cls : ''); rueck.innerHTML = html || ''; if (html) setzen(rueck); }

  /* ---------- Kapitel 1: Auswerter ----------
     Unterschied zur Animation «Auswertungs-Reihenfolge» der Themenseite: Dort führt ein Schritt-Regler durch drei
     feste Terme. Hier tippen die Lernenden selbst die Operation an, die als Nächstes dran ist; jede gültige
     Reihenfolge führt zum Ziel, ein verfrühter Tipp bekommt die Regel genannt, die er verletzt. Bei den Aufgaben
     «Hauptoperation» wird nicht gerechnet, sondern direkt die zuletzt ausgeführte Operation angetippt.
     Aufgaben: { text, term, art: 'rechnen' | 'haupt' }. Die Terme sind nicht die Beispiele aus den Clips
     (2 + 3·4, 3·(2+2)² − 5, 10 − 3 + 2, 8 : 4 · 2, (2 + 3)·4). */
  function Auswerter(fig){
    var verl = fig.querySelector('.tb-verlauf'), feld = fig.querySelector('.tb-term'), rueck = fig.querySelector('.tb-rueck'),
        neuB = fig.querySelector('.tb-neu');
    var A = null, start = null, baum = null, zeilen = [], fertig = false, pruefen = function(){};
    function zeichnen(){
      if (!A){ verl.innerHTML = ''; feld.innerHTML = ''; neuB.disabled = true; return; }
      neuB.disabled = false;
      verl.innerHTML = zeilen.map(function(h, j){ return '<div class="tb-zeile"><span class="tb-gl">' + (j ? '=' : '') + '</span><span class="term">' + h + '</span></div>'; }).join('');
      feld.innerHTML = fertig ? '' : '<span class="tb-gl">' + (zeilen.length ? '=' : '') + '</span><span class="term">' + termHtml(baum, '', true) + '</span>';
      feld.querySelectorAll('button.t-op').forEach(function(b){ b.addEventListener('click', function(){ tippe(b.dataset.p); }); });
    }
    function tippe(p){
      var k = hol(baum, p);
      if (A.art === 'haupt'){
        if (p === ''){
          fertig = true; zeilen = [gefaerbt(start)];
          meldung(rueck, 'richtig', '✓ Richtig: Die ' + OPNAME[k.t] + ' wird zuletzt ausgeführt. Der Term ist ' + TERMNAME[k.t] + '.');
          zeichnen(); pruefen(); return;
        }
        return meldung(rueck, 'falsch', 'Diese ' + OPNAME[k.t] + ' wird früher ausgeführt: Sie liefert erst den Baustein \\(' + tex(k) + '\\). Welche Operation kommt <b>ganz zuletzt</b>?');
      }
      if (!bereit(k)) return meldung(rueck, 'falsch', warumNicht(k));
      var u = ueblich(baum), letzte = p === '';
      ohneNeu(baum);
      zeilen.push(termHtml(baum, '', false));
      baum = ersetze(baum, p, { t: 'n', v: wert(k, {}), neu: true });
      if (letzte){
        fertig = true; zeilen[0] = gefaerbt(start); zeilen.push(termHtml(baum, '', false));
        meldung(rueck, 'richtig', '✓ Fertig. Zuletzt ausgeführt: die ' + OPNAME[k.t] + ' — das ist die <b>Hauptoperation</b>. Der Term ist ' + TERMNAME[k.t] + '.');
      } else if (u[0] !== p) meldung(rueck, 'hinweis', 'Erlaubt, das Ergebnis bleibt gleich. Nach der Regel «Klammer vor Potenz vor Punkt vor Strich, sonst von links nach rechts» wäre zuerst \\(' + tex(u[1]) + '\\) dran gewesen.');
      else meldung(rueck, '', '');
      zeichnen(); if (fertig) pruefen();
    }
    neuB.addEventListener('click', function(){ if (A) laden(A); });
    function laden(a){ A = a; start = lies(a.term); baum = lies(a.term); zeilen = []; fertig = false; meldung(rueck, '', ''); zeichnen(); }
    return {
      laden: laden,
      leeren: function(){ A = null; zeilen = []; fertig = false; meldung(rueck, '', ''); zeichnen(); },
      zustand: function(){ return { fertig: fertig, aufgabe: A }; },
      setPruefen: function(f){ pruefen = f; }
    };
  }
  function termSim(id, Bau, aufgaben){
    var fig = document.getElementById(id); if (!fig) return;
    var U = Bau(fig);
    fig.__aufgaben = aufgaben; fig.__U = U;      // Testhaken
    var sim = { zustand: U.zustand, aufraeumen: function(){}, ende: U.leeren };
    var pr = Leiste(fig, aufgaben.map(function(a){
      return { text: a.text, setup: function(){ U.laden(a); }, ok: function(s){ return s.fertig && s.aufgabe === a; } }; }), sim);
    U.setPruefen(pr);
  }
  var TIPP = 'Tippe immer die Operation an, die als Nächstes dran ist: ';
  termSim('sim1', Auswerter, [
    { art: 'rechnen', term: '4+2*5', text: TIPP + '\\(4 + 2 \\cdot 5\\)' },
    { art: 'rechnen', term: '18-12:3+2', text: TIPP + '\\(18 - 12 : 3 + 2\\)' },
    { art: 'rechnen', term: '2*(7-4)^2', text: TIPP + '\\(2 \\cdot (7 - 4)^2\\)' },
    { art: 'rechnen', term: '30-2*3^2+4', text: TIPP + '\\(30 - 2 \\cdot 3^2 + 4\\)' },
    { art: 'rechnen', term: '(6+2*5)/4-1', text: 'Ein Bruch: Tippe den Bruchstrich an, sobald er dran ist. \\(\\dfrac{6 + 2 \\cdot 5}{4} - 1\\)' },
    { art: 'rechnen', term: 'w(20+5)*2', text: 'Eine Wurzel: Tippe das Wurzelzeichen an, sobald es dran ist. \\(\\sqrt{20 + 5} \\cdot 2\\)' },
    { art: 'haupt', term: '5*(x-1)+2', text: 'Ohne zu rechnen: Tippe die <b>Hauptoperation</b> an — die Operation, die zuletzt ausgeführt wird. \\(5 \\cdot (x - 1) + 2\\)' },
    { art: 'haupt', term: '5*(x-1)^2', text: 'Tippe die Hauptoperation an: \\(5 \\cdot (x - 1)^2\\)' },
    { art: 'haupt', term: '(2*x+1)^2', text: 'Tippe die Hauptoperation an (bei einer Potenz den Exponenten): \\((2 \\cdot x + 1)^2\\)' }
  ]);

  /* ---------- Kapitel 2: Strukturbaum bauen und Bausteine benennen ----------
     Unterschied zur Animation «Strukturbaum erkunden» der Themenseite: Dort erscheint der fertige Baum zu vier
     Vorgaben oder einem eigenen Term. Hier bauen die Lernenden ihn von oben nach unten selbst — in jedem Kasten
     die zuletzt ausgeführte Operation antippen — und tippen danach benannte Bausteine an.
     Aufgaben: { text, term, art: 'bau' } oder { text, term, art: 'baustein', ziel: Pfad }. Nicht die Clip-Terme
     3·(x+2)² − 5 und (2x+3)/(x²−1). */
  var OPSYM = { '+': '+', '-': '−', '*': '·', ':': ':', '/': '—', '^': 'hoch', 'neg': '−', 'w': '√' };
  function baumHtml(k, p, modus, geteilt, ohne){
    var farbe = p === '' ? '' : (p.slice(-1) === '0' ? ' f-a' : ' f-b');
    if (blatt(k)){
      var b = '<span class="term">' + termHtml(k, p, false) + '</span>';
      return '<div class="sb-knoten">' + (modus === 'wahl' ? '<button type="button" class="sb-kopf sb-blatt sb-wahl' + farbe + '" data-p="' + p + '">' + b + '</button>'
        : '<div class="sb-kopf sb-blatt' + farbe + '">' + b + '</div>') + '</div>';
    }
    if (modus === 'bau' && !geteilt[p])
      return '<div class="sb-knoten"><div class="sb-kasten term' + farbe + '" data-p="' + p + '">' + termHtml(k, p, true) + '</div></div>';
    var kopf = (ohne ? '' : '<span class="sb-teil term">' + termHtml(k, p, false) + '</span>')
      + '<span class="sb-op">' + OPSYM[k.t] + '</span><span class="sb-name">' + KURZ[k.t] + '</span>';
    var kinder = [k.a].concat(k.b ? [k.b] : []);
    return '<div class="sb-knoten">' + (modus === 'wahl' ? '<button type="button" class="sb-kopf sb-wahl' + farbe + '" data-p="' + p + '">' + kopf + '</button>'
        : '<div class="sb-kopf' + farbe + '">' + kopf + '</div>')
      + '<div class="sb-kinder">' + kinder.map(function(c, j){ return baumHtml(c, p + j, modus, geteilt, ohne); }).join('') + '</div></div>';
  }
  function rolleVon(baum, p){
    if (p === '') return 'der ganze Term mit der Hauptoperation zuoberst';
    var e = hol(baum, p.slice(0, -1));
    return ROLLE[e.t][+p.slice(-1)] + ' von \\(' + tex(e) + '\\)';
  }
  function Strukturbaum(fig){
    var feld = fig.querySelector('.sb-baum'), rueck = fig.querySelector('.tb-rueck');
    var A = null, baum = null, geteilt = {}, fertig = false, pruefen = function(){};
    function zeichnen(){
      if (!A){ feld.innerHTML = ''; return; }
      feld.innerHTML = baumHtml(baum, '', A.art === 'bau' ? 'bau' : (fertig ? 'fest' : 'wahl'), geteilt, false);
      feld.querySelectorAll('button.t-op').forEach(function(b){ b.addEventListener('click', function(){ teile(b.dataset.p, b.closest('.sb-kasten').dataset.p); }); });
      feld.querySelectorAll('button.sb-wahl').forEach(function(b){ b.addEventListener('click', function(){ waehle(b.dataset.p); }); });
    }
    function teile(q, p){
      var k = hol(baum, q);
      if (q !== p) return meldung(rueck, 'falsch', 'Diese ' + OPNAME[k.t] + ' wird früher ausgeführt: Sie liefert erst den Baustein \\(' + tex(k) + '\\). Welche Operation dieses Kastens wird <b>zuletzt</b> ausgeführt?');
      geteilt[p] = true;
      var r = ROLLE[k.t], namen = k.b ? (r[0] === r[1] ? 'Beide Bausteine heissen ' + (k.t === '+' ? 'Summand' : 'Faktor') + '.'
        : 'Links ' + r[0] + ', rechts ' + r[1] + '.') : '';
      if (k.t === '/') namen = 'Oben der Zähler, unten der Nenner.';
      if (alleOps(baum, '', 0, []).every(function(e){ return geteilt[e[0]]; })){
        fertig = true; meldung(rueck, 'richtig', '✓ Der Baum steht. Zuoberst die Hauptoperation: Der Term ist ' + TERMNAME[baum.t] + '.');
      } else meldung(rueck, 'richtig', '✓ ' + KURZ[k.t] + '. ' + namen);
      zeichnen(); if (fertig) pruefen();
    }
    function waehle(p){
      if (p === A.ziel){
        fertig = true; meldung(rueck, 'richtig', '✓ Richtig: \\(' + tex(hol(baum, p)) + '\\) ist ' + rolleVon(baum, p) + '.');
        zeichnen(); pruefen(); return;
      }
      meldung(rueck, 'falsch', 'Das ist ' + rolleVon(baum, p) + '. Schau, <b>unter</b> welcher Operation der gesuchte Baustein hängt: Sie gibt ihm den Namen.');
    }
    return {
      laden: function(a){ A = a; baum = lies(a.term); geteilt = {}; fertig = false; meldung(rueck, '', ''); zeichnen(); },
      leeren: function(){ A = null; fertig = false; meldung(rueck, '', ''); zeichnen(); },
      zustand: function(){ return { fertig: fertig, aufgabe: A }; },
      setPruefen: function(f){ pruefen = f; }
    };
  }
  var BAU = 'Bau den Strukturbaum: Tippe in jedem Kasten die Operation an, die <b>zuletzt</b> ausgeführt wird. ';
  termSim('sim2', Strukturbaum, [
    { art: 'bau', term: '2*x+7', text: BAU + '\\(2 \\cdot x + 7\\)' },
    { art: 'bau', term: '4*(x-3)^2+1', text: BAU + '\\(4 \\cdot (x - 3)^2 + 1\\)' },
    { art: 'bau', term: '(x+5)*(2*x-1)', text: BAU + '\\((x + 5) \\cdot (2 \\cdot x - 1)\\)' },
    { art: 'bau', term: '(3*x-2)/(x+4)', text: 'Ein Bruch: Auch hier beginnst du oben. Welche Operation wird <b>zuletzt</b> ausgeführt? \\(\\dfrac{3 \\cdot x - 2}{x + 4}\\)' },
    { art: 'baustein', term: '6-2*(x+1)', ziel: '1', text: 'Der Baum von \\(6 - 2 \\cdot (x + 1)\\) steht. Tippe den <b>Subtrahenden</b> an.' },
    { art: 'baustein', term: '5*(x+3)^2', ziel: '10', text: 'Baum von \\(5 \\cdot (x + 3)^2\\): Tippe die <b>Basis</b> der Potenz an.' },
    { art: 'baustein', term: '(x^2+1)/(2*x)', ziel: '1', text: 'Baum von \\(\\dfrac{x^2 + 1}{2 \\cdot x}\\): Tippe den <b>Nenner</b> an.' }
  ]);

  /* Feste Bäume in Festhalten und Aufgaben: Element .baum-fest mit data-term und wahlweise data-ohne. Mit data-ohne
     fehlen die Teilterme über den Knoten — dann ist der Term aus dem Baum zu lesen. */
  document.querySelectorAll('.baum-fest[data-term]').forEach(function(d){
    d.innerHTML = baumHtml(lies(d.dataset.term), '', 'fest', {}, d.hasAttribute('data-ohne'));
    d.setAttribute('role', 'img');
    if (!d.getAttribute('aria-label')) d.setAttribute('aria-label', 'Strukturbaum');
  });

  /* ---------- Kapitel 3: Termpaare am Zahlenstrahl ----------
     Die Themenseite hat dazu keine Animation (nur den Kasten «Häufige Fehler» mit x = 3). Die Simulation zeigt je
     zwei Terme, die sich nur in der Struktur unterscheiden, rechnet beide für das eingestellte x Schritt für
     Schritt vor und legt die beiden Werte auf einen Zahlenstrahl. Start: Paar A mit x = 3 wie im Clip und im
     Kasten der Themenseite. Fenster je Paar so, dass alle Werte für x von −4 bis 4 im Bild liegen
     (nachgerechnet: A −16…16, B 0…64, C −10…18, D −1…7). */
  (function(){
    var fig = document.getElementById('sim3'); if (!fig) return;
    var svg = fig.querySelector('svg'), xr = fig.querySelector('input[data-p="x"]'), fam = fig.querySelector('.sim-wahl');
    var PAAR = { A: ['-x^2', '(-x)^2', -18, 18, 4], B: ['2*x^2', '(2*x)^2', -4, 68, 8], C: ['2+x*3', '(2+x)*3', -12, 20, 4], D: ['(x+6)/2', 'x+6/2', -2, 8, 1] };
    var bewegt = {}, besucht = {}, pruefen = function(){};
    xr.addEventListener('input', function(){ bewegt.x = true; besucht[fam.value + xr.value] = true; zeichnen(); });
    fam.addEventListener('change', zeichnen);
    function zust(){
      var x = +xr.value, P = PAAR[fam.value], w1 = wert(lies(P[0]), { x: x }), w2 = wert(lies(P[1]), { x: x });
      xr.parentNode.querySelector('.sl-val').textContent = z(x);
      return { fam: fam.value, x: x, w1: w1, w2: w2, gleich: gl(w1, w2), bewegt: bewegt, besucht: besucht };
    }
    var sim = { zustand: zust, zeichnen: zeichnen,
      aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; for (var j in besucht) delete besucht[j]; fam.value = 'A'; } };
    function zeile(t, x, cls){
      var b = lies(t), k = kette(setzeEin(b, { x: x }), function(q){ return termHtml(q, '', false); });
      return '<div class="pa-zeile"><span class="term ' + cls + '">' + termHtml(b, '', false) + '</span> <span class="term">= ' + k.join(' = ') + '</span></div>';
    }
    function zeichnen(){
      var s = zust(), P = PAAR[s.fam], W = 320, x0 = P[2], x1 = P[3], Y = 46;
      function X(v){ return 14 + (v - x0) / (x1 - x0) * (W - 28); }
      while (svg.firstChild) svg.removeChild(svg.firstChild);
      el(svg, 'line', { x1: 6, y1: Y, x2: W - 6, y2: Y, 'class': 'achse' });
      el(svg, 'polygon', { points: (W - 1) + ',' + Y + ' ' + (W - 8) + ',' + (Y - 3.5) + ' ' + (W - 8) + ',' + (Y + 3.5), 'class': 'pfeil' });
      for (var v = Math.ceil(x0 / P[4]) * P[4]; v <= x1; v += P[4]){
        el(svg, 'line', { x1: X(v), y1: Y - 4, x2: X(v), y2: Y + 4, 'class': 'achse' });
        if (s.fam !== 'D' || v % 2 === 0) el(svg, 'text', { x: X(v), y: Y + 16, 'text-anchor': 'middle', 'class': 'skala' }, z(v));
      }
      var c1 = s.gleich ? 'p-loes' : 'p-links', c2 = s.gleich ? 'p-loes' : 'p-rechts';
      el(svg, 'line', { x1: X(s.w1), y1: Y - 20, x2: X(s.w1), y2: Y, 'class': 'senk' });
      el(svg, 'circle', { cx: X(s.w1), cy: Y - 20, r: 5.5, 'class': c1 });
      el(svg, 'text', { x: X(s.w1), y: Y - 29, 'text-anchor': 'middle', 'class': 'p-text ' + c1 }, z(s.w1));
      el(svg, 'line', { x1: X(s.w2), y1: Y, x2: X(s.w2), y2: Y + 26, 'class': 'senk' });
      el(svg, 'circle', { cx: X(s.w2), cy: Y + 26, r: 5.5, 'class': c2 });
      el(svg, 'text', { x: X(s.w2), y: Y + 43, 'text-anchor': 'middle', 'class': 'p-text ' + c2 }, z(s.w2));
      fig.querySelector('[data-rolle="formel"]').innerHTML = '<div class="pa-x">x = ' + z(s.x) + '</div>' + zeile(P[0], s.x, 'tx-blau') + zeile(P[1], s.x, 'tx-orange')
        + '<div class="pa-x">' + (s.gleich ? sp('tx-gruen', 'gleicher Wert') : 'Unterschied: ' + z(Math.abs(s.w1 - s.w2))) + '</div>';
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde Paar A, \\(-x^2\\) und \\((-x)^2\\): Zieh an \\(x\\). Welcher der beiden Werte wird nie positiv?', ok: function(s){ return s.fam === 'A' && s.bewegt.x; } },
      { text: 'Paar A: Stell \\(x\\) so ein, dass beide Terme denselben Wert haben.', ok: function(s){ return s.fam === 'A' && s.gleich; } },
      { text: 'Paar A: Die beiden Werte sollen \\(32\\) auseinanderliegen.', ok: function(s){ return s.fam === 'A' && gl(Math.abs(s.w1 - s.w2), 32); } },
      { text: 'Wähle Paar B, \\(2 \\cdot x^2\\) und \\((2 \\cdot x)^2\\). Stell \\(x\\) so ein, dass \\((2 \\cdot x)^2 = 16\\) ist.', ok: function(s){ return s.fam === 'B' && gl(s.w2, 16); } },
      { text: 'Paar B: Die beiden Werte sollen sich nur um \\(2\\) unterscheiden.', setup: function(){ fam.value = 'B'; }, ok: function(s){ return s.fam === 'B' && gl(Math.abs(s.w1 - s.w2), 2); } },
      { text: 'Wähle Paar C, \\(2 + x \\cdot 3\\) und \\((2 + x) \\cdot 3\\). Zieh \\(x\\) vom linken bis zum rechten Ende: Werden die Werte je gleich?', ok: function(s){ return s.fam === 'C' && s.besucht['C-4'] && s.besucht.C4; } },
      { text: 'Wähle Paar D mit dem Bruch \\(\\dfrac{x + 6}{2}\\). Stell \\(x\\) so ein, dass der Bruch den Wert \\(1\\) hat.', ok: function(s){ return s.fam === 'D' && gl(s.w1, 1); } }
    ], sim);
    zeichnen();
  })();

  /* ---------- Kapitel 4: Flächenmodell ----------
     Unterschied zur Animation «Flächenmodell» der Themenseite: Dort frei mit einer oder zwei Klammern. Hier mit
     Zielen — einen gegebenen Term bauen, zu zwei Teilflächen die grösste gemeinsame Seite finden (ausklammern) —
     und mit dem zweiten Bild a · (b − c), in dem ein Streifen wegfällt. Reglerfarben wie dort: a neutral, b blau,
     c orange. Start a = 3, b = 4, c = 2 wie auf der Themenseite und im Clip. */
  function flaeche(svg, a, b, c, minus, klein){
    var u = klein ? 14 : 22, x0 = klein ? 20 : 30, y0 = klein ? 20 : 28, breit = minus ? b : b + c;
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    function t(x, y, s, cls, anker){ return el(svg, 'text', { x: x, y: y, 'text-anchor': anker || 'middle', 'class': 'fl-text' + (cls ? ' ' + cls : '') }, s); }
    if (minus && c >= b){ t(160, 60, 'c ist nicht kleiner als b:', '', 'middle'); t(160, 80, 'Es bleibt keine Fläche übrig.', '', 'middle'); return; }
    var bl = minus ? b - c : b;
    el(svg, 'rect', { x: x0, y: y0, width: bl * u, height: a * u, 'class': minus ? 'fl-rest' : 'fl-a' });
    el(svg, 'rect', { x: x0 + bl * u, y: y0, width: c * u, height: a * u, 'class': minus ? 'fl-weg' : 'fl-b' });
    for (var i = 1; i < breit; i++) el(svg, 'line', { x1: x0 + i * u, y1: y0, x2: x0 + i * u, y2: y0 + a * u, 'class': 'fl-gitter' });
    for (var j = 1; j < a; j++) el(svg, 'line', { x1: x0, y1: y0 + j * u, x2: x0 + breit * u, y2: y0 + j * u, 'class': 'fl-gitter' });
    el(svg, 'rect', { x: x0, y: y0, width: breit * u, height: a * u, 'class': 'fl-rand' });
    el(svg, 'line', { x1: x0 + bl * u, y1: y0 - 5, x2: x0 + bl * u, y2: y0 + a * u + 5, 'class': 'fl-schnitt' });
    t(x0 - 7, y0 + a * u / 2 + 4, z(a), '', 'end');
    if (minus){
      t(x0 + b * u / 2, y0 + a * u + (klein ? 16 : 20), 'b = ' + z(b), 'tx-blau');
      t(x0 + (bl + c / 2) * u, y0 - 8, z(c), 'tx-orange');
      t(x0 + bl * u / 2, y0 - 8, z(b) + ' − ' + z(c), '');
    } else {
      t(x0 + b * u / 2, y0 - 8, z(b), 'tx-blau');
      t(x0 + (b + c / 2) * u, y0 - 8, z(c), 'tx-orange');
    }
  }
  (function(){
    var fig = document.getElementById('sim4'); if (!fig) return;
    var svg = fig.querySelector('svg'), R = {}, bild = fig.querySelector('.sim-wahl'), bewegt = {}, pruefen = function(){};
    fig.querySelectorAll('input[type=range]').forEach(function(r){ R[r.dataset.p] = r;
      r.addEventListener('input', function(){ bewegt[r.dataset.p] = true; zeichnen(); }); });
    bild.addEventListener('change', zeichnen);
    function zust(){
      var s = { a: +R.a.value, b: +R.b.value, c: +R.c.value, minus: bild.value === 'minus', bewegt: bewegt };
      for (var p in R) R[p].parentNode.querySelector('.sl-val').textContent = z(s[p]);
      return s;
    }
    var sim = { zustand: zust, zeichnen: zeichnen, aufraeumen: function(){ for (var k in bewegt) delete bewegt[k]; bild.value = 'plus'; } };
    function zeichnen(){
      var s = zust(), a = s.a, b = s.b, c = s.c, o = s.minus ? ' − ' : ' + ', g = s.minus ? a * (b - c) : a * (b + c);
      flaeche(svg, a, b, c, s.minus, false);
      fig.querySelector('[data-rolle="formel"]').innerHTML = s.minus && c >= b
        ? a + ' · (' + sp('tx-blau', b) + ' − ' + sp('tx-orange', c) + '): Das Bild zeigt nur b grösser als c.'
        : a + ' · (' + sp('tx-blau', b) + o + sp('tx-orange', c) + ') = ' + sp('tx-blau', a + ' · ' + b) + o + sp('tx-orange', a + ' · ' + c)
          + ' <span class="nb">= ' + a * b + o + a * c + ' = ' + sp('tx-gruen', g) + '</span>';
      pruefen();
    }
    pruefen = Leiste(fig, [
      { text: 'Erkunde: Zieh an \\(a\\), \\(b\\) und \\(c\\). Stimmt die ganze Fläche immer mit der Summe der beiden Teilflächen überein?', ok: function(s){ return s.bewegt.a && s.bewegt.b && s.bewegt.c; } },
      { text: 'Bau das Rechteck zum Term \\(4 \\cdot (3 + 6)\\).', ok: function(s){ return !s.minus && s.a === 4 && s.b === 3 && s.c === 6; } },
      { text: 'Ausklammern: Die blaue Teilfläche soll \\(8\\) sein, die orange \\(20\\). Welche gemeinsame Seite \\(a\\) passt?', ok: function(s){ return !s.minus && s.a === 4 && s.b === 2 && s.c === 5; } },
      { text: 'Wähle das Bild \\(a \\cdot (b - c)\\) und zeig damit \\(4 \\cdot (5 - 2)\\).', ok: function(s){ return s.minus && s.a === 4 && s.b === 5 && s.c === 2; } },
      { text: 'Bild \\(a \\cdot (b - c)\\): Mit \\(a = 3\\) und \\(b = 5\\) soll die Restfläche \\(3\\) sein.', setup: function(){ bild.value = 'minus'; }, ok: function(s){ return s.minus && s.a === 3 && s.b === 5 && s.c === 4; } },
      { text: 'Bild \\(a \\cdot (b - c)\\): Stell ein, was \\(5 \\cdot 6 - 5 \\cdot 2\\) zeigt.', setup: function(){ bild.value = 'minus'; }, ok: function(s){ return s.minus && s.a === 5 && s.b === 6 && s.c === 2; } }
    ], sim);
    zeichnen();
  })();
  /* Feste Flächenbilder der Aufgaben: <svg class="mini-fl" data-abc="4,5,2" [data-minus]>. */
  document.querySelectorAll('svg.mini-fl[data-abc]').forEach(function(svg){
    var q = svg.dataset.abc.split(',').map(Number), minus = svg.hasAttribute('data-minus');
    svg.setAttribute('viewBox', '0 0 ' + (40 + (minus ? q[1] : q[1] + q[2]) * 14) + ' ' + (44 + q[0] * 14)); svg.setAttribute('role', 'img');
    flaeche(svg, q[0], q[1], q[2], minus, true);
    if (!svg.getAttribute('aria-label')) svg.setAttribute('aria-label', 'Rechteck aus zwei Teilflächen');
  });

  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function zT(v){ return String(+v); }
    function ggT(a, b){ a = Math.abs(a); b = Math.abs(b); while (b){ var t = a % b; a = b; b = t; } return a; }
    function pm(v){ return v < 0 ? '- ' + (-v) : '+ ' + v; }
    function fuell(s, w){ return s.replace(/[abcdn]/g, function(m){ return m in w ? w[m] : m; }); }
    function kandidaten(liste, richtig){
      return liste.filter(function(e, i){ return isFinite(e[0]) && !gl(e[0], richtig) && !liste.slice(0, i).some(function(f){ return gl(f[0], e[0]); }); });
    }

    /* Feste Aufgaben, die eine Zufallsübung nicht treffen darf (HOWTO §15): Clips · Simulationen · Festhalten ·
       Aufgaben der Kapitel · Vortest · Gesamttest. Je Typ ein eigener Schlüssel (T.schl). Die Liste ist nicht von Hand
       geführt: pruef-sperre.mjs sucht jede würfelbare Aufgabe in allen festen Texten (auch als Zwischenschritt
       oder Fehlerbeispiel) und meldet, was fehlt. */
    var SPERRE = [   // erzeugt mit pruef-sperre.mjs --roh (zweimal 400 000 Würfe je Typ, vereinigt); nach jeder neuen festen Aufgabe neu prüfen
      // rechnen: Familie | a | b | c
      're|div|24|4|2', 're|klp|2|7|4', 're|lr|10|3|2', 're|lr|20|6|4', 're|pm|12|2|5', 're|pot|2|3|0', 're|pot|3|4|0',
      're|pot|4|3|0', 're|ps|2|3|4', 're|ps|2|4|3', 're|ps|2|5|2', 're|ps|2|5|3', 're|ps|3|4|5', 're|ps|4|2|5',
      're|ps|6|2|5', 're|ps|7|3|6',
      // hauptop: Term
      'ho|(2*x)^2', 'ho|(x+3)^2', 'ho|(x+4)^2', 'ho|(x+6)/2', 'ho|2*(x+3)', 'ho|2*x+3', 'ho|2*x+5',
      'ho|2*x+7', 'ho|2*x^2', 'ho|3*(x+2)', 'ho|3*(x+2)^2-5', 'ho|3*(x+4)', 'ho|3*(x+5)', 'ho|3*x+2',
      'ho|3*x+4', 'ho|3*x+5', 'ho|3*x+6', 'ho|3*x^2', 'ho|4*(x+3)', 'ho|4*x^2', 'ho|4-2*x',
      'ho|5*(x+2)', 'ho|5*(x+3)', 'ho|5*(x+8)', 'ho|5*x+3', 'ho|5*x+8', 'ho|6*x+4', 'ho|6*x+5',
      'ho|7*x+2',
      // baustein: Term | Pfad
      'bs|(x+3)^2|0', 'bs|(x+3)^2|1', 'bs|(x+4)^2|0', 'bs|(x+4)^2|1', 'bs|2*(x+3)|0', 'bs|2*(x+3)|1', 'bs|2*x+3|0',
      'bs|2*x+3|1', 'bs|2*x+5|0', 'bs|2*x+5|1', 'bs|2*x+7|0', 'bs|2*x+7|1', 'bs|3*(x+2)^2|1', 'bs|3*(x+2)^2|10',
      'bs|3*(x+2)|0', 'bs|3*(x+2)|1', 'bs|3*(x+4)|0', 'bs|3*(x+4)|1', 'bs|3*(x+5)|0', 'bs|3*(x+5)|1', 'bs|3*x+2|0',
      'bs|3*x+2|1', 'bs|3*x+4|0', 'bs|3*x+4|1', 'bs|3*x+5|0', 'bs|3*x+5|1', 'bs|3*x+6|0', 'bs|3*x+6|1',
      'bs|3*x^2-5|0', 'bs|3*x^2-5|1', 'bs|4*(x+3)|0', 'bs|4*(x+3)|1', 'bs|4-2*x|0', 'bs|4-2*x|1', 'bs|5*(x+2)|0',
      'bs|5*(x+2)|1', 'bs|5*(x+3)^2|1', 'bs|5*(x+3)^2|10', 'bs|5*(x+3)|0', 'bs|5*(x+3)|1', 'bs|5*(x+8)|0', 'bs|5*(x+8)|1',
      'bs|5*x+3|0', 'bs|5*x+3|1', 'bs|5*x+8|0', 'bs|5*x+8|1', 'bs|6*x+4|0', 'bs|6*x+4|1', 'bs|6*x+5|0',
      'bs|6*x+5|1', 'bs|7*x+2|0', 'bs|7*x+2|1',
      // ebenen: Term
      'eb|3*(x+2)^2', 'eb|5*(x+3)^2',
      // termwert: Vorlage | a | b | c | (jedes x)
      'tw|V1|3|-5|0|', 'tw|V3|10|2|1|', 'tw|V3|6|2|1|',
      // minus-potenz: a | n
      'mp|2|2', 'mp|6|2', 'mp|7|2',
      // ausmultiplizieren: Form | a | b | c | d
      'am|A|-2|1|-4|0', 'am|A|-3|1|-1|0', 'am|A|2|1|-1|0', 'am|A|2|1|3|0', 'am|A|3|1|2|0', 'am|A|3|1|4|0', 'am|A|3|1|5|0',
      'am|A|3|2|5|0', 'am|A|4|1|3|0', 'am|A|4|2|-3|0', 'am|A|4|2|5|0', 'am|A|4|3|2|0', 'am|A|5|1|-1|0', 'am|A|5|1|2|0',
      'am|A|5|1|3|0', 'am|A|5|2|3|0', 'am|A|5|3|-2|0', 'am|A|6|1|-5|0', 'am|A|6|2|3|0', 'am|B|1|1|-2|7', 'am|B|1|1|-3|8',
      // ausklammern: g | p | q
      'ak|2|1|-1', 'ak|2|1|3', 'ak|2|2|5', 'ak|2|3|2', 'ak|3|1|2', 'ak|3|1|4', 'ak|3|1|5',
      'ak|3|2|5', 'ak|4|1|1', 'ak|4|1|3', 'ak|4|2|-3', 'ak|4|2|5', 'ak|4|3|2', 'ak|5|1|-1',
      'ak|5|1|2', 'ak|5|1|3', 'ak|5|2|3', 'ak|5|3|-2', 'ak|6|1|-5', 'ak|6|2|3', 'ak|7|1|-1',
      // gesetz: Formel
      'gs|(x+3)+7=x+(3+7)', 'gs|x*5=5*x', 'gs|x-5=5-x'
    ];
    /* Ein Eintrag, der mit | endet, sperrt alle Schlüssel, die so beginnen (ein Term mit jedem x, jedem Baustein). */
    function gesperrt(T, A){ if (!T.schl) return false; var s = T.schl(A);
      return SPERRE.some(function(e){ return e === s || (e.charAt(e.length - 1) === '|' && s.indexOf(e) === 0); }); }
    var NAMEN = ['Addition', 'Subtraktion', 'Multiplikation', 'Division', 'Potenz'];

    var TYPEN = {
      /* ── Kapitel 1 ─────────────────────────────────────────────── */
      'rechnen': { felder: ['w'], muster: '= {w}',
        schl: function(A){ return 're|' + A.f + '|' + A.a + '|' + A.b + '|' + A.c; },
        neu: function(){
          var f = zufall(['ps', 'pm', 'lr', 'pot', 'div', 'klp']), a, b, c = 0, term, falsch;
          if (f === 'ps'){ a = zufallG(2, 9); b = zufallG(2, 6); c = zufallG(2, 6); term = a + '+' + b + '*' + c; falsch = [(a + b) * c, 'Punkt vor Strich']; }
          else if (f === 'pm'){ b = zufallG(2, 5); c = zufallG(2, 5); a = b * c + zufallG(1, 9); term = a + '-' + b + '*' + c; falsch = [(a - b) * c, 'Punkt vor Strich']; }
          else if (f === 'lr'){ a = zufallG(10, 20); b = zufallG(2, 8); c = zufallG(2, 7); term = a + '-' + b + '+' + c; falsch = [a - (b + c), 'von links nach rechts']; }
          else if (f === 'pot'){ a = zufallG(2, 5); b = zufallG(2, 4); term = a + '*' + b + '^2'; falsch = [a * b * a * b, 'Potenz vor Punkt']; }
          else if (f === 'div'){ b = zufallG(2, 4); c = zufallG(2, 4); a = b * c * zufallG(1, 4); term = a + ':' + b + '*' + c; falsch = [a / (b * c), 'von links nach rechts']; }
          else { a = zufallG(2, 4); b = zufallG(5, 9); c = zufallG(1, b - 2); term = a + '*(' + b + '-' + c + ')^2'; falsch = [Math.pow(a * (b - c), 2), 'Potenz vor Punkt']; }
          var k = lies(term);
          return { f: f, a: a, b: b, c: c, term: term, w: wert(k, {}), falsch: falsch, text: 'Berechne ohne Taschenrechner: \\(' + tex(k) + '\\)' }; },
        fehler: function(A){ return [[{ w: zT(A.falsch[0]) }, A.falsch[1]]]; },
        pruefen: function(A, e){
          if (gl(e.w, A.w)) return null;
          if (gl(e.w, A.falsch[0])){
            if (A.falsch[1] === 'Punkt vor Strich') return 'Punkt vor Strich: Zuerst das Produkt \\(' + A.b + ' \\cdot ' + A.c + '\\), erst dann die Strichrechnung.';
            if (A.falsch[1] === 'Potenz vor Punkt') return 'Potenz vor Punkt: Zuerst die Potenz ausrechnen, erst dann mit \\(' + A.a + '\\) multiplizieren.';
            return 'Gleiche Stufe: von links nach rechts rechnen. Zuerst die Operation, die weiter links steht.';
          }
          return 'Rechne Stufe um Stufe: Klammer, Potenz, Punkt, Strich — auf gleicher Stufe von links nach rechts.'; },
        loesung: function(A){ return kette(lies(A.term), function(q){ return tex(q); }).join(' = '); } },

      'hauptop': { felder: ['op'], muster: 'Hauptoperation: {op:' + NAMEN.join('|') + '}',
        schl: function(A){ return 'ho|' + A.term; },
        eingabe: function(A){ return { op: A.op }; },
        neu: function(){
          var w, d = 0;
          do { w = { a: zufallG(2, 9), b: zufallG(2, 9), c: zufallG(2, 9) }; } while (w.a === w.b && d++ < 20);
          var term = fuell(zufall(['a*(x+b)', 'a*x+b', 'a-b*x', '(x+a)^2', 'a*x^2', '(x+a)/b', '(x-a)*(x+b)', 'a*(x+b)^2-c', 'x^2+a*x',
            '(a*x)^2', 'a+b*x^2', 'x^2-a', '(x-a)^3', 'a:(x+b)', 'a/(x^2+b)', 'a*(x-b)+c*x']), w), k = lies(term);
          return { term: term, k: k, op: OPNAME[k.t], text: 'Welche Hauptoperation hat \\(' + tex(k) + '\\)?' }; },
        fehler: function(A){ return NAMEN.filter(function(nm){ return nm !== A.op; }).map(function(nm){ return [{ op: nm }, 'zuletzt']; }); },
        pruefen: function(A, e){
          if (e.op === A.op) return null;
          var kommtVor = alleOps(A.k, '', 0, []).some(function(o){ return OPNAME[o[1].t] === e.op; });
          return kommtVor ? 'Eine ' + e.op + ' kommt vor, wird aber nicht <b>zuletzt</b> ausgeführt. Rechne in Gedanken Stufe um Stufe: Was bleibt ganz am Schluss?'
            : 'Eine ' + e.op + ' kommt in diesem Term gar nicht vor. Welche Operation wird zuletzt ausgeführt?'; },
        loesung: function(A){ return tex(A.k) + '\\ \\text{ ist ' + TERMNAME[A.k.t] + ': zuletzt die ' + A.op + '}'; } },

      /* ── Kapitel 2 ─────────────────────────────────────────────── */
      'baustein': { felder: ['name'], muster: 'Der Baustein ist {name:ein Summand|der Minuend|der Subtrahend|ein Faktor|der Zähler|der Nenner|die Basis|der Exponent}',
        schl: function(A){ return 'bs|' + A.term + '|' + A.p; },
        eingabe: function(A){ return { name: A.name }; },
        neu: function(){
          var w, d = 0;
          do { w = { a: zufallG(2, 9), b: zufallG(2, 9), c: zufallG(2, 9), n: zufallG(2, 5) }; } while ((w.a === w.b || w.b === w.c || w.a === w.c || w.n === w.a) && d++ < 30);
          var v = zufall([['a*x^2-b', '0'], ['a*x^2-b', '1'], ['a-b*x', '1'], ['a-b*x', '0'], ['a*(x+b)', '0'], ['a*(x+b)', '1'], ['(x+a)^n', '0'], ['(x+a)^n', '1'],
            ['(x+a)/(b*x)', '0'], ['(x+a)/(b*x)', '1'], ['a*x+b', '0'], ['a*x+b', '1'], ['a-b*(x+c)', '10'], ['a-b*(x+c)', '1'], ['a*(x+b)^2', '1'],
            ['a*(x+b)^2', '10'], ['a*x^n+b', '01'], ['(a*x-b)/c', '0']]);
          var term = fuell(v[0], w), k = lies(term), e = hol(k, v[1].slice(0, -1)), i = +v[1].slice(-1);
          return { term: term, p: v[1], k: k, e: e, name: ROLLE[e.t][i], text: 'Wie heisst der unterstrichene Baustein in \\(' + tex(k, null, false, '', v[1]) + '\\)?' }; },
        fehler: function(A){
          var r = ROLLE[A.e.t], partner = r[0] === A.name ? r[1] : r[0], f = [];
          if (partner !== A.name) f.push([{ name: partner }, 'falsche Seite']);
          f.push([{ name: A.e.t === '*' ? 'ein Summand' : 'ein Faktor' }, 'direkt über']);
          return f; },
        pruefen: function(A, e){
          if (e.name === A.name) return null;
          var r = ROLLE[A.e.t];
          if (r.indexOf(e.name) >= 0) return 'Richtige Operation, falsche Seite: Bei \\(' + tex(A.e) + '\\) steht ' + r[0] + ' ' + (A.e.t === '/' ? 'oben' : A.e.t === '^' ? 'unten' : 'links')
            + ', ' + r[1] + ' ' + (A.e.t === '/' ? 'unten' : A.e.t === '^' ? 'oben' : 'rechts') + '.';
          return 'Entscheidend ist die Operation direkt über dem Baustein: \\(' + tex(A.e) + '\\) ist ' + TERMNAME[A.e.t] + '. Wie heissen ihre Bausteine?'; },
        loesung: function(A){ return tex(A.e) + '\\ \\text{ ist ' + TERMNAME[A.e.t] + '; der Baustein ist ' + A.name + '}'; } },

      'ebenen': { felder: ['art', 'n'], muster: 'Der Term ist {art:eine Summe|ein Produkt} mit {n} Bausteinen',
        schl: function(A){ return 'eb|' + A.term; },
        eingabe: function(A){ return { art: A.art, n: String(A.n) }; },
        neu: function(){
          var w = { a: zufallG(2, 9), b: zufallG(2, 9), c: zufallG(2, 9), d: zufallG(1, 9) };
          var term = fuell(zufall(['a*x*(x+b)', 'a*(x+b)*(x+c)', '(x+a)*(x+b)', 'a*x+b*(x+c)', 'x^2+a*x+b', 'a*(x+b)+c*x+d', 'a*x*(x+b)+c',
            '(a*x+b)*c', 'a+b*x*(x+c)', 'a*x^2*(x+b)', '(x+a)^2+b*x+c', 'a*(x+b)^2']), w), k = lies(term);
          function zaehl(q){ return q.t === k.t ? zaehl(q.a) + zaehl(q.b) : 1; }
          return { term: term, k: k, art: k.t === '+' ? 'eine Summe' : 'ein Produkt', n: zaehl(k),
            text: 'Summe oder Produkt — und wie viele Summanden bzw. Faktoren auf der obersten Ebene? \\(' + tex(k) + '\\)' }; },
        fehler: function(A){ return [[{ art: A.art === 'eine Summe' ? 'ein Produkt' : 'eine Summe', n: String(A.n) }, 'zuletzt'], [{ art: A.art, n: String(A.n + 1) }, 'oberste Ebene']]; },
        pruefen: function(A, e){
          if (e.art === A.art && gl(e.n, A.n)) return null;
          if (e.art !== A.art) return 'Welche Operation wird <b>zuletzt</b> ausgeführt — ein Plus oder ein Mal? Sie entscheidet, ob der Term eine Summe oder ein Produkt ist.';
          if (+e.n < A.n) return (A.art === 'eine Summe' ? 'Plus und Plus stehen auf derselben Stufe: Jedes Glied zwischen den Pluszeichen ist ein eigener Summand.'
            : 'Mal und Mal stehen auf derselben Stufe: Jedes Glied zwischen den Malpunkten ist ein eigener Faktor.') + ' Im Baum hängen sie untereinander, gezählt werden sie zusammen.';
          return 'Zähl nur die oberste Ebene: Eine Klammer, eine Potenz oder ' + (A.art === 'eine Summe' ? 'ein Produkt' : 'eine Summe in einer Klammer') + ' zählt als <b>ein</b> Baustein.'; },
        loesung: function(A){
          var teile = []; (function sammle(q){ if (q.t === A.k.t){ sammle(q.a); sammle(q.b); } else teile.push(tex(q)); })(A.k);
          return '\\text{' + A.art + ' mit ' + A.n + ' ' + (A.k.t === '+' ? 'Summanden' : 'Faktoren') + ': }\\ ' + teile.join(';\\ \\ '); } },

      /* ── Kapitel 3 ─────────────────────────────────────────────── */
      'termwert': { felder: ['w'], muster: 'T = {w}',
        schl: function(A){ return 'tw|' + A.v + '|' + A.a + '|' + A.b + '|' + A.c + '|' + A.x; },
        neu: function(){
          var v = zufall(['V1', 'V2', 'V3', 'V4', 'V5']), a = 0, b = 0, c = 0, x, term, f;
          if (v === 'V1'){ a = zufallG(2, 4); b = zufall([-9, -7, -5, -3, 1, 2, 4, 6]); x = zufall([-4, -3, -2, 2, 3]);
            term = a + '*x^2' + (b < 0 ? '-' + (-b) : '+' + b); f = [[a * a * x * x + b, 'Potenz vor Punkt'], [x < 0 ? -a * x * x + b : NaN, 'in der Klammer']]; }
          else if (v === 'V2'){ a = zufallG(1, 12); x = zufall([-5, -4, -3, -2, 2, 3, 4, 5]); term = '-x^2+' + a; f = [[x * x + a, 'Potenz vor Vorzeichen']]; }
          else if (v === 'V3'){ a = zufallG(5, 20); b = zufallG(2, 4); c = zufallG(1, 5); x = zufall([-5, -4, -3, -2, -1, 1, 2, 3, 4]);
            term = a + '-' + b + '*(x+' + c + ')'; f = [[(a - b) * (x + c), 'Punkt vor Strich'], [a - b * x + c, 'Klammer zuerst']]; }
          else if (v === 'V4'){ a = zufallG(1, 4); b = zufallG(2, 5); x = zufall([-5, -4, -3, -2, 2, 3, 4]);
            term = '(x+' + a + ')^2-' + b + '*x'; f = [[x * x + a * a - b * x, 'Klammer zuerst'], [(x + a) * (x + a) - b * Math.abs(x), 'minus mal minus']]; }
          else { c = zufall([2, 3, 4, 5]); a = zufallG(2, 5); x = zufall([-4, -3, -2, 2, 3, 4]); var q = zufallG(-3, 6); b = c * q - a * x;
            if (b === 0 || Math.abs(b) > 30) return TYPEN.termwert.neu();
            term = '(' + a + '*x' + (b < 0 ? '-' + (-b) : '+' + b) + ')/' + c; f = [[a * x + b / c, 'Bruchstrich']]; }
          var k = lies(term);
          return { v: v, a: a, b: b, c: c, x: x, term: term, k: k, w: wert(k, { x: x }), kand: kandidaten(f, wert(k, { x: x })),
            text: 'Berechne den Wert von \\(T(x) = ' + tex(k) + '\\) für \\(x = ' + x + '\\).' }; },
        fehler: function(A){ return A.kand.map(function(e){ return [{ w: zT(e[0]) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.w, A.w)) return null;
          for (var i = 0; i < A.kand.length; i++) if (gl(e.w, A.kand[i][0])){
            var s = A.kand[i][1], xk = A.x < 0 ? '(' + A.x + ')' : A.x;
            if (s === 'Potenz vor Punkt') return 'Potenz vor Punkt: Zuerst \\(' + xk + '^2\\), erst dann mal \\(' + A.a + '\\).';
            if (s === 'in der Klammer') return 'Setz die negative Zahl in der Klammer ein: \\((' + A.x + ')^2 = ' + A.x * A.x + '\\), das Minus wird mitquadriert.';
            if (s === 'Potenz vor Vorzeichen') return 'Potenz vor Vorzeichen: \\(-x^2\\) heisst \\(-(x^2)\\). Zuerst \\(' + xk + '^2 = ' + A.x * A.x + '\\), dann das Minus davor.';
            if (s === 'Punkt vor Strich') return 'Punkt vor Strich: \\(' + A.b + ' \\cdot (\\ldots)\\) ist ein Produkt. Zuerst die Klammer, dann das Produkt, erst zuletzt die Subtraktion.';
            if (s === 'Klammer zuerst') return 'Klammer zuerst: Rechne \\(' + xk + ' + ' + (A.v === 'V3' ? A.c : A.a) + '\\) aus, bevor du weiterrechnest.';
            if (s === 'minus mal minus') return 'Vorzeichen: \\(-' + A.b + ' \\cdot ' + xk + '\\) — minus mal minus gibt plus.';
            return 'Der Bruchstrich klammert den Zähler: Zuerst den ganzen Zähler ausrechnen, dann durch \\(' + A.c + '\\) teilen.';
          }
          return 'Setz \\(x = ' + A.x + '\\) ein (negative Zahlen in Klammern) und rechne Stufe um Stufe.'; },
        loesung: function(A){ return kette(setzeEin(A.k, { x: A.x }), function(q){ return tex(q); }).join(' = '); } },

      'minus-potenz': { felder: ['p', 'q'], muster: 'ohne Klammer: {p}; mit Klammer: {q}',
        schl: function(A){ return 'mp|' + A.a + '|' + A.n; },
        neu: function(){
          var v = zufall([[2, 2], [2, 4], [3, 3], [3, 4], [4, 3], [5, 3], [6, 2], [7, 2], [8, 2], [9, 2], [2, 5], [10, 2], [10, 3], [6, 3], [11, 2], [12, 2], [20, 2], [5, 4], [2, 6], [4, 4]]), a = v[0], n = v[1], h = Math.pow(a, n);
          return { a: a, n: n, h: h, p: -h, q: n % 2 ? -h : h, text: 'Berechne beide Terme: \\(-' + a + '^{' + n + '}\\) und \\((-' + a + ')^{' + n + '}\\).' }; },
        fehler: function(A){ return [[{ p: String(A.h), q: String(A.q) }, 'Potenz vor Vorzeichen'], [{ p: String(A.p), q: String(-A.q) }, A.n % 2 ? 'ungerade' : 'minus mal minus']]; },
        pruefen: function(A, e){
          var r = [];
          if (gl(e.p, A.p) && gl(e.q, A.q)) return null;
          if (!gl(e.p, A.p)) r.push(gl(e.p, A.h) ? 'Ohne Klammer gilt Potenz vor Vorzeichen: \\(-' + A.a + '^{' + A.n + '} = -(' + A.a + '^{' + A.n + '})\\), das Minus gehört nicht zur Basis.'
            : 'Ohne Klammer: zuerst \\(' + A.a + '^{' + A.n + '}\\) ausrechnen, dann das Minus davor.');
          if (!gl(e.q, A.q)) r.push(!gl(e.q, -A.q) ? 'Mit Klammer ist \\(-' + A.a + '\\) die Basis: ' + A.n + '-mal mit sich selbst multiplizieren.'
            : A.n % 2 ? 'Mit Klammer: Eine ungerade Anzahl Minuszeichen gibt wieder minus.' : 'Mit Klammer ist \\(-' + A.a + '\\) die Basis, und minus mal minus gibt plus.');
          return r.join(' '); },
        loesung: function(A){ return '-' + A.a + '^{' + A.n + '} = -(' + A.a + '^{' + A.n + '}) = ' + A.p + ';\\quad (-' + A.a + ')^{' + A.n + '} = ' + A.q; } },

      /* ── Kapitel 4 ─────────────────────────────────────────────── */
      'gesetz': { felder: ['g'], muster: '{g:Kommutativgesetz|Assoziativgesetz|Distributivgesetz|keines, die Umformung ist falsch}',
        schl: function(A){ return 'gs|' + A.formel.replace(/\\cdot/g, '*').replace(/ /g, ''); },
        eingabe: function(A){ return { g: A.g }; },
        neu: function(){
          var a = zufallG(2, 9), b, v;
          do { b = zufallG(2, 9); } while (b === a);
          v = zufall([
            ['Kommutativgesetz', a + ' + x = x + ' + a], ['Kommutativgesetz', 'x \\cdot ' + a + ' = ' + a + ' \\cdot x'],
            ['Assoziativgesetz', '(x + ' + a + ') + ' + b + ' = x + (' + a + ' + ' + b + ')'], ['Assoziativgesetz', a + ' \\cdot (' + b + ' \\cdot x) = (' + a + ' \\cdot ' + b + ') \\cdot x'],
            ['Distributivgesetz', a + ' \\cdot (x + ' + b + ') = ' + a + ' \\cdot x + ' + a + ' \\cdot ' + b], ['Distributivgesetz', a + ' \\cdot x + ' + b + ' \\cdot x = (' + a + ' + ' + b + ') \\cdot x'],
            ['keines', 'x - ' + a + ' = ' + a + ' - x', 'K'], ['keines', '(x - ' + a + ') - ' + b + ' = x - (' + a + ' - ' + b + ')', 'A'],
            ['keines', a + ' \\cdot (' + b + ' \\cdot x) = ' + a + ' \\cdot ' + b + ' \\cdot ' + a + ' \\cdot x', 'D'], ['keines', a + ' : x = x : ' + a, 'K']]);
          return { a: a, b: b, g: v[0] === 'keines' ? 'keines, die Umformung ist falsch' : v[0], falle: v[2], formel: v[1],
            text: 'Welches Gesetz erlaubt die Umformung \\(' + v[1] + '\\) — oder ist sie falsch?' }; },
        fehler: function(A){
          var alle = ['Kommutativgesetz', 'Assoziativgesetz', 'Distributivgesetz', 'keines, die Umformung ist falsch'];
          return alle.filter(function(g){ return g !== A.g; }).map(function(g){ return [{ g: g }, A.falle ? 'nur' : (g.charAt(0) === 'k' ? 'stimmt' : 'Was passiert')]; }); },
        pruefen: function(A, e){
          if (e.g === A.g) return null;
          if (A.falle === 'K') return 'Das Kommutativgesetz gilt nur für Addition und Multiplikation. Setz \\(x = 1\\) ein: Stehen links und rechts dieselben Werte?';
          if (A.falle === 'A') return 'Das Assoziativgesetz gilt nur für Addition und Multiplikation. Setz \\(x = 10\\) ein und vergleiche beide Seiten.';
          if (A.falle === 'D') return 'Das Distributivgesetz gilt nur für eine Summe oder Differenz in der Klammer. Hier steht in der Klammer ein Produkt.';
          if (e.g.charAt(0) === 'k') return 'Doch, die Umformung stimmt für jedes \\(x\\). Welches Gesetz steckt dahinter?';
          return 'Was passiert hier? Kommutativ: Reihenfolge vertauscht. Assoziativ: Klammern versetzt. Distributiv: Klammer mit einer Summe aufgelöst oder ein Faktor ausgeklammert.'; },
        loesung: function(A){ return A.falle ? '\\text{falsch — das ' + (A.falle === 'K' ? 'Kommutativ' : A.falle === 'A' ? 'Assoziativ' : 'Distributiv') + 'gesetz gilt hier nicht}' : '\\text{' + A.g + '}'; } },

      'ausmultiplizieren': { felder: ['p', 'q'], muster: '= {p} · x + {q}',
        schl: function(A){ return 'am|' + A.form + '|' + A.a + '|' + A.b + '|' + A.c + '|' + A.d; },
        neu: function(){
          var form = zufall(['A', 'A', 'B']), a, b = 1, c, d = 0, A;
          do { c = zufallG(-6, 6); } while (c === 0 || c === 1);
          if (form === 'A'){ a = zufall([2, 3, 4, 5, 6, -2, -3]); b = zufallG(1, 4);
            A = { p: a * b, q: a * c, links: tz(a) + ' \\cdot (' + (b === 1 ? '' : b) + 'x ' + pm(c) + ')',
              kand: [[{ p: a * b, q: c }, 'jedes Glied'], [{ p: a * b, q: -a * c }, 'Vorzeichen']] }; }
          else { a = zufallG(1, 5); do { d = zufallG(1, 12); } while (d === a * c);
            A = { p: -a, q: d - a * c, links: d + ' - ' + (a === 1 ? '' : a + ' \\cdot ') + '(x ' + pm(c) + ')',
              kand: [[{ p: -a, q: d + a * c }, 'jedes Vorzeichen'], [{ p: -a, q: d - c }, 'jedes Glied'], [{ p: a, q: d - a * c }, 'Minus vor']] }; }
          A.form = form; A.a = a; A.b = b; A.c = c; A.d = d;
          A.kand = A.kand.filter(function(e, i){ return !(e[0].p === A.p && e[0].q === A.q) && !A.kand.slice(0, i).some(function(f){ return f[0].p === e[0].p && f[0].q === e[0].q; }); });
          A.text = 'Löse die Klammer auf und fasse zusammen: \\(' + A.links + '\\). Negative Zahlen mit Minus eingeben' + (A.p === -1 ? '; steht vor \\(x\\) nur ein Minus, trägst du \\(-1\\) ein.' : '.');
          return A; },
        fehler: function(A){ return A.kand.map(function(e){ return [{ p: String(e[0].p), q: String(e[0].q) }, e[1]]; }); },
        pruefen: function(A, e){
          if (gl(e.p, A.p) && gl(e.q, A.q)) return null;
          for (var i = 0; i < A.kand.length; i++) if (gl(e.p, A.kand[i][0].p) && gl(e.q, A.kand[i][0].q)){
            var s = A.kand[i][1], fk = A.form === 'A' ? A.a : -A.a, ck = A.c < 0 ? '(' + A.c + ')' : A.c;
            if (s === 'jedes Glied') return 'Der Faktor vor der Klammer gilt für jedes Glied in der Klammer: \\(' + tz(fk) + ' \\cdot ' + ck + ' = ' + tz(fk * A.c) + '\\).';
            if (s === 'Vorzeichen') return 'Vorzeichen: \\(' + tz(fk) + ' \\cdot ' + ck + ' = ' + tz(fk * A.c) + '\\).';
            if (s === 'jedes Vorzeichen') return 'Das Minus vor der Klammer dreht jedes Vorzeichen in der Klammer: \\(' + tz(fk) + ' \\cdot ' + ck + ' = ' + tz(fk * A.c) + '\\).';
            return 'Das Minus vor der Klammer gilt auch für \\(x\\): Vor \\(x\\) steht \\(' + tz(-A.a) + '\\).';
          }
          return 'Distributivgesetz: Der Faktor vor der Klammer multipliziert jedes Glied. Mach die Probe mit \\(x = 1\\).'; },
        loesung: function(A){ var kx = A.p === -1 ? '-x ' : tz(A.p) + 'x ';
          return A.links + ' = ' + (A.form === 'B' ? A.d + ' - ' + (A.a === 1 ? '' : A.a) + 'x ' + pm(-A.a * A.c) + ' = ' : '') + kx + pm(A.q); } },

      'ausklammern': { felder: ['g', 'p', 'q'], muster: '= {g} · ({p} · x + {q})',
        schl: function(A){ return 'ak|' + A.g + '|' + A.p + '|' + A.q; },
        neu: function(){
          var g = zufall([2, 3, 4, 5, 6, 7, 8]), p, q;
          do { p = zufallG(1, 5); q = zufall([-7, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 7]); } while (ggT(p, q) !== 1);
          return { g: g, p: p, q: q, text: 'Klammere den grössten gemeinsamen Faktor aus: \\(' + g * p + 'x ' + pm(g * q) + '\\). Negative Zahlen mit Minus eingeben.' }; },
        fehler: function(A){
          var f = [[{ g: String(A.g), p: String(A.p), q: String(A.q + 1) }, 'Probe']];
          [2, 3].forEach(function(t){ if (A.g % t === 0 && A.g > t && f.length < 2) f.push([{ g: String(t), p: String(A.g / t * A.p), q: String(A.g / t * A.q) }, 'noch mehr']); });
          return f; },
        pruefen: function(A, e){
          if (gl(e.g, A.g) && gl(e.p, A.p) && gl(e.q, A.q)) return null;
          if (gl(e.g * e.p, A.g * A.p) && gl(e.g * e.q, A.g * A.q)){
            if (e.g < 0) return 'Als Umformung stimmt das. Gefragt ist der grösste gemeinsame Faktor, eine positive Zahl.';
            return 'Die Umformung stimmt, aber es geht noch mehr: In deiner Klammer haben \\(' + tz(e.p) + '\\) und \\(' + tz(e.q) + '\\) noch einen gemeinsamen Teiler.';
          }
          if (gl(e.g, A.g)) return 'Der Faktor stimmt. Mach die Probe durch Ausmultiplizieren: \\(' + A.g + ' \\cdot ' + tz(e.p) + '\\) und \\(' + A.g + ' \\cdot ' + (e.q < 0 ? '(' + tz(e.q) + ')' : tz(e.q)) + '\\) müssen \\(' + A.g * A.p + '\\) und \\(' + tz(A.g * A.q) + '\\) geben.';
          return 'Such den grössten gemeinsamen Teiler von \\(' + A.g * A.p + '\\) und \\(' + Math.abs(A.g * A.q) + '\\) und mach die Probe durch Ausmultiplizieren.'; },
        loesung: function(A){ return A.g * A.p + 'x ' + pm(A.g * A.q) + ' = ' + A.g + ' \\cdot (' + (A.p === 1 ? '' : A.p) + 'x ' + pm(A.q) + ')'; } }
    };

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false;
      var auf = box.querySelector('.ue-aufgabe'), ein = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      function neu(){
        A = T.neu();
        for (var v = 0; v < 40 && gesperrt(T, A); v++) A = T.neu();
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T; box.__gesperrt = function(B){ return gesperrt(T, B); };   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        auf.innerHTML = A.text;
        var html = T.muster;
        T.felder.forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '(?::([^}]*))?\\}'), function(m, wahl){
            if (!wahl) return '<input type="text" inputmode="text" autocomplete="off" aria-label="' + f + '" data-f="' + f + '">';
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
