"""Hospital: ward tower with a surgery wing behind a glazed passage, outpatient clinic, maternity house, infectious ward, morgue, boiler house, ambulance yard, park with a fountain."""
import math
import civic
import props
import interior
from blockkit import Site, HALF
from mb import Piece
from facade import block, corrugated, door, ledge, window, frame, U

S = None


def chimney():
    p = Piece('Chimney')
    R = lambda z: 7.2 - 3.2 * z / 130
    p.box('Concrete', -9, -9, 0, 9, 9, 3, 'z', True)
    p.lathe('Brick:white', [(R(z), z) for z in range(3, 131, 8)] + [(R(131) + .5, 131), (R(131) + .5, 133.5), (R(131) - .8, 133.5)], 20)
    for z in range(20, 130, 18):
        p.lathe('Rust:dark', [(R(z) + .02, z), (R(z) + .16, z), (R(z) + .16, z + .5), (R(z) + .02, z + .5)], 20)
    for a, b in ((100, 108), (116, 124)):
        p.lathe('Panel:red', [(R(a) + .05, a), (R(b) + .05, b)], 20)
    for x in (-.8, .8):
        p.tube('Rust:steel', [(x, -R(4) - .9, 4), (x, -R(130) - .9, 130)], .1, 4, False)
    for i in range(60):
        z = 5 + i * 2.1
        p.tube('Rust:steel', [(-.8, -R(z) - .9, z), (.8, -R(z) - .9, z)], .06, 3, False)
    p.solid(-6.5, -6.5, 0, 6.5, 6.5, 60)
    return p


