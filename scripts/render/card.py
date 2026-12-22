"""The embossed peony card, and the satin that wraps it, for each screen shape."""
import os
import tempfile

import bpy
import numpy as np
from PIL import Image
from scipy import ndimage

from studio import FORMATS, PI, Mesh, camera, fbm, jobs, light, material, mix, noise, plane, render, reset, save, smooth

HEIGHT = 10.0


def bloom_petal(m, cx, cy, base, z, direction, length, spread, seed, cup, ruffle=1.0):
    """A broad garden petal: smooth hollow body, heart notch, frilled rim that turns up."""
    q = np.linspace(0, 1, 60)[:, None]
    t = np.linspace(-1, 1, 110)[None]
    lobes = ruffle * (0.07 * noise(t * 1.9, 0, seed) + 0.04 * noise(t * 5.5, 1, seed) + 0.012 * noise(t * 15, 5, seed)) - 0.07 * np.exp(-((t - 0.1 * noise(seed, 0, 2)) / 0.13) ** 2)
    edge = length * (0.52 + 0.48 * np.sqrt(np.clip(1 - np.abs(t) ** 2.4, 0, 1)) + lobes)
    a = direction + spread * t * (0.55 + 0.45 * q ** 0.6)
    r = base + q * edge
    veins = 0.012 * noise(t * 13, q * 0.6, seed + 2) + 0.006 * noise(t * 34, q, seed + 3)
    hollow = -0.13 * np.exp(-((q - 0.58) / 0.24) ** 2) * (1 - t ** 2)
    frill = ruffle * (0.075 * noise(t * 3.2, q * 0.7, seed + 4) + 0.035 * noise(t * 8, q, seed + 6)) * q ** 4
    lip = 0.10 * smooth(0.82, 1.0, q)
    h = z + length * (cup * q ** 2 + hollow + veins * q + frill + lip - 0.16 * np.abs(t) ** 3 * q)
    m.grid(cx + r * np.cos(a), cy + r * np.sin(a), h, tone=smooth(0.9, 1, q) * np.ones_like(t))


def peony(m, x, y, R, seed, z=0.02):
    """Rings of ruffled petals closing toward a tight, off-centre heart."""
    rings = [(0.36, 0.64, 7, 0.62), (0.30, 0.55, 6, 0.70), (0.22, 0.47, 6, 0.70), (0.16, 0.38, 5, 0.78), (0.10, 0.30, 5, 0.80), (0.055, 0.225, 4, 0.92), (0.02, 0.165, 4, 0.95), (0.0, 0.10, 3, 1.1)]
    for k, (base, length, n, spread) in enumerate(rings):
        for j in range(n):
            a = (j / n) * 2 * PI + k * 2.4 + seed + 0.22 * noise(j * 1.7, k, seed)
            bloom_petal(m, x + 0.02 * R * k * 0.4, y + 0.02 * R * k * 0.5, base * R, z + R * (0.03 + 0.052 * k + 0.02 * (j % 3)), a,
                        length * R * (1 + 0.16 * noise(j * 2.3, k, seed + 9)), spread * (1 + 0.15 * noise(j * 3.1, k, seed + 4)), seed * 31 + k * 13 + j, 0.05 + 0.03 * k)


def small_flower(m, x, y, R, seed, z=0.03):
    for j in range(5):
        bloom_petal(m, x, y, 0.1 * R, z + 0.02 * (j % 2), j / 5 * 2 * PI + seed, 0.95 * R, 0.56, seed * 7 + j, 0.14, 0.6)
    for j in range(8):
        a = j / 7 * 2 * PI
        r = 0 if j == 7 else 0.15 * R
        m.ball(x + r * np.cos(a), y + r * np.sin(a), z + 0.13 * R, 0.09 * R, n=8)


def leaf(m, x, y, direction, length, width, seed, z=0.02):
    u = np.linspace(0, 1, 90)[:, None]
    v = np.linspace(-1, 1, 41)[None]
    teeth = 1 + 0.09 * (np.abs(((u * 9) % 1) - 0.25) * -1.4 + 0.5) * smooth(0, 0.2, u)
    w = width * np.sin(PI * u ** 0.82) ** 0.8 * teeth
    bend = 0.16 * length * noise(seed, 0.5, 4) * u ** 2
    a, b = u * length, v * w + bend
    veins = -0.055 * np.abs(np.sin((u * 1.1 - np.abs(v) * 0.24) * 24)) ** 7 * smooth(0, 0.15, np.abs(v)) - 0.10 * np.exp(-(v / 0.07) ** 2)
    h = z + width * (0.34 * np.sqrt(np.clip(1 - v ** 2, 0, 1)) + 0.16 * np.abs(v) + veins + 0.12 * noise(u * 3, v, seed)) + 0.05 * length * u ** 2
    c, s = np.cos(direction), np.sin(direction)
    m.grid(x + a * c - b * s, y + a * s + b * c, h)


