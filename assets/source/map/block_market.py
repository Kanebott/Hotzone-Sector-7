"""Market Square, the town centre: paved square with an iron and glass market hall, stalls and a monument; round it a bank with a vault, town hall with a clock tower,
police station, hotel, department store, cafe, pharmacy, bakery, bookshop, cinema, grocery, parking deck, fuel station, church and one row of flats. No building stands here twice.
Best loot in the middle (vault, armoury, department store), ways out at the edge, a service road behind the north row as a second way round."""
import math
import civic
import market
import rail
import places_town as town
import yards
from arch import place
from block_north import signs
from blockkit import Site, HALF
from block_factory import star

S = None


def build():
    global S
    s = S = Site('Mark', 73, ('Hall', 'Cinema', 'Church'))
    G = civic.GF
    s.asphalt += [(-HALF, -170, HALF, -120), (-HALF, 150, HALF, 200), (-240, -120, -190, 150), (190, -120, 240, 150), (-25, 200, 25, HALF), (-25, -HALF, 25, -170), (90, -300, 150, -262), (25, -300, 90, -276),
                  (-440, 326, 440, 352), (-440, 200, -414, 326), (414, 200, 440, 326), (-440, -440, -25, -416), (-440, -416, -414, -170), (426, -120, 452, -46)]
    s.walk += [(-190, -120, 190, 150), (-HALF, -120, -240, -106), (240, -120, HALF, -106), (-HALF, 136, -240, 150), (240, 136, HALF, 150), (-254, -106, -240, 136), (240, -106, 254, 136), (-HALF, 200, -25, 214), (25, 200, HALF, 214), (-HALF, -184, -25, -170), (25, -184, HALF, -170),
               (-39, 214, -25, HALF), (25, 214, 39, HALF), (-39, -HALF, -25, -184), (25, -262, 39, -184), (25, -HALF, 39, -300)]
    pick = lambda L, p: str(s.rng.choice(L, p=p))
    # ---- market hall, ends to the west and east
    X, Y, n = 0, 62, 7
    s.add(*[market.market_bay(v) for v in range(3)], market.market_end())
    for i in range(n):
        s.put('MarketBay%d' % ((i * 2) % 3), X - 10.5 * (n - 1) + 21 * i, Y, .5, 0, 'Hall')
    for q in (-1, 1):
        s.put('MarketEnd', X + q * (10.5 * n + 1), Y, .5, 90 * q, 'Hall')
    s.foot.append((X - 10.5 * n, Y - 31, X + 10.5 * n, Y + 31))
    s.letters('LettersMarket', 'MARKET HALL', 3.4, 28, 'Rust:white', .4)
    for q in (-1, 1):
        s.put('LettersMarket', X + q * (10.5 * n + 1.2), Y, 21.9, 90 * q, 'Hall')
    for i in range(6):
        x = X - 57 + i * 22
        for v, r in ((-22, 0), (22, 180)):
            s.put('MeatCounter', x, Y + v, .56, r, 'Hall')
        if i not in (2, 5):
            s.add(market.stall(i % 3)) if 'Stall%d' % (i % 3) not in s.P else None
            s.put('Stall%d' % (i % 3), x + 4, Y + (4 if i % 2 else -4), .56, 180 * (i % 2), 'Hall')
    for t, u, v, r in (('Crate', -62, 8, 0), ('Corpse', -12, 1, 60), ('Toolbox', 14, 25, 0), ('Safe', 70, 27, 180), ('Crate', 58, -8, 20), ('Corpse', 40, 10, 100), ('AmmoBox', -44, -27, 0), ('Crate', 30, -27, 5)):
        s.box(t, X + u, Y + v, .56, r)
    # ---- stalls on the square
    k = 0
    for i in range(3):
        s.add(market.stall(i))
    for y, r in ((-18, 0), (-46, 180), (-74, 0)):
        for i in range(8):
            x = -140 + i * 24 + (12 if y == -46 else 0)
            if -26 < x < 26 and y == -46 or s.rng.random() < .16:
                continue
            s.put('Stall%d' % (k % 3), x, y, .5, r + s.U(-5, 5), 'Stalls', 9)
            k += 1
            if s.rng.random() < .42:
                s.box(pick(['Crate', 'Toolbox', 'Corpse', 'AmmoBox'], [.45, .2, .25, .1]), x + s.U(-3, 3), y + (2.4 if r == 0 else -2.4), .5, s.U(-20, 20))
    s.put('Obelisk', 128, -56, .5, 0, 'Square', 14), s.add(star()), s.put('RedStar', 128, -56, 38.6, 45, 'Square')
    s.put('Fountain', -150, 88, .5, 0, 'Square', 14), s.put('Kiosk', 110, -100, .5, 180, 'Square', 9), s.put('Kiosk', -165, -96, .5, 180, 'Square', 9), s.put('Kiosk', 160, 40, .5, 90, 'Square', 9)
    for x, y in ((-180, -110), (-90, -110), (0, -110), (90, -110), (180, -110), (-180, -10), (180, -10), (-180, 60), (180, 90), (-180, 140), (-90, 140), (0, 140), (90, 140), (180, 140), (110, -56), (146, -56)):
        s.put('YardLamp', x, y, .5, 0, 'Square', 4)
    for x, y, r in ((-150, 68, 0), (-170, 88, 90), (-130, 88, -90), (128, -76, 0), (108, -46, 90), (148, -46, -90), (60, 143, 180), (-60, 143, 180), (-110, 143, 180)):
        s.put('Bench', x, y, .5, r + 180, 'Square', 5)
    # ---- north side: hotel, town hall, bank, police
    P = lambda b, *a: place(s, b, *a)
    P(town.Hotel(), -340, 247), P(town.TownHall(), -130, 269), P(town.Bank(), 115, 262), P(town.Police(), 300, 250)
    # ---- west side: department store and cafe
    P(town.Store(), -300, 64, 90), P(town.Cafe(), -285, -52, 90)
    # ---- south side: three old shops, one row of flats, fuel station
    P(town.Pharmacy(), -62, -206, 180), P(town.Bakery(), -104, -206, 180), P(town.Books(), -150, -206, 180), P(town.Fuel(), -330, -216, 180)
    s.house(4, 'brick', 176, -210, 180, [4, 5], p=.42)
    # ---- east side: cinema, grocery, parking deck
    s.add(market.cinema()), s.put('Cinema', 284, -48, G, -90, 'Cinema'), s.foot.append((254, -97, 314, 1))
    for i in range(8):                                       # rows look to the screen; hall is turned by -90: local -x = world +y
        for q in (-1, 1):
            s.put('CinemaSeats', 284 + q * 12.5, -34 - i * 6, G, 180, 'Cinema')
    s.letters('LettersCinema', 'CINEMA AURORA', 6, 72, 'Rust:yellow', .5, 5), s.put('LettersCinema', 257, -48, G + 38.6, -90, 'Cinema')
    for t, x, y, r in (('Corpse', 284, -52, 80), ('Safe', 306, -93, 180), ('Crate', 262, -90, 0), ('Toolbox', 284, -5, 0), ('Corpse', 263, -30, 0)):
        s.box(t, x, y, G + (3 if t == 'Toolbox' else 0), r)
    s.put('Shop', 278, 74, .5, -90, 'Cinema'), s.foot.append((260, 42, 296, 106))
    s.add(*[p for p in signs() if p.name == 'SignGrocery']), s.put('SignGrocery', 257.7, 74, 16.3, -90, 'Cinema')
    s.box('Safe', 290, 60, .54, 0), s.box('Crate', 291, 88, .54, 20), s.box('Corpse', 272, 84, .54, 50)
    P(town.ParkDeck(), 440, 10, 90)
    # ---- church
    s.add(market.church()), s.put('Church', 400, -330, G, 0, 'Church'), s.foot.append((379, -365, 421, -295))
    for t, x, y, r in (('Safe', 392, -301, 180), ('Corpse', 402, -338, 20), ('Crate', 384, -360, 0), ('Wardrobe', 412, -300, 180)):
        s.box(t, x, y, G, r)
    s.walk.append((393, -420, 407, -376)), s.asphalt.append((372, -HALF, 428, -420))
    s.canal(-230, -330, 6)
    # ---- tram on the south street
    for i in range(40):
        s.put('TramRail', -HALF + 14 + i * 28, -157, 0, 0, 'Tram')
    s.put('Tram', -70, -157, 0, 180, 'Tram', 22), s.put('Tram', 150, -157, 0, 180, 'Tram', 22), s.put('Tram', 380, -157, 0, 180, 'Tram', 22)
    for t, x, r in (('Corpse', -64, 90), ('Toolbox', 162, 0), ('Crate', 376, 0), ('AmmoBox', 146, 20)):
        s.box(t, x, -155.6, 2.8, r)
    s.put('BusStop', -110, -177, .5, 180, 'Street', 8), s.put('BusStop', 110, -113, .5, 0, 'Street', 8) if 0 else None
    # ---- yards behind the rows
    for n_, x, y, r in (('Swings', -120, -262, 0), ('Sandbox', -80, -266, 20), ('CarpetRack', 60, -250, 0), ('ClothesLine', 200, -262, 0), ('ClothesLine', 230, -270, 10), ('Dumpster', 160, -290, 90), ('Dumpster', -346, 30, 90), ('Carousel', -380, -60, 0), ('RocketClimber', -430, 40, 30), ('TireRow', -380, -90, 0), ('Substation', 70, 440, 0), ('Mound', -470, -80, 0), ('Rubble', 340, 120, 20),
                        ('Garage', 200, -320, 0), ('Garage', 212.4, -320, 0), ('Garage', 224.8, -320, 0), ('Pallets', 60, 310, 0), ('Pallets', 178, 300, 40), ('Dumpster', 170, 270, 90), ('Dumpster', -200, 312, 0), ('CargoBox', -40, 312, 0), ('CargoBox', 230, 306, 90), ('CargoBox', 120, 380, 20), ('CargoBox', -260, 380, 100), ('Drums', -240, 300, 0), ('Pallets', -270, 230, 0), ('Drums', 334, -80, 0), ('CargoBox', 346, 60, 90), ('Tent', -120, 420, 0), ('Garage', -330, 390, 180), ('Garage', -342.4, 390, 180), ('Garage', -354.8, 390, 180), ('Campfire', -96, 408, 0)):
        s.put(n_, x, y, 0, r, 'Yard', 14 if n_ in ('RocketClimber', 'Mound', 'Substation') else 10)
    s.foot.append((194, -330, 231, -310)), s.box('Toolbox', 200, -317, .05, 0), s.box('Crate', 224.8, -316, .05, 0)
    yards.containers(s, -230, 440, 0), yards.gardens(s, 250, 440, 180, 4), yards.scrapyard(s, -160, -350, 0), yards.cemetery(s, 250, -390, 0), yards.crash(s, -480, 30, 90), yards.orchard(s, 470, 400, 90)
    # ---- streets
    s.lamps(-520, -112, -250, -112, 0), s.lamps(250, -112, 520, -112, 0), s.lamps(-520, 143, -260, 143, 180), s.lamps(260, 143, 520, 143, 180), s.lamps(-520, 207, -50, 207, 0), s.lamps(50, 207, 520, 207, 0), s.lamps(-520, -177, -50, -177, 180), s.lamps(50, -177, 520, -177, 180)
    s.lamps(-32, 300, -32, 540, 90, 85, 0), s.lamps(32, -540, 32, -320, -90, 85, 0)
    s.middle(-540, 175, 540, 175), s.middle(0, 220, 0, 540), s.middle(0, -540, 0, -190), s.middle(-215, -110, -215, 140), s.middle(215, -110, 215, 140), s.zebra(-60, 175, 'y'), s.zebra(-215, 20, 'x'), s.zebra(215, -20, 'x')
    for n_, x, y, r in (('CarA', -230, -60, 0), ('CarB', -230, 40, 2), ('CarC', -200, 80, 181), ('Carcass', -212, 110, 30), ('CarA', 200, 60, 180), ('CarB', 200, -80, 178), ('Carcass', 222, 20, 150), ('CarC', -120, 190, 270), ('CarA', -40, 190, 268), ('CarB', 90, 190, 270), ('Carcass', 250, 170, 100), ('ArmyTruck', 100, 163, 90), ('Ambulance', -300, 163, 92), ('CarC', -350, -130, 90), ('Carcass', 300, -134, 70), ('CarA', 14, 300, 180), ('CarB', -14, -300, 0), ('CarC', 120, -280, 90), ('ArmyTruck', -150, 339, 80), ('Carcass', 60, 338, 100), ('CarB', 330, 340, 95), ('Carcass', -426, 270, 5), ('CarA', -427, -300, 0), ('Carcass', -200, -428, 80), ('CarB', 427, 260, 170)):
        s.put(n_, x, y, 0, r, 'Cars', 10)
    for x, y in ((-60, -113), (60, -113), (-184, 20), (184, 30), (-90, 208), (90, 208), (300, -112)):
        s.put('TrashCan', x, y, .5, s.U(0, 90), 'Street', 3)
    for x, y in ((-40, -113), (160, 143), (-300, 208)):
        s.put('Hydrant', x, y, .5, 0, 'Street', 3)
    for x, y in ((-300, -140), (60, -138), (215, 90), (-215, -40), (-160, 170), (330, 178), (0, 380)):
        s.put('Manhole', x, y, .02, 0)
    s.sign('SignWelcomeMark', ['SECTOR 7', 'MARKET SQUARE'], 26, 7, 'Rust:teal', 'Rust:white', 6), s.put('SignWelcomeMark', -60, -100, .5, 0, 'Street', 12)
    s.sign('SignRadiation', ['DANGER', 'RADIATION', 'NO ENTRY'], 7.5, 5.4, 'Rust:yellow', 'Rust:dark', 3.2), s.sign('SignEvac', ['EVACUATION POINT'], 15, 2.6, 'Rust:white', 'Rust:wine', 6.4), s.sign('SignHelipad', ['HELIPAD', 'KEEP CLEAR'], 9, 3.6, 'Rust:white', 'Rust:wine', 5)
    for x, y, r in ((-94, 40, 90), (94, 84, -90), (-330, 200, 0), (340, -290, 90), (0, -5, 180)):
        s.put('SignRadiation', x, y, .5 if abs(x) < 190 else 0, r, 'Street', 4)
    for x, y in ((-160, 20), (-156, 26), (344, 34), (-300, 316)):
        s.put('BarrelRad', x, y, .5 if x > -190 and x < 190 else 0, 0, 'Army', 3)
    # ---- ways out
    s.put('ArmyTruck', 504, 182, 0, 84, 'Army', 16), s.put('SignEvac', 520, 208, .5, 180, 'Army', 8), s.put('Tent', 492, 250, 0, 0, 'Army', 16), s.put('Mast', 466, 262, 0, 0, 'Army', 4)
    for x, y, r in ((470, 230, 0), (481, 230, 4), (460, 238, 80)):
        s.put('Sandbags', x, y, 0, r, 'Army', 6)
    s.put('Helipad', -490, -400, 0, 0, 'Army', 42), s.put('Windsock', -450, -360, 0, 0, 'Army', 4), s.put('SignHelipad', -452, -430, 0, 90, 'Army', 5)
    s.mark('Extractions', 'Truck', 524, 172, 7, 26, 40, 14, 0, Kind='Truck'), s.mark('Extractions', 'Helipad', -490, -400, 9, 56, 56, 18, 0, Kind='Helipad')
    for t, x, y, r in (('AmmoBox', 488, 248, 10), ('Crate', 497, 252, 80), ('AmmoBox', 511, 160, 40), ('Crate', -518, -425, 0), ('AmmoBox', -460, -375, 60), ('Corpse', -300, 180, 100), ('Corpse', 210, 100, 20), ('Corpse', 10, -240, 200)):
        s.box(t, x, y, .62 if x == -518 else 0, r)
    for x, y, r in ((-60, 34, 0), (52, -96, 90), (96, 118, 15), (-120, 112, 80), (150, -20, 100), (-160, -60, 90), (-20, 175, 90), (120, -146, 5), (-330, 176, 85), (330, -146, 95)):    # cover on the open square and the long streets
        s.put('Sandbags', x, y, .5 if abs(x) < 190 and -120 < y < 150 else 0, r, 'Army', 7)
    for x, y, r in ((-90, 122, 0), (60, -100, 90), (12, 250, 90), (-215, -90, 0), (215, 110, 0), (-400, -145, 90), (450, 172, 90)):
        s.put('Barrier', x, y, .5 if abs(x) < 190 and -120 < y < 150 else 0, r, 'Army', 6), s.put('Barrier', x + 5, y + 6, .5 if abs(x) < 190 and -120 < y < 150 else 0, r + 25, 'Army', 6)
    s.spawns(((-535, -280), (-535, -60), (-535, 60), (-535, 330), (-300, 530), (-140, 530), (120, 530), (330, 530), (535, 400), (535, 60), (535, -60), (535, -260), (300, -530), (140, -530), (-120, -530), (-330, -530)))
    s.zones((('MarketHall', 0, 62, 18, 152, 66, 38, ''), ('Stalls', -50, -46, 8, 210, 80, 20, ''), ('Monument', 128, -56, 16, 70, 70, 36, 'Cold'), ('TownHall', -130, 263, 36, 116, 70, 80, ''), ('Bank', 115, 266, 16, 84, 64, 34, 'Hot'), ('Police', 314, 246, 14, 108, 60, 32, 'Hot'),
             ('Hotel', -340, 248, 28, 104, 48, 60, ''), ('DepartmentStore', -300, 64, 22, 76, 104, 48, 'Hot'), ('OldShops', -106, -206, 20, 120, 46, 44, 'Cold'), ('SouthEastRow', 148, -210, 32, 116, 54, 70, 'Cold'), ('Cinema', 284, -48, 18, 66, 104, 38, ''), ('ParkingDeck', 440, 14, 14, 76, 136, 32, ''),
             ('FuelStation', -330, -212, 10, 70, 66, 24, 'Cold'), ('Church', 400, -330, 20, 50, 80, 44, 'Hot')))
    s.anomalies(((-120, 10, 'Electric'), (150, 100, 'Electric'), (360, -20, 'Thermal'), (-60, 390, 'Gravity'), (270, 400, 'Chemical'), (-480, 60, 'Gravity'), (-100, -300, 'Chemical'), (280, -300, ''), (-470, -280, 'Thermal'), (520, -60, '')))
    s.mutants(((-480, 130, ''), (-400, 420, ''), (80, 400, ''), (440, 400, ''), (510, 90, ''), (490, -290, ''), (250, -420, ''), (-120, -470, ''), (-380, -330, ''), (-370, -30, ''), (0, 10, 'PackHunter'), (170, 0, 'PackHunter'), (0, 280, 'PackHunter'), (330, 390, 'Burrower'), (-500, -120, 'Burrower'),
               (20, 62, 'BlindOne', .56), (284, -54, 'BlindOne', 2), (115, 272, 'BlindOne', 3.6), (290, 255, '', .55), (-300, 44, '', .55), (-340, 236, 'BlindOne', .55), (-130, 266, '', 2.4)))
    s.scatter(20), s.ring(), s.plants(130, (), .8)
    return s.done()


ground = lambda foot: S.ground(foot)
