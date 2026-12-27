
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
       der Themenseite. Jeder Körper hat einen Schlüssel aus Bauart und Massen: «kugel:5» (Radius), «schnitt:5,3»
       (Radius, Abstand der Ebene vom Mittelpunkt), «teil:5,2» (Radius, Höhe der Kappe), «silo:3,8» (Radius, Höhe
       des Zylinders), «rV:1000» (Volumen, Radius gesucht), «aehn:kV,2» … Die Liste steht in
       scripts/lp/kugel/fest.json (seite.py setzt sie hier ein); pruefe_sperre.mjs würfelt je Typ 20 000 Aufgaben
       dagegen. */
    var SPERRE = /*@SPERRE@*/[];
    var GESPERRT = {}; SPERRE.forEach(function(k){ GESPERRT[k] = 1; });
    function gesperrt(A){ return (A.sperr || [A.schl]).some(function(k){ return GESPERRT[k] === 1; }); }
    var SAUBER = true;   // pruefe_sperre.mjs stellt es für die Gegenprobe ab
    window.__lpKU = { sperre: SPERRE };   // Testhaken (pruefe_sperre.mjs)

    /* Typ mit Zahlenfeldern. neu() liefert { schl, sperr, text, muster, felder, soll: {Feld: Zahl}, dez: {Feld: Stellen},
       falsch: {Feld: [[Zahl, Meldung, Stichwort]]}, pi: {Feld: Wert mit 3.14}, tipp: {Feld: Text}, weg }.
       Richtig ist, was auf dez Stellen gerundet stimmt (mehr Stellen sind erlaubt); ganze Zahlen (dez 0) müssen genau
       stimmen. Geprüft wird Feld um Feld; die erste falsche Zahl bekommt ihre Meldung, in dieser Reihenfolge:
       negatives Vorzeichen · benannter Denkfehler (falsch) · richtig, aber zu grob gerundet · mit 3.14 gerechnet ·
       abgeschnitten · knapp daneben · Tipp.
       Eine Rundungsregel für das ganze Leitprogramm: Was nicht aufgeht, wird auf zwei Dezimalen gerundet; was
       aufgeht, wird genau angegeben.
       unsauber(A): Ein Wurf, bei dem ein benannter Denkfehler die richtige Zahl liefert (Kugel mit r = 3:
       4πr² = 4/3 πr³), bei dem er das zu grob gerundete Ergebnis liefert oder bei dem zwei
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
            if (A.soll[f] > 0 && Math.abs(v + A.soll[f]) <= tol(A, f)) return vor + 'Der Betrag stimmt. Aber eine Länge, eine Fläche, ein Volumen oder eine Masse ist nie negativ: Hier zählt nur die positive Lösung.';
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
    /* Wurzel-Fehlwerte können ausserhalb des Bereichs liegen (Wurzel aus einer negativen Zahl): solche fallen weg. */
    function nur(l){ return l.filter(function(q){ return isFinite(q[0]) && q[0] > 1e-9; }); }
    function p3(x){ return x * x * x; }
    /* Radius einer Kugel: ganze Zentimeter, halbe (dann ist der Durchmesser gegeben) oder Zehntel. */
    function kugelR(){
      var w = Math.random();
      if (w < 0.4) return { r: zufallG(1, 20), mitD: false };
      if (w < 0.7) return { r: zufallG(3, 41) / 2, mitD: true };
      return { r: zufallG(11, 99) / 10, mitD: false };
    }
    function geg(k){ return k.mitD ? 'Durchmesser ' + cm(2 * k.r) : 'Radius ' + cm(k.r); }
    var RADD = 'Gegeben ist der Durchmesser. In die Formel gehört der Radius, die Hälfte davon.';
    /* Kugelradius und Abstand der Schnittebene vom Mittelpunkt, die mit dem Schnittkreisradius ein ganzzahliges
       oder halbzahliges rechtwinkliges Dreieck bilden: [r, Abstand, a]. */
    var DREI = [[5, 3, 4], [5, 4, 3], [10, 6, 8], [10, 8, 6], [13, 5, 12], [13, 12, 5], [17, 8, 15], [17, 15, 8], [15, 9, 12], [15, 12, 9], [25, 7, 24], [25, 24, 7],
                [6.5, 2.5, 6], [6.5, 6, 2.5], [7.5, 4.5, 6], [7.5, 6, 4.5], [2.5, 1.5, 2], [2.5, 2, 1.5], [20, 12, 16], [20, 16, 12], [26, 10, 24], [26, 24, 10],
                [8.5, 4, 7.5], [8.5, 7.5, 4], [12.5, 3.5, 12], [12.5, 12, 3.5], [14.5, 10, 10.5], [14.5, 10.5, 10]];

    var TYPEN = {
      /* Kapitel 1 */
      'kugel-vol': numTyp(['V'], { V: 'Volumen' }, function(){
        var k = kugelR(), r = k.r, V = 4 / 3 * PI * p3(r);
        return { schl: 'kugel:' + r,
          text: 'Eine Kugel hat den ' + geg(k) + '. Berechne das Volumen. Runde auf zwei Dezimalen.',
          muster: '\\(V \\approx\\) {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: 4 / 3 * 3.14 * p3(r) },
          falsch: { V: [[4 * PI * r * r, 'Das ist die Oberfläche \\(4\\pi r^2\\). Das Volumen ist \\(\\tfrac{4}{3}\\pi r^3\\).', 'Oberfläche'],
                        [PI * p3(r), 'Der Faktor \\(\\tfrac{4}{3}\\) fehlt.', 'Faktor'],
                        [4 / 3 * PI * r * r, 'Beim Volumen steht der Radius hoch drei: \\(\\tfrac{4}{3}\\pi r^3\\).', 'hoch drei'],
                        k.mitD ? [8 * V, RADD, 'Radius'] : [V / 8, 'Gegeben ist schon der Radius. Er wird nicht halbiert.', 'halbiert']] },
          tipp: { V: '\\(V = \\tfrac{4}{3}\\pi r^3\\).' },
          weg: (k.mitD ? 'r = ' + fzT(r) + ',\\quad ' : '') + 'V = \\tfrac{4}{3}\\pi \\cdot ' + fzT(r) + '^3 \\approx ' + fx(V, 2) };
      }),
      'schnitt': numTyp(['a', 'A'], { a: 'Radius des Schnittkreises', A: 'Schnittfläche' }, function(){
        var r, d, a, glatt = Math.random() < 0.55, t;
        if (glatt){ t = zufall(DREI); r = t[0]; d = t[1]; a = t[2]; }
        else { do { r = zufallG(3, 18); d = zufallG(1, r - 1); a = Math.sqrt(r * r - d * d); } while (gl(a, rund(a, 2))); }
        var q = r * r - d * d, A = PI * q;
        return { schl: 'schnitt:' + r + ',' + d,
          text: 'Eine Kugel mit dem Radius ' + cm(r) + ' wird im Abstand ' + cm(d) + ' vom Mittelpunkt eben durchgeschnitten. Berechne den Radius \\(a\\) des Schnittkreises und die Schnittfläche. Runde auf zwei Dezimalen, was nicht aufgeht.',
          muster: '\\(a ' + (glatt ? '=' : '\\approx') + '\\) {a} \\(\\text{cm}\\) &nbsp; \\(A \\approx\\) {A} \\(\\text{cm}^2\\)', soll: { a: a, A: A }, dez: { a: 2, A: 2 }, pi: { A: 3.14 * q },
          falsch: { a: nur([[r - d, 'Radius, Abstand und \\(a\\) bilden ein rechtwinkliges Dreieck: Rechne mit Pythagoras, nicht mit der Differenz.', 'Pythagoras'],
                            [Math.sqrt(r * r + d * d), 'Der Kugelradius ist die Hypotenuse: \\(a^2 = r^2 - d^2\\).', 'Hypotenuse'],
                            [q, 'Das ist \\(a^2\\). Zieh noch die Wurzel.', 'Wurzel']]),
                    A: [[2 * PI * a, 'Das ist der Umfang des Schnittkreises. Seine Fläche ist \\(\\pi a^2\\).', 'Umfang'],
                        [PI * r * r, 'Das ist die Fläche eines Grosskreises. Der Schnittkreis hat den Radius \\(a\\).', 'Grosskreis'],
                        [PI * d * d, 'Das ist ein Kreis mit dem Abstand als Radius. Der Schnittkreis hat den Radius \\(a\\).', 'Abstand']]
                       .concat(glatt ? [] : [[PI * rund(a, 2) * rund(a, 2), 'Fast: Du hast mit dem gerundeten Radius weitergerechnet. Nimm den ungerundeten Wert: \\(A = \\pi \\cdot (r^2 - d^2)\\).', 'ungerundeten']]) },
          tipp: { a: '\\(a = \\sqrt{r^2 - d^2}\\).', A: '\\(A = \\pi a^2 = \\pi \\cdot (r^2 - d^2)\\).' },
          weg: 'a = \\sqrt{' + fzT(r) + '^2 - ' + fzT(d) + '^2} = \\sqrt{' + fzT(q, 4) + '} ' + (glatt ? '= ' + fzT(a) : '\\approx ' + fx(a, 2)) + ',\\quad A = ' + fzT(q, 4) + '\\pi \\approx ' + fx(A, 2) };
      }),
      'archimedes': numTyp(['Z', 'F'], { Z: 'Zylinder', F: 'freier Raum' }, function(){
        var k = kugelR(), r = k.r, Z = 2 * PI * p3(r), F = Z / 3;
        return { schl: 'arch:' + r, sperr: ['arch:' + r, 'kugel:' + r],
          text: 'Eine Kugel mit dem ' + geg(k) + ' steckt im engsten Zylinder, der sie umschliesst. Berechne das Volumen des Zylinders und den Raum, der neben der Kugel frei bleibt. Runde je auf zwei Dezimalen.',
          muster: 'Zylinder \\(\\approx\\) {Z} \\(\\text{cm}^3\\) &nbsp; frei \\(\\approx\\) {F} \\(\\text{cm}^3\\)', soll: { Z: Z, F: F }, dez: { Z: 2, F: 2 }, pi: { Z: 2 * 3.14 * p3(r), F: 2 / 3 * 3.14 * p3(r) },
          falsch: { Z: [[PI * p3(r), 'Der Zylinder ist so hoch wie die Kugel: \\(h = 2r\\), nicht \\(r\\).', 'so hoch'],
                        [4 / 3 * PI * p3(r), 'Das ist die Kugel. Der Zylinder hat \\(V = \\pi r^2 \\cdot 2r\\).', 'Kugel']].concat(k.mitD ? [[8 * Z, RADD, 'Radius']] : []),
                    F: [[4 / 3 * PI * p3(r), 'Das ist die Kugel selbst. Frei bleibt: Zylinder minus Kugel.', 'minus'],
                        [Z, 'Das ist der ganze Zylinder. Zieh die Kugel ab.', 'Zieh'],
                        [PI * p3(r) / 3, 'Die Kugel füllt zwei Drittel des Zylinders mit der Höhe \\(2r\\); frei bleibt ein Drittel von \\(2\\pi r^3\\).', 'Drittel']] },
          tipp: { Z: 'Der engste Zylinder hat den Radius \\(r\\) und die Höhe \\(2r\\): \\(V = 2\\pi r^3\\).', F: 'Zylinder minus Kugel: \\(2\\pi r^3 - \\tfrac{4}{3}\\pi r^3 = \\tfrac{2}{3}\\pi r^3\\).' },
          weg: (k.mitD ? 'r = ' + fzT(r) + ',\\quad ' : '') + 'V_Z = \\pi \\cdot ' + fzT(r) + '^2 \\cdot ' + fzT(2 * r) + ' \\approx ' + fx(Z, 2) + ',\\quad V_Z - \\tfrac{4}{3}\\pi \\cdot ' + fzT(r) + '^3 \\approx ' + fx(F, 2) };
      }),
      /* Kapitel 2 */
      'kugel-ober': numTyp(['O'], { O: 'Fläche' }, function(){
        var art = zufall(['kugel', 'kugel', 'kugel', 'halbg', 'halbm']), k = kugelR(), r = k.r, O;
        if (art === 'kugel'){ O = 4 * PI * r * r;
          return { schl: 'kugel:' + r, namen: { O: 'Oberfläche' },
            text: 'Eine Kugel hat den ' + geg(k) + '. Berechne die Oberfläche. Runde auf zwei Dezimalen.',
            muster: '\\(O \\approx\\) {O} \\(\\text{cm}^2\\)', soll: { O: O }, dez: { O: 2 }, pi: { O: 4 * 3.14 * r * r },
            falsch: { O: [[PI * r * r, 'Das ist ein Grosskreis. Die Kugeloberfläche ist viermal so gross.', 'viermal'],
                          [4 / 3 * PI * p3(r), 'Das ist das Volumen \\(\\tfrac{4}{3}\\pi r^3\\). Die Oberfläche ist \\(4\\pi r^2\\).', 'Volumen'],
                          [4 * PI * r, 'Der Radius steht im Quadrat: \\(4\\pi r^2\\).', 'Quadrat']].concat(k.mitD ? [[16 * PI * r * r, RADD, 'Radius']] : []) },
            tipp: { O: '\\(O = 4\\pi r^2\\).' },
            weg: (k.mitD ? 'r = ' + fzT(r) + ',\\quad ' : '') + 'O = 4\\pi \\cdot ' + fzT(r) + '^2 = ' + fzT(4 * r * r, 4) + '\\pi \\approx ' + fx(O, 2) }; }
        if (art === 'halbg'){ O = 2 * PI * r * r;
          return { schl: 'halb:' + r, namen: { O: 'gewölbte Fläche' },
            text: 'Eine Kuppel hat die Form einer Halbkugel mit dem ' + (k.mitD ? 'Durchmesser ' + ein(2 * r, '\\text{m}') : 'Radius ' + ein(r, '\\text{m}')) + '. Wie gross ist ihre gewölbte Fläche (ohne Boden)? Runde auf zwei Dezimalen.',
            muster: '\\(A \\approx\\) {O} \\(\\text{m}^2\\)', soll: { O: O }, dez: { O: 2 }, pi: { O: 2 * 3.14 * r * r },
            falsch: { O: [[4 * PI * r * r, 'Das ist die ganze Kugel. Die Halbkugel hat die Hälfte davon.', 'Hälfte'],
                          [3 * PI * r * r, 'Der Boden gehört hier nicht dazu: nur die gewölbte Fläche.', 'Boden'],
                          [2 / 3 * PI * p3(r), 'Das ist das Volumen der Halbkugel. Gefragt ist eine Fläche.', 'Volumen'],
                          [PI * r * r, 'Das ist der Grundkreis. Die gewölbte Fläche ist doppelt so gross.', 'Grundkreis']].concat(k.mitD ? [[8 * PI * r * r, RADD, 'Radius']] : []) },
            tipp: { O: 'Die halbe Kugeloberfläche: \\(2\\pi r^2\\).' },
            weg: (k.mitD ? 'r = ' + fzT(r) + ',\\quad ' : '') + 'A = \\tfrac{1}{2} \\cdot 4\\pi \\cdot ' + fzT(r) + '^2 = ' + fzT(2 * r * r, 4) + '\\pi \\approx ' + fx(O, 2) }; }
        O = 3 * PI * r * r;
        return { schl: 'halb:' + r, namen: { O: 'Oberfläche' },
          text: 'Eine massive Halbkugel aus Holz hat den ' + geg(k) + '. Berechne ihre ganze Oberfläche. Runde auf zwei Dezimalen.',
          muster: '\\(O \\approx\\) {O} \\(\\text{cm}^2\\)', soll: { O: O }, dez: { O: 2 }, pi: { O: 3 * 3.14 * r * r },
          falsch: { O: [[2 * PI * r * r, 'Das ist erst die gewölbte Fläche. Die ebene Kreisfläche gehört beim massiven Körper dazu.', 'Kreisfläche'],
                        [4 * PI * r * r, 'Das ist die ganze Kugel. Die Halbkugel hat die halbe Kugelfläche und einen Kreis: \\(2\\pi r^2 + \\pi r^2\\).', 'ganze'],
                        [2 / 3 * PI * p3(r), 'Das ist das Volumen der Halbkugel. Gefragt ist die Oberfläche.', 'Volumen']].concat(k.mitD ? [[12 * PI * r * r, RADD, 'Radius']] : []) },
          tipp: { O: 'Halbe Kugelfläche und ein Kreis: \\(2\\pi r^2 + \\pi r^2 = 3\\pi r^2\\).' },
          weg: (k.mitD ? 'r = ' + fzT(r) + ',\\quad ' : '') + 'O = 2\\pi \\cdot ' + fzT(r) + '^2 + \\pi \\cdot ' + fzT(r) + '^2 = ' + fzT(3 * r * r, 4) + '\\pi \\approx ' + fx(O, 2) };
      }),
      'radius-aus': numTyp(['r'], { r: 'Radius' }, function(){
        var art = zufall(['V', 'V', 'L', 'O', 'O']), V, O, L, r;
        if (art === 'O'){ O = 10 * zufallG(3, 200); r = Math.sqrt(O / (4 * PI));
          return { schl: 'rO:' + O,
            text: 'Eine Kugel hat die Oberfläche \\(' + fzT(O) + '\\ \\text{cm}^2\\). Wie gross ist ihr Radius? Runde auf zwei Dezimalen.',
            muster: '\\(r \\approx\\) {r} \\(\\text{cm}\\)', soll: { r: r }, dez: { r: 2 }, pi: { r: Math.sqrt(O / (4 * 3.14)) },
            falsch: { r: [[O / (4 * PI), 'Das ist \\(r^2\\). Zieh noch die Wurzel.', 'Wurzel'],
                          [Math.sqrt(O / PI), 'Die Oberfläche besteht aus vier Grosskreisen: Teile durch \\(4\\pi\\), nicht nur durch \\(\\pi\\).', 'vier'],
                          [Math.sqrt(O / 4), 'Im Nenner fehlt \\(\\pi\\): \\(r^2 = \\dfrac{O}{4\\pi}\\).', 'Nenner'],
                          [Math.cbrt(O / (4 * PI)), 'Hier steht \\(r\\) im Quadrat: Es braucht die Quadratwurzel, nicht die dritte Wurzel.', 'Quadratwurzel']] },
            tipp: { r: 'Löse \\(O = 4\\pi r^2\\) nach \\(r^2\\) auf und zieh die Wurzel.' },
            weg: 'r = \\sqrt{\\dfrac{O}{4\\pi}} = \\sqrt{\\dfrac{' + fzT(O) + '}{4\\pi}} \\approx ' + fx(r, 2) + '\\quad (r \\gt 0)' }; }
        if (art === 'L'){ L = zufallG(1, 60) / 2; V = L * 1000; } else V = 10 * zufallG(5, 400);
        r = Math.cbrt(3 * V / (4 * PI));
        return { schl: 'rV:' + V,
          text: (art === 'L' ? 'Ein kugelförmiger Glasballon soll \\(' + fzT(L) + '\\ \\text{L}\\) fassen. Wie gross ist sein Innenradius in Zentimetern?' : 'Eine Kugel hat das Volumen \\(' + fzT(V) + '\\ \\text{cm}^3\\). Wie gross ist ihr Radius?') + ' Runde auf zwei Dezimalen.',
          muster: '\\(r \\approx\\) {r} \\(\\text{cm}\\)', soll: { r: r }, dez: { r: 2 }, pi: { r: Math.cbrt(3 * V / (4 * 3.14)) },
          falsch: { r: [[3 * V / (4 * PI), 'Das ist \\(r^3\\). Zieh noch die dritte Wurzel.', 'dritte Wurzel'],
                        [Math.sqrt(3 * V / (4 * PI)), 'Hier steht \\(r\\) hoch drei: Es braucht die dritte Wurzel, nicht die Quadratwurzel.', 'dritte Wurzel'],
                        [Math.cbrt(3 * V / 4), 'Im Nenner fehlt \\(\\pi\\): \\(r^3 = \\dfrac{3V}{4\\pi}\\).', 'Nenner'],
                        [Math.cbrt(4 * V / (3 * PI)), 'Der Bruch steht verkehrt: Aus \\(V = \\tfrac{4}{3}\\pi r^3\\) folgt \\(r^3 = \\dfrac{3V}{4\\pi}\\).', 'verkehrt'],
                        [2 * r, 'Das ist der Durchmesser. Gesucht ist der Radius.', 'Durchmesser']].concat(art === 'L' ? [[Math.cbrt(3 * L / (4 * PI)), 'Rechne die Liter zuerst in \\(\\text{cm}^3\\) um: \\(1\\ \\text{L} = 1000\\ \\text{cm}^3\\).', '1000']] : []) },
          tipp: { r: 'Löse \\(V = \\tfrac{4}{3}\\pi r^3\\) nach \\(r^3\\) auf und zieh die dritte Wurzel.' },
          weg: (art === 'L' ? 'V = ' + fzT(V) + '\\ \\text{cm}^3,\\quad ' : '') + 'r = \\sqrt[3]{\\dfrac{3V}{4\\pi}} = \\sqrt[3]{\\dfrac{3 \\cdot ' + fzT(V) + '}{4\\pi}} \\approx ' + fx(r, 2) };
      }),
      /* Kapitel 3 */
      'kappe': numTyp(['a', 'A'], { a: 'Radius des Schnittkreises', A: 'Kappe' }, function(){
        var r, h, q, a;
        do { r = zufallG(4, 30) / 2; h = zufallG(1, 4 * r - 1) / 2; } while (h === r);
        q = h * (2 * r - h); a = Math.sqrt(q);
        var glatt = gl(a, rund(a, 2)), A = 2 * PI * r * h;
        return { schl: 'teil:' + r + ',' + h,
          text: 'Eine Ebene schneidet von einer Kugel mit dem Radius ' + cm(r) + ' ein Kugelsegment der Höhe ' + cm(h) + ' ab. Berechne den Radius \\(a\\) des Schnittkreises und die Fläche der Kugelkappe (der gewölbten Fläche des Segments). Runde auf zwei Dezimalen, was nicht aufgeht.',
          muster: '\\(a ' + (glatt ? '=' : '\\approx') + '\\) {a} \\(\\text{cm}\\) &nbsp; Kappe \\(\\approx\\) {A} \\(\\text{cm}^2\\)', soll: { a: a, A: A }, dez: { a: 2, A: 2 }, pi: { A: 2 * 3.14 * r * h },
          falsch: { a: nur([[Math.sqrt(r * r - h * h), 'Die Höhe \\(h\\) misst vom Pol aus. Im Hilfsdreieck ist die Kathete \\(r - h\\), nicht \\(h\\).', 'Pol'],
                            [Math.abs(r - h), 'Das ist der Abstand der Schnittebene vom Mittelpunkt. Der Schnittkreisradius ist die andere Kathete.', 'andere'],
                            [q, 'Das ist \\(a^2\\). Zieh noch die Wurzel.', 'Wurzel']]),
                    A: [[PI * q, 'Das ist der ebene Schnittkreis. Die Kappe ist gewölbt: \\(A = 2\\pi r h\\).', 'gewölbt'],
                        [2 * PI * a * h, 'In die Formel gehört der Kugelradius \\(r\\), nicht der Schnittkreisradius \\(a\\).', 'Kugelradius'],
                        [PI * r * h, 'Der Faktor \\(2\\) fehlt: \\(A = 2\\pi r h\\).', 'Faktor'],
                        [PI * h * h * (3 * r - h) / 3, 'Das ist das Volumen des Segments. Gefragt ist die Fläche der Kappe.', 'Volumen']] },
          tipp: { a: 'Hilfsdreieck mit den Katheten \\(r - h\\) und \\(a\\) und der Hypotenuse \\(r\\): \\(a = \\sqrt{r^2 - (r - h)^2}\\).', A: '\\(A = 2\\pi r h\\).' },
          weg: 'a = \\sqrt{' + fzT(r) + '^2 - ' + fzT(Math.abs(r - h)) + '^2} = \\sqrt{' + fzT(q, 4) + '} ' + (glatt ? '= ' + fzT(a) : '\\approx ' + fx(a, 2)) + ',\\quad A = 2\\pi \\cdot ' + fzT(r) + ' \\cdot ' + fzT(h) + ' = ' + fzT(2 * r * h, 4) + '\\pi \\approx ' + fx(A, 2) };
      }),
      'segment': numTyp(['S', 'K'], { S: 'Segment', K: 'Sektor' }, function(){
        var art = zufall(['beide', 'beide', 'schale', 'tank']), r, h;
        do { r = zufallG(4, 30) / 2; h = zufallG(1, (art === 'tank' ? 4 : 2) * r - 1) / 2; } while (h === r);
        var S = PI * h * h * (3 * r - h) / 3, K = 2 * PI * r * r * h / 3;
        var fS = nur([[3 * S, 'Der Faktor \\(\\tfrac{1}{3}\\) fehlt: \\(V = \\tfrac{1}{3}\\pi h^2 (3r - h)\\).', 'Faktor'],
                      [PI * h * h * (3 * h - r) / 3, 'In der Klammer steht \\(3r - h\\), nicht \\(3h - r\\).', 'Klammer'],
                      [K, 'Das ist der Kugelsektor. Das Segment ist nur der «Deckel» ohne den Kegel.', 'Deckel'],
                      [PI * h * (2 * r - h) * h, 'Das wäre ein Zylinder über dem Schnittkreis. Das Segment ist gewölbt: \\(V = \\tfrac{1}{3}\\pi h^2 (3r - h)\\).', 'Zylinder']]);
        if (art === 'beide') return { schl: 'teil:' + r + ',' + h,
          text: 'Eine Kugel hat den Radius ' + cm(r) + '. Ein Kugelsegment hat die Höhe ' + cm(h) + '. Berechne das Volumen des Segments und das Volumen des Kugelsektors dazu. Runde je auf zwei Dezimalen.',
          muster: 'Segment \\(\\approx\\) {S} \\(\\text{cm}^3\\) &nbsp; Sektor \\(\\approx\\) {K} \\(\\text{cm}^3\\)', soll: { S: S, K: K }, dez: { S: 2, K: 2 },
          pi: { S: 3.14 * h * h * (3 * r - h) / 3, K: 2 * 3.14 * r * r * h / 3 },
          falsch: { S: fS,
                    K: [[3 * K, 'Der Faktor \\(\\tfrac{2}{3}\\) stimmt nicht: \\(V = \\tfrac{2}{3}\\pi r^2 h\\).', 'Faktor'],
                        [2 * PI * r * h * h / 3, 'Im Quadrat steht der Kugelradius \\(r\\), nicht die Höhe \\(h\\).', 'Quadrat'],
                        [S, 'Das ist das Segment. Zum Sektor gehört noch der Kegel bis zum Mittelpunkt.', 'Kegel'],
                        [K / 2, 'Der Faktor ist \\(\\tfrac{2}{3}\\), nicht \\(\\tfrac{1}{3}\\).', 'Faktor']] },
          tipp: { S: '\\(V = \\tfrac{1}{3}\\pi h^2 (3r - h)\\).', K: '\\(V = \\tfrac{2}{3}\\pi r^2 h\\).' },
          weg: 'V_{Seg} = \\tfrac{1}{3}\\pi \\cdot ' + fzT(h) + '^2 \\cdot (3 \\cdot ' + fzT(r) + ' - ' + fzT(h) + ') \\approx ' + fx(S, 2) + ',\\quad V_{Sek} = \\tfrac{2}{3}\\pi \\cdot ' + fzT(r) + '^2 \\cdot ' + fzT(h) + ' \\approx ' + fx(K, 2) };
        var tank = art === 'tank', e = tank ? '\\text{dm}' : '\\text{cm}';
        return { schl: 'teil:' + r + ',' + h, felder: ['S'], namen: { S: 'Volumen' },
          text: (tank ? 'Ein kugelförmiger Tank hat den Innenradius ' + ein(r, e) + '. Die Flüssigkeit steht an der tiefsten Stelle ' + ein(h, e) + ' hoch. Wie viele Liter sind im Tank?'
                      : 'Eine Schale hat die Form eines Kugelsegments: Der Kugelradius ist ' + ein(r, e) + ', die Schale ist ' + ein(h, e) + ' tief. Wie viel fasst sie?') + ' Runde auf zwei Dezimalen.',
          muster: '\\(V \\approx\\) {S} \\(' + (tank ? '\\text{L}' : '\\text{cm}^3') + '\\)', soll: { S: S }, dez: { S: 2 }, pi: { S: 3.14 * h * h * (3 * r - h) / 3 },
          falsch: { S: fS.concat([[4 / 3 * PI * p3(r), 'Das ist die ganze Kugel. Gefragt ist nur das Segment der Höhe \\(h\\).', 'ganze'], [2 * PI * r * h, 'Das ist die Fläche der Kappe. Gefragt ist ein Volumen.', 'Fläche']]) },
          tipp: { S: (tank ? 'Die Flüssigkeit füllt ein Kugelsegment; \\(1\\ \\text{dm}^3 = 1\\ \\text{L}\\). ' : '') + '\\(V = \\tfrac{1}{3}\\pi h^2 (3r - h)\\).' },
          weg: 'V = \\tfrac{1}{3}\\pi \\cdot ' + fzT(h) + '^2 \\cdot (3 \\cdot ' + fzT(r) + ' - ' + fzT(h) + ') = ' + fzT(h * h * (3 * r - h), 4) + ' \\cdot \\tfrac{\\pi}{3} \\approx ' + fx(S, 2) };
      }),
      /* Kapitel 4 */
      'zusammen-v': numTyp(['V'], { V: 'Volumen' }, function(){
        var art = zufall(['silo', 'kapsel', 'tuete', 'hohl', 'mulde']), r, h, V, a, R, w, L, mitL;
        if (art === 'silo'){ r = zufallG(3, 16) / 2; h = zufallG(3, 20); V = PI * r * r * h + 2 / 3 * PI * p3(r);
          return { schl: 'silo:' + r + ',' + h,
            text: 'Ein Silo besteht aus einem Zylinder (Radius ' + ein(r, '\\text{m}') + ', Höhe ' + ein(h, '\\text{m}') + ') und einer Halbkugel als Dach. Berechne das Volumen. Runde auf zwei Dezimalen.',
            muster: '\\(V \\approx\\) {V} \\(\\text{m}^3\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: 3.14 * r * r * h + 2 / 3 * 3.14 * p3(r) },
            falsch: { V: [[PI * r * r * h + 4 / 3 * PI * p3(r), 'Das Dach ist eine Halbkugel, nicht eine ganze Kugel: \\(\\tfrac{2}{3}\\pi r^3\\).', 'Halbkugel'],
                          [PI * r * r * h, 'Das ist erst der Zylinder. Das Dach kommt dazu.', 'Dach'],
                          [PI * r * r * h + 2 * PI * r * r, 'Beim Dach hast du die Fläche \\(2\\pi r^2\\) genommen. Sein Volumen ist \\(\\tfrac{2}{3}\\pi r^3\\).', 'Volumen'],
                          [2 / 3 * PI * p3(r), 'Das ist erst die Halbkugel. Der Zylinder kommt dazu.', 'Zylinder']] },
            tipp: { V: 'Zerlege: Zylinder plus Halbkugel, \\(\\pi r^2 h + \\tfrac{2}{3}\\pi r^3\\).' },
            weg: 'V = \\pi \\cdot ' + fzT(r) + '^2 \\cdot ' + h + ' + \\tfrac{2}{3}\\pi \\cdot ' + fzT(r) + '^3 \\approx ' + fx(PI * r * r * h, 2) + ' + ' + fx(2 / 3 * PI * p3(r), 2) + ' \\approx ' + fx(V, 2) }; }
        if (art === 'kapsel'){ r = zufallG(2, 12) / 2; h = zufallG(2, 24); L = h + 2 * r; mitL = Math.random() < 0.5; V = PI * r * r * h + 4 / 3 * PI * p3(r);
          return { schl: 'kapsel:' + r + ',' + h,
            text: 'Ein Tank hat die Form eines Zylinders mit je einer Halbkugel an beiden Enden. Der Radius ist ' + ein(r, '\\text{dm}') + ', ' + (mitL ? 'die ganze Länge des Tanks ' + ein(L, '\\text{dm}') : 'der Zylinder ist ' + ein(h, '\\text{dm}') + ' lang') + '. Wie viele Liter fasst der Tank? Runde auf zwei Dezimalen.',
            muster: '\\(V \\approx\\) {V} \\(\\text{L}\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: 3.14 * r * r * h + 4 / 3 * 3.14 * p3(r) },
            falsch: { V: [[PI * r * r * h + 2 / 3 * PI * p3(r), 'Es sind zwei Halbkugeln: zusammen eine ganze Kugel.', 'zwei'],
                          [PI * r * r * h, 'Das ist erst der Zylinder. Die zwei Halbkugeln kommen dazu.', 'Halbkugeln']]
                         .concat(mitL ? [[PI * r * r * L + 4 / 3 * PI * p3(r), 'Die Halbkugeln brauchen \\(2r\\) der ganzen Länge: Der Zylinder ist kürzer.', 'kürzer'], [PI * r * r * L, 'Die Enden sind gerundet: Zylinder der Länge \\(' + fzT(h) + '\\) plus eine Kugel.', 'gerundet']] : []) },
            tipp: { V: (mitL ? 'Länge des Zylinders: ganze Länge minus \\(2r\\). ' : '') + 'Zylinder plus ganze Kugel: \\(\\pi r^2 h + \\tfrac{4}{3}\\pi r^3\\); \\(1\\ \\text{dm}^3 = 1\\ \\text{L}\\).' },
            weg: (mitL ? 'h = ' + fzT(L) + ' - 2 \\cdot ' + fzT(r) + ' = ' + fzT(h) + ',\\quad ' : '') + 'V = \\pi \\cdot ' + fzT(r) + '^2 \\cdot ' + fzT(h) + ' + \\tfrac{4}{3}\\pi \\cdot ' + fzT(r) + '^3 \\approx ' + fx(V, 2) }; }
        if (art === 'tuete'){ r = zufallG(4, 12) / 2; h = zufallG(6, 20); V = PI * r * r * h / 3 + 2 / 3 * PI * p3(r);
          return { schl: 'tuete:' + r + ',' + h,
            text: 'Ein Körper besteht aus einem Kegel (Radius ' + cm(r) + ', Höhe ' + cm(h) + ') und einer Halbkugel mit demselben Radius, die auf der Grundfläche des Kegels sitzt. Berechne das Volumen. Runde auf zwei Dezimalen.',
            muster: '\\(V \\approx\\) {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: 3.14 * r * r * h / 3 + 2 / 3 * 3.14 * p3(r) },
            falsch: { V: [[PI * r * r * h + 2 / 3 * PI * p3(r), 'Beim Kegel fehlt der Faktor \\(\\tfrac{1}{3}\\): \\(V = \\tfrac{1}{3}\\pi r^2 h\\).', 'Kegel'],
                          [PI * r * r * h / 3 + 4 / 3 * PI * p3(r), 'Auf dem Kegel sitzt eine Halbkugel, nicht eine ganze Kugel: \\(\\tfrac{2}{3}\\pi r^3\\).', 'Halbkugel'],
                          [PI * r * r * h / 3, 'Das ist erst der Kegel. Die Halbkugel kommt dazu.', 'Halbkugel']] },
            tipp: { V: 'Kegel plus Halbkugel: \\(\\tfrac{1}{3}\\pi r^2 h + \\tfrac{2}{3}\\pi r^3\\).' },
            weg: 'V = \\tfrac{1}{3}\\pi \\cdot ' + fzT(r) + '^2 \\cdot ' + h + ' + \\tfrac{2}{3}\\pi \\cdot ' + fzT(r) + '^3 \\approx ' + fx(PI * r * r * h / 3, 2) + ' + ' + fx(2 / 3 * PI * p3(r), 2) + ' \\approx ' + fx(V, 2) }; }
        if (art === 'hohl'){ R = zufallG(4, 30) / 2; w = zufallG(1, Math.min(2 * R - 1, 8)) / 2; r = R - w; V = 4 / 3 * PI * (p3(R) - p3(r));
          return { schl: 'hohl:' + R + ',' + r,
            text: 'Eine Hohlkugel hat den Aussenradius ' + cm(R) + ' und die Wandstärke ' + cm(w) + '. Wie viel Material steckt in der Wand? Runde auf zwei Dezimalen.',
            muster: '\\(V \\approx\\) {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: 4 / 3 * 3.14 * (p3(R) - p3(r)) },
            falsch: { V: [[4 / 3 * PI * p3(w), 'Gerechnet wird die Differenz der dritten Potenzen, nicht die dritte Potenz der Differenz: \\(\\tfrac{4}{3}\\pi (R^3 - r^3)\\).', 'Potenzen'],
                          [4 / 3 * PI * p3(R), 'Das ist die volle Kugel. Der Hohlraum wird abgezogen.', 'Hohlraum'],
                          [4 / 3 * PI * (p3(R) - p3(w)), 'Der Innenradius ist \\(' + fzT(R) + ' - ' + fzT(w) + ' = ' + fzT(r) + '\\), nicht die Wandstärke.', 'Innenradius'],
                          [4 / 3 * PI * p3(r), 'Das ist der Hohlraum. Gefragt ist die Wand: äussere Kugel minus Hohlraum.', 'Wand']] },
            tipp: { V: 'Äussere Kugel minus Hohlraum: \\(\\tfrac{4}{3}\\pi (R^3 - r^3)\\) mit \\(r = R - \\) Wandstärke.' },
            weg: 'r = ' + fzT(r) + ',\\quad V = \\tfrac{4}{3}\\pi \\cdot (' + fzT(R) + '^3 - ' + fzT(r) + '^3) \\approx ' + fx(V, 2) }; }
        a = zufallG(4, 20); r = zufallG(2, a - 1) / 2; V = p3(a) - 2 / 3 * PI * p3(r);
        return { schl: 'mulde:' + a + ',' + r,
          text: 'Aus einem Würfel mit der Kante ' + cm(a) + ' wird oben eine Mulde in der Form einer Halbkugel mit dem Radius ' + cm(r) + ' ausgefräst. Berechne das Volumen des Werkstücks. Runde auf zwei Dezimalen.',
          muster: '\\(V \\approx\\) {V} \\(\\text{cm}^3\\)', soll: { V: V }, dez: { V: 2 }, pi: { V: p3(a) - 2 / 3 * 3.14 * p3(r) },
          falsch: { V: nur([[p3(a) - 4 / 3 * PI * p3(r), 'Die Mulde ist eine Halbkugel, nicht eine ganze Kugel: \\(\\tfrac{2}{3}\\pi r^3\\).', 'Halbkugel'],
                            [p3(a) + 2 / 3 * PI * p3(r), 'Die Mulde wird abgezogen, nicht dazugezählt.', 'abgezogen'],
                            [p3(a), 'Das ist der Würfel ohne Mulde. Zieh die Halbkugel ab.', 'Zieh'],
                            [2 / 3 * PI * p3(r), 'Das ist das Volumen der Mulde. Gefragt ist, was vom Würfel bleibt.', 'bleibt']]) },
          tipp: { V: 'Würfel minus Halbkugel: \\(a^3 - \\tfrac{2}{3}\\pi r^3\\).' },
          weg: 'V = ' + a + '^3 - \\tfrac{2}{3}\\pi \\cdot ' + fzT(r) + '^3 \\approx ' + fzT(p3(a)) + ' - ' + fx(2 / 3 * PI * p3(r), 2) + ' \\approx ' + fx(V, 2) };
      }),
      'zusammen-o': numTyp(['O'], { O: 'Fläche' }, function(){
        var art = zufall(['silo', 'silob', 'kapsel', 'mulde']), r, h, O, a, M, K;
        if (art === 'mulde'){ a = zufallG(4, 20); r = zufallG(2, a - 1) / 2; K = PI * r * r; O = 6 * a * a + K;
          return { schl: 'mulde:' + a + ',' + r, namen: { O: 'Oberfläche' },
            text: 'Aus einem Würfel mit der Kante ' + cm(a) + ' wird oben eine Mulde in der Form einer Halbkugel mit dem Radius ' + cm(r) + ' ausgefräst. Berechne die ganze Oberfläche des Werkstücks. Runde auf zwei Dezimalen.',
            muster: '\\(O \\approx\\) {O} \\(\\text{cm}^2\\)', soll: { O: O }, dez: { O: 2 }, pi: { O: 6 * a * a + 3.14 * r * r },
            falsch: { O: [[6 * a * a - K, 'Der Kreis fällt weg, aber die Mulde hat selbst eine Fläche: \\(2\\pi r^2\\) kommt dazu.', 'dazu'],
                          [6 * a * a + 2 * K, 'Wo die Mulde beginnt, fehlt dem Würfel ein Kreis: \\(\\pi r^2\\) fällt weg.', 'fällt weg'],
                          [6 * a * a, 'Das ist der Würfel ohne Mulde. Ein Kreis fällt weg, die gewölbte Fläche der Mulde kommt dazu.', 'ohne Mulde'],
                          [6 * a * a + 3 * K, 'Die Mulde hat die Fläche einer halben Kugel, \\(2\\pi r^2\\), nicht einer ganzen.', 'halben']] },
            tipp: { O: 'Würfel minus Kreis plus Halbkugelfläche: \\(6a^2 - \\pi r^2 + 2\\pi r^2\\).' },
            weg: 'O = 6 \\cdot ' + a + '^2 - \\pi \\cdot ' + fzT(r) + '^2 + 2\\pi \\cdot ' + fzT(r) + '^2 = ' + 6 * a * a + ' + ' + fzT(r * r, 4) + '\\pi \\approx ' + fx(O, 2) }; }
        if (art === 'kapsel'){ r = zufallG(2, 12) / 2; h = zufallG(2, 24); M = 2 * PI * r * h; K = PI * r * r; O = M + 4 * K;
          return { schl: 'kapsel:' + r + ',' + h, namen: { O: 'Oberfläche' },
            text: 'Ein Tank hat die Form eines Zylinders mit je einer Halbkugel an beiden Enden. Der Radius ist ' + ein(r, '\\text{dm}') + ', der Zylinder ist ' + ein(h, '\\text{dm}') + ' lang. Wie gross ist die Oberfläche des Tanks? Runde auf zwei Dezimalen.',
            muster: '\\(O \\approx\\) {O} \\(\\text{dm}^2\\)', soll: { O: O }, dez: { O: 2 }, pi: { O: 2 * 3.14 * r * h + 4 * 3.14 * r * r },
            falsch: { O: [[M + 2 * K, 'Es sind zwei Halbkugeln: zusammen eine ganze Kugelfläche \\(4\\pi r^2\\).', 'zwei'],
                          [M + 6 * K, 'Die Kreise an den Nähten liegen innen: Sie gehören nicht zur Oberfläche.', 'innen'],
                          [M, 'Das ist erst der Mantel des Zylinders. Die zwei Halbkugeln kommen dazu.', 'Halbkugeln'],
                          [PI * r * r * h + 4 / 3 * PI * p3(r), 'Das ist das Volumen. Gefragt ist die Oberfläche.', 'Volumen']] },
            tipp: { O: 'Mantel des Zylinders plus ganze Kugelfläche: \\(2\\pi r h + 4\\pi r^2\\).' },
            weg: 'O = 2\\pi \\cdot ' + fzT(r) + ' \\cdot ' + h + ' + 4\\pi \\cdot ' + fzT(r) + '^2 = ' + fzT(2 * r * h + 4 * r * r, 4) + '\\pi \\approx ' + fx(O, 2) }; }
        r = zufallG(3, 16) / 2; h = zufallG(3, 20); M = 2 * PI * r * h; K = PI * r * r;
        if (art === 'silo'){ O = M + 2 * K;
          return { schl: 'silo:' + r + ',' + h, namen: { O: 'Aussenfläche' },
            text: 'Ein Silo besteht aus einem Zylinder (Radius ' + ein(r, '\\text{m}') + ', Höhe ' + ein(h, '\\text{m}') + ') und einer Halbkugel als Dach. Die Aussenfläche wird gestrichen: Mantel und Dach, ohne Boden. Wie gross ist sie? Runde auf zwei Dezimalen.',
            muster: '\\(A \\approx\\) {O} \\(\\text{m}^2\\)', soll: { O: O }, dez: { O: 2 }, pi: { O: 2 * 3.14 * r * h + 2 * 3.14 * r * r },
            falsch: { O: [[M + 3 * K, 'Der Boden wird nicht gestrichen: Er zählt hier nicht.', 'Boden'],
                          [M + 4 * K, 'Das Dach ist eine Halbkugel: \\(2\\pi r^2\\), nicht \\(4\\pi r^2\\).', 'Halbkugel'],
                          [M, 'Das ist erst der Mantel. Das Dach kommt dazu.', 'Dach'],
                          [PI * r * r * h + 2 / 3 * PI * p3(r), 'Das ist das Volumen. Gefragt ist eine Fläche.', 'Volumen']] },
            tipp: { O: 'Mantel des Zylinders plus halbe Kugelfläche: \\(2\\pi r h + 2\\pi r^2\\).' },
            weg: 'A = 2\\pi \\cdot ' + fzT(r) + ' \\cdot ' + h + ' + 2\\pi \\cdot ' + fzT(r) + '^2 = ' + fzT(2 * r * h + 2 * r * r, 4) + '\\pi \\approx ' + fx(O, 2) }; }
        O = M + 3 * K;
        return { schl: 'silo:' + r + ',' + h, namen: { O: 'Oberfläche' },
          text: 'Ein massiver Körper besteht aus einem Zylinder (Radius ' + cm(r) + ', Höhe ' + cm(h) + ') und einer Halbkugel mit demselben Radius, die auf dem Zylinder sitzt. Berechne die ganze Oberfläche. Runde auf zwei Dezimalen.',
          muster: '\\(O \\approx\\) {O} \\(\\text{cm}^2\\)', soll: { O: O }, dez: { O: 2 }, pi: { O: 2 * 3.14 * r * h + 3 * 3.14 * r * r },
          falsch: { O: [[M + 2 * K, 'Der Bodenkreis gehört zur Oberfläche des ganzen Körpers.', 'Bodenkreis'],
                        [M + 4 * K, 'Der Deckkreis des Zylinders liegt innen: Er gehört nicht zur Oberfläche.', 'innen'],
                        [M + 5 * K, 'Die Berührungsfläche fällt an <b>beiden</b> Körpern weg: am Zylinder und an der Halbkugel.', 'beiden'],
                        [M, 'Das ist erst der Mantel. Es fehlen der Bodenkreis und die Halbkugelfläche.', 'Mantel']] },
          tipp: { O: 'Bodenkreis, Mantel und halbe Kugelfläche: \\(\\pi r^2 + 2\\pi r h + 2\\pi r^2\\).' },
          weg: 'O = \\pi \\cdot ' + fzT(r) + '^2 + 2\\pi \\cdot ' + fzT(r) + ' \\cdot ' + h + ' + 2\\pi \\cdot ' + fzT(r) + '^2 = ' + fzT(2 * r * h + 3 * r * r, 4) + '\\pi \\approx ' + fx(O, 2) };
      }),
      /* Kapitel 5 */
      'aehnlich': numTyp(['w'], { w: 'Ergebnis' }, function(){
        var art = zufall(['kO', 'kV', 'Vk', 'Ok', 'OV', 'anz', 'anz']), k, A, R, m;
        var KK = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 20, 1.5, 2.5, 3.5, 0.5];
        if (art === 'anz'){ k = zufall([2, 3, 4, 5, 6, 10]); m = zufall(k >= 5 ? [0.5, 1, 1.5] : [0.5, 1, 1.5, 2, 2.5, 3, 4]); R = k * m;
          A = { schl: 'anz:' + R + ',' + m, soll: { w: p3(k) },
            text: 'Eine Kugel aus Knetmasse mit dem Radius ' + cm(R) + ' wird zu lauter gleichen kleinen Kugeln mit dem Radius ' + cm(m) + ' geformt. Wie viele kleine Kugeln gibt das?',
            muster: '{w} Kugeln',
            falsch: { w: [[k, 'Das ist das Verhältnis der Radien. Die Volumen verhalten sich wie \\(k^3\\).', 'Radien'], [k * k, 'Das wäre das Verhältnis der Oberflächen. Beim Umformen bleibt das Volumen gleich: \\(k^3\\).', 'Oberflächen'], [3 * k, 'Hoch drei, nicht mal drei: \\(k^3\\).', 'mal drei']] },
            tipp: { w: 'Der Radius ist \\(k\\)-mal so gross, das Volumen \\(k^3\\)-mal.' },
            weg: 'k = ' + fzT(R) + ' : ' + fzT(m) + ' = ' + k + ',\\quad k^3 = ' + p3(k) };
        } else {
          k = zufall(art === 'Vk' || art === 'OV' ? KK.filter(function(q){ return q <= 10; }) : KK);
          var k2 = rund(k * k, 6), k3 = rund(p3(k), 6);
          if (art === 'kO') A = { soll: { w: k2 }, text: 'Eine Kugel hat den \\(' + fzT(k) + '\\)-fachen Radius einer anderen Kugel. Mit welchem Faktor ist ihre Oberfläche grösser oder kleiner?',
            falsch: { w: [[k, 'Der Faktor \\(k\\) gilt für Längen. Flächen ändern sich mit \\(k^2\\).', 'Flächen'], [k3, 'Der Faktor \\(k^3\\) gilt für Volumen. Flächen ändern sich mit \\(k^2\\).', 'Flächen'], [2 * k, 'Quadrieren, nicht verdoppeln: \\(k^2\\).', 'verdoppeln']] },
            tipp: { w: 'Flächen ändern sich mit \\(k^2\\).' }, weg: 'k^2 = ' + fzT(k) + '^2 = ' + fzT(k2, 6) };
          if (art === 'kV') A = { soll: { w: k3 }, text: 'Eine Kugel hat den \\(' + fzT(k) + '\\)-fachen Radius einer anderen Kugel. Mit welchem Faktor ist ihr Volumen grösser oder kleiner?',
            falsch: { w: [[k, 'Der Faktor \\(k\\) gilt für Längen. Volumen ändern sich mit \\(k^3\\).', 'Volumen'], [k2, 'Der Faktor \\(k^2\\) gilt für Flächen. Volumen ändern sich mit \\(k^3\\).', 'Volumen'], [3 * k, 'Hoch drei, nicht mal drei: \\(k^3\\).', 'mal drei']] },
            tipp: { w: 'Volumen ändern sich mit \\(k^3\\).' }, weg: 'k^3 = ' + fzT(k) + '^3 = ' + fzT(k3, 6) };
          if (art === 'Vk') A = { soll: { w: k }, text: 'Eine Kugel hat das \\(' + fzT(k3, 6) + '\\)-fache Volumen einer anderen Kugel. Wie viel mal so gross ist ihr Radius?',
            falsch: { w: [[k3 / 3, 'Die dritte Wurzel ziehen, nicht durch drei teilen.', 'dritte Wurzel'], [Math.sqrt(k3), 'Beim Volumen braucht es die dritte Wurzel, nicht die Quadratwurzel.', 'dritte Wurzel'], [k3, 'Der Radius ändert sich weniger stark als das Volumen: \\(k = \\sqrt[3]{' + fzT(k3, 6) + '}\\).', 'weniger stark']] },
            tipp: { w: '\\(k^3 = ' + fzT(k3, 6) + '\\), also \\(k = \\sqrt[3]{' + fzT(k3, 6) + '}\\).' }, weg: 'k = \\sqrt[3]{' + fzT(k3, 6) + '} = ' + fzT(k) };
          if (art === 'Ok') A = { soll: { w: k }, text: 'Eine Kugel hat die \\(' + fzT(k2, 6) + '\\)-fache Oberfläche einer anderen Kugel. Wie viel mal so gross ist ihr Radius?',
            falsch: { w: [[k2 / 2, 'Die Wurzel ziehen, nicht halbieren.', 'Wurzel'], [Math.cbrt(k2), 'Bei der Fläche braucht es die Quadratwurzel, nicht die dritte Wurzel.', 'Quadratwurzel'], [k2, 'Der Radius ändert sich weniger stark als die Oberfläche: \\(k = \\sqrt{' + fzT(k2, 6) + '}\\).', 'weniger stark']] },
            tipp: { w: '\\(k^2 = ' + fzT(k2, 6) + '\\), also \\(k = \\sqrt{' + fzT(k2, 6) + '}\\).' }, weg: 'k = \\sqrt{' + fzT(k2, 6) + '} = ' + fzT(k) };
          if (art === 'OV') A = { soll: { w: k3 }, text: 'Eine Kugel hat die \\(' + fzT(k2, 6) + '\\)-fache Oberfläche einer anderen Kugel. Mit welchem Faktor ist ihr Volumen grösser oder kleiner?',
            falsch: { w: [[k2, 'Volumen und Oberfläche ändern sich nicht gleich stark: zuerst \\(k = \\sqrt{' + fzT(k2, 6) + '}\\), dann \\(k^3\\).', 'zuerst'], [k, 'Das ist der Faktor der Radien. Das Volumen ändert sich mit \\(k^3\\).', 'Radien'], [rund(k2 * k2 * k2, 6), 'Nicht den Faktor der Oberfläche hoch drei nehmen: zuerst \\(k = \\sqrt{' + fzT(k2, 6) + '}\\), dann \\(k^3\\).', 'zuerst']] },
            tipp: { w: 'Zuerst \\(k = \\sqrt{' + fzT(k2, 6) + '}\\), dann \\(k^3\\).' }, weg: 'k = \\sqrt{' + fzT(k2, 6) + '} = ' + fzT(k) + ',\\quad k^3 = ' + fzT(k3, 6) };
          A.schl = 'aehn:' + art + ',' + k; A.muster = 'Faktor {w}';
        }
        A.dez = { w: 4 }; A.genau = true;
        return A;
      }),
      'masse': numTyp(['m'], { m: 'Masse' }, function(){
        var art = zufall(['stahl', 'stahl', 'beton', 'stoff', 'stoff', 'wasser']), r, d, V, m, rho, k, kg, inM;
        if (art === 'beton'){ d = 5 * zufallG(4, 30); inM = Math.random() < 0.5; r = d / 20; V = 4 / 3 * PI * p3(r); m = 2.4 * V;   // r in dm, V in dm³, m in kg
          return { schl: 'masse:beton,' + d,
            text: 'Eine Betonkugel hat den Durchmesser ' + (inM ? ein(d / 100, '\\text{m}') : ein(d, '\\text{cm}')) + '. Beton hat die Dichte \\(2.4\\ \\text{t/m}^3\\). Wie schwer ist die Kugel in Kilogramm? Runde auf zwei Dezimalen.',
            muster: '\\(m \\approx\\) {m} \\(\\text{kg}\\)', soll: { m: m }, dez: { m: 2 }, pi: { m: 2.4 * 4 / 3 * 3.14 * p3(r) },
            falsch: { m: [[8 * m, RADD, 'Radius'], [V, 'Das ist das Volumen in \\(\\text{dm}^3\\). Mal die Dichte gibt die Masse.', 'Dichte'],
                          [m / 1000, 'Das sind Tonnen. Gefragt sind Kilogramm: \\(1\\ \\text{t} = 1000\\ \\text{kg}\\).', 'Tonnen'],
                          [m * 1000, 'Das sind Gramm. Gefragt sind Kilogramm: \\(2.4\\ \\text{t/m}^3 = 2.4\\ \\text{kg/dm}^3\\).', 'Gramm'],
                          [V / 2.4, 'Masse gleich Dichte mal Volumen, nicht Volumen durch Dichte.', 'mal']] },
            tipp: { m: '\\(2.4\\ \\text{t/m}^3 = 2.4\\ \\text{kg/dm}^3\\). Rechne das Volumen in \\(\\text{dm}^3\\) und nimm es mal \\(2.4\\).' },
            weg: 'r = ' + fzT(r, 4) + '\\ \\text{dm},\\quad V = \\tfrac{4}{3}\\pi \\cdot ' + fzT(r, 4) + '^3 \\approx ' + fx(V, 2) + '\\ \\text{dm}^3,\\quad m = 2.4 \\cdot V \\approx ' + fx(m, 2) }; }
        if (art === 'wasser'){ d = zufallG(4, 40) / 10; r = d / 2; V = 4 / 3 * PI * p3(r); m = 1000 * V;   // r in m, V in m³, m in kg
          return { schl: 'masse:wasser,' + d,
            text: 'Ein kugelförmiger Tank mit dem Innendurchmesser ' + ein(d, '\\text{m}') + ' ist ganz mit Wasser gefüllt. Ein Liter Wasser wiegt \\(1\\ \\text{kg}\\). Wie schwer ist das Wasser in Kilogramm? Runde auf zwei Dezimalen.',
            muster: '\\(m \\approx\\) {m} \\(\\text{kg}\\)', soll: { m: m }, dez: { m: 2 }, pi: { m: 1000 * 4 / 3 * 3.14 * p3(r) },
            falsch: { m: [[8 * m, RADD, 'Radius'], [V, 'Das ist das Volumen in \\(\\text{m}^3\\). Ein Kubikmeter fasst \\(1000\\ \\text{L}\\), also \\(1000\\ \\text{kg}\\) Wasser.', '1000'],
                          [4 * PI * r * r * 1000, 'Du hast mit der Oberfläche gerechnet. Die Masse hängt am Volumen \\(\\tfrac{4}{3}\\pi r^3\\).', 'Volumen']] },
            tipp: { m: 'Volumen in \\(\\text{m}^3\\), dann mal \\(1000\\): \\(1\\ \\text{m}^3 = 1000\\ \\text{L}\\).' },
            weg: 'r = ' + fzT(r, 4) + '\\ \\text{m},\\quad V = \\tfrac{4}{3}\\pi \\cdot ' + fzT(r, 4) + '^3 \\approx ' + fx(V, 4) + '\\ \\text{m}^3,\\quad m = 1000 \\cdot V \\approx ' + fx(m, 2) }; }
        k = kugelR(); r = k.r > 12 ? k.r / 2 : k.r; if (k.mitD && r !== k.r) k.mitD = false;
        rho = art === 'stahl' ? 7.85 : zufall([0.6, 0.8, 0.9, 1.2, 1.4, 1.8, 2.2, 2.6, 3.5, 4.5, 6.4, 7.2, 8.4, 9.5, 10.5]);
        V = 4 / 3 * PI * p3(r); m = rho * V; kg = m >= 1000;
        return { schl: 'masse:' + (art === 'stahl' ? 'stahl,' + r : 'stoff,' + r + ',' + rho),
          text: (art === 'stahl' ? 'Eine Stahlkugel hat den ' + geg({ r: r, mitD: k.mitD }) + '. Stahl hat die Dichte \\(7.85\\ \\text{g/cm}^3\\).'
                                 : 'Eine Kugel mit dem ' + geg({ r: r, mitD: k.mitD }) + ' besteht aus einem Material mit der Dichte \\(' + rho + '\\ \\text{g/cm}^3\\).') + ' Wie schwer ist die Kugel in ' + (kg ? 'Kilogramm' : 'Gramm') + '? Runde auf zwei Dezimalen.',
          muster: '\\(m \\approx\\) {m} \\(\\text{' + (kg ? 'kg' : 'g') + '}\\)', soll: { m: kg ? m / 1000 : m }, dez: { m: 2 }, pi: { m: rho * 4 / 3 * 3.14 * p3(r) / (kg ? 1000 : 1) },
          falsch: { m: [[V, 'Das ist das Volumen in \\(\\text{cm}^3\\). Mal die Dichte gibt die Masse.', 'Dichte'],
                        [V / rho, 'Masse gleich Dichte mal Volumen, nicht Volumen durch Dichte.', 'mal'],
                        [rho * 4 * PI * r * r / (kg ? 1000 : 1), 'Du hast mit der Oberfläche gerechnet. Die Masse hängt am Volumen \\(\\tfrac{4}{3}\\pi r^3\\).', 'Volumen']]
                       .concat(k.mitD ? [[8 * m / (kg ? 1000 : 1), RADD, 'Radius']] : [])
                       .concat(kg ? [[m, 'Das sind Gramm. Gefragt sind Kilogramm: Teile durch \\(1000\\).', 'Gramm']] : [[m / 1000, 'Das sind Kilogramm. Gefragt sind Gramm.', 'Kilogramm']]) },
          tipp: { m: '\\(m = \\rho \\cdot V\\) mit \\(V = \\tfrac{4}{3}\\pi r^3\\) in \\(\\text{cm}^3\\); das gibt Gramm.' },
          weg: (k.mitD ? 'r = ' + fzT(r) + ',\\quad ' : '') + 'V = \\tfrac{4}{3}\\pi \\cdot ' + fzT(r) + '^3 \\approx ' + fx(V, 2) + '\\ \\text{cm}^3,\\quad m = ' + rho + ' \\cdot V \\approx ' + fx(m, 2) + '\\ \\text{g}' + (kg ? ' \\approx ' + fx(m / 1000, 2) + '\\ \\text{kg}' : '') };
      }),
      'dichte-einh': numTyp(['w'], { w: 'Ergebnis' }, function(){
        var G = '\\text{g/cm}^3', D = '\\text{kg/dm}^3', T = '\\text{t/m}^3', M = '\\text{kg/m}^3', L = '\\text{kg/L}';
        var P = [[G, M, 1000], [G, M, 1000], [D, M, 1000], [T, M, 1000], [L, M, 1000], [M, G, 0.001], [M, G, 0.001], [M, T, 0.001], [M, D, 0.001], [G, D, 1], [G, T, 1], [T, G, 1], [L, G, 1], [T, D, 1]];
        var i = Math.floor(Math.random() * P.length), p = P[i], f = p[2];
        var w = f < 1 ? 10 * zufallG(5, 1999) : zufall([zufallG(5, 199) / 10, zufallG(51, 299) / 100]), s = rund(w * f, 9);
        var EINS = 'Diese zwei Einheiten sind gleich gross: Zähler und Nenner ändern sich beide um den Faktor \\(1000\\).';
        return { schl: 'dichte:' + w + ',' + i, sperr: ['dichte:' + w + ',' + i, 'dw:' + w], genau: true,
          text: 'Rechne die Dichte um: \\(' + fzT(w, 6) + '\\ ' + p[0] + '\\) in \\(' + p[1] + '\\).',
          muster: '\\(=\\) {w} \\(' + p[1] + '\\)', soll: { w: s }, dez: { w: 7 },
          falsch: { w: f === 1 ? [[rund(w * 1000, 9), EINS, 'beide'], [rund(w / 1000, 9), EINS, 'beide']]
                     : f > 1 ? [[rund(w * 100, 9), 'Der Faktor ist \\(1000\\): \\(1\\ \\text{g/cm}^3 = 1000\\ \\text{kg/m}^3\\).', '1000'], [rund(w * 10, 9), 'Der Faktor ist \\(1000\\): \\(1\\ \\text{g/cm}^3 = 1000\\ \\text{kg/m}^3\\).', '1000'],
                                [rund(w / 1000, 9), 'Die Richtung ist verkehrt: In einem Kubikmeter steckt viel mehr als in einem Kubikzentimeter, die Zahl wird grösser.', 'Richtung'],
                                [w, 'Die zwei Einheiten sind nicht gleich gross: \\(1\\ \\text{g/cm}^3 = 1000\\ \\text{kg/m}^3\\).', 'nicht gleich']]
                             : [[rund(w / 100, 9), 'Der Faktor ist \\(1000\\): \\(1000\\ \\text{kg/m}^3 = 1\\ \\text{g/cm}^3\\).', '1000'], [rund(w / 10, 9), 'Der Faktor ist \\(1000\\): \\(1000\\ \\text{kg/m}^3 = 1\\ \\text{g/cm}^3\\).', '1000'],
                                [rund(w * 1000, 9), 'Die Richtung ist verkehrt: Die Zahl wird kleiner.', 'Richtung'],
                                [w, 'Die zwei Einheiten sind nicht gleich gross: \\(1000\\ \\text{kg/m}^3 = 1\\ \\text{g/cm}^3\\).', 'nicht gleich']] },
          tipp: { w: '\\(1\\ \\text{g/cm}^3 = 1\\ \\text{kg/dm}^3 = 1\\ \\text{kg/L} = 1\\ \\text{t/m}^3 = 1000\\ \\text{kg/m}^3\\).' },
          weg: fzT(w, 6) + '\\ ' + p[0] + ' = ' + fzT(s, 9) + '\\ ' + p[1] + (f === 1 ? '\\quad \\text{(gleich grosse Einheiten)}' : f > 1 ? '\\quad (\\cdot\\, 1000)' : '\\quad (:\\, 1000)') };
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
