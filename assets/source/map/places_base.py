"""Buildings of the Military Camp: every function draws one of a kind. Front to -y, see arch.py."""
import math
import numpy as np
from arch import Arch, TAU
from works import beam
from props import prop
from places_works import pit_floor


@prop
def Jet(p, rng):
    """swept wing fighter on its wheels, nose to -y, 42 long, 30 wide"""
    P = [(0, 0), (.7, .5), (1.9, 3), (2.4, 10), (2.5, 24), (2.1, 34), (1.7, 40), (1.3, 40.6), (1.2, 38), (0, 38)]
    with p.at(0, -21, 5.6, 0, tilt=-90):
        p.lathe('Rust:zinc', P, 16)
    p.solid(-2.3, -19, 3.4, 2.3, 19, 7.8)
    for s in (-1, 1):
        W = [(s * 2, -5), (s * 15, 8), (s * 15, 12.6), (s * 2, 8)]
        T = [(s * 1.4, 11), (s * 6.4, 17), (s * 6.4, 20), (s * 1.4, 17.4)]
        for Q, z, t in ((W, 5.2, .3), (T, 6.6, .2)):
            for g in (-1, 1):
                p.poly('Rust:zinc', [(x, y, z + g * t) for x, y in Q], (0, 0, g))
            for (a, b), (c, d) in zip(Q, Q[1:] + Q[:1]):
                p.poly('Rust:zinc', [(a, b, z - t), (c, d, z - t), (c, d, z + t), (a, b, z + t)], (d - b, a - c, 0) if s > 0 else (b - d, c - a, 0))
        p.solid(min(s * 2, s * 15), -1, 4.8, max(s * 2, s * 15), 11, 5.6)
        for g in (-1, 1):                                    # star on the wing
            p.poly('Rust:wine', [(s * 9 + 1.5 * (1 if k % 2 == 0 else .42) * math.sin(TAU * k / 10), 6.4 - 1.5 * (1 if k % 2 == 0 else .42) * math.cos(TAU * k / 10), 5.2 + g * .34) for k in range(10)], (0, 0, g))
        beam(p, 'Rust:steel', (s * 3.6, 4, 5), (s * 4, 4, 1.2), .2), p.solid(min(s * 3.4, s * 4.6), 3, 0, max(s * 3.4, s * 4.6), 5, 5)
        with p.at(s * 4, 4, 1.2, 0, roll=90):
            p.lathe('Rust:dark', [(0, -.4), (1.2, -.4), (1.2, .4), (0, .4)], 12)
        for g in (-1, 1):                                    # tail fin
            p.poly('Rust:zinc', [(g * .2, 10, 7.6), (g * .2, 19, 7.6), (g * .2, 21, 14.6), (g * .2, 17.6, 14.6)], (g, 0, 0)) if s > 0 else None
        with p.at(s * 8, 0, 4, 0, tilt=-90):
            p.lathe('Rust:white', [(0, 0), (.4, 1.4), (.45, 7), (0, 7.4)], 8)
    p.poly('Rust:zinc', [(-.2, 10, 7.6), (.2, 10, 7.6), (.2, 17.6, 14.6), (-.2, 17.6, 14.6)], (0, -1, 1)), p.box('Rust:zinc', -.2, 17.6, 14.4, .2, 21, 14.6)
    with p.at(0, -9, 7.4, 0, tilt=-90):
        p.lathe('Glass', [(0, 0), (1, 1.6), (1.3, 4), (1, 7), (0, 8.4)], 12)
    beam(p, 'Rust:steel', (0, -13, 4), (0, -13, 1), .18)
    with p.at(0, -13, .9, 0, roll=90):
        p.lathe('Rust:dark', [(0, -.3), (.9, -.3), (.9, .3), (0, .3)], 10)


def ringrail(b, x, y, r, z, skip=lambda u, v: False, n=32, m='Rust:dark'):
    """railing round a round floor"""
    p = b.p
    P = [(x + r * math.cos(TAU * i / n), y + r * math.sin(TAU * i / n)) for i in range(n + 1)]
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        if skip((x0 + x1) / 2, (y0 + y1) / 2):
            continue
        for h in (1.2, 2.2, 3.2):
            p.tube(m, [(x0, y0, z + h), (x1, y1, z + h)], .09, 4, False)
        p.tube(m, [(x0, y0, z), (x0, y0, z + 3.2)], .12, 4)
        for j in range(3):
            u, v = x0 + (x1 - x0) * (j + .5) / 3, y0 + (y1 - y0) * (j + .5) / 3
            p.solid(u - .5, v - .5, z, u + .5, v + .5, z + 3.2)


