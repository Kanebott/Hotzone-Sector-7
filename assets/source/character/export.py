"""python export.py [files] [test]: baked/Outfit.blend to the game.
files: UPLOAD TO ROBLOX/Models/HZ_Operator.glb and Operator pictures/. Always: assets/character/StarterCharacter.rbxm, an R15 character whose limbs
are the outfit, as soon as ids.json has every number (ids.py). test: the same with made-up numbers into out/, to check the rig."""
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'map')]
import bpy
import numpy as np
import importlib.util
import joints
spec = importlib.util.spec_from_file_location('mapexport', os.path.join(H, '..', 'map', 'export.py'))      # both files are called export
mx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mx)

K = 5.0 / 11.45                                              # studs per unit: legs like a standard R15 character, 5.2 tall
SOLE = -10.75
TO = np.array([[-1., 0, 0], [0, 0, 1.], [0, 1., 0]])         # figure (looks to -y) to character (looks to -Z)
ROOT = 3.0                                                   # height of the HumanoidRootPart's middle, as on every R15 character
at = lambda p: TO @ (np.array(p, float) - (0, 0, SOLE)) * K


def arrays(o):
    me = o.data
    n = len(me.loops)
    vi, uv, nr, co = np.empty(n, int), np.empty(n * 2), np.empty(n * 3), np.empty(len(me.vertices) * 3)
    me.loops.foreach_get('vertex_index', vi)
    me.uv_layers[0].data.foreach_get('uv', uv)
    me.corner_normals.foreach_get('vector', nr)
    me.vertices.foreach_get('co', co)
    A = np.hstack([co.reshape(-1, 3)[vi], nr.reshape(-1, 3), uv.reshape(-1, 2)])
    _, first, back = np.unique(np.round(A, 4), axis=0, return_index=True, return_inverse=True)
    A, idx = A[first], back.reshape(-1, 3)
    idx = idx[(idx[:, 0] != idx[:, 1]) & (idx[:, 1] != idx[:, 2]) & (idx[:, 0] != idx[:, 2])]
    p = (A[:, :3] - (0, 0, SOLE)) @ TO.T * K
    lo, hi = p.min(0), p.max(0)
    return dict(pos=p - (lo + hi) / 2, nrm=A[:, 3:6] @ TO.T, uv=A[:, 6:], idx=idx, c=(lo + hi) / 2, s=hi - lo)


def frame(name, p):
    return mx.CF(p, np.eye(3)).replace('name="CFrame"', 'name="%s"' % name)


def rig(M, ids, path):
    X = mx.Xml()
    Ref = lambda n, v: '<Ref name="%s">%s</Ref>' % (n, v)
    X.n += 1
    X.out.append(None)
    model = X.n
    root = X.open('Part', 'HumanoidRootPart', mx.CF((0, ROOT, 0), np.eye(3)) + mx.V3('size', (2, 2, 1)) + mx.Fl('Transparency', 1) + mx.Bo('Anchored', False) + mx.Bo('CanCollide', False) + mx.T('TopSurface', 0) + mx.T('BottomSurface', 0))
    J = {n: (up, j, at(p)) for n, (up, j, p) in joints.TREE.items()}
    spot = lambda name, p: X.item('Attachment', name + 'RigAttachment', frame('CFrame', p))
    spot('Root', J['LowerTorso'][2] - (0, ROOT, 0))
    X.close()
    X.out[0 + 1] = '<Item class="Model" referent="R%d"><Properties><string name="Name">StarterCharacter</string>%s</Properties>' % (model, Ref('PrimaryPart', root))
    refs, mid = {None: root}, {None: np.array((0, ROOT, 0.))}

    def limb(n, set_, solid, clear=0.):
        m = M[n]
        k = 'HZ_Operator_' + n
        at_ = {'Palm': [float(v) for v in PALM - m['c']]} if n == 'RightHand' else {}
        return X.open('MeshPart', n, mx.CF(m['c'], np.eye(3)) + mx.V3('size', m['s']) + mx.V3('InitialSize', m['s']) + '<Content name="MeshId"><url>rbxassetid://%d</url></Content>' % ids[k]
                      + mx.Bo('Anchored', False) + mx.Bo('CanCollide', solid) + mx.Bo('CanTouch', False) + mx.Bo('CanQuery', not n.startswith('Face')) + mx.Bo('Massless', n.startswith('Face')) + mx.Bo('DoubleSided', True)
                      + mx.T('CollisionFidelity', 2) + mx.T('RenderFidelity', 0) + mx.T('Material', 272) + mx.C8((1, 1, 1)) + mx.Fl('Transparency', clear), **at_)

    def look(set_):
        X.item('SurfaceAppearance', 'Look', mx.T('AlphaMode', 0) + ''.join('<Content name="%s"><url>rbxassetid://%d</url></Content>' % (k, ids['HZ_%s_%s' % (set_, c)]) for k, c in (('ColorMap', 'C'), ('NormalMap', 'N'), ('RoughnessMap', 'R'), ('MetalnessMap', 'M'))))
    PALM = at((-2.50, -.62, -6.72 + joints.UP))
    for n, (up, j, p) in J.items():
        refs[n], mid[n] = limb(n, 'Operator', n in ('Head', 'UpperTorso', 'LowerTorso')), M[n]['c']
        look('Operator')
        # Roblox builds the joints again from these pairs, so they stand exactly where the joints are
        spot(j, p - mid[n])
        for _, q, r in (v for v in J.values() if v[0] == n):
            spot(q, r - mid[n])
        if n == 'RightHand':
            X.item('Attachment', 'RightGripAttachment', frame('CFrame', PALM - mid[n]))
        X.item('Motor6D', j, Ref('Part0', refs[up]) + Ref('Part1', refs[n]) + frame('C0', p - mid[up]) + frame('C1', p - mid[n]))
        X.close()
    for n in M:
        if n.startswith('Face'):
            r = limb(n, 'OperatorFaces', False, 0. if n == 'FaceRag' else 1.)
            look('OperatorFaces')
            X.item('Weld', 'OnHead', Ref('Part0', refs['Head']) + Ref('Part1', r) + frame('C0', M[n]['c'] - mid['Head']) + frame('C1', (0, 0, 0)))
            X.close()
    X.item('Humanoid', 'Humanoid', mx.T('RigType', 1) + mx.Fl('HipHeight', ROOT - 1) + mx.Bo('AutomaticScalingEnabled', False) + mx.T('DisplayDistanceType', 0) + mx.Fl('MaxHealth_XML', 100) + mx.Fl('Health_XML', 100))
    X.close(), X.out.append('</roblox>')
    os.makedirs(os.path.join(H, 'out'), exist_ok=True), os.makedirs(os.path.dirname(path), exist_ok=True)
    src = os.path.join(H, 'out', 'StarterCharacter.rbxmx')
    open(src, 'w').write(''.join(X.out))
    prj = os.path.join(H, 'out', 'StarterCharacter.project.json')
    json.dump({'name': 'StarterCharacter', 'tree': {'$path': 'StarterCharacter.rbxmx'}}, open(prj, 'w'))
    r = subprocess.run([mx.rojo(), 'build', prj, '-o', path], capture_output=True, text=True)
    print(path, r.stdout[-200:], r.stderr[-600:])


