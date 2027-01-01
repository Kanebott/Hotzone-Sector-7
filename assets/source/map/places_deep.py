"""Three more halls below the sewage works. Absolute heights like under.py: street 0, tunnel floor -19."""
import math
import numpy as np
from mb import Piece
from props import prop
from works import beam, TAU
from under import F, TOP, B, K, ST, DK, shell, lamp, rail, flight


@prop
def Mushrooms(p, rng):
    """clump of glowing fungus"""
    for i in range(6):
        x, y, h = rng.uniform(-1.8, 1.8), rng.uniform(-1.8, 1.8), rng.uniform(.8, 2.8)
        r = h * .45
        p.tube('Stucco:cream', [(x, y, 0), (x + .1, y, h)], .14 * h ** .5, 6)
        with p.at(x + .1, y, h):
            p.lathe('Stucco:blue', [(r, 0), (r * .8, r * .45), (r * .3, r * .7), (0, r * .74)], 9), p.lathe('Glow', [(0, -.02), (r * .9, 0)][::-1], 9)


@prop
def Coffin(p, rng):
    """stone coffin, lid pushed aside"""
    p.box('Stone', -1.9, -3.8, 0, 1.9, 3.8, 2.6, '', True), p.box('Stucco:dark', -1.4, -3.3, 2.61, 1.4, 3.3, 2.63)
    with p.at(.9, .3, 2.65, 11):
        p.box('Stone', -2, -4, 0, 2, 4, .6)
    p.solid(-1.4, -4, 2.6, 3.4, 4.2, 3.2)


@prop
def RowBoat(p, rng):
    """smugglers' boat, 13 long along x"""
    X = [-6.5, -4, 0, 4, 6.5]
    W = [1.1, 2, 2.3, 1.9, .1]
    for g, m in ((1, 'Wood:old'), (-1, 'Wood:brown')):
        for i in range(4):
            for s in (-1, 1):
                p.poly(m, [(X[i], s * W[i] * .6, .2 + g * .06), (X[i + 1], s * W[i + 1] * .6, .2 + g * .06), (X[i + 1], s * (W[i + 1] - .1 * g), 1.9), (X[i], s * (W[i] - .1 * g), 1.9)], (0, -s * g, .4 * g))
            p.poly(m, [(X[i], -W[i] * .6, .2 + g * .06), (X[i + 1], -W[i + 1] * .6, .2 + g * .06), (X[i + 1], W[i + 1] * .6, .2 + g * .06), (X[i], W[i] * .6, .2 + g * .06)], (0, 0, g))
    for x in (-3, 1.4):
        p.box('Wood', x - .5, -1.9, 1.3, x + .5, 1.9, 1.5)
    p.solid(-6, -1.8, 0, 6, 1.8, 1.6)


