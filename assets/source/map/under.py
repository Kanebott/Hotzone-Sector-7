"""Underground: tunnel pieces on a 28 grid and big halls. All heights are absolute: street 0, tunnel floor -19."""
import math
import numpy as np
from mb import Piece
from props import prop, tunnel
from works import beam, TAU
from facade import U, block, frame

F, TOP, B, K, ST, DK = -19., -4.6, 'Brick:white', 'Concrete', 'Rust:steel', 'Rust:dark'


def lamp(p, x, y, z, lit, up=(0, 0, 1)):
    """caged ceiling lamp"""
    with p.at(x, y, z):
        p.box(DK, -.7, -.7, -.3, .7, .7, 0, ''), p.lathe('Glow' if lit else 'Glass', [(0, -1.1), (.4, -.95), (.5, -.3)], 8)
        for i in range(4):
            a = i * TAU / 4 + .4
            p.tube(DK, [(.6 * math.cos(a), .6 * math.sin(a), -.3), (.55 * math.cos(a), .55 * math.sin(a), -1), (0, 0, -1.25)], .04, 3, False)


def rail(p, a, b, z, solid=True):
    """railing along x or y from a to b"""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(1, round(L / 7))
    for h in (1.9, 3.5):
        p.tube('Rust:yellow', [(*a, z + h), (*b, z + h)], .1, 4, False)
    for i in range(n + 1):
        x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
        p.tube('Rust:yellow', [(x, y, z), (x, y, z + 3.5)], .11, 4, False)
    if solid:
        p.solid(min(a[0], b[0]) - .15, min(a[1], b[1]) - .15, z, max(a[0], b[0]) + .15, max(a[1], b[1]) + .15, z + 3.5)


def flight(p, xt, xb, y0, y1, zt, zb):
    """steel stairs along x: top at xt, bottom at xb"""
    n = round((zt - zb) / .9)
    s = 1 if xb > xt else -1
    for i in range(n):
        x, z = xt + (xb - xt) * (i + .5) / n, zt - (zt - zb) * (i + .5) / n
        w = abs(xb - xt) / n / 2 + .12
        p.box(ST, x - w, y0, z - .15, x + w, y1, z + .05)
    for y in (y0, y1):
        beam(p, DK, (xt, y, zt - .3), (xb, y, zb), .35)
        for h in (1.9, 3.5):
            beam(p, 'Rust:yellow', (xt, y, zt + h), (xb, y, zb + h), .1)
        for i in range(5):
            t = i / 4
            x, z = xt + (xb - xt) * t, zt - (zt - zb) * t
            p.tube('Rust:yellow', [(x, y, z), (x, y, z + 3.5)], .1, 4, False)
    p.ramp(min(xt, xb), y0, zb, max(xt, xb), y1, zt, '-x' if s > 0 else '+x')


def shell(p, X, Y, z0, z1, doors, m, floor=None, roof=K):
    """four walls with tunnel mouths; doors = {'E': [offset], ...}"""
    for k, ax, pos, L in (('E', 'y', X, Y), ('W', 'y', -X, Y), ('N', 'x', Y, X), ('S', 'x', -Y, X)):
        ops = [(o - 7, o + 7, F, -6.5, 5.5) for o in doors.get(k, ())]
        out = pos > 0
        p.wall(ax, pos, 1, -L - .5, L + .5, z0, z1, ops, *((m, '-') if out else ('-', m)), 'Stone')
        for o in doors.get(k, ()):                           # stone ring and end of the water channel
            s = 1 if out else -1
            q = [(o - 7, F - 1.7), (o + 7, F - 1.7), (o + 7, F), (o - 7, F)]
            p.poly(K, [(pos + s * .45, u, z) if ax == 'y' else (u, pos + s * .45, z) for u, z in q], (s, 0, 0) if ax == 'y' else (0, s, 0))
            i = pos - s * .7
            arc = [(o + 7.5 * math.cos(math.pi * j / 10), -12 + 6 * math.sin(math.pi * j / 10)) for j in range(11)]
            pts = [(o + 7.5, F)] + arc + [(o - 7.5, F)]
            p.tube('Stone', [(i, u, z) if ax == 'y' else (u, i, z) for u, z in pts], .75, 6, False)
    if floor:
        p.rect(floor, -X, -Y, X, Y, z0), p.solid(-X, -Y, z0 - 1.5, X, Y, z0)
    if roof:
        p.rect(roof, -X, -Y, X, Y, z1, -1), p.solid(-X, -Y, z1, X, Y, z1 + .5)


