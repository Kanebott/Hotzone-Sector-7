"""Buildings of the Sewage Works: every function draws one of a kind. Front to -y, see arch.py."""
import math
import numpy as np
from arch import Arch, TAU
from works import beam
from props import prop
from places_works import pit_floor
from places_base import ringrail


@prop
def BigPump(p, rng):
    """pump with flywheel, 12 wide"""
    p.box('Concrete', -6, -3, 0, 6, 3, 1, 'z', True)
    with p.at(-2.6, 0, 4, 0, roll=90):
        p.lathe('Rust:teal', [(0, -2), (2.8, -2), (3, -1.4), (3, 1.4), (2.8, 2), (0, 2)], 18)
    with p.at(3.6, 0, 4.4, 0, roll=90):
        p.lathe('Rust:dark', [(3.4, -.3), (3.8, -.3), (3.8, .3), (3.4, .3), (3.4, -.3)], 22)
        for i in range(5):
            t = TAU * i / 5
            beam(p, 'Rust:dark', (0, 0, 0), (3.5 * math.cos(t), 3.5 * math.sin(t), 0), .2)
    beam(p, 'Rust:steel', (-.6, 0, 4.2), (4.2, 0, 4.4), .35), p.tube('Rust:teal', [(-2.6, 0, 7), (-2.6, 0, 9), (-2.6, 3.4, 9), (-2.6, 3.4, 0)], .8, 10)
    p.solid(-5.4, -2.6, 1, 4.6, 3.6, 8)


def PumpHouse():
    """old round pump house of brick, lantern on the roof: three great pumps, gallery all round, keeper's rooms in the porch"""
    b = Arch('PumpHouse', 131, 'Rust:steel', 'stone', 'Brick:red', 'Tiles:mint')
    p, R = b.p, 27
    b.disc(0, 0, R, 0, 'Tiles:grey', foot=True, th=1.2), b.drum(0, 0, R, -.6, .6, 'Stone', 'Stone'), b.ground(-15, -44, 15, -21, 'Tiles:grey', 'Stone')
    b.drum(0, 0, R, 0, 12, 'Brick:red', 'Tiles:mint', gaps=(17, 18, 0, 6, 11), wins=(2, 4, 8, 13))
    b.wall('x', -43.5, -15, 15, 0, 12, [('win', -9), ('dbl', 0, 7), ('win', 9)], -1), b.wall('y', -14.5, -44, -22.4, 0, 12, [('door', -28)], -1), b.wall('y', 14.5, -44, -22.4, 0, 12, [('win', -31)], 1)
    for a, r in ((90, 0), (210, 120), (330, 240)):
        b.put('BigPump', 13 * math.cos(math.radians(a)), 13 * math.sin(math.radians(a)), 0, r)
    p.lathe('Rust:teal', [(3, 0), (3, 2), (2.2, 2.4), (2.2, 30)], 16), p.solid(-2.4, -2.4, 0, 2.4, 2.4, 30)
    b.loot('Toolbox', -19, 12, 0, 50), b.loot('Crate', 20, -11, 0, 30), b.loot('Corpse', -14, -14, 0, 120), b.put('WorkBench', -21, -9, 0, 112), b.put('Lockers', 13, -28, 0, -90), b.loot('Wardrobe', 12.6, -36, 0, -90), b.loot('Corpse', 7, -30, 0, 40)
    h = b.ustair(-8.6, -38.2, 0, 3.4, 0, 12, 7.6, 3.8)
    b.lamp(4, -34, 11), b.lamp(0, -18, 11, False), b.lamp(-12, 16, 11), b.lamp(16, 8, 11, False)
    p = b.part('B')
    b.slab(-15, -44, 15, -23.4, 12, 'Tiles:grey', holes=[h]), b.disc(0, 0, R - .4, 12, 'Tiles:grey', 'Rust:steel', hole=19.4), ringrail(b, 0, 0, 19.6, 12)
    b.drum(0, 0, R, 12, 12, 'Brick:red', 'Tiles:mint', gaps=(17, 18), wins=(0, 2, 4, 6, 8, 10, 12, 14, 21))
    b.wall('x', -43.5, -15, 15, 12, 10, [('win', -9), ('win', 0), ('win', 9)], -1), b.wall('y', -14.5, -44, -22.4, 12, 10, [('win', -34)], -1), b.wall('y', 14.5, -44, -22.4, 12, 10, [('win', -31)], 1)
    b.put('Desk', 7, -40, 12, 180), b.put('Bed', 11, -28, 12, 0), b.loot('Safe', 13, -37.6, 12, -90), b.loot('AmmoBox', 0, 23, 12, 0), b.loot('Toolbox', -23, 3, 12, 90), b.loot('MedCabinet', 1, -42.8, 12, 180), b.loot('Corpse', 22.6, 4, 12, 90), b.lamp(6, -33, 21), b.lamp(-22, 6, 23, False), b.lamp(18, 14, 23)
    p = b.part('C')
    b.flat(-15, -44, 15, -24, 22, 1.6)
    n = 24
    for i in range(n):                                       # cone roof with a glass lantern
        t0, t1 = TAU * i / n, TAU * (i + 1) / n
        c, d = math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2)
        for m, q, g in (('Rust:dark', .3, 1), ('Wood:old', 0, -1)):
            p.poly(m, [(28.4 * math.cos(t0), 28.4 * math.sin(t0), 23.6 + q), (28.4 * math.cos(t1), 28.4 * math.sin(t1), 23.6 + q), (7 * math.cos(t1), 7 * math.sin(t1), 36 + q), (7 * math.cos(t0), 7 * math.sin(t0), 36 + q)], (g * c, g * d, g * 1.7))
        p.poly('Glass', [(7 * math.cos(t0), 7 * math.sin(t0), 36.3), (7 * math.cos(t1), 7 * math.sin(t1), 36.3), (7 * math.cos(t1), 7 * math.sin(t1), 41), (7 * math.cos(t0), 7 * math.sin(t0), 41)], (c, d, 0))
        p.poly('Rust:dark', [(8 * math.cos(t0), 8 * math.sin(t0), 41), (8 * math.cos(t1), 8 * math.sin(t1), 41), (0, 0, 45)], (c, d, 2))
        p.box('Rust:white', 7 * math.cos(t0) - .15, 7 * math.sin(t0) - .15, 36, 7 * math.cos(t0) + .15, 7 * math.sin(t0) + .15, 41) if i % 2 else None
    for z, r in ((24, 27), (28, 20), (32, 13)):
        p.solid(-r * .8, -r * .8, z, r * .8, r * .8, z + 4)
    b.sign('x', -44, -1, 0, 10.4, 'PUMP HOUSE 1908', 20, 1.7, 'Stone', 'Rust:dark')
    return b


