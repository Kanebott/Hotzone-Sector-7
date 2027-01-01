"""Furniture and equipment of the public buildings, and rooms furnished with it. Import after props: every @prop adds to props.ALL."""
import math
import numpy as np
import props
from mb import Piece
from props import prop
from facade import sash

CLOTH = dict(uv=[(.52, .02), (.98, .02), (.98, .46), (.52, .46)])


def wheels(p, xs, ys, r=.28, m='Rust:dark'):
    for x in xs:
        for y in ys:
            with p.at(x, y, r, roll=90):
                p.lathe(m, [(r, -.09), (r, .09), (0, .09)], 8)
            p.tube('Rust:steel', [(x, y, r), (x, y, r + .5)], .07, 4, False)


@prop
def WardBed(p, rng):
    """hospital bed, head at +y"""
    wheels(p, (-1.6, 1.6), (-3.4, 3.4))
    for y, h in ((-3.7, 3.1), (3.7, 4.2)):
        p.tube('Rust:white', [(-1.8, y, .7), (-1.8, y, h - .3), (-1.5, y, h), (1.5, y, h), (1.8, y, h - .3), (1.8, y, .7)], .12, 7)
        for z in (1.5, 2.3):
            p.tube('Rust:white', [(-1.8, y, z), (1.8, y, z)], .07, 5, False)
        p.box('Stucco:cream', -1.5, y - .05, 1.6, 1.5, y + .05, h - .5)
    for x in (-1.75, 1.75):
        p.tube('Rust:white', [(x, -3.7, 1.5), (x, 3.7, 1.5)], .1, 5, False)
    p.box('Sheet', -1.65, -3.5, 1.55, 1.65, 1.4, 2.15, 'z', **CLOTH)
    a = [(-1.65, 1.4, 2.15), (1.65, 1.4, 2.15), (1.65, 3.5, 3.1), (-1.65, 3.5, 3.1)]      # raised head end
    p.poly('Sheet', a, (0, -.4, 1), CLOTH['uv'])
    p.poly('Sheet', [(x, y, z - .6) for x, y, z in a], (0, .4, -1), CLOTH['uv'])
    for x in (-1.65, 1.65):
        p.poly('Sheet', [(x, 1.4, 1.55), (x, 3.5, 2.5), (x, 3.5, 3.1), (x, 1.4, 2.15)], (x, 0, 0), [(.52, .02), (.98, .02), (.98, .1), (.52, .1)])
    with p.at(0, 2.7, 2.85, tilt=24):
        p.box('Stucco:white', -1.1, -.7, 0, 1.1, .6, .45, 'z')
    p.solid(-1.8, -3.7, 0, 1.8, 3.7, 2.4)


@prop
def Gurney(p, rng):
    wheels(p, (-.95, .95), (-2.9, 2.9), .34)
    for x in (-1, 1):
        p.tube('Rust:steel', [(x, -2.9, .7), (x * .9, 0, 1.5), (x, 2.9, .7)], .08, 5, False), p.tube('Rust:steel', [(x, -3.2, 2.7), (x, 3.2, 2.7)], .09, 5, False)
        p.tube('Rust:steel', [(x * .9, -1.6, 2.7), (x * .9, 0, 1.5), (x * .9, 1.6, 2.7)], .07, 5, False)
    p.box('Rust:teal', -1.1, -3.3, 2.75, 1.1, 3.3, 3.15, 'z')
    p.card('Sheet', (1.12, -.6, 2.2), (0, 1.5, 0), (.12, 0, .95), 3)
    p.solid(-1.1, -3.3, 0, 1.1, 3.3, 3.1)


@prop
def IVStand(p, rng):
    for i in range(5):
        a = i * 1.257
        p.tube('Rust:steel', [(0, 0, .35), (.8 * math.cos(a), .8 * math.sin(a), .12)], .06, 4)
    p.tube('Rust:steel', [(0, 0, .3), (0, 0, 6.2)], .06, 5, False), p.tube('Rust:steel', [(-.5, 0, 6.3), (-.4, 0, 6.15), (.4, 0, 6.15), (.5, 0, 6.3)], .05, 4)
    for s, m in ((-1, 'Glass'), (1, 'Stucco:cream')):
        with p.at(s * .42, 0, 4.9):
            p.lathe(m, [(0, 0), (.22, .12), (.22, .8), (.1, 1), (.1, 1.12), (0, 1.12)], 8)
    p.tube('Glass', [(.42, 0, 4.9), (.5, .3, 3.6), (.9, .5, 2.8)], .04, 3, False)


