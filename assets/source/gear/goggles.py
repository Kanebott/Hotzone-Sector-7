"""blender -b --factory-startup --python goggles.py -- bake|look|icon|export [folder]
Night vision goggles: four tubes on a bridge, carried by a strap harness that is measured on the survivor's hood.
1 unit of the figure = 100 here; origin = middle of the character's Head part, X = forwards, Y = left, Z = up.
bake: baked/NightVision.blend and HZ_NightVision_*.jpg (HZ_OUT). look: on the survivor's head. icon: the item picture.
export: assets/gear/NightVision.rbxm, simple parts until ids.json has the numbers. PrimaryPart "Mount" goes onto the Head."""
import hashlib
import json
import math
import os
import subprocess
import sys
H = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(H, '..')
sys.path[:0] = [os.path.join(S, 'arsenal'), os.path.join(S, 'weapons'), os.path.join(S, 'map')]
import bpy
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from bench import kit                                        # with the lens and paint colours of the arsenal
from kit import Kit
OUT = os.environ.get('HZ_OUT', os.path.join(H, 'out'))
SCALE = 5 / 11.45 / 100                                      # to studs, as character/export.py
OUTFIT = os.path.join(S, 'character', 'baked', 'Outfit.blend')
TUBES = [(s * y, a * s) for s in (-1, 1) for y, a in ((17.5, 0), (46, 24))]        # sideways, turned out by
EYE, X0 = 7., 154.                                           # height of the tubes, their back end


def outfit(*names):
    with bpy.data.libraries.load(OUTFIT) as (s, d):
        d.objects = [n for n in s.objects if n in names]
    for i in bpy.data.images:                                # the pictures lie with the uploads
        f = os.path.abspath(os.path.join(H, '..', '..', '..', 'UPLOAD TO ROBLOX', 'Outfit pictures', os.path.basename(i.filepath.replace('\\', '/'))))
        if i.filepath and os.path.isfile(f):
            i.filepath = f
    return {o.name.split('.')[0]: o for o in d.objects}


def middle(o):
    a = np.array([v.co for v in o.data.vertices])
    return (a.min(0) + a.max(0)) / 2


def hood():
    """the hood in the units of the goggles, to lay straps on"""
    o = outfit('Head')['Head']
    c = middle(o)
    P = [V((-(v.co.y - c[1]), v.co.x - c[0], v.co.z - c[2])) * 100 for v in o.data.vertices]
    t = BVHTree.FromPolygons(P, [tuple(p.vertices) for p in o.data.polygons])
    bpy.data.objects.remove(o)
    return t


def strap(k, tree, dirs, w, off=1.2, th=3.4, mat='strap', close=False, n=10):
    """a band that follows the hood through the given directions"""
    D = []
    m = len(dirs)
    for i in range(m if close else m - 1):
        a, b = V(dirs[i]).normalized(), V(dirs[(i + 1) % m]).normalized()
        D += [a.slerp(b, j / n) for j in range(n)]
    if not close:
        D.append(V(dirs[-1]).normalized())
    R = []
    for d in D:
        h = tree.ray_cast(d * 400, -d)
        R.append((h[0] - V((0, 0, 0))).length if h[0] else 105)
    for _ in range(3):                                       # taut cloth does not follow every fold
        q = len(R)
        R = [max(R[i], (R[(i - 1) % q if close else max(i - 1, 0)] + R[i] + R[(i + 1) % q if close else min(i + 1, q - 1)]) / 3) for i in range(q)]
    P = [d * r for d, r in zip(D, R)]
    q = len(P)
    vs, fs = [], []
    for i, p in enumerate(P):
        t = (P[(i + 1) % q if close else min(i + 1, q - 1)] - P[(i - 1) % q if close else max(i - 1, 0)]).normalized()
        s = D[i].cross(t).normalized()
        u = t.cross(s).normalized()
        u = u if u.dot(D[i]) > 0 else -u
        vs += [p + s * w / 2 + u * off, p + s * w / 2 + u * (off + th), p - s * w / 2 + u * (off + th), p - s * w / 2 + u * off]
    for i in range(q if close else q - 1):
        a, b = i * 4, (i + 1) % q * 4
        fs += [(a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j) for j in range(4)]
    if not close:
        fs += [(0, 3, 2, 1), ((q - 1) * 4, (q - 1) * 4 + 1, (q - 1) * 4 + 2, (q - 1) * 4 + 3)]
    k.put([tuple(v) for v in vs], fs, mat, bevel=.7, seg=1)
    return P


