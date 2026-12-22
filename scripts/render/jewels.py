"""Mother-of-pearl, bead sprites for the border, and the countdown plaque."""
import bpy
import numpy as np
from PIL import Image

from card import leaf, small_flower
from studio import PI, SCALE, Mesh, camera, fbm, jobs, light, material, mix, noise, render, reset, save, smooth


def nacre():
    """Painted directly: pale shell colours bent around growth lines, with a soft sheen."""
    w, h = round(1300 * SCALE), round(1900 * SCALE)
    x, y = np.meshgrid(np.linspace(0, 4, w), np.linspace(0, 4 * h / w, h))
    wx = x + 0.9 * fbm(x * 0.55, y * 0.55, 2, 1)
    wy = y + 0.9 * fbm(x * 0.55, y * 0.55, 2, 2)
    grow = wx * 0.55 + wy * 1.0 + 0.55 * fbm(wx * 0.7, wy * 0.7, 3, 3)
    hue = (grow * 0.42 + 0.35 * fbm(wx * 0.9, wy * 0.9, 3, 4)) % 1
    stops = np.array([(255, 247, 250), (253, 222, 234), (255, 238, 226), (245, 246, 252), (222, 228, 250), (236, 222, 248), (255, 247, 250)], float)
    k = hue * (len(stops) - 1)
    i = np.clip(k.astype(int), 0, len(stops) - 2)
    f = smooth(0, 1, k - i)[..., None]
    c = stops[i] * (1 - f) + stops[i + 1] * f
    # Growth lines: long, thin, slightly broken.
    height = 0.36 * noise(grow * 9, wx * 0.5, 5) + 0.17 * noise(grow * 26, wx * 0.9, 6) + 0.10 * noise(grow * 70, wx * 1.6, 7) + 0.9 * fbm(wx * 0.8, wy * 0.8, 2, 8)
    gy, gx = np.gradient(height)
    lit = -(gx * 0.5 + gy * 0.86) * w / 4 * 0.055
    glow = smooth(0.15, 0.75, fbm(wx * 0.6 + 4, wy * 0.6, 3, 9))
    c = mix(c, 255, 0.36 + 0.28 * glow[..., None]) + 13 * np.tanh(lit * 1.3)[..., None] * np.array([1.0, 1.1, 0.9])
    save(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)), 'nacre', 84)


def pearl_light():
    light(bands=True, key=1.6, elevation=46, soft=7, fill=0.62, sky=(0.92, 0.80, 0.94))


def bead(kind):
    reset()
    m = Mesh()
    if kind == 'pearl':
        m.ball(0, 0, 0, 0.92, 1, 60)
        ob = m.build(material(color=(0.97, 0.90, 0.93), rough=0.17, sss=0.3, film=420, coat=0.8, spec=0.7))
    elif kind == 'crystal':
        # Brilliant cut seen from above: table, crown facets, girdle.
        for r0, z0, r1, z1, off in ((0, 0.55, 0.46, 0.55, 0), (0.46, 0.55, 0.72, 0.36, 0.5), (0.72, 0.36, 0.93, 0.0, 0)):
            a = np.arange(8) / 8 * 2 * PI
            A = np.stack([a + (0 if off == 0 else PI / 8) * 0, a + PI / 8 * (1 if off else 0)])
            R = np.array([[r0], [r1]]) * np.ones((1, 8))
            Z = np.array([[z0], [z1]]) * np.ones((1, 8))
            m.grid(R * np.cos(A), R * np.sin(A), Z, wrap=True)
        ob = m.build(material(color=(1.0, 0.98, 1.0), rough=0.05, metal=0.45, film=420, spec=0.9))
        ob.data.polygons.foreach_set('use_smooth', np.zeros(len(ob.data.polygons), bool))
    else:
        small_flower(m, 0, 0, 0.80, 3)
        ob = m.build(material(rough=0.35, sss=0.35, film=340, coat=0.3, tint=[(0.99, 0.88, 0.93), (0.96, 0.92, 0.99)]))
    pearl_light()
    camera(2, 2, 72, transparent=True)
    im = render()
    save(im, f'bead-{kind}', 90)


