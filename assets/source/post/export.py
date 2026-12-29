"""python export.py [files]: baked/*.blend to meshes.json; with "files" also what has to be uploaded:
UPLOAD TO ROBLOX/Models/HZ_TradingPost.glb and Trading post pictures/*.jpg (pictures from HZ_OUT). Afterwards run map/run_depot.py."""
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'map')]
import bpy
spec = importlib.util.spec_from_file_location('mapexport', os.path.join(H, '..', 'map', 'export.py'))
mx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mx)

SETS = ('Magpie', 'Anvil', 'Goods', 'Wares')


def arrays(o):
    """one object, in studs, at the size it is uploaded with"""
    me = o.data
    me.calc_loop_triangles()
    n = len(me.loops)
    P, N, U, vi, T = np.empty(len(me.vertices) * 3), np.empty(n * 3), np.empty(n * 2), np.empty(n, int), np.empty(len(me.loop_triangles) * 3, int)
    me.vertices.foreach_get('co', P), me.corner_normals.foreach_get('vector', N), me.uv_layers[0].data.foreach_get('uv', U), me.loops.foreach_get('vertex_index', vi), me.loop_triangles.foreach_get('loops', T)
    row = np.hstack([P.reshape(-1, 3)[vi] * o['size'], N.reshape(-1, 3), U.reshape(-1, 2)])
    _, first, back = np.unique(np.round(row, 4), axis=0, return_index=True, return_inverse=True)
    row, idx = row[first], back.reshape(-1)[T].reshape(-1, 3)
    idx = idx[(idx[:, 0] != idx[:, 1]) & (idx[:, 1] != idx[:, 2]) & (idx[:, 0] != idx[:, 2])]
    return mx.mesh(dict(pos=row[:, :3], nrm=row[:, 3:6], uv=row[:, 6:], idx=idx))


def main(*do):
    M, reg = [], {}
    for s in SETS:
        bpy.ops.wm.open_mainfile(filepath=os.path.join(H, 'baked', s + '.blend'))
        for o in sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name):
            m, n = arrays(o), 'HZ_Post_' + o.name
            assert len(m['idx']) < 20000, (n, len(m['idx']))
            M.append((n, m))
            reg[n] = dict(i=len(M) - 1, s=np.round(m['s'], 4).tolist(), c=np.round(m['c'], 5).tolist(), k=o['size'], set=s, of=s if s in SETS[:2] else o.name, tris=len(m['idx']), h=hashlib.md5(np.round(m['pos'], 3).tobytes() + m['idx'].tobytes()).hexdigest()[:10])
    f = os.path.join(H, 'ids.json')
    ids, g = json.load(open(f)) if os.path.exists(f) else {}, os.path.join(H, 'meshes.json')
    old = json.load(open(g)) if os.path.exists(g) else {}
    changed = [n for n in reg if n in ids and old.get(n, {}).get('h') != reg[n]['h']]
    assert not changed, 'uploaded mesh changed: %s' % changed
    json.dump(reg, open(g, 'w'), indent=0, sort_keys=True)
    if 'files' in do:
        mx.write_glb(os.path.join(mx.UP, 'Models', 'HZ_TradingPost.glb'), M)
        d = os.path.join(mx.UP, 'Trading post pictures')
        os.makedirs(d, exist_ok=True)
        for s in SETS:
            for c in 'CNRM':
                shutil.copy2(os.path.join(os.environ.get('HZ_OUT', os.path.join(H, 'out')), 'HZ_Post%s_%s.jpg' % (s, c)), d)
    print('meshes', len(M), 'triangles', sum(q['tris'] for q in reg.values()), 'without a number', sum(n not in ids for n in reg))


if __name__ == '__main__':
    main(*sys.argv[1:])