def goggles():
    k = Kit('NightVision')
    t = hood()
    band = strap(k, t, [(1, 0, .98), (.6, .8, .80), (0, 1, .52), (-.75, .7, .22), (-1, 0, .12), (-.75, -.7, .22), (0, -1, .52), (.6, -.8, .80)], 17, close=True)
    top = strap(k, t, [(1, 0, 1.0), (.4, 0, 1), (-.3, 0, 1), (-.9, 0, .6), (-1, 0, .14)], 15)
    strap(k, t, [(0, 1, .52), (.02, .5, 1), (.02, 0, 1), (.02, -.5, 1), (0, -1, .52)], 12, off=.6)
    for s in (-1, 1):                                        # buckles and loops
        p = band[20 if s > 0 else 60]
        k.box(p.x - 9, p.x + 9, p.z - 11, p.z + 11, 5, 'dark', y=p.y + s * 4, r=3, bevel=1.4), k.box(p.x - 5, p.x + 5, p.z - 2, p.z + 2, 7, 'steel', y=p.y + s * 4.4, bevel=.8)
        k.wire([(p.x, p.y + s * 2, p.z - 8), (p.x + 4, p.y * .985, p.z - 45), (p.x + 16, p.y * .90, p.z - 92), (52, s * 36, -118)], 2.2, 'strap', w=8, n=8)
    # forehead plate, hinge and arm
    f = band[0]
    k.move(k.spin(k.front([(-19, -21, 5), (19, -21, 5), (23, 4, 5), (14, 23, 6), (-14, 23, 6), (-23, 4, 5)], 0, 7, 'park', bevel=2), -14, 'Y'), x=f.x + 1, z=f.z)
    for y, z in ((-14, -13), (14, -13), (0, 16)):
        k.move(k.turn([(0, 3.6), (9.4, 3.6)], 'steel', y=y, z=z, n=8), x=f.x + 1 - z * .24, z=f.z)
    x, z = f.x + 6, f.z - 2
    k.box(x, x + 20, z - 12, z + 10, 26, 'dark', r=4, bevel=2.4), k.pin(x + 14, z - 1, 8, -18, 18, 'steel', n=22)
    for s in (-1, 1):
        k.turn([(18, 9), (19, 10.5), (25, 10.5), (26, 9)] if s > 0 else [(-26, 9), (-25, 10.5), (-19, 10.5), (-18, 9)], 'dark', at=x + 14, z=z - 1, axis='y', n=18, smooth=25)
    xb, zb = X0 + 30, EYE + 27
    k.side([(x + 8, z - 9, 4), (x + 22, z + 8, 7), (xb + 11, zb + 16, 7), (xb + 11, zb - 2, 3), (xb - 13, zb - 2, 3), (xb - 13, zb + 12, 6)], 15, 'park', bevel=2.4)
    k.box(xb - 3, xb + 5, zb + 6, zb + 14, 18, 'steel', r=2, bevel=1)
    # bridge with its pods
    k.front([(-60, zb - 13, 5), (-34, zb - 5, 6), (34, zb - 5, 6), (60, zb - 13, 5), (60, zb - 4, 5), (32, zb + 5, 8), (-32, zb + 5, 8), (-60, zb - 4, 5)], xb - 12, xb + 12, 'olive', bevel=2.6)
    k.turn([(zb + 4, 5), (zb + 8, 5), (zb + 9, 4)], 'red', at=xb - 6, y=22, axis='z', n=14), k.turn([(-30, 6), (-24, 6)], 'dark', at=xb + 2, z=zb + 4, axis='y', n=14)
    for y, a in TUBES:
        o = [k.turn([(0, 15.6), (2, 17), (14, 17), (17, 14.4), (22, 14.4)], 'strap', n=28, smooth=28),                       # eye cup
             k.turn([(20, 13.6), (22, 15.2), (48, 15.2), (50, 14.2), (54, 14.2)], 'olive', n=32, smooth=28),
             k.turn([(52, 13.6), (54, 16.4), (66, 16.4), (68, 15.4), (82, 15.4), (84, 13.4), (78, 12.6)], 'dark', n=32, smooth=28),
             k.turn([(77, 13), (78.4, 13)], 'lens', n=28, bevel=0), k.turn([(1, 13), (2.2, 13)], 'lens', n=28, bevel=0),
             k.box(24, 44, 12, 22, 12, 'olive', r=2, bevel=1.4)]
        for i in range(18):
            o.append(k.spin(k.box(55, 65, 15.8, 17.8, 2.4, 'dark', bevel=0), i * 20, 'X'))
        for x_ in (24, 45):
            o.append(k.turn([(x_, 15.2), (x_ + .6, 16.1), (x_ + 2.4, 16.1), (x_ + 3, 15.2)], 'park', n=32))
        for q in o:
            k.spin(q, a, 'Z')
            k.move(q, x=X0 - (6 if abs(y) > 30 else 0), y=y, z=EYE)
    # battery box at the back, cable over the top
    b = top[-1]
    k.box(b.x - 24, b.x - 3, b.z - 24, b.z + 26, 58, 'olive', r=6, bevel=3.4), k.box(b.x - 26, b.x - 22, b.z - 17, b.z + 18, 44, 'park', r=4, bevel=1.4)
    for y in (-17, 0, 17):
        k.turn([(b.z + 24, 7), (b.z + 30, 7), (b.z + 31.4, 5.6)], 'dark', at=b.x - 13, y=y, axis='z', n=16, smooth=30)
    k.box(b.x - 27, b.x - 25.6, b.z - 4, b.z + 9, 26, 'white', bevel=.3)
    path = [(b.x - 13, 17, b.z + 30)] + [(p.x - (6 if i > 25 else 0), 11, p.z + 8) for i, p in list(enumerate(top))[::-4] if p.z > b.z + 45] + [(f.x + 22, 13, f.z + 14), (xb - 8, 17, zb + 22), (xb - 6, 22, zb + 6)]
    k.wire(path, 2.7, 'dark', n=10, smooth=60)
    return k


