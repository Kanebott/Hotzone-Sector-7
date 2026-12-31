"""Residential Block North: an estate round a big yard. The Last Drop (pub), post office, laundromat and grocery on the main street, bathhouse, kindergarten, heating plant with its chimney,
one panel house with a torn corner, a nine storey tower, a building site with a crane, the old farm, a villa and a family house. No building stands here twice.
Good loot: tower roof, villa panic room, deep end of the pool, crane deck; ways out by truck, helicopter and canal."""
import math
import homes
import places_homes as home
import yards
from arch import place
from block_north import signs, topslab
from blockkit import Site, HALF

S = None


def build():
    global S
    s = S = Site('North', 86, ('Shop', 'Garages'))
    s.asphalt += [(-HALF, -428, HALF, -372), (372, -372, 428, HALF), (-358, -290, -334, 470), (-334, 160, 372, 184), (232, -266, 256, 160), (-334, -290, 372, -266), (-144, -372, -120, -290), (-500, 330, -358, 384), (428, 470, 480, 500), (-334, 446, 372, 470), (130, 184, 154, 446)]
    s.walk += [(-HALF, -442, HALF, -428), (-HALF, -372, -144, -356), (-120, -372, 372, -356), (356, -356, 372, HALF), (428, -372, 442, HALF), (60, -356, 200, -290), (-270, 0, -74, 12), (-90, 12, -78, 160), (-125, -140, -82, -126), (-139, -266, -125, 0), (-74, -14, 128, -2), (90, -240, 118, -14), (-260, 184, -60, 200), (30, 184, 130, 210), (256, -110, 270, -10)]
    s.add(*signs()), s.add(topslab())
    P = lambda b, *a: place(s, b, *a)
    # ---- main street
    P(home.Laundry(), -290, -326), P(home.PostOffice(), -198, -326), P(home.Pub(), -60, -326)
    s.put('Shop', 130, -318, .5, 0, 'Shop'), s.put('SignGrocery', 130, -338.3, 16.3, 0, 'Shop'), s.foot.append((98, -336, 162, -300))
    # ---- round the yard
    P(home.HeatPlant(), -440, -190, 90), P(home.Kindergarten(), -230, 74), P(home.Cinema(), 170, -190, 90), P(home.Tenement(), -210, -190), P(home.Bathhouse(), 306, -60, -90), P(home.Tower(), 80, 238), P(home.BuildingSite(), 245, 240)
    n = len(s.puts)
    s.house(4, 'panel', -200, 230, 0, [5, 5, 3])
    B, H, x4 = homes.BASE, homes.H, -88                      # collapsed corner: open third storey, torn plates, rubble
    s.puts[n:] = [q for q in s.puts[n:] if not (q[0].startswith('PanelRoof') and abs(q[1] - x4) < 1)]
    s.put('TopSlab', x4, 230, B + H * 3, 0, 'House4')
    for z in (1, 2):
        s.put('BrokenSlab', x4 - 28, 230, B + H * (3 + z), 0, 'House4')
    for x, y, z, r in ((-14, 6, B + H * 3 - .4, 0), (12, -4, B + H * 3 - .4, 60), (4, 14, B + H * 3 - .4, 130), (40, 0, 0, 0), (38, 22, 0, 70), (44, -20, 0, 120)):
        s.put('Rubble', x4 + x, 230 + y, z, r, 'House4', 10 if z == 0 else None)
    # ---- farm, villa, family house
    P(home.Farmhouse(), -20, 400), P(home.Villa(), 505, -130, -90), P(home.FamilyHouse(), -390, -500, 180)
    for i in range(9):
        s.put('Garage', -484 + i * 12.4, 402, 0, 0, 'Garages'), s.put('GarageDoor', -484 + i * 12.4, 402, 0, 0, 'Garages') if i % 3 else None
    s.foot.append((-490, 392, -378, 412)), s.put('SignGarages', -372, 392, 0, 0)
    s.put('Substation', 190, 120, 0, 180, 'Shop', 16)
    s.canal(-88, -200, 8)
    # ---- outdoor places
    yards.gardens(s, -470, 60, 90, 3), yards.orchard(s, 250, 372, 0, 84, 84), yards.court(s, 200, 20, 90), yards.crash(s, 502, 120, 90), yards.containers(s, 60, -502), yards.gardens(s, -20, -130, 0, 2)
    yards.scrapyard(s, -200, 508, 180, 96, 72)
    # ---- streets
    for i, x in enumerate(range(-520, 330, 85)):
        s.put('Lamp' if i % 4 != 2 else 'PowerPole', x, -366, .5, 0 if i % 4 != 2 else 90, 'Street', 4), s.put('Lamp' if i % 2 == 0 else 'PowerPole', x + 40, -435, .5, 180 if i % 2 == 0 else 90, 'Street', 4)
    for i, y in enumerate(range(-300, 540, 85)):
        s.put('Lamp' if i % 3 != 1 else 'PowerPole', 366, y, .5, 90 if i % 3 != 1 else 0, 'Street', 4), s.put('Lamp', 434, y + 40, .5, -90, 'Street', 4) if i % 2 and y < 460 else None
    s.middle(-540, -400, 350, -400), s.middle(400, -340, 400, 540), s.zebra(60, -400, 'y'), s.zebra(400, -352, 'x')
    for t, x, y, r in (('CarA', -430, -379, 88), ('CarB', -232, -380, -91), ('Carcass', -30, -414, 60), ('CarC', 40, -379, 92), ('CarB', 235, -421, 84), ('Carcass', 300, -392, 20), ('CarA', 379, -120, 2), ('CarC', 421, 90, 178), ('Carcass', 404, 250, 130), ('CarB', 379, 330, -3), ('CarA', -346, -120, 1), ('Carcass', -345, 60, -8), ('CarB', 245, -200, 182),
                       ('CarC', 30, 172, 90), ('Carcass', -420, 356, 70), ('CarB', -386, 350, 15), ('CarA', 60, -278, 88), ('Carcass', 142, 330, 5), ('CarC', -150, 458, 92), ('Carcass', 300, 458, 70), ('ArmyTruck', -346, 260, 4)):
        s.put(t, x, y, 0, r, 'Cars', 10)
    s.put('BusStop', 10, -363, .5, 0, 'Street', 8), s.put('SignBus', 10, -366.4, 8.7, 0, 'Street')
    for x, y, r in ((-330, -362, 180), (-120, -362, 180), (90, -345, 180), (180, -345, 180), (362, 60, 90), (362, 260, 90), (70, 192, 0), (-170, 192, 0)):
        s.put('TrashCan', x, y, .5, s.U(0, 90), 'Street', 3), s.put('Bench', x + 9 if r != 90 else x, y if r != 90 else y + 9, .5, r, 'Street', 5)
    for x, y in ((-250, -361), (150, -352), (361, 160), (-225, 188)):
        s.put('Hydrant', x, y, .5, 0, 'Street', 3)
    for x, y in ((-300, -400), (120, -410), (400, 20), (-346, -20), (244, 60), (-60, 172), (100, -278)):
        s.put('Manhole', x, y, .02, 0)
    s.put('OpenManhole', -190, -408, 0), s.put('SignWelcome', -505, -350, 0, -25, 'Street', 14)
    # ---- army: last post at the east end, road blocks at the others
    s.put('ArmyTruck', 500, -388, 0, 96, 'Army', 16), s.put('Tent', 492, -470, 0, 90, 'Army', 16), s.put('Mast', 466, -478, 0, 0, 'Army', 4), s.put('SignEvac', 520, -366, 0, 0, 'Army', 6)
    for x, y, r in ((452, -424, 90), (452, -412, 88), (455, -388, 70), (448, -376, 95), (-552, -422, 90), (-552, -410, 90), (-552, -398, 92), (-552, -386, 90), (-552, -375, 88), (378, 552, 0), (390, 552, 0), (402, 551, 3), (414, 552, 0), (424, 552, -2), (-100, -412, 30), (-90, -404, 60), (300, 172, 90), (-346, 130, 0), (244, 40, 10)):
        s.put('Barrier', x, y, 0, r, 'Army')
    for x, y in ((-538, -414), (-537, -394), (392, 536), (412, 534), (440, -400)):
        s.put('Hedgehog', x, y, 0, s.U(0, 90), 'Army')
    for x, y, r in ((470, -446, 0), (481, -446, 4), (459, -454, 80), (470, 460, 90), (30, -130, 20), (130, 60, 70), (-110, -60, 0), (-280, -20, 90), (400, 170, 0), (130, -404, 90), (-20, 110, 30), (96, -170, 0)):
        s.put('Sandbags', x, y, 0, r, 'Army', 7)
    for x, y in ((478, -458), (483, -455), (150, 112), (156, 109), (306, 20)):
        s.put('BarrelRad', x, y, 0, 0, 'Army', 3)
    s.put('Helipad', 514, 485, 0, 0, 'Army', 40), s.put('Windsock', 474, 515, 0, 0, 'Army', 4), s.put('SignHelipad', 476, 466, 0, -90, 'Army', 5)
    for x, y, r in ((-300, -352, 0), (150, 122, 0), (-128, -262, 180), (300, -352, 0), (346, -20, 90), (120, -136, 0)):
        s.put('SignRadiation', x, y, 0, r, 'Street', 4)
    s.mark('Extractions', 'Truck', 524, -400, 7, 26, 40, 14, 0, Kind='Truck'), s.mark('Extractions', 'Helipad', 514, 485, 9, 56, 56, 18, 0, Kind='Helipad')
    # ---- the yard in the middle
    for t, x, y, r in (('RocketClimber', 40, 70, 20), ('Swings', 0, 40, 8), ('Swings', 20, 110, -80), ('Carousel', 76, 40, 0), ('Sandbox', 16, 26, 12), ('TireRow', 80, 100, 5), ('CarpetRack', -290, 100, 0), ('CarpetRack', -240, -146, 90), ('ClothesLine', -290, 120, 10), ('ClothesLine', -210, -140, 0), ('Mound', -280, -90, 0), ('Mound', -30, 60, 0),
                       ('Dumpster', -318, 140, 90), ('Dumpster', 214, 140, 0), ('Dumpster', 220, -252, 180), ('Dumpster', -20, -296, 0), ('Tent', 108, 30, 15), ('Pram', 60, 14, 40), ('Campfire', 96, 24, 0), ('CargoBox', -150, -90, 30), ('CargoBox', 30, 330, 90), ('Drums', -400, -130, 0), ('CarStack', -500, -120, 10), ('LogPile', -100, 350, 80), ('HayBale', 40, 384, 10), ('HayBale', 36, 392, 60)):
        s.put(t, x, y, 0, r, 'Yard', 15 if t in ('RocketClimber', 'Mound', 'Tent') else 9)
    for x, y, r in ((-28, 24, -90), (-20, 60, -90), (10, -6, 0), (64, -6, 0), (-120, -40, 90)):
        s.put('Bench', x, y, 0, r, 'Yard', 5)
    for x, y in ((-9, 18), (-70, 90), (100, 18), (-122, -70), (-122, -200), (-145, 20)):
        s.put('YardLamp', x, y, 0, 0, 'Yard', 4)
    for i in range(6):                                       # heating pipe from the plant to the houses
        s.put('HeatPipe', -300, -226 + i * 28, 0, 90, 'Yard') if i != 3 else None
        s.solid.append((-300, -226 + i * 28, 15))
    for t, x, y, z, r in (('AmmoBox', 488, -463, 0, 10), ('Crate', 494, -476, 0, 80), ('AmmoBox', 511, -379, 0, 40), ('Corpse', 462, -396, 0, 30), ('Crate', 505, 455, 0, 0), ('AmmoBox', 484, 500, 0, 60), ('Crate', 106, 28, 0, 15), ('Corpse', 90, 14, 0, 200), ('Toolbox', -471, 398, .05, 20), ('Toolbox', -447, 400, .05, 200), ('Crate', -410, 403, .05, 0),
                          ('Corpse', -196, -394, 0, 100), ('Crate', 120, -310, .5, 0), ('Crate', 150, -312, .5, 80), ('Corpse', 108, -322, .5, 20), ('Toolbox', 184, 122, 0, 0), ('Corpse', 50, 50, 0, 10), ('Crate', -256, -90, 0, 40)):
        s.box(t, x, y, z, r)
    # ---- markers
    s.spawns(((-535, -330), (-535, -60), (-535, 190), (-520, 300), (-535, 500), (-320, 535), (-60, 535), (180, 530), (330, 520), (535, 330), (535, 30), (535, -260), (330, -500), (170, -520), (-240, -510), (-500, -500)))
    s.zones((('Laundromat', -290, -325, 8, 50, 42, 26, 'Cold'), ('PostOffice', -198, -322, 18, 66, 56, 48, ''), ('Pub', -60, -325, 18, 58, 46, 46, ''), ('Grocery', 130, -318, 10, 72, 52, 26, 'Cold'), ('HeatPlant', -444, -190, 14, 60, 72, 36, 'Hot'), ('Cinema', 170, -190, 14, 90, 60, 40, 'Hot'), ('Tenement', -210, -188, 18, 90, 54, 50, ''), ('Allotments', -20, -130, 8, 100, 80, 24, ''), ('Kindergarten', -230, 71, 10, 100, 56, 28, 'Cold'), ('Bathhouse', 306, -60, 10, 66, 88, 40, 'Hot'),
             ('TowerLow', 80, 238, 28, 66, 54, 62, ''), ('TowerHigh', 80, 238, 92, 66, 54, 64, 'Hot'), ('BuildingSite', 250, 240, 18, 90, 64, 46, ''), ('PanelHouse', -144, 230, 32, 176, 60, 80, ''), ('Farm', -20, 400, 14, 74, 40, 34, 'Cold'), ('Villa', 507, -132, 14, 60, 70, 34, 'Hot'), ('FamilyHouse', -396, -498, 14, 60, 50, 40, 'Cold'),
             ('Playground', 40, 60, 14, 110, 110, 34, ''), ('Garages', -434, 380, 8, 130, 80, 24, 'Cold'), ('Substation', 190, 120, 10, 50, 50, 30, 'Hot')))
    s.anomalies(((-20, -60, 'Gravity'), (190, 84, 'Electric'), (-250, 10, 'Thermal'), (-20, -394, 'Chemical'), (400, 210, 'Gravity'), (-440, 357, 'Electric'), (340, -400, ''), (190, 172, 'Thermal'), (-346, -240, 'Chemical'), (-90, 330, ''), (450, 300, 'Gravity')))
    s.mutants(((-400, -80, ''), (-490, 230, ''), (-120, 400, ''), (330, 330, ''), (480, 40, ''), (90, -110, ''), (-40, 30, ''), (190, -190, 'BlindOne', 3.1), (180, -480, ''), (460, 230, 'PackHunter'), (-10, 130, 'PackHunter'), (-200, -60, 'PackHunter'), (150, 40, 'Burrower'), (-150, -500, 'Burrower'), (330, 100, 'BlindOne'), (-270, 280, 'BlindOne'), (20, -230, 'BlindOne'),
               (306, -40, 'BlindOne', 4.4), (-200, -334, '', 2.4), (80, 224, '', 36.6), (80, 224, 'BlindOne', 84.6), (-444, -168, '', .55), (250, 236, '', 12.6)))
    s.scatter(20), s.ring(), s.plants(110, ((40, 60, 60), (-20, -130, 60), (180, 0, 50)), .7)
    return s.done()


ground = lambda foot: S.ground(foot)