def main(*do):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(H, 'baked', 'Outfit.blend'))
    M = {o.name: arrays(o) for o in sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name)}
    assert set(joints.TREE) < set(M) and all(len(m['idx']) < 20000 for m in M.values())
    f = os.path.join(H, 'ids.json')
    ids = json.load(open(f)) if os.path.exists(f) else {}
    reg = {'HZ_Operator_' + n: dict(s=np.round(m['s'], 4).tolist(), set='OperatorFaces' if n.startswith('Face') else 'Operator', tris=len(m['idx']), h=hashlib.md5(np.round(m['pos'], 3).tobytes() + m['idx'].tobytes()).hexdigest()[:10]) for n, m in M.items()}
    f = os.path.join(H, 'meshes.json')
    old = json.load(open(f)) if os.path.exists(f) else {}
    changed = [n for n in reg if n in ids and old.get(n, {}).get('h') != reg[n]['h']]
    assert not changed, 'uploaded mesh changed: %s' % changed
    json.dump(reg, open(f, 'w'), indent=0, sort_keys=True)
    want = set(reg) | {'HZ_%s_%s' % (s, c) for s in ('Operator', 'OperatorFaces') for c in 'CNRM'}
    if 'files' in do:
        # the importer turns everything half round about the upright axis (see _turn in ../map/ids.json); a limb must not stand turned, so it goes in turned
        t = np.array(mx.load('ids.json').get('_turn', [1, 1, 1]), float)
        mx.write_glb(os.path.join(mx.UP, 'Models', 'HZ_Operator.glb'), [('HZ_Operator_' + n, dict(m, pos=m['pos'] * t, nrm=m['nrm'] * t)) for n, m in M.items()])
        d = os.path.join(mx.UP, 'Operator pictures')
        os.makedirs(d, exist_ok=True)
        for s in ('Operator', 'OperatorFaces'):
            for c in 'CNRM':
                shutil.copy2(os.path.join(os.environ.get('HZ_OUT', os.path.join(H, 'out')), 'HZ_%s_%s.jpg' % (s, c)), d)
    print('triangles', sum(r['tris'] for r in reg.values()), 'height', round(max(m['c'][1] + m['s'][1] / 2 for m in M.values()), 2), 'without a number', len(want - set(ids)))
    if 'test' in do:
        rig(M, {n: 1000000 + i for i, n in enumerate(sorted(want))}, os.path.join(H, 'out', 'StarterCharacter.rbxm'))
    if want <= set(ids):
        rig(M, ids, os.path.join(mx.ROOT, 'assets', 'character', 'StarterCharacter.rbxm'))


if __name__ == '__main__':
    main(*sys.argv[1:])
