"""python look.py <out.jpg> <view> [w] [h] [samples]: the trading post in Depot 7, in studs. "bare" views leave the hall out."""
import math
import os
import sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H] + [os.path.join(H, '..', q) for q in ('arsenal', 'map')]
import faulthandler, time
faulthandler.enable()
T0 = time.time()
import bpy
import numpy as np
from mathutils import Matrix, Vector
import close, depot, kit, post, scene
import traders  # noqa: names of the kit materials
import props, works, rail                                     # noqa
from goods import S

LIB = os.environ.get('HZ_LIB', '/tmp/w/lib')           # built by lib.py
# eye and aim in the post's own frame (x right, -y towards the hall), lens, exposure
VIEWS = dict(front=((0, -42.5, 7.6), (0, -8, 6.7), 25, .55), sell=((-5.6, -18.2, 6.0), (-7.6, -6, 5.0), 24, .5), buy=((5.4, -18.2, 6.0), (7.4, -6, 5.0), 24, .5), angle=((-19, -37, 7.4), (.5, -10, 7.3), 24, .5),
             ui_sell=((-6.6, -13.4, 6.0), (-7.3, -5, 5.05), 25, .4), ui_buy=((6.7, -13.6, 6.0), (6.6, -5, 5.2), 25, .4), face_sell=((-5.6, -10.6, 5.7), (-7.2, -6.2, 5.35), 30, .3), face_buy=((4.6, -10.8, 5.9), (6.4, -6.2, 5.6), 30, .3), top=((0, -27, 27), (0, -8.5, 1), 24, .3))


