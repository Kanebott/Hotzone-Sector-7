"""Buildings of the Red Star Factory: every function draws one of a kind. Front to -y, see arch.py."""
import math
import numpy as np
from arch import Arch, TAU
from facade import frame, corrugated
from works import beam


def pit_floor(b, x0, y0, x1, y1, holes, mat, z=-4.2, wall='Concrete'):
    """ground floor with pits in it; holes: (x0, x1, y0, y1)"""
    from facade import block, cells
    p = b.p
    for a, c, d, e in cells(x0, x1, y0, y1, holes):
        p.rect(mat, a, d, c, e, .02), p.solid(a, d, z - .4, c, e, 0)
    for a, c, d, e in holes:
        p.rect(wall, a, d, c, e, z), p.solid(a, d, z - .4, c, e, z)
        for q, n in (((a, d, c, d), (0, 1, 0)), ((a, e, c, e), (0, -1, 0)), ((a, d, a, e), (1, 0, 0)), ((c, d, c, e), (-1, 0, 0))):
            p.poly(wall, [(q[0], q[1], z), (q[2], q[3], z), (q[2], q[3], .02), (q[0], q[1], .02)], n)
    b.foot.append((x0, y0, x1, y1))
    for ax, pos, u, v, o in (('x', y0, x0, x1, -1), ('x', y1, x0, x1, 1), ('y', x0, y0, y1, -1), ('y', x1, y0, y1, 1)):
        with b.on(ax, pos, o, (u + v) / 2):
            block(p, 'Concrete', -(v - u) / 2 - .5, (v - u) / 2 + .5, -b.g - .6, 0, 0, -.5, .12, 0)


def HeadOffice():
    """offices of the plant: three wide storeys, a tower with the director's floor and the red star on top"""
    b = Arch('HeadOffice', 71, 'Rust:white', 'plain', 'Brick:sand', 'Stucco:cream')
    X, Y = 52, 17
    b.ground(-X, -Y, X, Y, 'Tiles:sand', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 14, [('win', x, 8, 2.4, 10) for x in (-45, -34, -23)] + [('glass', -9, 6, .2, 11), ('dbl', 0, 8), ('glass', 9, 6, .2, 11)] + [('win', x, 8, 2.4, 10) for x in (23, 34, 45)], [('win', -44, 8), ('door', -22), ('dbl', 9, 6.4), ('win', 24, 8), ('door', 46)], [('door', 0), ('win', 10)], [('win', -8), ('win', 10)])
    b.wall('x', -3, -51, -14.4, 0, 14, [('door', -42), ('dbl', -23, 6)]), b.wall('x', -3, 14.4, 51, 0, 14, [('door', 22), ('gap', 40, 6)])
    for q in (-1, 1):
        b.wall('y', q * 14, -16, 16, 0, 14, [('gap', -10, 6), ('gap', 0, 5)]), b.wall('y', q * 32, -16, -3.4, 0, 14, [('door', -8)])
    b.wall('x', 3.2, -51, -14.4, 0, 14, [('gap', -36, 6), ('door', -19)]), b.wall('y', -28, 3.6, 16, 0, 14), b.wall('y', 32, 3, 16, 0, 14), b.wall('x', 3, 14.4, 32, 0, 14, [('dbl', 22, 6)])
    A = lambda z, h: [b.ustair(0, 2, 0, 4.2, z, z + h, 8.6, 4), b.ustair(39, 2, 0, 3.4, z, z + h, 8.6, 4)]
    H = A(0, 14)
    b.counter(-9, -4, -3.6, -2.4), b.put('PlantPot', -12, -14.6), b.put('PlantPot', 12, -14.6), b.put('Podium', 6, -8, 0, 180), b.loot('Corpse', 2, -8, 0, 40)
    for x, r in ((-42, 180), (-24, 180), (24, 180), (43, 180)):
        b.put('Desk', x, -11, 0, r), b.put('Files', x + 5, -4.4, 0, 0) if x != -42 else b.put('Files', x - 5, -4.4)
    b.loot('Safe', -30, -14, 0, 90), b.loot('Wardrobe', 34, -15, 0, 180), b.put('Table', -42, 11), b.put('SeatRow', -46, 5.4, 0, 180), b.loot('MedCabinet', -34, 15.6), b.loot('Crate', -17, 12, 0, 80), b.put('Lockers', 20, 14.8), b.loot('Toolbox', 29, 12, 0, -90), b.put('Files', 49, 6, 0, -90)
    for x, y, l in ((0, -9, 1), (-42, -10, 0), (-24, -10, 1), (24, -10, 0), (42, -10, 1), (-40, 9, 1), (22, 9, 0)):
        b.lamp(x, y, 13, l)
    b.p.box('Concrete', -9, -25, 11.6, 9, -Y, 12.6, '', True), b.keep.append((-9, -26, 9, -Y))
    for x in (-7.6, 7.6):
        b.column(x, -23.4, -.6, 11.6, .6, 'Concrete', True)
    b.part('B')
    b.slab(-X, -Y, X, Y, 14, 'Parquet', holes=H)
    b.shell(-X, -Y, X, Y, 14, 12, [('win', x, 8, 2.4, 9.4) for x in (-45, -34, -23, -9, 0, 9, 23, 34, 45)], [('win', x, 8, 2.4, 9.4) for x in (-44, -33, -22, 22)], [('win', 0)], [('win', -8), ('win', 10)])
    b.wall('x', -3, -51, 51, 14, 12, [('door', -42), ('door', -25), ('gap', 0, 7), ('door', 22), ('door', 44)]), b.wall('x', 3.2, -51, -5.4, 14, 12, [('gap', -40, 6), ('door', -14)]), b.wall('x', 3, 5.4, 34, 14, 12, [('door', 14)])
    for x in (-32, -14, 14, 32):
        b.wall('y', x, -16, -3.4, 14, 12, [('hole', -10, 5, 0, 7.4)] if x in (-14, 32) else ())
    b.wall('y', -28, 3.6, 16, 14, 12), b.wall('y', -5.4, 1.6, 16, 14, 12), b.wall('y', 5.4, 1.6, 16, 14, 12), b.wall('y', 34.4, 3, 16, 14, 12)
    for x in (-43, -23, -4, 22, 42):
        b.put('Desk', x, -11, 14, 180), b.put('Files', x + 6, -15, 14, 180)
    b.put('Desk', 6, -8, 14, 90), b.put('Bookcase', -36, 15.6, 14), b.put('Sofa', -44, 14.6, 14), b.put('Files', -9, 15, 14), b.put('Table', 20, 10, 14), b.loot('Safe', -49, -14, 14, 90), b.loot('Safe', 30, 14, 14), b.loot('Corpse', 12, 9, 14, 20), b.loot('Wardrobe', -18, 15, 14), b.loot('MedCabinet', 48, -3.8, 14), b.loot('Toolbox', 9, -5, 14, 30), b.loot('AmmoBox', -10, 6, 14, 80)
    A(14, 12)
    for x, y, l in ((-40, 0, 1), (-10, 0, 0), (25, 0, 1), (-22, -10, 0), (22, 9, 0), (0, -10, 1)):
        b.lamp(x, y, 25, l)
    # ---- roof terrace with the tower
    f = b.part('C')
    T = 15
    b.slab(-T, -Y, T, Y, 26, 'Parquet', holes=[H[0]])
    b.shell(-T, -Y, T, Y, 26, 12, [('tall', x, 5) for x in (-9, 0, 9)], [('win', -10, 4), ('win', 10, 4)], [('win', -10), ('door', -1)], [('win', -10), ('door', -1)])
    b.wall('y', -5.4, 1.6, 16, 26, 12), b.wall('y', 5.4, 1.6, 16, 26, 12), b.wall('x', -4, -14, 14, 26, 12, [('gap', 0, 6)])
    b.ustair(0, 2, 0, 4.2, 26, 38, 8.6, 4), b.lamp(0, -10, 37, True), b.lamp(0, -1.4, 37, False)
    g = b.part('D')
    b.slab(-T, -Y, T, Y, 38, 'Parquet', holes=[H[0]]), b.shell(-T, -Y, T, Y, 38, 12, [('tall', x, 5) for x in (-9, 0, 9)], [('win', -10, 4), ('win', 10, 4)], [('win', -10), ('win', -1)], [('win', -10), ('win', -1)])
    b.wall('y', -5.4, 1.6, 16, 38, 12), b.wall('y', 5.4, 1.6, 16, 38, 12), b.wall('x', -4, -14, 14, 38, 12, [('door', -9), ('door', 9)]), b.wall('y', 0, -16, -4.4, 38, 12, [('hole', -10, 5, 0, 7.4)])
    b.ustair(0, 2, 0, 4.2, 38, 50, 8.6, 4), b.lamp(-7, -10, 49, False), b.lamp(7, -10, 49, True)
    b.again(g, 12), b.again(g, 24)
    for k in range(4):
        z = 26 + 12 * k
        b.put('Desk', -8, -11, z, 180), b.put('Desk' if k else 'Sofa', 8, -11, z, 180), b.put(('Files', 'Bookcase')[k % 2], -10, 15.4, z), b.put(('Table', 'Files')[k % 2], 10, 11, z)
        b.loot(('Wardrobe', 'Safe', 'MedCabinet', 'Safe')[k], 12.6, (-14.6, -14.6, -15.6, -14.6)[k], z, 180), b.loot(('AmmoBox', 'Corpse', 'Toolbox', 'Wardrobe')[k], -11, 8, z, 90)
    b.part('E')
    b.flat(-X, -Y, -T, Y, 26, 2.4, gaps=[('E', 0, 60)]), b.flat(T, -Y, X, Y, 26, 2.4, holes=[H[1]], gaps=[('W', 0, 60)]), b.put('ACUnit', -36, 4, 26.4), b.loot('Crate', -44, -8, 26, 30), b.put('Sandbags', 26, -13, 26)
    b.wall('y', 34.6, 1, 15.4, 26, 10, (), -1), b.wall('y', 43.4, 1, 15.4, 26, 10, (), 1), b.wall('x', 15, 35, 43, 26, 10, (), 1), b.wall('x', .6, 35, 43, 26, 10, [('door', 40.8, 4.2, 0, 8)], -1), b.p.box('Concrete', 33.6, -.4, 35, 44.4, 16.4, 36, '', True)
    b.flat(-T, -Y, T, Y, 74, 2.4, holes=[H[0]]), b.wall('y', -5.2, 1, 15.4, 74, 10, (), -1), b.wall('y', 5.2, 1, 15.4, 74, 10, (), 1), b.wall('x', 15, -5, 5, 74, 10, (), 1), b.wall('x', .6, -5, 5, 74, 10, [('door', 2.4, 4.2, 0, 8)], -1), b.p.box('Concrete', -6.4, -.4, 83, 6.4, 16.4, 84, '', True)
    b.loot('AmmoBox', -11, -12, 74, 30), b.loot('Crate', 11, 12, 74, 0)
    p = b.p
    for x in (-15.2, -4.8, 4.8, 15.2):                       # piers of the tower
        p.box('Stone', x - .6, -Y - .6, 26, x + .6, -Y, 78)
    with p.at(0, 8, 84):
        p.tube('Rust:steel', [(-3, 0, 0), (0, 0, 10)], .25, 5), p.tube('Rust:steel', [(3, 0, 0), (0, 0, 10)], .25, 5)
        P = [((9 if i % 2 == 0 else 3.6) * math.sin(math.pi * i / 5), (9 if i % 2 == 0 else 3.6) * math.cos(math.pi * i / 5) + 15) for i in range(10)]
        for i in range(10):
            a, c = P[i], P[(i + 1) % 10]
            for g in (-1, 1):
                p.poly('Panel:red', [(a[0], 0, a[1]), (c[0], 0, c[1]), (0, g * 2, 15)], ((a[0] + c[0]) * .3, g * 9, (a[1] + c[1] - 30) * .3))
    b.sign('x', -25, -1, 0, 12.6, 'RED STAR FACTORY', 22, 2.6, 'Rust:wine', 'Rust:cream')
    return b


