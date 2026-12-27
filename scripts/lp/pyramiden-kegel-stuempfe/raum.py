"""Raumbilder für das Leitprogramm Pyramiden, Kegel und Stümpfe (SP 4.2b): senkrechte Parallelprojektion in Python —
für die Clips (clips.py). Übernommen aus scripts/lp/prismen-zylinder/raum.py (Sicht, vieleck, prisma, sichtbar,
kanten); neu ist `spitz` (Pyramide, Kegel und ihre Stümpfe). Dieselbe Rechnung steht in teile/1-kern.js (Sicht,
prisma, spitz); die Bilder werden angesehen.

Koordinaten: x nach rechts, y nach hinten (Tiefe), z nach oben.
  Sicht(az, el)   Blickrichtung zum Betrachter d = (sin az · cos el | −cos az · cos el | sin el).
                  Bild: rx = (cos az | sin az | 0), ry = (−sin az · sin el | cos az · sin el | cos el).
Verdeckt ist eine Kante eines konvexen Körpers, wenn keine ihrer beiden Flächen zum Betrachter zeigt.
"""
import math


def rad(w):
    return math.radians(w)


class Sicht:
    def __init__(self, az=25, el=20, ox=0.0, oy=0.0, k=1.0):
        self.az, self.el, self.ox, self.oy, self.k = az, el, ox, oy, k
        ca, sa, ce, se = math.cos(rad(az)), math.sin(rad(az)), math.cos(rad(el)), math.sin(rad(el))
        self.d = (sa * ce, -ca * ce, se)
        self.rx = (ca, sa, 0.0)
        self.ry = (-sa * se, ca * se, ce)

    def p(self, P):
        return (self.ox + self.k * sum(a * b for a, b in zip(self.rx, P)),
                self.oy + self.k * sum(a * b for a, b in zip(self.ry, P)))

    def tiefe(self, P):
        return sum(a * b for a, b in zip(self.d, P))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mal(a, s):
    return tuple(x * s for x in a)


def kreuz(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def skal(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(skal(a, a))


def vieleck(n, a=None, r=None, w0=None):
    """Regelmässiges n-Eck um den Ursprung, gegen den Uhrzeigersinn; Kante 0 liegt vorn (y = −Inkreisradius) und ist
    parallel zur x-Achse. a = Kantenlänge oder r = Umkreisradius."""
    if r is None:
        r = a / (2 * math.sin(math.pi / n))
    w0 = -90 - 180 / n if w0 is None else w0
    return [(r * math.cos(rad(w0 + 360 * i / n)), r * math.sin(rad(w0 + 360 * i / n))) for i in range(n)]


def prisma(G, h, v=(0.0, 0.0), z0=0.0):
    """Prisma über dem Vieleck G (Liste (x, y), gegen den Uhrzeigersinn von oben gesehen), Höhe h; die Deckfläche ist um
    v = (vx, vy) verschoben (schiefes Prisma)."""
    n = len(G)
    V = [(x, y, z0) for x, y in G] + [(x + v[0], y + v[1], z0 + h) for x, y in G]
    F = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return V, F


def sichtbar(V, F, sicht):
    aus = []
    for f in F:
        if len(f) < 3:                       # leere Deckfläche eines spitzen Körpers
            aus.append(False)
            continue
        nn = kreuz(sub(V[f[1]], V[f[0]]), sub(V[f[2]], V[f[0]]))
        aus.append(skal(nn, sicht.d) > 1e-9)
    return aus


def kanten(V, F, sicht):
    """Liste (i, j, sichtbar, umriss) aller Kanten des konvexen Körpers; umriss: genau eine der beiden Flächen sichtbar."""
    vis = sichtbar(V, F, sicht)
    K = {}
    for fi, f in enumerate(F):
        for u in range(len(f)):
            e = tuple(sorted((f[u], f[(u + 1) % len(f)])))
            K.setdefault(e, []).append(vis[fi])
    return [(i, j, any(s), any(s) and not all(s)) for (i, j), s in sorted(K.items())]


def spitz(G, h, q=0.0, z0=0.0):
    """Spitzer Körper oder Stumpf über dem Vieleck G: Die Deckfläche ist G, mit q gestreckt (q = 0: Spitze, die letzte
    Ecke), in der Höhe h über z0. F[0] Boden, F[1] Deckfläche (bei q = 0 leer), F[2:] Seitenflächen."""
    n = len(G)
    V = [(x, y, z0) for x, y in G]
    F = [list(range(n - 1, -1, -1))]
    if q > 0:
        V += [(q * x, q * y, z0 + h) for x, y in G]
        F += [list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    else:
        V.append((0.0, 0.0, z0 + h))
        F += [[]] + [[i, (i + 1) % n, n] for i in range(n)]
    return V, F


def aussen(V, F):
    """Dreht die Flächen eines konvexen Körpers so, dass ihre Normalen nach aussen zeigen (für Körper, die aus
    Eckenlisten von Hand gebaut sind)."""
    m = tuple(sum(P[i] for P in V) / len(V) for i in range(3))
    aus = []
    for f in F:
        nn = kreuz(sub(V[f[1]], V[f[0]]), sub(V[f[2]], V[f[0]]))
        aus.append(list(f) if skal(nn, sub(V[f[0]], m)) > 0 else list(reversed(f)))
    return aus