def bake():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    k = goggles()
    o = k.finish()['Body']
    o.name = 'NightVision'
    print('@@ triangles', len(o.data.polygons), flush=True)
    kit.unwrap([o], .004)
    os.makedirs(OUT, exist_ok=True)
    kit.bake('NightVision', [o], OUT, 2048, 16)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, 'baked', 'NightVision.blend'), compress=True)


def glow():
    m = bpy.data.materials.new('glow')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value, b.inputs['Base Color'].default_value = (.12, 1, .28, 1), 5, (0, .1, .02, 1)
    return m


def lenses():
    """(middle, direction) of the four front lenses"""
    out = []
    for y, a in TUBES:
        d = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        out.append((V((X0 - (6 if abs(y) > 30 else 0), y, EYE)) + d * 79.6, d))
    return out


def show(head):
    """the baked goggles in the figure's place and size"""
    bpy.ops.wm.open_mainfile(filepath=os.path.join(H, 'baked', 'NightVision.blend'))
    for o in [o for o in bpy.data.objects if o.type != 'MESH']:
        bpy.data.objects.remove(o)
    g = bpy.context.scene.objects['NightVision']
    m = glow()
    for p, d in lenses():
        bpy.ops.mesh.primitive_cylinder_add(radius=12.4, depth=1.2, location=p, rotation=d.to_track_quat('Z', 'Y').to_euler(), vertices=32)
        bpy.context.object.data.materials.append(m)
    from mathutils import Matrix
    M = Matrix(((0, .01, 0, 0), (-.01, 0, 0, 0), (0, 0, .01, 0), (0, 0, 0, 1)))
    for o in [o for o in bpy.data.objects]:
        bpy.context.view_layer.update()
        o.matrix_world = M @ o.matrix_world
    if head:
        O = outfit('Head', 'UpperTorso', head)
        c = middle(O['Head'])
        for o in O.values():
            bpy.context.scene.collection.objects.link(o)
            o.matrix_world = Matrix.Translation(-V(c))


