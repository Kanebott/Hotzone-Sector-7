"""Passenger railway: carriages to walk through, engines, platforms, canopies, footbridge, signal box, station hall."""
import math
import numpy as np
import civic
from mb import Piece
from props import prop
from town import bighall
from works import beam, bogie, couplers, corrugated, steel_window, truss, TAU
from facade import U, block, frame, ledge


# ---------- trains ----------
@prop
def PassengerCar(p, rng):
    """carriage 64 long, floor at z 5, open doors at both ends and on both sides, benches inside"""
    L, m, c = 32., 'Rust:teal', 'Rust:cream'
    bogie(p, -22), bogie(p, 22), couplers(p, L)
    p.box('Rust:dark', -L, -4.6, 3.8, L, 4.6, 4.9), p.rect('Wood:old', -L + .2, -4.6, L - .2, 4.6, 5.02), p.solid(-L, -4.8, 3.6, L, 4.8, 5)
    for x in (-9, 4):                                        # boxes under the floor
        p.box('Rust:steel', x, -3.6, 1.6, x + 6, 3.6, 3.8, 'Z')
    W = [(-22.4 + i * 5.7, -18.4 + i * 5.7) for i in range(8)]
    for rot in (0, 180):
        with p.at(rot=rot):
            ops = [(a, b, 8.6, 12.4) for a, b in W] + [(-29.4, -24.8, 5, 13), (24.8, 29.4, 5, 13)]
            p.wall('x', -4.75, .3, -L, L, 4.6, 15, ops, m, 'Wood', c)
            for a, b in W:
                with p.at((a + b) / 2, -4.75, 8.6):
                    frame(p, c, -2, 0, 2, 3.8, -.24, .2, .22), p.box(c, -2, -.12, 2.5, 2, .12, 2.7, 'xX')
                    for z0, z1, q in ((.2, 2.5, .6), (2.7, 3.6, .85)):
                        if rng.random() < q:
                            p.poly('Glass', [(-1.8, 0, z0), (1.8, 0, z0), (1.8, 0, z1), (-1.8, 0, z1)], (0, -1, 0))
            for z, h, k in ((7.6, .7, c), (13.4, .3, c), (4.6, .35, 'Rust:dark')):
                p.box(k, -24.4, -5.02, z, 24.4, -4.9, z + h, 'Y')
            for x in (-27.1, 27.1):                          # steps and grab rails
                for i in range(3):
                    p.box('Rust:steel', x - 2, -5.9 + i * .1, 1.6 + i * 1.1, x + 2, -4.7, 1.75 + i * 1.1)
                for d in (-2, 1.85):                         # the steps hang between two plates
                    p.poly('Rust:steel', [(x + d, -5.9, 1.6), (x + d, -4.5, 1.6), (x + d, -4.5, 4.7), (x + d, -5.5, 4.7)], (-1, 0, 0)), p.poly('Rust:steel', [(x + d + .15, -5.9, 1.6), (x + d + .15, -4.5, 1.6), (x + d + .15, -4.5, 4.7), (x + d + .15, -5.5, 4.7)], (1, 0, 0)), p.poly('Rust:steel', [(x + d, -5.9, 1.6), (x + d + .15, -5.9, 1.6), (x + d + .15, -5.5, 4.7), (x + d, -5.5, 4.7)], (0, -1, 0))
                for d in (-2.6, 2.6):
                    p.tube(c, [(x + d, -4.95, 6), (x + d, -5.25, 6.3), (x + d, -5.25, 10.5), (x + d, -4.95, 10.8)], .07, 4, False)
            # end wall with a passage door
            p.wall('y', -L + .15, .3, -4.6, 4.6, 4.6, 15, [(-1.6, 1.6, 5, 12.4)], m, 'Wood', c)
            with p.at(-L - .1, 0, 0):
                for y in (-1.9, 1.9):
                    p.box('Rust:dark', -.7, y - .3, 5, 0, y + .3, 12.6, 'X')
                p.box('Rust:dark', -.7, -2.2, 12.4, 0, 2.2, 13, 'X')
            p.poly(m, [(-L, -4.9, 15), (-L, 4.9, 15), (-L, 2.4, 16.8), (-L, -2.4, 16.8)], (-1, 0, 0))
            Q = [(-5.2, 14.8), (-4.5, 15.9), (-2.4, 16.8), (0, 17.1)]
            for (a, b), (e, f) in zip(Q, Q[1:]):
                p.poly('Rust:zinc', [(-L - .3, a, b), (L + .3, a, b), (L + .3, e, f), (-L - .3, e, f)], (0, b - f, e - a))
    p.rect('Stucco:white', -L + .3, -4.6, L - .3, 4.6, 14.7, -1), p.solid(-L, -4.9, 14.8, L, 4.9, 17)
    for x in (-18, -4, 10, 22):
        with p.at(x, 0, 17.05):
            p.lathe('Rust:steel', [(1, -.2), (1, .5), (1.4, .7), (.4, 1.1), (0, 1.1)], 10)
    for x in (-23.8, 23.8):                                  # partitions with a wide gap on the aisle side
        p.wall('y', x, .2, 0, 4.6, 5, 14.7, (), 'Wood')
    for i in range(6):                                       # facing benches
        x = -19 + i * 7.6
        p.box('Wood:brown', x - .16, .5, 5, x + .16, 4.6, 9.8), p.solid(x - .3, .5, 5, x + .3, 4.6, 9.8)
        for s in (-1, 1):
            a, b = sorted((x + s * .16, x + s * 1.9))
            p.box('Wood', a, .5, 6.7, b, 4.5, 6.95), p.box('Rust:steel', a + .3, .7, 5, b - .3, .95, 6.7, 'zZ'), p.solid(a, .5, 5, b, 4.5, 6.95)
        p.box('Rust:steel', x - 1.6, 3, 12.7, x + 1.6, 4.6, 12.8), p.tube('Rust:steel', [(x - 1.6, 3, 13), (x + 1.6, 3, 13)], .06, 4, False)
        if i % 2:
            p.box('Wood:brown', x - 1.2, 3.1, 12.8, x + .8, 4.4, 14.1, 'z')
    for i in range(5):
        p.decal((9, 14, 4)[i % 3], (rng.uniform(-28, 28), rng.uniform(-3, 0), 5.05), (1.5, 0, 0), (0, 1.5, 0))
    for x in (-14, 14):
        p.box('Glow' if x > 0 else 'Stucco:white', x - 1, -.5, 14.5, x + 1, .5, 14.7, 'Z')