@prop
def Wheelchair(p, rng):
    for s in (-1, 1):
        n = 16
        for i in range(n):                                   # big wheel with a hand rim
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p.tube('Rust:dark', [(s * 1.05, .4 + 1.05 * math.cos(a), 1.05 + 1.05 * math.sin(a)), (s * 1.05, .4 + 1.05 * math.cos(b), 1.05 + 1.05 * math.sin(b))], .09, 4, False)
            p.tube('Rust:steel', [(s * 1.05, .4, 1.05), (s * 1.05, .4 + math.cos(a), 1.05 + math.sin(a))], .02, 3, False) if i % 2 else None
        p.tube('Rust:steel', [(s * .85, -.9, 1.7), (s * .85, 1.0, 1.8), (s * .85, 1.2, 3.5), (s * .85, 1.7, 3.6)], .08, 5)
        p.tube('Rust:steel', [(s * .85, .9, 2.6), (s * .85, -.7, 2.6), (s * .85, -.9, 1.7), (s * .85, -1.2, .5)], .07, 5)
        p.box('Wood:brown', s * .85 - .13, -.7, 2.62, s * .85 + .13, .6, 2.76), p.box('Rust:steel', s * .5 - .3, -1.7, .35, s * .5 + .3, -1.1, .42)
        with p.at(s * .85, -.9, .32, roll=90):
            p.lathe('Rust:dark', [(.32, -.07), (.32, .07), (0, .07)], 8)
    p.box('Rust:teal', -.85, -.9, 1.7, .85, 1., 1.85), p.box('Rust:teal', -.85, 1.05, 1.9, .85, 1.18, 3.3)
    p.solid(-1.1, -1, 0, 1.1, 1.3, 2)


@prop
def OpTable(p, rng):
    """operating table under a round lamp on a floor stand"""
    p.box('Rust:steel', -1.2, -1.5, 0, 1.2, 1.5, .35, 'z'), p.tube('Rust:steel', [(0, 0, .3), (0, 0, 2.6)], .5, 10, False)
    p.box('Rust:steel', -1.05, -3.3, 2.6, 1.05, 3.3, 2.8)
    for a, b in ((-3.2, -1.2), (-1.1, 1.6), (1.7, 3.2)):
        p.box('Rust:teal', -1., a, 2.8, 1., b, 3.15, 'z')
    for s in (-1, 1):
        p.box('Rust:teal', *sorted((s * 1.05, s * 2.9))[:1], .5, 2.75, sorted((s * 1.05, s * 2.9))[1], 1.0, 2.9)
    p.tube('Rust:steel', [(2.3, 1.8, .1), (2.3, 1.8, 8.4), (1.9, 1.5, 9.2), (.6, .5, 9.2), (0, 0, 8.4)], .14, 6), p.box('Rust:steel', 1.5, 1, 0, 3.1, 2.6, .25, 'z')
    with p.at(0, 0, 7.4):
        p.lathe('Rust:white', [(2.1, 0), (2.15, .25), (1.6, .8), (.4, 1.05), (0, 1.05)], 18), p.lathe('Stucco:dark', [(0, .3), (2.05, .02)], 18)
        for i in range(7):
            a = i * 1.047
            x, y = (1.35 * math.cos(a), 1.35 * math.sin(a)) if i < 6 else (0, 0)
            with p.at(x, y, 0):
                p.lathe('Glass', [(0, -.04), (.38, -.02), (.42, .1)], 9)
    p.solid(-1.1, -3.3, 0, 1.1, 3.3, 3.1)


@prop
def MedShelf(p, rng):
    """white glass-front cupboard with bottles"""
    p.box('Rust:white', -1.9, -.7, 0, 1.9, .7, 3, 'z'), p.box('Rust:white', -1.9, .55, 3, 1.9, .7, 7), p.box('Rust:white', -1.9, -.7, 6.9, 1.9, .7, 7.1)
    for x in (-1.9, -.05, 1.8):
        p.box('Rust:white', x, -.7, 3, x + .1, .6, 6.9, 'zZ')
    for x in (-.95, .95):
        p.box('Rust:steel', x - .1, -.8, 1.8, x + .1, -.7, 2.3, 'Y'), p.box('Rust:white', x - .85, -.76, .2, x + .85, -.7, 2.8, 'Y')
    for z in (3, 4.3, 5.6):
        p.box('Glass', -1.8, -.6, z, 1.8, .55, z + .06, 'xX')
        for i in range(6):
            if rng.random() < .7:
                with p.at(-1.5 + i * .6, rng.uniform(-.2, .3), z + .06):
                    r = rng.uniform(.13, .22)
                    p.lathe(('Tiles:mint', 'Rust:wine', 'Rust:white', 'Wood:brown')[int(rng.integers(4))], [(r, 0), (r, .5), (r * .45, .62), (r * .45, .8), (0, .8)], 7)
    p.poly('Glass', [(-1.8, -.66, 3.05), (-.1, -.66, 3.05), (-.1, -.66, 6.9), (-1.8, -.66, 6.9)], (0, -1, 0))
    p.solid(-1.9, -.7, 0, 1.9, .7, 7.1)


