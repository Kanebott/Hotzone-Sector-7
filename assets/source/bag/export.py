"""blender -b --factory-startup --python export.py -- [files]: baked/DropBag.blend to the game.
Always: src/shared/Config/BagRig.luau and assets/crates/DropBag.rbxm (empty until ids.json has the numbers, see ids.py).
With "files" also what has to be uploaded: UPLOAD TO ROBLOX/Models/HZ_DropBag.glb and Bag pictures/*.jpg (pictures from HZ_OUT).
Studs from the middle of the footprint on the floor."""
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import traceback
import types
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'map')]
import bpy
import numpy as np
import bag
sys.modules.setdefault('hands', types.ModuleType('hands'))
os.environ.setdefault('HZ_OUT', os.path.join(H, 'out'))
spec = importlib.util.spec_from_file_location('weaponexport', os.path.join(H, '..', 'weapons', 'export.py'))
wx = importlib.util.module_from_spec(spec)
argv, sys.argv = sys.argv, ['']
sys.path.insert(0, os.path.join(H, '..', 'weapons'))
sys.modules.pop('make', None)
spec.loader.exec_module(wx)
sys.argv = argv
mx = wx.mx
wx.K, wx.TO = 3.57 / 1000 * bag.crates.SCALE, np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]])
PARTS, LIGHT = ('Body', 'Gear', 'Glow'), (1, .55, .2)


def load(name):
    f = os.path.join(H, name)
    return json.load(open(f)) if os.path.exists(f) else {}


def v3(p):
    return 'Vector3.new(%s)' % ', '.join('%g' % round(float(v) + 0., 4) for v in p)


def main(*do):
    ids, M = load('ids.json'), []
    bpy.ops.wm.open_mainfile(filepath=os.path.join(H, 'baked', 'DropBag.blend'))
    for part in PARTS:
        o = bpy.data.objects['DropBag_' + part]
        if not o.data.uv_layers:                             # the neon has no picture
            o.data.uv_layers.new(name='UV')
        m = wx.arrays(o)
        assert len(m['idx']) < 20000, (part, len(m['idx']))
        M.append(('HZ_DropBag_' + part, m))
    reg = {n: dict(i=i, s=np.round(m['s'], 4).tolist(), c=np.round(m['c'], 5).tolist(), set='DropBag', tris=len(m['idx']), h=hashlib.md5(np.round(m['pos'], 3).tobytes() + m['idx'].tobytes()).hexdigest()[:10]) for i, (n, m) in enumerate(M)}
    old = load('meshes.json')
    changed = [n for n in reg if n in ids and old.get(n, {}).get('h') != reg[n]['h']]
    assert not changed, 'uploaded mesh changed: %s' % changed
    json.dump(reg, open(os.path.join(H, 'meshes.json'), 'w'), indent=0, sort_keys=True)
    with open(os.path.join(mx.ROOT, 'src', 'shared', 'Config', 'BagRig.luau'), 'w', newline='\n') as f:
        f.write('''--!strict
-- Written by assets/source/bag/export.py. The bag that dropped items lie in, in studs, from the middle of the footprint on the floor.
return table.freeze({
	light = Color3.fromRGB(%d, %d, %d),
%s})
''' % (*(round(q * 255) for q in LIGHT), ''.join('\t%s = { size = %s, at = %s },\n' % (n.split('_')[2].lower(), v3(m['s']), v3(m['c'])) for n, m in M)))
    if 'files' in do:
        mx.write_glb(os.path.join(mx.UP, 'Models', 'HZ_DropBag.glb'), M)
        d = os.path.join(mx.UP, 'Bag pictures')
        os.makedirs(d, exist_ok=True)
        for c in 'CNRM':
            shutil.copy2(os.path.join(os.environ['HZ_OUT'], 'HZ_DropBag_%s.jpg' % c), d)
    turn, X = np.diag(mx.load('ids.json').get('_turn', [1, 1, 1])).astype(float), mx.Xml()
    X.open('Folder', 'DropBag')
    missing = [n for n in [*reg, *('HZ_DropBag_' + q for q in 'CNRM')] if n not in ids]
    for n, m in () if missing else M:
        g = n.endswith('Glow')
        X.open('MeshPart', n.split('_')[2], mx.CF(m['c'], turn) + mx.V3('size', np.maximum(m['s'], .01)) + mx.V3('InitialSize', np.maximum(m['s'], .01)) + '<Content name="MeshId"><url>rbxassetid://%d</url></Content>' % ids[n]
               + ''.join(mx.Bo(q, False) for q in ('CanCollide', 'CanQuery', 'CanTouch')) + mx.Bo('Anchored', True) + mx.T('CollisionFidelity', 2) + mx.T('RenderFidelity', 0)
               + mx.T('Material', 288 if g else 272) + mx.C8(LIGHT if g else (1, 1, 1)))
        if not g:
            X.item('SurfaceAppearance', 'Look', mx.T('AlphaMode', 0) + ''.join('<Content name="%s"><url>rbxassetid://%d</url></Content>' % (a, ids['HZ_DropBag_' + q]) for a, q in (('ColorMap', 'C'), ('NormalMap', 'N'), ('RoughnessMap', 'R'), ('MetalnessMap', 'M'))))
        X.close()
    X.close(), X.out.append('</roblox>')
    O = os.path.join(H, 'out')
    os.makedirs(O, exist_ok=True)
    open(os.path.join(O, 'DropBag.rbxmx'), 'w').write(''.join(X.out))
    json.dump({'name': 'DropBag', 'tree': {'$path': 'DropBag.rbxmx'}}, open(os.path.join(O, 'DropBag.project.json'), 'w'))
    r = subprocess.run([mx.rojo(), 'build', os.path.join(O, 'DropBag.project.json'), '-o', os.path.join(mx.ROOT, 'assets', 'crates', 'DropBag.rbxm')], capture_output=True, text=True)
    print('@@ triangles', {n: q['tris'] for n, q in reg.items()}, 'without a number', missing, r.stderr[-300:], flush=True)


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    os._exit(1)