# ---------- grid pieces ----------
def node(sig):
    """28 x 28 piece where tunnels meet. sig: sides E N W S; o = open, x = wall, d = door to the stairs, g = grate"""
    p, rng = Piece('Node_' + sig), np.random.default_rng(sum(ord(c) * 7 ** i for i, c in enumerate(sig)))
    C, k = -5.6, 8
    arc = [(7 * math.cos(math.pi * i / k), -12 + 5.5 * math.sin(math.pi * i / k)) for i in range(k + 1)]
    for i, c in enumerate(sig):
        with p.at(rot=90 * i):                               # this side looks to +x
            if c == 'o':
                for s in (-1, 1):
                    p.poly(B, [(7, s * 7, F), (14, s * 7, F), (14, s * 7, -12), (7, s * 7, -12)], (0, -s, 0)), p.rect(K, 7, min(s * 7, s * 2.6), 14, max(s * 7, s * 2.6), F)
                    p.poly(K, [(2.6, s * 2.6, F - 1.6), (14, s * 2.6, F - 1.6), (14, s * 2.6, F), (2.6, s * 2.6, F)], (0, -s, 0))
                    p.solid(7, min(s * 7, s * 8), F, 14, max(s * 7, s * 8), -5.4), p.solid(7, min(s * 7, s * 2.6), F - 1, 14, max(s * 7, s * 2.6), F)
                for (a, b), (e, d) in zip(arc, arc[1:]):
                    p.poly(B, [(7, a, b), (7, e, d), (14, e, d), (14, a, b)], (0, -(a + e), -22 - b - d)), p.poly('Stone', [(7, a, b), (7, e, d), (7, e, C), (7, a, C)], (-1, 0, 0))
                p.rect('Water', 2.6, -2.6, 14, 2.6, F - .7), p.rect('Stucco:dark', 2.6, -2.6, 14, 2.6, F - 1.6), p.solid(2.6, -2.6, F - 1.4, 14, 2.6, F - .4), p.solid(7, -7, -6.4, 14, 7, -5.4)
                p.tube('Stone', [(6.8, 6.9, F)] + [(6.8, a * .985, b) for a, b in arc] + [(6.8, -6.9, F)], .4, 5, False)
            else:
                p.rect(K, 2.6, -2.6, 7, 2.6, F), p.poly(K, [(2.6, -2.6, F - 1.6), (2.6, 2.6, F - 1.6), (2.6, 2.6, F), (2.6, -2.6, F)], (-1, 0, 0)), p.solid(2.6, -2.6, F - 1, 7, 2.6, F)
                if c == 'd':
                    p.wall('y', 7.5, 1, -7, 7, F, C, [(-5, 5, F, -9)], B, '-', K)
                    p.poly(B, [(8, -5, -9), (8, 5, -9), (8, 5, -4.6), (8, -5, -4.6)], (1, 0, 0))      # above the opening, seen from the stairs
                    p.box('Rust:yellow', 6.9, -4, -8.4, 7, 4, -7, 'x')
                elif c == 'g':                               # outfall: round mouth with bars and daylight far behind
                    p.wall('y', 7.5, 1, -7, 7, F, C, [(-5, 5, F, -8, 4.9)], B, B, 'Stone')
                    p.poly('Stucco:dark', [(13.5, -5, F), (13.5, 5, F), (13.5, 5, C), (13.5, -5, C)], (-1, 0, 0)), p.rect('Water', 7, -5, 13.5, 5, F + .1)
                    for s in (-1, 1):
                        p.poly(B, [(8, s * 5, F), (13.5, s * 5, F), (13.5, s * 5, C), (8, s * 5, C)], (0, -s, 0))
                    p.rect(B, 8, -5, 13.5, 5, C, -1)
                    for j in range(-4, 5):
                        if j not in (0, 1):                  # two bars are cut out
                            p.tube(DK, [(8.2, j * 1.05, F), (8.2, j * 1.05, -8)], .16, 5, False)
                    p.solid(8, -5, F, 8.6, 5, -6)
                else:
                    p.wall('y', 7.5, 1, -7, 7, F, C, (), B, '-', B)
                    n = int(rng.integers(3))
                    if n == 0:                               # valve station
                        p.tube('Rust:teal', [(6.2, -4, F), (6.2, -4, C)], .7, 10, False), p.tube('Rust:teal', [(6.2, 4, F), (6.2, 4, C)], .5, 10, False), p.tube('Rust:teal', [(6.2, -4, -14), (6.2, 4, -14)], .5, 8, False)
                        with p.at(5.4, 0, -14, roll=-90):
                            p.tube('Rust:wine', [(1.2 * math.cos(a), 1.2 * math.sin(a), .5) for a in np.linspace(0, TAU, 13)], .12, 5, False)
                            for a in range(3):
                                with p.at(rot=a * 60):
                                    p.box('Rust:wine', -1.2, -.08, .42, 1.2, .08, .58)
                    elif n == 1:                             # switch box
                        p.box('Rust:olive', 6.2, -1.8, -16, 7, 1.8, -11.4), p.box('Rust:yellow', 6.15, -.5, -13.2, 6.2, .5, -12.2, 'X'), p.tube(DK, [(6.8, 0, -11.4), (6.8, 0, C)], .15, 4, False)
                    else:
                        p.decal(3, (6.95, 0, -15.5), (0, 3, 0), (0, 0, 3))
            p.rect(K, 2.6, 2.6, 7, 7, F), p.solid(2.6, 2.6, F - 1, 7, 7, F)
            for q in (0,):                                   # kerbs of the corner
                pass
    p.rect('Water', -2.6, -2.6, 2.6, 2.6, F - .7), p.rect('Stucco:dark', -2.6, -2.6, 2.6, 2.6, F - 1.6), p.solid(-2.6, -2.6, F - 1.4, 2.6, 2.6, F - .4)
    p.rect(K, -7, -7, 7, 7, C, -1), p.solid(-7, -7, C, 7, 7, C + 1)
    lamp(p, 4.6, 4.6, C, sig != 'oxox' and rng.random() < .75)
    p.decal((9, 14, 3)[int(rng.integers(3))], (-4.8, 4.8, F + .04), (2, 0, 0), (0, 2, 0))
    return p


def pipeway(v):
    """straight tunnel variants along x: 0 lamp and cables, 1 roots and rubble"""
    p, rng = Piece('Tunnel%s' % 'AB'[v]), np.random.default_rng(50 + v)
    with p.at(rot=90):
        tunnel(p, -14, 14)
        for y in (-13.8, 0):
            for s in (-1, 1):
                p.box(K, min(s * 7, s * 6.4), y - .6, F, max(s * 7, s * 6.4), y + .6, -12, 'zZ')
    if v == 0:
        lamp(p, 0, 0, -6.5, True)
        for i in range(3):
            z = -11.2 + i * .5
            p.tube(DK, [(-14, -6.7, z), (-7, -6.6, z - .25), (0, -6.7, z), (7, -6.6, z - .25), (14, -6.7, z)], .12, 4, False)
        p.tube(DK, [(0, -6.6, -10.4), (0, -4, -7.6), (0, 0, -6.6)], .08, 4, False)
        p.box('Wood', 6, -2.9, F, 9, 2.9, F + .25, '', True)
    else:
        for i in range(9):                                   # roots through a hole in the vault
            a, L = rng.uniform(0, TAU), rng.uniform(2, 6)
            x, y = 3 + 1.6 * math.cos(a), 1.6 * math.sin(a)
            p.tube('Wood:bark', [(x, y, -6.2), (x + rng.uniform(-.6, .6), y + rng.uniform(-.6, .6), -6.5 - L * .5), (x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), -6.5 - L)], [.2, .13, .04], 5)
        p.rect('Ground', 1, -2, 5, 2, -6.6, -1)
        for i in range(14):
            x, y, q = rng.uniform(-3, 9), rng.uniform(3.4, 6.4), rng.uniform(.4, 1.1)
            with p.at(x, y, F, rng.uniform(0, 90), 0, rng.uniform(-25, 25)):
                p.box(B, -q, -q * .5, -.2, q, q * .5, q * .7)
        p.solid(-2, 5, F, 8, 7, F + 1)
        p.decal(3, (-8, -6.95, -15), (3, 0, 0), (0, 0, 3))
    return p