@prop
def Desk(p, rng):
    """office desk with papers, a telephone and a lamp; the chair side is +y"""
    p.box('Wood:brown', -2.9, -1.4, 2.6, 2.9, 1.4, 2.82)
    for s in (-1, 1):
        a, b = sorted((s * 2.7, s * 1.3))
        p.box('Wood:brown', a, -1.2, .1, b, 1.2, 2.6, 'Z')
        for i in range(3):
            p.box('Wood:brown', a + .1, 1.2, .3 + i * .78, b - .1, 1.28, .98 + i * .78, 'y'), p.box('Rust:steel', (a + b) / 2 - .2, 1.28, .6 + i * .78, (a + b) / 2 + .2, 1.36, .7 + i * .78, 'y')
    p.box('Wood:brown', -1.3, -1.15, .8, 1.3, -1.05, 2.6)
    p.decal(14, (.2, .1, 2.83), (1.7, .2, 0), (-.15, 1.1, 0))
    p.box('Rust:dark', 1.5, -.9, 2.82, 2.4, -.2, 3.2, 'z'), p.tube('Rust:dark', [(1.4, -.55, 3.25), (1.55, -.55, 3.42), (2.35, -.55, 3.42), (2.5, -.55, 3.25)], .11, 6)
    p.tube('Rust:teal', [(-2.3, -.9, 2.85), (-2.3, -.9, 4.2), (-1.9, -.6, 4.7)], .07, 5)
    with p.at(-2.3, -.9, 2.82):
        p.lathe('Rust:teal', [(.5, 0), (.4, .12), (0, .14)], 10)
    with p.at(-1.75, -.5, 4.35, 0, tilt=25):
        p.lathe('Rust:teal', [(.6, 0), (.2, .5), (0, .55)], 10)
    p.solid(-2.9, -1.4, 0, 2.9, 1.4, 2.82)


@prop
def Files(p, rng):
    """steel filing cabinet, one drawer left open"""
    p.box('Rust:olive', -1.1, -1, 0, 1.1, 1, 5.2, 'z')
    for i in range(4):
        z, y = .15 + i * 1.27, -1.7 if i == 2 else -1.
        p.box('Rust:olive', -1., y - .08, z, 1., y, z + 1.15, '' if i == 2 else 'Y'), p.box('Rust:steel', -.3, y - .18, z + .7, .3, y - .08, z + .82, 'Y'), p.box('Stucco:cream', -.35, y - .1, z + .88, .35, y - .08, z + 1.06, 'Y')
        if i == 2:
            for x in (-.95, .9):
                p.box('Rust:olive', x, y, z, x + .05, -1, z + 1, 'yY')
            p.rect('Rust:olive', -.95, y, .95, -1, z)
            for k in range(4):
                p.box('Stucco:cream', -.8, y + .1 + k * .14, z, .8, y + .15 + k * .14, z + .95 + .1 * (k % 2), 'z')
    p.solid(-1.1, -1.1, 0, 1.1, 1, 5.2)


@prop
def Lockers(p, rng):
    """row of four steel lockers"""
    m = 'Rust:teal'
    p.box(m, -3, -.8, .25, 3, .8, 7, 'Y')
    p.poly('Stucco:dark', [(-3, -.4, .3), (3, -.4, .3), (3, -.4, 6.9), (-3, -.4, 6.9)], (0, -1, 0))
    for i in range(4):
        x = -3 + i * 1.5
        p.box(m, x - .05, -.8, .25, x + .05, -.4, 7, 'zZY')
        with p.at(x + .05, -.8, 0, -(0, 0, 70, 12)[i]):
            p.box(m, 0, -.08, .3, 1.38, 0, 6.95)
            for z in (5.8, 6.05, 6.3):
                p.box('Rust:dark', .35, -.1, z, 1.05, -.08, z + .1, 'Y')
            p.box('Rust:steel', 1.15, -.18, 3.4, 1.25, -.08, 4, 'Y')
    for x in (-2.9, 2.7):
        p.box(m, x, -.7, 0, x + .2, .7, .25, 'zZ')
    p.solid(-3, -.85, 0, 3, .8, 7)