def FilterHall():
    """filter hall: eight sand basins under a glass roof, a walk down the middle, control bridge above"""
    b = Arch('FilterHall', 132, 'Rust:white', 'plain', 'Panel:blue', 'Tiles:mint')
    b.g = .6
    p, X, Y = b.p, 52, 23
    P = [(x - 10, x + 10, y0, y1) for x in (-38, -13, 13, 38) for y0, y1 in ((-19, -5), (5, 19))]
    pit_floor(b, -X, -Y, X, Y, P, 'Tiles:grey', wall='Tiles:mint')
    b.shell(-X, -Y, X, Y, 0, 14, [('shop', x, 14, 3, 11) for x in (-38, -13, 38)] + [('dbl', 13, 8)], [('shop', x, 14, 3, 11) for x in (-38, 13, 38)] + [('door', -13)], [('dbl', 0, 7)], [('dbl', 0, 7)])
    for i, (a, c, d, e) in enumerate(P):
        k = 1 if d > 0 else -1                               # steps down into each basin from the middle walk
        if i % 3 != 1:
            p.rect('Water', a, d, c, e, -3.2)
        else:
            p.rect('Ground', a, d, c, e, -4.15)
        b.flight((a + c) / 2, k * 11.4, 0 if k < 0 else 180, 4.4, -4.2, 0, 6.4, 'Concrete', '')
        for v in (a, c):
            b.rail((v, d + .2, 0), (v, e - .2, 0), m='Rust:yellow')
    b.loot('Crate', -38, -16, -4.2, 0), b.loot('Corpse', -13, 16, -4.2, 90), b.loot('Safe', 45, 17, -4.2, 0), b.loot('AmmoBox', 20, 17, -4.2, 0), b.loot('Corpse', 26, 0, 0, 20), b.loot('Toolbox', -25, -21, 0, 180), b.loot('Toolbox', 0, 20, 0, 0), b.loot('MedCabinet', 51, 12, 0, -90), b.put('Lockers', -50, 12, 0, 90), b.put('Drums', 50, -12)
    b.flight(-50, -6 - 14, 0, 3.4, 0, 12, 13, 'Rust:steel')
    p = b.part('B')
    for a, c in ((-51.6, -25), (-25, 0), (0, 25), (25, 51.4)):
        p.box('Rust:steel', a, -2.4, 11, c, 2.4, 12, '', True)
    p.box('Rust:steel', -51.6, -7, 11, -48.2, -2.4, 12, '', True), b.rail((-48.3, -7, 12), (-48.3, -2.4, 12)), b.rail((-48.3, -2.3, 12), (51.4, -2.3, 12)), b.rail((-51.4, 2.3, 12), (51.4, 2.3, 12)), b.loot('AmmoBox', 48, 0, 12, 90), None
    for x in (-25, 0, 25):
        p.box('Rust:steel', x - .5, -3, 0, x + .5, -2.4, 11, '', True), p.box('Rust:steel', x - .5, 2.4, 0, x + .5, 3, 11, '', True)
    p = b.part('C')
    for q in (-1, 1):                                        # glass roof, one sheet broken out of five
        for i in range(13):
            x0, x1 = -X + 8 * i, -X + 8 * (i + 1)
            if (i * 7 + q) % 5:
                p.poly('Glass', [(x0, q * (Y + .6), 14.2), (x1, q * (Y + .6), 14.2), (x1, 0, 24), (x0, 0, 24)], (0, q * 10, 23)), p.poly('Glass', [(x0, q * (Y + .6), 14.1), (x1, q * (Y + .6), 14.1), (x1, 0, 23.9), (x0, 0, 23.9)], (0, -q * 10, -23))
            beam(p, 'Rust:white', (x0, q * (Y + .4), 14.3), (x0, 0, 24.1), .25)
        for k in range(5):
            a, c = sorted((q * Y * (1 - k / 5), q * Y * (1 - (k + 1) / 5)))
            p.solid(-X, a, 19 + 1. * k, X, c, 20 + 1. * k)
        p.box('Rust:white', -X, *sorted((q * (Y + .5), q * (Y - 1)))[:1], 12.9, X, sorted((q * (Y + .5), q * (Y - 1)))[1], 14.15)
        p.poly('Panel:blue', [(q * X, -Y, 14), (q * X, Y, 14), (q * X, 0, 24)], (q, 0, 0)), p.poly('Tiles:mint', [(q * (X - .9), -Y, 14), (q * (X - .9), Y, 14), (q * (X - .9), 0, 24)], (-q, 0, 0))
    beam(p, 'Rust:white', (-X, 0, 24.2), (X, 0, 24.2), .5)
    b.sign('x', -Y, -1, 13, 11.9, 'FILTER HALL', 20, 1.8, 'Rust:white', 'Stucco:blue')
    return b


