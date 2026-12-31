"""python look_rides.py <folder> [Map,Map] : every ride from the front and from the back, doors half open"""
import math
import os
import sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(H, '..', 'map')]
import bpy
from mathutils import Matrix, Vector
import rides
import scene


def gpu(samples=32):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'
    p.get_devices()
    for d in p.devices:
        d.use = d.type == 'OPTIX'
    c = s.cycles
    c.device, c.samples, c.use_denoising, c.denoiser, c.max_bounces, c.transparent_max_bounces = 'GPU', samples, True, 'OPTIX', 5, 12


OPEN = dict(DoorTail=(100, 0, 0, 0), DoorFront=(0, 0, 2.6, 0), DoorSide=(0, 0, -6, 0), DoorLeft=(-105, 0, 0, 0), DoorRight=(105, 0, 0, 0))


def place(R, at=Matrix(), opened=0.):
    """the ride as instances, seen from its pivot"""
    C = bpy.context.scene.collection

    def put(piece, m):
        if piece.name not in bpy.data.collections:
            scene.show(piece)
        o = bpy.data.objects.new(piece.name, None)
        o.instance_type, o.instance_collection, o.matrix_world = 'COLLECTION', bpy.data.collections[piece.name], at @ m
        C.objects.link(o)
        return o
    L, axes = rides.placed(R)
    for n, p, x, y, z, r in L:
        m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(r), 4, 'Z')
        if n in R['doors']:
            h = Matrix.Translation(Vector(axes[n][0]))
            a, *slide = OPEN[n]
            if any('nose' in q.name.lower() for q in R['ride']):                         # the doors of the train slide
                a, slide = 0, (0, 3 if n == 'DoorLeft' else -3, 0)
            m = Matrix.Translation(Vector(slide) * opened) @ h @ Matrix.Rotation(math.radians(a * opened), 4, axes[n][1].upper()) @ h.inverted() @ m
        put(p, m)


if __name__ == '__main__':
    folder, names = sys.argv[1], sys.argv[2].split(',') if len(sys.argv) > 2 else list(rides.RIDES)
    for m in names:
        bpy.data.batch_remove([*bpy.data.objects, *bpy.data.collections])
        R = rides.RIDES[m]()
        P = [*R['ride'], *(d[0] for d in R['doors'].values()), *(w[0] for w in R['wheels'][:1]), *(s[0] for s in R.get('spins', {}).values())]
        print(m, 'triangles', sum(p.tris() for p in P), 'meshes', sum(len(p.faces) for p in P), flush=True)
        place(R, opened=.8)
        scene.light(sun=(52, 0, 62), haze=0)
        me = bpy.data.meshes.new('Floor')
        z = -3.3 if m in ('Station', 'Sewers') else 0
        me.from_pydata([(x, y, z) for x, y in ((-300, -300), (300, -300), (300, 300), (-300, 300))], [], [(0, 1, 2, 3)])
        me.materials.append(scene.material('Asphalt'))
        bpy.context.scene.collection.objects.link(bpy.data.objects.new('Floor', me))
        gpu()
        for k, e in (('a', (24, 30, 12)), ('b', (22, -30, 9))):
            scene.shot(os.path.join(folder, 'ride_%s_%s.jpg' % (m, k)), e, (0, 0, 4), 34, (900, 600), .3)