# ---------- halls ----------
def waterhall():
    """flood chamber 140 x 84, floor 27 below the walkway, giant pillars"""
    p, rng = Piece('WaterHall'), np.random.default_rng(5)
    X, Y, D, w = 70., 42., -46., 9.
    shell(p, X, Y, D, TOP, dict(E=[0], W=[0], N=[0], S=[0]), K, K)
    p.rect('Water', -X, -Y, X, Y, D + .5)
    for a, b, c, d in ((-X, -Y, X, -Y + w), (-X, Y - w, X, Y), (-X, -Y + w, -X + w, Y - w), (X - w, -Y + w, X, Y - w)):
        p.box(K, a, b, F - 1.4, c, d, F, '', True)
    for i in range(-4, 5):                                   # brackets below the walkway, ribs on the walls
        for s in (-1, 1):
            x = i * 16.
            p.poly(K, [(x - .8, s * Y, F - 1.4), (x - .8, s * (Y - w), F - 1.4), (x - .8, s * Y, F - 9)], (-1, 0, 0)), p.poly(K, [(x + .8, s * Y, F - 1.4), (x + .8, s * (Y - w), F - 1.4), (x + .8, s * Y, F - 9)], (1, 0, 0)), p.poly(K, [(x - .8, s * (Y - w), F - 1.4), (x + .8, s * (Y - w), F - 1.4), (x + .8, s * Y, F - 9), (x - .8, s * Y, F - 9)], (0, -s, -1))
            p.box(K, x - .9, min(s * Y, s * (Y - 1.2)), D, x + .9, max(s * Y, s * (Y - 1.2)), F - 1.4, 'zZ')
    top, bot = 22., -8.
    rail(p, (-X + w, -Y + w), (-top, -Y + w), F), rail(p, (-top + 4, -Y + w), (X - w, -Y + w), F), rail(p, (-X + w, Y - w), (top - 4, Y - w), F), rail(p, (top, Y - w), (X - w, Y - w), F)
    rail(p, (-X + w, -Y + w), (-X + w, Y - w), F), rail(p, (X - w, -Y + w), (X - w, Y - w), F)
    for s in (-1, 1):                                        # landing and stairs to the bottom
        a, b = sorted((s * (Y - w), s * (Y - w - 6)))
        x0, x1 = sorted((s * top, s * (top - 4)))
        p.box(ST, x0, a, F - .5, x1, b, F, '', True)
        flight(p, s * (top - 4), s * (top - 4 - 33), a, b, F, D)
        rail(p, (s * top, s * (Y - w)), (s * top, s * (Y - w - 6)), F), rail(p, (x0, s * (Y - w - 6)), (x1, s * (Y - w - 6)), F)
    for x in (-45, -15, 15, 45):                             # pillars with rounded ends
        for y in (-12, 12):
            q = [(x + dx + 2.6 * math.cos(a), y + dy + 2.6 * math.sin(a)) for dx, dy, a0 in ((0, 5, 0), (0, -5, math.pi)) for a in np.linspace(a0, a0 + math.pi, 7)]
            for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
                n = (d - b, a - c, 0)
                p.poly(K, [(a, b, D), (c, d, D), (c, d, -8), (a, b, -8)], n), p.poly(K, [(a, b, -8), (c, d, -8), (x + (c - x) * 1.5, y + (d - y) * 1.3, TOP), (x + (a - x) * 1.5, y + (b - y) * 1.3, TOP)], (n[0], n[1], -2))
                p.poly('Stucco:green', [(a + n[0] * .02, b + n[1] * .02, D), (c + n[0] * .02, d + n[1] * .02, D), (c + n[0] * .02, d + n[1] * .02, D + 5), (a + n[0] * .02, b + n[1] * .02, D + 5)], n)
            p.solid(x - 2.6, y - 7, D, x + 2.6, y + 7, TOP)
            s = -1 if y < 0 else 1
            p.box('Rust:yellow', x - 2.62, y - 1.5, -27, x + 2.62, y + 1.5, -24, 'zZyY')
            with p.at(x, y + s * 7.7, -16):
                p.box(DK, -1.2, -.4, -.8, 1.2, .4, .8), p.box('Glow' if rng.random() < .7 else 'Glass', -1, min(s * .4, s * .5), -.6, 1, max(s * .4, s * .5), .6, 'zZxX')
    for x in (-30, 0, 30):
        beam(p, K, (x, -Y, TOP - 1.4), (x, Y, TOP - 1.4), 2.6)
        for y in (-37.5, 37.5):
            lamp(p, x + 6, y, TOP, x != 0)
    for s in (-1, 1):                                        # round inlet pipes with dribbling water
        for x in (-52, 38):
            with p.at(x, s * (Y - .4), -30, tilt=90 * s):
                p.lathe('Stone', [(5, -.2), (5, 1.4), (4.1, 1.4), (4.1, .2)], 18), p.lathe('Stucco:dark', [(4.1, .25), (0, .25)], 18)
            p.poly('Water', [(x - 1.6, s * (Y - 1.9), -34), (x + 1.6, s * (Y - 1.9), -34), (x + 2.2, s * (Y - 4), D), (x - 2.2, s * (Y - 4), D)], (0, -s, .2))
    for i in range(18):
        x, y, q = rng.uniform(-60, 60), rng.uniform(-28, 28), rng.uniform(.8, 2)
        with p.at(x, y, D, rng.uniform(0, 90), 0, rng.uniform(-20, 20)):
            p.box(K if i % 3 else 'Wood:old', -q, -q * .6, -.3, q, q * .6, q * .5)
    for i, x in enumerate((-56, -20, 34, 60)):
        p.decal((3, 10, 11, 3)[i], (x, Y - .56, -13), (-3, 0, 0), (0, 0, 3))
    return p


def bigpump(p, x, y, z, rng):
    with p.at(x, y, z):
        p.box(K, -5, -5, 0, 5, 5, 1.4, 'z', True), p.lathe('Rust:teal', [(4, 1.4), (4, 2.2), (3.2, 2.6), (3.2, 6.6), (3.9, 7), (3.9, 7.8), (2.4, 8.4), (2.2, 11.4)], 18), p.lathe('Rust:yellow', [(2.7, 11.4), (2.7, 17.4), (2.2, 18.4), (0, 18.6)], 16), p.solid(-3.2, -3.2, 1.4, 3.2, 3.2, 18.5)
        for i in range(12):
            a = i * TAU / 12
            with p.at(3.55 * math.cos(a), 3.55 * math.sin(a), 7.8):
                p.lathe(ST, [(.2, 0), (.2, .3), (0, .3)], 6)
            p.box('Rust:yellow', 2.68 * math.cos(a) - .12, 2.68 * math.sin(a) - .12, 12, 2.68 * math.cos(a) + .12, 2.68 * math.sin(a) + .12, 17)
        with p.at(0, -2.75, 14.6, tilt=90):
            p.lathe('Rust:white', [(.8, 0), (.8, .1), (0, .1)], 12)


