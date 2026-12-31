"""The stages round the rides: scenery from the pieces of the maps, which are uploaded already, and a ground of its own for each.
Same axes as rides.py: the way out is +y, most cameras stand on +x. stage(map) returns (pieces, puts); a put is (name, x, y, z, rot)."""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'map'))
import block_hospital
import market as mk
import mil
import props
import rail
import town
import works
import blockkit
from mb import Piece

# pieces that are made by a function of their own
MAKE = dict(Stall0=lambda: mk.stall(0), Stall1=lambda: mk.stall(1), Stall2=lambda: mk.stall(2), RadarStation=mil.radar, Magazine=mil.magazine, FerrisWheel=town.ferriswheel, WaterTower=works.watertower, Silo=works.silo,
            SphereTank=works.spheretank, CoolingTower=works.coolingtower, Chimney=block_hospital.chimney, BoilerHouse=block_hospital.boilerhouse,
            Canopy0=lambda: rail.canopy('Canopy0', 1, True), Canopy1=lambda: rail.canopy('Canopy1', 2), Canopy2=lambda: rail.canopy('Canopy2', 5))
HALF = 230                                                   # half the length of a stage


class Set:
    def __init__(s, seed):
        s.site, s.P, s.puts, s.rng = blockkit.Site('Trv', seed), {}, [], np.random.default_rng(seed)

    def add(s, *ps):
        for p in ps:
            s.P[p.name] = p
        return s

    def put(s, n, x, y, z=0., r=0.):
        if n not in s.P:
            s.P[n] = (MAKE.get(n) or props.ALL[n])()
        s.puts.append((n, float(x), float(y), float(z), float(r)))

    def row(s, n, x, y0, y1, step, z=0., r=0., jitter=0.):
        y = y0
        while y <= y1 + .01:
            s.put(n[int(s.rng.integers(len(n)))] if isinstance(n, tuple) else n, x + s.rng.uniform(-jitter, jitter), y + s.rng.uniform(-jitter, jitter), z, r if r is not None else float(s.rng.uniform(0, 360)))
            y += step

    def wing(s, kind, plan, n, x, y, r):
        """a whole house of the maps, empty"""
        S = s.site
        k = len(S.puts)
        S.wing(kind, plan, n, x, y, r, 'House1')
        for q in S.puts[k:]:
            s.P[q[0]] = S.P[q[0]]
            s.puts.append(tuple(q[:5]))

    def sign(s, name, *a, **k):
        s.site.sign(name, *a, **k)
        s.P[name] = s.site.P[name]

    def ground(s, name, main, road=None, walk=None, extra=None):
        """main picture all over, road = (x0, x1[, picture]) along y, walk = [(x0, x1)] raised kerbs"""
        p = Piece(name)
        cuts = sorted({-HALF, HALF, *(road[:2] if road else ()), *(v for w in walk or () for v in w)})
        for a, b in zip(cuts, cuts[1:]):
            m = (a + b) / 2
            if road and road[0] < m < road[1]:
                p.rect(road[2] if len(road) > 2 else 'Asphalt', a, -HALF, b, HALF, 0)
            elif any(w[0] < m < w[1] for w in walk or ()):
                p.rect('Walk', a, -HALF, b, HALF, 0)
                for x, q in ((a, -1), (b, 1)):               # kerb stones
                    p.box('Stone', x - .35, -HALF, -.2, x + .35, HALF, .14, 'zyY')
            else:
                p.rect(main, a, -HALF, b, HALF, 0)
        if extra:
            extra(p)
        s.add(p)
        s.put(name, 0, 0)

    def dashes(s, p, x, y0=-HALF, y1=HALF, w=.35, L=5, gap=6):
        y = y0
        while y < y1:
            p.rect('Stucco:white', x - w / 2, y, x + w / 2, y + L, .03)
            y += L + gap


