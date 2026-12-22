"""Sculpted curtains with tassel tie-backs, and swagged valances."""
import numpy as np

from studio import PI, Mesh, camera, jobs, light, material, mix, noise, render, reset, smooth

H = 10.0


def plaster():
    return material(rough=0.46, sss=0.35, sss_scale=0.06, film=340, coat=0.10, spec=0.45, sheen=0.2,
                    tint=[(0.98, 0.88, 0.93), (0.98, 0.93, 0.96), (0.93, 0.90, 0.99)], tint_scale=0.35)


def studio(**k):
    light(**{**dict(key=1.95, elevation=36, soft=9, fill=0.76, sky=(0.97, 0.87, 0.97)), **k})


def pleat(p):
    """Rounded ridges with narrow valleys."""
    return np.abs(np.cos(p)) ** 0.7


def cord(m, points, r):
    p = np.asarray(points, float)
    a = np.linspace(0, 1, len(p)) * len(p) * 0.22
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    side = np.cross(t, [0, 0, 1.0])
    side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
    up = np.cross(side, t)
    for k in range(3):
        o = a + k * 2 * PI / 3
        m.tube(p + r * 0.55 * (side * np.cos(o)[:, None] + up * np.sin(o)[:, None]), r * 0.62, 10)


def tassel(m, x, y, z, s):
    m.ball(x, y, z, 0.13 * s, 1, 18)
    m.ball(x, y - 0.17 * s, z, 0.085 * s, 1, 14)
    v = np.linspace(0, 1, 60)[:, None]
    a = (np.arange(220) / 220 * 2 * PI)[None]
    r = s * (mix(0.07, 0.17, smooth(0, 0.35, v)) + 0.03 * v) * (1 + 0.10 * np.cos(a * 26 + noise(v * 3, 0, 3)))
    m.grid(x + r * np.cos(a), y - 0.22 * s - v * s * 0.82 + 0.02 * s * noise(a * 5, 0, 4) * v, z + r * np.sin(a), wrap=True)


def curtain(kind, k, view, folds):
    reset()
    m = Mesh()
    v = np.linspace(0, 1, 620)[:, None]
    s = np.linspace(0, 1, 520)[None]
    tie = 0.60
    top, waist, foot = 2.85 * k, 0.62 * k ** 0.5, 1.75 * k
    w = np.where(v < tie, mix(top, waist, smooth(0.02, 1, v / tie) ** 1.25), mix(waist, foot, np.sqrt(smooth(0, 1, (v - tie) / (1 - tie)))))
    bunch = np.exp(-((v - tie) / 0.13) ** 2)
    ruffle = smooth(0.80, 1, v)
    warp = s + 0.022 * noise(v * 3, s * 3, 2) + 0.03 * np.sin(v * 5) * s * (1 - s)
    # Fabric sweeps: outer edge falls straight, inner edge billows before the tie.
    belly = 0.20 * np.exp(-((v - 0.40) / 0.12) ** 2) * s ** 2
    x = warp * w + belly + ruffle ** 2 * (0.20 * noise(s * 7, v * 2, 5) + 0.42 * s) - 0.12
    y = H / 2 - v * (H - 0.55) - 0.55 * s ** 2 * np.exp(-((v - tie + 0.07) / 0.16) ** 2) - ruffle ** 3 * (0.16 * noise(s * 9, 0, 8) - 0.05)
    p = warp * PI * folds + 0.55 * noise(v * 2.2, s * 5, 7)
    deep = mix(0.20, 0.10, bunch)
    z = 0.35 + deep * pleat(p) + 0.05 * noise(s * 30, v * 2, 9) + 0.30 * np.sin(PI * s) * mix(0.5, 1, bunch)
    z = z + ruffle ** 1.5 * (0.34 * noise(s * 8, v * 5, 11) + 0.15)
    m.grid(x, y, z)
    ty = H / 2 - tie * (H - 0.55)
    a = np.linspace(-0.15, PI + 0.1, 170)
    for d in (-0.075, 0.075):
        cord(m, np.stack([0.24 * k + 0.52 * k ** 0.5 * -np.cos(a), ty - 0.10 - 0.18 * np.sin(a) + d + 0.12 * np.cos(a), 0.55 + 0.34 * np.sin(a)], 1), 0.05)
    t = np.linspace(0, 1, 60)
    for dx, L, k in ((0.30, 0.42, 1.05), (0.62, 0.78, 0.95)):
        cord(m, np.stack([0.40 + (dx - 0.40) * t, ty - 0.28 - L * t, 1.0 + 0.05 * np.sin(PI * t)], 1), 0.034)
        tassel(m, dx, ty - 0.28 - L - 0.10, 1.05, k)
    m.build(plaster(), solidify=0.015)
    studio()
    camera(view, H, 170, (view / 2 - 0.1, 0), transparent=True)
    render(f'curtain-{kind}', 84)


