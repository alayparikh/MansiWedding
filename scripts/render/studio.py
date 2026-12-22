"""Shared studio for the invitation artwork: mesh building, pearl materials, light, camera, saving.

World units match the 3D opening: the screen is 10 units tall, x right, y up, z toward the viewer.
"""
import math
import os
import sys
import tempfile
import time

import bpy
import numpy as np
from PIL import Image

OUT = os.environ.get('ART_OUT') or os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'art')
SCALE = float(os.environ.get('ART_SCALE', 1))
SAMPLES = int(os.environ.get('ART_SAMPLES', 64))
PI = math.pi

# Three compositions, picked by the shape of the visitor's screen: name -> screen width in units.
FORMATS = {'phone': 5.2, 'tablet': 7.6, 'wide': 16.6}


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


def noise(x, y=0.0, seed=0):
    """Smooth value noise in -1..1."""
    x, y = np.broadcast_arrays(np.asarray(x, float) + seed * 17.13, np.asarray(y, float) + seed * 5.71)
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    u, v = x - xi, y - yi
    u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10)

    def h(a, b):
        n = (a * 374761393 + b * 668265263) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFFFF) / 0xFFFFFF
    return (mix(mix(h(xi, yi), h(xi + 1, yi), u), mix(h(xi, yi + 1), h(xi + 1, yi + 1), u), v)) * 2 - 1


def fbm(x, y=0.0, octaves=4, seed=0):
    total, amp = 0, 0.5
    for i in range(octaves):
        total = total + amp * noise(np.asarray(x) * 2.03 ** i, np.asarray(y) * 2.03 ** i, seed + i)
        amp *= 0.5
    return total


class Mesh:
    """Collects many surfaces into one Blender object."""

    def __init__(self):
        self.v, self.f, self.w, self.n = [], [], [], 0

    def grid(self, x, y, z, wrap=False, tone=0.0):
        """`tone` (0..1 per vertex) blends the material toward its `edge` colour."""
        x, y, z = np.broadcast_arrays(x, y, z)
        nu, nv = x.shape
        self.v.append(np.stack([x, y, z], -1).reshape(-1, 3))
        self.w.append(np.broadcast_to(tone, x.shape).ravel())
        idx = np.arange(nu * nv).reshape(nu, nv) + self.n
        if wrap:
            idx = np.concatenate([idx, idx[:, :1]], 1)
        quads = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
        self.f.append(quads)
        self.n += nu * nv

    def tube(self, points, radius, sides=12, flat=1.0):
        """A round cord along `points` (n, 3)."""
        p = np.asarray(points, float)
        r = np.broadcast_to(radius, len(p))
        t = np.gradient(p, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
        side = np.cross(t, [0, 0, 1.0])
        side /= np.linalg.norm(side, axis=1, keepdims=True) + 1e-9
        up = np.cross(side, t)
        a = np.arange(sides) / sides * 2 * PI
        ring = p[:, None] + r[:, None, None] * (side[:, None] * np.cos(a)[None, :, None] + flat * up[:, None] * np.sin(a)[None, :, None])
        self.grid(ring[..., 0], ring[..., 1], ring[..., 2], wrap=True)

    def ball(self, x, y, z, r, flat=1.0, n=14):
        u = np.linspace(1e-3, PI, n)[:, None]
        a = (np.arange(n * 2) / (n * 2) * 2 * PI)[None]
        self.grid(x + r * np.sin(u) * np.cos(a), y + r * np.sin(u) * np.sin(a), z + r * flat * np.cos(u) * np.ones_like(a), wrap=True)

    def build(self, material, name='art', solidify=0.0, subdivide=0):
        v, f = np.concatenate(self.v), np.concatenate(self.f)
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(v))
        me.vertices.foreach_set('co', v.astype(np.float32).ravel())
        me.loops.add(f.size)
        me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
        me.polygons.add(len(f))
        me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32))
        me.update(calc_edges=True)
        me.attributes.new('tone', 'FLOAT', 'POINT').data.foreach_set('value', np.concatenate(self.w).astype(np.float32))
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        me.materials.append(material)
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        if solidify:
            m = ob.modifiers.new('thick', 'SOLIDIFY')
            m.thickness, m.offset = solidify, 0
        return ob


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'METAL'
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'GPU'
    s.cycles.samples = SAMPLES
    s.cycles.use_denoising = True
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 10
    s.cycles.sample_clamp_indirect = 4
    s.view_settings.view_transform = 'Standard'
    s.render.use_persistent_data = True
    return s


