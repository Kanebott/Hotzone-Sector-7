"""blender -b --factory-startup --python export.py -- [files]: baked/*.blend to the game.
Always: src/shared/Config/CrateRigs.luau and assets/crates/Crates.rbxm (empty until ids.json has the numbers, see ids.py).
With "files" also what has to be uploaded: UPLOAD TO ROBLOX/Models/HZ_Crates.glb and Crate pictures/*.jpg (pictures from HZ_OUT).
Studs from the middle of the footprint on the floor; the front of a crate looks to +Z, like the map's own loot crate."""
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import traceback
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'map')]
import bpy
import numpy as np
import crates
import types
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
wx.K, wx.TO = 3.57 / 1000 * crates.SCALE, np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]])
COLOUR = dict(WeaponCase=(40, 41, 43), GunSafe=(42, 58, 84), TraumaCase=(214, 212, 204), ServerRack=(58, 60, 62), DepositBoxes=(150, 118, 62), CashCart=(128, 158, 112), AirDrop=(84, 98, 62), CryoCase=(206, 208, 204), SmugglerTrunk=(108, 70, 42), ToolChest=(168, 36, 30))


def load(name):
    f = os.path.join(H, name)
    return json.load(open(f)) if os.path.exists(f) else {}


def v3(p):
    return 'Vector3.new(%s)' % ', '.join('%g' % round(float(v) + 0., 4) for v in p)


