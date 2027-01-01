"""Buildings of the Train Station: every function draws one of a kind. Front to -y, see arch.py."""
import math
import numpy as np
import rail
from arch import Arch, TAU
from works import beam
from props import prop


@prop
def Bus(p, rng):
    """city bus, 30 long, doors open: walk in at the front, out at the back; floor at 2"""
    for y in (-9, 9):
        for x in (-4.2, 4.2):
            with p.at(x, y, 1.6, 0, roll=90):
                p.lathe('Rust:dark', [(0, -.5), (1.6, -.5), (1.6, .5), (0, .5)], 12)
    p.box('Rust:dark', -4.4, -15, 1, 4.4, 15, 2, '', True)
    for x in (-4.6, 4.6):
        for a, b in ((-15, -12.6), (-7.6, 7.6), (12.6, 15)) if x > 0 else ((-15, 15),):
            p.box('Rust:cream', min(x, x * .96), a, 1.2, max(x, x * .96), b, 5.4, '', False), p.solid(x - .2, a, 1.2, x + .2, b, 10)
            p.poly('Glass', [(x, a, 5.4), (x, b, 5.4), (x, b, 9), (x, a, 9)], (x, 0, 0)), p.poly('Glass', [(x * .98, a, 5.4), (x * .98, b, 5.4), (x * .98, b, 9), (x * .98, a, 9)], (-x, 0, 0))
        for y in np.linspace(-14.8, 14.8, 7):
            p.box('Rust:cream', x * .97 - .12, y - .2, 5.4, x * .97 + .12, y + .2, 9)
    p.box('Rust:wine', -4.7, -15.1, 3, -4.55, 15.1, 4.2, 'x')
    for y in (-15, 15):
        p.box('Rust:cream', -4.5, min(y, y * .98), 1.2, 4.5, max(y, y * .98), 5.4, '', False), p.solid(-4.5, y - .2, 1.2, 4.5, y + .2, 10), p.poly('Glass', [(-4.3, y, 5.4), (4.3, y, 5.4), (4.3, y, 9), (-4.3, y, 9)], (0, y, 0)), p.poly('Glass', [(-4.3, y * .99, 5.4), (4.3, y * .99, 5.4), (4.3, y * .99, 9), (-4.3, y * .99, 9)], (0, -y, 0))
    p.box('Rust:cream', -4.7, -15.1, 9, 4.7, 15.1, 10.2, '', True), p.box('Rust:dark', -3, -15.3, 9.1, 3, -15, 10, 'Y')
    for y in (-5, -1.6, 1.8, 5.2):
        p.box('Rust:teal', -4.2, y - 1, 2, -1.4, y + 1, 3.6, '', True), p.box('Rust:teal', -4.2, y + .7, 3.6, -1.4, y + 1, 5.8)
    p.ramp(4.4, -12.4, 0, 6.6, -7.8, 2, '-x'), p.ramp(4.4, 7.8, 0, 6.6, 12.4, 2, '-x'), p.box('Rust:steel', 4.4, -12.4, .9, 5.5, -7.8, 1.1), p.box('Rust:steel', 4.4, 7.8, .9, 5.5, 12.4, 1.1)


@prop
def WreckCar(p, rng):
    """passenger car on its side"""
    with p.at(0, 0, 5.4, 0, tilt=90):
        rail.PassengerCar(p, rng)