def Headquarters():
    """staff building: portico of eight pillars, hall with the great stairs, war room with the map table, two long wings, commander on top with a way out over both roofs"""
    b = Arch('Headquarters', 111, 'Wood:brown', 'stone1', 'Stucco:olive', 'Stucco:cream')
    p, X, Y = b.p, 75, 22
    b.ground(-X, -Y, X, Y, 'Tiles:sand', 'Stone'), b.ground(-32, -33, 32, -Y, 'Stone', 'Stone')
    W = [-66, -54, -42]
    E = [42, 54, 66]
    b.shell(-X, -Y, X, Y, 0, 13, [('tall', x) for x in W + E] + [('dbl', -14, 8, 0, 10), ('dbl', 0, 8, 0, 10), ('dbl', 14, 8, 0, 10)], [('tall', x) for x in W + E] + [('door', -19), ('door', 19)], [('door', 0)], [('door', 0)])
    for q in (-1, 1):
        L = lambda *o: [(k, q * u, *r) for k, u, *r in o]
        a, c = sorted((q * 24, q * 74))
        b.wall('x', -4, a, c, 0, 13, L(('door', 30), ('door', 48), ('door', 68))), b.wall('x', 4, a, c, 0, 13, L(('gap', 33, 6), ('door', 50), ('door', 70)))
        b.wall('y', q * 24, -21, 21, 0, 13, [('gap', 0, 7), ('door', -14)]), b.wall('y', q * 40, -21, -4, 0, 13, [('door', -8)]), b.wall('y', q * 58, -21, -4, 0, 13, [('door', -8)]), b.wall('y', q * 42, 4, 21, 0, 13), b.wall('y', q * 60, 4, 21, 0, 13, [('door', 9)])
    h0 = b.ustair(0, 4.4, 0, 5.4, 0, 13, 10, 6, 'Stone')
    hw, he = b.ustair(-33, 7.6, 0, 3.6, 0, 13, 8.4, 4), b.ustair(33, 7.6, 0, 3.6, 0, 13, 8.4, 4)
    for x in (-17, 17):
        for y in (-12, 2):
            b.column(x, y, 0, 12, 1, 'Stone')
    b.counter(-21, -2, -13, -.6), b.put('SeatRow', 20, -7, 0, 90), b.put('PlantPot', -20, -18), b.put('PlantPot', 20, -18), b.loot('Corpse', 6, -8, 0, 40), b.loot('Crate', 11, 19, 0, 0)
    for x, y, r in ((-49, -13, 180), (-66, -14, 180), (50, -13, 180), (66, -14, 180), (-51, 14, 0), (68, 15, 0)):
        b.put('Desk', x, y, 0, r), b.put('Files', x + 5.6, y - 5.6 if r else y + 5, 0, r)
    b.put('WeaponRack', -30, -19.8, 0, 180), b.put('Lockers', -35, -19.6, 0, 180), b.put('Table', 32, -14), b.put('Television', 27, -19, 0, 180), b.put('StoreShelf', 48, 19.6), b.put('StoreShelf', 55, 19.6), b.put('Sofa', -68, 18, 0, 0), b.put('Sink', 46, 5.4, 0, 180)
    b.loot('AmmoBox', -27, -8, 0, 0), b.loot('Safe', -42, -19, 0, 180), b.loot('Wardrobe', -73, -8, 0, 90), b.loot('Toolbox', 46, 12, 0, 20), b.loot('Corpse', 52, 9, 0, 80), b.loot('MedCabinet', 74, 8, 0, -90), b.loot('Crate', -47, 18, 0, 0), b.loot('Safe', 72, -18, 0, 180), b.loot('Corpse', -62, 0, 0, 90)
    for x, y, l in ((-10, -12, 1), (10, -12, 1), (-49, 0, 1), (49, 0, 0), (-49, -13, 0), (66, -13, 1), (-51, 12, 1), (50, 12, 0), (30, -12, 1), (-31, -12, 0)):
        b.lamp(x, y, 12, l)
    p = b.part('P')                                          # portico
    for i in range(8):
        x = -28 + 8 * i
        p.box('Stone', x - 1.5, -31.5, 0, x + 1.5, -28.5, 1.4, 'z', True), p.box('Stone', x - 1.1, -31.1, 1.4, x + 1.1, -28.9, 23.6, '', True), p.box('Stone', x - 1.5, -31.5, 23.6, x + 1.5, -28.5, 25, 'zZ')
    p.box('Stone', -31.5, -32.4, 25, 31.5, -21.6, 29, '', True), p.box('Stone', -32.5, -33.4, 29, 32.5, -21.6, 30, '', True)
    b.sign('x', -32.4, -1, 0, 26.1, 'HEADQUARTERS', 34, 1.9, 'Stone', 'Rust:dark')
    p = b.part('B')
    b.slab(-X, -Y, X, Y, 13, 'Parquet', holes=[h0, hw, he])
    b.shell(-X, -Y, X, Y, 13, 12, [('win', x) for x in W + E + [-24, -12, 0, 12, 24]], [('win', x) for x in W + E + [-14, 14]], [('win', 0)], [('win', 0)])
    for q in (-1, 1):
        L = lambda *o: [(k, q * u, *r) for k, u, *r in o]
        a, c = sorted((q * 24, q * 74))
        b.wall('x', -4, a, c, 13, 12, L(('door', 32), ('door', 52), ('gap', 68, 6))), b.wall('x', 4, a, c, 13, 12, L(('gap', 33, 6), ('door', 48), ('door', 66)))
        b.wall('y', q * 24, -21, 21, 13, 12, [('gap', 0, 7), ('door', -14)]), b.wall('y', q * 44, -21, -4, 13, 12, [('door', -15)]), b.wall('y', q * 60, -21, -4, 13, 12), b.wall('y', q * 42, 4, 21, 13, 12), b.wall('y', q * 57, 4, 21, 13, 12, [('door', 14)])
    p.box('Wood:brown', -9, -15, 13, 9, -7, 16.2, '', True), p.rect('Felt', -8.6, -14.6, 8.6, -7.4, 16.24)     # map table with little flags
    for i in range(11):
        u, v = b.rng.uniform(-8, 8), b.rng.uniform(-14, -8)
        p.box('Rust:wine' if i % 2 else 'Stucco:blue', u - .5, v - .35, 16.24, u + .5, v + .35, 16.7)
    for x, y, r in ((-5, -5, 180), (5, -5, 180), (-5, -17, 0), (5, -17, 0), (-11, -11, 90), (11, -11, -90)):
        b.put('Chair', x, y, 13, r)
    b.put('Blackboard', 18, -19.6, 13, 180)
    for x, y, r in ((-34, -14, 180), (-52, -14, 180), (34, -14, 180), (53, -14, 180), (-50, 15, 0), (50, 15, 0)):
        b.put('Desk', x, y, 13, r)
    b.put('Bed', -70, 17, 13, 0), b.put('Bed', -63, 17, 13, 0), b.put('Sofa', 66, -18, 13, 180), b.put('Files', 72, 10, 13, -90), b.put('Files', -46, -19.6, 13, 180)
    b.loot('Safe', -21, -19, 13, 180), b.loot('AmmoBox', 21, -8, 13, 90), b.loot('Corpse', -14, -3, 13, 20), b.loot('Safe', 62.6, -18, 13, 180), b.loot('Wardrobe', -72.8, 8, 13, 90), b.loot('MedCabinet', -74, -12, 13, 90), b.loot('Crate', 70, 18, 13, 0), b.loot('Toolbox', 45, 8, 13, 0), b.loot('Corpse', 60, 0, 13, 70)
    for x, y, l in ((0, -12, 1), (-49, 0, 0), (49, 0, 1), (-52, -12, 1), (52, -12, 0), (-64, 12, 1), (64, 12, 0), (34, -12, 1)):
        b.lamp(x, y, 24, l)
    h1 = b.ustair(0, 4.4, 0, 5.4, 13, 25, 10, 6, 'Stone')
    b.part('C')
    b.flat(-X, -Y, -30, Y, 25, 2.4, gaps=[('E', 0, 60)]), b.flat(30, -Y, X, Y, 25, 2.4, gaps=[('W', 0, 60)])
    b.slab(-30, -Y, 30, Y, 25, 'Parquet', holes=[h1]), b.shell(-30, -Y, 30, Y, 25, 12, [('win', x) for x in (-24, -12, 0, 12, 24)], [('win', -14), ('win', 14)], [('door', 0), ('win', -14)], [('door', 0), ('win', -14)])
    b.wall('y', -12, -21, 21, 25, 12, [('door', -6), ('gap', 8, 6)]), b.wall('y', 12, -21, 21, 25, 12, [('door', -6), ('gap', 8, 6)]), None
    b.put('Desk', -21, -14, 25, 180), b.put('Sofa', -27, 8, 25, 90), b.put('PlantPot', -15, -19, 25), b.loot('Safe', -27.4, -18.6, 25, 90), b.loot('Wardrobe', -20, 19.4, 25, 0), b.put('Desk', 20, -14, 25, 180), b.put('WeaponRack', 20, 19.6, 25), b.loot('AmmoBox', 26, 17, 25, 0), b.loot('Corpse', 18, 2, 25, 50), b.put('MessTable', 0, -12, 25, 0), b.loot('Toolbox', 8, -19, 25, 180)
    for x, y, l in ((-21, -4, 1), (0, -10, 0), (21, -4, 1)):
        b.lamp(x, y, 36, l)
    b.put('Sandbags', -60, -18, 25), b.put('Sandbags', 60, -18, 25), b.loot('AmmoBox', -64, -17, 25, 0), b.loot('Crate', 50, 12, 25, 30), b.put('ACUnit', -44, 10, 25.4)
    p = b.part('D')
    b.flat(-30, -Y, 30, Y, 37, 3), b.cornice(-30, -Y, 30, Y, 37)
    p.tube('Rust:steel', [(0, 0, 37), (0, 0, 66)], .35, 6)
    p.poly('Rust:wine', [(0, .1, 56), (11, 1, 56.6), (10.4, .4, 60), (11, 1, 64), (0, .1, 64)], (0, 1, 0)), p.poly('Rust:wine', [(0, 0, 56), (11, .9, 56.6), (10.4, .3, 60), (11, .9, 64), (0, 0, 64)], (0, -1, 0))
    return b


def SoldiersClub():
    """mess hall with a stage and cinema screen; the kitchen side has club rooms above that look down into the hall"""
    b = Arch('SoldiersClub', 112, 'Rust:teal', 'plain', 'Brick:sand', 'Stucco:rose')
    p, X, Y = b.p, 41, 25
    b.ground(-X, -Y, X, Y, 'Parquet', 'Concrete')
    b.wall('x', -Y + .5, -X, 12, 0, 22, [('glass', -31, 9, .6, 16), ('glass', -19, 9, .6, 16), ('dbl', -7, 8, 0, 10), ('glass', 5, 9, .6, 16)], -1), b.wall('x', Y - .5, -X, 12, 0, 22, [('door', -36), ('steel', -20, 12, 8, 17), ('steel', -3, 12, 8, 17)], 1), b.wall('y', -X + .5, -Y, Y, 0, 22, [('door', -14)], -1)
    b.wall('y', 12, -24.4, 24.4, 0, 12, [('gap', -18, 6), ('hatch', -4, 12), ('gap', 12, 6)]), b.wall('y', 12, -24.4, 24.4, 12, 10, [('hole', -12, 12, 2.6, 8), ('hole', 12, 12, 2.6, 8)], skin='Stucco:rose')
    b.shell(12, -Y, X, Y, 0, 12, [('door', 18), ('win', 32)], [('win', 24), ('gate', 34, 10, 0, 9, dict(up=7))], (), [('win', -14), ('door', 0), ('win', 14)])
    p.box('Wood:brown', -39.6, -6, 0, -28, 20, 2.6, '', True), b.flight(-24.6, 2, 90, 5, 0, 2.6, 3.4, 'Wood:brown', ''), b.flight(-24.6, 15, 90, 5, 0, 2.6, 3.4, 'Wood:brown', '')
    p.box('Rust:white', -40, -3, 7, -39.4, 17, 18, ''), p.box('Rust:dark', -40, -4, 6, -39.5, 18, 7), p.box('Rust:dark', -40, -4, 18, -39.5, 18, 19)
    for y0, y1 in ((-6.4, -3), (17, 20.4)):                  # curtain
        for i in range(4):
            p.box('Stucco:rose', -38.4, y0 + .85 * i, 2.6, -37.8 + .3 * (i % 2), y0 + .85 * i + .8, 18.6)
    for x in (-18, -8, 2):
        for y in (-10, 1, 12):
            if (x, y) not in ((-18, 1), (2, 12)):
                b.put('MessTable', x, y, 0, 0)
    b.put('Piano', -32, -2, 2.6, 30), b.loot('Safe', -37, 9, 2.6, 90), b.loot('Corpse', -33, 12, 2.6, 60), b.loot('Corpse', -12, -18, 0, 20), b.loot('Crate', 8, 21, 0, 0), b.loot('AmmoBox', -22, 20, 0, 30)
    b.wall('x', 6, 12.4, 40, 0, 12, [('gap', 17, 6), ('door', 35)])
    b.put('Stove', 38.4, -19, 0, -90), b.put('Sink', 39, -7.4, 0, -90), b.put('Table', 26, -12, 0, 90), b.put('Table', 26, -2, 0, 90), b.put('Fridge', 27, 4.4), b.put('StoreShelf', 29, 7.6, 0, 180), b.loot('Crate', 38, 9, 0, -90), b.loot('Toolbox', 25, -22.6, 0, 180), b.loot('MedCabinet', 40, -11, 0, -90)
    h = b.ustair(20.4, 9, 0, 3.6, 0, 12, 8.2, 4)
    for x, y, l in ((26, -12, 1), (30, 14, 0)):
        b.lamp(x, y, 11, l)
    b.part('B')
    b.slab(12.4, -Y, X, Y, 12, 'Parquet', holes=[h])
    b.shell(12, -Y, X, Y, 12, 11, [('win', 20), ('win', 32)], [('win', 20), ('win', 33)], (), [('win', -14), ('door', 0), ('win', 14)])
    b.wall('x', -3, 20, 40, 12, 11, [('door', 24)])
    b.put('Billiard', 30, -13, 12, 0), b.put('Television', 38, -22, 12, 180), b.put('Sofa', 17, -21, 12, 180), b.put('BookTable', 34, 14, 12, 0), b.put('Bookcase', 30, 22.6, 12), b.loot('Safe', 38, 22, 12, 0), b.loot('Wardrobe', 35, -1.6, 12, 180), b.loot('Corpse', 17, 2, 12, 80), b.loot('Toolbox', 29, 8, 12, 20), b.lamp(28, -14, 22), b.lamp(30, 12, 22, False)
    b.p.box('Concrete', X, -2.6, 10.9, X + 5, 2.6, 12, '', True), b.ladder(X + 2.9, 2.6 + 12, 180, 0, 12), b.rail((X + 4.9, -2.6, 12), (X + 4.9, 2.6, 12)), b.rail((X, -2.5, 12), (X + 4.9, -2.5, 12))
    p = b.part('C')
    b.flat(-X, -Y, 12, Y, 22, 2), b.flat(12, -Y, X, Y, 23, 1.4), b.chandelier(-20, 2, 21, 4, 6), b.chandelier(-2, 2, 21, 4, 6, False)
    b.sign('x', -Y, -1, -14, 19, "SOLDIERS' CLUB", 36, 3, 'Rust:wine', 'Rust:yellow')
    return b


