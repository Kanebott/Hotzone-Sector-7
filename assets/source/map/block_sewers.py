"""Sewers: a sewage works on the surface, below it the real map: tunnels on a 28 grid that link seven big halls, four stairs and a collapsed chamber."""
import civic
import exits
import export
import mil
import rail
import town
import under
import works
from blockkit import Site, HALF

S = None
# hall: middle cell, half size in cells, sides with a tunnel mouth (offset 0)
HALLS = dict(WaterHall=(0, 0, 2, 1, 'EWNS'), PumpHall=(-9, 6, 1, 1, 'ENS'), OldBasin=(-1, 10, 2, 1, 'EWS'), MetroStation=(9, 8, 3, 1, 'EW'), Shelter=(9, -6, 2, 1, 'EW'), Laboratory=(-10, -7, 1, 1, 'EN'), Sinkhole=(0, -9, 1, 1, 'EWN'))
PATHS = [[(3, 0), (17, 0)], [(5, 0), (5, 14)], [(14, -12), (14, 8), (13, 8)], [(14, -6), (12, -6)], [(6, -6), (4, -6)], [(4, 0), (4, -9), (2, -9)], [(0, -7), (0, -2)], [(-2, -9), (-5, -9)], [(-5, -14), (-5, -7), (-8, -7)],
         [(-10, -5), (-10, 0)], [(-3, 0), (-16, 0)], [(-9, 4), (-9, 0)], [(-7, 6), (-5, 6), (-5, 10), (-4, 10)], [(-1, 8), (-1, 3), (0, 3), (0, 2)], [(2, 10), (5, 10)], [(-14, 0), (-14, 6)], [(-9, 8), (-9, 13)]]
STAIRS = {(14, -12): 3, (-5, -14): 3, (5, 14): 1, (-14, 6): 1, (-9, 13): 1}      # cell: side (E N W S)
OUT = {(17, 0): 0, (-16, 0): 2}                                                    # outfalls = ways out
DIR = ((1, 0), (0, 1), (-1, 0), (0, -1))


