"""Raumbilder für das Leitprogramm Prismen und Zylinder (SP 4.2a): senkrechte Parallelprojektion in Python — für die
Clips (clips.py), die Figuren der Seite (seite.py) und die Zahlenprüfung (zahlen.py). Dieselbe Rechnung steht in
seite.js (Sicht, prisma, netz); zahlen.py vergleicht beide an Stichproben nicht — die Bilder werden angesehen.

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


def netz(G, h, t, deckel=True, boden=True):
    """Netz eines geraden Prismas, zu t = 0 … 1 aufgeklappt: Liste (art, [Raumpunkte]). Die Seitenfläche über der
    Kante 0 (vorn) bleibt stehen; die übrigen biegen sich links und rechts von ihr in ihre Ebene, Boden und Deckel
    klappen um ihre Kante an der Fläche 0 nach unten und oben. art: 'seite', 'boden', 'deckel'."""
    n = len(G)
    def aussen(i):
        a, b, c = G[i], G[(i + 1) % n], G[(i + 2) % n]
        w1 = math.atan2(b[1] - a[1], b[0] - a[0])
        w2 = math.atan2(c[1] - b[1], c[0] - b[0])
        return (w2 - w1 + math.pi) % (2 * math.pi) - math.pi
    lang = [math.hypot(G[(i + 1) % n][0] - G[i][0], G[(i + 1) % n][1] - G[i][1]) for i in range(n)]
    rechts = (n - 1) // 2 + (n - 1) % 2          # Kanten 1 … rechts liegen rechts der Kante 0, die übrigen links
    fl = []
    # Kante 0
    A, B = G[0], G[1]
    w = math.atan2(B[1] - A[1], B[0] - A[0])
    def seite(P, Q):
        return [(P[0], P[1], 0), (Q[0], Q[1], 0), (Q[0], Q[1], h), (P[0], P[1], h)]
    fl.append(('seite', seite(A, B)))
    P, ww = B, w
    for i in range(1, rechts + 1):
        ww += aussen(i - 1) * (1 - t)
        Q = (P[0] + lang[i] * math.cos(ww), P[1] + lang[i] * math.sin(ww))
        fl.append(('seite', seite(P, Q)))
        P = Q
    P, ww = A, w
    for i in range(n - 1, rechts, -1):
        ww -= aussen(i) * (1 - t)
        Q = (P[0] - lang[i] * math.cos(ww), P[1] - lang[i] * math.sin(ww))
        fl.append(('seite', seite(Q, P)))
        P = Q
    # Boden und Deckel: um die Kante 0 gedreht; im Körper liegen sie waagrecht (Winkel 0), im Netz in der Ebene der
    # Fläche 0 (Boden nach unten, Deckel nach oben geklappt: 90°).
    ex = ((B[0] - A[0]) / lang[0], (B[1] - A[1]) / lang[0])
    ey = (-ex[1], ex[0])                          # ins Innere
    ph = math.pi / 2 * t
    for art, z, vz in (('boden', 0, -1), ('deckel', h, 1)):
        if (art == 'boden' and not boden) or (art == 'deckel' and not deckel):
            continue
        pkt = []
        for x, y in G:
            u = (x - A[0]) * ex[0] + (y - A[1]) * ex[1]
            s = (x - A[0]) * ey[0] + (y - A[1]) * ey[1]
            pkt.append((A[0] + u * ex[0] + s * math.cos(ph) * ey[0], A[1] + u * ex[1] + s * math.cos(ph) * ey[1],
                        z + vz * s * math.sin(ph)))
        fl.append((art, pkt))
    return fl


def netzsicht(az, el, t, **kw):
    """Die Ansicht dreht sich beim Aufklappen in die Frontale (t = 1: az = 0, el = 0)."""
    return Sicht(az * (1 - t), el * (1 - t), **kw)