def smugglers():
    """black market 140 x 84: a canal through the middle with plank bridges, shacks on two floors, back rooms behind brick walls"""
    p, rng = Piece('SmugglersDen'), np.random.default_rng(61)
    X, Y = 70., 42.
    shell(p, X, Y, F, TOP, dict(E=[0], W=[0]), 'Brick:red', None, K)
    for s in (-1, 1):
        a, b = sorted((s * 2.6, s * Y))
        p.rect('Walk', -X, a, X, b, F), p.solid(-X, a, F - 1.5, X, b, F), p.poly(K, [(-X, s * 2.6, F - 1.6), (X, s * 2.6, F - 1.6), (X, s * 2.6, F), (-X, s * 2.6, F)], (0, -s, 0))
    p.rect('Water', -X, -2.6, X, 2.6, F - .7), p.rect('Stucco:dark', -X, -2.6, X, 2.6, F - 1.6), p.solid(-X, -2.6, F - 1.9, X, 2.6, F - .4)
    for x in (-44, -10, 30, 56):                             # plank bridges
        p.box('Wood:old', x - 2, -3.4, F, x + 2, 3.4, F + .3, '', True)
    for x in np.arange(-56, 57, 28):                         # pillars and ribs
        for y in (-22, 22):
            p.box('Brick:red', x - 1.6, y - 1.6, F, x + 1.6, y + 1.6, TOP - 1.6, 'zZ', True), p.box('Stone', x - 2, y - 2, F, x + 2, y + 2, F + 1.4)
        beam(p, K, (x, -Y, TOP - .8), (x, Y, TOP - .8), 1.6)
    # north: upper floor on posts all along the wall, 8 above the floor
    Z = F + 8.2
    p.box('Wood:old', -56, 30, Z - .9, 62, Y, Z, '', True), p.rect('Parquet', -56, 30, 62, Y, Z + .03)
    for x in np.linspace(-55, 61, 9):
        p.box('Wood:bark', x - .35, 30.2, F, x + .35, 30.9, Z - .9, '', True)
    rail(p, (-56, 30.1), (-34, 30.1), Z), rail(p, (-28, 30.1), (36, 30.1), Z), rail(p, (42, 30.1), (62, 30.1), Z), rail(p, (62, 30.1), (62, Y), Z), rail(p, (-56, 30.1), (-56, Y), Z)
    for x0, s in ((-34, 1), (42, -1)):                       # two stairs up, along the edge
        a = x0 if s > 0 else x0 - 6
        p.box('Wood:old', a, 25.4, Z - .9, a + 6, 30, Z, '', True)
        flight(p, x0 + (6 if s > 0 else -6), x0 + s * 18, 25.6, 29.8, Z, F)
        rail(p, (a, 25.5), (a + 6, 25.5), Z), rail(p, (x0, 25.5), (x0, 30), Z)
    # shacks below the upper floor: tin and board walls, open to the market
    for i, x in enumerate((-42, -28, -14, 0, 14, 28, 48)):
        p.box(('Wood:old', 'Rust:rust', 'Wood', 'Rust:teal')[i % 4], x - .2, 32, F, x + .2, Y, Z - .9, '', True)
    for i, (x, c) in enumerate(((-35, 'Stucco:rose'), (-7, 'Rust:teal'), (7, 'Rust:yellow'), (21, 'Stucco:green'))):     # cloth over the counters
        p.poly(c, [(x - 6, 30, Z - 1.2), (x + 6, 30, Z - 1.2), (x + 6, 25.6, Z - 2.8), (x - 6, 25.6, Z - 2.8)], (0, -2, 5)), p.poly(c, [(x - 6, 30, Z - 1.25), (x + 6, 30, Z - 1.25), (x + 6, 25.6, Z - 2.85), (x - 6, 25.6, Z - 2.85)], (0, 2, -5))
        p.box('Wood', x - 4, 31, F, x + 4, 32.6, F + 3.2, '', True)
    # south: gambling room, boss and strong room
    p.wall('x', -18, 1, -X, 40, F, TOP, [(-62, -57, F, F + 8.4), (-36, -22, F + 3, F + 8.4), (-10, -4.6, F, F + 8.4), (22, 27, F, F + 8.4)], 'Stucco:rose', 'Brick:red', 'Wood:brown')
    p.wall('y', -16, 1, -Y, -18.5, F, TOP, [(-33, -28, F, F + 8.4)], 'Stucco:rose', 'Stucco:rose', 'Wood:brown'), p.wall('y', 12, 1, -Y, -18.5, F, TOP, [(-37, -32, F, F + 8.4)], 'Stucco:rose', 'Stucco:green', 'Wood:brown')
    p.wall('y', 40, 1, -Y, -18, F, TOP, [(-33, -28, F, F + 8.4)], 'Stucco:green', 'Brick:red', 'Wood:brown')
    p.rect('Tiles:sand', -X + .6, -Y + .6, 39.4, -18.6, F + .03)
    p.box('Wood:brown', -52, -40, F, -36, -37.6, F + 3.4, '', True), p.box('Stone', -52.4, -40.4, F + 3.4, -35.6, -37.2, F + 3.7)
    for x, y, l in ((-44, -28, 1), (-2, -30, 1), (26, -30, 0), (-42, 12, 1), (-14, 12, 0), (14, 12, 1), (42, 12, 1), (-28, -10, 1), (28, -10, 0), (55, -30, 1)):
        lamp(p, x, y, TOP, bool(l))
    for y in (14, 20):                                       # strings of light bulbs
        P = [(x, y, TOP - 3.4 - 1.5 * math.sin(math.pi * ((x + 56) % 28) / 28)) for x in np.arange(-56, 57, 4)]
        p.tube(DK, P, .05, 3, False)
        for q in P[1::2]:
            p.box('Glow', q[0] - .22, q[1] - .22, q[2] - .6, q[0] + .22, q[1] + .22, q[2])
    return p