def Foundry():
    """iron foundry: two cupolas that still glow, sand beds with castings, crane, catwalk round the hall with a bridge across"""
    b = Arch('Foundry', 72, 'Rust:steel', 'stone0', 'Brick:red', 'Brick:white')
    p, X, Y, Z = b.p, 42, 30, 27
    b.ground(-X, -Y, X, Y, 'Concrete', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, Z, [('arch', -30, 9, 6, 22), ('gate', -10, 14, 0, 14, dict(up=14)), ('arch', 10, 9, 6, 22), ('arch', 28, 9, 6, 22)], [('arch', -30, 9, 6, 22), ('door', -18), ('arch', -6, 9, 6, 22), ('gate', 14, 13, 0, 12, dict(up=7)), ('arch', 31, 9, 6, 22)], [('door', -20), ('arch', 0, 9, 8, 22), ('arch', 18, 9, 8, 22)], [('gate', 0, 14, 0, 14, dict(up=10)), ('door', 24)])
    for x in (-26, -4):                                      # cupolas
        with p.at(x, 17, 0):
            p.lathe('Rust:rust', [(4.6, 0), (4.6, 9), (3.8, 11), (3.8, Z + 1)], 16), p.lathe('Rust:dark', [(4.7, 3), (5, 3), (5, 3.8), (4.7, 3.8)], 16), p.solid(-4, -4, 0, 4, 4, Z)
            p.box('Glow', -1.1, -4.75, 1, 1.1, -4.4, 2.6), p.box('Rust:dark', -1.3, -8.6, .4, -.9, -4.4, 1.2, '', False), p.box('Rust:dark', .9, -8.6, .4, 1.3, -4.4, 1.2), p.box('Glow', -.9, -8.6, .5, .9, -4.4, .8)
        with p.at(x, 6, 0):                                  # ladle
            p.lathe('Rust:dark', [(1.6, .6), (2.2, 4), (1.9, 4), (1.4, 1)], 12), p.lathe('Glow', [(1.8, 3.4), (0, 3.4)], 12), p.solid(-1.8, -1.8, 0, 1.8, 1.8, 4)
    for x in (-30, -20, 4, 16):                              # sand beds
        p.box('Stone', x - 4, -20, 0, x + 4, -8, 1.4, 'z', True), p.rect('Ground', x - 3.6, -19.6, x + 3.6, -8.4, 1.45)
        for i in range(3):
            p.box('Rust:dark' if (x + i) % 3 else 'Glow', x - 2.4, -18 + i * 3.6, 1.4, x + 2.4, -16 + i * 3.6, 2.2)
    p.box('Rust:yellow', -X + 1, -4.6, Z - 5, X - 1, -3, Z - 3, '', True), p.box('Rust:dark', -14, -6, Z - 3, -8, -1.6, Z - 1.4), p.tube('Rust:steel', [(-11, -3.8, Z - 5), (-11, -3.8, 12)], .1, 4), p.box('Rust:dark', -12, -4.4, 10.4, -10, -3.2, 12)
    b.put('WorkBench', 36, 28), b.put('Drums', 37, -24), b.put('Pallets', 28, -14, 0, 20), b.put('Pallets', 24, 20), b.put('Lockers', -37, 28.4), b.put('Forklift', 8, 4, 0, 60)
    b.loot('Toolbox', 30, 28), b.loot('Crate', -37, -26, 0, 0), b.loot('Corpse', -14, -4, 0, 70), b.loot('Wardrobe', -31, 28), b.loot('Toolbox', 39, 10, 0, -90), b.loot('Corpse', 22, -4, 0, 10)
    b.flight(-38, 6, 180, 3.8, 0, 13, 14, 'Rust:steel'), None
    b.part('B')
    p = b.p
    for q in ((-41, -29, 41, -23.6), (-41, 23.6, 41, 29), (-41, -23.6, -35.4, -8), (35.4, -23.6, 41, 23.6), (4, -23.6, 8.6, 23.6)):
        p.box('Rust:steel', q[0], q[1], 12, q[2], q[3], 13, '', True)
    for a, c in (((-35.4, -23.6), (4, -23.6)), ((8.6, -23.6), (35.4, -23.6)), ((-41, 23.6), (4, 23.6)), ((8.6, 23.6), (35.4, 23.6)), ((35.4, -23.6), (35.4, 23.6)), ((4, -23.6), (4, 23.6)), ((8.6, -23.6), (8.6, 23.6)), ((-35.4, -23.6), (-35.4, -8))):
        b.rail((*a, 13), (*c, 13))
    b.loot('AmmoBox', -20, -27, 13, 0), b.loot('Safe', 38, 26.6, 13), b.loot('Toolbox', 6, 0, 13, 40), b.loot('MedCabinet', 39.6, -6, 13, -90), b.loot('Crate', -38, 26, 13, 0)
    b.part('C'), b.gable(-X, -Y, X, Y, Z, 13, 'x', 'Rust:rust', 2, skin='Brick:red')
    b.p.box('Rust:rust', -30, -5, Z + 11, 30, 5, Z + 17, 'z'), b.p.poly('Rust:dark', [(-31, -7, Z + 17), (31, -7, Z + 17), (31, 0, Z + 20), (-31, 0, Z + 20)], (0, -3, 7)), b.p.poly('Rust:dark', [(-31, 7, Z + 17), (31, 7, Z + 17), (31, 0, Z + 20), (-31, 0, Z + 20)], (0, 3, 7))
    for x in range(-28, 30, 7):
        for q in (-1, 1):
            b.p.box('Glass', x, *sorted((q * 5, q * 5.1))[:1], Z + 13, x + 5, sorted((q * 5, q * 5.1))[1], Z + 16)
    for x in (-26, -4):
        with b.p.at(x, 17, Z):
            b.p.lathe('Rust:rust', [(3.4, 0), (3, 28), (3.4, 28), (3.4, 30), (2.4, 30)], 14)
    for x, l in ((-24, 1), (0, 0), (24, 1)):
        b.lamp(x, 0, Z - .2, l, 3, .6)
    b.sign('x', -Y, -1, -10, 17, 'FOUNDRY', 16, 3, 'Rust:dark', 'Rust:cream')
    return b


