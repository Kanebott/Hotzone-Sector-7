"""python bake.py <Magpie|Anvil|Goods|Wares> [size]: takes the pieces that lib.py built (HZ_LIB), brings them down to a size for the game and bakes one set of
pictures HZ_Post<set>_C/N/R/M.jpg into HZ_OUT. The result is baked/<set>.blend: Goods = kit pieces, Wares = the game's items.
A garment keeps its folds: the normals are taken from its own fine mesh."""
import math
import os
import sys
import time
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'weapons')]
import bpy
from mathutils import Matrix
import layout

LIB, OUT = os.environ.get('HZ_LIB', '/tmp/w/lib'), os.environ.get('HZ_OUT', os.path.join(H, 'out'))
SETS = dict(Magpie=['magpie'], Anvil=['anvil'], Goods=sorted({q[0] for q in layout.KITS}), Wares=sorted({q[0] for q in layout.ITEMS}))
SOFT, HARD, EACH = 18500, 15500, dict(Goods=4200, Wares=1500)  # triangles
T0 = time.time()
say = lambda *a: print(*a, round(time.time() - T0), flush=True)


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def area(o):
    a = np.empty(len(o.data.polygons))
    o.data.polygons.foreach_get('area', a)
    return float(a.sum())


def thin(o, goal):
    """a lighter copy; the fine one stays for the normals"""
    n = o.copy()
    n.data = o.data.copy()
    bpy.context.scene.collection.objects.link(n)
    k = goal / max(tris(o), 1)
    if k < 1:
        m = n.modifiers.new('d', 'DECIMATE')
        m.ratio, m.use_collapse_triangulate = k, True
        me = bpy.data.meshes.new_from_object(n.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        n.modifiers.clear()
        n.data = me
    return n


def pick(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[-1]


def join(objs, name):
    pick(objs)
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = name
    return o


def unwrap(objs, dense, margin=.003):
    """islands of all objects on one sheet; dense[i] = how much finer than the others, on top of the size in the game"""
    for o in objs:
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UV')
        pick([o])
        bpy.ops.object.mode_set(mode='EDIT'), bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0., area_weight=.3), bpy.ops.uv.select_all(action='SELECT'), bpy.ops.uv.average_islands_scale()
        bpy.ops.object.mode_set(mode='OBJECT')
    for o, d in zip(objs, dense):
        uv = np.empty(len(o.data.loops) * 2)
        o.data.uv_layers[0].data.foreach_get('uv', uv)
        q = uv.reshape(-1, 2)
        a = 0.
        for p in o.data.polygons:
            c = q[p.loop_start:p.loop_start + p.loop_total]
            a += abs(np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])) / 2
        q *= math.sqrt(area(o) / max(a, 1e-12)) * d * .001
        o.data.uv_layers[0].data.foreach_set('uv', q.reshape(-1))
    pick(objs)
    bpy.ops.object.mode_set(mode='EDIT'), bpy.ops.mesh.select_all(action='SELECT'), bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=margin, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')