def Barracks():
    """long brick house: wash room, drying room and day room below, one great dormitory above with wooden galleries outside"""
    b = Arch('Barracks', 113, 'Wood:white', 'plain', 'Brick:red', 'Stucco:green')
    p, X, Y = b.p, 42, 14
    b.ground(-X, -Y, X, Y, 'Tiles:grey', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 12, [('win', -36), ('door', -26), ('win', -14), ('dbl', 0), ('win', 14), ('door', 26), ('win', 36)], [('win', -34, 6, 5, 9), ('win', -22, 6, 5, 9), ('door', -8), ('win', 10), ('door', 30)], [('door', 4)], [('win', 4)])
    b.wall('y', -18, -13, 13, 0, 12, [('door', -6)]), b.wall('y', 8, -13, 13, 0, 12, [('gap', -6, 6), ('door', 10)]), b.wall('x', 1, -41, -18, 0, 12, [('gap', -38, 5), ('door', -22)])
    h = b.ustair(-4, 0, 0, 3.8, 0, 12, 8.2, 4)
    for x in (-34, -29, -24):
        b.put('Sink', x, .2, 0, 0) if x != -24 else None
    b.put('Toilet', -35, 12), b.put('Toilet', -30, 12), b.put('Toilet', -25, 12), b.put('Lockers', -14, 12.4), b.put('Bench', -12, -4, 0, 90), b.put('Sofa', 20, -11, 0, 180), b.put('Television', 38, -11, 0, 180), b.put('RoundTable', 30, -2), b.put('Billiard', 18, 5, 0, 90), None
    b.loot('Wardrobe', -40, -8, 0, 90), b.loot('MedCabinet', -19, 8, 0, -90), b.loot('Crate', 39, 11, 0, 0), b.loot('Corpse', 13, -5, 0, 30), b.loot('Toolbox', 6, 12, 0, 0), b.loot('Corpse', -28, 6, 0, 80)
    for x, y, l in ((-30, -6, 1), (-28, 7, 0), (-10, -6, 1), (18, 0, 1), (34, 2, 0)):
        b.lamp(x, y, 11, l)
    p = b.part('B')
    b.slab(-X, -Y, X, Y, 12, 'Parquet', holes=[h])
    b.shell(-X, -Y, X, Y, 12, 11, [('win', -37), ('door', -28), ('win', -18), ('win', -8), ('win', 8), ('win', 18), ('door', 28), ('win', 37)], [('win', x) for x in (-36, -24, -10, 10, 24, 36)], [('win', 0)], [('win', 0)])
    b.wall('y', -16, -13, 13, 12, 11, [('gap', -4, 7)]), b.wall('y', 14, -13, 13, 12, 11, [('gap', -4, 7)]), b.wall('x', 4, 14, 41, 12, 11, [('door', 18), ('door', 36)])
    for x in (-38, -32, -26, -20):
        b.put('BunkBed', x, 9, 12, 0)
    for x in (-38, -22, 20, 36):
        b.put('BunkBed', x, -10, 12, 180)
    b.put('BunkBed', 9, 9, 12, 0), b.put('Lockers', 9, -12.4, 12, 180), b.put('Desk', 27, 9, 12, 0), b.put('Files', 34, 12.4, 12), None
    b.loot('Safe', 20, 11.6, 12, 0), b.loot('Wardrobe', -12, -12, 12, 180), b.loot('AmmoBox', 2, -11, 12, 0), b.loot('Corpse', -30, 0, 12, 90), b.loot('Toolbox', -34, -3, 12, 0), b.loot('Crate', 39.4, 11.4, 12, 0), b.loot('Corpse', 24, -2, 12, 20)
    for x, y, l in ((-30, 0, 1), (0, -6, 0), (28, -5, 1), (28, 8, 0)):
        b.lamp(x, y, 22, l)
    p = b.part('G')                                          # gallery along the front with stairs at both ends
    p.box('Wood:old', -X, -Y - 6, 10.9, X, -Y, 12, '', True), b.rail((-X, -Y - 5.9, 12), (X, -Y - 5.9, 12), True, 'Wood:brown')
    for x in np.linspace(-X + .8, X - .8, 8):
        p.box('Wood:brown', x - .35, -Y - 5.9, -.6, x + .35, -Y - 5.2, 20, '', True)
    for q in (-1, 1):
        b.flight(q * (X + 12), -Y - 3, 90 * q, 4.6, -.55, 12, 12, 'Wood:brown')
    p.poly('Rust:teal', [(-X - 1, -Y - 7, 20), (X + 1, -Y - 7, 20), (X + 1, -Y, 22.6), (-X - 1, -Y, 22.6)], (0, -2.6, 7)), p.poly('Wood:old', [(-X - 1, -Y - 7, 19.7), (X + 1, -Y - 7, 19.7), (X + 1, -Y, 22.3), (-X - 1, -Y, 22.3)], (0, 2.6, -7)), p.solid(-X, -Y - 6.6, 20, X, -Y, 22)
    b.keep.append((-X, -Y - 7, X, -Y))
    b.part('C'), b.slab(-X, -Y, X, Y, 23, 'Concrete', 'Wood:old'), b.gable(-X, -Y, X, Y, 23, 10, 'x', 'Rust:teal', 1.5, hip=7)
    b.p.box('Brick:red', -22, 3, 27, -18.6, 6.4, 38, 'z'), b.p.box('Brick:red', 24, 3, 27, 27.4, 6.4, 38, 'z')
    b.sign('x', -Y - 6, -1, 0, 9, 'BARRACKS', 15, 1.9, 'Rust:white', 'Rust:dark')
    return b


