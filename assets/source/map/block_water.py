"""Sewers: a sewage works on the surface with ten buildings, each one of a kind; below it the real map: tunnels on a 28 grid that link ten big halls, four stairs and a collapsed chamber."""
import exits
import export
import places_deep as deep
import places_water as pw
import rail
import town
import under
import works
import yards
from arch import place
from blockkit import Site, HALF

S = None
# hall: middle cell, half size in cells, sides with a tunnel mouth (offset 0)
HALLS = dict(WaterHall=(0, 0, 2, 1, 'EWNS'), PumpHall=(-9, 6, 1, 1, 'ENS'), OldBasin=(-1, 10, 2, 1, 'EWS'), MetroStation=(9, 8, 3, 1, 'EW'), Shelter=(9, -6, 2, 1, 'EW'), Laboratory=(-10, -7, 1, 1, 'EN'), Sinkhole=(0, -9, 1, 1, 'EWN'),
             SmugglersDen=(10, 3, 2, 1, 'EW'), Catacombs=(-14, -4, 1, 1, 'EN'), MushroomCave=(9, -11, 1, 1, 'EW'))
PATHS = [[(3, 0), (17, 0)], [(5, 0), (5, 14)], [(14, -12), (14, 8), (13, 8)], [(14, -6), (12, -6)], [(6, -6), (4, -6)], [(4, 0), (4, -9), (2, -9)], [(0, -7), (0, -2)], [(-2, -9), (-5, -9)], [(-5, -14), (-5, -7), (-8, -7)],
         [(-10, -5), (-10, 0)], [(-3, 0), (-16, 0)], [(-9, 4), (-9, 0)], [(-7, 6), (-5, 6), (-5, 10), (-4, 10)], [(-1, 8), (-1, 3), (0, 3), (0, 2)], [(2, 10), (5, 10)], [(-14, 0), (-14, 6)], [(-9, 8), (-9, 13)],
         [(13, 3), (14, 3)], [(7, 3), (5, 3)], [(-12, -4), (-10, -4)], [(-14, -2), (-14, 0)], [(11, -11), (14, -11)], [(7, -11), (4, -11), (4, -9)]]
STAIRS = {(14, -12): 3, (-5, -14): 3, (5, 14): 1, (-14, 6): 1, (-9, 13): 1}      # cell: side (E N W S)
OUT = {(17, 0): 0, (-16, 0): 2}                                                    # outfalls = ways out
DIR = ((1, 0), (0, 1), (-1, 0), (0, -1))


DEEP = dict(SmugglersDen='smugglers', Catacombs='catacombs', MushroomCave='cave')


