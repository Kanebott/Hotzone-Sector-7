"""Pictures for approval: python look_new.py <folder> crate|roof|roof_shut lo|hi [shot,shot]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
import depot, bunker, lootcrate, props, scene
from mb import Piece

folder, what, quality = sys.argv[1:4]
only = sys.argv[4].split(',') if len(sys.argv) > 4 else None
bpy.data.batch_remove(list(bpy.data.objects))
C = bpy.context.scene.collection


def light(at, e, c, r=.6):
    L = bpy.data.lights.new('L', 'POINT')
    L.energy, L.color, L.shadow_soft_size = e, c, r
    o = bpy.data.objects.new('L', L)
    o.location = at
    C.objects.link(o)


def cycles(n, sky=.85):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.device, c.use_denoising, c.denoiser, c.max_bounces, c.transparent_max_bounces, c.sample_clamp_indirect, c.use_adaptive_sampling, c.samples = 'CPU', True, 'OPENIMAGEDENOISE', 6, 12, 6, True, n
    s.world.node_tree.nodes['Background'].inputs[1].default_value = sky


def turned(name, hinge, deg, at=(0, 0, 0), rot=0):
    o = bpy.data.objects.new(name, None)
    o.instance_type, o.instance_collection = 'COLLECTION', bpy.data.collections[name]
    h = Matrix.Translation(Vector(hinge))
    o.matrix_world = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ h @ Matrix.Rotation(math.radians(deg), 4, 'X') @ h.inverted()
    C.objects.link(o)


SIZE = (960, 540) if quality == 'lo' else (1920, 1080)
if what == 'crate':
    old = props.ALL['Crate']()
    room = Piece('Room')
    room.rect('Concrete', -30, -30, 30, 30, 0), room.wall('x', 9, 1, -30, 30, 0, 14, (), 'Brick:white', col=False), room.wall('y', -13, 1, -30, 30, 0, 14, (), 'Stucco:green', 'Stucco:green', col=False)
    for i, (x, y) in enumerate(((-6, 1), (3, -4), (8, 4), (-1, 5))):
        room.decal((9, 14, 9, 3)[i], (x, y, .02), (3, 0, 0), (0, 3, 0))
    for q in lootcrate.build() + [old, room, props.ALL['Pallets'](), props.ALL['Drums']()]:
        scene.show(q)
    scene.light(sun=(58, 0, -38), haze=0)
    scene.put('Room'), scene.put('Pallets', -9, 5.5, 0, 8), scene.put('Drums', 9.5, 5.6)
    scene.put('LootCrate', -.6, 0, 0, 14), scene.put('LootCrateLid', -.6, 0, 0, 14)
    scene.put('LootCrate', 4.6, .8, 0, -14), turned('LootCrateLid', lootcrate.HINGE, -78, (4.6, .8, 0), -14)
    cycles(24 if quality == 'lo' else 96, .35)
    bpy.data.lights['Sun'].energy = 3
    light((-3, -8, 7), 1100, (1, .80, .58), 1.2), light((4.6, .8, 2.3), 170, (1, .55, .16), .4), light((-.6, -1.9, 2.4), 28, (1, .55, .16), .2)
    next(n for n in bpy.data.materials['Glow'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = 3.2
    SH = dict(crate_all=((2.0, -11.2, 7.6), (2.0, .75, 1.9), 34, .8), crate_close=((-3.6, -5.4, 3.7), (-.5, 0, 1.3), 38, .8))
else:
    B = depot.build()
    shut = what == 'roof_shut'
    rng = np.random.default_rng(8)
    for v in range(2):
        bunker.strip(B['P']['DepotBay%d' % v])
        B['P']['BunkerRoof%d' % v] = bunker.roof(v)
        if shut:
            with B['P']['DepotBay%d' % v].at(0, -47.0, 6):
                bunker.shutter(B['P']['DepotBay%d' % v], 17, 17, rng)
    if shut:
        for s, n in ((-1, 'HallEndL'), (1, 'HallEndR')):
            q = B['P'][n]
            with q.at(0, 0, 0, 90 * s):
                for a, b in ((-37, -26), (-21.5, -10.5), (-5.5, 5.5), (10.5, 21.5), (26, 37)):
                    with q.at((a + b) / 2, 0, 7):
                        bunker.shutter(q, b - a, 15, rng)
    L = B['P']['DepotLamp']
    L.tube('Rust:dark', [(0, 0, 13), (0, 0, 20)], .07, 4)
    for n in {q[0] for q in B['puts']} | {'BunkerRoof0', 'BunkerRoof1'}:
        scene.show(B['P'][n])
    for q in B['puts']:
        x = 48 if q[0] == 'CraneBridge' else q[1]
        scene.put(q[0], x, *q[2:5])
    for i in range(7):
        scene.put('BunkerRoof%d' % (i % 2), -72 + 24 * i)
        for y in (-36, -12, 12, 36):
            if y in (-36, 12) or (y == -12) == (i % 2 == 1):
                light((-72 + 24 * i, y, 30.6), 2600, (1, .66, .34), .5)
    scene.light(sun=(62, 0, 150), haze=0)
    for i in range(7):
        for y in (-36, -12, 12, 36):
            if y in (-36, 12) or (y == -12) == (i % 2 == 1):
                light((-72 + 24 * i, y, 30.6), 3200, (1, .70, .40), .5)
    for n, x, y, z, *_ in B['puts']:
        if n == 'DepotLamp':
            light((x, y, z - 2.6), 9000, (1, .66, .36))
    for x, y, z, c, b, r in B['lamps']:
        light((x, y, z), 2300 * b, tuple(v ** 1.6 for v in c))
    light((-24, -8, 2.4), 2500, (1, .45, .15))
    for i, x in enumerate(depot.GX):
        light((x, 42.5, 20.5), 700, tuple(v ** 1.6 for v in depot.GLOW[i]))
    cycles(16 if quality == 'lo' else 40, .85)
    k = .75 if shut else .35
    SH = {what + '_photo': ((27, 34, 6), (74, -22, 20.5), 19, k), what + '_hall': ((-4, -45, 8), (4, 30, 19), 17, k), what + '_up': ((-30, -20, 5), (-8, 8, 29), 18, k)}
for n, (e, to, lens, ex) in SH.items():
    if not only or n in only:
        scene.shot(os.path.join(folder, n + '.png'), e, to, lens, SIZE, ex)