def GrandStation():
    """main building: hall under a glass vault with galleries, restaurant and offices in the west wing, luggage store and waiting room in the east wing, clock tower to climb"""
    b = Arch('GrandStation', 101, 'Wood:brown', 'Stone', 'Stucco:cream', 'Stucco:cream')
    p = b.p
    b.ground(-40, -30, 40, 30, 'Tiles:sand', 'Stone'), b.ground(-105, -20, -40, 20, 'Parquet', 'Stone'), b.ground(40, -20, 105, 20, 'Tiles:sand', 'Stone'), b.ground(-66, -38, -48, -20, 'Stone', 'Stone')
    b.shell(-40, -30, 40, 30, 0, 20, [('arch', -25, 12, 3, 16), ('dbl', -8, 7, 0, 11), ('dbl', 8, 7, 0, 11), ('arch', 25, 12, 3, 16)], [('arch', -25, 12, 3, 16), ('dbl', -8, 7, 0, 11), ('dbl', 8, 7, 0, 11), ('arch', 25, 12, 3, 16)], [('hole', -6, 10, 0, 10), ('hole', 8, 8, 13, 19.4)], [('hole', -6, 10, 0, 10), ('hole', 8, 8, 13, 19.4)])
    W = [-98, -88, -78]
    b.shell(-105, -20, -40, 20, 0, 13, [('tall', x, 6) for x in W] + [('door', -57)], [('tall', x, 6) for x in (-96, -80, -50)] + [('door', -64)], [('door', -8), ('win', 8)], [('hole', -6, 10, 0, 10)])
    b.shell(40, -20, 105, 20, 0, 13, [('tall', x, 6) for x in (50, 62, 74, 86, 98)], [('tall', x, 6) for x in (50, 80, 96)] + [('gate', 64, 11, 0, 10, dict(up=8))], [('hole', -6, 10, 0, 10)], [('door', -8), ('win', 8)])
    b.counter(-34, 20, -14, 21.4), b.counter(14, 20, 34, 21.4)
    for x, y, r in ((-24, -8, 0), (-24, 1, 180), (20, -8, 0), (20, 1, 180), (0, 4, 90)):
        b.put('SeatRow', x, y, 0, r), b.put('Suitcases', x + 6, y + 3, 0, 40 * x)
    b.put('Kiosk', 30, 8, 0, -90), b.loot('Safe', -30, 26, 0, 0), b.loot('Corpse', -6, -14, 0, 40), b.loot('Corpse', 8, 14, 0, 110), b.loot('Toolbox', 24, 25, 0, 0)
    for x in (-34, 34):                                      # columns under the galleries
        for y in (-22, -12, 2, 12, 22):
            b.column(x, y, 0, 12, .9, 'Stone')
    # west: restaurant and kitchen; east: waiting room and left luggage
    b.wall('x', 4, -104, -41, 0, 13, [('door', -98), ('hatch', -84, 9), ('gap', -57, 6)]), b.wall('y', -70, -19, 4, 0, 13, [('gap', -9, 7)]), b.wall('y', -70, 4, 19, 0, 13, [('door', 12)])
    for x, y in ((-98, -12), (-88, -6), (-78, -12), (-99, -2), (-78, -2)):
        b.put('RoundTable', x, y, 0, 20 * x)
    b.counter(-91, .4, -78, 1.8), b.put('Stove', -92, 18), b.put('Stove', -88, 18), b.put('Sink', -76, 18.4), b.put('Fridge', -102, 15, 0, 90), b.put('Table', -84, 11), b.loot('Crate', -101, 9, 0, 90), b.loot('MedCabinet', -71, 8, 0, -90), b.loot('Corpse', -86, -14, 0, 20)
    h0 = b.ustair(-50, 5, 0, 4.2, 0, 13, 8.6, 4)
    b.wall('x', -2, 41, 104, 0, 13, [('gap', 48, 6), ('door', 78), ('door', 99)]), b.wall('y', 70, -2, 19, 0, 13, [('hole', 6, 8, 0, 10)])
    for x, r in ((56, 180), (66, 0), (80, 180), (90, 0)):
        b.put('SeatRow', x, -11, 0, r + 90)
    for x in (76, 82, 88, 94, 100):
        b.put('StoreShelf', x, 12.4, 0, 90)
    b.cage(70.6, 2, 104, 2, gap=(26, 5)), b.put('Suitcases', 84, 16, 0, 10), b.put('Suitcases', 92, 6, 0, 70), b.put('Lockers', 104, -14, 0, -90), b.loot('Safe', 102, 17, 0, 0), b.loot('Crate', 73, 17.6, 0, 0), b.loot('Wardrobe', 46, -17.6, 0, 180), b.loot('Corpse', 84, -6, 0, 80), b.loot('Toolbox', 66, 1, 0, 10)
    h1 = b.ustair(50, 5, 0, 4.2, 0, 13, 8.6, 4)
    for x, y, l in ((-88, -8, 1), (-88, 12, 0), (-56, -8, 1), (56, -10, 1), (86, -10, 0), (86, 9, 1)):
        b.lamp(x, y, 12, l)
    p = b.part('G')                                          # galleries and the bridge over the doors
    for q in (-1, 1):
        a = sorted((q * 39, q * 32.6))
        p.box('Parquet', a[0], -29, 11.9, a[1], 29, 13, '', True), b.rail((q * 32.7, -23, 13), (q * 32.7, 29, 13), True, 'Rust:dark')
    p.box('Parquet', -32.6, -29, 11.9, 32.6, -23, 13, '', True), b.rail((-32.6, -23.1, 13), (32.6, -23.1, 13), True, 'Rust:dark')
    with p.at(0, -23.4, 14):                                 # departures
        pass
    p.box('Rust:dark', -13, 24, 12, 13, 25, 20, '', False)
    for i, t in enumerate(('DEPARTURES', '08:20 EVACUATION 3', '08:50 EVACUATION 3', '09:30 CANCELLED')):
        b.sign('x', 24, -1, 0, 18 - 1.9 * i, t, 24, 1.6, None, 'Rust:yellow' if i else 'Rust:white')
    b.loot('AmmoBox', 0, -26, 13, 0), b.loot('Corpse', -36, 24, 13, 90), b.loot('Toolbox', 36, 24, 13, 0), b.put('Sandbags', 12, -25, 13, 180)
    for x, y in ((-20, 0), (20, 0)):
        b.chandelier(x, y, 34, 4, 9, x > 0)
    p = b.part('U')
    b.slab(-105, -20, -40, 20, 13, 'Parquet', holes=[h0]), b.slab(40, -20, 105, 20, 13, 'Parquet', holes=[h1])
    b.shell(-105, -20, -40, 20, 13, 12, [('win', x, 5) for x in W], [('win', x, 5) for x in (-96, -84, -74, -62)], [('win', -8), ('win', 8)], [('hole', 8, 8, 0, 6.4)]), b.shell(40, -20, 105, 20, 13, 12, [('win', x, 5) for x in (50, 62, 74, 86, 98)], [('win', x, 5) for x in (62, 74, 86, 98)], [('hole', 8, 8, 0, 6.4)], [('win', -8), ('win', 8)])
    b.wall('x', 4, -104, -41, 13, 12, [('door', -96), ('door', -76), ('gap', -62, 5), ('gap', -45, 6)]), b.wall('y', -86, -19, 4, 13, 12, [('gap', 0, 5)]), b.wall('y', -68, -19, 4, 13, 12, [('gap', 0, 5)]), b.wall('y', -86, 4, 19, 13, 12, ()), b.wall('y', -68, 4, 19, 13, 12, [('door', 15)])
    b.wall('x', -2, 41, 104, 13, 12, [('gap', 45, 6), ('door', 66), ('door', 94)]), b.wall('y', 80, -19, -2, 13, 12, [('gap', -10, 6)]), b.wall('y', 62, -2, 19, 13, 12, [('gap', 3, 6)]), b.wall('y', 84, -2, 19, 13, 12, [('door', 9)])
    for x, y, r in ((-95, -12, 180), (-77, -12, 180), (-95, 14, 0), (-77, 14, 0), (70, -14, 180), (92, 12, 0)):
        b.put('Desk', x, y, 13, r), b.put('Files', x + 5, y + (4.6 if r == 0 else -6), 13, r)
    b.loot('Safe', -102, -17, 13, 90), b.loot('Wardrobe', -71, 17.4, 13, 0), b.loot('MedCabinet', -69, -14, 13, -90), b.put('Sofa', -101, 8, 13, 90), b.put('Bed', 97, -14, 13, 180), b.put('Bed', 89, -14, 13, 180), b.put('Table', 72, 12, 13), b.loot('Safe', 101, 17, 13, 0), b.loot('AmmoBox', 76, 4, 13, 20), b.loot('Corpse', 54, -10, 13, 30), b.loot('Toolbox', 98, 2, 13, 0)
    for x, y, l in ((-95, -8, 1), (-77, -8, 0), (-95, 12, 0), (-77, 12, 1), (60, -10, 1), (92, -10, 0), (73, 9, 1), (94, 9, 0)):
        b.lamp(x, y, 24, l)
    p = b.part('R')
    b.flat(-105, -20, -40, 20, 25, 2.6), b.flat(40, -20, 105, 20, 25, 2.6), b.barrel(-40, -30, 40, 30, 20, 24, 'Rust:teal', 'Glass', 16, 'Glass')
    for y in np.linspace(-29.6, 29.6, 7):
        for i in range(16):
            a, c = math.pi * i / 16, math.pi * (i + 1) / 16
            beam(p, 'Rust:white', (-39.4 * math.cos(a), y, 20 + 23.4 * math.sin(a)), (-39.4 * math.cos(c), y, 20 + 23.4 * math.sin(c)), .4)
    for y, o in ((-30.2, -1), (30.2, 1)):                    # fan window
        for i in range(1, 8):
            a = math.pi * i / 8
            beam(p, 'Rust:white', (0, y, 20), (-39 * math.cos(a), y, 20 + 23 * math.sin(a)), .35)
    b.sign('x', -30, -1, 0, 16.4, 'CENTRAL STATION', 30, 3, 'Rust:teal', 'Rust:cream')
    # clock tower
    def tower(z, h, top=False):
        o = [('win', 0 - 57, 4)] if not top else [('hole', -61, 5, 3, 9), ('hole', -53, 5, 3, 9)]
        v = [('win', -29, 4)] if not top else [('hole', -33, 5, 3, 9), ('hole', -25, 5, 3, 9)]
        b.wall('x', -37.5, -66, -48, z, h, o, -1, 'Stone' if z == 0 else None), b.wall('y', -65.5, -38, -20, z, h, v if z else [('door', -35)], -1, 'Stone' if z == 0 else None), b.wall('y', -48.5, -38, -20, z, h, v if z else (), 1, 'Stone' if z == 0 else None)
        if z > 20:
            b.wall('x', -20.5, -66, -48, z, h, o if z > 30 else (), 1)
    b.part('T0'), tower(0, 13), b.ustair(-57, -33.6, 0, 3.6, 0, 13, 8, 4)
    HT = (-60.85 - .0, -53.15, -33.6, -21.6)
    for k, (z, h) in enumerate(((13, 12), (25, 12), (37, 12), (49, 12))):
        b.part('T%d' % (k + 1)), b.slab(-66, -38, -48, -20, z, 'Wood:old', holes=[HT]), tower(z, h, k == 3)
        b.ustair(-57, -33.6, 0, 3.6, z, z + 12, 8, 4) if k < 3 else None
    p = b.p
    b.loot('AmmoBox', -50.6, -35.6, 49, 0), b.loot('Corpse', -64, -30, 37, 90), b.loot('Toolbox', -50.6, -35.6, 25, 0), b.put('Sandbags', -57, -35.4, 49, 180)
    b.ring(-66, -38, -48, -20, 48), b.ring(-66, -38, -48, -20, 60)
    for (x, y, r) in ((-57, -38, 0), (-57, -20, 180), (-66, -29, -90), (-48, -29, 90)):
        with p.at(x, y, 43, r):
            with p.at(0, 0, 0, tilt=90):
                p.lathe('Stone', [(5.4, 0), (5.4, .8), (4.8, .9), (4.8, .5)], 24), p.lathe('Rust:white', [(4.8, .5), (0, .5)], 24)
            for i in range(12):
                t = TAU * i / 12
                p.box('Rust:dark', 4 * math.sin(t) - .2, -.75, 4 * math.cos(t) - .35, 4 * math.sin(t) + .2, -.55, 4 * math.cos(t) + .35)
            p.tube('Rust:dark', [(0, -.8, 0), (2.4, -.8, 1)], .22, 4), p.tube('Rust:dark', [(0, -.8, 0), (-.8, -.8, 3.8)], .16, 4)
    for q in range(4):
        with p.at(-57, -29, 61.6, 90 * q):
            p.poly('Rust:teal', [(-10.4, -10.4, 0), (10.4, -10.4, 0), (2, -2, 14), (-2, -2, 14)], (0, -1, .8)), p.poly('Rust:teal', [(-2, -2, 14), (2, -2, 14), (0, 0, 24)], (0, -1, .3))
    p.box('Stone', -67, -39, 60.6, -47, -19, 61.6, '', True), p.solid(-63, -35, 61, -51, -23, 75)
    return b


