"""The satin bow untying itself, as a sequence of transparent frames, plus the pleated band behind it.

Timing mirrors src/three/timeline.ts: seconds since the tap.
"""
import numpy as np
from PIL import Image

from studio import PI, Mesh, camera, fbm, jobs, light, material, mix, noise, plane, render, reset, save, smooth

START, END, COUNT = 4.8, 6.9, 48
WIDTH, HEIGHT, CENTER = 4.8, 5.6, (0.0, -1.25)
PX = 200


def ramps(t):
    return dict(loop_l=1 - smooth(5.0, 6.2, t), loop_r=1 - smooth(4.85, 5.95, t), tail_r=1 - smooth(4.8, 5.9, t), tail_l=1 - smooth(5.5, 6.7, t), knot=1 - smooth(6.45, 6.9, t))


def satin(alpha=1.0):
    return material(rough=0.36, film=370, sheen=0.5, metal=0.10, spec=0.55, translucent=0.30, trans_color=(1, 0.86, 0.86), alpha=alpha,
                    tint=[(0.97, 0.82, 0.86), (0.98, 0.89, 0.91), (0.90, 0.86, 0.98), (0.99, 0.90, 0.87)], tint_scale=0.9)


def pleats(s, along, seed, tight):
    """Creases that start at the knot and soften as the ribbon opens out."""
    return tight * (0.105 * noise(s * 2.6, along * 0.9, seed) + 0.045 * noise(s * 6, along * 1.6, seed + 1) + 0.010 * noise(s * 15, along * 2.6, seed + 2))


def loop(m, side, size, seed):
    """A soft teardrop seen from slightly below: the front strand sags, the back one arches over it."""
    if size < 0.02:
        return
    a = np.linspace(0, 1, 300)[:, None]  # knot, out along the front, round the end, back behind
    s = np.linspace(-1, 1, 150)[None]
    near = np.minimum(a, 1 - a)
    belly = np.sin(PI * a) ** 0.72
    wide = 0.11 + 0.36 * smooth(0, 0.36, near) * (0.35 + 0.65 * size)
    reach = 1.80 * size * belly * (1 + 0.05 * noise(s * 1.5, 0, seed) - 0.10 * s * side)
    arch = np.sin(2 * PI * a)  # +1 on the front strand, -1 behind
    lift = 0.34 if side > 0 else 0.02
    y = lift * reach - 0.26 * size * arch - 0.13 * reach ** 2 * size + s * wide * (1 - 0.35 * np.sin(PI * a) ** 6) + 0.07 * size * noise(a * 3, s, seed + 7) * belly
    x = 0.10 + reach
    z = 0.34 + 0.34 * size * np.cos(PI * a) * (0.3 + 0.8 * belly) + 0.20 * size * belly + s * 0.16 * arch * size
    tight = 1 - 0.55 * smooth(0.0, 0.40, near)
    z = z + pleats(s, a * 2.4, seed, tight * (0.5 + 0.5 * size)) + 0.09 * size * belly * noise(a * 5, s * 1.4, seed + 9)
    m.grid(side * x, y, np.maximum(z, 0.03 + 0.02 * np.abs(s)))


def tail(m, side, amount, length, seed):
    """Wide ribbon falling in an S, rolling over on itself about half way down."""
    if amount < 0.02:
        return
    v = np.linspace(0, 1, 340)[:, None]
    s = np.linspace(-1, 1, 150)[None]
    L = length * amount
    w = mix(0.10, 0.52, smooth(0, 0.5, v)) * (0.45 + 0.55 * amount) * smooth(0, 0.3, amount)
    sway = side * (0.36 * L * v + 0.26 * np.sin(v * 5.0 + 0.4 * side) * v * amount)
    roll = amount * (0.72 * np.sin(v * 4.4 + 0.6 * side) * smooth(0.0, 0.5, v) + 0.15 * noise(v * 3, 0, seed))
    x = sway + s * w * np.cos(roll)
    y = -0.10 - v * L * (1 - 0.06 * s * side) - s * side * 0.34 * v ** 4 * amount + 0.10 * s * np.sin(roll) * v
    ripple = 0.10 * noise(v * 4.5, s * 1.3, seed + 5) * smooth(0.1, 0.5, v)
    z = 0.26 + 0.16 * np.sin(v * 5 + side) * v + s * w * np.sin(roll) * 0.75 + ripple + pleats(s, v * 2.6, seed, 1 - 0.55 * smooth(0, 0.6, v))
    m.grid(x, y, 0.03 + np.logaddexp(0, z * 14) / 14)  # Rests on the card without a hard crease.


