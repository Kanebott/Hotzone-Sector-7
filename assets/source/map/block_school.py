"""School No. 7: school with gym, kindergarten, music school, swimming hall, dormitories, stadium and the small amusement park with the Ferris wheel."""
import math
import civic
import town
import works
from blockkit import Site, HALF

S = None
civic.STYLE['kinder'] = dict(civic.STYLE['hospital'], skin=('Panel:pale', 'Panel:cream'), sill='Panel:yellow', cor='Stucco:cream', rooms=('Stucco:cream', 'Stucco:blue', 'Stucco:green'), rf=('Parquet', 'Parquet'))


def build():
    global S
    s = S = Site('Schl', 23, ('Gym', 'Pool', 'Fun', 'Sport'))
    # streets: one along the east side, one through the south, a lane to the park
    s.asphalt += [(372, -HALF, 428, HALF), (-HALF, -320, 372, -264), (-HALF, 40, -300, 72), (-240, -264, -212, -130), (150, -264, 178, 236), (178, 204, 372, 236), (-60, 330, 60, 372)]
    s.walk += [(-HALF, -334, 372, -320), (-HALF, -264, 372, -250), (358, -250, 372, HALF), (428, -HALF, 442, HALF), (-90, -250, -74, -192), (-74, -206, 60, -192), (136, -250, 150, 330), (-300, 86, -286, 330), (-300, 72, -60, 86), (-74, 86, -60, 330), (-300, 316, 136, 330), (60, 86, 74, 190)]
    # ---- the school: long house, glazed passage to the gym
    s.group = 'House1'
    J = {3: (1, 2)}
    T, m = s.wing('school', 'RSERRSR', 3, 0, -110, 0, 'House1', J)
    s.furnish(T, m, 3, 0, lambda k, f, a, h: str(s.rng.choice(['klass', 'lab', 'library', 'office', 'bath', 'store'], p=[.62, .12, .1, .08, .04, .04])), J, .27)
    s.group = 'House2'
    T, m = s.wing('school', 'RSR', 2, 0, -20.5, 90, 'House2', way=(2, 0))
    s.furnish(T, m, 2, 90, lambda k, f, a, h: str(s.rng.choice(['klass', 'lab', 'office'], p=[.6, .3, .1])), None, .3)
    s.add(civic.link('SchoolLink2', 'school', 2)), s.put('SchoolLink2', 0, -71.5, civic.GF, 0, 'Link'), s.foot.append((-6, -84, 6, -59))
    s.add(town.gym()), s.put('Gym', 92, 20, civic.GF, 0, 'Gym') if 0 else s.put('Gym', -110, 0, civic.GF, 0, 'Gym'), s.foot.append((-152, -26, -68, 26))
    s.letters('LettersSchool', 'SCHOOL No. 7', 6, 74, 'Rust:white', .5, 6), s.put('LettersSchool', -32, -134, civic.GF + 43, 0, 'House1')
    for t, x, y, r in (('Toolbox', -140, 18, 20), ('Corpse', -100, 6, 70), ('Crate', -74, -18, 0), ('Wardrobe', -146, -22, 0)):
        s.box(t, x, y, civic.GF, r)
    # ---- kindergarten, music school, dormitory
    s.group = 'House3'
    T, m = s.wing('kinder', 'RSER', 2, -400, -150, 90, 'House3')
    s.furnish(T, m, 2, 90, lambda k, f, a, h: str(s.rng.choice(['nap', 'play', 'office', 'bath'], p=[.42, .42, .08, .08])), None, .36)
    s.sign('SignKinder', ['KINDERGARTEN'], 18, 1.8, 'Rust:cream', 'Panel:red'), s.put('SignKinder', -361.7, -127, civic.GF + 10.8, 90, 'House3')
    s.group = 'House4'
    T, m = s.wing('grand', 'RSER', 2, 270, -130, 0, 'House4')
    s.furnish(T, m, 2, 0, lambda k, f, a, h: str(s.rng.choice(['klass', 'library', 'office', 'store'], p=[.35, .35, .2, .1])), None, .36)
    s.sign('SignMusic', ['MUSIC SCHOOL'], 18, 1.8, 'Rust:cream', 'Rust:dark'), s.put('SignMusic', 293, -168.3, civic.GF + 10.8, 0, 'House4')
    s.group = 'House5'
    T, m = s.wing('hospital', 'RSER', 5, 270, 100, 180, 'House5')
    s.furnish(T, m, 5, 180, lambda k, f, a, h: str(s.rng.choice(['nap', 'ward', 'office', 'bath', 'store', 'empty'], p=[0, .5, .2, .1, .1, .1])), None, .3)
    s.sign('SignDorm', ['TEACHERS HOSTEL'], 20, 1.8, 'Rust:teal', 'Rust:white'), s.put('SignDorm', 247, 138.3, civic.GF + 10.8, 180, 'House5')
    # ---- swimming hall
    s.add(town.pool()), s.put('SwimmingPool', 60, 226, civic.GF, 0, 'Pool'), s.foot.append((11, 196, 109, 256))
    s.letters('LettersPool', 'SWIMMING HALL', 4.4, 60, 'Panel:red', .4), s.put('LettersPool', 74, 195.4, civic.GF + 24.8, 0, 'Pool')
    for t, x, y, z, r in (('Corpse', 90, 224, -7.95, 60), ('Crate', 20, 242, 2, 0), ('MedCabinet', 23, 255, 2, 0), ('Toolbox', 40, 232, -.75, 30) if 0 else ('Toolbox', 26, 204, 2, 30), ('AmmoBox', 84, 233, -7.95, 0)):
        s.box(t, x, y, z, r)
    # ---- stadium in the south-west
    for i in range(5):
        s.put('Stand', -470 + i * 28 + 60, -355, 0, 0, 'Sport'), s.solid.append((-410 + i * 28, -350, 18))
    s.put('Goal', -350, -545 + 9, 0, 180, 'Sport') if 0 else s.put('Goal', -452, -440, 0, 90, 'Sport', 14), s.put('Goal', -248, -440, 0, -90, 'Sport', 14)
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
    s.add(town.ferriswheel()), s.put('FerrisWheel', -200, 260, 0, 0, 'Fun', 38), s.put('BumperCars', -220, 170, 0, 0, 'Fun', 38), s.put('SwingBoats', -110, 230, 0, 90, 'Fun', 16), s.put('TicketBooth', -270, 110, 0, 0, 'Fun', 9)
    s.put('Carousel', -120, 130, 0, 0, 'Fun', 10), s.put('Carousel', -120, 170, 0, 30, 'Fun', 10)
    s.letters('LettersFun', 'AMUSEMENT PARK', 4, 56, 'Panel:yellow', .4)
    arch = town.Piece('FunArch')
    for x in (-22, 22):
        arch.box('Brick:white', x - 1.6, -1.6, 0, x + 1.6, 1.6, 16, 'z', True), arch.box('Stone', x - 2, -2, 16, x + 2, 2, 17)
    works.truss(arch, 0, 0, 0, 0, 0, n=1) if 0 else None
    for z in (13.6, 18.6):
        works.beam(arch, 'Rust:teal', (-30, 0, z), (30, 0, z), .3)
    s.add(arch), s.put('FunArch', -180, 80, 0, 0, 'Fun', 6), s.put('LettersFun', -180, 79.4, 14, 0, 'Fun')
    for t, x, y, z, r in (('Safe', -271, 111.5, .1, 0), ('Corpse', -205, 166, 1, 30), ('Crate', -190, 255, 1, 10), ('Toolbox', -112, 246, 0, 0), ('Corpse', -120, 142, 0, 90), ('Toolbox', -240, 180, 1, 0)):
        s.box(t, x, y, z, r)
    for x, y in ((-290, 79), (-240, 79), (-120, 79), (-67, 130), (-67, 220), (-67, 300), (-293, 150), (-293, 240), (-200, 323), (-40, 323), (60, 323), (67, 100), (67, 160)):
        s.put('YardLamp', x, y, .5, 0, 'Park', 4)
    for x, y, r in ((-260, 93, 0), (-140, 93, 0), (-54, 160, 90), (-54, 250, 90), (-306, 200, -90), (-120, 310, 180), (20, 310, 180), (-20, 60, 0), (40, 60, 0)):
        s.put('Bench', x, y, 0, r + 180, 'Park', 5)
    # ---- playground of the kindergarten, school yard
    for n, x, y, r in (('RocketClimber', -470, -40, 20), ('Swings', -430, -30, 0), ('Sandbox', -330, -40, 10), ('Sandbox', -350, -10, 40), ('TireRow', -310, -90, 90), ('Carousel', -340, -70, 0), ('Pram', -330, -110, 30), ('Swings', -470, 0, 90), ('Mound', -500, -110, 0),
                       ('TireRow', 50, 40, 0), ('Dumpster', 134, -60, 90), ('Dumpster', 320, 20, 0), ('ClothesLine', 230, 30, 0), ('ClothesLine', 260, 44, 10), ('CarpetRack', 210, 60, 90), ('Rubble', 40, 90, 20), ('Garage', 330, -20, -90), ('Garage', 330, -32.4, -90), ('Garage', 330, -44.8, -90)):
        s.put(n, x, y, 0, r, 'Yard', 14 if n in ('RocketClimber', 'Mound') else 10)
    s.foot.append((319, -51.2, 341, -13.6)) if 0 else s.foot.append((320, -51, 340, -13.8))
    s.box('Toolbox', 334, -20, .05, 0), s.box('Crate', 334, -45, .05, 90)
    s.canal(-460, 240, 0) if 0 else s.canal(-20, 440, 9)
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
    s.zones((('SchoolWest', -46, -110, 18, 100, 64, 40, ''), ('SchoolEast', 48, -110, 18, 100, 64, 40, 'Hot'), ('Laboratories', 0, -20, 14, 64, 84, 30, 'Hot'), ('Gym', -110, 0, 12, 90, 58, 26, ''), ('Kindergarten', -400, -150, 14, 64, 120, 32, 'Cold'), ('MusicSchool', 270, -130, 14, 120, 64, 32, 'Cold'), ('Hostel', 270, 100, 32, 120, 64, 66, ''), ('SwimmingHall', 60, 226, 6, 104, 66, 40, 'Hot'),
             ('FerrisWheel', -200, 260, 24, 100, 70, 60, 'Hot'), ('BumperCars', -220, 170, 8, 70, 50, 20, ''), ('Playground', -400, -40, 8, 180, 80, 20, ''), ('Stadium', -350, -430, 8, 240, 140, 20, ''), ('Crossing', 400, -292, 12, 100, 90, 30, 'Cold')))
    s.anomalies(((-180, 120, 'Electric'), (-350, -410, 'Gravity'), (90, 60, 'Chemical'), (-160, -170, 'Thermal'), (210, -200, ''), (-440, 160, 'Gravity'), (400, -30, 'Electric'), (120, 360, 'Chemical'), (-420, -60, 'Thermal'), (-300, 420, '')))
    s.mutants(((-480, 130, ''), (-420, 340, ''), (-340, 460, ''), (480, 100, ''), (490, -250, ''), (250, -420, ''), (0, -420, ''), (20, 130, ''), (240, 300, ''), (-300, -440, 'PackHunter'), (-90, 200, 'PackHunter'), (400, 260, 'PackHunter'), (-400, -480, 'Burrower'), (-430, 60, 'Burrower'), (-60, -10, 'BlindOne', 2), (60, 226, 'BlindOne', -1.2) if 0 else (24, 226, 'BlindOne', 2), (-60, -110, 'BlindOne', 2)))
    s.scatter(20), s.ring(), s.plants(165, ((-180, 200, 90), (-350, -440, 110)))
    return s.done()


ground = lambda foot: S.ground(foot)
