"""Street, yard, plants and furniture. Every function returns one Piece standing on z = 0, front towards -y. ALL lists them."""
import math
import numpy as np
from mb import Piece
from homes import iron, pane, door, window

ALL = {}
CONTAINER = {}                       # piece name -> container type of docs/BLOCKS.md


def prop(f=None, kind=None, **kw):
    def deco(g):
        def make():
            p = Piece(g.__name__)
            g(p, np.random.default_rng(sum(map(ord, g.__name__))))
            return p
        ALL[g.__name__] = make
        if kind:
            CONTAINER[g.__name__] = kind
        return g
    return deco(f) if f else deco


# ---------- plants ----------
def tree(p, rng, h, trunk, r, leaf, cell, n, spread, size, low=.35, droop=.2, tall=1.):
    top = np.array([rng.uniform(-.05, .05) * h, rng.uniform(-.05, .05) * h, h])
    bend = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), 0]) * h * .03
    at = lambda t: top * t + bend * math.sin(math.pi * t)
    p.tube(trunk, [at(0) - (0, 0, .5), at(.02), at(.3), at(.6), at(1)], [r * 1.5, r, r * .8, r * .5, r * .12], 7, False)
    p.solid(-r, -r, 0, r, r, h * .6)
    mid = at((low + 1) / 2)
    for i in range(n):
        t = low + (1 - low) * (i + .5) / n
        a = i * 2.39996 + rng.uniform(-.3, .3)
        reach = spread * (math.sin(math.pi * min(1, (t - low) / (1 - low) * .85 + .15)) ** .7) * rng.uniform(.75, 1.1)
        s = at(t)
        e = s + np.array([math.cos(a) * reach, math.sin(a) * reach, reach * (.55 - droop) * tall])
        if i % 2 == 0:
            p.tube(trunk, [s, (s + e) / 2 + (0, 0, reach * .1), e], [r * .3 * (1.1 - t) + .06, .08, .03], 4, False)
        for k in range(2):
            c = s + (e - s) * (.55 + .5 * k)
            out = np.array([math.cos(a + k * .9 - .4), math.sin(a + k * .9 - .4), 0])
            up = np.array([0, 0, 1.]) + out * rng.uniform(-.5, .5)
            side = np.cross(out, up)
            if k:
                side = side * .55 + out * .8
            q = size * rng.uniform(.8, 1.2)
            m = c - mid
            p.card(leaf, c, side / np.linalg.norm(side) * q, up / np.linalg.norm(up) * q * tall, cell, nrm=m / max(np.linalg.norm(m), .1) + (0, 0, .5))


@prop
def BirchA(p, rng): tree(p, rng, 38, 'Stucco:birch', .75, 'Leaf:amber', 0, 24, 9, 5.2)
@prop
def BirchB(p, rng): tree(p, rng, 30, 'Stucco:birch', .6, 'Leaf:rust', 0, 20, 8, 4.8)
@prop
def BirchC(p, rng): tree(p, rng, 20, 'Stucco:birch', .4, 'Leaf:amber', 0, 13, 5.5, 4.)
@prop
def Poplar(p, rng): tree(p, rng, 58, 'Wood:bark', 1.2, 'Leaf:moss', 0, 34, 6.5, 5.4, .14, 0., 1.4)
@prop
def Maple(p, rng): tree(p, rng, 32, 'Wood:bark', 1.1, 'Leaf:rust', 0, 26, 13, 6.6, .30, .15)


@prop
def Fir(p, rng):
    p.tube('Wood:bark', [(0, 0, -.5), (0, 0, 42)], [1., .1], 6, False)
    p.solid(-.8, -.8, 0, .8, .8, 30)
    for i in range(12):
        z, r = 5 + i * 3.1, 10.5 * (1 - i / 13)
        for k in range(5):
            a = i * .7 + k * 2 * math.pi / 5
            o = np.array([math.cos(a), math.sin(a), 0])
            p.card('Leaf:fir', o * r * .5 + (0, 0, z - r * .12), np.cross(o, (0, 0, 1)) * r * .52, o * r * .5 - (0, 0, r * .22), 2, nrm=o + (0, 0, .7))


@prop
def Shrub(p, rng):
    for i in range(9):
        a = i * 2.4
        o = np.array([math.cos(a), math.sin(a), 0])
        q = rng.uniform(2.2, 3.4)
        p.card(('Leaf:moss', 'Leaf:rust')[i % 3 == 0], o * rng.uniform(.4, 2) + (0, 0, q * .8), np.cross(o, (0, 0, 1)) * q, o * q * .3 + (0, 0, q), 0, nrm=o * .6 + (0, 0, .9))


def tufts(p, rng, n, R, lo, hi, m='Leaf:dry'):
    for i in range(n):
        x, y, a, q = rng.uniform(-R, R), rng.uniform(-R, R), rng.uniform(0, 3.14), rng.uniform(lo, hi)
        p.card(m, (x, y, q * .92), (math.cos(a) * q, math.sin(a) * q, 0), (rng.uniform(-.2, .2), rng.uniform(-.2, .2), q), 3, nrm=(0, 0, 1))


@prop
def GrassA(p, rng): tufts(p, rng, 13, 5.5, 1.1, 2.0)
@prop
def GrassB(p, rng): tufts(p, rng, 9, 4, .8, 1.5, 'Leaf:moss')
@prop
def Reeds(p, rng): tufts(p, rng, 9, 3, 2.2, 3.4)