def north():
    """the army post at the edge of the housing estate"""
    s = Set(3)
    s.ground('TrvGroundNorth', 'Ground', (-9, 9), [(-13, -9), (9, 13)])
    s.put('YardLamp', 14, -18, 0, 90), s.put('YardLamp', -15, 22, 0, -90), s.put('GuardHouse', -26, 34, 0, 90), s.put('GateBar', 0, 44, 0, 0)
    for x in (-38, -23.5, 23.5, 38, 52.5):
        s.put('Fence', x, 46, 0, 0)
    s.put('WatchTower', 36, 62, 0, 180), s.put('Tent', -34, -14, 0, 90), s.put('Tent', -34, 8, 0, 90), s.put('CamoNet', -36, -46, 0, 90), s.put('Carrier', -36, -46, 0, 80)
    s.row('Sandbags', -17, -4, 8, 11, r=90), s.row('Sandbags', 17, 34, 42, 11, r=90), s.put('Hedgehog', 18, 54), s.put('Hedgehog', -17, 54, 0, 40), s.put('Hedgehog', 24, 66, 0, 15)
    s.put('Drums', 36, -8, 0, 20), s.put('Pallets', -18, -26, 0, 10), s.put('AmmoBox', -17, -20, 0, 80), s.put('Crate', -20, -21, 0, 100), s.put('CrateLid', -20, -21, 0, 100), s.put('Campfire', -22, 20), s.put('PowerPole', 34, 14, 0, 90), s.put('PowerPole', 34, -76, 0, 90), s.put('PowerPole', 34, 104, 0, 90)
    for i in range(3):
        s.put('FarBlock', -95 + 6 * i, -110 + 100 * i, 0, 90)
    s.put('FarBlock', 40, 190, 0, 0), s.put('FarBlock', -70, 205, 0, 0), s.put('FarBlock', 90, 90, 0, -90)
    s.row(('BirchA', 'BirchB', 'Poplar'), -62, -120, 150, 30, r=None, jitter=5), s.row(('BirchB', 'Maple', 'BirchA'), 66, -120, 170, 34, r=None, jitter=6), s.row(('BirchC', 'Shrub', 'GrassA'), -48, -90, 100, 16, r=None, jitter=4), s.row(('GrassA', 'GrassB', 'Shrub'), 32, -90, 100, 13, r=None, jitter=4)
    return s


def school():
    """the bus bay in front of the school"""
    s = Set(5)

    def paint(p):
        s.dashes(p, -13)
        for i in range(7):
            p.rect('Stucco:white', -20 + i * 4.2, 40, -18 + i * 4.2, 49, .03)
    s.ground('TrvGroundSchool', 'Ground', (-22, 8.5), [(8.5, 24), (-28, -22)], paint)
    s.wing('school', 'RSR', 2, -66, 0, 90)
    s.put('BusStop', 21, -14, 0, -90), s.put('YardLamp', 20, 56, 0, -90), s.put('YardLamp', 20, -30, 0, -90), s.put('Bench', 21, -38, 0, -90), s.put('TrashCan', 21, -25)
    s.row('Fence', 38, -100, 150, 14.5, r=90)
    s.put('Swings', 54, 10, 0, 80), s.put('Carousel', 56, -20), s.put('RocketClimber', 62, 34), s.put('Hoop', 50, 56, 0, 90), s.put('Sandbox', 50, -42), s.put('CarB', -17, -52), s.put('CarA', -18, 74, 0, 180)
    s.row(('Maple', 'BirchA', 'BirchB'), 78, -110, 180, 32, r=None, jitter=6), s.row(('BirchC', 'Shrub', 'BirchB'), -38, -80, 90, 24, r=None, jitter=3), s.row('LeafPile', 32, -60, 80, 26, r=None, jitter=3), s.row('LeafPile', -33, -60, 80, 32, r=None, jitter=3)
    s.put('FarBlock', 30, 200, 0, 0), s.put('FarBlock', -70, 190, 0, 0), s.put('FarBlock', -90, -140, 0, 60), s.put('FerrisWheel', 120, 130, 0, 60)
    return s