@prop
def DieselEngine(p, rng):
    """main line diesel engine, 52 long"""
    L, m = 26., 'Rust:wine'
    bogie(p, -16), bogie(p, 16), couplers(p, L)
    p.box('Rust:dark', -L, -4.6, 3.8, L, 4.6, 5), p.box('Rust:steel', -6, -4, 1.4, 6, 4, 3.8, 'Z')
    S = [(-L, 5), (-L, 8.6), (-L + 1.8, 13.2), (-L + 4, 14.6), (L - 4, 14.6), (L - 1.8, 13.2), (L, 8.6), (L, 5)]
    for s in (-1, 1):
        p.poly(m, [(x, s * 4.8, z) for x, z in S], (0, s, 0))
        p.box('Rust:yellow', -L + .1, *sorted((s * 4.82, s * 4.9))[:1], 6.6, L - .1, sorted((s * 4.82, s * 4.9))[1], 7.5)
        for i in range(5):                                   # louvres
            x = -13 + i * 5.6
            p.box('Rust:dark', x, *sorted((s * 4.8, s * 4.88))[:1], 9, x + 4.2, sorted((s * 4.8, s * 4.88))[1], 12.4)
            for k in range(6):
                a, b = sorted((s * 4.86, s * 5.05))
                p.box('Rust:steel', x + .1, a, 9.2 + k * .54, x + 4.1, b, 9.42 + k * .54, 'xX')
        for x in (-21.4, 19):
            p.box('Glass', x, *sorted((s * 4.8, s * 4.86))[:1], 9.4, x + 2.4, sorted((s * 4.8, s * 4.86))[1], 12.2)
            p.tube('Rust:cream', [(x - .5, s * 5, 5.2), (x - .5, s * 5.1, 11.5)], .08, 4, False)
    for (a, b), (c, d) in zip(S, S[1:]):
        p.poly('Rust:zinc' if b == d else m, [(a, -4.8, b), (a, 4.8, b), (c, 4.8, d), (c, -4.8, d)], (b - d, 0, c - a))
    for s in (-1, 1):
        for y in (-4.2, .3):                                 # windscreen
            P = lambda t, q: (s * (L - 1.8 * t + .06), q, 8.6 + 4.6 * t + .04)
            p.poly('Glass', [P(.18, y), P(.18, y + 3.9), P(.86, y + 3.9), P(.86, y)], (s, 0, .4))
        p.box('Rust:yellow', *sorted((s * L, s * (L + .1)))[:1], -4.8, 6.6, sorted((s * L, s * (L + .1)))[1], 4.8, 7.5)
        with p.at(s * L, 0, 6.2, roll=90 * s):
            pass
        for y in (-3.4, 3.4, 0):
            with p.at(s * (L - (0 if y else 1.75)), y, 8.0 if y else 13.6, roll=90 * s):
                p.lathe('Rust:steel', [(.62, 0), (.62, .3), (.5, .3)], 12), p.lathe('Glass', [(.5, .28), (0, .34)], 12)
        with p.at(0, 0, 9.9):
            p.lathe('Rust:yellow', [(0, 0)] * 2, 3) if 0 else None
    for x in (-8, 0, 8):
        with p.at(x, 0, 14.6):
            p.lathe('Rust:dark', [(2.2, 0), (2.2, .5), (1.8, .5), (0, .4)], 16)
    p.solid(-L, -4.8, 1, L, 4.8, 14.6)


