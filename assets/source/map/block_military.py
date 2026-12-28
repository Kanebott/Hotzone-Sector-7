"""Military Camp: gate, parade ground, headquarters, four barracks, mess hall, tank hall, vehicle park, ammunition bunkers, radar, airfield, training ground, watchtowers."""
import civic
import interior
import mil
import works
from blockkit import Site, HALF
from block_factory import star

S = None
interior.ROOMS['bunk'] = [[('BunkBed', -6, -5.6, 0), ('BunkBed', -1.6, -5.6, 0), ('BunkBed', 6, -5.6, 0), ('BunkBed', 6, 3.4, 0), ('Lockers', -6.5, 3.6, 90)],
                          [('BunkBed', -6, -5.6, 0), ('BunkBed', 6, -5.6, 0), ('BunkBed', -6, 3.4, 0), ('Lockers', 6.5, 3.4, -90), ('Table', 0, -4, 0), ('Chair', 0, -.8, 10)]]
interior.WANT['bunk'] = ('AmmoBox', 'Toolbox', 'Corpse', 'Safe')


def build():
    global S
    s = S = Site('Mili', 87, ('Mess', 'Radar'))
    G = civic.GF
    pick = lambda L, p: str(s.rng.choice(L, p=p))
    s.asphalt += [(-25, -HALF, 25, -180), (-150, -180, 150, 20), (-HALF, 60, HALF, 110), (-25, 20, 25, 60), (-240, -300, -200, 60), (200, -300, 240, 60), (-200, -300, -25, -262), (25, -300, 200, -262), (240, -130, 340, -90), (340, -230, 520, 40),
                  (25, 110, 65, 262), (65, 232, 500, 262), (-280, 110, -240, 262), (260, -520, 545, -330), (222, -330, 260, -300) if 0 else (300, -330, 340, -230)]
    s.walk += [(-160, -190, -150, 30), (150, -190, 160, 30), (-150, 20, -25, 30), (25, 20, 150, 30), (-150, -190, -25, -180), (25, -190, 150, -180), (-254, -300, -240, 60), (240, -300, 254, -130), (240, -90, 254, 60), (-HALF, 48, -240, 60), (240, 48, HALF, 60), (-240, 110, 25, 122), (65, 110, HALF, 122), (-39, -HALF, -25, -300), (25, -HALF, 39, -300)]
    # ---- headquarters and mess hall behind the parade ground
    s.group = 'House1'
    T, m = s.wing('grand', 'RSERSR', 3, -110, 160, 0, 'House1')
    s.furnish(T, m, 3, 0, lambda k, f, a, h: pick(['office', 'store', 'wait', 'bath', 'empty'], [.66, .14, .06, .07, .07]), None, .34)
    s.letters('LettersHQ', 'HEADQUARTERS', 6, 70, 'Rust:white', .6, 6), s.put('LettersHQ', -110, 137, G + 42.6, 0, 'House1')
    s.add(mil.messhall()), s.put('MessHall', 124, 164, G, 0, 'Mess'), s.foot.append((82, 136, 166, 192))
    for i in range(5):
        for v in (-14, -2, 10):
            if not (i == 2 and v == -14) and s.rng.random() < .9:
                s.put('MessTable', 124 - 32 + i * 16, 164 + v, G, s.U(-4, 4), 'Mess')
    s.put('MeatCounter', 96, 186, G, 180, 'Mess') if 0 else s.put('Stove', 92, 189, G, 0, 'Mess')
    s.put('StoreShelf', 156, 188, G, 0, 'Mess'), s.sign('SignMess', ['MESS HALL'], 16, 2.2, 'Rust:white', 'Rust:dark'), s.put('SignMess', 144, 135.7, G + 9, 0, 'Mess')
    # ---- barracks
    for n, x, y, r in ((2, -286, -230, 90), (3, -286, -90, 90), (4, 286, -230, -90), (5, 286, -10, -90)):
        s.group = 'House%d' % n
        T, m = s.wing('works', 'RSER', 3, x, y, r, s.group)
        s.furnish(T, m, 3, r, lambda k, f, a, h: pick(['bunk', 'store', 'bath', 'empty'], [.72, .1, .1, .08]), None, .3)
        s.sign('SignBarrack%d' % (n - 1), ['BARRACK %d' % (n - 1)], 13, 2.2, 'Rust:white', 'Rust:dark')
        q = 1 if r == 90 else -1
        s.put('SignBarrack%d' % (n - 1), x + q * 25.5 if 0 else x + q * 22.8, y - q * 30, G + 10.8, r, s.group)
    # ---- parade ground
    for x in (-60, 60):
        for i in range(8):
            s.put('Bench', x + (i - 3.5) * 9, 12, 0, 0, 'Square', 3) if i % 3 == 0 else None
    s.put('Obelisk', 0, 34, 0, 0, 'Square', 12) if 0 else None
    s.add(star()), s.put('RedStar', -110, 137, G + 50.4, 0, 'House1')
    for x in (-140, 140):
        for y in (-170, -78, 10):
            s.put('YardLamp', x, y, 0, 0, 'Square', 4)
    s.put('Tank', -96, -40, 0, 28, 'Army', 16), s.put('Carrier', 84, -30, 0, 160, 'Army', 16), s.put('ArmyTruck', 60, -120, 0, 70, 'Army', 14), s.put('ArmyTruck', 30, -96, 0, 100, 'Army', 14)
    for i in range(3):
        s.put('Tent', -100 + i * 34, -132, 0, 0, 'Army', 17)
        s.box(('AmmoBox', 'Corpse', 'Crate')[i], -103 + i * 34, -134, .05, 20 * i)
    s.put('Campfire', -66, -104, 0, 0, 'Army', 4)
    for i, (x, y, r) in enumerate(((-120, -96, 90), (-120, -84, 90), (4, -146, 90), (4, -134, 94), (-20, -60, 10), (-9, -58, 0), (2, -61, -12), (120, -150, 30), (110, -60, 100))):
        s.put('Sandbags', x, y, 0, r, 'Army', 5)
    for x, y, r in ((100, -10, 0), (111, -10, 4), (122, -12, -8), (-130, -10, 90), (-60, 4, 0)):
        s.put('Barrier', x, y, 0, r, 'Army', 5)
    for x, y in ((30, -30), (42, -44), (54, -20), (-120, -150), (130, -110)):
        s.put('Hedgehog', x, y, 0, s.U(0, 90), 'Army', 4)
    s.put('CamoNet', 116, -90, 0, 90, 'Army', 16), s.put('CargoBox', 116, -140, 0, 8, 'Army', 12), s.put('Pallets', 96, -146, 0, 20, 'Army', 5), s.put('Drums', 92, -132, 0, 0, 'Army', 5), s.put('Mast', -130, -124, 0, 0, 'Army', 4)
    s.box('AmmoBox', 112, -86, 0, 30), s.box('Crate', 120, -94, 0, 80)
    for y in (-150, -110, -70, -30):
        s.middle(-140, y, 140, y)
    # ---- gate
    s.put('GuardHouse', 48, -400, .5, -90, 'Street', 10), s.foot.append((41, -408, 55, -392)), s.put('GateBar', -28, -380, .5, 0, 'Street', 5), s.box('Safe', 50, -395, .56, 180), s.box('AmmoBox', 45, -405, .56, 0)
    for x, y, r in ((-14, -350, 8), (12, -330, -10), (-12, -306, 0)):
        s.put('Barrier', x, y, 0, r, 'Street', 6)
    for x, y in ((-48, -360), (62, -360), (-34, -430), (70, -430)):
        s.put('Hedgehog', x, y, 0, s.U(0, 90), 'Street', 4)
    for i in range(12):                                       # inner fence left and right of the gate
        for q, x0 in ((-1, -46), (1, 64)):
            x = x0 + q * 14 * i
            if not (q < 0 and 7 <= i <= 8) and abs(x + 150) > 14:
                s.put('Fence', x, -380 if q < 0 else -380, 0, 0, 'Wall', 7)
    # ---- tank hall and workshop
    A = works.hall(s, -390, 230, 6, 0, 'House6')
    for u, v, n, r in ((-48, -22, 'Tank', 0), (-46, 20, 'Tank', 4), (0, -24, 'Tank', 0), (4, 24, 'Carrier', 180), (46, 24, 'Carrier', 176), (-20, 43, 'WorkBench', 180), (10, 43, 'WorkBench', 180), (40, -40, 'Drums', 0), (54, -22, 'Pallets', 10), (24, -42, 'WorkBench', 0)):
        s.put(n, *A(u, v), .06, r, 'House6')
    s.put('CraneBridge', *A(20, 0), 0, 0, 'House6')
    for t, u, v, r in (('Toolbox', -24, -8, 0), ('Toolbox', 26, 8, 40), ('Crate', 62, -40, 0), ('Corpse', -14, 6, 70), ('AmmoBox', -66, 42, 0), ('Safe', 66, 43, -90), ('AmmoBox', 24, 40, 10)):
        s.box(t, *A(u, v), .06, r)
    s.sign('SignTankHall', ['TANK HALL 1'], 18, 2.4, 'Rust:white', 'Rust:dark'), s.put('SignTankHall', -317.4, 230, 19, 90, 'House6')
    # ---- vehicle park with nets
    for i in range(4):
        x = 366 + i * 42
        s.put('CamoNet', x, -190, 0, 0, 'Park', 17), s.put('CamoNet', x, 6, 0, 0, 'Park', 17) if i != 1 else None
        s.put('Tank' if i % 2 == 0 else 'Carrier', x, -190, 0, 90 if i != 3 else 82, 'Park', 13)
        s.put(('ArmyTruck', 'Carrier', 'ArmyTruck', 'Tank')[i], x, 6, 0, (0, 262, 4, -90)[i], 'Park', 13)
    for t, x, y, r in (('AmmoBox', 376, -206, 0), ('Crate', 460, -176, 20), ('Corpse', 430, -120, 50), ('Toolbox', 390, -18, 0), ('AmmoBox', 500, -100, 80)):
        s.box(t, x, y, 0, r)
    s.put('Drums', 505, -140, 0, 0, 'Park', 5), s.put('Pallets', 352, -90, 0, 10, 'Park', 5), s.put('Pallets', 500, -60, 0, 0, 'Park', 5)
    # ---- ammunition bunkers
    s.add(mil.magazine())
    for i, x in enumerate((190, 290, 390)):
        s.put('Magazine', x, 296, 0, 0, 'Bunker%d' % (i + 1)), s.whole.add('Bunker%d' % (i + 1)), s.foot.append((x - 11, 276, x + 11, 315)), s.solid.append((x, 300, 34)), s.walk.append((x - 5, 262, x + 5, 276))
        for t, u, v, r in ((('AmmoBox', 4, -14, 0), ('Safe', -8, 16.6, 0), ('AmmoBox', -3, 14, 30)), (('AmmoBox', -4, -2, 0), ('Corpse', 1, 8, 40), ('Crate', 7, 6.6, 0)), (('Crate', 3, 15, 0), ('AmmoBox', 4, 4, 80), ('Corpse', -2, -12, 100)))[i]:
            s.box(t, x + u, 296 + v, .06, r)
        s.sign('SignBunker%d' % (i + 1), ['BUNKER %d' % (i + 1)], 9, 2, 'Rust:yellow', 'Rust:dark'), s.put('SignBunker%d' % (i + 1), x, 275.7, 12.6, 0, 'Bunker%d' % (i + 1))
    # ---- radar
    s.add(mil.radar()), s.put('RadarStation', -470, -60, .5, 90, 'Radar'), s.foot.append((-484, -74, -456, -46)), s.box('Safe', -480, -50, .56, 0), s.box('Toolbox', -465, -70, .56, 30)
    s.walk.append((-456, -64, -320, -56)), s.put('Mast', -440, -96, 0, 0, 'Army', 4)
    # ---- airfield
    s.put('Helicopter', 330, -430, 0, 24, 'Army', 30), s.put('Helicopter', 420, -380, 0, 190, 'Army', 30)
    for t, x, y, z, r in (('AmmoBox', 330 - 5.6, -432.4, 3.98, 24), ('Corpse', 420 + 3, -380.6, 3.98, 100), ('Crate', 300, -350, 0, 10), ('Toolbox', 380, -470, 0, 0)):
        s.box(t, x, y, z, r)
    s.put('Drums', 290, -490, 0, 0, 'Army', 5), s.put('Drums', 302, -494, 0, 60, 'Army', 5), s.put('Windsock', 530, -350, 0, 0, 'Army', 4)
    # ---- training ground and range
    s.put('ClimbWall', -470, -300, 0, 0, 'Yard', 9), s.put('BarFrame', -420, -330, 0, 20, 'Yard', 13), s.put('TireRow', -470, -350, 0, 0, 'Yard', 10), s.put('ClimbWall', -430, -270, 0, 90, 'Yard', 9), s.put('Mound', -500, -480, 0, 0, 'Yard', 20)
    for i in range(7):
        s.put('Target', -440 + i * 16, -510, 0, 180 + s.U(-6, 6), 'Yard', 3)
        if i % 2 == 0:
            s.put('Sandbags', -440 + i * 16, -412, 0, 0, 'Yard', 6)
    s.box('AmmoBox', -424, -408, 0, 0), s.box('Corpse', -392, -406, 0, 70), s.box('Crate', -440, -300, 0, 0)
    # ---- watchtowers
    for x, y, r in ((-520, -200, 90), (520, -270, -90), (-120, -470, 0), (120, 480, 180), (-520, 480, 90), (470, 440, 180)):
        s.put('WatchTower', x, y, 0, r, 'Towers', 18), s.box(pick(['AmmoBox', 'Safe', 'Corpse'], [.6, .2, .2]), x, y, 24, r)
    s.canal(-150, -400, 6)
    # ---- field positions, yards
    for x, y, r in ((-60, 330, 0), (-40, 372, 0), (-160, 340, 20), (430, 360, 0) if 0 else (-230, 400, 0)):
        s.put('Tent', x, y, 0, r, 'Army', 17), s.box(pick(['Crate', 'AmmoBox', 'Corpse'], [.4, .4, .2]), x - 3, y - 2, .05, s.U(0, 90))
    for n_, x, y, r in (('Substation', 420, 180, 0), ('Garage', -180, 230, 0), ('Garage', -167.6, 230, 0), ('Garage', -155.2, 230, 0), ('Dumpster', 180, 200, 90), ('ClothesLine', -340, -160, 90), ('ClothesLine', 340, 20, 90) if 0 else ('ClothesLine', -350, -260, 90), ('Pallets', 180, 216, 0), ('Pallets', 480, 280, 0), ('Mound', 60, 420, 40), ('Rubble', -330, 120, 0) if 0 else ('Rubble', -380, 20, 0), ('Campfire', -90, 356, 0), ('CargoBox', 240, 200, 0), ('CargoBox', 270, 204, 90), ('CargoBox', 300, 196, 10)):
        s.put(n_, x, y, 0, r, 'Yard', 14 if n_ in ('Mound', 'Substation', 'CargoBox') else 9)
    s.foot.append((-186, 220, -149, 240)), s.box('Toolbox', -180, 233, .05, 0), s.box('Crate', -155.2, 234, .05, 0)
    # ---- streets
    s.lamps(-520, 116, -290, 116, 0), s.lamps(80, 116, 520, 116, 0), s.lamps(-520, 54, -260, 54, 180), s.lamps(260, 54, 520, 54, 180), s.lamps(-32, -540, -32, -440, 90, 85, 0), s.lamps(32, -540, 32, -430, -90, 85, 0), s.lamps(-247, -280, -247, 40, -90, 85, 0), s.lamps(247, -280, 247, 40, 90, 85, 0), s.lamps(80, 226, 480, 226, 180, 100, 0)
    s.middle(-540, 85, 540, 85), s.middle(0, -540, 0, -200), s.zebra(-80, 85, 'y') if 0 else s.zebra(0, 85, 'x')
    for n_, x, y, r in (('ArmyTruck', -330, 74, 92), ('ArmyTruck', -300, 97, 270), ('CarA', -214, -120, 180), ('Carcass', 224, -200, 20), ('CarC', 210, -40, 0), ('Tank', 180, 84, 200), ('Carrier', -90, -282, 0), ('Carcass', 90, -280, 100), ('Ambulance', 40, 200, 4), ('CarB', -90, 100, 90), ('Forklift', 160, 246, 60), ('ArmyTruck', 450, 246, 95), ('Carcass', -260, 200, 10)):
        s.put(n_, x, y, 0, r, 'Cars', 13)
    for x, y in ((-60, 118), (76, 118), (-157, -60), (157, -60)):
        s.put('TrashCan', x, y, .5, 0, 'Street', 3)
    for x, y in ((-220, -30), (220, -260), (-400, 85), (350, 85), (10, -420)):
        s.put('Manhole', x, y, .02, 0)
    s.sign('SignWelcomeMili', ['SECTOR 7', 'MILITARY CAMP'], 26, 7, 'Rust:olive', 'Rust:white', 6), s.put('SignWelcomeMili', -60, -440, 0, 0, 'Street', 12)
    s.sign('SignRadiation', ['DANGER', 'RADIATION', 'NO ENTRY'], 7.5, 5.4, 'Rust:yellow', 'Rust:dark', 3.2), s.sign('SignEvac', ['EVACUATION POINT'], 15, 2.6, 'Rust:white', 'Rust:wine', 6.4), s.sign('SignHelipad', ['HELIPAD', 'KEEP CLEAR'], 9, 3.6, 'Rust:white', 'Rust:wine', 5)
    s.sign('SignRange', ['SHOOTING RANGE'], 13, 2.4, 'Rust:white', 'Rust:wine', 5), s.put('SignRange', -340, -400, 0, 0, 'Yard', 5)
    for x, y, r in ((230, 268, 0), (340, 268, 0), (-300, 160, 90), (-420, -110, 0), (250, -330, 90)):
        s.put('SignRadiation', x, y, 0, r, 'Street', 4)
    for x, y in ((238, 280), (244, 284), (-360, -20), (520, -200), (100, -150)):
        s.put('BarrelRad', x, y, 0, 0, 'Army', 3)
    # ---- ways out
    s.put('ArmyTruck', 504, 92, 0, 84, 'Army', 16), s.put('SignEvac', 520, 118, .5, 180, 'Army', 8), s.put('Tent', 500, 150, 0, 0, 'Army', 16)
    for x, y, r in ((476, 138, 0), (466, 142, 80)):
        s.put('Sandbags', x, y, 0, r, 'Army', 6)
    s.put('Helipad', 494, -462, 0, 0, 'Army', 42), s.put('SignHelipad', 456, -500, 0, 90, 'Army', 5)
    s.mark('Extractions', 'Truck', 524, 82, 7, 26, 40, 14, 0, Kind='Truck'), s.mark('Extractions', 'Helipad', 494, -462, 9, 56, 56, 18, 0, Kind='Helipad')
    for t, x, y, r in (('AmmoBox', 496, 148, 10), ('Crate', 505, 152, 80), ('AmmoBox', 511, 66, 40), ('AmmoBox', 460, -430, 60), ('Corpse', -300, 88, 100), ('Corpse', 210, 20, 20), ('Corpse', 10, -240, 200)):
        s.box(t, x, y, 0, r)
    s.spawns(((-535, -400), (-535, -120), (-535, 20), (-535, 160), (-535, 350), (-300, 530), (-120, 530), (40, 530), (300, 530), (535, 330), (535, 180), (535, -30), (200, -530), (100, -530), (-200, -530), (-300, -530)))
    s.zones((('Headquarters', -110, 160, 22, 166, 64, 46, 'Hot'), ('MessHall', 124, 164, 14, 90, 62, 28, 'Cold'), ('BarracksWest', -286, -160, 22, 56, 250, 46, 'Cold'), ('Barrack3', 286, -230, 22, 56, 110, 46, ''), ('Barrack4', 286, -10, 22, 56, 110, 46, ''), ('ParadeGround', 0, -80, 14, 310, 220, 28, ''), ('TankHall', -390, 230, 20, 154, 104, 44, 'Hot'), ('VehiclePark', 430, -95, 14, 190, 280, 28, ''), ('Bunkers', 290, 296, 10, 270, 70, 20, 'Hot'),
             ('Radar', -470, -60, 24, 50, 50, 48, 'Hot'), ('Airfield', 400, -430, 14, 290, 200, 28, ''), ('TrainingGround', -420, -390, 10, 220, 270, 20, 'Cold')))
    s.anomalies(((-20, -60, 'Gravity'), (120, -100, 'Electric'), (340, 200, 'Chemical'), (-420, 40, 'Electric'), (-380, -460, 'Thermal'), (170, -360, 'Gravity'), (430, -300, 'Thermal'), (-60, 440, 'Chemical'), (260, 420, ''), (-440, 400, '')))
    s.mutants(((-480, 130, ''), (-340, 400, ''), (180, 400, ''), (420, 400, ''), (480, 200, ''), (170, -420, ''), (-260, -440, ''), (-400, -220, ''), (-340, -60, ''), (0, 0, 'PackHunter'), (60, -60, 'PackHunter'), (420, -60, 'PackHunter'), (360, -480, ''), (-20, 280, 'Burrower'), (-500, -400, 'Burrower'), (-400, 228, 'BlindOne', .1), (290, 300, 'BlindOne', .1)))
    s.scatter(8), s.ring(), s.plants(120, (), .8)
    return s.done()


ground = lambda foot: S.ground(foot)