def TurbineHall():
    """power station: two turbines on their beds, marble switchboard, control room behind glass above the floor"""
    b = Arch('TurbineHall', 73, 'Rust:dark', 'Stone', 'Stucco:cream', 'Tiles:mint')
    p, X, Y, Z = b.p, 36, 24, 28
    b.ground(-X, -Y, X, Y, 'Tiles:sand', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, Z, [('arch', x, 8, 5, 22) for x in (-28, -15)] + [('dbl', -1, 8, 0, 10), ('arch', 14, 8, 5, 22), ('arch', 28, 8, 5, 22)], [('arch', -28, 8, 5, 22), ('gate', -12, 13, 0, 12, dict(up=8)), ('arch', 4, 8, 5, 22), ('door', 24)], [('arch', -10, 8, 5, 22), ('door', 4), ('arch', 14, 8, 5, 22)], [('door', -16), ('arch', 4, 8, 14, 23)])
    for y in (-9, 9):
        p.box('Concrete', -26, y - 4.4, 0, 12, y + 4.4, 1.6, 'z', True)
        for x0, x1, r, m in ((-24, -16, 3.4, 'Rust:olive'), (-15.4, -10, 2.4, 'Rust:steel'), (-9.4, 0, 3.8, 'Rust:olive'), (.6, 10, 3, 'Rust:teal')):
            p.tube(m, [(x0, y, 4.8), (x1, y, 4.8)], r, 16), p.solid(x0, y - r * .8, 1.6, x1, y + r * .8, 4.8 + r * .8)
        for x in (-20, -5, 5):
            p.tube('Rust:zinc', [(x, y, 7), (x, y, 11), (x, y + (3 if y > 0 else -3), 13), (x, 23.4 if y > 0 else -23.4, 13)], .8, 8)
        b.rail((-26, y - 5.4, 0), (-6, y - 5.4, 0)), b.rail((0, y + 5.4, 0), (12, y + 5.4, 0))
    b.wall('y', 17, -23, 23, 0, 12, [('door', -17), ('hole', -4, 8, 3, 8), ('door', 12)]), b.wall('x', 3, 17.4, 35, 0, 12, [('gap', 30, 6)])
    for i in range(7):                                       # switchboard
        y = 0
        x = 18.6 + i * 2.2
        p.box('Stone', x, 1.4, 0, x + 2, 2.6, 8.6, 'zY', True) if i < 4 else None
        p.box(('Rust:wine', 'Rust:exit', 'Rust:yellow')[i % 3], x + .6, 1.2, 5, x + 1.4, 1.4, 5.6, 'Y') if i < 4 else None
    b.put('WorkBench', 31.6, 22), b.put('Lockers', 34.4, 12, 0, -90), b.put('Drums', 32, -20), b.loot('Toolbox', 20, 20, 0, 0), b.loot('Crate', 32, -10, 0, 0), b.loot('Corpse', 22, -14, 0, 50), b.loot('Corpse', -8, 0, 0, 90), b.loot('Toolbox', -33, -20, 0, 90), b.put('Pallets', -31, 19)
    b.flight(12.4, 20, 180, 3.8, 0, 12, 13, 'Rust:steel')
    b.part('B')
    b.slab(14.2, -23.4, 35.4, 23.4, 12, 'Parquet', holes=[]), b.p.box('Rust:steel', 10, 2, 11.2, 14.2, 7, 12, '', True), b.p.box('Rust:steel', -35.4, -2.2, 11.2, 14.2, 2.2, 12, '', True)          # catwalk between the turbines
    b.rail((-35, -2.1, 12), (14, -2.1, 12)), b.rail((-35, 2.1, 12), (10, 2.1, 12)), b.rail((10.1, 2.2, 12), (10.1, 6.6, 12))
    b.wall('y', 17, -23, 23, 12, 15, [('gap', 0, 7), ('glass', -12, 14, 2, 9), ('glass', 12, 14, 2, 9)], 0, 'Stucco:cream', 'Stucco:green'), b.rail((14.4, 7.2, 12), (14.4, 23, 12)), b.rail((14.4, -23, 12), (14.4, -2.4, 12))
    for i in range(5):                                       # control desks
        y = -16 + i * 7
        b.p.box('Rust:olive', 30, y - 2.6, 12, 32.4, y + 2.6, 15.2, 'z', True), b.p.box('Rust:dark', 33.4, y - 2.8, 12, 34.8, y + 2.8, 20, 'zX', True)
        for k in range(6):
            b.p.box(('Rust:wine', 'Rust:exit', 'Rust:yellow', 'Rust:white')[(i + k) % 4], 33.3, y - 2.2 + .8 * k, 16.4 + k % 2, 33.4, y - 1.8 + .8 * k, 16.8 + k % 2, 'X')
        b.put('Chair', 27.6, y, 12, 90)
    b.loot('Safe', 20, 21, 12), b.loot('Wardrobe', 20, -21.6, 12, 180), b.loot('AmmoBox', 27, 21, 12, 10), b.loot('MedCabinet', 26, -22.8, 12, 180), b.loot('Toolbox', -30, 0, 12, 0)
    for x, y, l in ((-20, 0, 1), (4, 0, 1), (26, -8, 0), (26, 10, 1)):
        b.lamp(x, y, Z - 1, l, 3, .6)
    e = b.fire(X, 22, Z)
    b.part('C'), b.ring(-X, -Y, X, Y, Z - 2), b.flat(-X, -Y, X, Y, Z, 2.4, gaps=[('E', e, 4)]), b.loot('Crate', -20, 8, Z, 40), b.put('ACUnit', 10, -10, Z + .4)
    b.sign('x', -Y, -1, -1, 13, 'POWER STATION', 20, 2.6, 'Rust:teal', 'Rust:cream')
    return b