@prop
def SeatRow(p, rng):
    """four folding seats of a waiting room, back at +y"""
    for i in range(4):
        x = -3.3 + i * 2.2
        up = i == 2
        with p.at(x, .2, 1.65, tilt=78 if up else 0):
            p.box('Wood:brown', -.95, -1.35, 0, .95, 0, .14)
        p.box('Wood:brown', -.95 + x, .25, 2.1, .95 + x, .39, 3.8)
    for i in range(5):
        x = -4.4 + i * 2.2
        p.tube('Rust:dark', [(x, -.9, .08), (x, .6, .08), (x, .3, 1.6), (x, .45, 3.7)], .08, 5), p.box('Wood:brown', x - .12, -.9, 2.55, x + .12, .35, 2.68)
        p.tube('Rust:dark', [(x, .3, 1.6), (x, -.8, 2.5)], .07, 4, False)
    p.solid(-4.5, -1, 0, 4.5, .6, 2)


@prop
def Basin(p, rng):
    """wash basin on a tiled strip, back at +y"""
    p.box('Tiles:grey', -1.7, -.06, 1.8, 1.7, 0, 6.4, 'y')
    q, r = [(-1.05, -1.5), (1.05, -1.5), (1.2, -.05), (-1.2, -.05)], [(-.75, -1.25), (.75, -1.25), (.85, -.45), (-.85, -.45)]
    for i in range(4):
        a, b, c, d = q[i], q[(i + 1) % 4], r[(i + 1) % 4], r[i]
        n = ((a[0] + b[0]), (a[1] + b[1] + 1.5), -.4)
        p.poly('Rust:white', [(*a, 2.9), (*b, 2.9), (b[0] * .55, (b[1] - .6) * .55, 2.1), (a[0] * .55, (a[1] - .6) * .55, 2.1)], n), p.poly('Rust:white', [(*a, 2.9), (*b, 2.9), (*c, 2.9), (*d, 2.9)], (0, 0, 1))
        p.poly('Rust:white', [(*d, 2.9), (*c, 2.9), (c[0] * .5, c[1] * .9, 2.4), (d[0] * .5, d[1] * .9, 2.4)], (-(c[0] + d[0]), -(c[1] + d[1] + 1.7), .5))
    p.rect('Stucco:dark', -.43, -1.13, .43, -.4, 2.4)
    p.tube('Rust:steel', [(0, -.8, 2.2), (0, -.7, 1.4), (0, -.1, 1.3)], .12, 6), p.tube('Rust:steel', [(0, -.1, 3.7), (0, -.7, 3.9), (0, -.9, 3.6)], .08, 6)
    p.box('Glass', -.9, -.12, 4.3, .9, -.07, 6.2), p.solid(-1.2, -1.5, 0, 1.2, 0, 2.9)


@prop
def Screen(p, rng):
    """folding cloth screen between beds"""
    x, y = -2.6, 0
    for i, a in enumerate((18, -22, 16)):
        with p.at(x, y, 0, a):
            p.tube('Rust:white', [(0, 0, 0), (0, 0, 5.8), (1.8, 0, 5.8), (1.8, 0, 0)], .07, 5)
            p.card('Sheet', (.9, 0, 3.4), (.82, 0, 0), (0, 0, 2.2), 3)
        x, y = x + 1.85 * math.cos(math.radians(a)), y + 1.85 * math.sin(math.radians(a))


@prop
def XRay(p, rng):
    """old X-ray machine: table, column, tube head"""
    p.box('Rust:cream', -1.6, -4, 0, 1.6, 4, 2.4, 'z', True), p.box('Rust:steel', -1.8, -4.3, 2.4, 1.8, 4.3, 2.75), p.box('Rust:steel', 1.7, -4.3, .3, 2.3, 4.3, .8)
    p.box('Rust:cream', 2.1, .2, .1, 3.3, 1.4, 9.4, 'z', True), p.box('Rust:steel', 1.95, .1, 6.2, 3.45, 1.5, 7.8), p.tube('Rust:steel', [(2.6, .8, 7), (0, .8, 7)], .35, 8)
    p.box('Rust:cream', -.9, -.1, 6.2, .9, 1.7, 7.8)
    with p.at(0, .8, 5):
        p.lathe('Rust:dark', [(.55, 0), (.8, .1), (.45, 1.2)], 12), p.lathe('Glass', [(0, .1), (.5, .05)], 12)
    p.tube('Rust:dark', [(.8, 1.2, 7.6), (2, 2.4, 9.8), (3.2, 2, 11)], .14, 6, False)
    for i in range(3):
        p.box('Panel:yellow', 2.3 + i * .3, .14, 4.2, 2.45 + i * .3, .2, 5.2, 'Y')