def Digesters():
    """two egg shaped sludge tanks with a stair tower between them; bridge and crows' nests on top, control room at the foot"""
    b = Arch('Digesters', 133, 'Rust:steel', 'plain', 'Concrete', 'Stucco:white')
    p = b.p
    b.ground(-11, -15, 11, 15, 'Tiles:grey', 'Concrete')
    b.shell(-11, -15, 11, 15, 0, 12, [('dbl', -4, 7), ('win', 6, 4)], [('door', 5)], (), ())
    b.ustair(0, -3, 0, 4, 0, 12, 9, 5)
    b.put('Desk', 6, -12, 0, 180), b.loot('Toolbox', -7, -4.6, 0, 0), b.loot('Corpse', 6, -6, 0, 20), None, b.lamp(0, -9, 11)
    for k, z in enumerate((12, 24, 36)):
        b.part('S%d' % k), b.slab(-11, -15, 11, 15, z, 'Tiles:grey', holes=[(-4.25, 4.25, -3, 11)])
        b.shell(-11, -15, 11, 15, z, 12, [('win', -5, 4), ('win', 5, 4)], [('win', 0, 4)], (), ())
        b.ustair(0, -3, 0, 4, z, z + 12, 9, 5), b.lamp(0, -10, z + 11, k != 1)
    b.loot('Crate', 8, -12, 12, 0), b.loot('Corpse', -7, -9, 24, 50), b.loot('MedCabinet', 10, -9, 24, -90), b.loot('AmmoBox', 8, -12, 36, 0), b.loot('Toolbox', -8, 5, 36, 90)
    b.part('T')
    b.slab(-11, -15, 11, 15, 48, 'Felt', 'Concrete', holes=[(-4.25, 4.25, -3, 11)])
    b.rail((-10.9, -14.9, 48), (10.9, -14.9, 48)), b.rail((-10.9, 14.9, 48), (10.9, 14.9, 48))
    for q in (-1, 1):
        b.rail((q * 10.9, -14.9, 48), (q * 10.9, -2.6, 48)), b.rail((q * 10.9, 2.6, 48), (q * 10.9, 14.9, 48)), b.rail((q * 4.3, -3, 48), (q * 4.3, 11, 48))
        a, c = sorted((q * 11, q * 25))
        b.p.box('Rust:steel', a, -2.6, 46.9, c, 2.6, 48, '', True), b.rail((q * 11, -2.5, 48), (q * 25, -2.5, 48)), b.rail((q * 11, 2.5, 48), (q * 25, 2.5, 48))
    b.rail((-4.3, 11, 48), (4.3, 11, 48)), b.loot('Crate', 8, -12, 48, 0)
    for q, tag in ((-1, 'W'), (1, 'E')):                     # the eggs
        p, cx = b.part('E' + tag), q * 32
        prof = [(9, 0), (13, 5), (17, 12), (18.6, 20), (18, 28), (15.4, 36), (11, 42.6), (7, 46.4), (7, 46.9)]
        with p.at(cx, 0, 0):
            p.lathe('Panel:mint' if q < 0 else 'Panel:yellow', prof, 28)
            for z, r in ((12, 17.1), (28, 18.1)):
                p.tube('Rust:steel', [(r * math.cos(TAU * i / 28), r * math.sin(TAU * i / 28), z) for i in range(29)], .3, 5, False)
            for z0, z1, r in ((0, 8, 10.5), (8, 16, 13), (16, 30, 14), (30, 38, 12), (38, 46, 7.4)):
                p.solid(-r, -r * .72, z0, r, r * .72, z1), p.solid(-r * .72, -r, z0, r * .72, r, z1)
        b.foot.append((cx - 7, -7, cx + 7, 7)), b.keep.append((cx - 18, -18, cx + 18, 18))
        b.disc(cx, 0, 9, 48, 'Rust:steel', 'Rust:steel', n=20), ringrail(b, cx, 0, 8.8, 48, lambda u, v: abs(v) < 2.9 and (u - cx) * q < 0, 20)
        b.loot('Safe' if q > 0 else 'AmmoBox', cx + q * 4.6, 3, 48, -90 * q), b.loot('Corpse', cx, -4, 48, 60) if q < 0 else b.loot('Toolbox', cx, -5, 48, 0)
        b.p.tube('Rust:yellow', [(cx + q * 2, 0, 48), (cx + q * 2, 0, 52), (cx + q * 20, 0, 50), (cx + q * 20, 0, 0)], .6, 8)
    b.sign('x', -15, -1, 0, 9.6, 'DIGESTER 1 + 2', 18, 1.8, 'Rust:white', 'Rust:teal')
    return b


