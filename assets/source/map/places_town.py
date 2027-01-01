"""Market Square: every building is one of a kind. See arch.py."""
import math
import numpy as np
import fittings                                              # noqa: F401  adds its pieces to props.ALL
from arch import Arch, TAU
from facade import U, block, ledge, frame, pane, corrugated, iron, CROWN
from block_north import text


def vaultdoor(b, x, y, rot, r=4.3):
    """round steel door, standing open; the opening in the wall is 7 wide and 8.6 high"""
    p = b.p
    with p.at(x, y, 4.3, rot):
        with p.at(0, -1.2, 0, tilt=90):
            p.lathe('Rust:steel', [(r + .1, -1.), (r + .1, .25), (r + .5, .4), (r + 1.5, .4), (r + 1.7, .1), (r + 1.7, -.2)], 28)
        for i in range(12):
            a = TAU * i / 12
            with p.at((r + 1) * math.cos(a), -1.6, (r + 1) * math.sin(a), tilt=90):
                p.lathe('Rust:yellow', [(.28, 0), (.2, .2), (0, .25)], 6)
        with p.at(r + .6, -1.7, 0, -105):                    # the open leaf
            with p.at(-r, 0, 0, tilt=90):
                p.lathe('Rust:zinc', [(0, -1.3), (r - .6, -1.3), (r - .5, -.4), (r, -.3), (r, .5), (r - .3, .7), (1.6, .75), (1.5, 1.), (0, 1.)], 28)
            for i in range(5):
                a = TAU * i / 5
                p.tube('Rust:yellow', [(-r, -1.5, 0), (-r + 2 * math.cos(a), -1.5, 2 * math.sin(a))], .14, 6)
            p.tube('Rust:yellow', [(-r + 2 * math.cos(a), -1.5, 2 * math.sin(a)) for a in np.linspace(0, TAU, 17)], .16, 6, False)
            for i in range(8):                               # bolts on the edge
                a = TAU * i / 8
                p.tube('Rust:steel', [(-r + (r - .9) * math.cos(a), .9, (r - .9) * math.sin(a)), (-r + (r - .1) * math.cos(a), .9, (r - .1) * math.sin(a))], .3, 8)
            p.solid(-2 * r, -1, -4.3, 0, 1.3, r)


def Bank():
    b = Arch('Bank', 11, 'Wood:brown', 'stone1', 'Stone', 'Stucco:cream')
    p, b.g = b.p, 3.6
    b.ground(-40, -24, 40, 34, 'Tiles:sand', g=5), b.foot.append((-26, -38, 26, -24))
    b.shell(-40, -24, 40, 34, 0, 12, [('arch', -33, 6), ('tall', -16, 5), ('dbl', -8, 6.4), ('tall', 0, 5), ('dbl', 8, 6.4), ('tall', 16, 5), ('arch', 33, 6)], [('door', -30), ('bars', -8), ('bars', 6), ('gate', 27, 13, 0, 10.5, dict(up=6.4))],
            [('win', -14), ('slit', 0), ('win', 22)], [('win', -16), ('door', -2), ('slit', 20)])
    # hall and wings
    for q in (-1, 1):
        b.wall('y', 24 * q, -23, 8, 0, 12, [('gap', -8 if q < 0 else -14, 4.6)] + ([('door', 3)] if q > 0 else []))
        b.wall('x', -9.5 if q < 0 else -6, *sorted((24.3 * q, 39 * q)), 0, 12, () if q < 0 else [('door', 33)])
    b.wall('x', 8, -39, 39, 0, 12, [('door', -21), ('gap', 21, 5)], inn='Stucco:green')
    b.wall('x', 15, -39, -15, 0, 12, [('door', -20)], 0, 'Stucco:green'), b.wall('x', 15, 15, 39, 0, 12, [('gap', 30, 6)], 0, 'Stucco:green')
    b.wall('x', 15.5, -15, 15, 0, 12, [('hole', 0, 7, 0, 8.6)], 0, 'Concrete', 'Rust:steel', th=2.4)            # vault
    b.wall('y', -15, 14.3, 33, 0, 12, (), 0, 'Stucco:cream', 'Rust:steel', th=2.4), b.wall('y', 15, 14.3, 33, 0, 12, [('hole', 25, 5, 0, 7)], 0, 'Rust:steel', 'Concrete', th=2.4)
    vaultdoor(b, 0, 15.5, 0), b.floor(-13.8, 16.7, 13.8, 33, 'Tiles:grey')
    for x in (-11, -5, 1):
        b.put('DepositBoxes', x + 1, 32, 0, 0)
    for y in (21, 27):
        b.put('DepositBoxes', -12.8, y, 0, 90)
    b.put('DepositBoxes', 12.8, 19.5, 0, -90), b.put('GoldStack', -4, 24, 0, 10), b.put('GoldStack', 3, 27, 0, 80)
    for t, x, y, r in (('Safe', 9.5, 31, 0), ('Safe', 6, 31.2, 0), ('Safe', -7.5, 19, 180), ('Crate', 4, 21, 20), ('Corpse', 20, 25, 60), ('AmmoBox', 34, 18, 0)):
        b.loot(t, x, y, 0, r)
    for k in range(7):                                       # blown open wall between van bay and vault
        a = float(b.rng.uniform(0, 6))
        with p.at(16.5 + 3 * math.cos(a), 25 + 3 * math.sin(a), 0, 40 * k):
            p.box('Concrete', -.7, -.5, 0, .7, .5, .7 + .1 * k)
    # counter hall
    b.counter(-19, -3, 19, -1.4, h=3.6, mat='Wood:brown')
    for i in range(8):
        x = -19 + i * 38 / 7
        p.box('Rust:yellow', x - .12, -2.4, 3.8, x + .12, -2.1, 8, 'z')
        if i < 7:
            pane(p, x + .12, 4.6, x + 5.3, 7.8, -2.25, 'whole' if i % 3 else 'shards', b.rng)
    p.box('Rust:yellow', -19, -2.45, 7.9, 19, -2.05, 8.2)
    for x in (-14, -5, 5, 14):
        b.put('Desk', x, 4, 0, 180)
    for x in (-15, 15):
        for y in (-19, -8):
            b.column(x, y, 0, 23, 1.3, 'Stone')
    for x, r in ((-6, 90), (6, -90)):
        b.put('Bench', x, -13, 0, r)
    b.put('PlantPot', -22, -21), b.put('PlantPot', 22, -21), b.chandelier(0, -10, 23, 5, 7)
    b.floor(-24, -23, 24, 8, 'Tiles:grey')
    # manager, loan office, staff room
    b.floor(-39, -23, -24.4, -10, 'Parquet'), b.put('Desk', -32, -17, 0, 0), b.put('Bookcase', -36.5, -11, 0, 0), b.put('Bookcase', -31.5, -11, 0, 0), b.loot('Safe', -26.5, -11.5, 0, 0), b.put('Sofa', -37, -18, 0, 90)
    b.floor(24.4, -23, 39, -6.4, 'Parquet'), b.put('Desk', 32, -12, 0, 180), b.put('Files', 37.5, -10, 0, -90), b.put('Files', 37.5, -13, 0, -90), b.put('SeatRow', 30, -21.5, 0, 180)
    b.put('Files', 27, 6, 0, 0), b.put('Files', 30, 6, 0, 0), b.loot('Toolbox', 36, 5)
    b.put('Lockers', -36.2, 31.6, 0, 0), b.put('Lockers', -23.4, 31.6, 0, 0), b.put('Lockers', -31, 16.6, 0, 180)
    b.put('Table', -30, 23), b.put('Chair', -33, 23, 0, 90), b.put('Fridge', -37.5, 18, 0, 90), b.loot('Wardrobe', -18, 29, 0, -90)
    for x, y in ((-31, -16), (31, -16), (-8, 11.5), (24, 11.5), (0, 24), (-28, 24), (27, 24)):
        b.lamp(x, y, 11, x in (0, 24))
    h = b.ustair(-31.5, -6, 0, 4.4, 0, 12, mat='Stone')
    b.dirt(-22, -22, 22, 6, 0, 5)
    # upper floor: gallery round the hall, offices
    p = b.part('B')
    b.slab(-40, -24, 40, 34, 12, 'Parquet', holes=[h, (-18, 18, -23, 4)])
    b.shell(-40, -24, 40, 34, 12, 12, [('win', -33, 6)] + [('win', x, 5) for x in (-16, -8, 0, 8, 16)] + [('win', 33, 6)], [('win', x, 6) for x in (-32, -19, -6, 7, 20, 33)], [('win', -16), ('win', 2), ('win', 22)], [('win', -16), ('win', 2), ('win', 22)])
    b.rail((-18, -23, 12), (-18, 4, 12)), b.rail((18, -23, 12), (18, 4, 12)), b.rail((-18, 4, 12), (18, 4, 12)), b.rail((h[1], h[2], 12), (h[1], h[3], 12))
    b.wall('y', -24, -23, 8, 12, 12, [('gap', -8, 4.6)]), b.wall('y', 24, -23, 8, 12, 12, [('door', -14), ('gap', 2, 5)]), b.wall('x', 8, -39, 39, 12, 12, [('gap', -20, 5), ('door', 0), ('gap', 20, 5)])
    b.wall('x', -9.5, -39, -24.3, 12, 12, [('door', -36)]), b.wall('x', -6, 24.3, 39, 12, 12, [('door', 33)])
    b.wall('y', -13, 8.3, 33, 12, 12, [('door', 12)]), b.wall('y', 13, 8.3, 33, 12, 12, [('door', 12)])
    b.put('MessTable', 0, 21, 12, 90)                                          # board room
    for i, (x, y, r) in enumerate(((-4, 18, -90), (-4, 23, -90), (4, 18, 90), (4, 23, 90))):
        b.put('Chair', x, y, 12, r)
    for x in (-34, -26, -18):
        b.put('Desk', x, 28, 12, 0), b.put('Files', x + 3.8, 31, 12, 0)
    for x in (18, 26, 34):
        b.put('Desk', x, 22, 12, 180), b.put('Bookcase', x, 32, 12, 0)
    b.loot('Safe', 36, 30, 12, 0), b.loot('Safe', -36, -21, 12, 180), b.loot('Wardrobe', 37, -19, 12, -90), b.loot('Corpse', 21, -10, 12, 80), b.put('Sofa', 32, -20, 12, 180), b.put('Desk', -31, -16, 12, 0)
    for x, y in ((-31, -16), (31, -14), (0, 20), (-26, 20), (26, 20)):
        b.lamp(x, y, 23, x == 26)
    h2 = None
    # roof and temple front
    p = b.part('C')
    h2 = (-37, -26, 18, 31)
    b.flat(-40, -24, 40, 34, 24, 3.4, holes=[h2]), b.cornice(-40, -24, 40, 34, 22, 'NWE'), b.ustair(-31.5, 18.2, 0, 4.4, 12, 24, mat='Concrete')
    b.rail((h2[1], h2[2], 24), (h2[1], h2[3], 24)), b.rail((h2[0], h2[2], 24), (h2[0], h2[3], 24))
    b.p.box('Rust:steel', -10, -14, 24, 10, 2, 27, 'zZ', True)                       # skylight
    with b.p.at(0, -6, 27):
        for q in (-1, 1):
            b.p.poly('Glass', [(-10, q * 8, 0), (10, q * 8, 0), (10, 0, 3), (-10, 0, 3)], (0, q, 2))
            b.p.poly('Rust:steel', [(q * 10, -8, 0), (q * 10, 8, 0), (q * 10, 0, 3)], (q, 0, 0))
    for x, y in ((24, 20), (30, 4), (-32, -10)):
        b.p.box('Rust:zinc', x - 2.5, y - 2, 24, x + 2.5, y + 2, 27, 'z', True)
    for x in (-20, -12, -4, 4, 12, 20):
        b.column(x, -34, 0, 21, 1.6, 'Stone', n=16)
    b.p.box('Stone', -25, -37.5, 21, 25, -24, 25, '', True), b.p.solid(-25, -37.5, -5, 25, -24, 0), b.p.rect('Stone', -25, -37.5, 25, -24, .02)
    for ax, pos, a, o in (('x', -37.5, 25, -1), ('y', -25, 6.7, -1), ('y', 25, 6.7, 1)):
        with b.on(ax, pos, o, 0 if ax == 'x' else -30.8):
            ledge(b.p, 'Stone', -a - 1.2, a + 1.2, CROWN, 0, 23.4, U(b.rng)), block(b.p, 'Stone', -a, a, -5, 0, 0, -.4, .12, U(b.rng))
    b.gable(-26, -38, 26, -20, 25.2, 9, 'y', 'Rust:teal', 1.2, 'Stone')
    n = 6
    for i in range(n):
        z = -3.6 + .6 * (i + 1)
        ledge(b.p, 'Stone', -25 - (n - i) * .9, 25 + (n - i) * .9, [((n - i) * 1.2, -.6), ((n - i) * 1.2, 0)], -37.5, z, U(b.rng))
    b.p.ramp(-25, -37.5 - n * 1.2, -3.6, 25, -37.5, 0, '+y')
    b.sign('x', -37.5, -1, 0, 21.4, 'SAVINGS BANK', 34, 2.2, 'Rust:dark')
    b.steps('y', 40, 1, -2, 6, 3.6), b.steps('x', 34, 1, -30, 6, 3.6)
    b.p.ramp(20, 34, -3.6, 34, 48, 0, '-y'), b.p.poly('Concrete', [(20, 34, 0), (34, 34, 0), (34, 48, -3.6), (20, 48, -3.6)], (0, 1, 3))
    for x, n_ in ((20, -1), (34, 1)):
        b.p.poly('Concrete', [(x, 34, 0), (x, 48, -3.6), (x, 34, -3.6)], (n_, 0, 0))
    with b.p.at(0, -38, 29.4, tilt=90):
        b.p.lathe('Rust:yellow', [(1.9, 0), (1.9, .3), (1.4, .4), (0, .4)], 18)
    return b


