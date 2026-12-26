"""Rechnet jede Zahl aus gesamttest.tex und bewertungspaket.tex nach (Musterlösung und Fehlerwerte).

  python3 scripts/lp/masszahlen/pruef-pdf.py

Unabhängig von seite.js: statistics aus der Standardbibliothek, Quartile als Median der Hälften."""
import statistics as st


def quart(l):
    s = sorted(l)
    h = len(s) // 2
    return st.median(s[:h]), st.median(s), st.median(s[len(s) - h:])


def qs(l):
    m = sum(l) / len(l)
    return sum((v - m) ** 2 for v in l)


# G1
g1 = [4, 0, 12, 3, 7, 3, 5, 6]
assert sum(g1) == 40 and st.mean(g1) == 5 and sorted(g1) == [0, 3, 3, 4, 5, 6, 7, 12] and st.median(g1) == 4.5 and st.mode(g1) == 3
assert quart(g1) == (3, 4.5, 6.5) and 6.5 - 3 == 3.5
assert round(40 / 7, 2) == 5.71 and (g1[3] + g1[4]) / 2 == 5                       # Fehler: 0 nicht gezählt; Mitte der Urliste
assert st.median(g1[:4]) == 3.5 and st.median(g1[4:]) == 5.5 and 5.5 - 3.5 == 2      # Fehler: Hälften aus der Urliste
assert max(g1) - min(g1) == 12
# G2
g2 = [21, 15, 25, 17, 22]
assert sum(g2) == 100 and st.mean(g2) == 20 and [v - 20 for v in g2] == [1, -5, 5, -3, 2] and qs(g2) == 64
assert st.variance(g2) == 16 and st.stdev(g2) == 4
assert sum(abs(v - 20) for v in g2) == 16 and 16 / 4 == 4 and 4 ** 0.5 == 2 and 64 / 5 == 12.8 and round(12.8 ** 0.5, 2) == 3.58
# G3
g3 = [2, 4, 4, 5, 7, 9, 11]
assert g3 == sorted(g3) and quart(g3) == (4, 5, 9) and 9 - 4 == 5 and sum(g3) == 42 and st.mean(g3) == 6
g3b = g3 + [30]
assert quart(g3b) == (4, 6, 10) and 10 - 4 == 6 and sum(g3b) == 72 and st.mean(g3b) == 9 and round(72 / 7, 2) == 10.29 and 30 - 2 == 28
assert st.median([2, 4, 4, 5]) == 4 and st.median([5, 7, 9, 11]) == 8 and 8 - 4 == 4   # Fehler: Median in beiden Hälften
# G2 als Lückenaufgabe: vier Weiten, Mittelwert 20
vier = g2[:4]
assert vier == [21, 15, 25, 17] and [v - 20 for v in vier] == [1, -5, 5, -3] and sum(v - 20 for v in vier) == -2 and sum(vier) == 78
assert 5 * 20 - 78 == 22 == g2[4] and 20 + 2 == 22 and 20 - 2 == 18 and 1 + 5 + 5 + 3 == 14 and 1 + 25 + 25 + 9 + 4 == 64
# G3 Vergleich
assert st.mean(g3b) - st.mean(g3) == 3 and st.median(g3b) - st.median(g3) == 1 and (42 + 30) / 8 == 9
# G4
assert 61 - 2 + 1 == 60 and 60 - 2 + 1 == 59 and 61.4 > 58 and 12 <= 31.5 <= 58 and 0 <= 9.8 <= 58 - 12 == 46 and 60 * 31.5 == 1890
assert 60 * 12 <= 1890 <= 60 * 58 and 46 / (2 * 59) ** 0.5 < 9.8 < 46 / 2          # s liegt auch über der unteren Schranke R/√(2(n−1))
# 26 von Hand und 26.5 mit QUARTILE.INKL vertragen sich bei n = 60: Rang 15 und 16 seien 25 und 27
a, b = 25, 27
assert (a + b) / 2 == 26 and a + 0.75 * (b - a) == 26.5 and 0.25 * 59 == 14.75
# G5
g5 = [3, 4, 4, 5, 6, 6, 7, 45]
assert sum(g5) == 80 and st.mean(g5) == 10 and st.median(g5) == 5.5 and len([v for v in g5 if v < 10]) == 7
assert 8 * 10 == 80 and 8 * 5.5 == 44 and quart(g5) == (4, 5.5, 6.5) and round(st.stdev(g5), 1) == 14.2 and round(st.stdev(g5[:7]), 1) == 1.4
# Werte der Tabellenkalkulation (QUARTILE.INKL: lineare Interpolation am Platz 1 + (n − 1) · p) — eigene Rasterzeilen
def inkl(l, p):
    s = sorted(l)
    t = (len(s) - 1) * p
    i = int(t)
    return s[i] + (t - i) * (s[i + 1] - s[i]) if i + 1 < len(s) else s[i]


assert (inkl(g1, .25), inkl(g1, .75)) == (3, 6.25) and 6.25 - 3 == 3.25
assert (inkl(g3, .25), inkl(g3, .75)) == (4, 8) and (inkl(g3b, .25), inkl(g3b, .75)) == (4, 9.5) and 9.5 - 4 == 5.5
assert st.quantiles(g1, n=4, method='inclusive')[::2] == [3, 6.25] and st.quantiles(g3b, n=4, method='inclusive')[::2] == [4, 9.5]
# Punkte
assert 5 + 5 + 5 + 5 + 5 == 25 and 5 + 5 + 5 == 15
print('PDF-Zahlen bestätigt (G1 bis G5, Musterlösung und Fehlerwerte)')