def Brig():
    """military prison: guards in front, two floors of cells round an open hall with a bridge, gun post on the roof"""
    b = Arch('Brig', 114, 'Rust:steel', 'plain', 'Concrete', 'Stucco:white')
    p, X = b.p, 23
    b.ground(-X, -34, X, 32, 'Tiles:grey', 'Concrete')
    b.shell(-X, -34, X, 32, 0, 12, [('bars', -14, 5), ('dbl', 0, 7), ('bars', 14, 5)], [('door', 0)], [('bars', -25, 5)] + [('bars', y, 3, 7, 9.6) for y in (-10, 2, 14, 26)], [('door', -25)] + [('bars', y, 3, 7, 9.6) for y in (-10, 2, 14, 26)])
    b.wall('x', -16, -22, 22, 0, 12, [('gap', 0, 6), ('hatch', 11, 8)]), b.wall('y', -7, -33, -16, 0, 12, [('door', -20)]), b.wall('y', 7, -33, -16, 0, 12, [('door', -29)])
    C = [-16, -4, 8, 20, 31.5]
    def cells(z, op):
        for q in (-1, 1):
            a, c = sorted((q * 11, q * 22))
            for y in C[1:-1]:
                b.wall('x', y, a, c, z, 12 if z == 0 else 11)
            for i, (y0, y1) in enumerate(zip(C, C[1:])):
                b.cage(q * 11, y0, q * 11, y1, z, 10.8 if z == 0 else 9.8, (3.4, 4.6))
                b.put('Bed', q * 19, y1 - 4.6, z, 0) if i != op[(q + 1) // 2] else None
                b.put('Toilet', q * 20.6, y0 + 2, z, -90 * q)
    cells(0, (1, 3)), cells(12, (2, 0))
    b.flight(0, -9.4, 0, 4, 0, 12, 13, 'Rust:steel')
    b.put('Desk', 15, -24, 0, 180), b.put('Files', 20.6, -30, 0, -90), b.put('Lockers', -20, -18.4, 0, 0), b.put('Bench', -13, -31, 0, 0)
    b.loot('Safe', 10, -31.6, 0, 180), b.loot('Wardrobe', -21, -24 - 6, 0, 90), b.loot('Corpse', 0, -24, 0, 40), b.loot('Corpse', -17, 3, 0, 20), b.loot('Crate', 18, 27, 0, 0), b.loot('Toolbox', 8, 29, 0, 0), b.loot('AmmoBox', -8, 29, 0, 0)
    h = None
    for x, y, l in ((0, -25, 1), (15, -25, 1), (-15, -25, 0), (0, 26, 1), (0, -12, 0)):
        b.lamp(x, y, 11, l)
    p = b.part('B')
    HO = [(-5.6, 5.6, -11, 3.6), (-5.6, 5.6, 12, 27)]
    b.slab(-X, -34, X, 32, 12, 'Tiles:grey', holes=HO), b.shell(-X, -34, X, 32, 12, 11, [('bars', -14, 5), ('win', 0, 6), ('bars', 14, 5)], [('bars', 0, 6)], [('bars', -25, 5)] + [('bars', y, 3, 6, 8.6) for y in (-10, 2, 14, 26)], [('door', -25)] + [('bars', y, 3, 6, 8.6) for y in (-10, 2, 14, 26)])
    b.wall('x', -16, -22, 22, 12, 11, [('gap', -8, 5), ('gap', 8, 5)]), b.wall('y', -6, -33, -16, 12, 11, [('door', -28)])
    for x0, x1, y0, y1 in HO:
        b.rail((x0, y0, 12), (x0, y1, 12)), b.rail((x1, y0, 12), (x1, y1, 12)), b.rail((x0, y0, 12), (x1, y0, 12))
    b.rail((-5.6, 27, 12), (5.6, 27, 12)), b.rail((-5.6, 12, 12), (5.6, 12, 12))
    b.put('Desk', -14, -24, 12, 180), b.put('Files', -20.6, -30, 12, 90), b.put('Sofa', 4, -31, 12, 180), None
    b.loot('Safe', -9, -31.6, 12, 180), b.loot('AmmoBox', 12, -31, 12, 0), b.loot('Corpse', -16, 13, 12, 70), b.loot('MedCabinet', 22, -20, 12, -90), b.loot('Crate', 17, -10, 12, 30), b.loot('Toolbox', 0, 29.6, 12, 0)
    for x, y, l in ((-14, -25, 0), (8, -25, 1), (0, 8, 1), (0, -14, 0)):
        b.lamp(x, y, 22, l)
    p = b.part('C')
    b.p.box('Rust:steel', X, -27.6, 10.9, X + 5, -22.4, 12, '', True), b.ladder(X + 2.9, -22.4 + 12, 180, 0, 12), b.rail((X + 4.9, -27.6, 12), (X + 4.9, -22.4, 12)), b.rail((X, -27.5, 12), (X + 4.9, -27.5, 12))
    e = b.fire(-X, 20, 23, -1, 0, -1)
    b.flat(-X, -34, X, 32, 23, 3, gaps=[('W', e, 4)], holes=[])
    for x, y, r in ((0, -30, 0), (18, 0, 90), (-18, 20, 90)):
        b.put('Sandbags', x, y, 23, r)
    b.loot('AmmoBox', 4, -26, 23, 20), b.loot('Crate', 12, 22, 23, 0)
    for q in (-1, 1):                                        # wire on the parapet
        b.put('BarbedWire', q * (X - .6), -14, 15.6, 90), b.put('BarbedWire', q * (X - .6), 16, 15.6, 90) if q > 0 else None
    b.sign('x', -34, -1, 0, 15.4 - 4.6, 'MILITARY PRISON', 24, 1.8, 'Rust:dark', 'Rust:white')
    return b


def Armoury():
    """arms store like a fort: thick walls with slits, two round gun turrets, racks behind bars, strong room with a vault door"""
    from places_town import vaultdoor
    b = Arch('Armoury', 115, 'Rust:steel', '', 'Stone', 'Concrete')
    p, X, Y = b.p, 30, 24
    b.ground(-X, -Y, X, Y, 'Asphalt', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 15, [('slit', -12), ('gate', 0, 11, 0, 10, dict(up=7)), ('slit', 12)], [('slit', -18), ('door', -4), ('slit', 12)], [('slit', -4), ('door', 12)], [('slit', -8), ('slit', 8)], th=1.)
    for x0, x1, y0, y1 in ((-X - 1.6, -X, -Y + 9, 9), (-X - 1.6, -X, 15, Y), (X, X + 1.6, -Y, 11)):      # sloping foot of the walls
        q = -1 if x0 < 0 else 1
        a, c = (x1, x0) if q < 0 else (x0, x1)
        p.poly('Stone', [(c, y0, -1), (c, y1, -1), (a, y1, 5), (a, y0, 5)], (q * 6, 0, 1.6)), p.solid(x0, y0, -1, x1, y1, 3)
        for y, g in ((y0, -1), (y1, 1)):
            p.poly('Stone', [(c, y, -1), (a, y, -1), (a, y, 5)], (0, g, 0))
    b.wall('y', -10, -23, 23, 0, 15, [('gap', -14, 7), ('door', 16)]), b.wall('y', 10, -23, 23, 0, 15, [('gap', -14, 7), ('gap', 15, 6)]), b.wall('x', 2, -10, 10, 0, 15, [('gap', 0, 7)]), b.wall('x', -4, 10.4, 29, 0, 15, [('hole', 20, 8.8, 0, 8.8)], skin='Concrete')
    vaultdoor(b, 20, -4, 0)
    b.counter(-29, -6, -14, -4.6), b.cage(-29, 1, -10.6, 1, 0, 9, (12, 5))
    for x in (-26, -20):
        b.put('WeaponRack', x, 21.8, 0, 0), b.put('WeaponRack', x, 2.4, 0, 180)
    for x, y in ((-24, 12),):
        b.put('StoreRack', x, y, 0, 0)
    b.put('WeaponRack', 14, 21.8), b.put('WeaponRack', 20, 21.8), b.put('StoreRack', 27, 6, 0, 90), b.put('Pallets', 0, 16, 0, 10), b.put('WorkBench', -18, -21.4, 0, 180), b.put('Desk', 20, -18, 0, 180), b.put('Lockers', 27.8, -10, 0, -90)
    b.loot('AmmoBox', -14, 20, 0, 0), b.loot('AmmoBox', -27.6, 8, 0, 90), b.loot('AmmoBox', 13, 3, 0, 20), b.loot('Safe', 27.4, 19, 0, -90), b.loot('Safe', 27.4, 12.6, 0, -90), b.loot('Crate', 6, 20, 0, 0), b.loot('Corpse', 2, -8, 0, 60), b.loot('Toolbox', -27, -14, 0, 90), b.loot('Wardrobe', 12.4, -9, 0, 90), b.loot('Corpse', -20, 9, 0, 100), b.loot('Crate', -4, 6, 0, 0)
    for x, y, l in ((0, -12, 1), (0, 12, 0), (-20, -12, 1), (-20, 10, 1), (20, -14, 0), (20, 8, 1)):
        b.lamp(x, y, 14, l)
    p = b.part('B')
    e = b.fire(X, 17, 15, 1, 0, -1)
    b.flat(-X, -Y, X, Y, 15, 3.6, gaps=[('E', e, 4)], cap='Stone')
    b.shell(-10, -6, 10, 10, 15, 11, [('door', 0)], [('slit', 0)], [('slit', 2)], [('door', 4)]), b.flat(-10, -6, 10, 10, 26, 2, cap='Stone')
    b.put('Desk', -5, 7, 15, 0), b.loot('AmmoBox', 7, 8, 15, 0), b.loot('Safe', -8, -3, 15, 90), b.lamp(0, 2, 25), b.loot('Corpse', 18, -14, 15, 20), b.loot('Crate', -20, 14, 15, 40), b.put('Sandbags', 0, -20, 15), b.put('Sandbags', -24, 0, 15, 90)
    p = b.part('C')                                          # turrets standing on the corners
    for cx, cy, gp in ((-X + 4, -Y + 4, (1, 2)), (X - 4, Y - 4, (9, 10))):
        b.drum(cx, cy, 8.6, 15, 11, 'Stone', 'Concrete', 16, gaps=gp, wins=(6, 9, 11, 14) if cx < 0 else (14, 1, 3, 6), top=8, sill=4.4)
        for i in range(16):                                  # cup under the turret, outside only
            t0, t1 = TAU * i / 16, TAU * (i + 1) / 16
            c, d = math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2)
            if (c if cx < 0 else -c) > .5 and (d if cy < 0 else -d) > .5:
                continue
            p.poly('Stone', [(cx + 5.6 * math.cos(t0), cy + 5.6 * math.sin(t0), 8), (cx + 5.6 * math.cos(t1), cy + 5.6 * math.sin(t1), 8), (cx + 8.6 * math.cos(t1), cy + 8.6 * math.sin(t1), 15), (cx + 8.6 * math.cos(t0), cy + 8.6 * math.sin(t0), 15)], (c, d, -.4))
        b.disc(cx, cy, 8.2, 15.03, 'Tiles:grey', 'Stone', n=16)
        for i in range(16):
            t0, t1 = TAU * i / 16, TAU * (i + 1) / 16
            p.poly('Rust:olive', [(cx + 9.6 * math.cos(t0), cy + 9.6 * math.sin(t0), 26), (cx + 9.6 * math.cos(t1), cy + 9.6 * math.sin(t1), 26), (cx, cy, 32)], (math.cos(t0), math.sin(t0), 1.4)), p.poly('Wood:old', [(cx + 9.6 * math.cos(t0), cy + 9.6 * math.sin(t0), 25.9), (cx + 9.6 * math.cos(t1), cy + 9.6 * math.sin(t1), 25.9), (cx, cy, 31)], (0, 0, -1))
        p.solid(cx - 7, cy - 7, 26, cx + 7, cy + 7, 29)
    b.loot('AmmoBox', -X + 2, -Y + 8.6, 15.05, 30), b.loot('AmmoBox', X - 2, Y - 8.4, 15.05, 30)
    b.sign('x', -Y, -1, 0, 11.4, 'ARMOURY', 16, 2.4, 'Rust:olive', 'Rust:white')
    return b


