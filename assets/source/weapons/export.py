"""blender -b --factory-startup --python export.py -- : baked weapons (HZ_OUT/*.blend) to the game. HZ_OUT=<full path>/baked uses the committed ones.
1. UPLOAD TO ROBLOX/Models/HZ_Weapons.glb and HZ_Weapons2.glb (the second set of guns) for the import in Studio, and Pictures/HZ_<Weapon>_*.jpg
2. src/shared/Config/WeaponRigs.luau: where muzzle, sights and hands are, in studs from the grip
3. assets/weapons/Weapons.rbxm: the parts with their numbers from ids.json (written by ids.py); empty until the upload"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'map')]
import bpy
import numpy as np
import guns
import hands
from make import MAKE, NEW, OUT

# the map's exporter has the same name as this file
import importlib.util
spec = importlib.util.spec_from_file_location('mapexport', os.path.join(HERE, '..', 'map', 'export.py'))
mx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mx)

ROOT = mx.ROOT
K = 3.57 / 1000                                              # millimetres to studs
TO = np.array([[0, -1., 0], [0, 0, 1.], [-1., 0, 0]])        # muzzle X, left Y, up Z -> right X, up Y, muzzle -Z


def arrays(o):
    me = o.data
    n = len(me.loops)
    vi, uv, nr, co = np.empty(n, int), np.empty(n * 2), np.empty(n * 3), np.empty(len(me.vertices) * 3)
    me.loops.foreach_get('vertex_index', vi)
    me.uv_layers[0].data.foreach_get('uv', uv)
    me.corner_normals.foreach_get('vector', nr)
    me.vertices.foreach_get('co', co)
    assert all(len(p.loop_indices) == 3 for p in me.polygons), o.name
    A = np.hstack([co.reshape(-1, 3)[vi], nr.reshape(-1, 3), uv.reshape(-1, 2)])
    _, first, back = np.unique(np.round(A, 4), axis=0, return_index=True, return_inverse=True)
    A, idx = A[first], back.reshape(-1, 3)
    idx = idx[(idx[:, 0] != idx[:, 1]) & (idx[:, 1] != idx[:, 2]) & (idx[:, 0] != idx[:, 2])]
    p = A[:, :3] @ TO.T * K
    lo, hi = p.min(0), p.max(0)
    return dict(pos=p - (lo + hi) / 2, nrm=A[:, 3:6] @ TO.T, uv=A[:, 6:], idx=idx, c=(lo + hi) / 2, s=hi - lo)


def v3(p):
    q = TO @ np.array(p, float) * K
    return 'Vector3.new(%s)' % ', '.join('%g' % round(v + 0., 4) for v in q)


def main():
    ids = json.load(open(os.path.join(HERE, 'ids.json'))) if os.path.exists(os.path.join(HERE, 'ids.json')) else {}
    turn = np.diag(mx.load('ids.json').get('_turn', [1, 1, 1])).astype(float)
    M, reg, rigs = [], {}, []
    ORDER = [n for n in MAKE if n not in NEW] + ['Hands', *NEW]  # the new ones last: the numbers of the first ones stay
    for name in ORDER:
        bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (OUT, name))
        for o in sorted(bpy.data.objects, key=lambda o: o.name):
            if o.type != 'MESH':
                continue
            part = o.name.split('_')[1]
            m = arrays(o)
            assert len(m['idx']) < 20000, (o.name, len(m['idx']))
            n = 'HZ_%s_%s' % (name, part)
            reg[n] = dict(i=len(M), s=np.round(m['s'], 4).tolist(), c=np.round(m['c'], 5).tolist(), tris=len(m['idx']), h=hashlib.md5(np.round(m['pos'], 3).tobytes() + m['idx'].tobytes()).hexdigest()[:10])
            M.append((n, m))
    old = json.load(open(os.path.join(HERE, 'meshes.json'))) if os.path.exists(os.path.join(HERE, 'meshes.json')) else {}
    changed = [n for n in reg if n in ids and old.get(n, {}).get('h') != reg[n]['h']]
    assert not changed, 'uploaded mesh changed: %s' % changed
    json.dump(reg, open(os.path.join(HERE, 'meshes.json'), 'w'), indent=0, sort_keys=True)
    for f, own in (('HZ_Weapons', False), ('HZ_Weapons2', True)):  # one file per upload
        mx.write_glb(os.path.join(mx.UP, 'Models', f + '.glb'), [(n, m) for n, m in M if (n.split('_')[1] in NEW) == own])
    pics = os.path.join(mx.UP, 'Weapon pictures')
    os.makedirs(pics, exist_ok=True)
    for name in [*MAKE, 'Hands']:
        for ch in 'CNRM':
            if os.path.exists('%s/HZ_%s_%s.jpg' % (OUT, name, ch)):   # not there when run from baked/: nothing new to copy
                shutil.copy2('%s/HZ_%s_%s.jpg' % (OUT, name, ch), pics)
    # points
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, fn in MAKE.items():
        a = getattr(guns, fn)().at
        L = ['grip = "%s"' % {'pistol': 'Pistol', 'stock': 'Stock', 'fist': 'Fist'}[a['grip']]]
        L += ['%s = %s' % (k, v3(a[k])) for k in ('muzzle', 'sight', 'front', 'eject', 'axis') if k in a]
        if a['left']:
            L += ['left = "%s"' % a['left'][3], 'leftAt = %s' % v3(a['left'][:3])]
        rigs.append('\t%s = { %s },' % (name, ', '.join(L)))
    with open(os.path.join(ROOT, 'src', 'shared', 'Config', 'WeaponRigs.luau'), 'w', newline='\n') as f:
        f.write('''--!strict
-- Written by assets/source/weapons/export.py. Points of every weapon in studs from the right hand's grip; -Z is towards the muzzle.
-- Hand weapons stand upright in the fist, their blade looks to -Z.
export type Rig = {
	grip: "Pistol" | "Stock" | "Fist", -- which right hand fits
	muzzle: Vector3,
	sight: Vector3?, -- rear notch
	front: Vector3?, -- tip of the front sight
	eject: Vector3?,
	axis: Vector3?, -- the drum of a revolver turns round this line
	left: ("Support" | "Cup")?, -- which left hand fits
	leftAt: Vector3?,
}

local Rigs: { [string]: Rig } = {
%s
}

return table.freeze(Rigs)
''' % '\n'.join(rigs))
    # parts
    X, missing = mx.Xml(), [n for n in reg if n not in ids]
    X.open('Folder', 'Weapons')
    for name in [*MAKE, 'Hands']:
        P = [(n, m) for n, m in M if n.split('_')[1] == name]
        tex = ['HZ_%s_%s' % (name, ch) for ch in 'CNRM']
        if any(n not in ids for n, _ in P) or any(t not in ids for t in tex):
            continue                                         # the game shows its simple stand-in for this one
        X.open('Folder', name)
        for n, m in P:
            X.open('MeshPart', n.split('_')[2], mx.CF(m['c'], turn) + mx.V3('size', np.maximum(m['s'], .01)) + mx.V3('InitialSize', np.maximum(m['s'], .01)) + '<Content name="MeshId"><url>rbxassetid://%d</url></Content>' % ids[n]
                   + ''.join(mx.Bo(k, False) for k in ('CanCollide', 'CanQuery', 'CanTouch', 'CastShadow')) + mx.Bo('Anchored', True) + mx.Bo('Massless', True) + mx.T('CollisionFidelity', 2) + mx.T('RenderFidelity', 0) + mx.T('Material', 272) + mx.C8((1, 1, 1)))
            X.item('SurfaceAppearance', 'Look', mx.T('AlphaMode', 0) + ''.join('<Content name="%s"><url>rbxassetid://%d</url></Content>' % (s, ids[t]) for s, t in zip(('ColorMap', 'NormalMap', 'RoughnessMap', 'MetalnessMap'), tex)))
            X.close()
        X.close()
    X.close()
    X.out.append('</roblox>')
    src, dst = os.path.join(OUT, 'Weapons.rbxmx'), os.path.join(ROOT, 'assets', 'weapons', 'Weapons.rbxm')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(src, 'w').write(''.join(X.out))
    json.dump({'name': 'Weapons', 'tree': {'$path': 'Weapons.rbxmx'}}, open(os.path.join(OUT, 'Weapons.project.json'), 'w'))
    r = subprocess.run([mx.rojo(), 'build', os.path.join(OUT, 'Weapons.project.json'), '-o', dst], cwd=ROOT, capture_output=True, text=True, timeout=100)
    print('meshes', len(M), 'triangles', sum(r['tris'] for r in reg.values()), 'without a number', len(missing), r.stdout[-200:], r.stderr[-300:], flush=True)


if '--python' in sys.argv:
  try:
    main()
  except Exception:
    traceback.print_exc()
    os._exit(1)
