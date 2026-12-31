"""City Hospital: main hospital with the emergency drive-in in the middle, clinic and medical depot on the street, maternity house, ambulance station, closed ward, morgue, quarantine lab, chapel with its graveyard, winter garden, boiler house.
Good loot: ward tower and roof, cold store of the quarantine lab, cage of the depot, belfry; ways out by truck, helicopter and canal. No building stands here twice."""
import math
import places_med as med
import yards
from arch import place
from block_hospital import boilerhouse, chimney, coal
from blockkit import Site, HALF

S = None


def build():
    global S
    s = S = Site('Hosp', 77, ('Boiler',))
    s.asphalt += [(-HALF, -428, HALF, -372), (-428, -372, -372, HALF), (-72, -372, -44, -236), (-150, -240, 58, -212), (-372, -240, -150, -212), (84, -236, 372, -212), (58, -240, 84, 300), (84, 58, 372, 84), (346, 84, 372, 300), (-230, 276, 346, 300), (372, 272, 460, 300), (232, 84, 292, 92), (120, -372, 146, -236)]
    s.walk += [(-HALF, -442, HALF, -428), (-HALF, -372, -428, -358), (-372, -372, -72, -358), (-44, -372, 120, -358), (146, -372, HALF, -358), (-444, -358, -428, HALF), (-372, -358, -356, -240), (-372, -212, -356, HALF), (-186, -212, -174, 60), (-272, 80, -200, 92), (-160, 80, -122, 92), (-186, 112, -174, 276), (84, -106, 296, -94), (-256, -358, -244, -332), (-46, -212, 6, -180), (58, 300, 70, 314), (-196, 300, -164, 306)]
    P = lambda b, *a: place(s, b, *a)
    P(med.MainHospital(), -20, -140), P(med.Clinic(), -250, -310), P(med.MedDepot(), 210, -312), P(med.Maternity(), 320, -120, -90), P(med.AmbulanceStation(), 262, 112), P(med.Asylum(), 236, 340), P(med.Morgue(), 60, 332), P(med.QuarantineLab(), -180, 332), P(med.Chapel(), -302, 86, 90), P(med.WinterGarden(), -90, 86, -90)
    # ---- boiler house
    s.add(boilerhouse(), chimney(), coal())
    s.put('BoilerHouse', 440, 330, 0, 0, 'Boiler'), s.foot.append((408, 308, 472, 352)), s.put('Chimney', 440, 385, 0, 0, 'Boiler', 12), s.put('CoalHeap', 500, 330, 0, 20, 'Boiler', 16)
    s.put('Boiler', 422, 334, .06, 0, 'Boiler'), s.put('Boiler', 458, 334, .06, 0, 'Boiler')
    s.sign('SignBoiler', ['BOILER HOUSE'], 13, 1.8, 'Rust:teal', 'Rust:white'), s.put('SignBoiler', 440, 307.0, 13, 0, 'Boiler')
    for t, x, y, r in (('Toolbox', 440, 344, 20), ('Crate', 413, 345, 0), ('Corpse', 440, 326, 70), ('Toolbox', 468, 318, 90)):
        s.box(t, x, y, .06, r)
    for i in range(3):
        s.put('HeatPipe', 386 - i * 28, 366, 0, 0, 'Boiler')
    # ---- outdoor places
    yards.cemetery(s, -495, 80, 90), yards.camp(s, -490, 270), yards.orchard(s, 480, -120, 90), yards.containers(s, 60, 470), yards.court(s, 470, 120)
    for x, y, r in ((44, -100, 8), (70, -190, 92), (230, 70, 85), (-110, -222, 84), (72, -20, 3), (330, 70, 98)):
        s.put('Ambulance', x, y, 0, r, 'Cars', 13)
    # ---- army field hospital in front of the maternity house
    for x, y, r in ((160, -150, 0), (190, -150, 0), (220, -150, 0), (160, -40, 180), (190, -40, 180), (220, -40, 180)):
        s.put('Tent', x, y, 0, r, 'Army', 15)
        a = math.radians(r)
        for dx, n in ((-5.5, 'WardBed'), (5.5, 'Gurney')):
            s.put(n, x + dx * math.cos(a), y + dx * math.sin(a), .05, r, 'Army')
    for t, x, y, r in (('Crate', 160, -148, 0), ('AmmoBox', 190, -146, 0), ('Corpse', 220, -152, 0), ('Crate', 190, -42, 0), ('Corpse', 160, -38, 180), ('AmmoBox', 250, -150, 80)):
        s.box(t, x, y, 0, r)
    for x, y, r in ((130, -120, 90), (130, -80, 90), (246, -120, 90), (246, -76, 90)):
        s.put('Sandbags', x, y, 0, r, 'Army', 6)
    s.put('Mast', 140, -60, 0, 0, 'Army', 5)
    # ---- park with the fountain
    s.put('Fountain', -180, 86, 0, 0, 'Park', 19)
    for a in range(0, 360, 60):
        x, y = -180 + 24 * math.cos(math.radians(a + 30)), 86 + 24 * math.sin(math.radians(a + 30))
        s.put('Bench', x, y, 0, a + 30 - 90, 'Park', 5)
    for i, x in enumerate(range(-344, -200, 13)):            # hedges make the park a place to hide
        s.put('Hedge', x, 30, 0, 0, 'Park', 6) if i % 4 != 2 else None
    for i, y in enumerate(range(-150, 20, 13)):
        s.put('Hedge', -200, y, 0, 90, 'Park', 6) if i % 5 != 3 else None
        s.put('Hedge', -160, y, 0, 90, 'Park', 6) if i % 5 != 1 else None
    for i, x in enumerate(range(-160, -40, 13)):
        s.put('Hedge', x, 160, 0, 0, 'Park', 6) if i % 4 != 1 else None
    for x, y in ((-193, -40), (-193, 20), (-193, 150), (-193, 220), (-230, 97), (-140, 97), (110, -110), (270, -110)):
        s.put('YardLamp', x, y, 0, 0, 'Park', 4)
    for x, y, r in ((-168, 190, -90), (-230, 74, 180), (-140, 74, 180), (-168, 230, -90)):
        s.put('Bench', x, y, 0, r, 'Park', 5)
    for x, y, r in ((-150, 130, 30), (-120, -10, 100), (200, -92, 0), (-64, -194, 20)):
        s.put('Wheelchair', x, y, 0, r, 'Park')
    for t, x, y, r in (('Mound', -300, 200, 0), ('Swings', -280, -20, 15), ('Sandbox', -250, -40, 5), ('GardenShed', -300, -120, 90), ('GardenBed', -280, -110, 0), ('GardenBed', -272, -110, 0), ('Greenhouse', -260, -160, 90), ('LogPile', -330, 250, 80), ('CargoBox', 130, 180, 10), ('CargoBox', -60, 380, 90), ('Pallets', 120, -290, 0), ('Drums', 150, -330, 0), ('Tent', -110, 250, 90)):
        s.put(t, x, y, 0, r, 'Park', 16 if t in ('Mound', 'Greenhouse', 'Tent') else 9)
    s.canal(-60, 200, 6)
    # ---- streets
    s.lamps(-520, -366, 520, -366, 0), s.lamps(-480, -434, 480, -434, 180), s.lamps(-364, -300, -364, 540, -90), s.lamps(-436, -260, -436, 520, 90)
    s.middle(-530, -400, -440, -400), s.middle(-360, -400, 540, -400), s.middle(-400, -350, -400, 540), s.zebra(-160, -400, 'y'), s.zebra(-400, -352, 'x')
    for n, x, y, r in (('CarA', -300, -380, 91), ('CarB', 110, -421, 86), ('Carcass', 240, -395, 40), ('CarC', 330, -380, 92), ('Carcass', -410, -120, 160), ('CarB', -379, 120, 1), ('CarA', -421, 300, 181), ('CarC', -379, 410, -2), ('CarA', 4, -218, 90), ('CarB', -300, -219, 92), ('Carcass', 160, -224, 70), ('CarC', 356, 200, 3), ('CarA', 150, 77, 88), ('CarB', -40, 292, 92), ('Carcass', 160, 286, 60), ('ArmyTruck', 71, 180, 4), ('CarC', 127, -280, 2)):
        s.put(n, x, y, 0, r, 'Cars', 9)
    s.put('BusStop', 60, -362, .5, 0, 'Street', 8)
    for x, y in ((-200, -363), (40, -363), (180, -363), (-361, -100), (-361, 180), (-80, -200), (30, -200), (-340, -363)):
        s.put('TrashCan', x, y, .5 if y < -300 or x < -300 else 0, s.U(0, 90), 'Street', 3)
    for x, y in ((-120, -361), (300, -361), (-360, 60)):
        s.put('Hydrant', x, y, .5, 0, 'Street', 3)
    for x, y in ((-200, -400), (200, -404), (-400, -200), (-400, 240), (-58, -300), (70, -60)):
        s.put('Manhole', x, y, .02, 0)
    s.put('OpenManhole', 20, -408, 0)
    for x, y, r in ((-330, 290, 90), (20, 356, 0), (100, 356, 0), (400, 262, 0), (160, 262, 0), (-290, -276, 0)):
        s.put('Dumpster', x, y, 0, r, 'Street', 9)
    s.sign('SignWelcomeHosp', ['SECTOR 7', 'CITY HOSPITAL'], 26, 7, 'Rust:teal', 'Rust:white', 6), s.put('SignWelcomeHosp', -100, -350, 0, 0, 'Street', 12)
    s.sign('SignRadiation', ['DANGER', 'RADIATION', 'NO ENTRY'], 7.5, 5.4, 'Rust:yellow', 'Rust:dark', 3.2), s.sign('SignEvac', ['EVACUATION POINT'], 15, 2.6, 'Rust:white', 'Rust:wine', 6.4), s.sign('SignInfect', ['INFECTIOUS WARD', 'NO ENTRY'], 16, 3.2, 'Rust:yellow', 'Rust:dark', 3.4)
    s.put('SignInfect', -205, 270, 0, 0, 'Street', 7)
    for x, y, r in ((-240, 296, 0), (-120, 270, 180), (100, -130, 90), (390, 268, 0), (-150, -345, 0)):
        s.put('SignRadiation', x, y, 0, r, 'Street', 4)
    for x, y, r in ((-236, 318, 90), (-236, 330, 90), (-236, 342, 90), (-124, 318, 90), (-124, 346, 90), (71, -232, 0), (60, -232, 5), (-390, 100, 0), (-402, 101, 4), (340, 288, 90)):
        s.put('Barrier', x, y, 0, r, 'Army')
    # ---- ways out
    s.put('ArmyTruck', 500, -388, 0, 96, 'Army', 16), s.put('SignEvac', 520, -364, 0, 0, 'Army', 8), s.put('Tent', 492, -462, 0, 90, 'Army', 16), s.put('Mast', 466, -470, 0, 0, 'Army', 4)
    for x, y, r in ((470, -440, 0), (481, -440, 4), (459, -448, 80)):
        s.put('Sandbags', x, y, 0, r, 'Army', 6)
    s.sign('SignHelipad', ['HELIPAD', 'KEEP CLEAR'], 9, 3.6, 'Rust:white', 'Rust:wine', 5)
    s.put('Helipad', -500, 470, 0, 0, 'Army', 42), s.put('Windsock', -458, 510, 0, 0, 'Army', 4), s.put('SignHelipad', -458, 440, 0, 90, 'Army', 5)
    s.mark('Extractions', 'Truck', 524, -400, 7, 26, 40, 14, 0, Kind='Truck'), s.mark('Extractions', 'Helipad', -500, 470, 9, 56, 56, 18, 0, Kind='Helipad')
    for t, x, y, r in (('AmmoBox', 488, -455, 10), ('Crate', 494, -468, 80), ('AmmoBox', 511, -379, 40), ('Crate', -528, 440, 0), ('AmmoBox', -470, 505, 60), ('Corpse', -300, -400, 100), ('Corpse', -150, 60, 20), ('Corpse', 60, -205, 60), ('Crate', 130, 200, 0), ('Corpse', -400, 60, 200), ('Toolbox', -300, -117, 90), ('Crate', -108, 249, 0)):
        s.box(t, x, y, .62 if t == 'Crate' and x == -528 else 0, r)
    # ---- markers
    s.spawns(((-535, -330), (-535, -120), (-535, 180), (-535, 360), (-300, 530), (-80, 530), (180, 530), (330, 520), (535, 420), (535, 210), (535, 20), (535, -230), (330, -500), (60, -510), (-240, -510), (-480, -500)))
    s.zones((('EmergencyRoom', 6, -140, 14, 164, 60, 30, ''), ('WardTower', -20, -140, 60, 90, 40, 70, 'Hot'), ('Clinic', -250, -310, 12, 76, 52, 30, 'Cold'), ('MedicalDepot', 210, -312, 12, 84, 56, 28, 'Hot'), ('Maternity', 318, -120, 16, 50, 72, 36, ''), ('AmbulanceStation', 262, 112, 14, 84, 42, 32, 'Cold'), ('ClosedWard', 236, 340, 14, 104, 44, 34, ''),
             ('Morgue', 60, 332, 8, 64, 40, 22, 'Cold'), ('QuarantineLab', -180, 332, 9, 76, 60, 24, 'Hot'), ('Chapel', -302, 86, 24, 80, 40, 56, ''), ('WinterGarden', -90, 86, 12, 72, 44, 28, ''), ('BoilerHouse', 440, 335, 12, 90, 70, 26, ''), ('FieldHospital', 190, -95, 10, 130, 140, 24, ''), ('Graveyard', -495, 80, 8, 90, 110, 20, 'Cold'), ('Crossing', -400, -400, 14, 110, 110, 36, '')))
    s.anomalies(((-240, 0, 'Gravity'), (110, 20, 'Chemical'), (-400, 0, 'Electric'), (250, -224, 'Thermal'), (-40, -400, 'Gravity'), (190, -95, ''), (-90, 400, 'Chemical'), (359, 150, 'Electric'), (-300, 330, 'Thermal'), (400, 200, '')))
    s.mutants(((-460, -60, ''), (-250, 440, ''), (-30, 480, ''), (480, 210, ''), (300, 200, ''), (-110, 20, ''), (-250, -405, ''), (180, -480, ''), (440, -40, 'PackHunter'), (-250, 150, 'PackHunter'), (250, 420, 'PackHunter'), (110, 160, 'Burrower'), (-200, -480, 'Burrower'), (-20, 320, 'BlindOne'), (-320, 380, 'BlindOne'),
               (-18, -156, 'BlindOne', .6), (-40, -141, '', 14.6), (-30, -141.4, 'BlindOne', 50.6), (230, 341, 'BlindOne', .6), (-180, 319, '', .6), (180, -312, '', .6), (-85, 86, '', .6), (290, 120, '', .6)))
    s.scatter(18), s.ring(), s.plants(150, ((-180, 86, 45), (190, -95, 70)))
    return s.done()


ground = lambda foot: S.ground(foot)