def FieldHospital():
    """two round tin huts with a cross corridor: ward on one side, operating room and medicine store on the other"""
    b = Arch('FieldHospital', 116, 'Rust:white', 'plain', 'Panel:mint', 'Stucco:white')
    p = b.p
    b.ground(-32, -26, -8, 26, 'Tiles:grey', 'Concrete'), b.ground(8, -26, 32, 26, 'Tiles:grey', 'Concrete'), b.ground(-8, -6, 8, 6, 'Tiles:grey', 'Concrete')
    for q in (-1, 1):
        a, c = sorted((q * 32, q * 8))
        b.shell(a, -26, c, 26, 0, 10, [('dbl', q * 20, 7)], [('door', q * 20)], [('win', -16), ('win', 0), ('win', 16)] if q < 0 else [('hole', 0, 7, 0, 8)], [('win', -16), ('win', 0), ('win', 16)] if q > 0 else [('hole', 0, 7, 0, 8)])
    b.wall('x', -5.5, -8, 8, 0, 10, [('win', 0)], -1), b.wall('x', 5.5, -8, 8, 0, 10, [('door', 0)], 1)
    for y in (-18, -10, 8, 16):
        for x, r in ((-28, 90), (-12, -90)):
            b.put('WardBed' if (y + x) % 3 else 'Cot', x, y, 0, r)
    b.put('IVStand', -25, -6, 0), b.put('Wheelchair', -20, 2, 0, 50), None
    b.wall('x', -6, 9, 31, 0, 10, [('gap', 14, 6)]), b.wall('x', 8, 9, 31, 0, 10, [('door', 13), ('door', 27)]), b.put('OpTable', 23, -14), b.put('LabTable', 26, 1, 0, 90), b.put('MedShelf', 15, 24), b.put('MedShelf', 29, 16, 0, -90), b.put('Basin', 30, -10, 0, -90), b.put('Gurney', 13, -14, 0, 10)
    b.loot('MedCabinet', 31, -19, 0, -90), b.loot('MedCabinet', 9, 14, 0, 90), b.loot('Safe', 10.6, 22, 0, 90), b.loot('Corpse', -18, -14, 0, 30), b.loot('Corpse', 20, 3, 0, 80), b.loot('Crate', -29.6, 23.6, 0, 0), b.loot('Toolbox', -11, -23.6, 0, 180), b.loot('Wardrobe', -30.6, -23, 0, 90), b.loot('AmmoBox', 29, -23.6, 0, 180)
    for x, y, l in ((-20, -14, 1), (-20, 12, 0), (20, -15, 1), (20, 1, 0), (20, 16, 1)):
        b.lamp(x, y, 15, l, 2.2, 5)
    p = b.part('B')
    for q in (-1, 1):
        a, c = sorted((q * 32.6, q * 7.4))
        b.barrel(a, -26.5, c, 26.5, 9, 9.4, 'Rust:olive', 'Rust:zinc', 12, 'Panel:mint')
        for z, n in ((13, -1), (13, 1)):                     # cross over the doors
            y = 26.55 * n
            p.box('Rust:white', q * 20 - 2.6, min(y, y + n * .2), 10.6, q * 20 + 2.6, max(y, y + n * .2), 15.8), p.box('Rust:wine', q * 20 - .6, min(y, y + n * .35), 11.2, q * 20 + .6, max(y, y + n * .35), 15.2), p.box('Rust:wine', q * 20 - 2, min(y, y + n * .35), 12.6, q * 20 + 2, max(y, y + n * .35), 13.8)
    b.flat(-8, -6, 8, 6, 10, 0)
    b.sign('x', -6, -1, 0, 8.9, 'FIELD HOSPITAL', 15, 1.4, 'Rust:white', 'Rust:wine')
    return b


def TankWorks():
    """tank repair hall with a saw tooth roof: inspection pit, high walkway round two sides, tool crib and foreman's office"""
    b = Arch('TankWorks', 117, 'Rust:steel', 'plain', 'Panel:pale', 'Brick:white')
    b.g = .6
    p, X, Y = b.p, 45, 32
    pit_floor(b, -X, -Y, X, Y, [(-31, -24, -16, 20)], 'Asphalt')
    b.shell(-X, -Y, X, Y, 0, 20, [('gate', -27, 17, 0, 15, dict(up=15)), ('gate', -3, 17, 0, 15, dict(up=12)), ('door', 13), ('gate', 29, 17, 0, 15, dict(up=8))], [('gate', -27, 17, 0, 15, dict(up=9)), ('steel', -4, 12, 4, 14), ('door', 10), ('steel', 30, 12, 4, 14)], [('steel', -16, 12, 4, 14), ('door', 2), ('steel', 18, 12, 4, 14)], [('steel', -18, 12, 4, 10), ('door', 6), ('steel', 20, 10, 4, 10)])
    b.flight(-27.5, 13.4, 0, 6.4, -4.2, 0, 6.6, 'Concrete', ''), b.flight(-27.5, -9.4, 180, 6.4, -4.2, 0, 6.6, 'Concrete', '')
    b.put('Tank', -3, 2, 0, -88), b.put('Carrier', 27, -16, 0, 184)
    b.wall('y', 18, 0, 31, 0, 12, [('hole', 10, 9, 0, 9), ('door', 24)]), b.wall('x', 0, 18, 44, 0, 12, [('gap', 24, 6), ('door', 38)]), b.wall('x', 16, 18.4, 44, 0, 12, [('door', 30)]), b.slab(18, 0, X - .6, Y - .6, 12, 'Parquet', 'Concrete')
    b.cage(32, .6, 32, 15.6, 0, 10, (5, 5)), b.put('StoreShelf', 39, 14.2), None, b.put('Desk', 38, 24, 0, 0), b.put('Files', 43, 20, 0, -90), b.put('Lockers', 22, 29.6)
    b.put('WorkBench', -42.6, -24, 0, 90), b.put('TurnBench', -40, 26, 0, 90), b.put('Pallets', 2, 26, 0, 10), b.put('Drums', 14, -28), None
    b.loot('Corpse', -27.5, 2, -4.2, 90), b.loot('Toolbox', -27.5, -6, -4.2, 0), b.loot('AmmoBox', 42, 11, 0, -90), b.loot('Crate', 42.4, 3, 0, -90), b.loot('Safe', 42, 29, 0, 0), b.loot('Toolbox', -14, 28, 0, 0), b.loot('Corpse', 12, -12, 0, 30), b.loot('Crate', -42, -8, 0, 90), b.loot('Wardrobe', 20, 20, 0, 90), None
    b.flight(14, 2, 0, 4, 0, 12, 12, 'Rust:steel')
    p = b.part('B')                                          # walkway and the loft over the office
    p.box('Rust:steel', 11.6, 14, 10.9, 18, 18.4, 12, '', True), b.rail((11.7, 14, 12), (11.7, 18.4, 12)), b.rail((11.7, 18.3, 12), (18, 18.3, 12))
    b.rail((18.2, 0, 12), (18.2, 13.6, 12)), b.rail((18.2, 18.6, 12), (18.2, 31, 12)), b.rail((18, .2, 12), (39.4, .2, 12))
    p.box('Rust:steel', 39.6, -31, 10.9, 44.4, .4, 12, '', True), b.rail((39.7, -31, 12), (39.7, .2, 12)), None
    b.put('BunkBed', 28, 28, 12, 0), b.put('Table', 36, 16, 12), b.put('Pallets', 24, 8, 12, 30), b.loot('Safe', 42, 28, 12, 0), b.loot('AmmoBox', 42, -28, 12, 90), b.loot('Corpse', 34, 8, 12, 60), b.loot('Crate', 21, 29, 12, 0)
    for x, y, l in ((-27, -10, 1), (-3, -14, 0), (-3, 18, 1), (30, -14, 1)):
        b.lamp(x, y, 19, l, 3, .6)
    for x, y, l in ((28, 8, 1), (30, 24, 0)):
        b.lamp(x, y, 11, l)
    p, n = b.part('C'), 5
    w = 2 * X / n
    for i in range(n):                                       # saw teeth: glass to the west, tin to the east
        a, c = -X + i * w, -X + (i + 1) * w
        for g, m in ((1, 'Rust:rust'), (-1, 'Wood:old')):
            p.poly(m, [(a, -Y - .6, 29 + .2 * g), (c, -Y - .6, 20 + .2 * g), (c, Y + .6, 20 + .2 * g), (a, Y + .6, 29 + .2 * g)], (g * 9, 0, g * w))
        for k in range(6):
            p.solid(a + w * k / 6, -Y, 20 + 9 * (1 - (k + 1) / 6), a + w * (k + 1) / 6, Y, 20 + 9 * (1 - k / 6))
        for y, g in ((-Y, -1), (Y, 1)):
            p.poly('Panel:pale', [(a, y, 20), (c, y, 20), (a, y, 29)], (0, g, 0)), p.poly('Panel:pale', [(a, y - g, 20), (c, y - g, 20), (a, y - g, 29)], (0, -g, 0))
        p.poly('Glass', [(a, -Y, 20.6), (a, Y, 20.6), (a, Y, 28.6), (a, -Y, 28.6)], (-1, 0, 0))
        for y in np.linspace(-Y, Y, 11):
            p.box('Rust:steel', a - .15, y - .15, 20, a + .15, y + .15, 29)
        p.box('Rust:steel', a - .2, -Y - .6, 28.6, a + .3, Y + .6, 29.2)
    for x in np.linspace(-X + w, X - w, n - 1):
        beam(p, 'Rust:steel', (x, -Y + 1, 19.6), (x, Y - 1, 19.6), .5)
    b.sign('x', -Y, -1, -1, 16.6, 'TANK WORKS No. 1', 32, 2.6, 'Rust:olive', 'Rust:white')
    return b