def shoot(path, eye, size, clear=False, fit=1.08, only=None):
    s = bpy.context.scene
    s.world = s.world or bpy.data.worlds.new('w')
    s.world.use_nodes = True
    bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.13, .15, .18, 1), .8
    for at, w, e, col in (((-3, -4, 4), 2.6, 420, (1, .93, .84)), ((4, -2.4, 1), 2, 200, (.66, .8, 1)), ((1.5, 4, 3), 2.4, 380, (1, .84, .66)), ((0, -5, -2), 3, 90, (.8, .9, 1))):
        L = bpy.data.lights.new('a', 'AREA')
        L.size, L.energy, L.color = w, e, col
        o = bpy.data.objects.new('a', L)
        o.location, o.rotation_euler = at, (-V(at)).to_track_quat('-Z', 'Y').to_euler()
        s.collection.objects.link(o)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
    s.collection.objects.link(c)
    bpy.context.view_layer.update()
    P = [o.matrix_world @ v.co for o in s.objects if o.type == 'MESH' and (not only or o.name.split('.')[0] in only) for v in o.data.vertices]
    d = V(eye).normalized()
    c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    q = c.rotation_euler.to_matrix()
    u, v = q.col[0], q.col[1]
    b = [(min(p.dot(a) for p in P), max(p.dot(a) for p in P)) for a in (u, v)]
    c.location = u * sum(b[0]) / 2 + v * sum(b[1]) / 2 + d * 12
    c.data.type, c.data.ortho_scale = 'ORTHO', fit * max(b[0][1] - b[0][0], (b[1][1] - b[1][0]) * size[0] / size[1])
    s.camera = c
    kit.gpu()
    s.cycles.samples, s.cycles.use_denoising = 96, True
    s.view_settings.view_transform, s.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
    s.render.resolution_x, s.render.resolution_y, s.render.film_transparent = *size, clear
    s.render.image_settings.file_format, s.render.image_settings.color_mode = 'PNG', 'RGBA' if clear else 'RGB'
    s.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


