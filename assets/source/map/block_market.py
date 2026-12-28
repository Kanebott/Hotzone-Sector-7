"""Market Square: paved square with an iron and glass market hall, stalls and a monument; town hall, department store, cinema, bank, church, brick apartment rows, tram."""
import math
import civic
import interior
import market
import rail
from blockkit import Site, HALF
from block_factory import star

S = None
interior.ROOMS['shop'] = [[('StoreRack', -3.4, -6, 0), ('StoreRack', -3.4, 1.4, 180), ('StoreShelf', 6.6, -4, -90), ('StoreShelf', 6.6, 3, -90)], [('StoreShelf', -6.6, -6, 90), ('StoreShelf', -6.6, 0, 90), ('StoreRack', 2, -6, 0), ('Table', 3.6, 1, 0)]]
interior.WANT['shop'] = ('Crate', 'Corpse', 'Safe', 'Toolbox')


def build():
    global S
    s = S = Site('Mark', 73, ('Hall', 'Cinema', 'Church'))
    G = civic.GF
    s.asphalt += [(-HALF, -170, HALF, -120), (-HALF, 150, HALF, 200), (-240, -120, -190, 150), (190, -120, 240, 150), (-25, 200, 25, HALF), (-25, -HALF, 25, -170), (90, -300, 150, -262), (25, -300, 90, -276)]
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
    # ---- north side: town hall and department store
    s.group = 'House1'
    T, m = s.wing('grand', 'RSERSR', 4, -130, 246, 0, 'House1')
    s.furnish(T, m, 4, 0, lambda k, f, a, h: pick(['office', 'wait', 'store', 'bath', 'empty'], [.66, .1, .1, .07, .07]), None, .26)
    s.letters('LettersTownHall', 'TOWN HALL', 7, 60, 'Rust:white', .6, 6), s.put('LettersTownHall', -130, 223, G + 54.6, 0, 'House1')
    s.group = 'House2'
    T, m = s.wing('works', 'OSEO', 3, 126, 246, 0, 'House2')
    for i, (k_, c) in enumerate(m):                          # open sales floors
        for f in range(3):
            if k_ == 'O':
                for u, v, r in ((-9, -14, 0), (3, -14, 0), (-9, 4, 180), (4, 6, 0), (-8, 16, 0)):
                    s.put(pick(['StoreRack', 'StoreShelf'], [.6, .4]), *T(c + u, v), G + 12 * f, r, 'House2')
                s.box(pick(['Crate', 'Toolbox', 'Corpse', 'Safe'], [.4, .2, .3, .1]), *T(c + 10, 12), G + 12 * f, 90)
    s.furnish(T, m, 3, 0, lambda k, f, a, h: 'shop' if k != 'S' else 'store', None, .5)
    s.letters('LettersStore', 'DEPARTMENT STORE', 5, 84, 'Panel:yellow', .5, 5), s.put('LettersStore', 126, 223, G + 41.4, 0, 'House2')
    # ---- south side and west side: approved brick rows; panel towers behind
    s.house(3, 'brick', -64, -210, 180, [4, 5, 4], p=.42), s.house(4, 'brick', 176, -210, 180, [4, 5, 4], p=.42), s.house(5, 'brick', -280, -72, -90, [4], p=0) if 0 else s.house(5, 'brick', -280, -70, 90, [5, 4, 4, 5][:3], p=.42)
    s.house(6, 'panel', -400, 260, 0, [9, 9], p=.3)
    s.sign('SignPharmacy', ['PHARMACY'], 12, 1.8, 'Rust:white', 'Rust:teal'), s.sign('SignBakery', ['BAKERY'], 10, 1.8, 'Rust:wine', 'Rust:cream'), s.sign('SignBooks', ['BOOKS'], 9, 1.8, 'Rust:teal', 'Rust:cream')
    # ---- east side: cinema and grocery
    s.add(market.cinema()), s.put('Cinema', 284, -48, G, -90, 'Cinema'), s.foot.append((254, -97, 314, 1))
    for i in range(7):
        for q in (-1, 1):
            s.put('CinemaSeats', 284 + q * 13.5, -36 - i * 6 + 14, G, 0 if 0 else 180, 'Cinema') if 0 else None
    for i in range(8):                                       # rows look to the screen; hall is turned by -90: local -x = world +y
        for q in (-1, 1):
            s.put('CinemaSeats', 284 + q * 12.5, -34 - i * 6, G, 180, 'Cinema')
    s.letters('LettersCinema', 'CINEMA AURORA', 6, 72, 'Rust:yellow', .5, 5), s.put('LettersCinema', 257, -48, G + 38.6, -90, 'Cinema')
    for t, x, y, r in (('Corpse', 284, -52, 80), ('Safe', 311, -92, 180) if 0 else ('Safe', 306, -93, 180), ('Crate', 262, -90, 0), ('Toolbox', 284, -5, 0), ('Corpse', 263, -30, 0)):
        s.box(t, x, y, G + (3 if t == 'Toolbox' else 0), r)
    s.put('Shop', 278, 74, .5, -90, 'Cinema'), s.foot.append((260, 42, 296, 106))
    from block_north import signs
    s.add(*[p for p in signs() if p.name == 'SignGrocery']), s.put('SignGrocery', 257.7, 74, 16.3, -90, 'Cinema')
    s.box('Safe', 290, 60, .54, 0), s.box('Crate', 291, 88, .54, 20), s.box('Corpse', 272, 84, .54, 50)
    # ---- bank, church
    s.group = 'House7'
    T, m = s.wing('grand', 'RSER', 3, 380, 246, 0, 'House7')
    s.furnish(T, m, 3, 0, lambda k, f, a, h: pick(['office', 'store', 'wait'], [.7, .2, .1]), None, .3)
    s.sign('SignBank', ['SAVINGS BANK'], 20, 1.8, 'Rust:dark', 'Rust:yellow'), s.put('SignBank', 403, 207.7, G + 10.8, 0, 'House7')
    for x, y, r in ((338, 262, 0), (344, 262, 0), (350, 262, 0)):
        s.box('Safe', x, y, G + .02, r) if 0 else None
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
    for n_, x, y, r in (('Swings', -120, -262, 0), ('Sandbox', -80, -266, 20), ('CarpetRack', 60, -250, 0), ('ClothesLine', 200, -262, 0), ('ClothesLine', 230, -270, 10), ('Dumpster', 160, -290, 90), ('Dumpster', -330, 40, 90), ('Carousel', -340, -40, 0), ('RocketClimber', -400, 20, 30), ('TireRow', -360, 80, 0), ('Substation', 200, 320, 0), ('Mound', -440, -40, 0), ('Rubble', 330, 120, 20),
                        ('Garage', 200, -320, 0), ('Garage', 212.4, -320, 0), ('Garage', 224.8, -320, 0), ('Pallets', 60, 300, 0), ('Pallets', 68, 306, 40), ('Dumpster', 100, 300, 0), ('Dumpster', -160, 300, 0), ('Drums', 340, -60, 0)):
        s.put(n_, x, y, 0, r, 'Yard', 14 if n_ in ('RocketClimber', 'Mound', 'Substation') else 10)
    s.foot.append((194, -330, 231, -310)), s.box('Toolbox', 200, -317, .05, 0), s.box('Crate', 224.8, -316, .05, 0)
    # ---- streets
    s.lamps(-520, -112, -250, -112, 0), s.lamps(250, -112, 520, -112, 0), s.lamps(-520, 143, -260, 143, 180), s.lamps(260, 143, 520, 143, 180), s.lamps(-520, 207, -50, 207, 0), s.lamps(50, 207, 520, 207, 0), s.lamps(-520, -177, -50, -177, 180), s.lamps(50, -177, 520, -177, 180)
    s.lamps(-32, 300, -32, 540, 90, 85, 0), s.lamps(32, -540, 32, -320, -90, 85, 0)
    s.middle(-540, 175, 540, 175), s.middle(0, 220, 0, 540), s.middle(0, -540, 0, -190), s.middle(-215, -110, -215, 140), s.middle(215, -110, 215, 140), s.zebra(-60, 175, 'y'), s.zebra(-215, 20, 'x'), s.zebra(215, -20, 'x')
    for n_, x, y, r in (('CarA', -230, -60, 0), ('CarB', -230, 40, 2), ('CarC', -200, 80, 181), ('Carcass', -212, 110, 30), ('CarA', 200, 60, 180), ('CarB', 200, -80, 178), ('Carcass', 222, 20, 150), ('CarC', -120, 190, 270), ('CarA', -40, 190, 268), ('CarB', 90, 190, 270), ('Carcass', 250, 170, 100), ('ArmyTruck', 100, 163, 90), ('Ambulance', -300, 163, 92), ('CarC', -350, -130, 90), ('Carcass', 300, -134, 70), ('CarA', 14, 300, 180), ('CarB', -14, -300, 0), ('CarC', 120, -280, 90)):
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
    for x, y in ((-160, 20), (-156, 26), (330, 40), (-300, 330)):
        s.put('BarrelRad', x, y, .5 if x > -190 and x < 190 else 0, 0, 'Army', 3)
    # ---- ways out
    s.put('ArmyTruck', 504, 182, 0, 84, 'Army', 16), s.put('SignEvac', 520, 208, .5, 180, 'Army', 8), s.put('Tent', 492, 250, 0, 0, 'Army', 16), s.put('Mast', 466, 262, 0, 0, 'Army', 4)
    for x, y, r in ((470, 230, 0), (481, 230, 4), (460, 238, 80)):
        s.put('Sandbags', x, y, 0, r, 'Army', 6)
    s.put('Helipad', -490, -400, 0, 0, 'Army', 42), s.put('Windsock', -450, -360, 0, 0, 'Army', 4), s.put('SignHelipad', -452, -430, 0, 90, 'Army', 5)
    s.mark('Extractions', 'Truck', 524, 172, 7, 26, 40, 14, 0, Kind='Truck'), s.mark('Extractions', 'Helipad', -490, -400, 9, 56, 56, 18, 0, Kind='Helipad')
    for t, x, y, r in (('AmmoBox', 488, 248, 10), ('Crate', 497, 252, 80), ('AmmoBox', 511, 160, 40), ('Crate', -518, -425, 0), ('AmmoBox', -460, -375, 60), ('Corpse', -300, 180, 100), ('Corpse', 210, 100, 20), ('Corpse', 10, -240, 200)):
        s.box(t, x, y, .62 if x == -518 else 0, r)
    s.spawns(((-535, -280), (-535, -60), (-535, 60), (-535, 330), (-300, 530), (-140, 530), (120, 530), (330, 530), (535, 400), (535, 60), (535, -60), (535, -260), (300, -530), (140, -530), (-120, -530), (-330, -530)))
    s.zones((('MarketHall', 0, 62, 18, 152, 66, 38, 'Hot'), ('Stalls', -50, -46, 8, 210, 80, 20, ''), ('Monument', 128, -56, 16, 70, 70, 36, 'Cold'), ('TownHall', -130, 246, 28, 166, 64, 60, ''), ('DepartmentStore', 126, 246, 22, 122, 64, 46, 'Hot'), ('SouthWestRow', -120, -210, 32, 176, 54, 70, 'Cold'), ('SouthEastRow', 120, -210, 32, 176, 54, 70, ''), ('WestRow', -280, -14, 32, 54, 176, 70, 'Cold'),
             ('PanelTower', -372, 260, 56, 120, 54, 116, ''), ('Cinema', 284, -48, 18, 66, 104, 38, 'Hot'), ('Bank', 380, 246, 22, 120, 64, 46, ''), ('Church', 400, -330, 20, 50, 80, 44, 'Hot')))
    s.anomalies(((-120, 10, 'Electric'), (150, 100, 'Electric'), (330, -20, 'Thermal'), (-60, 330, 'Gravity'), (260, 330, 'Chemical'), (-420, -40, 'Gravity') if 0 else (-470, 40, 'Gravity'), (-100, -300, 'Chemical'), (280, -300, ''), (-380, -280, 'Thermal'), (470, -40, '')))
    s.mutants(((-480, 130, ''), (-340, 370, ''), (120, 380, ''), (440, 380, ''), (480, 90, ''), (490, -290, ''), (250, -420, ''), (-120, -420, ''), (-400, -220, ''), (-300, 60, '') if 0 else (-330, -80, ''), (0, 10, 'PackHunter'), (170, 0, 'PackHunter'), (0, 260, 'PackHunter'), (330, 380, 'Burrower'), (-360, 160, 'Burrower') if 0 else (-440, -90, 'Burrower'), (20, 62, 'BlindOne', .56), (284, -54, 'BlindOne', 2)))
    s.scatter(20), s.ring(), s.plants(130, (), .8)
    return s.done()


ground = lambda foot: S.ground(foot)