def EngineShed():
    """two round roofs side by side over two tracks with pits, workshop behind a brick wall, catwalk over the engines"""
    b = Arch('EngineShed', 102, 'Rust:steel', 'Stone', 'Brick:red', 'Brick:white')
    from places_works import pit_floor
    p, X, Y = b.p, 34, 48
    b.g = .6
    pit_floor(b, -X, -Y, 20, Y, [(-22, -17, -30, 30), (2, 7, -30, 30)], 'Concrete'), b.ground(20, -Y, X, Y, 'Concrete', 'Concrete', .6)
    b.shell(-X, -Y, X, Y, 0, 20, [('arch', -19.5, 15, 0, 17), ('arch', 4.5, 15, 0, 17), ('win', 27, 6, 3, 11)], [('arch', -19.5, 15, 0, 17), ('arch', 4.5, 15, 0, 17), ('door', 27)], [('arch', y, 9, 5, 16) for y in (-34, -18, 18, 34)] + [('door', 0)], [('steel', -34, 9, 4, 11), ('door', -20), ('steel', 0, 9, 4, 11), ('door', 30)])
    for x in (-19.5, 4.5):                                   # rails and steps into the pits
        for q in (-2.75, 2.75):
            p.box('Rust:steel', x + q - .2, -Y - 6, .02, x + q + .2, Y + 6, .45)
        b.flight(x, 23.4, 0, 4.8, -4.2, 0, 6.6, 'Concrete', ''), b.flight(x, -23.4, 180, 4.8, -4.2, 0, 6.6, 'Concrete', '')
    b.put('SteamEngine', -19.5, 0, .05, 90), b.put('DieselEngine', 4.5, 16, .05, 90)
    b.wall('y', 20, -47, 47, 0, 20, [('hole', -36, 8, 0, 9), ('door', -12), ('hole', 10, 8, 0, 9), ('door', 36)], skin='Brick:white'), b.wall('x', -4, 20.4, 33, 0, 11, [('door', 29)]), b.wall('x', 22, 20.4, 33, 0, 11, [('door', 24)])
    b.put('WorkBench', 31, -30, 0, -90), b.put('TurnBench', 30, 8, 0, 90), b.put('Lockers', 32.4, -42, 0, -90), b.put('Drums', 23.6, -44), b.put('Desk', 27, 40, 0, 180), b.put('Files', 32.6, 42, 0, -90), b.put('Pallets', -29, -40), b.put('Drums', -30, 42), b.put('WorkBench', -32, 9, 0, 90)
    b.loot('Toolbox', 24, 2, 0, 90), b.loot('Toolbox', -7, 40, 0, 0), b.loot('Crate', 23, 18, 0, 0), b.loot('Safe', 31, 45, 0, 0), b.loot('Corpse', -19.5, 10, -4.2, 90), b.loot('Crate', 4.5, -12, -4.2, 0), b.loot('Corpse', 14, -30, 0, 30), b.loot('Wardrobe', 31, 20, 0, 0)
    b.flight(-8, -34, 0, 4, 0, 14, 15, 'Rust:steel')
    p = b.part('B')
    p.box('Rust:steel', -10.4, -19, 12.9, -5.6, 46, 14, '', True), b.rail((-10.3, -19, 14), (-10.3, 46, 14)), b.rail((-5.7, -19, 14), (-5.7, 10, 14)), b.rail((-5.7, 15, 14), (-5.7, 46, 14)), b.rail((-10.3, 45.8, 14), (-5.7, 45.8, 14)), b.loot('AmmoBox', -8, 42, 14, 0), b.loot('Toolbox', -8, 2, 14, 0)
    b.rail((-5.7, 10, 14), (-5.7, 15, 14))
    b.slab(20, -47.4, 33.4, 47.4, 11, 'Concrete', holes=[])
    b.barrel(-X, -Y, 0, Y, 20, 11, 'Rust:zinc', 'Wood:old', 10, 'Brick:red'), b.barrel(0, -Y, X, Y, 20, 11, 'Rust:zinc', 'Wood:old', 10, 'Brick:red')
    for x in (-17, 17):                                      # smoke vents
        for y in (-30, 0, 30):
            p.box('Rust:rust', x - 2, y - 4, 30, x + 2, y + 4, 34, 'z'), p.poly('Rust:dark', [(x - 3, y - 5, 34), (x + 3, y - 5, 34), (x + 3, y + 5, 34), (x - 3, y + 5, 34)], (0, 0, 1))
        with p.at(x, -Y - .1, 25, tilt=90):
            p.lathe('Stone', [(3.4, 0), (3.4, .5), (2.7, .5)], 20), p.lathe('Glass', [(2.7, .2), (0, .2)], 20)
    for x, y, l in ((-19, -30, 1), (-19, 30, 0), (5, -30, 0), (5, 30, 1)):
        b.lamp(x, y, 26, l, 3, .6)
    for x, y, l in ((27, -20, 1), (27, 10, 0), (27, 36, 1)):
        b.lamp(x, y, 10, l)
    b.sign('x', -Y, -1, -7.4, 17.4, 'ENGINE SHED', 18, 2.4, 'Rust:dark', 'Rust:cream')
    return b


