"""python make.py [size]: cuts the survivor into the 15 body parts of an R15 character plus one face per mask, bakes the
detailed model onto light meshes and saves baked/Outfit.blend. Pictures HZ_Operator_* and HZ_OperatorFaces_* go to HZ_OUT (default out/)."""
import math
import os
import sys
import time
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import bpy
import bmesh
import numpy as np
import survivor as sv
sys.path.append(os.path.join(H, '..', 'weapons'))
import kit as wk

OUT = os.environ.get('HZ_OUT', os.path.join(H, 'out'))
WAIST, KNEE, ELBOW, WRIST, ANKLE = -4.75, -8.15, -4.28 + sv.UP, -5.93 + sv.UP, -9.25
FACES = dict(FaceRag=None, FaceT1='mask1', FaceT2='mask2', FaceT3='mask3')
SIZE = 2048
seen, group = set(), {}


def done(name):
    new = [o for o in bpy.data.objects if o.name not in seen and o.type in ('MESH', 'CURVE')]
    seen.update(o.name for o in new)
    group[name] = new


def bounds(o):
    P = np.array([o.matrix_world @ sv.V(c) for c in o.bound_box])
    return P.min(0), P.max(0)


def outward(p, f, axis):
    """turns every loose piece to face away from its own middle, or from the limb it lies on when it is nearly flat:
    Roblox does not draw a back face, and the bake looks for the detail behind the front"""
    bm = bmesh.new()
    vs = [bm.verts.new(q) for q in p]
    for t in f:
        try:
            bm.faces.new([vs[i] for i in t])
        except ValueError:                                   # the same triangle twice
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.verts.index_update()
    seen, out = set(), []
    for s in bm.faces:
        if s in seen:
            continue
        seen.add(s)
        isle, todo = [], [s]
        while todo:
            q = todo.pop()
            isle.append([v.index for v in q.verts])
            for e in q.edges:
                for r in e.link_faces:
                    if r not in seen:
                        seen.add(r), todo.append(r)
        t = np.array(isle)
        a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]
        n, m = np.cross(b - a, c - a), (a + b + c) / 3
        w = np.linalg.norm(n, axis=1)
        mid = (m * w[:, None]).sum(0) / max(w.sum(), 1e-9)
        away = ((m - mid) * n).sum() / max((np.linalg.norm(m - mid, axis=1) * w).sum(), 1e-9)
        if abs(away) < .2:
            away = ((m - axis)[:, :2] * n[:, :2]).sum()
        out.append(t if away >= 0 else t[:, ::-1])
    bm.free()
    return p, np.concatenate(out) if out else f


def light(objs):
    """{object name: (points, triangles)}: light copies in world space. What is missing is so small that the bake alone shows it.
    Everything is evaluated in two goes, because every single one costs a look at the whole scene"""
    use, off = [], []
    for o in objs:
        lo, hi = bounds(o)
        d = np.linalg.norm(hi - lo)
        if (o.data.bevel_depth < .035) if o.type == 'CURVE' else d < .16:
            continue
        use.append(o)
        if o.type == 'CURVE':
            o.data.bevel_resolution = 1
        for m in o.modifiers:
            if m.type == 'SOLIDIFY' or (m.type == 'BEVEL' and d < 1.2):
                m.show_viewport = False
                off.append(m)
    g = bpy.context.evaluated_depsgraph_get()
    g.update()
    L = []
    for o in use:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(g), depsgraph=g)
        me.transform(o.matrix_world)
        L.append((o, me))
    for m in off:
        m.show_viewport = True
    C = []
    for o, me in L:
        if o.type == 'CURVE':
            o.data.bevel_resolution = 4
        if not me.polygons:
            continue
        me.calc_loop_triangles()
        n, area = len(me.loop_triangles), sum(p.area for p in me.polygons)
        want = 24 + (50 if o.type == 'CURVE' else 95) * area
        c = bpy.data.objects.new('light', me)
        bpy.context.scene.collection.objects.link(c)
        if n > want:
            c.modifiers.new('d', 'DECIMATE').ratio = want / n
        C.append((o.name, c))
    print('copies', len(C), round(time.time() - T0), flush=True)
    g = bpy.context.evaluated_depsgraph_get()
    g.update()
    out = {}
    for n, c in C:
        m2 = bpy.data.meshes.new_from_object(c.evaluated_get(g), depsgraph=g)
        m2.calc_loop_triangles()
        out[n] = np.array([v.co[:] for v in m2.vertices]), np.array([t.vertices[:] for t in m2.loop_triangles])
    for _, c in C:
        bpy.data.objects.remove(c)
    return out