def ScreenHouse():
    """inlet works: two giant water screws beside a tall narrow house where rakes lift rubbish out of the channel"""
    b = Arch('ScreenHouse', 134, 'Wood:white', '', 'Stucco:cream', 'Brick:white')
    b.g = .6
    p, X, Y = b.p, 24, 15
    pit_floor(b, -X, -Y, X, Y, [(-20, 10, 3, 11)], 'Asphalt')
    b.shell(-X, -Y, X, Y, 0, 13, [('win', -16), ('door', -6), ('gate', 10, 12, 0, 10, dict(up=7))], [('win', -14), ('win', 2), ('door', 17)], [('door', -5)], [('win', -6), ('door', 8)])
    p.rect('Water', -20, 3, 10, 11, -3.3), b.flight(3.4, 7, -90, 6, -4.2, 0, 6.6, 'Concrete', '')
    for x in (-14, -6):                                      # rakes
        for i in range(12):
            p.box('Rust:steel', x - 2.6 + .45 * i, 10.2, -4.2, x - 2.5 + .45 * i, 10.5, 5, '')
        p.box('Rust:teal', x - 3, 10, 5, x + 3, 12.6, 8, '', True), p.solid(x - 2.8, 10.1, -4.2, x + 2.8, 10.6, 5)
    b.rail((-20, 2.9, 0), (4, 2.9, 0), m='Rust:yellow'), b.put('Dumpster', -15, -2), b.put('WorkBench', 21.6, -2, 0, -90), b.loot('Toolbox', 20, -11.6, 0, 90), b.loot('Corpse', -12, 7, -4.2, 90), b.loot('Crate', -18, 7, -4.2, 0), b.loot('Corpse', 2, -6, 0, 30), b.lamp(-10, -4, 12), b.lamp(12, 0, 12, False)
    h = None
    p = b.part('B')
    e = b.fire(X, -12, 13, 1, 0, 1)
    b.slab(-X, -Y, X, Y, 13, 'Parquet'), b.shell(-X, -Y, X, Y, 13, 11, [('win', x) for x in (-16, -5, 6, 17)], [('win', -12), ('win', 0), ('win', 12)], [('win', 0)], [('door', e)])
    b.wall('y', -4, -14, 14, 13, 11, [('gap', 4, 6)]), b.put('LabTable', -14, 2, 13, 0), b.put('Desk', -16, -11, 13, 180), b.put('Files', -9, -12.6, 13, 180), b.put('Sofa', 4, 12, 13, 0), b.put('Table', 10, -6, 13), b.loot('Safe', -21.6, 12, 13, 90), b.loot('AmmoBox', 20, -11, 13, 0), b.loot('MedCabinet', -4.5, -8, 13, -90), b.loot('Wardrobe', 0, -12.8, 13, 180), b.loot('Corpse', 14, 6, 13, 20), b.lamp(-14, 0, 23), b.lamp(10, 0, 23, False)
    b.part('C'), b.gable(-X, -Y, X, Y, 24, 12, 'x', 'Rust:rust', 2)
    for q in (0, 1):                                         # water screws in their gutters, west of the house
        p, y = b.part('W%d' % q), -8 + 15 * q
        a, c = np.array((-62., y, -1.)), np.array((-29., y, 14.))
        beam(p, 'Rust:steel', tuple(a + (0, 0, 2)), tuple(c + (0, 0, 2)), 1.1)
        u = (c - a) / np.linalg.norm(c - a)
        v = np.array((-u[2], 0, u[0]))
        N = 120
        H = [(a + (0, 0, 2) + (c - a) * i / N + 3.6 * (math.cos(TAU * i / 15) * v + math.sin(TAU * i / 15) * np.array((0, 1., 0)))) for i in range(N + 1)]
        M = [(a + (0, 0, 2) + (c - a) * i / N) for i in range(N + 1)]
        for i in range(N):
            for g in (-1, 1):
                p.poly('Rust:rust', [tuple(M[i] + g * .1 * u), tuple(H[i] + g * .1 * u), tuple(H[i + 1] + g * .1 * u), tuple(M[i + 1] + g * .1 * u)], tuple(g * u))
        for g in (-1, 1):                                    # side walls of the gutter
            Q = [(-62, -1), (-29, -1), (-29, 15), (-62, 0.6)]
            for o in (0, 1):
                k = y + g * (4 + o)
                p.poly('Concrete', [(x, k, z) for x, z in Q], (0, g * (1 if o else -1), 0))
            p.poly('Concrete', [(-62, y + g * 4, .6), (-29, y + g * 4, 15), (-29, y + g * 5, 15), (-62, y + g * 5, .6)], (-14, 0, 33)), p.poly('Concrete', [(-62, y + g * 4, -1), (-62, y + g * 5, -1), (-62, y + g * 5, .6), (-62, y + g * 4, .6)], (-1, 0, 0))
            p.ramp(-62, min(y + g * 4, y + g * 5), -1, -29, max(y + g * 4, y + g * 5), 15, '+x')
        p.ramp(-62, y - 4, -1, -29, y + 4, 13.4, '+x'), p.poly('Concrete', [(-62, y - 4, -1), (-29, y - 4, 11), (-29, y + 4, 11), (-62, y + 4, -1)], (-12, 0, 33)), p.poly('Concrete', [(-29, y - 5, -1), (-29, y + 5, -1), (-29, y + 5, 15), (-29, y - 5, 15)], (1, 0, 0))
        b.foot.append((-61, y - 4.6, -29.4, y + 4.6)), b.keep.append((-62, y - 5, -24, y + 5))
        p.box('Rust:teal', -30.4, y - 1.6, 14.6, -27.4, y + 1.6, 18, '', True)
    b.sign('x', -Y, -1, -4, 12.2, 'INLET WORKS', 20, 1.9, 'Rust:teal', 'Rust:cream')
    return b