def ReactorHall():
    """test reactor under a concrete dome: the lid of coloured rods in the middle, a gallery round it, control room; it still glows and the best loot lies on the lid"""
    b = Arch('ReactorHall', 74, 'Rust:steel', 'plain', 'Concrete', 'Tiles:grey')
    p, X, Z = b.p, 34, 22
    b.ground(-X, -X, X, X, 'Tiles:grey', 'Concrete')
    D = dict(mat='Rust:yellow')
    b.shell(-X, -X, X, X, 0, Z, [('slit', -22, 8, 14, 18), ('dbl', 0, 8, 0, 9, D), ('slit', 22, 8, 14, 18)], [('door', -24, 4.4, 0, 8, D), ('hole', 20, 10, 0, 9), ('slit', 0, 8, 14, 18)], [('gate', 0, 14, 0, 12, dict(up=7)), ('slit', 22, 8, 14, 18)], [('door', 22, 4.4, 0, 8, D), ('slit', 0, 10, 14, 18)])
    # lid
    p.box('Concrete', -13, -13, 0, 13, 13, 5, 'zZ', True)
    for i in range(12):
        for j in range(12):
            x, y = -12 + 2 * i, -12 + 2 * j
            broken = (x - 5) ** 2 + (y - 5) ** 2 < 14
            m = 'Glow' if broken else ('Rust:white', 'Rust:yellow', 'Rust:wine', 'Rust:teal', 'Rust:white')[(3 * i + 5 * j + i * j) % 5]
            h = 5.05 if broken else 5.1 + .5 * ((i * 7 + j * 3) % 4 == 0)
            p.box(m, x, y, 5, x + 1.9, y + 1.9, h, 'z')
    p.box('Rust:dark', -13, -13, 5, 13, -12, 5.1, 'z'), p.rect('Concrete', -13, -13, 13, 13, 5.02)
    for a, c in (((-13, -13), (-3, -13)), ((3, -13), (13, -13)), ((13, -13), (13, 13)), ((-13, -13), (-13, 13)), ((-13, 13), (-3, 13)), ((3, 13), (13, 13))):
        b.rail((*a, 5), (*c, 5), True, 'Rust:yellow')
    b.flight(0, -19.6, 0, 5, 0, 5, 6.6, 'Rust:steel'), b.flight(0, 19.6, 180, 5, 0, 5, 6.6, 'Rust:steel')
    b.loot('Safe', -8, 8, 5.2, 20), b.loot('Corpse', 5, -7, 5.2, 70), b.loot('Crate', -8, -8, 5.2, 0), b.loot('AmmoBox', 9, 0, 5.2, 80)
    # rooms in the corners
    b.wall('x', 24, -33, -14, 0, 11, [('gap', -18, 6)]), b.wall('y', -14, 24, 33, 0, 11, [('hole', 28.6, 5, 0, 7.4)]), b.wall('x', -24, 14, 33, 0, 11, [('door', 28)]), b.wall('y', 14, -33, -24, 0, 11, [('door', -28.6)])
    b.put('Lockers', -31, 25.4, 0, 180), b.loot('Wardrobe', 20, -25.6, 0, 0), b.put('Desk', 29, -30, 0, 180), b.loot('MedCabinet', 32.8, -26, 0, -90), b.put('BarrelRad', -30, -30), b.put('BarrelRad', -27, -31), b.put('BarrelRad', -31, -26.6), b.put('Drums', 30, 14), b.loot('Toolbox', 26, 30, 0, 0), b.loot('Crate', -30, -14, 0, 90), b.loot('Corpse', 22, -12, 0, 30), b.put('Rubble', 20, 37, -.5, 0)
    b.flight(-30.4, 14, 180, 4, 0, 12, 14, 'Rust:steel'), b.flight(30.4, -16, 0, 4, 0, 12, 14, 'Rust:steel')
    for x, y, l in ((-24, -28, 0), (24, -28, 1), (24, 28, 1), (-24, 29, 0)):
        b.lamp(x, y, 10.9, l)
    b.part('B')
    p, g = b.p, 21
    for q in ((-33, -33, 33, -g), (-33, g, 33, 33), (-33, -g, -g, 0), (-g - 7, 0, -g, g), (g, -g, g + 7, 0), (g, -2, 33, g), (-33, 14, -28, g)):
        p.box('Rust:steel', q[0], q[1], 11, q[2], q[3], 12, '', True)
    for a, c in (((-g, -g), (g, -g)), ((-g, g), (g, g)), ((-g, -g), (-g, g)), ((g, -g), (g, g)), ((-28, 0), (-28, 14)), ((28, -16), (28, -2))):
        b.rail((*a, 12), (*c, 12), True, 'Rust:yellow')
    b.wall('x', 22, -20, 20, 12, 10, [('glass', -11, 12, 2, 8), ('gap', 0, 6), ('glass', 11, 12, 2, 8)], 0, 'Stucco:cream', 'Stucco:green'), b.wall('y', -20, 22.4, 33, 12, 10, [('door', 27)]), b.wall('y', 20, 22.4, 33, 12, 10, [('door', 27)])
    for i in range(6):
        x = -15 + i * 6
        p.box('Rust:olive', x - 2.4, 31, 12, x + 2.4, 33, 20, 'zY', True), p.box('Rust:cream', x - 2.2, 26.4, 12, x + 2.2, 28, 15, 'z', True) if i not in (2, 3) else None
        for k in range(5):
            p.box(('Rust:wine', 'Rust:exit', 'Rust:yellow', 'Rust:white')[(2 * i + k) % 4], x - 2 + .9 * k, 30.9, 16.6 + (k * i) % 3 * .8, x - 1.5 + .9 * k, 31, 17.1 + (k * i) % 3 * .8, 'Y')
    b.loot('Safe', -17.6, 30, 12, 90), b.loot('MedCabinet', 19.4, 30, 12, -90), b.loot('Corpse', 0, 29, 12, 90), b.loot('AmmoBox', 28, 28, 12, 0), b.loot('Toolbox', -28, -28, 12, 30), b.loot('Wardrobe', 28, -31.6, 12, 180), b.loot('Crate', 0, -29, 12, 10)
    b.lamp(-10, 28, 21, True), b.lamp(10, 28, 21, True), b.lamp(0, -28, 21, False), b.lamp(-28, -10, 21, True), b.lamp(28, 10, 21, True)
    b.part('C')
    b.flat(-X, -X, X, X, Z, .8, holes=[(-18, 18, -18, 18)])
    R = 26.4
    prof = [(R, 0), (R, 3)] + [(R * math.cos(a), 3 + R * .8 * math.sin(a)) for a in np.linspace(.12, math.pi / 2 - .02, 8)]
    with b.p.at(0, 0, Z):
        n = 24
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            for i in range(n):
                t0, t1 = TAU * i / n, TAU * (i + 1) / n
                if 3 < z0 < 15 and i in (3, 4) or z0 > 15 and i == 4:
                    continue                                 # hole in the dome
                c, s_, m = math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2), z1 - z0
                P = lambda k: [((r0 + k) * math.cos(t0), (r0 + k) * math.sin(t0), z0), ((r0 + k) * math.cos(t1), (r0 + k) * math.sin(t1), z0), ((r1 + k) * math.cos(t1), (r1 + k) * math.sin(t1), z1), ((r1 + k) * math.cos(t0), (r1 + k) * math.sin(t0), z1)]
                b.p.poly('Concrete', P(0), (c * m, s_ * m, r0 - r1)), b.p.poly('Stucco:white', P(-.8), (-c * m, -s_ * m, r1 - r0))
        b.p.lathe('Rust:yellow', [(R + .06, 1.4), (R + .06, 2.6)], n)
        for a in range(8):
            t = TAU * a / 8
            with b.p.at(R * math.cos(t), R * math.sin(t), 0, math.degrees(t)):
                b.p.solid(-1.6, -10, 0, .3, 10, 9), b.p.solid(-10, -8, 9, -1.6, 8, 17)
        b.p.solid(-16, -16, 21, 16, 16, 24)
    b.sign('x', -X, -1, 0, 10.4, 'REACTOR 1  -  AUTHORIZED ONLY', 40, 2.6, 'Rust:yellow', 'Rust:dark')
    return b