def hospital():
    """the ambulance bay"""
    s = Set(7)

    def paint(p):
        s.dashes(p, -9.5), s.dashes(p, 9.5)
    s.ground('TrvGroundHospital', 'Ground', (-22, 18), [(-30, -22), (18, 26)], paint)
    s.wing('hospital', 'RSR', 3, -68, 6, 90)
    s.put('YardLamp', 19.5, 30, 0, -90), s.put('YardLamp', -24, 26, 0, 90), s.put('YardLamp', 19, 66, 0, -90), s.put('Ambulance', -17, -34, 0, 172), s.put('Ambulance', -17, 34, 0, 0)
    s.put('Gurney', -13, -22, 0, 30), s.put('Wheelchair', 20.5, -30, 0, 200), s.put('IVStand', -14.5, -18), s.put('Barrier', 14, 54, 0, 80), s.put('Tent', 38, -8, 0, -90), s.put('Tent', 38, 18, 0, -90), s.put('Tent', 38, 44, 0, -90), s.put('Drums', 28, 4), s.put('Dumpster', -26, 8, 0, 90), s.sign('SignInfect', ['INFECTIOUS WARD', 'NO ENTRY'], 16, 3.2, 'Rust:yellow', 'Rust:dark', 3.4), s.put('SignInfect', 30, -30, 0, -90)
    s.row('Fence', 54, -100, 160, 14.5, r=90)
    s.row(('Poplar', 'BirchA', 'Maple'), 74, -110, 180, 30, r=None, jitter=6), s.row(('Shrub', 'BirchC'), -34, -80, 90, 26, r=None, jitter=2)
    s.put('FarBlock', 34, 205, 0, 0), s.put('FarBlock', -66, 195, 0, 0), s.put('FarBlock', -95, -130, 0, 90)
    return s


def station():
    """platform 1 under its roof; the ground is the platform, the rails lie 3 lower"""
    s = Set(11)
    p = Piece('TrvGroundStation')
    p.rect('Walk', 4.7, -HALF, 40, HALF, 0), p.rect('Stucco:lemon', 6.0, -HALF, 6.7, HALF, .03), p.box('Stone', 4.35, -HALF, -.5, 5.3, HALF, .04, 'zyY'), p.poly('Concrete', [(4.6, -HALF, -3), (4.6, HALF, -3), (4.6, HALF, -.4), (4.6, -HALF, -.4)], (-1, 0, 0))
    p.rect('Ground', -HALF, -HALF, 4.7, HALF, -3), p.rect('Ground', 40, -HALF, HALF, HALF, -.6), p.poly('Concrete', [(40, -HALF, -.7), (40, HALF, -.7), (40, HALF, 0), (40, -HALF, 0)], (1, 0, 0))
    for c in (0, -13):                                       # two lines with sleepers
        p.poly('Asphalt', [(c - 5, -HALF, -2.95), (c + 4.3, -HALF, -2.95), (c + 4.3, HALF, -2.95), (c - 5, HALF, -2.95)], (0, 0, 1))
        for q in (-2.2, 2.2):
            p.box('Rust:steel', c + q - .15, -HALF, -2.95, c + q + .15, HALF, -2.45, 'zyY')
        for i in range(-60, 61):
            p.box('Wood:old', c - 3.4, i * 2.6 - .45, -2.95, c + 3.4, i * 2.6 + .45, -2.75, 'z')
    s.add(p), s.put(p.name, 0, 0)
    q = MAKE['Canopy1']().arrays()
    s.low = min(a['pos'][:, 2].min() for a in q.values())
    for i in range(-3, 4):
        s.put('Canopy%d' % (abs(i) % 3), 27, i * 28 + 14, -s.low, 90)
    s.put('Bench', 28, 12, 0, -90), s.put('Bench', 28, -16, 0, -90), s.put('Suitcases', 23, 22, 0, 40), s.put('Suitcases', 24, -28, 0, 200), s.put('Kiosk', 33, -44, 0, -90), s.put('TrashCan', 24, 3)
    for i in range(3):
        s.put('WagonBox' if i != 1 else 'WagonTank', -13, -70 + i * 52, -3, 90)
    s.put('Signal', 6 - 13, 74, -3, 180), s.put('SignalBox', -40, 60, -3, 90), s.put('WaterTower', -52, -30, -3), s.put('ClockTower', 62, 40, -.6, -90)
    s.row('PowerPole', -24, -110, 130, 60, -3, 90), s.row(('BirchA', 'Poplar', 'BirchB'), -62, -120, 170, 28, -3, None, 6), s.row(('GrassA', 'Shrub', 'GrassB'), -21, -90, 110, 15, -3, None, 2), s.row('Fence', 46, -110, 160, 14.5, -.6, 90)
    s.put('FarBlock', -95, 20, -3, 90), s.put('FarBlock', -50, 205, -3, 0), s.put('FarBlock', 95, -60, -.6, -90), s.put('FarBlock', 70, 190, -.6, 0)
    return s