def WorksOffice():
    """office and water laboratory: a white house in steps like a ship, round stair end, terraces on every floor"""
    b = Arch('WorksOffice', 135, 'Rust:teal', 'plain', 'Stucco:white', 'Stucco:green')
    p = b.p
    b.ground(-40, -16, 32, 16, 'Tiles:sand', 'Concrete'), b.disc(32, 0, 15.5, 0, 'Tiles:sand', foot=True, th=1.2), b.drum(32, 0, 15.5, -.6, .6, 'Concrete', 'Concrete')
    b.wall('x', -15.5, -40, 32, 0, 12, [('shop', -31, 13, 3, 9), ('dbl', -14, 8), ('shop', 2, 13, 3, 9), ('shop', 20, 13, 3, 9)], -1), b.wall('x', 15.5, -40, 32, 0, 12, [('win', -32), ('door', -22), ('win', -6), ('win', 8), ('door', 24)], 1), b.wall('y', -39.5, -16, 16, 0, 12, [('door', 5)], -1)
    def nose(z, h):                                          # half round end
        n = 12
        for i in range(n):
            t0, t1 = math.pi * (i / n - .5), math.pi * ((i + 1) / n - .5)
            c, d = math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2)
            win = 1 <= i <= 10 and i % 5 != 0
            for lo, hi in ((0, 3), (9, h)) if win else ((0, h),):
                for m, r, g in (('Stucco:white', 16, 1), ('Stucco:green', 15, -1)):
                    b.p.poly(m, [(32 + r * math.cos(t0), r * math.sin(t0), z + lo), (32 + r * math.cos(t1), r * math.sin(t1), z + lo), (32 + r * math.cos(t1), r * math.sin(t1), z + hi), (32 + r * math.cos(t0), r * math.sin(t0), z + hi)], (g * c, g * d, 0))
                for q, g in ((z + lo, -1), (z + hi, 1)):
                    b.p.poly('Concrete', [(32 + r * math.cos(t), r * math.sin(t), q) for r, t in ((15, t0), (16, t0), (16, t1), (15, t1))], (0, 0, g))
            if win:
                b.p.poly('Glass', [(32 + 15.5 * math.cos(t0), 15.5 * math.sin(t0), z + 3), (32 + 15.5 * math.cos(t1), 15.5 * math.sin(t1), z + 3), (32 + 15.5 * math.cos(t1), 15.5 * math.sin(t1), z + 9), (32 + 15.5 * math.cos(t0), 15.5 * math.sin(t0), z + 9)], (c, d, 0))
            for j in range(4):
                t = t0 + (t1 - t0) * (j + .5) / 4
                b.p.solid(32 + 15.5 * math.cos(t) - .6, 15.5 * math.sin(t) - .6, z - 1, 32 + 15.5 * math.cos(t) + .6, 15.5 * math.sin(t) + .6, z + h)
    nose(0, 12)
    b.wall('x', 0, -39, 24, 0, 12, [('gap', -33, 6), ('door', -12), ('door', 4), ('gap', 20, 6)]), b.wall('y', -20, -15, 0, 0, 12, [('door', -6)]), b.wall('y', -4, -15, 0, 0, 12, [('door', -6)]), b.wall('y', 12, 0, 15, 0, 12, [('door', 9)]), b.wall('y', -14, 0, 15, 0, 12, [('gap', 4, 5)])
    h0 = b.ustair(33, -5, 0, 4.4, 0, 12, 9, 4.6)
    b.put('LabTable', -30, -9), b.put('MedShelf', -37.6, -10, 0, 90), b.put('LabTable', 6, -8), b.put('MedShelf', 14, -1.6), b.put('PlantPot', -18, -13), b.put('Sink', -2, 13.6), b.put('Toilet', 8, 13), b.put('Lockers', 16, 14), b.put('Desk', -30, 10, 0, 0), b.put('Files', -37.8, 11, 0, 90)
    b.loot('MedCabinet', -21, -12, 0, -90), b.loot('Crate', 24, -12, 0, 20), b.loot('Corpse', -12, -8, 0, 30), b.loot('Toolbox', 3, 12, 0, 0), b.loot('Corpse', 2, 5, 0, 80), b.loot('Safe', -17, 13, 0, 0)
    for x, y, l in ((-30, -8, 1), (-12, -8, 1), (8, -8, 0), (24, 2, 1), (-28, 8, 0), (-2, 8, 1)):
        b.lamp(x, y, 11, l)
    p = b.part('B')
    hx = (h0[0], h0[1], h0[2], h0[3])
    b.slab(-40, -16, hx[0], 16, 12, 'Parquet'), b.slab(hx[0], -16, hx[1], hx[2], 12, 'Parquet') , b.slab(hx[0], hx[3], hx[1], 16, 12, 'Parquet'), b.slab(hx[1], -12, 42.6, 12, 12, 'Parquet')
    b.wall('x', -15.5, -18, 32, 12, 12, [('shop', -8, 13, 3, 9), ('shop', 8, 13, 3, 9), ('shop', 24, 11, 3, 9)], -1), b.wall('x', 15.5, -18, 32, 12, 12, [('win', -10), ('win', 4), ('win', 18)], 1), b.wall('y', -17.5, -16, 16, 12, 12, [('win', -9), ('door', 9)], -1), nose(12, 12)
    b.wall('x', 2, -17, 24, 12, 12, [('door', -11), ('gap', 16, 6)]), b.wall('y', 6, -15, 2, 12, 12, [('door', -5)]), b.wall('y', 8, 2, 15, 12, 12, [('door', 8)])
    b.put('Desk', -7, -11, 12, 180), b.put('Sofa', 2, -12.4, 12, 180), b.put('Bookcase', -8, 13.8, 12, 0), b.put('MessTable', -2, 9, 12), b.put('Desk', 14, -11, 12, 180), b.put('Files', 23, -13, 12, 180), b.put('Fridge', 11, 13.4, 12), b.loot('Safe', -15.6, -12, 12, 90), b.loot('Wardrobe', 2, .6, 12, 0), b.loot('Corpse', 18, -5, 12, 20), b.loot('Toolbox', 4, 13.6, 12, 0), b.loot('Crate', 20, 13, 12, 0), b.lamp(-6, -6, 23), b.lamp(16, -6, 23, False), b.lamp(-6, 9, 23, False), b.lamp(18, 9, 23)
    h1 = b.ustair(33, -5, 0, 4.4, 12, 24, 9, 4.6)
    b.part('C')
    b.flat(-40, -16, -18, 16, 12, 1.4, gaps=[('E', 0, 60)]), b.rail((-39.5, -15.5, 13.4), (-18, -15.5, 13.4), False), b.loot('AmmoBox', -36, -10, 12, 20), b.put('RoundTable', -28, 6, 12)
    b.slab(-18, -16, hx[0], 16, 24, 'Felt'), b.slab(hx[0], -16, hx[1], hx[2], 24, 'Felt'), b.slab(hx[0], hx[3], hx[1], 16, 24, 'Felt'), b.slab(hx[1], -12, 42.6, 12, 24, 'Felt')
    b.rail((-17.6, -15.6, 24), (32, -15.6, 24), m='Rust:white'), b.rail((-17.6, 15.6, 24), (32, 15.6, 24), m='Rust:white'), b.rail((-17.6, -15.6, 24), (-17.6, 15.6, 24), m='Rust:white'), ringrail(b, 32, 0, 15.6, 24, lambda u, v: u < 32, 32, 'Rust:white')
    b.rail((hx[0], hx[2], 24), (hx[0], hx[3], 24)), b.rail((hx[1], hx[2], 24), (hx[1], hx[3], 24)), b.rail((hx[0], hx[3], 24), (hx[1], hx[3], 24))
    b.loot('Crate', -12, 8, 24, 10), b.put('ACUnit', 10, 4, 24.3), b.p.tube('Rust:steel', [(20, 8, 24), (20, 8, 44)], .25, 6)
    b.sign('x', -16, -1, -14, 9.7, 'WATER WORKS', 20, 1.8, 'Rust:teal', 'Rust:white')
    return b


