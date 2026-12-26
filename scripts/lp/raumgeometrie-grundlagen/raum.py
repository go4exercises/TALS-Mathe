"""Raumbilder für das Leitprogramm Raumgeometrie-Grundlagen: Parallelprojektion in Python (Clips, Figuren der Seite,
Zahlenprüfung). Dieselbe Rechnung steht in seite.js (Raum, Schraeg) — zahlen.py vergleicht beide an Stichproben.

Koordinaten: x nach rechts, y nach hinten (Tiefe), z nach oben. Quader ABCDEFGH: Boden ABCD, Decke EFGH, E über A.
  Sicht('ortho', az, el)  drehbare senkrechte Parallelprojektion: Blickrichtung zum Betrachter
                          d = (sin az · cos el | −cos az · cos el | sin el); für 0° < az < 90° sind Front (y = 0),
                          rechte Seite (x = a) und Decke sichtbar.
  Sicht('schraeg', al, q) Schrägbild: Bild (x + q·y·cos α | z + q·y·sin α), d = (q cos α | −1 | q sin α).
Verdeckt ist eine Kante eines konvexen Körpers, wenn keine ihrer beiden Flächen zum Betrachter zeigt.
"""
import math


def rad(w):
    return math.radians(w)


class Sicht:
    def __init__(self, art='ortho', az=30, el=20, al=45, q=0.5, ox=0.0, oy=0.0, k=1.0):
        self.art, self.az, self.el, self.al, self.q, self.ox, self.oy, self.k = art, az, el, al, q, ox, oy, k
        if art == 'ortho':
            ca, sa, ce, se = math.cos(rad(az)), math.sin(rad(az)), math.cos(rad(el)), math.sin(rad(el))
            self.d = (sa * ce, -ca * ce, se)
            self.rx = (ca, sa, 0.0)
            self.ry = (-sa * se, ca * se, ce)
        else:
            self.d = (q * math.cos(rad(al)), -1.0, q * math.sin(rad(al)))
            self.rx = (1.0, q * math.cos(rad(al)), 0.0)
            self.ry = (0.0, q * math.sin(rad(al)), 1.0)

    def p(self, P):
        return (self.ox + self.k * sum(a * b for a, b in zip(self.rx, P)),
                self.oy + self.k * sum(a * b for a, b in zip(self.ry, P)))

    def pf(self, P, w='w'):
        """Bildpunkt als Formel im Parameter w (Azimut in Grad) — für gedrehte Körper in Clips (nur 'ortho')."""
        se, ce = math.sin(rad(self.el)), math.cos(rad(self.el))
        x, y, z = P
        return ['%.4f+%.4f*(%.4f*cosd(%s)+%.4f*sind(%s))' % (self.ox, self.k, x, w, y, w),
                '%.4f+%.4f*(%.4f*sind(%s)+%.4f*cosd(%s)+%.4f)' % (self.oy, self.k, -x * se, w, y * se, w, z * ce)]


def quader(a, b, c):
    V = [(0, 0, 0), (a, 0, 0), (a, b, 0), (0, b, 0), (0, 0, c), (a, 0, c), (a, b, c), (0, b, c)]
    F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return V, F


def pyramide(a, h):
    V = [(0, 0, 0), (a, 0, 0), (a, a, 0), (0, a, 0), (a / 2, a / 2, h)]
    F = [[0, 3, 2, 1], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]
    return V, F


def prisma(G, h):
    """Gerades Prisma über dem Vieleck G (Liste (x, y), gegen den Uhrzeigersinn von oben gesehen)."""
    n = len(G)
    V = [(x, y, 0) for x, y in G] + [(x, y, h) for x, y in G]
    F = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return V, F


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def kreuz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def skal(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(skal(a, a))


def kanten(V, F, sicht):
    """Liste (i, j, sichtbar) aller Kanten des konvexen Körpers."""
    vis = []
    for f in F:
        n = kreuz(sub(V[f[1]], V[f[0]]), sub(V[f[2]], V[f[0]]))
        vis.append(skal(n, sicht.d) > 1e-9)
    K = {}
    for fi, f in enumerate(F):
        for u in range(len(f)):
            e = tuple(sorted((f[u], f[(u + 1) % len(f)])))
            K[e] = K.get(e, False) or vis[fi]
    return [(i, j, s) for (i, j), s in sorted(K.items())]


def winkel(u, v):
    return math.degrees(math.acos(max(-1, min(1, skal(u, v) / (norm(u) * norm(v))))))


def lage(p1, q1, p2, q2):
    """Lage der Geraden p1q1 und p2q2: 'parallel', 'schneidend' oder 'windschief' (verschiedene Geraden vorausgesetzt)."""
    d1, d2 = sub(q1, p1), sub(q2, p2)
    n = kreuz(d1, d2)
    if norm(n) < 1e-9:
        return 'parallel'
    return 'schneidend' if abs(skal(sub(p2, p1), n)) < 1e-9 else 'windschief'


def schneiden2d(a, b, c, d):
    """Kreuzen sich die Strecken ab und cd im Bild (echt, nicht nur an den Enden)?"""
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < -1e-9 and o(c, d, a) * o(c, d, b) < -1e-9
