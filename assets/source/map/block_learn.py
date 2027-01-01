"""School No. 7: the yellow school with its clock, science house, music school, sports hall, library, boarding house, nursery, planetarium, swimming hall, stadium, and the amusement park with Ferris wheel and ghost train.
Good loot: safe of the star tower, projector of the planetarium, heart of the hedge maze; ways out by truck, helicopter and canal. No building stands here twice."""
import math
import places_school as ps
import town
import works
import yards
import civic
from arch import place
from blockkit import Site, HALF

S = None


def build():
    global S
    s = S = Site('Schl', 23, ('Gym', 'Pool', 'Fun', 'Sport'))
    # streets: one along the east side, one through the south, a lane to the park
    s.asphalt += [(372, -HALF, 428, HALF), (-HALF, -320, 372, -264), (-HALF, 40, -300, 72), (-240, -264, -212, -130), (150, -264, 178, 236), (178, 204, 372, 236), (-60, 330, 60, 372)]
    s.walk += [(-HALF, -334, 372, -320), (-HALF, -264, 372, -250), (358, -250, 372, HALF), (428, -HALF, 442, HALF), (-90, -250, -74, -192), (-74, -206, 60, -192), (136, -250, 150, 330), (-300, 86, -286, 330), (-300, 72, -60, 86), (-74, 86, -60, 330), (-300, 316, 136, 330), (60, 86, 74, 190)]
    P = lambda b, *a: place(s, b, *a)
    P(ps.MainSchool(), 0, -116), P(ps.ScienceHouse(), 0, 12, 180), P(ps.MusicSchool(), 100, -60, 90), P(ps.SportsHall(), -150, -36), P(ps.Library(), 270, -130), P(ps.BoardingHouse(), 270, 100, 180), P(ps.Nursery(), -400, -150, 90), P(ps.Planetarium(), -430, 190), P(ps.Grandstand(), -350, -352), P(ps.GhostTrain(), -114, 262)
    s.walk += [(-9, -192, 9, -143), (-88, -192, -74, 72), (142, -140, 150, -100), (-9, 60, 9, 72), (-9, 29, 9, 60)]
    # ---- swimming hall
    s.add(town.pool()), s.put('SwimmingPool', 60, 226, civic.GF, 0, 'Pool'), s.foot.append((11, 196, 109, 256))
    s.letters('LettersPool', 'SWIMMING HALL', 4.4, 60, 'Panel:red', .4), s.put('LettersPool', 74, 195.4, civic.GF + 24.8, 0, 'Pool')
    for t, x, y, z, r in (('Corpse', 90, 224, -7.95, 60), ('Crate', 20, 242, 2, 0), ('MedCabinet', 23, 255, 2, 0), ('Toolbox', 26, 204, 2, 30), ('AmmoBox', 84, 233, -7.95, 0)):
        s.box(t, x, y, z, r)
    # ---- stadium in the south-west
    s.put('Goal', -452, -440, 0, 90, 'Sport', 14), s.put('Goal', -248, -440, 0, -90, 'Sport', 14)
    s.solid += [(x, y, 24) for x in range(-440, -240, 34) for y in (-480, -440, -400)]
    for a, b, c, d in ((-450, -490, -250, -489.4), (-450, -390.6, -250, -390), (-450, -490, -449.4, -390), (-250.6, -490, -250, -390), (-350.3, -490, -349.7, -390)):
        n = max(1, int(max(c - a, d - b) // 12))
        for i in range(n):
            x, y = a + (c - a) * (i + .5) / n, b + (d - b) * (i + .5) / n
            s.paint.append((8, (x, y, .17), (0, .5, 0) if c - a > d - b else (.5, 0, 0), (6, 0, 0) if c - a > d - b else (0, 6, 0)))
    for x, y, r in ((-150, -420, 0), (-150, -370, 180), (-90, -420, 0), (-90, -370, 180)):
        s.put('Hoop', x, y, 0, r + 180, 'Sport', 8)
    s.asphalt.append((-172, -430, -68, -360))
    for x, y in ((-470, -500), (-230, -500), (-470, -370), (-230, -372)):
        s.put('Mast', x, y, 0, 0, 'Sport', 5)
    # ---- amusement park
    s.add(town.ferriswheel()), s.put('FerrisWheel', -200, 260, 0, 0, 'Fun', 38), s.put('BumperCars', -220, 170, 0, 0, 'Fun', 38), s.put('SwingBoats', -112, 206, 0, 90, 'Fun', 16), s.put('TicketBooth', -270, 110, 0, 0, 'Fun', 9)
    s.put('Carousel', -120, 120, 0, 0, 'Fun', 10), s.put('Carousel', -120, 158, 0, 30, 'Fun', 10)
    s.letters('LettersFun', 'AMUSEMENT PARK', 4, 56, 'Panel:yellow', .4)
    arch = town.Piece('FunArch')
    for x in (-22, 22):
        arch.box('Brick:white', x - 1.6, -1.6, 0, x + 1.6, 1.6, 16, 'z', True), arch.box('Stone', x - 2, -2, 16, x + 2, 2, 17)
    for z in (13.6, 18.6):
        works.beam(arch, 'Rust:teal', (-30, 0, z), (30, 0, z), .3)
    s.add(arch), s.put('FunArch', -180, 80, 0, 0, 'Fun', 6), s.put('LettersFun', -180, 79.4, 14, 0, 'Fun')
    for t, x, y, z, r in (('Safe', -271, 111.5, .1, 0), ('Corpse', -205, 166, 1, 30), ('Crate', -190, 255, 1, 10), ('Toolbox', -130, 206, 0, 0), ('Corpse', -120, 142, 0, 90), ('Toolbox', -240, 180, 1, 0)):
        s.box(t, x, y, z, r)
    for x, y in ((-290, 79), (-240, 79), (-120, 79), (-67, 130), (-67, 220), (-67, 300), (-293, 150), (-293, 240), (-200, 323), (-40, 323), (60, 323), (67, 100), (67, 160)):
        s.put('YardLamp', x, y, .5, 0, 'Park', 4)
    for x, y, r in ((-260, 93, 0), (-140, 93, 0), (-54, 160, 90), (-54, 250, 90), (-306, 200, -90), (-120, 310, 180), (20, 310, 180), (-20, 60, 0), (40, 60, 0)):
        s.put('Bench', x, y, 0, r + 180, 'Park', 5)
    # ---- playground of the kindergarten, school yard
    for n, x, y, r in (('RocketClimber', -460, -30, 20), ('Swings', -430, -30, 0), ('Sandbox', -330, -40, 10), ('Sandbox', -350, -10, 40), ('TireRow', -310, -90, 90), ('Carousel', -340, -70, 0), ('Pram', -330, -110, 30), ('Swings', -470, 0, 90), ('Mound', -500, -110, 0),
                       ('TireRow', 50, 40, 0), ('Dumpster', 134, -60, 90), ('Dumpster', 320, 20, 0), ('ClothesLine', 230, 30, 0), ('ClothesLine', 260, 44, 10), ('CarpetRack', 210, 60, 90), ('Garage', 330, -20, -90), ('Garage', 330, -32.4, -90), ('Garage', 330, -44.8, -90)):
        s.put(n, x, y, 0, r, 'Yard', 14 if n in ('RocketClimber', 'Mound') else 10)
    s.foot.append((320, -51, 340, -13.8))
    s.box('Toolbox', 334, -20, .05, 0), s.box('Crate', 334, -45, .05, 90)
    yards.maze(s, 250, 420), yards.skatepark(s, 250, -440), yards.orchard(s, -440, 420)
    s.canal(-20, 440, 9)
    # ---- streets
    s.lamps(364, -230, 364, 540, 90), s.lamps(436, -540, 436, 540, -90), s.lamps(-520, -256, 350, -256, 0), s.lamps(-480, -328, 340, -328, 180), s.lamps(142, -230, 142, 300, -90, 90, 0)
    s.middle(400, -540, 400, -330), s.middle(400, -250, 400, 540), s.middle(-540, -292, 360, -292), s.zebra(-82, -292, 'y'), s.zebra(400, -240, 'x')
    for n, x, y, r in (('CarA', -420, -272, 91), ('CarB', 60, -311, 88), ('Carcass', 260, -290, 30), ('CarC', 379, -100, 2), ('CarA', 421, 200, 181), ('Carcass', 408, 330, 140), ('CarB', -226, -190, 1), ('CarC', 158, 60, 0), ('Carcass', 170, 160, 170), ('CarA', 260, 226, 90), ('Ambulance', 300, 214, 91), ('CarB', -20, 356, 88), ('Carcass', -420, 56, 80)):
        s.put(n, x, y, 0, r, 'Cars', 10)
    s.put('BusStop', 40, -254, .5, 180, 'Street', 8)
    for x, y in ((-160, -256), (100, -256), (365, 40), (365, 260), (143, 0), (-40, -199)):
        s.put('TrashCan', x, y, .5, s.U(0, 90), 'Street', 3)
    for x, y in ((-60, -256), (365, 140), (-300, -256)):
        s.put('Hydrant', x, y, .5, 0, 'Street', 3)
    for x, y in ((-200, -292), (200, -290), (400, 60), (400, -420), (164, 100), (0, 350)):
        s.put('Manhole', x, y, .02, 0)
    s.sign('SignWelcomeSchl', ['SECTOR 7', 'SCHOOL No. 7'], 26, 7, 'Rust:teal', 'Rust:white', 6), s.put('SignWelcomeSchl', -120, -240, 0, 0, 'Street', 12)
    s.sign('SignRadiation', ['DANGER', 'RADIATION', 'NO ENTRY'], 7.5, 5.4, 'Rust:yellow', 'Rust:dark', 3.2), s.sign('SignEvac', ['EVACUATION POINT'], 15, 2.6, 'Rust:white', 'Rust:wine', 6.4), s.sign('SignHelipad', ['HELIPAD', 'KEEP CLEAR'], 9, 3.6, 'Rust:white', 'Rust:wine', 5)
    for x, y, r in ((-150, 90, 180), (-20, 190, 90), (120, 190, 0), (-320, -190, 90), (-200, -370, 0)):
        s.put('SignRadiation', x, y, 0, r, 'Street', 4)
    # ---- ways out
    s.put('ArmyTruck', 412, 500, 0, 5, 'Army', 16), s.put('SignEvac', 366, 520, .5, 90, 'Army', 8), s.put('Tent', 470, 492, 0, -90, 'Army', 16), s.put('Mast', 480, 462, 0, 0, 'Army', 4)
    for x, y, r in ((452, 470, 90), (452, 481, 88), (460, 456, 10)):
        s.put('Sandbags', x, y, 0, r, 'Army', 6)
    s.put('Helipad', 500, -480, 0, 0, 'Army', 42), s.put('Windsock', 460, -440, 0, 0, 'Army', 4), s.put('SignHelipad', 462, -505, 0, -90, 'Army', 5)
    s.mark('Extractions', 'Truck', 400, 524, 7, 40, 26, 14, 0, Kind='Truck'), s.mark('Extractions', 'Helipad', 500, -480, 9, 56, 56, 18, 0, Kind='Helipad')
    for t, x, y, r in (('AmmoBox', 466, 488, 10), ('Crate', 474, 498, 80), ('AmmoBox', 390, 498, 40), ('Crate', 528, -455, 0), ('AmmoBox', 470, -455, 60), ('Corpse', 300, -300, 100), ('Corpse', -350, -440, 20), ('Corpse', -130, -395, 60), ('Corpse', 390, 60, 200), ('Toolbox', -330, -28, 0)):
        s.box(t, x, y, .62 if x == 528 else 0, r)
    s.spawns(((-535, -380), (-535, -200), (-535, -60), (-535, 160), (-535, 330), (-400, 530), (-200, 530), (320, 520), (535, 380), (535, 200), (535, 20), (535, -160), (535, -330), (250, -520), (40, -520), (-180, -530)))
    s.zones((('MainSchool', 0, -116, 18, 116, 44, 46, 'Hot'), ('AssemblyHall', 0, -78, 12, 48, 40, 30, 'Hot'), ('ScienceHouse', -6, 10, 18, 104, 36, 44, 'Hot'), ('MusicSchool', 100, -60, 14, 54, 64, 34, ''), ('SportsHall', -150, -36, 12, 56, 80, 30, ''), ('Library', 270, -130, 14, 80, 58, 34, 'Cold'), ('BoardingHouse', 270, 100, 24, 110, 40, 52, ''), ('Nursery', -400, -150, 10, 64, 110, 26, 'Cold'), ('Planetarium', -430, 186, 16, 60, 72, 40, 'Hot'), ('SwimmingHall', 60, 226, 6, 104, 66, 40, 'Hot'),
             ('FerrisWheel', -200, 260, 24, 76, 60, 60, 'Hot'), ('GhostTrain', -114, 262, 10, 56, 46, 30, 'Hot'), ('BumperCars', -220, 170, 8, 70, 50, 20, ''), ('Playground', -400, -40, 8, 180, 80, 20, ''), ('Stadium', -350, -400, 12, 240, 130, 30, ''), ('HedgeMaze', 250, 420, 8, 90, 80, 20, 'Cold'), ('SkatePark', 250, -440, 8, 100, 70, 20, 'Cold'), ('Crossing', 400, -292, 12, 100, 90, 30, 'Cold')))
    s.anomalies(((-180, 120, 'Electric'), (-350, -410, 'Gravity'), (90, 60, 'Chemical'), (-160, -170, 'Thermal'), (210, -200, ''), (-440, 160, 'Gravity'), (400, -30, 'Electric'), (120, 360, 'Chemical'), (-420, -60, 'Thermal'), (-300, 420, '')))
    s.mutants(((-500, 130, ''), (-360, 300, ''), (-340, 470, ''), (480, 100, ''), (490, -250, ''), (160, -400, ''), (0, -420, ''), (40, 110, ''), (170, 330, ''), (-300, -440, 'PackHunter'), (-90, 180, 'PackHunter'), (400, 260, 'PackHunter'), (-400, -480, 'Burrower'), (-400, 100, 'Burrower'), (0, -1, 'BlindOne', .6), (24, 226, 'BlindOne', 2), (0, -70, 'BlindOne', .6), (-150, -28, '', .6), (270, -136, 'BlindOne', .6), (-120, 274, '', .6), (-430, 176, 'BlindOne', .6)))
    s.scatter(20), s.ring(), s.plants(165, ((-180, 200, 90), (-350, -440, 110)))
    return s.done()


ground = lambda foot: S.ground(foot)
