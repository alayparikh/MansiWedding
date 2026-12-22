"""Pencil and watercolour pictures of the venue and the outfits, drawn from 3D models."""
import math

import bpy
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

from studio import PI, SCALE, Mesh, fbm, jobs, light, material, mix, noise, render, reset, save, smooth


def pencil(color=(0.075, 0.04, 0.06), thickness=1.5):
    s = bpy.context.scene
    s.render.use_freestyle = True
    f = s.view_layers[0].freestyle_settings
    f.crease_angle = math.radians(140)
    f.as_render_pass = False
    for old in list(f.linesets):
        f.linesets.remove(old)
    ls = f.linesets.new('pencil')
    ls.linestyle = bpy.data.linestyles.new('pencil')
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    st = ls.linestyle
    st.color, st.thickness, st.alpha = color, thickness * SCALE, 0.82
    n = st.geometry_modifiers.new('hand', 'PERLIN_NOISE_2D')
    n.amplitude, n.frequency, n.octaves = 1.6 * SCALE, 0.02, 3
    e = st.geometry_modifiers.new('overshoot', 'BACKBONE_STRETCHER')
    e.backbone_length = 5 * SCALE
    t = st.thickness_modifiers.new('press', 'ALONG_STROKE')
    t.value_min, t.value_max = 0.5, 1.3