def market():
    """behind the market hall"""
    s = Set(13)
    s.ground('TrvGroundMarket', 'Asphalt', (-10, 10, 'Asphalt'), [(-22, -16)])
    s.put('Stall0', -26, -22, 0, 90), s.put('Stall1', -26, -4, 0, 90), s.put('Stall2', -26, 14, 0, 90), s.put('Stall1', -26, 32, 0, 90), s.put('Stall0', -26, 50, 0, 90), s.put('Stall2', 25, 26, 0, -90), s.put('Stall0', 25, 46, 0, -90), s.put('Stall1', 34, -40, 0, -90)
    s.put('Shop', -72, 0, 0, 90), s.put('YardLamp', 18, 58, 0, -90), s.put('YardLamp', -18, -40, 0, 90), s.put('Dumpster', -20, -30, 0, 90), s.put('Dumpster', 27, -10, 0, -90), s.put('Pallets', 26, 4, 0, 30), s.put('WoodCrate', 25, 10), s.put('WoodCrate', 27, 13, 0, 25), s.put('Sandbags', -15, 30, 0, 80), s.put('Drums', 16, 66, 0, 40), s.put('Drums', -19, 22), s.put('Barrier', 16, 60, 0, 60), s.put('Carcass', 24, 74, 0, 30), s.put('CarC', 30, -66, 0, 10), s.put('TireRow', -14, 44, 0, 90), s.put('Rubble', -52, 78), s.put('Campfire', -17, -12)
    s.put('Tram', -26, 100, 0, 70), s.row(('Maple', 'BirchB'), 60, -110, 180, 40, r=None, jitter=6), s.row('PowerPole', -40, -100, 140, 60, r=90)
    s.put('FarBlock', 30, 205, 0, 0), s.put('FarBlock', -70, 195, 0, 0), s.put('FarBlock', -100, -120, 0, 90), s.put('FarBlock', 100, 60, 0, -90)
    return s


def factory():
    """the container yard"""
    s = Set(17)
    s.ground('TrvGroundFactory', 'Concrete')
    for x, y, z, r in ((-28, 16, 0, 90), (-28, 40, 0, 90), (-28, 28, 9, 90), (-42, 16, 0, 90), (-42, 16, 9, 90), (46, -40, 0, 80), (32, 34, 0, 90), (32, 58, 0, 90), (32, 44, 9, 90), (0, 40, 0, 0), (-14, 60, 0, 10), (-30, -34, 0, 75)):
        s.put('CargoBox', x, y, z, r)
    s.put('Forklift', 32, 4, 0, 250), s.put('Pallets', -16, -22, 0, 12), s.put('Drums', 18, 14, 0, 30), s.put('Pallets', 19, 6, 0, 80), s.put('YardLamp', 24, 20, 0, -90), s.put('YardLamp', -18, 12, 0, 90)
    s.put('PipeRack', -64, -20, 0, 90), s.put('PipeRack', -64, 8, 0, 90), s.put('PipeRack', -64, 36, 0, 90), s.put('Silo', -88, -46), s.put('Silo', -88, -24), s.put('Chimney', -120, 60), s.put('CoolingTower', -150, 160), s.put('SphereTank', -84, 74), s.put('WaterTower', 74, 84), s.put('BoilerHouse', -96, 20, 0, 90), s.put('Rubble', 60, -40)
    s.row('Fence', 72, -110, 160, 14.5, r=90), s.put('FarBlock', 40, 205, 0, 0), s.put('CoolingTower', 90, 190), s.row(('Poplar', 'BirchA'), 88, -110, 170, 30, r=None, jitter=6)
    return s