def FreightHall():
    """goods depot: floor at the height of the wagons, loading docks on both sides, deep roof, bonded store behind bars"""
    b = Arch('FreightHall', 103, 'Rust:steel', 'plain', 'Wood:old', 'Wood:old')
    p, X, Y, F = b.p, 48, 20, 4.
    b.ground(-X, -Y - 9, X, Y + 9, 'Concrete', 'Concrete')
    p.box('Concrete', -X, -Y - 7, 0, X, Y + 7, F, 'z', True), p.rect('Wood:old', -X + 1, -Y + 1, X - 1, Y - 1, F + .03)
    G = lambda L: [('gate', x, 12, 0, 11, dict(up=u)) for x, u in L]
    b.shell(-X, -Y, X, Y, F, 14, G(((-36, 11), (-12, 7), (12, 11), (36, 4))), G(((-36, 5), (-12, 11), (12, 8), (36, 11))), [('door', 0)], [('win', -10, 6, 4, 10), ('door', 6)])
    for q in (-1, 1):
        b.flight(q * 24, -Y - 13, 0, 7, -.55, F, 6, 'Concrete', ''), b.flight(q * 24, Y + 13, 180, 7, -.55, F, 6, 'Concrete', '')
        for x in np.linspace(-X + 2, X - 2, 7):
            p.box('Wood:bark', x - .4, q * (Y + 6) - .4, F, x + .4, q * (Y + 6) + .4, F + 12, '', True), beam(p, 'Wood:bark', (x, q * (Y + 6), F + 7), (x, q * (Y + 2), F + 12), .3)
    b.flight(-X - 6, 0, -90, 5, -.55, F, 6, 'Concrete', ''), b.flight(X + 6, 6, 90, 5, -.55, F, 6, 'Concrete', '')
    b.cage(20, 4, 47, 4, F, 9, (18, 5)), b.cage(20, 4, 20, 19, F, 9), b.p.box('Wood:old', 20, 4, F + 9, 47, 19, F + 10, '', True)
    for x, y, r in ((-40, -12, 4), (-27, -6, -8), (-30, 9, 12), (-4, 8, 0), (2, -11, 20), (22, -12, -6), (30, -5, 3)):
        b.put('Pallets', x, y, F, r)
    for x in (26, 32, 43):
        b.put('StoreShelf', x, 15, F, 90) if x < 40 else b.put('Lockers', x, 18, F)
    b.put('Forklift', -14, -4, F, 70), b.put('Drums', -44, 14, F), b.put('Desk', 42, -14, F, 180), b.loot('Safe', 44, 9, F, -90), b.loot('Crate', 23, 17, F, 0), b.loot('AmmoBox', 36, 17.4, F, 0), b.loot('Crate', -36, 2, F, 30), b.loot('Toolbox', -4, 16, F, 0), b.loot('Corpse', 10, 4, F, 60), b.loot('Corpse', -20, 14, F, 0), b.loot('Crate', 8, -23.6, F, 10), b.loot('Toolbox', -44, -16, F, 90), b.loot('AmmoBox', 38, 9, F, 0)
    for x, y, l in ((-34, 0, 1), (-10, 0, 0), (12, -4, 1), (34, -8, 1)):
        b.lamp(x, y, F + 13, l, 3, .6)
    b.part('B'), b.gable(-X, -Y, X, Y, F + 14, 9, 'x', 'Rust:rust', 1, skin='Wood:old')
    for q in (-1, 1):
        b.p.poly('Rust:rust', [(-X - 1, q * (Y + .6), F + 14.4), (X + 1, q * (Y + .6), F + 14.4), (X + 1, q * (Y + 9), F + 11.4), (-X - 1, q * (Y + 9), F + 11.4)], (0, q * 3, 8)), b.p.poly('Wood:old', [(-X - 1, q * (Y + .6), F + 14), (X + 1, q * (Y + .6), F + 14), (X + 1, q * (Y + 9), F + 11), (-X - 1, q * (Y + 9), F + 11)], (0, -q * 3, -8)), b.p.solid(-X - 1, min(q * Y, q * (Y + 9)), F + 11.6, X + 1, max(q * Y, q * (Y + 9)), F + 14)
    b.sign('x', -Y - 9, -1, 0, F + 11.4, 'GOODS DEPOT', 24, 2.6, 'Rust:dark', 'Rust:cream')
    return b