@prop
def IvyWall(p, rng):
    """climbs a wall that lies at y = 0, 16 wide, 34 high"""
    for i in range(17):
        z = 2 + (i // 2) * 4.0
        w = 8 * (1 - z / 46)
        x = rng.uniform(-w, w) * .8 + (-1) ** i * w * .3
        p.card('Leaf:' + ('moss', 'moss', 'rust')[i % 3], (x, -.12 - .1 * (i % 4), z), (3.6, rng.uniform(-.2, .2), 0), (rng.uniform(-.8, .8), -.1, -3.4 if i % 2 else 3.4), 1, nrm=(0, -.9, .5), both=False)


@prop
def LeafPile(p, rng):
    for i in range(5):
        a, x, y = rng.uniform(0, 6), rng.uniform(-4, 4), rng.uniform(-4, 4)
        p.decal(4, (x, y, .05 + i * .015), (4 * math.cos(a), 4 * math.sin(a), 0), (-4 * math.sin(a), 4 * math.cos(a), 0), .02)


# ---------- street ----------
@prop
def Lamp(p, rng):
    p.tube('Concrete', [(0, 0, -.5), (0, 0, 24)], [.6, .32], 8, False)
    p.tube('Rust:steel', [(0, 0, 23.6), (0, -1.5, 25.6), (0, -5.5, 26.4)], .16, 5)
    p.box('Rust:steel', -.55, -8, 26, .55, -5, 26.6)
    p.box('Glass', -.45, -7.7, 25.75, .45, -5.4, 26, 'Z')
    p.solid(-.5, -.5, 0, .5, .5, 24)


@prop
def YardLamp(p, rng):
    p.tube('Rust:teal', [(0, 0, 0), (0, 0, 1), (0, 0, 1.1), (0, 0, 13)], [.5, .5, .2, .16], 8, False)
    with p.at(0, 0, 13):
        p.lathe('Rust:steel', [(.3, 0), (.5, .2), (.5, .4)], 8)
        p.lathe('Glass', [(.5, .4), (1.05, 1.2), (1.05, 1.8), (.7, 2.4)], 10)
        p.lathe('Rust:teal', [(1.6, 2.3), (.6, 3.), (0, 3.2)], 10)
    p.solid(-.4, -.4, 0, .4, .4, 13)


@prop
def PowerPole(p, rng):
    p.tube('Wood:bark', [(0, 0, -.5), (0, 0, 33)], [.65, .42], 7)
    for z in (28, 31):
        p.box('Wood:bark', -4.5, -.3, z, 4.5, .3, z + .55)
        for x in (-4, -2, 2, 4):
            with p.at(x, 0, z + .55):
                p.lathe('Tiles:mint', [(.12, 0), (.3, .3), (.2, .6), (.3, .8), (0, 1)], 6)
    p.solid(-.6, -.6, 0, .6, .6, 30)


@prop
def Bench(p, rng):
    for x in (-3, 3):
        p.box('Concrete', x - .3, -.9, 0, x + .3, .8, 1.6, 'z')
        p.box('Concrete', x - .3, .6, 1.6, x + .3, .95, 3.6, 'z')
    for i in range(4):
        p.box('Wood:brown', -4, -.95 + i * .42, 1.6, 4, -.62 + i * .42, 1.8)
    for i in range(2):
        p.box('Wood:brown', -4, .45, 2.3 + i * .7, 4, .6, 2.8 + i * .7)
    p.solid(-4, -1, 0, 4, 1, 1.8)


@prop
def TrashCan(p, rng):
    p.lathe('Rust:teal', [(0, .1), (.9, .1), (1.15, 2.8), (1.25, 2.8), (1.25, 3), (1.05, 3), (.95, 1.6), (0, 1.6)], 10)
    p.decal(14, (0, 0, 1.6), (.8, 0, 0), (0, .8, 0))
    p.solid(-1, -1, 0, 1, 1, 3)


@prop
def Dumpster(p, rng):
    for m, a, b, c, d in (('Rust:teal', -3.6, 0, 3.6, 4.2),):
        p.poly(m, [(-3.2, -1.9, .6), (3.2, -1.9, .6), (3.6, -2.3, 4.2), (-3.6, -2.3, 4.2)], (0, -1, 0))
        p.poly(m, [(-3.2, 1.9, .6), (3.2, 1.9, .6), (3.6, 2.3, 4.2), (-3.6, 2.3, 4.2)], (0, 1, 0))
        for s in (-1, 1):
            p.poly(m, [(s * 3.2, -1.9, .6), (s * 3.2, 1.9, .6), (s * 3.6, 2.3, 4.2), (s * 3.6, -2.3, 4.2)], (s, 0, 0))
    for y in (-2.45, 2.2):
        p.box('Rust:teal', -3.8, y, 4.1, 3.8, y + .25, 4.4)
    for x in (-3.8, 3.55):
        p.box('Rust:teal', x, -2.2, 4.1, x + .25, 2.2, 4.4, 'yY')
        for i in (-1, 0, 1):
            pass
    for x in (-2, 0, 2):
        p.box('Rust:teal', x - .15, -2.5, .8, x + .15, -1.9, 4, 'Y')
    p.rect('Ground', -3.5, -2.2, 3.5, 2.2, 3.5)
    for i in range(4):
        with p.at(rng.uniform(-2.5, 2.5), rng.uniform(-1, 1), 3.5, rng.uniform(0, 90), tilt=rng.uniform(-20, 20)):
            p.box('Sheet', -.8, -.6, 0, .8, .6, .9, 'z')
    for x in (-2.8, 2.8):
        for y in (-1.5, 1.5):
            p.box('Rust:dark', x - .3, y - .2, 0, x + .3, y + .2, .6, 'zZ')
    p.solid(-3.6, -2.3, 0, 3.6, 2.3, 4.2)


@prop
def Hydrant(p, rng):
    p.lathe('Rust:wine', [(.75, 0), (.75, .25), (.5, .3), (.5, 2.2), (.65, 2.25), (.65, 2.5), (.45, 2.9), (.15, 3.1), (.15, 3.3), (0, 3.3)], 10)
    p.tube('Rust:wine', [(-.95, 0, 1.7), (.95, 0, 1.7)], .27, 8)
    p.tube('Rust:steel', [(0, -.9, 1.5), (0, 0, 1.5)], .33, 8)
    p.solid(-.6, -.6, 0, .6, .6, 3)


@prop
def Manhole(p, rng):
    p.lathe('Rust:dark', [(1.6, 0), (1.6, .1), (1.3, .1), (1.25, .06), (0, .06)], 14)


@prop
def OpenManhole(p, rng):
    p.lathe('Concrete', [(1.9, 0), (1.9, .25), (1.45, .25), (1.45, .0)], 14)
    p.lathe('Stucco:dark', [(1.45, .08), (0, .08)], 14)
    with p.at(3.2, .6, .1, 20, tilt=8):
        p.lathe('Rust:dark', [(1.6, 0), (1.6, .25), (0, .25)], 14)


@prop
def ACUnit(p, rng):
    """hangs on a wall at y = 0"""
    p.box('Rust:white', -1.7, -1.7, 0, 1.7, -.2, 2.4)
    with p.at(-.35, -1.72, 1.2, tilt=90):
        p.lathe('Rust:dark', [(1., 0), (1., .06), (0, .06)], 12)
        for a in range(0, 180, 45):
            with p.at(rot=a):
                p.box('Rust:steel', -1., -.05, .07, 1., .05, .14, 'z')
    for x in (-1.3, 1.1):
        p.box('Rust:steel', x, -1.7, -.2, x + .2, 0, 0)
    p.decal(10, (0, -.0, -2.2), (1.2, 0, 0), (0, 0, 2.2))


@prop
def Fence(p, rng):
    """precast wall panel with raised diamonds, 14 wide"""
    p.box('Concrete', -6.6, -.3, .4, 6.6, .3, 10.4, 'zxX')
    nx, nz = 5, 3
    w, h = 12 / nx, 8.4 / nz
    for s in (-1,):                                         # raised only towards the block
        for i in range(nx):
            for j in range(nz):
                x, z = -6 + (i + .5) * w, 1.2 + (j + .5) * h
                y = s * .3
                q = [(x - w * .46, y, z), (x, y, z - h * .46), (x + w * .46, y, z), (x, y, z + h * .46)]
                for a, b in zip(q, q[1:] + q[:1]):
                    m = ((a[0] + b[0]) / 2 - x, s * 1.2, (a[2] + b[2]) / 2 - z)
                    p.poly('Concrete', [a, b, (x, y + s * .45, z)], m)
    p.box('Concrete', 6.55, -.55, 0, 7.45, .55, 11, 'z')
    p.box('Concrete', 5.6, -1.4, -.4, 8.4, 1.4, .8, 'z')
    p.solid(-7, -.5, 0, 7, .5, 40)


@prop
def BarbedWire(p, rng):
    for x in (-7, 0, 7):
        p.tube('Rust:steel', [(x, 0, 10.4), (x, -1.2, 12.6)], .09, 4, False)
    t = np.linspace(0, 1, 57)
    p.tube('Rust:steel', [(-7 + 14 * q, -.7 + .8 * math.cos(q * 75), 12.0 + .8 * math.sin(q * 75)) for q in t], .045, 3, False)


@prop
def Barrier(p, rng):
    prof = [(-1.2, 0), (-1.2, .5), (-.6, 1.5), (-.4, 3.6), (.4, 3.6), (.6, 1.5), (1.2, .5), (1.2, 0)]
    for (a, b), (c, d) in zip(prof, prof[1:]):
        p.poly('Concrete', [(-5, a, b), (5, a, b), (5, c, d), (-5, c, d)], (0, b - d if a != -c else 0, (c - a)) if abs(a - c) > .01 else (0, a, 0))
    for s in (-1, 1):
        p.poly('Concrete', [(s * 5, a, b) for a, b in (prof[0], prof[1], prof[6], prof[7])], (s, 0, 0))
        p.poly('Concrete', [(s * 5, a, b) for a, b in (prof[1], prof[2], prof[5], prof[6])], (s, 0, 0))
        p.poly('Concrete', [(s * 5, a, b) for a, b in (prof[2], prof[3], prof[4], prof[5])], (s, 0, 0))
    p.box('Panel:red', -4.9, -.62, 2, 4.9, .62, 2.9, 'zZxX')
    p.solid(-5, -1, 0, 5, 1, 3.6)


@prop
def Hedgehog(p, rng):
    for a, b in (((-2.6, -2.2, 0), (2.6, 2.2, 5)), ((2.6, -2.2, 0), (-2.6, 2.2, 5)), ((0, 2.9, 0), (0, -2.9, 5))):
        p.tube('Rust:steel', [a, b], .34, 4)
    p.solid(-1.6, -1.6, 0, 1.6, 1.6, 4)


@prop
def Sandbags(p, rng):
    for j in range(4):
        for i in range(5 - (j % 2)):
            with p.at(-4.4 + i * 2.2 + (j % 2) * 1.1, rng.uniform(-.1, .1), j * .78, rng.uniform(-7, 7)):
                p.tube('Sheet', [(-1.05, 0, .42), (-.75, 0, .42), (.75, 0, .42), (1.05, 0, .42)], [.15, .55, .55, .15], 6, True)
    p.solid(-5.4, -.8, 0, 5.4, .8, 3.2)


@prop
def BusStop(p, rng):
    for x in (-7, 6.2):
        p.box('Panel:red', x, -3, 0, x + .8, 3, 9, 'zZ', True)
    p.box('Mural', -6.2, 2.4, 0, 6.2, 3, 9, 'zZxXY')
    p.card('Mural', (0, 2.35, 4.6), (6.1, 0, 0), (0, 0, 4.4), both=False)
    p.box('Concrete', -6.2, 2.5, 0, 6.2, 3, 9, 'zZxXy', True)
    p.box('Concrete', -8, -4.6, 9, 8, 3.8, 9.9, '', True)
    p.box('Wood:brown', -5, .6, 1.6, 5, 2.2, 1.9)
    for x in (-4, 4):
        p.box('Concrete', x - .3, .8, 0, x + .3, 2.1, 1.6, 'zZ')
    p.decal(14, (2, -1, .03), (2, 0, 0), (0, 2, 0))


@prop
def Carcass(p, rng): car(p, rng, 'Rust:wine', False)
@prop
def CarA(p, rng): car(p, rng, 'Rust:wine', True)
@prop
def CarB(p, rng): car(p, rng, 'Rust:cream', True)
@prop
def CarC(p, rng): car(p, rng, 'Rust:teal', True)


def car(p, rng, m, whole):
    """boxy saloon of the seventies, 14.6 long along y, nose at -y"""
    w, L = 2.8, 7.3
    drop = 0 if whole else .55
    wheels = (-4.5, 4.4)
    line = [(-L, 1.1), (-L, 2.7), (-6.9, 3.1), (-2.7, 3.35), (3.9, 3.4), (7.0, 3.15), (L, 2.6), (L, 1.2)]
    low = [-L]
    for c in wheels:
        low += [c - 1.55, c - 1.3, c - .7, c, c + .7, c + 1.3, c + 1.55]
    low += [L]
    zl = [1.1] + [1.0, 1.9, 2.45, 2.6, 2.45, 1.9, 1.0] * 2 + [1.2]
    with p.at(0, 0, -drop):
        hi = lambda y: float(np.interp(y, [q[0] for q in line[1:7]], [q[1] for q in line[1:7]]))
        ys = sorted(set(low) | {-6.9, -2.7, 3.9, 7.0})
        lo = lambda y: float(np.interp(y, low, zl))
        for a, b in zip(ys, ys[1:]):
            for s in (-1, 1):
                p.poly(m, [(s * w, a, lo(a)), (s * w, b, lo(b)), (s * w, b, hi(b) - .25), (s * w, a, hi(a) - .25)], (s, 0, 0))
                p.poly(m, [(s * w, a, hi(a) - .25), (s * w, b, hi(b) - .25), (s * (w - .3), b, hi(b)), (s * (w - .3), a, hi(a))], (s, 0, 1))
            if b <= -2.7 or a >= 3.9:
                p.poly(m, [(-w + .3, a, hi(a)), (w - .3, a, hi(a)), (w - .3, b, hi(b)), (-w + .3, b, hi(b))], (0, 0, 1))
        for y, s in ((-L, -1), (L, 1)):
            z0, z1 = (1.1, 2.7) if s < 0 else (1.2, 2.6)
            p.poly(m, [(-w, y, z0), (w, y, z0), (w, y, z1 - .25), (w - .3, y, z1), (-w + .3, y, z1), (-w, y, z1 - .25)], (0, s, 0))
            p.box('Rust:steel', -w - .1, min(y, y + s * .4), 1.2, w + .1, max(y, y + s * .4), 1.7)
            for x in (-1, 1):
                if s < 0:
                    p.box('Rust:dark', -1.1, y - .06, 1.9, 1.1, y, 2.5, 'Y') if x > 0 else None
                    with p.at(x * 2.0, y - .02, 2.15, tilt=90):
                        p.lathe('Rust:steel', [(.52, 0), (.52, .12), (.44, .12)], 10)
                        p.lathe('Glass', [(.44, .08), (0, .14)], 10)
                else:
                    p.box('Rust:wine' if m != 'Rust:wine' else 'Rust:yellow', x * 2.1 - .5, y, 1.75, x * 2.1 + .5, y + .06, 2.4, 'y')
        # cabin
        a0, a1, b1, b0, r = -2.7, -1.0, 3.0, 3.9, 5.1
        for s in (-1, 1):
            A, B, Cc, Dd = (s * 2.55, a0, 3.35), (s * 2.55, b0, 3.4), (s * 2.1, b1, r), (s * 2.1, a1, r)
            for q in (.9,):
                p.tube(m, [A, Dd], .13, 4, False), p.tube(m, [B, Cc], .16, 4, False), p.tube(m, [(s * 2.55, .7, 3.35), (s * 2.1, .7, r)], .13, 4, False), p.tube(m, [Dd, Cc], .13, 4, False)
            if whole or s > 0:
                if rng.random() < .6:
                    p.poly('Glass', [(s * 2.5, a0 + .2, 3.4), (s * 2.5, .6, 3.4), (s * 2.1, .6, r - .1), (s * 2.1, a1 + .1, r - .1)], (s, 0, .3))
                p.poly('Glass', [(s * 2.5, .8, 3.4), (s * 2.5, b0 - .2, 3.4), (s * 2.1, b1 - .1, r - .1), (s * 2.1, .8, r - .1)], (s, 0, .3))
        p.poly(m, [(-2.2, a1 - .1, r + .05), (2.2, a1 - .1, r + .05), (2.2, b1 + .1, r + .05), (-2.2, b1 + .1, r + .05)], (0, 0, 1))
        p.poly('Stucco:dark', [(-2.2, a1 - .1, r), (2.2, a1 - .1, r), (2.2, b1 + .1, r), (-2.2, b1 + .1, r)], (0, 0, -1))
        if whole:
            p.poly('Glass', [(-2.45, a0, 3.4), (2.45, a0, 3.4), (2.05, a1, r), (-2.05, a1, r)], (0, -1, .5))
        p.poly('Glass', [(-2.45, b0, 3.4), (2.45, b0, 3.4), (2.05, b1, r), (-2.05, b1, r)], (0, 1, .5))
        p.rect('Stucco:dark', -2.5, a0, 2.5, b0, 1.5)
        for y in (-.4, 2.4):
            p.box('Sheet', -2.2, y, 1.5, 2.2, y + 1.4, 2.4, 'z'), p.box('Sheet', -2.2, y + 1.1, 2.4, 2.2, y + 1.5, 4.1, 'z')
        with p.at(-1.2, -1.6, 3.1, tilt=60):
            p.lathe('Rust:dark', [(.7, 0), (.7, .1), (.58, .1), (.58, 0)], 10)
    for y in wheels:
        for s in (-1, 1):
            if whole or rng.random() < .4:
                with p.at(s * 2.15, y, 1.12, roll=90 * s):
                    p.lathe('Rust:dark', [(1.0, 0), (1.12, .1), (1.12, .6), (1.0, .7), (.6, .7)], 12)
                    p.lathe('Rust:steel', [(.6, .7), (.55, .55), (.2, .62), (0, .62)], 10)
    if not whole:
        with p.at(2.9, -.9, 0, 40):
            p.box(m, 0, -.1, .1, 3.2, .1, 2.3)
        p.decal(9, (0, 0, .04), (5, 0, 0), (0, 8, 0))
    p.decal(4, (0, -4.6, 3.32 - drop), (2.1, 0, 0), (0, 2, 0))
    p.solid(-w, -L, 0, w, L, 3.3), p.solid(-2.3, -2, 3, 2.3, 3.5, 5.1)


@prop
def ArmyTruck(p, rng):
    """the way out by truck: six wheels, canvas hood, 25 long, nose at -y"""
    g = 'Rust:olive'
    for y in (-8.6, 4.2, 8.6):
        for s in (-1, 1):
            with p.at(s * 3.0, y, 1.9, roll=90 * s):
                p.lathe('Rust:dark', [(1.6, 0), (1.9, .2), (1.9, 1.1), (1.6, 1.3), (1.0, 1.3)], 14)
                p.lathe(g, [(1., 1.3), (.8, 1.), (.35, 1.2), (0, 1.2)], 10)
    p.box('Rust:dark', -1.6, -11.5, 2.1, 1.6, 11.6, 3.1)
    p.box(g, -2.2, -12, 3, 2.2, -7.4, 6.6, 'z')
    p.box('Rust:dark', -1.6, -12.1, 3.4, 1.6, -12, 6.2, 'Y')
    for i in range(6):
        p.box(g, -1.5 + i * .52, -12.25, 3.5, -1.3 + i * .52, -12, 6.1, 'Y')
    for s in (-1, 1):
        p.box(g, min(s * 2.2, s * 4.2), -11.5, 4.1, max(s * 2.2, s * 4.2), -6.8, 4.5)
        with p.at(s * 3.2, -11.6, 4.9, tilt=90):
            p.lathe('Rust:steel', [(.6, -.2), (.6, .15), (.5, .15)], 10), p.lathe('Glass', [(.5, .1), (0, .2)], 10)
    p.box(g, -4, -7.4, 3, 4, -2.6, 6.6, 'z')
    for x0, x1, y0, y1 in ((-4, -3.7, -7.4, -2.6), (3.7, 4, -7.4, -2.6)):
        p.box(g, x0, -7.4, 6.6, x1, -7., 9, 'zZ'), p.box(g, x0, -3.4, 6.6, x1, -2.6, 9, 'zZ')
        p.poly('Glass', [(x0, -7, 6.6), (x0, -3.4, 6.6), (x0, -3.4, 9), (x0, -7, 9)], (x0, 0, 0))
    p.box(g, -4, -2.8, 6.6, 4, -2.6, 9, 'zZ')
    p.box(g, -.15, -7.4, 6.6, .15, -7.2, 9, 'zZ')
    for s in (-1, 1):
        p.poly('Glass', [(s * .15, -7.35, 6.6), (s * 3.7, -7.35, 6.6), (s * 3.7, -7.35, 9), (s * .15, -7.35, 9)], (0, -1, 0))
    p.box(g, -4.1, -7.6, 9, 4.1, -2.5, 9.5)
    p.box(g, -4.2, -2.2, 3.6, 4.2, 12, 4.2)
    p.rect('Wood', -4, -2.1, 4, 11.8, 4.22)
    for s in (-1, 1):
        p.box(g, s * 4.1 - .12, -2.2, 4.2, s * 4.1 + .12, 12, 6.8, 'z')
    p.box(g, -4.2, -2.3, 4.2, 4.2, -2.05, 6.8, 'z')
    k = 8
    arc = [(-4.15, 6.8), (-4.1, 10)] + [(-4.0 * math.cos(math.pi * i / k), 10 + 1.9 * math.sin(math.pi * i / k)) for i in range(1, k)] + [(4.1, 10), (4.15, 6.8)]
    for (a, b), (c, d) in zip(arc, arc[1:]):
        for s in (1, -1):
            p.poly('Stucco:olive', [(a, -2.2, b), (c, -2.2, d), (c, 11.6, d), (a, 11.6, b)], (s * (b - d) * -1 if 0 else s * (a + c), 0, s * (b + d - 17)))
    p.poly('Stucco:olive', [(a, -2.2, b) for a, b in arc], (0, -1, 0))
    p.solid(-4.2, -12, 0, 4.2, -2.4, 9.4), p.solid(-4.2, -2.4, 3.4, 4.2, 12, 4.2), p.solid(-4.3, -2.4, 4.2, -4, 12, 11), p.solid(4, -2.4, 4.2, 4.3, 12, 11)
    p.ramp(-3, 12, 0, 3, 17, 4.2, '-y')
    with p.at(0, 12, 4.1, tilt=-39.5):
        p.box('Wood', -3, 0, -.2, 3, 6.4, .05)


# ---------- yard ----------
@prop
def RocketClimber(p, rng):
    """the landmark of the playground"""
    c = ('Rust:wine', 'Rust:yellow', 'Rust:teal')
    prof = [(0, 4.4), (5, 4.2), (10, 3.8), (15, 3), (19.5, 1.7), (23, .15)]
    n = 10
    for i in range(n):
        a = 2 * math.pi * i / n
        p.tube(c[i % 3], [(r * math.cos(a), r * math.sin(a), z) for z, r in prof], .17, 5, False)
    for z in np.arange(2.5, 20, 2.5):
        r = float(np.interp(z, [q[0] for q in prof], [q[1] for q in prof]))
        p.tube('Rust:white', [(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, 2 * math.pi, 13)], .12, 4, False)
    with p.at(0, 0, 22.6):
        p.lathe('Rust:wine', [(.6, 0), (.35, 1), (0, 3.2)], 8)
    for a in range(0, 360, 90):
        with p.at(rot=a + 45):
            p.poly('Rust:wine', [(4.1, 0, 6), (4.2, 0, 1), (7.4, 0, 0), (6.4, 0, 3)], (0, 1, 0)), p.poly('Rust:wine', [(4.1, 0, 6), (4.2, 0, 1), (7.4, 0, 0), (6.4, 0, 3)], (0, -1, 0))
    p.lathe('Rust:steel', [(0, 10), (3.7, 10), (3.7, 10.15), (0, 10.15)], 10)
    p.tube('Rust:steel', [(0, 0, 0), (0, 0, 10)], .16, 5, False)
    for i in range(8):
        a = math.pi / 4 * i
        p.solid(3.9 * math.cos(a) - .5, 3.9 * math.sin(a) - .5, 0, 3.9 * math.cos(a) + .5, 3.9 * math.sin(a) + .5, 10) if i != 6 else None
    p.solid(-3.4, -3.4, 9.8, 3.4, 3.4, 10.2)


@prop
def Swings(p, rng):
    for x in (-5.5, 5.5):
        for s in (-1, 1):
            p.tube('Rust:yellow', [(x, s * 2.8, 0), (x, 0, 9.5)], .2, 6)
    p.tube('Rust:yellow', [(-6.2, 0, 9.5), (6.2, 0, 9.5)], .22, 6)
    for x, a in ((-2.6, 0), (2.6, None)):
        for s in (-1, 1):
            if a is None and s > 0:
                p.tube('Rust:steel', [(x + s, 0, 9.4), (x + s * .9, .2, 4)], .05, 3, False)
            else:
                p.tube('Rust:steel', [(x + s, 0, 9.4), (x + s, 0, 2.4 if a == 0 else 2.2)], .05, 3, False)
        with p.at(x, 0, 2.3, roll=0 if a == 0 else 38):
            p.box('Wood:brown', -1.2, -.5, 0, 1.2, .5, .2)
    for x in (-5.5, 5.5):
        p.solid(x - .4, -2.5, 0, x + .4, 2.5, 6)


@prop
def Carousel(p, rng):
    with p.at(0, 0, .5, tilt=4):
        p.lathe('Rust:teal', [(0, .1), (4.2, .1), (4.2, .5), (0, .5)], 14)
        p.tube('Rust:steel', [(0, 0, 0), (0, 0, 3.4)], .35, 8)
        for a in range(0, 360, 60):
            with p.at(rot=a):
                p.tube('Rust:yellow', [(.4, 0, 3), (2.8, 0, 3.2), (3.9, 0, 2.2), (3.9, 0, .5)], .13, 5, False)
                p.box('Wood:brown', 1.6, -.9, 1.5, 2.6, .9, 1.7)
    p.solid(-3.6, -3.6, 0, 3.6, 3.6, 1)


@prop
def Sandbox(p, rng):
    for a in range(0, 360, 90):
        with p.at(rot=a):
            p.box('Wood', -6, -6, 0, 6, -5.4, 1.2, 'z', True)
            p.box('Rust:yellow', -6, -6.3, 1.2, 6, -5, 1.45)
    p.rect('Ground', -5.5, -5.5, 5.5, 5.5, .75)
    p.tube('Concrete', [(0, 0, 0), (0, 0, 8)], [.6, .4], 8, False)
    with p.at(0, 0, 7):
        p.lathe('Rust:wine', [(5.4, 0), (4.6, 1.5), (2.8, 2.7), (0, 3.2)], 14)
        p.lathe('Rust:white', [(0, .7), (5.4, 0)], 14)
    p.solid(-.5, -.5, 0, .5, .5, 8)


@prop
def TireRow(p, rng):
    for i in range(5):
        with p.at(-5 + i * 2.5, 0, 0, 90, tilt=90):
            p.lathe('Rust:dark' if i % 2 else 'Rust:white', [(1.0, -.4), (1.5, -.3), (1.5, .3), (1.0, .4), (.8, .3), (.8, -.3), (1., -.4)], 12)
    p.solid(-6, -1.4, 0, 6, 1.4, 1.4)


@prop
def CarpetRack(p, rng):
    for x in (-4, 4):
        p.tube('Rust:steel', [(x, 0, 0), (x, 0, 7.5)], .2, 6)
    for z in (5, 7.5):
        p.tube('Rust:steel', [(-4, 0, z), (4, 0, z)], .16, 6)
    p.card('Sheet', (-.8, -.3, 5.3), (2.3, 0, 0), (0, -.1, 2.2), 0)
    p.card('Sheet', (-.8, .35, 5.8), (2.3, 0, 0), (0, .1, 1.7), 0)


@prop
def ClothesLine(p, rng):
    for x in (-8, 8):
        p.tube('Rust:teal', [(x, 0, 0), (x, 0, 8.5)], .2, 6), p.tube('Rust:teal', [(x, -2.4, 8.2), (x, 2.4, 8.2)], .15, 5)
    for y in (-2.1, 0, 2.1):
        p.tube('Rust:steel', [(-8, y, 8.3), (0, y, 7.6), (8, y, 8.3)], .04, 3, False)
    for x, y in ((-4, 0), (-1.4, 0), (3, 2.1)):
        p.card('Sheet', (x, y, 6.1), (1.2, .1, 0), (0, 0, 1.6), 3)


@prop
def HeatPipe(p, rng):
    """insulated heating pipes on low stands, 28 long"""
    for y in (-1.5, 1.5):
        p.tube('Rust:steel', [(-14, y, 3.4), (14, y, 3.4)], 1.05, 9, False)
        for x in (-9, 2, 11):
            p.tube('Rust:dark', [(x, y, 3.4), (x + .4, y, 3.4)], 1.12, 9, False)
    p.tube('Stucco:cream', [(-5, -1.5, 3.4), (0, -1.5, 3.4)], [1.3, 1.25], 9)
    for x in (-9, 5):
        p.box('Concrete', x - .8, -3.2, 0, x + .8, 3.2, 2.35, 'z')
    p.solid(-14, -2.6, 0, 14, 2.6, 4.5)


@prop
def Rubble(p, rng):
    for i in range(16):
        a, r = rng.uniform(0, 6.3), abs(rng.normal(0, 6))
        with p.at(math.cos(a) * r, math.sin(a) * r * .7, max(0, 3.6 - r * .45), rng.uniform(0, 180), tilt=rng.uniform(-40, 40), roll=rng.uniform(-30, 30)):
            q = rng.uniform(.8, 3.6)
            p.box(('Concrete', 'Panel:pale', 'Concrete', 'Brick:white')[i % 4], -q, -q * .6, -.5, q, q * .6, .5)
    for i in range(5):
        x, y = rng.uniform(-5, 5), rng.uniform(-3, 3)
        p.tube('Rust:steel', [(x, y, 1), (x + 1, y, 4), (x + 2.4, y + .6, 5 + i * .3)], .08, 4, False)
    p.lathe('Ground', [(11, 0), (6, 1.8), (2, 3.2), (0, 3.4)], 12)
    p.ramp(-9, -6, 0, 9, 0, 3.2, '+y'), p.ramp(-9, 0, 0, 9, 6, 3.2, '-y')


@prop
def BrokenSlab(p, rng):
    """torn end of a storey for the collapsed corner; lies along y, wall side at x = 0"""
    e = np.cumsum(rng.uniform(4, 8, 9))
    e = e / e[-1] * 44 - 22
    d = rng.uniform(1.5, 8, 9)
    y0, x0 = -22, 3
    for y, x in zip(e, d):
        for z, s in ((0, 1), (-1, -1)):
            p.poly('Concrete', [(0, y0, z), (x0, y0, z), (x, y, z), (0, y, z)], (0, 0, s))
        p.poly('Concrete', [(x0, y0, -1), (x, y, -1), (x, y, 0), (x0, y0, 0)], (1, 0, 0))
        p.tube('Rust:steel', [(x - .4, y, -.5), (x + 1.4, y, -.6), (x + 2.2, y + .3, -1.8)], .08, 3, False)
        y0, x0 = y, x


@prop
def Garage(p, rng):
    """one lock-up, 12 wide, 20 deep, open at the front"""
    for s in (-1, 1):
        p.wall('y', s * 5.75, .5, -10, 10, 0, 9, (), 'Brick:white', 'Stucco:white') if s < 0 else p.wall('y', 5.75, .5, -10, 10, 0, 9, (), 'Stucco:white', 'Brick:white')
    p.wall('x', 9.75, .5, -5.5, 5.5, 0, 9, (), 'Stucco:white', 'Brick:white')
    p.wall('x', -9.75, .5, -5.5, 5.5, 0, 9, [(-4.5, 4.5, 0, 7.8)], 'Brick:white', 'Stucco:white', 'Concrete')
    p.box('Concrete', -6.2, -10.8, 9, 6.2, 10.2, 9.7, '', True)
    p.rect('Felt', -6.2, -10.8, 6.2, 10.2, 9.72)
    p.rect('Concrete', -5.5, -10, 5.5, 9.5, .05)
    for i in range(3):
        p.box('Wood', -5.4, 8.2, 2 + i * 2, 1, 9.4, 2.2 + i * 2)
        for k in range(3):
            with p.at(-4.4 + k * 1.8, 8.8, 2.2 + i * 2):
                p.lathe('Rust:' + ('teal', 'wine', 'steel')[(i + k) % 3], [(.4, 0), (.4, 1), (0, 1)], 8)
    p.decal(9, (0, 0, .08), (4, 0, 0), (0, 4, 0))


@prop
def GarageDoor(p, rng):
    for s in (-1, 1):
        with p.at(s * 4.5, -10, 0, (0 if s > 0 else 180) + (62 if s > 0 else -28)):
            p.box('Rust:' + ('teal' if s > 0 else 'wine'), -4.4 if s > 0 else -4.4, -.1, .1, 0, .1, 7.7)


@prop
def Substation(p, rng):
    """transformer house, 20 x 16"""
    p.wall('x', -8, 1, -10, 10, 0, 13, [(-8, -2, 0, 8), (3, 7, 8.5, 11)], 'Brick:white', 'Stucco:white', 'Concrete')
    p.wall('x', 8, 1, -10, 10, 0, 13, (), 'Stucco:white', 'Brick:white')
    for s in (-1, 1):
        p.wall('y', s * 9.5, 1, -7.5, 7.5, 0, 13, [(-3, 3, 9, 11)], *(('Brick:white', 'Stucco:white') if s < 0 else ('Stucco:white', 'Brick:white')), 'Concrete')
    p.box('Concrete', -11, -9.5, 13, 11, 9.5, 14, '', True)
    p.rect('Felt', -11, -9.5, 11, 9.5, 14.03), p.rect('Concrete', -9.5, -7.5, 9.5, 7.5, .05)
    with p.at(-8, -8, 0):
        door(p, 6, 7.8, 'Rust:teal', 100, 'Rust:steel')
    p.card('Decal', (5, -8.53, 5), (1.6, 0, 0), (0, 0, 1.6), 7, 4, both=False)
    for x in (2, 6):
        p.box('Rust:steel', x - 1.6, 1, .6, x + 1.6, 6, 6), p.box('Rust:dark', x - 2, 1.5, 1.2, x + 2, 5.5, 4.6)
        for y in (2, 3.5, 5):
            with p.at(x, y, 6):
                p.lathe('Tiles:sand', [(.2, 0), (.45, .3), (.2, .5), (.45, .8), (.2, 1), (.3, 1.6), (0, 1.7)], 8)
        p.solid(x - 2, 1, 0, x + 2, 6, 6)


@prop
def Shop(p, rng):
    """grocery store: 64 x 36, big broken shop windows, flat canopy, back room"""
    g = [(-30 + i * 10 + .5, -30 + i * 10 + 9.5, 1.2, 10.5) for i in range(6) if i != 2]
    p.wall('x', -18, 1, -32, 32, 0, 14, g + [(-9, -2, 0, 9)], 'Tiles:mint', 'Stucco:cream', 'Rust:steel')
    for a, b, c, d in g:
        with p.at((a + b) / 2, -18, c):
            window(p, b - a, d - c, rng, 'Rust:steel', '', .5, 'Concrete')
    p.wall('x', 18, 1, -32, 32, 0, 14, [(20, 25, 0, 8.5), (-24, -18, 8, 11)], 'Stucco:cream', 'Brick:white', 'Concrete')
    for s in (-1, 1):
        p.wall('y', s * 31.5, 1, -17.5, 17.5, 0, 14, (), *(('Brick:white', 'Stucco:cream') if s < 0 else ('Stucco:cream', 'Brick:white')))
    p.wall('x', 6, .8, -31, 31, 0, 13, [(-22, -17, 0, 8.5), (12, 17, 0, 8.5)], 'Tiles:mint', 'Stucco:white', 'Wood:white')
    p.wall('y', 4, .8, 6.4, 17.5, 0, 13, [(9, 13.5, 0, 8.5)], 'Stucco:white', 'Stucco:white', 'Wood:white')
    p.rect('Tiles:sand', -31, -17.5, 31, 6, .04), p.rect('Concrete', -31, 6, 31, 17.5, .04)
    p.box('Concrete', -33, -19.5, 14, 33, 19, 15, '', True), p.rect('Felt', -33, -19.5, 33, 19, 15.03)
    p.box('Concrete', -34, -28, 11.6, 34, -18.5, 12.4, 'Y', True)
    for x in (-31, -10.5, 10.5, 31):
        p.tube('Rust:steel', [(x, -26.5, 0), (x, -26.5, 11.6)], .3, 6, False), p.solid(x - .3, -26.8, 0, x + .3, -26.2, 11.6)
    p.box('Panel:red', -20, -19.6, 15, 20, -19.2, 20.5)
    for x in (-16, 0, 16):
        p.tube('Rust:steel', [(x, -19, 15), (x, -14, 15)], .1, 4), p.tube('Rust:steel', [(x, -19.2, 20), (x, -14, 15)], .1, 4)
    p.box('Concrete', -34, -30, -.4, 34, -18.5, .02, 'Yz')
    # counters and shelves
    p.box('Wood:brown', -28, 0, 0, -10, 2.6, 3.4, 'z', True), p.box('Rust:steel', -28.2, -.2, 3.4, -9.8, 2.8, 3.6)
    for x in (4, 14, 24):
        for z in (.4, 2.8, 5.2):
            p.box('Rust:white', x - 1.2, -13, z, x + 1.2, -1, z + .15)
        for y in (-13, -7, -1.2):
            p.box('Rust:white', x - .1, y, 0, x + .1, y + .2, 7, 'zZ')
        for i in range(7):
            with p.at(x + rng.uniform(-.8, .8), rng.uniform(-12, -2), rng.choice([.55, 2.95, 5.35])):
                p.lathe('Rust:' + ('wine', 'cream', 'teal')[i % 3], [(.35, 0), (.35, .9), (0, .9)], 7)
        p.solid(x - 1.2, -13, 0, x + 1.2, -1, 7)
    for _ in range(9):
        p.decal(int(rng.choice([14, 4, 14])), (rng.uniform(-28, 28), rng.uniform(-15, 3), .06), (2.8, 0, 0), (0, 2.8, 0))


@prop
def SewerGate(p, rng):
    """concrete mouth of the canal under the street, opening towards -y, 14 wide"""
    p.wall('x', 0, 2, -14, 14, -2, 15, [(-6, 6, -2, 11, 6)], 'Concrete', '-', 'Concrete')
    p.box('Concrete', -14.5, -1.6, 15, 14.5, 1.6, 16)
    for s in (-1, 1):
        p.poly('Concrete', [(s * 14, -1, -2), (s * 18, -14, -2), (s * 18, -14, 3), (s * 14, -1, 15)], (-s, -.3, 0)), p.poly('Concrete', [(s * 14, -1, -2), (s * 18, -14, -2), (s * 18, -14, 3), (s * 14, -1, 15)], (s, .3, 0))
    for x in (-4.5, -3, 3, 4.5):
        p.tube('Rust:steel', [(x, -.2, -2), (x, -.2, 10 - abs(x) * .6)], .16, 5, False)
    p.decal(10, (0, -1.05, 11.5), (5, 0, 0), (0, 0, 3)), p.decal(13, (10, -1.05, 6), (3, 0, 0), (0, 0, 3))


# ---------- furniture ----------
@prop(kind='Wardrobe')
def Wardrobe(p, rng):
    p.box('Wood:brown', -2.4, -1, .3, 2.4, 1, 8, 'y')
    p.poly('Stucco:dark', [(-2.3, .6, .4), (2.3, .6, .4), (2.3, .6, 7.9), (-2.3, .6, 7.9)], (0, -1, 0))
    p.box('Wood:brown', -2.4, -1.12, .4, -.05, -1, 7.9, '')
    with p.at(2.4, -1, 0, -70):
        p.box('Wood:brown', -2.35, -.12, .4, 0, 0, 7.9)
    p.box('Wood:brown', -2.6, -1.2, 8, 2.6, 1.1, 8.35)
    p.tube('Rust:steel', [(-2.3, -.2, 6.9), (2.3, -.2, 6.9)], .06, 4, False)
    p.card('Sheet', (1.1, -.2, 5), (.8, .1, 0), (0, 0, 1.8), 3)
    for x in (-2.2, 1.9):
        p.box('Wood:brown', x, -.9, 0, x + .3, .9, .3, 'zZ')
    p.solid(-2.5, -1.1, 0, 2.5, 1, 8.3)


@prop(kind='Crate')
def Crate(p, rng):
    p.box('Wood', -1.7, -1.3, .15, 1.7, 1.3, 2.6)
    for z in (.15, 2.2):
        p.box('Wood:brown', -1.82, -1.42, z, 1.82, 1.42, z + .45, 'zZ')
    for x in (-1.82, 1.42):
        p.box('Wood:brown', x, -1.45, .1, x + .4, 1.45, 2.7, 'z')
    p.box('Wood:brown', -1.8, -1.4, 2.6, 1.8, 1.4, 2.8, 'z')
    p.solid(-1.8, -1.4, 0, 1.8, 1.4, 2.8)


@prop(kind='Corpse')
def Corpse(p, rng):
    """someone who did not make it, under a blanket; boots and a pack show"""
    prof = [(-3, .15, .3), (-2.4, .75, .95), (-1.2, .95, 1.05), (.6, .8, .85), (2.2, .62, .7), (3., .3, .45)]
    k = 6
    ring = lambda y, w, h: [(w * math.cos(math.pi * i / k) * 1.25, y, h * math.sin(math.pi * i / k)) for i in range(k + 1)]
    R = [ring(*q) for q in prof]
    for a, (A, B) in enumerate(zip(R, R[1:])):
        for i in range(k):
            q = [A[i], A[i + 1], B[i + 1], B[i]]
            m = np.mean(q, 0)
            p.poly('Sheet', q, (m[0], 0, m[2] + .2), [(.52 + .46 * (v[1] + 3) / 6, .02 + .46 * (v[0] + 1.3) / 2.6) for v in q], [(v[0], 0, v[2] + .05) for v in q])
    for x in (-.45, .45):
        with p.at(x, 3, 0, rot=12 * x):
            p.box('Wood:brown', -.3, 0, 0, .3, .8, .5, 'z'), p.box('Wood:brown', -.3, .45, .5, .3, .85, 1.15, 'z')
    with p.at(1.9, -1.4, 0, 25):
        p.box('Stucco:olive', -.7, -.5, 0, .7, .5, 1.5, 'z'), p.box('Wood:brown', -.72, -.62, .7, .72, -.5, .95)
    p.decal(15, (-.8, -1.6, .04), (2.4, 0, 0), (0, 2.4, 0))


@prop(kind='Safe')
def Safe(p, rng):
    p.box('Rust:steel', -1.4, -1.2, 0, 1.4, 1.2, 3.6, 'z')
    p.box('Rust:dark', -1.15, -1.32, .3, 1.15, -1.2, 3.3, 'Y')
    with p.at(-.3, -1.32, 2, tilt=90):
        p.lathe('Rust:steel', [(.4, 0), (.4, .2), (.15, .25), (0, .25)], 10)
        for a in (0, 60, 120):
            with p.at(0, 0, .2, a):
                p.tube('Rust:steel', [(-.6, 0, 0), (.6, 0, 0)], .06, 4)
    p.solid(-1.4, -1.3, 0, 1.4, 1.2, 3.6)


@prop(kind='Toolbox')
def Toolbox(p, rng):
    p.box('Rust:wine', -1.1, -.55, 0, 1.1, .55, .9, 'z')
    p.poly('Rust:wine', [(-1.1, -.55, .9), (1.1, -.55, .9), (1.1, 0, 1.3), (-1.1, 0, 1.3)], (0, -1, 1)), p.poly('Rust:wine', [(-1.1, .55, .9), (1.1, .55, .9), (1.1, 0, 1.3), (-1.1, 0, 1.3)], (0, 1, 1))
    for s in (-1, 1):
        p.poly('Rust:wine', [(s * 1.1, -.55, .9), (s * 1.1, .55, .9), (s * 1.1, 0, 1.3)], (s, 0, 0))
    p.tube('Rust:steel', [(-.6, 0, 1.25), (-.6, 0, 1.65), (.6, 0, 1.65), (.6, 0, 1.25)], .08, 5, False)
    for x in (-.7, .5):
        p.box('Rust:steel', x, -.62, .6, x + .2, -.55, 1, 'Y')
    p.solid(-1.1, -.55, 0, 1.1, .55, 1.3)


@prop(kind='MedCabinet')
def MedCabinet(p, rng):
    """hangs on a wall at y = 0, bottom edge at z 3.6"""
    p.box('Rust:white', -1.2, -.8, 3.6, 1.2, 0, 6.2, 'yY')
    p.poly('Rust:white', [(-1.2, -.1, 3.6), (1.2, -.1, 3.6), (1.2, -.1, 6.2), (-1.2, -.1, 6.2)], (0, -1, 0))
    p.box('Rust:white', -1.1, -.7, 4.8, 1.1, -.1, 4.9)
    with p.at(-1.2, -.8, 0, -75):
        p.box('Rust:white', 0, -.08, 3.6, 2.4, 0, 6.2)
        p.box('Panel:red', .95, -.13, 4.3, 1.45, -.08, 5.5, 'Y'), p.box('Panel:red', .6, -.13, 4.65, 1.8, -.08, 5.15, 'Y')
    for x, z, m in ((-.7, 3.6, 'Tiles:mint'), (-.2, 3.6, 'Rust:wine'), (.5, 4.9, 'Tiles:mint')):
        with p.at(x, -.4, z):
            p.lathe(m, [(.17, 0), (.17, .5), (.07, .6), (.07, .75), (0, .75)], 7)


@prop(kind='AmmoBox')
def AmmoBox(p, rng):
    p.box('Wood:olive', -1.8, -.8, .12, 1.8, .8, 1.35)
    p.box('Wood:olive', -1.85, -.85, 1.35, 1.85, .85, 1.6)
    for x in (-1.2, 1):
        p.box('Rust:steel', x, -.9, .1, x + .2, .9, 1.65, 'z')
    p.box('Panel:yellow', -.7, -.84, .5, .7, -.8, 1, 'Y')
    p.solid(-1.8, -.8, 0, 1.8, .8, 1.6)


@prop
def Bed(p, rng):
    for x in (-1.9, 1.9):
        pass
    for y, h in ((-3.8, 3.2), (3.8, 4)):
        p.tube('Rust:white', [(-1.9, y, 0), (-1.9, y, h), (1.9, y, h), (1.9, y, 0)], .13, 6)
        for x in (-1.1, -.4, .4, 1.1):
            p.tube('Rust:white', [(x, y, 1.4), (x, y, h)], .06, 4, False)
    p.box('Rust:steel', -1.9, -3.8, 1.2, 1.9, 3.8, 1.4)
    with p.at(.2, 0, 1.4, 3):
        p.box('Sheet', -1.8, -3.6, 0, 1.8, 3.6, .7, 'z', uv=[(.52, .02), (.98, .02), (.98, .46), (.52, .46)])
    p.box('Stucco:white', -1.2, 2.2, 2.1, 1.3, 3.4, 2.55, 'z')
    p.solid(-2, -3.9, 0, 2, 3.9, 2.1)


@prop
def Sofa(p, rng):
    U = dict(uv=[(.52, .02), (.98, .02), (.98, .46), (.52, .46)])
    p.box('Wood:brown', -3.8, -1.4, .3, 3.8, 1.4, 1)
    p.box('Sheet', -3.3, -1.4, 1, 3.3, .9, 1.9, 'z', **U), p.box('Sheet', -3.4, .8, 1, 3.4, 1.5, 4, 'z', **U)
    for x in (-3.9, 3.3):
        p.box('Wood:brown', x, -1.5, .3, x + .6, 1.4, 2.8)
    p.solid(-3.9, -1.5, 0, 3.9, 1.5, 2)


@prop
def Table(p, rng):
    p.box('Wood:brown', -2.4, -1.6, 2.7, 2.4, 1.6, 2.95)
    for x in (-2.1, 1.8):
        for y in (-1.4, 1.1):
            p.box('Wood:brown', x, y, 0, x + .3, y + .3, 2.7, 'zZ')
    p.decal(14, (0, 0, 2.96), (1.4, 0, 0), (0, 1.3, 0))
    with p.at(1.4, .7, 2.95):
        p.lathe('Rust:white', [(.35, 0), (.45, .5), (.42, .5), (.3, .1), (0, .1)], 9)
    p.solid(-2.4, -1.6, 0, 2.4, 1.6, 2.95)


def chair(p):
    p.box('Wood:brown', -.8, -.8, 1.6, .8, .8, 1.8)
    for x in (-.75, .55):
        p.box('Wood:brown', x, -.75, 0, x + .2, -.55, 1.6, 'zZ'), p.box('Wood:brown', x, .6, 0, x + .2, .8, 3.8, 'z')
    p.box('Wood:brown', -.55, .65, 2.9, .55, .75, 3.7)


@prop
def Chair(p, rng): chair(p)


@prop
def ChairDown(p, rng):
    with p.at(0, 0, .75, tilt=90):
        chair(p)


@prop
def Stove(p, rng):
    p.box('Rust:white', -1.3, -1.2, .2, 1.3, 1.2, 3.3, 'z'), p.box('Rust:dark', -1, -1.26, .8, 1, -1.2, 2.3, 'Y'), p.box('Rust:steel', -1, -1.4, 2.45, 1, -1.3, 2.55)
    for x in (-.6, .6):
        for y in (-.5, .5):
            with p.at(x, y, 3.3):
                p.lathe('Rust:dark', [(.42, 0), (.42, .1), (0, .1)], 9)
    p.box('Rust:white', -1.3, 1.1, 3.3, 1.3, 1.2, 4.6, 'z')
    p.solid(-1.3, -1.2, 0, 1.3, 1.2, 3.3)


@prop
def Fridge(p, rng):
    p.box('Rust:white', -1.3, -1, .2, 1.3, 1.2, 5.4, 'zy'), p.poly('Rust:white', [(-1.1, .6, .3), (1.1, .6, .3), (1.1, .6, 5.2), (-1.1, .6, 5.2)], (0, -1, 0))
    with p.at(1.3, -1, 0, -58):
        p.box('Rust:white', -2.6, -.3, .2, 0, 0, 5.4), p.box('Rust:steel', -2.4, -.5, 2.6, -2.2, -.3, 4)
    p.solid(-1.3, -1, 0, 1.3, 1.2, 5.4)


@prop
def Sink(p, rng):
    p.box('Wood:white', -2, -1, 0, 2, 1, 2.8, 'z'), p.box('Rust:steel', -2.1, -1.1, 2.8, 2.1, 1, 3), p.rect('Rust:dark', -1.6, -.7, .2, .7, 3.02)
    p.tube('Rust:steel', [(-.7, .8, 3), (-.7, .8, 4.2), (-.7, 0, 4.3), (-.7, -.2, 4)], .09, 5)
    p.solid(-2, -1, 0, 2, 1, 3)


@prop
def Bath(p, rng):
    p.box('Tiles:grey', -3, -1.4, 0, 3, 1.4, 2.1, 'zZ')
    q = [(-3, -1.4), (3, -1.4), (3, 1.4), (-3, 1.4)]
    r = [(-2.6, -1), (2.5, -1), (2.5, 1), (-2.6, 1)]
    for i in range(4):
        a, b, c, d = q[i], q[(i + 1) % 4], r[(i + 1) % 4], r[i]
        p.poly('Rust:white', [(*a, 2.1), (*b, 2.1), (*c, 2.1), (*d, 2.1)], (0, 0, 1)), p.poly('Rust:white', [(*d, 2.1), (*c, 2.1), (c[0] * .9, c[1] * .8, .6), (d[0] * .9, d[1] * .8, .6)], (-(c[0] + d[0]), -(c[1] + d[1]), .5))
    p.rect('Rust:white', -2.34, -.8, 2.25, .8, .6)
    p.solid(-3, -1.4, 0, 3, 1.4, 2.1)


@prop
def Toilet(p, rng):
    p.lathe('Rust:white', [(.55, 0), (.4, .5), (.7, 1.2), (.75, 1.5), (.5, 1.5), (.3, 1.), (0, .9)], 9), p.box('Rust:white', -.7, .55, 1.3, .7, 1.2, 3)
    p.solid(-.7, -.7, 0, .7, 1.2, 1.5)


@prop
def Bookcase(p, rng):
    p.box('Wood:brown', -2.4, -.7, 0, 2.4, .7, 7.6, 'zy')
    p.card('Sheet', (0, -.25, 3.9), (2.3, 0, 0), (0, 0, 3.6), 2, both=False)
    for x in (-2.4, 2.2):
        p.box('Wood:brown', x, -.7, 0, x + .2, -.25, 7.6, 'zZY')
    for i in range(5):
        p.box('Wood:brown', -2.2, -.7, i * 1.8 + .1, 2.2, -.25, i * 1.8 + .28, 'Y')
    p.solid(-2.4, -.7, 0, 2.4, .7, 7.6)


@prop
def Television(p, rng):
    p.box('Wood:brown', -1.8, -1, 0, 1.8, 1, 1.9, 'z'), p.box('Wood:brown', -1.5, -1, 1.9, 1.5, .8, 4.2, 'z')
    p.box('Rust:dark', -1.3, -1.08, 2.1, .6, -1, 4, 'Y'), p.box('Glass', -1.2, -1.12, 2.2, .5, -1.08, 3.9, 'Y')
    for z in (3.6, 3):
        with p.at(1.05, -1, z, tilt=90):
            p.lathe('Rust:steel', [(.2, 0), (.2, .12), (0, .12)], 8)
    p.solid(-1.8, -1, 0, 1.8, 1, 4.2)


@prop
def WallCarpet(p, rng):
    p.card('Sheet', (0, -.1, 6), (3.4, 0, 0), (0, 0, 3.4), 0, both=False)
@prop
def Picture(p, rng):
    with p.at(roll=7):
        p.card('Sheet', (0, -.12, 6.4), (1.4, 0, 0), (0, 0, 1.4), 1, both=False)


@prop
def Pram(p, rng):
    for x in (-.9, .9):
        for y in (-1, 1):
            with p.at(x, y, .6, roll=90):
                p.lathe('Rust:dark', [(.6, -.06), (.6, .06), (.48, .06), (.48, -.06), (.6, -.06)], 10)
    p.box('Stucco:blue', -.75, -1.5, 1.4, .75, 1.4, 2.4), p.tube('Rust:steel', [(0, 1.4, 2), (0, 2.4, 3.2)], .08, 4)
    p.lathe('Stucco:blue', [(1., 2.4), (.8, 3.1), (0, 3.5)], 8)


@prop
def BarrelRad(p, rng):
    p.lathe('Rust:yellow', [(1.1, 0), (1.15, .1), (1.1, .2), (1.1, 1.2), (1.18, 1.3), (1.1, 1.4), (1.1, 2.4), (1.18, 2.5), (1.1, 2.6), (1.1, 3.4), (1.15, 3.5), (1., 3.5), (1., 3.4), (0, 3.4)], 12)
    p.card('Decal', (0, -1.16, 1.9), (.75, 0, 0), (0, 0, .75), 7, 4, both=False)
    p.solid(-1, -1, 0, 1, 1, 3.5)


@prop
def Campfire(p, rng):
    for i in range(9):
        a = i * .7
        with p.at(1.6 * math.cos(a), 1.6 * math.sin(a), .25, a * 57):
            p.box('Concrete', -.4, -.35, -.25, .4, .35, .35)
    for a in (0, 60, 120):
        with p.at(0, 0, .4, a, roll=14):
            p.tube('Wood:bark', [(-1.3, 0, 0), (1.3, 0, 0)], .2, 6)
    p.decal(9, (0, 0, .03), (3, 0, 0), (0, 3, 0))


@prop
def StoreShelf(p, rng):
    """cellar shelf with jars"""
    for z in (.4, 2.4, 4.4):
        p.box('Wood', -2.6, -.7, z, 2.6, .7, z + .15)
        for i in range(5):
            if rng.random() < .7:
                with p.at(-2 + i, rng.uniform(-.3, .3), z + .15):
                    p.lathe(('Tiles:mint', 'Rust:cream', 'Rust:wine')[i % 3], [(.33, 0), (.33, .8), (.22, .95), (.24, 1.05), (0, 1.05)], 8)
    for x in (-2.6, 2.4):
        for y in (-.7, .5):
            p.box('Wood', x, y, 0, x + .2, y + .2, 6, 'z')
    p.solid(-2.6, -.7, 0, 2.6, .7, 6)


# ---------- far away and under the street ----------
@prop
def FarBlock(p, rng):
    """a tower of the next estate, only ever seen from far away; dark windows, no inside"""
    w, d, n = 42, 20, 9
    for s, a in ((-1, w), (1, w)):
        for i in range(3):
            p.poly('Panel:pale', [(-w + i * 28, s * d, 0), (-w + i * 28 + 28, s * d, 0), (-w + i * 28 + 28, s * d, n * 12), (-w + i * 28, s * d, n * 12)], (0, s, 0))
        p.poly('Panel:pale', [(s * w, -d, 0), (s * w, d, 0), (s * w, d, n * 12), (s * w, -d, n * 12)], (s, 0, 0))
        for k in range(n):
            for i in range(9):
                x, z = -w + 5 + i * 9.2, k * 12 + 4
                p.poly('Stucco:dark', [(x - 2, s * (d + .1), z), (x + 2, s * (d + .1), z), (x + 2, s * (d + .1), z + 5), (x - 2, s * (d + .1), z + 5)], (0, s, 0))
    p.rect('Felt', -w, -d, w, d, n * 12)
    p.box('Concrete', -8, -6, n * 12, 8, 6, n * 12 + 9, 'z')


SEW = dict(w=7., z0=-19., top=-6.5)


def tunnel(p, y0, y1):
    """vaulted brick canal along y, 14 wide, walkways left and right of a water channel"""
    w, z0, sp = 7., -19., -12.
    k = 8
    arc = [(w * math.cos(math.pi * i / k), sp + 5.5 * math.sin(math.pi * i / k)) for i in range(k + 1)]
    for s in (-1, 1):
        p.poly('Brick:white', [(s * w, y0, z0), (s * w, y1, z0), (s * w, y1, sp), (s * w, y0, sp)], (-s, 0, 0))
        a, b = sorted((s * w, s * 2.6))
        p.rect('Concrete', a, y0, b, y1, z0)
        p.poly('Concrete', [(s * 2.6, y0, z0 - 1.6), (s * 2.6, y1, z0 - 1.6), (s * 2.6, y1, z0), (s * 2.6, y0, z0)], (-s, 0, 0))
        p.solid(min(s * w, s * (w + 1)), y0, z0, max(s * w, s * (w + 1)), y1, sp + 6)
        p.tube('Rust:steel', [(s * 6.3, y0, -10.2), (s * 6.3, y1, -10.2)], .35, 6, False)
    for (a, b), (c, d) in zip(arc, arc[1:]):
        p.poly('Brick:white', [(a, y0, b), (c, y0, d), (c, y1, d), (a, y1, b)], (-(a + c), 0, 2 * (sp + 1) - b - d))
    p.rect('Glass', -2.6, y0, 2.6, y1, z0 - .7)
    p.rect('Stucco:dark', -2.6, y0, 2.6, y1, z0 - 1.6)
    p.solid(-w, y0, z0 - 1.4, w, y1, z0 - .4, 'Concrete'), p.solid(-w, y0, z0 - 1, -2.6, y1, z0), p.solid(2.6, y0, z0 - 1, w, y1, z0), p.solid(-w, y0, -6.4, w, y1, -5.4)


@prop
def SewerTunnel(p, rng):
    """28 long along x"""
    with p.at(rot=90):
        tunnel(p, -14, 14)
        for y in (-13.8, 0):
            for s in (-1, 1):
                p.box('Concrete', min(s * 7, s * 6.5), y - .6, -19, max(s * 7, s * 6.5), y + .6, -12, 'zZ')
        p.decal(3, (6.95, 6, -16), (0, 3, 0), (0, 0, 3)), p.decal(10, (-6.95, -6, -13.5), (0, -2.5, 0), (0, 0, 3))


@prop
def SewerRoom(p, rng):
    """chamber 56 x 56; openings: tunnel on +x, stairs on +y"""
    z0, z1, h = -19, -4.6, 28
    B, K = 'Brick:white', 'Concrete'
    p.wall('y', h, 1, -h, h, z0, z1, [(-7, 7, z0, -6.5, 5.5)], B, '-', B)
    p.wall('y', -h, 1, -h, h, z0, z1, [(-7, 7, z0, -6.5, 5.5)], '-', B, B)
    p.wall('x', h, 1, -h, h, z0, z1, [(-5, 5, z0, -9)], B, '-', B)
    p.wall('x', -h, 1, -h, h, z0, z1, (), '-', B, B)
    p.poly('Stucco:dark', [(-h - 6, -8, z0), (-h - 6, 8, z0), (-h - 6, 8, -5), (-h - 6, -8, -5)], (1, 0, 0))
    for y in (-4.5, -3, -1.5, 0, 1.5, 3, 4.5):
        p.tube('Rust:steel', [(-h, y, z0), (-h, y, -7 - abs(y) * .35)], .2, 5, False)
    p.solid(-h - .5, -7, z0, -h + .5, 7, z1)
    for a, b, c, d in ((-h, 5, h, h), (-h, -h, h, -5)):
        p.rect(K, a, b, c, d, z0), p.solid(a, b, z0 - 1, c, d, z0)
    for s in (-1, 1):
        p.poly(K, [(-h, s * 5, z0 - 1.6), (h, s * 5, z0 - 1.6), (h, s * 5, z0), (-h, s * 5, z0)], (0, -s, 0))
        p.ramp(12, s * 5 if s < 0 else 1.5, z0 - .7, 18, -1.5 if s < 0 else 5, z0, '-y' if s < 0 else '+y')
    p.rect('Glass', -h, -5, h, 5, z0 - .7), p.rect('Stucco:dark', -h, -5, h, 5, z0 - 1.6), p.solid(-h, -5, z0 - 1.4, h, 5, z0 - .4)
    p.box('Wood', -3, -6, z0, 3, 6, z0 + .3, '', True)
    p.rect(K, -h, -h, h, h, z1, -1), p.solid(-h, -h, z1, h, h, z1 + .6)
    for x in (-14, 14):
        for y in (-14, 14):
            p.box(K, x - 1.5, y - 1.5, z0, x + 1.5, y + 1.5, z1, 'zZ', True)
    for y in (-20, 20):
        with p.at(-20, y, z0):
            p.lathe('Rust:teal', [(4, 0), (4, 9), (3.4, 10), (0, 10.4)], 14), p.solid(-3.6, -3.6, 0, 3.6, 3.6, 10)
        p.tube('Rust:steel', [(-20, y, -9), (-20, y, -6.5), (20, y, -6.5), (27.5, y, -6.5)], .8, 8, False)
    for i in range(6):
        p.decal((3, 9, 14)[i % 3], (rng.uniform(-24, 24), rng.uniform(8, 24) * (-1) ** i, z0 + .04), (3, 0, 0), (0, 3, 0))


@prop
def SewerStairs(p, rng):
    """stairs from the chamber (y = 0, z -19) up to the street (y = 32, z 0) in a small brick house"""
    n, z0 = 32, -19.
    dz = 19 / n
    for i in range(n):
        z = z0 + dz * (i + 1)
        p.poly('Concrete', [(-5, i, z - dz), (5, i, z - dz), (5, i, z), (-5, i, z)], (0, -1, 0)), p.rect('Concrete', -5, i, 5, i + 1, z)
    p.ramp(-5, 0, z0, 5, 32, 0, '+y')
    for s in (-1, 1):
        m = ('-', 'Brick:white') if s < 0 else ('Brick:white', '-')
        p.wall('y', s * 5.5, 1, 0, 36, z0, 0, (), *m)
        p.wall('y', s * 5.5, 1, 8, 36, 0, 10, (), 'Brick:white', 'Brick:white')
        p.tube('Rust:steel', [(s * 4.7, 1, z0 + 3.5), (s * 4.7, 32, 3.2)], .15, 5)
    p.wall('x', 8.5, 1, -5, 5, -4.6, 10, (), 'Brick:white', 'Brick:white')
    p.wall('x', 35.5, 1, -5, 5, 0, 10, [(-3, 3, 0, 8)], 'Brick:white', 'Brick:white', 'Concrete')
    p.rect('Concrete', -5, 32, 5, 36, .02), p.solid(-5, 32, -1, 5, 36, 0)
    p.rect('Concrete', -5, 0, 5, 9, -4.6, -1)
    p.box('Concrete', -6.8, 7, 10, 6.8, 37.6, 10.8, '', True), p.rect('Felt', -6.8, 7, 6.8, 37.6, 10.83)
    with p.at(-3, 35.5, 0):
        door(p, 6, 7.9, 'Rust:teal', 110, 'Rust:steel')


@prop
def Helipad(p, rng):
    p.box('Concrete', -34, -34, 0, 34, 34, .6, 'z', True)
    n = 36
    for r0, r1 in ((23, 25.5),):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p.poly('Rust:yellow', [(r * math.cos(t), r * math.sin(t), .64) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))], (0, 0, 1))
    for x0, y0, x1, y1 in ((-9, -12, -5.5, 12), (5.5, -12, 9, 12), (-5.5, -1.75, 5.5, 1.75)):
        p.rect('Rust:white', x0, y0, x1, y1, .64)
    for i in range(8):
        a = math.pi / 4 * i + .39
        with p.at(31 * math.cos(a), 31 * math.sin(a), .6):
            p.lathe('Rust:yellow', [(.7, 0), (.6, .5), (0, .5)], 8), p.lathe('Glass', [(.45, .5), (.3, 1.), (0, 1.1)], 8)
    for _ in range(6):
        p.decal(3, (rng.uniform(-30, 30), rng.uniform(-30, 30), .66), (3, 0, 0), (0, 3, 0))