def swag(m, cx, y0, w, drop, seed, z0):
    v = np.linspace(0, 1, 260)[:, None]
    u = np.linspace(-1, 1, 300)[None]
    sag = np.cos(u * PI / 2) ** 0.85
    fold = pleat(v ** 0.85 * PI * 5.2 + 0.35 * noise(u * 1.5, v * 3, seed))
    y = y0 - 0.10 * v - drop * v ** 0.92 * sag - 0.03 * noise(u * 6, 0, seed + 1) * v
    x = cx + u * w / 2 * (1 - 0.03 * v)
    m.grid(x, y, z0 + (0.13 * fold + 0.16 * v) * (0.35 + 0.65 * sag) + 0.02 * noise(u * 4, v * 14, seed + 3))
    # Ruffle sewn along the lower edge.
    q = np.linspace(0, 1, 40)[:, None]
    s = np.linspace(-1, 1, 700)[None]
    sg = np.cos(s * PI / 2) ** 0.85
    by = y0 - 0.10 - drop * sg
    wave = np.cos(s * w * 17 + 1.5 * noise(s * 6, 0, seed + 5))
    m.grid(cx + s * w / 2 * 0.97 + 0.02 * wave * q, by - q * (0.17 + 0.025 * noise(s * 20, 0, seed + 6)), z0 + 0.20 + 0.075 * wave * q + 0.03 * q)


def jabot(m, x, y0, L, w, seed, z0):
    v = np.linspace(0, 1, 160)[:, None]
    s = np.linspace(-1, 1, 200)[None]
    ww = w * mix(0.22, 1, smooth(0, 1, v) ** 0.8)
    y = y0 - v * L * (1 - 0.42 * np.abs(s) ** 1.3) - 0.04 * np.cos(s * 15) * v
    m.grid(x + s * ww / 2, y, z0 + 0.10 + 0.15 * v * np.cos(s * 11 + 0.5 * noise(v * 2, 0, seed)) + 0.12 * (1 - s ** 2))
    m.ball(x, y0 + 0.02, z0 + 0.28, 0.115, 0.8, 20)
    for k in range(8):
        a = k / 8 * 2 * PI
        m.ball(x + 0.15 * np.cos(a), y0 + 0.02 + 0.15 * np.sin(a), z0 + 0.22, 0.055, 0.7, 12)


def valance(kind, width, n, height, px):
    reset()
    m = Mesh()
    w = width / n
    top = height / 2 - 0.34
    x = np.linspace(-width / 2 - 0.3, width / 2 + 0.3, 900)
    for dy, r in ((0.24, 0.065), (0.11, 0.04)):
        m.tube(np.stack([x, np.full_like(x, top + dy), np.full_like(x, 0.55)], 1), r, 14)
    v = np.linspace(0, 1, 30)[:, None]
    m.grid(x[None], top + 0.5 - v * 0.75, 0.25 + 0.05 * np.cos(x[None] * 21) * np.ones_like(v))
    for i in range(n):
        swag(m, (i - (n - 1) / 2) * w, top, w * 1.06, height * 0.44, i * 7 + 3, 0.30 + 0.12 * ((i + n // 2) % 2))
    for i in range(n + 1):
        jabot(m, (i - n / 2) * w, top, height * 0.60, w * 0.30, i, 0.62)
    m.build(plaster(), solidify=0.012)
    studio()
    camera(width, height, px, transparent=True)
    render(f'valance-{kind}', 84)


if __name__ == '__main__':
    jobs({'curtain-phone': lambda: curtain('phone', 0.56, 1.95, 6.5), 'curtain-wide': lambda: curtain('wide', 1.0, 3.3, 10.5), 'valance-phone': lambda: valance('phone', 5.6, 3, 1.9, 210), 'valance-wide': lambda: valance('wide', 16.0, 7, 2.3, 130)})
