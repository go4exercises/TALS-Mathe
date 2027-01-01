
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
       der Themenseite. Jeder Körper hat einen Schlüssel aus Bauart und Massen: «pyr:6,4» (Grundkante, Höhe),
       «kegel:3,4» (Radius, Höhe), «sek:3,5» (Radius, Mantellinie), «kst:5,3,6» (R, r, h), «pst:8,4,6» …
       Die Liste steht in scripts/lp/pyramiden-kegel-stuempfe/fest.json (seite.py setzt sie hier ein);
       pruefe_sperre.mjs würfelt je Typ 20 000 Aufgaben dagegen. */
    var SPERRE = /*@SPERRE@*/[];
    var GESPERRT = {}; SPERRE.forEach(function(k){ GESPERRT[k] = 1; });
    function gesperrt(A){ return (A.sperr || [A.schl]).some(function(k){ return GESPERRT[k] === 1; }); }
    var SAUBER = true;   // pruefe_sperre.mjs stellt es für die Gegenprobe ab
    window.__lpPKS = { sperre: SPERRE };   // Testhaken (pruefe_sperre.mjs)

    /* Typ mit Zahlenfeldern. neu() liefert { schl, sperr, text, muster, felder, soll: {Feld: Zahl}, dez: {Feld: Stellen},
       falsch: {Feld: [[Zahl, Meldung, Stichwort]]}, pi: {Feld: Wert mit 3.14}, tipp: {Feld: Text}, weg }.
       Richtig ist, was auf dez Stellen gerundet stimmt (mehr Stellen sind erlaubt); ganze Zahlen (dez 0) müssen genau
       stimmen. Geprüft wird Feld um Feld; die erste falsche Zahl bekommt ihre Meldung, in dieser Reihenfolge:
       negatives Vorzeichen · benannter Denkfehler (falsch) · richtig, aber zu grob gerundet · mit 3.14 gerechnet ·
       abgeschnitten · knapp daneben · Tipp.
       Eine Rundungsregel für das ganze Leitprogramm: Was nicht aufgeht, wird auf zwei Dezimalen gerundet; was
       aufgeht, wird genau angegeben.
       unsauber(A): Ein Wurf, bei dem ein benannter Denkfehler die richtige Zahl liefert (Kegel mit r = h: der
       Öffnungswinkel und sein Ergänzungswinkel sind beide 90°), bei dem er das zu grob gerundete Ergebnis liefert oder bei dem zwei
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
            if (A.soll[f] > 0 && Math.abs(v + A.soll[f]) <= tol(A, f)) return vor + 'Der Betrag stimmt. Aber Längen, Flächen, Volumen und Winkel eines Körpers sind nie negativ: Hier zählt nur die positive Lösung.';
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
    /* Pythagoreische Tripel (Kathete, Kathete, Hypotenuse) für Aufgaben, die rückwärts aufgehen sollen. */
    var TRIPEL = [[3, 4, 5], [5, 12, 13], [8, 15, 17], [7, 24, 25], [20, 21, 29], [9, 12, 15], [12, 16, 20], [9, 40, 41], [12, 35, 37], [15, 20, 25]];
    function wz(x){ return Math.sqrt(x); }
    function grad(x){ return x * 180 / PI; }
    function erg(x){ return gl(x, rund(x, 2)) ? '= ' + fzT(x, 2) : '\\approx ' + fx(x, 2); }
    function nur(l){ return l.filter(function(k){ return k[0] > 0; }); }
    var RUND = ' Runde, wo nötig, auf zwei Dezimalen.';

    var TYPEN = {
      /* Kapitel 1 */
      'pyr-strecken': numTyp(['hs', 's'], { hs: 'Seitenhöhe', s: 'Seitenkante', h: 'Höhe' }, function(){
        var a, h, hs, s;
        if (Math.random() < 0.6){
          a = 2 * zufallG(2, 12); h = zufallG(3, 24); hs = wz(h * h + a * a / 4); s = wz(h * h + a * a / 2);
          return { schl: 'pyr:' + a + ',' + h,
            text: 'Eine gerade quadratische Pyramide hat die Grundkante ' + cm(a) + ' und die Höhe ' + cm(h) + '. Berechne die Seitenhöhe \\(h_s\\) und die Seitenkante \\(s\\).' + RUND,
            muster: '\\(h_s\\): {hs} \\(\\text{cm}\\) &nbsp; \\(s\\): {s} \\(\\text{cm}\\)', soll: { hs: hs, s: s }, dez: { hs: 2, s: 2 },
            falsch: { hs: [[wz(h * h + a * a), 'In dieses Stützdreieck gehört die halbe Grundkante, nicht die ganze.', 'halbe'],
                           [s, 'Das ist die Seitenkante. Die Seitenhöhe endet in der Mitte einer Grundkante.', 'Mitte'],
                           [h + a / 2, 'Die drei Strecken bilden ein rechtwinkliges Dreieck: Hier gilt der Satz des Pythagoras.', 'Pythagoras']],
                      s: [[hs, 'Das ist die Seitenhöhe. Die Seitenkante endet in einer Ecke der Grundfläche.', 'Ecke'],
                          [wz(h * h + 2 * a * a), 'In dieses Stützdreieck gehört die halbe Diagonale, nicht die ganze.', 'halbe'],
                          [wz(h * h + a * a), 'Der Fusspunkt der Höhe ist von der Ecke eine halbe Diagonale entfernt, nicht eine ganze Grundkante.', 'Diagonale']] },
            tipp: { hs: 'Stützdreieck: Höhe, halbe Grundkante, Seitenhöhe.', s: 'Stützdreieck: Höhe, halbe Diagonale, Seitenkante.' },
            weg: 'h_s = \\sqrt{' + h + '^2 + ' + fzT(a / 2) + '^2} ' + erg(hs) + ',\\quad s = \\sqrt{' + h + '^2 + ' + fzT(a * a / 2) + '} ' + erg(s) };
        }
        var t = zufall(TRIPEL), f = zufall([1, 1, 0.5]), dreh = Math.random() < 0.5, p = (dreh ? t[1] : t[0]) * f, q = (dreh ? t[0] : t[1]) * f;
        a = 2 * p; h = q; hs = t[2] * f;
        return { schl: 'pyr:' + a + ',' + h, felder: ['h'],
          text: 'Eine gerade quadratische Pyramide hat die Grundkante ' + cm(a) + ' und die Seitenhöhe \\(h_s = ' + fzT(hs) + '\\ \\text{cm}\\). Wie hoch ist die Pyramide?',
          muster: '\\(h =\\) {h} \\(\\text{cm}\\)', soll: { h: h }, dez: { h: 2 },
          falsch: { h: nur([[hs > a ? wz(hs * hs - a * a) : -99, 'In dieses Stützdreieck gehört die halbe Grundkante, nicht die ganze.', 'halbe'],
                        [wz(hs * hs + a * a / 4), 'Die Seitenhöhe ist die Hypotenuse des Stützdreiecks, die Höhe eine Kathete.', 'Hypotenuse'],
                        [hs - a / 2, 'Die drei Strecken bilden ein rechtwinkliges Dreieck: Hier gilt der Satz des Pythagoras.', 'Pythagoras']]) },
          tipp: { h: 'Stützdreieck: Höhe, halbe Grundkante, Seitenhöhe. Welche Seite ist die Hypotenuse?' },
          weg: 'h = \\sqrt{' + fzT(hs) + '^2 - ' + fzT(a / 2) + '^2} = ' + fzT(h) };
      }),
      'pyr-mantel': numTyp(['M', 'O'], { M: 'Mantel', O: 'Oberfläche' }, function(){
        var a = zufallG(3, 20), h = zufallG(2, 24), hs = wz(h * h + a * a / 4), s = wz(h * h + a * a / 2), M = 2 * a * hs;
        return { schl: 'pyr:' + a + ',' + h,
          text: 'Eine gerade quadratische Pyramide hat die Grundkante ' + cm(a) + ' und die Höhe ' + cm(h) + '. Berechne Mantel und Oberfläche.' + RUND,
          muster: '\\(M\\): {M} \\(\\text{cm}^2\\) &nbsp; \\(O\\): {O} \\(\\text{cm}^2\\)', soll: { M: M, O: a * a + M }, dez: { M: 2, O: 2 },
          falsch: { M: [[2 * a * h, 'Die Höhe eines Manteldreiecks ist die Seitenhöhe, nicht die Körperhöhe.', 'Seitenhöhe'],
                        [4 * a * hs, 'Jede Seitenfläche ist ein Dreieck: Es fehlt der Faktor \\(\\tfrac{1}{2}\\).', 'Dreieck'],
                        [a * hs / 2, 'Das ist eine einzige Seitenfläche. Der Mantel besteht aus vier.', 'vier'],
                        [2 * a * s, 'Du hast mit der Seitenkante gerechnet. Die Höhe eines Manteldreiecks ist die Seitenhöhe.', 'Seitenkante']],
                    O: [[M, 'Das ist der Mantel. Zur Oberfläche gehört die Grundfläche dazu.', 'Grundfläche'],
                        [2 * a * a + M, 'Eine Pyramide hat nur eine Grundfläche: Oben ist die Spitze.', 'Spitze']] },
          tipp: { M: 'Zuerst die Seitenhöhe, dann vier Dreiecke.', O: 'Grundfläche plus Mantel.' },
          weg: 'h_s = \\sqrt{' + h + '^2 + ' + fzT(a / 2) + '^2} ' + erg(hs) + ',\\quad M = 2 \\cdot ' + a + ' \\cdot h_s ' + erg(M) + ',\\quad O = ' + a * a + ' + M ' + erg(a * a + M) };
      }),
      /* Kapitel 2 */
      'vol-spitz': numTyp(['V'], { V: 'Volumen' }, function(){
        var art = zufall(['pyr', 'rpyr', 'kegel', 'kegeld']), a, b, h = zufallG(2, 20), r, d, V;
        var DR = 'Ein spitzer Körper fasst ein Drittel des Prismas oder Zylinders mit gleicher Grundfläche und Höhe.';
        if (art === 'pyr'){ a = zufallG(2, 15); V = a * a * h / 3;
          return { schl: 'pyr:' + a + ',' + h, text: 'Eine quadratische Pyramide hat die Grundkante ' + cm(a) + ' und die Höhe ' + cm(h) + '. Berechne ihr Volumen.' + RUND,
            muster: '\\(V\\): {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 },
            falsch: { V: [[a * a * h, DR, 'Drittel'], [a * a * h / 2, 'Der Faktor ist ein Drittel, nicht ein Halb: Die Pyramide ist kein Dreieck.', 'Drittel'], [a * h / 3, 'Die Grundfläche ist ein Quadrat: \\(G = a^2\\).', 'Quadrat']] },
            tipp: { V: 'Ein Drittel mal Grundfläche mal Höhe.' },
            weg: 'V = \\tfrac{1}{3} \\cdot ' + a + '^2 \\cdot ' + h + ' ' + erg(V) }; }
        if (art === 'rpyr'){ do { a = zufallG(2, 14); b = zufallG(2, 12); } while (a <= b); V = a * b * h / 3;
          return { schl: 'rpyr:' + b + ',' + a + ',' + h, text: 'Die Grundfläche einer Pyramide ist ein Rechteck mit den Seiten ' + cm(a) + ' und ' + cm(b) + '. Die Pyramide ist ' + cm(h) + ' hoch. Berechne ihr Volumen.' + RUND,
            muster: '\\(V\\): {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 },
            falsch: { V: [[a * b * h, DR, 'Drittel'], [a * b * h / 2, 'Der Faktor ist ein Drittel, nicht ein Halb: Die Pyramide ist kein Dreieck.', 'Drittel']] },
            tipp: { V: 'Ein Drittel mal Grundfläche mal Höhe.' },
            weg: 'V = \\tfrac{1}{3} \\cdot ' + a + ' \\cdot ' + b + ' \\cdot ' + h + ' ' + erg(V) }; }
        if (art === 'kegel'){ r = zufallG(2, 24) / 2; V = PI * r * r * h / 3;
          return { schl: 'kegel:' + r + ',' + h, text: 'Ein Kegel hat den Radius ' + cm(r) + ' und die Höhe ' + cm(h) + '. Berechne sein Volumen. Runde auf zwei Dezimalen.',
            muster: '\\(V \\approx\\) {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: 3.14 * r * r * h / 3 },
            falsch: { V: [[PI * r * r * h, DR, 'Drittel'], [PI * r * h / 3, 'Die Grundfläche ist ein Kreis: \\(G = \\pi r^2\\). Das Quadrat fehlt.', 'Quadrat'], [PI * r * r * h / 2, 'Der Faktor ist ein Drittel, nicht ein Halb.', 'Drittel']] },
            tipp: { V: 'Ein Drittel mal Kreisfläche mal Höhe.' },
            weg: 'V = \\tfrac{1}{3} \\cdot \\pi \\cdot ' + fzT(r) + '^2 \\cdot ' + h + ' = ' + fzT(r * r * h / 3, 4) + (gl(r * r * h / 3, rund(r * r * h / 3, 4)) ? '' : '\\ldots') + '\\pi \\approx ' + fx(V, 2) }; }
        d = zufallG(3, 24); r = d / 2; V = PI * r * r * h / 3;
        return { schl: 'kegel:' + r + ',' + h, text: 'Ein Kegel hat den Durchmesser ' + cm(d) + ' und die Höhe ' + cm(h) + '. Berechne sein Volumen. Runde auf zwei Dezimalen.',
          muster: '\\(V \\approx\\) {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: 3.14 * r * r * h / 3 },
          falsch: { V: [[PI * d * d * h / 3, 'Gegeben ist der Durchmesser. In die Formel gehört der Radius.', 'Radius'], [PI * r * r * h, DR, 'Drittel']] },
          tipp: { V: 'Zuerst den Radius, dann ein Drittel mal Kreisfläche mal Höhe.' },
          weg: 'r = ' + fzT(r) + ',\\quad V = \\tfrac{1}{3} \\cdot \\pi \\cdot ' + fzT(r) + '^2 \\cdot ' + h + ' \\approx ' + fx(V, 2) };
      }),
      'vol-rueck': numTyp(['x'], { x: 'gesuchte Länge' }, function(){
        var art = zufall(['h', 'a', 'r']), a, h, G, V, r;
        if (art === 'h'){ do { G = zufallG(6, 60); h = zufallG(2, 18); } while (G * h % 3 !== 0); V = G * h / 3;
          return { schl: 'pyrG:' + G + ',' + h, namen: { x: 'Höhe' },
            text: 'Eine Pyramide mit der Grundfläche \\(' + G + '\\ \\text{cm}^2\\) fasst \\(' + fzT(V) + '\\ \\text{cm}^3\\). Wie hoch ist sie?',
            muster: '\\(h =\\) {x} \\(\\text{cm}\\)', soll: { x: h }, dez: { x: 2 },
            falsch: { x: [[V / G, 'Das wäre die Höhe eines Prismas. Bei der Pyramide steht der Faktor \\(\\tfrac{1}{3}\\) in der Formel.', 'Prismas'], [V / (3 * G), 'Der Faktor \\(3\\) steht auf der falschen Seite: Löse \\(V = \\tfrac{1}{3} G h\\) Schritt für Schritt nach \\(h\\) auf.', 'falschen']] },
            tipp: { x: 'Löse \\(V = \\tfrac{1}{3} \\cdot G \\cdot h\\) nach \\(h\\) auf.' },
            weg: 'h = \\dfrac{3V}{G} = \\dfrac{' + fzT(3 * V) + '}{' + G + '} = ' + h }; }
        if (art === 'a'){ do { a = zufallG(2, 15); h = zufallG(2, 20); } while (a * a * h % 3 !== 0); V = a * a * h / 3;
          return { schl: 'pyr:' + a + ',' + h, namen: { x: 'Grundkante' },
            text: 'Eine quadratische Pyramide ist ' + cm(h) + ' hoch und fasst \\(' + fzT(V) + '\\ \\text{cm}^3\\). Wie lang ist ihre Grundkante?',
            muster: '\\(a =\\) {x} \\(\\text{cm}\\)', soll: { x: a }, dez: { x: 2 },
            falsch: { x: [[a * a, 'Das ist \\(a^2\\), die Grundfläche. Ein Schritt fehlt noch.', 'Grundfläche'], [wz(V / h), 'Bei der Pyramide steht der Faktor \\(\\tfrac{1}{3}\\) in der Formel: Er fehlt in deiner Rechnung.', 'fehlt'], [a * a / 2, 'Halbieren ist hier der falsche Schritt: Gesucht ist die Zahl, deren Quadrat die Grundfläche ist.', 'Quadrat']] },
            tipp: { x: 'Löse \\(V = \\tfrac{1}{3} \\cdot a^2 \\cdot h\\) zuerst nach \\(a^2\\) auf.' },
            weg: 'a^2 = \\dfrac{3V}{h} = \\dfrac{' + fzT(3 * V) + '}{' + h + '} = ' + a * a + ',\\quad a = \\sqrt{' + a * a + '} = ' + a + '\\quad (a \\gt 0)' }; }
        do { V = 10 * zufallG(5, 150); h = zufallG(3, 20); r = wz(3 * V / (PI * h)); } while (r > 2 * h);   // kein Kegel flacher als ein Teller
        return { schl: 'kegelV:' + V + ',' + h, namen: { x: 'Radius' },
          text: 'Ein Kegel ist ' + cm(h) + ' hoch und fasst \\(' + fzT(V) + '\\ \\text{cm}^3\\). Wie gross ist sein Radius? Runde auf zwei Dezimalen.',
          muster: '\\(r \\approx\\) {x} \\(\\text{cm}\\)', soll: { x: r }, dez: { x: 2 }, pi: { x: wz(3 * V / (3.14 * h)) },
          falsch: { x: [[3 * V / (PI * h), 'Das ist \\(r^2\\). Ein Schritt fehlt noch.', 'Schritt'], [wz(V / (PI * h)), 'Beim Kegel steht der Faktor \\(\\tfrac{1}{3}\\) in der Formel: Er fehlt in deiner Rechnung.', 'fehlt'], [wz(3 * V / h), 'Die Grundfläche ist ein Kreis: In deiner Rechnung fehlt \\(\\pi\\).', 'Kreis'], [2 * r, 'Das ist der Durchmesser. Gesucht ist der Radius.', 'Durchmesser']] },
          tipp: { x: 'Löse \\(V = \\tfrac{1}{3} \\cdot \\pi r^2 \\cdot h\\) zuerst nach \\(r^2\\) auf.' },
          weg: 'r^2 = \\dfrac{3V}{\\pi h} = \\dfrac{' + fzT(3 * V) + '}{' + h + '\\pi},\\quad r \\approx ' + fx(r, 2) + '\\quad (r \\gt 0)' };
      }),
      /* Kapitel 3 */
      'kegel-mantel': numTyp(['m', 'M', 'O'], { m: 'Mantellinie', M: 'Mantel', O: 'Oberfläche' }, function(){
        var r = zufallG(2, 20) / 2, h = zufallG(2, 20), m = wz(r * r + h * h), M = PI * r * m, O = PI * r * (r + m);
        return { schl: 'kegel:' + r + ',' + h,
          text: 'Ein Kegel hat den Radius ' + cm(r) + ' und die Höhe ' + cm(h) + '. Berechne die Mantellinie, den Mantel und die Oberfläche.' + RUND,
          muster: '\\(m\\): {m} \\(\\text{cm}\\) &nbsp; \\(M \\approx\\) {M} \\(\\text{cm}^2\\) &nbsp; \\(O \\approx\\) {O} \\(\\text{cm}^2\\)', soll: { m: m, M: M, O: O }, dez: { m: 2, M: 2, O: 2 },
          pi: { M: 3.14 * r * m, O: 3.14 * r * (r + m) },
          falsch: { m: [[r + h, 'Radius, Höhe und Mantellinie bilden ein rechtwinkliges Dreieck: Hier gilt der Satz des Pythagoras.', 'Pythagoras']],
                    M: [[PI * r * h, 'In den Mantel gehört die Mantellinie, nicht die Höhe.', 'Mantellinie'], [2 * PI * r * m, 'Der abgerollte Mantel ist ein Sektor, kein Rechteck: Der Faktor \\(2\\) ist zu viel.', 'Sektor'], [PI * r * r * m, 'Im Mantel steht der Radius ohne Quadrat.', 'ohne']],
                    O: [[M, 'Das ist der Mantel. Zur Oberfläche gehört der Grundkreis dazu.', 'Grundkreis'], [M + 2 * PI * r * r, 'Ein Kegel hat nur einen Kreis als Grundfläche: Oben ist die Spitze.', 'Spitze']] },
          tipp: { m: 'Stützdreieck: Radius, Höhe, Mantellinie.', M: 'Der Mantel ist ein Sektor mit dem Radius \\(m\\) und dem Bogen \\(2\\pi r\\).', O: 'Grundkreis plus Mantel.' },
          weg: 'm = \\sqrt{' + fzT(r) + '^2 + ' + h + '^2} ' + erg(m) + ',\\quad M = \\pi \\cdot ' + fzT(r) + ' \\cdot m \\approx ' + fx(M, 2) + ',\\quad O = \\pi \\cdot ' + fzT(r) + ' \\cdot (' + fzT(r) + ' + m) \\approx ' + fx(O, 2) };
      }),
      'sektor': numTyp(['al'], { al: 'Sektorwinkel', r: 'Radius', h: 'Höhe' }, function(){
        var r, m, al, h;
        if (Math.random() < 0.5){
          m = zufallG(4, 24); r = zufallG(1, m - 1); al = 360 * r / m; h = wz(m * m - r * r);
          return { schl: 'sek:' + r + ',' + m,
            text: 'Ein Kegel hat den Radius ' + cm(r) + ' und die Mantellinie ' + cm(m) + '. Sein Mantel wird abgerollt. Wie gross ist der Winkel \\(\\alpha\\) des Sektors?' + RUND,
            muster: '\\(\\alpha\\): {al}\\(^\\circ\\)', soll: { al: al }, dez: { al: 2 },
            falsch: { al: [[180 * r / m, 'Der Sektor ist ein Teil des ganzen Kreises, und der hat \\(360^\\circ\\).', 'ganzen'],
                           [360 * h / m, 'Der Bogen des Sektors ist der Umfang des Grundkreises: Es zählt der Radius, nicht die Höhe.', 'Umfang'],
                           [2 * grad(Math.asin(r / m)), 'Das ist der Öffnungswinkel des Kegels. Gefragt ist der Winkel des abgerollten Mantels.', 'Öffnungswinkel']] },
            tipp: { al: 'Der Bogen des Sektors ist so lang wie der Umfang des Grundkreises.' },
            weg: '\\alpha = \\dfrac{r}{m} \\cdot 360^\\circ = \\dfrac{' + r + '}{' + m + '} \\cdot 360^\\circ ' + erg(al) + '^\\circ' };
        }
        do { m = zufallG(4, 30); al = zufall([60, 72, 90, 108, 120, 135, 144, 150, 180, 198, 216, 225, 240, 252, 270, 288, 300, 324]); r = m * al / 360; } while (!gl(r * 10, Math.round(r * 10)));
        r = rund(r, 1); h = wz(m * m - r * r);
        return { schl: 'sek:' + r + ',' + m, felder: ['r', 'h'],
          text: 'Ein Kreissektor mit dem Radius ' + cm(m) + ' und dem Winkel \\(' + al + '^\\circ\\) wird zu einem Kegelmantel gerollt. Berechne den Radius und die Höhe des Kegels.' + RUND,
          muster: '\\(r\\): {r} \\(\\text{cm}\\) &nbsp; \\(h\\): {h} \\(\\text{cm}\\)', soll: { r: r, h: h }, dez: { r: 2, h: 2 },
          falsch: { r: [[m * al / 180, 'Der Sektor ist ein Teil des ganzen Kreises, und der hat \\(360^\\circ\\).', 'ganzen'],
                        [2 * PI * m * al / 360, 'Das ist die Länge des Bogens. Sie wird zum Umfang des Grundkreises, nicht zu seinem Radius.', 'Umfang'],
                        [m, 'Der Radius des Sektors wird zur Mantellinie des Kegels, nicht zu seinem Radius.', 'Mantellinie']],
                    h: [[m - r, 'Radius, Höhe und Mantellinie bilden ein rechtwinkliges Dreieck: Hier gilt der Satz des Pythagoras.', 'Pythagoras'],
                        [wz(m * m + r * r), 'Die Mantellinie ist die Hypotenuse des Stützdreiecks, die Höhe eine Kathete.', 'Hypotenuse']] },
          tipp: { r: 'Der Bogen des Sektors wird zum Umfang des Grundkreises.', h: 'Stützdreieck: Radius, Höhe, Mantellinie.' },
          weg: 'r = ' + m + ' \\cdot \\dfrac{' + al + '}{360} = ' + fzT(r) + ',\\quad h = \\sqrt{' + m + '^2 - ' + fzT(r) + '^2} ' + erg(h) };
      }),
      'oeffnung': numTyp(['w'], { w: 'Öffnungswinkel' }, function(){
        var r = zufallG(2, 20) / 2, h, m, w;
        if (Math.random() < 0.5){
          h = zufallG(2, 24); w = 2 * grad(Math.atan(r / h));
          return { schl: 'kegel:' + r + ',' + h,
            text: 'Ein Kegel hat den Radius ' + cm(r) + ' und die Höhe ' + cm(h) + '. Wie gross ist sein Öffnungswinkel \\(w\\)? Runde auf zwei Dezimalen.',
            muster: '\\(w \\approx\\) {w}\\(^\\circ\\)', soll: { w: w }, dez: { w: 2 },
            falsch: { w: nur([[w / 2, 'Das ist der Winkel zwischen Achse und Mantellinie, also der halbe Öffnungswinkel.', 'halbe'],
                          [180 - w, 'Der halbe Öffnungswinkel liegt an der Spitze: Ihm gegenüber liegt der Radius.', 'Spitze'],
                          [90 - w / 2, 'Das ist der Winkel am Grundkreis. Der Öffnungswinkel liegt an der Spitze.', 'Grundkreis'],
                          [r < h ? 2 * grad(Math.asin(r / h)) : -99, 'Radius und Höhe sind die beiden Katheten des Stützdreiecks: Dazu passt der Tangens.', 'Tangens']]) },
            tipp: { w: 'Im Stützdreieck liegt an der Spitze der halbe Öffnungswinkel.' },
            weg: '\\tan\\left(\\tfrac{w}{2}\\right) = \\dfrac{' + fzT(r) + '}{' + h + '},\\quad w \\approx ' + fx(w, 2) + '^\\circ' };
        }
        do { m = zufallG(3, 26); } while (m <= r + 0.5); w = 2 * grad(Math.asin(r / m));
        return { schl: 'sek:' + r + ',' + m,
          text: 'Ein Kegel hat den Radius ' + cm(r) + ' und die Mantellinie ' + cm(m) + '. Wie gross ist sein Öffnungswinkel \\(w\\)? Runde auf zwei Dezimalen.',
          muster: '\\(w \\approx\\) {w}\\(^\\circ\\)', soll: { w: w }, dez: { w: 2 },
          falsch: { w: [[w / 2, 'Das ist der Winkel zwischen Achse und Mantellinie, also der halbe Öffnungswinkel.', 'halbe'],
                        [180 - w, 'Der halbe Öffnungswinkel liegt an der Spitze: Ihm gegenüber liegt der Radius.', 'Spitze'],
                        [90 - w / 2, 'Das ist der Winkel am Grundkreis. Der Öffnungswinkel liegt an der Spitze.', 'Grundkreis'],
                        [2 * grad(Math.atan(r / m)), 'Die Mantellinie ist die Hypotenuse des Stützdreiecks: Dazu passt der Sinus.', 'Sinus'],
                        [360 * r / m, 'Das ist der Winkel des abgerollten Mantels. Gefragt ist der Öffnungswinkel an der Spitze des Kegels.', 'abgerollten']] },
          tipp: { w: 'Im Stützdreieck liegt an der Spitze der halbe Öffnungswinkel.' },
          weg: '\\sin\\left(\\tfrac{w}{2}\\right) = \\dfrac{' + fzT(r) + '}{' + m + '},\\quad w \\approx ' + fx(w, 2) + '^\\circ' };
      }),
      /* Kapitel 4 */
      'aehnlich': numTyp(['L', 'O', 'V'], { L: 'Höhe', O: 'Oberfläche', V: 'Volumen' }, function(){
        // Oberfläche passend zum Volumen und zur Höhe: Kein Körper hat weniger Oberfläche als die Kugel gleichen
        // Volumens (O³ ≥ 36π·V²), und Boden und Deckel messen zusammen mindestens 2·V : Höhe.
        var k = zufall([2, 3, 4, 5, 10, 1.5, 2.5, 0.5, 0.2, 0.1]), L = zufallG(4, 40), V = 10 * zufallG(2, 80);
        var O = 10 * Math.ceil(Math.max(1.3 * Math.pow(36 * PI * V * V, 1 / 3), 2.5 * V / L) / 10) + 10 * zufallG(0, 8);
        var wort = 'Körper';
        return { schl: 'aehn:' + [k, L, O, V].join(','), genau: true,
          text: 'Ein ' + wort + ' ist ' + cm(L) + ' hoch, hat die Oberfläche \\(' + O + '\\ \\text{cm}^2\\) und das Volumen \\(' + V + '\\ \\text{cm}^3\\). Ein ähnlicher ' + wort + ' entsteht mit dem Faktor \\(k = ' + fzT(k) + '\\). Berechne seine Höhe, seine Oberfläche und sein Volumen.',
          muster: 'Höhe {L} \\(\\text{cm}\\) &nbsp; \\(O =\\) {O} \\(\\text{cm}^2\\) &nbsp; \\(V =\\) {V} \\(\\text{cm}^3\\)', soll: { L: rund(L * k, 6), O: rund(O * k * k, 6), V: rund(V * k * k * k, 6) }, dez: {},
          falsch: { L: [[L * k * k, 'Längen ändern mit dem Faktor \\(k\\) selbst.', 'selbst']],
                    O: [[O * k, 'Eine Fläche hat zwei Ausdehnungen: Der Faktor wirkt zweimal.', 'zweimal'], [O * k * k * k, 'Eine Fläche hat zwei Ausdehnungen, nicht drei: Der Faktor wirkt zweimal.', 'zweimal']],
                    V: [[V * k, 'Ein Volumen hat drei Ausdehnungen: Der Faktor wirkt dreimal.', 'dreimal'], [V * k * k, 'Ein Volumen hat drei Ausdehnungen, nicht zwei: Der Faktor wirkt dreimal.', 'dreimal']] },
          tipp: { L: 'Längen mal \\(k\\).', O: 'Flächen mal \\(k^2\\).', V: 'Volumen mal \\(k^3\\).' },
          weg: 'k = ' + fzT(k) + ':\\quad ' + L + ' \\cdot k = ' + fzT(L * k, 6) + ',\\quad ' + O + ' \\cdot k^2 = ' + fzT(O * k * k, 6) + ',\\quad ' + V + ' \\cdot k^3 = ' + fzT(V * k * k * k, 6) };
      }),
      'koepfen': numTyp(['Vk', 'Vs'], { Vk: 'Spitze', Vs: 'Stumpf', k: 'Faktor', L: 'Höhe' }, function(){
        if (Math.random() < 0.65){
          var br = zufall([[1, 2], [1, 3], [2, 3], [1, 4], [3, 4], [1, 5], [2, 5], [3, 5], [4, 5]]), p = br[0], q = br[1];
          var H, V; do { H = q * zufallG(2, 6); V = q * q * q * zufallG(1, q === 2 ? 40 : q === 3 ? 16 : 8); } while (V < 0.024 * H * H * H);   // keine Nadeln
          var x = H * p / q, k = p / q;
          var Vk = rund(V * k * k * k, 6), unten = Math.random() < 0.4, wer = zufall(['Ein Kegel', 'Eine Pyramide']);
          return { schl: 'koepf:' + [H, x, V].join(','), genau: true,
            text: wer + ' ist ' + cm(H) + ' hoch und fasst \\(' + fzT(V) + '\\ \\text{cm}^3\\). ' + (wer === 'Ein Kegel' ? 'Er' : 'Sie') + ' wird ' +
              (unten ? 'in der Höhe ' + cm(H - x) + ' über der Grundfläche' : cm(x) + ' unter der Spitze') + ' parallel zur Grundfläche geschnitten. Wie viel fassen die abgeschnittene Spitze und der Stumpf?',
            muster: 'Spitze {Vk} \\(\\text{cm}^3\\) &nbsp; Stumpf {Vs} \\(\\text{cm}^3\\)', soll: { Vk: Vk, Vs: rund(V - Vk, 6) }, dez: {},
            falsch: { Vk: nur([[V * k, 'Ein Volumen hat drei Ausdehnungen: Der Faktor wirkt dreimal.', 'dreimal'], [V * k * k, 'Ein Volumen hat drei Ausdehnungen, nicht zwei: Der Faktor wirkt dreimal.', 'dreimal'],
                           [p * 2 === q ? -99 : V * Math.pow(1 - k, 3), 'Der Faktor \\(k\\) vergleicht die Höhe der abgeschnittenen Spitze mit der ganzen Höhe. Miss von der Spitze aus.', 'Spitze aus'],
                           [V - Vk, 'Das ist der Stumpf. Im ersten Feld steht die abgeschnittene Spitze.', 'ersten']]),
                      Vs: [[Vk, 'Das ist die Spitze. Der Stumpf ist der Rest des ganzen Körpers.', 'Rest'], [V * (1 - k), 'Der Stumpf ist das Ganze minus die Spitze, und die Spitze hat den Anteil \\(k^3\\).', 'Anteil']] },
            tipp: { Vk: 'Die Spitze ist eine Kopie des Ganzen mit \\(k\\) = Höhe der Spitze : ganze Höhe.', Vs: 'Ganzes minus Spitze.' },
            weg: 'k = \\dfrac{' + x + '}{' + H + '} = \\dfrac{' + p + '}{' + q + '},\\quad k^3 \\cdot ' + fzT(V) + ' = ' + fzT(Vk, 6) + ',\\quad ' + fzT(V) + ' - ' + fzT(Vk, 6) + ' = ' + fzT(V - Vk, 6) };
        }
        var kk = zufall([2, 3, 4, 5, 1.5, 2.5]), V1 = zufall([8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 120, 160, 200]), V2 = rund(V1 * kk * kk * kk, 6), L1;
        do { L1 = 2 * zufallG(2, 12); } while (V1 < L1 * L1 * L1 / 48);   // keine Nadeln
        return { schl: 'kV:' + V1 + ',' + V2, felder: ['k', 'L'], genau: true,
          text: 'Zwei ähnliche Pyramiden fassen \\(' + V1 + '\\ \\text{cm}^3\\) und \\(' + fzT(V2, 6) + '\\ \\text{cm}^3\\). Die kleine ist ' + cm(L1) + ' hoch. Bestimme den Faktor \\(k\\), der die kleine in die grosse überführt, und die Höhe der grossen.',
          muster: '\\(k =\\) {k} &nbsp; Höhe {L} \\(\\text{cm}\\)', soll: { k: kk, L: rund(L1 * kk, 6) }, dez: {},
          falsch: { k: [[kk * kk * kk, 'Das ist das Verhältnis der Volumen, also \\(k^3\\). Ein Schritt fehlt noch.', 'Schritt'], [Math.pow(kk, 1.5), 'Volumen gehören zu \\(k^3\\): Gesucht ist die dritte Wurzel, nicht die Quadratwurzel.', 'dritte'], [kk * kk * kk / 3, 'Durch drei teilen ist nicht die Umkehrung von «hoch drei».', 'Umkehrung']],
                    L: [[L1 * kk * kk * kk, 'Die Höhe ist eine Länge: Sie ändert mit \\(k\\), nicht mit \\(k^3\\).', 'Länge']] },
          tipp: { k: 'Das Verhältnis der Volumen ist \\(k^3\\).', L: 'Längen mal \\(k\\).' },
          weg: 'k^3 = \\dfrac{' + fzT(V2, 6) + '}{' + V1 + '} = ' + fzT(kk * kk * kk, 6) + ',\\quad k = ' + fzT(kk) + ',\\quad ' + L1 + ' \\cdot k = ' + fzT(L1 * kk) };
      }),
      /* Kapitel 5 */
      'stumpf-vol': numTyp(['V'], { V: 'Volumen' }, function(){
        var h = zufallG(2, 20), R, r, a1, a2, V;
        if (Math.random() < 0.5){
          R = zufallG(4, 24) / 2; r = zufallG(2, 2 * R - 1) / 2; V = PI * h / 3 * (R * R + R * r + r * r);
          return { schl: 'kst:' + [R, r, h].join(','),
            text: 'Ein Kegelstumpf hat unten den Radius ' + cm(R) + ', oben den Radius ' + cm(r) + ' und die Höhe ' + cm(h) + '. Berechne sein Volumen. Runde auf zwei Dezimalen.',
            muster: '\\(V \\approx\\) {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: 3.14 * h / 3 * (R * R + R * r + r * r) },
            falsch: { V: [[PI * h * (R * R + r * r) / 2, 'Der Mittelwert der beiden Kreisflächen mal die Höhe gibt zu viel: Der Stumpf ist kein Zylinder.', 'Mittelwert'],
                          [PI * h * (R + r) * (R + r) / 4, 'Ein Zylinder mit dem mittleren Radius fasst weniger als der Stumpf.', 'mittleren'],
                          [PI * h * (R * R + R * r + r * r), 'Der Stumpf ist ein Rest eines spitzen Körpers: Der Faktor \\(\\tfrac{1}{3}\\) fehlt.', 'fehlt'],
                          [PI * h / 3 * (R * R + r * r), 'In der Klammer stehen drei Summanden: Das gemischte Glied \\(R \\cdot r\\) ist vergessen.', 'gemischte']] },
            tipp: { V: 'Ganzer Kegel minus Spitze, oder die Formel für den Kegelstumpf.' },
            weg: 'V = \\dfrac{\\pi \\cdot ' + h + '}{3} \\cdot (' + fzT(R) + '^2 + ' + fzT(R) + ' \\cdot ' + fzT(r) + ' + ' + fzT(r) + '^2) \\approx ' + fx(V, 2) };
        }
        a1 = zufallG(4, 20); a2 = zufallG(2, a1 - 1); V = h / 3 * (a1 * a1 + a1 * a2 + a2 * a2);
        return { schl: 'pst:' + [a1, a2, h].join(','),
          text: 'Ein Pyramidenstumpf hat Quadrate als Grundfläche und Deckfläche, mit den Kanten ' + cm(a1) + ' und ' + cm(a2) + '. Er ist ' + cm(h) + ' hoch. Berechne sein Volumen.' + RUND,
          muster: '\\(V\\): {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 },
          falsch: { V: [[h * (a1 * a1 + a2 * a2) / 2, 'Der Mittelwert der beiden Flächen mal die Höhe gibt zu viel: Der Stumpf ist kein Prisma.', 'Mittelwert'],
                        [h * (a1 * a1 + a1 * a2 + a2 * a2), 'Der Stumpf ist ein Rest eines spitzen Körpers: Der Faktor \\(\\tfrac{1}{3}\\) fehlt.', 'fehlt'],
                        [h / 3 * (a1 * a1 + a2 * a2), 'In der Klammer stehen drei Summanden: Das gemischte Glied \\(\\sqrt{G_1 \\cdot G_2}\\) ist vergessen.', 'gemischte']] },
          tipp: { V: 'Ganze Pyramide minus Spitze, oder die Formel für den Pyramidenstumpf.' },
          weg: 'V = \\dfrac{' + h + '}{3} \\cdot (' + a1 * a1 + ' + \\sqrt{' + a1 * a1 + ' \\cdot ' + a2 * a2 + '} + ' + a2 * a2 + ') ' + erg(V) };
      }),
      'stumpf-mantel': numTyp(['m', 'M'], { m: 'Mantellinie', M: 'Mantel' }, function(){
        var R = zufallG(4, 24) / 2, r = zufallG(2, 2 * R - 1) / 2, h = zufallG(2, 20), m = wz(h * h + (R - r) * (R - r)), M = PI * (R + r) * m;
        return { schl: 'kst:' + [R, r, h].join(','),
          text: 'Ein Kegelstumpf hat unten den Radius ' + cm(R) + ', oben den Radius ' + cm(r) + ' und die Höhe ' + cm(h) + '. Berechne seine Mantellinie und seinen Mantel.' + RUND,
          muster: '\\(m\\): {m} \\(\\text{cm}\\) &nbsp; \\(M \\approx\\) {M} \\(\\text{cm}^2\\)', soll: { m: m, M: M }, dez: { m: 2, M: 2 }, pi: { M: 3.14 * (R + r) * m },
          falsch: { m: [[wz(h * h + R * R), 'Im Stützdreieck liegt unten nur das Stück, um das der untere Radius den oberen überragt.', 'überragt'],
                        [wz(h * h + (R + r) * (R + r)), 'Im Stützdreieck liegt unten die Differenz der Radien, nicht ihre Summe.', 'Differenz'],
                        [h + R - r, 'Die drei Strecken bilden ein rechtwinkliges Dreieck: Hier gilt der Satz des Pythagoras.', 'Pythagoras']],
                    M: [[PI * (R + r) * h, 'In den Mantel gehört die Mantellinie, nicht die Höhe.', 'Mantellinie'],
                        [PI * (R - r) * m, 'Im Mantel steht die Summe der Radien, nicht ihre Differenz.', 'Summe'],
                        [2 * PI * (R + r) * m, 'Der Faktor \\(2\\) ist zu viel: Der Mantel ist \\(\\pi\\) mal die Summe der Radien mal die Mantellinie.', 'zu viel']] },
          tipp: { m: 'Stützdreieck: Höhe, Differenz der Radien, Mantellinie.', M: '\\(M = \\pi \\cdot (R + r) \\cdot m\\).' },
          weg: 'm = \\sqrt{' + h + '^2 + ' + fzT(R - r) + '^2} ' + erg(m) + ',\\quad M = \\pi \\cdot ' + fzT(R + r) + ' \\cdot m \\approx ' + fx(M, 2) };
      }),
      'ergaenzung': numTyp(['x', 'H'], { x: 'Höhe der Spitze', H: 'Höhe des ganzen Kegels' }, function(){
        // nur Stümpfe, die man sich vorstellen kann: nicht fast zylindrisch (Spitze meterhoch), nicht scheibenflach, nicht fast spitz
        var R, r, h; do { R = zufallG(3, 20); r = zufallG(1, R - 1); h = zufallG(2, 24); } while (r > 0.8 * R || r < 0.15 * R || h < 0.3 * R);
        var x = h * r / (R - r), H = x + h;
        return { schl: 'kst:' + [R, r, h].join(','),
          text: 'Ein Kegelstumpf hat unten den Radius ' + cm(R) + ', oben den Radius ' + cm(r) + ' und die Höhe ' + cm(h) + '. Er wird zum ganzen Kegel ergänzt. Wie hoch ist die aufgesetzte Spitze, und wie hoch ist der ganze Kegel?' + RUND,
          muster: 'Spitze {x} \\(\\text{cm}\\) &nbsp; ganzer Kegel {H} \\(\\text{cm}\\)', soll: { x: x, H: H }, dez: { x: 2, H: 2 },
          falsch: { x: [[h * r / R, 'Die Spitze ist eine Kopie des ganzen Kegels: Vergleiche ihre Höhe mit der ganzen Höhe, nicht mit der Höhe des Stumpfs.', 'ganzen Höhe'],
                        [H, 'Das ist die Höhe des ganzen Kegels. Die Spitze ist um die Höhe des Stumpfs niedriger.', 'niedriger'],
                        [h * R / r, 'Das Verhältnis der Radien steht verkehrt herum.', 'verkehrt']],
                    H: [[x, 'Das ist nur die Spitze. Für den ganzen Kegel kommt die Höhe des Stumpfs dazu.', 'kommt'],
                        [h * R / r, 'Das Verhältnis der Radien steht verkehrt herum.', 'verkehrt']] },
          tipp: { x: 'Strahlensatz: Höhe der Spitze zu ganzer Höhe wie \\(r\\) zu \\(R\\).', H: 'Spitze plus Stumpf.' },
          weg: '\\dfrac{x}{x + ' + h + '} = \\dfrac{' + r + '}{' + R + '},\\quad x = \\dfrac{' + h + ' \\cdot ' + r + '}{' + (R - r) + '} ' + erg(x) + ',\\quad H = x + ' + h + ' ' + erg(H) };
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