def pumphall():
    """84 x 84, pumps stand 14 below the walkway"""
    p, rng = Piece('PumpHall'), np.random.default_rng(6)
    X, D, w = 42., -33., 9.
    shell(p, X, X, D, TOP, dict(E=[0], N=[0], S=[0]), 'Tiles:grey', K)
    for a, b, c, d in ((-X, -X, X, -X + w), (-X, X - w, X, X), (-X, -X + w, -X + w, X - w), (X - w, -X + w, X, X - w)):
        p.box(K, a, b, F - 1.2, c, d, F, '', True), p.rect('Tiles:sand', a, b, c, d, F + .02)
    q = X - w
    rail(p, (-q, -q), (-20, -q), F), rail(p, (-15, -q), (q, -q), F), rail(p, (-q, q), (q, q), F), rail(p, (-q, -q), (-q, q), F), rail(p, (q, -q), (q, -3), F), rail(p, (q, 3), (q, q), F)
    p.box(ST, -20, -q, F - .4, -15, -q + 6, F, '', True), flight(p, -15, 3, -q, -q + 6, F, D), rail(p, (-20, -q), (-20, -q + 6), F), rail(p, (-20, -q + 6), (-15, -q + 6), F)
    p.box(ST, -q, -3, F - .5, q, 3, F, '', True)             # bridge between the pumps
    for s in (-1, 1):
        rail(p, (-q, s * 3), (q, s * 3), F), beam(p, DK, (-q, s * 3, F - 1), (q, s * 3, F - 1), .7)
    p.solid(-q - .2, -3, F, -q + .2, 3, F + .1)
    for x in (-19, 0, 19):
        for y in (-15, 17):
            bigpump(p, x, y, D, rng)
            s = 1 if y > 0 else -1
            p.tube('Rust:teal', [(x + 3, y, D + 4.6), (x + 6.4, y, D + 4.6), (x + 6.4, y + s * 6, D + 4.6), (x + 6.4, s * X, D + 4.6)], 1.3, 12, False), p.solid(x + 5.2, min(y, s * X), D + 3.4, x + 7.6, max(y, s * X), D + 5.8) if s > 0 else None
            with p.at(x + 6.4, y + s * 7, D + 4.6, tilt=90):
                p.lathe(ST, [(1.9, -.3), (1.9, .3), (1.3, .3)], 12)
    for i in range(5):                                       # switch cabinets on the west walkway
        y = -20 + i * 5
        p.box('Rust:olive', -X + .5, y, F, -X + 2.6, y + 4.6, F + 8, 'z', True)
        for j in range(3):
            with p.at(-X + 2.6, y + 1 + j * 1.3, F + 6, roll=90):
                p.lathe('Rust:white', [(.5, 0), (.5, .1), (0, .1)], 10)
        p.box(('Rust:wine', 'Rust:yellow')[i % 2], -X + 2.6, y + 1.8, F + 3.6, -X + 2.9, y + 2.4, F + 4.6)
    p.box('Rust:yellow', -X + 1, -4, TOP - 3.4, X - 1, -2.4, TOP - 1.2), p.box('Rust:yellow', -X + 1, 2.4, TOP - 3.4, X - 1, 4, TOP - 1.2), p.box(DK, 6, -4.4, TOP - 1.2, 11, 4.4, TOP - .2)
    for x in (-24, 0, 24):
        for y in (-22, 22):
            lamp(p, x, y, TOP, (x, y) != (0, 22))
    p.decal(4, (10, 0, D + .05), (4, 0, 0), (0, 4, 0)), p.decal(9, (-12, 5, D + .05), (4, 0, 0), (0, 4, 0)), p.decal(3, (18, X - .56, -13), (-3, 0, 0), (0, 0, 3))
    return p


def basin():
    """old brick basin 140 x 84 under groin vaults"""
    p, rng = Piece('OldBasin'), np.random.default_rng(7)
    X, Y = 70., 42.
    shell(p, X, Y, F - 2.5, TOP, dict(E=[0], W=[0], S=[0]), B, None, None)
    p.solid(-X, -Y, TOP, X, Y, TOP + .5), p.solid(-X, -Y, F - 3, X, Y, F - 1.8), p.rect('Stucco:dark', -X, -Y, X, Y, F - 2.4), p.rect('Water', -X, -Y, X, Y, F - 1.1)
    for a, b, c, d in ((-X, -5, X, 5), (-5, -Y, 5, -5), (-X, -Y, -X + 5, -5), (-X, 5, -X + 5, Y), (X - 5, -Y, X, -5), (X - 5, 5, X, Y), (-X + 5, Y - 5, X - 5, Y), (-X + 5, -Y, -5, -Y + 5), (5, -Y, X - 5, -Y + 5)):
        p.box('Stone', a, b, F - 2.4, c, d, F, 'z', True)
    n = 8
    h = lambda u: -13 + 7.6 * math.sqrt(max(0, 1 - (u / 14) ** 2))
    for i in range(-2, 3):
        for j in range(-1, 2):
            G = [[(28 * i + 14 * u, 28 * j + 14 * v, max(h(14 * u), h(14 * v))) for v in (math.sin(math.pi / 2 * (2 * b / n - 1)) for b in range(n + 1))] for u in (math.sin(math.pi / 2 * (2 * a / n - 1)) for a in range(n + 1))]
            for a in range(n):
                for b in range(n):
                    q = [G[a][b], G[a + 1][b], G[a + 1][b + 1], G[a][b + 1]]
                    p.poly(B, q[:3], (28 * i - q[1][0], 28 * j - q[1][1], -9)), p.poly(B, [q[0], q[2], q[3]], (28 * i - q[1][0], 28 * j - q[1][1], -9))
            if (i + j) % 2 == 0:
                lamp(p, 28 * i, 28 * j, -5.4, rng.random() < .8)
    for i in range(-3, 4):
        for j in (-42, -14, 14, 42):
            x = min(max(28 * i - 14, -X), X)
            if i == 3:
                x = X
            with p.at(x, j, 0):
                p.box('Stone', -2.2, -2.2, F - 2.4, 2.2, 2.2, F + 1.2, 'z', True), p.lathe('Stone', [(1.9, F + 1.2), (1.6, F + 1.8), (1.45, -14.6)], 12), p.box('Stone', -2.3, -2.3, -14.6, 2.3, 2.3, -13.4), p.box(B, -1.9, -1.9, -13.4, 1.9, 1.9, -7.6, 'zZ'), p.solid(-1.4, -1.4, F, 1.4, 1.4, -10)
    for x, y in ((-28, 0), (28, 0)):                         # sluice wheels
        with p.at(x, 4, F):
            p.box(DK, -.5, -.5, 0, .5, .5, 3.4), p.tube('Rust:wine', [(1.4 * math.cos(a), 1.4 * math.sin(a), 3.6) for a in np.linspace(0, TAU, 15)], .14, 5, False), p.box('Rust:wine', -1.4, -.1, 3.5, 1.4, .1, 3.7), p.box('Rust:wine', -.1, -1.4, 3.5, .1, 1.4, 3.7), p.solid(-.6, -.6, 0, .6, .6, 3.6)
    return p