def TownHall():
    b = Arch('TownHall', 12, 'Wood:brown', 'stone2', 'Stucco:cream', 'Stucco:cream')
    p, b.g = b.p, 2.4
    X, Y = 56, 26
    b.ground(-X, -Y, X, Y, 'Tiles:sand', g=3.8), b.ground(-11, -38, 11, -Y, 'Tiles:sand', g=3.8)
    arches = [('arch', x, 6, 2, 10.6) for x in (-49, -39, -29, -19, 19, 29, 39, 49)]
    b.wall('x', -25.5, -56, -10, 0, 14, arches[:4], -1), b.wall('x', -25.5, 10, 56, 0, 14, arches[4:], -1)
    b.wall('x', 25.5, -56, 56, 0, 14, [('win', x, 6) for x in (-49, -39, -28)] + [('dbl', 0, 7)] + [('win', x, 6) for x in (28, 39)] + [('door', 49)], 1)
    for q in (-1, 1):
        b.wall('y', q * 55.5, -26, 26, 0, 14, [('win', -15), ('door' if q < 0 else 'win', 5), ('win', 16)], q)
    # hall with the grand stairs
    b.floor(-20, -25, 20, 25, 'Tiles:grey')
    for q in (-1, 1):
        b.wall('y', 20 * q, -25, 25, 0, 14, [('gap', -12, 6), ('gap', 5, 5)]), b.wall('y', 20 * q, -25, 25, 14, 14, [('dbl', -14, 7), ('gap', 18, 6)])
        for y in (-14, 0, 14):
            b.column(14 * q, y, 0, 13, 1.2), b.column(14 * q, y, 14, 27, 1.)
    b.flight(0, -5, 0, 11, 0, 14, 19, 'Stone')
    b.put('Bench', -17.5, -20, 0, 90), b.put('Bench', 17.5, -20, 0, -90), b.put('PlantPot', -8, -7), b.put('PlantPot', 8, -7), b.chandelier(0, -14, 27, 5, 9)
    # registry left, archive right
    b.floor(-55, -25, -20.4, 1, 'Parquet'), b.floor(20.4, -25, 55, 25, 'Parquet')
    b.wall('x', 1.5, -55, -20.4, 0, 14, [('door', -36), ('door', -28)]), b.wall('x', 8.5, -55, -20.4, 0, 14, [('door', -46), ('door', -30)]), b.wall('y', -38, 8.8, 25, 0, 14, [('door', 20)])
    b.counter(-50, -13, -26, -11.6), b.put('Desk', -46, -6, 0, 180), b.put('Desk', -38, -6, 0, 180), b.put('Desk', -30, -6, 0, 180), b.row('Files', -52, -.6, 2.4, 0, 5), b.put('SeatRow', -48, -23.6, 0, 180), b.put('SeatRow', -34, -23.6, 0, 180)
    b.put('Desk', -47, 17), b.put('Bookcase', -53.8, 14, 0, 90), b.put('Files', -41, 23.6), b.put('Sofa', -25, 23.4), b.put('Table', -29, 16), b.loot('Safe', -53.5, 23, 0, 0), b.loot('Corpse', -33, -18, 0, 40)
    b.wall('x', 6, 20.4, 55, 0, 14, [('gap', 26, 5), ('gap', 48, 5)])
    for i in range(4):
        for y in (-19, -11, -3):
            b.put('StoreRack', 27 + i * 7.6, y, 0, 0 if i % 2 else 180)
    for i in range(6):
        b.put('Bookcase', 23 + i * 5, 7.2, 0, 180) if i not in (0, 1, 5) else None
    b.put('LabTable', 32, 17), b.put('Desk', 42, 18, 0, 180), b.row('Files', 53.8, 10, 0, 2.4, 3, 0, -90), b.loot('Crate', 52, -21, 0, 30), b.loot('Safe', 23, 23, 0, 0), b.loot('Toolbox', 40, -15)
    for x in (-38, 38):
        for y in (-13, 16):
            b.lamp(x, y, 13, (x < 0) == (y < 0))
    b.dirt(-54, -24, 54, 24, 0, 6)
    # first floor
    p = b.part('B')
    b.slab(-X, -Y, X, Y, 14, 'Parquet', holes=[(-10, 10, -16, 14)]), b.ring(-X, -Y, X, Y, 12.6)
    b.rail((-10, -16, 14), (-10, 14, 14)), b.rail((10, -16, 14), (10, 14, 14)), b.rail((-10, -16, 14), (10, -16, 14)), b.rail((-10, 14, 14), (-5.7, 14, 14)), b.rail((5.7, 14, 14), (10, 14, 14))
    up = lambda L: [('tall', x, 5.4) for x in L]
    b.wall('x', -25.5, -56, -10, 14, 14, up((-49, -39, -29, -19)), -1), b.wall('x', -25.5, 10, 56, 14, 14, up((19, 29, 39, 49)), -1), b.wall('x', 25.5, -56, 56, 14, 14, up((-49, -39, -28, -6, 6, 28, 39, 49)), 1)
    for q in (-1, 1):
        b.wall('y', q * 55.5, -26, 26, 14, 14, up((-14, 0, 14)), q)
    # council chamber
    p.box('Wood:brown', -55, -10, 14, -47, 10, 15.2, 'z', True), b.put('Podium', -49, 0, 15.2, 90)
    for i in range(4):
        for y in (-15, -4.5, 6, 16.5):
            b.put('Pew', -41 + i * 5, y, 14, -90)
    b.chandelier(-37, 0, 27, 4, 5), b.loot('Corpse', -44, -20, 14, 20), b.loot('Safe', -53, 12, 14, 90), b.loot('AmmoBox', -24, 22, 14)
    p.poly('Rust:wine', [(-54.9, -4, 17), (-54.9, 4, 17), (-54.9, 4, 26), (-54.9, -4, 26)], (1, 0, 0)), b.floor(-46, -2.4, -21, 1.6, 'Stucco:rose', 14)
    # mayor
    b.wall('x', -2, 20.4, 55, 14, 14, [('door', 30), ('dbl', 46, 7)]), b.wall('x', 6, 20.4, 55, 14, 14, [('door', 34), ('door', 50)]), b.wall('y', 40, 6.3, 25, 14, 14, [('door', 11)]), b.wall('y', 35, -25, -2.3, 14, 14, [('door', -8)])
    b.put('Desk', 46, -13, 14, 0), b.put('Bookcase', 53.6, -18, 14, -90), b.put('Bookcase', 53.6, -12.6, 14, -90), b.put('Sofa', 38, -22, 14, 180), b.loot('Safe', 53, -5, 14, -90), b.put('PlantPot', 37.5, -5, 14)
    b.put('Desk', 27, -14, 14, 0), b.row('Files', 22.4, -4, 2.4, 0, 3, 14), b.put('Desk', 30, 17, 14, 180), b.put('Bookcase', 24, 24, 14), b.put('Files', 36, 23.6, 14), b.put('Desk', 48, 17, 14, 0), b.loot('Wardrobe', 53.4, 21, 14, -90), b.loot('Toolbox', 44, 23, 14)
    for x, y, l in ((46, -13, 1), (28, -13, 0), (30, 16, 0), (48, 16, 1), (38, 2, 0)):
        b.lamp(x, y, 27, l)
    # roof
    p = b.part('C')
    b.slab(-X, -Y, X, Y, 28, 'Wood:old'), b.cornice(-X, -Y, X, Y, 26.4)
    b.gable(-X, -Y, X, Y, 30.6, 15, 'x', 'Rust:teal', 3.6, hip=20)
    for x in (-30, 30):
        with b.on('x', -20, -1, x, 32):                      # dormers
            b.p.box('Stone', -3, 0, 0, 3, 9, 6.4, 'z'), pane(b.p, -2, 1.4, 2, 5.4, -.05, 'whole', b.rng), frame(b.p, 'Wood:brown', -2.2, 1.2, 2.2, 5.6, -.3, 0, .3)
            for q in (-1, 1):
                b.p.poly('Rust:teal', [(q * 3.6, -.6, 6.1), (0, -.6, 9), (0, 10, 9), (q * 3.6, 10, 6.1)], (q, 0, 1.2))
            b.p.poly('Stone', [(-3, 0, 6.4), (3, 0, 6.4), (0, 0, 8.8)], (0, -1, 0))
    # clock tower
    p = b.part('D')
    T = (-11, -38, 11, -16)
    b.wall('x', -37.5, -11, 11, 0, 14, [('gap', 0, 8, 0, 11)], -1, 'Stone', trim='stone0'), b.wall('y', -10.5, -38, -25, 0, 14, [('gap', -32, 6)], -1, 'Stone'), b.wall('y', 10.5, -38, -25, 0, 14, [('gap', -32, 6)], 1, 'Stone')
    b.steps('x', -38, -1, 0, 16, 2.4), b.steps('y', -11, -1, -32, 7, 2.4), b.steps('y', 11, 1, -32, 7, 2.4), b.steps('x', 26, 1, 0, 9, 2.4), b.steps('x', 26, 1, 49, 5, 2.4), b.steps('y', -56, -1, 5, 5, 2.4)
    b.wall('x', -25.5, -10, 10, 0, 14, [('dbl', 0, 8)], -1, 'Stone', trim='')
    b.ring(*T, 13, CROWN)
    b.wall('x', -37.5, -11, 11, 14, 14, [('tall', 0, 7)], -1), b.wall('y', -10.5, -38, -26, 14, 14, [('win', -32)], -1), b.wall('y', 10.5, -38, -26, 14, 14, [('win', -32)], 1), b.wall('x', -25.5, -10, 10, 14, 14, [('gap', 6, 5)], 0)
    b.slab(-11, -38, 11, -26, 14, 'Parquet')
    h = b.ustair(-7, -32.8, -90, 3.6, 14, 28, 8, 3.6)
    levels = (28, 42, 56)
    b.slab(-11, -38, 11, -16, 28, 'Wood:old', holes=[h]), b.slab(-11, -38, 11, -16, 42, 'Wood:old', holes=[h]), b.slab(-11, -38, 11, -16, 56, 'Wood:old', holes=[h])
    b.ustair(-7, -32.8, -90, 3.6, 28, 42, 8, 3.6, 'Wood:old', 'W'), b.ustair(-7, -32.8, -90, 3.6, 42, 56, 8, 3.6, 'Wood:old', 'W')
    for z in levels:
        b.rail((h[1], h[2], z), (h[1], h[3], z)), b.rail((h[0], h[3], z), (h[1], h[3], z)) if z == 56 else 0
    b.shell(*T, 28, 14, [('win', 5, 4)], (), [('slit', -27)], [('slit', -27)]), b.shell(*T, 42, 14, (), (), (), (), low=41)
    for ax, pos, o, m in (('x', -37.5, -1, 0), ('x', -16.5, 1, 0), ('y', -10.5, -1, -27), ('y', 10.5, 1, -27)):
        O = [(m + d - 2.6, m + d + 2.6, 59.2, 66.4, 2.4) for d in (-4.6, 4.6)]
        b.p.wall(ax, pos, 1, m - 11, m + 11, 55, 68, O, 'Stucco:cream', 'Stucco:cream', 'Stone')
        with b.on(ax, pos + o * .5, o, m, 48.5):             # clock
            with b.p.at(0, 0, 0, tilt=90):
                b.p.lathe('Stone', [(6.6, 0), (6.6, .5), (6, .8), (5.4, .5), (5.4, .2)], 28), b.p.lathe('Stucco:white', [(5.4, .2), (0, .25)], 28)
            for i in range(12):
                a = TAU * i / 12
                with b.p.at(4.5 * math.sin(a), -.3, 4.5 * math.cos(a), roll=math.degrees(a)):
                    b.p.box('Rust:dark', -.14, -.1, -.55, .14, .05, .55, 'Y')
            for a, L, w in ((5.55, 3., .3), (2.2, 4.2, .2)):
                with b.p.at(0, -.42, 0, roll=math.degrees(a)):
                    b.p.box('Rust:dark', -w, -.08, -.8, w, .04, L, 'Y')
    b.ring(*T, 40.6), b.ring(*T, 55), b.ring(*T, 66.6, CROWN)
    b.slab(-11, -38, 11, -16, 69, 'Felt', 'Wood:old')
    with b.p.at(0, -27, 69):
        for r in range(0, 360, 90):
            with b.p.at(rot=r):
                b.p.poly('Rust:teal', [(-12.6, -12.6, -.4), (12.6, -12.6, -.4), (3.4, -3.4, 13), (-3.4, -3.4, 13)], (0, -1, 1)), b.p.poly('Rust:teal', [(-3.4, -3.4, 13), (3.4, -3.4, 13), (0, 0, 32)], (0, -1, .2)), b.p.poly('Wood:old', [(-12.6, -12.6, -.4), (12.6, -12.6, -.4), (11, -11, 0), (-11, -11, 0)], (0, 0, -1))
        b.p.solid(-8, -8, 0, 8, 8, 8), b.p.tube('Rust:yellow', [(0, 0, 31), (0, 0, 37)], .2, 6)
        with b.p.at(0, 0, 33):
            b.p.lathe('Rust:yellow', [(0, -.9), (.9, 0), (0, .9)], 10)
    with b.p.at(5, -30, 60):                                 # bell
        b.p.lathe('Rust:yellow', [(2.2, 0), (1.7, .9), (1.2, 2.9), (.5, 3.7), (0, 3.8)], 14), b.p.tube('Rust:dark', [(0, 0, 3.6), (0, 0, 8.6)], .16, 5, False)
    b.loot('AmmoBox', 7, -20, 56), b.loot('Crate', 8, -33, 28, 90), b.loot('Corpse', -6, -20, 42, 30)
    b.sign('x', -38, -1, 0, 11.7, 'TOWN HALL', 20, 1.7, 'Rust:dark', 'Rust:yellow')
    return b