def Canteen():
    """workers' canteen: long tables, serving line, kitchen with cold room, sun deck on the roof"""
    b = Arch('Canteen', 75, 'Rust:white', 'plain', 'Tiles:sand', 'Stucco:mint')
    b.ground(-32, -20, 32, 20, 'Tiles:mint', 'Concrete')
    b.shell(-32, -20, 32, 20, 0, 12, [('shop', -24, 12), ('shop', -10, 12), ('dbl', 1, 7), ('shop', 12, 12), ('shop', 25, 11)], [('door', -24), ('win', -10), ('gate', 8, 9, 0, 9, dict(up=6)), ('win', 24)], [('door', -10), ('win', 12)], [('win', -8, 8), ('win', 12)])
    b.wall('x', 5, -31, 31, 0, 12, [('gap', -27, 5), ('hatch', -14, 12), ('hatch', 4, 12), ('door', 16), ('door', 26)]), b.wall('y', 20, 5.4, 19, 0, 12, [('door', 12.6)]), b.wall('y', -20, 5.4, 19, 0, 12, [('gap', 13, 5)])
    for x in (-23, -12, 11, 22):
        b.put('MessTable', x, -10, 0, 90)
    b.counter(-21, 1.4, 10, 2.8, mat='Rust:zinc'), b.put('PlantPot', -29.6, -17), b.loot('Corpse', 0, -5, 0, 20), b.loot('Toolbox', 29, 2.6)
    for x in (-15, -11, -4, 0):
        b.put('Stove', x, 18)
    b.put('Table', -10, 11.6), b.put('Table', 3, 11), b.put('Sink', 14, 18.4), b.put('FreezerChest', 25, 18), b.put('Fridge', 30, 9, 0, -90), b.put('StoreShelf', -30.8, 12, 0, 90), b.loot('Crate', -29, 17.6, 0, 0), b.loot('Safe', 22, 7.4, 0, 180), b.loot('MedCabinet', 12, 6, 0, 180), b.loot('Wardrobe', -18, 8, 0, 90)
    for x, y, l in ((-18, -10, 1), (16, -10, 0), (-6, 12, 1), (26, 12, 0)):
        b.lamp(x, y, 11, l)
    b.part('B')
    e = b.fire(32, 18, 12)
    b.flat(-32, -20, 32, 20, 12, 2.4, gaps=[('E', e, 4)], skin='Tiles:sand')
    for x, y in ((-20, -8), (-6, -10), (8, -6)):
        b.put('RoundTable', x, y, 12, 30)
        with b.p.at(x, y, 12):
            b.p.tube('Rust:steel', [(0, 0, 0), (0, 0, 9)], .12, 5), b.p.lathe('Stucco:rose' if x < 0 else 'Stucco:blue', [(5, 7.6), (0, 9.4)], 8), b.p.lathe('Stucco:rose' if x < 0 else 'Stucco:blue', [(0, 9.3), (5, 7.5)], 8)
    b.put('Bench', -26, 8, 12, 90), b.loot('AmmoBox', -28, 14, 12, 0), b.loot('Corpse', 14, 6, 12, 80), b.put('ACUnit', 2, 10, 12.4)
    b.sign('x', -20, -1, 1, 9.8, 'CANTEEN', 16, 2, 'Rust:teal', 'Rust:white')
    with b.p.at(-24, -19.4, 14.4):                           # plate, fork and knife on the roof edge
        b.p.box('Rust:steel', -.2, -.2, -2, .2, .2, 3)
        with b.p.at(0, -.3, 5.6, tilt=90):
            b.p.lathe('Rust:white', [(3, 0), (3, .4), (2, .3), (0, .3)], 18), b.p.lathe('Rust:white', [(0, -.1), (3, -.1)], 18)
        for x in (-4.2, 4.2):
            b.p.box('Rust:zinc', x - .3, -.4, 2.6, x + .3, 0, 6.4), b.p.box('Rust:zinc', x - .7, -.4, 6.4, x + .7, 0, 8.6)
    return b