def metro():
    from exits import VAULT, STREET, W as SW              # the stairs from the street come through the middle vault
    """deep metro station 196 long: middle hall, two rows of columns, tracks 4.5 below the platform"""
    p, rng = Piece('MetroStation'), np.random.default_rng(8)
    X, Y, T = 98., 30., F - 4.5
    shell(p, X, Y, T, TOP, dict(E=[0], W=[0]), 'Tiles:grey', None, None)
    a, b = STREET
    for q in ((-X, -Y, a, Y), (b, -Y, X, Y), (a, -Y, b, -SW), (a, SW, b, Y)):
        p.solid(*q[:2], TOP, *q[2:], TOP + .5)
    p.solid(-X, -Y, T - 1.5, X, Y, T), p.rect(K, -X, -Y, X, Y, T)
    p.box('Stone', -X, -14, T, X, 14, F, 'zZxX', True), p.rect('Tiles:sand', -X, -11, X, 11, F + .01), p.rect('Stone', -X, 11, X, 14, F + .01), p.rect('Stone', -X, -14, X, -11, F + .01)
    k = 8
    for y0, y1, r in ((-10, 10, 6.6), (10, 30, 5.6), (-30, -10, 5.6)):   # three vaults
        c, w = (y0 + y1) / 2, (y1 - y0) / 2
        A = [(c - w * math.cos(math.pi * i / k), -12 + r * math.sin(math.pi * i / k)) for i in range(k + 1)]
        for (a, b), (e, d) in zip(A, A[1:]):
            for u0, u1 in ((-X, VAULT[0]), (VAULT[1], X)) if c == 0 and abs(a + e) < 11.5 else ((-X, X),):
                p.poly('Stucco:white', [(u0, a, b), (u1, a, b), (u1, e, d), (u0, e, d)], (0, c - (a + e) / 2, -20 - (b + d) / 2 + 6))
        for i in range(15):                                  # ribs
            x = -X + 7 + i * 13.14
            for R in (A[:3], A[6:]) if c == 0 and VAULT[0] - .5 < x < VAULT[1] + .5 else (A,):
                p.tube('Stucco:cream', [(x, a * .999, b - .1) for a, b in R], .4, 5, False)
        for x, s in ((-X + .56, 1), (X - .56, -1)):          # end walls above the vault stay hidden; dark tunnel mouths for the trains
            if c:
                p.poly('Stucco:dark', [(x, c - 7, T), (x, c + 7, T), (x, c + 7, -12)] + [(x, c + 7 * math.cos(t), -12 + 4 * math.sin(t)) for t in np.linspace(.3, math.pi - .3, 6)] + [(x, c - 7, -12)], (s, 0, 0))
                p.tube('Stone', [(x, c + 7.4, T), (x, c + 7.4, -12)] + [(x, c + 7.4 * math.cos(t), -12 + 4.4 * math.sin(t)) for t in np.linspace(.3, math.pi - .3, 6)] + [(x, c - 7.4, -12), (x, c - 7.4, T)], .6, 6, False)
    for s in (-1, 1):
        for i in range(14):                                  # columns
            x = -X + 7 + i * 14.15
            with p.at(x, s * 10, 0):
                p.box('Stone', -1.5, -1.5, F, 1.5, 1.5, F + 1.4, 'z'), p.box('Stone', -1.1, -1.1, F + 1.4, 1.1, 1.1, -13), p.box('Stone', -1.6, -1.6, -13, 1.6, 1.6, -11.6), p.solid(-1.2, -1.2, F, 1.2, 1.2, -9)
        p.box('Stone', -X, s * 10 - .9, -11.9, X, s * 10 + .9, -11.2, 'xX'), p.rect('Rust:yellow', -X, min(s * 13, s * 13.6), X, max(s * 13, s * 13.6), F + .03)
        for y in (16.5, 21.7):
            p.box(ST, -X, s * y - .2, T + .3, X, s * y + .2, T + 1, 'zxX')
        for i in range(48):
            p.box('Wood:old', -X + 2 + i * 4.1, s * 19.1 - 4.4, T, -X + 3.2 + i * 4.1, s * 19.1 + 4.4, T + .35, 'z')
        for i in range(7):                                   # mosaics on the track walls
            x = -84 + i * 28
            p.box('Rust:yellow', x - 6, min(s * 29.5, s * 29.2), -17, x + 6, max(s * 29.5, s * 29.2), -11.6), p.poly(('Rust:wine', 'Rust:teal', 'Stucco:blue')[i % 3], [(x - 5.6, s * 29.15, -16.6), (x + 5.6, s * 29.15, -16.6), (x + 5.6, s * 29.15, -12), (x - 5.6, s * 29.15, -12)], (0, -s, 0))
            with p.at(x, s * 29.1, -14.3, tilt=90 * s):
                p.lathe('Rust:cream', [(1.7, 0), (0, .05)], 5)
        p.ramp(-X + 1, *sorted((s * 14, s * 17.4))[:1], T, -X + 14, max(s * 14, s * 17.4), F, '-x')
        for i in range(8):                                   # steps from the track bed
            a, b = sorted((s * 14, s * 17.4))
            p.box(K, -X + 1 + i * 1.6, a, T, -X + 2.7 + i * 1.6, b, F - .5 - i * .55, 'z')
    for i in range(7):                                       # chandeliers
        x = -84 + i * 28
        if VAULT[0] < x < VAULT[1]:
            continue
        with p.at(x, 0, -8.6):
            p.tube('Rust:yellow', [(0, 0, 3), (0, 0, 0)], .12, 5, False), p.tube('Rust:yellow', [(1.7 * math.cos(a), 1.7 * math.sin(a), 0) for a in np.linspace(0, TAU, 15)], .16, 5, False)
            for j in range(5):
                a = j * TAU / 5
                with p.at(1.7 * math.cos(a), 1.7 * math.sin(a), 0):
                    p.lathe('Glow' if i % 2 == 0 and j < 3 else 'Glass', [(0, -.9), (.45, -.5), (.2, .1)], 8)
    for i in range(6):
        p.decal((9, 14, 3, 4)[i % 4], (rng.uniform(-90, 90), rng.uniform(-7, 7), F + .05), (3, 0, 0), (0, 3, 0))
    return p