def spray(m, x, y, direction, length, curl, size, seed, kind='leaf', count=6):
    """A curved stem carrying leaves, berries or both."""
    n = 60
    a = direction + curl * np.linspace(0, 1, n) + 0.12 * noise(np.linspace(0, 3, n), 0, seed)
    px, py = x + np.cumsum(np.cos(a)) * length / n, y + np.cumsum(np.sin(a)) * length / n
    m.tube(np.stack([px, py, np.full(n, 0.03)], 1), np.linspace(0.026, 0.012, n) * size / 0.4)
    for k in range(count):
        f = (k + 0.7) / count
        i = min(n - 1, int(f * n))
        s = size * mix(1, 0.55, f)
        for side in (-1, 1):
            d = a[i] + side * (0.75 + 0.15 * noise(k, side, seed))
            if kind == 'berry' or (kind == 'mixed' and k % 2):
                L = s * 0.62
                q = np.linspace(0, 1, 14)
                m.tube(np.stack([px[i] + q * L * np.cos(d), py[i] + q * L * np.sin(d), np.full(14, 0.03)], 1), 0.010)
                m.ball(px[i] + L * np.cos(d), py[i] + L * np.sin(d), 0.04, 0.040 * size / 0.4, n=9)
                m.ball(px[i] + L * 0.62 * np.cos(d + 0.5), py[i] + L * 0.62 * np.sin(d + 0.5), 0.035, 0.028 * size / 0.4, n=8)
            else:
                leaf(m, px[i], py[i], d, s, s * 0.24, seed * 5 + k * 2 + side)
    leaf(m, px[-1], py[-1], a[-1], size * 0.6, size * 0.12, seed + 50)


