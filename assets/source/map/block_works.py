"""Red Star Factory: head office with the star at the street, canteen, fire brigade, truck repair, assembly hall, foundry, power station, reactor hall by the cooling towers, coal tower, paint shop, tank farm, goods railway.
Good loot: the lid of the reactor, director's tower, coal tower; ways out by truck, helicopter and canal. No building stands here twice."""
import places_works as works_
import works
import yards
from arch import place
from blockkit import Site, HALF
from block_factory import gatehouse
from block_hospital import chimney, coal

S = None


def build():
    global S
    s = S = Site('Fact', 41, ('Power', 'Tanks', 'Office'))
    s.asphalt += [(-HALF, 372, HALF, 428), (-428, -HALF, -372, 372), (-80, -240, -40, 372), (-372, 60, 480, 92), (-372, -272, 480, -240), (448, -240, 480, 92), (-40, -96, 64, -64), (256, -96, 448, -64), (-190, -72, -80, -48), (314, 92, 346, 174), (290, -240, 440, -110), (-84, -314, -56, -272), (-310, 92, -270, 108), (-190, 92, -130, 118), (180, 92, 220, 160)]
    s.walk += [(-HALF, 428, HALF, 442), (-HALF, 358, -428, 372), (-372, 358, -80, 372), (-40, 358, HALF, 372), (-442, -HALF, -428, 358), (-372, 92, -358, 358), (-40, 92, -28, 358), (100, 336, 120, 358), (-166, 330, -154, 358)]
    P = lambda b, *a: place(s, b, *a)
    P(works_.HeadOffice(), 110, 312, 180), P(works_.Canteen(), -160, 308, 180), P(works_.FireStation(), -290, 128), P(works_.TruckWorkshop(), -160, 140), P(works_.Foundry(), -236, -62, 90), P(works_.TurbineHall(), -160, -190), P(works_.ReactorHall(), -70, -352, 180), P(works_.CoalTower(), 330, 0), P(works_.PaintShop(), 196, 182)
    s.add(gatehouse()), s.put('WorksGate', -60, 352, 0, 180, 'Office'), s.letters('LettersGate', 'RED STAR', 3.2, 22, 'Rust:white', .4), s.put('LettersGate', -60, 352.6, 27.3, 180, 'Office')
    # ---- halls
    A = works.hall(s, 160, -80, 8, 0, 'House4')
    for u in (-60, 36):
        s.put('CraneBridge', *A(u, 0), 0, 0, 'House4')
    for i, u in enumerate(range(-84, 90, 24)):
        s.put('Press' if i % 3 == 1 else 'TurnBench', *A(u, 26), .06, 0 if i % 3 == 1 else 0, 'House4'), s.put('TurnBench' if i % 2 else 'WorkBench', *A(u, -26 if i % 2 else -42), .06, 180 if i % 2 else 0, 'House4')
        s.put('WorkBench', *A(u, 43), .06, 180 if 0 else 0, 'House4') if i % 2 == 0 else s.put('Lockers', *A(u + 4, 45.8), .06, 0, 'House4')
    s.put('Forklift', *A(10, 2), .06, 70, 'House4'), s.put('Pallets', *A(-30, -14), .06, 10, 'House4'), s.put('Pallets', *A(60, 12), .06, 0, 'House4'), s.put('Drums', *A(-76, 12), .06, 0, 'House4'), s.put('Drums', *A(82, -12), .06, 90, 'House4')
    for t, L, u, v, r in (('Toolbox', A, -84, 14, 10), ('Toolbox', A, -34, -34, 60), ('Crate', A, -14, -14, 5), ('Corpse', A, 24, -8, 40), ('Safe', A, 90, 44, -90), ('Toolbox', A, 48, 16, 0), ('AmmoBox', A, 86, 20, 90), ('Corpse', A, -62, -10, 110), ('Crate', A, 70, -40, 0), ('Toolbox', A, 6, 38, 20), ('Wardrobe', A, -90, 46, 0)):
        s.box(t, *L(u, v), .06, r)
    s.sign('SignAssembly', ['ASSEMBLY HALL'], 20, 2.4, 'Rust:white', 'Rust:dark'), s.put('SignAssembly', 61.6, -80, 19, -90, 'House4')
    # ---- power station
    s.add(chimney(), coal()), works.bigtower(s)
    s.put('Chimney', -216, -206, 0, 0, 'Power', 12), s.put('CoalHeap', 372, -40, 0, 10, 'Power', 14), s.put('CoalHeap', 400, 36, 0, 70, 'Power', 14), s.put('Chimney', -216, -178, 0, 90, 'Power', 12)
    s.put('CoolingTower', -300, -340, 0, 0, 'Power', 44), s.put('CoolingTower', -190, -340, 0, 40, 'Power', 44)
    for i in range(6):
        s.put('PipeRack', 12 + i * 28, -290, 0, 0, 'Tanks')
    s.solid += [(12 + i * 28, -290, 9) for i in range(6)]
    for i in range(4):
        s.put('PipeRack', -104, -160 + i * 28, 0, 90, 'Tanks'), s.solid.append((-104, -160 + i * 28, 9))
    for x in (40, 90):
        s.put('SphereTank', x, -340, 0, 40, 'Tanks', 20)
    for x in (150, 172, 194, 216):
        s.put('Silo', x, -330, 0, 0, 'Tanks', 14)
    s.put('WaterTower', 270, 300, 0, 0, 'Tanks', 16)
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
    for n, x, y, r in (('Drums', 80, -12, 0), ('Drums', 280, -40, 40), ('Pallets', 40, -110, 10), ('Pallets', 46, -114, 60), ('Drums', -120, 20, 0), ('Dumpster', -300, 140, 90), ('Dumpster', 120, 230, 90), ('Dumpster', 40, 110, 0), ('Forklift', 260, 130, 30), ('Pallets', 270, 160, 0), ('Mound', 60, 180, 0), ('Mound', -330, 0, 40), ('Rubble', -160, -130, 30), ('Substation', 430, 140, 180), ('CoalHeap', 180, -406, 0), ('TirePile', -110, 130, 0), ('TirePile', -106, 142, 40), ('LogPile', 60, 200, 60), ('CarStack', 400, 200, 0)):
        s.put(n, x, y, 0, r, 'Yard', 11)
    for x, y in ((-200, 365), (-20, 365), (240, 365), (-365, 60), (-365, -160), (-50, 100)):
        s.put('TrashCan', x, y, .5, s.U(0, 90), 'Street', 3), s.put('Bench', x + (9 if y > 300 else 0), y + (0 if y > 300 else 9), .5, 0 if y > 300 else -90, 'Street', 5)
    for x, y in ((-120, 362), (300, 362), (-365, -60)):
        s.put('Hydrant', x, y, .5, 0, 'Street', 3)
    for x, y in ((-200, 400), (200, 404), (-400, 200), (-400, -200), (-60, 260), (100, 76), (300, -256), (460, -100)):
        s.put('Manhole', x, y, .02, 0)
    s.sign('SignWelcomeFact', ['SECTOR 7', 'RED STAR FACTORY'], 26, 7, 'Rust:teal', 'Rust:white', 6), s.put('SignWelcomeFact', -110, 348, 0, 180, 'Street', 12)
    s.sign('SignRadiation', ['DANGER', 'RADIATION', 'NO ENTRY'], 7.5, 5.4, 'Rust:yellow', 'Rust:dark', 3.2), s.sign('SignEvac', ['EVACUATION POINT'], 15, 2.6, 'Rust:white', 'Rust:wine', 6.4), s.sign('SignHelipad', ['HELIPAD', 'KEEP CLEAR'], 9, 3.6, 'Rust:white', 'Rust:wine', 5)
    s.sign('SignHighVoltage', ['DANGER', 'HIGH VOLTAGE'], 9, 3.4, 'Rust:yellow', 'Rust:dark', 3.2), s.put('SignHighVoltage', 414, 126, 0, 0, 'Street', 4)
    for x, y, r in ((-240, -282, 180), (-30, -300, 180), (-110, -300, 180), (-90, 40, -90), (-30, -250, 90), (440, -230, 0)):
        s.put('SignRadiation', x, y, 0, r, 'Street', 4)
    for x, y in ((-112, -330), (-108, -322), (130, -360), (-330, -290), (300, 280), (306, 284), (-28, -330)):
        s.put('BarrelRad', x, y, 0, 0, 'Army', 3)
    # ---- ways out
    s.put('ArmyTruck', 500, 412, 0, 84, 'Army', 16), s.put('SignEvac', 520, 366, .5, 180, 'Army', 8), s.put('Tent', 492, 466, 0, -90, 'Army', 16), s.put('Mast', 466, 476, 0, 0, 'Army', 4)
    for x, y, r in ((470, 446, 0), (481, 446, 4), (459, 454, 80)):
        s.put('Sandbags', x, y, 0, r + 180, 'Army', 6)
    s.put('Helipad', -500, 130, 0, 0, 'Army', 42), s.put('Windsock', -460, 172, 0, 0, 'Army', 4), s.put('SignHelipad', -458, 96, 0, 90, 'Army', 5)
    s.mark('Extractions', 'Truck', 524, 400, 7, 26, 40, 14, 0, Kind='Truck'), s.mark('Extractions', 'Helipad', -500, 130, 9, 56, 56, 18, 0, Kind='Helipad')
    for t, x, y, r in (('AmmoBox', 488, 458, 10), ('Crate', 494, 472, 80), ('AmmoBox', 511, 380, 40), ('Crate', -528, 102, 0), ('AmmoBox', -470, 160, 60), ('Corpse', -300, 400, 100), ('Corpse', -60, 130, 20), ('Crate', 376, -26, 60), ('Corpse', 380, -256, 60), ('Corpse', -240, -290, 10), ('Toolbox', 270, 296, 0)):
        s.box(t, x, y, .62 if x == -528 else 0, r)
    # ---- markers
    s.spawns(((-535, 330), (-535, 20), (-535, -140), (-535, -330), (-300, 510), (-80, 510), (180, 510), (340, 520), (535, 330), (535, 120), (535, -160), (535, -330), (330, -520), (60, -520), (-240, -520), (-480, -520)))
    yards.scrapyard(s, 420, 250, 0), yards.gardens(s, -500, -130, 90, 3)
    s.zones((('HeadOffice', 110, 312, 14, 110, 44, 30, ''), ('DirectorsTower', 110, 312, 56, 40, 44, 52, 'Hot'), ('Canteen', -160, 308, 10, 72, 48, 26, 'Cold'), ('FireStation', -286, 126, 20, 76, 44, 44, ''), ('TruckRepair', -160, 140, 8, 82, 46, 28, 'Cold'), ('AssemblyWest', 112, -80, 20, 96, 100, 44, ''), ('AssemblyEast', 208, -80, 20, 96, 100, 44, 'Hot'), ('Foundry', -236, -62, 16, 68, 92, 36, 'Hot'), ('PaintShop', 196, 182, 10, 80, 48, 28, ''),
             ('PowerStation', -160, -190, 14, 80, 56, 34, ''), ('Reactor', -70, -352, 16, 76, 76, 40, 'Hot'), ('CoolingTowers', -245, -340, 20, 200, 90, 50, 'Hot'), ('TankFarm', 130, -335, 16, 220, 70, 40, ''), ('CoalTower', 350, 0, 30, 90, 44, 66, 'Hot'), ('ContainerYard', 370, -165, 10, 150, 130, 24, ''), ('Railway', 80, -450, 10, 420, 70, 24, ''), ('ScrapYard', 420, 250, 8, 110, 96, 24, 'Cold'), ('Gate', -60, 370, 12, 90, 80, 30, 'Cold')))
    s.anomalies(((20, 30, 'Gravity'), (-60, -160, 'Electric'), (160, -80, 'Electric'), (-245, -290, 'Chemical'), (110, -380, 'Chemical'), (400, 20, 'Thermal'), (-240, 240, 'Gravity'), (290, 240, ''), (-400, -380, 'Thermal'), (250, -200, '')))
    s.mutants(((-460, 240, ''), (-470, -230, ''), (-300, 260, ''), (20, 240, ''), (480, 200, ''), (520, -400, ''), (-100, -380, ''), (300, -380, ''), (-60, 60, ''), (400, -90, 'PackHunter'), (-240, 70, 'PackHunter'), (60, 140, 'PackHunter'), (-110, 200, 'Burrower'), (0, -180, 'Burrower'), (200, -80, 'BlindOne', .1), (-236, -62, 'BlindOne', .6), (188, 178, '', .6), (-160, -190.4, '', .6), (-70, -374, 'BlindOne', .6), (112, 322, '', .6), (110, 322, 'BlindOne', 38.6), (-160, 316, '', .6)))
    s.scatter(20), s.ring(), s.plants(120, ((370, -165, 60),), .8)
    return s.done()


ground = lambda foot: S.ground(foot)