def ChlorineStore():
    """gas store: low thick house with a double wall, cages of yellow bottles, wash room, loading crane outside"""
    b = Arch('ChlorineStore', 136, 'Rust:yellow', 'plain', 'Concrete', 'Tiles:grey')
    p, X, Y = b.p, 27, 15
    b.ground(-X, -Y, X, Y, 'Asphalt', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 12, [('door', -21), ('gate', -5, 12, 0, 9.6, dict(up=8)), ('slit', 9), ('slit', 19)], [('slit', -18), ('gate', 2, 10, 0, 9.6, dict(up=6)), ('slit', 18)], [('slit', 3)], [('door', 6)])
    b.wall('y', -15, -14, 14, 0, 12, [('door', -8), ('door', 8)]), b.wall('y', 7, -14, 14, 0, 12, [('gap', 0, 7)]), b.cage(-14.6, 1, 6.6, 1, 0, 9, (8, 5))
    for x, y in [(x, y) for x in (-12, -10, -8) for y in (11, 13)] + [(x, -12.6) for x in (10, 12, 14, 16, 18)] + [(24.6, y) for y in (-10, -8, -6)]:
        with p.at(x, y, 0):
            p.lathe('Rust:yellow', [(.85, 0), (.85, 5), (.5, 5.7), (.25, 6), (.25, 6.5), (0, 6.5)], 10), p.lathe('Rust:dark', [(.87, 3), (.87, 3.5)], 10)
        p.solid(x - .8, y - .8, 0, x + .8, y + .8, 6)
    b.put('Lockers', -21, 12.6), b.put('Basin', -25.4, 6, 0, 90), b.put('BarrelRad', 0, 12, 0), b.put('Drums', 4, -12), b.put('WorkBench', 20, 12.6)
    b.loot('MedCabinet', -26, -6, 0, 90), b.loot('Wardrobe', -16.4, -2 + 2, 0, -90), b.loot('Corpse', -2, -6, 0, 50), b.loot('Crate', 4.6, 9, 0, 90), b.loot('Safe', 10, 12.6, 0, 0), b.loot('Toolbox', 20, -4, 0, 20), b.loot('AmmoBox', -6, 12.6, 0, 0), b.loot('Corpse', 17, 4, 0, 100)
    for x, y, l in ((-21, 0, 1), (-4, -7, 1), (-4, 8, 0), (17, 0, 1)):
        b.lamp(x, y, 11, l)
    p = b.part('B')
    e = b.fire(-X, -8, 12, -1, 0, 1)
    b.flat(-X, -Y, X, Y, 12, 2, gaps=[('W', e, 4)]), b.loot('AmmoBox', 20, 8, 12, 30), b.put('ACUnit', -8, 4, 12.4), b.put('Sandbags', 8, -12, 12)
    for x in (-13, 3):                                       # loading crane on rails before the gate
        for y in (-Y - 14, -Y - 1):
            p.box('Rust:yellow', x - .5, y - .5, -.6, x + .5, y + .5, 17, '', True)
        beam(p, 'Rust:yellow', (x, -Y - 16, 17), (x, -Y, 17), .6)
    beam(p, 'Rust:yellow', (-14, -Y - 9, 18), (4, -Y - 9, 18), .7), p.box('Rust:dark', -6, -Y - 10.4, 16.4, -3, -Y - 7.6, 18), p.tube('Rust:dark', [(-4.5, -Y - 9, 16.4), (-4.5, -Y - 9, 8)], .12, 4)
    with p.at(-4.5, -Y - 9, 7, 0, roll=90):
        p.lathe('Rust:yellow', [(0, -3), (1, -2.6), (1, 2.6), (0, 3)], 12)
    b.keep.append((-14, -Y - 15, 4, -Y))
    b.sign('x', -Y, -1, 14, 10.3, 'CHLORINE - DANGER', 21, 1.8, 'Rust:yellow', 'Rust:dark')
    return b


def CaretakerHouse():
    """caretaker's log house with a porch, tiled stove and cellar hole under the kitchen floor"""
    b = Arch('CaretakerHouse', 137, 'Stucco:blue', '', 'Wood:bark', 'Wood:old')
    b.g = .6
    p, X, Y = b.p, 19, 14
    pit_floor(b, -X, -Y, X, Y, [(5, 16, 4, 11)], 'Parquet', wall='Stone')
    b.shell(-X, -Y, X, Y, 0, 11, [('win', -12), ('door', -2), ('win', 10)], [('win', -12), ('door', 1)], [('win', -4)], [('win', -6), ('door', 0)])
    for z in np.arange(.2, 10.4, 1.3):                       # round logs at the corners
        for x in (-X, X):
            for y in (-Y, Y):
                p.box('Wood:bark', x - 1, y - .5, z, x + 1, y + .5, z + 1, ''), p.box('Wood:bark', x - .5, y - 1, z, x + .5, y + 1, z + 1, '')
    b.flight(11.6, 7.5, 90, 5.6, -4.2, 0, 6.5, 'Wood:old', '')
    b.wall('y', -6, -13, 13, 0, 11, [('gap', -3, 5)]), b.wall('x', 1.6, -6, 18, 0, 11, [('gap', 0, 5), ('hatch', 11, 7)])
    b.put('Bed', -15, 9, 0, 0), b.put('Bed', -10, 9, 0, 0), b.put('Television', -14, -11, 0, 180), b.put('Table', 9, -6), b.put('Stove', 15, -11.6, 0, 180)
    b.loot('Wardrobe', -17.6, 1.6, 0, 90), b.loot('Corpse', 2, -6, 0, 40), b.loot('Toolbox', 8, 5.4, -4.2, 0), b.loot('Safe', 6.4, 9, -4.2, 90), b.loot('Crate', -4, 11.6, 0, 0), b.loot('AmmoBox', -16, -6, 0, 90)
    b.lamp(-12, 0, 10), b.lamp(7, -6, 10), b.lamp(6, 8, 10, False)
    p = b.part('B')
    b.slab(-X, -Y, X, Y, 11, 'Wood:old'), b.gable(-X, -Y, X, Y, 11, 11, 'y', 'Rust:teal', 2, skin='Wood:brown')
    p.box('Wood:old', -9, -Y - 7, -1, 5, -Y, 0, '', True), p.poly('Rust:teal', [(-10, -Y - 8, 8.6), (6, -Y - 8, 8.6), (6, -Y, 11), (-10, -Y, 11)], (0, -2.4, 8)), p.poly('Wood:old', [(-10, -Y - 8, 8.4), (6, -Y - 8, 8.4), (6, -Y, 10.8), (-10, -Y, 10.8)], (0, 2.4, -8)), p.solid(-10, -Y - 8, 8.6, 6, -Y, 10.6)
    for x in (-8.6, 4.6):
        p.box('Stucco:blue', x - .3, -Y - 6.8, 0, x + .3, -Y - 6.2, 8.8, '', True)
    b.rail((-8.8, -Y - 6.6, 0), (-4.6, -Y - 6.6, 0), m='Stucco:blue'), b.rail((.8, -Y - 6.6, 0), (4.8, -Y - 6.6, 0), m='Stucco:blue'), b.foot.append((-9, -Y - 7, 5, -Y))
    p.box('Brick:red', 11, -9, 13, 14, -6, 25, 'z')
    return b