@prop
def MetroCar(p, rng):
    """metro carriage 56 long, floor 0 (= platform), open doors on -y"""
    L, W, h = 28., 4.8, 9.
    r, c = 'Rust:teal', 'Rust:cream'
    for x in (-19, 19):
        p.box(DK, x - 5, -3.4, -3, x + 5, 3.4, -.8)
        for d in (-3, 3):
            for s in (-1, 1):
                with p.at(x + d, s * 2.6, -2.2, tilt=-90 * s):
                    p.lathe(ST, [(1.3, 0), (1.3, .5), (.3, .6), (0, .6)], 12)
    p.box(DK, -L, -W, -.9, L, W, 0), p.rect('Wood:old', -L, -W, L, W, .02), p.solid(-L, -W, -3.4, L, W, 0)
    D = [(-20, -15), (-2.5, 2.5), (15, 20)]
    win = [(-14, -9.4), (-8.4, -3.6), (3.6, 8.4), (9.4, 14)]
    for rot in (0, 180):
        with p.at(rot=rot):
            ops = [(a, b, 0 if rot == 0 else 3, 7.2) for a, b in D] + [(a, b, 3.2, 6.8) for a, b in win]
            p.wall('x', -W + .15, .3, -L, L, -.8, h - 1, ops, r, c, c)
            for a, b, z0, z1 in ops:
                if z0:
                    with p.at((a + b) / 2, -W + .15, z0):
                        frame(p, c, -(b - a) / 2, 0, (b - a) / 2, z1 - z0, -.25, .2, .2)
                        if rng.random() < .75:
                            p.poly('Glass', [(-(b - a) / 2, 0, 0), ((b - a) / 2, 0, 0), ((b - a) / 2, 0, z1 - z0), (-(b - a) / 2, 0, z1 - z0)], (0, -1, 0))
            for a, b in ((-L, -20), (-15, -2.5), (2.5, 15), (20, L)):
                p.box(c, a, -W - .08, 2, b, -W, 2.7, 'Y')
        p.wall('y', 0, .01, 0, 0, 0, 0, (), '-', '-', '-') if 0 else None
        with p.at(rot=rot):
            p.wall('y', L - .15, .3, -W, W, -.8, h - 1, [(-3.6, -1.6, 3.4, 6.8), (1.6, 3.6, 3.4, 6.8)], c, r, c)
            for y in (-2.6, 2.6):
                p.poly('Glass', [(L, y - 1, 3.4), (L, y + 1, 3.4), (L, y + 1, 6.8), (L, y - 1, 6.8)], (1, 0, 0))
                with p.at(L, y, 1.2, roll=90):
                    p.lathe(ST, [(.6, 0), (.6, .3), (.5, .3)], 10), p.lathe('Glass', [(.5, .25), (0, .35)], 10)
    A = [(-W, h - 1), (-W * .8, h + .2), (-W * .4, h + .8), (W * .4, h + .8), (W * .8, h + .2), (W, h - 1)]
    for (a, b), (e, d) in zip(A, A[1:]):
        p.poly('Rust:zinc', [(-L, a, b), (L, a, b), (L, e, d), (-L, e, d)], (0, (a + e), 9)), p.poly(c, [(-L, a, b - .15), (L, a, b - .15), (L, e, d - .15), (-L, e, d - .15)], (0, -(a + e), -9))
    for s in (-1, 1):
        p.poly(r, [(s * L, a, b) for a, b in A], (s, 0, 0))
    p.solid(-L, -W, h - .6, L, W, h + .8)
    for a, b in ((-14, -4), (4, 14)):                        # benches along the walls, poles
        for s in (-1, 1):
            p.box('Stucco:rose', a, min(s * 4.5, s * 2.9), 1.6, b, max(s * 4.5, s * 2.9), 2), p.box('Stucco:rose', a, min(s * 4.5, s * 4.1), 2, b, max(s * 4.5, s * 4.1), 4), p.box(DK, a + .2, min(s * 4.4, s * 3.3), 0, b - .2, max(s * 4.4, s * 3.3), 1.6, 'zZ'), p.solid(a, min(s * 4.5, s * 2.9), 0, b, max(s * 4.5, s * 2.9), 2)
        for x in (a, b):
            p.tube(ST, [(x, -2.6, 0), (x, -2.6, h)], .1, 5, False)
    p.box('Glow', -3, -.4, h + .4, 3, .4, h + .5)