def spiral(m, x, y, start, turns, size, hand, r=0.075, z=0.30):
    """A scroll that curls in on itself and ends in a bead."""
    t = np.linspace(0, 1, 160)
    a = start + hand * turns * 2 * PI * t ** 0.85
    rad = size * (1 - t) ** 0.9 + 0.05 * size
    # Anchor the outer end at (x, y).
    cx, cy = x - rad[0] * np.cos(a[0]), y - rad[0] * np.sin(a[0])
    p = np.stack([cx + rad * np.cos(a), cy + rad * np.sin(a), z + 0.10 * t], 1)
    m.tube(p, r * (1.15 - 0.55 * t) * smooth(-0.10, 0.10, t), 16)
    m.ball(p[-1, 0], p[-1, 1], z + 0.13, r * 1.35, 0.9, 18)
    return cx, cy


def plaque():
    W, HT = 8.4, 3.5
    reset()
    m = Mesh()
    w, h = 3.62, 1.12
    # Body with softly dished centre.
    n = 520
    a = np.arange(n) / n * 2 * PI

    def rim(k):
        e = 0.17
        cx, sy = np.cos(a), np.sin(a)
        bx = np.sign(cx) * np.abs(cx) ** e * (w - k)
        by = np.sign(sy) * np.abs(sy) ** e * (h - k)
        return bx, by * (1 + 0.10 * np.exp(-(bx / 0.9) ** 2))
    q = np.linspace(0, 1, 40)[:, None]
    bx, by = rim(0)
    m.grid(q * bx, q * by, 0.12 + 0.10 * smooth(0.80, 0.94, q) - 0.2 * smooth(0.97, 1, q), wrap=True)
    for k, r, z in ((0.0, 0.085, 0.24), (0.14, 0.035, 0.24), (0.24, 0.022, 0.20)):
        x, y = rim(k)
        m.tube(np.stack([np.append(x, x[0]), np.append(y, y[0]), np.full(n + 1, z)], 1), r, 14)
    x, y = rim(0.19)
    d = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    for s in np.arange(0, d[-1], 0.085):
        m.ball(np.interp(s, d, x), np.interp(s, d, y), 0.23, 0.026, 1, 8)
    # Corner and centre ornament.
    for sx in (-1, 1):
        for sy in (-1, 1):
            hand = sx * sy
            X, Y = sx * w, sy * h
            ang = lambda deg: np.arctan2(sy * np.sin(np.radians(deg)), sx * np.cos(np.radians(deg)))
            spiral(m, X - sx * 1.05, Y + sy * 0.03, ang(150), 1.15, 0.33, -hand)
            spiral(m, X - sx * 0.02, Y - sy * 0.72, ang(-60), 1.15, 0.30, hand)
            for deg, L in ((45, 0.62), (12, 0.50), (78, 0.50), (-14, 0.36), (104, 0.36)):
                leaf(m, X - sx * 0.14, Y - sy * 0.14, ang(deg), L, L * 0.24, 5 + deg, 0.30)
            small_flower(m, X - sx * 0.14, Y - sy * 0.14, 0.27, 7 + sx + 2 * sy, z=0.36)
            spiral(m, sx * 0.30, sy * (h + 0.10), ang(150), 1.2, 0.27, -hand, 0.06)
            spiral(m, sx * 0.62, sy * (h + 0.10), ang(100), 1.1, 0.20, hand, 0.05)
            for deg, L in ((20, 0.55), (48, 0.44)):
                leaf(m, sx * 0.85, sy * (h + 0.06), ang(deg - 14), L, L * 0.24, 20 + deg, 0.24)
    for sy in (-1, 1):
        for k in range(7):  # Shell
            f = (k - 3) / 3
            leaf(m, 0, sy * (h + 0.02), sy * PI / 2 + f * 1.15, 0.52 * (1 - 0.22 * abs(f)), 0.10, 40 + k, 0.36)
        m.ball(0, sy * (h + 0.06), 0.46, 0.095, 0.9, 20)
    m.build(material(rough=0.42, sss=0.3, film=330, coat=0.12, tint=[(0.99, 0.93, 0.96), (0.97, 0.95, 1.0)]))
    light(key=2.1, elevation=38, soft=8, fill=0.80, sky=(0.95, 0.91, 1.0))
    camera(W, HT, 150, transparent=True)
    render('plaque', 86)


if __name__ == '__main__':
    jobs({'nacre': nacre, 'bead-pearl': lambda: bead('pearl'), 'bead-crystal': lambda: bead('crystal'), 'bead-flower': lambda: bead('flower'), 'plaque': plaque})