def boilerhouse():
    """brick hall 64 x 44, 22 high, gate at -y, saw-tooth of roof lights"""
    p, B = Piece('BoilerHouse'), 'Brick:white'
    import numpy as np
    rng = np.random.default_rng(8)
    ops = [(-29 + i * 13 if i < 2 else -29 + i * 13 + 6, (-29 + i * 13 if i < 2 else -29 + i * 13 + 6) + 9, 9, 18) for i in range(4)]
    gate = (-5.5, 5.5, 0, 12)
    for rot, o in ((0, [ops[0], gate, ops[3]]), (180, [(-27, -16, 9, 18), (-6, 5, 9, 18), (15, 26, 9, 18)])):
        with p.at(rot=rot):
            p.wall('x', -21.5, 1, -32, 32, 0, 22, o, B, 'Stucco:white', 'Concrete')
            for a, b, c, d in o:
                if c:
                    with p.at((a + b) / 2, -21.5, c):       # factory window: steel bars, small panes
                        frame(p, 'Rust:steel', a - (a + b) / 2, 0, b - (a + b) / 2, d - c, -.1, .15, .25)
                        w = (b - a) / 2
                        for i in range(1, 5):
                            p.box('Rust:steel', -w, -.06, (d - c) * i / 5 - .07, w, .08, (d - c) * i / 5 + .07, 'xX')
                        for i in range(1, 6):
                            x = -w + 2 * w * i / 6
                            p.box('Rust:steel', x - .06, -.06, 0, x + .06, .08, d - c, 'zZ')
                        for i in range(6):
                            for j in range(5):
                                if rng.random() < .62:
                                    x0, z0 = -w + 2 * w * i / 6, (d - c) * j / 5
                                    p.poly('Glass', [(x0, 0, z0), (x0 + w / 3, 0, z0), (x0 + w / 3, 0, z0 + (d - c) / 5), (x0, 0, z0 + (d - c) / 5)], (0, -1, 0))
                    block(p, 'Stone', a - .6, b + .6, c - .9, c, -22, -22.8, .12, U(rng)), block(p, 'Stone', a - .6, b + .6, d, d + 1.2, -22, -22.5, .1, U(rng))
    for s in (-1, 1):
        p.wall('y', s * 31.5, 1, -21, 21, 0, 22, (), *((B, 'Stucco:white') if s < 0 else ('Stucco:white', B)))
    for r, w in ((0, 32), (90, 22), (180, 32), (270, 22)):
        with p.at(rot=r):
            y = -22 if w == 32 else -32
            n = 5 if w == 32 else 4
            for i in range(n + 1):
                x = -w + 2 * w * i / n
                if abs(x) > 6 or r:
                    block(p, B, max(x - 1, -w - .6), min(x + 1, w + .6), 0, 22, y, y - .7, .06, (0, 1), skip='bt')
            ledge(p, 'Stone', -w - .6, w + .6, [(.3, -.4), (.9, 0), (1.3, .6), (1.3, 1.5), (.2, 1.8)], y, 21.6, U(rng)), ledge(p, 'Concrete', -w, w, [(.8, 0), (.9, 1.6), (.2, 2)], y, 0) if not (r == 0) else [ledge(p, 'Concrete', a, b, [(.8, 0), (.9, 1.6), (.2, 2)], y, 0) for a, b in ((-w, -6), (6, w))]
    p.rect('Concrete', -31, -21, 31, 21, .06), p.solid(-32, -22, -1, 32, 22, .06), p.rect('Stucco:white', -31, -21, 31, 21, 22, -1), p.solid(-32, -22, 22, 32, 22, 23), p.rect('Felt', -32, -22, 32, 22, 23.05)
    for y in (-10, 6):
        with p.at(0, y, 23):
            for s in (-1, 1):
                p.poly('Rust:steel', [(-24, s * 4, 0), (24, s * 4, 0), (24, 0, 4.2), (-24, 0, 4.2)], (0, s, 1)), p.poly('Rust:steel', [(s * 24, -4, 0), (s * 24, 4, 0), (s * 24, 0, 4.2)], (s, 0, 0))
                for i in range(12):
                    if rng.random() < .8:
                        a = -23 + i * 3.9
                        p.poly('Glass', [(a, s * 3.7, .37), (a + 3.4, s * 3.7, .37), (a + 3.4, s * .4, 3.85), (a, s * .4, 3.85)], (0, s, 1))
    for x in (-10, 10):
        for y in (-20, 20):
            p.box('Concrete', x - .7, y - .7, 0, x + .7, y + .7, 22, 'zZ', True)
        p.box('Rust:steel', x - .5, -21, 20.2, x + .5, 21, 22, 'yYZ')
    for s, a in ((-1, 112), (1, 74)):
        with p.at(s * 5.5, -22, 0, -a if s > 0 else a - 0):
            x0, x1 = (-5.4, 0) if s > 0 else (0, 5.4)
            p.box('Rust:teal', x0, -.15, .2, x1, .15, 11.8)
            for z in (.6, 5.8, 11):
                p.box('Rust:dark', x0, -.25, z, x1, .25, z + .35)
    for i in range(6):
        p.decal((3, 9, 14)[i % 3], (rng.uniform(-25, 25), rng.uniform(-18, 18), .1), (4, 0, 0), (0, 4, 0))
    for x in (-24, 24):
        p.box('Rust:steel', x - .3, -.3, 17, x + .3, .3, 22), p.box('Glow', x - 1, -1, 16.8, x + 1, 1, 17, 'Z')
    return p


def coal():
    p = Piece('CoalHeap')
    import numpy as np
    rng = np.random.default_rng(2)
    n, R = 14, [(13, 0), (10, 2.6), (6.4, 5), (2.5, 6.6)]
    V = [[(r * (1 + .16 * rng.uniform(-1, 1)) * math.cos(2 * math.pi * i / n), r * .8 * (1 + .16 * rng.uniform(-1, 1)) * math.sin(2 * math.pi * i / n), z + rng.uniform(-.3, .3) * (z > 0)) for i in range(n)] for r, z in R]
    for a, b in zip(V, V[1:]):
        for i in range(n):
            j = (i + 1) % n
            p.poly('Stucco:dark', [a[i], a[j], b[j]], (a[i][0], a[i][1], 8)), p.poly('Stucco:dark', [a[i], b[j], b[i]], (a[i][0], a[i][1], 8))
    for i in range(n):
        p.poly('Stucco:dark', [V[-1][i], V[-1][(i + 1) % n], (0, 0, 7)], (0, 0, 1))
    p.solid(-9, -7, 0, 9, 7, 3), p.solid(-5, -4, 3, 5, 4, 6)
    return p


