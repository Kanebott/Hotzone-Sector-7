"""python sights.py: what the player's own eye sees of the optics. Needs pip install bpy pillow scipy.
Writes baked/Sights.blend, UPLOAD TO ROBLOX/Sights/HZ_Sights.glb (the red dot sight as an open tube; it wears the pictures of the attachments)
and HZ_ScopeView.png (the eyepiece of the scope in front of the eye, clear in the middle)."""
import math
import os
import sys
import tempfile
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import export
import bpy
from mathutils import Vector
import parts
from bench import kit

HOLE, SIDE = .483, 1024                                      # Hole in Config/SightArt.luau
UP = os.path.join(export.mx.UP, 'Sights')
SHEET = os.path.join(export.mx.UP, 'Arsenal pictures', 'HZ_Attachments_%s.jpg')


def red_dot():
    k = kit.Kit('RedDotOpen')
    parts.foot(k, 60)
    k.turn([(-14, 20.4), (-14, 23), (-13, 23.8), (-7, 23.8), (-6.5, 22.6), (27, 22.6), (27.5, 24.2), (35, 24.2), (36, 23.4), (36, 22.2), (-6, 21.4), (-14, 20.4)], 'poly', z=36, n=72, smooth=30)
    k.turn([(56, 9), (60, 11), (68, 11), (70, 9)], 'poly', at=0, axis='z', n=24), k.turn([(20, 9), (30, 10.5), (33, 9)], 'poly', at=0, z=36, axis='y', n=24)
    return k


def cup():
    k = kit.Kit('Cup')
    k.turn([(-152, 17.6), (-160, 18.6), (-161, 20), (-160, 23.5), (-157, 24.5), (-141, 24.5), (-139, 22.8), (-139, 17.6), (-152, 17.6)], 'dark', n=128, smooth=30)
    return k


def patch(size=84):
    """the calmest dark square of the attachments' picture that is painted all over: (u, v, width)"""
    c, m = (np.asarray(Image.open(SHEET % x).convert('L'), 'f4') for x in 'CN')
    n = c.shape[0]
    mean, sq = nd.uniform_filter(c, size), nd.uniform_filter(c * c, size)
    rough = np.sqrt(np.maximum(sq - mean ** 2, 0)) + .5 * np.sqrt(np.maximum(nd.uniform_filter(m * m, size) - nd.uniform_filter(m, size) ** 2, 0))
    rough[(mean < 22) | (mean > 62)] = 1e9
    e = size // 2 + 2
    rough[:e], rough[-e:], rough[:, :e], rough[:, -e:] = 1e9, 1e9, 1e9, 1e9
    y, x = np.unravel_index(rough.argmin(), rough.shape)
    print('patch', x, y, 'of', n, 'grey', mean[y, x], 'spread', rough[y, x])
    return (x - size / 2 + 8) / n, 1 - (y + size / 2 - 8) / n, (size - 16) / n


def dress(o):
    """every face lies somewhere on that square, seen from the side it looks to"""
    u0, v0, w = patch()
    me = o.data
    uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UV')
    for f in me.polygons:
        a = max(range(3), key=lambda i: abs(f.normal[i]))
        i, j = [(1, 2), (0, 2), (0, 1)][a]
        for q in f.loop_indices:
            p = me.vertices[me.loops[q].vertex_index].co
            uv.data[q].uv = u0 + w * min(1, max(0, (p[i] + 40) / 80)), v0 + w * min(1, max(0, (p[j] + (10 if j == 2 else 40)) / 90))


def mesh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o = list(red_dot().finish().values())[0]
    o.name = 'RedDotOpen'
    t = o.modifiers.new('t', 'TRIANGULATE')
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier=t.name)
    dress(o)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, 'baked', 'Sights.blend'), compress=True)
    m = export.wx.arrays(o)
    export.mx.write_glb(os.path.join(UP, 'HZ_Sights.glb'), [('HZ_Sights_RedDotOpen', m)])
    print('triangles', len(m['idx']), 'size', m['s'], 'middle', m['c'])


def picture():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cup().finish()
    w = bpy.data.worlds.new('w')
    s.world, w.use_nodes = w, True
    w.node_tree.nodes['Background'].inputs[0].default_value, w.node_tree.nodes['Background'].inputs[1].default_value = (.42, .5, .62, 1), .55
    L = bpy.data.lights.new('S', 'SUN')
    L.energy, L.color, L.angle = 3.6, (1, .78, .52), .05
    sun, c = bpy.data.objects.new('S', L), bpy.data.objects.new('C', bpy.data.cameras.new('C'))
    s.collection.objects.link(sun), s.collection.objects.link(c)
    sun.rotation_euler = Vector((.35, -.75, -.55)).to_track_quat('-Z', 'Y').to_euler()
    c.location, c.rotation_euler = (-204, 0, 0), Vector((1, 0, 0)).to_track_quat('-Z', 'Z').to_euler()
    c.data.clip_start, s.camera = 3, c
    c.data.angle = 2 * math.atan(17.6 / 65 / HOLE)           # 65: from the eye to the front rim, which is the edge of the glass
    r = s.render
    r.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising = 'CYCLES', 'CPU', 48, True
    s.view_settings.view_transform, s.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
    r.film_transparent, r.resolution_x, r.resolution_y = True, SIDE, SIDE
    r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGBA'
    r.filepath = os.path.join(tempfile.mkdtemp(), 'cup.png')
    bpy.ops.render.render(write_still=True)
    a = np.asarray(Image.open(r.filepath), 'f4') / 255
    y, x = np.mgrid[0:SIDE, 0:SIDE] + .5 - SIDE / 2
    far = np.hypot(x, y)
    body = np.array([15, 14, 13]) / 255
    rgb = a[..., :3] * .55 * a[..., 3:] + body * (1 - a[..., 3:])
    rgb = np.dstack([nd.gaussian_filter(rgb[..., i], 1.6) for i in range(3)])
    edge = np.clip((np.maximum(abs(x), abs(y)) / (SIDE / 2) - .9) / .1, 0, 1)[..., None]      # into the plain colour around it
    rgb = rgb * (1 - edge) + body * edge
    alpha = np.clip(far - HOLE * SIDE / 2 + 1, 0, 1)
    Image.fromarray((np.dstack([rgb, alpha]) * 255 + .5).astype('u1')).save(os.path.join(UP, 'HZ_ScopeView.png'))


if __name__ == '__main__':
    os.makedirs(UP, exist_ok=True)
    mesh()
    picture()
