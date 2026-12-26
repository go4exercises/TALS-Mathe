
  /* ---------- Übungen mit Rückmeldung ---------- */
  (function(){
    var ALLE = document.querySelectorAll('.uebung'); if (!ALLE.length) return;
    function zufall(l){ return l[Math.floor(Math.random() * l.length)]; }
    function zufallG(a, b){ return a + Math.floor(Math.random() * (b - a + 1)); }
    function auf(x){ return x.slice().sort(function(p, q){ return p - q; }); }
    var PI = Math.PI;
    function cm(x){ return '\\(' + fzT(x, 4) + '\\ \\text{cm}\\)'; }
    function ein(x, e){ return '\\(' + fzT(x, 6) + '\\ ' + e + '\\)'; }

    /* Feste Aufgaben, die eine Zufallsübung nicht stellen darf (HOWTO §15): was in Clips, Simulationen, Festhalten,
       Kapitelaufgaben, Vortest und Gesamttest als Aufgabe oder Beispiel gestellt ist, dazu die Beispiele und Aufgaben
       der Themenseite und die Quader des Leitprogramms Raumgeometrie. Jeder Körper hat einen Schlüssel aus Bauart
       und Massen (in cm, Kanten aufsteigend): «quader:2,3,4», «dreieck:3,4,4» (Katheten, Höhe), «zyl:3,8» (Radius,
       Höhe), «ekf:n5» … Die Liste steht in scripts/lp/prismen-zylinder/fest.json (seite.py setzt sie hier ein);
       pruefe_sperre.mjs würfelt je Typ 20 000 Aufgaben dagegen. */
    var SPERRE = /*@SPERRE@*/[];
    var GESPERRT = {}; SPERRE.forEach(function(k){ GESPERRT[k] = 1; });
    function gesperrt(A){ return (A.sperr || [A.schl]).some(function(k){ return GESPERRT[k] === 1; }); }
    var SAUBER = true;   // pruefe_sperre.mjs stellt es für die Gegenprobe ab
    window.__lpPZ = { sperre: SPERRE };   // Testhaken (pruefe_sperre.mjs)

    /* Typ mit Zahlenfeldern. neu() liefert { schl, sperr, text, muster, felder, soll: {Feld: Zahl}, dez: {Feld: Stellen},
       falsch: {Feld: [[Zahl, Meldung, Stichwort]]}, pi: {Feld: Wert mit 3.14}, tipp: {Feld: Text}, weg }.
       Richtig ist, was auf dez Stellen gerundet stimmt (mehr Stellen sind erlaubt); ganze Zahlen (dez 0) müssen genau
       stimmen. Geprüft wird Feld um Feld; die erste falsche Zahl bekommt ihre Meldung, in dieser Reihenfolge:
       negatives Vorzeichen · benannter Denkfehler (falsch) · richtig, aber zu grob gerundet · mit 3.14 gerechnet ·
       abgeschnitten · knapp daneben · Tipp.
       Eine Rundungsregel für das ganze Leitprogramm: Was nicht aufgeht, wird auf zwei Dezimalen gerundet; was
       aufgeht, wird genau angegeben.
       unsauber(A): Ein Wurf, bei dem ein benannter Denkfehler die richtige Zahl liefert (Zylinder mit r = 2:
       2πrh = πr²h; Dreieck 6-8-10: U = G), bei dem er das zu grob gerundete Ergebnis liefert oder bei dem zwei
       verschiedene Denkfehler dieselbe Zahl geben, wird nicht gestellt — sonst gälte ein Fehler als richtig oder
       bekäme die falsche Diagnose. pruefe_sperre.mjs zählt solche Würfe (muss 0 bleiben). */
    function numTyp(felder, namen, neu){
      function lies(x){ return typeof x === 'number' ? x : zahl(x).wert; }
      function fl(A){ return A.felder || felder; }
      function tol(A, f){ var d = A.dez[f] || 0; return (d ? 0.5 * Math.pow(10, -d) : 1e-6) + 1e-9 * Math.max(1, Math.abs(A.soll[f])); }
      var STELLEN = { 1: 'ist eine Dezimale', 2: 'sind zwei Dezimalen', 3: 'sind drei Dezimalen' };
      var PIM = 'Du hast mit \\(3.14\\) gerechnet. Nimm die π-Taste des Rechners und runde erst das Ergebnis.';
      /* das richtige Ergebnis, aber auf weniger Stellen gerundet als verlangt (höchstens 5 % daneben, nie 0) */
      function grob(A, f, v){
        var d = A.dez[f] || 0, s = A.soll[f], j, c;
        for (j = d - 1; j >= 0; j--){ c = rund(s, j); if (c !== 0 && Math.abs(c - s) <= 0.05 * Math.abs(s) && Math.abs(c - s) > tol(A, f) && Math.abs(v - c) < 1e-9) return true; }
        return false;
      }
      function unsauber(A){
        return fl(A).some(function(f){
          var K = (A.falsch || {})[f] || [], t = 2.2 * tol(A, f), d = A.dez[f] || 0, s = A.soll[f], i, j, m;
          for (i = 0; i < K.length; i++){
            if (Math.abs(K[i][0] - s) <= t) return true;
            for (j = 0; j < d; j++) if (Math.abs(K[i][0] - rund(s, j)) <= t) return true;
            for (m = 0; m < i; m++) if (K[m][1] !== K[i][1] && Math.abs(K[i][0] - K[m][0]) <= t) return true;
          }
          return false;
        });
      }
      function kand(A, f){
        var aus = [], roh = ((A.falsch || {})[f] || []).slice();
        if (A.pi && A.pi[f] != null) roh.push([A.pi[f], PIM, 'π-Taste']);
        roh.forEach(function(k){
          if (Math.abs(k[0] - A.soll[f]) <= 2.2 * tol(A, f)) return;
          if (aus.some(function(q){ return Math.abs(q[0] - k[0]) <= 2.2 * tol(A, f); })) return;
          aus.push(k);
        });
        return aus;
      }
      function txt(A, f, v){ return String(rund(v, Math.max(A.dez[f] || 0, 0) + (A.genau ? 6 : 0))); }
      return { felder: felder, namen: namen, neu: neu, schmal: true, unsauber: unsauber,
        eingabe: function(A){ var o = {}; fl(A).forEach(function(f){ o[f] = txt(A, f, A.soll[f]); }); return o; },
        fehler: function(A){
          var aus = [];
          fl(A).forEach(function(f){
            kand(A, f).forEach(function(k){ var o = {}; fl(A).forEach(function(g){ o[g] = txt(A, g, A.soll[g]); }); o[f] = String(rund(k[0], (A.dez[f] || 0) + 3)); aus.push([o, k[2]]); });
            var o2 = {}; fl(A).forEach(function(g){ o2[g] = txt(A, g, A.soll[g]); }); o2[f] = String(rund(A.soll[f] + 1000, 3)); aus.push([o2, null]);
          });
          return aus;
        },
        pruefen: function(A, e){
          var F = fl(A), i, f, v, mehr = F.length > 1;
          for (i = 0; i < F.length; i++){
            v = typeof e[F[i]] === 'number' ? { wert: e[F[i]] } : zahl(e[F[i]]);
            if (v.komma) return '~Schreib Dezimalzahlen mit Punkt, nicht mit Komma: <code>12.5</code>.';
            if (isNaN(v.wert)) return '~Gib in jedes Feld nur eine Zahl ein, ohne Einheit und ohne Rechnung, zum Beispiel <code>48</code> oder <code>12.5</code>.';
          }
          for (i = 0; i < F.length; i++){
            f = F[i]; v = lies(e[f]);
            if (Math.abs(v - A.soll[f]) <= tol(A, f)) continue;
            var vor = mehr ? '<b>' + (A.namen || namen)[f] + ':</b> ' : '', d = A.dez[f] || 0, p = Math.pow(10, d), k = kand(A, f), j;
            var genau = Math.abs(A.soll[f] - rund(A.soll[f], d)) < 1e-9, mitPi = A.pi && A.pi[f] != null && Math.abs(v - A.pi[f]) <= tol(A, f);
            if (A.soll[f] > 0 && Math.abs(v + A.soll[f]) <= tol(A, f)) return vor + 'Der Betrag stimmt. Aber eine Länge, eine Fläche oder ein Volumen ist nie negativ: Hier zählt nur die positive Lösung.';
            for (j = 0; j < k.length; j++) if (k[j][2] !== 'π-Taste' && Math.abs(v - k[j][0]) <= tol(A, f) + 0.6 / Math.pow(10, d + 3)) return vor + k[j][1];
            if (grob(A, f, v)) return vor + (genau ? 'Richtig gerechnet, aber gerundet: Dieses Ergebnis geht auf. Gib es genau an.'
              : mitPi ? 'Zu grob gerundet oder mit \\(3.14\\) gerechnet: Nimm die π-Taste und gib zwei Dezimalen an.'
              : 'Richtig gerechnet, aber zu grob gerundet: Gefragt ' + (STELLEN[d] || 'sind mehr Dezimalen') + '.');
            if (mitPi) return vor + PIM;
            for (j = 0; j < k.length; j++) if (Math.abs(v - k[j][0]) <= tol(A, f) + 0.6 / Math.pow(10, d + 3)) return vor + k[j][1];
            if (d && Math.abs(v - Math.floor(A.soll[f] * p + 1e-9) / p) < 1e-9) return vor + 'Abgeschnitten statt gerundet: Die nächste Dezimale entscheidet, ob aufgerundet wird.';
            if (d && Math.abs(v - A.soll[f]) <= 0.004 * Math.max(1, Math.abs(A.soll[f]))) return vor + 'Knapp daneben. Rechne mit der π-Taste und mit ungerundeten Zwischenwerten; gerundet wird erst am Schluss.';
            return vor + ((A.tipp || {})[f] || 'Noch nicht richtig.');
          }
          return null;
        },
        loesung: function(A){ return A.weg; } };
    }
    /* ohne 6-8-10 und 5-12-13: Dort ist der Umfang in Zahlen gleich der Fläche (24 und 24, 30 und 30), Mantel und
       G · h wären dieselbe Zahl. */
    var TRIPEL = [[3, 4, 5], [8, 15, 17], [9, 12, 15], [7, 24, 25], [12, 16, 20], [10, 24, 26], [20, 21, 29], [15, 20, 25]];
    var VIELECK = { 3: 'Dreieck', 4: 'Viereck', 5: 'Fünfeck', 6: 'Sechseck', 7: 'Siebeneck', 8: 'Achteck', 9: 'Neuneck', 10: 'Zehneck', 11: 'Elfeck', 12: 'Zwölfeck' };

    var TYPEN = {
      /* Kapitel 1 */
      'ekf': numTyp(['n', 'e', 'k', 'f'], { n: 'Ecken der Grundfläche', e: 'Ecken', k: 'Kanten', f: 'Flächen' }, function(){
        var art = zufall(['n', 'n', 'E', 'K', 'F']), n = art === 'n' ? zufallG(3, 12) : zufallG(3, 20);
        var A = { schl: 'ekf:' + art + n, soll: { n: n, e: 2 * n, k: 3 * n, f: n + 2 }, dez: {},
          falsch: { e: [[n, 'Das sind nur die Ecken der Grundfläche. Die Deckfläche hat gleich viele.', 'Deckfläche']],
                    k: [[2 * n, 'Es fehlen die Seitenkanten: Von jeder Ecke der Grundfläche führt eine nach oben.', 'Seitenkanten']],
                    f: [[n, 'Das sind die Seitenflächen. Dazu kommen Grundfläche und Deckfläche.', 'Grundfläche'], [n + 1, 'Grundfläche und Deckfläche: Das sind zwei Flächen.', 'zwei']],
                    n: [[2 * n, 'Das sind die Ecken des ganzen Prismas. Die Grundfläche hat halb so viele.', 'halb'], [3 * n, 'Das sind die Kanten des Prismas. Die Grundfläche hat einen Drittel davon als Seiten.', 'Drittel']] },
          tipp: { n: 'Ein Prisma über einem \\(n\\)-Eck hat \\(2n\\) Ecken, \\(3n\\) Kanten und \\(n + 2\\) Flächen.', e: 'Zähl die Ecken unten und oben.', k: 'Zähl die Kanten unten, oben und dazwischen.', f: 'Zähl die Seitenflächen, dann Grundfläche und Deckfläche.' },
          weg: 'n = ' + n + ':\\quad 2n = ' + 2 * n + ' \\text{ Ecken},\\quad 3n = ' + 3 * n + ' \\text{ Kanten},\\quad n + 2 = ' + (n + 2) + ' \\text{ Flächen}' };
        if (art === 'n'){ A.felder = ['e', 'k', 'f'];
          A.text = 'Die Grundfläche eines Prismas ist ein ' + VIELECK[n] + '. Wie viele Ecken, Kanten und Flächen hat das Prisma?';
          A.muster = 'Ecken {e} &nbsp; Kanten {k} &nbsp; Flächen {f}'; }
        else if (art === 'E'){ A.felder = ['n', 'k', 'f'];
          A.text = 'Ein Prisma hat \\(' + 2 * n + '\\) Ecken. Wie viele Ecken hat seine Grundfläche, und wie viele Kanten und Flächen hat das Prisma?';
          A.muster = 'Ecken der Grundfläche {n} &nbsp; Kanten {k} &nbsp; Flächen {f}'; }
        else if (art === 'K'){ A.felder = ['n', 'e', 'f'];
          A.text = 'Ein Prisma hat \\(' + 3 * n + '\\) Kanten. Wie viele Ecken hat seine Grundfläche, und wie viele Ecken und Flächen hat das Prisma?';
          A.muster = 'Ecken der Grundfläche {n} &nbsp; Ecken {e} &nbsp; Flächen {f}'; }
        else { A.felder = ['n', 'e', 'k'];
          A.text = 'Ein Prisma hat \\(' + (n + 2) + '\\) Flächen. Wie viele Ecken hat seine Grundfläche, und wie viele Ecken und Kanten hat das Prisma?';
          A.muster = 'Ecken der Grundfläche {n} &nbsp; Ecken {e} &nbsp; Kanten {k}'; }
        return A;
      }),
      'mantel-ober': numTyp(['M', 'O'], { M: 'Mantel', O: 'Oberfläche' }, function(){
        var a, b, c, h, M, O;
        if (Math.random() < 0.5){
          var t = zufall(TRIPEL); a = t[0]; b = t[1]; c = t[2]; h = zufallG(3, 20); M = (a + b + c) * h; O = a * b + M;
          return { schl: 'dreieck:' + a + ',' + b + ',' + h,
            text: 'Ein gerades Prisma hat als Grundfläche ein rechtwinkliges Dreieck mit den Katheten ' + cm(a) + ' und ' + cm(b) + ' und der Hypotenuse ' + cm(c) + '. Das Prisma ist ' + cm(h) + ' hoch. Berechne Mantel und Oberfläche.',
            muster: '\\(M =\\) {M} \\(\\text{cm}^2\\) &nbsp; \\(O =\\) {O} \\(\\text{cm}^2\\)', soll: { M: M, O: O }, dez: {},
            falsch: { M: [[(a + b) * h, 'Der Umfang des Dreiecks hat drei Seiten: Die Hypotenuse gehört dazu.', 'Hypotenuse'], [a * b / 2 * h, 'Das ist \\(G \\cdot h\\), das Volumen. Der Mantel ist \\(U \\cdot h\\).', 'Volumen']],
                      O: [[M + a * b / 2, 'Grundfläche und Deckfläche: Das Dreieck zählt zweimal.', 'zweimal'], [M, 'Das ist erst der Mantel. Es fehlen Grundfläche und Deckfläche.', 'Mantel'], [M + 2 * a * b, 'Die Fläche des rechtwinkligen Dreiecks ist \\(\\tfrac{1}{2} \\cdot ' + a + ' \\cdot ' + b + '\\).', 'Dreiecks']] },
            tipp: { M: 'Mantel gleich Umfang der Grundfläche mal Höhe.', O: '\\(O = 2 \\cdot G + M\\).' },
            weg: 'M = (' + a + ' + ' + b + ' + ' + c + ') \\cdot ' + h + ' = ' + M + ',\\quad G = \\tfrac{1}{2} \\cdot ' + a + ' \\cdot ' + b + ' = ' + a * b / 2 + ',\\quad O = 2 \\cdot ' + a * b / 2 + ' + ' + M + ' = ' + O };
        }
        do { a = zufallG(3, 14); b = zufallG(2, 12); c = zufallG(2, 16); } while (a <= b || (a === c && b === c));
        M = 2 * (a + b) * c; O = 2 * a * b + M;
        return { schl: 'quader:' + auf([a, b, c]).join(','),
          text: 'Ein Quader hat die Grundfläche ' + cm(a) + ' \\(\\times\\) ' + cm(b) + ' und die Höhe ' + cm(c) + '. Berechne Mantel und Oberfläche.',
          muster: '\\(M =\\) {M} \\(\\text{cm}^2\\) &nbsp; \\(O =\\) {O} \\(\\text{cm}^2\\)', soll: { M: M, O: O }, dez: {},
          falsch: { M: [[(a + b) * c, 'Der Umfang des Rechtecks ist \\(2 \\cdot (' + a + ' + ' + b + ')\\): Es hat vier Seiten.', 'vier'], [a * b * c, 'Das ist \\(G \\cdot h\\), das Volumen. Der Mantel ist \\(U \\cdot h\\).', 'Volumen']],
                    O: [[M + a * b, 'Grundfläche und Deckfläche: Das Rechteck zählt zweimal.', 'zweimal'], [M, 'Das ist erst der Mantel. Es fehlen Grundfläche und Deckfläche.', 'Mantel']] },
          tipp: { M: 'Mantel gleich Umfang der Grundfläche mal Höhe.', O: '\\(O = 2 \\cdot G + M\\).' },
          weg: 'M = 2 \\cdot (' + a + ' + ' + b + ') \\cdot ' + c + ' = ' + M + ',\\quad O = 2 \\cdot ' + a + ' \\cdot ' + b + ' + ' + M + ' = ' + O };
      }),
      'offen': numTyp(['A'], { A: 'Fläche' }, function(){
        var a, b, c, art = zufall(['Schachtel', 'Becken']);
        do { a = 5 * zufallG(2, 10); b = zufallG(4, 30); c = zufallG(3, 20); } while (a <= b || b === c);
        var boden = a * b, M = 2 * (a + b) * c, e = art === 'Becken' ? 'dm' : 'cm';
        return { schl: 'quader:' + auf([a, b, c]).join(','),
          text: (art === 'Schachtel' ? 'Eine oben offene Schachtel ist ' + ein(a, '\\text{cm}') + ' lang, ' + ein(b, '\\text{cm}') + ' breit und ' + ein(c, '\\text{cm}') + ' hoch. Wie viel Karton braucht sie (ohne Klebelaschen)?'
                                     : 'Ein quaderförmiges Becken ist innen ' + ein(a, '\\text{dm}') + ' lang, ' + ein(b, '\\text{dm}') + ' breit und ' + ein(c, '\\text{dm}') + ' tief. Boden und Wände werden gefliest. Wie gross ist die geflieste Fläche?'),
          muster: '{A} \\(\\text{' + e + '}^2\\)', soll: { A: boden + M }, dez: {},
          falsch: { A: [[2 * boden + M, 'Oben ist ' + (art === 'Schachtel' ? 'die Schachtel' : 'das Becken') + ' offen: Das Rechteck zählt nur einmal.', 'offen'], [M, 'Der Boden fehlt.', 'Boden'], [a * b * c, 'Das ist das Volumen. Gefragt ist eine Fläche.', 'Volumen'], [boden + (a + b) * c, 'Es sind vier Wände: Der Umfang ist \\(2 \\cdot (' + a + ' + ' + b + ')\\).', 'vier']] },
          tipp: { A: 'Ein Rechteck als Boden und der Mantel: \\(G + M\\).' },
          weg: 'G + M = ' + a + ' \\cdot ' + b + ' + 2 \\cdot (' + a + ' + ' + b + ') \\cdot ' + c + ' = ' + boden + ' + ' + M + ' = ' + (boden + M) };
      }),
      /* Kapitel 2 */
      'vol-prisma': numTyp(['V'], { V: 'Volumen' }, function(){
        var art = zufall(['dreieck', 'dreieck', 'trapez', 'dach', 'allg']), a, b, c, m, h, G;
        if (art === 'dreieck'){ do { a = zufallG(3, 14); b = zufallG(2, 12); } while (a <= b); h = zufallG(3, 18); G = a * b / 2;
          return { schl: 'dreieck:' + b + ',' + a + ',' + h, text: 'Die Grundfläche eines Prismas ist ein rechtwinkliges Dreieck mit den Katheten ' + cm(a) + ' und ' + cm(b) + '. Das Prisma ist ' + cm(h) + ' hoch. Berechne das Volumen.',
            muster: '\\(V =\\) {V} \\(\\text{cm}^3\\)', soll: { V: G * h }, dez: { V: 2 },
            falsch: { V: [[a * b * h, 'Die Grundfläche ist ein Dreieck: Der Faktor \\(\\tfrac{1}{2}\\) fehlt.', 'Dreieck'], [G, 'Das ist erst die Grundfläche. Mal die Höhe gibt das Volumen.', 'Höhe']] },
            tipp: { V: '\\(V = G \\cdot h\\). Bestimme zuerst die Grundfläche.' },
            weg: 'G = \\tfrac{1}{2} \\cdot ' + a + ' \\cdot ' + b + ' = ' + fzT(G) + ',\\quad V = ' + fzT(G) + ' \\cdot ' + h + ' = ' + fzT(G * h) }; }
        if (art === 'trapez'){ a = zufallG(5, 14); c = zufallG(2, a - 1); m = zufallG(2, 9); h = zufallG(5, 25); G = (a + c) / 2 * m;
          return { schl: 'trapez:' + [a, c, m, h].join(','), text: 'Die Grundfläche eines Prismas ist ein Trapez: Die parallelen Seiten messen ' + cm(a) + ' und ' + cm(c) + ', ihr Abstand ist ' + cm(m) + '. Das Prisma ist ' + cm(h) + ' hoch. Berechne das Volumen.',
            muster: '\\(V =\\) {V} \\(\\text{cm}^3\\)', soll: { V: G * h }, dez: { V: 2 },
            falsch: { V: [[(a + c) * m * h, 'Trapez: Der Faktor \\(\\tfrac{1}{2}\\) fehlt (Mittel der parallelen Seiten).', 'Trapez'], [a * m * h, 'Im Trapez zählt das Mittel beider parallelen Seiten.', 'beider'], [G, 'Das ist erst die Grundfläche. Mal die Höhe gibt das Volumen.', 'Höhe']] },
            tipp: { V: 'Grundfläche des Trapezes: Mittel der parallelen Seiten mal ihr Abstand. Dann \\(V = G \\cdot h\\).' },
            weg: 'G = \\tfrac{' + a + ' + ' + c + '}{2} \\cdot ' + m + ' = ' + fzT(G) + ',\\quad V = ' + fzT(G) + ' \\cdot ' + h + ' = ' + fzT(G * h) }; }
        if (art === 'dach'){ a = zufallG(4, 12); b = zufallG(2, 10) / 2; h = zufallG(6, 24); G = a * b / 2;
          return { schl: 'dach:' + [a, b, h].join(','), text: 'Ein Dach hat die Form eines liegenden Prismas. Der Giebel ist ein Dreieck, ' + ein(a, '\\text{m}') + ' breit und ' + ein(b, '\\text{m}') + ' hoch. Das Dach ist ' + ein(h, '\\text{m}') + ' lang. Berechne das Volumen des Dachraums.',
            muster: '\\(V =\\) {V} \\(\\text{m}^3\\)', soll: { V: G * h }, dez: { V: 2 },
            falsch: { V: [[a * b * h, 'Der Giebel ist ein Dreieck: Der Faktor \\(\\tfrac{1}{2}\\) fehlt.', 'Dreieck'], [G, 'Das ist erst die Grundfläche, der Giebel. Mal die Länge des Dachs gibt das Volumen.', 'Länge']] },
            tipp: { V: 'Die Grundfläche ist der Giebel, die Höhe des Prismas ist die Länge des Dachs.' },
            weg: 'G = \\tfrac{1}{2} \\cdot ' + a + ' \\cdot ' + fzT(b) + ' = ' + fzT(G) + ',\\quad V = ' + fzT(G) + ' \\cdot ' + h + ' = ' + fzT(G * h) }; }
        G = zufallG(8, 95) + zufall([0, 0, 0.5]); h = zufallG(3, 30);
        return { schl: 'allg:' + G + ',' + h, text: 'Ein Prisma hat eine Grundfläche von \\(' + fzT(G) + '\\ \\text{cm}^2\\) und ist ' + cm(h) + ' hoch. Berechne das Volumen.',
          muster: '\\(V =\\) {V} \\(\\text{cm}^3\\)', soll: { V: G * h }, dez: { V: 2 },
          falsch: { V: [[G * h / 2, 'Beim Prisma gibt es keinen Faktor \\(\\tfrac{1}{2}\\): \\(V = G \\cdot h\\).', 'Faktor'], [G * h / 3, 'Beim Prisma gibt es keinen Faktor \\(\\tfrac{1}{3}\\): \\(V = G \\cdot h\\).', 'Faktor']] },
          tipp: { V: '\\(V = G \\cdot h\\), für jede Form der Grundfläche.' }, weg: 'V = ' + fzT(G) + ' \\cdot ' + h + ' = ' + fzT(G * h) };
      }),
      'einheiten': numTyp(['w'], { w: 'Ergebnis' }, function(){
        var P = [['\\text{cm}^3', '\\text{mm}^3', 1000], ['\\text{dm}^3', '\\text{cm}^3', 1000], ['\\text{m}^3', '\\text{dm}^3', 1000], ['\\text{m}^3', '\\text{L}', 1000], ['\\text{L}', '\\text{cm}^3', 1000],
                 ['\\text{cm}^3', '\\text{dm}^3', 0.001], ['\\text{dm}^3', '\\text{m}^3', 0.001], ['\\text{L}', '\\text{m}^3', 0.001], ['\\text{cm}^3', '\\text{L}', 0.001], ['\\text{mm}^3', '\\text{cm}^3', 0.001]];
        var p = zufall(P), w = rund(zufallG(1, 99) * Math.pow(10, p[2] > 1 ? zufall([-2, -1, 0]) : zufall([0, 1, 2])), 4), s = rund(w * p[2], 9);
        var gross = p[2] > 1;
        return { schl: 'einh:' + w + p[0] + p[1], text: 'Rechne um: \\(' + fzT(w, 6) + '\\ ' + p[0] + '\\) in \\(' + p[1] + '\\).', genau: true,
          muster: '\\(=\\) {w} \\(' + p[1] + '\\)', soll: { w: s }, dez: { w: 7 },
          falsch: { w: [[rund(gross ? w * 100 : w / 100, 9), 'Der Faktor \\(100\\) gilt für Flächen. Beim Volumen ist er \\(1000\\).', '1000'],
                        [rund(gross ? w * 10 : w / 10, 9), 'Der Faktor \\(10\\) gilt für Längen. Beim Volumen ist er \\(10^3 = 1000\\).', '1000'],
                        [rund(gross ? w / 1000 : w * 1000, 9), 'Die Richtung ist verkehrt: In der kleineren Einheit steht die grössere Zahl.', 'Richtung']] },
          tipp: { w: 'Von einer Volumeneinheit zur nächsten ist der Faktor \\(1000\\); \\(1\\ \\text{L} = 1\\ \\text{dm}^3\\).' },
          weg: fzT(w, 6) + '\\ ' + p[0] + ' = ' + fzT(w, 6) + (gross ? ' \\cdot 1000\\ ' : ' : 1000\\ ') + p[1] + ' = ' + fzT(s, 9) + '\\ ' + p[1] };
      }),
      'liter': numTyp(['V'], { V: 'Volumen in Litern' }, function(){
        var a, b, c, V;
        if (Math.random() < 0.6){
          do { a = 5 * zufallG(4, 24); b = 5 * zufallG(3, 12); c = 5 * zufallG(2, 10); } while (a <= b);
          V = a * b * c / 1000;
          return { schl: 'quader:' + auf([a, b, c]).join(','), text: 'Ein Aquarium ist ' + cm(a) + ' lang und ' + cm(b) + ' breit. Das Wasser steht ' + cm(c) + ' hoch. Wie viele Liter Wasser sind das?',
            muster: '{V} \\(\\text{L}\\)', soll: { V: V }, dez: { V: 3 }, genau: true,
            falsch: { V: [[a * b * c, 'Das sind Kubikzentimeter. \\(1\\ \\text{L} = 1\\ \\text{dm}^3 = 1000\\ \\text{cm}^3\\).', '1000'], [a * b * c / 100, 'Der Faktor ist \\(1000\\), nicht \\(100\\): \\(1\\ \\text{L} = 1000\\ \\text{cm}^3\\).', '1000'], [a * b * c / 10, 'Der Faktor ist \\(1000\\), nicht \\(10\\): \\(1\\ \\text{L} = 1000\\ \\text{cm}^3\\).', '1000']] },
            tipp: { V: 'Rechne das Volumen in \\(\\text{cm}^3\\) aus und teile durch \\(1000\\).' },
            weg: 'V = ' + a + ' \\cdot ' + b + ' \\cdot ' + c + '\\ \\text{cm}^3 = ' + fzT(a * b * c) + '\\ \\text{cm}^3 = ' + fzT(V, 3) + '\\ \\text{L}' };
        }
        do { a = zufall([0.4, 0.5, 0.6, 0.8, 1.2, 1.5, 2, 2.5]); b = zufall([0.4, 0.5, 0.6, 0.8, 1.2, 1.5]); c = zufall([0.3, 0.4, 0.5, 0.6, 0.8, 1.2]); } while (a <= b || b === c);
        V = rund(a * b * c * 1000, 6);
        return { schl: 'quader:' + auf([rund(a * 100, 6), rund(b * 100, 6), rund(c * 100, 6)]).join(','), text: 'Ein Wassertank ist innen ' + ein(a, '\\text{m}') + ' lang, ' + ein(b, '\\text{m}') + ' breit und ' + ein(c, '\\text{m}') + ' hoch. Wie viele Liter fasst er?',
          muster: '{V} \\(\\text{L}\\)', soll: { V: V }, dez: { V: 3 }, genau: true,
          falsch: { V: [[rund(a * b * c, 9), 'Das sind Kubikmeter. \\(1\\ \\text{m}^3 = 1000\\ \\text{L}\\).', '1000'], [rund(a * b * c * 100, 9), 'Der Faktor ist \\(1000\\), nicht \\(100\\): \\(1\\ \\text{m}^3 = 1000\\ \\text{L}\\).', '1000']] },
          tipp: { V: 'Rechne das Volumen in \\(\\text{m}^3\\) aus und multipliziere mit \\(1000\\).' },
          weg: 'V = ' + fzT(a) + ' \\cdot ' + fzT(b) + ' \\cdot ' + fzT(c) + '\\ \\text{m}^3 = ' + fzT(a * b * c, 6) + '\\ \\text{m}^3 = ' + fzT(V, 3) + '\\ \\text{L}' };
      }),
      /* Kapitel 3 */
      'zyl-vol': numTyp(['V'], { V: 'Volumen' }, function(){
        var mitD = Math.random() < 0.5, r = mitD ? zufallG(3, 24) / 2 : zufallG(2, 12), h = zufallG(2, 30), V = PI * r * r * h;
        return { schl: 'zyl:' + r + ',' + h,
          text: 'Ein Zylinder hat den ' + (mitD ? 'Durchmesser ' + cm(2 * r) : 'Radius ' + cm(r)) + ' und die Höhe ' + cm(h) + '. Berechne das Volumen. Runde auf zwei Dezimalen.',
          muster: '\\(V \\approx\\) {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: 3.14 * r * r * h },
          falsch: { V: [[4 * V, 'Gegeben ist der Durchmesser. In die Formel gehört der Radius, die Hälfte davon.', 'Radius'], [2 * PI * r * h, 'Das ist der Mantel \\(2\\pi r h\\). Das Volumen ist \\(\\pi r^2 h\\).', 'Mantel'], [PI * r * h, 'Der Radius steht im Quadrat: \\(\\pi r^2 h\\).', 'Quadrat'], [V / 4, 'Gegeben ist schon der Radius. Er wird nicht halbiert.', 'halbiert']].filter(function(q, i){ return mitD ? i !== 3 : i !== 0; }) },
          tipp: { V: '\\(V = \\pi r^2 \\cdot h\\).' },
          weg: (mitD ? 'r = ' + fzT(r) + ',\\quad ' : '') + 'V = \\pi \\cdot ' + fzT(r) + '^2 \\cdot ' + h + ' = ' + fzT(r * r * h, 4) + '\\pi \\approx ' + fx(V, 2) };
      }),
      'zyl-ober': numTyp(['M', 'O'], { M: 'Mantel', O: 'Fläche' }, function(){
        var offen = Math.random() < 0.5, mitD = Math.random() < 0.4, r = mitD ? zufallG(3, 24) / 2 : zufallG(2, 12), h = zufallG(3, 30);
        var G = PI * r * r, M = 2 * PI * r * h, O = (offen ? 1 : 2) * G + M, ding = zufall(offen ? ['Ein oben offener Becher', 'Ein Topf ohne Deckel', 'Eine oben offene Blechdose'] : ['Eine geschlossene Dose', 'Ein Zylinder', 'Eine Walze']);
        return { schl: 'zyl:' + r + ',' + h, namen: { M: 'Mantel', O: offen ? 'Aussenfläche' : 'Oberfläche' },
          text: ding + ' hat den ' + (mitD ? 'Durchmesser ' + cm(2 * r) : 'Radius ' + cm(r)) + ' und die Höhe ' + cm(h) + '. Berechne den Mantel und ' + (offen ? 'die ganze Aussenfläche (Boden und Mantel)' : 'die Oberfläche') + '. Runde je auf zwei Dezimalen.',
          muster: '\\(M \\approx\\) {M} \\(\\text{cm}^2\\) &nbsp; ' + (offen ? 'Aussenfläche' : '\\(O\\)') + ' \\(\\approx\\) {O} \\(\\text{cm}^2\\)', soll: { M: M, O: O }, dez: { M: 2, O: 2 },
          pi: { M: 2 * 3.14 * r * h, O: (offen ? 1 : 2) * 3.14 * r * r + 2 * 3.14 * r * h },
          falsch: { M: [[PI * r * h, 'Der Umfang ist \\(2\\pi r\\), nicht \\(\\pi r\\).', 'Umfang'], [G * h, 'Das ist das Volumen \\(\\pi r^2 h\\). Der Mantel ist \\(2\\pi r h\\).', 'Volumen']].concat(mitD ? [[2 * M, 'Gegeben ist der Durchmesser. In die Formel gehört der Radius, die Hälfte davon.', 'Radius']] : []),
                    O: offen ? [[2 * G + M, 'Oben ist das Gefäss offen: Der Kreis zählt nur einmal.', 'offen'], [M, 'Der Boden fehlt.', 'Boden']]
                             : [[G + M, 'Boden und Deckel: Der Kreis zählt zweimal.', 'zweimal'], [M, 'Das ist erst der Mantel. Es fehlen die zwei Kreise.', 'Kreise']] },
          tipp: { M: '\\(M = 2\\pi r \\cdot h\\).', O: offen ? 'Ein Kreis und der Mantel: \\(\\pi r^2 + 2\\pi r h\\).' : '\\(O = 2\\pi r^2 + 2\\pi r h\\).' },
          weg: (mitD ? 'r = ' + fzT(r) + ',\\quad ' : '') + 'M = 2\\pi \\cdot ' + fzT(r) + ' \\cdot ' + h + ' \\approx ' + fx(M, 2) + ',\\quad ' + (offen ? '\\pi \\cdot ' + fzT(r) + '^2 + M' : 'O = 2\\pi \\cdot ' + fzT(r) + '^2 + M') + ' \\approx ' + fx(O, 2) };
      }),
      /* Kapitel 4 */
      'schief-vol': numTyp(['h', 'V'], { h: 'Höhe', V: 'Volumen' }, function(){
        var T = [[3, 4, 5], [4, 3, 5], [6, 8, 10], [8, 6, 10], [5, 12, 13], [12, 5, 13], [8, 15, 17], [15, 8, 17], [9, 12, 15], [12, 9, 15], [12, 16, 20], [16, 12, 20], [24, 7, 25], [4.5, 6, 7.5], [6, 4.5, 7.5], [6, 2.5, 6.5], [2, 1.5, 2.5], [24, 10, 26], [20, 21, 29], [21, 20, 29]];
        var t = zufall(T), h = t[0], v = t[1], s = t[2], quad = Math.random() < 0.4, a = zufallG(2, 9), G = quad ? a * a : zufallG(6, 60);
        return { schl: 'schief:' + [G, s, v].join(','),
          text: 'Ein schiefes Prisma hat ' + (quad ? 'ein Quadrat mit der Seite ' + cm(a) + ' als Grundfläche' : 'die Grundfläche \\(' + G + '\\ \\text{cm}^2\\)') + '. Seine Seitenkanten sind ' + cm(s) + ' lang, die Deckfläche ist gegenüber der Grundfläche um ' + cm(v) + ' verschoben. Berechne die Höhe und das Volumen.',
          muster: '\\(h =\\) {h} \\(\\text{cm}\\) &nbsp; \\(V =\\) {V} \\(\\text{cm}^3\\)', soll: { h: h, V: G * h }, dez: { h: 2, V: 2 },
          falsch: { h: [[s - v, 'Seitenkante, Verschiebung und Höhe bilden ein rechtwinkliges Dreieck: Rechne mit Pythagoras, nicht mit der Differenz.', 'Pythagoras'], [Math.sqrt(s * s + v * v), 'Die Seitenkante ist die Hypotenuse: \\(h^2 = s^2 - v^2\\).', 'Hypotenuse'], [s, 'Das ist die Seitenkante. Die Höhe steht senkrecht auf der Grundfläche und ist kürzer.', 'senkrecht']],
                    V: [[G * s, 'Ins Volumen gehört die Höhe, nicht die Seitenkante.', 'Höhe'], [G * v, 'Ins Volumen gehört die Höhe, nicht die Verschiebung.', 'Höhe']] },
          tipp: { h: '\\(h = \\sqrt{s^2 - v^2}\\).', V: '\\(V = G \\cdot h\\), auch beim schiefen Prisma.' },
          weg: 'h = \\sqrt{' + fzT(s) + '^2 - ' + fzT(v) + '^2} = ' + fzT(h) + ',\\quad V = ' + G + ' \\cdot ' + fzT(h) + ' = ' + fzT(G * h) };
      }),
      'schief-winkel': numTyp(['h', 'V'], { h: 'Höhe', V: 'Volumen' }, function(){
        var s = zufallG(4, 24), w = 5 * zufallG(5, 16), G = zufallG(8, 60), h = s * Math.sin(w * PI / 180), zy = Math.random() < 0.3;
        return { schl: 'schiefw:' + [G, s, w].join(','),
          text: 'Ein schiefe' + (zy ? 'r Zylinder' : 's Prisma') + ' hat die Grundfläche \\(' + G + '\\ \\text{cm}^2\\). Seine ' + (zy ? 'Mantellinien' : 'Seitenkanten') + ' sind ' + cm(s) + ' lang und gegen die Grundfläche um \\(' + w + '^\\circ\\) geneigt. Berechne die Höhe und das Volumen, je auf zwei Dezimalen.',
          muster: '\\(h \\approx\\) {h} \\(\\text{cm}\\) &nbsp; \\(V \\approx\\) {V} \\(\\text{cm}^3\\)', soll: { h: h, V: G * h }, dez: { h: 2, V: 2 },
          falsch: { h: [[s * Math.cos(w * PI / 180), 'Die Höhe liegt dem Neigungswinkel gegenüber: Sie ist die Gegenkathete, also \\(s \\cdot \\sin(' + w + '^\\circ)\\).', 'Gegenkathete'], [s, 'Das ist die ' + (zy ? 'Mantellinie' : 'Seitenkante') + '. Die Höhe steht senkrecht auf der Grundfläche und ist kürzer.', 'senkrecht']],
                    V: [[G * s, 'Ins Volumen gehört die Höhe, nicht die ' + (zy ? 'Mantellinie' : 'Seitenkante') + '.', 'Höhe'], [G * rund(h, 2), 'Fast: Du hast mit der gerundeten Höhe weitergerechnet. Rechne mit dem ungerundeten Wert und runde erst das Volumen.', 'ungerundeten'], [G * s * Math.cos(w * PI / 180), 'Die Höhe ist \\(s \\cdot \\sin(' + w + '^\\circ)\\), nicht \\(s \\cdot \\cos(' + w + '^\\circ)\\).', 'sin']] },
          tipp: { h: '\\(h = s \\cdot \\sin(\\alpha)\\). Der Rechner muss auf Grad eingestellt sein.', V: '\\(V = G \\cdot h\\), mit der ungerundeten Höhe.' },
          weg: 'h = ' + s + ' \\cdot \\sin(' + w + '^\\circ) \\approx ' + fx(h, 2) + ',\\quad V = ' + G + ' \\cdot ' + s + ' \\cdot \\sin(' + w + '^\\circ) \\approx ' + fx(G * h, 2) };
      }),
      /* Kapitel 5 */
      'radius': numTyp(['r'], { r: 'Radius' }, function(){
        var lit, L, V, h, r;   // nur Gefässe, die es geben kann: Radius zwischen 1.5 cm und 40 cm
        do { lit = Math.random() < 0.35; L = zufall([1.5, 2, 3, 5, 8, 10, 20, 50, 100, 200]); V = lit ? L * 1000 : 10 * zufallG(10, 300); h = lit ? 5 * zufallG(2, 20) : zufallG(4, 30); r = Math.sqrt(V / (PI * h)); } while (r < 1.5 || r > 40);
        return { schl: 'rzyl:' + V + ',' + h,
          text: (lit ? 'Ein zylinderförmiges Gefäss soll \\(' + fzT(L) + '\\ \\text{L}\\) fassen und ' + cm(h) + ' hoch sein.' : 'Ein Zylinder hat das Volumen \\(' + fzT(V) + '\\ \\text{cm}^3\\) und die Höhe ' + cm(h) + '.') + ' Wie gross ist der Radius? Runde auf zwei Dezimalen.',
          muster: '\\(r \\approx\\) {r} \\(\\text{cm}\\)', soll: { r: r }, dez: { r: 2 }, pi: { r: Math.sqrt(V / (3.14 * h)) },
          falsch: { r: [[V / (PI * h), 'Das ist \\(r^2\\). Zieh noch die Wurzel.', 'Wurzel'], [Math.sqrt(V / h), 'Im Nenner fehlt \\(\\pi\\): \\(r^2 = \\dfrac{V}{\\pi h}\\).', 'Nenner'], [2 * r, 'Das ist der Durchmesser. Gesucht ist der Radius.', 'Durchmesser']].concat(lit ? [[Math.sqrt(L / (PI * h)), 'Rechne die Liter zuerst in \\(\\text{cm}^3\\) um: \\(1\\ \\text{L} = 1000\\ \\text{cm}^3\\).', '1000']] : []) },
          tipp: { r: 'Löse \\(V = \\pi r^2 h\\) nach \\(r^2\\) auf und zieh die Wurzel.' },
          weg: (lit ? 'V = ' + fzT(V) + '\\ \\text{cm}^3,\\quad ' : '') + 'r = \\sqrt{\\dfrac{V}{\\pi h}} = \\sqrt{\\dfrac{' + fzT(V) + '}{\\pi \\cdot ' + h + '}} \\approx ' + fx(r, 2) + '\\quad (r \\gt 0)' };
      }),
      'rueck': numTyp(['w'], { w: 'Ergebnis' }, function(){
        var art = zufall(['quaderc', 'wuerfelO', 'wuerfelV', 'zylh', 'zylhM']), a, b, c, V, r, M, h;
        if (art === 'quaderc'){ do { a = zufallG(3, 15); b = zufallG(2, 12); c = zufallG(2, 20); } while (a <= b); V = a * b * c;
          return { schl: 'quaderc:' + [V, b, a].join(','), sperr: ['quaderc:' + [V, b, a].join(','), 'quader:' + auf([a, b, c]).join(',')],
            text: 'Ein Quader hat das Volumen \\(' + fzT(V) + '\\ \\text{cm}^3\\). Seine Grundfläche misst ' + cm(a) + ' \\(\\times\\) ' + cm(b) + '. Wie hoch ist er?',
            muster: '\\(h =\\) {w} \\(\\text{cm}\\)', soll: { w: c }, dez: { w: 2 },
            falsch: { w: [[V / a, 'Geteilt wird durch die ganze Grundfläche \\(' + a + ' \\cdot ' + b + '\\), nicht nur durch eine Kante.', 'Grundfläche'], [V / b, 'Geteilt wird durch die ganze Grundfläche \\(' + a + ' \\cdot ' + b + '\\), nicht nur durch eine Kante.', 'Grundfläche'], [a * b, 'Das ist die Grundfläche. Die Höhe ist \\(V : G\\).', 'Höhe']] },
            tipp: { w: '\\(h = V : G\\).' }, weg: 'h = \\dfrac{V}{G} = \\dfrac{' + fzT(V) + '}{' + a + ' \\cdot ' + b + '} = ' + c }; }
        if (art === 'wuerfelO'){ do { a = zufallG(2, 20); } while (a === 6);   // a = 6: Volumen und Oberfläche sind dieselbe Zahl (216)
          return { schl: 'wuerfelO:' + 6 * a * a, text: 'Ein Würfel hat die Oberfläche \\(' + fzT(6 * a * a) + '\\ \\text{cm}^2\\). Wie lang ist seine Kante?',
            muster: '\\(a =\\) {w} \\(\\text{cm}\\)', soll: { w: a }, dez: { w: 2 },
            falsch: { w: [[a * a, 'Das ist \\(a^2\\), die Fläche eines Quadrats. Zieh noch die Wurzel.', 'Wurzel'], [Math.sqrt(6 * a * a / 4), 'Der Würfel hat sechs Flächen, nicht vier.', 'sechs'], [Math.sqrt(6 * a * a), 'Teile zuerst durch \\(6\\): Die Oberfläche besteht aus sechs Quadraten.', 'sechs']] },
            tipp: { w: '\\(O = 6a^2\\): zuerst durch \\(6\\) teilen, dann die Wurzel ziehen.' }, weg: 'a^2 = ' + fzT(6 * a * a) + ' : 6 = ' + a * a + ',\\quad a = ' + a }; }
        if (art === 'wuerfelV'){ do { a = zufallG(2, 15); } while (a === 6);
          return { schl: 'wuerfelV:' + a * a * a, text: 'Ein Würfel hat das Volumen \\(' + fzT(a * a * a) + '\\ \\text{cm}^3\\). Wie gross ist seine Oberfläche?',
            muster: '\\(O =\\) {w} \\(\\text{cm}^2\\)', soll: { w: 6 * a * a }, dez: { w: 2 },
            falsch: { w: [[a * a, 'Das ist eine der sechs Flächen.', 'sechs'], [a, 'Das ist die Kante. Gefragt ist die Oberfläche \\(6a^2\\).', 'Oberfläche'], [6 * a * a * a, 'Bestimme zuerst die Kante: \\(a = \\sqrt[3]{V}\\).', 'Kante'], [4 * a * a, 'Der Würfel hat sechs Flächen, nicht vier.', 'sechs']] },
            tipp: { w: 'Zuerst die Kante \\(a = \\sqrt[3]{V}\\), dann \\(O = 6a^2\\).' }, weg: 'a = \\sqrt[3]{' + fzT(a * a * a) + '} = ' + a + ',\\quad O = 6 \\cdot ' + a + '^2 = ' + 6 * a * a }; }
        r = zufallG(2, 12);
        if (art === 'zylh'){ do { V = 50 * Math.round(PI * r * r * zufallG(2, 40) / 50); } while (V < 100); h = V / (PI * r * r);   // Höhe rund 2 bis 40 cm
          return { schl: 'hzyl:' + V + ',' + r, text: 'Ein Zylinder mit dem Radius ' + cm(r) + ' fasst \\(' + fzT(V) + '\\ \\text{cm}^3\\). Wie hoch ist er? Runde auf zwei Dezimalen.',
            muster: '\\(h \\approx\\) {w} \\(\\text{cm}\\)', soll: { w: h }, dez: { w: 2 }, pi: { w: V / (3.14 * r * r) },
            falsch: { w: [[V / (PI * r), 'Der Radius steht im Quadrat: \\(G = \\pi r^2\\).', 'Quadrat'], [V / (2 * PI * r), 'Geteilt wird durch die Kreisfläche \\(\\pi r^2\\), nicht durch den Umfang.', 'Kreisfläche'], [V / (r * r), 'Im Nenner fehlt \\(\\pi\\).', 'Nenner']] },
            tipp: { w: '\\(h = \\dfrac{V}{\\pi r^2}\\).' }, weg: 'h = \\dfrac{V}{\\pi r^2} = \\dfrac{' + fzT(V) + '}{\\pi \\cdot ' + r + '^2} \\approx ' + fx(h, 2) }; }
        do { M = 10 * Math.round(2 * PI * r * zufallG(2, 40) / 10); } while (M < 50); h = M / (2 * PI * r);
        return { schl: 'hzylM:' + M + ',' + r, text: 'Der Mantel eines Zylinders mit dem Radius ' + cm(r) + ' misst \\(' + fzT(M) + '\\ \\text{cm}^2\\). Wie hoch ist der Zylinder? Runde auf zwei Dezimalen.',
          muster: '\\(h \\approx\\) {w} \\(\\text{cm}\\)', soll: { w: h }, dez: { w: 2 }, pi: { w: M / (2 * 3.14 * r) },
          falsch: { w: [[M / (PI * r), 'Der Umfang ist \\(2\\pi r\\), nicht \\(\\pi r\\).', 'Umfang'], [M / (PI * r * r), 'Geteilt wird durch den Umfang \\(2\\pi r\\), nicht durch die Kreisfläche.', 'Umfang'], [M / (2 * r), 'Im Nenner fehlt \\(\\pi\\).', 'Nenner']] },
          tipp: { w: '\\(h = \\dfrac{M}{2\\pi r}\\).' }, weg: 'h = \\dfrac{M}{2\\pi r} = \\dfrac{' + fzT(M) + '}{2\\pi \\cdot ' + r + '} \\approx ' + fx(h, 2) };
      }),
      'zusammen': numTyp(['V'], { V: 'Volumen' }, function(){
        var art = zufall(['haus', 'bohr', 'rohr', 'turmw', 'turmz', 'turmz']), a, b, c, d, k, V, r, h, OQ;
        /* Zwei Körper stossen aneinander: Volumen addieren; bei der Oberfläche fällt die Berührungsfläche an beiden weg. */
        if (art === 'turmw' || art === 'turmz'){
          do { a = zufallG(5, 14); b = zufallG(4, 10); c = zufallG(2, 8); } while (a < b || (a === b && b === c));
          OQ = 2 * (a * b + a * c + b * c);
          if (art === 'turmw'){ k = zufallG(2, b - 1);
            return { schl: 'turmw:' + [a, b, c, k].join(','), felder: ['V', 'O'], namen: { V: 'Volumen', O: 'Oberfläche' },
              text: 'Auf einem Quader (' + cm(a) + ' lang, ' + cm(b) + ' breit, ' + cm(c) + ' hoch) steht ein Würfel mit der Kante ' + cm(k) + '. Berechne Volumen und Oberfläche des ganzen Körpers.',
              muster: '\\(V =\\) {V} \\(\\text{cm}^3\\) &nbsp; \\(O =\\) {O} \\(\\text{cm}^2\\)', soll: { V: a * b * c + k * k * k, O: OQ + 4 * k * k }, dez: { V: 2, O: 2 },
              falsch: { V: [[a * b * c, 'Das ist erst der Quader. Der Würfel kommt dazu.', 'Würfel']],
                        O: [[OQ + 6 * k * k, 'Die Berührungsfläche liegt innen: Sie fällt an beiden Körpern weg.', 'beiden'],
                            [OQ + 5 * k * k, 'Die Berührungsfläche fällt an <b>beiden</b> Körpern weg: unten am Würfel und oben auf dem Quader.', 'beiden'],
                            [OQ, 'Das ist erst der Quader. Vom Würfel kommen die vier Seitenflächen dazu.', 'Seitenflächen']] },
              tipp: { V: 'Volumen der beiden Teile addieren.', O: 'Beide Oberflächen addieren, dann die Berührungsfläche zweimal abziehen.' },
              weg: 'V = ' + a + ' \\cdot ' + b + ' \\cdot ' + c + ' + ' + k + '^3 = ' + (a * b * c + k * k * k) + ',\\quad O = ' + OQ + ' + 6 \\cdot ' + k + '^2 - 2 \\cdot ' + k + '^2 = ' + (OQ + 4 * k * k) }; }
          r = zufallG(2, Math.max(2, Math.floor((b - 1) / 2))) / (b < 6 ? 2 : 1); h = zufallG(2, 9);
          return { schl: 'turmz:' + [a, b, c, r, h].join(','), felder: ['V', 'O'], namen: { V: 'Volumen', O: 'Oberfläche' },
            text: 'Auf einem Quader (' + cm(a) + ' lang, ' + cm(b) + ' breit, ' + cm(c) + ' hoch) steht ein Zylinder mit dem Radius ' + cm(r) + ' und der Höhe ' + cm(h) + '. Berechne Volumen und Oberfläche des ganzen Körpers, je auf zwei Dezimalen.',
            muster: '\\(V \\approx\\) {V} \\(\\text{cm}^3\\) &nbsp; \\(O \\approx\\) {O} \\(\\text{cm}^2\\)', soll: { V: a * b * c + PI * r * r * h, O: OQ + 2 * PI * r * h }, dez: { V: 2, O: 2 },
            pi: { V: a * b * c + 3.14 * r * r * h, O: OQ + 2 * 3.14 * r * h },
            falsch: { V: [[a * b * c, 'Das ist erst der Quader. Der Zylinder kommt dazu.', 'Zylinder']],
                      O: [[OQ + 2 * PI * r * r + 2 * PI * r * h, 'Die Berührungsfläche liegt innen: Der Kreis fällt an beiden Körpern weg.', 'beiden'],
                          [OQ + PI * r * r + 2 * PI * r * h, 'Der Kreis fällt an <b>beiden</b> Körpern weg: unten am Zylinder und oben auf dem Quader.', 'beiden'],
                          [OQ, 'Das ist erst der Quader. Vom Zylinder kommt der Mantel dazu.', 'Mantel']] },
            tipp: { V: 'Volumen der beiden Teile addieren.', O: 'Beide Oberflächen addieren, dann die Berührungsfläche (einen Kreis) zweimal abziehen.' },
            weg: 'V = ' + a + ' \\cdot ' + b + ' \\cdot ' + c + ' + \\pi \\cdot ' + fzT(r) + '^2 \\cdot ' + h + ' \\approx ' + fx(a * b * c + PI * r * r * h, 2) + ',\\quad O = ' + OQ + ' + 2\\pi \\cdot ' + fzT(r) + '^2 + 2\\pi \\cdot ' + fzT(r) + ' \\cdot ' + h + ' - 2\\pi \\cdot ' + fzT(r) + '^2 \\approx ' + fx(OQ + 2 * PI * r * h, 2) };
        }
        if (art === 'haus'){ a = zufallG(6, 20); b = zufallG(4, 10); c = zufallG(2, 6); k = zufallG(2, 8) / 2; V = a * b * c + b * k / 2 * a;
          return { schl: 'haus:' + [a, b, c, k].join(','), text: 'Eine Halle besteht aus einem Quader (' + ein(a, '\\text{m}') + ' lang, ' + ein(b, '\\text{m}') + ' breit, ' + ein(c, '\\text{m}') + ' hoch) und einem Satteldach darüber: einem liegenden Prisma, dessen Giebeldreieck ' + ein(b, '\\text{m}') + ' breit und ' + ein(k, '\\text{m}') + ' hoch ist. Berechne das ganze Volumen.',
            muster: '\\(V =\\) {V} \\(\\text{m}^3\\)', soll: { V: V }, dez: { V: 2 },
            falsch: { V: [[a * b * c + b * k * a, 'Der Giebel ist ein Dreieck: Beim Dach fehlt der Faktor \\(\\tfrac{1}{2}\\).', 'Dreieck'], [a * b * c, 'Das ist erst der Quader. Das Dach kommt dazu.', 'Dach'], [b * k / 2 * a, 'Das ist erst das Dach. Der Quader kommt dazu.', 'Quader']] },
            tipp: { V: 'Zerlege: Quader plus liegendes Dreiecksprisma.' },
            weg: 'V = ' + a + ' \\cdot ' + b + ' \\cdot ' + c + ' + \\tfrac{1}{2} \\cdot ' + b + ' \\cdot ' + fzT(k) + ' \\cdot ' + a + ' = ' + a * b * c + ' + ' + fzT(b * k / 2 * a) + ' = ' + fzT(V) }; }
        if (art === 'bohr'){ do { a = zufallG(5, 20); b = zufallG(4, 15); c = zufallG(2, 12); d = zufallG(2, 10); } while (a < b || d > b - 2 || (a === b && b === c)); V = a * b * c - PI * d * d / 4 * c;
          return { schl: 'bohr:' + [a, b, c, d].join(','), text: 'Ein Quader aus Holz ist ' + cm(a) + ' lang, ' + cm(b) + ' breit und ' + cm(c) + ' hoch. Von oben nach unten wird ein Loch mit dem Durchmesser ' + cm(d) + ' gebohrt. Berechne das Volumen des Werkstücks. Runde auf zwei Dezimalen.',
            muster: '\\(V \\approx\\) {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: a * b * c - 3.14 * d * d / 4 * c },
            falsch: { V: [[a * b * c - PI * d * d * c, 'Gegeben ist der Durchmesser der Bohrung. In die Formel gehört der Radius.', 'Radius'], [a * b * c + PI * d * d / 4 * c, 'Das Loch wird abgezogen, nicht dazugezählt.', 'abgezogen'], [a * b * c, 'Das ist der Quader ohne Loch. Zieh den Zylinder der Bohrung ab.', 'Bohrung'], [PI * d * d / 4 * c, 'Das ist das Volumen des Lochs. Gefragt ist, was vom Quader bleibt.', 'bleibt']] },
            tipp: { V: 'Quader minus Zylinder der Bohrung; die Bohrung ist so lang wie der Quader hoch.' },
            weg: 'V = ' + a + ' \\cdot ' + b + ' \\cdot ' + c + ' - \\pi \\cdot ' + fzT(d / 2) + '^2 \\cdot ' + c + ' = ' + a * b * c + ' - ' + fzT(d * d / 4 * c, 4) + '\\pi \\approx ' + fx(V, 2) }; }
        do { a = zufallG(4, 30); d = a - 2 * zufallG(1, 4); } while (d < 2); c = 10 * zufallG(2, 40); V = PI * (a * a - d * d) / 4 * c;
        return { schl: 'rohr:' + [a, d, c].join(','), text: 'Ein Rohr hat den Aussendurchmesser ' + cm(a) + ', den Innendurchmesser ' + cm(d) + ' und die Länge ' + cm(c) + '. Wie viel Material steckt in der Rohrwand? Runde auf zwei Dezimalen.',
          muster: '\\(V \\approx\\) {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: 3.14 * (a * a - d * d) / 4 * c },
          falsch: { V: [[PI * (a * a - d * d) * c, 'Gegeben sind Durchmesser. In die Formel gehören die Radien.', 'Radien'], [PI * (a - d) * (a - d) / 4 * c, 'Gerechnet wird die Differenz der Quadrate, nicht das Quadrat der Differenz: \\(\\pi (R^2 - r^2) \\cdot l\\).', 'Quadrate'], [PI * a * a / 4 * c, 'Das ist der volle Zylinder. Der Hohlraum wird abgezogen.', 'Hohlraum']] },
          tipp: { V: 'Äusserer Zylinder minus innerer Zylinder: \\(\\pi (R^2 - r^2) \\cdot l\\).' },
          weg: 'V = \\pi \\cdot (' + fzT(a / 2) + '^2 - ' + fzT(d / 2) + '^2) \\cdot ' + c + ' = ' + fzT((a * a - d * d) / 4 * c, 4) + '\\pi \\approx ' + fx(V, 2) };
      })
    };

    ALLE.forEach(function(box){
      var T = TYPEN[box.dataset.typ]; if (!T) return;
      var A, serie = 0, versuche = 0, geloest = false, gestellt = {};
      var aufg = box.querySelector('.ue-aufgabe'), eing = box.querySelector('.ue-eingabe'), rueck = box.querySelector('.ue-rueck'),
          zaehler = box.querySelector('.ue-serie');
      // Keine Aufgabe kommt in einer Serie zweimal: gestellt[] merkt sich die Schlüssel, bis der Vorrat erschöpft ist.
      function neu(){
        var v;
        function geht(A){ return !gesperrt(A) && !(SAUBER && T.unsauber(A)); }
        for (v = 0; v < 400; v++){ A = T.neu(); if (geht(A) && !gestellt[A.schl]) break; }
        if (v === 400){ for (var q in gestellt) delete gestellt[q]; for (v = 0; v < 400; v++){ A = T.neu(); if (geht(A)) break; } }
        gestellt[A.schl] = 1;
        versuche = 0; geloest = false; box.__aufgabe = A; box.__typ = T;   // Testhaken (.claude/tools/pruef-uebungen.mjs)
        aufg.innerHTML = A.text;
        var html = A.muster, namen = A.namen || T.namen;
        (A.felder || T.felder).forEach(function(f){
          html = html.replace(new RegExp('\\{' + f + '\\}'), '<input type="text" inputmode="decimal" autocomplete="off" autocapitalize="off" spellcheck="false" class="ue-schmal" aria-label="' + namen[f] + '" data-f="' + f + '">'); });
        eing.innerHTML = html; rueck.className = 'ue-rueck'; rueck.innerHTML = '';
        setzen(aufg); setzen(eing);
      }
      function pruefen(){
        if (geloest) return;
        var e = {}, leer = false;
        eing.querySelectorAll('input').forEach(function(i){ e[i.dataset.f] = i.value; if (!i.value.trim()) leer = true; });
        if (leer){ rueck.className = 'ue-rueck hinweis'; rueck.textContent = 'Fülle alle Felder aus.'; return; }
        var f = T.pruefen(A, e);
        if (f !== null && f.charAt(0) === '~'){ rueck.className = 'ue-rueck hinweis'; rueck.innerHTML = f.slice(1); return; }
        versuche++;
        if (f === null){
          serie = versuche === 1 ? serie + 1 : 0; geloest = true;
          rueck.className = 'ue-rueck richtig';
          rueck.innerHTML = '✓ Richtig. <button type="button" class="ue-weiter">Nächste</button>';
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
      eing.addEventListener('keydown', function(ev){ if (ev.key === 'Enter') pruefen(); });
      neu();
    });
  })();
})();
</script>
