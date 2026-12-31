"""python export.py [files]: baked/*.blend to the game.
Always: src/shared/Config/AttachmentRigs.luau and assets/weapons/Attachments.rbxm (empty until ids.json has the numbers, see ids.py).
With "files" also what has to be uploaded: UPLOAD TO ROBLOX/Models/HZ_Arsenal.glb and Arsenal pictures/*.jpg (pictures from HZ_OUT)."""
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'map')]
import bpy
import numpy as np
import parts
import types
sys.modules.setdefault('hands', types.ModuleType('hands'))      # the weapons' exporter wants it, this one does not

os.environ.setdefault('HZ_OUT', os.path.join(H, 'out'))
spec = importlib.util.spec_from_file_location('weaponexport', os.path.join(H, '..', 'weapons', 'export.py'))
wx = importlib.util.module_from_spec(spec)
argv, sys.argv = sys.argv, ['']
spec.loader.exec_module(wx)
sys.argv = argv
mx = wx.mx
sys.path.insert(0, H)
SETS = ('Attachments', 'Bench', 'Kit', 'Attachments2')
SECOND = 'Attachments2'                                      # uploaded later, in a file of its own
WORN = ('Attachments', SECOND)
COLOUR = dict(OilCan=(128, 40, 32), Wrap=(150, 122, 82), Laser=(78, 82, 54), LongMagazine=(92, 44, 28), StockPad=(28, 29, 30), VerticalGrip=(30, 31, 32), AngledGrip=(30, 31, 32), CheekRest=(96, 60, 38))
ROUND = ('RedDot', 'Scope', 'Suppressor', 'OilCan', 'Brake', 'Flashlight', 'Choke')


def load(name):
    f = os.path.join(H, name)
    return json.load(open(f)) if os.path.exists(f) else {}


def meshes():
    """[(HZ_Arsenal_<thing>, mesh, set)] in a fixed order"""
    out = []
    for s in SETS:
        bpy.ops.wm.open_mainfile(filepath=os.path.join(H, 'baked', s + '.blend'))
        for o in sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name):
            m = wx.arrays(o)
            assert len(m['idx']) < 20000, (o.name, len(m['idx']))
            out.append(('HZ_Arsenal_' + o.name, m, s))
    return out


def rigs(M):
    v3 = wx.v3
    L = []
    for gun, slots in parts.MOUNT.items():
        q = []
        for k, p in slots.items():
            if isinstance(p, list):
                continue
            x = ['at = ' + v3(p[:3])] + (['scale = %g' % p[3]] if len(p) > 3 else []) + (['roll = %g' % -p[4]] if len(p) > 4 else [])
            q.append('%s = { %s }' % (k, ', '.join(x)))
        L.append('\t\t%s = { %s },' % (gun, ', '.join(q)))
    E = ['%s = %s' % (g, v3(s['Magazine'])) for g, s in parts.MOUNT.items() if isinstance(s.get('Magazine'), list)]
    P = ['\t\t%s = { %s },' % (n, ', '.join('%s = %s' % (k, v3(p)) for k, p in q.items())) for n, q in parts.POINTS.items()]
    S = []
    for n, m, s in M:
        if s in WORN:
            i = n.split('_')[2]
            S.append('\t\t%s = { size = Vector3.new(%s), at = Vector3.new(%s), color = Color3.fromRGB(%d, %d, %d)%s },' % (i, ', '.join('%g' % round(v, 4) for v in m['s']), ', '.join('%g' % round(v + 0., 4) for v in m['c']), *COLOUR.get(i, (46, 48, 49)), ', round = true' if i in ROUND else ''))
    with open(os.path.join(mx.ROOT, 'src', 'shared', 'Config', 'AttachmentRigs.luau'), 'w', newline='\n') as f:
        f.write('''--!strict
-- Written by assets/source/arsenal/export.py. Where attachments sit on every gun, in studs from the right hand's grip; -Z is towards the muzzle.
export type Mount = { at: Vector3, scale: number?, roll: number? } -- roll: degrees round the barrel
-- `eye`: the line of sight through an optic. `tip`: where shots come out. `beam`: where light comes out. From the part's own origin.
export type Points = { eye: Vector3?, tip: Vector3?, beam: Vector3? }
export type StandIn = { size: Vector3, at: Vector3, color: Color3, round: boolean? }

return table.freeze({
	-- By slot; a name of a part instead of a slot is for that part alone.
	Mounts = {
%s
	} :: { [string]: { [string]: Mount } },
	-- Guns that show a longer magazine by pushing a second one of their own this far out.
	Longer = { %s } :: { [string]: Vector3 },
	Points = {
%s
	} :: { [string]: Points },
	-- Shown until the models are uploaded.
	StandIns = {
%s
	} :: { [string]: StandIn },
})
''' % ('\n'.join(L), ', '.join(E), '\n'.join(P), '\n'.join(S)))


