"""Kleine Graphen fuer die Kompetenzmatrix: Koordinatensystem mit Gitter, Kurven und Punkten als SVG."""
import html

KURVE, PUNKT, ACHSE, GITTER = '#1a4f8a', '#b85c00', '#444', '#d9d4c8'


def zahl(v):
    return f'{v:g}'.replace('-', '−')


def bild(alt, fenster, kurven=(), punkte=(), schritt=(1, 1), einheit=None, achsen=('x', 'y'), text=(1, 1)):
    """fenster (xmin, xmax, ymin, ymax); kurven: Funktionen oder (Funktion, von, bis); punkte: (x, y) oder
    (x, y, Beschriftung, dx, dy); schritt: Gitterweite; einheit: Pixel je Einheit (x, y); text: jede n-te Zahl."""
    x0, x1, y0, y1 = fenster
    ex, ey = einheit or (22, 22)
    r = 12
    b, h = (x1 - x0) * ex + 2 * r, (y1 - y0) * ey + 2 * r

    def X(x):
        return r + (x - x0) * ex

    def Y(y):
        return r + (y1 - y) * ey
    t = [f'<svg class="km-bild" viewBox="0 0 {b:g} {h:g}" style="max-width:{b:g}px" role="img" aria-label="{html.escape(alt)}">']
    nx, ny = int(-(-x0 // schritt[0])), int(-(-y0 // schritt[1]))
    xs = [i * schritt[0] for i in range(nx, int(x1 // schritt[0]) + 1)]
    ys = [i * schritt[1] for i in range(ny, int(y1 // schritt[1]) + 1)]
    d = ''.join(f'M{X(x):.1f} {Y(y0):.1f}V{Y(y1):.1f}' for x in xs) + ''.join(f'M{X(x0):.1f} {Y(y):.1f}H{X(x1):.1f}' for y in ys)
    t.append(f'<path d="{d}" stroke="{GITTER}" stroke-width="1" fill="none"/>')
    t.append(f'<path d="M{X(x0) - 6:.1f} {Y(0):.1f}H{X(x1) + 8:.1f}m-6 -3.5l6 3.5l-6 3.5M{X(0):.1f} {Y(y0) + 6:.1f}V{Y(y1) - 8:.1f}m-3.5 6l3.5 -6l3.5 6" '
             f'stroke="{ACHSE}" stroke-width="1.3" fill="none"/>')
    for k in kurven:
        f, von, bis = k if isinstance(k, tuple) else (k, x0, x1)
        d, an = '', False
        for i in range(401):
            x = von + (bis - von) * i / 400
            y = f(x)
            if y0 - 0.02 * (y1 - y0) <= y <= y1 + 0.02 * (y1 - y0):
                d += f'{"L" if an else "M"}{X(x):.1f} {Y(y):.1f}'
                an = True
            else:
                an = False
        t.append(f'<path d="{d}" stroke="{KURVE}" stroke-width="2.4" fill="none" stroke-linejoin="round"/>')
    halo = 'paint-order="stroke" stroke="#fff" stroke-width="3"'
    t.append(f'<g font-size="10" fill="{ACHSE}" {halo}>')
    t += [f'<text x="{X(x):.1f}" y="{Y(0) + 12:.1f}" text-anchor="middle">{zahl(x)}</text>'
          for x in xs if x != 0 and (x / schritt[0]) % text[0] == 0 and x < x1]
    t += [f'<text x="{X(0) - 5:.1f}" y="{Y(y) + 3.5:.1f}" text-anchor="end">{zahl(y)}</text>'
          for y in ys if y != 0 and (y / schritt[1]) % text[1] == 0 and y < y1]
    t.append(f'<text x="{X(x1):.1f}" y="{Y(0) + 13:.1f}" text-anchor="middle" font-style="italic" font-size="12">{achsen[0]}</text>'
             f'<text x="{X(0) + 7:.1f}" y="{Y(y1) + 5:.1f}" font-style="italic" font-size="12">{achsen[1]}</text></g>')
    for p in punkte:
        t.append(f'<circle cx="{X(p[0]):.1f}" cy="{Y(p[1]):.1f}" r="4" fill="{PUNKT}"/>')
        if len(p) > 2:
            t.append(f'<text x="{X(p[0]) + p[3]:.1f}" y="{Y(p[1]) + p[4]:.1f}" font-size="11" font-weight="700" fill="{PUNKT}" {halo}>{p[2]}</text>')
    return ''.join(t) + '</svg>'
