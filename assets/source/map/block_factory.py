"""Red Star Factory: office house at the street, assembly hall, foundry, warehouse, workshops, power station with two cooling towers, tank farm, goods railway."""
import math
import civic
import works
from blockkit import Site, HALF
from block_hospital import boilerhouse, chimney, coal
from mb import Piece

S = None


def star(name='RedStar', r=6.):
    """red star with folded faces on a steel frame"""
    p = Piece(name)
    P = [((r if i % 2 == 0 else r * .4) * math.sin(math.pi * i / 5), (r if i % 2 == 0 else r * .4) * math.cos(math.pi * i / 5)) for i in range(10)]
    for i in range(10):
        a, b = P[i], P[(i + 1) % 10]
        for g in (-1, 1):
            p.poly('Panel:red', [(a[0], 0, a[1]), (b[0], 0, b[1]), (0, g * r * .22, 0)], (a[0] + b[0], g * r, a[1] + b[1]))
    for x in (-2.4, 2.4):
        p.tube('Rust:steel', [(x, .4, -r - 5), (x, .4, 0)], .2, 5, False)
    return p


def gatehouse():
    """entrance of the works: two brick pillars, steel arch with the name, one gate wing open, barrier"""
    from facade import block, ledge
    p = Piece('WorksGate')
    for s in (-1, 1):
        p.box('Brick:white', s * 20 - 3, -3, 0, s * 20 + 3, 3, 20, 'z', True), p.box('Stone', s * 20 - 3.6, -3.6, 0, s * 20 + 3.6, 3.6, 2, 'z'), p.box('Stone', s * 20 - 3.8, -3.8, 20, s * 20 + 3.8, 3.8, 21.6)
        with p.at(s * 20, 0, 21.6):
            p.lathe('Stone', [(1.4, 0), (1, .5), (2, 1.5), (2.3, 2.8), (1.6, 4.4), (0, 5)], 14)
        for g in (-1, 1):
            with p.at(s * 20, 0, 0, 0 if g < 0 else 180):
                block(p, 'Stone', -1.6, 1.6, 9, 14, -3, -3.5, .2)
        with p.at(s * 17, 0, 0, 0):
            pass
    n = 14
    A = [(-17 + 34 * i / n, 19 + 7 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (a, b), (c, d) in zip(A, A[1:]):
        for z in (0, 5):
            works.beam(p, 'Rust:dark', (a, 0, b + z), (c, 0, d + z), .3)
        works.beam(p, 'Rust:dark', (a, 0, b), (a, 0, b + 5), .14)
    for s, a in ((-1, 80), (1, 12)):
        with p.at(s * 17, 0, 0, a if s < 0 else -a):
            x0, x1 = (0, 16) if s < 0 else (-16, 0)
            for z in (.6, 6, 11.4):
                p.box('Rust:teal', x0, -.2, z, x1, .2, z + .5)
            for i in range(17):
                x = x0 + i
                p.box('Rust:teal', x - .1, -.1, .6, x + .1, .1, 13, 'z')
    return p


def build():
    global S
    s = S = Site('Fact', 41, ('Power', 'Tanks', 'Office'))
    s.asphalt += [(-HALF, 372, HALF, 428), (-428, -HALF, -372, 372), (-80, -240, -40, 372), (-372, 60, 480, 92), (-372, -272, 480, -240), (448, -240, 480, 92), (-40, -96, 64, -64), (256, -96, 448, -64), (-182, -76, -80, -44), (260, 174, 346, 206), (314, 92, 346, 174), (-160, -240, -140, -212), (290, -240, 440, -110)]
    s.walk += [(-HALF, 428, HALF, 442), (-HALF, 358, -428, 372), (-372, 358, -80, 372), (-40, 358, HALF, 372), (-442, -HALF, -428, 358), (-372, 92, -358, 358), (-40, 92, -28, 358), (-220, 92, -204, 146)]
    out = lambda *L: [s.rng.choice(L) for _ in (0,)][0]
    # ---- office house and gate
    s.group = 'House1'
    T, m = s.wing('grand', 'RSERSR', 4, 110, 310, 180, 'House1')
    s.furnish(T, m, 4, 180, lambda k, f, a, h: str(s.rng.choice(['office', 'wait', 'store', 'bath', 'empty'], p=[.66, .06, .12, .08, .08])), None, .28)
    s.letters('LettersFactory', 'RED STAR FACTORY', 8, 120, 'Rust:white', .6, 10), s.put('LettersFactory', 110, 334, civic.GF + 60, 180, 'House1')
    s.add(star()), s.put('RedStar', 110, 332, civic.GF + 80, 180, 'House1')
    s.group = 'House2'
    T, m = s.wing('works', 'ER', 1, -160, 310, 180, 'House2')
    s.furnish(T, m, 1, 180, lambda k, f, a, h: 'store' if h < 0 else 'wait', None, .7)
    s.sign('SignCanteen', ['WORKERS CANTEEN'], 18, 1.8, 'Rust:teal', 'Rust:white'), s.put('SignCanteen', -144, 348.3, civic.GF + 10.8, 180, 'House2')
    s.group = 'House3'
    T, m = s.wing('works', 'RSER', 3, -230, 190, 0, 'House3')
    s.furnish(T, m, 3, 0, lambda k, f, a, h: str(s.rng.choice(['store', 'office', 'bath', 'empty'], p=[.5, .25, .1, .15])), None, .34)
    s.sign('SignTraining', ['TRAINING WORKSHOPS'], 20, 1.8, 'Rust:teal', 'Rust:white'), s.put('SignTraining', -207, 151.7, civic.GF + 10.8, 0, 'House3')
    s.add(gatehouse()), s.put('WorksGate', -60, 352, 0, 180, 'Office'), s.letters('LettersGate', 'RED STAR', 3.2, 22, 'Rust:white', .4), s.put('LettersGate', -60, 352.6, 27.3, 180, 'Office')
    # ---- halls
    A = works.hall(s, 160, -80, 8, 0, 'House4')
    for u in (-60, 36):
        s.put('CraneBridge', *A(u, 0), 0, 0, 'House4')
    for i, u in enumerate(range(-84, 90, 24)):
        s.put('Press' if i % 3 == 1 else 'TurnBench', *A(u, 26), .06, 0 if i % 3 == 1 else 0, 'House4'), s.put('TurnBench' if i % 2 else 'WorkBench', *A(u, -26 if i % 2 else -42), .06, 180 if i % 2 else 0, 'House4')
        s.put('WorkBench', *A(u, 43), .06, 180 if 0 else 0, 'House4') if i % 2 == 0 else s.put('Lockers', *A(u + 4, 45.8), .06, 0, 'House4')
    s.put('Forklift', *A(10, 2), .06, 70, 'House4'), s.put('Pallets', *A(-30, -14), .06, 10, 'House4'), s.put('Pallets', *A(60, 12), .06, 0, 'House4'), s.put('Drums', *A(-76, 12), .06, 0, 'House4'), s.put('Drums', *A(82, -12), .06, 90, 'House4')
    F = works.hall(s, -230, -60, 4, 0, 'House5')
    s.put('Furnace', *F(-24, 24), .06, 0, 'House5'), s.put('Furnace', *F(14, 24), .06, 0, 'House5'), s.put('CraneBridge', *F(-6, 0), 0, 0, 'House5')
    for u, v, n, r in ((-30, -34, 'WorkBench', 0), (0, -40, 'WorkBench', 0), (30, -20, 'Pallets', 20), (-38, -12, 'Drums', 0), (34, 36, 'Pallets', 0)):
        s.put(n, *F(u, v), .06, r, 'House5')
    W = works.hall(s, 200, 190, 5, 0, 'House6')
    for i, u in enumerate((-48, -30, -12, 6, 24, 42)):
        for v in (-34, -20, 20, 34):
            n = out('Pallets', 'Crate2', 'Drums', 'Pallets')
            if n == 'Crate2':
                s.box('Crate', *W(u, v), .06, s.U(-15, 15)) if s.rng.random() < .35 else s.put('Pallets', *W(u, v), .06, 90, 'House6')
            else:
                s.put(n, *W(u, v), .06, s.U(-8, 8), 'House6')
    s.put('Forklift', *W(0, 0), .06, 200, 'House6')
    for t, L, u, v, r in (('Toolbox', A, -84, 14, 10), ('Toolbox', A, -34, -34, 60), ('Crate', A, -14, -14, 5), ('Corpse', A, 24, -8, 40), ('Safe', A, 90, 44, -90), ('Toolbox', A, 48, 16, 0), ('AmmoBox', A, 86, 20, 90), ('Corpse', A, -62, -10, 110), ('Crate', A, 70, -40, 0), ('Toolbox', A, 6, 38, 20), ('Wardrobe', A, -90, 46, 0),
                             ('Toolbox', F, -8, -30, 0), ('Corpse', F, 10, -10, 70), ('Crate', F, 40, -40, 0), ('AmmoBox', F, -42, 12, 90), ('Toolbox', F, 38, 10, 30), ('Corpse', W, -20, 4, 20), ('AmmoBox', W, 52, -44, 0), ('Safe', W, -56, 43, 90), ('Toolbox', W, 30, -8, 0)):
        s.box(t, *L(u, v), .06, r)
    s.sign('SignAssembly', ['ASSEMBLY HALL'], 20, 2.4, 'Rust:white', 'Rust:dark'), s.put('SignAssembly', 61.6, -80, 19, -90, 'House4'), s.sign('SignFoundry', ['FOUNDRY'], 14, 2.4, 'Rust:white', 'Rust:dark'), s.put('SignFoundry', -179.6, -60, 19, 90, 'House5')
    s.sign('SignWarehouse', ['WAREHOUSE 3'], 18, 2.4, 'Rust:white', 'Rust:dark'), s.put('SignWarehouse', 262.4, 190, 19, 90, 'House6')
    # ---- power station
    s.add(boilerhouse(), chimney(), coal()), works.bigtower(s)
    s.put('BoilerHouse', -150, -190, 0, 0, 'Power'), s.foot.append((-182, -212, -118, -168)), s.put('Boiler', -168, -186, .06, 0, 'Power'), s.put('Boiler', -132, -186, .06, 0, 'Power')
    s.sign('SignPower', ['POWER STATION'], 14, 1.8, 'Rust:teal', 'Rust:white'), s.put('SignPower', -150, -213, 13, 0, 'Power')
    s.put('Chimney', -150, -146, 0, 0, 'Power', 12), s.put('Chimney', -206, -190, 0, 90, 'Power', 12), s.put('CoalHeap', -96, -196, 0, 10, 'Power', 14)
    s.put('CoolingTower', -300, -340, 0, 0, 'Power', 44), s.put('CoolingTower', -190, -340, 0, 40, 'Power', 44)
    for t, x, y, r in (('Toolbox', -150, -178, 20), ('Corpse', -150, -194, 80), ('Crate', -177, -174, 0), ('AmmoBox', -122, -205, 90)):
        s.box(t, x, y, .06, r)
    for i in range(6):
        s.put('PipeRack', -96 + i * 28, -290, 0, 0, 'Tanks')
    s.solid += [(-96 + i * 28, -290, 9) for i in range(6)]
    for i in range(4):
        s.put('PipeRack', -106, -160 + i * 28, 0, 90, 'Tanks'), s.solid.append((-106, -160 + i * 28, 9))
    for x in (-40, 20, 80):
        s.put('SphereTank', x, -340, 0, 40, 'Tanks', 20)
    for x in (150, 172, 194, 216):
        s.put('Silo', x, -330, 0, 0, 'Tanks', 14)
    s.put('WaterTower', 270, 310, 0, 0, 'Tanks', 16)
    # ---- container yard and railway
    for i, (x, y, z, r) in enumerate(((310, -130, 0, 0), (310, -142, 0, 0), (310, -136, 9.5, 0), (345, -132, 0, 90), (372, -160, 0, 0), (372, -172, 0, 180), (372, -172, 9.5, 180), (405, -140, 0, 90), (418, -140, 0, 90), (411, -140, 9.5, 90), (320, -200, 0, 20), (424, -205, 0, 90))):
        s.put('CargoBox', x, y, z, r, 'Yard', 13)
    for t, x, y, z, r in (('Crate', 303, -130, .7, 0), ('AmmoBox', 366, -160, .7, 90), ('Corpse', 345, -138, .7, 0), ('Crate', 424, -210, .7, 0), ('Toolbox', 314, -202, .7, 20)):
        s.box(t, x, y, z, r)
    n = 40
    for i in range(n):
        x = -HALF + 14 + i * 28
        if x < 540:
            s.put('Track', x, -440, 0, 0, 'Rail')
        if -90 < x < 360:
            s.put('Track', x, -470, 0, 0, 'Rail')
    s.put('TrackEnd', 374, -470, .3, 0, 'Rail'), s.put('TrackEnd', -104, -470, .3, 180, 'Rail')
    s.solid += [(x, y, 9) for x in range(-560, 560, 16) for y in (-440, -470)]
    for n, x, y, r in (('WagonTank', -250, -440, 0), ('WagonTank', -204, -440, 0), ('WagonBox', 20, -440, 0), ('WagonBox', 70, -440, 180), ('WagonOpen', 122, -440, 0), ('WagonOpen', 300, -470, 0), ('WagonBox', 200, -470, 0), ('WagonTank', 420, -440, 0)):
        s.put(n, x, y, 0, r, 'Rail')
    for i in range(4):
        s.put('Ramp', 0 + i * 28, -426.5 + 2, 0, 0, 'Rail'), s.solid.append((i * 28, -424, 16))
    s.put('RampSteps', -14, -424.5, 0, 0, 'Rail'), s.put('Gantry', 240, -455, 0, 0, 'Rail', 22)
    for t, x, y, z, r in (('Crate', 10, -421, 4.2, 10), ('Crate', 78, -422, 4.2, 0), ('AmmoBox', 30, -440, 5, 0), ('Corpse', 62, -440, 5, 90), ('Toolbox', 50, -421, 4.2, 30)):
        s.box(t, x, y, z, r)
    # ---- canal below the assembly hall
    s.canal(-20, -20, 17)
    # ---- streets
    s.lamps(-520, 434, 520, 434, 0), s.lamps(-480, 364, 520, 364, 180), s.lamps(-364, 340, -364, -520, -90), s.lamps(-436, 340, -436, -540, 90), s.lamps(-34, 100, -34, 340, 90, 80, 0), s.lamps(20, 98, 440, 98, 0, 90, 0), s.lamps(-340, -234, 420, -234, 0, 95, 0)
    s.middle(-530, 400, -440, 400), s.middle(-360, 400, 540, 400), s.middle(-400, 360, -400, -540), s.zebra(-60, 400, 'y'), s.zebra(-400, 352, 'x')
    for n, x, y, r in (('CarA', -300, 379, 91), ('CarB', 60, 380, 89), ('CarC', 80, 380, 91), ('CarA', 200, 421, 270), ('Carcass', 320, 395, 40), ('CarB', -379, 180, 1), ('Carcass', -410, -40, 160), ('CarC', -421, -260, 181), ('Carcass', -66, 200, 12), ('CarA', 400, 78, 90), ('Carcass', 200, -256, 80), ('ArmyTruck', -58, 20, 4), ('Ambulance', -240, 78, 92)):
        s.put(n, x, y, 0, r, 'Cars', 10)
    s.put('BusStop', 20, 364, .5, 180, 'Street', 8)
    for n, x, y, r in (('Drums', 80, -12, 0), ('Drums', 280, -40, 40), ('Pallets', 40, -110, 10), ('Pallets', 46, -114, 60), ('Drums', -120, 20, 0), ('Dumpster', -300, 140, 90), ('Dumpster', 120, 220, 90), ('Dumpster', 40, 110, 0), ('Forklift', 300, 150, 30), ('Pallets', 280, 160, 0), ('Mound', 60, 180, 0), ('Mound', -320, 0, 40), ('Rubble', -160, -120, 30), ('Rubble', 420, 160, 0), ('Substation', 400, 180, 180), ('CoalHeap', 180, -406, 0)):
        s.put(n, x, y, 0, r, 'Yard', 11)
    for x, y in ((-200, 365), (-20, 365), (240, 365), (-365, 60), (-365, -160), (-50, 100)):
        s.put('TrashCan', x, y, .5, s.U(0, 90), 'Street', 3), s.put('Bench', x + (9 if y > 300 else 0), y + (0 if y > 300 else 9), .5, 0 if y > 300 else -90, 'Street', 5)
    for x, y in ((-120, 362), (300, 362), (-365, -60)):
        s.put('Hydrant', x, y, .5, 0, 'Street', 3)
    for x, y in ((-200, 400), (200, 404), (-400, 200), (-400, -200), (-60, 260), (100, 76), (300, -256), (460, -100)):
        s.put('Manhole', x, y, .02, 0)
    s.sign('SignWelcomeFact', ['SECTOR 7', 'RED STAR FACTORY'], 26, 7, 'Rust:teal', 'Rust:white', 6), s.put('SignWelcomeFact', -110, 348, 0, 180, 'Street', 12)
    s.sign('SignRadiation', ['DANGER', 'RADIATION', 'NO ENTRY'], 7.5, 5.4, 'Rust:yellow', 'Rust:dark', 3.2), s.sign('SignEvac', ['EVACUATION POINT'], 15, 2.6, 'Rust:white', 'Rust:wine', 6.4), s.sign('SignHelipad', ['HELIPAD', 'KEEP CLEAR'], 9, 3.6, 'Rust:white', 'Rust:wine', 5)
    s.sign('SignHighVoltage', ['DANGER', 'HIGH VOLTAGE'], 9, 3.4, 'Rust:yellow', 'Rust:dark', 3.2), s.put('SignHighVoltage', 400, 160, 0, 0, 'Street', 4)
    for x, y, r in ((-240, -282, 180), (0, -300, 180), (-90, 40, -90), (-30, -250, 90), (440, -230, 0)):
        s.put('SignRadiation', x, y, 0, r, 'Street', 4)
    for x, y in ((-130, -160), (-126, -152), (110, -360), (-330, -290), (300, 280), (306, 284)):
        s.put('BarrelRad', x, y, 0, 0, 'Army', 3)
    # ---- ways out
    s.put('ArmyTruck', 500, 412, 0, 84, 'Army', 16), s.put('SignEvac', 520, 366, .5, 180, 'Army', 8), s.put('Tent', 492, 466, 0, -90, 'Army', 16), s.put('Mast', 466, 476, 0, 0, 'Army', 4)
    for x, y, r in ((470, 446, 0), (481, 446, 4), (459, 454, 80)):
        s.put('Sandbags', x, y, 0, r + 180, 'Army', 6)
    s.put('Helipad', -500, 130, 0, 0, 'Army', 42), s.put('Windsock', -460, 172, 0, 0, 'Army', 4), s.put('SignHelipad', -458, 96, 0, 90, 'Army', 5)
    s.mark('Extractions', 'Truck', 524, 400, 7, 26, 40, 14, 0, Kind='Truck'), s.mark('Extractions', 'Helipad', -500, 130, 9, 56, 56, 18, 0, Kind='Helipad')
    for t, x, y, r in (('AmmoBox', 488, 458, 10), ('Crate', 494, 472, 80), ('AmmoBox', 511, 380, 40), ('Crate', -528, 102, 0), ('AmmoBox', -470, 160, 60), ('Corpse', -300, 400, 100), ('Corpse', -60, 130, 20), ('Corpse', 380, -256, 60), ('Corpse', -240, -290, 10), ('Toolbox', 270, 296, 0)):
        s.box(t, x, y, .62 if x == -528 else 0, r)
    # ---- markers
    s.spawns(((-535, 330), (-535, 20), (-535, -140), (-535, -330), (-300, 510), (-80, 510), (180, 510), (340, 520), (535, 300), (535, 120), (535, -160), (535, -330), (330, -520), (60, -520), (-240, -520), (-480, -520)))
    s.zones((('OfficeHouse', 110, 310, 26, 170, 64, 56, ''), ('Canteen', -160, 310, 8, 76, 64, 20, 'Cold'), ('Workshops', -230, 190, 20, 120, 64, 44, ''), ('AssemblyWest', 112, -80, 20, 96, 100, 44, ''), ('AssemblyEast', 208, -80, 20, 96, 100, 44, 'Hot'), ('Foundry', -230, -60, 20, 100, 100, 44, 'Hot'), ('Warehouse', 200, 190, 20, 124, 100, 44, 'Cold'), ('PowerStation', -150, -185, 12, 90, 70, 26, 'Hot'),
             ('CoolingTowers', -245, -340, 20, 200, 90, 50, 'Hot'), ('TankFarm', 80, -335, 16, 300, 70, 40, ''), ('ContainerYard', 370, -165, 10, 150, 130, 24, ''), ('Railway', 80, -450, 10, 420, 70, 24, ''), ('Gate', -60, 370, 12, 90, 80, 30, 'Cold')))
    s.anomalies(((20, 30, 'Gravity'), (-60, -160, 'Electric'), (160, -80, 'Electric'), (-245, -290, 'Chemical'), (110, -380, 'Chemical'), (400, 20, 'Thermal'), (-200, 250, 'Gravity'), (330, 240, ''), (-400, -380, 'Thermal'), (250, -200, '')))
    s.mutants(((-460, 240, ''), (-480, -220, ''), (-300, 260, ''), (20, 240, ''), (480, 200, ''), (520, -400, ''), (-100, -380, ''), (300, -380, ''), (-60, 60, ''), (400, -90, 'PackHunter'), (-300, 110, 'PackHunter'), (60, 140, 'PackHunter'), (-120, 180, 'Burrower'), (0, -180, 'Burrower'), (200, -80, 'BlindOne', .1), (-250, -60, 'BlindOne', .1), (200, 178, 'BlindOne', .1)))
    s.scatter(20), s.ring(), s.plants(120, ((370, -165, 60),), .8)
    return s.done()


ground = lambda foot: S.ground(foot)