def main(*do):
    ids, M, rig = load('ids.json'), [], []
    for s, L in crates.SHEETS.items():
        bpy.ops.wm.open_mainfile(filepath=os.path.join(H, 'baked', s + '.blend'))
        for c in L:
            for part in ('Body', 'Lid', 'Glow'):
                o = bpy.data.objects[c + '_' + part]
                if not o.data.uv_layers:                     # the neon has no picture
                    o.data.uv_layers.new(name='UV')
                m = wx.arrays(o)
                assert len(m['idx']) < 20000, (c, part, len(m['idx']))
                M.append(('HZ_%s_%s' % (c, part), m, s))
    reg = {n: dict(i=i, s=np.round(m['s'], 4).tolist(), c=np.round(m['c'], 5).tolist(), set=s, tris=len(m['idx']), h=hashlib.md5(np.round(m['pos'], 3).tobytes() + m['idx'].tobytes()).hexdigest()[:10]) for i, (n, m, s) in enumerate(M)}
    old = load('meshes.json')
    changed = [n for n in reg if n in ids and old.get(n, {}).get('h') != reg[n]['h']]
    assert not changed, 'uploaded mesh changed: %s' % changed
    json.dump(reg, open(os.path.join(H, 'meshes.json'), 'w'), indent=0, sort_keys=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c, f in crates.ALL.items():
        k = f()
        P = {n.split('_')[2]: m for n, m, _ in M if n.split('_')[1] == c}
        lo, hi = np.minimum(P['Body']['c'] - P['Body']['s'] / 2, P['Lid']['c'] - P['Lid']['s'] / 2), np.maximum(P['Body']['c'] + P['Body']['s'] / 2, P['Lid']['c'] + P['Lid']['s'] / 2)
        t = k.at['turn']
        L = ['size = ' + v3((hi - lo)), 'middle = ' + v3((lo + hi) / 2), 'hinge = ' + v3(wx.TO @ np.array(k.at['hinge'], float) * wx.K), 'turn = ' + v3((t[0], t[2], 0)), 'light = Color3.fromRGB(%d, %d, %d)' % tuple(round(q * 255) for q in k.at['light']), 'color = Color3.fromRGB(%d, %d, %d)' % COLOUR[c]]
        if getattr(k, 'glow_lid', False):
            L.append('glowOnLid = true')
        for n in ('Body', 'Lid', 'Glow'):
            L.append('%s = { size = %s, at = %s }' % (n.lower(), v3(P[n]['s']), v3(P[n]['c'])))
        rig.append('\t%s = {\n%s\t},' % (c, ''.join('\t\t%s,\n' % q for q in L)))
    with open(os.path.join(mx.ROOT, 'src', 'shared', 'Config', 'CrateRigs.luau'), 'w', newline='\n') as f:
        f.write('''--!strict
-- Written by assets/source/crates/export.py. The special crates in studs, from the middle of the footprint on the floor; the front looks to +Z.
export type Piece = { size: Vector3, at: Vector3 }
export type Rig = {
	size: Vector3, -- the closed crate
	middle: Vector3,
	hinge: Vector3, -- the lid or door turns round this point
	turn: Vector3, -- by so many degrees when it is open
	light: Color3,
	color: Color3, -- of the plain shapes that stand in until the models are uploaded
	glowOnLid: boolean?,
	body: Piece,
	lid: Piece,
	glow: Piece,
}

local Rigs: { [string]: Rig } = {
%s
}

return table.freeze(Rigs)
''' % '\n'.join(rig))
    if 'files' in do:
        mx.write_glb(os.path.join(mx.UP, 'Models', 'HZ_Crates.glb'), [(n, m) for n, m, _ in M])
        d = os.path.join(mx.UP, 'Crate pictures')
        os.makedirs(d, exist_ok=True)
        for s in crates.SHEETS:
            for c in 'CNRM':
                shutil.copy2(os.path.join(os.environ['HZ_OUT'], 'HZ_%s_%s.jpg' % (s, c)), d)
    turn, X = np.diag(mx.load('ids.json').get('_turn', [1, 1, 1])).astype(float), mx.Xml()
    X.open('Folder', 'Crates')
    for s, L in crates.SHEETS.items():
        for c in L:
            P = [(n, m) for n, m, _ in M if n.split('_')[1] == c]
            if any(n not in ids for n, _ in P) or any('HZ_%s_%s' % (s, q) not in ids for q in 'CNRM'):
                continue                                     # the game shows plain shapes for this one
            X.open('Folder', c)
            for n, m in P:
                g = n.endswith('Glow')
                X.open('MeshPart', n.split('_')[2], mx.CF(m['c'], turn) + mx.V3('size', np.maximum(m['s'], .01)) + mx.V3('InitialSize', np.maximum(m['s'], .01)) + '<Content name="MeshId"><url>rbxassetid://%d</url></Content>' % ids[n]
                       + ''.join(mx.Bo(q, False) for q in ('CanCollide', 'CanQuery', 'CanTouch')) + mx.Bo('Anchored', True) + mx.T('CollisionFidelity', 2) + mx.T('RenderFidelity', 0)
                       + mx.T('Material', 288 if g else 272) + mx.C8(tuple(crates.ALL[c]().at['light']) if g else (1, 1, 1)))
                if not g:
                    X.item('SurfaceAppearance', 'Look', mx.T('AlphaMode', 0) + ''.join('<Content name="%s"><url>rbxassetid://%d</url></Content>' % (a, ids['HZ_%s_%s' % (s, q)]) for a, q in (('ColorMap', 'C'), ('NormalMap', 'N'), ('RoughnessMap', 'R'), ('MetalnessMap', 'M'))))
                X.close()
            X.close()
    X.close(), X.out.append('</roblox>')
    O = os.path.join(H, 'out')
    os.makedirs(O, exist_ok=True), os.makedirs(os.path.join(mx.ROOT, 'assets', 'crates'), exist_ok=True)
    open(os.path.join(O, 'Crates.rbxmx'), 'w').write(''.join(X.out))
    json.dump({'name': 'Crates', 'tree': {'$path': 'Crates.rbxmx'}}, open(os.path.join(O, 'Crates.project.json'), 'w'))
    r = subprocess.run([mx.rojo(), 'build', os.path.join(O, 'Crates.project.json'), '-o', os.path.join(mx.ROOT, 'assets', 'crates', 'Crates.rbxm')], capture_output=True, text=True)
    print('meshes', len(M), 'triangles', sum(q['tris'] for q in reg.values()), 'without a number', sum(n not in ids for n in reg), r.stderr[-300:], flush=True)


try:
    main(*sys.argv[sys.argv.index('--') + 1:])
except Exception:
    traceback.print_exc()
    os._exit(1)
