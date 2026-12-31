"""blender -b --factory-startup --python look.py -- out Name,Name [open] [baked]: renders crates, raw or with their baked pictures"""
import math
import os
import sys
import traceback
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import bpy
from mathutils import Matrix, Vector
import crates
from crates import kit, R


def glow(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value = (*rgb, 1)
    b.inputs['Emission Strength'].default_value = 4
    return m


def swing(o, at, share=1.):
    h = Vector(at['hinge'])
    o.data.transform(Matrix.Translation(h) @ Matrix.Rotation(R(at['turn'][0] * share), 4, 'X') @ Matrix.Rotation(R(at['turn'][2] * share), 4, 'Z') @ Matrix.Translation(-h))


def lights(z):
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new('w')
    s.world, w.use_nodes = w, True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.14, .16, .19, 1), .8
    for loc, size, col, p in (((-350, -600, 620), 360, (1, .93, .82), 9e6), ((600, -300, 260), 300, (.6, .78, 1), 4e6), ((250, 600, 520), 400, (1, .75, .5), 8e6), ((0, -700, 120), 500, (.9, .95, 1), 2.4e6)):
        d = bpy.data.lights.new('l', 'AREA')
        d.size, d.energy, d.color = size, p * .55, col
        o = bpy.data.objects.new('l', d)
        o.location = loc
        o.rotation_euler = (Vector((0, 0, z)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        s.collection.objects.link(o)


def main(out, names, *do):
    for n in crates.ALL if names == 'all' else names.split(','):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.addons.get('cycles') or bpy.ops.preferences.addon_enable(module='cycles')
        k = crates.ALL[n]()
        if 'baked' in do:
            sheet = next(s for s, q in crates.SHEETS.items() if n in q)
            for o in list(bpy.data.objects):
                bpy.data.objects.remove(o)
            with bpy.data.libraries.load(os.path.join(H, 'baked', sheet + '.blend')) as (a, b):
                b.objects = [q for q in a.objects if q.split('_')[0] == n]
            P = {}
            for o in b.objects:
                bpy.context.scene.collection.objects.link(o)
                o.location = (0, 0, 0)
                P[o.name.split('_')[1]] = o
        else:
            P = k.finish()
        print('@@', n, {q: len(o.data.polygons) for q, o in P.items()}, 'size', [round(max(v.co[i] for o in P.values() for v in o.data.vertices) - min(v.co[i] for o in P.values() for v in o.data.vertices)) for i in range(3)], flush=True)
        g = P['Glow']
        g.data.materials.clear()
        g.data.materials.append(glow('g', k.at['light']))
        top = max(v.co.z for o in P.values() for v in o.data.vertices)
        fl = bpy.data.meshes.new('f')
        fl.from_pydata([(-4000, -4000, 0), (4000, -4000, 0), (4000, 4000, 0), (-4000, 4000, 0)], [], [(0, 1, 2, 3)])
        f = bpy.data.objects.new('floor', fl)
        bpy.context.scene.collection.objects.link(f)
        m = bpy.data.materials.new('floor')
        m.use_nodes = True
        b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (.055, .06, .066, 1), .55
        fl.materials.append(m)
        lights(top / 2)
        for what in ('shut', 'open') if 'open' in do else ('shut',):
            if what == 'open':
                swing(P['Lid'], k.at)
                if getattr(k, 'glow_lid', False):
                    swing(P['Glow'], k.at)
            r = max(330, top * 1.25) * (1.12 if what == 'open' else 1)
            kit.shot('%s/%s_%s.jpg' % (out, n, what), (-r * .95, -r * 1.75, top * .5 + r * .85), (0, 0, top * (.5 if what == 'shut' else .62)), 62, (960, 960), 40 if 'baked' not in do else 96)


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    print('@@ ' + traceback.format_exc().replace('\n', '\n@@ '), flush=True)
    os._exit(1)