@prop
def Ambulance(p, rng):
    """old white van with a teal stripe, 19 long along y, nose at -y, rear doors open"""
    W, L = 3.4, 9.5
    m = 'Rust:white'
    prof = [(-9.5, 1.3), (-9.6, 3.0), (-9.2, 3.9), (-6.6, 4.5), (-4.5, 8.2), (-3.4, 8.7), (9.0, 8.7), (9.4, 8.2), (9.5, 1.3)]     # side view y, z
    wy = (-6.4, 5.6)
    for a, b in zip(prof, prof[1:-1]):
        gl = a == (-6.6, 4.5)
        n = (0, -(b[1] - a[1]), b[0] - a[0])
        t = .32
        A, B = [(-W + t, a[0], a[1]), (W - t, a[0], a[1])], [(W - t, b[0], b[1]), (-W + t, b[0], b[1])]
        p.poly(m, A + B, n)
        if gl:
            f = lambda q, k: tuple(A[0][i] * (1 - k) + B[1][i] * k for i in range(3)) if q < 0 else tuple(A[1][i] * (1 - k) + B[0][i] * k for i in range(3))
            u = [f(-1, .08), f(1, .08), f(1, .82), f(-1, .82)]
            p.poly('Stucco:dark', [(x * .94, y - .02, z + .02) for x, y, z in u], n), p.poly('Glass', [(x * .94, y - .05, z + .04) for x, y, z in u], n)
        for s in (-1, 1):                                    # rounded long edges
            p.poly(m, [(s * (W - t), a[0], a[1]), (s * (W - t), b[0], b[1]), (s * W, b[0] + (.25 if b[0] < 0 else -.1), b[1] - t), (s * W, a[0] + (.25 if a[0] < 0 else -.1), a[1] - t)], (s, n[1] * .1, .8))
    for s in (-1, 1):                                        # sides as columns of rectangles, cut out round the wheels
        ys = sorted({-9.25, -6.5, -4.3, -3.2, 9.35, *[w + d for w in wy for d in (-1.9, -1.3, -.6, .6, 1.3, 1.9)]})
        hi = lambda y: float(np.interp(y, [a[0] for a in prof[1:-1]], [a[1] for a in prof[1:-1]])) - .32

        def lo(y):
            for w in wy:
                if abs(y - w) < 1.91:
                    return 1.25 + math.sqrt(max(0, 1 - ((y - w) / 1.9) ** 2)) * 1.95
            return 1.25
        for a, b in zip(ys, ys[1:]):
            for z0, z1, k in ((None, 3.6, m), (3.6, 4.3, 'Rust:teal'), (4.3, None, m)):
                q0, q1 = (max(lo(v), z0 or 0) for v in (a, b))
                r0, r1 = (min(hi(v), z1 or 99) for v in (a, b))
                if r0 > q0 + .01 or r1 > q1 + .01:
                    p.poly(k, [(s * W, a, q0), (s * W, b, q1), (s * W, b, max(r1, q1)), (s * W, a, max(r0, q0))], (s, 0, 0))
        for w in wy:
            with p.at(s * (W - 1.05), w, 1.55, roll=90 * s):
                p.lathe('Rust:dark', [(1.1, -.1), (1.5, .1), (1.55, .8), (1.35, 1.0), (.95, .95)], 14), p.lathe('Rust:steel', [(.95, .9), (.75, .7), (.35, .85), (0, .85)], 12)
            for i in range(8):                               # dark wheel house
                a, b = math.pi * i / 8, math.pi * (i + 1) / 8
                p.poly('Stucco:dark', [(s * W, w + 1.9 * math.cos(a), 1.25 + 1.95 * math.sin(a)), (s * W, w + 1.9 * math.cos(b), 1.25 + 1.95 * math.sin(b)), (s * 1.6, w + 1.9 * math.cos(b), 1.25 + 1.95 * math.sin(b)), (s * 1.6, w + 1.9 * math.cos(a), 1.25 + 1.95 * math.sin(a))], (0, -math.cos((a + b) / 2), -math.sin((a + b) / 2)))
        for a, b in ((-5.2, -2.4), (.2, 3.0), (3.6, 6.4)):   # windows
            z1 = 7.6 if a > -5 else 7.3
            q = [(s * (W + .02), a if a > -5 else a + .4, 5.0), (s * (W + .02), b, 5.0), (s * (W + .02), b, z1), (s * (W + .02), a + (0 if a > -5 else 1.55), z1)]
            p.poly('Stucco:dark', q, (s, 0, 0)), p.poly('Glass', [(x + s * .03, y, z) for x, y, z in q], (s, 0, 0))
            for (_, y0, z0), (_, y1, zz) in zip(q, q[1:] + q[:1]):
                p.tube('Rust:dark', [(s * (W + .02), y0, z0), (s * (W + .02), y1, zz)], .08, 4, False)
        for y in (-5.5, -2.1, .0):                           # shut lines and handles
            p.box('Rust:dark', *sorted((s * W, s * (W + .015)))[:1], y - .03, 1.5, sorted((s * W, s * (W + .015)))[1], y + .03, 8.2)
        p.box('Rust:steel', *sorted((s * W, s * (W + .14)))[:1], -2.9, 4.4, sorted((s * W, s * (W + .14)))[1], -2.3, 4.55)
        p.tube('Rust:dark', [(s * W, -4.9, 5.2), (s * (W + .7), -5.2, 5.5)], .06, 4), p.box('Rust:dark', *sorted((s * (W + .4), s * (W + 1.1)))[:1], -5.35, 5.1, sorted((s * (W + .4), s * (W + 1.1)))[1], -5.2, 6.2)
        with p.at(s * (W + .03), 4.6, 6.2, 90 * s):
            pass
        for a, b in ((-.9, .9),):                            # green cross
            x0, x1 = sorted((s * W, s * (W + .03)))
            p.box('Rust:teal', x0, -1.6 - .9, 5.7, x1, -1.6 + .9, 6.3) if 0 else None
        with p.at(s * 2.4, -9.62, 3.1, tilt=90):
            p.lathe('Rust:steel', [(.62, -.1), (.62, .1), (.5, .12)], 12), p.lathe('Glass', [(.5, .08), (.25, .2), (0, .22)], 12)
    p.box('Rust:dark', -1.5, -9.68, 2.5, 1.5, -9.5, 3.6, 'Y')
    for i in range(5):
        p.box('Rust:steel', -1.45, -9.76, 2.6 + i * .2, 1.45, -9.66, 2.68 + i * .2, 'Y')
    p.box('Rust:steel', -3.5, -10.0, 1.5, 3.5, -9.6, 2.0), p.box('Rust:steel', -3.4, 9.5, 1.3, 3.4, 9.9, 1.8)
    p.rect('Rust:dark', -3.3, -9.4, 3.3, 9.4, 1.28, -1)
    with p.at(0, -2.2, 8.7):                                 # beacon
        p.lathe('Rust:steel', [(.7, 0), (.7, .15)], 12), p.lathe('Rust:teal', [(.55, .15), (.55, .8), (.35, 1.05), (0, 1.1)], 12)
    # open back: dark hold with a stretcher
    p.poly('Stucco:dark', [(-3.1, 9.52, 1.9), (3.1, 9.52, 1.9), (3.1, 9.52, 8.1), (-3.1, 9.52, 8.1)], (0, 1, 0)) if 0 else None
    for s, a in ((-1, 105), (1, 80)):
        with p.at(s * 3.3, 9.45, 0, s * -a if s > 0 else a):
            x0, x1 = (-3.2, 0) if s > 0 else (0, 3.2)
            p.box(m, x0, -.06, 1.6, x1, .1, 8.2), p.box('Stucco:dark', x0 + .5, .1, 5, x1 - .5, .13, 7.5, 'y'), p.box('Rust:teal', x0, .1, 3.6, x1, .12, 4.3, 'y')
    for q, n in (([(-3.2, 2, 1.9), (3.2, 2, 1.9), (3.2, 9.4, 1.9), (-3.2, 9.4, 1.9)], (0, 0, 1)), ([(-3.2, 2, 8.3), (3.2, 2, 8.3), (3.2, 9.4, 8.3), (-3.2, 9.4, 8.3)], (0, 0, -1)), ([(-3.2, 2, 1.9), (3.2, 2, 1.9), (3.2, 2, 8.3), (-3.2, 2, 8.3)], (0, 1, 0)),
                 ([(-3.2, 2, 1.9), (-3.2, 9.4, 1.9), (-3.2, 9.4, 8.3), (-3.2, 2, 8.3)], (1, 0, 0)), ([(3.2, 2, 1.9), (3.2, 9.4, 1.9), (3.2, 9.4, 8.3), (3.2, 2, 8.3)], (-1, 0, 0))):
        p.poly('Stucco:white', q, n)
    p.box('Rust:steel', -2.8, 3, 3.0, -.8, 8.9, 3.15), p.box('Rust:teal', -2.7, 3, 3.15, -.9, 8.8, 3.45), p.box('Rust:cream', 1.6, 3, 1.9, 3.1, 7, 3.4)
    for s in (-1, 1):
        p.decal(1, (s * (W + .03), 7.6, 3), (0, -1.6 * s, 0), (0, 0, 1.6)) if 0 else None
    p.solid(-3.4, -9.7, 1.0, 3.4, 9.6, 8.7), p.solid(-3.4, -9.7, 0, 3.4, 9.6, 1.0)


