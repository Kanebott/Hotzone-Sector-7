"""Pictures of the lobby: python look_depot.py <folder> lo|hi name,name [name=ex,ey,ez:tx,ty,tz:lens:exposure]"""
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import depot
import export
import scene

SHOTS = dict(stash=((58, 2, 7.5), (80, 13, 5.4), 24, .1), hall=((0, -46, 11), (0, 40, 8.5), 19, .6), truck=((-50, 16, 6), (-60.5, 60, 9), 23, .2), metro=((-8, 20, 7), (-21, 56, 8), 22, .3), sewer=((23, 19, 6), (20, 60, 8), 23, .4), heli=((51, 14, 6), (62, 70, 9), 23, .2),
             trader=((-48, 8, 6), (-74, 14.5, 5.2), 24, .5), medic=((-54, -22, 6.5), (-76, -26, 4), 24, .5), crate=((7, -14, 7.5), (1, 4, 3.6), 28, .5), right=((48, -4, 7), (80, -12, 5), 22, .5), crate_open=((7, -14, 8.5), (1, 4, 4), 28, .5), who=((-66, 9.4, 5.6), (-73, 13, 4), 40, .5))


def main(folder, quality, names):
    bpy.data.batch_remove(list(bpy.data.objects))
    B = depot.build()
    for n in {q[0] for q in B['puts']}:
        scene.show(B['P'][n])
    names = names.split(',')
    for q in B['puts']:
        if q[0] == 'DepotCrateLid' and 'crate_open' in names:
            import math
            o = bpy.data.objects.new('Lid', None)
            o.instance_type, o.instance_collection = 'COLLECTION', bpy.data.collections[q[0]]
            from mathutils import Matrix, Vector
            h = Matrix.Translation(Vector((0, 3.1, 5.62)))
            o.matrix_world = Matrix.Translation(Vector((q[1], q[2], q[3]))) @ h @ Matrix.Rotation(math.radians(-72), 4, 'X') @ h.inverted()
            bpy.context.scene.collection.objects.link(o)
        else:
            scene.put(q[0], *q[1:5])
    scene.light(sun=(62, 0, 150), haze=0)
    C = bpy.context.scene.collection

    def light(at, e, c, r=.6):
        L = bpy.data.lights.new('L', 'POINT')
        L.energy, L.color, L.shadow_soft_size = e, c, r
        o = bpy.data.objects.new('L', L)
        o.location = at
        C.objects.link(o)
    for n, x, y, z, *_ in B['puts']:
        if n == 'DepotLamp':
            light((x, y, z - 2.6), 9000, (1, .62, .30))
    for dy in (-5, 0, 5):
        light((-72.4, 14 + dy, 7.6), 700, (1, .62, .30), .3)
    for x, y, z, c, b, r in B['lamps']:
        light((x, y, z), 2300 * b, tuple(v ** 1.6 for v in c))
    light((-24, -8, 2.4), 1600, (1, .45, .15))
    for i, x in enumerate(depot.GX):                         # the lit signs of the game
        light((x, 42.5, 20.5), 700, tuple(v ** 1.6 for v in depot.GLOW[i]))
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.device, c.use_denoising, c.denoiser, c.max_bounces, c.transparent_max_bounces, c.sample_clamp_indirect, c.use_adaptive_sampling = 'CPU', True, 'OPENIMAGEDENOISE', 5, 12, 6, True
    s.world.node_tree.nodes['Background'].inputs[1].default_value = .85
    c.samples, size = (16, (640, 360)) if quality == 'lo' else (20, (1280, 720))
    for n in names:
        t = time.time()
        e, to, lens, ex = SHOTS[n]
        scene.shot(os.path.join(folder, 'depot_%s.jpg' % n), e, to, lens, size, ex)
        print(n, round(time.time() - t, 1), flush=True)


main(*sys.argv[1:4])