def piece(name, L):
    """one mesh of [(points, triangles)]"""
    P, F, n = [], [], 0
    for p, f in L:
        P.append(p), F.append(f + n)
        n += len(p)
    P, F = np.concatenate(P), np.concatenate(F)
    use, back = np.unique(F, return_inverse=True)
    me = bpy.data.meshes.new(name)
    me.from_pydata(P[use].tolist(), [], back.reshape(-1, 3).tolist())
    me.validate()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def cut(L, keep):
    """the triangles whose middle passes keep(middles)"""
    return [(p, f[k]) for p, f in L for k in (keep(p[f].mean(1)),) if k.any()]


def lows():
    out, Q = {}, light([o for L in group.values() for o in L])
    print('light', round(time.time() - T0), flush=True)
    for g, objs in group.items():
        L = [(o, Q[o.name]) for o in objs if o.name in Q]
        P = np.concatenate([p for _, (p, _) in L])
        axis = (P.min(0) + P.max(0)) / 2
        L = [(o, outward(*q, axis)) for o, q in L]
        side = g.split('_')[0]
        mid = lambda o: sum(b[2] for b in bounds(o)) / 2
        tall = lambda o: bounds(o)[1][2] - bounds(o)[0][2]
        if g.startswith('Face'):
            out[g] = (piece(g, cut([q for _, q in L], lambda c: c[:, 1] < .30)), g)        # the hood hides the rest
        elif g == 'Head':
            out['Head'] = (piece('Head', [q for _, q in L]), g)
        elif g == 'Torso':
            up, low = [], []
            for o, q in L:
                if tall(o) > 1.6 and bounds(o)[0][2] < WAIST - .3:
                    up += cut([q], lambda c: c[:, 2] > WAIST - .1)
                    low += cut([q], lambda c: c[:, 2] < WAIST + .1)
                else:
                    (low if mid(o) < WAIST + .15 else up).append(q)
            out['UpperTorso'], out['LowerTorso'] = (piece('UpperTorso', up), g), (piece('LowerTorso', low), g)
        elif g.endswith('Arm'):
            B = dict(UpperArm=[], LowerArm=[], Hand=[])
            for o, q in L:
                B['UpperArm' if mid(o) > ELBOW else 'LowerArm' if mid(o) > WRIST + .02 else 'Hand'].append(q)
            for k, v in B.items():
                out[side + k] = (piece(side + k, v), g)
        else:
            B = dict(UpperLeg=[], LowerLeg=[], Foot=[])
            for o, q in L:
                if tall(o) > 3:                              # the trouser leg: both halves overlap in the knee, so bending opens no gap
                    B['UpperLeg'] += cut([q], lambda c: c[:, 2] > KNEE - .32)
                    B['LowerLeg'] += cut([q], lambda c: (c[:, 2] < KNEE + .32) & (c[:, 2] > -9.5))
                else:
                    B['UpperLeg' if mid(o) > KNEE + .38 else 'LowerLeg' if mid(o) > ANKLE else 'Foot'].append(q)
            for k, v in B.items():
                out[side + k] = (piece(side + k, v), g)
    return out


def solid():
    """every group becomes one detailed mesh: thousands of small objects make each bake wait for the scene"""
    for g, objs in group.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = next(o for o in objs if o.type == 'MESH')
        bpy.ops.object.convert(target='MESH')
        bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        o.name = 'high_' + g
        group[g] = [o]