def MissileSilo():
    """launch tower: the rocket stands in a round well and looks out of the roof, rings of steel floors round it, control bunker in front"""
    b = Arch('MissileSilo', 118, 'Rust:steel', 'plain', 'Concrete', 'Concrete')
    p, R = b.p, 20
    b.ground(-16, -50, 16, -12.4, 'Tiles:grey', 'Concrete'), b.disc(0, 0, R, 0, 'Tiles:grey', foot=True, th=1.2), b.drum(0, 0, R, -.6, .6, 'Concrete', 'Concrete')
    b.drum(0, 0, R, 0, 14, 'Concrete', 'Panel:pale', gaps=(17, 18, 5, 6, 0))
    b.wall('x', -49.5, -16, 16, 0, 14, [('slit', -9), ('dbl', 0, 7), ('slit', 9)], -1), b.wall('y', -15.5, -50, -12.6, 0, 14, [('door', -24)], -1), b.wall('y', 15.5, -50, -12.6, 0, 14, [('slit', -36)], 1)
    b.wall('x', -36.5, -15, 15, 0, 14, [('gap', 2, 7)])
    h0 = b.ustair(9.4, -32.4, 0, 3.6, 0, 14, 8.4, 4)
    b.put('Lockers', -12, -38.2, 0, 0), b.put('Desk', 11, -41, 0, 0), b.put('Bench', -11, -46, 0, 0)
    b.loot('Wardrobe', 13, -47.4, 0, 180), b.loot('Corpse', 0, -37, 0, 20), b.loot('Toolbox', -6, -35, 0, 180), b.loot('Crate', -14, 9, 0, 50), b.loot('Corpse', 12, 11, 0, 100), b.loot('AmmoBox', 14, -9, 0, 40), b.put('Drums', -13, -8)
    p.lathe('Rust:yellow', [(7.4, .3), (7.4, .6), (6.6, .6), (6.6, .3)], 24)
    for i in range(4):                                       # launch stand
        t = TAU * (i + .5) / 4
        beam(p, 'Rust:steel', (6.4 * math.cos(t), 6.4 * math.sin(t), 0), (3.4 * math.cos(t), 3.4 * math.sin(t), 4.4), .6)
    p.solid(-4.6, -4.6, 0, 4.6, 4.6, 56)
    for x, y, l in ((-4, -38, 1), (-8, -22, 0), (-16, 0, 1), (4, 16, 0)):
        b.lamp(x, y, 13, l)
    p = b.part('M')                                          # the rocket, its skirt stands in the launch ring
    p.lathe('Rust:dark', [(3.1, 3.6), (4.2, 3.6), (4.6, 5), (4.6, 7.2), (4.2, 7.2)], 20)
    with p.at(0, 0, 4):
        p.lathe('Rust:dark', [(2, 0), (3, 1.6), (3.4, 3)], 20), p.lathe('Rust:olive', [(4.4, 3), (4.4, 16)], 20), p.lathe('Rust:white', [(4.4, 16), (4.4, 18)], 20), p.lathe('Rust:olive', [(4.4, 18), (4.4, 32), (3.8, 34), (3.8, 42)], 20), p.lathe('Rust:wine', [(3.8, 42), (3.2, 46), (1.8, 50.4), (0, 53)], 20)
        for i in range(4):
            t = TAU * i / 4
            c, d = math.cos(t), math.sin(t)
            for g in (-1, 1):
                p.poly('Rust:dark', [(4.2 * c - g * .2 * d, 4.2 * d + g * .2 * c, 12), (4.2 * c - g * .2 * d, 4.2 * d + g * .2 * c, 2), (8 * c - g * .2 * d, 8 * d + g * .2 * c, 1), (8 * c - g * .2 * d, 8 * d + g * .2 * c, 5)], (-g * d, g * c, 0))
            p.solid(min(3 * c - .4, 8 * c - .4), min(3 * d - .4, 8 * d - .4), 1, max(3 * c + .4, 8 * c + .4), max(3 * d + .4, 8 * d + .4), 9)
    p = b.part('B')
    b.slab(-16, -50, 16, -12.4, 14, 'Tiles:grey', holes=[h0]), b.disc(0, 0, R - .4, 14, 'Tiles:grey', 'Rust:steel', hole=12)
    b.drum(0, 0, R, 14, 14, 'Concrete', 'Panel:pale', gaps=(17, 18), wins=(1, 4, 7, 10))
    b.wall('x', -49.5, -16, 16, 14, 14, [('shop', -8, 11, 3, 9), ('shop', 8, 11, 3, 9)], -1), b.wall('y', -15.5, -50, -12.6, 14, 14, [('win', -38)], -1), b.wall('y', 15.5, -50, -12.6, 14, 14, [('win', -38)], 1)
    b.wall('x', -36.5, -15, 15, 14, 14, [('gap', 1, 7)])
    ringrail(b, 0, 0, 12.1, 14, n=24)
    for x in (-9.6, 0, 9.6):                                 # launch desks
        p.box('Rust:olive', x - 3.6, -46, 14, x + 3.6, -43.6, 17.2, 'z', True), b.put('Chair', x, -41.4, 14, 180)
        for k in range(5):
            p.box(('Rust:wine', 'Rust:exit', 'Rust:yellow')[(k + int(abs(x))) % 3], x - 3 + 1.3 * k, -45.4, 17.2, x - 2.4 + 1.3 * k, -44.8, 17.45)
    b.put('Files', -12, -38, 14, 0), b.loot('Safe', 13.4, -39, 14, -90), b.loot('Corpse', -5, -39, 14, 70), b.loot('MedCabinet', -14.8, -41, 14, 90), b.loot('AmmoBox', 0, 16, 14, 0), b.loot('Toolbox', -15.4, 3, 14, 90)
    h1 = b.ustair(-9.4, -32.4, 0, 3.6, 14, 28, 8.4, 4)
    for x, y, l in ((0, -38, 1), (0, -24, 0), (-16, 0, 1), (16, 0, 1)):
        b.lamp(x, y, 27, l)
    p = b.part('C')
    b.slab(-16, -50, 16, -12.4, 28, 'Felt', 'Concrete', holes=[h1]), b.disc(0, 0, R + .2, 28, 'Felt', 'Rust:steel', hole=9)
    ringrail(b, 0, 0, 9.1, 28, n=24), ringrail(b, 0, 0, R, 28, lambda u, v: v < -11.6, 36)
    for a, c in (((-15.8, -49.8), (15.8, -49.8)), ((-15.8, -49.8), (-15.8, -12.4)), ((15.8, -49.8), (15.8, -12.4))):
        b.rail((*a, 28), (*c, 28))
    b.rail((h1[1], h1[2], 28), (h1[1], h1[3], 28)), b.rail((h1[0], h1[3], 28), (h1[1], h1[3], 28))
    b.loot('AmmoBox', 12, -40, 28, 20), b.loot('Crate', 10, 11, 28, 40), b.put('Sandbags', 0, -47, 28), b.put('ACUnit', 9, -28, 28.3)
    for i in range(3):
        t = TAU * (i + .25) / 3
        beam(b.p, 'Rust:wine', (19 * math.cos(t), 19 * math.sin(t), 28), (19 * math.cos(t), 19 * math.sin(t), 44), .25), b.p.box('Glow', 19 * math.cos(t) - .5, 19 * math.sin(t) - .5, 44, 19 * math.cos(t) + .5, 19 * math.sin(t) + .5, 45)
    b.sign('x', -50, -1, 0, 24.4, 'LAUNCH CONTROL', 24, 2.2, 'Rust:dark', 'Rust:yellow')
    return b


