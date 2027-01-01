"""Market square: glass and iron market hall, stalls, cinema, church, tram, monument."""
import math
import numpy as np
from mb import Piece
from props import prop
from town import bighall
from works import beam, steel_window, truss, TAU
from facade import U, block, frame, ledge, shade

BR = 'Brick:white'
CLOTH = ('Stucco:rose', 'Stucco:green', 'Stucco:blue')


def ball(p, m, r, n=7, k=5):
    p.lathe(m, [(r * math.sin(math.pi * i / k), -r * math.cos(math.pi * i / k)) for i in range(k + 1)], n)


# ---------- market hall ----------
def market_bay(v):
    """21 wide slice, 62 deep, aisles and a high nave with a glass ridge"""
    p, rng = Piece('MarketBay%d' % v), np.random.default_rng(70 + v)
    for rot in (0, 180):
        with p.at(rot=rot):
            o = [(x - 2.6, x + 2.6, 4.5, 13.6, 2.6) for x in (-7, 0, 7)]
            p.wall('x', -30.5, 1, -10.5, 10.5, 0, 17, o, BR, 'Tiles:grey', 'Stone', off=(0, 1))
            for a, b, c, d, r in o:
                with p.at((a + b) / 2, -30.5, c):
                    steel_window(p, 5.2, 6.5, rng, .6, 1.75)
                block(p, 'Stone', a - .4, b + .4, c - .8, c, -31, -31.8, .1, U(rng))
                for i in range(7):                           # stones of the arch
                    t0, t1 = math.pi * i / 7, math.pi * (i + 1) / 7
                    q = [((a + b) / 2 - R * math.cos(t), -31.35, 11 + R * math.sin(t)) for R, t in ((2.6, t0), (3.5, t0), (3.5, t1), (2.6, t1))]
                    p.poly('Stone', q, (0, -1, 0), off=U(rng))
                    p.poly('Stone', [q[1], q[2], (q[2][0], -31, q[2][2]), (q[1][0], -31, q[1][2])], (-math.cos((t0 + t1) / 2), 0, math.sin((t0 + t1) / 2)))
            for x in (-10.5, 10.5):
                block(p, BR, max(x - .9, -10.5), min(x + .9, 10.5), 2, 15.4, -31, -31.9, .06, (0, 1), skip='bt')
            for i in range(4):
                block(p, 'Stone', -10.5 + i * 5.25, -5.25 + i * 5.25, 0, 2, -31, -32.1, .12, U(rng), skip='b')
            ledge(p, 'Stone', -10.5, 10.5, [(.3, -.5), (1.2, 0), (1.6, .7), (1.6, 1.5), (.2, 1.8)], -31, 15.4, U(rng), False)
            s = 1
            gone = v == 1 and rot == 0
            for a, b in ((-10.5, -2), (4, 10.5)) if gone else ((-10.5, 10.5),):
                p.poly('Rust:zinc', [(a, -31.4, 17.1), (b, -31.4, 17.1), (b, -14, 21.4), (a, -14, 21.4)], (0, -.25, 1)), p.poly('Wood:old', [(a, -31.4, 16.9), (b, -31.4, 16.9), (b, -14, 21.2), (a, -14, 21.2)], (0, .25, -1))
            for x in (-10.5, 0):
                beam(p, 'Rust:teal', (x, -30, 16.8), (x, -14, 20.8), .22), beam(p, 'Rust:teal', (x, -30, 14.4), (x, -14, 18), .14)
            # nave wall of glass, columns, roof
            with p.at(0, -14, 21.6):
                steel_window(p, 21, 5.6, rng, .6, 2.6)
            p.box('Rust:teal', -10.5, -14.5, 20.8, 10.5, -13.5, 21.6, 'xX'), p.box('Rust:teal', -10.5, -14.5, 27.2, 10.5, -13.5, 28, 'xX')
            with p.at(-10.5, -14, 0):
                p.box('Stone', -1.3, -1.3, 0, 1.3, 1.3, 1.4, 'z'), p.lathe('Rust:teal', [(.95, 1.4), (.95, 2), (.62, 2.5), (.5, 14), (.85, 14.8), (.85, 15.4), (.45, 15.6), (.45, 27.4)], 12), p.solid(-1, -1, 0, 1, 1, 27)
            p.tube('Rust:teal', [(-10.5, -14 + 11.5 * (1 - math.cos(t)), 17.5 + 13.6 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)], .2, 5, False)
            for q in (1.8, 3.6):
                p.tube('Rust:teal', [(-10.5, -14 + q + .9 * math.cos(t), 26 + q * .5 + .9 * math.sin(t)) for t in np.linspace(0, TAU, 9)], .08, 4, False)
            beam(p, 'Rust:teal', (-10.5, -15, 27.8), (-10.5, 0, 34.4), .3), beam(p, 'Rust:steel', (0, -15, 27.8), (0, 0, 34.4), .2)
            for a, b, m in ((-15.4, -7.5, 'z'), (-7.5, 0, 'g')):
                z = lambda y: 34.6 + y * 6.8 / 15.4
                if m == 'z':
                    p.poly('Rust:zinc', [(-10.5, a, z(a)), (10.5, a, z(a)), (10.5, b, z(b)), (-10.5, b, z(b))], (0, -.4, 1)), p.poly('Wood:old', [(-10.5, a, z(a) - .2), (10.5, a, z(a) - .2), (10.5, b, z(b) - .2), (-10.5, b, z(b) - .2)], (0, .4, -1))
                else:
                    for i in range(6):
                        x = -10.5 + i * 3.5
                        beam(p, 'Rust:steel', (x, a, z(a)), (x, b, z(b)), .1)
                        if rng.random() < .62:
                            p.poly('Glass', [(x, a, z(a)), (x + 3.5, a, z(a)), (x + 3.5, b, z(b)), (x, b, z(b))], (0, -.4, 1))
                    beam(p, 'Rust:steel', (-10.5, a, z(a)), (10.5, a, z(a)), .16)
    p.rect('Tiles:grey', -10.5, -30, 10.5, 30, .06), p.solid(-10.5, -31, -1.5, 10.5, 31, .06), p.solid(-10.5, -31, 17, 10.5, -14, 21), p.solid(-10.5, 14, 17, 10.5, 31, 21), p.solid(-10.5, -15, 28, 10.5, 15, 34)
    for y in (-14, 14):
        p.box('Stucco:dark', -10.5, y * 1.0 - .5, .06, 10.5, y + .5, .08, 'zxXyY')
    for i in range(3):
        p.decal((14, 4, 9)[i], (rng.uniform(-8, 8), rng.uniform(-26, 26), .1), (3, 0, 0), (0, 3, 0))
    with p.at(0, 0, 21):
        p.tube('Rust:dark', [(0, 0, -.6), (0, 0, 12.8)], .06, 4, False), p.lathe('Rust:teal', [(1.7, -.6), (.6, .3), (0, .5)], 12), p.lathe('Glow' if v == 0 else 'Glass', [(0, -.9), (.5, -.7), (.45, -.2)], 8)
    return p