def export():
    import importlib.util
    spec = importlib.util.spec_from_file_location('weaponexport', os.path.join(S, 'weapons', 'export.py'))
    import types
    sys.modules.setdefault('hands', types.ModuleType('hands'))
    wx = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, ['']
    os.environ.setdefault('HZ_OUT', OUT)
    spec.loader.exec_module(wx)
    sys.argv = argv
    mx = wx.mx
    wx.K = SCALE
    bpy.ops.wm.open_mainfile(filepath=os.path.join(H, 'baked', 'NightVision.blend'))
    m = wx.arrays(bpy.data.objects['NightVision'])
    n, f = 'HZ_Gear_NightVision', os.path.join(H, 'ids.json')
    ids = json.load(open(f)) if os.path.exists(f) else {}
    reg = {n: dict(s=np.round(m['s'], 4).tolist(), c=np.round(m['c'], 5).tolist(), set='NightVision', tris=len(m['idx']), h=hashlib.md5(np.round(m['pos'], 3).tobytes() + m['idx'].tobytes()).hexdigest()[:10])}
    f = os.path.join(H, 'meshes.json')
    old = json.load(open(f)) if os.path.exists(f) else {}
    assert n not in ids or old[n]['h'] == reg[n]['h'], 'uploaded mesh changed'
    json.dump(reg, open(f, 'w'), indent=0, sort_keys=True)
    X = mx.Xml()
    flags = lambda: ''.join(mx.Bo(q, False) for q in ('CanCollide', 'CanQuery', 'CanTouch', 'Anchored')) + mx.Bo('Massless', True)
    X.n += 1
    X.out.append(None)
    model = X.n
    mount = X.open('Part', 'Mount', mx.CF((0, 0, 0), np.eye(3)) + mx.V3('size', (.2, .2, .2)) + flags() + mx.Fl('Transparency', 1))
    X.close()
    X.out[1] = '<Item class="Model" referent="R%d"><Properties><string name="Name">NightVision</string><Ref name="PrimaryPart">%s</Ref></Properties>' % (model, mount)
    def basis(d):                                            # a cylinder lies along its X
        x = np.array(d, float)
        y = np.array((0., 1, 0))
        return np.stack([x, y, np.cross(x, y)], 1)
    T = lambda p: wx.TO @ np.array(p, float) * SCALE
    if n in ids and all('HZ_NightVision_' + c in ids for c in 'CNRM'):
        turn = np.diag(mx.load('ids.json').get('_turn', [1, 1, 1])).astype(float)
        X.open('MeshPart', 'Goggles', mx.CF(m['c'], turn) + mx.V3('size', m['s']) + mx.V3('InitialSize', m['s']) + '<Content name="MeshId"><url>rbxassetid://%d</url></Content>' % ids[n] + flags() + mx.T('CollisionFidelity', 2) + mx.T('RenderFidelity', 0) + mx.T('Material', 272) + mx.C8((1, 1, 1)))
        X.item('SurfaceAppearance', 'Look', mx.T('AlphaMode', 0) + ''.join('<Content name="%s"><url>rbxassetid://%d</url></Content>' % (q, ids['HZ_NightVision_' + c]) for q, c in (('ColorMap', 'C'), ('NormalMap', 'N'), ('RoughnessMap', 'R'), ('MetalnessMap', 'M'))))
        X.close()
    else:                                                    # until the upload: simple parts of the same size
        box = lambda name, p, size, col: X.item('Part', name, mx.CF(T(p), np.eye(3)) + mx.V3('size', np.array((size[1], size[2], size[0])) * SCALE) + flags() + mx.T('Material', 272) + mx.C8([v / 255 for v in col]) + mx.T('TopSurface', 0) + mx.T('BottomSurface', 0))
        box('Bridge', (X0 + 30, 0, EYE + 25), (24, 120, 12), (62, 66, 44)), box('Arm', (150, 0, 72), (46, 16, 70), (46, 48, 49)), box('Battery', (-124, 0, 16), (24, 58, 50), (62, 66, 44)), box('BandLeft', (0, 101, 50), (190, 4, 17), (30, 31, 28)), box('BandRight', (0, -101, 50), (190, 4, 17), (30, 31, 28)), box('BandTop', (0, 0, 150), (150, 15, 4), (30, 31, 28))
        for (p, d), (y, a) in zip(lenses(), TUBES):
            X.item('Part', 'Tube', mx.CF(T(p - d * 40), basis(wx.TO @ np.array(d))) + mx.V3('size', np.array((80, 31, 31)) * SCALE) + flags() + mx.T('shape', 2) + mx.T('Material', 272) + mx.C8((.2, .21, .15)) + mx.T('TopSurface', 0) + mx.T('BottomSurface', 0))
    for i, (p, d) in enumerate(lenses()):                    # glowing, so the night vision code can switch them
        X.item('Part', 'Lens%d' % (i + 1), mx.CF(T(p), basis(wx.TO @ np.array(d))) + mx.V3('size', np.array((1.4, 25, 25)) * SCALE) + flags() + mx.T('shape', 2) + mx.T('Material', 288) + mx.C8((.38, 1, .5)) + mx.T('TopSurface', 0) + mx.T('BottomSurface', 0) + mx.Bo('CastShadow', False))
    X.close(), X.out.append('</roblox>')
    o = os.path.join(H, 'out')
    os.makedirs(o, exist_ok=True)
    open(os.path.join(o, 'NightVision.rbxmx'), 'w').write(''.join(X.out))
    json.dump({'name': 'NightVision', 'tree': {'$path': 'NightVision.rbxmx'}}, open(os.path.join(o, 'NightVision.project.json'), 'w'))
    dst = os.path.join(mx.ROOT, 'assets', 'gear', 'NightVision.rbxm')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    r = subprocess.run([mx.rojo(), 'build', os.path.join(o, 'NightVision.project.json'), '-o', dst], capture_output=True, text=True)
    print('@@', dst, 'with mesh' if n in ids else 'stand-in', r.stderr[-300:])


def main(what, folder='.', *a):
    if what == 'bake':
        bake()
    elif what == 'export':
        export()
    elif what == 'icon':
        show('FaceRag')
        for q in list(bpy.data.objects):
            if q.name.split('.')[0] in ('Head', 'UpperTorso', 'FaceRag'):
                bpy.data.objects.remove(q)
        shoot(folder, (.62, -1, .38), (384, 384), True)
    else:
        for i, (face, e) in enumerate((('FaceRag', (.55, -1, .12)), ('FaceT2', (0, -1, .05)), ('FaceRag', (-1, .8, .35)))):
            show(face)
            shoot('%s/nv_%d.png' % (folder, i), e, (900, 900), only=('Head', 'NightVision', 'Cylinder'), fit=1.15)


if '--' in sys.argv:
    try:
        main(*sys.argv[sys.argv.index('--') + 1:])
    except Exception:
        import traceback
        traceback.print_exc()
        os._exit(1)