def RadarDome():
    """listening post: white ball on the roof with the turning dish inside, screens and radio rooms below"""
    b = Arch('RadarDome', 119, 'Rust:steel', 'plain', 'Stucco:olive', 'Stucco:green')
    p, X, Y = b.p, 30, 18
    b.ground(-X, -Y, X, Y, 'Tiles:grey', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 12, [('win', -22), ('door', -8), ('win', 8), ('win', 22)], [('win', -6), ('door', 12)], [('win', 0)], [('door', -6)])
    b.wall('y', -12, -17, 17, 0, 12, [('gap', -8, 6)]), b.wall('x', 0, -12, 29, 0, 12, [('gap', 0, 6), ('door', 20)]), b.wall('y', 10, 0, 17, 0, 12, [('door', 12)])
    h0 = b.ustair(-22, 0, 0, 4, 0, 12, 8.4, 4)
    b.put('Desk', 20, -12, 0, 180), b.put('Files', 28.4, -12, 0, -90), b.put('Table', 2, -12), b.put('BunkBed', 26, 12, 0, 0), b.put('BunkBed', 20, 12, 0, 0), b.put('Stove', 0, 15.6), b.put('Table', 2, 8, 0)
    b.loot('Wardrobe', -28, -12, 0, 90), b.loot('Crate', -14, 15, 0, 0), b.loot('Toolbox', 7.6, 15, 0, 0), b.loot('Corpse', 10, -6, 0, 30), b.loot('MedCabinet', 29, 5, 0, -90)
    for x, y, l in ((-20, -8, 1), (4, -9, 1), (20, -9, 0), (0, 9, 0), (20, 8, 1)):
        b.lamp(x, y, 11, l)
    p = b.part('B')
    b.slab(-X, -Y, X, Y, 12, 'Tiles:grey', holes=[h0]), b.shell(-X, -Y, X, Y, 12, 12, [('win', -22), ('slit', -4), ('slit', 10), ('slit', 22)], [('slit', 0), ('win', 20)], [('win', 0)], [('win', 0)])
    b.wall('y', -12, -17, 17, 12, 12, [('gap', -8, 6), ('door', 14)]), b.wall('x', 4, -12, 29, 12, 12, [('gap', 14, 6)])
    for x in (-4, 5, 14, 23):                                # round screens
        p.box('Rust:teal', x - 3, -15.4, 12, x + 3, -12.6, 17.6, 'z', True), b.put('Chair', x, -9.6, 12, 180)
        with p.at(x, -12.5, 15.2, 0, tilt=-90):
            p.lathe('Stucco:dark', [(1.8, 0), (1.7, .15), (0, .2)], 18), p.lathe('Rust:exit', [(1.2, .22), (1.1, .24), (1.1, .2)], 18)
    for x in (-6, 0):
        p.box('Rust:dark', x - 2.4, 13.4, 12, x + 2.4, 16.8, 20, 'z', True)
    b.put('Desk', 22, 10, 12, 0), b.loot('Safe', 27.6, 15, 12, -90), b.loot('Safe', -28, -14, 12, 90), b.loot('Corpse', 8, -3, 12, 110), b.loot('AmmoBox', 8, 15, 12, 0), b.loot('Toolbox', -9, 1, 12, 90)
    h1 = b.ustair(-22, 0, 0, 4, 12, 24, 8.4, 4)
    for x, y, l in ((-20, -10, 0), (4, -7, 1), (20, -7, 1), (6, 10, 0)):
        b.lamp(x, y, 23, l)
    p = b.part('C')
    b.flat(-X, -Y, X, Y, 24, 2.4, holes=[h1]), b.rail((h1[1], h1[2], 24), (h1[1], h1[3], 24)), b.rail((h1[0], h1[3], 24), (h1[1], h1[3], 24))
    b.loot('AmmoBox', -26, -12, 24, 30), b.put('ACUnit', -18, -10, 24.4)
    c, R = (10, 0), 15
    b.drum(*c, R, 24, 9, 'Rust:white', 'Rust:white', 20, gaps=(9, 10), top=8)
    b.dome(*c, R, 33, 1., 'Rust:white', 'Rust:cream', n=20, m=7, gone=lambda i, j: (i, j) in ((3, 2), (3, 3), (4, 2), (13, 4), (14, 1)))
    with p.at(*c, 24):
        p.lathe('Concrete', [(4, 0), (4, 1.6), (0, 1.6)], 16), p.lathe('Rust:teal', [(1.8, 1.6), (1.2, 9), (1.8, 10), (0, 10)], 14), p.solid(-3.4, -3.4, 0, 3.4, 3.4, 12)
        with p.at(0, 0, 12, 200, tilt=40):
            p.lathe('Rust:white', [(8 * math.sin(a), 8 * (1 - math.cos(a)) * 1.1) for a in np.linspace(0, 1.05, 7)], 18), p.lathe('Rust:zinc', [(8 * math.sin(a), 8 * (1 - math.cos(a)) * 1.1 - .3) for a in np.linspace(1.05, 0, 7)], 18), beam(p, 'Rust:steel', (0, 0, .4), (0, 0, 7), .2)
    b.loot('Safe', c[0] + 9, 7, 24, -50), b.loot('Crate', c[0] - 2, 10, 24, 10), b.loot('Corpse', c[0] + 6, -8, 24, 40)
    b.sign('x', -Y, -1, 8, 10.4, 'RADAR STATION', 20, 2, 'Rust:dark', 'Rust:white')
    return b


def Hangar():
    """aircraft hangar: the big doors stand open, jet inside, workshops under a balcony at the back"""
    b = Arch('Hangar', 120, 'Rust:steel', 'plain', 'Panel:blue', 'Panel:pale')
    b.g = .3
    p, X, Y = b.p, 36, 30
    b.ground(-X, -Y, X, Y, 'Asphalt', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 18, [('hole', 0, 52, 0, 16)], [('door', -24), ('win', -10), ('win', 10), ('door', 24)], [('steel', -14, 12, 5, 13), ('door', 6)], [('steel', -18, 12, 5, 13), ('door', -8)])
    for q in (-1, 1):                                        # sliding doors, pushed aside
        for k in (0, 1):
            x0, x1 = sorted((q * (24 - 2 * k), q * (36 - 2 * k)))
            p.box('Rust:teal' if k else 'Rust:zinc', x0, -Y - 1.4 - .9 * k, 0, x1, -Y - .7 - .9 * k, 16.4, '', True)
    b.put('Jet', 0, -8, 0, 8)
    b.wall('x', 14, -35, 35, 0, 11, [('door', -28), ('gap', -12, 7), ('gap', 12, 7), ('door', 28)], skin='Panel:pale'), b.wall('y', -18, 14, 29, 0, 11, [('door', 21)]), b.wall('y', 0, 14, 29, 0, 11, [('gap', 22, 6)]), b.wall('y', 18, 14, 29, 0, 11, [('door', 21)])
    b.put('WorkBench', -9, 27.4), b.put('WorkBench', 9, 27.4), b.put('Desk', -30, 24, 0, 0), b.put('Lockers', 30, 27.6), None, b.put('Drums', -31, -24), b.put('Drums', 31, -25, 0, 40), b.put('Pallets', -28, -6, 0, 10), b.put('Forklift', 26, 2, 0, 200), None
    b.loot('Toolbox', -16, 27, 0, 0), b.loot('Toolbox', 10, -2, 0, 40), b.loot('Crate', 16, 26, 0, 0), b.loot('Safe', -34, 18, 0, 90), b.loot('Wardrobe', 34.4, 18, 0, -90), b.loot('Corpse', -12, 4, 0, 70), b.loot('AmmoBox', -33, -1, 0, 90), b.loot('MedCabinet', 17.4, 27, 0, -90), b.loot('Corpse', -26, 20, 0, 10)
    b.flight(33.2, 10.4 - 14, 0, 3.8, 0, 11, 12, 'Rust:steel')
    p = b.part('B')
    p.box('Wood:old', -35, 8.4, 9.9, 35, 29.4, 11, '', True), p.rect('Parquet', -35, 8.4, 35, 29.4, 11.03)
    b.rail((-35, 8.5, 11), (31, 8.5, 11))
    for x in (-34, -17, 0, 17):
        p.box('Rust:steel', x - .4, 8.6, 0, x + .4, 9.4, 9.9, '', True)
    b.put('BunkBed', -30, 26, 11, 0), b.put('BunkBed', -24, 26, 11, 0), b.put('Pallets', -6, 24, 11, 20), b.put('Table', 10, 22, 11), b.loot('Crate', 2, 27, 11, 0), b.loot('AmmoBox', 28, 26, 11, 0), b.loot('Corpse', 18, 17, 11, 30), b.loot('Toolbox', -33, 14, 11, 90)
    for x, y, l in ((-28, 21, 1), (-9, 21, 0), (9, 21, 1), (28, 21, 1)):
        b.lamp(x, y, 9.8, l)
    p = b.part('C')
    b.barrel(-X, -Y, X, Y, 18, 15, 'Rust:zinc', 'Wood:old', 14, 'Panel:blue')
    for y in np.linspace(-24, 24, 5):
        for i in range(12):
            t0, t1 = math.pi * i / 12, math.pi * (i + 1) / 12
            beam(p, 'Rust:steel', (-35 * math.cos(t0), y, 18 + 14.3 * math.sin(t0)), (-35 * math.cos(t1), y, 18 + 14.3 * math.sin(t1)), .35)
        beam(p, 'Rust:steel', (-35, y, 18.2), (35, y, 18.2), .25)
    for x, y, l in ((-16, -14, 1), (16, -14, 1), (0, 4, 0)):
        b.lamp(x, y, 18, l, 3, .6)
    b.sign('x', -Y - .6, -1, 0, 20.4, 'HANGAR 3', 20, 4, 'Rust:white', 'Rust:dark')
    return b