@prop
def Windsock(p, rng):
    p.tube('Rust:white', [(0, 0, 0), (0, 0, 16)], [.3, .16], 7)
    q = [(0, 0, 15.4), (2, 0, 15.2), (4, 0, 14.4), (5.6, 0, 13.2)]
    p.tube('Panel:red', q, [1., .9, .75, .55], 9, False), p.solid(-.4, -.4, 0, .4, .4, 16)


@prop
def Mound(p, rng):
    p.lathe('Ground', [(16, -.05), (12, .7), (7, 2), (3, 2.8), (0, 3)], 16)
    for r, z in ((13, .55), (9, 1.4), (5, 2.3)):
        p.solid(-r * .75, -r * .75, -1, r * .75, r * .75, z, 'Ground')


@prop
def Tent(p, rng):
    """army field tent, 20 x 16, open towards -y"""
    m = 'Stucco:olive'
    for s in (-1, 1):
        for q, n in ((((s * 10, -8, 0), (s * 10, 8, 0), (s * 10, 8, 6), (s * 10, -8, 6)), (s, 0, 0)), (((s * 10.6, -8.4, 5.7), (s * 10.6, 8.4, 5.7), (0, 8.4, 12), (0, -8.4, 12)), (s, 0, 1.6))):
            p.poly(m, q, n), p.poly(m, q, tuple(-v for v in n))
        p.solid(min(s * 9.8, s * 10.2), -8, 0, max(s * 9.8, s * 10.2), 8, 6, m)
        p.poly(m, [(s * 10, -8, 0), (s * 5, -8, 0), (s * 4, -8, 9.5), (s * 10, -8, 6)], (0, -1, 0)), p.poly(m, [(s * 10, -8, 0), (s * 5, -8, 0), (s * 4, -8, 9.5), (s * 10, -8, 6)], (0, 1, 0))
    back = [(-10, 8, 0), (10, 8, 0), (10, 8, 6), (0, 8, 12), (-10, 8, 6)]
    p.poly(m, back, (0, 1, 0)), p.poly(m, back, (0, -1, 0)), p.solid(-10, 7.8, 0, 10, 8.2, 8, m)
    for y in (-7.8, 7.6):
        p.tube('Wood:bark', [(0, y, 0), (0, y, 11.9)], .2, 5, False)
    p.rect('Sheet', -9, -7, 9, 7, .05)


@prop
def Mast(p, rng):
    """yellow loudspeaker and floodlight mast"""
    for x in (-1.2, 1.2):
        for y in (-1.2, 1.2):
            p.tube('Rust:yellow', [(x, y, 0), (x * .5, y * .5, 34)], .16, 4, False)
    for i in range(8):
        z, q = i * 4.2, 1.2 - .6 * i / 8.
        for a in range(4):
            c, s = [(-1, -1), (1, -1), (1, 1), (-1, 1)][a], [(1, -1), (1, 1), (-1, 1), (-1, -1)][a]
            p.tube('Rust:yellow', [(c[0] * q, c[1] * q, z), (s[0] * (q - .07), s[1] * (q - .07), z + 4.2)], .07, 3, False)
    for a in (20, 200):
        with p.at(0, 0, 32, a, tilt=75):
            p.lathe('Rust:steel', [(.3, .6), (.5, 1.4), (1.3, 3), (1.2, 3), (.4, 1.4)], 10)
    p.box('Rust:steel', -2.4, -1, 34, 2.4, -.2, 35.4)
    p.box('Glass', -2.2, -1.06, 34.2, 2.2, -1, 35.2, 'Y'), p.solid(-1.2, -1.2, 0, 1.2, 1.2, 34)
