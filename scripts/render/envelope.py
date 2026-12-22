"""The envelope's petal paper: three layers (flap, sides, pocket) for each screen shape."""
import numpy as np

from studio import FORMATS, PI, Mesh, camera, fbm, jobs, light, material, mix, noise, render, reset, smooth

HEIGHT = 12.0


def petal(m, bx, by, direction, length, spread, z, seed, swirl=0.25, lift=0.10):
    """A fan-shaped petal: fine ribs from the base, thin ruffled rim that stands off the page."""
    q = np.linspace(0.02, 1, 190)[:, None] ** 0.8
    t = np.linspace(-1, 1, 420)[None]
    spread, d = np.radians(spread), np.radians(direction)
    lobes = 0.055 * noise(t * 2.6, 0, seed) + 0.03 * noise(t * 7, 1, seed) + 0.013 * noise(t * 22, 2, seed) + 0.005 * noise(t * 60, 3, seed)
    edge = length * (0.80 + 0.20 * np.sqrt(np.clip(1 - np.abs(t) ** 3.2, 0, 1)) + lobes)
    wander = 0.05 * noise(q * 2.2, t * 1.5, seed + 3)
    a = d + spread * t * (0.72 + 0.28 * q) + swirl * q ** 1.7 + wander * q
    r = q * edge
    rim = smooth(0.70, 1.0, q)
    # Rib lines keep their identity from base to rim, with a little drift.
    along = t * (1 + 0.05 * noise(q * 3, 0, seed))
    ribs = 0.0062 * noise(along * 30, q * 0.8, seed + 5) + 0.0042 * noise(along * 75, q * 1.6, seed + 6) + 0.002 * noise(along * 160, q * 3, seed + 7)
    waves = 0.055 * noise(t * 3.4, q * 1.2, seed + 8) + 0.030 * noise(t * 9, q, seed + 9) + 0.014 * noise(t * 26, q, seed + 10)
    lip = 0.03 * smooth(0.95, 1.0, q) * (0.6 + 0.8 * noise(t * 8, 0, seed + 11))
    side = -0.13 * np.abs(t) ** 5
    h = z + lift * q ** 2.2 + ribs * smooth(0, 0.25, q) + waves * rim * length / 4 + lip + side + 0.03 * fbm(t * 2, q * 2, 3, seed + 12)
    tone = smooth(0.965, 1.0, q) * 0.9 + 0.22 * smooth(0.35, 0.0, q)
    m.grid(bx + r * np.cos(a), by + r * np.sin(a), h, tone=tone)

def layer(kind, width):
    """Petal placement. Fans grow out from the seal on the flap and from the lower right on the pocket."""
    w = width / 2
    k = 1 + 0.25 * smooth(3, 8, w)
    p = []
    if kind == 'flap':
        n = max(1, round((w - 1.2) / 2.5))
        for i in range(n, 0, -1):  # Outer fans first, so the centre lies on top.
            for s in (-1, 1):
                x = s * (0.6 + i * 2.5)
                p += [(x, 2.6 + 0.5 * i, 90 + s * 6, 4.4, 44, s), (x + s * 0.6, 1.2 + 0.4 * i, 90 - s * 40, 4.0, 40, -s), (x + s * 0.5, -0.4 + 0.4 * i, 90 + s * 20, 3.4, 42, s)]
        p += [
            (0.9, 3.7, 74, 4.4, 46, 1), (-0.9, 3.6, 112, 4.4, 46, -1),
            (1.5, 0.9, 58, 4.4, 38, 1), (-1.7, 1.2, 128, 4.4, 40, -1),
            (0.9, -1.4, 52, 4.4, 34, 1), (-0.6, -1.5, 140, 4.4, 34, -1),
            (0.25, -1.0, 96, 5.3, 39, 1), (0.35, -1.2, 47, 3.5, 25, -1), (-0.2, -1.3, 143, 3.3, 24, 1),
            (0.0, -2.0, 92, 2.5, 50, 1),
        ]
    elif kind == 'sides':
        n = max(1, round(w / 2.4))
        for i in range(n):
            for s in (-1, 1):
                x = s * (0.4 + (n - 1 - i) * 2.4)
                p += [(x, -6.4, 90 + s * 8, 4.2, 44, s), (x + s * 1.6, -4.4, 90 + s * 22, 4.3, 42, -s), (x + s * 2.2, -2.4, 90 + s * 30, 4.3, 42, s)]
        for s in (-1, 1):
            p += [(s * (w + 1.4), -0.3, 90 + s * 52, 4.6 * k, 34, s), (s * (w + 1.3), -2.9, 90 + s * 58, 4.6 * k, 32, -s),
                  (s * (w + 1.0), -5.4, 90 + s * 40, 5.0 * k, 32, s), (s * (w + 1.2), -1.6, 90 + s * 78, 3.5 * k, 34, s)]
    else:
        n = max(1, round(w / 2.5))
        for i in range(n, -1, -1):
            for s in (-1, 1):
                p += [(s * i * 2.5 + 0.8, -5.0, 90 - s * 14, 3.6, 44, s), (s * i * 2.5 - 0.5, -7.0, 90 - s * 30, 3.8, 44, -s)]
        p += [
            (0.2, -4.4, 88, 4.7, 46, 1), (-1.5, -5.6, 112, 4.3, 42, -1), (1.6, -5.4, 66, 4.0, 42, 1),
            (2.5, -5.2, 150, 4.6, 26, -1), (2.7, -5.8, 74, 4.0, 34, 1),
            (2.0, -5.6, 122, 5.2, 27, -1), (2.3, -6.1, 96, 4.4, 26, 1), (2.0, -6.4, 146, 4.0, 27, 1), (0.9, -7.6, 108, 3.6, 46, -1),
        ]
    return p


def draw(kind, fmt):
    width = FORMATS[fmt]
    s = reset()
    paper = material(rough=0.45, translucent=0.10, film=300, sheen=0.25, spec=0.4, edge=(0.93, 0.74, 0.66),
                     tint=[(0.96, 0.84, 0.90), (0.96, 0.91, 0.94), (0.88, 0.86, 0.98), (0.97, 0.91, 0.88)], tint_scale=0.35)
    m = Mesh()
    x, y = np.meshgrid(np.linspace(-width, width, 200), np.linspace(-8, 8, 200), indexing='ij')
    m.grid(x, y, 0.03 * fbm(x * 0.7, y * 0.7, 4, 2) - 0.03)
    for i, (px, py, d, length, spread, swirl) in enumerate(layer(kind, width)):
        petal(m, px, py, d, length, spread, 0.02 + i * 0.075, i * 7 + 3 + len(kind), swirl=0.22 * swirl)
    m.build(paper)
    light(key=2.25, elevation=40, soft=9, fill=0.66, sky=(0.95, 0.85, 0.95))
    camera(width + 1.4, HEIGHT, 170 if fmt != 'wide' else 120)
    render(f'{kind}-{fmt}', 84)


jobs({f'{k}-{f}': (lambda k=k, f=f: draw(k, f)) for k in ('flap', 'sides', 'pocket') for f in FORMATS})