def military():
    """the helipad of the base"""
    s = Set(19)
    s.ground('TrvGroundMilitary', 'Ground', None, None)
    pad = s.P['Helipad'] = props.ALL['Helipad']()
    s.top = max(float(a['pos'][:, 2].max()) for a in pad.arrays().values())
    s.puts.append(('Helipad', 0., 0., 0., 0.))
    s.put('Tent', 54, 6, 0, -90), s.put('Tent', 54, 30, 0, -90), s.put('Windsock', 38, 40), s.put('WatchTower', -62, 40, 0, 90), s.put('RadarStation', -74, -30, 0, 90), s.put('Tank', -48, 6, 0, 60), s.put('Carrier', -50, 66, 0, -60), s.put('YardLamp', 42, -30, 0, -90), s.put('YardLamp', -42, 32, 0, 90), s.put('Drums', 42, -14, 0, 20), s.put('AmmoBox', 43, 18, 0, 70), s.put('Pallets', 44, 21), s.put('Sandbags', 40, -4, 0, 90), s.put('Sandbags', -40, -14, 0, 90)
    for x in range(-72, 90, 15):
        s.put('Fence', x, 88)
    s.put('Mast', 72, 70), s.put('Magazine', -110, 90, 0, 90), s.row('Fir', 96, -120, 190, 24, r=None, jitter=7), s.row('Fir', -112, -120, 60, 25, r=None, jitter=7)
    for i in range(9):
        s.put('Fir', -110 + 27 * i, 120 + float(s.rng.uniform(-8, 8)), 0, 40 * i)
    s.puts = [(n, x, y, z - s.top + .02, r) for n, x, y, z, r in s.puts]                # the pad, not the field, is at 0
    return s


