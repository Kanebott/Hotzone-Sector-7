"""Dense sculpt -> game model: a light mesh, baked pictures, bones and weights, written as one .glb for Studio's importer.
Joints carry no rotation, so the game can turn them along the axes of the body."""
import json
import os
import struct
import bpy
import numpy as np
from sculpt import spike_mesh

MAP = np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]])        # (x, y forward, z up) to Roblox (x, y up, -z forward)
SIZE = 2048


def light(S, M, h, tris):
    """body from the plain shapes, thinned out, then the teeth and claws with few sides"""
    from make import mesh
    P, T, Q = S.surface(h)
    T = np.concatenate([T, Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    if (n * (P[T].mean(1) - P.mean(0))).sum() < 0:
        T = T[:, ::-1]
    # crumbs that float free are noise of the field
    L = np.arange(len(P))
    while True:
        m = L[T].min(1)
        N = L.copy()
        for i in range(3):
            np.minimum.at(N, T[:, i], m)
        N = N[N]
        if (N == L).all():
            break
        L = N
    c = np.bincount(L[T[:, 0]], minlength=len(P))
    T = T[c[L[T[:, 0]]] > 120]
    use = np.unique(T)
    P, T = P[use], np.searchsorted(use, T)
    o = mesh('Low', P, T)
    d = o.modifiers.new('d', 'DECIMATE')
    d.ratio = tris / len(T)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.modifier_apply(modifier='d')
    P = np.array([v.co for v in o.data.vertices])
    T = np.array([p.vertices[:] for p in o.data.polygons])
    bpy.data.objects.remove(o)
    names = [b[0] for b in S.bones]
    W = weights(S, P, T)
    parts, k = [(P, T, W)], len(P)
    for q in S.spikes:
        p, t, _ = spike_mesh(q, 3 if q['paint'] == 'fur' else 4 if q['r'] < .1 else 5, 3 if q['r'] < .05 else 4)
        w = np.zeros((len(p), len(names)))
        w[:, names.index(q['bone'])] = 1
        parts.append((p, t + k, w))
        k += len(p)
    P, T, W = (np.concatenate([a[i] for a in parts]) for i in range(3))
    return mesh('Low', P, T), W


def weights(S, P, T):
    W = S.weights(P)
    lost = W.sum(1) < 1e-3
    if lost.any():
        W[lost] = S.weights(P[lost], 1.)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)
    n = np.bincount(E.ravel(), minlength=len(P))[:, None]
    for _ in range(4):                                       # soft joints
        A = np.zeros_like(W)
        np.add.at(A, E[:, 0], W[E[:, 1]])
        np.add.at(A, E[:, 1], W[E[:, 0]])
        W = .5 * W + .5 * A / np.maximum(n, 1)
    cut = np.sort(W, 1)[:, -4][:, None]
    W = np.where((W >= cut) & (W > .02), W, 0)
    return W / W.sum(1, keepdims=True)


def fill(a):
    """spread the colours into the gaps between the islands, so small mip levels stay clean"""
    levels = [(a[..., :3] * a[..., 3:], a[..., 3:])]
    while levels[-1][0].shape[0] > 1:
        c, w = levels[-1]
        levels.append(tuple((x[::2, ::2] + x[1::2, ::2] + x[::2, 1::2] + x[1::2, 1::2]) / 4 for x in (c, w)))
    up = levels[-1][0] / np.maximum(levels[-1][1], 1e-6)
    for c, w in levels[-2::-1]:
        up = up.repeat(2, 0).repeat(2, 1)
        k = np.clip(w, 0, 1)
        up = np.where(w > 1e-4, c / np.maximum(w, 1e-6), 0) * k + up * (1 - k)
    a[..., :3] = up
    a[..., 3] = 1
    return a


def image(name, size, data):
    m = bpy.data.images.new(name, size, size, alpha=True, float_buffer=False)
    m.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    return m


def bake(S, M, hi, kind, out, opt):
    import stage
    sc = stage.build()
    for n in ('Key', 'Rim', 'Rim2', 'Fill'):
        bpy.data.objects[n].hide_render = True
    bpy.data.objects['Floor'].hide_render = True
    size = int(opt.get('size', SIZE))
    lo, W = light(S, M, float(opt.get('lh', .045)), int(opt.get('tris', getattr(M, 'TRIS', 5500))))
    bpy.ops.object.select_all(action='DESELECT')
    lo.select_set(True)
    bpy.context.view_layer.objects.active = lo
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0025, area_weight=.3)
    bpy.ops.uv.pack_islands(margin=.0022, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    mat = bpy.data.materials.new('Low')
    mat.use_nodes = True
    node = mat.node_tree.nodes.new('ShaderNodeTexImage')
    mat.node_tree.nodes.active = node
    lo.data.materials.append(mat)
    t, L = hi.data.materials[0].node_tree.nodes, hi.data.materials[0].node_tree.links
    outn = next(n for n in t if n.type == 'OUTPUT_MATERIAL')
    em = t.new('ShaderNodeEmission')
    att = {n.attribute_name: n for n in t if n.type == 'ATTRIBUTE'}
    bsdf = next(n for n in t if n.type == 'BSDF_PRINCIPLED')
    hi.select_set(True)
    kw = dict(use_selected_to_active=True, cage_extrusion=getattr(M, 'CAGE', .045), max_ray_distance=getattr(M, 'CAGE', .045) * 3.5, margin=10, use_clear=True)
    I = {}

    def run(name, kind_, samples, data, src=None):
        node.image = image(name, size, data)
        if src:
            L.new(src, em.inputs['Color'])
            L.new(em.outputs[0], outn.inputs['Surface'])
        else:
            L.new(bsdf.outputs[0], outn.inputs['Surface'])
        sc.cycles.samples = samples
        bpy.ops.object.bake(type=kind_, **kw)
        a = np.empty(size * size * 4, np.float32)
        node.image.pixels.foreach_get(a)
        I[name] = fill(a.reshape(size, size, 4))
    sc.cycles.use_denoising = False
    run('C', 'EMIT', 4, False, att['Col'].outputs['Color'])
    run('R', 'EMIT', 2, True, att['Rough'].outputs['Fac'])
    run('N', 'NORMAL', 4, True)
    run('A', 'AO', 48, True)
    ao = I['A'][..., :1]
    C = I['C'].copy()
    C[..., :3] *= .30 + .70 * ao ** .8
    orm = np.ones((size, size, 4), np.float32)
    orm[..., 0], orm[..., 1], orm[..., 2] = ao[..., 0], I['R'][..., 0], 0
    files = []
    for name, a, data in (('C', C, False), ('N', I['N'], True), ('ORM', orm[::2, ::2], True)):
        m = image(kind + '_' + name, a.shape[0], data)
        m.pixels.foreach_set(np.clip(a, 0, 1).ravel().astype(np.float32))
        m.filepath_raw, m.file_format = os.path.join(out, 'HZM_%s_%s.png' % (kind, name)), 'PNG'
        m.save()
        files.append(m.filepath_raw)
    info = write(S, kind, lo, W, files, os.path.join(out, 'HZM_%s.glb' % kind))
    print('game', kind, info, flush=True)


def write(S, kind, lo, W, files, path):
    me = lo.data
    P = np.array([v.co for v in me.vertices])
    n = np.array([v.normal for v in me.vertices])
    F = np.array([p.vertices[:] for p in me.polygons]).ravel()
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2)
    key = np.stack([F, *np.round(uv.T * 1e5)], 1).astype(np.int64)
    _, first, idx = np.unique(key, axis=0, return_index=True, return_inverse=True)
    idx, v = idx.ravel(), F[first]
    p, nr, uv, w = P[v] @ MAP.T, n[v] @ MAP.T, uv[first].copy(), W[v]
    uv[:, 1] = 1 - uv[:, 1]
    j = np.argsort(-w, 1)[:, :4]
    jw = np.take_along_axis(w, j, 1)
    jw /= jw.sum(1, keepdims=True)
    j = np.where(jw > 0, j + 1, 0)                           # joint 0 is the root and moves nothing itself
    tri = idx.reshape(-1, 3)
    tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
    blob, views, acc = bytearray(), [], []

    def push(a, target=None, kind_='SCALAR', comp=5126, **k):
        while len(blob) % 4:
            blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, **({'target': target} if target else {})))
        blob.extend(a.tobytes())
        acc.append(dict(bufferView=len(views) - 1, componentType=comp, count=len(a), type=kind_, **k))
        return len(acc) - 1
    names = ['Root'] + [b[0] for b in S.bones]
    at = np.array([[0., 0, 0]] + [b[2] @ MAP.T for b in S.bones])
    par = [None] + [names.index(b[1]) if b[1] else 0 for b in S.bones]
    ib = np.tile(np.eye(4), (len(names), 1, 1))
    ib[:, 3, :3] = -at                                       # stored column by column
    p32 = p.astype('<f4')
    nr = (nr / np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)).astype('<f4')
    a = dict(POSITION=push(p32, 34962, 'VEC3', min=p32.min(0).tolist(), max=p32.max(0).tolist()), NORMAL=push(nr, 34962, 'VEC3'), TEXCOORD_0=push(uv.astype('<f4'), 34962, 'VEC2'),
             JOINTS_0=push(j.astype('u1'), 34962, 'VEC4', 5121), WEIGHTS_0=push(jw.astype('<f4'), 34962, 'VEC4'))
    tris = push(tri.astype('<u4').reshape(-1), 34963, 'SCALAR', 5125)
    inv = push(ib.astype('<f4').reshape(len(names), 16), None, 'MAT4')
    imgs = []
    for f in files:
        d = open(f, 'rb').read()
        while len(blob) % 4:
            blob.append(0)
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(d)))
        blob.extend(d)
        imgs.append(dict(name=os.path.splitext(os.path.basename(f))[0], mimeType='image/png', bufferView=len(views) - 1))
    while len(blob) % 4:
        blob.append(0)
    nodes = [dict(name='HZM_' + kind, children=[1, 2]), dict(name=kind, mesh=0, skin=0)]
    for i, m in enumerate(names):
        q = dict(name=m, translation=(at[i] - (at[par[i]] if i else 0)).round(5).tolist())
        c = [k + 2 for k in range(len(names)) if par[k] == i]
        nodes.append(dict(q, children=c) if c else q)
    g = dict(asset=dict(version='2.0', generator='Hotzone'), scene=0, scenes=[dict(nodes=[0])], nodes=nodes,
             meshes=[dict(name=kind, primitives=[dict(attributes=a, indices=tris, material=0)])],
             skins=[dict(name=kind, joints=[i + 2 for i in range(len(names))], inverseBindMatrices=inv, skeleton=2)],
             materials=[dict(name=kind, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=2), metallicFactor=1, roughnessFactor=1), normalTexture=dict(index=1))],
             textures=[dict(source=i, sampler=0) for i in range(3)], samplers=[dict(magFilter=9729, minFilter=9987)], images=imgs,
             accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(blob))])
    s = json.dumps(g, separators=(',', ':')).encode()
    s += b' ' * (-len(s) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(s) + len(blob)) + struct.pack('<I4s', len(s), b'JSON') + s + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
    # what the game needs to know: joints and size
    rig = dict(size=(p.max(0) - p.min(0)).round(4).tolist(), middle=((p.max(0) + p.min(0)) / 2).round(4).tolist(),
               bones=[dict(name=m, parent=names[par[i]] if i else None, at=at[i].round(4).tolist()) for i, m in enumerate(names)])
    json.dump(rig, open(os.path.splitext(path)[0] + '.json', 'w'), indent=1)
    return dict(tris=len(tri), points=len(p), bones=len(names), mb=round(os.path.getsize(path) / 1e6, 1))