@prop
def SteamEngine(p, rng):
    """steam engine with tender, 58 long, top of the chimney 15"""
    k, st = 'Rust:dark', 'Rust:steel'
    couplers(p, 29)
    p.box(k, -8, -3.2, 3.2, 28, 3.2, 4.6), p.box('Rust:wine', -8, -4.6, 5, 27, 4.6, 5.25)
    with p.at(6, 0, 8.6, roll=90):                           # boiler
        p.lathe(k, [(0, 0), (3.1, 0), (3.1, 21.6), (2.7, 22), (0, 22.2)], 20)
        for z in (3, 8, 13, 17):
            p.lathe(st, [(3.12, z), (3.2, z), (3.2, z + .35), (3.12, z + .35)], 20)
    with p.at(28.2, 0, 8.6, roll=90):
        p.lathe(st, [(1.9, 0), (1.9, .15), (.3, .25), (.3, .5), (0, .5)], 16)
    with p.at(25, 0, 11.4):
        p.lathe(k, [(1, 0), (.9, 2.6), (1.3, 3.2), (1.3, 3.5), (.9, 3.5), (.8, 2)], 14)
    for x, r, h in ((19, 1.4, 1.5), (13, 1.5, 1.7)):
        with p.at(x, 0, 11.3):
            p.lathe(k, [(r, 0), (r, h * .5), (r * .7, h * .9), (0, h)], 14)
    p.box(st, 27.6, -4, 2.6, 28.6, 4, 4.4), p.box('Rust:wine', 28.6, -4.2, 1.2, 29, 4.2, 3.2)
    with p.at(28.4, 0, 12.4, roll=90):
        p.lathe('Rust:cream', [(.7, -.6), (.7, .3), (.55, .3)], 12), p.lathe('Glass', [(.55, .28), (0, .34)], 12)
    for s in (-1, 1):                                        # wheels, rods, cylinder
        for x, r in ((2, 2.5), (8, 2.5), (14, 2.5), (20.5, 1.4), (25, 1.4)):
            with p.at(x, s * 2.7, r + 1.3, tilt=90 * s):
                p.lathe('Rust:wine', [(r, -.2), (r, .3), (r * .86, .3), (r * .86, .1)], 20), p.lathe('Rust:wine', [(r * .28, .4), (0, .4)], 10), p.lathe('Rust:wine', [(r * .28, -.1), (r * .28, .4)], 10), p.lathe(k, [(r * .9, .02), (0, .02)], 16)
                for i in range(8):
                    a = i * TAU / 8
                    p.tube('Rust:wine', [(.25 * r * math.cos(a), .25 * r * math.sin(a), .2), (.88 * r * math.cos(a), .88 * r * math.sin(a), .2)], .13, 4, False)
        y = s * 3.4
        p.box(st, 1.6, min(y, y + s * .25), 2.7, 14.4, max(y, y + s * .25), 3.2), p.tube(st, [(8, s * 3.8, 2.9), (21, s * 3.8, 4)], .22, 6, False)
        with p.at(20.4, s * 4, 4, roll=90):
            p.lathe(k, [(0, 0), (1.3, 0), (1.3, 5), (0, 5)], 14)
        p.tube(st, [(5, s * 3.3, 10), (24, s * 3.3, 10)], .1, 5, False)
    # cab
    for s in (-1, 1):
        with p.at(rot=0 if s < 0 else 180, x=2 if 0 else 0):
            x0, x1 = (-2, 6) if s < 0 else (-6, 2)
            w = (x0 + 1.2, x0 + 4, 9, 12) if s < 0 else (x1 - 4, x1 - 1.2, 9, 12)
            p.wall('x', -4.4, .25, x0, x1, 5.2, 13.2, [w], k, 'Rust:cream', 'Rust:wine')
    p.box(k, 5.75, -4.4, 5.2, 6, 4.4, 13.2)
    for s in (-1, 1):
        p.poly(k, [(-4, s * 4.9, 13), (6.4, s * 4.9, 13), (6.4, 0, 14.4), (-4, 0, 14.4)], (0, s * .3, 1)), p.poly(k, [(-4, s * 4.9, 12.9), (6.4, s * 4.9, 12.9), (6.4, 0, 14.3), (-4, 0, 14.3)], (0, -s * .3, -1))
    p.rect('Wood:old', -8, -4.4, 6, 4.4, 5.3), p.box('Rust:wine', 5.1, -2, 6, 5.8, 2, 9.4), p.decal(9, (0, 0, 5.32), (2, 0, 0), (0, 2, 0))
    for y, z in ((-1.4, 10.6), (0, 11), (1.4, 10.6)):
        with p.at(5.7, y, z, roll=-90):
            p.lathe('Rust:cream', [(.5, 0), (.5, .2), (0, .2)], 10)
    p.box(k, -9.2, -.6, 3.6, -7.6, .6, 4.3)                  # drawbar
    # tender
    for x in (-24, -18, -12):
        for s in (-1, 1):
            with p.at(x, s * 2.7, 3.15, tilt=90 * s):
                p.lathe('Rust:wine', [(1.8, -.2), (1.8, .3), (.4, .1), (.4, .6), (0, .6)], 16)
    p.box(k, -28.6, -3.4, 3.4, -8.6, 3.4, 5), p.box('Rust:dark', -28.4, -4.6, 5, -8.8, 4.6, 11.4)
    n = 6
    for i in range(n):                                       # coal
        a, b = -27.6 + 17 * i / n, -27.6 + 17 * (i + 1) / n
        za, zb = 11.4 + 1.6 * math.sin(math.pi * i / n), 11.4 + 1.6 * math.sin(math.pi * (i + 1) / n)
        for s in (-1, 1):
            p.poly('Stucco:dark', [(a, s * 4, 11.4), (b, s * 4, 11.4), (b, 0, zb), (a, 0, za)], (0, s * .3, 1))
    p.solid(-28.6, -4.6, 1, -8.8, 4.6, 11.4), p.solid(-8.8, -4.4, 1, 6, 4.4, 5.3), p.solid(5.7, -4.4, 5, 6.1, 4.4, 13), p.solid(6, -3.4, 1, 28.6, 3.4, 11.6), p.solid(-4, -4.9, 13, 6.4, 4.9, 14.4)


# ---------- platforms ----------
@prop
def Platform(p, rng):
    """28 long, 22 deep, 4.2 high"""
    p.box('Concrete', -14, -10.6, 0, 14, 10.6, 3.5, 'zZ'), p.solid(-14, -11, 0, 14, 11, 4.2), p.rect('Asphalt', -14, -8.6, 14, 8.6, 4.2)
    for s in (-1, 1):
        with p.at(rot=0 if s < 0 else 180):
            for i in range(7):
                block(p, 'Stone', -14 + i * 4, -10 + i * 4, 3.4, 4.2 + (i == 3) * .04, -8.6, -11, .08, U(rng), skip='b')
            p.box('Rust:yellow', -14, -9.5, 4.2, 14, -9.1, 4.215, 'zxXyY')
    for i in range(3):
        p.decal((14, 4, 3, 9)[int(rng.integers(4))], (rng.uniform(-11, 11), rng.uniform(-6, 6), 4.22), (2.6, 0, 0), (0, 2.6, 0))
    for i in range(2):
        x, q = rng.uniform(-12, 12), 1.0
        p.card('Leaf:dry', (x, rng.choice([-8.6, 8.6]), 4.2 + q * .85), (q, .2, 0), (0, -.1, q), 3, nrm=(0, -.3, 1))