def FireStation():
    """works fire brigade: three bays, sliding pole, crew floor, hose tower with a lookout"""
    b = Arch('FireStation', 76, 'Rust:white', 'Stone', 'Brick:red', 'Stucco:white')
    p = b.p
    b.ground(-30, -18, 26, 18, 'Concrete', 'Concrete'), b.ground(26, -18, 40, 4, 'Concrete', 'Concrete')
    G = dict(mat='Rust:wine', up=11)
    b.shell(-30, -18, 26, 18, 0, 14, [('gate', x, 12, 0, 11, dict(mat='Rust:wine', up=u)) for x, u in ((-21, 11), (-6, 6), (9, 11))] + [('door', 21)], [('win', -20, 7), ('door', -6), ('win', 8, 7)], [('win', -8), ('door', 8)], [('door', -2), ('win', 11)])
    b.wall('y', 16.6, -17, 17, 0, 14, [('gap', -8, 6), ('door', 8)]), b.wall('x', 6, -29, 16.2, 0, 14, [('gap', -18, 7), ('gap', 8, 7)])
    # fire engine
    with p.at(-6, -5, 0):
        for y in (-7, 6):
            for x in (-2.9, 2.9):
                with p.at(x, y, 1.6, 0, roll=90):
                    p.lathe('Rust:dark', [(0, -.5), (1.5, -.5), (1.5, .5), (0, .5)], 12)
        p.box('Rust:wine', -3.4, -10, 1.6, 3.4, -4.6, 8.4), p.box('Glass', -3, -10.1, 5, 3, -10, 7.8, 'Y'), p.box('Rust:wine', -3.4, -4.4, 1.6, 3.4, 9.4, 7.4), p.box('Rust:white', -3.5, -4.4, 3.6, 3.5, 9.4, 4.2), p.box('Rust:yellow', -2.6, -10.2, 2.4, -1.6, -10, 3.2, 'Y'), p.box('Rust:yellow', 1.6, -10.2, 2.4, 2.6, -10, 3.2, 'Y'), p.box('Stucco:blue', -2, -8, 8.4, 2, -7, 9)
        for x in (-1.2, 1.2):
            p.tube('Rust:zinc', [(x, -9, 9), (x, 9.6, 8.4)], .16, 5)
        for i in range(11):
            p.tube('Rust:zinc', [(-1.2, -8 + i * 1.7, 8.95 - i * .055), (1.2, -8 + i * 1.7, 8.95 - i * .055)], .1, 4)
        p.solid(-3.4, -10, 0, 3.4, 9.4, 8.4)
    b.put('Lockers', -26, 4.8), b.put('Lockers', 13, 4.8), b.put('Drums', -27, 0), b.loot('Toolbox', 14.6, 1, 0, -90), b.loot('Corpse', -16, -8, 0, 80), b.put('WorkBench', -22, 16.4), b.loot('Crate', -13, 15, 0, 0), b.loot('Wardrobe', 3, 16, 0, 0), b.put('Desk', 21, 15, 0, 0), b.loot('MedCabinet', 25.4, 4, 0, -90)
    h = b.ustair(33, -13.6, 0, 4, 0, 14, 8.6, 4)
    p.tube('Rust:yellow', [(8, 12, 0), (8, 12, 24)], .2, 8), p.solid(7.8, 11.8, 0, 8.2, 12.2, 24)
    b.wall('x', -17.5, 26, 40, 0, 14, [('win', 33, 5, 9, 12)], -1), b.wall('x', 3.5, 26, 40, 0, 14, [('win', 33, 4, 9, 12)], 1), b.wall('y', 39.5, -18, 4, 0, 14, [('door', -15.4)], 1)
    for x, y, l in ((-20, -8, 1), (6, -8, 0), (-16, 12, 0), (20, 0, 1)):
        b.lamp(x, y, 13, l)
    f = b.part('B')
    b.slab(-30, -18, 26, 18, 14, 'Parquet', holes=[(5.6, 10.4, 9.6, 14.4)]), b.rail((5.6, 9.6, 14), (5.6, 14.4, 14)), b.rail((5.6, 14.4, 14), (10.4, 14.4, 14)), None
    b.shell(-30, -18, 26, 18, 14, 12, [('win', x, 5) for x in (-24, -14, -4, 6, 18)], [('win', x, 5) for x in (-22, -8, 16)], [('win', -8), ('win', 8)], [('door', -15), ('win', 11)])
    b.wall('x', 0, -29, 25, 14, 12, [('gap', -22, 6), ('gap', 2, 6), ('door', 20)]), b.wall('y', 13, -17, -.4, 14, 12, [('gap', -8, 6)]), b.wall('y', -12, .4, 17, 14, 12, [('door', 5)])
    for i in range(4):
        b.put('Bed', -26 + i * 9, -13.6, 14, 180)
    b.put('Stove', -26, 16.4, 14), b.put('Fridge', -22, 16.2, 14), b.put('Table', -20, 8, 14), b.put('Sofa', 0, 15.6, 14), b.put('Billiard', -3, 7, 14, 90), b.put('Desk', 20, 14, 14), b.loot('Wardrobe', 10.6, -2, 14), b.loot('Safe', 23, 3, 14, -90), b.loot('MedCabinet', -14.6, 16.8, 14), b.loot('AmmoBox', 16, -4, 14, 0)
    b.lamp(-10, -9, 25, True), b.lamp(0, 9, 25, False), b.lamp(20, 9, 25, True)
    b.part('C')
    b.flat(-30, -18, 26, 18, 26, 2.4, gaps=[('E', -15, 5)]), b.loot('Crate', -10, 8, 26, 20), b.put('Sandbags', -8, -14, 26)
    for k, z in enumerate((14, 26, 38)):                     # hose tower
        if k:
            b.part('T%d' % k)
        b.slab(26, -18, 40, 4, z, 'Wood:old', holes=[h]), b.wall('x', -17.5, 26, 40, z, 12, [('win', 33, 4)] if k < 2 else [('hole', 33, 9, 3, 8)], -1), b.wall('x', 3.5, 26, 40, z, 12, [('win', 33, 4)] if k < 2 else [('hole', 33, 9, 3, 8)], 1), b.wall('y', 39.5, -18, 4, z, 12, [('win', -4)] if k < 2 else [('hole', -12, 6, 3, 8), ('hole', -3, 6, 3, 8)], 1)
        b.wall('y', 26.5, -18, 4, z, 12, () if k == 0 else [('door', -15)] if k == 1 else [('hole', -12, 6, 3, 8), ('hole', -3, 6, 3, 8)], -1) if k else None
        b.ustair(33, -13.6, 0, 4, z, z + 12, 8.6, 4) if k < 2 else None
    b.loot('AmmoBox', 36.6, -16, 38, 0), b.p.poly('Rust:wine', [(25, -19, 50), (41, -19, 50), (33, -7, 62)], (0, -1, 1)), b.p.poly('Rust:wine', [(25, 5, 50), (41, 5, 50), (33, -7, 62)], (0, 1, 1)), b.p.poly('Rust:wine', [(25, -19, 50), (25, 5, 50), (33, -7, 62)], (-1, 0, 1)), b.p.poly('Rust:wine', [(41, -19, 50), (41, 5, 50), (33, -7, 62)], (1, 0, 1)), b.p.box('Wood:old', 26, -18, 49, 40, 4, 50, '', True)
    b.sign('x', -18, -1, -6, 12, 'FIRE BRIGADE', 26, 2.4, 'Rust:cream', 'Rust:wine')
    return b