def part_xml(X, name, ids, set_, n, m, cf, scale=1.):
    """one MeshPart with its pictures; cf = the finished CoordinateFrame"""
    s = np.maximum(m['s'], .01)
    X.open('MeshPart', name, cf + mx.V3('size', s * scale) + mx.V3('InitialSize', s) + '<Content name="MeshId"><url>rbxassetid://%d</url></Content>' % ids[n]
           + ''.join(mx.Bo(k, False) for k in ('CanCollide', 'CanQuery', 'CanTouch')) + mx.Bo('Anchored', True) + mx.Bo('Massless', True) + mx.T('CollisionFidelity', 2) + mx.T('RenderFidelity', 0) + mx.T('Material', 272) + mx.C8((1, 1, 1)))
    X.item('SurfaceAppearance', 'Look', mx.T('AlphaMode', 0) + ''.join('<Content name="%s"><url>rbxassetid://%d</url></Content>' % (k, ids['HZ_%s_%s' % (set_, c)]) for k, c in (('ColorMap', 'C'), ('NormalMap', 'N'), ('RoughnessMap', 'R'), ('MetalnessMap', 'M'))))
    X.close()


def there(ids, set_, *names):
    return all(n in ids for n in names) and all('HZ_%s_%s' % (set_, c) in ids for c in 'CNRM')


def main(*do):
    M, ids = meshes(), load('ids.json')
    reg = {n: dict(i=i, s=np.round(m['s'], 4).tolist(), c=np.round(m['c'], 5).tolist(), set=s, tris=len(m['idx']), h=hashlib.md5(np.round(m['pos'], 3).tobytes() + m['idx'].tobytes()).hexdigest()[:10]) for i, (n, m, s) in enumerate(M)}
    old = load('meshes.json')
    changed = [n for n in reg if n in ids and old.get(n, {}).get('h') != reg[n]['h']]
    assert not changed, 'uploaded mesh changed: %s' % changed
    json.dump(reg, open(os.path.join(H, 'meshes.json'), 'w'), indent=0, sort_keys=True)
    rigs(M)
    if 'files' in do:
        mx.write_glb(os.path.join(mx.UP, 'Models', 'HZ_Arsenal.glb'), [(n, m) for n, m, s in M if s != SECOND])
        mx.write_glb(os.path.join(mx.UP, 'Models', 'HZ_Arsenal2.glb'), [(n, m) for n, m, s in M if s == SECOND])
        d = os.path.join(mx.UP, 'Arsenal pictures')
        os.makedirs(d, exist_ok=True)
        for s in SETS:
            for c in 'CNRM':
                f = os.path.join(os.environ['HZ_OUT'], 'HZ_%s_%s.jpg' % (s, c))
                if os.path.exists(f):                        # nothing new to copy otherwise
                    shutil.copy2(f, d)
    turn, X = np.diag(mx.load('ids.json').get('_turn', [1, 1, 1])).astype(float), mx.Xml()
    X.open('Folder', 'Attachments')
    for n, m, s in M:
        if s in WORN and there(ids, s, n):
            part_xml(X, n.split('_')[2], ids, s, n, m, mx.CF(m['c'], turn))
    if there(ids, 'Attachments', 'HZ_Sights_RedDotOpen'):      # made by sights.py, wears the pictures of the attachments
        bpy.ops.wm.open_mainfile(filepath=os.path.join(H, 'baked', 'Sights.blend'))
        m = wx.arrays(bpy.data.objects['RedDotOpen'])
        part_xml(X, 'RedDotOpen', ids, 'Attachments', 'HZ_Sights_RedDotOpen', m, mx.CF(m['c'], turn))
    X.close(), X.out.append('</roblox>')
    O = os.path.join(H, 'out')
    os.makedirs(O, exist_ok=True)
    open(os.path.join(O, 'Attachments.rbxmx'), 'w').write(''.join(X.out))
    json.dump({'name': 'Attachments', 'tree': {'$path': 'Attachments.rbxmx'}}, open(os.path.join(O, 'Attachments.project.json'), 'w'))
    r = subprocess.run([mx.rojo(), 'build', os.path.join(O, 'Attachments.project.json'), '-o', os.path.join(mx.ROOT, 'assets', 'weapons', 'Attachments.rbxm')], capture_output=True, text=True)
    print('meshes', len(M), 'triangles', sum(q['tris'] for q in reg.values()), 'without a number', sum(n not in ids for n in reg), r.stderr[-300:])


if __name__ == '__main__':
    main(*sys.argv[sys.argv.index('--') + 1 if '--' in sys.argv else 1:])