def canopy(name, seed, sign=False):
    """28 long roof over a platform on two rows of cast columns, butterfly shape; stands on z 4.2"""
    p, rng = Piece(name), np.random.default_rng(seed)
    g = 'Rust:teal'
    for x in (-7, 7):
        with p.at(x, 0, 0):
            p.lathe(g, [(.95, 0), (.95, .8), (.6, 1.2), (.45, 1.6), (.38, 9.6), (.8, 10.2), (.8, 10.6), (0, 10.6)], 12), p.solid(-.6, -.6, 0, .6, .6, 11)
            for s in (-1, 1):
                beam(p, g, (0, 0, 10.6), (0, s * 10.4, 12.8), .32)
                Q = [(0, s * .4, 7.6), (0, s * 2.2, 8.6), (0, s * 4, 10.2), (0, s * 5.4, 11.6)]
                p.tube(g, Q, .16, 5, False)
                for q, r in ((1.6, .8), (3.2, .5)):          # scroll work
                    p.tube(g, [(0, s * q + r * math.cos(a), 10.1 + q * .2 + r * math.sin(a)) for a in np.linspace(0, TAU, 9)], .07, 4, False)
    beam(p, g, (-14, 0, 10.6), (14, 0, 10.6), .3)
    for s in (-1, 1):
        for y, z in ((3.6, 11.4), (7, 12.1), (10.4, 12.8)):
            beam(p, 'Rust:steel', (-14, s * y, z), (14, s * y, z), .16)
        for i in range(4):
            a, b = -14 + i * 7, -7 + i * 7
            if rng.random() < .8:
                p.poly('Rust:zinc', [(a, 0, 11), (b, 0, 11), (b, s * 11, 13.2), (a, s * 11, 13.2)], (0, -s * .2, 1)), p.poly('Wood:old', [(a, 0, 10.85), (b, 0, 10.85), (b, s * 11, 13.05), (a, s * 11, 13.05)], (0, s * .2, -1))
        with p.at(rot=0 if s < 0 else 180):                  # wooden valance
            for i in range(28):
                x = -14 + i
                if rng.random() < .86:
                    p.poly('Wood', [(x + .04, -11, 13.3), (x + .96, -11, 13.3), (x + .96, -11, 11.9), (x + .5, -11, 11.4), (x + .04, -11, 11.9)], (0, -1, 0)), p.poly('Wood:old', [(x + .04, -10.95, 13.3), (x + .96, -10.95, 13.3), (x + .96, -10.95, 11.9), (x + .5, -10.95, 11.4), (x + .04, -10.95, 11.9)], (0, 1, 0))
    with p.at(0, 0, 8.8):
        p.tube('Rust:dark', [(0, 0, .9), (0, 0, 1.8)], .06, 4, False), p.lathe(g, [(1.3, 0), (.4, .7), (0, .9)], 12), p.lathe('Glow' if sign else 'Glass', [(0, -.35), (.45, -.2), (.4, .2)], 8)
    if sign:                                                 # platform clock, both sides
        p.tube(g, [(3.4, 0, 10.4), (3.4, 0, 8.4)], .12, 5, False)
        for s in (-1, 1):
            with p.at(3.4, 0, 7.2, 0 if s < 0 else 180, tilt=90):
                p.lathe('Rust:dark', [(1.4, 0), (1.4, .45), (1.2, .45)], 18), p.lathe('Rust:white', [(1.2, .4), (0, .4)], 18)
                for i in range(12):
                    with p.at(0, 0, .42, i * 30):
                        p.box('Rust:dark', .9, -.05, 0, 1.12, .05, .01, 'z')
                for a, q in ((65, .65), (-100, .95)):
                    with p.at(0, 0, .44, a):
                        p.box('Rust:dark', -.1, -.05, 0, q, .05, .01, 'z')
    p.solid(-14, -11, 11.4, 14, 11, 13.2)
    return p


