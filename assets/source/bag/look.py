"""blender -b --factory-startup --python look.py -- outdir [samples] [views] [baked]: renders the bag full and emptied, lit like the crates"""
import os
import sys
import traceback
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import bpy
from mathutils import Vector
import bag
from bag import kit
import importlib.util
spec = importlib.util.spec_from_file_location('cratelook', os.path.join(H, '..', 'crates', 'look.py'))
src = open(spec.origin).read().split('\ndef main')[0]
cl = {'__file__': spec.origin}
exec(compile(src, spec.origin, 'exec'), cl)
VIEWS = dict(front=(-.95, -1.75, .95), top=(-.25, -.9, 2.), back=(1.1, 1.6, .9), end=(-2., -.75, .7), near=(-.55, -1.25, .75), player=(-.6, -2.6, 2.2))


def beside(out, n):
    """next to the player's own character, same scale as in the game"""
    K = 1 / (3.57 / 1000 * 4)
    with bpy.data.libraries.load(os.path.join(H, '..', 'character', 'baked', 'Outfit.blend')) as (a, b):
        b.objects = [q for q in a.objects if not q.startswith('Face') or q == 'FaceT1']
    O = [o for o in b.objects if o and o.type == 'MESH']
    low = min((o.matrix_world @ Vector(c)).z for o in O for c in o.bound_box)
    grey = bpy.data.materials.new('grey')             # only for the size
    grey.use_nodes = True
    next(q for q in grey.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.16, .17, .18, 1)
    for o in O:
        bpy.context.scene.collection.objects.link(o)
        o.hide_render = False
        o.scale = (K, K, K)
        o.data.materials.clear()
        o.data.materials.append(grey)
        o.location = (-215, 60, -low * K)
    kit.shot(out + '/bag_scale.jpg', (330, -2100, 640), (-110, 0, 250), 60, (1100, 1000), n)
    for o in O:
        bpy.data.objects.remove(o)


def dark(out, n):
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            o.hide_render = True
    bg = next(q for q in bpy.context.scene.world.node_tree.nodes if q.type == 'BACKGROUND')
    bg.inputs[1].default_value = .35
    d = bpy.data.lights.new('stick', 'POINT')
    d.energy, d.color, d.shadow_soft_size = 6e5, (1, .5, .16), 8
    o = bpy.data.objects.new('stick', d)
    o.location = (66, -84, 100)
    bpy.context.scene.collection.objects.link(o)
    kit.shot(out + '/bag_dark.jpg', (-195, -480, 300), (0, 0, 35), 50, (1100, 1000), n)


def main(out, samples='24', views='front', *rest):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.addons.get('cycles') or bpy.ops.preferences.addon_enable(module='cycles')
    if 'baked' in rest:                                      # as the game shows it
        with bpy.data.libraries.load(os.path.join(H, 'baked', 'DropBag.blend')) as (x, y):
            y.objects = [n for n in x.objects if n.startswith('DropBag_')]
        for o in y.objects:
            bpy.context.scene.collection.objects.link(o)
        P = {o.name.split('_')[1]: o for o in y.objects}
    else:
        P = bag.drop_bag().finish()
    for n, o in P.items():
        print('@@', n, len(o.data.polygons), [round(c, 1) for c in o.dimensions], flush=True)
    P['Glow'].data.materials.clear(), P['Glow'].data.materials.append(cl['glow']('g', (1, .55, .2)))
    me = bpy.data.meshes.new('f')
    me.from_pydata([(-40000, -40000, 0), (40000, -40000, 0), (40000, 40000, 0), (-40000, 40000, 0)], [], [(0, 1, 2, 3)])
    f = bpy.data.objects.new('floor', me)
    bpy.context.scene.collection.objects.link(f)
    m = bpy.data.materials.new('floor')
    m.use_nodes = True
    b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (.055, .06, .066, 1), .55
    me.materials.append(m)
    cl['lights'](40)
    for v in views.split(','):
        if v == 'scale':
            beside(out, int(samples))
            continue
        if v == 'dark':
            dark(out, int(samples))
            continue
        v, _, empty = v.partition(':')
        P['Gear'].hide_render = bool(empty)
        d = Vector(VIEWS[v]) * 205
        kit.shot('%s/bag_%s%s.jpg' % (out, v, '_empty' if empty else ''), tuple(d + Vector((0, 0, 40))), (0, 0, 40), 60, (1100, 1000), int(samples))


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    print('@@ ' + traceback.format_exc().replace('\n', '\n@@ '), flush=True)
    os._exit(1)