@prop
def Fountain(p, rng):
    """round stone basin with a two-storey bowl, dry leaves in brown water"""
    p.lathe('Stone', [(15, 0), (15, .5), (14.2, .55), (14.2, 2.0), (14.7, 2.2), (14.7, 2.7), (12.9, 2.7), (12.9, .5)], 32)
    p.lathe('Water', [(12.9, 1.5), (0, 1.5)], 24)
    p.lathe('Stone', [(3.2, .5), (3.2, 1.8), (2.2, 2.2), (1.4, 3.4), (1.2, 5.2), (2.0, 5.8), (5.2, 6.9), (5.6, 7.4), (5.2, 7.5), (1.6, 6.8), (.9, 7.2), (.7, 9), (1.2, 9.5), (2.4, 10.1), (2.6, 10.5), (2.2, 10.5), (.6, 10.1), (.4, 11.2), (0, 11.6)], 20)
    for i in range(5):
        a = i * 1.3
        p.decal(4 if i % 2 else 9, (9 * math.cos(a), 9 * math.sin(a), 1.52), (2.2, 0, 0), (0, 2.2, 0))
    for i in range(10):
        a, b = math.pi * i / 5, math.pi * (i + 1) / 5
        x, y = 13.8 * math.cos((a + b) / 2), 13.8 * math.sin((a + b) / 2)
        with p.at(x, y, 0, math.degrees((a + b) / 2)):
            p.solid(-1, -4.4, 0, 1.1, 4.4, 2.7)
    p.solid(-13, -13, 0, 13, 13, .9) if 0 else p.solid(-9.5, -9.5, 0, 9.5, 9.5, .9)
    p.solid(-2, -2, 0, 2, 2, 8)


