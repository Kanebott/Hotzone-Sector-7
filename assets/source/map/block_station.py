"""Train Station: hall with clock tower and two wings, square, three platforms with trains, footbridge, engine shed, goods shed, hotel, post office, bus terminal."""
import math
import civic
import rail
import works
from blockkit import Site, HALF
from mb import Piece

S = None


def build():
    global S
    s = S = Site('Stat', 57, ('Hall', 'Plat', 'Box'))
    s.asphalt += [(-HALF, -236, 372, -180), (372, -HALF, 428, HALF), (-134, -180, 134, -116), (-HALF, 330, 372, 372), (128, 296, 252, 330), (-430, 296, -400, 330), (232, -270, 330, -236)]
    s.walk += [(-HALF, -250, 232, -236), (330, -250, 372, -236), (-HALF, -180, -134, -166), (134, -180, 372, -166), (-134, -116, 134, -104), (358, -166, 372, -16), (358, 160, 372, 330), (428, -HALF, 442, HALF), (-HALF, 316, -430, 330), (-400, 316, 128, 330), (252, 316, 358, 330), (-HALF, 372, 372, 386), (-6, -38, 6, -32)]
    pick = lambda L, p: str(s.rng.choice(L, p=p))
    # ---- station building
    G = civic.GF
    s.add(rail.stationhall()), s.put('StationHall', 0, -70, G, 0, 'Hall'), s.foot.append((-49, -100, 49, -40))
    s.add(civic.link('GrandLink1', 'grand', 1))
    for q, g in ((-1, 'House1'), (1, 'House2')):
        s.group = g
        T, m = s.wing('grand', 'RSR', 2, q * 112, -70, 0, g, way=(1, 0) if q > 0 else (0, 1))
        s.furnish(T, m, 2, 0, lambda k, f, a, h: pick(['wait', 'office', 'store', 'bath', 'empty'], [.3, .4, .15, .08, .07]), None, .32)
        s.put('GrandLink1', q * 61, -70, G, 90, 'Hall'), s.foot.append((min(q * 49, q * 73), -76, max(q * 49, q * 73), -64))
    s.put('ClockTower', -61, -88, 0, 0, 'Hall'), s.foot.append((-71, -98, -51, -78))
    s.letters('LettersStation', 'TRAIN STATION', 7, 78, 'Rust:white', .6, 6), s.put('LettersStation', 0, -97, G + 42.6, 0, 'Hall')
    s.sign('BoardDepartures', ['DEPARTURES', '07:10  RIVER PORT      1', '07:45  CAPITAL             2', '08:20  EVACUATION     3', '08:50  EVACUATION     3', '09:30  CANCELLED'], 26, 12, 'Rust:dark', 'Rust:white', size=1.25), s.put('BoardDepartures', 0, -41.4, G + 13, 0, 'Hall')
    s.put('TicketCounter', -26, -46, G, 0, 'Hall'), s.put('TicketCounter', 26, -46, G, 0, 'Hall')
    s.put('Kiosk', 38, -91, G, 180, 'Hall') if 0 else s.put('Kiosk', 28, -70, G, 90, 'Hall')
    for x, y, r in ((-28, -77, 0), (-28, -68, 180), (-14, -77, 0), (12, -88, 0), (-14, -66, 180)):
        s.put('SeatRow', x, y, G, r, 'Hall')
    for x, y, r in ((-20, -62, 20), (14, -60, 100), (-8, -84, 200), (40, -56, 0)):
        s.put('Suitcases', x, y, G, r, 'Hall')
    for t, x, y, r in (('Safe', -36, -42, 0), ('Corpse', -10, -74, 40), ('Toolbox', 26, -42.5, 0), ('Crate', 45, -93, 0), ('Corpse', 36, -60, 120), ('Wardrobe', -46, -94, 90)):
        s.box(t, x, y, G, r)
    # ---- platforms A, B, C and tracks 1 - 5
    A, B_, C = -13, 37, 87
    s.add(rail.canopy('Canopy0', 1, True), rail.canopy('Canopy1', 2), rail.canopy('Canopy2', 5))
    for k, y in enumerate((A, B_, C)):
        for i in range(12):
            x = -154 + i * 28
            s.put('Platform', x, y, 0, 0, 'Plat')
            if x not in (98, 126):
                s.put('Canopy%d' % ((i + k) % 3), x, y, 4.2, 0, 'Plat')
        s.put('RampSteps', -168, y, 0, 0, 'Plat'), s.put('RampSteps', 168, y, 0, 180, 'Plat')
        s.sign('SignPlatform%d' % (k + 1), ['PLATFORM %d' % (k + 1)], 9, 1.8, 'Rust:teal', 'Rust:white')
        for x in (-70, 42):
            for r in (0, 180):
                s.put('SignPlatform%d' % (k + 1), x, y - (.3 if r == 0 else -.3), 12, r, 'Plat')
        for x in (-140, -84, -28, 28, 70):
            s.put('Bench', x, y + (3 if k % 2 else -3), 4.2, 0 if k % 2 else 180, 'Plat')
        for i in range(5):
            s.put('Suitcases', s.U(-150, 90), y + s.U(-5, 5), 4.2, s.U(0, 360), 'Plat')
    for x in (-126, -6, 0, 6, 126):
        s.put('RampSteps', x, A - 11, 0, 90, 'Plat')
    s.put('Footbridge', 100, B_, 0, 0, 'Plat')
    tracks = {4: 0, 20: 0, 54: 0, 70: 0, 104: 0, 128: 1, 146: 1}
    for y, short in tracks.items():
        for i in range(40):
            x = -HALF + 14 + i * 28
            if not short or -230 < x < 350:
                s.put('Track', x, y, 0, 0, 'Rail')
        s.solid += [(x, y, 9) for x in range(-560, 560, 16)]
        s.put('Crossing', 400, y, 0, 0, 'Rail') if not short else None
    for y in (128, 146):
        s.put('TrackEnd', 358, y, .3, 0, 'Rail'), s.put('TrackEnd', -230, y, .3, 180, 'Rail')
    s.solid += [(x, y, 13) for x in range(-180, 181, 20) for y in (A, B_, C)]
    for n, x, y, r in (('PassengerCar', -120, 4, 0), ('PassengerCar', -53, 4, 180), ('PassengerCar', 14, 4, 0), ('DieselEngine', 75, 4, 0), ('PassengerCar', -60, 54, 0), ('PassengerCar', 7, 54, 180), ('SteamEngine', 72, 54, 0), ('PassengerCar', -230, 70, 0), ('PassengerCar', 40, 104, 0), ('PassengerCar', -27, 104, 180), ('PassengerCar', -94, 104, 0),
                       ('WagonBox', 60, 146, 0), ('WagonBox', 109, 146, 180), ('WagonTank', -120, 146, 0), ('WagonTank', -77, 146, 0), ('WagonOpen', 240, 128, 0), ('WagonOpen', 283, 128, 0), ('WagonBox', -180, 128, 0), ('DieselEngine', 260, 20, 180), ('WagonTank', -420, 20, 0)):
        s.put(n, x, y, 0, r, 'Rail')
    for t, x, y, z, r in (('Corpse', -120, 2.2, 5, 90), ('Crate', -84, 2, 5, 0), ('Toolbox', -36, 2.4, 5, 20), ('AmmoBox', 30, 2, 5, 0), ('Corpse', -70, 52, 5, 90), ('Crate', -36, 52.2, 5, 10), ('Toolbox', 26, 52, 5, 0), ('AmmoBox', -230, 68, 5, 0), ('Corpse', 40, 102, 5, 90), ('Wardrobe', -2, 107.4, 5, 0) if 0 else ('Crate', -5, 102, 5, 0), ('Corpse', -90, 102, 5, 80),
                          ('Crate', 60, 146, 5, 10), ('Toolbox', 109, 146, 5, 40), ('Corpse', -40, -14, 4.2, 30), ('Crate', 60, 40, 4.2, 0), ('Corpse', -100, 86, 4.2, 100), ('AmmoBox', 140, 38, 4.2, 0), ('Toolbox', -150, 84, 4.2, 0), ('Corpse', 100, 60, 22, 80)):
        s.box(t, x, y, z, r)
    for x, y, r in ((190, -3, -90), (190, 62, -90), (-190, 12, 90), (-190, 78, 90), (-260, 112, 90), (330, 112, -90)):
        s.put('Signal', x, y, 0, r, 'Rail', 4)
    for x, y in ((220, 12), (-210, 62), (-300, 96), (240, 112), (-240, 138), (330, 62)):
        s.put('SwitchStand', x, y, 0, s.U(0, 360), 'Rail', 4)
    s.put('SignalBox', 250, -34, 0, 0, 'Box'), s.foot.append((236, -44, 264, -20)), s.sign('SignSignalBox', ['SIGNAL BOX 2'], 13, 1.8, 'Rust:teal', 'Rust:white'), s.put('SignSignalBox', 250, -43.9, 12.2, 0, 'Box')
    s.box('Safe', 258, -30, 16, 180), s.box('Toolbox', 240, -30, 16, 0), s.put('Desk', 246, -29, 16.02, 0, 'Box')
    for x, y, r in ((364, -8, -90) if 0 else (364, -10, 0), (436, 116, 180)):
        s.put('CrossingSign', x, y, 0, r, 'Rail', 5)
    # ---- engine shed and goods shed
    F = works.hall(s, -290, 230, 5, 0, 'House3')
    for i in range(8):
        s.put('Track', -HALF + 14 + i * 28 + 90, 230, .06, 0, 'Rail')
    s.solid += [(x, 230, 9) for x in range(-470, -350, 14)] + [(x, 230, 9) for x in range(-228, -200, 14)]
    s.put('SteamEngine', -290, 230, .06, 0, 'House3'), s.put('TrackEnd', -474, 230, .3, 180, 'Rail') if 0 else None
    for n, u, v, r in (('WorkBench', -44, -43, 0), ('WorkBench', 4, -43, 0), ('TurnBench', -20, 32, 0), ('TurnBench', 24, 32, 0), ('Pallets', 46, -30, 10), ('Drums', -48, 30, 0), ('CraneBridge', 26, 0, 0), ('Lockers', 40, 45.6, 0), ('WorkBench', -4, 43, 180)):
        s.put(n, *F(u, v), .06, r, 'House3')
    for t, u, v, r in (('Toolbox', -30, -28, 0), ('Corpse', 20, -24, 60), ('Safe', 55, -44, 0), ('Crate', -52, -38, 0), ('Toolbox', 8, 24, 0), ('AmmoBox', 50, 24, 90)):
        s.box(t, *F(u, v), .06, r)
    s.box('Corpse', -289, 230, 5.4, 90)
    s.sign('SignEngineShed', ['ENGINE SHED'], 18, 2.4, 'Rust:white', 'Rust:dark'), s.put('SignEngineShed', -227.6, 230, 19, 90, 'House3')
    W = works.hall(s, 190, 240, 4, 0, 'House4')
    for i, u in enumerate((-36, -20, 20, 36)):
        for v in (-34, -22, 22, 36):
            s.put(pick(['Pallets', 'Drums'], [.7, .3]), *W(u, v), .06, s.U(-8, 8), 'House4')
    s.put('Forklift', *W(2, 4), .06, 80, 'House4')
    for t, u, v, r in (('Crate', 0, -34, 5), ('Crate', 8, 30, 0), ('AmmoBox', -44, 0, 90), ('Corpse', 12, -8, 30), ('Toolbox', 44, 10, 0), ('Safe', -44, 44, 0)):
        s.box(t, *W(u, v), .06, r)
    s.sign('SignGoods', ['GOODS DEPOT'], 18, 2.4, 'Rust:white', 'Rust:dark'), s.put('SignGoods', 238.4, 240, 19, 90, 'House4')
    for i in range(4):
        s.put('Ramp', 80 + i * 28, 159, 0, 180, 'Rail'), s.solid.append((80 + i * 28, 159, 16))
    s.put('RampSteps', 66, 159, 0, 0, 'Rail'), s.box('Crate', 90, 160, 4.2, 10), s.box('Toolbox', 150, 161, 4.2, 0)
    for x, y, r in ((290, 214, 0), (290, 226, 0), (322, 250, 90)):
        s.put('CargoBox', x, y, 0, r, 'Yard', 13)
    s.box('Crate', 284, 214, .7, 0), s.box('AmmoBox', 322, 244, .7, 0)
    # ---- post office, hotel, bus terminal, railway workers' house
    s.group = 'House5'
    T, m = s.wing('grand', 'RSER', 2, -260, -110, 0, 'House5')
    s.furnish(T, m, 2, 0, lambda k, f, a, h: pick(['office', 'store', 'wait', 'bath'], [.5, .3, .15, .05]), None, .34)
    s.sign('SignPost', ['POST OFFICE'], 18, 1.8, 'Rust:cream', 'Rust:dark'), s.put('SignPost', -237, -148.3, G + 10.8, 0, 'House5')
    s.group = 'House6'
    T, m = s.wing('hospital', 'RSER', 6, -380, -300, 180, 'House6')
    s.furnish(T, m, 6, 180, lambda k, f, a, h: pick(['ward', 'office', 'bath', 'store', 'empty'], [.55, .15, .1, .1, .1]), None, .26)
    s.letters('LettersHotel', 'HOTEL COSMOS', 6, 66, 'Panel:yellow', .5, 5), s.put('LettersHotel', -380, -277, G + 78, 180, 'House6')
    s.group = 'House7'
    T, m = s.wing('works', 'RER', 1, 190, -310, 180, 'House7')
    s.furnish(T, m, 1, 180, lambda k, f, a, h: 'wait' if a < 0 else 'store', None, .5)
    s.sign('SignTerminal', ['BUS TERMINAL'], 18, 1.8, 'Rust:teal', 'Rust:white'), s.put('SignTerminal', 190, -271.7, G + 10.8, 180, 'House7')
    s.group = 'House8'
    T, m = s.wing('barracks', 'RSER', 3, 270, -110, 0, 'House8')
    s.furnish(T, m, 3, 0, lambda k, f, a, h: pick(['ward', 'office', 'store', 'bath', 'empty'], [.45, .2, .15, .1, .1]), None, .3)
    s.sign('SignCrew', ['TRAIN CREW HOUSE'], 20, 1.8, 'Rust:teal', 'Rust:white'), s.put('SignCrew', 293, -148.3, G + 10.8, 0, 'House8')
    # ---- square: the old engine on a stone base
    p = Piece('EnginePlinth')
    p.box('Stone', -32, -7, 0, 32, 7, 2.2, 'z', True), p.box('Stone', -30.5, -5.8, 2.2, 30.5, 5.8, 3, 'z', True)
    for y in (-2.6, 2.6):
        p.box('Rust:steel', -30, y - .2, 3, 30, y + .2, 3.4)
    s.add(p), s.put('EnginePlinth', -170, -130 if 0 else -40, 0, 0, 'Park') if 0 else s.put('EnginePlinth', 60, -148, 0, 0, 'Park'), s.put('SteamEngine', 60, -148, 2.05, 0, 'Park')
    s.put('Fountain', -60, -148, 0, 0, 'Park')
    for x in (-110, -40, 0, 110):
        s.put('YardLamp', x, -112, .5, 0, 'Park', 4)
    for x, y, r in ((-84, -148, 90), (-36, -148, -90), (-60, -124, 0), (100, -110, 180), (-100, -110, 180)):
        s.put('Bench', x, y, .5 if y == -110 else 0, r, 'Park', 5)
    s.canal(-250, -340, 11)
    # ---- streets
    s.lamps(-520, -242, 350, -242, 180), s.lamps(-520, -172, 350, -172, 0), s.lamps(364, 170, 364, 540, 90, 85, 0), s.lamps(436, -540, 436, 540, -90), s.lamps(-520, 380, 350, 380, 0)
    s.middle(-540, -208, 360, -208), s.middle(400, -540, 400, -10), s.middle(400, 120, 400, 540), s.middle(-540, 351, 360, 351), s.zebra(0, -208, 'y'), s.zebra(400, -150, 'x')
    for n, x, y, r in (('CarA', -300, -191, 91), ('CarB', -210, -190, 88), ('Carcass', 200, -205, 30), ('CarC', 300, -190, 90), ('CarA', -100, -168, 0), ('CarB', -88, -168, 2), ('CarC', 104, -168, 181), ('Carcass', 116, -166, 170), ('CarA', 379, -90, 1), ('Carcass', 408, 60, 100), ('CarB', 421, 260, 180), ('CarC', -200, 361, 270), ('Carcass', 60, 350, 60), ('ArmyTruck', 200, 312, 88), ('Ambulance', -8, -126, 92), ('CarB', 270, -252, 90)):
        s.put(n, x, y, 0, r, 'Cars', 10)
    s.put('BusStop', 150, -243, .5, 180, 'Street', 8), s.put('BusStop', -150, -173, .5, 0, 'Street', 8)
    for x, y in ((-90, -243), (90, -243), (-330, -173), (330, -173), (365, 220), (-100, 323), (60, -110)):
        s.put('TrashCan', x, y, .5, s.U(0, 90), 'Street', 3)
    for x, y in ((-20, -243), (210, -173), (365, 300)):
        s.put('Hydrant', x, y, .5, 0, 'Street', 3)
    for x, y in ((-180, -210), (150, -212), (400, -300), (400, 220), (-300, 352), (20, 350), (0, -150)):
        s.put('Manhole', x, y, .02, 0)
    for n, x, y, r in (('Rubble', -190, -60, 20), ('Mound', 320, 60, 0), ('Dumpster', -200, -90, 90), ('Dumpster', 330, -120, 90), ('Drums', -180, 180, 0), ('CoalHeap', -80, 200, 0) if 'CoalHeap' in s.P else ('Mound', -80, 200, 0), ('Pallets', 60, 200, 10), ('Substation', 60, 270, 0), ('Garage', -60, 280, 0), ('Garage', -47.6, 280, 0), ('Drums', -420, 170, 0)):
        s.put(n, x, y, 0, r, 'Yard', 13)
    s.foot.append((-68, 270, -40, 290)), s.box('Toolbox', -60, 283, .05, 0)
    s.add(works.watertower()), s.put('WaterTower', -170, 270, 0, 0, 'Yard', 16)
    s.sign('SignWelcomeStat', ['SECTOR 7', 'TRAIN STATION'], 26, 7, 'Rust:teal', 'Rust:white', 6), s.put('SignWelcomeStat', 345, -155, 0, 90, 'Street', 12)
    s.sign('SignRadiation', ['DANGER', 'RADIATION', 'NO ENTRY'], 7.5, 5.4, 'Rust:yellow', 'Rust:dark', 3.2), s.sign('SignEvac', ['EVACUATION POINT'], 15, 2.6, 'Rust:white', 'Rust:wine', 6.4), s.sign('SignHelipad', ['HELIPAD', 'KEEP CLEAR'], 9, 3.6, 'Rust:white', 'Rust:wine', 5)
    for x, y, r in ((-200, 120, 90), (210, 160, 0), (-210, 200, 90), (20, 220, 0), (-320, -60, 180)):
        s.put('SignRadiation', x, y, 0, r, 'Street', 4)
    for x, y in ((140, 180), (146, 184), (-400, 120), (-140, 180)):
        s.put('BarrelRad', x, y, 0, 0, 'Army', 3)
    # ---- ways out
    s.put('ArmyTruck', 412, 500, 0, 5, 'Army', 16), s.put('SignEvac', 366, 520, .5, 90, 'Army', 8), s.put('Tent', 470, 492, 0, -90, 'Army', 16), s.put('Mast', 480, 462, 0, 0, 'Army', 4)
    for x, y, r in ((452, 470, 90), (452, 481, 88), (460, 456, 10)):
        s.put('Sandbags', x, y, 0, r, 'Army', 6)
    s.put('Helipad', -490, 470, 0, 0, 'Army', 42), s.put('Windsock', -450, 510, 0, 0, 'Army', 4), s.put('SignHelipad', -452, 440, 0, 90, 'Army', 5)
    s.mark('Extractions', 'Truck', 400, 524, 7, 40, 26, 14, 0, Kind='Truck'), s.mark('Extractions', 'Helipad', -490, 470, 9, 56, 56, 18, 0, Kind='Helipad')
    for t, x, y, r in (('AmmoBox', 466, 488, 10), ('Crate', 474, 498, 80), ('AmmoBox', 390, 498, 40), ('Crate', -518, 495, 0), ('AmmoBox', -460, 495, 60), ('Corpse', 300, -212, 100), ('Corpse', -300, 350, 20), ('Corpse', 390, 160, 200)):
        s.box(t, x, y, .62 if x == -518 else 0, r)
    s.spawns(((-535, -400), (-535, -290), (-535, -110), (-535, 160), (-535, 290), (-320, 530), (-120, 530), (100, 530), (290, 530), (535, 330), (535, 190), (535, -60), (535, -220), (535, -400), (300, -530), (40, -530)))
    s.zones((('StationHall', 0, -70, 18, 104, 66, 40, 'Hot'), ('WestWing', -112, -70, 14, 90, 62, 30, ''), ('EastWing', 112, -70, 14, 90, 62, 30, ''), ('Platforms', -40, 37, 12, 270, 130, 30, 'Hot'), ('Footbridge', 110, 37, 20, 60, 130, 36, ''), ('Sidings', 60, 145, 8, 420, 44, 20, ''), ('EngineShed', -290, 230, 20, 130, 100, 44, 'Hot'), ('GoodsDepot', 190, 240, 20, 110, 100, 44, ''),
             ('PostOffice', -260, -110, 14, 120, 64, 32, 'Cold'), ('HotelCosmos', -380, -300, 38, 120, 64, 78, ''), ('BusTerminal', 190, -310, 8, 106, 64, 20, 'Cold'), ('CrewHouse', 270, -110, 20, 120, 64, 44, 'Cold'), ('StationSquare', 0, -150, 10, 260, 70, 26, 'Cold')))
    s.anomalies(((-160, -20, 'Electric'), (200, 80, 'Electric'), (-60, 170, 'Gravity'), (340, 180, 'Thermal'), (-440, -60, 'Chemical'), (-420, 90, ''), (60, -330, 'Gravity'), (480, -120, 'Chemical'), (-20, 430, 'Thermal'), (280, 450, '')))
    s.mutants(((-480, -20, ''), (-460, 260, ''), (-200, 440, ''), (140, 440, ''), (480, 60, ''), (490, -320, ''), (-100, -400, ''), (100, -420, ''), (-170, -140, ''), (0, 240, ''), (320, 0, 'PackHunter'), (-340, 60, 'PackHunter'), (0, 290, 'PackHunter'), (-160, 430, 'Burrower'), (320, -400, 'Burrower'), (10, -80, 'BlindOne', 2), (-310, 210, 'BlindOne', .1)))
    s.scatter(20), s.ring(), s.plants(130, (), .8)
    return s.done()


ground = lambda foot: S.ground(foot)
