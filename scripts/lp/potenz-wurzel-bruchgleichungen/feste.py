"""Liste ALLER festen Gleichungen des Leitprogramms Potenz-, Wurzel- und Bruchgleichungen (SP 2.2a).

Jeder Eintrag: (Ort, linke Seite, rechte Seite, Lösungsmenge, Scheinlösungen, Sperrschlüssel oder None).
Die Seiten sind Python-Ausdrücke in x (sqrt = Quadratwurzel). pruefe.py rechnet jede Zeile nach (Lösungen erfüllen
die Gleichung, Scheinlösungen nicht, auf einem feinen Raster gibt es keine weiteren Lösungen) und prüft, dass keine
Gleichung zweimal vorkommt. sperre_fuellen.py schreibt die Sperrschlüssel nach seite.js; pruefe_sperre.mjs würfelt
jede Übung 20 000-mal dagegen. Orte: C = Einführungsclip, F = Kontrollfrage, S = Simulation/Umformer, H = Festhalten,
A = Kapitelaufgabe, G = Gesamttest, V = Vortest. Wer eine feste Aufgabe ändert oder ergänzt, trägt sie hier nach.

Schlüssel in Normalform (Prüfung vom 26.12.2026): Wo die zwei Seiten einer Gleichung vertauschbar sind (wg, bl, bd|0),
ordnet paar() sie alphabetisch — dieselbe Regel wie paar() in seite.js. So trifft die Sperrliste auch die gespiegelte
Gleichung. bq-Schlüssel nennen die beiden Kandidaten (bq|r1|r2 mit r1 < r2): Alle drei Formen der Übung führen auf
dieselbe quadratische Gleichung. FREMD nennt Aufgaben der Themenseite und der Gesamttests der Nachbar-Leitprogramme,
die eine Übung hier würfeln könnte; pruefe_sperre.mjs liest diese Quellen zusätzlich selbst.
"""


def paar(u, v):
    u, v = '|'.join(str(t) for t in u), '|'.join(str(t) for t in v)
    return u + '|' + v if u < v else v + '|' + u


def WG(a, b, c, d):
    return 'wg|' + paar((a, b), (c, d))


def BL(a, p, b, q):
    return 'bl|' + paar((a, p), (b, q))