def Police():
    b = Arch('Police', 13, 'Rust:steel', 'plain', 'Brick:sand', 'Stucco:cream')
    p = b.p
    b.ground(-38, -26, 38, 26, 'Tiles:grey', 'Concrete'), b.ground(38, -20, 66, 16, 'Concrete', 'Concrete')
    b.shell(-38, -26, 38, 26, 0, 12, [('win', -31, 9), ('win', -20, 8), ('glass', -8, 6), ('dbl', 0, 8), ('glass', 8, 6), ('win', 20, 8), ('win', 31, 9)], [('bars', x, 4, 5.4, 9) for x in (-32, -22, -12, -2)] + [('door', 14), ('bars', 30)], [('win', -16, 8), ('door', 6)], [('win', -20), ('door', -3), ('bars', 18)])
    b.wall('x', -6, -37, 37, 0, 12, [('door', -24), ('gap', -8, 5), ('gap', 8, 5), ('door', 26)]), b.wall('x', 0, -37, 37, 0, 12, [('door', -30, 4.4, 0, 8, dict(mat='Rust:steel')), ('door', 0, 4.4, 0, 8, dict(mat='Rust:steel')), ('door', 12, 4.4, 0, 8, dict(mat='Rust:olive')), ('gap', 29, 6)])
    for x in (-13, 13):
        b.wall('y', x, -25, -6.3, 0, 12, [('door', -11)])
    b.counter(-7, -13, 7, -11.6, mat='Rust:teal'), b.put('SeatRow', -10.6, -20, 0, 90), b.put('SeatRow', 10.6, -20, 0, -90), b.put('Desk', 3, -8.4, 0, 180), b.put('Television', -4, -8.2)
    b.floor(-37, -25, -13.4, -6.4, 'Parquet'), b.floor(13.4, -25, 37, -6.4, 'Parquet')
    b.put('Table', -30, -16), b.put('Chair', -33.4, -16, 0, 90), b.put('Chair', -26.6, -16, 0, -90), b.put('Files', -35.5, -8), b.put('Bookcase', -18, -7.6), b.put('Desk', -19, -17, 0, 90)
    b.put('Desk', 20, -16), b.put('Desk', 29, -16), b.put('Files', 35.6, -9, 0, -90), b.put('Files', 35.6, -12, 0, -90), b.put('Blackboard', 24.6, -25, 0, 180), b.loot('Toolbox', 16, -23), b.loot('Corpse', -8, -2.6, 0, 90)
    # cells
    for i in range(5):
        b.wall('y', -37.4 + i * 10.1, 12, 25, 0, 12, (), 0, 'Stucco:green', 'Stucco:green') if 0 < i < 5 else None
    for i in range(4):
        x = -37 + i * 10.1
        b.cage(x, 12, x + 10.1, 12, gap=(5.6, 4)), b.put('BunkBed', x + 2.2, 21, 0, 0), b.put('Toilet', x + 8, 23.8), b.dirt(x, 12, x + 10, 25, 0, 1)
        with p.at(x + 9.4, 12, 0, -80 + 25 * i):             # barred doors, open
            for k in range(5):
                p.box('Rust:dark', -.1 - k, -.09, .3, .1 - k, .09, 7.8)
            for q in (.3, 4, 7.6):
                p.box('Rust:dark', -4, -.1, q, 0, .1, q + .2)
    b.put('Desk', -20, 4, 0, 90), b.loot('Corpse', -9, 17, 0, 10), b.loot('MedCabinet', -34, .4, 0, 180), b.loot('Corpse', -28, 18, 0, 200)
    # armoury and stairs
    b.wall('y', 3.4, .3, 25, 0, 12, (), 0, 'Stucco:green'), b.wall('y', 21, .3, 25, 0, 12, (), 0, 'Concrete')
    b.cage(4, 9, 20.6, 9, gap=(10, 4.4))
    for x in (7.4, 14.6):
        b.put('WeaponRack', x, 24 if x < 10 else 24, 0) if x < 10 else None
    b.put('WeaponRack', 4.8, 14, 0, 90), b.put('WeaponRack', 19.6, 14, 0, -90), b.loot('AmmoBox', 10, 18, 0, 20), b.loot('AmmoBox', 17, 20, 0, 80), b.loot('Safe', 19, 2.4, 0, 180), b.loot('Crate', 6, 3, 0, 0)
    h = b.ustair(29.5, 6, 0, 5, 0, 12)
    for x, y, l in ((0, -16, 1), (-25, -16, 0), (25, -16, 1), (-20, -3, 0), (18, -3, 1), (-17, 6, 1), (12, 5, 0), (29, 3, 0)):
        b.lamp(x, y, 11, l)
    # garage
    b.wall('x', -19.5, 38, 66, 0, 13, [('gate', 45.5, 11.5, 0, 10.6, dict(up=9)), ('gate', 58.5, 11.5, 0, 10.6, dict(up=3))], -1), b.wall('x', 15.5, 38, 66, 0, 13, [('door', 60)], 1), b.wall('y', 65.5, -20, 16, 0, 13, [('slit', -8, 8), ('slit', 6, 8)], 1)
    b.put('CarB', 45.5, -6, 0, 4), b.put('WorkBench', 50, 13), b.put('StoreRack', 41, 14), b.put('Drums', 62, 10), b.loot('Toolbox', 56, 13), b.loot('Crate', 62, -4, 0, 80), b.lamp(52, -4, 12, True)
    # upper floor
    b.part('B')
    b.slab(-38, -26, 38, 26, 12, 'Parquet', holes=[h]), b.rail((h[0], h[2], 12), (h[0], h[3], 12)), b.rail((h[1], h[2], 12), (h[1], h[3], 12))
    b.shell(-38, -26, 38, 26, 12, 12, [('win', x, 9) for x in (-31, -19, -6.2, 6.2, 19, 31)], [('win', x, 8) for x in (-30, -17, -4, 9, 29.5)], [('win', -14, 8), ('win', 10, 8)], [('win', -14, 8), ('door', 0)])
    b.wall('x', -5, -37, 37, 12, 12, [('gap', -15, 6), ('door', 12), ('door', 30)]), b.wall('x', 2, -37, 37, 12, 12, [('door', -30), ('door', -8), ('gap', 27, 6)]), b.wall('y', 8, -25, -5.3, 12, 12, [('door', -20)]), b.wall('y', -18, 2.3, 25, 12, 12, [('gap', 20, 5)]), b.wall('y', 21, 2.3, 25, 12, 12, ()), b.wall('y', 3, 2.3, 25, 12, 12, [('door', 18)])
    for x in (-32, -23, -13, -3):
        b.put('Desk', x, -18, 12, 0), b.put('Desk', x, -11, 12, 180)
    b.put('Blackboard', 7.4, -13, 12, -90), b.put('Desk', 23, -14, 12, 0), b.put('Sofa', 13, -23, 12, 180), b.put('Bookcase', 35.6, -20, 12, -90), b.loot('Safe', 35, -8, 12, -90)
    for i in range(3):
        b.put('StoreRack', -33 + i * 6, 8, 12, 0), b.put('StoreShelf', -33 + i * 6, 23.8, 12, 0)
    b.loot('Crate', -25, 16, 12, 20), b.loot('Crate', -34, 15, 12, 90)
    b.row('Lockers', -13.6, 23.4, 6.2, 0, 3, 12), b.put('Bench', -7, 12, 12), b.put('Basin', 6, 24.8, 12), b.put('Basin', 10, 24.8, 12), b.put('Toilet', 18, 23.6, 12), b.put('Toilet', 14.5, 23.6, 12), b.loot('Corpse', 30, -20, 12, 50), b.loot('AmmoBox', 0, 5, 12, 180)
    for x, y, l in ((-22, -15, 1), (0, -15, 0), (22, -15, 0), (-28, 12, 1), (-8, 12, 0), (12, 12, 1)):
        b.lamp(x, y, 23, l)
    # roofs
    b.part('C')
    hr = (-14, -3, -2, 10.8)
    b.flat(-38, -26, 38, 26, 24, 2.4), b.flat(38, -20, 66, 16, 13, 2.4, gaps=[('W', 0, 36)]), b.ladder(68, 14, 180, 0, 13)
    b.p.box('Rust:steel', 66, .8, 12, 69.8, 4.6, 13, '', True)
    b.ladder(40.4, -18, 0, 13, 24), b.p.box('Rust:steel', 38, -7.2, 23, 42.2, -3, 24, '', True)
    with b.p.at(-24, 12, 24):                                # radio mast
        for a in range(3):
            t = TAU * a / 3
            b.p.tube('Rust:wine', [(3 * math.cos(t), 3 * math.sin(t), 0), (.4 * math.cos(t), .4 * math.sin(t), 40)], .2, 5)
        for i in range(10):
            z, r = i * 4, 3 - 2.6 * i / 10
            b.p.tube('Rust:cream', [(r * math.cos(TAU * a / 3), r * math.sin(TAU * a / 3), z) for a in range(4)], .12, 4, False)
        b.p.solid(-1.5, -1.5, 0, 1.5, 1.5, 30)
    for x in (10, 20):
        b.p.box('Rust:zinc', x - 3, 8, 24, x + 3, 14, 27.4, 'z', True)
    for q in (0, 1):                                         # blue band, lamp and porch
        with b.on('x', -26 if q == 0 else 26, -1 if q == 0 else 1, 0, 10.7):
            block(b.p, 'Rust:teal', -38.4, 38.4, 0, 1.7, 0, -.5, .1)
    b.p.box('Concrete', -9, -34, 10.4, 9, -26, 11.4, '', True), b.sign('x', -34, -1, 0, 11.4, 'POLICE', 16, 3, 'Rust:teal', 'Rust:white')
    for x in (-8, 8):
        b.p.box('Concrete', x - .5, -33.6, -.6, x + .5, -32.6, 10.4, 'zZ', True)
        with b.p.at(x, -34.2, 8):
            b.p.lathe('Rust:dark', [(0, -.3), (.6, -.2), (.6, 0)], 8), b.p.lathe('Glow', [(.55, 0), (.55, 1.4), (0, 1.5)], 8)
    return b