def shelter():
    """civil defence shelter 140 x 84: corridor, five rooms on each side"""
    p, rng = Piece('Shelter'), np.random.default_rng(9)
    X, Y, C = 70., 42., -7.
    g, w = 'Stucco:green', 'Stucco:white'
    shell(p, X, Y, F, TOP, dict(E=[0], W=[0]), w, K, None)
    p.rect(w, -X, -Y, X, Y, C, -1), p.solid(-X, -Y, C, X, Y, C + 1)
    for s in (-1, 1):
        ops = [(28 * i - 2.6, 28 * i + 2.6, F, F + 8) for i in range(-2, 3)]
        p.wall('x', s * 7, 1, -X, X, F, C, ops, *((g, w) if s > 0 else (w, g)), K)
        for i in range(-2, 2):
            x = 28 * i + 14
            p.wall('y', x, 1, *sorted((s * 7.5, s * Y)), F, C, (), w, w, w)
        for i in range(-2, 3):
            lamp(p, 28 * i, s * 24, C, rng.random() < .55)
            p.rect('Tiles:grey' if i % 2 else 'Parquet', 28 * i - 13.4, min(s * 7.6, s * 41.4), 28 * i + 13.4, max(s * 7.6, s * 41.4), F + .02)
            with p.at(28 * i - 2.6, s * 7, F, (-100 if s < 0 else 100)):   # steel doors
                p.box('Rust:teal', 0, -.18, .1, 5, .18, 7.9), p.box(ST, 4, -.4, 3.6, 4.6, .4, 4)
            p.tube(ST, [(28 * i + 9, s * 41, C - 1.4), (28 * i + 9, s * 7, C - 1.4)], .5, 8, False)
    for y in (-5, -3.8, 4.4):
        p.tube('Rust:yellow' if y > 0 else ST, [(-X, y, C - .9), (X, y, C - .9)], .45, 8, False)
    for i in range(6):
        lamp(p, -60 + i * 24, 0, C, i in (0, 2, 5))
    for s in (-1, 1):                                        # blast doors at both ends
        p.wall('y', s * (X - 7), 2, -6.5, 6.5, F, C, [(-3.6, 3.6, F, F + 9)], K, K, 'Rust:yellow')
        with p.at(s * (X - 7) - 1.1, 4, F, 180 - 24 if 0 else 178):
            p.box('Rust:olive', 0, -1, .2, 7.6, 0, 9.4), p.solid(0, -1, .2, 7.6, 0, 9.4) if 0 else None
            with p.at(3.8, 0, 5, tilt=-90):
                p.tube('Rust:wine', [(1.3 * math.cos(a), 1.3 * math.sin(a), .5) for a in np.linspace(0, TAU, 13)], .13, 5, False), p.box('Rust:wine', -1.3, -.1, .4, 1.3, .1, .6), p.box('Rust:wine', -.1, -1.3, .4, .1, 1.3, .6)
    return p


def lab():
    """hidden laboratory 84 x 84"""
    p, rng = Piece('Laboratory'), np.random.default_rng(10)
    X, C = 42., -5.4
    t = 'Tiles:grey'
    shell(p, X, X, F, TOP, dict(E=[0], N=[0]), t, None, None)
    p.solid(-X, -X, F - 1.5, X, X, F), p.rect('Tiles:sand', -X, -X, X, X, F), p.rect('Stucco:white', -X, -X, X, X, C, -1), p.solid(-X, -X, C, X, X, C + 1)
    p.wall('y', -14, 1, -X, X, F, C, [(-34, -29, F, F + 8), (-24, -8, F + 3, F + 9), (16, 21, F, F + 8), (24, 38, F + 3, F + 9)], t, t, 'Rust:steel')   # rooms in the west
    p.wall('x', 0, 1, -X, -14.5, F, C, [(-32, -27, F, F + 8)], t, t, 'Rust:steel')
    for a, b in ((-24, -8), (24, 38)):                       # observation windows
        for i in range(3):
            u0, u1 = a + (b - a) * i / 3, a + (b - a) * (i + 1) / 3
            p.box(ST, -14.2, u0 - .15, F + 3, -13.8, u0 + .15, F + 9)
            if i != 1:
                p.poly('Glass', [(-14, u0, F + 3), (-14, u1, F + 3), (-14, u1, F + 9), (-14, u0, F + 9)], (1, 0, 0))
        p.solid(-14.2, a, F + 3, -13.8, b, F + 9)
    for i in range(7):                                       # air ducts
        p.box('Rust:zinc', -X + 1 + i * 11.8, 21, C - 2.4, -X + 12.4 + i * 11.8, 24, C - .2, '')
    for x, y in ((-28, -21), (-28, 21), (4, -21), (4, 12), (28, -21), (28, 12), (14, 30)):
        with p.at(x, y, C):
            p.box('Rust:white', -3, -.8, -.6, 3, .8, 0), p.box('Glow' if rng.random() < .6 else 'Glass', -2.8, -.6, -.7, 2.8, .6, -.6, 'Z')
    p.rect('Rust:yellow', -13, -7.4, X, -7, F + .02), p.rect('Rust:yellow', -13, 7, X, 7.4, F + .02)
    for i in range(6):
        p.decal((9, 4, 14, 3)[i % 4], (rng.uniform(-10, 36), rng.uniform(-36, 36), F + .04), (3, 0, 0), (0, 3, 0))
    return p


def tank(v):
    """specimen tank: glass tube with something in it (0) or broken (1)"""
    p, rng = Piece('SpecimenTank%d' % v), np.random.default_rng(20 + v)
    p.lathe('Rust:zinc', [(3.4, 0), (3.4, 1.4), (2.9, 1.9)], 18), p.lathe(DK, [(2.9, 1.9), (0, 1.9)], 18), p.solid(-2.6, -2.6, 0, 2.6, 2.6, 11.5)
    p.lathe('Rust:zinc', [(0, 10), (2.9, 10), (3.2, 10.4), (3.2, 11.6), (2, 12.4), (0, 12.4)], 18), p.tube('Rust:teal', [(1, 1, 12.4), (1, 1, 13.6)], .6, 8, False), p.tube(DK, [(-1.4, .4, 12.2), (-1.6, .6, 13.6)], .25, 6, False)
    for i in range(4):
        a = i * TAU / 4 + .3
        p.tube(ST, [(2.95 * math.cos(a), 2.95 * math.sin(a), 1.8), (2.95 * math.cos(a), 2.95 * math.sin(a), 10.2)], .14, 5, False)
    if v == 0:
        p.lathe('Glass', [(2.75, 1.9), (2.75, 10)], 18), p.lathe('Stucco:green', [(1.2, 1.95), (1.8, 2.3), (0, 2.5)], 12)
        p.tube('Stucco:cream', [(0, 0, 3), (.2, 0, 4.6), (0, .1, 6.2), (-.2, 0, 7.6)], [.35, .8, 1, .5], 10)
        with p.at(-.4, 0, 8.1):
            p.lathe('Stucco:cream', [(0, -.8), (.6, -.4), (.75, .1), (.5, .6), (0, .8)], 10)
        for s in (-1, 1):
            p.tube('Stucco:cream', [(0, s * .8, 6.8), (.5, s * 1.5, 5.6), (.9, s * 1.2, 3.8)], [.3, .22, .1], 6), p.tube('Stucco:cream', [(0, s * .3, 3.4), (-.3, s * .6, 2.6), (.2, s * .7, 2.2)], [.35, .25, .1], 6)
        p.box('Glow', 2.9, -.4, .6, 3.45, .4, 1)
    else:
        for i in range(9):
            a0, a1, z = i * TAU / 12, (i + 1) * TAU / 12, 1.9 + rng.uniform(.6, 4)
            p.poly('Glass', [(2.75 * math.cos(a0), 2.75 * math.sin(a0), 1.9), (2.75 * math.cos(a1), 2.75 * math.sin(a1), 1.9), (2.75 * math.cos((a0 + a1) / 2), 2.75 * math.sin((a0 + a1) / 2), z)], (math.cos(a0), math.sin(a0), 0))
        p.decal(4, (3, -3.4, .05), (3.4, 0, 0), (0, 3.4, 0))
    return p