def TruckWorkshop():
    """repair shop for lorries: two pits to hide in, tyre store, engine room, parts counter"""
    b = Arch('TruckWorkshop', 77, 'Rust:teal', 'plain', 'Panel:mint', 'Stucco:white')
    b.g = .6
    P = [(-26, -20, -13, 9), (-4, 2, -13, 9)]
    pit_floor(b, -38, -20, 38, 20, P, 'Concrete')
    p = b.p
    b.shell(-38, -20, 38, 20, 0, 17, [('gate', -23, 14, 0, 13, dict(up=13)), ('gate', -1, 14, 0, 13, dict(up=9)), ('door', 14), ('win', 27, 9, 3, 11)], [('steel', -26, 12, 5, 13), ('door', -10), ('gate', 6, 13, 0, 12, dict(up=12)), ('win', 27, 7)], [('steel', -4, 12, 5, 13), ('door', 13)], [('door', 9), ('win', -10, 8)])
    for a, c, d, e in P:                                     # steps at the north end of each pit
        b.flight((a + c) / 2, e - 6.6, 0, 5.6, -4.2, 0, 6.6, 'Concrete', '')
    b.p.box('Rust:yellow', -26.4, -13.4, .02, -26, 9, .3), p.box('Rust:yellow', -20, -13.4, .02, -19.6, 9, .3), p.box('Rust:yellow', -4.4, -13.4, .02, -4, 9, .3), p.box('Rust:yellow', 2, -13.4, .02, 2.4, 9, .3)
    b.loot('Crate', -23, -10, -4.2, 0), b.loot('Toolbox', -1, -10.6, -4.2, 0), b.loot('Corpse', -1, -5, -4.2, 90)
    b.wall('y', 10, -19, 19, 0, 17, [('gap', -9, 7), ('door', 13)]), b.wall('x', 3, 10.4, 37, 0, 17, [('hatch', 20, 8), ('door', 31)])
    b.put('TireRow', -12, -17, 0, 0), b.put('TirePile', -34, -15), b.put('TirePile', -33, 17), b.put('WorkBench', -26, 18), b.put('WorkBench', -34, 5, 0, 90), b.put('Drums', 6.6, -17), b.put('CarC', -12, -4, 0, 4), b.put('Pallets', 17, -14), b.loot('Toolbox', 6, 8, 0, 90), b.loot('Corpse', -30, -4, 0, 20)
    for x in (16, 22, 28):
        b.put('StoreRack', x + 2, 11, 0, 90)
    b.put('Desk', 27, -8, 0, 0), b.put('Files', 36, -4, 0, -90), b.put('Sofa', 33, -17, 0, 180), b.loot('Safe', 35, 17, 0, 0), b.loot('Wardrobe', 12.4, 0, 0, 90), b.loot('Crate', 12.6, 17, 0, 0), b.loot('MedCabinet', 26, 2.4, 0, 0)
    for x, y, l in ((-23, 0, 1), (-1, 0, 0), (24, -9, 1), (24, 11, 0)):
        b.lamp(x, y, 16, l, 3, .6)
    b.part('B')
    e = b.fire(-38, 8, 17, -1, 0, -1)
    b.flat(-38, -20, 38, 20, 17, 2, gaps=[('W', e, 4)], skin='Panel:mint'), b.loot('AmmoBox', 24, 8, 17, 30), b.put('ACUnit', 10, -8, 17.4)
    b.sign('x', -20, -1, -12, 13.6, 'TRUCK REPAIR', 30, 3, 'Rust:white', 'Rust:teal')
    return b