def build():
    global S
    s = S = Site('Hosp', 77, ('Boiler', 'Ambulances', 'Link'))
    s.asphalt += [(-HALF, -428, HALF, -372), (-428, -372, -372, HALF), (-72, -372, -44, -236), (-150, -240, 40, -200), (-372, -240, -150, -212), (40, -236, 372, -212), (58, -212, 84, 84), (24, -76, 58, 12), (84, 58, 372, 84), (346, 84, 372, 300), (180, 84, 346, 130)]
    s.walk += [(-HALF, -442, HALF, -428), (-HALF, -372, -428, -358), (-372, -372, -72, -358), (-44, -372, HALF, -358), (-444, -358, -428, HALF), (-372, -358, -356, -240), (-372, -212, -356, HALF), (-190, -64, -178, 60), (-356, 84, -196, 96), (-164, 84, -74, 96), (-186, 112, -174, 262), (280, -106, 296, -94), (84, -106, 270, -94), (-268, -358, -252, -342)]
    # ---- ward tower and surgery behind it
    s.group = 'House1'
    J = {3: (1, 3)}
    T, m = s.wing('hospital', 'RSERRSR', 7, -20, -150, 0, 'House1', J)
    s.furnish(T, m, 7, 0, lambda k, f, a, h: (['wait', 'office', 'exam', 'store'][int(s.rng.integers(4))] if f == 0 else str(s.rng.choice(['ward', 'office', 'bath', 'exam', 'empty'], p=[.62, .1, .1, .1, .08]))), J, .2)
    s.group = 'House2'
    T, m = s.wing('hospital', 'RSEO', 3, -20, -44.5, 90, 'House2', way=(3, 0))
    s.furnish(T, m, 3, 90, lambda k, f, a, h: str(s.rng.choice(['surgery', 'exam', 'store', 'office'], p=[.5, .25, .15, .1])), None, .35)
    s.add(civic.link('HospitalLink3', 'hospital', 3))
    s.put('HospitalLink3', -20, -111.5, civic.GF, 0, 'Link'), s.foot.append((-26, -124, -14, -99))
    s.letters('LettersHospital', 'HOSPITAL', 7, 90, 'Rust:white', .6)
    s.put('LettersHospital', -52, -177.6, civic.GF + 84 + 4, 0, 'House1')
    s.sign('SignEmergency', ['EMERGENCY'], 15, 2.2, 'Rust:white', 'Panel:red')
    s.put('SignEmergency', 18.2, -37.5, civic.GF + 8.5 + 2.2, 90, 'House2')
    for i, (x, y) in enumerate(((-9, -14), (0, -14), (9, -14))):   # operating theatre hall in the last module of the surgery wing
        for f in range(3):
            a, b = T(39 + x, y)
            if f and i != 1:
                s.put('OpTable' if f == 1 else 'WardBed', a, b, civic.GF + 12 * f, 90, 'House2'), s.put('IVStand', *T(39 + x + 3, y + 3), civic.GF + 12 * f, 0, 'House2')
            elif not f:
                s.put('Gurney', a, b, civic.GF, 90 + s.U(-20, 20), 'House2')
    for f, t in enumerate(('MedCabinet', 'Safe', 'MedCabinet')):
        s.box(t, *T(39 - (15.6 if t == 'MedCabinet' else 13), 16), civic.GF + 12 * f, 180)
    # ---- outpatient clinic, maternity, infectious ward, morgue
    s.group = 'House3'
    T, m = s.wing('school', 'RSER', 3, -250, -306, 0, 'House3')
    s.furnish(T, m, 3, 0, lambda k, f, a, h: str(s.rng.choice(['exam', 'office', 'wait', 'bath', 'store'], p=[.4, .25, .15, .1, .1])), None, .3)
    s.sign('SignClinic', ['OUTPATIENT CLINIC'], 20, 1.8, 'Rust:teal', 'Rust:white')
    s.put('SignClinic', -227, -344.3, civic.GF + 10.8, 0, 'House3')
    s.group = 'House4'
    T, m = s.wing('grand', 'RSERSR', 4, 330, -100, -90, 'House4')
    s.furnish(T, m, 4, -90, lambda k, f, a, h: str(s.rng.choice(['ward', 'office', 'bath', 'exam', 'store'], p=[.5, .15, .12, .13, .1])), None, .28)
    s.sign('SignMaternity', ['MATERNITY HOUSE'], 20, 1.8, 'Rust:cream', 'Rust:dark')
    s.put('SignMaternity', 330 - 38.3, -84, civic.GF + 10.8, -90, 'House4')
    s.group = 'House5'
    T, m = s.wing('barracks', 'RSER', 2, -180, 330, 0, 'House5')
    s.furnish(T, m, 2, 0, lambda k, f, a, h: str(s.rng.choice(['ward', 'empty', 'bath', 'store'], p=[.6, .15, .1, .15])), None, .42)
    s.sign('SignInfect', ['INFECTIOUS WARD', 'NO ENTRY'], 16, 3.2, 'Rust:yellow', 'Rust:dark', 3.4)
    s.group = 'House6'
    T, m = s.wing('works', 'ER', 1, 90, 330, 0, 'House6')
    s.furnish(T, m, 1, 0, lambda k, f, a, h: 'store' if h < 0 else 'exam', None, .8)
    s.sign('SignMorgue', ['MORGUE'], 9, 1.8)
    s.put('SignMorgue', 74, 291.7, civic.GF + 10.8, 0, 'House6')
    # ---- boiler house
    s.add(boilerhouse(), chimney(), coal())
    s.put('BoilerHouse', 440, 330, 0, 0, 'Boiler'), s.foot.append((407, 307, 473, 353)), s.put('Chimney', 440, 385, 0, 0, 'Boiler', 12), s.put('CoalHeap', 500, 330, 0, 20, 'Boiler', 16)
    s.put('Boiler', 422, 334, .06, 0, 'Boiler'), s.put('Boiler', 458, 334, .06, 0, 'Boiler')
    s.sign('SignBoiler', ['BOILER HOUSE'], 13, 1.8, 'Rust:teal', 'Rust:white'), s.put('SignBoiler', 440, 307.0, 13, 0, 'Boiler')
    s.asphalt.append((372, 272, 460, 300))
    for t, x, y, r in (('Toolbox', 440, 344, 20), ('Crate', 413, 345, 0), ('Corpse', 440, 326, 70), ('Toolbox', 468, 318, 90)):
        s.box(t, x, y, .06, r)
    for i in range(5):
        s.put('HeatPipe', 400 - 14 - i * 28, 360, 0, 0, 'Boiler')
    # ---- ambulance yard
    for i in range(11):
        s.put('Garage', 196 + i * 12.4, 142, 0, 0, 'Ambulances')
        if i % 3 != 1:
            s.put('GarageDoor', 196 + i * 12.4, 142, 0, 0, 'Ambulances')
    s.foot.append((190, 132, 326, 152))
    s.sign('SignAmbulance', ['AMBULANCES'], 14, 2, 'Rust:white', 'Rust:teal'), s.put('SignAmbulance', 258, 130.9, 9.9, 0, 'Ambulances')
    for x, y, r in ((210, 112, 176), (238, 108, 172), (300, 104, 90), (44, -52, 8), (-110, -222, 84), (72, -150, 3)):
        s.put('Ambulance', x, y, 0, r, 'Cars', 13)
    for t, x, y, r in (('Toolbox', 209, 140, 10), ('Crate', 246, 143, 0), ('MedCabinet', 283, 151.3, 0), ('Toolbox', 320.5, 141, 80)):
        s.box(t, x, y, .05 if t != 'MedCabinet' else 0, r)
    # ---- army field hospital in front of the maternity house
    for x, y, r in ((160, -150, 0), (190, -150, 0), (220, -150, 0), (160, -40, 180), (190, -40, 180), (220, -40, 180)):
        s.put('Tent', x, y, 0, r, 'Army', 15)
        a = math.radians(r)
        for dx, n in ((-5.5, 'WardBed'), (5.5, 'Gurney')):
            s.put(n, x + dx * math.cos(a), y + dx * math.sin(a), .05, r, 'Army')
    for t, x, y, r in (('MedCabinet', 0, 0, 0), ('Crate', 160, -148, 0), ('AmmoBox', 190, -146, 0), ('Corpse', 220, -152, 0), ('Crate', 190, -42, 0), ('Corpse', 160, -38, 180), ('AmmoBox', 250, -150, 80)):
        s.box(t, x, y, 0, r) if t != 'MedCabinet' else None
    for x, y, r in ((130, -120, 90), (130, -80, 90), (246, -120, 90), (246, -76, 90)):
        s.put('Sandbags', x, y, 0, r, 'Army', 6)
    s.put('Mast', 140, -60, 0, 0, 'Army', 5)
    # ---- park with the fountain
    s.put('Fountain', -180, 86, 0, 0, 'Park', 19)
    for a in range(0, 360, 60):
        x, y = -180 + 24 * math.cos(math.radians(a + 30)), 86 + 24 * math.sin(math.radians(a + 30))
        s.put('Bench', x, y, 0, a + 30 - 90 , 'Park', 5)
    for x, y in ((-198, -40), (-198, 20), (-196, 150), (-196, 220), (-260, 101), (-320, 101), (-110, 101), (110, -110), (240, -110)):
        s.put('YardLamp', x, y, 0, 0, 'Park', 4)
    for x, y, r in ((-172, -20, -90), (-172, 40, -90), (-168, 190, -90), (-280, 80, 0), (-230, 80, 0), (-100, 80, 0)):
        s.put('Bench', x, y, 0, r + 180 if r else 180, 'Park', 5)
    for x, y, r in ((-150, 130, 30), (-120, -10, 100), (200, -92, 0), (-64, -194, 20)):
        s.put('Wheelchair', x, y, 0, r, 'Park')
    s.put('Mound', -280, 180, 0, 0, 'Park', 16), s.put('Swings', -300, 20, 0, 15, 'Park', 10), s.put('Sandbox', -270, 0, 0, 5, 'Park', 9)
    s.canal(-60, 200, 6)
    # ---- streets
    s.lamps(-520, -366, 520, -366, 0), s.lamps(-480, -434, 480, -434, 180), s.lamps(-364, -300, -364, 540, -90), s.lamps(-436, -260, -436, 520, 90)
    s.middle(-530, -400, -440, -400), s.middle(-360, -400, 540, -400), s.middle(-400, -350, -400, 540), s.zebra(-160, -400, 'y'), s.zebra(-400, -352, 'x')
    for n, x, y, r in (('CarA', -300, -380, 91), ('CarB', 110, -421, 86), ('Carcass', 240, -395, 40), ('CarC', 330, -380, 92), ('Carcass', -410, -120, 160), ('CarB', -379, 120, 1), ('CarA', -421, 300, 181), ('CarC', -379, 410, -2), ('CarA', 4, -206, 90), ('CarB', -128, -207, 92), ('Carcass', 160, -224, 70), ('CarC', 356, 200, 3), ('CarA', 280, 70, 88)):
        s.put(n, x, y, 0, r, 'Cars', 9)
    s.put('BusStop', 60, -362, .5, 0, 'Street', 8)
    for x, y in ((-200, -363), (40, -363), (180, -363), (-361, -100), (-361, 180), (-80, -196), (30, -196), (-340, -363)):
        s.put('TrashCan', x, y, .5 if y < -300 or x < -300 else 0, s.U(0, 90), 'Street', 3)
    for x, y in ((-120, -361), (300, -361), (-360, 60)):
        s.put('Hydrant', x, y, .5, 0, 'Street', 3)
    for x, y in ((-200, -400), (200, -404), (-400, -200), (-400, 240), (-58, -300), (70, -60)):
        s.put('Manhole', x, y, .02, 0)
    s.put('OpenManhole', 20, -408, 0)
    for x, y, r in ((-330, 270, 90), (60, 368, 0), (74, 368, 0), (400, 262, 0)):
        s.put('Dumpster', x, y, 0, r, 'Street', 9)
    s.put('Substation', 150, 230 + 160, 0, 180, 'Boiler', 20) if 0 else None
    s.sign('SignWelcomeHosp', ['SECTOR 7', 'CITY HOSPITAL'], 26, 7, 'Rust:teal', 'Rust:white', 6), s.put('SignWelcomeHosp', -90, -350, 0, 0, 'Street', 12)
    s.sign('SignRadiation', ['DANGER', 'RADIATION', 'NO ENTRY'], 7.5, 5.4, 'Rust:yellow', 'Rust:dark', 3.2), s.sign('SignEvac', ['EVACUATION POINT'], 15, 2.6, 'Rust:white', 'Rust:wine', 6.4)
    s.put('SignInfect', -196, 288, 0, 0, 'Street', 7)
    for x, y, r in ((-240, 290, 0), (-60, 284, 180), (100, -130, 90), (390, 268, 0), (-150, -345, 0)):
        s.put('SignRadiation', x, y, 0, r, 'Street', 4)
    # ---- ways out
    s.put('ArmyTruck', 500, -388, 0, 96, 'Army', 16), s.put('SignEvac', 520, -364, 0, 0, 'Army', 8), s.put('Tent', 492, -462, 0, 90, 'Army', 16), s.put('Mast', 466, -470, 0, 0, 'Army', 4)
    for x, y, r in ((470, -440, 0), (481, -440, 4), (459, -448, 80)):
        s.put('Sandbags', x, y, 0, r, 'Army', 6)
    s.sign('SignHelipad', ['HELIPAD', 'KEEP CLEAR'], 9, 3.6, 'Rust:white', 'Rust:wine', 5)
    s.put('Helipad', -500, 470, 0, 0, 'Army', 42), s.put('Windsock', -458, 510, 0, 0, 'Army', 4), s.put('SignHelipad', -458, 440, 0, 90, 'Army', 5)
    s.mark('Extractions', 'Truck', 524, -400, 7, 26, 40, 14, 0, Kind='Truck'), s.mark('Extractions', 'Helipad', -500, 470, 9, 56, 56, 18, 0, Kind='Helipad')
    for t, x, y, r in (('AmmoBox', 488, -455, 10), ('Crate', 494, -468, 80), ('AmmoBox', 511, -379, 40), ('Crate', -528, 440, 0), ('AmmoBox', -470, 505, 60), ('Corpse', -300, -400, 100), ('Corpse', -150, 60, 20), ('Corpse', 30, -190, 60), ('Crate', 100, 372, 0), ('Corpse', -400, 60, 200)):
        s.box(t, x, y, .62 if t == 'Crate' and x == -528 else 0, r)
    # ---- markers
    s.spawns(((-535, -330), (-535, -120), (-535, 120), (-535, 300), (-300, 530), (-80, 530), (180, 530), (330, 520), (535, 420), (535, 180), (535, 0), (535, -180), (330, -500), (60, -510), (-240, -510), (-480, -500)))
    s.zones((('WardLow', -20, -150, 20, 200, 64, 44, ''), ('WardHigh', -20, -150, 66, 200, 64, 48, 'Hot'), ('Surgery', -20, -42, 20, 64, 124, 44, 'Hot'), ('Clinic', -250, -306, 20, 120, 64, 44, 'Cold'), ('Maternity', 330, -100, 26, 64, 168, 56, ''), ('Infectious', -180, 330, 14, 120, 64, 32, 'Hot'), ('Morgue', 90, 330, 8, 74, 64, 20, 'Hot'),
             ('BoilerHouse', 440, 335, 12, 90, 70, 26, ''), ('AmbulanceYard', 260, 115, 8, 160, 80, 20, 'Cold'), ('FieldHospital', 190, -95, 10, 130, 140, 24, ''), ('Fountain', -180, 86, 10, 90, 90, 24, ''), ('Crossing', -400, -400, 14, 110, 110, 36, '')))
    s.anomalies(((-240, 40, 'Gravity'), (110, 20, 'Chemical'), (-400, 0, 'Electric'), (250, -224, 'Thermal'), (-40, -400, 'Gravity'), (190, -95, ''), (-100, 380, 'Chemical'), (359, 150, 'Electric'), (-300, 240, 'Thermal'), (400, 200, '')))
    s.mutants(((-460, 60, ''), (-480, 250, ''), (-250, 440, ''), (0, 440, ''), (480, 100, ''), (270, 220, ''), (-110, 30, ''), (-250, -405, ''), (180, -480, ''), (440, -100, 'PackHunter'), (-250, 130, 'PackHunter'), (250, 400, 'PackHunter'), (130, 160, 'Burrower'), (-200, -480, 'Burrower'), (-20, 300, 'Blinder'), (-320, 380, 'Blinder'), (-20, -150, 'Blinder', 2)))
    s.scatter(18), s.ring(), s.plants(165, ((-180, 86, 45), (190, -95, 70)))
    return s.done()


ground = lambda foot: S.ground(foot)