def view(target, distance, height, width_px, height_px, lens=60, side=0.0):
    s = bpy.context.scene
    c = bpy.data.cameras.new('cam')
    c.lens = lens
    o = bpy.data.objects.new('cam', c)
    o.location = (target[0] + side, target[1] - distance, height)
    import mathutils
    o.rotation_euler = (mathutils.Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(o)
    s.camera = o
    s.render.resolution_x, s.render.resolution_y = round(width_px * SCALE), round(height_px * SCALE)
    s.render.film_transparent = True


def wash(im, wobble=3.0, fade=0.10):
    """Uneven edges, pooled pigment and paper grain."""
    a = np.asarray(im.convert('RGBA')).astype(float) / 255
    h, w = a.shape[:2]
    y, x = np.meshgrid(np.arange(h) / h * 8, np.arange(w) / h * 8, indexing='ij')
    line = np.clip(1 - a[..., :3].max(-1) / 0.55, 0, 1) * a[..., 3]
    rgb, al = a[..., :3] * a[..., 3:], a[..., 3]
    # Paint sits loosely inside the pencil.
    blur = [ndimage.median_filter(c, 5) for c in (*np.moveaxis(rgb, -1, 0), al)]
    dx, dy = wobble * SCALE * fbm(x * 2, y * 2, 3, 1), wobble * SCALE * fbm(x * 2, y * 2, 3, 2)
    gy, gx = np.mgrid[0:h, 0:w]
    r, g, b, pa = [ndimage.map_coordinates(c, [gy + dy, gx + dx], order=1) for c in blur]
    paint = np.stack([r, g, b], -1) / np.maximum(pa, 1e-3)[..., None]
    soft = ndimage.gaussian_filter(pa, 5 * SCALE)
    pool = np.clip(pa - soft, 0, 1) * 0.35
    grain = 0.05 * noise(x * 26, y * 26, 5) + 0.10 * fbm(x * 1.4, y * 1.4, 3, 6)
    density = np.clip(0.86 + grain - fade, 0, 1) * pa
    paint = np.clip(paint * (1 - pool[..., None]) + 0.03, 0, 1)
    out_a = np.clip(density + line, 0, 1)
    col = paint * (1 - line[..., None]) + a[..., :3] * line[..., None]
    # Dissolve toward the bottom like an unfinished drawing.
    return Image.fromarray((np.dstack([col, out_a]) * 255).astype(np.uint8))


def box(m, x0, x1, y0, y1, z0, z1):
    X, Y, Z = [x0, x1], [y0, y1], [z0, z1]
    for f in (([[X[0], X[1]]] * 2, Y[0], [[Z[0]] * 2, [Z[1]] * 2]), ([[X[0], X[1]]] * 2, Y[1], [[Z[0]] * 2, [Z[1]] * 2])):
        m.grid(np.array(f[0]), f[1], np.array(f[2]))
    for x in X:
        m.grid(x, np.array([[Y[0], Y[1]]] * 2), np.array([[Z[0]] * 2, [Z[1]] * 2]))
    for z in Z:
        m.grid(np.array([[X[0], X[1]]] * 2), np.array([[Y[0]] * 2, [Y[1]] * 2]), z)


def turned(m, x, y, z, profile, sides=28):
    """Surface of revolution from (radius, height) pairs."""
    p = np.array(profile, float)
    a = (np.arange(sides) / sides * 2 * PI)[None]
    m.grid(x + p[:, :1] * np.cos(a), y + p[:, :1] * np.sin(a), z + p[:, 1:] * np.ones_like(a), wrap=True)


def dome(m, trim, x, y, z, r, drum=0.35):
    t = np.linspace(0, 1, 26)
    prof = [(r * 0.92, 0), (r * 0.92, drum * r)] + [(r * (1.0 + 0.13 * math.sin(PI * k * 1.15)) * math.cos(k * PI / 2) ** 0.72, drum * r + r * 1.38 * k ** 0.92) for k in t]
    turned(m, x, y, z, prof)
    turned(trim, x, y, z, [(r * 1.08, 0), (r * 1.08, 0.08 * r), (r * 0.95, 0.08 * r)])
    turned(trim, x, y, z + drum * r + r * 1.34, [(0.10 * r, 0), (0.05 * r, .10 * r), (0.11 * r, .20 * r), (0.03 * r, .32 * r), (0.0, .62 * r)], 10)


def archway(dark, trim, x, y, z, w, h, cusps=True):
    """Pointed arch: a dark opening with a raised moulding."""
    t = np.linspace(-1, 1, 41)
    top = h - w * 0.62 * np.abs(t) ** 1.7 - (0.045 * w * np.abs(np.sin(t * PI * 3.5)) if cusps else 0)
    dark.grid(x + t[:, None] * w / 2, y - 0.012, z + np.stack([np.zeros(41), top], 1))
    path = np.concatenate([[[x - w / 2, z]], np.stack([x + t * w / 2, z + top], 1), [[x + w / 2, z]]])
    trim.tube(np.stack([path[:, 0], np.full(len(path), y - 0.03), path[:, 1]], 1), 0.028, 6)


def palm(trunk, green, x, y, h, seed):
    t = np.linspace(0, 1, 30)
    bend = 0.35 * noise(seed, 0, 1)
    trunk.tube(np.stack([x + bend * t ** 2, np.full(30, y), h * t], 1), 0.085 * (1.35 - 0.6 * t) + 0.012 * (np.arange(30) % 2), 8)
    for k in range(17):
        a = k / 17 * 2 * PI + seed
        L = h * 0.36 * (1 + 0.15 * noise(k, seed, 2))
        up = 0.75 if k % 2 else 0.2
        q = np.linspace(0, 1, 26)
        px, py = x + bend + L * q * math.cos(a), y + L * q * math.sin(a) * 0.8
        pz = h + up * L * q - (0.55 + up) * L * q ** 2.1
        for s in (-1, 1):
            w = 0.21 * L * np.sin(PI * np.clip(q, 0.05, 1)) ** 0.6 * (0.40 + 0.60 * (np.arange(26) % 2))
            edge = np.stack([px - s * w * math.sin(a) * 0.6, py + s * w * math.cos(a) * 0.6, pz - w * 0.75], 1)
            mid = np.stack([px, py, pz], 1)
            green.grid(*[np.stack([mid[:, i], edge[:, i]], 1) for i in range(3)])


def bush(m, x, y, r, seed):
    u = np.linspace(1e-2, PI / 2, 16)[:, None]
    a = (np.arange(30) / 30 * 2 * PI)[None]
    R = r * (1 + 0.16 * noise(np.cos(a) * 3 + seed, np.sin(a) * 3 + u * 3, seed))
    m.grid(x + R * np.sin(u) * np.cos(a) * 1.25, y + R * np.sin(u) * np.sin(a), R * np.cos(u), wrap=True)


def venue():
    reset()
    wall, trim, dark, roof, trunk, green, ground = (Mesh() for _ in range(7))
    # Main block, projecting centre and end towers.
    box(wall, -5.2, 5.2, 0, 3, 0.4, 3.5)
    box(wall, -1.75, 1.75, -0.8, 3, 0.4, 4.35)
    for s in (-1, 1):
        box(wall, s * 5.5 - 0.95, s * 5.5 + 0.95, -0.45, 1.6, 0.4, 4.05)
        dome(roof, trim, s * 5.5, 0.5, 4.20, 0.82)
        dome(roof, trim, s * 3.0, 0.7, 3.62, 0.46)
        for z in (4.05, 2.15):
            box(trim, s * 5.5 - 1.04, s * 5.5 + 1.04, -0.55, 1.7, z, z + 0.14)
        for z in (0.55, 2.42):
            archway(dark, trim, s * 5.5, -0.45, z, 0.80, 1.42)
        for z in (3.5, 2.05):
            box(trim, *(sorted((s * 1.75, s * 5.2))), -0.14, 0, z, z + 0.13)
        for i in range(4):
            x = s * (2.22 + i * 0.68)
            archway(dark, trim, x, 0, 0.5, 0.46, 1.32)
            archway(dark, trim, x, 0, 2.30, 0.42, 1.02)
        for i in range(24):  # Balustrade along the roof
            turned(trim, s * (1.9 + i * 0.112), -0.05, 3.63, [(0.03, 0), (0.045, 0.1), (0.02, 0.2)], 6)
        box(trim, *(sorted((s * 1.8, s * 4.6))), -0.10, 0.0, 3.83, 3.89)
    for z in (4.35, 2.62):
        box(trim, -1.9, 1.9, -0.95, 3, z, z + 0.16)
    dome(roof, trim, 0, 0.7, 4.52, 1.28)
    for s in (-1, 1):
        for k in (0,):
            for c in ((-0.22, -0.22), (0.22, -0.22), (-0.22, 0.22), (0.22, 0.22)):
                trim.tube(np.array([[s * 1.45 + c[0], -0.5 + c[1], 4.5], [s * 1.45 + c[0], -0.5 + c[1], 5.0]]), 0.035, 8)
            dome(roof, trim, s * 1.45, -0.5, 5.0, 0.34, 0.1)
    archway(dark, trim, 0, -0.8, 0.45, 1.25, 2.05)
    for s in (-1, 1):
        archway(dark, trim, s * 1.18, -0.8, 0.5, 0.56, 1.6)
        for x in (0.74, 1.6):
            turned(trim, s * x, -0.92, 0.45, [(0.12, 0), (0.12, 0.1), (0.075, 0.16), (0.065, 1.8), (0.12, 1.95), (0.13, 2.1)], 14)
    for i in range(5):
        archway(dark, trim, -1.24 + i * 0.62, -0.8, 2.92, 0.44, 1.18)
    for i in range(5):
        box(trim, -1.7 - i * 0.2, 1.7 + i * 0.2, -1.2 - i * 0.24, -0.8, 0, 0.42 - i * 0.085)
    # Fountain
    turned(trim, 0, -4.2, 0, [(1.35, 0), (1.35, 0.26), (1.22, 0.26), (1.22, 0.14), (0, 0.14)], 40)
    turned(trim, 0, -4.2, 0.1, [(0.16, 0), (0.09, 0.45), (0.58, 0.62), (0.60, 0.70), (0.08, 0.66), (0.06, 1.0), (0.28, 1.10), (0.28, 1.15), (0, 1.1)], 28)
    for i, (x, y, h) in enumerate(((-7.6, -0.4, 5.3), (-8.7, 0.8, 4.1), (7.7, -0.5, 4.9), (8.8, 0.6, 5.7), (-6.9, 3.5, 6.0), (6.9, 3.8, 5.8))):
        palm(trunk, green, x, y, h, i * 1.7 + 1)
    for i in range(26):
        x = (-1) ** i * (2.6 + (i // 2) * 0.53)
        bush(green, x, -1.5 - 0.7 * abs(noise(i, 0, 3)), 0.36 + 0.13 * noise(i, 0, 4), i)
    ground.grid(np.linspace(-10, 10, 2)[:, None], np.linspace(-6, 4, 2)[None], -0.01)
    flat = dict(rough=0.9, spec=0.1)
    for mesh, c in ((wall, (0.88, 0.62, 0.36)), (trim, (1.0, 0.88, 0.70)), (dark, (0.42, 0.20, 0.15)), (roof, (0.98, 0.84, 0.64)), (trunk, (0.72, 0.55, 0.47)), (green, (0.55, 0.66, 0.52))):
        mesh.build(material(color=c, **flat))
    light(key=2.5, elevation=38, azimuth=128, soft=5, fill=0.62, sky=(0.93, 0.90, 1.0))
    # Studio lights point down -Z; here the building stands up along Z.
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT':
            o.rotation_euler = (math.radians(48), 0, math.radians(-42)) if o.data.energy > 1 else (math.radians(60), 0, math.radians(50))
    pencil()
    view((0, 0, 2.55), 27, 3.6, 1400, 760, lens=46, side=-3.0)
    save(wash(render()), 'venue', 86)


def attire():
    reset()
    blue, pale, gold, wood = (Mesh() for _ in range(4))
    # Sherwani on the left.
    X = -1.95
    v = np.linspace(0, 1, 160)[:, None]
    a = (np.linspace(0, 1, 150) * 2 * PI)[None]
    w = np.interp(v, [0, 0.05, 0.16, 0.42, 0.60, 1], [0.30, 0.62, 0.86, 0.72, 0.78, 1.02])
    d = np.interp(v, [0, 0.1, 0.4, 1], [0.20, 0.36, 0.36, 0.46])
    fold = 1 + smooth(0.45, 1, v) * 0.05 * np.cos(a * 9)
    blue.grid(X + w * fold * np.cos(a), d * fold * np.sin(a), 5.35 - v * 4.3)
    for s in (-1, 1):
        t = np.linspace(0, 1, 60)
        arm = np.stack([X + s * (0.58 + 0.74 * t ** 0.8), -0.05 - 0.10 * t, 5.02 - 2.55 * t], 1)
        blue.tube(arm, 0.285 * (1 - 0.32 * t) * np.sqrt(smooth(-0.02, 0.10, t) + 0.02) * (1 + 0.025 * np.sin(t * 40)), 26)
        gold.tube(arm[-7:], 0.212, 26)
        gold.tube(np.stack([X + s * np.array([0.05, 0.05]), np.array([-0.395, -0.47]), np.array([5.2, 1.1])], 1), 0.022, 6)
    c = np.linspace(-0.92 * PI, -0.08 * PI, 40)
    pale.grid((X + 0.33 * np.cos(c))[None], (0.26 * np.sin(c))[None] - 0.05, np.array([[5.25], [5.62]]))
    for i in range(9):
        gold.ball(X, -0.43 - 0.004 * i, 5.0 - i * 0.30, 0.045, 1, 10)
    # Stole over one shoulder.
    q, s = np.linspace(0, 1, 120)[:, None], np.linspace(-1, 1, 26)[None]
    pale.grid(X + 0.52 + 0.17 * s + 0.10 * q, -0.43 - 0.05 * np.cos(s * 8) - 0.10 * q, 5.18 - q * 3.35)
    gold.grid(X + 0.62 + 0.18 * s, -0.55, 1.94 - np.linspace(0, 1, 6)[:, None] * 0.16)
    # Lehenga on the right.
    X = 1.75
    v = np.linspace(0, 1, 200)[:, None]
    a = (np.linspace(0, 1, 420) * 2 * PI)[None]
    r = 0.42 + 1.45 * v ** 0.82
    f = 1 + 0.075 * smooth(0, 0.5, v) * np.cos(a * 20 + 0.6 * np.sin(v * 3)) + 0.02 * np.cos(a * 7)
    blue.grid(X + r * f * np.cos(a), 0.62 * r * f * np.sin(a), 3.55 - v * 2.95)
    for vv, h in ((0.955, 0.10), (0.86, 0.035), (0.82, 0.035), (0.012, 0.09)):
        rr = (0.42 + 1.45 * vv ** 0.82) * (1.018 + 0.075 * smooth(0, 0.5, vv) * np.cos(a * 20 + 0.6 * np.sin(vv * 3)) + 0.02 * np.cos(a * 7))
        gold.grid(X + rr * np.cos(a), 0.62 * rr * np.sin(a) - 0.01, 3.55 - vv * 2.95 + np.array([[h / 2], [-h / 2]]))
    for i in range(22):  # Embroidered sprigs
        an = -PI * (i + 0.5) / 22
        for vv in (0.68, 0.50) if i % 2 else (0.60,):
            rr = (0.42 + 1.45 * vv ** 0.82) * 1.09
            gold.ball(X + rr * math.cos(an), 0.62 * rr * math.sin(an), 3.55 - vv * 2.95, 0.035, 1, 8)
    v = np.linspace(0, 1, 60)[:, None]
    w = np.interp(v, [0, 0.12, 0.55, 1], [0.40, 0.60, 0.56, 0.47])
    a2 = (np.linspace(0, 1, 90) * 2 * PI)[None]
    neck = 0.42 * np.exp(-((np.cos(a2)) / 0.42) ** 2) * (np.sin(a2) < 0) * (1 - v)
    pale.grid(X + w * np.cos(a2), 0.32 * np.sin(a2), 5.02 - neck - v * (1.05 - neck))
    gold.grid(X + 0.485 * np.cos(a2), 0.33 * np.sin(a2), np.array([[4.04], [3.96]]))
    for s in (-1, 1):
        t = np.linspace(0, 1, 24)
        arm = np.stack([X + s * (0.50 + 0.34 * t), np.zeros(24), 4.90 - 0.72 * t], 1)
        pale.tube(arm, 0.20 * (1 - 0.12 * t) * np.sqrt(smooth(-0.02, 0.2, t) + 0.02), 22)
        gold.tube(arm[-4:], 0.186, 22)
    # Dupatta falling from the shoulder and sweeping behind.
    q, s = np.linspace(0, 1, 200)[:, None], np.linspace(-1, 1, 60)[None]
    dx = np.interp(q, [0, 0.12, 0.5, 1], [0.42, 0.46, 0.86, 1.55])
    pale.grid(X + dx + s * mix(0.14, 0.42, q) + 0.05 * np.sin(q * 9), -0.36 - 0.95 * smooth(0, 0.7, q) - 0.07 * np.cos(s * 9 + q * 3), 5.05 - q * 4.1 + 0.10 * s)
    gold.grid(X + 1.55 + s * 0.43, -1.36 - 0.07 * np.cos(s * 9 + 3), 1.02 + 0.10 * s - np.linspace(0, 1, 6)[:, None] * 0.15)
    # Hangers
    for hx, hw, hz in ((-1.95, 0.62, 5.42), (1.75, 0.46, 5.12)):
        wood.tube(np.array([[hx - hw, 0, hz - 0.18], [hx, 0, hz + 0.16], [hx + hw, 0, hz - 0.18]]), 0.045, 10)
        t = np.linspace(-0.5 * PI, 1.0 * PI, 30)
        wood.tube(np.concatenate([[[hx, 0, hz + 0.16]], np.stack([hx + 0.13 * np.cos(t), np.zeros(30), hz + 0.50 + 0.13 * np.sin(t)], 1)]), 0.022, 8)
    flat = dict(rough=0.85, spec=0.15)
    for mesh, c in ((blue, (0.58, 0.10, 0.15)), (pale, (0.98, 0.86, 0.68)), (gold, (0.90, 0.60, 0.22)), (wood, (0.70, 0.56, 0.52))):
        mesh.build(material(color=c, **flat))
    light(key=2.4, soft=8, fill=0.62, sky=(0.92, 0.92, 1.0))
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT':
            o.rotation_euler = (math.radians(50), 0, math.radians(-40)) if o.data.energy > 1 else (math.radians(60), 0, math.radians(50))
    pencil(color=(0.035, 0.04, 0.11), thickness=1.4)
    view((0, 0, 3.18), 30, 3.9, 1000, 860, lens=127)
    save(wash(render()), 'attire', 86)


if __name__ == '__main__':
    jobs({'venue': venue, 'attire': attire})