@prop
def Footbridge(p, rng):
    """steel bridge over the tracks, deck at z 22 along y -52 .. 52, stairs to platforms at y -50, 0, 50 (their tops at 4.2), all going down towards +x"""
    m, st, Z = 'Rust:teal', 'Rust:steel', 22.
    p.rect('Wood:old', -4, -54, 4, 54, Z), p.box(st, -4.2, -54, Z - .8, 4.2, 54, Z - .05), p.solid(-4.2, -54, Z - .8, 4.2, 54, Z)
    stairs = (-50, 0, 50)
    for s in (-1, 1):
        parts = [(-54, 54)] if s < 0 else [(-46.8, -3.2), (3.2, 46.8)]
        for a, b in parts:
            n = int((b - a) // 5.4)
            for i in range(n):
                y0, y1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                beam(p, m, (s * 4, y0, Z), (s * 4, y0, Z + 4.4), .2), beam(p, m, (s * 4, y0, Z), (s * 4, y1, Z + 4.4), .1), beam(p, m, (s * 4, y1, Z), (s * 4, y0, Z + 4.4), .1)
            beam(p, m, (s * 4, a, Z + 4.4), (s * 4, b, Z + 4.4), .26), beam(p, m, (s * 4, b, Z), (s * 4, b, Z + 4.4), .2), p.solid(s * 4 - .15, a, Z, s * 4 + .15, b, Z + 4.4)
        beam(p, m, (s * 3.6, -54, Z - 1.2), (s * 3.6, 54, Z - 1.2), .5)
        p.box(m, -4, s * 54 - .1, Z + 4.2, 4, s * 54 + .1, Z + 4.6), p.box(m, -4, s * 54 - .1, Z + 2, 4, s * 54 + .1, Z + 2.3), p.solid(-4, s * 54 - .15, Z, 4, s * 54 + .15, Z + 4.4)
    for y in stairs:
        for x in (-3.4, 3.4):
            for d in (-2.6, 2.6):
                beam(p, m, (x, y + d, 4.2), (x, y + d, Z - .8), .4), p.solid(x - .4, y + d - .4, 4.2, x + .4, y + d + .4, Z - 1)
            beam(p, m, (x, y - 2.6, 5), (x, y + 2.6, 13), .14), beam(p, m, (x, y - 2.6, 13), (x, y + 2.6, 21), .14)
        n, X = 24, 30.
        for i in range(n):
            x, z = 4 + X * i / n, Z - (Z - 4.2) * (i + 1) / (n + 1)
            p.box('Wood:old' if i % 4 else st, x, y - 2.9, z - .12, x + X / n + .1, y + 2.9, z)
        p.ramp(4, y - 3, 4.2, 4 + X, y + 3, Z, '-x')
        for d in (-3, 3):
            beam(p, m, (4, y + d, Z - .9), (34, y + d, 4.0), .45), beam(p, m, (4, y + d, Z + 4), (34, y + d, 8), .16), beam(p, m, (4, y + d, Z + 2), (34, y + d, 6), .1)
            for i in range(7):
                x = 4 + i * 5
                z = Z - (Z - 4.2) * i / 6
                beam(p, m, (x, y + d, z), (x, y + d, z + 3.9), .12)


@prop
def Crossing(p, rng):
    """planks between and beside the rails of one track, 56 wide along x"""
    for a, b in ((-2.2, 2.2),):
        for i in range(5):
            p.box('Wood:old', -28, a + i * .88, .9, 28, a + i * .88 + .84, 1.3 + rng.uniform(0, .04), 'z')
    for s in (-1, 1):
        p.poly('Asphalt', [(-28, s * 3, 1.3), (28, s * 3, 1.3), (28, s * 9, .05), (-28, s * 9, .05)], (0, s * .2, 1))
        for x in (-28, 28):
            p.poly('Asphalt', [(x, s * 3, 1.3), (x, s * 9, .05), (x, s * 3, 0)], (x, 0, 0))
    p.solid(-28, -3, 0, 28, 3, 1.3), p.ramp(-28, -9, 0, 28, -3, 1.3, '+y'), p.ramp(-28, 3, 0, 28, 9, 1.3, '-y')


@prop
def CrossingSign(p, rng):
    """striped barrier, open, with a red lamp and a cross; looks to -y"""
    p.box('Concrete', -1, -1, 0, 1, 1, 1.2, 'z'), p.tube('Rust:steel', [(0, 0, 1), (0, 0, 11)], .2, 6)
    for a in (32, -32):
        with p.at(0, -.25, 10.4, roll=a):
            p.box('Rust:white', -2.6, -.08, -.3, 2.6, .08, .3), p.box('Rust:wine', -2.6, -.1, -.12, 2.6, -.08, .12, 'Y')
    for x in (-1.1, 1.1):
        with p.at(x, -.2, 7.6, tilt=90):
            p.lathe('Rust:dark', [(.8, -.1), (.8, .1), (0, .1)], 14), p.lathe('Rust:wine', [(.45, .1), (.3, .3), (0, .35)], 10)
    p.box('Rust:dark', -1.4, -.1, 7.4, 1.4, .1, 7.8)
    with p.at(2.4, .4, 3.2, roll=-68):                       # raised arm
        for i in range(9):
            p.box(('Rust:white', 'Rust:wine')[i % 2], i * 2.4 - 2.4, -.12, -.25, i * 2.4, .12, .25, 'xX' if 0 < i < 8 else '')
    p.box('Rust:teal', 1.6, -.4, 0, 3.2, 1.2, 4, 'z'), p.solid(-1, -1, 0, 3.2, 1.2, 6)


@prop
def Signal(p, rng):
    p.box('Concrete', -1, -1, 0, 1, 1, 1, 'z'), p.tube('Rust:steel', [(0, 0, .5), (0, 0, 19)], .28, 7), p.solid(-.5, -.5, 0, .5, .5, 18)
    p.box('Rust:dark', -1.1, -.7, 12, 1.1, -.3, 19), p.box('Rust:dark', -1.5, -.32, 11.6, 1.5, -.2, 19.4)
    for z, m in ((13.2, 'Rust:wine'), (15.4, 'Rust:yellow'), (17.6, 'Rust:teal')):
        with p.at(0, -.7, z, tilt=90):
            p.lathe(m, [(.62, 0), (.5, .12), (0, .16)], 12)
        p.box('Rust:dark', -.8, -1.6, z + .7, .8, -.7, z + .8)
    for i in range(14):
        p.tube('Rust:steel', [(-.6, .45, 1.6 + i * .85), (.6, .45, 1.6 + i * .85)], .05, 3, False)
    for x in (-.6, .6):
        p.tube('Rust:steel', [(x, .45, 1), (x, .45, 13)], .06, 4, False)


@prop
def SwitchStand(p, rng):
    p.box('Wood:old', -2, -.8, 0, 2, .8, .6, 'z'), p.box('Rust:dark', -.5, -.5, .6, .5, .5, 1.8), p.tube('Rust:steel', [(0, 0, 1.4), (1.2, 0, 4)], .1, 5), p.box('Rust:white', -.5, -.1, 2.2, .5, .1, 3.4), p.box('Rust:dark', -.52, -.12, 2.7, 0, .12, 3.42)
    with p.at(-1.4, 0, 1):
        p.lathe('Rust:dark', [(0, -.4), (.5, -.2), (.6, .2), (.4, .6), (0, .7)], 10)


@prop
def SignalBox(p, rng):
    """brick tower with a glazed room on top (floor at 16), outside stairs; front looks to -y"""
    B = 'Brick:white'
    for rot, w, d in ((0, 14, 9), (90, 9, 14), (180, 14, 9), (270, 9, 14)):
        with p.at(rot=rot):
            p.wall('x', -d + .4, .8, -w, w, 0, 15, [(-w / 2 - 1.6, -w / 2 + 1.6, 5, 10), (w / 2 - 1.6, w / 2 + 1.6, 5, 10)], B, 'Stucco:white', 'Concrete', off=(0, 1))
            for x in (-w / 2, w / 2):
                with p.at(x, -d + .4, 5):
                    steel_window(p, 3.2, 5, rng, .5, 1.7)
                block(p, 'Stone', x - 2.1, x + 2.1, 4.2, 5, -d, -d - .7, .1, U(rng)), block(p, 'Stone', x - 2.1, x + 2.1, 10, 11.2, -d, -d - .4, .1, U(rng))
            block(p, 'Stone', -w, w, 0, 1.8, -d, -d - .6, .1, U(rng), skip='b'), ledge(p, 'Stone', -w - .6, w + .6, [(.3, -.4), (1, 0), (1, .8), (.2, 1)], -d, 14.6, U(rng))
            for x in (-w + .5, w - .5):
                block(p, B, x - .9, x + .9, 1.8, 14.2, -d, -d - .5, .06, (0, 1), skip='bt')
            o = [(-w + 1, w - 1, 19, 25.4)] + ([(w - 5.6, w - 1.4, 16, 24)] if rot == 180 else [])
            if rot == 180:
                o = [(-w + 1, w - 7, 19, 25.4), (w - 5.6, w - 1.4, 16, 24)]
            p.wall('x', -d + .3, .6, -w, w, 15, 27, o, 'Wood:white', 'Wood', 'Wood:white')
            with p.at((o[0][0] + o[0][1]) / 2, -d + .3, 19):
                L = o[0][1] - o[0][0]
                k = max(2, round(L / 3.4))
                frame(p, 'Wood:white', -L / 2, 0, L / 2, 6.4, -.2, .2, .25)
                for i in range(k):
                    a, b = -L / 2 + L * i / k, -L / 2 + L * (i + 1) / k
                    p.box('Wood:white', a - .1, -.12, 0, a + .1, .12, 6.4, 'zZ'), p.box('Wood:white', a, -.1, 4.4, b, .1, 4.6, 'xX')
                    if rng.random() < .75:
                        p.poly('Glass', [(a, 0, 0), (b, 0, 0), (b, 0, 6.4), (a, 0, 6.4)], (0, -1, 0))
            p.box('Wood:brown', -w - 1.6, -d - 1.6, 27, w + 1.6, -d + .3, 27.6, 'Y')
            q = [(-w - 1.8, -d - 1.8, 27.6), (w + 1.8, -d - 1.8, 27.6), (max(w - 9, 0), 0, 32.6), (-max(w - 9, 0), 0, 32.6)]
            p.poly('Rust:zinc', q if w > 9 else [q[0], q[1], (0, -5, 32.6)], (0, -1, 1.6))
    p.rect('Wood', -13.4, -8.4, 13.4, 8.4, 16.02), p.solid(-14, -9, 15, 14, 9, 16), p.rect('Stucco:white', -13.4, -8.4, 13.4, 8.4, 26.9, -1), p.solid(-14, -9, 27, 14, 9, 29)
    p.box('Rust:teal', -8, -7.4, 16, 6, -6.2, 17.6, 'z'), p.solid(-8, -7.4, 16, 6, -6.2, 17.6)      # row of levers
    for i in range(16):
        x = -7.6 + i * .86
        p.tube('Rust:steel', [(x, -6.8, 17.6), (x, -6.8 + (.9 if i % 5 == 0 else 0), 21)], .08, 4, False), p.box(('Rust:wine', 'Rust:yellow', 'Rust:teal')[i % 3], x - .14, -6.95, 18.4, x + .14, -6.65, 19.2) if i % 5 else None
    # stairs on the back: up along -x from the right corner
    n = 22
    for i in range(n):
        p.box('Rust:steel', 14 - 12 + i * 0 - 0 + (0 if 0 else -i * 0) - 0, 0, 0, 0, 0, 0) if 0 else None
    x0, x1 = -9.5, 16.5                                     # world x of the foot (right) and the top (left); door is at x -12.6 .. -8.4
    for i in range(n):
        x, z = x1 - (x1 - x0) * i / n, 16 * (i + 1) / (n + 1)
        p.box('Rust:steel', x - 1.35, 9.4, z - .12, x, 14, z)
    p.ramp(x0, 9.2, 0, x1, 14, 16, '-x'), p.box('Rust:steel', -14, 9, 15.6, x0, 14, 16, '', True)
    for y in (9.5, 14):
        for h in (3.6, 2):
            p.tube('Rust:teal', [(x1, y, h), (x0, y, 16 + h), (-14, y, 16 + h)] if y > 10 else [(x1, y, h), (-7.6, y, 16 + h - 1.2)], .1, 5, False)
        for i in range(7):
            x = x1 - (x1 - x0) * i / 6
            p.tube('Rust:teal', [(x, y, 16 * i / 6), (x, y, 16 * i / 6 + 3.6)], .09, 4, False) if y > 10 else None
    p.tube('Rust:teal', [(-14, 9.4, 19.6), (-14, 14, 19.6), (-14, 14, 16)], .1, 5, False), p.solid(-14.2, 9, 16, -13.9, 14, 19.6), p.solid(-14, 13.9, 16, x0, 14.2, 19.6)
    for x in (-13.5, x0):
        p.tube('Rust:steel', [(x, 13.6, 0), (x, 13.6, 15.6)], .3, 6, False), p.solid(x - .3, 13.3, 0, x + .3, 13.9, 15.6)


@prop
def Suitcases(p, rng):
    """luggage that was left behind"""
    for i, (x, y, w, h, m) in enumerate(((0, 0, 1.6, 2, 'Wood:brown'), (1.6, .5, 1.3, 1.7, 'Rust:teal'), (-1.7, .3, 1.4, 1.5, 'Rust:wine'), (.4, -1.7, 1.7, 1.2, 'Wood:brown'), (-1.4, -1.6, 1.1, 1.3, 'Rust:cream'))):
        with p.at(x, y, 0, rng.uniform(-40, 40)):
            if i == 3:                                       # lying open
                p.box(m, -w, -1.1, 0, w, 1.1, .5, 'z'), p.box('Sheet', -w + .2, -.9, .45, w - .2, .9, .62, 'z')
                with p.at(0, 1.1, .5, tilt=70):
                    p.box(m, -w, 0, -.1, w, 2.1, .3)
            else:
                p.box(m, -w / 2, -.35, 0, w / 2, .35, h, 'z')
                for q in (-w / 2, w / 2 - .22):
                    p.box('Rust:dark', q, -.38, h - .22, q + .22, .38, h + .02)
                p.tube('Rust:dark', [(-.3, 0, h), (-.25, 0, h + .25), (.25, 0, h + .25), (.3, 0, h)], .06, 4, False)
    p.solid(-2.3, -2.2, 0, 2.2, .9, 1.4)


# ---------- station hall ----------
@prop
def TicketCounter(p, rng):
    """row of four ticket windows, 26 long, looks to -y"""
    p.box('Stone', -13, -1, 0, 13, 1, 3.6, 'z'), p.box('Wood:brown', -13.2, -1.5, 3.6, 13.2, 1.3, 3.9), p.box('Wood:brown', -13, -.3, 9, 13, .5, 10.6), p.solid(-13, -1, 0, 13, 1, 10.6)
    for i in range(5):
        p.box('Wood:brown', -13 + i * 6.3, -.3, 3.9, -12.2 + i * 6.3, .5, 9, 'zZ')
    for i in range(4):
        x = -12.2 + i * 6.3
        with p.at(x + 2.75, .1, 3.9):
            if i != 2:
                p.poly('Glass', [(-2.75, 0, 1.2), (2.75, 0, 1.2), (2.75, 0, 5.1), (-2.75, 0, 5.1)], (0, -1, 0)), p.poly('Glass', [(-2.75, 0, 1.2), (2.75, 0, 1.2), (2.75, 0, 5.1), (-2.75, 0, 5.1)], (0, 1, 0))
            for k in range(7):
                p.tube('Rust:yellow', [(-2.4 + k * .8, -.1, 1.2), (-2.4 + k * .8, -.1, 5.1)], .05, 4, False)
            p.box('Rust:yellow', -2.75, -.2, 1.05, 2.75, .1, 1.2)
    with p.at(0, 0, 0):
        for x in (-9.4, -3.2, 3.2, 9.4):
            p.box('Rust:white', x - 1.6, -.36, 9.3, x + 1.6, -.3, 10.3, 'Y')


@prop
def Kiosk(p, rng):
    """newspaper kiosk, 10 x 8, looks to -y, one can walk in from the back"""
    m = 'Rust:teal'
    p.wall('x', -3.8, .4, -5, 5, 0, 9, [(-4, 4, 3.4, 7.6)], m, 'Wood', m), p.wall('x', 3.8, .4, -5, 5, 0, 9, [(-2, 2, 0, 8)], 'Wood', m, m)
    for s in (-1, 1):
        p.wall('y', s * 4.8, .4, -3.6, 3.6, 0, 9, [(-2.6, 2.6, 3.4, 7.6)], *((m, 'Wood') if s < 0 else ('Wood', m)), m)
        p.poly('Glass', [(s * 4.8, -2.6, 3.4), (s * 4.8, 2.6, 3.4), (s * 4.8, 2.6, 7.6), (s * 4.8, -2.6, 7.6)], (s, 0, 0))
    p.box('Wood', -4.2, -5, 3.1, 4.2, -3.5, 3.4), p.box(m, -6, -5.4, 9, 6, 4.6, 9.6, '', True), p.box('Rust:cream', -5.6, -5.5, 9.6, 5.6, -5.1, 11.4)
    for i in range(6):
        x = -3.6 + i * 1.2
        p.box(('Paper:lemon', 'Rust:wine', 'Rust:white')[i % 3], x, -4.7, 3.42, x + .9, -3.9, 3.5 + .1 * (i % 3))
    p.rect('Wood:old', -4.6, -3.6, 4.6, 3.6, .05)


@prop
def ClockTower(p, rng):
    """18 x 18, 92 high, stone and plaster, clock on four sides"""
    c = 'Stucco:cream'
    for rot in range(0, 360, 90):
        with p.at(rot=rot):
            p.poly(c, [(-9, -9, 0), (9, -9, 0), (9, -9, 72), (-9, -9, 72)], (0, -1, 0))
            for z in range(0, 14, 2):
                for i in range(3):
                    a, b = -9.4 + i * 6.27, -9.4 + (i + 1) * 6.27
                    block(p, 'Stone', a, b, z, z + 2, -9, -9.8, .14, U(rng), skip='b' if z == 0 else '')
            for s in (-1, 1):                                # corner pilasters
                block(p, 'Stone', s * 7.6 - 1.4, s * 7.6 + 1.4, 14, 54, -9, -9.6, .1, U(rng), skip='bt')
            for z in (19, 31, 43):                           # tall slits
                p.poly('Stucco:dark', [(-1.6, -9.05, z), (1.6, -9.05, z), (1.6, -9.05, z + 8), (-1.6, -9.05, z + 8)], (0, -1, 0)), block(p, 'Stone', -2.5, 2.5, z - 1, z, -9, -9.9, .12, U(rng)), block(p, 'Stone', -2.5, 2.5, z + 8, z + 9.4, -9, -9.6, .12, U(rng))
                for x in (-2.1, 2.1):
                    block(p, 'Stone', x - .4, x + .4, z, z + 8, -9, -9.4, .08, U(rng))
            for z, k in ((14, 1), (54, 1.5), (71, 2)):
                ledge(p, 'Stone', -9.6, 9.6, [(.3 * k, -.4), (.8 * k, 0), (1.1 * k, .7), (1.1 * k, 1.4), (.2, 1.7)], -9, z, U(rng))
            with p.at(0, -9, 63.4, tilt=90):
                p.lathe('Stone', [(6.6, 0), (6.6, .8), (5.8, .8), (5.6, .4)], 32), p.lathe('Rust:white', [(5.6, .3), (0, .3)], 32)
                for i in range(12):
                    with p.at(0, 0, .32, i * 30):
                        p.box('Rust:dark', 4.2, -.22 if i % 3 else -.34, 0, 5.2, .22 if i % 3 else .34, .05, 'z')
                for a, L in ((-34, 2.9), (82, 4.4)):
                    with p.at(0, 0, .42, a):
                        p.box('Rust:dark', -.7, -.2, 0, L, .2, .06, 'z')
            for x in (-6, 0, 6):                             # open belfry
                pass
            p.box('Stone', -9, -9, 72.7, -5.6, -5.6, 82), p.poly('Rust:zinc', [(-10.4, -10.4, 84), (10.4, -10.4, 84), (0, 0, 94)], (0, -1, 1)), p.box('Stone', -10, -10, 82, 10, -5, 84, 'Y')
            p.decal(1, (3, -9.1, 48), (4, 0, 0), (0, 0, 6), .1), p.decal(1, (-4, -9.1, 26), (3, 0, 0), (0, 0, 6), .1)
    p.rect('Felt', -10, -10, 10, 10, 72.7), p.rect('Stucco:dark', -9, -9, 9, 9, 82, -1), p.tube('Rust:dark', [(0, 0, 93), (0, 0, 102)], .25, 5)
    p.solid(-9.4, -9.4, 0, 9.4, 9.4, 84)


def stationhall():
    """waiting hall 98 x 60, 36 high, doors to the square and to the platforms, passages to both wings"""
    p, rng = bighall('StationHall', 98, 60, 36, 'Stucco:cream', 'Stucco:cream', 'Tiles:sand', 'grand', (-1, 1), 0, True, 17)
    p.rect('Tiles:sand', -48, -29, 48, 29, .03), p.solid(-49, -30, -1, 49, 30, 0)
    for x in (-35, -21, 21, 35):                             # stone columns
        for y in (-14, 14):
            with p.at(x, y, 0):
                p.box('Stone', -1.9, -1.9, 0, 1.9, 1.9, 1.2, 'z'), p.lathe('Stone', [(1.7, 1.2), (1.7, 1.7), (1.35, 2.1), (1.2, 27), (1.6, 27.6), (2, 28.6)], 16), p.box('Stone', -2.2, -2.2, 28.6, 2.2, 2.2, 30, ''), p.solid(-1.5, -1.5, 0, 1.5, 1.5, 32), p.box('Stucco:cream', -1.4, -1.4, 30, 1.4, 1.4, 35.7, 'zZ')
    for s in (-1, 1):                                        # panels round the inside
        with p.at(rot=0 if s < 0 else 180):
            for a, b in ((-48, -5), (5, 48)):
                p.box('Stone', a, -29.02, 0, b, -28.7, 4, 'yz'), p.box('Stone', a, -29.02, 4, b, -28.5, 4.4, 'y')
            ledge(p, 'Stucco:white', -48, 48, [(.2, 0), (.5, .4), (1.2, 1.2), (1.2, 1.7), (.1, 2)], 29, 33.4, U(rng), False)
    with p.at(0, 0, 35.6):                                   # chandelier, hanging crooked
        with p.at(0, 0, 0, tilt=5):
            p.tube('Rust:dark', [(0, 0, 0), (0, 0, -9)], .1, 5, False)
            for r, z, n in ((5, -9, 12), (3, -7.4, 8)):
                p.tube('Rust:yellow', [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, TAU, 25)], .16, 5, False)
                for i in range(n):
                    a = TAU * i / n
                    with p.at(r * math.cos(a), r * math.sin(a), z):
                        p.lathe('Glow' if rng.random() < .3 else 'Glass', [(0, -.6), (.4, -.4), (.45, 0), (.2, .4)], 7) if rng.random() < .8 else None
                    if i % 3 == 0:
                        p.tube('Rust:dark', [(r * math.cos(a), r * math.sin(a), z), (0, 0, -3)], .05, 3, False)
    for i in range(9):
        p.decal((14, 9, 4)[i % 3], (rng.uniform(-44, 44), rng.uniform(-25, 25), .06), (3.4, 0, 0), (0, 3.4, 0))
    return p