def Hotel():
    b = Arch('Hotel', 14, 'Wood:brown', 'Stone', 'Stucco:rose', 'Stucco:cream')
    p = b.p
    b.ground(-50, -20, 50, 22, 'Tiles:sand')
    b.shell(-50, -20, 50, 22, 0, 14, [('shop', -38, 16, .8, 11), ('shop', -18, 14, .8, 11), ('glass', -6.6, 3.6), ('dbl', 0, 8.4), ('glass', 6.6, 3.6), ('shop', 20, 16, .8, 11), ('shop', 40, 14, .8, 11)], [('win', -42), ('gate', -30, 9, 0, 9, dict(up=6)), ('door', 0), ('win', 20, 8), ('win', 40, 8)], [('shop', -8, 14, .8, 11), ('win', 13)], [('dbl', -8, 7), ('win', 12, 8)])
    b.wall('y', -26, -19, 21, 0, 14, [('gap', -10, 7), ('door', 13)]), b.wall('y', 13, -19, 21, 0, 14, [('gap', -11, 8), ('door', 12.6)]), b.wall('x', 4, -49, -26.4, 0, 14, [('dbl', -40, 6)]), b.wall('x', 8, -25.6, 12.6, 0, 14, [('gap', -20, 6), ('gap', 2, 6)])
    # lobby
    b.floor(-25.6, -19, 12.6, 7.6, 'Tiles:grey'), b.counter(-16, 1.6, -4, 3, mat='Wood:brown'), p.box('Wood:brown', -17, 6.4, 3, -3, 7.6, 9.6, 'Y')
    for i in range(24):                                      # key board
        x, z = -16.2 + (i % 8) * 1.6, 4 + 1.7 * (i // 8)
        p.box('Rust:dark', x, 6.3, z, x + 1.2, 6.42, z + 1.3, 'Y'), p.box('Rust:yellow', x + .5, 6.2, z + .3, x + .7, 6.3, z + .9, 'Y') if i % 3 else None
    b.put('Sofa', -20, -15, 0, 180), b.put('Table', -20, -10), b.put('Barrow', 6, 1, 0, 30), b.put('PlantPot', -24, -17.4), b.put('PlantPot', 11, -17.4), b.put('Suitcases', 4, -4, 0, 60), b.chandelier(-6, -8, 13, 3.6, 3.5)
    for x in (-14, 2):
        b.column(x, -10, 0, 13, 1.1)
    b.loot('Corpse', -10, 5, 0, 90), b.loot('Safe', -5.4, 5.2, 0, 0)
    # bar and dining room, kitchen
    b.floor(13.4, -19, 49, 21, 'Parquet'), b.counter(38, 8, 39.4, 18, mat='Wood:brown'), b.row('BarStool', 36.4, 9, 0, 2.6, 4), p.box('Wood:brown', 47.6, 7, 0, 49, 19, 8.6, '', True)
    for x, y in ((20, -12), (28, -14), (37, -11), (44, -14), (20, -3), (29, -4), (38, -1)):
        b.put('RoundTable', x, y, 0, x * 7 % 90)
    b.put('Piano', 17, 19.4), b.put('Billiard', 26, 13), b.loot('Crate', 43, 10, 0, 90), b.loot('Toolbox', 45, 18)
    b.floor(-49, -19, -26.4, 3.6, 'Parquet'), b.floor(-49, 4.4, -26.4, 21, 'Tiles:mint')
    for x, y in ((-44, -13), (-35, -14), (-43, -4), (-33, -4)):
        b.put('RoundTable', x, y, 0, 40)
    b.put('Stove', -47.4, 12, 0, 90), b.put('Stove', -47.4, 15, 0, 90), b.put('Sink', -44, 20), b.put('Fridge', -39, 20), b.put('Table', -40, 13), b.loot('Crate', -33, 8, 0, 10), b.loot('MedCabinet', -26.5, 17, 0, -90)
    h = b.ustair(4, 9, 0, 3.8, 0, 14, 8, 4)
    b.floor(-25.6, 8.4, 12.6, 21, 'Tiles:grey')
    for x in (-18, -12):                                     # lifts, one stuck open
        p.box('Concrete', x - 2.8, 16, 0, x + 2.8, 21, 13, 'zZY', x > -15), frame(p, 'Rust:steel', x - 2, 0, x + 2, 8, 15.7, 16, .3), p.box('Rust:zinc', x - 1.8, 15.8, 0, x + (0 if x > -15 else -1.2), 15.95, 7.8, 'Y')
    for x, y in ((-38, -8), (-38, 12), (-6, 12), (30, -8), (40, 12)):
        b.lamp(x, y, 13, x in (-6, 30))
    # guest floors
    f = b.part('B')
    b.slab(-50, -20, 50, 22, 14, 'Parquet', holes=[h]), b.floor(-49, -3, 49, 3.6, 'Stucco:rose', 14)
    X = (-50, -33.5, -17, 0, 17, 33.5, 50)
    b.shell(-50, -20, 50, 22, 14, 12, [('tall', (a + c) / 2 + d, 5) for a, c in zip(X, X[1:]) for d in (-4, 4)], [('win', x, 5) for x in (-44, -37, -28, -21, 4, 21, 28, 37, 44)], [('tall', 0, 5)], [('tall', 0, 5)])
    b.wall('x', -3.4, -49, 49, 14, 12, [('door', (a + c) / 2 + 5 * (-1) ** i, 4.4, 0, 8) for i, (a, c) in enumerate(zip(X, X[1:]))], 0, 'Stucco:rose', 'Stucco:cream')
    b.wall('x', 4, -49, 49, 14, 12, [('door', -42), ('door', -20), ('gap', 0, 7), ('door', 20), ('door', 40)], 0, 'Stucco:cream', 'Stucco:rose')
    for i, x in enumerate(X[1:-1]):
        b.wall('y', x, -19, -3.8, 14, 12, [('hole', -14, 5, 0, 7)] if i in (1, 4) else (), 0, 'Stucco:rose', 'Stucco:blue')
    for x in (-33.5, -9, 10, 30):
        b.wall('y', x, 4.4, 21, 14, 12, (), 0, 'Stucco:blue', 'Stucco:rose')
    b.rail((h[0], h[2], 14), (h[0], h[3], 14)), b.rail((h[1], h[2], 14), (h[1], h[3], 14))
    f.box('Concrete', -8.6, 16, 14, -5, 21, 25, 'zZ', True)
    for x in (-38, -12, 14, 40):
        b.lamp(x, 0, 25, x == -12)
    b.ustair(4, 9, 0, 3.8, 14, 26, 8, 4), b.again(f, 12), b.again(f, 24)
    for k in range(3):
        z = 14 + 12 * k
        for i, (a, c) in enumerate(zip(X, X[1:])):
            m, q = (a + c) / 2, (-1) ** i
            if (i + k) % 5 != 4:
                b.put('HotelBed', m - 3.6 * q, -8, z, 0)
                b.put('Desk', a + 2.2 if q < 0 else c - 2.2, -13, z, 90 if q < 0 else -90)
            else:
                b.put('Table', m, -12, z), b.put('ChairDown', m + 4, -10, z, 50), b.loot('Corpse', m, -8, z, 40)
            if (i * 2 + k) % 3 == 0:
                b.loot(('Wardrobe', 'Safe', 'Wardrobe')[k], m - 1.5 * q, -18.2, z, 180)
        for x, r in ((-41, 0), (-21, 0), (20, 0), (40, 0)):
            b.put('HotelBed', x - 2, 16.4, z, 0), b.put('Bath', x + 6.2, 12, z, 90) if x != 20 else None, b.put('Toilet', x + 6.6, 19.6, z, 0)
        b.loot(('Toolbox', 'MedCabinet', 'AmmoBox')[k], -36 + 16 * k, 6 if k != 1 else 4.4, z, 180)
    # roof terrace and the front
    b.part('C')
    b.flat(-50, -20, 50, 22, 50, 3, holes=[h]), b.rail((h[0], h[2], 50), (h[0], h[3], 50)), b.rail((h[1], h[2], 50), (h[1], h[3], 50)), b.rail((h[0], h[3], 50), (h[1], h[3], 50))
    for x in (-36, -26, 22, 34):
        b.put('RoundTable', x, -8, 50, x), b.p.tube('Rust:steel', [(x, -8, 53), (x, -8, 58)], .1, 5)
        with b.p.at(x, -8, 57):
            b.p.lathe('Stucco:rose' if x < 0 else 'Stucco:cream', [(4, 0), (0, 1.6)], 8), b.p.lathe('Stucco:cream', [(0, 1.5), (4, -.05)], 8)
    b.p.box('Brick:white', -30, 10, 50, -18, 20, 59, 'z', True), b.loot('Crate', -14, 14, 50, 0), b.loot('AmmoBox', 40, 14, 50, 60)
    b.ring(-50, -20, 50, 22, 12.4, CROWN), b.ring(-50, -20, 50, 22, 48.6, CROWN)
    for x in X[1:-1]:
        block(b.p, 'Stone', x - .9, x + .9, 14.4, 52.6, -20, -21.5, .3, U(b.rng))
    for z in (14, 26, 38):                                   # balconies
        for a, c in ((-33.5, -17), (17, 33.5)):
            b.p.box('Stone', a + 1.4, -24, z - .8, c - 1.4, -20, z, '', True)
            with b.p.at(0, 0, z):
                iron(b.p, a + 1.5, c - 1.5, -23.8, False), b.p.solid(a + 1.5, -24, 0, c - 1.5, -23.6, 3.4)
    b.p.box('Stone', -11, -29, 11.6, 11, -20, 12.8, '', True)
    for x in (-10, 10):
        b.column(x, -28, -.5, 11.6, .7, 'Rust:yellow', n=10)
    b.sign('x', -29, -1, 0, 12.8, 'HOTEL CENTRAL', 21, 3, 'Rust:wine', 'Rust:yellow')
    for i, c in enumerate('HOTEL'):                          # upright neon sign
        with b.on('y', 47, 1, -24.6, 44 - i * 5.4):
            text(b.p, 'Glow' if c in 'HOE' else 'Rust:cream', c, 4.2, 4, .4, True)
    b.p.box('Rust:wine', 46.4, -27.4, 21, 46.9, -21.6, 49.4), b.p.tube('Rust:steel', [(46.6, -21, 46), (46.6, -20, 46)], .3, 5)
    return b


def Store():
    b = Arch('Store', 15, 'Rust:steel', 'Stone', 'Brick:ochre', 'Stucco:white')
    p = b.p
    x0, y0, x1, y1 = -50, -36, 50, 36
    b.ground(x0, y0, x1, y1, 'Tiles:grey')
    b.shell(x0, y0, x1, y1, 0, 14, [('shop', x, 15, .8, 11) for x in (-40, -22)] + [('glass', -9.4, 5), ('dbl', 0, 9), ('glass', 9.4, 5)] + [('shop', x, 15, .8, 11) for x in (22, 40)], [('gate', -30, 14, 0, 11, dict(up=7)), ('gate', -12, 14, 0, 11, dict(up=2.5)), ('door', 8), ('win', 34, 9)],
            [('shop', -22, 14, .8, 11), ('dbl', -4, 8), ('win', 22)], [('shop', -22, 14, .8, 11), ('shop', -4, 14, .8, 11), ('door', 20)])
    b.wall('x', 16, -49, 49, 0, 14, [('gap', -28, 8), ('door', 10), ('gap', 40, 6)]), b.wall('y', 20, 16.3, 35, 0, 14, [('door', 24)])
    for x in (-32, -18, 18, 32):
        for y in (-22, 0):
            b.column(x, y, 0, 13, 1, 'Stucco:white', True)
    for i in range(3):
        b.put('Checkout', -12 + i * 5.2 - (0 if i < 2 else -9), -27, 0, 0)
    for i in range(4):
        b.put('GlassCase', -44 + i * 7.6, -8 + 5 * (i % 2), 0, 90 * (i % 2)), b.put('GlassCase', 24 + i * 7, -8 + 5 * (i % 2), 0, 90 * (i % 2))
    for x in (-42, -36, -26):
        b.put('StoreRack', x, -18, 0, 0), b.put('StoreShelf', x, 14.6, 0, 0)
    for x in (24, 32, 40):
        b.put('StoreShelf', x, -20, 0, 0), b.put('StoreShelf', x, -18.4, 0, 180), b.put('StoreRack', x, 14, 0, 0) if x != 40 else None
    for i in range(6):                                       # stock room and loading dock
        b.put('StoreRack', -45 + i * 9, 20, 0, 180 * (i % 2)) if i not in (2,) else None
    b.put('Pallets', -20, 29), b.put('Pallets', -40, 30, 0, 30), b.put('Forklift', -5, 28, 0, 130), b.loot('Crate', -24, 24, 0, 10), b.loot('Crate', 2, 32, 0, 0), b.loot('Toolbox', 14, 33), b.loot('Corpse', -36, 24, 0, 70), b.loot('Safe', 46, 33, 0, -90), b.put('Desk', 40, 26), b.put('Files', 30, 33.6), b.loot('Corpse', 6, -14, 0, 20)
    h = None
    esc = lambda y, r, x, z, dz: (b.flight(x, y, r, 4, z, z + dz, 26, 'Rust:steel', 'LR'))
    esc(-4, -90, -14, 0, 14)
    for x, y in ((-34, -28), (34, -28), (-34, 6), (34, 6), (-20, 26), (36, 26), (0, -30)):
        b.lamp(x, y, 13, x in (-34, 0))
    b.dirt(-48, -34, 48, 14, 0, 6)
    # first floor: clothes and beds
    b.part('B')
    sh = (26, 33.4, 18, 31.6)
    b.p, q = b.parts[0], b.p
    b.p = q
    H1, H2 = (-16, 12, -10, 8), (-12, 16, -10, 8)
    s1 = b.ustair(28, 17.4, 0, 3.2, 0, 14, 9, 4)
    b.slab(x0, y0, x1, y1, 14, 'Parquet', holes=[H1, s1])
    big = lambda L: [('steel', x, 14, 2, 11) for x in L]
    b.shell(x0, y0, x1, y1, 14, 13, big((-40, -22, 0, 22, 40)), big((-38, -18, 4, 38)), big((-20, 4)), big((-20, 4)))
    for a, c in (((-16, -10), (12, -10)), ((-16, 8), (12, 8)), ((-16, -10), (-16, 8)), ((12, -1), (12, 8))):
        b.rail((*a, 14), (*c, 14))
    b.wall('x', 16, 10, 49, 14, 13, [('gap', 16, 6), ('door', 42)]), b.wall('y', 20, 16.3, 35, 14, 13, [('gap', 32, 5)]), b.wall('y', 36, 16.3, 35, 14, 13, [('door', 30)])
    for i in range(5):
        for y in (-28, -18):
            b.put('StoreRack', -42 + i * 8, y, 14, 90 * ((i + (y > -20)) % 2)) if i != 3 else None
    for x, y in ((26, -26), (38, -26), (26, -12), (38, -12)):
        b.put('HotelBed', x, y, 14, 0)
    for x in (-40, -30, -20):
        b.put('Sofa', x, 12, 14, 0), b.put('Table', x, 6, 14), b.put('Wardrobe', x, 33.6, 14)
    b.put('Television', -8, 33, 14), b.put('Television', -3, 33, 14), b.put('Fridge', 3, 33.6, 14), b.put('Stove', 7, 33.6, 14), b.loot('Wardrobe', 47, 2, 14, -90), b.loot('Corpse', -28, -22, 14, 30), b.loot('Crate', 44, 20, 14), b.loot('Toolbox', -46, 24, 14)
    # second floor: toys, café, offices
    b.part('C')
    b.flight(14, 2.4, 90, 4, 14, 27, 26, 'Rust:steel', 'LR'), b.ustair(28, 17.4, 0, 3.2, 14, 27, 9, 4)
    b.slab(x0, y0, x1, y1, 27, 'Parquet', holes=[H2, s1])
    b.shell(x0, y0, x1, y1, 27, 13, big((-40, -22, 0, 22, 40)), big((-38, -18, 4, 38)), big((-20, 4)), big((-20, 4)))
    for a, c in (((-12, -10), (16, -10)), ((-12, 8), (16, 8)), ((16, -10), (16, 8)), ((-12, -10), (-12, 0))):
        b.rail((*a, 27), (*c, 27))
    b.wall('x', 16, 10, 49, 27, 13, [('gap', 16, 6), ('door', 42)]), b.wall('y', 20, 16.3, 35, 27, 13, [('gap', 32, 5)]), b.wall('y', 36, 16.3, 35, 27, 13, [('door', 30)])
    for x, y in ((-42, -28), (-32, -26), (-22, -29), (-41, -16), (-30, -15)):
        b.put('RoundTable', x, y, 27, x)
    b.counter(-46, -4, -30, -2.6, 27), b.put('Fridge', -45, 4, 27, 90), b.put('Stove', -38, 5, 27)
    for x in (24, 32, 40):
        b.put('StoreShelf', x, -26, 27), b.put('Toys', x, -20, 27, x), b.put('StoreShelf', x, -10, 27, 180)
    for x in (-40, -31, -22, -13):
        b.put('Desk', x, 26, 27), b.put('Files', x + 4, 34, 27)
    b.loot('Safe', -46, 33, 27, 90), b.loot('Safe', 46, 33, 27, -90), b.loot('Crate', 4, 30, 27, 40), b.loot('Corpse', 36, -4, 27, 80)
    for z in (14, 27):
        for x, y in ((-34, -26), (34, -20), (-34, 8), (34, 8), (-14, 26)):
            b.lamp(x, y, z + 12, (x + z) % 3 == 0)
    b.part('D')
    b.flat(x0, y0, x1, y1, 40, 3, holes=[(-14, 16, -11, 9), s1]), b.ustair(28, 17.4, 0, 3.2, 27, 40, 9, 4)
    for q in (s1[0], s1[1]):
        b.rail((q, s1[2], 40), (q, s1[3], 40))
    b.p.solid(-14, -11, 40, 16, 9, 43)
    for i in range(8):                                       # glass vault over the light well
        a, c = math.pi * i / 8, math.pi * (i + 1) / 8
        A, C = (-1 - 10 * math.cos(a), 40.5 + 8 * math.sin(a)), (-1 - 10 * math.cos(c), 40.5 + 8 * math.sin(c))
        for k in range(5):
            u, v = -14 + 6 * k, -8 + 6 * k
            if (i * 3 + k) % 7:
                for g in (-1, 1):
                    b.p.poly('Glass', [(u, *A), (v, *A), (v, *C), (u, *C)], (0, g * (A[0] + C[0] + 2), g * (A[1] + C[1] - 81)))
        for k in range(6):
            b.p.tube('Rust:teal', [(-14 + 6 * k, *A), (-14 + 6 * k, *C)], .28, 5, False)
        b.p.tube('Rust:teal', [(-14, *A), (16, *A)], .18, 5, False)
    for ax, pos, a, o in (('x', y0, 50, -1), ('x', y1, 50, 1), ('y', x0, 36, -1), ('y', x1, 36, 1)):
        with b.on(ax, pos, o):
            n = 5 if a == 50 else 4
            for i in range(n + 1):
                u = -a + 2 * a * i / n
                u = min(max(u, -a + 1.4), a - 1.4) if o else u
                block(b.p, 'Stone', u - 1.4, u + 1.4, 14, 43.6, 0, -1.1, .2, U(b.rng))
    b.ring(x0, y0, x1, y1, 12.6, CROWN), b.ring(x0, y0, x1, y1, 39, CROWN)
    b.awning('x', y0, -1, -31, 11.4, 34, 6, ('Stucco:green', 'Stucco:cream')), b.awning('x', y0, -1, 31, 11.4, 34, 6, ('Stucco:green', 'Stucco:cream'))
    with b.on('x', y0, -1, 0, 43.6):
        b.p.box('Stone', -22, -1, 0, 22, .6, 3)
        with b.p.at(0, -.6, 3):
            text(b.p, 'Rust:yellow', 'UNIVERSAL', 7, 46, .7, True)
        for x in (-20, -7, 7, 20):
            b.p.tube('Rust:steel', [(x, .4, 3), (x, .4, 9)], .16, 4), b.p.tube('Rust:steel', [(x, .4, 9), (x, 6, -2)], .13, 4)
    b.sign('x', y0, -1, 0, 11, 'DEPARTMENT STORE', 18, 2, 'Rust:dark', 'Rust:yellow')
    return b


def stepped(b, x0, x1, y, z, h, skin, n=4, side=-1, cap='Stone'):
    """stepped gable of an old town house"""
    m, w = (x0 + x1) / 2, (x1 - x0) / 2
    for i in range(n):
        a = w * (1 - i / n)
        b.p.box(skin, m - a, y - .5, z + h * i / n, m + a, y + .5, z + h * (i + 1) / n, 'zZ', True)
        for q in (-1, 1):
            u, v = sorted((q * a, q * (a - w / n - .1)))
            b.p.box(cap, m + u - .15, y - .75, z + h * (i + 1) / n, m + v + .15, y + .75, z + h * (i + 1) / n + .45)
    b.p.box(cap, m - w / n - .2, y - .8, z + h, m + w / n + .2, y + .8, z + h + .5)


def Pharmacy():
    b = Arch('Pharmacy', 21, 'Wood:white', 'stone1', 'Stucco:mint', 'Stucco:white')
    b.ground(-14, -18, 14, 20, 'Tiles:mint')
    b.shell(-14, -18, 14, 20, 0, 13, [('shop', -6.6, 11, .8, 10), ('door', 4, 4.6), ('win', 10, 5)], [('door', -8), ('win', 6, 6)])
    b.wall('x', 5, -13, 13, 0, 13, [('gap', -9, 5), ('door', 10)])
    b.counter(-8, -2, 8, -.6, mat='Wood:brown'), b.p.box('Wood:brown', -6, 3.4, 0, 7, 4.6, 10, '', True)
    for i in range(9):                                       # wall of drawers and jars
        for k in range(6):
            x, z = -5.7 + i * 1.4, .6 + k * 1.5
            b.p.box('Rust:cream' if k < 3 else 'Glass', x, 3.2, z, x + 1.2, 3.4, z + 1.2, 'Y'), b.p.box('Rust:yellow', x + .45, 3.1, z + .55, x + .75, 3.2, z + .7, 'Y') if k < 3 else None
    b.put('MedShelf', -12.4, -11, 0, 90), b.put('MedShelf', -12.4, -6, 0, 90), b.put('MedShelf', 12.4, -2, 0, -90), b.put('GlassCase', -4, -11, 0, 90), b.loot('MedCabinet', 13, 2, 0, -90)
    b.put('MedShelf', -3, 18.6), b.put('MedShelf', 1.4, 18.6), b.put('LabTable', -2, 12), b.put('Fridge', 12, 18), b.loot('Safe', 12, 13, 0, -90), b.loot('Crate', -11, 9, 0, 90), b.loot('MedCabinet', -4, 5.4, 0, 180)
    h = (4.4, 12.6, 6.5, 17.5)
    b.lamp(0, -9, 12, True), b.lamp(-4, 12, 12, False)
    b.ladder(17, 16, 180, 0, 13), b.p.box('Rust:steel', 14, -.6, 12, 18.9, 3.4, 13, '', True), b.rail((18.9, -.6, 13), (18.9, 3.4, 13)), b.rail((14, -.6, 13), (18.9, -.6, 13))
    b.part('B'), b.slab(-14, -18, 14, 20, 13, 'Parquet')
    b.shell(-14, -18, 14, 20, 13, 12, [('win', -7, 5), ('win', 0, 4), ('win', 7, 5)], [('win', -7, 5), ('win', 7, 5)], (), [('door', 1.4)])
    b.wall('x', 4, -13, 13, 13, 12, [('door', 8)]), b.wall('y', 0, 4.3, 19, 13, 12, [('gap', 8, 5)])
    b.put('Bed', -10, 15, 13), b.loot('Wardrobe', -4, 18.4, 13), b.put('Sofa', -10, -8, 13, 90), b.put('Television', -2, -15.6, 13, 180), b.put('Table', 4, -8, 13), b.put('Bookcase', -9, 2.8, 13), b.put('Bath', 11.8, 13, 13, 90), b.put('Toilet', 4, 18, 13), b.loot('Safe', 11, -15, 13, -90)
    b.part('C'), b.slab(-14, -18, 14, 20, 25, 'Wood:old'), b.gable(-14, -17, 14, 20, 24, 15, 'y', 'Rust:wine', 1.4)
    n = 12                                                   # curved gable
    P = [(14.4, 0), (14.4, 3), (12.6, 4), (11, 7), (10, 11), (7.6, 12.6), (6.4, 15), (3.6, 17.6), (0, 18.4)]
    P = P + [(-x, z) for x, z in P[-2::-1]]
    for g, y in ((-1, -18), (1, -17)):
        for (a, c), (d, e) in zip(P, P[1:]):
            b.p.poly('Stucco:mint', [(a, y, 24 + c), (d, y, 24 + e), (0, y, 24)], (0, g, 0))
    for (a, c), (d, e) in zip(P, P[1:]):
        b.p.poly('Stone', [(a, -18.4, 24 + c), (d, -18.4, 24 + e), (d, -16.8, 24 + e), (a, -16.8, 24 + c)], (c - e, 0, a - d)), b.p.tube('Stone', [(a, -18.2, 24 + c), (d, -18.2, 24 + e)], .35, 5, False)
    b.p.solid(-14, -18, 24, 14, -17, 32)
    with b.p.at(0, -18.1, 33, tilt=90):
        b.p.lathe('Stone', [(2.6, 0), (2.6, .4), (1.9, .5)], 16), b.p.lathe('Glass', [(1.9, .1), (0, .12)], 16)
    b.ring(-14, -18, 14, 20, 23.4), b.sign('x', -18, -1, -4, 10.6, 'PHARMACY', 17, 2, 'Rust:exit', 'Rust:white')
    with b.p.at(12.6, -21, 17):                              # green cross
        for x0, z0, x1, z1 in ((-.6, -2, .6, 2), (-2, -.6, 2, .6)):
            b.p.box('Rust:exit', x0, -.3, z0, x1, .3, z1)
        b.p.tube('Rust:steel', [(0, .2, 0), (0, 3, 0)], .12, 5)
    return b


def Bakery():
    b = Arch('Bakery', 22, 'Wood:brown', 'stone0', 'Brick:white', 'Stucco:cream')
    b.ground(-16, -18, 16, 20, 'Tiles:sand')
    b.shell(-16, -18, 16, 20, 0, 12, [('shop', -8, 12, 2.4, 9.6), ('door', 1.6, 4.6), ('shop', 10, 9, 2.4, 9.6)], [('dbl', 9, 7), ('win', -8, 6)], (), [('door', 3.4)])
    b.wall('x', 0, -15, 15, 0, 12, [('gap', 11, 5), ('hatch', -6, 9, 3.6, 8)])
    b.counter(-13, -9, 3, -7.6, mat='Wood:brown'), b.put('BreadShelf', -10, -1.4), b.put('BreadShelf', 4, -1.4), b.put('GlassCase', 13.8, -8, 0, -90), b.loot('Corpse', 9, -12, 0, 30)
    b.put('BreadOven', -9, 16.4), b.put('MessTable', -5, 7), b.put('Sink', 1.4, 18.6), b.put('BreadShelf', -14.8, 6, 0, 90), b.loot('Crate', 4, 13, 0, 40), b.loot('Toolbox', 13, 11)
    for k in range(7):                                       # flour sacks
        with b.p.at(13 - 1.5 * (k % 3), 17 - 1.2 * (k // 3), .9 * (k // 5), 10 * k):
            b.p.lathe('Stucco:cream', [(0, 0), (.8, .1), (.9, .8), (.6, 1.5), (.2, 1.8), (0, 1.8)], 8)
    b.lamp(-3, -12, 11, True), b.lamp(0, 8, 11, True)
    b.part('B')
    h = (-15, -10.4, 1, 13.4)
    b.ladder(18.6, 19, 180, 0, 12), b.p.box('Rust:steel', 16, 3, 11, 20.5, 7, 12, '', True), b.rail((20.5, 3, 12), (20.5, 7, 12)), b.rail((16, 3, 12), (20.5, 3, 12))
    b.slab(-16, -18, 16, 20, 12, 'Parquet')
    b.shell(-16, -18, 16, 20, 12, 12, [('win', x, 5) for x in (-10, 0, 10)], [('win', -8, 6), ('win', 8, 6)], (), [('door', 5)])
    b.wall('x', 2, -15, 15, 12, 12, [('gap', -10, 5), ('door', 12.6)]), b.wall('y', -2, 2.3, 19, 12, 12, [('door', 14)])
    b.put('Stove', -14.4, 12, 12, 90), b.put('Sink', -8, 18.6, 12), b.put('Table', -8, 10, 12), b.put('Fridge', -4, 18.4, 12), b.put('Bed', 3, 15, 12), b.loot('Wardrobe', 10, 18.4, 12), b.put('Bookcase', 1, .8, 12), b.put('Table', 2, -9, 12), b.put('Television', -14.2, -9, 12, 90), b.loot('Safe', 14, -15, 12, -90)
    b.flight(8, 1, 180, 3.8, 12, 24, 12, 'Wood:old')
    b.part('C'), b.slab(-16, -18, 16, 20, 24, 'Wood:old', holes=[(5.8, 10.2, -11, 1)]), b.gable(-16, -17.4, 16, 19.5, 26, 17, 'y', 'Rust:rust', .4)
    b.p.ramps.pop(), b.p.ramps.pop()                         # the attic can be used
    for q in (-1, 1):
        b.p.wall('y', q * 15.5, 1, -18, 20, 23, 26, (), *(('Brick:white', 'Wood:old') if q < 0 else ('Wood:old', 'Brick:white')))
    for i in range(6):
        for q in (-1, 1):
            b.p.solid(*sorted((q * (16 - i * 2.7), q * (13.6 - i * 2.7)))[:1], -18, 26 + i * 2.9, sorted((q * (16 - i * 2.7), q * (13.6 - i * 2.7)))[1], 20, 27.5 + i * 2.9)
    stepped(b, -16, 16, -17.5, 23, 22, 'Brick:white', 6), b.p.wall('x', 19.5, 1, -16, 16, 23, 26, (), 'Wood:old', 'Brick:white')
    b.loot('Crate', -9, 14, 24, 20), b.loot('AmmoBox', -4, -13, 24, 0), b.put('Bed', 5, 14, 24, 0)
    b.awning('x', -18, -1, -2, 11.6, 27, 5, ('Panel:yellow', 'Stucco:cream')), b.sign('x', -18.2, -1, 0, 18.6 - 6.2, 'BAKERY', 15, 2, 'Rust:wine', 'Rust:cream')
    with b.p.at(-14, -21.6, 18):                             # golden pretzel
        b.p.tube('Rust:yellow', [(1.5 * math.sin(a) * (1 + .3 * math.cos(2 * a)), 0, 1.3 * math.cos(a)) for a in np.linspace(0, TAU, 21)], .3, 6, False), b.p.tube('Rust:yellow', [(-1.2, 0, -.8), (.9, .1, .9)], .26, 6), b.p.tube('Rust:yellow', [(1.2, 0, -.8), (-.9, .1, .9)], .26, 6), b.p.tube('Rust:dark', [(0, 0, 1.4), (0, 3.6, 1.8)], .12, 5)
    return b


def Books():
    b = Arch('Books', 23, 'Wood:white', 'Stone', 'Stucco:blue', 'Paper:lemon')
    b.ground(-13, -18, 13, 20, 'Parquet')
    b.shell(-13, -18, 13, 20, 0, 12, [('door', -8.6, 4.4), ('shop', 3, 15, 1.6, 9.8)], [('door', 8), ('win', -4, 6)])
    for x in (-3.6, 3, 9.6):
        for y in (-8, -1):
            b.put('Bookcase', x, y, 0, 90), b.put('Bookcase', x + 1.5, y, 0, -90)
    b.put('BookTable', 2, -14), b.row('Bookcase', -11.8, -8, 0, 5, 3, 0, 90), b.wall('x', 6.5, -12, 12, 0, 12, [('gap', -8, 5), ('door', 9)])
    b.put('Desk', 0, 14), b.put('Bookcase', -11.8, 16, 0, 90), b.loot('Safe', -5, 8.4, 0, 180), b.loot('Crate', 5, 17, 0, 20)
    h = None
    b.lamp(-6, -12, 11, True), b.lamp(0, 13, 11, False)
    b.ladder(-15, 18, 180, 0, 12), b.p.box('Rust:steel', -17, 2, 11, -13, 6, 12, '', True), b.rail((-17, 2, 12), (-17, 6, 12)), b.rail((-17, 2, 12), (-13, 2, 12))
    b.part('B'), b.slab(-13, -18, 13, 20, 12, 'Parquet')
    b.shell(-13, -18, 13, 20, 12, 12, [('hole', 0, 13, 0, 10)], [('win', -5, 6), ('win', 6, 5)], [('door', 4)])
    # bay window over the shop
    X = [(-7.6, -18.), (-4.6, -23.), (4.6, -23.), (7.6, -18.)]
    for i, ((ax, ay), (cx, cy)) in enumerate(zip(X, X[1:])):
        L = math.hypot(cx - ax, cy - ay)
        with b.p.at((ax + cx) / 2, (ay + cy) / 2, 12, math.degrees(math.atan2(cy - ay, cx - ax))):
            w = L - 1.6
            b.p.wall('x', .4, .8, -L / 2, L / 2, -1, 11, [(-w / 2, w / 2, 2.6, 9.4)], 'Stucco:blue', 'Paper:lemon', 'Wood:white')
            from facade import window
            for k in range(2 if i == 1 else 1):
                q = w / (2 if i == 1 else 1)
                with b.p.at(-w / 2 + q * (k + .5), .3, 2.6):
                    window(b.p, q, 6.8, b.rng, 'Wood:white', 'curtain' if k else '', .5)
            ledge(b.p, 'Wood:white', -L / 2 - .3, L / 2 + .3, [(.3, 0), (.7, .4), (.7, 1)], 0, 10, (0, 0)), ledge(b.p, 'Wood:white', -L / 2 - .3, L / 2 + .3, [(.2, 0), (.6, .4), (.6, .9)], 0, -1, (0, 0))
    b.p.poly('Parquet', [(x, y, 12.03) for x, y in X], (0, 0, 1)), b.p.poly('Stucco:white', [(x, y, 11) for x, y in X], (0, 0, -1)), b.p.poly('Stucco:white', [(x, y, 22.8) for x, y in X], (0, 0, -1)), b.p.solid(-5.5, -22.6, 11, 5.5, -18, 12)
    with b.p.at(0, 0, 23.):
        for (ax, ay), (cx, cy) in zip(X, X[1:]):
            b.p.poly('Rust:teal', [(ax * 1.08, ay - .5, 0), (cx * 1.08, cy - .5, 0), (0, -17.6, 5)], (ax + cx, ay + cy + 36, 6))
    b.wall('x', 1, -12, 12, 12, 12, [('door', -6), ('gap', 8, 5)]), b.put('Bookcase', 0, -.2, 12), b.put('Table', 0, -10, 12), b.put('Sofa', 10.6, -9, 12, -90), b.put('Bed', 9, 14, 12), b.loot('Wardrobe', 2, 18.4, 12), b.loot('Safe', -10, 17, 12, 90), b.put('Desk', -3, 5, 12, 180)
    b.part('C'), b.slab(-13, -18, 13, 20, 24, 'Wood:old'), b.gable(-13, -18, 13, 20, 23.4, 13, 'x', 'Rust:dark', 1.8)
    with b.on('x', -14, -1, 0, 27):                          # attic window
        b.p.box('Stucco:blue', -3, 0, 0, 3, 7, 6, 'z'), frame(b.p, 'Wood:white', -2, 1, 2, 5, -.25, 0, .3), pane(b.p, -1.8, 1.2, 1.8, 4.8, -.04, 'whole', b.rng), b.p.poly('Stucco:blue', [(-3, 0, 6), (3, 0, 6), (0, 0, 8.6)], (0, -1, 0))
        for q in (-1, 1):
            b.p.poly('Rust:dark', [(q * 3.6, -.6, 5.7), (0, -.6, 8.9), (0, 9, 8.9), (q * 3.6, 9, 5.7)], (q, 0, 1.2))
    b.sign('x', -18, -1, 3, 10.1, 'BOOKS', 14, 1.7, 'Rust:dark', 'Rust:cream')
    return b


def Cafe():
    b = Arch('Cafe', 24, 'Rust:steel', 'plain', 'Tiles:teal', 'Stucco:cream')
    b.ground(-26, -16, 26, 18, 'Tiles:mint', 'Concrete')
    g = lambda L: [('glass', x, 9, 0, 10) for x in L]
    b.shell(-26, -16, 26, 18, 0, 13, g((-20, -10, 10)) + [('dbl', 0, 8), ('shop', 20, 9, .8, 10)], [('door', -16), ('win', 0, 7), ('win', 14, 7)], [('shop', -8, 10, .8, 10)], [('shop', -8, 10, .8, 10), ('door', 4)])
    b.wall('x', 6, -25, 25, 0, 13, [('gap', -20, 5), ('hatch', 0, 12, 3.6, 8), ('door', 18)])
    b.counter(-10, 1, 14, 2.4, mat='Tiles:teal'), b.row('BarStool', -8, -1, 3.4, 0, 7), b.p.box('Rust:steel', -4, 1.1, 3.7, -1, 2.3, 5.4)
    for x, y in ((-20, -10), (-12, -9), (20, -10), (12, -10), (-20, 0)):
        b.put('RoundTable', x, y, 0, 3 * x)
    for x, y in ((-21, -25), (-10, -26), (11, -25), (21, -26)):    # terrace
        b.put('RoundTable', x, y, -.05, x), b.p.tube('Rust:steel', [(x, y, 0), (x, y, 8.7)], .12, 5)
        with b.p.at(x, y, 7):
            b.p.lathe('Rust:wine', [(4.4, 0), (0, 1.8)], 8), b.p.lathe('Stucco:cream', [(0, 1.7), (4.4, -.05)], 8)
    b.put('Stove', -6, 16.6), b.put('Stove', -9, 16.6), b.put('Fridge', 8, 16.4), b.put('Fridge', -24, 12, 0, 90), b.put('Table', 2, 12), b.put('Sink', 20, 16.6), b.loot('Crate', 22, 10, 0, 90), b.loot('Toolbox', -14, 9), b.loot('Corpse', 12, 4, 0, 90), b.loot('Safe', 24, 14, 0, -90)
    b.lamp(-14, -5, 12, True), b.lamp(14, -5, 12), b.lamp(0, 12, 12, False)
    b.part('B')
    b.p.box('Concrete', -30, -22, 12, 30, 21, 13.4, '', True), b.p.rect('Felt', -29.8, -21.8, 29.8, 20.8, 13.45)
    for x in (-28, -9.5, 9.5, 28):
        b.p.tube('Rust:cream', [(x, -20.6, -.6), (x * .97, -20.6, 12)], .35, 8), b.p.solid(x - .4, -21, 0, x + .4, -20.2, 12)
    b.ladder(32.2, 19, 180, 0, 13.4), b.p.box('Rust:steel', 29.9, 1.6, 12.4, 34, 5.6, 13.4, '', True), b.rail((34, 1.6, 13.4), (34, 5.6, 13.4)), b.rail((30, 1.6, 13.4), (34, 1.6, 13.4)), b.p.box('Brick:white', -14, 8, 13.4, -10, 12, 19, 'z', True), b.p.box('Rust:zinc', 6, 4, 13.4, 14, 10, 16.4, 'z', True), b.loot('AmmoBox', -20, 14, 13.4, 20)
    with b.p.at(0, -20, 13.4):
        text(b.p, 'Rust:wine', 'CAFE MIRA', 5, 34, .6, True)
    with b.p.at(23, -18, 13.4):                              # giant cup
        b.p.lathe('Rust:cream', [(1.6, 0), (2.6, 1), (3.2, 4), (2.8, 4), (2.2, 1.4), (0, 1.2)], 16), b.p.tube('Rust:cream', [(3, 0, 3.4), (4.4, 0, 3), (4.2, 0, 1.6), (2.7, 0, 1.2)], .3, 6), b.p.lathe('Wood:bark', [(2.8, 3.4), (0, 3.4)], 16)
    return b


def Fuel():
    b = Arch('Fuel', 25, 'Rust:steel', 'plain', 'Stucco:white', 'Stucco:white')
    b.g = .2
    b.ground(-22, 6, 22, 28, 'Tiles:grey', 'Concrete', 1.4)
    b.shell(-22, 6, 22, 28, 0, 12, [('shop', -14, 12, .8, 9), ('dbl', -3, 7), ('shop', 7, 9, .8, 9), ('gate', 16.6, 9, 0, 9, dict(up=6))], [('door', -14), ('gate', 16.6, 9, 0, 9, dict(up=3))], [('win', 16)], ())
    b.wall('y', 11.4, 7, 27, 0, 12, [('door', 23.8)]), b.wall('x', 20, -21, 11, 0, 12, [('gap', -8, 5), ('door', 6)])
    b.counter(3, 11, 9, 12.4, mat='Rust:wine'), b.put('StoreShelf', -16, 12, 0, 0), b.put('StoreShelf', -16, 13.4, 0, 180), b.put('StoreShelf', -9, 13, 0, 90), b.put('Fridge', -20.4, 18, 0, 90), b.put('Fridge', -20.4, 15, 0, 90), b.put('FreezerChest', -2, 18.4), b.loot('Safe', 9, 18, 0, -90), b.loot('Crate', -18, 24, 0, 0), b.put('Desk', 0, 25), b.put('Toilet', 9.4, 26)
    b.put('WorkBench', 13.6, 14, 0, 90), b.loot('Toolbox', 20, 12, 0, 90), b.lamp(-6, 13, 11, True), b.lamp(16, 16, 11, False)
    b.flat(-22, 6, 22, 28, 12, 2), b.ladder(-24, 25, 180, 0, 12), b.p.box('Rust:steel', -26, 9.4, 11, -21, 13, 12, '', True)
    b.sign('x', 6, -1, -4, 10, 'SHOP', 12, 1.8, 'Rust:wine', 'Rust:cream')
    b.part('B')                                              # canopy with pumps
    b.p.box('Rust:white', -28, -30, 15, 28, -2, 17.4, '', True)
    for q, (ax, pos, o) in enumerate((('x', -30, -1), ('x', -2, 1), ('y', -28, -1), ('y', 28, 1))):
        with b.on(ax, pos, o, 0 if ax == 'x' else -16, 15):
            block(b.p, 'Rust:wine', -28 if q < 2 else -14, 28 if q < 2 else 14, .5, 1.8, 0, -.3, .08)
    for x in (-14, 14):
        b.p.box('Concrete', x - 2.4, -24, -.3, x + 2.4, -8, .6, 'z', True), b.p.box('Rust:cream', x - .8, -17, .6, x + .8, -15, 15, 'zZ', True)
        b.put('FuelPump', x, -21, .57, 90), b.put('FuelPump', x, -11, .57, 90)
        for y in (-23, -9):
            b.p.box('Glow' if (x < 0) == (y < -20) else 'Stucco:white', x - 2, y - .6, 14.8, x + 2, y + .6, 15, 'Z')
    with b.on('x', -30.3, -1, 0, 15.3):
        text(b.p, 'Rust:white', 'SECTOR OIL', 1.6, 24, .15)
    b.put('CarC', -6, -16, -.2, 8), b.loot('Crate', 7, -9, -.15, 30)
    with b.p.at(36, -32, 0):                                 # price pylon
        b.p.box('Rust:steel', -.4, -.4, -.3, .4, .4, 24, 'zZ', True), b.p.box('Rust:wine', -4, -.8, 13, 4, .8, 24)
        for i, t in enumerate(('OIL', '95  0.42', '98  0.51', 'D   0.38')):
            for r in (0, 180):
                with b.p.at(rot=r):
                    with b.p.at(0, -.9, 21.4 - i * 2.6):
                        text(b.p, 'Rust:cream', t, 1.6, 6.6, .08)
    return b


def ParkDeck():
    b = Arch('ParkDeck', 26, 'Rust:steel', '', 'Concrete', 'Concrete')
    b.g = .3
    x0, y0, x1, y1 = -56, -36, 56, 36
    b.ground(x0, y0, x1, y1, 'Asphalt', 'Concrete', 1.5)
    ramp1, ramp2 = (-18, 18, 20, 34), (-18, 18, -34, -20)
    for z in (0, 12):
        for x in (-55, -28, 0, 28, 55):
            for y in (-35, -18, 18, 35):
                b.p.box('Concrete', x - .9, y - .9, z, x + .9, y + .9, z + 11, 'zZ', True)
    def deck(z, hole):
        b.slab(x0, y0, x1, y1, z, 'Asphalt', 'Concrete', holes=[hole] if hole else ())
        for ax, pos, a, c, o in (('x', y0 + .4, x0, x1, -1), ('x', y1 - .4, x0, x1, 1), ('y', x0 + .4, y0, y1, -1), ('y', x1 - .4, y0, y1, 1)):
            b.p.wall(ax, pos, .8, a, c, z - 1.6, z + 3, (), 'Concrete', 'Concrete', top=True)
            with b.on(ax, pos + o * .4, o, (a + c) / 2, z):
                block(b.p, 'Rust:yellow' if z < 20 else 'Rust:white', -(c - a) / 2 + 1, (c - a) / 2 - 1, .8, 1.6, 0, -.12, .04)
        if hole:
            b.rail((hole[0], hole[2], z), (hole[1], hole[2], z)), b.rail((hole[0], hole[3], z), (hole[1], hole[3], z))
    deck(12, ramp1)
    for (a, c, d, e), z, up in ((ramp1, 0, '+x'), (ramp2, 12, '-x')):
        lo, hi = (a, c) if up == '+x' else (c, a)
        b.p.poly('Asphalt', [(lo, d, z), (hi, d, z + 12), (hi, e, z + 12), (lo, e, z)], (0, 0, 1)), b.p.poly('Concrete', [(lo, d, z - 1), (hi, d, z + 11), (hi, e, z + 11), (lo, e, z - 1)], (0, 0, -1))
        for y, n in ((d, -1), (e, 1)):
            b.p.poly('Concrete', [(lo, y, z - 1), (hi, y, z + 11), (hi, y, z + 15), (lo, y, z + 3)], (0, n, 0)), b.p.poly('Concrete', [(lo, y, z - 1), (hi, y, z + 11), (hi, y, z + 15), (lo, y, z + 3)], (0, -n, 0))
        b.p.ramp(a, d, z, c, e, z + 12, up)
    b.part('B'), deck(24, ramp2)
    # stair tower
    b.ground(56, 10, 72, 32, 'Concrete', 'Concrete', 1.5)
    for z in (0, 12, 24):
        b.shell(56, 10, 72, 32, z, 12, [('gap', 60, 5)] if z == 0 else [('steel', 64, 9)], [('steel', 64, 9)], [('hole', 13, 5, 0, 8)], [('steel', 26, 8)])
        if z:
            b.slab(56, 10, 72, 32, z, 'Concrete', 'Concrete', holes=[(59.75, 68.25, 17, 29.6)])
        if z < 24:
            b.ustair(64, 17, 0, 4, z, z + 12)
    b.flat(56, 10, 72, 32, 36, 1.4), b.rail((59.75, 17, 24), (59.75, 29.6, 24)), b.sign('y', 72, 1, 21, 26, 'P', 7, 7, 'Rust:teal', 'Rust:white')
    for n, x, y, z, r in (('CarA', -44, -26, 0, 0), ('CarB', -34, -27, 0, 182), ('Carcass', 40, -26, 0, 5), ('CarC', 30, 26, 0, 0), ('CarA', -40, 8, 0, 90), ('CarC', -46, 26, 12, 3), ('Carcass', -36, -24, 12, 170), ('CarB', 44, 24, 12, 180), ('CarA', 36, -25, 12, 0), ('CarB', -44, -24, 24, 0), ('ArmyTruck', 38, -4, 24, 80), ('Carcass', -30, 22, 24, 40)):
        b.put(n, x, y, z, r)
    for n, x, y, z, r in (('Crate', 48, 4, 0, 20), ('Corpse', -10, 0, 0, 60), ('Toolbox', 26, -30, 0, 0), ('Crate', -50, 0, 12, 90), ('Corpse', 10, -6, 12, 20), ('AmmoBox', 50, -30, 24, 0), ('Crate', 0, 8, 24, 10), ('Corpse', 30, -14, 24, 0)):
        b.loot(n, x, y, z, r)
    for z in (0, 12):
        for x in (-42, -14, 14, 42):
            b.lamp(x, 0, z + 11, (x + z) % 4 == 2, 3)
    return b