def build():
    global S
    s = S = Site('Sewe', 91, tuple(HALLS))
    G, C, F = civic.GF, 28, under.F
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
        s.add(getattr(under, dict(WaterHall='waterhall', PumpHall='pumphall', OldBasin='basin', MetroStation='metro', Shelter='shelter', Laboratory='lab', Sinkhole='sinkhole')[n])())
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
    at('Shelter', [('Wardrobe', -56 + 4, 9.2, F, 0) if 0 else ('AmmoBox', -56, 28, F, 0), ('Corpse', -28, 18, F, 80), ('Crate', 8, 14, F, 10), ('Crate', 24, 34, F, 0), ('Toolbox', 34, 32, F, 40), ('Safe', 66, 38, F, -90), ('AmmoBox', 52, 12, F, 0), ('MedCabinet', -44.3, -16, F, -90), ('Corpse', -56, -18, F, 20), ('Toolbox', -20, -16, F, 0), ('Corpse', 0, -20, F, 60), ('Corpse', 30, -20, F, 100), ('AmmoBox', 60, -14, F, 0)])
    s.add(under.tank(0), under.tank(1))
    at('Laboratory', [('SpecimenTank0', 2, 22, F, 0), ('SpecimenTank1', 13, 22, F, 0), ('SpecimenTank0', 24, 22, F, 120), ('SpecimenTank0', 35, 22, F, 200), ('SpecimenTank0', 4, 36, F, 60) if 0 else ('MedShelf', 20, 40, F, 0), ('LabTable', 4, -18, F, 0), ('LabTable', 20, -18, F, 0), ('LabTable', 4, -30, F, 0), ('LabTable', 20, -30, F, 0), ('OpTable', -28, 26, F, 0), ('MedShelf', -39, 14, F, 90), ('MedShelf', -39, 20, F, 90), ('IVStand', -24, 30, F, 0), ('XRay', -27, 12, F, 0), ('Desk', -30, -20, F, 180), ('Chair', -30, -16.6, F, 0), ('Files', -39, -28, F, 90), ('Files', -39, -25, F, 90), ('Lockers', -20, -38, F, 180), ('BarrelRad', 38, -38, F, 0), ('BarrelRad', 34, -39, F, 0),
                       ('MedCabinet', 41, -14, F, -90), ('Safe', -38, -36, F, 90), ('MedCabinet', -41, 30, F, 90), ('Corpse', 14, 10, F, 40), ('Corpse', -20, 20, F, 100), ('Crate', 36, -28, F, 0), ('Toolbox', 12, -24, F, 0), ('AmmoBox', -22, -10, F, 0)])
    at('Sinkhole', [('Corpse', -34, 14, F, 40), ('Crate', 34, 16, F, 10), ('AmmoBox', -34, -20, F, 0), ('Corpse', 36, -14, F, 110), ('Carcass', -26, -14, F, 40) if 0 else ('Toolbox', 34, 34, F, 0), ('Shrub', 10, 18, -12.8, 0), ('GrassA', -4, 11, -14.6, 0), ('GrassB', 6, -11, -9.6, 0), ('Shrub', -8, -17, -18.6, 0)])
    for i, (x, y, v) in enumerate(straight):
        if i % 4 == 1:
            d = 4.8 if i % 8 == 1 else -4.8
            s.box(('Corpse', 'Crate', 'Toolbox', 'AmmoBox', 'Corpse')[i // 4 % 5], x * C + (d if v else 3), y * C + (3 if v else d), F, 90 * v)
    for (x, y), t in zip(list(STAIRS) + list(OUT), ('Crate', 'Safe', 'AmmoBox', 'Toolbox', 'Crate', 'AmmoBox', 'AmmoBox')):
        s.box(t, x * C + 4.6, y * C - 4.6 if (x, y) in OUT else y * C + 4.6 * (-1 if STAIRS[x, y] == 1 else 1), F, 0)
    for n, x, y, r in (('SignWater', 2 * C + 13, 6.4, -90) if 0 else ('SignA', 0, 0, 0),) if 0 else ():
        pass
    # ================= surface: sewage works =================
    s.asphalt += [(-HALF, -25, HALF, 25), (-210, 25, -160, 330), (170, 25, 220, HALF), (-120, -HALF, -70, -25)]
    s.walk += [(-HALF, 25, -210, 37), (-160, 25, 170, 37), (220, 25, HALF, 37), (-HALF, -37, -120, -25), (-70, -37, HALF, -25)]
    s.add(under.clarifier())
    for x, y in ((-60, 110), (30, 110), (-60, 200), (30, 200), (120, 110)):
        s.put('Clarifier', x, y, 0, 40 * (x % 7), 'Tanks', 34)
    s.group = 'House1'
    T, m = s.wing('works', 'RSER', 2, 330, 92, 0, 'House1')
    s.furnish(T, m, 2, 0, lambda k, f, a, h: str(s.rng.choice(['office', 'store', 'wait', 'bath'], p=[.5, .3, .1, .1])), None, .4)
    s.sign('SignWorks', ['SEWAGE WORKS 7'], 22, 2.2, 'Rust:white', 'Rust:teal'), s.put('SignWorks', 306, 68, G + 10.8, 0, 'House1')
    A = works.hall(s, -330, 110, 4, 0, 'House2')
    for u, v, n, r in ((-24, -24, 'Boiler', 0), (4, -24, 'Boiler', 0), (-20, 24, 'Press', 0), (14, 30, 'WorkBench', 180), (30, 10, 'Drums', 0), (-6, 4, 'Pallets', 20)):
        s.put(n, *A(u, v), .06, r, 'House2')
    s.put('CraneBridge', *A(12, 0), 0, 0, 'House2')
    for t, u, v, r in (('Toolbox', 20, 24, 0), ('Safe', 42, 43, -90), ('Crate', -40, 0, 0), ('Corpse', 10, 6, 60)):
        s.box(t, *A(u, v), .06, r)
    works.bigtower(s) if 0 else s.add(works.watertower()), s.put(s.P and [n for n in s.P if 'ower' in n][-1], 440, -160, 0, 0, 'Tower', 30)
    for i in range(3):
        s.put('PipeRack', -130 + i * 0 - 0, 90 + i * 40, 0, 90, 'Yard', 10) if 0 else None
    for n_, x, y, r in (('Garage', 260, -90, 0), ('Garage', 272.4, -90, 0), ('Garage', 284.8, -90, 0), ('Substation', -400, -120, 0), ('Dumpster', 270, 160, 0), ('Drums', -120, 60, 0), ('Drums', 80, 160, 0), ('Pallets', -250, 60, 20), ('CargoBox', 120, 200, 0), ('CargoBox', 124, 230, 90), ('Mound', -300, 330, 0), ('Mound', 330, 330, 40), ('Rubble', 60, -240, 0), ('BrokenSlab', -30, -290, 20), ('Rubble', -40, -210, 80), ('HeatPipe', -260, -160, 0), ('Mound', 250, -330, 0), ('RocketClimber', -320, -330, 20), ('Swings', -360, -300, 0)):
        s.put(n_, x, y, 0, r, 'Yard', 14 if n_ in ('Mound', 'Substation', 'CargoBox', 'RocketClimber') else 9)
    s.foot.append((254, -100, 291, -80)), s.box('Toolbox', 260, -87, .05, 0), s.box('Crate', 284.8, -86, .05, 0)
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
        s.mark('PlayerSpawns', 'Below%d' % (i + 1), x * C + (4.8 if link[x, y] >= {1, 3} else 0), y * C + (0 if link[x, y] >= {1, 3} else 4.8), F + (.2 if 0 else 0), 4, 4, 1)
    for n, (a, b, w, h, _) in HALLS.items():
        lo = dict(WaterHall=-46, PumpHall=-33, MetroStation=-24).get(n, F - 2)
        s.mark('RadZones', n, a * C, b * C, (lo - 4) / 2, C * (2 * w + 1), C * (2 * h + 1), -4 - lo, 0, **({'Bias': 'Hot'} if n in ('WaterHall', 'Laboratory', 'Sinkhole') else {'Bias': 'Cold'} if n in ('Shelter', 'OldBasin') else {}))
    s.zones((('EastTunnels', 14 * C, -2 * C, -12, 40, 580, 16, ''), ('WestTunnels', -12 * C, 0, -12, 250, 40, 16, 'Cold'), ('SettlingTanks', 0, 155, 10, 220, 170, 24, 'Hot'), ('WorksOffice', 330, 92, 16, 110, 64, 32, 'Cold'), ('MachineHall', -330, 110, 20, 104, 104, 44, '')))
    s.anomalies(((-230, -90, 'Gravity'), (400, 220, 'Electric'), (120, -140, 'Chemical'), (-440, 260, 'Thermal'), (120, 330, '')))
    for n, x, y, z, k in (('Below1', 0, 4, -46, 'Gravity'), ('Below2', -9 * C + 12, 6 * C - 1, -33, 'Electric'), ('Below3', -10 * C + 28, -7 * C - 2, F, 'Chemical'), ('Below4', 5 * C, 4 * C, F, 'Electric'), ('Below5', 9 * C + 50, 8 * C, F, 'Thermal')):
        s.mark('Anomalies', n, x, y, z + 3, 6, 6, 6, 0, Type=k)
    s.mutants(((-440, 100, ''), (420, 330, ''), (100, 420, ''), (-200, -300, ''), (360, -240, ''), (460, -420, 'Burrower'), (-330, 230, 'PackHunter'),
               (30, 0, 'BlindOne', -46), (-40, 24, 'BlindOne', -46), (-9 * C - 10, 6 * C + 1, '', -33), (-C, 10 * C, 'PackHunter', F), (9 * C + 28, 8 * C - 4, 'PackHunter', F), (9 * C - 35, -6 * C, 'BlindOne', F), (-10 * C + 10, -7 * C, 'BlindOne', F), (5 * C, 3 * C + 4.8 * 0, '', F), (14 * C, 3 * C, '', F), (-13 * C, 0, '', F), (0, -5 * C, '', F), (-5 * C, 8 * C, '', F)))
    s.scatter(8), s.ring(), s.plants(120, (), .8)
    B = s.done()
    B['lighting'] = dict(export.LIGHTING, Ambient=(.20, .20, .22), OutdoorAmbient=(.40, .37, .38))
    B['reach'] = dict(WaterHall=52, PumpHall=36, OldBasin=32, MetroStation=23, Shelter=26, Laboratory=17)
    return B


ground = lambda foot: S.ground(foot)