def PipeShop():
    """pipe shop: open steel frame with a crane, racks of pipes as cover, office container on top of a store"""
    b = Arch('PipeShop', 138, 'Rust:steel', 'plain', 'Rust:teal', 'Panel:pale')
    p, X, Y = b.p, 34, 19
    b.ground(-X, -Y, X, Y, 'Asphalt', 'Concrete')
    b.wall('x', Y - .5, -X, X, 0, 9, [('hole', -20, 10, 0, 8), ('door', 0)], 1, skin='Brick:sand', inn='Brick:white'), b.wall('y', -X + .5, -Y, Y, 0, 9, [('hole', -4, 10, 0, 8)], -1, skin='Brick:sand', inn='Brick:white')
    for x in np.linspace(-X + 1, X - 1, 6):
        for y, h in ((-Y + 1, 20), (Y - 1, 22.7)):           # the back is higher, so that rain runs off the roof
            p.box('Rust:teal', x - .5, y - .5, 0, x + .5, y + .5, h, '', True)
    for y, h in ((-Y + 1, 20.35), (Y - 1, 23.05)):
        beam(p, 'Rust:teal', (-X, y, h), (X, y, h), .6)
    beam(p, 'Rust:teal', (-X, Y - 1, 18.6), (X, Y - 1, 18.6), .4)
    b.shell(12, 2, 33, 18, 0, 10, [('door', 17), ('hatch', 27, 8)], (), [('gap', 12, 5)], ()), b.slab(12, 2, 33, 18, 10, 'Parquet', 'Concrete')
    for k, (x, y) in enumerate(((-18, -12), (-18, 8), (4, -12))):     # racks with pipes
        for i in range(5 - k % 2):
            for j in range(2 + k % 2):
                with p.at(x - 9, y - 3.2 + 1.9 * i, .9 + 1.8 * j, 0, roll=90):
                    p.lathe(('Rust:rust', 'Rust:steel', 'Rust:zinc')[k], [(.62, 0), (.9, 0), (.9, 18), (.62, 18), (.62, 0)], 10)
        h = 2 * (2 + k % 2)
        p.solid(x - 9, y - 4.2, 0, x + 9, y + 4.2 - 1.9 * (k % 2), h)
        for u in (-9.3, 9.3):
            for v in (-4.4, 5 - 1.9 * (k % 2)):
                p.box('Rust:yellow', x + u - .2, y + v - .2, 0, x + u + .2, y + v + .2, h + 1.4, '', True)
    b.put('WorkBench', 27, 16, 0, 0), b.put('Drums', 30, -14), b.loot('Toolbox', 20, 16, 0, 0), b.loot('Safe', 31, 12, 0, -90), b.loot('Crate', 30, 5, 0, 0), b.loot('Corpse', -30, -14, 0, 60), b.loot('Corpse', 4, -2, 0, 20), b.loot('Crate', -30, 14, 0, 0), b.loot('Wardrobe', 9.4, 16.8, 0, 0)
    b.lamp(22, 10, 9), b.lamp(-10, 0, 20, True, 3, .6)
    b.flight(1.6, 5, -90, 3.6, 0, 10, 10.4, 'Rust:steel')
    p = b.part('B')
    b.rail((12.2, 2.2, 10), (33, 2.2, 10)), b.rail((12.2, 7.4, 10), (12.2, 18, 10)), b.shell(20, 7, 33, 18, 10, 8.6, [('door', 24), ('win', 30, 4, 3, 7)], (), [('win', 12, 5, 3, 7)], [('win', 12, 5, 3, 7)], skin='Panel:yellow'), b.put('Desk', 27, 15, 10, 0), b.loot('AmmoBox', 31, 11, 10, 90), b.loot('MedCabinet', 21, 15, 10, 90), b.loot('Toolbox', 15, 15, 10, 0), b.lamp(26, 12, 17.4)
    p = b.part('C')
    for i in range(6):                                       # tin roof, two sheets gone
        x0, x1 = -X + 11.33 * i, -X + 11.33 * (i + 1)
        if i != 2:
            p.poly('Rust:rust', [(x0, -Y - 1, 21), (x1, -Y - 1, 21), (x1, Y + 1, 24), (x0, Y + 1, 24)], (0, -3, 40)), p.poly('Rust:zinc', [(x0, -Y - 1, 20.8), (x1, -Y - 1, 20.8), (x1, Y + 1, 23.8), (x0, Y + 1, 23.8)], (0, 3, -40)), p.solid(x0, -Y - 1, 21, x1, Y + 1, 24)
    for i in range(7):                                       # rafters right under the sheets, purlins across the hole too
        x = np.clip(-X + 11.33 * i, -X + .4, X - .4)
        beam(p, 'Rust:teal', (x, -Y - .6, 20.42), (x, Y + .6, 23.37), .4)
    for y in (-8, 8):
        beam(p, 'Rust:steel', (-X, y, 20.5 + .075 * (y + 20)), (X, y, 20.5 + .075 * (y + 20)), .3)
    beam(p, 'Rust:yellow', (-6, -Y + 1, 18.6), (-6, Y - 1, 18.6), .8), p.box('Rust:dark', -7.4, -3, 16.4, -4.6, 0, 18.4), p.tube('Rust:dark', [(-6, -1.5, 16.4), (-6, -1.5, 10)], .14, 4)
    b.sign('x', -Y + .6, -1, 0, 17.4, 'PIPES + FITTINGS', 30, 2.4, 'Rust:white', 'Rust:teal')
    return b