W2 = 2 ** 0.5
FEST = [
    # ── Vortest
    ('V 0a', '5*x - 7', '2*x + 8', [5], [], None),
    ('V 0b', 'x**2 - 3*x - 28', '0', [-4, 7], [], None),
    ('V 0f(a)', 'sqrt(x - 3)', '5', [28], [], None),
    ('V 0f(b)', '10/(x + 1)', '2', [4], [], None),
    # ── Kapitel 1: x^n = a   Schlüssel po|n|a, pi|c|n|a|d
    ('C1 gerade', 'x**4', '256', [-4, 4], [], 'po|4|256'),
    ('C1 gerade negativ', 'x**4', '-256', [], [], 'po|4|-256'),
    ('C1 ungerade', 'x**3', '-125', [-5], [], 'po|3|-125'),
    ('C1 ungerade positiv', 'x**3', '125', [5], [], 'po|3|125'),
    ('C1 allein stellen', '4*x**3 + 3', '111', [3], [], 'pi|4|3|27|3'),
    ('S1 Leiste 2', 'x**4', '16', [-2, 2], [], 'po|4|16'),
    ('S1 Leiste 5a', 'x**3', '-8', [-2], [], 'po|3|-8'),
    ('S1 Leiste 5b', 'x**5', '-32', [-2], [], 'po|5|-32'),
    ('S1 Leiste 6', 'x**3', '27', [3], [], 'po|3|27'),
    ('F1.1', 'x**6', '-64', [], [], 'po|6|-64'),
    ('F1.2', 'x**3', '-216', [-6], [], 'po|3|-216'),
    ('F1.3', '2*x**3 + 7', '135', [4], [], 'pi|2|3|64|7'),
    ('F1.4', 'x**4', '10000', [-10, 10], [], 'po|4|10000'),
    ('H1 exakt', 'x**4', '5', [-5 ** 0.25, 5 ** 0.25], [], None),
    ('H1 Fehler teilen', 'x**3', '216', [6], [], 'po|3|216'),
    ('A 1a(a)', 'x**3', '343', [7], [], 'po|3|343'),
    ('A 1a(b)', 'x**8', '256', [-2, 2], [], 'po|8|256'),
    ('A 1a(c)', 'x**5', '-1024', [-4], [], 'po|5|-1024'),
    ('A 1c(a)', '2*x**4 - 162', '0', [-3, 3], [], 'pi|2|4|81|-162'),
    ('A 1c(b)', '5*x**3 + 40', '0', [-2], [], 'pi|5|3|-8|40'),
    ('A 1d', 'x**3', '0.125', [0.5], [], 'po|3|0.125'),
    ('A 1e', 'x**3', '-1000', [-10], [], 'po|3|-1000'),
    ('A 1f(a)', 'x**4', '7', [-7 ** 0.25, 7 ** 0.25], [], None),
    ('A 1f(b)', 'x**3', '-5', [-5 ** (1 / 3)], [], None),
    ('G1(a)', 'x**6', '1', [-1, 1], [], 'po|6|1'),
    ('G1(b)', 'x**3', '-0.008', [-0.2], [], 'po|3|-0.008'),
    ('G2', '3*x**3 + 192', '0', [-4], [], 'pi|3|3|-64|192'),
    # ── Kapitel 2: eine Wurzel   Schlüssel wl|a|b|c|d (√(ax+b) + c = d), wq|a|b|q (√(ax+b) = x + q)
    ('C2 einfach', 'sqrt(3*x + 1)', '4', [5], [], None),
    ('C2 Hauptbeispiel', 'sqrt(x + 6)', 'x', [3], [-2], 'wq|1|6|0'),
    ('C2 allein stellen', 'sqrt(x - 2) + 5', '8', [11], [], 'wl|1|-2|5|8'),
    ('C2 allein stellen, negativ', 'sqrt(x - 2) + 5', '3', [], [6], 'wl|1|-2|5|3'),
    ('S2 q=-2', 'sqrt(x + 4)', 'x - 2', [5], [0], 'wq|1|4|-2'),
    ('S2 q=2', 'sqrt(x + 4)', 'x + 2', [0], [-3], 'wq|1|4|2'),
    ('S2 q=4', 'sqrt(x + 4)', 'x + 4', [-4, -3], [], 'wq|1|4|4'),
    ('S2 q=4.25', 'sqrt(x + 4)', 'x + 4.25', [-3.75], [], None),
    ('F2.1', 'sqrt(x - 1)', '-3', [], [10], None),
    ('F2.2', 'sqrt(3*x - 2)', '5', [9], [], None),
    ('F2.3', 'sqrt(x + 5)', 'x - 1', [4], [-1], 'wq|1|5|-1'),
    ('F2.4', 'sqrt(x + 2) + 3', '7', [14], [], 'wl|1|2|3|7'),
    ('A 2b', 'sqrt(2*x - 5) + 4', '7', [7], [], 'wl|2|-5|4|7'),
    ('A 2c', 'sqrt(4*x - 3)', 'x', [1, 3], [], 'wq|4|-3|0'),
    ('A 2d', 'sqrt(2*x + 5)', 'x - 5', [10], [2], 'wq|2|5|-5'),
    ('A 2e', 'sqrt(3*x + 4)', 'x', [4], [-1], 'wq|3|4|0'),
    ('A 2f', '3.57*sqrt(x)', '35.7', [100], [], None),
    ('G3', 'sqrt(2*x - 1)', 'x - 2', [5], [1], 'wq|2|-1|-2'),
    ('G4', 'sqrt(5*x - 1) + 7', '4', [], [2], 'wl|5|-1|7|4'),
    # ── Kapitel 3: zwei Wurzeln   Schlüssel gw|p|q|c|m, wg|a|b|c|d, zw|s|c|d
    ('C3 gleiche Wurzeln', '3*sqrt(x)', '10 + sqrt(x)', [25], [], 'gw|3|1|0|10'),
    ('C3 Wurzel = Wurzel', 'sqrt(2*x + 1)', 'sqrt(x + 4)', [3], [], WG(2, 1, 1, 4)),
    ('C3 Summe', 'sqrt(x + 5) + sqrt(x)', '5', [4], [10], 'zw|+|5|5'),
    ('C3 Differenz', 'sqrt(x + 5) - sqrt(x)', '5', [], [4], 'zw|-|5|5'),
    ('S3 A1', 'sqrt(3*x - 2)', 'sqrt(x + 6)', [4], [], WG(3, -2, 1, 6)),
    ('S3 A2', 'sqrt(2*x - 9)', 'sqrt(x - 5)', [], [4], WG(2, -9, 1, -5)),
    ('S3 A3', '5*sqrt(x + 1)', '12 + 2*sqrt(x + 1)', [15], [], 'gw|5|2|1|12'),
    ('S3 A4', 'sqrt(x + 9) - sqrt(x)', '1', [16], [], 'zw|-|9|1'),
    ('S3 A5', 'sqrt(x + 7) + sqrt(x)', '1', [], [9], 'zw|+|7|1'),
    ('S3 A6', 'sqrt(2*x + 1) - sqrt(x - 3)', '2', [4, 12], [], None),
    ('F3.1', 'sqrt(x + 8)', '2 + sqrt(x)', [1], [], 'zw|-|8|2'),
    ('F3.2', '5*sqrt(x) - 6', '2*sqrt(x) + 9', [25], [], None),
    ('F3.3', 'sqrt(x - 6)', 'sqrt(2*x - 10)', [], [4], WG(1, -6, 2, -10)),
    ('F3.4', 'sqrt(x + 3) + sqrt(x - 2)', '5', [6], [], None),
    ('A 3a', 'sqrt(5*x + 4)', 'sqrt(2*x + 19)', [5], [], WG(5, 4, 2, 19)),
    ('H3 Fehler', 'sqrt(x - 7)', 'sqrt(2*x - 12)', [], [5], WG(1, -7, 2, -12)),
    ('A 3b', '7*sqrt(x) - 4', '3*sqrt(x) + 8', [9], [], None),
    ('A 3c', 'sqrt(x + 12) - sqrt(x)', '2', [4], [], 'zw|-|12|2'),
    ('A 3d', 'sqrt(x + 3) + sqrt(x)', '3', [1], [3], 'zw|+|3|3'),
    ('A 3e', 'sqrt(x - 2) + sqrt(x + 3)', '1', [], [], None),
    ('G5', '6*sqrt(x) - 5', '2*sqrt(x) + 11', [16], [], None),
    ('G6', 'sqrt(3*x - 10)', 'sqrt(x - 4)', [], [3], WG(3, -10, 1, -4)),
    ('G7', 'sqrt(x + 4) + sqrt(x - 4)', '4', [5], [], None),
    # ── Kapitel 4: Bruchgleichung → linear   Schlüssel bl|a|p|b|q (a/(x−p) = b/(x−q)), bs|a|b|p|c|d
    ('C4 Hauptnenner', '4/(x - 1)', '2/(x + 3)', [-7], [], BL(4, 1, 2, -3)),
    ('C4 Scheinlösung', 'x/(x - 4)', '4/(x - 4) + 2', [], [4], 'bs|1|0|4|4|2'),
    ('S4 B1', '5/(x + 2)', '3/(x - 4)', [13], [], BL(5, -2, 3, 4)),
    ('S4 B2', '(3*x - 1)/(x + 2)', '2 - 7/(x + 2)', [], [-2], None),
    ('S4 B3', '3/x + 1/2', '5/x', [4], [], None),
    ('S4 B4', 'x/(x + 1) - 2', '3/(x + 1)', [-5], [], 'bs|1|0|-1|3|2'),
    ('S4 B5', '(x + 2)/(x - 2)', '(x + 5)/x', [10], [], None),
    ('F4.1', '3/(x + 5)', '2/x', [10], [], BL(3, -5, 2, 0)),
    ('F4.2', '1/(2*x) + 3/(x - 1)', '0', [1 / 7], [], None),
    ('F4.4', '4/(x - 3)', '2', [5], [], None),
    ('A 4a', '2/(x + 4)', '1/(3*x - 6)', [3.2], [], None),
    ('A 4b', '(x + 4)/(x - 1)', '2', [6], [], None),
    ('A 4c', '2/(x - 5)', '5/(x + 1)', [9], [], BL(2, 5, 5, -1)),
    ('A 4d', '(3*x - 2)/(x - 2)', '4/(x - 2) + 1', [], [2], 'bs|3|-2|2|4|1'),
    ('A 4e', '1/x + 1/(2*x)', '1/4', [6], [], None),
    ('G8', '(x + 1)/(x - 3)', '(x + 4)/(x - 2)', [5], [], None),
    # ── Kapitel 5: Bruchgleichung → quadratisch   Schlüssel bq|form|k|m, bf|form|p|k|c
    ('C5 Hyperbel und Gerade', '10/x', 'x + 3', [-5, 2], [], 'bq|-5|2'),
    ('C5 Falle', '1/(x - 2) + 1', '4/(x**2 - 4)', [-3], [2], 'bf|2|2|0|4'),
    ('C5 Sachaufgabe', '240/x - 240/(x + 2)', '4', [-12, 10], [], None),
    ('S5 C1', '15/x', 'x - 2', [-3, 5], [], 'bq|-3|5'),
    ('S5 C2', '(x + 3)/(x - 1)', 'x', [-1, 3], [], 'bq|-1|3'),
    ('S5 C3', 'x**2/(x - 3)', '(x + 6)/(x - 3)', [-2], [3], 'bf|1|3|1|6'),
    ('S5 C4', '3/(x - 2) + 2/(x + 2)', '(x**2 + 8)/(x**2 - 4)', [3], [2], None),
    ('S5 C5', '12/(x - 1) - 12/x', '1', [-3, 4], [], None),
    ('F5.1', 'x + 6/x', '5', [2, 3], [], 'bq|2|3'),
    ('F5.4', '5/x', 'x', [-5 ** 0.5, 5 ** 0.5], [], None),
    ('A 5a', 'x + 12/x', '7', [3, 4], [], 'bq|3|4'),
    ('A 5b', '6/(x + 1)', 'x', [-3, 2], [], 'bq|-3|2'),
    ('A 5c', '2/(x - 1) - 1', '4/(x**2 - 1)', [], [1], None),
    ('A 5d', '1/x + 1/(x + 2)', '1', [-W2, W2], [], None),
    ('A 5e', '60/x - 60/(x + 5)', '1', [-20, 15], [], None),
    ('G9', 'x/(x - 3) + 2/x', '9/(x**2 - 3*x)', [-5], [3], None),
    ('G10', '72/x - 72/(x + 3)', '4', [-9, 6], [], None),
]
# Schlüssel ohne eigene Gleichung: ganze Familien und Aufgaben ohne Lösen
ZUSATZ = [
    ('S2 Familie √(x + 4) = x + q', ['wq|1|4|%d' % q for q in range(-4, 6)]),
    ('A 1b Anzahl', ['an|8|5', 'an|7|-5', 'an|6|-5', 'an|4|0']),
    ('C2 Definitionsmenge √(2x − 6)', ['dm|2|-6']),
    ('H2 Definitionsmenge √(5 − x)', ['dm|-1|5']),
    ('A 2a Definitionsmenge √(3x + 12), √(8 − 2x)', ['dm|3|12', 'dm|-2|8']),
    ('A 5d als Aufgabe zur Definitionsmenge', ['bd|1|1|1|-2|1']),
]
# Aufgaben ausserhalb dieses Leitprogramms, die eine Übung hier würfeln könnte (Prüfung M5, Stand 26.12.2026).
FREMD = [
    ('Gesamttest Gleichungen: Strategie, x²/(x − 5) = 25/(x − 5)', ['bf|1|5|0|25']),
    ('Gesamttest Gleichungen: Strategie, √(x + 7) = x − 5', ['wq|1|7|-5']),
    ('Gesamttest Gleichungen: Strategie, √(x + 30) = x', ['wq|1|30|0']),
    ('Gesamttest Gleichungen: Strategie, x⁶ = 50', ['an|6|50']),
    ('Gesamttest Gleichungen: Grundlagen, √(3x + 1) = x − 3', ['wq|3|1|-3']),
    ('Themenseite 2.2a, Mini-Check und A3: x³ = −27, x⁴ = −16', ['po|3|-27', 'po|4|-16']),
    ('Leitprogramm Gleichungen: Strategie und Themenseiten-Clip, √(2x + 3) = x', ['wq|2|3|0']),
    ('Gesamttest Gleichungen: Strategie, x⁵ = −50', ['an|5|-50']),
    ('Themenseite 2.2a, √x + 2 = 5 und √(2x + 3) − 4 = 1', ['wl|1|0|2|5', 'wl|2|3|-4|1']),
    # Themenseite seit der Prüfung vom 01.01.2027
    ('Themenseite 2.2a, x⁵ = −243, 3x⁵ + 96 = 0, 2x³ + 54 = 0', ['po|5|-243', 'pi|3|5|-32|96', 'pi|2|3|-27|54']),
    ('Themenseite 2.2a, √(3x − 2) − 4 = 0', ['wl|3|-2|-4|0']),
    ('Themenseite 2.2a, √(2x + 9) = x − 3, √(x + 1) = x − 1, √(x + 2) = x', ['wq|2|9|-3', 'wq|1|1|-1', 'wq|1|2|0']),
    ('Themenseite 2.2a, 10/x = x − 3', ['bq|-2|5']),
]
