"""Buildings of the Residential Block: every function draws one of a kind. Front to -y, see arch.py."""
import math
import numpy as np
from arch import Arch, TAU
from facade import frame, pane, corrugated
from block_north import text


def Pub():
    """THE LAST DROP: bar with two rooms, kitchen and beer store, guest rooms above"""
    b = Arch('Pub', 31, 'Wood:brown', 'Stone', 'Brick:white', 'Stucco:cream')
    p = b.p
    b.ground(-24, -16, 24, 18, 'Parquet')
    b.shell(-24, -16, 24, 18, 0, 12, [('arch', -17, 6), ('dbl', -6, 7), ('arch', 6, 6), ('arch', 17, 6)], [('door', -18), ('win', -4, 6), ('door', 14)], [('win', -6, 6)], [('win', -7, 6)])
    b.wall('x', 5, -23, 23, 0, 12, [('gap', -4, 6), ('door', 17)]), b.wall('y', 8, -15, 4.6, 0, 12, [('gap', -9, 6)]), b.wall('y', 9, 5.4, 17, 0, 12, [('door', 12)]), b.wall('y', -11, 5.4, 17, 0, 12, [('door', 9.4)])
    b.counter(-22, -3, -9, -1.4), b.counter(-9.4, -3, -8, 1), b.row('BarStool', -21, -4.6, 2.8, 0, 5), p.box('Wood:brown', -22, 3.2, 0, -9, 4.6, 9, '', True)
    for i in range(16):
        with p.at(-21 + 1.5 * (i % 8), 3, 4 + 2.4 * (i // 8)):
            p.lathe(('Rust:exit', 'Rust:yellow', 'Rust:wine')[i % 3], [(.25, 0), (.25, .9), (.1, 1.2), (.1, 1.6), (0, 1.6)], 7)
    b.put('RoundTable', -18, -11, 0, 20), b.put('RoundTable', 0, -9, 0, 50), b.put('Piano', -1, 3.2), b.put('Billiard', 16, -6, 0, 90), b.put('Sofa', 21.8, 0, 0, -90), b.put('Television', 22, -12, 0, -90)
    b.put('Stove', 0, 16.6), b.put('Stove', 3, 16.6), b.put('Sink', -8, 16.6), b.put('Table', 2, 10), b.put('Fridge', 7.4, 8, 0, -90), b.put('Drums', -19, 8), b.put('StoreShelf', -22, 14, 0, 90)
    b.loot('Corpse', -14, .6, 0, 90), b.loot('Safe', -13.4, 16, 0, 0), b.loot('Crate', -18, 13, 0, 30), b.loot('Toolbox', 5, 6.6)
    h = b.ustair(18.4, 8, 0, 3.6, 0, 12, 5.6, 3.2, 'Wood:old')
    for x, y, l in ((-15, -9, 1), (2, -10, 0), (16, -6, 1), (0, 11, 0)):
        b.lamp(x, y, 11, l)
    b.part('B')
    b.slab(-24, -16, 24, 18, 12, 'Parquet', holes=[h]), b.shell(-24, -16, 24, 18, 12, 11, [('win', x, 5) for x in (-17, -6, 6, 17)], [('win', -16), ('win', -2)], [('win', -6)], [('win', -8)], skin='Stucco:cream')
    b.wall('x', -1, -23, 23, 12, 11, [('door', -13), ('door', 2), ('door', 18)]), b.wall('x', 5.5, -23, 13.6, 12, 11, [('door', -14), ('door', 1)])
    for x in (-8, 9):
        b.wall('y', x, -15, -1.4, 12, 11)
    b.wall('y', -5, 5.9, 17, 12, 11), b.rail((h[0], h[2], 12), (h[0], h[3], 12))
    for x in (-19, -3, 13):
        b.put('HotelBed', x, -10, 12, 180)
    b.put('Desk', -11, -13, 12, 180), b.put('Bath', -20, 14, 12, 90), b.put('Toilet', -10, 16.6, 12), b.put('Sofa', 3, 16, 12), b.put('Bookcase', 10, 16.8, 12), b.loot('Wardrobe', 5, -14.6, 12, 180), b.loot('Safe', 21, -13, 12, 180), b.loot('Corpse', -15, -5, 12, 10), b.loot('MedCabinet', -14, 17, 12)
    for x in range(-24, 25, 6):                              # timber frame of the upper storey
        if abs(x) % 12 == 0:
            for y in (-16.12, 18.12):
                b.p.box('Wood:bark', x - .4, y - .12, 11.6, x + .4, y + .12, 23)
    for z in (11.8, 22.2):
        b.p.box('Wood:bark', -24.2, -16.3, z, 24.2, -15.9, z + .8), b.p.box('Wood:bark', -24.2, 17.9, z, 24.2, 18.3, z + .8)
    b.lamp(-1, 2.4, 22, True)
    b.part('C'), b.slab(-24, -16, 24, 18, 23, 'Wood:old'), b.gable(-24, -16, 24, 18, 23, 13, 'x', 'Rust:wine', 2)
    b.sign('x', -16, -1, 0, 10.4, 'THE LAST DROP', 26, 2, 'Rust:exit', 'Rust:cream')
    with b.p.at(-24, -18.6, 14):                             # hanging sign: a tankard
        b.p.tube('Rust:dark', [(0, 2.4, 3), (0, -1.4, 3)], .12, 5), b.p.lathe('Rust:yellow', [(0, 0), (1.1, 0), (1, 2.2), (0, 2.2)], 10), b.p.lathe('Stucco:white', [(1.05, 2.2), (1.2, 2.6), (0, 2.8)], 10), b.p.tube('Rust:yellow', [(1, 0, 1.8), (1.8, 0, 1.6), (1.8, 0, .6), (1, 0, .5)], .14, 5)
    return b


def Laundry():
    """laundromat: two rows of machines behind a glass front, boiler and ironing room at the back"""
    b = Arch('Laundry', 32, 'Rust:steel', 'plain', 'Tiles:mint', 'Tiles:grey')
    b.ground(-20, -15, 20, 17, 'Tiles:grey', 'Concrete')
    b.shell(-20, -15, 20, 17, 0, 12, [('shop', -11, 14, .8, 9.6), ('dbl', 2, 7), ('shop', 13, 11, .8, 9.6)], [('door', -14), ('gate', 12, 9, 0, 9, dict(up=6))], [('win', -6)], ())
    b.wall('x', 4, -19, 19, 0, 12, [('gap', -7, 5), ('door', 15)]), b.wall('y', 3, 4.4, 16, 0, 12, [('door', 9)])
    b.row('WashMachine', -18, 2.4, 3.3, 0, 3), b.row('WashMachine', -2, 2.4, 3.3, 0, 4), b.row('WashMachine', -13, -5, 3.3, 0, 7), b.row('WashMachine', -13, -7.8, 3.3, 0, 7, 0, 180)
    b.put('Bench', -10, -12.6, 0, 180), b.counter(14, -8, 15.4, -1, mat='Tiles:teal'), b.loot('Corpse', 17.4, -5, 0, 0), b.loot('Safe', 18, 2, 0, -90)
    b.put('Drums', 7, 13.4), b.put('StoreRack', -17.4, 9, 0, 90), b.put('StoreRack', -5, 13, 0, 0), b.loot('Toolbox', 17, 7), b.loot('Crate', -8, 9, 0, 0), b.loot('Wardrobe', 0, 15.6, 0, 0)
    for x, y, l in ((-10, -10, 1), (8, -3, 1), (-9, 10, 0), (12, 10, 0)):
        b.lamp(x, y, 11, l)
    b.part('B')
    e = b.fire(20, 15, 12)
    b.flat(-20, -15, 20, 17, 12, 2.4, gaps=[('E', e, 4)], skin='Tiles:mint'), b.loot('AmmoBox', -14, 10, 12, 30)
    for x in (-8, 4):
        b.p.box('Rust:zinc', x - 2.6, 4, 12, x + 2.6, 9, 15, 'z', True)
    b.sign('x', -15, -1, 0, 10, 'LAUNDROMAT', 24, 2.4, 'Rust:teal', 'Rust:white')
    with b.p.at(14, -14, 14.6):                              # soap bubbles
        for x, z, r in ((0, 2, 2), (2.4, 4.4, 1.3), (-1.8, 5, 1), (.6, 6.6, .8)):
            with b.p.at(x, 0, z):
                b.p.lathe('Stucco:blue', [(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], 12)
    return b


def Kindergarten():
    """LITTLE STAR: U round a yard: play room, nap room, dining room, all low and bright"""
    b = Arch('Kindergarten', 33, 'Wood:white', 'Stucco:white', 'Stucco:yellow', 'Stucco:mint')
    p = b.p
    b.ground(-46, -26, -18, 20, 'Parquet'), b.ground(18, -26, 46, 20, 'Parquet'), b.ground(-18, -2, 18, 20, 'Tiles:mint')
    b.wall('x', -25.5, -46, -18, 0, 11, [('win', -38, 8, 2, 8.6), ('win', -26, 8, 2, 8.6)], -1), b.wall('x', -25.5, 18, 46, 0, 11, [('win', 26, 8, 2, 8.6), ('win', 38, 8, 2, 8.6)], -1)
    b.wall('x', 19.5, -46, 46, 0, 11, [('win', -39, 6), ('door', -28), ('win', -10, 6), ('door', 0), ('win', 10, 6), ('door', 30), ('win', 40, 6)], 1), b.wall('x', -1.5, -18, 18, 0, 11, [('win', -11, 7, 2, 8.6), ('dbl', 0, 8), ('win', 11, 7, 2, 8.6)], -1)
    b.wall('y', -45.5, -26, 20, 0, 11, [('win', -16, 8), ('win', 8, 8)], -1), b.wall('y', 45.5, -26, 20, 0, 11, [('win', -16, 8), ('win', 8, 8)], 1)
    b.wall('y', -18.5, -26, -2, 0, 11, [('win', -19, 6), ('door', -9)], 1), b.wall('y', 18.5, -26, -2, 0, 11, [('win', -19, 6), ('door', -9)], -1), b.wall('y', -18.5, -2, 19, 0, 11, [('gap', 3, 6), ('door', 14)]), b.wall('y', 18.5, -2, 19, 0, 11, [('gap', 3, 6), ('door', 14)])
    b.wall('x', 0, -45, -19, 0, 11, [('gap', -26, 6)]), b.wall('x', 0, 19, 45, 0, 11, [('door', 26)]), b.wall('x', 9, -18, 18, 0, 11, [('door', -13), ('gap', 0, 6), ('door', 13)])
    for x, y in ((-40, -18), (-30, -14), (-38, -7)):         # play room, wardrobe
        b.put('Toys', x, y, 0, 20 * x)
    b.put('Blackboard', -45, -9, 0, 90), b.put('Lockers', -42, 18.4), b.put('Lockers', -35, 18.4), b.put('Bench', -34, 7), b.put('Bench', -40, 7), b.loot('Wardrobe', -44, 3, 0, 90), b.loot('Corpse', -25, -20, 0, 40)
    for i in range(8):                                       # nap room
        b.put('Cot', 23 + 6 * (i % 4), -20 + 11 * (i // 4), 0, 0 if i // 4 else 180)
    b.put('Pram', 42, -4, 0, 60), b.loot('MedCabinet', 34, -.5), b.loot('Safe', 43.6, -14, 0, -90), b.put('LabTable', 38, 6), b.put('LabTable', 28, 10), b.put('Desk', 42, 15, 0, -90), b.put('Files', 36, 18.6)
    b.put('Stove', -14, 18.4), b.put('Stove', -10.6, 18.4), b.put('Fridge', 14, 18.2), b.put('Sink', 8, 18.4), b.put('Table', -6, 14), b.loot('Crate', 9, 12, 0, 80), b.loot('Toolbox', -16, 11)
    b.put('Toys', -8, 3), b.put('Toys', 9, 4, 0, 60), b.put('SeatRow', -12, .2, 0, 180), b.put('SeatRow', 12, .2, 0, 180)
    for x, y, l in ((-32, -13, 1), (-32, 10, 0), (32, -13, 0), (32, 10, 1), (0, 3, 1), (0, 14, 0)):
        b.lamp(x, y, 10, l)
    b.dirt(-44, -24, 44, 18, 0, 6)
    b.part('B')
    for x0, x1, m in ((-46, -18, 'Rust:wine'), (18, 46, 'Rust:teal')):
        b.slab(x0, -26, x1, 20, 11, 'Wood:old'), b.gable(x0, -26, x1, 20, 11, 9, 'y', m, 2, skin='Stucco:yellow')
    b.flat(-18, -2, 18, 20, 11, 0), b.p.box('Stucco:blue', -18, -2.3, 10.4, 18, -1.9, 12.4), b.p.box('Concrete', -6, -7, 9.8, 6, -2, 10.6, '', True)
    for i, (x, c) in enumerate(((-5, 'Rust:wine'), (5, 'Rust:teal'))):     # porch on two giant pencils
        with b.p.at(x, -6, 0):
            b.p.lathe(c, [(.8, 1.6), (.8, 9.8)], 6), b.p.lathe('Stucco:cream', [(.2, .6), (.8, 1.6)], 6), b.p.lathe('Rust:dark', [(0, 0), (.2, .6)], 6), b.p.solid(-.7, -.7, 0, .7, .7, 9.8)
    b.sign('x', -7, -1, 0, 10.7, 'LITTLE STAR', 16, 2.4, 'Rust:yellow', 'Rust:wine')
    for x in (-32, 32):                                      # painted suns
        with b.p.at(x, -26.1, 14.4, tilt=90):
            b.p.lathe('Rust:yellow', [(2.2, 0), (2.2, .2), (0, .3)], 16)
            for k in range(8):
                with b.p.at(rot=45 * k):
                    b.p.box('Rust:yellow', 2.6, -.25, 0, 4, .25, .2)
    return b


def Bathhouse():
    """public baths: empty swimming pool under a glass vault, showers, steam room, boiler; deep end = trap with loot"""
    b = Arch('Bathhouse', 34, 'Rust:steel', 'stone1', 'Tiles:teal', 'Tiles:grey')
    p, b.g = b.p, 4.4
    X, Y = 38, 26
    H = (-14, -14, 18, 12)                                   # the pool: x0 y0 x1 y1
    for q in ((-X, -Y, X, H[1]), (-X, H[3], X, Y), (-X, H[1], H[0], H[3]), (H[2], H[1], X, H[3])):
        p.rect('Tiles:grey', q[0], q[1], q[2], q[3], .02), p.solid(q[0], q[1], -4.6, q[2], q[3], 0)
    b.foot.append((-X, -Y, X, Y))
    from facade import block
    for ax, pos, o, L in (('x', -Y, -1, X), ('x', Y, 1, X), ('y', -X, -1, Y), ('y', X, 1, Y)):
        with b.on(ax, pos, o):
            block(p, 'Stone', -L - .5, L + .5, -5.4, 0, 0, -.5, .12, 0)
    p.rect('Tiles:mint', H[0], H[1], H[2], H[3], -4.2), p.solid(H[0], H[1], -4.6, H[2], H[3], -4.2)
    for a, c, n in (((H[0], H[1]), (H[2], H[1]), (0, 1, 0)), ((H[0], H[3]), (H[2], H[3]), (0, -1, 0)), ((H[0], H[1]), (H[0], H[3]), (1, 0, 0)), ((H[2], H[1]), (H[2], H[3]), (-1, 0, 0))):
        p.poly('Tiles:mint', [(*a, -4.2), (*c, -4.2), (*c, .02), (*a, .02)], n)
    b.flight(H[0] + 7.2, -1, 90, 10, -4.2, 0, 7.2, 'Tiles:mint', '')
    p.rect('Water', 4, -13.6, 17.6, 11.6, -3.9)
    b.loot('Corpse', 5, 6, -4.2, 40), b.loot('Safe', 15, -11, -4.2, 180), b.loot('Crate', 13, 9.6, -4.2, 20)
    b.shell(-X, -Y, X, Y, 0, 13, [('arch', x, 6) for x in (-32, -21)] + [('dbl', -8, 7), ('dbl', 4, 7)] + [('arch', x, 6) for x in (16, 25, 33)], [('slit', -30, 7), ('door', -20), ('steel', 0, 12, 4, 11), ('steel', 14, 10, 4, 11), ('gate', 30, 9, 0, 9, dict(up=6))], [('slit', -10, 8), ('door', 8)], [('slit', -8, 8), ('slit', 12, 6)])
    b.wall('x', -18, -37, 37, 0, 13, [('door', -31), ('gap', -4, 8), ('gap', 12, 6), ('door', 32)]), b.wall('y', -18, -17.6, 25, 0, 13, [('gap', -6, 6), ('gap', 17, 5)]), b.wall('y', 23, -17.6, 25, 0, 13, [('door', -8), ('gap', 18, 6)])
    b.wall('x', 4, -37, -18.4, 0, 13, [('gap', -30, 5)]), b.wall('x', 6, 23.4, 37, 0, 13, [('door', 30)])
    b.counter(-2, -22, 0, -19, mat='Tiles:teal'), b.put('SeatRow', 21, -24.4, 0, 180), b.put('PlantPot', 9.6, -24)
    for i in range(3):
        b.put('Lockers', -36.4, -13 + i * 6.3, 0, 90), b.put('Lockers', -27, -13 + i * 6.3, 0, 90) if i < 2 else 0
    b.put('Bench', -23, -12, 0, 90), b.loot('Wardrobe', -25, 2.6)
    for i in range(4):                                       # showers
        x = -34 + i * 4.6
        p.box('Tiles:mint', x + 2.2, 19.5, 0, x + 2.5, 25, 7, 'z', True), p.tube('Rust:zinc', [(x, 24.8, 0), (x, 24.8, 8), (x, 23.4, 8.4)], .12, 5)
    b.put('Basin', -36.6, 13, 0, 90), b.put('Basin', -36.6, 16.4, 0, 90), b.loot('MedCabinet', -26, 4.6, 0, 180), b.loot('Corpse', -28, 13, 0, 80)
    for z, y in ((2, 3.4), (4, 5.2)):                        # steam room benches
        p.box('Wood:old', 36.8 - z * .9, -16, 0, 36.8, 4, z, 'z', True)
    b.put('Stove', 26, 4.4), b.loot('Corpse', 29, -10, 0, 20), b.put('Drums', 34, 20), b.put('WorkBench', 35.6, 13, 0, -90), b.loot('Toolbox', 25, 12, 0, 90), b.loot('Crate', 26, 23)
    for x, y in ((-16, -15.6), (20.6, -15.6), (-16, 14), (20.6, 14)):
        b.column(x, y, 0, 13, .9, 'Tiles:mint', True)
    for x, y, l in ((-28, -8, 1), (-28, 14, 0), (30, -6, 1), (30, 14, 0), (4, -22, 1)):
        b.lamp(x, y, 12, l)
    b.part('B')
    e = b.fire(38, 24, 13, 1, -4)
    b.flat(-X, -Y, -18, Y, 13, 2.4, gaps=[('E', 0, 60)]), b.flat(23, -Y, X, Y, 13, 2.4, gaps=[('E', e, 4), ('W', 0, 60)]), b.flat(-18, -Y, 23, -18, 13, 2.4, gaps=[('N', 2.5, 60), ('W', -22, 20), ('E', -22, 20)])
    b.barrel(-18, -18, 23, Y, 13, 13, 'Rust:zinc', 'Stucco:white', 10, 'Stucco:white')
    for y in range(-14, 26, 9):                              # skylights in the vault
        for q in (-1, 1):
            with b.p.at(2.5 + q * 8.5, y, 24.7, 0, roll=q * 27):
                b.p.box('Rust:white', -3, -2.6, 0, 3, 2.6, .8, 'z'), b.p.box('Glass', -2.6, -2.2, .8, 2.6, 2.2, .9, 'z')
    b.loot('AmmoBox', -28, -10, 13, 20), b.loot('Crate', 31, 12, 13, 60)
    b.sign('x', -26, -1, 0, 11.6, 'PUBLIC BATHS', 34, 3, 'Rust:white', 'Rust:teal'), b.steps('x', -26, -1, -2, 20, 4.4), b.steps('x', 26, 1, -20, 5, 4.4), b.steps('y', -38, -1, 8, 5, 4.4), b.steps('x', 26, 1, 30, 9, 4.4)
    return b


def PostOffice():
    """counters with hatches, wall of boxes, sorting room with a loading ramp, telephone exchange above"""
    b = Arch('PostOffice', 35, 'Wood:brown', 'stone0', 'Brick:red', 'Stucco:cream')
    p, b.g = b.p, 2.4
    b.ground(-28, -18, 28, 20, 'Tiles:sand', g=4)
    b.shell(-28, -18, 28, 20, 0, 13, [('arch', x, 6) for x in (-21, -11)] + [('dbl', 0, 8)] + [('arch', x, 6) for x in (11, 21)], [('gate', -18, 12, 0, 10, dict(up=7)), ('door', -4), ('win', 8, 6), ('win', 20, 6)], [('win', -9), ('win', 10)], [('door', -9), ('win', 11)])
    b.wall('x', -2, -27, 27, 0, 13, [('hatch', -19, 7), ('hatch', -9, 7), ('door', 2), ('hatch', 12, 7)]), b.wall('y', 6, -1.6, 19, 0, 13, [('door', 4)]), b.wall('x', 9, 6.4, 27, 0, 13, [('door', 10), ('gap', 23, 5)])
    for y in (-14, -7.8):
        b.put('DepositBoxes', -26.6, y, 0, 90)
    b.put('Bench', -8, -12, 0, 180), b.put('Bench', 10, -12, 0, 180), b.put('PlantPot', 5, -15.6), b.loot('Corpse', -14, -10, 0, 70)
    b.row('Desk', -19, 2, 10, 0, 2, 0, 180), b.put('Desk', 12, 2, 0, 180), b.put('Files', 24, 7.4), b.loot('Safe', 26, 4, 0, -90)
    for i in range(3):
        b.put('StoreShelf', -25 + i * 9, 9, 0, 0), b.put('StoreShelf', -25 + i * 9, 7.4, 0, 180)
    b.put('Pallets', -10, 15), b.loot('Crate', -24, 14, 0, 20), b.loot('Crate', 3, 10, 0, 80), b.loot('Toolbox', 1, 17.6), b.put('Sofa', 10, 17.6), b.put('Table', 16, 13), b.put('Lockers', 24, 18.4)
    h = b.ustair(23.4, -13.4, 0, 3.2, 0, 13, 6.4, 3.6)
    for x, y, l in ((-15, -10, 1), (8, -10, 1), (-14, 10, 0), (15, 4, 0), (16, 14, 1)):
        b.lamp(x, y, 12, l)
    b.steps('x', -18, -1, 0, 12, 2.4), b.steps('x', 20, 1, -4, 5, 2.4), b.steps('y', 28, 1, -9, 5, 2.4)
    p.box('Concrete', -26, 20, -2.6, -10, 27, 0, 'z', True), b.flight(-6.4, 23.5, 90, 6.6, -2.4, 0, 3.6, 'Concrete', '')
    b.part('B')
    b.slab(-28, -18, 28, 20, 13, 'Parquet', holes=[h]), b.shell(-28, -18, 28, 20, 13, 12, [('tall', x, 5) for x in (-21, -11, 0, 11, 21)], [('win', x, 5) for x in (-20, -7, 7, 20)], [('win', -9), ('win', 10)], [('win', -9), ('win', 11)])
    b.wall('y', 11, -17, 19, 13, 12, [('gap', -6, 6), ('door', 13)]), b.wall('x', 5, -27, 10.6, 13, 12, [('door', -20), ('gap', 2, 6)]), b.wall('x', 7, 11.4, 27, 13, 12, [('door', 19)])
    b.rail((h[0], h[2], 13), (h[0], h[3], 13))
    for i in range(5):                                       # exchange: switch frames with plugs
        x = -23 + i * 6.4
        b.p.box('Wood:brown', x - 2.6, -5, 13, x + 2.6, -3.6, 21, 'z', True), b.p.box('Rust:dark', x - 2.3, -5.1, 16, x + 2.3, -5, 20.6, 'Y'), b.p.box('Wood:brown', x - 2.6, -7, 15.4, x + 2.6, -5, 15.8, '', True)
        for k in range(10):
            b.p.box('Rust:yellow', x - 2 + .9 * (k % 5), -5.2, 16.6 + 2 * (k // 5), x - 1.7 + .9 * (k % 5), -5.05, 16.9 + 2 * (k // 5), 'Y')
        b.put('ChairDown' if i == 2 else 'Chair', x, -9.4, 13, 0)
    b.put('Desk', -20, 14, 13), b.put('Files', -26, 9, 13, 90), b.put('Files', -26, 12, 13, 90), b.put('Desk', -4, 14, 13), b.put('Bookcase', 5, 18.6, 13), b.loot('Safe', -12, 18, 13), b.loot('Toolbox', -24, 1, 13), b.put('Desk', 20, 14, 13), b.loot('Wardrobe', 13.4, 18.4, 13), b.loot('AmmoBox', 25, 10, 13, -90), b.loot('Corpse', 5, -12, 13, 20)
    for x, y, l in ((-14, -8, 1), (0, 12, 0), (18, 2, 1)):
        b.lamp(x, y, 24, l)
    b.part('C'), b.ring(-28, -18, 28, 20, 12.4), b.slab(-28, -18, 28, 20, 25, 'Wood:old'), b.gable(-28, -18, 28, 20, 25, 12, 'x', 'Rust:teal', 2, hip=14)
    b.sign('x', -18, -1, 0, 10.8, 'POST OFFICE', 24, 2.2, 'Rust:yellow', 'Rust:dark')
    with b.p.at(0, -18, 25):                                 # gable with a post horn
        b.p.box('Brick:red', -9, -.6, -1, 9, .6, 4, ''), b.p.poly('Brick:red', [(-9, -.6, 4), (9, -.6, 4), (0, -.6, 11)], (0, -1, 0)), b.p.poly('Brick:red', [(-9, .6, 4), (9, .6, 4), (0, .6, 11)], (0, 1, 0))
        for q in (-1, 1):
            b.p.poly('Stone', [(q * 9.4, -1, 4), (0, -1, 11.4), (0, 1, 11.4), (q * 9.4, 1, 4)], (q, 0, 1)), b.p.poly('Stone', [(q * 9.4, -1, 3.5), (0, -1, 10.9), (0, 1, 10.9), (q * 9.4, 1, 3.5)], (-q, 0, -1))
            for y in (-1, 1):
                b.p.poly('Stone', [(q * 9.4, y, 3.5), (0, y, 10.9), (0, y, 11.4), (q * 9.4, y, 4)], (0, y, 0))
        b.p.tube('Rust:yellow', [(1.6 * math.cos(a), -.9, 5 + 1.6 * math.sin(a)) for a in np.linspace(0, TAU, 15)], .28, 6), b.p.tube('Rust:yellow', [(-1.4, -.9, 4), (3, -.9, 3.2), (3.8, -.9, 3)], [.25, .4, .9], 7)
    return b


def FamilyHouse():
    """two storeys, veranda in front, garage at the side: hall, living room, kitchen, four rooms"""
    b = Arch('FamilyHouse', 36, 'Wood:white', 'Stucco:white', 'Stucco:rose', 'Paper:mint')
    b.ground(-18, -14, 18, 16, 'Parquet'), b.ground(18, -8, 34, 16, 'Concrete')
    b.shell(-18, -14, 18, 16, 0, 11, [('win', -11, 8, 2.4, 9), ('door', 0, 4.6), ('win', 10, 6)], [('door', -10), ('win', 8, 7)], [('win', -5), ('win', 9)], [('door', 8)])
    b.wall('y', -4, -13, 15, 0, 11, [('gap', -8, 6), ('door', 9)], 0, 'Paper:mint', 'Paper:rose'), b.wall('y', 4.6, -13, 3, 0, 11, [('door', -9)], 0, 'Paper:rose', 'Paper:lemon'), b.wall('x', 3, -3.6, 17, 0, 11, [('gap', 0, 5), ('door', 13)], 0, 'Paper:lemon', 'Stucco:white')
    b.put('Sofa', -11, -6, 0, 0), b.put('Television', -11, -12.4, 0, 180), b.put('Bookcase', -16.4, 3, 0, 90), b.put('Table', -11, 6), b.put('Desk', 11, -10, 0, 180), b.put('Bookcase', 15.8, -4, 0, -90), b.loot('Safe', 7, 1.6), b.put('Stove', 2, 14.4), b.put('Sink', 6, 14.4), b.put('Fridge', 10, 14.2), b.put('Table', 5, 8), b.loot('Corpse', -8, 11, 0, 30), b.loot('Toolbox', 15, 14)
    b.wall('x', -7.5, 18, 34, 0, 10, [('gate', 26, 11, 0, 8.4, dict(up=5))], -1), b.wall('x', 15.5, 18, 34, 0, 10, [('door', 30)], 1), b.wall('y', 33.5, -8, 16, 0, 10, [('win', 6)], 1)
    b.put('CarB', 25, 2, 0, 3), b.put('StoreShelf', 32, 0, 0, -90), b.loot('Crate', 21, 13.6)
    h = (b.flight(-1.9, -6, 0, 3.2, 0, 11, 11, 'Wood:old', 'R'), (-3.6, -.2, -6, 5))[1]
    b.lamp(-11, -6, 10, True), b.lamp(5, 9, 10, False), b.lamp(26, 4, 9, False)
    b.part('B'), b.slab(-18, -14, 18, 16, 11, 'Parquet', holes=[h]), b.rail((-.2, -6, 11), (-.2, 5, 11)), b.rail((-3.6, -6, 11), (-.2, -6, 11))
    b.shell(-18, -14, 18, 16, 11, 11, [('win', -11, 6), ('win', 1, 4), ('win', 11, 6)], [('win', -10, 6), ('win', 8, 6)], [('win', 0)], [('door', 8)])
    b.wall('y', -4, -13, 15, 11, 11, [('door', -9), ('door', 9.6)], 0, 'Paper:rose', 'Paper:mint'), b.wall('x', 1, -17, -4.4, 11, 11, (), 0, 'Paper:rose', 'Paper:lemon'), b.wall('y', 5, -13, 15, 11, 11, [('door', -9), ('gap', 8, 5)], 0, 'Paper:mint', 'Paper:rose'), b.wall('x', 0, 5.4, 17, 11, 11, (), 0, 'Paper:mint', 'Paper:rose')
    b.put('Bed', -14, -4, 11, 90), b.loot('Wardrobe', -8, -.4, 11), b.put('Cot', -14, 8, 11, 90), b.put('Toys', -9, 5, 11), b.loot('Wardrobe', -8, 14.4, 11), b.put('Bed', 14, -5, 11, -90), b.put('Desk', 12, -11.4, 11, 180), b.put('Bath', 12, 13.6, 11, 0), b.put('Toilet', 7.6, 14.4, 11), b.loot('MedCabinet', 11, .4, 11, 180), b.loot('Safe', 8, -2, 11)
    b.lamp(0, 9, 21, True)
    b.part('C'), b.slab(-18, -14, 18, 16, 22, 'Wood:old'), b.gable(-18, -14, 18, 16, 22, 13, 'x', 'Rust:rust', 2), b.flat(18, -8, 34, 16, 10, 2.2, gaps=[('W', 4, 30)], skin='Stucco:white')
    b.p.box('Wood:old', -17, -21, 0, 17, -14, .3, 'z', True), b.p.poly('Rust:rust', [(-18, -22, 9.4), (18, -22, 9.4), (18, -14, 11), (-18, -14, 11)], (0, -.2, 1)), b.p.poly('Wood:old', [(-18, -22, 9.2), (18, -22, 9.2), (18, -14, 10.8), (-18, -14, 10.8)], (0, .2, -1))
    for x in (-16.5, -6, 6, 16.5):
        b.p.box('Wood:white', x - .35, -21.4, .3, x + .35, -20.7, 9.4, 'z', True)
    b.rail((-16.5, -21, .3), (-6, -21, .3), True, 'Wood:white'), b.rail((6, -21, .3), (16.5, -21, .3), True, 'Wood:white'), b.keep.append((-18, -22, 18, -14))
    b.p.box('Brick:red', -12, 5, 22, -8, 9, 40, 'z', True)
    return b


def Farmhouse():
    """the old farm that the estate was built around: stone cottage, stable at the end, hay loft over all of it"""
    b = Arch('Farmhouse', 37, 'Wood:brown', 'Wood:brown', 'Stone', 'Stucco:white')
    b.ground(-32, -13, 32, 13, 'Wood:old')
    b.shell(-32, -13, 32, 13, 0, 10, [('win', -26, 4), ('door', -18), ('win', -10, 4), ('win', -1, 4), ('gate', 20, 10, 0, 8.6, dict(up=8.6))], [('win', -24, 4), ('door', -8), ('gate', 20, 10, 0, 8.6, dict(up=6))], [('win', 0, 4)], [('slit', 0, 6, 5, 7.4)])
    b.wall('y', 6, -12, 12, 0, 10, [('door', 8)], 0, 'Stucco:white', 'Stone'), b.wall('y', -14, -12, 12, 0, 10, [('gap', -8, 5), ('door', 8)]), b.wall('x', 2, -31, -14.4, 0, 10, [('door', -20)])
    b.floor(6.4, -12, 31, 12, 'Ground')
    b.put('Table', -5, -5), b.put('Bench', -5, -9, 0, 0), b.put('Stove', -4, 11.4), b.put('Sink', 1, 11.4), b.put('Fridge', -12.4, 1, 0, 90), b.p.box('Brick:red', 2, -4, 0, 5.4, 4, 9, '', True), b.p.box('Glow', 1.9, -1, .4, 2.02, 1, 2, 'X')
    b.put('Bed', -28, -8, 0, 90), b.loot('Wardrobe', -27, .4), b.put('Bed', -28, 8, 0, 90), b.loot('Safe', -17, 11.4), b.loot('Corpse', -9, 4, 0, 60)
    for y in (-10, 9):                                       # stalls
        b.p.box('Wood:old', 12, y - 2.6 if y < 0 else y - 1.8, 0, 12.3, y + 1.8 if y < 0 else y + 3, 5, 'z', True), b.p.box('Wood:old', 27.4, y - 2.6 if y < 0 else y - 1.8, 0, 27.7, y + 1.8 if y < 0 else y + 3, 5, 'z', True)
    b.put('HayBale', 29.4, -9), b.put('HayBale', 29.2, 9, 0, 30), b.loot('Crate', 9, -9, 0, 0), b.loot('Toolbox', 9, 1, 0, 90), b.put('Drums', 28, 2)
    b.flight(24.6, 0, 90, 3.4, 0, 10, 11, 'Wood:old')
    b.lamp(-5, 0, 9, True, .6, .6), b.lamp(20, -6, 9, False, .6, .6)
    b.part('B'), b.slab(-32, -13, 32, 13, 10, 'Wood:old', 'Wood:old', holes=[(13.6, 24.6, -1.9, 1.9)]), b.rail((13.6, 1.9, 10), (24.6, 1.9, 10), True, 'Wood:bark'), b.rail((13.6, -1.9, 10), (24.6, -1.9, 10), True, 'Wood:bark')
    for q in (-1, 1):
        b.p.wall('x', q * 12.5, 1, -32, 32, 9, 13.6, (), *(('Stone', 'Wood:old') if q < 0 else ('Wood:old', 'Stone')))
    b.gable(-32, -13, 32, 13, 13.4, 15, 'x', 'Rust:rust', 2, skin='Wood:old'), b.p.ramps.pop(), b.p.ramps.pop()
    for i in range(5):
        for q in (-1, 1):
            a, c = sorted((q * (13 - i * 2.6), q * (10.6 - i * 2.6)))
            b.p.solid(-32, a, 14 + i * 3, 32, c, 16 + i * 3)
    b.put('HayBale', -24, 5, 10), b.put('HayBale', -24, 0, 10, 20), b.put('HayBale', -10, 6, 10, 80), b.put('HayBale', 4, -6, 10), b.loot('AmmoBox', -28, -3, 10, 90), b.loot('Crate', 0, 5, 10, 15)
    b.p.box('Brick:red', 1.6, -2.2, 10, 5.6, 2.2, 34, 'z', True)
    return b


def Villa():
    """house of the block chairman: white cubes, glass, roof terrace, panic room with the good things"""
    b = Arch('Villa', 38, 'Rust:dark', 'Concrete', 'Stucco:white', 'Stucco:cream')
    p = b.p
    b.ground(-26, -16, 22, 18, 'Tiles:sand', 'Concrete')
    b.shell(-26, -16, 22, 18, 0, 12, [('glass', -16, 16, .2, 10), ('dbl', 0, 7), ('win', 14, 9, 1, 9)], [('door', -20), ('glass', -6, 14, .2, 10), ('door', 16)], [('glass', 0, 14, .2, 10)], [('win', -8, 8)])
    b.wall('y', 5, -15, 17, 0, 12, [('gap', -8, 6), ('door', 13)]), b.wall('x', 3, 5.4, 21, 0, 12, [('door', 10)]), b.wall('y', 13, 3.4, 17, 0, 12, [('door', 9, 4.4, 0, 7.6, dict(mat='Rust:steel'))], th=1.4)
    b.floor(-25, -15, -8, 3, 'Parquet'), b.put('Sofa', -16, -4, 0, 0), b.put('Sofa', -23, -9, 0, 90), b.put('Television', -16, -14, 0, 180), b.put('Piano', -22, 12), b.put('PlantPot', -24, 3), b.put('RoundTable', -9, 10), b.put('Billiard', -1, 12, 0, 90)
    b.counter(8, -5, 18, -3.4, mat='Stucco:white'), b.put('Stove', 14.6, 1.6), b.put('Sink', 18.4, 1.6), b.put('Fridge', 20, -4, 0, -90), b.put('RoundTable', 13, -11), b.loot('Corpse', 9, 7, 0, 30)
    b.loot('Safe', 20.4, 7, 0, -90), b.loot('AmmoBox', 19, 15, 0, -20), b.put('WeaponRack', 17, 4, 0, 180), b.loot('Crate', 20, 11.4, 0, 90)     # panic room
    h = b.ustair(-1, -9 + 4, 0, 3.4, 0, 12, 7, 3.6, 'Stone')
    for x, y, l in ((-16, -8, 1), (-14, 10, 0), (13, -8, 1), (17, 10, 1)):
        b.lamp(x, y, 11, l)
    b.part('B')
    b.slab(-26, -16, 22, 18, 12, 'Felt', holes=[h]), b.slab(-10, -22, 30, 12, 12, 'Parquet', holes=[(-10, 22, -16, 12)]), b.floor(-9, -21, 29, h[2] - .1, 'Parquet', 12), b.floor(4, h[2], 29, 11, 'Parquet', 12)
    b.shell(-10, -22, 30, 12, 12, 11, [('glass', 2, 18, .2, 9.4), ('win', 21, 10, 1, 9)], [('win', 12, 6), ('win', 24, 6)], [('door', -9), ('win', 6)], [('glass', -6, 16, .2, 9.4)])
    b.wall('y', 13, -21, 11, 12, 11, [('gap', -2, 5)]), b.wall('x', -7.5, 13.4, 29, 12, 11, [('door', 19)]), b.rail((h[1], h[2], 12), (h[1], h[3], 12))
    b.put('HotelBed', 21, -15, 12, 180), b.loot('Wardrobe', 28.6, -18, 12, -90), b.put('Desk', 22, 5, 12, 0), b.put('Bookcase', 28.4, 2, 12, -90), b.loot('Safe', 27, 10, 12), b.put('Sofa', -2, -14, 12, 0), b.put('Bath', 9, 9, 12), b.put('Toilet', 5.6, 10.6, 12), b.loot('Corpse', 6, -18, 12, 70)
    for x in (-7.5, 27.5):
        b.p.box('Concrete', x - .5, -21, -.6, x + .5, -20, 11, 'zZ', True)
    b.p.box('Concrete', 27, 9, -.6, 28, 10, 11, 'zZ', True), b.lamp(3, -12, 22, True), b.lamp(22, -2, 22, False)
    b.part('C')
    b.rail((-25.6, -15.6, 12), (-10.4, -15.6, 12)), b.rail((-25.6, -15.6, 12), (-25.6, 17.6, 12)), b.rail((-25.6, 17.6, 12), (21.6, 17.6, 12)), b.rail((21.6, 12.4, 12), (21.6, 17.6, 12))
    b.flat(-10, -22, 30, 12, 23, 1.6), b.put('RoundTable', -18, 0, 12), b.put('Bench', -23, 8, 12, 90), b.loot('Crate', -14, 14, 12, 10), b.p.box('Tiles:mint', -24, -14, 12, -13, -6, 13.6, 'z', True)
    return b


def BuildingSite():
    """bare concrete skeleton with three open decks, scaffolding, site huts and a crane that sees the whole block"""
    b = Arch('BuildingSite', 39, 'Rust:steel', 'plain', 'Concrete', 'Concrete')
    p = b.p
    b.ground(-32, -20, 32, 20, 'Concrete', 'Concrete')
    for x in (-30, -10, 10, 30):
        for y in (-18, 0, 18):
            for k in range(3):
                b.column(x, y, 12 * k, 11 + 12 * k, .8, 'Concrete', True) if k < 2 or x < 20 else None
    h = b.ustair(-24, 3, 0, 4, 0, 12, 8, 4)
    b.wall('x', 0, -29, -11, 0, 12, [('gap', -14, 6)], 0, 'Brick:red', 'Brick:red'), b.wall('y', 10, -17, -1, 0, 12, [('hole', -9, 7, 0, 8)], 0, 'Brick:red', 'Brick:red'), b.wall('x', 18, 11, 29, 0, 7, (), 0, 'Brick:red', 'Brick:red')
    b.put('Pallets', 0, -8), b.put('Pallets', 20, 6, 0, 30), b.put('Drums', -18, -12), b.put('WorkBench', 24, -14), b.loot('Toolbox', 24, -10), b.loot('Crate', -14, 12, 0, 40), b.loot('Corpse', 4, 8, 0, 60)
    b.part('B')
    b.slab(-32, -20, 32, 20, 12, 'Concrete', 'Concrete', holes=[h, (12, 22, -12, -4)]), b.ustair(-24, 3, 0, 4, 12, 24, 8, 4), b.slab(-32, -20, 14, 20, 24, 'Concrete', 'Concrete', holes=[h])
    b.wall('x', -17, -29, -11, 12, 6, (), 0, 'Brick:red', 'Brick:red'), b.wall('y', -10, -17, -1, 12, 12, [('hole', -8, 7, 0, 8)], 0, 'Brick:red', 'Brick:red'), b.wall('x', 17, 11, 29, 12, 9, [('hole', 20, 6, 3, 7)], 0, 'Brick:red', 'Brick:red'), b.wall('x', 0, 10, 29, 12, 5, (), 0, 'Brick:red', 'Brick:red')
    b.loot('Safe', 26, 14, 12, 0), b.loot('Toolbox', -26, -14, 12), b.loot('AmmoBox', 4, 14, 12, 40), b.put('Pallets', 0, -12, 12), b.put('Drums', 26, -14, 12)
    b.loot('AmmoBox', -4, 10, 24, 20), b.loot('Crate', 2, -12, 24, 70), b.put('Pallets', -8, 8, 24), b.put('Sandbags', 6, -17, 24), b.put('Sandbags', -28, -15, 24, 90)
    for q in (-1, 1):                                        # rusty bars that stick out of the columns
        for x in (-30, -10, 10):
            for d in (-.5, .5):
                b.p.tube('Rust:rust', [(x + d, q * 18, 24), (x + d, q * 18, 27.4)], .08, 4)
    for k in range(3):                                       # scaffold in front
        z = 11.4 + 12 * k if k < 2 else 0
        for i in range(8):
            x = -31 + i * 8.6
            if k == 2:
                for y in (-21, -25.4):
                    b.p.tube('Rust:zinc', [(x, y, -.5), (x, y, 28 if x < 16 else 16)], .13, 5, False)
            elif x < 28 and (k == 0 or x < 10):
                b.p.box('Wood:old', x, -25.6, z, x + 8.6, -20.6, z + .5, '', True), b.p.tube('Rust:zinc', [(x, -25.4, z + 3.5), (x + 8.6, -25.4, z + 3.5)], .1, 4, False), b.p.solid(x, -25.6, z + .5, x + 8.6, -25.3, z + 4)
    b.flight(41.1, -23.2, 90, 4, 0, 11.9, 11.9, 'Rust:steel')
    b.keep.append((-32, -26, 32, -20))
    b.part('C')
    X, Y = 26, 30                                            # tower crane
    p = b.p
    p.box('Concrete', X - 5, Y - 5, -.6, X + 5, Y + 5, 2, 'z', True)
    for x in (-1.6, 1.6):
        for y in (-1.6, 1.6):
            p.tube('Rust:yellow', [(X + x, Y + y, 2), (X + x, Y + y, 84)], .22, 4, False)
    for i in range(20):
        z = 2 + i * 4.1
        for q in (-1.6, 1.6):
            g = 1.6 if i % 2 else -1.6
            p.tube('Rust:yellow', [(X - g, Y + q, z), (X + g, Y + q, z + 4.1)], .1, 4, False), p.tube('Rust:yellow', [(X + q, Y - g, z), (X + q, Y + g, z + 4.1)], .1, 4, False)
    p.solid(X - 1.9, Y - 1.9, 2, X + 1.9, Y + 1.9, 84)
    for a, d in ((-62, 0), (22, 0)):
        for y, z in ((-1, 84), (1, 84), (0, 87)):
            p.tube('Rust:yellow', [(X, Y + y, z), (X + a, Y + y, z)], .18, 4)
        n = int(abs(a) // 4)
        for i in range(n):
            u, v = X + a * i / n, X + a * (i + 1) / n
            p.tube('Rust:yellow', [(u, Y - 1, 84), (v, Y, 87)], .08, 3, False), p.tube('Rust:yellow', [(u, Y + 1, 84), (v, Y, 87)], .08, 3, False)
        p.tube('Rust:steel', [(X, Y, 95), (X + a * .8, Y, 87)], .1, 4)
    p.tube('Rust:yellow', [(X, Y, 84), (X, Y, 95)], .3, 5), p.box('Concrete', X + 15, Y - 1.6, 79, X + 21, Y + 1.6, 84), p.box('Stucco:white', X - 1.6, Y - 4.6, 79, X + 1.6, Y - 1.6, 84), p.tube('Rust:steel', [(X - 44, Y, 84), (X - 44, Y, 40)], .08, 4), p.box('Concrete', X - 48, Y - 1, 36, X - 40, Y + 1, 37.4)
    b.keep.append((X - 6, Y - 6, X + 6, Y + 6))
    return b


def Tower():
    """nine storeys round one staircase, a balcony on every corner; roof with a view over the block"""
    b = Arch('Tower', 40, 'Wood:white', 'Concrete', 'Panel:pale', 'Paper:lemon')
    p = b.p
    b.ground(-24, -22, 24, 22, 'Tiles:sand', 'Concrete')
    b.shell(-24, -22, 24, 22, 0, 12, [('win', -16, 8), ('dbl', 0, 8), ('win', 16, 8)], [('win', -16), ('door', 0), ('win', 16)], [('win', -12, 8), ('win', 12, 8)], [('win', -12, 8), ('win', 12, 8)])
    core = lambda z: (b.wall('y', -6, -21, 21, z, 12, [('door', -14), ('door', 14.6)], 0, 'Paper:lemon', 'Stucco:green'), b.wall('y', 6, -21, 21, z, 12, [('door', -14), ('door', 14.6)], 0, 'Stucco:green', 'Paper:mint'))
    core(0)
    h = b.ustair(0, -7, 0, 5, 0, 12, 9, 4.8)
    b.put('Pram', -14, -14), b.put('Drums', -18, 10), b.put('StoreShelf', -22.6, 4, 0, 90), b.put('WorkBench', 14, 19.6), b.put('Desk', 14, -10, 0, 180), b.loot('Toolbox', 20, 10), b.loot('Crate', -12, 16, 0, 20), b.loot('Corpse', 12, -16, 0, 30), b.loot('MedCabinet', 23, -4, 0, -90)
    b.lamp(0, -17, 11, True), b.lamp(14, 0, 11, False)
    for u, v in ((-12, -4), (12, -4)):
        b.wall('x', 2, *((-23, -6.4) if u < 0 else (6.4, 23)), 0, 12, [('gap', u, 5)])
    f = b.part('B')
    b.slab(-24, -22, 24, 22, 12, 'Parquet', holes=[h])
    b.shell(-24, -22, 24, 22, 12, 12, [('win', -16, 6), ('win', 0, 5), ('win', 16, 6)], [('win', -16, 6), ('win', 0, 5), ('win', 16, 6)], [('win', -6), ('door', -16), ('win', 8), ('door', 17)], [('win', -6), ('door', -16), ('win', 8), ('door', 17)])
    core(12)
    b.wall('x', 0, -23, -6.4, 12, 12, [('hole', -10, 5, 0, 7)], 0, 'Paper:rose', 'Paper:lemon'), b.wall('x', 0, 6.4, 23, 12, 12, (), 0, 'Paper:mint', 'Paper:rose')
    for q in (-1, 1):
        for y in (-16, 17):
            b.p.box('Concrete', *sorted((q * 24, q * 29.4))[:1], y - 4, 11.2, sorted((q * 24, q * 29.4))[1], y + 4, 12, '', True)
            b.rail((q * 29.2, y - 3.9, 12), (q * 29.2, y + 3.9, 12)), b.rail((q * 24.2, y - 3.9, 12), (q * 29.2, y - 3.9, 12)), b.rail((q * 24.2, y + 3.9, 12), (q * 29.2, y + 3.9, 12))
    b.lamp(0, -17, 23, True), b.ustair(0, -7, 0, 5, 12, 24, 9, 4.8)
    for k in range(1, 8):
        b.again(f, 12 * k)
    L = ('Wardrobe', 'Safe', 'Corpse', 'MedCabinet', 'Toolbox', 'Crate', 'AmmoBox', 'Safe')
    for k in range(8):
        z = 12 * (k + 1)
        for q in (-1, 1):
            j = (k + (q > 0)) % 4
            b.put('Bed', q * 15, -9, z, 90 * q if j % 2 else 0), b.put(('Sofa', 'Bookcase', 'Television', 'Sofa')[j], q * 13, 1.8, z, 180), b.put('Stove', q * 10, 20.4, z), b.put('Fridge' if j < 2 else 'Sink', q * 14, 20.4, z), b.put('Table', q * 13, 10, z)
        t = L[k]
        b.loot(t, -20 if k % 2 else 20, -4 if t != 'MedCabinet' else -.4, z, 0) if t != 'Corpse' else b.loot(t, -16, -14, z, 30)
    b.part('C')
    b.flat(-24, -22, 24, 22, 108, 3, holes=[h], skin='Panel:pale')
    b.wall('y', -6, -9, 8, 108, 10, (), -1), b.wall('y', 6, -9, 8, 108, 10, (), 1), b.wall('x', 7.5, -6, 6, 108, 10, (), 1), b.wall('x', -9, -6, 6, 108, 10, [('door', 3, 4.4, 0, 8)], -1), b.p.box('Concrete', -7, -10, 117, 7, 9, 118, '', True)
    b.loot('AmmoBox', 16, 14, 108, 30), b.loot('Crate', -16, 12, 108, 70), b.put('Sandbags', -10, -18, 108), b.put('Sandbags', 14, -18, 108)
    b.sign('x', -22, -1, 0, 10, 'TOWER 5', 16, 2, 'Rust:teal', 'Rust:white')
    return b


def HeatPlant():
    """district heating: boiler hall with gallery, coal bunker, control room; the chimney is the landmark of the block"""
    b = Arch('HeatPlant', 41, 'Rust:steel', 'plain', 'Brick:sand', 'Brick:white')
    p = b.p
    b.ground(-30, -20, 30, 20, 'Concrete', 'Concrete')
    b.shell(-30, -20, 30, 20, 0, 24, [('steel', -20, 12, 4, 20), ('gate', 0, 12, 0, 11, dict(up=8)), ('steel', 20, 12, 4, 20)], [('steel', -20, 12, 10, 20), ('door', -6), ('steel', 6, 12, 10, 20), ('door', 22)], [('door', 10), ('steel', -6, 12, 10, 20)], [('steel', 0, 14, 10, 20)])
    b.put('Boiler', -16, 0, 0, 0), b.put('Boiler', 0, 0, 0, 0), b.wall('y', 14, -19, 19, 0, 24, [('door', -13), ('gap', 6, 6), ('hole', -6, 8, 14, 20)], 0, 'Brick:white', 'Stucco:green')
    b.put('WorkBench', 27.6, 12, 0, -90), b.put('Lockers', 26, -18.4, 0, 180), b.put('Table', 22, -8), b.loot('Toolbox', 28, 4, 0, -90), b.loot('Crate', -26, -16, 0, 10), b.loot('Corpse', -8, -12, 0, 60), b.put('Drums', -26, 15), b.loot('Toolbox', 8, 16)
    b.flight(28 - 1, -14, 0, 3.4, 0, 12, 14, 'Rust:steel')
    b.part('B')
    b.slab(14.4, -19, 29, 19, 12, 'Concrete', 'Concrete', holes=[(25.2, 28.8, -14, 0)]), b.rail((25.2, -14, 12), (25.2, 0, 12)), b.put('Desk', 20, 8, 12, 90), b.put('Files', 20, 18, 12), b.put('Files', 23, 18, 12), b.loot('Safe', 27, 17, 12), b.loot('AmmoBox', 17, -16, 12, 0)
    for i in range(4):                                       # control panels
        x = 28.4
        b.p.box('Rust:olive', x - 1.2, 3 + i * 3, 12, x, 5.8 + i * 3, 20, 'zX', True)
        for k in range(4):
            b.p.box(('Rust:wine', 'Rust:exit', 'Rust:yellow', 'Rust:white')[(i + k) % 4], x - 1.3, 3.5 + i * 3 + .5 * k, 17, x - 1.2, 3.8 + i * 3 + .5 * k, 17.4, 'X')
    b.p.box('Rust:steel', 9.6, -19, 11.4, 14, 19, 12, '', True), b.rail((9.8, -19, 12), (9.8, 19, 12))          # gallery over the boilers
    for x in (-16, 0):
        b.p.tube('Rust:zinc', [(x, 8, 8), (x, 12, 15), (x, 16, 17), (12, 17.4, 18), (12, 24, 18)], 1.1, 9)
    b.lamp(-8, 0, 23, True), b.lamp(20, 0, 23, True)
    e = b.fire(-30, -18, 24, -1, 0, 1)
    b.part('C'), b.flat(-30, -20, 30, 20, 24, 2.6, gaps=[('W', e, 4)]), b.loot('AmmoBox', 10, 10, 24, 30), b.put('Sandbags', 10, -17, 24), b.sign('x', -20, -1, 0, 20.6, 'HEAT PLANT 7', 34, 3, 'Rust:dark', 'Rust:yellow')
    with b.p.at(12, 30, -.6):                                # chimney
        b.p.box('Brick:sand', -6, -6, 0, 6, 6, 10, 'z', True)
        for i in range(9):
            r0, r1 = 4.6 - i * .22, 4.6 - (i + 1) * .22
            b.p.lathe('Brick:red' if i % 2 or i < 5 else 'Stucco:white', [(r0, 10 + i * 9), (r1, 19 + i * 9)], 14)
        b.p.lathe('Concrete', [(2.7, 91), (3.1, 91.4), (3.1, 92.4), (2, 92.4)], 14), b.p.solid(-3.4, -3.4, 10, 3.4, 3.4, 92)
    b.keep.append((5, 24, 19, 37))
    b.p.box('Concrete', -30, 21, -.6, -14, 22, 6, 'z', True), b.p.box('Concrete', -30, 34, -.6, -14, 35, 6, 'z', True), b.p.box('Concrete', -31, 21, -.6, -30, 35, 6, 'z', True)
    b.put('Mound', -21, 28, -.5), b.keep.append((-31, 20, -14, 35))
    return b


def Cinema():
    """ORBITA picture house: foyer with ticket desk, raked hall with a torn screen and back stage door, projection room over the foyer"""
    b = Arch('Cinema', 42, 'Rust:wine', 'Stucco:cream', 'Stucco:rose', 'Stucco:cream')
    p = b.p
    b.ground(-22, -34, 22, 34, 'Tiles:sand', 'Concrete')
    b.shell(-22, -34, 22, 34, 0, 24, [('glass', -14, 9, .4, 10), ('dbl', -4, 7), ('dbl', 5, 7), ('glass', 15, 9, .4, 10)], [('slit', 0, 6, 14, 20)], [('door', -30), ('door', 21)], [('win', -30, 4), ('door', 12)])
    b.wall('x', -18, -21, 21, 0, 12, [('gap', -14, 6), ('door', 9)], 0, 'Stucco:rose', 'Felt'), b.wall('x', -18, -21, 21, 12, 12, [('hole', -9, 3, 4, 7), ('hole', 0, 3, 4, 7), ('hole', 16, 6, 0, 8)], 0, 'Concrete', 'Felt')
    b.counter(-6, -22, 4, -20.4), b.put('PlantPot', -19.6, -32), b.put('SeatRow', -14, -19.4), b.loot('Corpse', 0, -26, 0, 80), b.loot('Safe', 5.6, -19.6), b.lamp(-10, -27, 11, True)
    for i in range(6):                                       # rows step down to the screen
        z = 3 - .5 * i
        p.box('Felt', -21, -12 + i * 5, 0, 21, -7 + i * 5, z, 'z', True)
        for x in (-14, -6, 6, 14):
            b.put('SeatRow', x, -9 + i * 5, z, 0) if (i + x) % 5 else None
    p.box('Felt', -21, -14, 0, 21, -12, 1.5, 'z', True), p.box('Felt', -21, -15.6, 0, 21, -14, .7, 'z', True)
    p.box('Wood:old', -21, 24, 0, 21, 33, 2.6, 'z', True), b.flight(-12, 20.6, 0, 4, 0, 2.6, 3.4, 'Wood:old', '')
    p.box('Stucco:white', -13, 30, 5, 9, 30.4, 19, '', True), p.box('Stucco:white', 9, 30, 11, 13, 30.4, 19, '', True)
    for x in (-19, 19):
        p.box('Rust:wine', x - 2, 28.4, 2.6, x + 2, 29.4, 21, '', True)
    b.loot('Crate', 16, 31, 2.6, 0), b.loot('Toolbox', -6, 32, 2.6), b.loot('Corpse', 0, 15.6, .5, 40), b.loot('AmmoBox', -8, 26, 2.6, 20)
    b.lamp(0, 5, 23, True), b.lamp(0, 27, 23, False)
    h = b.ustair(17, -29.6, 0, 3.4, 0, 12, 6.4, 3.6)
    b.part('B'), b.slab(-21.4, -33.4, 21.4, -18, 12, 'Wood:old', holes=[h]), b.rail((h[0], h[2], 12), (h[0], h[3], 12))
    for x in (-9, 0):                                        # projectors
        with b.p.at(x, -22, 12):
            b.p.box('Rust:dark', -.8, -1.4, 0, .8, 1.4, 3, 'z', True), b.p.box('Rust:olive', -.9, -1.8, 3, .9, 1.4, 5.6, '', True), b.p.tube('Rust:zinc', [(0, 1.4, 4.6), (0, 2.6, 4.6)], .5, 8)
            for y in (-1.4, 1):
                b.p.box('Rust:zinc', -.3, y - 1, 5.8, .3, y + 1, 7.8)
    b.put('StoreShelf', -20, -27, 12, 90), b.put('Desk', -12, -31.6, 12, 180), b.loot('Wardrobe', 5, -31.6, 12, 180), b.loot('Safe', -5, -32, 12, 180), b.lamp(-4, -27, 23, False)
    b.p.box('Felt', 10, -18, 11.4, 21.4, -11, 12, '', True), b.rail((10.2, -11.2, 12), (21, -11.2, 12)), b.rail((10.2, -17.4, 12), (10.2, -11.2, 12)), b.loot('AmmoBox', 12, -13, 12)          # box seat over the hall
    b.part('C'), b.flat(-22, -34, 22, 34, 24, 2.4), b.p.box('Concrete', -20, -41, 11.4, 20, -34, 12.4, '', True), b.sign('x', -41, -1, 0, 12.6, 'TODAY   THE LONG WINTER', 36, 2.4, 'Rust:white', 'Rust:dark')
    b.p.box('Rust:wine', -2, -38, 12.4, 2, -34.4, 40, ''), b.keep.append((-20, -41, 20, -34))
    for i, c in enumerate('ORBITA'):
        with b.p.at(0, -38.2, 36.4 - i * 4):
            text(b.p, 'Rust:yellow', c, 3.6, depth=.3)
    with b.p.at(0, -36, 43):                                 # planet with a ring
        b.p.lathe('Rust:yellow', [(0, -2.6), (1.8, -1.8), (2.6, 0), (1.8, 1.8), (0, 2.6)], 14), b.p.tube('Rust:white', [(4.4 * math.cos(a), 4.4 * math.sin(a), 1.4 * math.cos(a)) for a in np.linspace(0, TAU, 19)], .22, 5)
    return b


def Tenement():
    """old brick rents from before the estate: three storeys round a carriage arch, wooden galleries at the back join all flats"""
    b = Arch('Tenement', 43, 'Wood:brown', 'Stone', 'Brick:red', 'Paper:rose')
    p = b.p
    b.ground(-38, -14, -6, 14, 'Wood:old', 'Stone'), b.ground(6, -14, 38, 14, 'Wood:old', 'Stone')
    for q in (-1, 1):
        x0, x1 = sorted((q * 6, q * 38))
        b.shell(x0, -14, x1, 14, 0, 12, [('shop', q * 16, 11, 1, 9), ('door', q * 26), ('win', q * 33, 4)], [('door', q * 14), ('win', q * 26)], [('win', 0)] if q < 0 else [('door', 6)], [('door', 6)] if q < 0 else [('win', 0)])
        b.wall('y', q * 22, -13, 13, 0, 12, [('door', 8)], 0, 'Paper:rose', 'Paper:mint'), b.wall('x', 2, *sorted((q * 7, q * 21.4)), 0, 12, [('gap', q * 12, 5)], 0, 'Paper:mint', 'Paper:lemon')
        b.lamp(q * 14, -6, 11, q > 0), b.lamp(q * 30, 0, 11, q < 0)
    b.counter(-19, -7, -11, -5.4), b.put('StoreShelf', -8, -7, 0, 90 + 180), b.loot('Safe', -20, .4), b.put('Table', 14, -8), b.put('Bookcase', 20.4, -4, 0, -90), b.loot('Wardrobe', 18, .6), b.put('Bed', 34, 9, 0, -90), b.loot('Toolbox', 33, 12.4), b.put('Stove', -34, 12.4), b.put('Table', -32, 1), b.loot('Corpse', -30, -8, 0, 30), b.loot('Crate', 11, 11, 0, 0), b.put('Drums', -9, 9)
    for k in (1, 2):
        z = 12 * k
        b.part('BC'[k - 1])
        b.slab(-38, -14, 38, 14, z, 'Wood:old'), b.shell(-38, -14, 38, 14, z, 11 if k == 2 else 12, [('win', x, 5) for x in (-32, -22, -12, 0, 12, 22, 32)], [('door', -30), ('win', -18), ('door', -6), ('win', 6), ('door', 20), ('win', 31)], [('win', 0)], [('win', 0)])
        for i, x in enumerate((-14, 10)):
            b.wall('y', x, -13, 13, z, 11, [('hole', -6, 6, 0, 8)] if (i + k) % 2 else (), 0, 'Paper:mint', 'Paper:lemon')
        for i, (u, v) in enumerate(((-37, -14.4), (-13.6, 9.6), (10.4, 37))):
            b.wall('x', 1, u, v, z, 11, [('door', (u + v) / 2 + (3 if i % 2 else -3))], 0, 'Paper:rose', 'Stucco:green')
            m = (u + v) / 2
            b.put('Bed' if (i + k) % 2 else 'Sofa', m - 6, -9, z, 180), b.put('Stove', v - 3, 12.4, z), b.put(('Table', 'Desk', 'Table')[i], m + 1, 8, z, 0)
            b.loot(('Wardrobe', 'Safe', 'Corpse', 'MedCabinet', 'Crate', 'Wardrobe')[i + 3 * k - 3], m + 6, -4, z, 0), b.lamp(m, -6, z + 10, (i + k) % 2 > 0)
        b.p.box('Wood:old', -38, 14, z - .6, 38, 19.4, z, '', True)
        for x in range(-38, 39, 19):
            b.p.box('Wood:brown', x - .3, 18.8, z - 12, x + .3, 19.4, z + (9 if k == 2 else 0), '', True)
        b.rail((-38, 19.2, z), (28 if k == 1 else 38, 19.2, z), True, 'Wood:brown') if k == 1 else b.rail((-28, 19.2, z), (38, 19.2, z), True, 'Wood:brown')
        q = 1 if k == 1 else -1                              # flights outside the galleries, one at each end
        b.flight(q * 16.6, 21.6, -90 * q, 4, z - 12, z, 14, 'Wood:old'), b.p.box('Wood:old', *((30.6, 19.4) if q > 0 else (-37.4, 19.4)), z - .6, *((37.4, 23.8) if q > 0 else (-30.6, 23.8)), z, '', True)
        b.rail((q * 30.6, 23.6, z), (q * 37.4, 23.6, z), True, 'Wood:brown'), b.rail((q * 37.2, 19.4, z), (q * 37.2, 23.6, z), True, 'Wood:brown')
    b.p.box('Wood:old', -17, 19.4, 11.4, -10, 23.8, 12, '', True)
    b.part('D'), b.slab(-38, -14, 38, 14, 35, 'Wood:old'), b.gable(-38, -14, 38, 14, 35, 12, 'x', 'Rust:zinc', 2)
    b.p.poly('Rust:zinc', [(-39, 14, 33.4), (39, 14, 33.4), (39, 20.4, 31.6), (-39, 20.4, 31.6)], (0, .2, 1)), b.p.poly('Wood:old', [(-39, 14, 33.2), (39, 14, 33.2), (39, 20.4, 31.4), (-39, 20.4, 31.4)], (0, -.2, -1))
    b.ring(-38, -14, 38, 14, 11.6), b.keep.append((-38, 14, 38, 24)), b.keep.append((-6, -14, 6, 14))
    return b