def ogee(w, h, inset=0.0):
    """Moorish frame outline, half-width w and half-height h, as a closed loop."""
    k = min(w, h * 0.62)
    q = [((0, 0), None), ((0.24, 0.17), (0.07, 0.17)), ((0.47, 0.30), (0.42, 0.16)), ((0.72, 0.47), (0.67, 0.27)), ((0.88, 0.70), (0.90, 0.48)), ((1.0, 1.02), (1.02, 0.80))]
    pts = []
    wide = w - k
    for (p, c), (p2, c2) in zip(q[:-1], q[1:]):
        u = np.linspace(0, 1, 40, endpoint=False)[:, None]
        a, b, cc = np.array(p), np.array(p2), np.array(c2)
        pts.append((1 - u) ** 2 * a + 2 * u * (1 - u) * cc + u * u * b)
    c = np.concatenate(pts)
    x = c[:, 0] * k + wide * smooth(0, 1, c[:, 0]) * 1.0
    y = h - c[:, 1] * k
    n = max(10, int((y[-1]) * 2 / 0.04))
    x, y = np.append(x, np.full(n, w)), np.append(y, np.linspace(h - 1.02 * k, 0, n))
    right = np.stack([np.append(x, x[::-1][1:]), np.append(y, -y[::-1][1:])], 1)
    loop = np.concatenate([right, np.stack([-right[::-1][1:, 0], right[::-1][1:, 1]], 1)])
    # Even spacing, then slide inward along the normal.
    d = np.append(0, np.cumsum(np.linalg.norm(np.diff(loop, axis=0), axis=1)))
    s = np.linspace(0, d[-1], 1600)
    loop = np.stack([np.interp(s, d, loop[:, 0]), np.interp(s, d, loop[:, 1])], 1)
    if inset:
        t = np.gradient(loop, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
        side = np.sign(loop[:, 0])
        loop = loop + inset * np.stack([t[:, 1], -t[:, 0]], 1)
        loop[loop[:, 0] * side < 0, 0] = 0  # Meet cleanly at the points of the arch.
    return loop


FRAME = {'phone': (1.70, 3.40), 'tablet': (2.35, 3.75), 'wide': (3.2, 4.0)}


def flowers(m, fmt):
    w = FORMATS[fmt] / 2
    if fmt == 'wide':
        for s, up in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
            x0, y0 = s * (w - 2.3), up * 2.9
            out, h = (0 if s > 0 else PI), up * PI / 2
            spray(m, x0, y0, h * 0.18 + (PI if s > 0 else 0), 3.0, s * up * 0.5, 0.75, 3 + s + up, 'leaf', 6)
            spray(m, x0, y0, -h, 3.0, s * up * 0.55, 0.62, 9 + s + up, 'mixed', 7)
            spray(m, x0, y0, h * 0.75 + (PI if s > 0 else 0) * 1, 2.2, 0.5 * s * up, 0.55, 13 + s, 'berry', 6)
            spray(m, x0, y0, out + 0.5 * s * up, 2.2, -0.4, 0.62, 17 + up, 'leaf', 5)
            spray(m, x0, y0, out - 0.7 * s * up, 2.4, 0.5, 0.6, 23 + up, 'mixed', 5)
            small_flower(m, s * (w - 4.6), up * 4.05, 0.42, 1 + s)
            small_flower(m, s * (w - 0.9), up * 0.75, 0.42, 4 + s)
            small_flower(m, s * (w - 3.2), up * 1.35, 0.34, 6 + s)
            peony(m, s * (w - 1.2), up * 4.3, 0.95, 5 + s * up)
            peony(m, x0, y0, 1.5, 1.7 + s + up * 0.6)
        return
    k = 1.0 if fmt == 'phone' else 1.3
    # Sprays first; blooms sit on top of them.
    for s in (-1, 1):
        tilt = 0.35 * s
        spray(m, s * (w - 0.44 * k), 2.9, -PI / 2 + tilt * 0.1, 2.5 * k, 0, 0.36 * k, 2 + s, 'mixed', 9)
        spray(m, s * (w - 0.46 * k), -2.7, PI / 2 - tilt * 0.1, 2.6 * k, 0, 0.36 * k, 6 + s, 'mixed', 9)
    A, B, C, D = (-w + 0.88 * k, 3.72), (w - 0.70 * k, 4.10), (-w + 1.12 * k, -4.00), (w - 0.66 * k, -3.45)
    spray(m, *A, 0.75, 1.55 * k, -0.7, 0.42 * k, 11, 'berry', 6)
    spray(m, *A, 1.45, 1.2 * k, 0.3, 0.40 * k, 12, 'leaf', 4)
    spray(m, *A, -2.0, 1.35 * k, 0.35, 0.42 * k, 14, 'leaf', 5)
    spray(m, *B, 2.75, 1.7 * k, 0.35, 0.42 * k, 15, 'berry', 6)
    spray(m, *B, 3.45, 1.4 * k, -0.3, 0.40 * k, 16, 'leaf', 5)
    spray(m, *B, -1.75, 1.8 * k, 0.3, 0.44 * k, 17, 'leaf', 5)
    spray(m, *C, -0.05, 2.0 * k, -0.1, 0.46 * k, 18, 'leaf', 5)
    spray(m, *C, -0.75, 1.5 * k, 0.5, 0.40 * k, 19, 'berry', 5)
    spray(m, *C, 2.1, 1.5 * k, -0.4, 0.40 * k, 20, 'leaf', 4)
    spray(m, *D, -1.9, 1.7 * k, 0.35, 0.44 * k, 21, 'leaf', 5)
    spray(m, *D, 3.75, 1.4 * k, 0.3, 0.40 * k, 22, 'berry', 5)
    spray(m, *D, 1.45, 1.3 * k, -0.1, 0.42 * k, 23, 'leaf', 4)
    for s in (-1, 1):
        small_flower(m, s * (w - 0.40 * k), 0.75 - 0.5 * s, 0.29 * k, 1 + s)
        small_flower(m, s * (w - 0.40 * k), -1.35 - 0.3 * s, 0.25 * k, 4 + s)
    peony(m, *A, 0.88 * k, 1.1)
    peony(m, *B, 0.86 * k, 2.3)
    peony(m, *C, 0.90 * k, 3.9)
    peony(m, *D, 0.84 * k, 5.2)


def relief(fmt, mat, flat=0.8):
    m = Mesh()
    flowers(m, fmt)
    first = len(m.v)
    w, h = FRAME[fmt]
    r = 1.0 if fmt == 'phone' else 1.2
    for inset, radius in ((0, 0.052 * r), (0.115 * r, 0.026 * r)):
        o = ogee(w, h, inset)
        m.tube(np.append(o, np.zeros((len(o), 1)), 1), radius, 12, 0.8)
    beads = ogee(w, h, 0.215 * r)
    length = np.linalg.norm(np.diff(beads, axis=0), axis=1).sum()
    n = int(length / (0.098 * r))
    for i in range(n):
        x, y = beads[int(i / n * len(beads))]
        m.ball(x, y, 0.008, 0.032 * r, n=8)
    for a in m.v:
        a[:, 2] *= flat
    for a in m.v[:first]:
        a[:, 2] *= 0.72
    return m.build(mat, 'relief')


def ppu(fmt):
    return {'phone': 230, 'tablet': 190, 'wide': 132}[fmt]


def lift(im):
    """Opens the shadows a little: white porcelain, not grey."""
    a = np.asarray(im.convert('RGB')).astype(float) / 255
    return Image.fromarray((a ** np.array([0.70, 0.76, 0.72]) * 255).astype(np.uint8))


def card(fmt):
    reset()
    porcelain = material(rough=0.40, sss=0.4, sss_scale=0.06, film=330, coat=0.15, spec=0.45,
                         tint=[(0.98, 0.86, 0.92), (0.98, 0.91, 0.95), (0.92, 0.89, 0.99)], tint_scale=0.22)
    plane(porcelain)
    relief(fmt, porcelain)
    light(key=2.0, elevation=37, soft=9, fill=0.76, sky=(0.97, 0.87, 0.97))
    camera(FORMATS[fmt], HEIGHT, ppu(fmt))
    save(lift(render()), f'card-{fmt}', 86)


def height_map(fmt, res):
    """Height of the relief seen from above."""
    s = reset()
    m = bpy.data.materials.new('z')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    g, sep, em = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeEmission')
    l.new(g.outputs['Position'], sep.inputs[0])
    l.new(sep.outputs['Z'], em.inputs[0])
    l.new(em.outputs[0], n['Material Output'].inputs[0])
    plane(m)
    relief(fmt, m)
    camera(FORMATS[fmt], HEIGHT, res)
    s.render.resolution_x, s.render.resolution_y = round(FORMATS[fmt] * res), round(HEIGHT * res)
    s.cycles.samples, s.cycles.use_denoising = 4, False
    s.view_settings.view_transform = 'Raw'
    s.render.image_settings.file_format = 'OPEN_EXR'
    s.render.image_settings.color_depth = '32'
    path = os.path.join(tempfile.gettempdir(), f'z-{os.getpid()}.exr')
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = 'Non-Color'
    z = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4)[..., 0]
    os.remove(path)
    return z.T  # indexed [x, y], y upward