def build():
    global S
    s = S = Site('Sewe', 91, tuple(HALLS))
    C, F = 28, under.F
    # ================= below =================
    link = {}
    for P in PATHS:
        for (a, b), (c, d) in zip(P, P[1:]):
            n = max(abs(c - a), abs(d - b))
            L = [(a + (c - a) * i // n, b + (d - b) * i // n) for i in range(n + 1)]
            for q in L:
                link.setdefault(q, set())
            for q, r in zip(L, L[1:]):
                k = DIR.index((r[0] - q[0], r[1] - q[1]))
                link[q].add(k), link[r].add((k + 2) % 4)
    for n, (a, b, w, h, D) in HALLS.items():
        for k, e in enumerate('ENWS'):
            q = (a + DIR[k][0] * (w + 1), b + DIR[k][1] * (h + 1))
            assert (q in link) == (e in D), (n, e)
            if e in D:
                link[q].add((k + 2) % 4)
        s.add(getattr(deep if n in DEEP else under, dict(DEEP, WaterHall='waterhall', PumpHall='pumphall', OldBasin='basin', MetroStation='metro', Shelter='shelter', Laboratory='lab', Sinkhole='sinkhole')[n])())
        s.put(n, a * C, b * C, 0, 0, n)
        assert not any(abs(x - a) <= w and abs(y - b) <= h for x, y in link), n
    s.add(under.pipeway(0), under.pipeway(1))
    straight = []
    for i, ((x, y), o) in enumerate(sorted(link.items())):
        sig = ['o' if k in o else 'x' for k in range(4)]
        if (x, y) in STAIRS:
            sig[STAIRS[x, y]] = 'd'
        if (x, y) in OUT:
            sig[OUT[x, y]] = 'g'
        g = 'Under_%d_%d' % ((x + 18) // 6, (y + 18) // 6)
        t = ''.join(sig)
        if t in ('oxox', 'xoxo'):
            straight.append((x, y, t == 'xoxo'))
            s.put(('TunnelA', 'SewerTunnel', 'TunnelA', 'SewerTunnel', 'TunnelB')[(x + y) % 5], x * C, y * C, 0, 90 * (t == 'xoxo') + 180 * (i % 2), g)
            continue
        r = min(range(4), key=lambda k: t[k:] + t[:k])
        c = t[r:] + t[:r]
        if 'Node_' + c not in s.P:
            s.add(under.node(c))
        s.put('Node_' + c, x * C, y * C, 0, 90 * r, g)
    s.sign('SignSewer', ['CANAL ACCESS'], 8, 1.4)
    for (x, y), k in STAIRS.items():
        q = 1 if k == 1 else -1
        X, Y = x * C, y * C + 7 * q
        s.put('SewerStairs', X, Y, 0, 0 if q > 0 else 180, 'Under_Stairs'), s.holes.append((X - 5.5, min(Y, Y + 34 * q), X + 5.5, max(Y, Y + 34 * q))), s.lids.append((X - 5.5, min(Y, Y + 8 * q), X + 5.5, max(Y, Y + 8 * q)))
        s.put('SignSewer', X, Y + 36.1 * q, 8.5, 180 if q > 0 else 0, 'Under_Stairs'), s.solid.append((X, Y + 20 * q, 22))
        s.put('ExitPost', X + 8.6 * q, Y + 37 * q, 0, 180 if q > 0 else 0, 'Under_Stairs'), s.clear.append((X + 8.6 * q, Y + 37 * q, 5))
        s.mark('Entrances', 'Stairs', X, Y + 38 * q, 3, 4, 4, 6)
    s.holes.append((-20, -9 * C - 20, 20, -9 * C + 20)), s.solid.append((0, -9 * C, 34))
    s.U(0, 1)
    # loot, props and signs in the halls (x, y from the middle of the hall)
    def at(n, items):
        a, b = HALLS[n][0] * C, HALLS[n][1] * C
        for t, x, y, z, r in items:
            if t in ('Crate', 'Corpse', 'Safe', 'Toolbox', 'AmmoBox', 'MedCabinet', 'Wardrobe'):
                s.box(t, a + x, b + y, z, r)
            else:
                s.put(t, a + x, b + y, z, r, n)
    at('WaterHall', [('Crate', -60, 38, F, 10), ('Toolbox', 64, -36, F, 0), ('Corpse', 30, -38, F, 80), ('Corpse', -30, 0, -46, 30), ('Safe', 60, 24, -46, -90), ('AmmoBox', 0, 0, -46, 20), ('Crate', -58, -22, -46, 50), ('Corpse', 44, 26, -46, 120), ('BarrelRad', 4, 6, -46, 0), ('BarrelRad', 8, 3, -46, 0), ('BarrelRad', -50, 24, -46, 0)])
    at('PumpHall', [('Toolbox', 36, 34, F, 0), ('Wardrobe', -38.6, 12, F, 90), ('Corpse', 10, -5, -33, 40), ('Toolbox', -10, 8, -33, 0), ('Crate', 30, -26, -33, 20), ('AmmoBox', -28, 4, -33, 90), ('WorkBench', -26, -28, -33, 90), ('Drums', 28, 5, -33, 0), ('Desk', -38, 24, F, 90), ('Chair', -35, 24, F, -90)])
    at('OldBasin', [('Crate', -66.6, 30, F, 0), ('Corpse', 40, 0, F, 60), ('AmmoBox', 66.6, -30, F, 90), ('Toolbox', -20, -2, F, 0), ('Corpse', -2, -30, F, 10), ('Safe', 40, 38.4, F, 180), ('Crate', -40, 38.6, F, 0)])
    at('MetroStation', [('MetroCar', -44, 19.1, F, 0), ('MetroCar', 13, 19.1, F, 0), ('Bench', -40, 0, F, 0), ('Bench', -64, 0, F, 180), ('Bench', 34, 0, F, 0), ('Suitcases', -28, 4, F, 20), ('Suitcases', 60, -5, F, 100), ('Kiosk', 72, 0, F, -90), ('Crate', -62, 19.4, F + .02, 0), ('Corpse', 12, 19, F + .02, 90), ('AmmoBox', -26, 19, F + .02, 0), ('Corpse', -70, -5, F, 60), ('Toolbox', 50, -21, F - 4.5, 0), ('Corpse', -20, -20, F - 4.5, 100), ('Safe', 82, 7, F, 180), ('Crate', 28, 6, F, 15)])
    # the way in from the street, beside the road, and what one looks for at the end of the platform
    mx, my = 9 * C, 8 * C
    s.add(exits.metrohall()), s.put('MetroHall', mx, my, 0, 0, 'Metro'), s.whole.add('Metro'), s.put('ExitShaft', mx + 56, my, F, -90, 'Metro')
    s.cuts.append((mx - 32, my - 12, mx + 14, my + 12))
    s.clear += [(mx - 24, my, 21), (mx - 6, my, 21), (mx + 6, my, 21), (mx - 41, my - 17, 6)]
    s.mark('Entrances', 'Metro', mx - 34, my, 3, 4, 16, 6)
    s.sign('SignMetro', ['WORKERS SQUARE'], 24, 2.2, 'Rust:white', 'Rust:wine')
    for x in (-42, 42):
        s.put('SignMetro', 9 * C + x, 8 * C - 28.9, -9.2, 180, 'MetroStation')
    bed = [(n, x, y, F, 0) for n, x, y in (('BunkBed', -9, 12), ('BunkBed', -9, 21), ('BunkBed', -9, 30), ('BunkBed', 9, 12), ('BunkBed', 9, 21), ('BunkBed', 9, 30), ('BunkBed', -3, 37), ('BunkBed', 3, 37))]
    R = [bed, bed, [('MessTable', 0, 15, F, 0), ('MessTable', 0, 24, F, 0), ('MessTable', 0, 33, F, 4), ('StoreShelf', 11, 24, F, -90)], [('StoreShelf', -11, 12, F, 90), ('StoreShelf', -11, 20, F, 90), ('StoreShelf', 11, 14, F, -90), ('StoreShelf', 11, 22, F, -90), ('StoreShelf', 0, 38, F, 0), ('Pallets', 2, 28, F, 10)], [('Desk', 0, 26, F, 180), ('Chair', 0, 29.5, F, 0), ('Files', -11, 20, F, 90), ('Files', -11, 23, F, 90), ('Bookcase', 11, 24, F, -90)]]
    Q = [[('WardBed', -8, 30, F, 0), ('WardBed', 0, 30, F, 0), ('WardBed', 8, 30, F, 0), ('MedShelf', -12, 16, F, 90), ('Gurney', 7, 15, F, 20)], [('Boiler', 0, 31, F, 180), ('Drums', -8, 16, F, 0)], bed, [('Toilet', -10, 38, F, 0), ('Toilet', -6, 38, F, 0), ('Toilet', -2, 38, F, 0), ('Basin', 12, 20, F, 90), ('Basin', 12, 24, F, 90)], [('Lockers', -11, 16, F, 90), ('Lockers', -11, 24, F, 90), ('Table', 2, 26, F, 0), ('Chair', 2, 30, F, 0)]]
    for i in range(5):
        at('Shelter', [(t, 28 * (i - 2) + x, y, z, r) for t, x, y, z, r in R[i]] + [(t, 28 * (i - 2) - x, -y, z, r + 180) for t, x, y, z, r in Q[i]])
    at('Shelter', [('AmmoBox', -56, 28, F, 0), ('Corpse', -28, 18, F, 80), ('Crate', 8, 14, F, 10), ('Crate', 24, 34, F, 0), ('Toolbox', 34, 32, F, 40), ('Safe', 66, 38, F, -90), ('AmmoBox', 52, 12, F, 0), ('MedCabinet', -44.3, -16, F, -90), ('Corpse', -56, -18, F, 20), ('Toolbox', -20, -16, F, 0), ('Corpse', 0, -20, F, 60), ('Corpse', 30, -20, F, 100), ('AmmoBox', 60, -14, F, 0)])
    s.add(under.tank(0), under.tank(1))
    at('Laboratory', [('SpecimenTank0', 2, 22, F, 0), ('SpecimenTank1', 13, 22, F, 0), ('SpecimenTank0', 24, 22, F, 120), ('SpecimenTank0', 35, 22, F, 200), ('MedShelf', 20, 40, F, 0), ('LabTable', 4, -18, F, 0), ('LabTable', 20, -18, F, 0), ('LabTable', 4, -30, F, 0), ('LabTable', 20, -30, F, 0), ('OpTable', -28, 26, F, 0), ('MedShelf', -39, 14, F, 90), ('MedShelf', -39, 20, F, 90), ('IVStand', -24, 30, F, 0), ('XRay', -27, 12, F, 0), ('Desk', -30, -20, F, 180), ('Chair', -30, -16.6, F, 0), ('Files', -39, -28, F, 90), ('Files', -39, -25, F, 90), ('Lockers', -20, -38, F, 180), ('BarrelRad', 38, -38, F, 0), ('BarrelRad', 34, -39, F, 0),
                       ('MedCabinet', 41, -14, F, -90), ('Safe', -38, -36, F, 90), ('MedCabinet', -41, 30, F, 90), ('Corpse', 14, 10, F, 40), ('Corpse', -20, 20, F, 100), ('Crate', 36, -28, F, 0), ('Toolbox', 12, -24, F, 0), ('AmmoBox', -22, -10, F, 0)])
    at('SmugglersDen', [('RowBoat', 12, 0, F - .5, 6), ('RowBoat', -30, .2, F - .5, -4), ('Crate', -35, 38, F, 0), ('StoreShelf', -24, 40, F, 0), ('WeaponRack', -7, 40, F, 0), ('AmmoBox', -4, 36, F, 20), ('MedShelf', 7, 40, F, 0), ('MedCabinet', 13.6, 37, F, -90), ('Crate', 21, 38, F, 10), ('Suitcases', 24, 34, F, 40), ('Safe', 56, 39, F, 0), ('Table', 55, 34, F, 0),
                         ('BunkBed', -52, 38, F + 8.2, 0), ('Crate', -20, 38, F + 8.2, 0), ('AmmoBox', 6, 39, F + 8.2, 0), ('Table', 20, 37, F + 8.2, 0), ('Corpse', 30, 35, F + 8.2, 40), ('Toolbox', 58, 39, F + 8.2, 0),
                         ('RoundTable', -58, -30, F, 0), ('RoundTable', -30, -28, F, 0), ('Billiard', -44, -28, F, 0), ('Corpse', -24, -36, F, 60), ('Wardrobe', -68.4, -38, F, 90), ('Desk', -2, -36, F, 180), ('Sofa', 6, -22, F, 0), ('Safe', 9.6, -39.8, F, 180), ('Lockers', -12, -40.4, F, 180), ('StoreRack', 20, -38, F, 0), ('StoreRack', 30, -38, F, 0), ('Safe', 37.6, -38, F, -90), ('AmmoBox', 36, -22, F, 0), ('Crate', 15, -24, F, 90), ('Pallets', 52, -34, F, 10), ('Crate', 60, -26, F, 0), ('Campfire', 56, -14, F, 0), ('Corpse', 50, -10, F, 100), ('CargoBox', -62, 20, F, 90), ('Toolbox', -60, -12, F, 0)])
    at('Catacombs', [('Coffin', -32, 10, F, 0), ('Coffin', -12, 30, F, 90), ('Coffin', 12, -12, F, 0), ('Coffin', 34, 30, F, 0), ('Coffin', 32, -34, F, 90), ('Coffin', -10, -34, F, 0), ('Pew', -32, -28, F, 0), ('Safe', -32, 39, F, 0), ('Corpse', -12, 10, F, 30), ('Corpse', 34, -10, F, 90), ('Crate', 36, 14, F, 20), ('AmmoBox', -37, -14, F, 90), ('Toolbox', 14, 36, F, 0), ('Corpse', -30, -24, F, 100), ('Wardrobe', 10, -40, F, 180)])
    at('MushroomCave', [('Mushrooms', x, y, z, 50 * i) for i, (x, y, z) in enumerate(((-26, 14, F), (-22, 20, F), (24, 20, F), (28, 10, F), (-6, 26, F), (12, 28, F), (-28, -10, F), (26, -12, F), (0, -28, F + 5.4), (18, -28, F + 5.4), (-4, 6, F), (16, 4, F)))] + [('Safe', 16, -29, F + 5.4, 180), ('Crate', 4, -25, F + 5.4, 20), ('Corpse', -8, -25, F + 5.4, 70), ('AmmoBox', -20, 24, F, 30), ('Corpse', 22, 24, F, 10), ('Toolbox', -26, -16, F, 0), ('Crate', 27, -8, F, 80), ('BarrelRad', 14, 22, F, 0), ('Corpse', 4, -10, F, 130)])
    at('Sinkhole', [('Corpse', -34, 14, F, 40), ('Crate', 34, 16, F, 10), ('AmmoBox', -34, -20, F, 0), ('Corpse', 36, -14, F, 110), ('Toolbox', 34, 34, F, 0), ('Shrub', 10, 18, -12.8, 0), ('GrassA', -4, 11, -14.6, 0), ('GrassB', 6, -11, -9.6, 0), ('Shrub', -8, -17, -18.6, 0)])
    for i, (x, y, v) in enumerate(straight):
        if i % 4 == 1:
            d = 4.8 if i % 8 == 1 else -4.8
            s.box(('Corpse', 'Crate', 'Toolbox', 'AmmoBox', 'Corpse')[i // 4 % 5], x * C + (d if v else 3), y * C + (3 if v else d), F, 90 * v)
    for (x, y), t in zip(list(STAIRS) + list(OUT), ('Crate', 'Safe', 'AmmoBox', 'Toolbox', 'Crate', 'AmmoBox', 'AmmoBox')):
        s.box(t, x * C + 4.6, y * C - 4.6 if (x, y) in OUT else y * C + 4.6 * (-1 if STAIRS[x, y] == 1 else 1), F, 0)
    for n, x, y, r in ():
        pass
    # ================= surface: sewage works =================
    s.asphalt += [(-HALF, -25, HALF, 25), (-210, 25, -160, 330), (170, 25, 220, HALF), (-120, -HALF, -70, -25)]
    s.walk += [(-HALF, 25, -210, 37), (-160, 25, 170, 37), (220, 25, HALF, 37), (-HALF, -37, -120, -25), (-70, -37, HALF, -25)]
    s.add(under.clarifier())
    for x, y in ((-60, 110), (20, 110), (-60, 200)):
        s.put('Clarifier', x, y, 0, 40 * (x % 7), 'Tanks', 34)
    P = lambda b, *a: place(s, b, *a)
    P(pw.WorksOffice(), 330, 92), P(pw.Digesters(), -330, 105), P(pw.PumpHouse(), 330, -100, 180), P(pw.FilterHall(), 150, -96, 180), P(pw.ScreenHouse(), 138, 110), P(pw.AerationBasin(), 90, 210), P(pw.ChlorineStore(), -260, -84, 180), P(pw.CaretakerHouse(), -410, -84, 180), P(pw.PipeShop(), 250, -240, 180), P(pw.PipeCamp(), -300, -320)
    yards.scrapyard(s, -340, 310), yards.orchard(s, 330, 390)
    s.add(works.watertower()), s.put([n for n in s.P if 'ower' in n][-1], 450, -190, 0, 0, 'Tower', 30)
    for n_, x, y, r in (('Substation', -480, -90, 0), ('Dumpster', 270, 160, 0), ('Drums', -120, 60, 0), ('Drums', 150, 160, 0), ('Pallets', -250, 60, 20), ('CargoBox', 150, 230, 90), ('Mound', -60, 320, 0), ('Mound', 440, 330, 40), ('Rubble', 60, -240, 0), ('BrokenSlab', -30, -290, 20), ('Rubble', -40, -210, 80), ('HeatPipe', -260, -160, 0), ('Mound', 250, -340, 0)):
        s.put(n_, x, y, 0, r, 'Yard', 14 if n_ in ('Mound', 'Substation', 'CargoBox', 'RocketClimber') else 9)
    s.lamps(-520, 31, 520, 31, 180), s.lamps(-520, -31, -140, -31, 0), s.lamps(-50, -31, 520, -31, 0)
    s.middle(-540, 0, 540, 0), s.middle(195, 40, 195, 540), s.middle(-95, -540, -95, -40)
    for n_, x, y, r in (('CarA', -300, -14, 90), ('CarB', -40, 12, 268), ('Carcass', 60, -10, 70), ('ArmyTruck', 300, 14, 90), ('CarC', 208, 200, 180), ('Carcass', -180, 180, 10), ('Tank', -95, -200, 80), ('CarA', -84, -380, 0), ('Carrier', 420, -10, 200)):
        s.put(n_, x, y, 0, r, 'Cars', 13)
    for x, y in ((0, 0), (140, 0), (-280, 0), (252, 0), (-140, 0), (392, 14)):
        s.put('Manhole', x, y, .02, 0)
    s.sign('SignWelcomeSewe', ['SECTOR 7', 'SEWAGE WORKS'], 26, 7, 'Rust:teal', 'Rust:white', 6), s.put('SignWelcomeSewe', 130, 48, 0, 0, 'Street', 12)
    s.sign('SignRadiation', ['DANGER', 'RADIATION', 'NO ENTRY'], 7.5, 5.4, 'Rust:yellow', 'Rust:dark', 3.2), s.sign('SignEvac', ['EVACUATION POINT'], 15, 2.6, 'Rust:white', 'Rust:wine', 6.4)
    for x, y, r in ((0, -222, 180), (32, -252, 90), (-32, -252, -90), (20, 60, 0)):
        s.put('SignRadiation', x, y, 0, r, 'Street', 4)
    s.put('ArmyTruck', 504, 12, 0, 84, 'Army', 16), s.put('SignEvac', 520, 34, .5, 180, 'Army', 8), s.put('Tent', 492, 80, 0, 0, 'Army', 16), s.box('AmmoBox', 488, 78, 0, 10), s.box('Crate', 497, 82, 0, 80)
    # ================= markers =================
    s.mark('Extractions', 'Truck', 524, 2, 7, 26, 40, 14, 0, Kind='Truck')
    for k, (x, y) in zip(('OutfallEast', 'OutfallWest'), OUT):
        s.mark('Extractions', k, x * C, y * C, -12.5, 24, 14, 13, 0, Kind='Sewer')
        s.put('ExitSign', x * C + (6.85 if x > 0 else -6.85), y * C, -7.75, -90 if x > 0 else 90, 'Under_Exits')
    s.mark('Extractions', 'Metro', 9 * C + 54, 8 * C, F + 7, 28, 20, 14, 0, Kind='Metro')
    s.spawns(((-535, -200), (-535, 200), (-300, 500), (60, 500), (400, 480), (535, -300), (200, -520), (-300, -520)))
    P = [(14, 5), (-14, 4), (5, 12), (-9, 12), (-5, -12), (14, -10), (16, 0), (-15, 0)]
    for i, (x, y) in enumerate(P):
        s.mark('PlayerSpawns', 'Below%d' % (i + 1), x * C + (4.8 if link[x, y] >= {1, 3} else 0), y * C + (0 if link[x, y] >= {1, 3} else 4.8), F + (0), 4, 4, 1)
    for n, (a, b, w, h, _) in HALLS.items():
        lo = dict(WaterHall=-46, PumpHall=-33, MetroStation=-24).get(n, F - 2)
        s.mark('RadZones', n, a * C, b * C, (lo - 4) / 2, C * (2 * w + 1), C * (2 * h + 1), -4 - lo, 0, **({'Bias': 'Hot'} if n in ('WaterHall', 'Laboratory', 'Sinkhole', 'SmugglersDen') else {'Bias': 'Cold'} if n in ('Shelter', 'OldBasin') else {}))
    s.zones((('EastTunnels', 14 * C, -2 * C, -12, 40, 580, 16, ''), ('WestTunnels', -12 * C, 0, -12, 250, 40, 16, 'Cold'), ('SettlingTanks', -30, 150, 10, 160, 160, 24, ''), ('AerationBasin', 90, 210, 6, 84, 70, 24, 'Hot'), ('InletWorks', 128, 110, 14, 100, 44, 40, ''), ('WorksOffice', 332, 92, 16, 96, 46, 40, 'Cold'), ('Digesters', -330, 105, 30, 108, 50, 66, 'Hot'),
             ('PumpHouse', 330, -94, 20, 62, 80, 50, 'Hot'), ('FilterHall', 150, -96, 12, 112, 54, 34, ''), ('ChlorineStore', -260, -78, 10, 64, 56, 26, 'Hot'), ('CaretakerHouse', -410, -80, 10, 46, 44, 30, 'Cold'), ('PipeShop', 250, -240, 12, 76, 46, 30, ''), ('PipeCamp', -300, -320, 8, 100, 74, 20, 'Cold'), ('Orchard', 330, 390, 8, 110, 86, 20, 'Cold'), ('Scrapyard', -340, 310, 8, 100, 88, 20, '')))
    s.anomalies(((-180, -120, 'Gravity'), (450, 220, 'Electric'), (60, -160, 'Chemical'), (-470, 260, 'Thermal'), (90, 340, '')))
    for n, x, y, z, k in (('Below1', 0, 4, -46, 'Gravity'), ('Below2', -9 * C + 12, 6 * C - 1, -33, 'Electric'), ('Below3', -10 * C + 28, -7 * C - 2, F, 'Chemical'), ('Below4', 5 * C, 4 * C, F, 'Electric'), ('Below5', 9 * C + 50, 8 * C, F, 'Thermal')):
        s.mark('Anomalies', n, x, y, z + 3, 6, 6, 6, 0, Type=k)
    s.mutants(((-460, 120, ''), (440, 300, ''), (60, 430, ''), (-200, -300, ''), (380, -290, ''), (460, -420, 'Burrower'), (-300, 230, 'PackHunter'), (150, -96, '', .7), (322, -92, 'BlindOne', .6), (84, 222, '', .3),
               (30, 0, 'BlindOne', -46), (-40, 24, 'BlindOne', -46), (-9 * C - 10, 6 * C + 1, '', -33), (-C, 10 * C, 'PackHunter', F), (9 * C + 28, 8 * C - 4, 'PackHunter', F), (9 * C - 35, -6 * C, 'BlindOne', F), (-10 * C + 10, -7 * C, 'BlindOne', F), (5 * C, 5 * C, '', F), (14 * C, C, '', F), (0, -5 * C, '', F), (-5 * C, 8 * C, '', F),
               (10 * C + 4, 3 * C + 14, '', F), (-14 * C + 12, -4 * C - 12, 'BlindOne', F), (9 * C + 4, -11 * C + 4, 'Burrower', F)))
    s.scatter(8), s.ring(), s.plants(120, (), .8)
    B = s.done()
    B['lighting'] = dict(export.LIGHTING, Ambient=(.20, .20, .22), OutdoorAmbient=(.40, .37, .38))
    B['reach'] = dict(WaterHall=52, PumpHall=36, OldBasin=32, MetroStation=23, Shelter=26, Laboratory=17, SmugglersDen=30, Catacombs=20, MushroomCave=24)
    return B


ground = lambda foot: S.ground(foot)