def catacombs():
    """old burial vaults 84 x 84: arches in both directions, some walled up, niches with coffins, a chapel in the corner"""
    p, rng = Piece('Catacombs'), np.random.default_rng(62)
    X = 42.
    shell(p, X, X, F, TOP, dict(E=[0], N=[0]), 'Brick:sand', 'Walk', 'Brick:sand')
    C = [-32, -12, 12, 32]                                   # middles of the arches between the walls
    shut = {('x', -22): (-12,), ('x', 0): (32,), ('x', 22): (-32, 12), ('y', -22): (12,), ('y', 0): (-12,), ('y', 22): (-32,)}
    for (ax, pos), no in shut.items():
        O = [(c - 5, c + 5, F, F + 9.4, 4) for c in C if c not in no]
        p.wall(ax, pos, 3, -X, X, F, TOP, O, 'Brick:sand', 'Brick:sand', 'Stone')
    for i in range(3):
        for s in (-1, 1):
            for v in (-32, -12, 12, 32):
                if (s > 0 and abs(v) < 20) or i != 1:
                    continue
                p.box('Stucco:dark', min(s * 41.4, s * 41.5), v - 3.4, F + 3, max(s * 41.4, s * 41.5), v + 3.4, F + 6.4, 'xX')
    for k in range(44):                                      # skulls on ledges
        s = k % 4
        v, z = rng.uniform(-38, 38), F + (3.0 if k % 3 else 5.9)
        if abs(v) < 9 and s in (0, 1):
            continue
        q = ((41, v), (v, 41), (-41, v), (v, -41))[s]
        with p.at(*q, z + .55):
            p.lathe('Stucco:cream', [(0, -.5), (.42, -.3), (.55, .1), (.35, .48), (0, .55)], 7)
    for s, (a, b, c, d) in enumerate(((40, 10, 41.4, 40), (10, 40, 40, 41.4), (-41.4, -40, -40, 40), (-40, -41.4, 40, -40))):
        for z in (3, 5.9):
            p.box('Stone', a, b, F + z - .3, c, d, F + z)
    for x, y in ((-32, 32), (-12, -12), (12, 10), (32, -32), (-32, -10), (10, 32)):     # candles
        for i in range(5):
            u, v, h = x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), rng.uniform(.5, 1.4)
            p.tube('Stucco:cream', [(u, v, F), (u, v, F + h)], .14, 5), p.box('Glow', u - .07, v - .07, F + h, u + .07, v + .07, F + h + .3)
    for x, y, l in ((32, 0, 1), (-12, 32, 1), (12, -32, 0), (-32, -32, 1), (0, 11, 0)):
        lamp(p, x if x else 12, y if y else 12, TOP, bool(l))
    # altar in the south west vault
    p.box('Stone', -38, -39.6, F, -26, -34, F + .8, '', True), p.box('Stone', -35, -39, F + .8, -29, -36.6, F + 4, '', True), p.box('Wood:brown', -32.3, -39.4, F + 4, -31.7, -39, F + 9.6), p.box('Wood:brown', -33.9, -39.4, F + 7.4, -30.1, -39, F + 8)
    return p


