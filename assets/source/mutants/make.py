"""One creature in a background Blender:
blender -b --factory-startup --python make.py -- BlindOne [look] [bake] [h=.03] [out=folder]
look renders the dense sculpt from all sides, bake makes the game mesh with pictures, bones and weights."""
import importlib
import os
import sys
import time
import traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import numpy as np
import skin
from sculpt import spike_mesh


def mesh(name, P, T, uv=None):
    """never hand Blender a face that uses a point twice, that is what crashed it before"""
    T = np.asarray(T)
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    assert np.isfinite(P).all() and T.min() >= 0 and T.max() < len(P), name
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(P))
    me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())
    me.loops.add(len(T) * 3)
    me.loops.foreach_set('vertex_index', T.astype(np.int32).ravel())
    me.polygons.add(len(T))
    me.polygons.foreach_set('loop_start', np.arange(0, 3 * len(T), 3, dtype=np.int32))
    me.update(calc_edges=True)
    me.validate()
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def normals(P, T):
    n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    N = np.zeros_like(P)
    for i in range(3):
        for k in range(3):
            N[:, k] += np.bincount(T[:, i], n[:, k], len(P))
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)


def dense(S, M, h):
    P, T, Q = S.surface(h)
    T = np.concatenate([T, Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]) if len(Q) else T
    N = normals(P, T)
    # outward?
    if ((P - P.mean(0)) * N).sum() < 0:
        T, N = T[:, ::-1], -N
    paint, A = S.paints(P, getattr(M, 'SOFT', .05))
    d, C, R = skin.detail(P, N, paint, A, M.COLOURS, getattr(M, 'tint', None))
    P = P + N * d[:, None]
    parts = [(P, T, C, R)]
    for q in S.spikes:
        p, t, u = spike_mesh(q, 14, 14)
        n = normals(p, t)
        a = np.tile(p[-1] - p[0], (len(p), 1))
        a /= np.linalg.norm(a[0])
        _, c, r = skin.detail(p * 3, n, {q['paint']: np.ones(len(p))}, a, M.COLOURS)
        c = c * (.35 + .65 * np.clip(u * 2.2, 0, 1))[:, None]   # dirty at the root
        parts.append((p, t, c, r))
    off = np.cumsum([0] + [len(p[0]) for p in parts])
    P = np.concatenate([p[0] for p in parts])
    T = np.concatenate([p[1] + o for p, o in zip(parts, off)])
    C, R = np.concatenate([p[2] for p in parts]), np.concatenate([p[3] for p in parts])
    o = mesh('High', P, T)
    a = o.data.attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.concatenate([C, np.ones((len(C), 1))], 1).astype(np.float32).ravel())
    a = o.data.attributes.new('Rough', 'FLOAT', 'POINT')
    a.data.foreach_set('value', R.astype(np.float32))
    a = o.data.attributes.new('Glow', 'FLOAT', 'POINT')
    g = np.zeros(len(P), np.float32)
    if 'eye' in paint:
        g[:len(d)] = paint['eye'] > .6
    a.data.foreach_set('value', g)
    m = bpy.data.materials.new('High')
    m.use_nodes = True
    t, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in t if n.type == 'BSDF_PRINCIPLED')
    c, r = t.new('ShaderNodeAttribute'), t.new('ShaderNodeAttribute')
    c.attribute_name, r.attribute_name = 'Col', 'Rough'
    L.new(c.outputs['Color'], b.inputs['Base Color'])
    L.new(r.outputs['Fac'], b.inputs['Roughness'])
    e = t.new('ShaderNodeAttribute')
    e.attribute_name = 'Glow'
    x = t.new('ShaderNodeMath')
    x.operation = 'MULTIPLY'
    x.inputs[1].default_value = 14
    L.new(e.outputs['Fac'], x.inputs[0])
    L.new(x.outputs[0], b.inputs['Emission Strength'])
    b.inputs['Emission Color'].default_value = (1, .42, .08, 1)
    o.data.materials.append(m)
    return o


def main(kind, *do):
    t = time.time()
    M = importlib.import_module(kind.lower())
    S = M.make()
    opt = dict(d.split('=', 1) for d in do if '=' in d)
    out = opt.get('out', os.path.join(HERE, 'out'))
    os.makedirs(out, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    hi = dense(S, M, float(opt.get('h', .03)))
    print('dense', len(hi.data.polygons), round(time.time() - t, 1), flush=True)
    import stage
    if 'look' in do:
        for view in opt.get('views', 'front,side,face,back').split(','):
            stage.shot(os.path.join(out, '%s_%s.jpg' % (kind, view)), M.VIEWS[view], int(opt.get('px', 900)))
    if 'bake' in do:
        import game
        game.bake(S, M, hi, kind, out, opt)
    print('done', round(time.time() - t, 1), flush=True)


try:
    if __name__ == '__main__':
        main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    sys.stdout.flush()
    os._exit(1)