@prop
def Boiler(p, rng):
    """horizontal steam boiler with fire doors at -y, 26 long"""
    p.box('Brick:white', -5.5, -11, 0, 5.5, 13, 5, 'z', True)
    for y0, y1, r in ((-11.5, 13.4, 4.6),):
        with p.at(0, y0, 7.6, tilt=-90):
            L = y1 - y0
            p.lathe('Rust:steel', [(0, 0), (r - .8, .1), (r, .7), (r, L - .7), (r - .8, L), (0, L)], 22)
            for z in (4, 9, 14, 19):
                p.lathe('Rust:dark', [(r + .02, z), (r + .12, z), (r + .12, z + .5), (r + .02, z + .5)], 22)
    for x in (-2, 2):
        with p.at(x, -11.5, 7.4, tilt=90):
            p.lathe('Rust:dark', [(1.5, 0), (1.5, .35), (1.2, .5), (0, .5)], 14)
            for i in range(6):
                with p.at(1.35 * math.cos(i * 1.047), 1.35 * math.sin(i * 1.047), .35):
                    p.lathe('Rust:steel', [(.14, 0), (.14, .15), (0, .15)], 6)
        p.box('Rust:dark', x - 1.4, -11.3, 1, x + 1.4, -11, 3.2, 'Y')
    with p.at(0, -11.6, 10.6, tilt=90):
        p.lathe('Rust:white', [(.75, 0), (.75, .3), (.65, .32), (0, .3)], 14)
    p.tube('Rust:steel', [(0, 6, 12), (0, 6, 16), (0, 18, 16)], 1.1, 12), p.tube('Rust:teal', [(-3, -6, 11), (-3, -6, 14.5), (-12, -6, 14.5)], .5, 8)
    with p.at(-3, -6, 13):
        p.lathe('Panel:red', [(.9, 0), (.9, .15), (.7, .15)], 12) if 0 else p.lathe('Rust:wine', [(.95, 0), (.95, .16), (.7, .16), (.7, 0)], 12)
    p.solid(-4.6, -11.5, 5, 4.6, 13.4, 12)