def channels():
    """emission nodes for colour, roughness and metal next to the real shader of every material"""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith('baked'):
            continue
        t, L = m.node_tree.nodes, m.node_tree.links
        b, out = (next((n for n in t if n.type == q), None) for q in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'))
        if not b:
            continue
        b.name, out.name = 'look', 'out'
        if m.name == 'dosimeter':
            b.inputs['Base Color'].default_value = (1, .45, .08, 1)
        for ch, s in (('C', 'Base Color'), ('R', 'Roughness'), ('M', 'Metallic')):
            e, i = t.new('ShaderNodeEmission'), b.inputs[s]
            e.name = 'bake_' + ch
            if i.is_linked:
                L.new(i.links[0].from_socket, e.inputs['Color'])
            else:
                v = i.default_value
                e.inputs['Color'].default_value = tuple(v) if ch == 'C' else (v, v, v, 1)


def bake(name, L):
    """L: [(light mesh, its detailed objects)] onto one set of pictures"""
    s = bpy.context.scene
    s.render.engine, s.cycles.samples, s.cycles.use_denoising = 'CYCLES', 4, False
    try:                                                     # the graphics card, where there is one
        p = bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type = 'OPTIX'
        p.get_devices()
        for d in p.devices:
            d.use = d.type == 'OPTIX'
        s.cycles.device = 'GPU'
    except TypeError:
        s.cycles.device = 'CPU'
    B = s.render.bake
    B.use_selected_to_active, B.cage_extrusion, B.max_ray_distance, B.margin, B.use_clear = True, .10, .34, 10, False
    m = bpy.data.materials.new('target')
    m.use_nodes = True
    t = m.node_tree.nodes.new('ShaderNodeTexImage')
    m.node_tree.nodes.active = t
    for o, _ in L:
        o.data.materials.clear(), o.data.materials.append(m)
    for ch in 'CRMN':
        img = bpy.data.images.new('HZ_%s_%s' % (name, ch), SIZE, SIZE, alpha=False)
        img.colorspace_settings.name = 'sRGB' if ch == 'C' else 'Non-Color'
        img.generated_color = (.5, .5, 1, 1) if ch == 'N' else (.12, .10, .07, 1) if ch == 'C' else (.8, .8, .8, 1) if ch == 'R' else (0, 0, 0, 1)
        t.image = img
        for q in bpy.data.materials:
            if q.use_nodes and 'bake_C' in q.node_tree.nodes:
                n = q.node_tree.nodes
                q.node_tree.links.new(n['look' if ch == 'N' else 'bake_' + ch].outputs[0], n['out'].inputs[0])
        for o, high in L:
            for q in bpy.data.objects:
                q.hide_render = q is not o and q not in high
            bpy.ops.object.select_all(action='DESELECT')
            for h in high:
                h.select_set(True)
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.bake(type='NORMAL' if ch == 'N' else 'EMIT')
        if ch == 'N':                                        # some detailed pieces are inside out: their normals come out reversed
            a = np.empty(SIZE * SIZE * 4, np.float32)
            img.pixels.foreach_get(a)
            a = a.reshape(-1, 4)
            back = a[:, 2] < .5
            a[back, :3] = 1 - a[back, :3]
            img.pixels.foreach_set(a.ravel())
        img.filepath_raw, img.file_format = '%s/HZ_%s_%s.jpg' % (OUT, name, ch), 'JPEG'
        img.save(quality=94)
        print(name, ch, round(time.time() - T0), flush=True)
    for q in bpy.data.objects:
        q.hide_render = False
    look = wk.baked(name, OUT)
    for o, _ in L:
        o.data.materials.clear(), o.data.materials.append(look)


def main():
    os.makedirs(OUT, exist_ok=True), os.makedirs(os.path.join(H, 'baked'), exist_ok=True)
    bpy.data.batch_remove(list(bpy.data.objects))
    k = sv.kit()
    sv.survivor(k, None, done)
    group['FaceRag'] = group.pop('Face')
    for n, m in FACES.items():
        if m:
            sv.wear_face(k, m)
            done(n)
    print('modelled', len(seen), round(time.time() - T0), flush=True)
    bpy.context.view_layer.update()
    P = lows()
    print('built', round(time.time() - T0), {n: len(o.data.polygons) for n, (o, _) in P.items()}, sum(len(o.data.polygons) for o, _ in P.values()), flush=True)
    solid()
    print('joined', round(time.time() - T0), flush=True)
    channels()
    for name, L in (('Operator', [q for q in P.items() if not q[0].startswith('Face')]), ('OperatorFaces', [q for q in P.items() if q[0].startswith('Face')])):
        wk.unwrap([o for _, (o, _) in L], .003)
        bake(name, [(o, group[g]) for _, (o, g) in L])
    for objs in group.values():
        for o in objs:
            bpy.data.objects.remove(o)
    for m in list(bpy.data.materials):
        if not m.name.startswith('baked'):
            bpy.data.materials.remove(m)
    bpy.data.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, 'baked', 'Outfit.blend'), compress=True)
    print('done', round(time.time() - T0), flush=True)


if __name__ == '__main__':
    T0 = time.time()
    if len(sys.argv) > 1:
        SIZE = int(sys.argv[1])
    main()