def HotelCosmos():
    """round tower hotel: a ring of rooms round the stairs, sky restaurant that looks over the whole map, sputnik on the roof"""
    b = Arch('HotelCosmos', 104, 'Rust:white', 'plain', 'Panel:pale', 'Stucco:rose')
    R, n = 21, 20
    b.disc(0, 0, R, 0, 'Tiles:sand', foot=True, n=n), b.drum(0, 0, R, -.6, .6, 'Concrete', 'Concrete', n)
    b.drum(0, 0, R, 0, 12, 'Panel:blue', 'Stucco:cream', n, gaps=(14, 15, 4, 0), wins=(11, 12, 17, 18, 2, 7), top=9)
    HS = (-8.1 / 2, 8.1 / 2, -6, 6.2)
    def rooms(z, top=False):
        b.wall('x', -7, -18.6, -4.6, z, 12, [('door', -11)]), b.wall('x', -7, 4.6, 18.6, z, 12, [('door', 11)]), b.wall('y', -4.7, -7, 7, z, 12), b.wall('y', 4.7, -7, 7, z, 12), b.wall('x', 7, -18.6, 18.6, z, 12, [('door', -11.6), ('door', 11.6)]), b.wall('y', 0, 7.4, 19.6, z, 12, [('hole', 12, 4.4, 0, 7.6)])
    def furnish(z, k):
        L = ('Wardrobe', 'Safe', 'Corpse', 'Toolbox', 'MedCabinet', 'Crate', 'Corpse', 'AmmoBox')
        b.put('Bed', -16.6, 2.4, z, 90), b.put('Bed', 16.6, -1 if k % 2 else 2.4, z, -90), b.put('Table', -8.6, -3.4, z), b.put('Bed', 5, 16.6, z, 0) if k % 2 else b.put('Sofa', 6, 17, z, 0), b.put('Bed', -7, 15.6, z, 0), b.put('Television', 6.2, 1, z, 90) if k % 2 else b.put('Desk', 15, -4, z, 180), b.put('Sofa', 0, -18, z, 180)
        b.loot(L[2 * k % 8], -7, 4.6, z, 0), b.loot(L[(2 * k + 1) % 8], 2.4, 9 if L[(2 * k + 1) % 8] != 'MedCabinet' else 8, z, 90 if L[(2 * k + 1) % 8] != 'MedCabinet' else 180)
        for x, y, l in ((-12, 0, k % 2), (12, 0, 1), (-9, 13, 1), (9, 13, (k + 1) % 2), (0, -13, 1)):
            if not k:                                        # part F is used again for every floor, lamps and all
                b.lamp(x, y, z + 11, l)
    rooms(0)
    b.counter(-15, -12, -9, -10.6), b.put('Sofa', 10, -13, 0, 150), b.put('PlantPot', 7, -17), b.put('Sofa', 17, 1, 0, -90), b.put('Stove', -5, 18), b.put('Fridge', -9, 17, 0, 20), b.put('Table', -9, 12), b.put('WashMachine', 5, 18.4), b.put('WashMachine', 8, 17.6, 0, -20)
    b.loot('Safe', -14, -8.6, 0, 0), b.loot('Corpse', 2, -12, 0, 30), b.loot('Crate', -14, 2, 0, 0), b.loot('Toolbox', 5, 9, 0, 0)
    b.ustair(0, -6, 0, 3.8, 0, 12, 8.2, 4)
    for x, y, l in ((-12, 0, 1), (12, 0, 0), (-8, 13, 0), (8, 13, 1), (0, -13, 1)):
        b.lamp(x, y, 11, l)
    def plate(z, r, mat):
        """round floor with the hole of the stairs"""
        p = b.p
        for a, c, d, e in ((-r, HS[0], None, None), (HS[1], r, None, None), (HS[0], HS[1], 'S', HS[2]), (HS[0], HS[1], 'N', HS[3])):
            m = max(1, round((c - a) / 2))
            for i in range(m):
                x0, x1 = a + (c - a) * i / m, a + (c - a) * (i + 1) / m
                h = math.sqrt(max(0, r * r - min(abs(x0), abs(x1)) ** 2)) if d is None or True else 0
                h0, h1 = math.sqrt(max(0, r * r - x0 * x0)), math.sqrt(max(0, r * r - x1 * x1))
                for g, P in ((1, None), (-1, None)):
                    q = z + .02 if g > 0 else z - 1.1
                    t = mat if g > 0 else 'Stucco:white'
                    if d is None:
                        p.poly(t, [(x0, -h0, q), (x1, -h1, q), (x1, h1, q), (x0, h0, q)], (0, 0, g))
                    elif d == 'S':
                        p.poly(t, [(x0, -h0, q), (x1, -h1, q), (x1, e, q), (x0, e, q)], (0, 0, g))
                    else:
                        p.poly(t, [(x0, e, q), (x1, e, q), (x1, h1, q), (x0, h0, q)], (0, 0, g))
                k = min(h0, h1) + .3
                p.solid(x0, -k if d != 'N' else e, z - 1.1, x1, k if d != 'S' else e, z)
    f = b.part('F')
    plate(12, R - .5, 'Parquet'), b.drum(0, 0, R, 11, 13, 'Panel:pale', 'Stucco:rose', n, wins=[i for i in range(n) if i % 5 != 4], top=8.6, sill=3.4)
    rooms(12), b.ustair(0, -6, 0, 3.8, 12, 24, 8.2, 4)
    for k in range(1, 4):
        b.again(f, 12 * k)
    for k in range(4):
        furnish(12 + 12 * k, k)
    # sky restaurant
    p, z, Q = b.part('S'), 60, 29
    plate(z, Q - .5, 'Parquet'), None
    for i in range(24):                                      # underside like a cup
        t0, t1 = TAU * i / 24, TAU * (i + 1) / 24
        p.poly('Panel:blue', [(R * math.cos(t0), R * math.sin(t0), z - 6), (R * math.cos(t1), R * math.sin(t1), z - 6), (Q * math.cos(t1), Q * math.sin(t1), z), (Q * math.cos(t0), Q * math.sin(t0), z)], (math.cos(t0), math.sin(t0), -1))
    b.drum(0, 0, Q, z, 12, 'Panel:blue', 'Stucco:cream', 24, wins=[i for i in range(24) if i % 6 != 5], top=10, sill=2.4)
    b.wall('y', -4.7, -7, 7, z, 12), b.wall('y', 4.7, -7, 7, z, 12), b.wall('x', 7, -5, 5, z, 12)
    for i in range(9):
        t = TAU * (i + .5) / 9
        b.put('RoundTable', 21 * math.cos(t), 21 * math.sin(t), z, 40 * i)
    b.counter(-4.6, 9, 4.6, 10.4, z), b.put('BarStool', -3, 12, z), b.put('BarStool', 1, 12, z), b.loot('Safe', 9, 0, z, -90), b.loot('AmmoBox', -9, 4, z, 0), b.loot('Corpse', 14, 10, z, 30), b.loot('Crate', -13, -8, z, 20), b.put('Piano', -12, 10, z, 30)
    for x, y, l in ((-15, 0, 1), (15, 0, 1), (0, 16, 0), (0, -16, 1)):
        b.lamp(x, y, z + 11, l)
    p = b.part('T')
    b.disc(0, 0, Q + .6, z + 13, 'Felt', 'Stucco:white', n=24)
    p.lathe('Rust:white', [(3, z + 13), (1, z + 16), (.6, z + 21)], 12)
    with p.at(0, 0, z + 25):
        p.lathe('Rust:zinc', [(4.4 * math.cos(a), 4.4 * math.sin(a)) for a in np.linspace(-1.57, 1.57, 10)], 18)
        for i in range(4):
            t = TAU * (i + .5) / 4
            p.tube('Rust:zinc', [(3 * math.cos(t), 3 * math.sin(t), 2), (15 * math.cos(t), 15 * math.sin(t), 9)], .2, 5)
    b.p.box('Concrete', -9, -28, 9.9, 9, -20, 11, '', True), b.keep.append((-9, -28, 9, -20))
    for x in (-8, 8):
        b.column(x, -27, -.6, 9.9, .5, 'Concrete', True)
    b.sign('x', -28, -1, 0, 10.4, 'HOTEL COSMOS', 18, 2.2, 'Stucco:blue', 'Rust:yellow')
    return b