# ---------- furnished rooms: x -7.4 .. 7.4, window at y = -10.5, door in the middle of y = 10.5 ----------
W, B, L_ = 'WardBed', 'Basin', 'Lockers'
ROOMS = dict(
    ward=[[(W, -5.4, -6.3, 180), (W, 5.4, -6.3, 180), (W, 5.4, 4.6, 0), ('IVStand', -2.7, -8, 0), (B, -7.3, 4, -90), ('Chair', -3, -5, 40), ('Curtain', 0, 0, 0)],
          [(W, -5.4, -6.3, 180), (W, 0, -6.4, 172), (W, 5.4, -6.3, 180), ('IVStand', 2.6, -8.2, 0), (B, 7.3, 5, 90), ('Screen', -4.6, .4, 0), ('Wheelchair', -5, 7.5, 140)],
          [(W, -5.4, 5, 0), (W, 5.2, -5.6, 165), ('IVStand', 3, 1.5, 0), ('ChairDown', -3, -6, 30), (B, 7.3, 5, 90), ('Gurney', -5.8, -5, 4)]],
    office=[[('Desk', 1.5, -5, 180), ('Chair', 1.8, -7.6, 175), ('Files', -6.2, -8.8, 90), ('Files', -6.2, -6.3, 90), ('Bookcase', 6.6, -1, -90), ('Chair', -1, -1.2, 10), (B, -7.3, 4, -90)],
            [('Desk', -3.6, -3, 90), ('ChairDown', -.5, -3.5, 200), ('Bookcase', 6.6, -4, -90), ('Bookcase', 6.6, 1.2, -90), ('Files', 6.2, -8.8, -90), ('Sofa', -6, 6, 90)]],
    exam=[[('Gurney', 5.8, -3, 0), ('MedShelf', -6.6, -4, 90), ('MedShelf', -6.6, .3, 90), ('Desk', .5, -8, 0), ('Chair', .4, -5.4, 0), (B, 7.3, 4.5, 90), ('Screen', 3.5, 2.6, 0)],
          [('XRay', 2, -3, 0), ('Desk', -5.8, -5, 90), ('Chair', -3.4, -5, -80), ('Files', -6.2, 1.5, 90)]],
    surgery=[[('OpTable', 0, -2.5, 0), ('MedShelf', -6.6, -5, 90), ('MedShelf', -6.6, -.8, 90), ('IVStand', 2.6, .8, 0), ('Gurney', 5.8, -5, 3), (B, 7.3, 3.4, 90), (B, 7.3, 7, 90)]],
    store=[[('StoreShelf', -6.6, -6, 90), ('StoreShelf', -6.6, .2, 90), ('StoreShelf', 6.6, -6, 90), (L_, 6.5, 2.2, -90)], [(L_, -6.5, -6, 90), (L_, -6.5, .4, 90), (L_, 6.5, -6, -90), ('Bench', 1, -4, 90)]],
    bath=[[('Toilet', -6, -9, 180), ('Toilet', -2, -9, 180), ('Toilet', 2, -9, 180), ('Bath', 5.7, -4, 90), (B, -7.3, -2, -90), (B, -7.3, 1.4, -90), (B, -7.3, 4.8, -90)]],
    wait=[[('SeatRow', 3, -9, 180), ('SeatRow', -6.4, -4, 90), ('SeatRow', 6.4, -1, -90), ('Pram', 1, -4, 60)]],
    empty=[[]])
# places for a container per room type: name, x, y, rot. Checked against the furniture when it is placed
SLOTS = [('Wardrobe', -4.6, 9.2, 180 + 180), ('MedCabinet', -7.25, 1, 90), ('MedCabinet', 7.25, 1.2, -90), ('Toolbox', 5.8, 8.6, 10), ('Crate', 5.4, 8.6, 5), ('Corpse', 2.4, 2.4, 60), ('AmmoBox', -5, 8.8, 0), ('Safe', 5.6, 9, 0), ('Crate', 5.4, -8.4, 0), ('Corpse', -2.5, 1, -30)]
WANT = dict(ward=('MedCabinet', 'Wardrobe', 'Corpse', 'Toolbox'), office=('Safe', 'Wardrobe', 'AmmoBox'), exam=('MedCabinet', 'Corpse', 'Safe'), surgery=('MedCabinet', 'Corpse'), store=('Crate', 'Toolbox', 'AmmoBox', 'Crate'), bath=('Corpse', 'Toolbox'), wait=('Corpse', 'Crate'), empty=('Crate', 'Corpse', 'AmmoBox'))


def compose(name, items):
    """one piece out of several pieces of furniture"""
    p = Piece(name)
    for n, x, y, r in items:
        if n not in props.ALL:
            continue
        if n not in LIB:
            LIB[n] = props.ALL[n]()
        q = LIB[n]
        with p.at(x, y, 0, r):
            for m, F in q.faces.items():
                R = p.M[:3, :3]
                p.faces.setdefault(m, []).extend((P @ R.T + p.M[:3, 3], U, N @ R.T) for P, U, N in F)
            for c in q.col:
                p.solid(*c)
    return p


LIB = {}


def slots(kind, v):
    L = ROOMS[kind][v]
    return [s for s in SLOTS if s[0] in WANT.get(kind, ()) and all(math.hypot(s[1] - x, s[2] - y) > (4.3 if n != 'Curtain' else 0) for n, x, y, _ in L)]