def ControlTower():
    """airfield tower: crew rooms at the foot, stairs in the shaft, glass cabin with a balcony all round that sees the whole camp"""
    b = Arch('ControlTower', 121, 'Rust:white', 'plain', 'Stucco:white', 'Stucco:cream')
    p = b.p
    b.ground(-30, -11, 30, 11, 'Tiles:sand', 'Concrete')
    b.shell(-30, -11, 30, 11, 0, 12, [('win', -24), ('door', -14), ('win', 14), ('shop', 24, 9, 2, 9)], [('door', -22), ('win', 20)], [('win', 0)], [('door', 0)])
    b.wall('y', -9.5, -10, 10, 0, 12, [('door', -5)]), b.wall('y', 9.5, -10, 10, 0, 12, [('door', -5)])
    b.put('Lockers', -14, 9.6), b.put('Table', -23, 0), b.put('Desk', 20, 5, 0, 0), b.put('Files', 28.4, 8, 0, -90), None
    b.loot('Wardrobe', -28.6, -8, 0, 90), b.loot('Crate', 13, 8, 0, 0), b.loot('Corpse', 18, -4, 0, 40), b.loot('Toolbox', -12, 2, 0, -90)
    b.lamp(-20, 0, 11), b.lamp(20, 0, 11, False)
    H = (-4.65 - 0, 4.65, -5, 8)
    def shaft(z, h):
        b.shell(-9.9, -11, 9.9, 11, z, h, [('win', 0, 4)], [('win', 0, 4)], [('win', -7, 4)] if z > 12 else [('door', 7)], [('win', -7, 4)] if z > 12 else [('door', 7)])
    b.ustair(0, -5, 0, 4, 0, 12, 8.6, 4.4)
    p = b.part('R')
    b.flat(-30, -11, -9.9, 11, 12, 2.2, gaps=[('E', 0, 60)]), b.flat(9.9, -11, 30, 11, 12, 2.2, gaps=[('W', 0, 60)]), b.loot('AmmoBox', -26, -7, 12, 20), b.put('Sandbags', 24, -7, 12), b.loot('Corpse', 20, 2, 12, 60)
    for k, z in enumerate((12, 24, 36)):
        b.part('S%d' % k), b.slab(-9.9, -11, 9.9, 11, z, 'Tiles:grey', holes=[(-4.25, 4.25, -5, 8)]), shaft(z, 12), b.ustair(0, -5, 0, 4, z, z + 12, 8.6, 4.4), b.lamp(0, -8.6, z + 11, k != 1)
    b.loot('Toolbox', 7.6, 0, 24, 0), b.loot('Crate', -7.4, 2, 36, 90), b.loot('Corpse', 7.2, 2, 36, 90)
    p, z, Q, R = b.part('T'), 48, 13, 18
    b.slab(-R, -R, R, R, z, 'Tiles:grey', 'Concrete', holes=[(-4.25, 4.25, -5, 8)])
    for q in ((-R, -R, R, -R), (R, -R, R, R), (R, R, -R, R), (-R, R, -R, -R)):
        b.rail((q[0] * .99, q[1] * .99, z), (q[2] * .99, q[3] * .99, z))
    for s in (-1, 1):                                        # brackets under the balcony
        for v in (-9, 0, 9):
            beam(p, 'Concrete', (s * 9.9, v, 39), (s * 17, v, 47), .5), beam(p, 'Concrete', (v, s * 11, 40), (v, s * 17, 47), .5)
    o = [('shop', -6, 11, 3.2, 10), ('shop', 6, 11, 3.2, 10)]
    b.shell(-Q, -Q, Q, Q, z, 12, o, [('door', 9), ('shop', -3, 15, 3.2, 10)], o, [('door', -8), ('shop', 5, 12, 3.2, 10)], skin='Panel:blue')
    p.box('Rust:olive', -11.6, -11.6, z, 8, -9.6, z + 3.2, 'z', True)
    for k in range(9):
        p.box(('Rust:wine', 'Rust:exit', 'Rust:yellow')[k % 3], -11 + 2 * k, -11, z + 3.2, -10.2 + 2 * k, -10.4, z + 3.45)
    b.put('Chair', -3, -7.6, z, 180), b.loot('Safe', -10.6, 10.4, z, 0), b.loot('AmmoBox', -10.6, 0, z, 90), b.loot('Corpse', 8, 2, z, 90), b.loot('Toolbox', 15.6, 15.6, z, 0), b.lamp(-8, 0, z + 11), b.lamp(8, 0, z + 11, False)
    p = b.part('U')
    b.flat(-Q, -Q, Q, Q, z + 12, 1.4, skin='Panel:blue')
    p.tube('Rust:steel', [(0, 0, z + 12), (0, 0, z + 34)], .3, 6), p.box('Glow', -.5, -.5, z + 34, .5, .5, z + 35)
    for i in range(4):
        beam(p, 'Rust:steel', (-3, 0, z + 20 + 3 * i), (3, 0, z + 20 + 3 * i), .12)
    b.sign('x', -11, -1, 0, 9.9, 'TOWER', 9, 1.8, 'Stucco:blue', 'Rust:white')
    return b


TRENCH = ('....................',
          '.####........#####..',
          '.#..#####.DDD#...#..',
          '.#......#.DDD#...###',
          '.#..DD..###......#..',
          '.####D....#..#####..',
          '....DD....#..#......',
          '.####.....#..#..###.',
          '.#........####..#...',
          '.#..#######..#..#...',
          '.####.....#..####...',
          '....................')


def Trenches():
    """training trenches: boards on the walls, two covered dugouts, four ways out"""
    b = Arch('Trenches', 122)
    b.g = .1
    p, c, d = b.p, 5., 6.
    n, m = len(TRENCH[0]), len(TRENCH)
    X, Y = lambda i: (i - n / 2) * c, lambda j: (m / 2 - j) * c
    dug = lambda i, j: 0 <= i < n and 0 <= j < m and TRENCH[j][i] != '.'
    for j in range(m):
        i = 0
        while i < n:
            k = i
            while k < n and TRENCH[j][k] == TRENCH[j][i]:
                k += 1
            t, (x0, x1, y0, y1) = TRENCH[j][i], (X(i), X(k), Y(j + 1), Y(j))
            if t == '.':
                p.rect('Ground', x0, y0, x1, y1, 0), p.solid(x0, y0, -d - .6, x1, y1, 0)
            else:
                p.rect('Wood:old', x0, y0, x1, y1, -d), p.solid(x0, y0, -d - .6, x1, y1, -d)
                if t == 'D':
                    p.box('Wood:bark', x0, y0, -.4, x1, y1, .7, '', True), p.rect('Ground', x0, y0, x1, y1, .74)
            i = k
    for j in range(m):
        for i in range(n):
            if dug(i, j):
                for a, e, q, g in ((i - 1, j, ((X(i), Y(j)), (X(i), Y(j + 1))), (1, 0, 0)), (i + 1, j, ((X(i + 1), Y(j)), (X(i + 1), Y(j + 1))), (-1, 0, 0)), (i, j - 1, ((X(i), Y(j)), (X(i + 1), Y(j))), (0, -1, 0)), (i, j + 1, ((X(i), Y(j + 1)), (X(i + 1), Y(j + 1))), (0, 1, 0))):
                    if not dug(a, e):
                        p.poly('Wood:bark', [(*q[0], -d), (*q[1], -d), (*q[1], 0), (*q[0], 0)], g)
                        u = [(q[0][z] + q[1][z]) / 2 + g[z] * .15 for z in (0, 1)]
                        p.box('Wood:bark', u[0] - .2, u[1] - .2, -d, u[0] + .2, u[1] + .2, .5)
    b.foot.append((-n * c / 2, -m * c / 2, n * c / 2, m * c / 2))
    at = lambda i, j: ((X(i) + X(i + 1)) / 2, (Y(j) + Y(j + 1)) / 2)
    b.flight(X(18), at(0, 3)[1], -90, 4.6, -d, 0, 10, 'Wood', ''), b.flight(X(17), at(0, 7)[1], -90, 4.6, -d, 0, 10, 'Wood', ''), b.flight(X(3), at(0, 7)[1], -90, 4.6, -d, 0, 10, 'Wood', '')
    for i, j, t, r in ((11, 2, 'AmmoBox', 0), (10, 3, 'Safe', 0), (5, 4, 'Crate', 0), (5, 6, 'AmmoBox', 0), (1, 5, 'Corpse', 0), (17, 2, 'Corpse', 90), (1, 9, 'Toolbox', 90), (13, 6, 'Corpse', 90), (13, 10, 'Toolbox', 0)):
        b.loot(t, *at(i, j), -d, r)
    b.lamp(*at(11, 2), -.4, True, 1.6), None
    for x, y, r in ((-28, 24, 0), (24, 28, 0), (40, 2, 90), (-46, -10, 90), (4, -16, 0), (-14, -8, 0)):
        b.put('Sandbags', x, y, 0, r)
    for x, y in ((-40, 2), (-8, 12), (30, 12), (22, -24)):
        b.put('Hedgehog', x, y, 0, 30 * x)
    return b