def ControlCentre():
    """traffic control: a concrete box on stilts, cars stand below it, the wall with the lit track plan above"""
    b = Arch('ControlCentre', 105, 'Rust:steel', 'plain', 'Concrete', 'Stucco:cream')
    p, X, Y, F = b.p, 34, 20, 13
    b.ground(-X, -Y, X, Y, 'Concrete', 'Concrete')
    b.shell(-12, -6, 12, 12, 0, 12, [('glass', -7.6, 7, .4, 9), ('dbl', 2, 7), ('win', 9, 3)], [('door', -8)], [('win', 2, 6)], [('door', -2)])
    b.ustair(5.6, -1, 0, 4, 0, F, 8, 4)
    for x in (-32, -19, 19, 32):
        for y in (-18, -6, 6, 18):
            b.column(x, y, 0, 12, .9, 'Concrete', True)
    b.put('CarA', -25, -4, 0, 4), b.put('CarC', 25.6, 6, 0, 178), b.put('Desk', -7, 3, 0, 180), b.loot('Wardrobe', -10.6, 9, 0, 90), b.loot('Corpse', -2, 7, 0, 30), b.loot('Crate', 27, -13, 0, 20), b.loot('Toolbox', -25, 13, 0, 0), b.put('Sandbags', 0, -14), b.lamp(-5, 2, 11), b.lamp(-25, 0, 11.6, False), b.lamp(25, 0, 11.6, True)
    h = (5.6 - 4.25, 5.6 + 4.25, -1, 11)
    p = b.part('B')
    b.slab(-X, -Y, X, Y, F, 'Tiles:grey', 'Concrete', holes=[h])
    b.shell(-X, -Y, X, Y, F, 14, [('shop', x, 13, 3, 9) for x in (-25, -9, 9, 25)], [('win', -28, 5), ('win', 14, 5), ('win', 27, 5)], [('win', 0, 8, 3, 9)], [('win', -12, 6), ('door', 10)])
    b.wall('y', h[0] - .5, h[2], Y - 1, F, 14, [('door', 15)]), b.wall('y', h[1] + .5, h[2], Y - 1, F, 14, [('door', 15)]), b.wall('x', -4, 10.6, X - 1, F, 14, [('gap', 14, 5), ('door', 30)]), b.wall('y', 22, -4, Y - 1, F, 14, [('door', 6)])
    # plan of the lines on the north wall of the control room
    p.box('Rust:dark', -32, 18, F + 2, -1, 18.9, F + 12, '', True)
    for i, c in enumerate(('exit', 'wine', 'yellow', 'white', 'exit')):
        z = F + 3.6 + 1.7 * i
        p.box('Rust:' + c, -31, 17.8, z, -2, 18, z + .2, 'Y')
        for k in range(5):
            x = -29 + 5.6 * k + i * .7
            p.box('Glow' if (i * 3 + k) % 3 else 'Rust:wine', x, 17.6, z - .3, x + .7, 18, z + .5, 'Y')
        beam(p, 'Rust:' + c, (-24 + 4 * i, 17.9, z), (-21 + 4 * i, 17.9, z + 1.7), .2) if i < 4 else None
    for y in (-9, -1, 8):
        for x in (-26, -17, -8):
            p.box('Rust:olive', x - 3.4, y - 1, F, x + 3.4, y + 1.4, F + 3.2, 'z', True), b.put('Chair', x, y - 2.6, F, 0)
            for k in range(4):
                p.box(('Rust:wine', 'Rust:exit', 'Rust:yellow')[(k + int(x)) % 3], x - 2.6 + 1.5 * k, y, F + 3.2, x - 2 + 1.5 * k, y + .5, F + 3.4)
    for x in (25, 29, 33):                                   # relays and computers
        for y in (2, 9) if x < 33 else (2,):
            p.box('Rust:dark', x - .9, y - 2, F, x + .9, y + 2, F + 8.4, 'z', True)
            for k in range(4):
                p.box('Rust:exit' if k % 2 else 'Rust:yellow', x - .95, y - 1.4 + .8 * k, F + 5, x - .9, y - 1 + .8 * k, F + 5.4, 'x')
    b.put('Table', 20, -12, F), b.put('Sofa', 28, -17, F, 180), b.put('Fridge', 12, -18, F, 180)
    b.loot('Safe', 19, 2, F, -90), b.loot('Safe', -31, 14, F, 90), b.loot('MedCabinet', 11, 4, F, 90), b.loot('Corpse', -20, 4, F, 30), b.loot('AmmoBox', -4, -16, F, 0), b.loot('Toolbox', 25, 16, F, 0), b.loot('Crate', -31, -16, F, 90)
    for x, y, l in ((-22, -8, 1), (-10, 6, 0), (20, -12, 1), (28, 9, 1), (16, 8, 0)):
        b.lamp(x, y, F + 13, l)
    e = None
    p.box('Rust:steel', X, 7.4, F - 1.1, X + 5, 12.6, F, '', True), b.ladder(X + 2.9, 7.4 - 13, 0, 0, F), b.rail((X + 4.9, 7.4, F), (X + 4.9, 12.6, F)), b.rail((X, 12.5, F), (X + 4.9, 12.5, F))
    p = b.part('C')
    b.flat(-X, -Y, X, Y, F + 14, 2), b.put('ACUnit', -20, 6, F + 14.4), b.put('ACUnit', -12, 6, F + 14.4)
    with p.at(20, 4, F + 14):
        for q in ((-3, -3), (3, -3), (0, 3)):
            p.tube('Rust:wine', [(*q, 0), (0, 0, 38)], .25, 5)
        for z in (8, 16, 24):
            k = 1 - z / 38
            p.tube('Rust:white', [(-3 * k, -3 * k, z), (3 * k, -3 * k, z), (0, 3 * k, z), (-3 * k, -3 * k, z)], .18, 4, False)
    b.sign('x', -Y, -1, 0, F + 10.4, 'TRAFFIC CONTROL', 30, 2.4, 'Rust:dark', 'Rust:yellow')
    return b