def CoalTower():
    """sorting tower for coal: five open steel decks, chutes, and a closed conveyor that runs from the ground to the top. Best view of the plant"""
    b = Arch('CoalTower', 78, 'Rust:steel', None, 'Rust:rust', 'Rust:rust')
    X, H = 14, 13
    b.ground(-X, -X, X, X, 'Concrete', 'Concrete')
    lv = [0, 13, 25, 37, 49]
    for k, z in enumerate(lv[1:] + [61]):
        h = z - lv[k]
        if k:
            b.part('ABCDEFG'[k])
        b.ustair(-6, -4, 0, 3.6, lv[k], z, 8.6, 4) if k < 4 else None
        for x in (-13.2, 13.2):
            for y in (-13.2, 13.2):
                b.column(x, y, lv[k], z - 1, .7, 'Rust:steel', True)
        for q in (-1, 1):                                    # cross braces
            beam(b.p, 'Rust:steel', (-13, q * 13.2, lv[k]), (13, q * 13.2, z - 1), .24), beam(b.p, 'Rust:steel', (q * 13.2, -13, lv[k]), (q * 13.2, 13, z - 1), .24)
        if k in (1, 2, 3):                                   # sheet walls, more holes higher up
            for ax, pos, o in (('x', -13.6, -1), ('x', 13.6, 1), ('y', -13.6, -1), ('y', 13.6, 1)):
                if ax == 'y' and o > 0 and k == 3:
                    b.rail((13.6, -13, lv[k]), (13.6, -5, lv[k])), b.rail((13.6, 5, lv[k]), (13.6, 13, lv[k]))
                    continue
                for a, c in ((-13, -5), (-5, 4), (4, 13)):
                    if (k * 3 + int(a) + o + (ax == 'x')) % 3:
                        with b.on(ax, pos, o, (a + c) / 2, lv[k]):
                            corrugated(b.p, 'Rust:rust', -(c - a) / 2, (c - a) / 2, 0, 0, 10.6, .15, .9), b.p.solid(-(c - a) / 2, -.2, 0, (c - a) / 2, .2, 10.6)
                    else:
                        b.rail(*(((a, pos, lv[k]), (c, pos, lv[k])) if ax == 'x' else ((pos, a, lv[k]), (pos, c, lv[k]))))
        if z < 60:
            b.slab(-X, -X, X, X, z, 'Rust:steel', 'Rust:steel', holes=[(-9.85, -2.15, -4, 8.6)])
        else:
            b.p.box('Rust:rust', -X - 1, -X - 1, z - 1, X + 1, X + 1, z, '', True)
    for q in ((-13.4, -13.4, 13.4, -13.4), (-13.4, 13.4, 13.4, 13.4), (-13.4, -13.4, -13.4, 13.4), (13.4, -13.4, 13.4, 13.4)):
        b.rail((q[0], q[1], 49), (q[2], q[3], 49))
    for x, y in ((4, 6), (8, -4)):                           # chutes
        with b.p.at(x, y, 25.1):
            b.p.box('Rust:dark', -2.4, -2.4, 0, 2.4, 2.4, 4, 'z', True)
    b.put('Drums', 9, 9), b.loot('Toolbox', 10, -10, 0, 0), b.loot('Crate', 8, 10, 13, 20), b.loot('Corpse', 6, -8, 13, 70), b.loot('AmmoBox', 10, -10, 25, 0), b.loot('Toolbox', -11, 11, 25, 0), b.loot('Safe', 9, 11, 37, 0), b.loot('Corpse', -10, -10, 37, 40), b.loot('AmmoBox', 8, 6, 49, 60), b.loot('Crate', -10, 11, 49, 0), b.put('Sandbags', 0, -11, 49)
    b.part('Conv')                                           # conveyor bridge, 0 to 37
    b.flight(74.4, 0, 90, 7, -.5, 37, 60.8, 'Rust:steel', '')
    p, n = b.p, 6
    for i in range(n):
        x0, x1 = 74.4 - 60.8 * i / n, 74.4 - 60.8 * (i + 1) / n
        z0, z1 = -.5 + 37.5 * i / n, -.5 + 37.5 * (i + 1) / n
        for q in (-1, 1):
            y = q * 3.7
            if i % 3 != 1:
                for g in (-1, 1):
                    p.poly('Rust:rust', [(x0, y + g * .05, z0), (x1, y + g * .05, z1), (x1, y + g * .05, z1 + 8), (x0, y + g * .05, z0 + 8)], (0, g, 0))
            b.rail((x0, y * .97, z0), (x1, y * .97, z1), False)
        if i and i % 3 != 1:
            for g in (-1, 1):
                p.poly('Rust:rust', [(x0, -3.9, z0 + 8 + .05 * g), (x0, 3.9, z0 + 8 + .05 * g), (x1, 3.9, z1 + 8 + .05 * g), (x1, -3.9, z1 + 8 + .05 * g)], (37.5 * g, 0, 60.8 * g))
        if i:
            for q in (-1, 1):
                beam(p, 'Rust:steel', (x0, q * 3.2, z0 - 1), (x0 + 1, q * 5, -.5), .4), p.solid(x0, q * 4 - .5, -.5, x0 + 1, q * 4 + .5, z0 - 2)
    b.keep.append((14, -8, 84, 8)), b.keep.append((14, -28, 36, -10))
    return b


def PaintShop():
    """four spray booths, each in its colour, drying tunnel, drum store that burns well"""
    b = Arch('PaintShop', 79, 'Rust:white', 'plain', 'Panel:red', 'Tiles:grey')
    b.ground(-36, -20, 36, 20, 'Concrete', 'Concrete')
    b.shell(-36, -20, 36, 20, 0, 15, [('gate', -26, 12, 0, 11, dict(up=11)), ('door', -10), ('steel', 6, 12, 4, 11), ('gate', 26, 12, 0, 11, dict(up=6))], [('door', -26), ('steel', -8, 12, 4, 11), ('gate', 10, 12, 0, 11, dict(up=11)), ('door', 28)], [('door', 0), ('win', 12)], [('win', -10), ('door', 6)])
    p = b.p
    C = ('Rust:teal', 'Rust:yellow', 'Rust:wine', 'Rust:exit')
    for i, c in enumerate(C):                                # booths along the south side
        x = -14 + i * 11
        p.rect(c, x - 4.8, -14, x + 4.8, -1, .06), p.box('Tiles:grey', x - 5.4, -16, 0, x - 5, 0, 10, 'z', True), p.box('Tiles:grey', x + 5, -16, 0, x + 5.4, 0, 10, 'z', True) if i == 3 else None
        for k in range(5):
            u, v, w = b.rng.uniform(-4, 2), b.rng.uniform(1, 7), b.rng.uniform(.6, 2)
            p.box(c, x - 4.98, -14 + k * 2.6, v, x - 4.9, -14 + k * 2.6 + w, v + w, 'x')
        b.lamp(x, -8, 14, i % 2 == 0)
    b.put('CarA', -14, -7), b.put('CarB', 8, -7), b.put('CarC', 19, -8), b.loot('Toolbox', 0, -10, 0, 20), b.loot('Corpse', -3, -4, 0, 60)
    p.box('Rust:zinc', -20, 4, 0, 14, 4.6, 10, 'z', True), p.box('Rust:zinc', -20, 13, 0, 0, 13.6, 10, 'z', True), p.box('Rust:zinc', -20, 4, 9.4, 14, 13.6, 10, '', True)                     # drying tunnel
    for x in range(-18, 13, 6):
        p.box('Glow' if x % 4 == 0 else 'Rust:dark', x, 4.6, 7.4, x + 3, 4.9, 8, 'y'), None
    b.loot('Crate', -8, 9, 0, 30), b.loot('AmmoBox', -16, 17, 0, 0), b.put('Drums', 19, 16), b.put('Drums', 24, 11), b.put('Drums', 32, 14), b.put('Pallets', 32, -4) , b.loot('Wardrobe', -34, 7, 0, 90), b.put('WorkBench', -34, -10, 0, 90), b.loot('Safe', 20, 5, 0, 0), b.loot('MedCabinet', -20.4, 9, 0, 90)
    b.part('B')
    e = b.fire(36, -2, 15, 1)
    b.flat(-36, -20, 36, 20, 15, 2.2, gaps=[('E', e, 4)], skin='Panel:red'), b.loot('Crate', -20, 10, 15, 50)
    for i, x in enumerate((-14, -3, 8, 19)):                 # exhaust pipes in the colours of the booths
        with b.p.at(x, -8, 15):
            b.p.lathe(C[i], [(1.8, 0), (1.8, 9), (2.6, 9.4), (2.6, 10.4), (0, 11.6)], 12), b.p.solid(-1.6, -1.6, 0, 1.6, 1.6, 10)
    b.sign('x', -20, -1, -4, 12, 'PAINT SHOP', 26, 2.6, 'Rust:white', 'Rust:wine')
    return b