def main(out, view, w=836, h=470, n=12):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    A = Matrix.Translation((post.AT[0], post.AT[1], .24)) @ Matrix.Rotation(math.radians(post.AT[2]), 4, 'Z')
    B = depot.build()
    skip = {'DepotCounter', 'DepotTrader', 'DepotSignTrader'}
    if view in ('front', 'angle', 'top'):
        for q in {q[0] for q in B['puts']}:
            scene.show(B['P'][q])
        for q in B['puts']:
            if q[0] in skip or (q[0] == 'AmmoBox' and q[1] == -64) or (q[0] == 'Crate' and q[1] == -65):
                continue
            scene.put(q[0], *q[1:5])
    else:                                                    # inside views only see the hall's back wall and floor
        for q in ('DepotShell', 'HallEndL', 'DepotBay0', 'DepotBay1'):
            scene.show(B['P'][q])
        for q in B['puts']:
            if q[0] in ('DepotShell', 'HallEndL') or (q[0].startswith('DepotBay') and q[1] < -20):
                scene.put(q[0], *q[1:5])
    P = {}
    for f in post.PIECES:
        q = f()
        P[q.name] = q
        scene.show(q)
    M4 = lambda x, y, z=0., r=0.: A @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
    for q, x, y, z, r in post.PUTS:
        scene.put(q).matrix_world = M4(x, y, z, r)

    def prop(q, x, y, z=0., r=0., k=1.):
        if q not in bpy.data.collections:
            scene.show(props.ALL[q]())
        scene.put(q).matrix_world = M4(x, y, z, r) @ Matrix.Scale(k, 4)

    def lib(q):
        if q not in bpy.data.collections:
            with bpy.data.libraries.load(os.path.join(LIB, q + '.blend')) as (_, d):
                d.collections = [q]
        return bpy.data.collections[q]

    def inst(q, M):
        o = bpy.data.objects.new(q, None)
        o.instance_type, o.instance_collection = 'COLLECTION', lib(q)
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = M

    def kitted(q, x, y, z=0., r=0., k=1., R=None):
        inst(q, M4(x, y, z, r) @ (R or Matrix()) @ Matrix.Scale(S * k, 4))

    def it(q, x, y, z, size, r=0., R=None):
        inst(q, M4(x, y, z, r) @ (R or Matrix()) @ Matrix.Scale(size, 4))
    X = lambda d: Matrix.Rotation(math.radians(d), 4, 'X')
    Yr = lambda d: Matrix.Rotation(math.radians(d), 4, 'Y')
    print("hall", time.time() - T0, flush=True)
    # ---- the two of them
    for f, (x, y) in post.TRADERS.items():
        inst(f, M4(x, y, .16) @ Matrix.Scale(S, 4))
    print("traders", time.time() - T0, flush=True)
    # ---- Magpie's side
    c, t = post.CY, 3.44
    kitted('Scale', -3.3, c - .2, 8.9, 0, 1.15), kitted('Till', -11.9, c - .2, t, 14, .95), kitted('Ledger', -9.55, c - .55, t + .02, 6), kitted('Small', -4.3, c - .8, t + .01, -8), kitted('Lantern', -13.2, c + .5, t + 1.27, 0, 1.)
    it('OldBanknotes', -10.2, c + .6, t, .62, 20), it('OldBanknotes', -10.15, c + .62, t + .22, .62, -8), it('OldBanknotes', -9.5, c + .75, t, .62, 60)
    it('GoldIcon', -2.0, c + .5, t, 1.0, -16), it('SilverWatch', -7.9, c - .6, t + .1, .55, 10, X(-90) @ Matrix.Translation((0, 0, 0))), it('ScrapMetal', -6.7, c + .1, t + .08, 1.0, 30), it('Toolset', -7.75, c + .2, t + .07, .9, -20), it('ScrapMetal', -3.3, c - .2, 5.33, .55, 0)
    prop('Television', -11.6, -1.35, 5.5, 4, .55), prop('Television', -3.6, -1.35, 2.8, -6, .5)
    for q, x, z, s, r in (('GoldIcon', -8.6, 5.5, 1.2, 0), ('DoctorsKit', -6.6, 5.5, 1.35, 10), ('EmberCore', -4.5, 5.5, 1.1, 0), ('Can', -9.8, 5.5, .75, 20), ('Can', -9.25, 5.5, .75, -10), ('Headset', -12.7, 2.8, 1.2, 10), ('Toolset', -10.8, 2.8, 1.4, -5), ('SealedDossier', -9.2, 2.8, 1.2, 8), ('MaskT2', -7.4, 2.8, 1.2, 5),
                          ('RadAway', -6.0, 2.8, .9, 0), ('SparkShard', -2.5, 5.5, 1.3, 0), ('BackpackT1', -12.4, 8.2, 1.7, 0), ('IronHeart', -10.2, 8.2, 1.1, 0), ('BackpackSmall', -4.0, 8.2, 1.5, 8), ('Cloth', -7.8, 8.2, 1.4, -5), ('MRE', -5.6, 8.2, 1., 6)):
        it(q, x, -1.5, z, s, r)
    for x, y, z, k in ((-13.9, -9.9, 8.2, 1.), (-13.95, -12.6, 6.4, .9), (-13.95, -14.8, 8.4, 1.05), (-13.95, -17.0, 6.6, .95)):
        kitted('Hubcap', x - .3, y, z, 0, k, Yr(90))
    kitted('Clock', -.35, -3.4, 7.6, 0, 1.1, Yr(-90)), kitted('Clock', -14.2, -4.0, 7.4, 0, 1., Yr(90))
    prop('Pallets', -12.2, -17.2, .15, 8, .8), prop('Crate', -12.3, -17.2, 2.5, 14, .6)
    # ---- Anvil's side
    def gun(q, x, y, z, R=None, r=0., k=1.):
        inst(q, M4(x, y, z, r) @ (R or Matrix()) @ Matrix.Scale(S * k, 4))
    for q, x, z in (('AssaultRifle', 4.6, 8.0), ('BoltRifle', 4.5, 7.0), ('Shotgun', 4.5, 6.0), ('Carbine', 4.6, 5.0), ('MachinePistol', 4.1, 4.0), ('LightMachineGun', 12.2, 8.1), ('DoubleBarrel', 12.0, 7.1)):
        gun(q, x, -.35, z)
    for q, x, z, s in (('VestHeavy', 8.0, 5.9, 2.5), ('VestLight', 8.0, 3.2, 2.4), ('BackpackT2', 10.7, 3.05, 2.4), ('BackpackT3', 13.0, 3.05, 2.9)):
        it(q, x, -1.0, z, s, (x - 8) * -2)
    for i, (q, s) in enumerate((('Helmet', 1.35), ('MaskT1', 1.05), ('MaskT2', 1.25), ('MaskT3', 1.3), ('Helmet', 1.35), ('Balaclava', 1.35), ('Ammo', 1.5))):
        it(q, 1.9 + i * 1.85, -.8, 9.25, s, 8 * (-1) ** i)
    for i, q in enumerate(('Ammo', 'Medkit', 'Filter')):
        it(q, 1.9 + i * 1.5, -1.5, 3.05, (1.3, 1.2, .8)[i], 6)
    F = X(90)                                                # lying flat on the mat
    gun('ServicePistol', 9.2, c - .3, t + .28, F, 14), gun('Revolver', 11.0, c - .7, t + .28, F, -8), gun('Carbine', 10.9, c + .25, t + .28, F, 3)
    it('Ammo', 2.1, c + .1, t + .06, 1.4, 12), it('Ammo', 2.2, c + .15, t + .74, 1.2, -6), it('Medkit', 3.9, c + .35, t + .06, 1.2, -12), it('RadAway', 3.2, c - .8, t + .06, .62, 0), it('Bandage', 4.3, c - .85, t + .06, .6, 24), it('Filter', 12.9, c - .8, t + .1, .62, 0), it('Helmet', 12.6, c + .45, t + .1, 1.25, 24)
    prop('AmmoBox', 12.4, -17.4, .15, -20, .9), prop('AmmoBox', 12.3, -14.6, .15, 6, .9)
    if view in ('front', 'angle'):
        prop('Drums', -17.2, -17.5, 0, 0, .9), prop('Sandbags', 18.4, -18.6, 0, 0, .7)
    print("goods", time.time() - T0, flush=True)
    for m in bpy.data.materials:                              # the kit measures its edge wear in scene units
        if m.name.split('.')[0].split('^')[0] in kit.KINDS:
            for q in m.node_tree.nodes:
                if q.type == 'BEVEL':
                    q.inputs['Radius'].default_value *= S
                if q.type == 'AMBIENT_OCCLUSION':
                    q.inputs['Distance'].default_value *= S
    scene.light(sun=(62, 0, 150), haze=0)

    def light(at, e, col, r=.5, M=A):
        L = bpy.data.lights.new('L', 'POINT')
        L.energy, L.color, L.shadow_soft_size = e, col, r
        o = bpy.data.objects.new('L', L)
        o.location = M @ Vector(at)
        bpy.context.scene.collection.objects.link(o)

    def spot(at, to, e, col, deg=70, r=.4):
        L = bpy.data.lights.new('S', 'SPOT')
        L.energy, L.color, L.shadow_soft_size, L.spot_size, L.spot_blend = e, col, r, math.radians(deg), .7
        o = bpy.data.objects.new('S', L)
        a, b = A @ Vector(at), A @ Vector(to)
        o.location, o.rotation_euler = a, (b - a).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.collection.objects.link(o)
    for q, x, y, z, *_ in B['puts']:
        if q == 'DepotLamp' and x < 0:
            light((x, y, z - 2.6), 7000, (1, .62, .30), .6, Matrix())
    warm, cool = (1, .58, .26), (.72, .88, 1.)
    for i, q in enumerate(P['PostBulbs'].at_):
        if i % 3 == 1:
            light(q, 150, warm, .15)
    spot((-10.2, -12.6, 9.6), (-7.3, -6, 4.9), 5200, (1, .74, .48), 60), spot((3.4, -12.8, 9.6), (6.4, -6, 5.0), 5200, (1, .90, .76), 60)       # on the faces
    light((-7.4, -2.6, 10.6), 1100, warm), light((-11.6, -3.4, 10.), 420, warm), light((-2.6, -3.4, 10.), 420, warm)
    light((4.0, -3.4, 10.6), 800, cool), light((10.6, -3.4, 10.6), 900, cool), light((-13.2, c + .5, 4.4), 90, (1, .5, .18), .15)
    spot((-1.6, -2.6, 9.8), (-7.3, -6.4, 5.4), 3600, (.45, .75, 1.), 50), spot((13.4, -2.6, 9.8), (6.4, -6.4, 5.6), 3600, (.5, .78, 1.), 50)      # rims
    close.cpu(int(n))
    bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .7
    e, to, lens, ex = VIEWS[view]
    scene.shot(os.path.abspath(out), A @ Vector(e), A @ Vector(to), lens, (int(w), int(h)), ex)


if __name__ == '__main__':
    main(*sys.argv[1:])