def light(*, bands=False, key=2.6, elevation=38, azimuth=128, soft=12, fill=0.75, key_color=(1, 0.955, 0.93), sky=(0.90, 0.85, 1.0), rim=0.35):
    """Warm key from the top left, lavender fill, faint pink kick from the right."""
    def sun(strength, el, az, angle, color):
        d = bpy.data.lights.new('sun', 'SUN')
        d.energy, d.angle, d.color = strength, math.radians(angle), color
        o = bpy.data.objects.new('sun', d)
        o.rotation_euler = (math.radians(90 - el), 0, math.radians(az + 90))
        bpy.context.collection.objects.link(o)
    sun(key, elevation, azimuth, soft, key_color)
    if rim:
        sun(rim, 30, -40, 40, (1, 0.82, 0.9))
    w = bpy.data.worlds.new('sky')
    bpy.context.scene.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    # Bright studio cards above and to the left, so satin and pearl have something to reflect.
    tex, ramp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeValToRGB')
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(tex.outputs['Generated'], sep.inputs[0])
    l.new(sep.outputs['Y'], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (sky[0] * 0.75, sky[1] * 0.70, sky[2] * 0.80, 1)
    e[1].position, e[1].color = 1.0, (1.0, 0.96, 0.97, 1)
    mid = e.new(0.5)
    mid.color = (*sky, 1)
    if bands:
        for at, c in ((0.38, (1.5, 1.35, 1.4)), (0.44, (0.70, 0.56, 0.74)), (0.56, (0.82, 0.80, 1.12)), (0.64, (1.7, 1.55, 1.5)), (0.74, (0.9, 0.74, 0.86))):
            x = e.new(at)
            x.color = (*c, 1)
    l.new(ramp.outputs[0], n['Background'].inputs[0])
    n['Background'].inputs[1].default_value = fill


def material(color=(0.93, 0.85, 0.89), rough=0.5, sss=0.0, sss_radius=(1, 0.55, 0.5), sss_scale=0.08, translucent=0.0,
             trans_color=(1, 0.78, 0.76), film=0.0, sheen=0.0, coat=0.0, metal=0.0, tint=None, tint_scale=0.4, spec=0.5, alpha=1.0, edge=None):
    """Pearl-like principled material. `tint` is a list of colours drifted across the surface."""
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Alpha'].default_value = alpha
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = sss_radius
        b.inputs['Subsurface Scale'].default_value = sss_scale
    if film:
        b.inputs['Thin Film Thickness'].default_value = film
        b.inputs['Thin Film IOR'].default_value = 1.5
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
        b.inputs['Sheen Roughness'].default_value = 0.35
        b.inputs['Sheen Tint'].default_value = (1, 0.94, 0.98, 1)
    if coat:
        b.inputs['Coat Weight'].default_value = coat
        b.inputs['Coat Roughness'].default_value = 0.12
    if tint:
        co, tx, rp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeValToRGB')
        tx.inputs['Scale'].default_value = tint_scale
        tx.inputs['Detail'].default_value = 2
        tx.inputs['Distortion'].default_value = 0.8
        l.new(co.outputs['Object'], tx.inputs['Vector'])
        l.new(tx.outputs['Fac'], rp.inputs[0])
        el = rp.color_ramp.elements
        while len(el) < len(tint):
            el.new(0.5)
        for i, c in enumerate(tint):
            el[i].position = 0.3 + 0.4 * i / (len(tint) - 1)
            el[i].color = (*c, 1)
        l.new(rp.outputs[0], b.inputs['Base Color'])
    if edge:
        at, mc = n.new('ShaderNodeAttribute'), n.new('ShaderNodeMix')
        at.attribute_name, mc.data_type = 'tone', 'RGBA'
        l.new(at.outputs['Fac'], mc.inputs[0])
        mc.inputs[7].default_value = (*edge, 1)
        if tint:
            l.new(rp.outputs[0], mc.inputs[6])
        else:
            mc.inputs[6].default_value = (*color, 1)
        l.new(mc.outputs[2], b.inputs['Base Color'])
    if translucent:
        tr, mx = n.new('ShaderNodeBsdfTranslucent'), n.new('ShaderNodeMixShader')
        tr.inputs[0].default_value = (*trans_color, 1)
        mx.inputs[0].default_value = translucent
        l.new(b.outputs[0], mx.inputs[1])
        l.new(tr.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], n['Material Output'].inputs[0])
    return m


def camera(width, height, px_per_unit, center=(0, 0), transparent=False):
    s = bpy.context.scene
    c = bpy.data.cameras.new('cam')
    c.type = 'ORTHO'
    c.ortho_scale = max(width, height)
    c.clip_end = 100
    o = bpy.data.objects.new('cam', c)
    o.location = (*center, 40)
    bpy.context.collection.objects.link(o)
    s.camera = o
    s.render.resolution_x = round(width * px_per_unit * SCALE)
    s.render.resolution_y = round(height * px_per_unit * SCALE)
    s.render.film_transparent = transparent


def render(name=None, quality=88):
    s = bpy.context.scene
    path = os.path.join(tempfile.gettempdir(), f'art-{os.getpid()}.png')
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA' if s.render.film_transparent else 'RGB'
    s.render.filepath = path
    started = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'rendered in {time.time() - started:.1f}s', flush=True)
    im = Image.open(path)
    im.load()
    os.remove(path)
    if name:
        save(im, name, quality)
    return im


def save(im, name, quality=88):
    os.makedirs(os.path.dirname(os.path.join(OUT, name)) or OUT, exist_ok=True)
    im.save(os.path.join(OUT, f'{name}.webp'), quality=quality, method=6)
    print('saved', name, im.size, flush=True)


def plane(material_, z=0.0, size=60):
    m = Mesh()
    g = np.linspace(-size / 2, size / 2, 2)
    x, y = np.meshgrid(g, g, indexing='ij')
    m.grid(x, y, np.full_like(x, z))
    return m.build(material_, 'plane')


def jobs(table):
    """Run the jobs named on the command line, or all of them."""
    for key in (sys.argv[1:] or table):
        table[key]()
