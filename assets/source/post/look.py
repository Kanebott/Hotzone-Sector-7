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
import close, depot, kit, layout, post, scene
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
    if view in ('front', 'angle', 'top'):
        for q in {q[0] for q in B['puts'] if not q[0].startswith('Post')}:
            scene.show(B['P'][q])
        for q in B['puts']:
            if not q[0].startswith('Post'):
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

    print("hall", time.time() - T0, flush=True)
    if os.environ.get('HZ_GAME'):                            # what place.py writes, from the baked meshes
        import game
        game.build()
    for rows in () if os.environ.get('HZ_GAME') else (layout.TRADERS, layout.KITS, layout.ITEMS, layout.GUNS):
        for q, x, y, z, r, s, R in rows:
            inst(q.lower() if rows is layout.TRADERS else q, M4(x, y, z, r) @ Matrix(R.tolist()).to_4x4() @ Matrix.Scale(s, 4))
    for q, x, y, z, r, k in layout.PROPS:
        prop(q, x, y, z, r, k)
    c = post.CY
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