def market_end():
    """front of the hall looking to -y (stands at the hall's end), big arched gate"""
    p, rng = Piece('MarketEnd'), np.random.default_rng(77)
    o = [(-8, 8, 0, 19, 6), (-27, -19.6, 4.5, 14, 3.7), (19.6, 27, 4.5, 14, 3.7)]
    p.wall('x', .5, 1, -31, 31, 0, 21, o, BR, 'Tiles:grey', 'Stone', off=(0, 1))
    for a, b, c, d, r in o[1:]:
        with p.at((a + b) / 2, .5, c):
            steel_window(p, 7.4, 5.8, rng, .6, 1.9)
        block(p, 'Stone', a - .5, b + .5, c - .9, c, 0, -.9, .1, U(rng))
    top = [(-31, 21), (-16, 21), (-16, 28.4), (0, 35.6), (16, 28.4), (16, 21)]
    for y, n, m in ((0, -1, BR), (1, 1, 'Tiles:grey')):
        p.poly(m, [(-16, y, 21), (16, y, 21), (16, y, 28.4), (-16, y, 28.4)], (0, n, 0), off=(0, 1)), p.poly(m, [(-16, y, 28.4), (16, y, 28.4), (0, y, 35.6)], (0, n, 0), off=(0, 1))
    p.solid(-16, 0, 21, 16, 1, 33)
    for s in (-1, 1):
        for (a, b), (c, d) in (((16.6, 28.2), (0, 36.6)),):  # sloping stone coping
            p.poly('Stone', [(s * a, -1, b), (0, -1, d), (0, -1, d - 1.5), (s * a, -1, b - 1.5)], (0, -1, 0)), p.poly('Stone', [(s * a, -1, b), (0, -1, d), (0, 1.4, d), (s * a, 1.4, b)], (s * .4, 0, 1)), p.poly('Stone', [(s * a, -1, b - 1.5), (0, -1, d - 1.5), (0, 0, d - 1.5), (s * a, 0, b - 1.5)], (-s * .4, 0, -1))
        for x in (s * 9.8, s * 16.2, s * 30.2):              # big pilasters
            h = 27.6 if abs(x) < 20 and abs(x) > 12 else 20
            block(p, BR, x - 1.1, x + 1.1, 2.4, h, 0, -1.3, .08, (0, 1), skip='b'), block(p, 'Stone', x - 1.5, x + 1.5, 0, 2.4, 0, -1.8, .14, U(rng), skip='b'), block(p, 'Stone', x - 1.4, x + 1.4, h, h + 1.2, 0, -1.7, .12, U(rng))
        with p.at(s * 16.2, -.6, 28.8):
            p.lathe('Stone', [(.9, 0), (.6, .4), (1.2, 1.1), (1.4, 1.9), (.9, 2.9), (0, 3.2)], 12)
        for a, b in ((8, 30),):
            u0, u1 = sorted((s * a, s * b))
            ledge(p, 'Stone', u0, u1, [(.3, -.5), (1.2, 0), (1.6, .7), (1.6, 1.5), (.2, 1.8)], 0, 19.4, U(rng))
        with p.at(s * 8, -.2, 0, -100 if s > 0 else 100):    # open iron gate leaves
            x0, x1 = (0, 7.6) if s < 0 else (-7.6, 0)
            for z in (.5, 5, 11.5):
                p.box('Rust:dark', x0, -.12, z, x1, .12, z + .35)
            for i in range(8):
                x = x0 + .3 + i
                p.tube('Rust:dark', [(x, 0, .5), (x, 0, 12.4)], .08, 4, False)
    for i in range(11):                                      # arch of stones
        t0, t1 = math.pi * i / 11, math.pi * (i + 1) / 11
        f = 1.6 if i == 5 else 1.35
        pt = lambda rx, rz, t: (-rx * math.cos(t), 13 + rz * math.sin(t))
        A, B_, C, D = pt(8, 6, t0), pt(8 * f / 1.12, 6 * f, t0), pt(8 * f / 1.12, 6 * f, t1), pt(8, 6, t1)
        p.poly('Stone', [(q[0], -.7, q[1]) for q in (A, B_, C, D)], (0, -1, 0), off=U(rng))
        p.poly('Stone', [(B_[0], -.7, B_[1]), (C[0], -.7, C[1]), (C[0], 0, C[1]), (B_[0], 0, B_[1])], (B_[0] + C[0], 0, 8)), p.poly('Stone', [(A[0], -.7, A[1]), (D[0], -.7, D[1]), (D[0], 0, D[1]), (A[0], 0, A[1])], (-A[0] - D[0], 0, -8))
    with p.at(0, 0, 28.6, tilt=90):                          # round clock
        p.lathe('Stone', [(3.4, 0), (3.4, .8), (2.8, .8), (2.7, .4)], 24), p.lathe('Rust:white', [(2.7, .3), (0, .3)], 24)
        for i in range(12):
            with p.at(0, 0, .32, i * 30):
                p.box('Rust:dark', 2, -.12, 0, 2.5, .12, .04, 'z')
        for a, L in ((130, 1.4), (30, 2.1)):
            with p.at(0, 0, .38, a):
                p.box('Rust:dark', -.3, -.09, 0, L, .09, .04, 'z')
    shade(p, 0, -.05, 19.4, 24, 3)
    p.decal(1, (-22, -.05, 17), (4, 0, 0), (0, 0, 3)), p.decal(1, (24, -.05, 16.6), (4, 0, 0), (0, 0, 3))
    return p