def sewers():
    """the vaulted main canal with a landing"""
    s = Set(29)
    p = Piece('TrvCanal')
    B, K = 'Brick:white', 'Concrete'
    X0, X1, SP = -17., 34., 9.
    m, w, k = (X0 + X1) / 2, (X1 - X0) / 2, 14
    arc = [(m - w * math.cos(math.pi * i / k), SP + 12 * math.sin(math.pi * i / k)) for i in range(k + 1)]
    n = lambda x, z: np.array((m - x, 0, (SP - z) * 1.6))
    L = 150
    for y0 in range(-L, L, 30):                              # in pieces of 30, so that lamps light it evenly
        y1 = y0 + 30
        p.poly(B, [(X0, y0, -5), (X0, y1, -5), (X0, y1, SP), (X0, y0, SP)], (1, 0, 0)), p.poly(B, [(X1, y0, 0), (X1, y1, 0), (X1, y1, SP), (X1, y0, SP)], (-1, 0, 0))
        for (a, b), (c, d) in zip(arc, arc[1:]):
            p.poly(B, [(a, y0, b), (c, y0, d), (c, y1, d), (a, y1, b)], n((a + c) / 2, (b + d) / 2), nrm=[n(a, b), n(c, d), n(c, d), n(a, b)])
        p.rect('Water', X0, y0, 6, y1, -1.75), p.rect('Stucco:dark', X0, y0, 6, y1, -4.6), p.rect(K, 6, y0, X1, y1, 0), p.poly(K, [(6, y0, -4.8), (6, y1, -4.8), (6, y1, 0), (6, y0, 0)], (-1, 0, 0))
        p.box('Stone', 5.8, y0, -.3, 7.2, y1, .06, 'zyY')
        # ribs of the vault, pipes on both walls
        for (a, b), (c, d) in zip(arc, arc[1:]):
            u, v, g, h = a + (m - a) * .05, b - .8 * (b > SP + 1), c + (m - c) * .05, d - .8 * (d > SP + 1)
            for q, t in ((y0, -1), (y0 + 1.6, 1)):
                p.poly('Stone', [(a, q, b), (c, q, d), (g, q, h), (u, q, v)], (0, t, 0))
            p.poly('Stone', [(u, y0, v), (g, y0, h), (g, y0 + 1.6, h), (u, y0 + 1.6, v)], n(a, b))
        p.box('Stone', X0, y0, -5, X0 + 1.3, y0 + 1.6, SP, 'zx'), p.box('Stone', X1 - 1.3, y0, 0, X1, y0 + 1.6, SP, 'zX')
    for x, z, r, t in ((X0 + 1.8, 6.5, .9, 'Rust:teal'), (X0 + 1.6, 4.2, .5, 'Rust:rust'), (X1 - 1.8, 11, .8, 'Rust:steel'), (X1 - 1.4, 8.4, .4, 'Rust:rust')):
        p.tube(t, [(x, -L, z), (x, L, z)], r, 8, False)
    for y, t in ((-L, 1), (L, -1)):                          # it goes on into the dark
        p.poly('Stucco:dark', [(X0, y, -5), (X1, y, -5), (X1, y, SP), (X0, y, SP)], (0, t, 0)), p.poly('Stucco:dark', [(a, y, b) for a, b in arc], (0, t, 0))
    for y in (-16, 14):                                      # bollards and a ladder down to the water
        with p.at(7.8, y, 0):
            p.lathe('Rust:dark', [(.7, 0), (.55, .3), (.5, 1.3), (.8, 1.5), (.8, 1.8), (0, 1.9)], 12)
    for x in (19.4, 21.6):
        p.tube('Rust:steel', [(6 - .3, x, -4), (5.7, x, 2.4), (6.6, x, 3), (7.6, x, 2.4), (7.6, x, 0)], .12, 5, False)
    for i in range(5):
        p.tube('Rust:steel', [(5.7, 19.4, -3.4 + i * .9), (5.7, 21.6, -3.4 + i * .9)], .1, 5, False)
    for y in (-14, 6, 60, -70):                              # lamps in cages
        for x, d in ((X1 - 1, -1), (X0 + 1, 1)):
            p.box('Rust:dark', min(x, x + d * .6), y - .5, 8.2 if x > 0 else 7.8, max(x, x + d * .6), y + .5, 9.2 if x > 0 else 8.8), p.box('Glow', min(x + d * .6, x + d * 1.1), y - .35, 8.35 if x > 0 else 7.95, max(x + d * .6, x + d * 1.1), y + .35, 9.05 if x > 0 else 8.65)
    s.add(p), s.put(p.name, 0, 0)
    s.put('BarrelRad', 28, 16), s.put('Drums', 29, -18, 0, 90), s.put('WoodCrate', 30, 9), s.put('WoodCrate', 30, 4, 0, 20), s.put('Pallets', 29, -28, 0, 10), s.put('Crate', 28, 24, 0, -80), s.put('CrateLid', 28, 24, 0, -80), s.put('Campfire', 26, -8), s.put('Sandbags', 24, 34, 0, 90), s.put('Corpse', 12, -40, 0, 40)
    return s


STAGES = dict(ResidentialNorth=north, School=school, Hospital=hospital, Station=station, Market=market, Factory=factory, Military=military, Sewers=sewers)