def tap(m):
    """nodes that show colour, roughness and metal as plain light"""
    t, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in t if n.type == 'BSDF_PRINCIPLED')
    o = next(n for n in t if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    b.name, o.name = 'look', 'out'
    lit = b.inputs['Emission Strength'].default_value > 0 and not b.inputs['Emission Strength'].is_linked and (b.inputs['Emission Color'].is_linked or max(b.inputs['Emission Color'].default_value[:3]) > 0)
    for ch, s in (('C', 'Emission Color' if lit else 'Base Color'), ('R', 'Roughness'), ('M', 'Metallic')):
        e = t.get('bake_' + ch) or t.new('ShaderNodeEmission')
        e.name = 'bake_' + ch
        s = b.inputs[s]
        if s.is_linked:
            L.new(s.links[0].from_socket, e.inputs[0])
        else:
            v = s.default_value
            e.inputs[0].default_value = tuple(v) if hasattr(v, '__len__') else (v, v, v, 1)


def look(ch, mats, img=None):
    for m in mats:
        t = m.node_tree
        t.links.new(t.nodes['look' if ch == 'N' else 'bake_' + ch].outputs[0], t.nodes['out'].inputs[0])
        if img:
            n = t.nodes.get('target') or t.nodes.new('ShaderNodeTexImage')
            n.name, n.image = 'target', img
            t.nodes.active = n


def main(name, size=2048):
    size = int(size)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.addons.get('cycles') or bpy.ops.preferences.addon_enable(module='cycles')
    os.makedirs(OUT, exist_ok=True), os.makedirs(os.path.join(H, 'baked'), exist_ok=True)
    s = bpy.context.scene
    s.render.engine, s.cycles.device, s.cycles.use_denoising = 'CYCLES', 'CPU', False
    b = s.render.bake
    b.margin, b.margin_type, b.use_clear = 8, 'EXTEND', False
    final, pairs, dense = [], [], []
    for i, n in enumerate(SETS[name]):
        with bpy.data.libraries.load(os.path.join(LIB, n + '.blend')) as (_, d):
            d.collections = [n]
        s.collection.children.link(bpy.data.collections[n])
        fine = [o for o in bpy.data.collections[n].objects if not o.name.startswith('AssaultRifle_')]
        for o in list(bpy.data.collections[n].objects):
            if o not in fine:
                bpy.data.objects.remove(o)
        bpy.context.view_layer.update()
        if name in EACH:
            pick(fine)
            o = thin(join(fine, n + '_fine'), EACH[name])
            o.name = n
            bpy.data.objects.remove(bpy.data.objects[n + '_fine'])
            k = next(q[5] for q in layout.KITS + layout.ITEMS if q[0] == n)
            o.data.transform(Matrix.Identity(4))
            o.location = (0, 0, 0)
            o['size'] = k
            final.append(o), dense.append(k / layout.S if name == 'Goods' else k)
        else:
            cloth, hard = [o for o in fine if not o.name.split('.')[0].endswith('_Body')], [o for o in fine if o.name.split('.')[0].endswith('_Body')]
            w = {o.name: max(area(o), 4e4) ** .7 for o in cloth}
            low = []
            for o in cloth:
                q = thin(o, SOFT * .985 * w[o.name] / sum(w.values()))
                low.append(q), pairs.append((o, len(low) - 1))
            hard_ = join([thin(o, HARD) for o in hard], n.capitalize() + 'Gear')
            for o in hard:
                bpy.data.objects.remove(o)
            final, dense = low + [hard_], [2.2 if any(k in o.name for k in ('Head', 'Beard', 'Hood', 'Face', 'Beak', 'Scarf', 'Hand')) else 1. for o in cloth] + [1.6]
    say('thin', sum(tris(o) for o in final))
    unwrap(final, dense)
    say('unwrapped')
    for o, _ in pairs:
        o.hide_render = True
    mats = {m for o in final for m in o.data.materials} | {m for o, _ in pairs for m in o.data.materials}
    for m in mats:
        tap(m)
    # the items and goods stand on the same spot: one at a time, so they do not shade each other
    apart = name in EACH
    for ch in 'CRMN':
        img = bpy.data.images.new('HZ_Post%s_%s' % (name, ch), size, size, alpha=False)
        img.colorspace_settings.name = 'sRGB' if ch == 'C' else 'Non-Color'
        img.generated_color = (.5, .5, 1, 1) if ch == 'N' else (.05, .05, .05, 1)
        look(ch, mats, img)
        s.cycles.samples = 8 if ch == 'N' else 10
        kind = 'NORMAL' if ch == 'N' else 'EMIT'
        if apart:
            for o in final:
                o.hide_render = True
            for o in final:
                o.hide_render = False
                pick([o])
                bpy.ops.object.bake(type=kind)
                o.hide_render = True
        elif ch == 'N':
            pick([final[-1]])
            bpy.ops.object.bake(type=kind)
            for o in final:
                o.hide_render = True
            for o, i in pairs:
                o.hide_render = final[i].hide_render = False
                pick([o, final[i]])
                bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=6., max_ray_distance=16.)
                o.hide_render = final[i].hide_render = True
        else:
            pick(final)
            bpy.ops.object.bake(type=kind)
        img.filepath_raw, img.file_format = '%s/HZ_Post%s_%s.jpg' % (OUT, name, ch), 'JPEG'
        img.save(quality=94)
        say(ch)
    for o, _ in pairs:
        bpy.data.objects.remove(o)
    lamp = {m.name for m in mats if m.name.startswith('EyeGlow')}
    if not apart:
        final = [join(final[:-1], name + 'Cloth'), final[-1]]
        g = final[-1]
        glow = [i for i, m in enumerate(g.data.materials) if m.name in lamp]
        if glow:                                              # shining lenses are a piece of their own
            pick([g])
            sel = np.isin([p.material_index for p in g.data.polygons], glow)
            for q in (g.data.vertices, g.data.edges):
                q.foreach_set('select', [False] * len(q))
            g.data.polygons.foreach_set('select', sel)
            bpy.context.tool_settings.mesh_select_mode = (False, False, True)
            bpy.ops.object.mode_set(mode='EDIT'), bpy.ops.mesh.separate(type='SELECTED'), bpy.ops.object.mode_set(mode='OBJECT')
            q = next(o for o in bpy.context.selected_objects if o != g)
            q.name = name + 'Glow'
            final.append(q)
        for o in final:
            o['size'] = layout.S
    m = bpy.data.materials.new('baked_Post' + name)
    for o in final:
        o.hide_render = False
        o.data.materials.clear()
        o.data.materials.append(m)
        o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    for o in list(bpy.data.objects):
        if o not in final:
            bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
    for i in list(bpy.data.images):
        bpy.data.images.remove(i)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, 'baked', name + '.blend'), compress=True)
    say({o.name: tris(o) for o in final})


if __name__ == '__main__':
    main(*sys.argv[1:])