def folds(p, q, sharp, seed):
    """Soft pleats running along q."""
    return (1 - np.abs(noise(p, q, seed))) ** sharp


def drape(z, x, y, w):
    """Cloth pulled over the relief: bridges hollows, keeps crests, adds tension folds."""
    c = ndimage.gaussian_filter(ndimage.grey_closing(z, 5), 1.5)
    warp = fbm(x * 0.3, y * 0.3, 2, 8) * 1.4
    d = np.hypot(x / 1.4, y)
    # Gathers fan out from the ribbon to both sides.
    side = np.hypot(x, 0.6)
    fan = folds(y / (0.25 + side * 0.34) * 2.4, side * 0.25 + 5 * np.sign(x), 3, 5) * 0.075 * np.exp(-(y / 1.1) ** 2) * smooth(0.05, 1.2, np.abs(x))
    p, q = x * 0.5 + y * 0.92 + warp, x * 0.92 - y * 0.5
    long = folds(p * 0.8, q * 0.14, 4, 11) * 0.13 + folds(p * 1.7 + 0.4 * warp, q * 0.25, 5, 12) * 0.05
    near = np.maximum(smooth(w * 0.5, w, np.abs(x)), smooth(3.2, 5, np.abs(y)))
    corner = folds((x * np.tanh(y * 3) + y * np.tanh(x * 3) * 0.6) * 1.1 + warp, (x - y) * 0.15, 4, 14) * 0.24 * smooth(3.6, 5.2, np.abs(y)) * smooth(0.1, 0.9, np.abs(x) / w)
    return c * 0.95 + fan + long * (0.22 + 0.5 * near) * (0.4 + 0.6 * smooth(0.5, 2.5, d)) + corner + 0.05 * fbm(x * 0.6, y * 0.6, 3, 20)


def satin(fmt):
    res = {'phone': 190, 'tablet': 150, 'wide': 100}[fmt]
    z = height_map(fmt, res)
    w = FORMATS[fmt] / 2
    x = (np.arange(z.shape[0]) + 0.5) / res - w
    y = (np.arange(z.shape[1]) + 0.5) / res - HEIGHT / 2
    x, y = np.meshgrid(x, y, indexing='ij')
    h = drape(z, x, y, w)
    reset()
    m = Mesh()
    m.grid(x, y, h)
    cloth = material(rough=0.40, film=360, sheen=0.4, metal=0.22, spec=0.55, sss=0.2,
                     tint=[(0.96, 0.78, 0.84), (0.97, 0.86, 0.90), (0.88, 0.83, 0.97), (0.98, 0.87, 0.85)], tint_scale=0.5)
    m.build(cloth)
    light(bands=True, key=1.75, elevation=40, soft=14, fill=0.66, sky=(0.98, 0.86, 0.95))
    camera(FORMATS[fmt], HEIGHT, ppu(fmt))
    render(f'satin-{fmt}', 86)


if __name__ == '__main__':
    jobs({f'{n}-{f}': (lambda fn=fn, f=f: fn(f)) for n, fn in (('card', card), ('satin', satin)) for f in FORMATS})
