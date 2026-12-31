"""blender -b --factory-startup --python build.py -- Weapon Key,Key [norender] : paints skins, saves the pictures to out/, renders look/"""
import importlib
import math
import os
import sys
import time
import traceback
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
WEAPONS = os.environ.get('HZ_WEAPONS', HERE + '/../weapons')
BASE = os.environ.get('HZ_BASE', HERE + '/../../../UPLOAD TO ROBLOX/Weapon pictures')
if not os.environ.get('HZ_BASE') and sys.argv[sys.argv.index('--') + 1] in ('MarksmanRifle', 'SniperRifle', 'HeavySniper'):
    BASE = HERE + '/../../../UPLOAD TO ROBLOX/Snipers/Pictures'
sys.path[:0] = [HERE, HERE + '/defs', WEAPONS]
import bpy
import numpy as np
from mathutils import Quaternion, Vector
import paint
import kit


def material(key, maps):
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    t, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in t if n.type == 'BSDF_PRINCIPLED')
    for ch in maps:
        n = t.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load('%s/out/HZS_%s_%s.jpg' % (HERE, key, ch))
        n.image.colorspace_settings.name = 'sRGB' if ch == 'C' else 'Non-Color'
        if ch == 'N':
            k = t.new('ShaderNodeNormalMap')
            L.new(n.outputs[0], k.inputs['Color'])
            L.new(k.outputs[0], b.inputs['Normal'])
        elif ch == 'E':
            L.new(n.outputs[0], b.inputs['Emission Strength'])
            q = t.new('ShaderNodeMath')
            q.operation = 'MULTIPLY'
            q.inputs[1].default_value = 2.2
            L.new(n.outputs[0], q.inputs[0])
            L.new(q.outputs[0], b.inputs['Emission Strength'])
        else:
            L.new(n.outputs[0], b.inputs[dict(C='Base Color', R='Roughness', M='Metallic')[ch]])
        if ch == 'C':
            L.new(n.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 0
    return m


def stage(lo, hi):
    """dark studio with long soft lights, scaled to the weapon"""
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new('w')
    s.world, w.use_nodes = w, True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.16, .18, .21, 1), 1.
    c, k = (lo + hi) / 2, max((hi - lo)[0], (hi - lo)[2] * 1.6) / 880
    for loc, size, col, p in (((100, -700, 900), (1300, 380), (1, .95, .88), 1.5e7), ((-700, -900, 100), (500, 700), (.72, .84, 1), 7e6), ((800, 500, 500), (700, 500), (1, .82, .62), 1.2e7),
                              ((-300, 700, 600), (900, 400), (.6, .78, 1), 1.2e7), ((200, -1000, -500), (1400, 300), (.85, .9, 1), 4e6), ((0, 900, 100), (1400, 700), (1, .95, .9), 6e6)):
        d = bpy.data.lights.new('l', 'AREA')
        d.shape, d.size, d.size_y, d.energy, d.color = 'RECTANGLE', size[0] * k, size[1] * k, p * k * k, col
        o = bpy.data.objects.new('l', d)
        o.location = Vector(c) + Vector(loc) * k
        o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        s.collection.objects.link(o)


def shoot(path, eye, to, width, size, samples=64, roll=0):
    """long lens; width = how many millimetres fit across"""
    kit.gpu()
    s = bpy.context.scene
    c = bpy.data.objects.get('Cam') or bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    if c.name not in s.collection.objects:
        s.collection.objects.link(c)
    d = Vector(eye).normalized()
    c.data.lens = 85
    dist = width * 85 / 36
    c.location = Vector(to) + d * dist
    c.rotation_euler = ((-d).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(roll))).to_euler()
    c.data.clip_start, c.data.clip_end = 5, 1e6
    s.camera = c
    s.render.resolution_x, s.render.resolution_y = size
    s.cycles.samples, s.cycles.use_denoising = samples, True
    s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure = 'Khronos PBR Neutral', 'None', -.35
    s.render.film_transparent = True
    s.render.image_settings.file_format, s.render.image_settings.color_mode = 'PNG', 'RGBA'
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main(weapon, keys, *do):
    t = time.time()
    g = paint.Gun(weapon, HERE + '/geo', BASE)
    print('@@ gun', weapon, round(time.time() - t, 1), flush=True)
    D = importlib.import_module(weapon)
    keys = [k for k in vars(D) if k[0].isupper() and '_' in k and callable(getattr(D, k))] if keys == 'all' else keys.split(',')
    bpy.ops.wm.open_mainfile(filepath='%s/baked/%s.blend' % (WEAPONS, weapon))
    for o in [o for o in bpy.data.objects if o.type != 'MESH']:
        bpy.data.objects.remove(o)
    objs = [o for o in bpy.data.objects]
    melee = weapon in ('Knife', 'Crowbar', 'Axe')
    lo, hi = g.lo, g.hi
    stage(lo, hi)
    if melee:                                                # flat blades mirror what stands behind the camera
        d = bpy.data.lights.new('l', 'AREA')
        d.shape, d.size, d.size_y, d.energy = 'RECTANGLE', 900, 500, 6e6
        o = bpy.data.objects.new('l', d)
        o.location = (500, -900, (lo + hi)[2] / 2 + 260)
        o.rotation_euler = (Vector((0, 0, (lo + hi)[2] / 2)) - o.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.collection.objects.link(o)
    for key in keys:
        t = time.time()
        maps = getattr(D, key)(g, lambda n, *a, **k: g.art('%s/art_png/%s.png' % (HERE, n), *a, **k)).maps()
        for ch, a in maps.items():
            paint.save(a, '%s/out/HZS_%s_%s.jpg' % (HERE, key, ch), 90)
        a = time.time()
        if 'norender' not in do:
            m = material(key, maps)
            for o in objs:
                o.data.materials.clear()
                o.data.materials.append(m)
            c = (lo + hi) / 2
            if melee:
                w = max((hi - lo)[2] * 1.06, (hi - lo)[0] * 2.3)   # lying down, so it fills the picture
                shoot('%s/look/%s_side.png' % (HERE, key), (.28, -1, .12), c, w, (1920, 1000), roll=90)
                shoot('%s/look/%s_turn.png' % (HERE, key), (.75, 1, .35), c, w, (1920, 1000), roll=-90)
            else:
                w = max((hi - lo)[0] * 1.04, (hi - lo)[2] * 2.08)
                shoot('%s/look/%s_side.png' % (HERE, key), (0, -1, .06), c, w, (1920, 1000))
                shoot('%s/look/%s_turn.png' % (HERE, key), (-.55, 1, .55), c, w * (1.18 if w > (hi - lo)[0] * 1.05 else .98), (1920, 1000))
        print('@@', key, 'paint', round(a - t, 1), 'render', round(time.time() - a, 1), flush=True)


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    print('@@ ' + traceback.format_exc().replace('\n', '\n@@ '), flush=True)
    os._exit(1)