@prop
def MeatCounter(p, rng):
    """tiled counter 16 long with a scale and hooks on a rail, seller stands behind (+y)"""
    p.box('Tiles:grey', -8, -1.5, 0, 8, 1.5, 3.5, 'z', True), p.box('Stone', -8.2, -1.8, 3.5, 8.2, 1.8, 3.8)
    p.box('Wood', -6.6, -1, 3.8, -4, 1, 4.1), p.box('Rust:teal', 1, -.8, 3.8, 3, .8, 4.5)                 # board, scale
    with p.at(2, 0, 4.5):
        p.tube('Rust:steel', [(0, 0, 0), (0, 0, 1.6)], .12, 6, False), p.lathe('Rust:steel', [(.9, .5), (1, .6), (0, .55)], 12)
        with p.at(0, -.1, 1.9, tilt=90):
            p.lathe('Rust:white', [(.75, -.1), (.75, .12), (0, .12)], 14)
    for x in (-7.4, 7.4):
        p.tube('Rust:steel', [(x, 1.2, 3.8), (x, 1.2, 8.6)], .13, 5, False)
    p.tube('Rust:steel', [(-7.6, 1.2, 8.6), (7.6, 1.2, 8.6)], .12, 5)
    for i in range(9):
        x = -6.4 + i * 1.6
        p.tube('Rust:dark', [(x, 1.2, 8.6), (x, 1.2, 7.8), (x + .25, 1.2, 7.5), (x + .3, 1.2, 7.9)], .05, 4, False)
    p.box('Wood:old', -2.6, 1.6, 0, -.4, 3, 1.4, 'z')