def BusTerminal():
    """bus terminal: folded roof like a paper boat over a glass hall, benches, kiosk, diner"""
    b = Arch('BusTerminal', 106, 'Rust:teal', 'plain', 'Tiles:mint', 'Stucco:cream')
    p, X, Y = b.p, 36, 13
    b.ground(-X, -Y, X, Y, 'Tiles:sand', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 12, [('shop', x, 11, .6, 10) for x in (-29, -16)] + [('dbl', -4, 7), ('shop', 7, 11, .6, 10), ('dbl', 19, 7), ('shop', 29.6, 10, .6, 10)], [('win', -28), ('door', -16), ('win', 2, 8), ('door', 16), ('win', 28)], [('door', 0)], [('door', 0)])
    b.wall('x', 5, -35, -10, 0, 12, [('door', -30), ('door', -16)]), b.wall('y', -10, 5, 12, 0, 12), b.wall('y', -22, 5, 12, 0, 12), b.wall('x', 5, 22, 35, 0, 12, [('hatch', 28, 8)]), b.wall('y', 22, 5, 12, 0, 12, [('door', 8.6)])
    for x in (-26, -16, 3, 10):
        b.put('SeatRow', x, -4, 0, 90 if x in (-16, 10) else -90)
    b.counter(-7, 8, 8, 9.4), b.put('Suitcases', -21, -8, 0, 30), b.put('Suitcases', 14, 1, 0, 70), b.put('Stove', 32, 11), b.put('Fridge', 25, 11), b.put('RoundTable', 28, -5), b.put('Desk', -28, 9), b.put('Toilet', -13, 10.6), b.put('Toilet', -19, 10.6)
    b.loot('Safe', -33.6, 10, 0, 90), b.loot('Toolbox', 5, 11, 0, 0), b.loot('Corpse', -8, -2, 0, 60), b.loot('Crate', 33, -10, 0, 0), b.loot('Wardrobe', 33.6, 2.6, 0, 0), b.loot('MedCabinet', -10.6, 8, 0, -90)
    for x, y, l in ((-22, -4, 1), (0, -2, 0), (20, -4, 1), (-28, 9, 0), (29, 9, 1)):
        b.lamp(x, y, 11, l)
    p, n = b.part('B'), 8                                    # folded plates, far out over the bays
    p.box('Concrete', -X, -Y, 11, X, Y, 12, '', True)
    for i in range(n):
        x0, x1 = -44 + 11 * i, -33 + 11 * i
        m = (x0 + x1) / 2
        for a, c, z0, z1 in ((x0, m, 12, 17), (m, x1, 17, 12)):
            for g in (-1, 1):
                p.poly('Rust:white' if g > 0 else 'Rust:teal', [(a, -26, z0 + .3 * g), (c, -26, z1 + .3 * g), (c, 18, z1 + .3 * g), (a, 18, z0 + .3 * g)], (g * (z0 - z1), 0, g * 5.5))
            p.solid(a, -26, 12, c, 18, 14.6)
            p.poly('Rust:teal', [(a, -26, z0 - .3), (c, -26, z1 - .3), (c, -26, z1 + .3), (a, -26, z0 + .3)], (0, -1, 0))
    for x in (-38.5, -16.5, 5.5, 27.5, 38.5):
        beam(p, 'Rust:teal', (x - 3, -23, 13), (x, -23, -.6), .6), beam(p, 'Rust:teal', (x + 3, -23, 13), (x, -23, -.6), .6), p.solid(x - .6, -23.6, -.6, x + .6, -22.4, 12)
    b.keep.append((-44, -27, 44, 18))
    b.sign('x', -26, -1, 0, 11.3, 'BUS TERMINAL', 24, 2.6, 'Rust:wine', 'Rust:cream')
    return b


def CrewHouse():
    """half-timbered house of the train crews: dining room, baths, bunks upstairs, balcony to the yard"""
    b = Arch('CrewHouse', 107, 'Wood:brown', '', 'Stucco:white', 'Wood:old')
    p, X, Y = b.p, 30, 15
    b.ground(-X, -Y, X, Y, 'Wood:old', 'Stone')
    S = [-24, -14, 10, 22]
    b.shell(-X, -Y, X, Y, 0, 12, [('win', x, 5) for x in S] + [('door', -2)], [('win', -22, 5), ('door', -10), ('win', 8, 5), ('door', 24)], [('door', 7)], [('win', -6, 5), ('win', 7, 5)])
    b.wall('x', 1, -29, 29, 0, 12, [('gap', -18, 6), ('door', 12)]), b.wall('y', 4, -14, 1, 0, 12, [('gap', -8, 6)]), b.wall('y', -8, 1.4, 14, 0, 12, [('door', 10)]), b.wall('y', 16, 1.4, 14, 0, 12, [('door', 10)])
    b.put('MessTable', -20, -8), b.put('Table', -9, -10), b.put('Stove', -24, 13), b.put('Stove', -20, 13), b.put('Table', -18, 8), b.put('Lockers', 2, 13.4), b.put('Bath', 22, 4), b.put('Toilet', 28, 11, 0, -90), b.put('Sofa', 22, -12, 0, 180), b.put('Billiard', 15, -6, 0, 0)
    b.loot('Crate', -28, -12, 0, 0), b.loot('Toolbox', -13, 12, 0, 0), b.loot('Corpse', 9, -3, 0, 70), b.loot('MedCabinet', 29, 4.4, 0, -90), b.loot('Wardrobe', 27, -2, 0, 0)
    h = b.ustair(9.6, 1.6, 0, 3.8, 0, 12, 7.8, 4)
    for x, y, l in ((-18, -7, 1), (17, -7, 1), (-18, 8, 0), (0, 8, 1), (23, 8, 0)):
        b.lamp(x, y, 11, l)
    p = b.part('B')
    b.slab(-X, -Y, X, Y, 12, 'Wood:old', holes=[h])
    b.shell(-X, -Y, X, Y, 12, 11, [('win', x, 4) for x in (-25, -15, 8, 18, 26)] + [('door', -5)], [('win', x, 4) for x in (-22, -10, 2, 22)], [('win', -6), ('win', 7)], [('win', -6), ('win', 7)])
    b.wall('x', 1, -29, 5.4, 12, 11, [('door', -24), ('gap', -4, 6)]), b.wall('x', 1, 14, 29, 12, 11, [('door', 24)]), b.wall('y', -10, -14, 1, 12, 11, [('gap', -3, 5)]), b.wall('y', 14, -14, 14, 12, 11, [('door', -3)]), b.wall('y', -10, 1.4, 14, 12, 11, [('door', 8)])
    for x, y, r in ((-27, -11, 180), (-21, -11, 180), (-15, -11, 180), (-26, 11, 0), (-18, 11, 0), (20, -11, 180), (26, -11, 180), (20, 11, 0)):
        b.put('BunkBed', x, y, 12, r)
    b.put('Table', -4, 9, 12), b.put('Desk', 8, -12, 12, 180), b.loot('Safe', 12.4, -12, 12, -90), b.loot('Wardrobe', -28.6, -2, 12, 90), b.loot('Corpse', -14, 4, 12, 20), b.loot('AmmoBox', 27, 12, 12, 0), b.loot('Toolbox', -6, 13, 12, 0), b.loot('Crate', 27, -3, 12, 0)
    for x, y, l in ((-20, -7, 0), (2, -7, 1), (21, -7, 1), (-20, 8, 1), (0, 8, 0), (21, 8, 0)):
        b.lamp(x, y, 22, l)
    p.box('Wood:brown', -13, -Y - 6, 10.9, 3, -Y, 12, '', True), b.rail((-13, -Y - 5.9, 12), (3, -Y - 5.9, 12), True, 'Wood:brown'), b.rail((-12.9, -Y - 6, 12), (-12.9, -Y, 12), True, 'Wood:brown'), b.rail((2.9, -Y - 6, 12), (2.9, -Y, 12), True, 'Wood:brown'), b.keep.append((-13, -Y - 6, 3, -Y))
    for x in (-12.4, 2.4):
        b.column(x, -Y - 5.4, -.6, 10.9, .45, 'Wood:brown', True)
    for ax, pos, o, a, c, W in (('x', -Y, -1, -X, X, (-25, -15, -5, 8, 18, 26)), ('x', Y, 1, -X, X, (-22, -10, 2, 22)), ('y', -X, -1, -Y, Y, (-6, 7)), ('y', X, 1, -Y, Y, (-6, 7))):     # timber frame on the upper floor
        with b.on(ax, pos, o, 0, 12):
            s = 1 if (ax == 'x') == (o < 0) else -1
            L = [(s * a, s * c)] if s > 0 else [(-c, -a)]
            u0, u1 = L[0]
            for z in (-.4, 10.2):
                p.box('Wood:bark', u0 - .3, -.35, z, u1 + .3, 0, z + .8, '')
            for w in sorted([u0 + .4, u1 - .4] + [s * w + e for w in W for e in (-2.9, 2.9)]):
                p.box('Wood:bark', w - .35, -.3, 0, w + .35, 0, 10.4, '')
            for w0, w1 in ((u0 + .4, s * (W[0] if s > 0 else W[-1]) - 2.9), (s * (W[-1] if s > 0 else W[0]) + 2.9, u1 - .4)):
                beam(p, 'Wood:bark', (w0, -.15, .4), (w1, -.15, 10), .25) if abs(w1 - w0) > 1 else None
    b.part('C'), b.slab(-X, -Y, X, Y, 23, 'Concrete', 'Wood:old'), b.gable(-X, -Y, X, Y, 23, 15, 'x', 'Rust:wine', 2, skin='Stucco:white', hip=5)
    for x in (-16, 0, 16):                                   # dormers
        b.p.box('Stucco:white', x - 2.6, -Y - .6, 24, x + 2.6, -4, 31, '', False), b.p.box('Glass', x - 1.6, -Y - .7, 26, x + 1.6, -Y - .6, 30, 'Y'), b.p.poly('Rust:wine', [(x - 3.4, -Y - 1.4, 30.6), (x, -Y - 1.4, 34), (x, -2, 34), (x - 3.4, -2, 30.6)], (-3, 0, 3)), b.p.poly('Rust:wine', [(x + 3.4, -Y - 1.4, 30.6), (x, -Y - 1.4, 34), (x, -2, 34), (x + 3.4, -2, 30.6)], (3, 0, 3)), b.p.poly('Stucco:white', [(x - 2.6, -Y - .6, 31), (x + 2.6, -Y - .6, 31), (x, -Y - .6, 33.6)], (0, -1, 0))
    b.p.box('Brick:red', 20, 3, 30, 24, 7, 44, 'z')
    b.sign('x', -Y - 6, -1, -5, 9.4, 'TRAIN CREWS', 14, 1.6, 'Rust:teal', 'Rust:cream')
    return b