def cave():
    """natural cave 84 x 84 behind a broken tunnel wall: glowing fungus, stone pillars, a ledge with a way up, a pool"""
    p, rng = Piece('MushroomCave'), np.random.default_rng(63)
    X = 42.
    shell(p, X, X, F, TOP, dict(E=[0], W=[0]), B, 'Ground', None)
    n = 40
    def R(t):                                                # how far the rock stands from the middle
        side = min(abs(math.sin(t / 2)), abs(math.cos(t / 2)))     # 0 at the two tunnel mouths
        return 41.5 if side < .2 else 33 + 3 * math.sin(3 * t + 1) + 2 * math.sin(7 * t)
    P = [(R(TAU * i / n) * math.cos(TAU * i / n), R(TAU * i / n) * math.sin(TAU * i / n)) for i in range(n)]
    Z = [(0, 0), (4, 1.2), (9, .4), (14.4, -6)]
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        for (z0, k0), (z1, k1) in zip(Z, Z[1:]):
            g = lambda q, k, j: (q[0] * (1 + (k + .7 * math.sin(j * 2.3 + k)) / 40), q[1] * (1 + (k + .7 * math.sin(j * 2.3 + k)) / 40))
            q = [(*g(a, k0, i), F + z0), (*g(b, k0, (i + 1) % n), F + z0), (*g(b, k1, (i + 1) % n), F + z1), (*g(a, k1, i), F + z1)]
            m = (-(a[0] + b[0]), -(a[1] + b[1]), 0)
            p.poly('Concrete', q[:3], m), p.poly('Concrete', [q[0], q[2], q[3]], m)
        t = math.atan2(a[1] + b[1], a[0] + b[0])
        r = math.hypot(a[0] + b[0], a[1] + b[1]) / 2
        if min(abs(math.sin(t / 2)), abs(math.cos(t / 2))) >= .2:
            for d in (2.6, 6.6):
                x, y = (r + d) * math.cos(t), (r + d) * math.sin(t)
                if max(abs(x), abs(y)) < 43:
                    p.solid(x - 2.6, y - 2.6, F, x + 2.6, y + 2.6, TOP)
    for i in range(7):                                       # rough ceiling
        for j in range(7):
            x0, y0 = -42 + 12 * i, -42 + 12 * j
            h = lambda u, v: TOP - .2 - 1.6 * abs(math.sin(u * .21 + v * .13) * math.cos(v * .17))
            q = [(u, v, h(u, v)) for u, v in ((x0, y0), (x0 + 12, y0), (x0 + 12, y0 + 12), (x0, y0 + 12))]
            p.poly('Concrete', q[:3], (0, 0, -1)), p.poly('Concrete', [q[0], q[2], q[3]], (0, 0, -1))
    p.solid(-X, -X, TOP, X, X, TOP + .6)
    for x, y, r in ((-14, 11, 2.6), (10, -14, 3), (17, 15, 2.2), (-20, -12, 2.4)):     # pillars that grew together
        with p.at(x, y, F):
            p.lathe('Concrete', [(r * 1.5, 0), (r, 2), (r * .55, 6), (r * .7, 9), (r * 1.6, 14)], 10)
        p.solid(x - r, y - r, F, x + r, y + r, TOP)
    for k in range(46):                                      # stalactites and stalagmites
        t, d = rng.uniform(0, TAU), rng.uniform(8, 31)
        x, y, h, r = d * math.cos(t), d * math.sin(t), rng.uniform(1.2, 4.4), rng.uniform(.3, .8)
        up = k % 3 == 0 and abs(y) > 8
        with p.at(x, y, F if up else TOP - .3):
            p.lathe('Concrete', [(r, 0), (r * .5, h * .5), (0, h)] if up else [(0, -h), (r * .5, -h * .5), (r, 0)], 7)
        if up:
            p.solid(x - r * .6, y - r * .6, F, x + r * .6, y + r * .6, F + h * .7)
    with p.at(2, 20, 0):
        p.lathe('Water', [(8, F + .05), (0, F + .06)], 18), p.lathe('Concrete', [(9.2, F), (8.6, F + .3), (7.8, F + .04)], 18)
    # ledge in the south with a slope up
    H = F + 5.4
    p.rect('Felt', -12, -31, 22, -21, H), p.poly('Concrete', [(-12, -21, F), (22, -21, F), (22, -21, H), (-12, -21, H)], (0, 1, 0)), p.solid(-12, -33, F, 22, -21, H), p.poly('Concrete', [(22, -31, F), (22, -21, F), (22, -21, H), (22, -31, H)], (1, 0, 0))
    p.poly('Concrete', [(-24, -27, F), (-12, -27, H), (-12, -21, H), (-24, -21, F)], (-5.4, 0, 12)), p.poly('Concrete', [(-24, -21, F), (-12, -21, H), (-12, -21, F)], (0, 1, 0)), p.ramp(-24, -27, F, -12, -21, H, '+x')
    for x, y, l in ((-34, 0, 1), (34, 0, 0)):
        lamp(p, x, y, TOP - 2, bool(l))
    return p