def stall(v):
    """market stall 14 x 9 with a striped cloth roof, front to -y"""
    p, rng = Piece('Stall%d' % v), np.random.default_rng(90 + v)
    c = CLOTH[v % 3]
    for x in (-6.8, 6.8):
        p.box('Wood', x - .2, -4, 0, x + .2, -3.6, 8, 'z'), p.box('Wood', x - .2, 3.6, 0, x + .2, 4, 10, 'z'), p.solid(x - .2, -4, 0, x + .2, -3.6, 8)
    p.box('Wood', -7, -4, 8, 7, -3.6, 8.4), p.box('Wood', -7, 3.6, 10, 7, 4, 10.4)
    p.poly('Wood', [(-6.8, -3.4, 2.7), (6.8, -3.4, 2.7), (6.8, 0, 3.5), (-6.8, 0, 3.5)], (0, -.2, 1)), p.poly('Wood:old', [(-6.8, -3.4, 0), (6.8, -3.4, 0), (6.8, -3.4, 2.7), (-6.8, -3.4, 2.7)], (0, -1, 0)), p.poly('Wood:old', [(-6.8, 0, 0), (6.8, 0, 0), (6.8, 0, 3.5), (-6.8, 0, 3.5)], (0, 1, 0))
    for s in (-1, 1):
        p.poly('Wood:old', [(s * 6.8, -3.4, 0), (s * 6.8, 0, 0), (s * 6.8, 0, 3.5), (s * 6.8, -3.4, 2.7)], (s, 0, 0))
    p.solid(-6.8, -3.4, 0, 6.8, 0, 3.2)
    n = 10
    sag = lambda u: -.7 * math.sin(math.pi * u)
    for i in range(n):                                       # cloth, sagging, with torn strips
        a, b = -7.6 + 15.2 * i / n, -7.6 + 15.2 * (i + 1) / n
        m = c if i % 2 else 'Stucco:cream'
        L = [(-5.6, 7.7), (-2.4, 8.7), (.8, 9.5), (4.2, 10.6)]
        if rng.random() < .1:
            L = L[2:]
        for (y0, z0), (y1, z1) in zip(L, L[1:]):
            q = [(a, y0, z0 + sag(i / n)), (b, y0, z0 + sag((i + 1) / n)), (b, y1, z1 + sag((i + 1) / n)), (a, y1, z1 + sag(i / n))]
            p.poly(m, q, (0, -.3, 1)), p.poly(m, q, (0, .3, -1))
        if len(L) == 4:
            z0, z1, w = 7.7 + sag(i / n), 7.7 + sag((i + 1) / n), (a + b) / 2
            q = [(a, -5.6, z0), (b, -5.6, z1), (b, -5.7, z1 - 1), (w, -5.7, z1 - 1.6), (a, -5.7, z0 - 1)]
            p.poly(m, q, (0, -1, 0)), p.poly(m, q, (0, 1, 0))
    for i in range(4):                                       # crates with what is left of the goods
        x = -5.1 + i * 3.4
        k = (i + v) % 4
        with p.at(x, -1.7, 3.15, tilt=13.2):
            for a, b, e, f in ((-1.5, -1.3, 1.5, -1.15), (-1.5, 1.15, 1.5, 1.3), (-1.5, -1.3, -1.35, 1.3), (1.35, -1.3, 1.5, 1.3)):
                p.box('Wood', a, b, 0, e, f, .8, 'z')
            for j in range(9 if k < 2 else 4 if k == 2 else 0):
                with p.at(-1 + (j % 3) + rng.uniform(-.12, .12), -.8 + (j // 3) * .8, .45):
                    ball(p, ('Rust:wine', 'Rust:yellow', 'Stucco:green')[k], .42, 6, 4)
    if v % 2:
        p.box('Rust:teal', 3, .4, 0, 5, 2, 1.8, 'z')
    p.box('Wood:old', -5.4, 1.6, 0, -3, 3.2, 1.6, 'z')
    return p


# ---------- cinema ----------
def cinema():
    p, rng = bighall('Cinema', 98, 60, 32, 'Stucco:cream', 'Stucco:dark', 'Parquet', 'grand', (), 0, False, 31, True)
    p.rect('Parquet', -48, -29, 48, 29, .03), p.solid(-49, -30, -1, 49, 30, 0)
    for x in (-36, -22, 22, 36):                             # poster frames and tall reliefs outside
        with p.at(x, -30.02, 0):
            frame(p, 'Rust:dark', -3.4, 3, 3.4, 12, -.35, 0, .35), p.poly(('Rust:wine', 'Rust:teal', 'Rust:yellow', 'Stucco:dark')[int(x) % 4], [(-3.1, -.05, 3.3), (3.1, -.05, 3.3), (3.1, -.05, 11.7), (-3.1, -.05, 11.7)], (0, -1, 0))
            for i in range(3):
                p.box('Rust:cream', -2.4 + i * .5, -.12, 4 + i * 1.5, 2.2 - i * .3, -.06, 4.7 + i * 1.5, 'Y')
            with p.at(0, -.08, 9.6, tilt=90):
                p.lathe('Rust:cream', [(1.4, 0), (0, .02)], 16)
        for d in (-3, -1, 1, 3):
            block(p, 'Stone', x + d - .5, x + d + .5, 14, 28, -30, -30.9, .15, U(rng))
    p.box('Concrete', -18, -40, 10.4, 18, -30, 12, '', True)                                              # canopy with bulbs
    for i in range(12):
        with p.at(-16.5 + i * 3, -40.1, 11.2, tilt=90):
            p.lathe('Glow' if rng.random() < .25 else 'Glass', [(.4, 0), (.3, .3), (0, .4)], 7)
    for x in (-17, 17):
        p.tube('Rust:steel', [(x, -39, 12), (x, -30, 20)], .16, 5, False)
    p.box('Rust:white', -47.6, -19, 6, -47, 19, 25), p.box('Rust:dark', -47.7, -19.6, 5.4, -47.1, 19.6, 25.6)
    p.box('Wood:brown', -48, -24, 0, -41, 24, 3, 'z'), p.solid(-48, -24, 0, -41, 24, 3)
    for s in (-1, 1):                                        # curtains
        for i in range(8):
            y0, y1 = s * (20 + i * .9), s * (20.9 + i * .9)
            p.poly('Rust:wine' if 0 else 'Stucco:rose', [(-46 + (i % 2) * .7, y0, 3), (-46 + ((i + 1) % 2) * .7, y1, 3), (-46 + ((i + 1) % 2) * .7, y1, 28), (-46 + (i % 2) * .7, y0, 28)], (1, 0, 0))
        for i in range(5):                                   # wall lamps
            with p.at(-30 + i * 16, s * 28.6, 14):
                p.lathe('Rust:yellow', [(0, -1.4), (.8, 0), (.8, .3)], 8), p.lathe('Glow' if i == 2 else 'Glass', [(.7, .2), (.5, 1), (0, 1.2)], 8)
    p.box('Wood:brown', 40, 10, 10, 48, 24, 20), p.box('Stucco:dark', 39.9, 15, 15, 40, 18, 17, 'X'), p.solid(40, 10, 10, 48, 24, 20)
    return p


@prop
def CinemaSeats(p, rng):
    """row of eight folding seats, looks to -y, 16 wide"""
    for i in range(9):
        p.box('Rust:dark', -8 + i * 2 - .12, -.9, 0, -8 + i * 2 + .12, .8, 2.5, 'z')
    for i in range(8):
        x = -7 + i * 2
        if rng.random() < .08:
            continue
        with p.at(x, .7, 1.4, tilt=-9):
            p.box('Stucco:rose', -.85, -.18, 0, .85, .18, 3), p.box('Wood:brown', -.88, .18, -.1, .88, .26, 3.1)
        if rng.random() < .35:
            p.box('Stucco:rose', -.85 + x, -1.2, 1.4, .85 + x, .5, 1.75)
        else:
            with p.at(x, .45, 1.5, tilt=78):
                p.box('Stucco:rose', -.85, -1.7 + 1.7, 0, .85, 1.6, .32)
    p.solid(-8.1, -.9, 0, 8.1, 1.2, 3.6)


# ---------- church ----------
def dome(p, r, z, m='Rust:teal'):
    """onion dome with a gold cross on a drum of radius r"""
    p.lathe('Stucco:white', [(r, 0), (r, z)], 16), p.lathe('Stone', [(r + .1, z - 1), (r + .5, z - .6), (r + .5, z), (r, z)], 16)
    for i in range(8):
        a = TAU * i / 8
        with p.at(r * math.cos(a), r * math.sin(a), 0, math.degrees(a) + 90):
            p.poly('Stucco:dark', [(-r * .13, -.06, z * .2), (r * .13, -.06, z * .2), (r * .13, -.06, z * .7), (0, -.06, z * .8), (-r * .13, -.06, z * .7)], (0, -1, 0))
    q = [(1, 0), (1.22, .28), (1.3, .62), (1.18, 1), (.86, 1.42), (.5, 1.82), (.24, 2.2), (.12, 2.6), (.08, 2.9)]
    p.lathe(m, [(r * a, z + r * b) for a, b in q], 18)
    h = z + 2.85 * r
    with p.at(0, 0, h):
        ball(p, 'Rust:yellow', r * .2, 8, 5), p.box('Rust:yellow', -r * .05, -r * .05, 0, r * .05, r * .05, r * 1.5), p.box('Rust:yellow', -r * .42, -r * .05, r * .85, r * .42, r * .05, r * .96), p.box('Rust:yellow', -r * .2, -r * .05, r * 1.15, r * .2, r * .05, r * 1.24)


def church():
    p, rng = bighall('Church', 42, 70, 30, 'Stucco:white', 'Stucco:blue', 'Stone', 'grand', (), 0, False, 37, False, True)
    p.rect('Tiles:sand', -20, -34, 20, 34, .03), p.solid(-21, -35, -1, 21, 35, 0)
    for s in (-1, 1):                                        # outside of the long walls: arches and half columns
        with p.at(s * 21, 0, 0, 90 * s):
            for i in range(6):
                y = -30 + i * 12
                p.tube('Stone', [(y, -.2, -1), (y, -.2, 26)], .9, 10, False), p.box('Stone', y - 1.4, -1.4, 25, y + 1.4, 0, 26.4)
            for i in range(5):
                y = -24 + i * 12
                p.poly('Stucco:dark', [(y - 1.8, -.06, 7), (y + 1.8, -.06, 7), (y + 1.8, -.06, 18)] + [(y + 1.8 * math.cos(t), -.06, 18 + 1.8 * math.sin(t)) for t in np.linspace(.3, math.pi - .3, 5)] + [(y - 1.8, -.06, 18)], (0, -1, 0))
                block(p, 'Stone', y - 2.6, y + 2.6, 6, 7, 0, -1, .1, U(rng))
                for d in (-2.3, 2.3):
                    block(p, 'Stone', y + d - .45, y + d + .45, 7, 18, 0, -.5, .08, U(rng))
                p.tube('Stone', [(y + 2.4 * math.cos(t), -.2, 18 + 2.4 * math.sin(t)) for t in np.linspace(0, math.pi, 9)], .45, 5, False)
    for d in (-5.6, 5.6):                                    # porch: columns, arch, gable, painting above the door
        with p.at(d, -40.6, 0):
            p.box('Stone', -1, -1, -2, 1, 1, .6, 'z', True), p.lathe('Stone', [(.75, .6), (.6, 1.2), (.55, 8.4), (.95, 9.2)], 12), p.solid(-.6, -.6, 0, .6, .6, 9.2)
    p.poly('Rust:teal', [(-7.8, -42.4, 10.2), (-7.8, -35, 10.2), (0, -35, 15), (0, -42.4, 15)], (-1, 0, 1.6)), p.poly('Rust:teal', [(7.8, -42.4, 10.2), (7.8, -35, 10.2), (0, -35, 15), (0, -42.4, 15)], (1, 0, 1.6))
    p.poly('Stucco:white', [(-7.2, -42, 10.2), (7.2, -42, 10.2), (0, -42, 14.6)], (0, -1, 0))
    with p.at(0, -42.05, 11.8, tilt=90):
        p.lathe('Rust:yellow', [(1.2, 0), (0, .05)], 16), p.lathe('Stucco:blue', [(.95, .05), (0, .1)], 16)
    p.tube('Stone', [(3.3 * math.cos(t), -35.2, 20 + 3.3 * math.sin(t)) for t in np.linspace(0, TAU, 21)], .5, 6, False)
    with p.at(0, -35.05, 20, tilt=90):
        p.lathe('Stucco:blue', [(3.1, 0), (0, .02)], 20), p.lathe('Rust:yellow', [(1.7, .05), (1.2, .08), (0, .08)], 18), p.lathe('Stucco:cream', [(.8, .1), (0, .14)], 12)
    p.poly('Rust:wine', [(-1.6, -35.12, 17.4), (1.6, -35.12, 17.4), (.8, -35.12, 19.4), (-.8, -35.12, 19.4)], (0, -1, 0))
    with p.at(0, 8, 30.6):
        p.box('Stucco:white', -11, -11, 0, 11, 11, 5, 'z', True), p.box('Stone', -11.6, -11.6, 5, 11.6, 11.6, 6)
        with p.at(0, 0, 6):
            dome(p, 7.4, 13)
    for x in (-15, 15):
        for y in (-8, 26):
            with p.at(x, y, 30.6):
                dome(p, 3.4, 10)
    with p.at(0, -27, 30.6):                                 # bell tower over the gate
        for rot in range(0, 360, 90):
            with p.at(rot=rot):
                p.wall('x', -6.5, 1, -7, 7, 0, 22, [(-3, 3, 7, 18, 3)], 'Stucco:white', 'Stucco:blue', 'Stone')
                ledge(p, 'Stone', -7.4, 7.4, [(.3, -.4), (.9, 0), (1.2, .6), (1.2, 1.3), (.2, 1.6)], -7, 20.6, U(rng)), block(p, 'Stone', -3.8, 3.8, 6, 7, -7, -7.9, .1, U(rng))
                p.poly('Rust:teal', [(-8, -8, 22.2), (8, -8, 22.2), (3.2, -3.2, 27), (-3.2, -3.2, 27)], (0, -1, 1))
        p.solid(-7, -7, 0, 7, 7, 22)
        with p.at(0, 0, 26.6):
            dome(p, 3.4, 6)
        with p.at(0, 0, 11):
            p.lathe('Rust:yellow', [(2.2, 0), (1.7, .8), (1.3, 2.6), (.6, 3.4), (0, 3.6)], 14), p.tube('Rust:dark', [(0, 0, 3.4), (0, 0, 15.5)], .12, 4, False), p.box('Wood:old', -6.4, -.4, 15.2, 6.4, .4, 15.9)
    # inside: wall of pictures, columns, candle stands
    p.box('Wood:brown', -20, 22, 0, -3, 22.8, 17), p.box('Wood:brown', 3, 22, 0, 20, 22.8, 17), p.box('Wood:brown', -3, 22, 10, 3, 22.8, 17), p.solid(-20, 22, 0, -3, 22.8, 17), p.solid(3, 22, 0, 20, 22.8, 17)
    for i in range(5):
        for s in (-1, 1):
            for z, h in ((3, 6), (10.6, 4.4)):
                x = s * (4.6 + i * 3.1)
                p.box('Rust:yellow', x - 1.2, 21.8, z, x + 1.2, 22, z + h, 'Y'), p.poly(('Rust:wine', 'Rust:teal', 'Stucco:rose')[(i + int(z)) % 3], [(x - .95, 21.75, z + .25), (x + .95, 21.75, z + .25), (x + .95, 21.75, z + h - .25), (x - .95, 21.75, z + h - .25)], (0, -1, 0))
                with p.at(x, 21.74, z + h * .68, tilt=90):
                    p.lathe('Rust:yellow', [(.62, 0), (0, .03)], 12), p.lathe('Stucco:cream', [(.36, .03), (0, .06)], 10)
                p.poly('Stucco:dark', [(x - .7, 21.73, z + .3), (x + .7, 21.73, z + .3), (x + .34, 21.73, z + h * .58), (x - .34, 21.73, z + h * .58)], (0, -1, 0))
    for y in (-3, 14):                                       # stone beams from column to column
        p.box('Stucco:cream', -20, y - 1.2, 27.7, 20, y + 1.2, 29.7, 'xX')
    for x in (-11, 11):
        p.box('Stucco:cream', x - 1.2, -34, 27.9, x + 1.2, 34, 29.7, 'yY')
        for y in (-3, 14):
            with p.at(x, y, 0):
                p.box('Stone', -1.8, -1.8, 0, 1.8, 1.8, 1.4, 'z'), p.lathe('Stucco:cream', [(1.5, 1.4), (1.3, 2), (1.2, 26), (1.8, 27.6), (1.8, 29.7)], 14), p.solid(-1.4, -1.4, 0, 1.4, 1.4, 29)
    for x, y in ((-7, 16), (7, 16), (-15, 6), (15, 4), (16, -14)):
        with p.at(x, y, 0):
            p.lathe('Rust:yellow', [(1, 0), (.9, .2), (.2, .5), (.16, 3.4), (1.3, 3.7), (1.3, 3.9), (0, 3.9)], 12), p.solid(-.8, -.8, 0, .8, .8, 4)
            for i in range(7):
                a, h = i * .9, rng.uniform(.3, 1.1)
                p.tube('Stucco:cream', [(math.cos(a), math.sin(a), 3.9), (math.cos(a), math.sin(a), 3.9 + h)], .07, 4)
    with p.at(0, 0, 28):
        p.tube('Rust:dark', [(0, 0, 0), (0, 0, -9)], .08, 4, False)
        p.tube('Rust:yellow', [(4 * math.cos(a), 4 * math.sin(a), -9) for a in np.linspace(0, TAU, 21)], .18, 5, False)
        for i in range(10):
            a = TAU * i / 10
            p.tube('Rust:dark', [(4 * math.cos(a), 4 * math.sin(a), -9), (0, 0, -4)], .04, 3, False)
            with p.at(4 * math.cos(a), 4 * math.sin(a), -8.9):
                p.lathe('Glow' if i in (2, 3, 7) else 'Stucco:cream', [(.18, 0), (.14, .8), (0, 1)], 6)
    return p


# ---------- tram ----------
@prop
def Tram(p, rng):
    """tram 40 long, floor at 2.8, open doors on the -y side"""
    L, r, c, f = 20., 'Rust:wine', 'Rust:cream', 2.8
    for x in (-10, 10):
        for d in (-2.6, 2.6):
            for s in (-1, 1):
                with p.at(x + d, s * 2.6, 1.35, tilt=-90 * s):
                    p.lathe('Rust:dark', [(1.3, 0), (1.3, .5), (.4, .7), (0, .7)], 14)
        p.box('Rust:dark', x - 4, -3, .9, x + 4, 3, 2.2, 'Z')
    p.box('Rust:dark', -L, -4.3, 2, L, 4.3, f), p.rect('Wood:old', -L + .2, -4.2, L - .2, 4.2, f + .02), p.solid(-L, -4.5, .8, L, 4.5, f)
    W = [(-9.4 + i * 4, -6 + i * 4) for i in range(5)]
    for rot in (0, 180):
        with p.at(rot=rot):
            dr = [(-16.6, -12, f, 10.4), (11.4, 16, f, 10.4)] if rot == 0 else []
            ops = [(a, b, 6, 10) for a, b in W] + (dr or [(-16.6, -12, 6, 10), (12, 16.6, 6, 10)])
            p.wall('x', -4.4, .25, -L, L, 1.6, 12, ops, r, c, c)
            for a, b, z0, z1 in ops:
                if z0 > f:
                    with p.at((a + b) / 2, -4.4, z0):
                        frame(p, c, -(b - a) / 2, 0, (b - a) / 2, z1 - z0, -.2, .18, .2)
                        if rng.random() < .7:
                            p.poly('Glass', [(-(b - a) / 2, 0, 0), ((b - a) / 2, 0, 0), ((b - a) / 2, 0, 4), (-(b - a) / 2, 0, 4)], (0, -1, 0))
            edge = [-L] + [v for q in dr for v in q[:2]] + [L]
            for a, b in zip(edge[::2], edge[1::2]):
                p.box(c, a, -4.62, 5.1, b, -4.52, 5.9, 'Y'), p.box(c, a, -4.6, 10.2, b, -4.52, 12, 'Y')
            for a, b, *_ in dr:
                p.box('Rust:steel', a, -5.2, 1.4, b, -4.4, 1.6), p.tube('Rust:steel', [(a + .2, -4.6, 4), (a + .2, -4.6, 9)], .07, 4, False)
            x = -L                                           # rounded front
            Q = [(0, -4.52), (-1.3, -3.4), (-1.9, -1.6), (-1.9, 1.6), (-1.3, 3.4), (0, 4.52)]
            for (a, y0), (b, y1) in zip(Q, Q[1:]):
                n = (-(y1 - y0), b - a, 0)
                p.poly(r, [(x + a, y0, 1.6), (x + b, y1, 1.6), (x + b, y1, 5.4), (x + a, y0, 5.4)], n), p.poly(c, [(x + a, y0, 5.4), (x + b, y1, 5.4), (x + b, y1, 6.2), (x + a, y0, 6.2)], n), p.poly('Glass', [(x + a, y0, 6.2), (x + b, y1, 6.2), (x + b, y1, 10.2), (x + a, y0, 10.2)], n)
                p.poly(c, [(x + a, y0, 10.2), (x + b, y1, 10.2), (x + b, y1, 12), (x + a, y0, 12)], n), beam(p, c, (x + a, y0, 6.2), (x + a, y0, 10.2), .16)
                p.poly('Rust:zinc', [(x + a, y0, 12), (x + b, y1, 12), (x, 0, 12.7)], (0, 0, 1)), p.poly('Wood:old', [(x + a, y0, f), (x + b, y1, f), (x, 0, f)], (0, 0, 1))
            for y in (-2.6, 2.6):
                with p.at(x - 1.6, y, 3.8, roll=-90):
                    p.lathe('Rust:steel', [(.6, 0), (.6, .35), (.5, .35)], 10), p.lathe('Glass', [(.5, .3), (0, .4)], 10)
            p.solid(x - 1.9, -4.4, 1, x, 4.4, 12)
            for a, b in ((-4.6, -2.6), (-2.6, 0)):
                za, zb = {-4.6: 12, -2.6: 12.8, 0: 13}[a], {-2.6: 12.8, 0: 13}[b]
                p.poly('Rust:zinc', [(-L, a, za), (L, a, za), (L, b, zb), (-L, b, zb)], (0, -.2, 1))
    p.rect('Stucco:white', -L, -4.3, L, 4.3, 11.8, -1), p.solid(-L, -4.5, 11.9, L, 4.5, 13)
    for i in range(6):                                       # seats on the closed side
        x = -14 + i * 4.6
        p.box('Wood', x - .9, 1.5, 4.4, x + .9, 4.1, 4.65), p.box('Wood', x + .75, 1.5, 4.65, x + .95, 4.1, 6.8), p.box('Rust:steel', x - .2, 2.6, f, x + .2, 3, 4.4, 'zZ'), p.solid(x - .9, 1.5, f, x + .95, 4.1, 5)
    for y in (-1.4, 1.2):
        p.tube('Rust:yellow', [(-16, y, 10.6), (16, y, 10.6)], .07, 4, False)
    p.box('Rust:teal', -19.6, -1.4, f, -18.4, 1.4, 5.6)
    for s in (-1, 1):                                        # current collector
        p.tube('Rust:dark', [(-2, s * 1.6, 13), (1.6, s * 1.6, 15.4), (-1, s * 1.6, 18)], .1, 4, False)
    p.tube('Rust:dark', [(-1, -2, 18), (-1, 2, 18)], .12, 4)


@prop
def TramRail(p, rng):
    """28 long, rails level with the street"""
    for s in (-1, 1):
        p.box('Rust:steel', -14, s * 2.6 - .2, 0, 14, s * 2.6 + .2, .07, 'zxX'), p.rect('Stucco:dark', -14, s * 2.6 - .5, 14, s * 2.6 - .2, .05)
    for i in range(7):
        for a, b in ((-4.6, -3.2), (-2, 2), (3.2, 4.6)):
            block_ = rng.uniform(-.004, .01)
            p.rect('Concrete', -13.9 + i * 4, a, -10.1 + i * 4, b, .045 + block_, off=U(rng))


@prop
def Obelisk(p, rng):
    """monument on steps, 34 high"""
    for i, w in enumerate((9, 7.4, 5.8)):
        p.box('Stone', -w, -w, i * .8, w, w, i * .8 + .8, 'z', True)
    p.box('Stone', -3.2, -3.2, 2.4, 3.2, 3.2, 8), p.box('Stone', -3.7, -3.7, 8, 3.7, 3.7, 9)
    for r in range(4):
        with p.at(rot=90 * r):
            p.poly('Stone', [(-2.2, -2.2, 9), (2.2, -2.2, 9), (1.4, -1.4, 31), (-1.4, -1.4, 31)], (0, -1, .1)), p.poly('Stone', [(-1.4, -1.4, 31), (1.4, -1.4, 31), (0, 0, 34)], (0, -1, 1))
            p.box('Rust:dark', -2.4, -3.3, 4, 2.4, -3.2, 6.8, 'Y')
            for i in range(4):
                p.box('Rust:yellow', -1.9, -3.36, 4.5 + i * .55, 1.9 - i * .3, -3.3, 4.7 + i * .55, 'Y')
    for i in range(4):
        with p.at(-3 + i * 2, -6.4, 2.4, i * 37):            # old wreaths
            with p.at(0, 0, .8, tilt=60):
                for a in range(8):
                    t = a * TAU / 8
                    p.card('Leaf:fir', (.7 * math.cos(t), .7 * math.sin(t), 0), (.45 * math.cos(t), .45 * math.sin(t), 0), (-.45 * math.sin(t), .45 * math.cos(t), 0), 0)
    p.solid(-3.2, -3.2, 2, 3.2, 3.2, 30)


@prop
def StoreRack(p, rng):
    """department store clothes rail and dummy"""
    p.tube('Rust:steel', [(-2.6, 0, 0), (-2.6, 0, 5), (2.6, 0, 5), (2.6, 0, 0)], .1, 5)
    for i in range(8):
        x = -2.2 + i * .62
        if rng.random() < .75:
            m, h = ('Stucco:blue', 'Stucco:rose', 'Stucco:green', 'Stucco:dark')[i % 4], rng.uniform(2.2, 3.2)
            for s in (-1, 1):
                p.poly(m, [(x, -.35, 4.7), (x, .35, 4.7), (x, 1, 4.2), (x, .8, 4.8 - h), (x, -.8, 4.8 - h), (x, -1, 4.2)], (s, 0, 0))
    with p.at(4.2, .4, 0):
        p.lathe('Rust:dark', [(.9, 0), (.9, .15), (.1, .2), (.1, 2.6)], 10), p.lathe('Stucco:cream', [(.05, 2.6), (.45, 2.6), (.8, 3), (.55, 4), (.85, 5), (.8, 5.5), (.25, 5.9), (.22, 6.2)], 12)
        with p.at(0, 0, 6.7):
            ball(p, 'Stucco:cream', .55, 9, 6)
    p.solid(-2.6, -.6, 0, 5, 1, 5)