def AerationBasin():
    """great open basin, drained: climb down by stairs, catwalks cross it, pipes on the floor give cover"""
    b = Arch('AerationBasin', 139, 'Rust:steel')
    b.g = .2
    p, X, Y, H = b.p, 35, 24, 7.
    for x0, x1, y0, y1 in ((-X, X, -Y, -Y + 4), (-X, X, Y - 4, Y), (-X, -X + 4, -Y + 4, Y - 4), (X - 4, X, -Y + 4, Y - 4)):     # broad walls one can walk on
        p.box('Concrete', x0, y0, -.8, x1, y1, H, '', True)
    for g, a in ((-1, -Y), (1, Y)):                          # doorway through each long wall would flood it: stairs over the wall instead
        b.flight(g * 20, g * (Y + 9), 0 if g < 0 else 180, 5, -.1, H, 9, 'Concrete'), b.flight(g * -20, g * (Y - 13.4), 0 if g > 0 else 180, 5, 0, H, 9.4, 'Concrete')
    p.rect('Asphalt', -X + 4, -Y + 4, X - 4, Y - 4, 0), p.solid(-X + 4, -Y + 4, -.8, X - 4, Y - 4, 0), b.foot.append((-X, -Y, X, Y))
    for x in (-11, 11):                                      # catwalks across
        p.box('Rust:steel', x - 2.4, -Y + 4, H - .9, x + 2.4, Y - 4, H, '', True), b.rail((x - 2.3, -Y + 4, H), (x - 2.3, Y - 4, H), m='Rust:yellow'), b.rail((x + 2.3, -Y + 4, H), (x + 2.3, Y - 4, H), m='Rust:yellow')
    p.box('Concrete', -1, -Y + 4, 0, 1, 2, H - 1, '', True), p.rect('Water', -X + 4.2, -Y + 4.2, -1, 2, .08)
    for y in (-14, -6, 8, 15):                               # air pipes
        for x0, x1 in ((-30, -16), (4, 28)):
            p.tube('Rust:rust', [(x0, y, .9), (x1, y, .9)], .7, 8), p.solid(x0, y - .7, 0, x1, y + .7, 1.6)
    for x0, x1, y0, y1 in ((-X, 17, -Y + .1, 0), (23, X, -Y + .1, 0), (-X, -23, Y - .1, 0), (-17, X, Y - .1, 0)):
        b.rail((x0, y0, H), (x1, y0, H), m='Rust:yellow')
    for q in (-1, 1):
        b.rail((q * (X - .1), -Y, H), (q * (X - .1), Y, H), m='Rust:yellow')
    b.loot('Crate', -27, 12, 0, 20), b.loot('Corpse', 8, 11, 0, 70), b.loot('AmmoBox', 26, -18, 0, 0), b.loot('Toolbox', 32.6, 10, H, 90), b.loot('Safe', -6, -17.6, 0, 180), b.loot('Corpse', 24, 2, 0, 20)
    return b


def PipeCamp():
    """camp in leftover concrete pipes: walk through them, tunnels above ground, people have moved in"""
    b = Arch('PipeCamp', 140)
    b.g = .1
    for i, (x, y, r, L) in enumerate(((-28, 16, 10, 26), (8, 20, 95, 22), (30, 2, 40, 28), (-10, -14, -20, 30), (-38, -14, 70, 20), (16, -24, 4, 24))):
        p = b.part('P%d' % i) if i in (0, 3) else b.p
        with p.at(x, y, 5, r):
            n, R, Q = 16, 6, 5.2
            for k in range(n):
                t0, t1 = TAU * k / n, TAU * (k + 1) / n
                c, d = math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2)
                for a, g in ((R, 1), (Q, -1)):
                    p.poly('Concrete', [(-L / 2, a * math.cos(t0), a * math.sin(t0)), (L / 2, a * math.cos(t0), a * math.sin(t0)), (L / 2, a * math.cos(t1), a * math.sin(t1)), (-L / 2, a * math.cos(t1), a * math.sin(t1))], (0, g * c, g * d))
                for s in (-1, 1):
                    p.poly('Concrete', [(s * L / 2, a * math.cos(t), a * math.sin(t)) for a, t in ((Q, t0), (R, t0), (R, t1), (Q, t1))], (s, 0, 0))
            p.box('Wood:old', -L / 2, -3, -5.3, L / 2, 3, -4.6, 'Z')
        a = math.radians(r)
        m = round(L / 1.5)
        for k in range(m):                                   # collision in small pieces, because the pipes lie askew
            u = -L / 2 + L * (k + .5) / m
            for v in (-5.2, 5.2):
                q = (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
                p.solid(q[0] - .9, q[1] - .9, 0, q[0] + .9, q[1] + .9, 9)
            for v in (-3.6, 0, 3.6):
                q = (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
                p.solid(q[0] - 1.9, q[1] - 1.9, 9.6, q[0] + 1.9, q[1] + 1.9, 10.8)
            p.solid(x + u * math.cos(a) - 1.4, y + u * math.sin(a) - 1.4, -.6, x + u * math.cos(a) + 1.4, y + u * math.sin(a) + 1.4, .4)
        b.keep.append((x - 10, y - 10, x + 10, y + 10))
    for t, x, y, r in (('Crate', -28, 16, 10), ('Corpse', 8, 20, 95), ('AmmoBox', 30, 2, 40), ('Safe', -10, -14, 70), ('Toolbox', -38, -14, 70), ('Corpse', 16, -24, 4)):
        b.loot(t, x, y, .4, r)
    b.put('Campfire', 6, 0), b.put('Bench', 0, 4, 0, 30), b.put('Bench', 12, -5, 0, 200), b.put('ClothesLine', -14, 2, 0, 10), b.put('TirePile', 34, 24), b.put('Barrow', -24, 0, 0, 40), b.loot('Crate', 12, 5, 0, 30)
    b.keep.append((-46, -30, 42, 30))
    return b