def CustomsHouse():
    """customs: lane with barrier under a roof, search room, cells, the cage with seized goods"""
    b = Arch('CustomsHouse', 108, 'Rust:steel', 'plain', 'Brick:sand', 'Stucco:green')
    p, X, Y = b.p, 30, 17
    b.ground(-X, -Y, X, Y, 'Tiles:grey', 'Concrete')
    b.shell(-X, -Y, X, Y, 0, 13, [('bars', -22, 6), ('door', -10), ('win', 2, 6), ('dbl', 14, 7), ('bars', 25, 5)], [('bars', -22, 6), ('door', -4), ('bars', 10, 6), ('door', 24)], [('door', -9)], [('bars', -8, 6), ('gate', 7, 10, 0, 9, dict(up=6))])
    b.wall('x', 0, -29, 29, 0, 13, [('door', -25), ('gap', -4, 6), ('door', 22)]), b.wall('y', -16, -16, 0, 0, 13, [('hatch', -8, 8)]), b.wall('y', 6, -16, 0, 0, 13, [('gap', -6, 6)]), b.wall('y', -12, 0, 16, 0, 13, [('door', 4)]), b.wall('y', 8, 0, 16, 0, 13, [('door', 6)])
    b.put('XRay', -4, -11, 0, 0), b.put('Table', -10, -5), b.put('Desk', -23, -11, 0, 180), b.put('Files', -28.4, -5, 0, 90), b.put('SeatRow', 12, -2, 0, 0), b.counter(18, -11, 27, -9.6), b.put('Suitcases', 0, -12, 0, 20)
    b.cage(-12, 9.6, 7.6, 9.6, 0, 9, (8, 5)), b.p.box('Rust:dark', -12, 9.6, 9, 7.6, 16, 9.4, '', True)
    for x in (-27, -20):                                     # two cells
        b.put('Bed', x, 13, 0, 0)
    b.cage(-29, 7, -12.4, 7, 0, 9, (6, 4.4)), b.put('Toilet', -15, 14.6)
    b.loot('Safe', 5.6, 13, 0, -90), b.loot('Crate', -9, 14, 0, 0), b.loot('Crate', 2, 14.4, 0, 10), b.loot('AmmoBox', -10.6, 11.4, 0, 0), b.loot('Corpse', -17, 11, 0, 90), b.loot('MedCabinet', 29, -3, 0, -90), b.loot('Toolbox', 26, 13, 0, 0), b.loot('Wardrobe', -18, -14, 0, 180), b.loot('Corpse', 12, -9, 0, 30), b.put('Pallets', 17, 11), b.loot('Safe', -27.6, -14.6, 0, 180)
    for x, y, l in ((-22, -8, 1), (-5, -8, 1), (18, -8, 0), (-21, 9, 0), (-2, 6, 1), (19, 8, 1)):
        b.lamp(x, y, 12, l)
    p = b.part('B')
    e = b.fire(-X, -1, 13, -1, 0, 1)
    b.flat(-X, -Y, X, Y, 13, 2.4, gaps=[('W', e, 4)]), b.loot('Crate', 14, 6, 13, 30), b.put('Sandbags', 0, -14, 13), b.put('ACUnit', -12, 6, 13.4), b.loot('AmmoBox', 24, -12, 13, 0)
    p.box('Rust:white', -24, -Y - 20, 14, 30, -Y, 16, '', True), p.box('Rust:wine', -24.2, -Y - 20.2, 14.6, 30.2, -Y - 20, 15.4, 'Y')     # roof over the lane
    for x in (-22, 3, 28):
        b.column(x, -Y - 18, -.6, 14, .6, 'Rust:white', True)
    for x, t in ((-10, 20), (15, 74)):                       # barriers, one up, one down
        p.box('Rust:dark', x - 9.6, -Y - 11, -.6, x - 8.4, -Y - 9.8, 3.4, 'z', True)
        for i in range(6):
            a = math.radians(t if t > 40 else 0)
            p.box('Rust:wine' if i % 2 else 'Rust:white', x - 9 + (i * 2.8) * math.cos(a), -Y - 10.6, 2.8 + i * 2.8 * math.sin(a), x - 9 + (i * 2.8 + 2.8) * math.cos(a) + .3, -Y - 10.2, 3.3 + (i * 2.8 + 2.8) * math.sin(a), '', False) if t < 40 else beam(p, 'Rust:wine' if i % 2 else 'Rust:white', (x - 9 + i * 2.8 * math.cos(a), -Y - 10.4, 3 + i * 2.8 * math.sin(a)), (x - 9 + (i + 1) * 2.8 * math.cos(a), -Y - 10.4, 3 + (i + 1) * 2.8 * math.sin(a)), .25)
    b.keep.append((-24, -Y - 20, 30, -Y)), b.put('Barrier', -14, -Y - 15, -.5, 8)
    b.sign('x', -Y - 20, -1, 3, 16, 'CUSTOMS CONTROL', 30, 2.6, 'Rust:white', 'Rust:wine')
    return b