def knot(m, size, seed=4):
    if size < 0.03:
        return
    # Three wraps of folded ribbon, slightly crossed.
    for k, (tilt, dx, r) in enumerate(((-0.16, -0.07, 0.94), (0.20, 0.08, 1.0), (0.02, 0.0, 1.04))):
        a = np.linspace(-0.62 * PI, 0.62 * PI, 100)[:, None]
        s = np.linspace(-1, 1, 70)[None]
        ry, rz, w = 0.27 * size * r, 0.44 * size * r, 0.135 * size
        c = pleats(s, a * 0.5, seed + k * 5, 0.30) * size - 0.06 * s ** 4 * size
        y = np.sin(a) * (ry + c)
        x = dx * size + s * w * (1 - 0.25 * np.abs(np.sin(a)) ** 2) + tilt * y
        m.grid(x, y, 0.18 + np.cos(a) * (rz + c))


def warm(im):
    """Cast shadows come out black; tint them mauve and lighten them to suit porcelain."""
    a = np.asarray(im.convert('RGBA')).astype(float)
    shade = np.clip(1 - a[..., :3].max(-1) / 120, 0, 1)
    a[..., :3] = a[..., :3] * (1 - shade[..., None]) + np.array([132, 88, 112.0]) * shade[..., None]
    a[..., 3] *= 1 - 0.30 * shade
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def frame(i, name=None):
    t = START + (END - START) * i / (COUNT - 1)
    r = ramps(t)
    reset()
    m = Mesh()
    tail(m, 1, float(r['tail_r']), 3.0, 21)
    tail(m, -1, float(r['tail_l']), 3.6, 34)
    loop(m, 1, float(r['loop_r']), 5)
    loop(m, -1, float(r['loop_l']), 9)
    knot(m, float(r['knot']))
    if not m.v:
        m.ball(0, 0, -5, 0.01)
    m.build(satin())
    floor = plane(material(), 0)
    floor.is_shadow_catcher = True
    light(bands=True, key=1.55, elevation=50, soft=24, fill=0.92, sky=(1.0, 0.90, 0.95))
    camera(WIDTH, HEIGHT, PX, CENTER, transparent=True)
    save(warm(render()), name or f'bow/{i:02d}', 80)


def band(kind, length):
    """Half the band: gathered at the knot (left edge), fanned at the card's edge."""
    reset()
    m = Mesh()
    a = np.linspace(0, 1, 420)[:, None]
    s = np.linspace(-1, 1, 260)[None]
    w = mix(0.10, 0.74, a ** 0.8)
    fold = sum(amp * noise(s * f, a * d, sd) for f, d, amp, sd in ((3.2, 0.7, 0.13, 3), (7, 1.0, 0.09, 5), (15, 1.4, 0.035, 8)))
    z = 0.20 + fold * (0.55 + 0.45 * a) + 0.05 * (1 - s ** 2) + 0.02 * fbm(a * 5, s * 2, 3, 6)
    m.grid(a * length, s * w + 0.04 * noise(a * 2.5, s, 9) * a, np.maximum(z, 0.02))
    m.build(satin())
    floor = plane(material(), 0)
    floor.is_shadow_catcher = True
    light(bands=True, key=1.55, elevation=50, soft=24, fill=0.92, sky=(1.0, 0.90, 0.95))
    camera(length, 2.0, 230 if kind == 'phone' else 130, (length / 2, 0), transparent=True)
    save(warm(render()), f'band-{kind}', 86)


if __name__ == '__main__':
    table = {f'{i}': (lambda i=i: frame(i)) for i in range(COUNT)}
    table |= {'band-phone': lambda: band('phone', 3.3), 'band-wide': lambda: band('wide', 9.0)}
    jobs(table)