def sinkhole():
    """collapsed chamber 84 x 84, open to the sky; the rubble is a way up"""
    p, rng = Piece('Sinkhole'), np.random.default_rng(11)
    X, H = 42., 20.
    shell(p, X, X, F, TOP, dict(E=[0], W=[0], N=[0]), B, K, None)
    for a, b, c, d in ((-X, -X, X, -H), (-X, H, X, X), (-X, -H, -H, H), (H, -H, X, H)):
        p.rect(K, a, b, c, d, TOP, -1), p.solid(a, b, TOP, c, d, TOP + .6)
    for r in range(4):                                       # broken edge: slab, soil, street
        with p.at(rot=90 * r):
            for i in range(10):
                x0, x1 = -H + 4 * i, -H + 4 * i + 4
                a, b = rng.uniform(0, 1.6), rng.uniform(0, 1.6)
                p.poly('Ground', [(x0, -H, -3), (x1, -H, -3), (x1, -H, .12), (x0, -H, .12)], (0, 1, 0)), p.poly(K, [(x0, -H, TOP), (x1, -H, TOP), (x1, -H, -3), (x0, -H, -3)], (0, 1, 0))
                p.box(K, x0, -H - .2, TOP - .3, x1, -H + a, -3.2)
                if i % 2:
                    p.tube('Rust:dark', [(x0 + 1, -H, -3.8), (x0 + 1.3, -H + a + 1.6, -4.2), (x0 + 1.2, -H + a + 2.4, -5.4)], .08, 4, False)
    top = lambda x: F + 19.1 * min(max((x + 16) / 36, 0), 1)
    G = lambda x, y: max(F - .1, top(x) - .9 * max(0, abs(y) - 8) + (.35 * math.sin(x * 1.3 + y * .9) if abs(y) > 8 and x > -14 else 0))
    xs, ys = np.linspace(-16, 20, 13), np.linspace(-30, 30, 21)
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            q = [(x, y, G(x, y)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            if max(v[2] for v in q) > F:
                p.poly('Ground', q[:3], (0, 0, 1)), p.poly('Ground', [q[0], q[2], q[3]], (0, 0, 1))
        h = top((x0 + x1) / 2) - .3
        if h - F > .8:
            w = min((h - F) / .9, 22)
            p.ramp(x0, 8, F, x1, 8 + w, h, '-y'), p.ramp(x0, -8 - w, F, x1, -8, h, '+y')
    p.poly('Ground', [(20, -30, F)] + [(20, y, G(20, y)) for y in ys] + [(20, 30, F)], (1, 0, 0))
    p.ramp(-16, -8, F, 20, 8, .1, '+x'), p.solid(20, -8, F, 21, 8, -4)
    for i in range(26):                                      # broken slabs in the slope
        x, y, q = rng.uniform(-24, 18), rng.uniform(-26, 26), rng.uniform(1, 2.8)
        if abs(y) < 6:
            continue
        with p.at(x, y, G(x, y), rng.uniform(0, 90), 0, rng.uniform(-30, 30), rng.uniform(-25, 25)):
            p.box((K, K, B)[i % 3], -q, -q * .7, -.5, q, q * .7, .5)
    for s in (-1, 1):                                        # torn main pipe
        p.tube('Rust:teal', [(-30, s * 41, -9), (-30, s * 27, -9)], 1.8, 14, False), p.tube(DK, [(-30, s * 27.1, -9), (-30, s * 27.2, -9)], 1.6, 14)
    for x, y in ((-30, 30), (30, 30), (30, -30), (-30, -30)):
        p.box(K, x - 1.6, y - 1.6, F, x + 1.6, y + 1.6, TOP, 'zZ', True), lamp(p, x + 3, y, TOP, x < 0)
    return p


def clarifier():
    """round settling tank of the sewage works, 60 across, walkable bridge"""
    p, rng = Piece('Clarifier'), np.random.default_rng(12)
    n = 32
    p.lathe(K, [(30, 0), (30, 3.4), (28.6, 3.4), (28.6, .3)], n), p.lathe('Water', [(28.6, 1.2), (0, 1.21)], n), p.lathe(K, [(2.4, 0), (2.4, 5), (0, 5)], 14)
    for i in range(n):
        with p.at(rot=(i + .5) * 360 / n):
            p.box(ST, 27.4, -2.9, 1.1, 27.7, 2.9, 2.1)
    for i in range(16):                                      # ring collision, open at the bridge
        a = i * TAU / 16
        if i not in (0,):
            p.solid(29.2 * math.cos(a) - 5.2, 29.2 * math.sin(a) - 5.2, 0, 29.2 * math.cos(a) + 5.2, 29.2 * math.sin(a) + 5.2, 3.4) if 0 else None
    p.solid(-28, -28, 0, 28, 28, 1), p.solid(-2, -2, 0, 2, 2, 5)
    with p.at(rot=14):
        p.box(ST, 0, -1.8, 5, 31, 1.8, 5.3), p.box(DK, 0, -1.8, 4.2, 31, -1.5, 5), p.box(DK, 0, 1.5, 4.2, 31, 1.8, 5), p.box('Rust:yellow', 28.6, -2, 3.4, 30.6, 2, 5.2)
        for s in (-1, 1):
            rail(p, (0, s * 1.7), (31, s * 1.7), 5.3, False)
        for x in (6, 13, 20, 26):
            beam(p, ST, (x, 0, 4.4), (x, 0, 1.2), .2)
    return p
