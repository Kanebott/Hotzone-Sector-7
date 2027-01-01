"""Factory halls, machines, tanks, railway: big things that several blocks share."""
import math
import numpy as np
import props
from mb import Piece
from props import prop
from facade import U, block, cells, corrugated, frame, ledge, shade

BR = 'Brick:white'
TAU = 2 * math.pi


def steel_window(p, w, h, rng, whole=.62, pane=1.9):
    """factory window in an opening x -w/2 .. w/2, z 0 .. h: steel bars, small panes, many of them gone"""
    frame(p, 'Rust:steel', -w / 2, 0, w / 2, h, -.12, .15, .25)
    nx, nz = max(2, round(w / pane)), max(2, round(h / pane))
    for i in range(1, nz):
        k = .1 if i % 3 == 0 else .06
        p.box('Rust:steel', -w / 2, -.06, h * i / nz - k, w / 2, .08, h * i / nz + k, 'xX')
    for i in range(1, nx):
        x = -w / 2 + w * i / nx
        p.box('Rust:steel', x - .06, -.06, 0, x + .06, .08, h, 'zZ')
    for j in range(nz):                                      # whole runs of panes become one face
        run = None
        for i in range(nx + 1):
            ok = i < nx and rng.random() < whole
            if ok and run is None:
                run = i
            if not ok and run is not None:
                a, b = -w / 2 + w * run / nx, -w / 2 + w * i / nx
                p.poly('Glass', [(a, 0, h * j / nz), (b, 0, h * j / nz), (b, 0, h * (j + 1) / nz), (a, 0, h * (j + 1) / nz)], (0, -1, 0))
                run = None


def beam(p, m, a, b, s=.5):
    """steel section between two points, square"""
    p.tube(m, [a, b], s, 4, False)


def truss(p, x, y0, y1, z, h, m='Rust:steel', n=8):
    """lattice girder along y"""
    beam(p, m, (x, y0, z), (x, y1, z), .38), beam(p, m, (x, y0, z + h), (x, y1, z + h), .38)
    for i in range(n):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        beam(p, m, (x, a, z if i % 2 else z + h), (x, b, z + h if i % 2 else z), .2), beam(p, m, (x, b, z), (x, b, z + h), .16)


D, EAVE, TOP = 48., 30., 42.


def hall_bay(v=0):
    """24 wide slice of a hall 96 deep: brick front and back with tall steel windows, saw-tooth roof with glass on the +x side"""
    p, rng = Piece('HallBay%d' % v), np.random.default_rng(40 + v)
    for rot in (0, 180):
        with p.at(rot=rot):
            o = [(-8.5, 8.5, 6, 23)] if v < 2 or rot else [(-8.5, 8.5, 6, 23), (-2.2, 2.2, 0, 8)][:1]
            p.wall('x', -47.5, 1, -12, 12, 0, EAVE, o, BR, 'Stucco:white', 'Concrete', off=(0, 1))
            for a, b, c, d in o:
                with p.at((a + b) / 2, -47.5, c):
                    steel_window(p, b - a, d - c, rng, .55 + .1 * v, 2.4)
                block(p, 'Stone', a - .6, b + .6, c - 1, c, -48, -48.9, .12, U(rng))
                for i in range(7):                           # flat arch of stones
                    x0, x1 = a - .8 + (b - a + 1.6) * i / 7, a - .8 + (b - a + 1.6) * (i + 1) / 7
                    block(p, 'Stone', x0 + .02, x1 - .02, d, d + (2.4 if i == 3 else 1.7), -48, -48.8 if i == 3 else -48.5, .1, U(rng))
                shade(p, 0, -48.03, c - 1, 8.5, 3)
            block(p, BR, -12, -10.4, 0, EAVE, -48, -49, .08, (0, 1), skip='bt'), block(p, BR, 10.4, 12, 0, EAVE, -48, -49, .08, (0, 1), skip='bt')
            for a in range(3):
                block(p, 'Stone', -12 + a * 8, -4 + a * 8, 0, 2.6, -48, -49.2, .14, U(rng), skip='b')
            ledge(p, 'Stone', -12, 12, [(.3, -.6), (1.1, -.2), (1.5, .5), (1.5, 1.3), (.2, 1.6)], -48, EAVE - 1.6, U(rng), False)
            ledge(p, BR, -12, 12, [(.3, 0), (.3, .5), (.6, .51), (.6, 1.), (.3, 1.01), (.3, 1.5)], -48, 25.6, (0, 1), False)
            s = 1 if not rot else -1                         # gable of the saw-tooth above the eaves
            p.poly(BR, [(-12 * s, -47.8, EAVE), (12 * s, -47.8, EAVE), (12 * s, -47.8, TOP)], (0, -1, 0)), p.poly('Stucco:white', [(-12 * s, -47.2, EAVE), (12 * s, -47.2, EAVE), (12 * s, -47.2, TOP)], (0, 1, 0))
            q = [(-12 * s, EAVE), (12 * s, TOP)]
            p.poly('Stone', [(q[0][0], -49, q[0][1] + .2), (q[1][0], -49, q[1][1] + .4), (q[1][0], -49, q[1][1] - .9), (q[0][0], -49, q[0][1] - .9)], (0, -1, 0)), p.poly('Stone', [(q[0][0], -49, q[0][1] + .2), (q[1][0], -49, q[1][1] + .4), (q[1][0], -47, q[1][1] + .4), (q[0][0], -47, q[0][1] + .2)], (-s * .4, 0, 1))
            p.poly('Stone', [(q[0][0], -49, q[0][1] - .9), (q[1][0], -49, q[1][1] - .9), (q[1][0], -47.8, q[1][1] - .9), (q[0][0], -47.8, q[0][1] - .9)], (s * .4, 0, -1))
            p.decal(1, (4 * s, -47.84, EAVE + 5), (3, 0, 0), (0, 0, 3))
    # roof
    gap = [(-9, 12), (17, 30)][v % 2] if v < 2 else None
    for a, b in ((-48, gap[0]), (gap[1], 48)) if gap else ((-48, 48),):
        p.poly('Felt', [(-12, a, EAVE + .2), (12, a, TOP + .2), (12, b, TOP + .2), (-12, b, EAVE + .2)], (-.45, 0, 1)), p.poly('Wood:old', [(-12, a, EAVE - .1), (12, a, TOP - .1), (12, b, TOP - .1), (-12, b, EAVE - .1)], (.45, 0, -1))
    for i in range(9):                                       # purlins and rafters
        y = -48 + i * 12
        beam(p, 'Rust:steel', (-12, y, EAVE - .5), (12, y, TOP - .5), .32)
    for t in (.25, .5, .75):
        beam(p, 'Rust:steel', (-12 + 24 * t, -48, EAVE - .4 + 12 * t), (-12 + 24 * t, 48, EAVE - .4 + 12 * t), .22)
    with p.at(12, 0, 0, 90):                                 # glass wall of the saw-tooth
        for i in range(6):
            with p.at(-40 + i * 16, 0, EAVE + 1.4):
                steel_window(p, 15.6, 9.8, rng, .6, 2.6)
        p.box('Concrete', -48, -.5, EAVE - .4, 48, .5, EAVE + 1.4, 'xX'), p.box('Rust:steel', -48, -.35, TOP - .9, 48, .35, TOP + .3, 'xX')
    truss(p, 12, -47, 47, EAVE - 4.2, 3.4, n=12)
    for y in (-16, 16):                                      # riveted columns
        p.box('Rust:teal', 11.1, y - .9, 0, 11.35, y + .9, EAVE - 4, 'zZ'), p.box('Rust:teal', 12.65, y - .9, 0, 12.9, y + .9, EAVE - 4, 'zZ'), p.box('Rust:teal', 11.35, y - .15, 0, 12.65, y + .15, EAVE - 4, 'zZ')
        p.box('Concrete', 10.6, y - 1.5, 0, 13.4, y + 1.5, 1.2, 'z'), p.solid(10.9, y - 1, 0, 13.1, y + 1, EAVE - 4)
    for s in (-1, 1):                                        # crane rail on brackets
        p.box('Rust:steel', -12, s * 44.6 - .5, 21, 12, s * 44.6 + .5, 22.6, 'xX'), p.box('Rust:dark', -12, s * 44.6 - .15, 22.6, 12, s * 44.6 + .15, 22.95, 'xXz')
        a, b = sorted((s * 47, s * 44))
        p.box('Rust:steel', 11.4, a, 20, 12.6, b, 21)
    p.rect('Concrete', -12, -47, 12, 47, .06), p.solid(-12, -48, -1, 12, 48, .06), p.solid(-12, -48, 33, 12, 48, 37)
    p.box('Rust:yellow', -12, -7.3, .06, 12, -7, .075, 'zxXyY'), p.box('Rust:yellow', -12, 7, .06, 12, 7.3, .075, 'zxXyY')
    for i in range(5):
        p.decal((9, 3, 14, 9, 4)[i], (rng.uniform(-9, 9), rng.uniform(-42, 42), .1), (3.5, 0, 0), (0, 3.5, 0))
    with p.at(0, 0, 25):                                     # hanging lamp
        p.tube('Rust:dark', [(0, 0, 0), (0, 0, 10)], .06, 4, False), p.lathe('Rust:teal', [(1.5, -.8), (.5, 0), (0, .1)], 12), p.lathe('Glow' if v == 1 else 'Glass', [(0, -.9), (.45, -.8), (.4, -.3)], 8)
    return p


def hall_end(side, gate=True):
    """end wall of a hall, looking to side * x, with a gate for lorries and a small door leaf in it"""
    p, rng = Piece('HallEnd%s%s' % ('L' if side < 0 else 'R', 'G' if gate else '')), np.random.default_rng(50 + side + gate)
    with p.at(0, 0, 0, 90 * side):
        o = [(-37, -26, 7, 22), (-21.5, -10.5, 7, 22), (10.5, 21.5, 7, 22), (26, 37, 7, 22)] + ([(-7, 7, 0, 16)] if gate else [(-5.5, 5.5, 7, 22)])
        p.wall('x', -.5, 1, -48, 48, 0, EAVE + (0 if side < 0 else 1.4), o, BR, 'Stucco:white', 'Concrete', off=(0, 1))
        for a, b, c, d in o:
            if c:
                with p.at((a + b) / 2, -.5, c):
                    steel_window(p, b - a, d - c, rng, .55, 2.3)
                block(p, 'Stone', a - .6, b + .6, c - 1, c, -1, -1.9, .12, U(rng)), shade(p, (a + b) / 2, -1.03, c - 1, (b - a) / 2, 3)
            n = 5
            for i in range(n):
                x0, x1 = a - .8 + (b - a + 1.6) * i / n, a - .8 + (b - a + 1.6) * (i + 1) / n
                block(p, 'Stone', x0 + .02, x1 - .02, d, d + (2.6 if i == 2 else 1.8), -1, -1.8 if i == 2 else -1.5, .1, U(rng))
        for q in (-48.1, 48.1):                              # closed corners
            p.box(BR, q - 1.05, -1.95, 0, q + 1.05, 1.2, EAVE, 'z')
        for x in (-47, -31.5 + 7.75, -8.9, 8.9, 23.75, 47):
            block(p, BR, x - 1, x + 1, 0, EAVE, -1, -1.9, .08, (0, 1), skip='bt')
        for a, b in ((-48, -7.5), (7.5, 48)) if gate else ((-48, 48),):
            for i in range(int((b - a) // 8)):
                k = (b - a) / int((b - a) // 8)
                block(p, 'Stone', a + i * k, a + i * k + k, 0, 2.6, -1, -2.2, .14, U(rng), skip='b')
        ledge(p, 'Stone', -49, 49, [(.3, -.6), (1.1, -.2), (1.5, .5), (1.5, 1.3), (.2, 1.6)], -1, EAVE - 1.6, U(rng))
        ledge(p, BR, -48, 48, [(.3, 0), (.3, .5), (.6, .51), (.6, 1.), (.3, 1.01), (.3, 1.5)], -1, 25.6, (0, 1))
        if gate:
            for s, a in ((-1, 98), (1, 28)):                 # steel gate leaves
                with p.at(s * 7, -1.2, 0, a if s < 0 else -a):
                    x0, x1 = (0, 6.9) if s < 0 else (-6.9, 0)
                    corrugated(p, 'Rust:teal', x0, x1, 0, .3, 15.6, .16, .8)
                    for z in (.3, 5.2, 10.2, 15.2):
                        p.box('Rust:dark', x0, -.16, z, x1, .0, z + .4)
            p.box('Rust:steel', -8, -1.5, 16, 8, -1, 16.7)
    return p


def hall(s, x, y, n, rot, group, gates=(True, True), eats=True):
    """a hall of n bays, middle at x, y; returns local -> world"""
    a = math.radians(rot)
    T = lambda u, v: (x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v)
    for v in range(3):
        if 'HallBay%d' % v not in s.P:
            s.add(hall_bay(v))
    for i in range(n):
        s.put('HallBay%d' % ((i * 2 + n) % 3), *T(-12 * n + 12 + 24 * i, 0), 0, rot, group)
    for side, g in zip((-1, 1), gates):
        p = hall_end(side, g)
        s.add(p), s.put(p.name, *T(side * 12 * n, 0), 0, rot, group)
    c = [T(u, v) for u in (-12 * n - .5, 12 * n + .5) for v in (-48, 48)]
    s.foot.append((min(q[0] for q in c) + (.5 if rot % 180 == 0 else 0), min(q[1] for q in c) + (.5 if rot % 180 else 0), max(q[0] for q in c) - (.5 if rot % 180 == 0 else 0), max(q[1] for q in c) - (.5 if rot % 180 else 0)))
    s.whole.add(group) if n < 5 else None
    return T


# ---------- machines ----------
@prop
def CraneBridge(p, rng):
    """travelling crane over the whole hall (rails at z 22.9, y +-44.6)"""
    for x in (-2.6, 2.6):
        p.box('Rust:yellow', x - .5, -45, 23.6, x + .5, 45, 26.8)
        for i in range(12):
            y = -42 + i * 7.6
            p.box('Rust:yellow', x - .75, y, 23.6, x + .75, y + .25, 26.8, 'zZ')
    for y in (-44.6, 44.6):
        p.box('Rust:yellow', -5, y - .7, 23.2, 5, y + .7, 24.6)
        for x in (-4, 4):
            with p.at(x, y, 23.7, tilt=90):
                p.lathe('Rust:dark', [(.75, -.35), (.75, .35), (0, .35)], 12)
    p.box('Rust:dark', -2.8, 6, 26.8, 2.8, 13, 27.4), p.box('Rust:steel', -1.8, 7, 27.4, 1.8, 12, 29.4)
    with p.at(-1.6, 9.5, 28.4, 0, roll=90):
        p.lathe('Rust:dark', [(1.1, 0), (1.1, 3.2), (0, 3.2)], 14)
    for x in (-.3, .3):
        p.tube('Rust:dark', [(x, 9.5, 27), (x, 9.5, 14.6)], .07, 4, False)
    p.box('Rust:yellow', -.8, 8.9, 13, .8, 10.1, 14.8), p.tube('Rust:dark', [(0, 9.5, 13), (0, 9.5, 12.2), (.6, 9.5, 11.7), (.5, 9.5, 11), (-.2, 9.5, 10.8), (-.6, 9.5, 11.3)], .24, 6)
    p.box('Rust:cream', -2, -40, 17.6, 2, -36, 23.2, '', False), p.box('Glass', -2.05, -39.6, 19.8, 2.05, -36.4, 22.4, 'zZyY')


@prop
def TurnBench(p, rng):
    """lathe, 13 long"""
    g = 'Rust:teal'
    p.box(g, -6, -1.4, 0, -2.6, 1.4, 5.2, 'z'), p.box(g, 4, -1.2, 0, 6, 1.2, 2.6, 'z'), p.box('Rust:steel', -2.6, -1, 2.2, 6, 1, 3), p.box('Rust:dark', -2.4, -.8, 1.5, 4, .8, 2.2, 'Z')
    with p.at(-2.6, 0, 4.1, roll=90):
        p.lathe('Rust:steel', [(1.15, 0), (1.15, .6), (.5, .75), (0, .75)], 16)
    p.tube('Rust:steel', [(-1.9, 0, 4.1), (3.8, 0, 4.1)], .42, 10)
    p.box(g, 3.8, -.8, 3, 5.2, .8, 4.7), p.box(g, .3, -1.5, 3, 2.1, 1.3, 3.7), p.box('Rust:steel', .7, -.8, 3.7, 1.6, .5, 4.2)
    with p.at(1.2, -1.6, 2.6, tilt=90):
        p.lathe('Rust:steel', [(.55, 0), (.55, .12), (.42, .12)], 12), p.lathe('Rust:steel', [(.14, 0), (.1, .4), (0, .4)], 6)
    for i in range(3):
        with p.at(-5.4 + i * .9, -1.45, 3.9, tilt=90):
            p.lathe('Rust:dark', [(.26, 0), (.2, .3), (0, .3)], 8)
    p.decal(9, (0, -2.6, .05), (3.4, 0, 0), (0, 2, 0)), p.solid(-6, -1.5, 0, 6, 1.4, 4.4)


@prop
def Press(p, rng):
    """big frame press, 17 high"""
    g = 'Rust:teal'
    p.box('Concrete', -5.4, -4.4, 0, 5.4, 4.4, .7, 'z')
    for x in (-3.6, 3.6):
        p.box(g, x - 1.1, -2.4, .7, x + 1.1, 2.4, 13), p.box(g, x - .5, -2.9, .7, x + .5, -2.4, 13, 'Y')
    p.box(g, -4.9, -2.9, 13, 4.9, 2.9, 17.2), p.box(g, -4.2, -2.8, .7, 4.2, 2.8, 4.4, 'z'), p.box('Rust:steel', -2.5, -2.2, 4.4, 2.5, 2.2, 5), p.box('Rust:steel', -2.4, -1.9, 7.6, 2.4, 1.9, 10.2)
    for x in (-1.2, 1.2):
        p.tube('Rust:steel', [(x, 0, 10), (x, 0, 13)], .45, 10, False)
    with p.at(5.0, 0, 14.8, roll=90):                        # flywheel with spokes
        p.lathe(g, [(3.4, .2), (3.7, .2), (3.7, 1.1), (3.2, 1.1), (3.2, .2)], 24), p.lathe('Rust:dark', [(.7, 0), (.7, 1.4), (0, 1.4)], 12)
        for i in range(6):
            a = i * math.pi / 3
            beam(p, g, (.6 * math.cos(a), .6 * math.sin(a), .65), (3.3 * math.cos(a), 3.3 * math.sin(a), .65), .3)
    p.box('Panel:yellow', -1.6, -2.98, 14.4, 1.6, -2.9, 15.6, 'Y'), p.box('Rust:cream', 4.75, -4, .7, 6, -2.8, 5.4), p.solid(-5, -3, 0, 5, 3, 17)


@prop
def WorkBench(p, rng):
    p.box('Wood', -4, -1.4, 2.7, 4, 1.4, 3.05)
    for x in (-3.8, 3.4):
        p.box('Rust:steel', x, -1.2, 0, x + .4, 1.2, 2.7, 'zZ')
    p.box('Rust:steel', -3.4, -1.1, .6, 3.4, 1.1, .75), p.box('Rust:teal', -3.3, -1.2, 1.7, -1, 1.1, 2.7)
    p.box('Rust:dark', 2.2, -1.9, 3.05, 3.4, -.9, 3.9), p.box('Rust:dark', 2.2, -2.5, 3.2, 3.4, -2.1, 3.9), p.tube('Rust:steel', [(2.8, -3.1, 3.4), (2.8, -1.8, 3.4)], .12, 6), p.tube('Rust:steel', [(2.3, -3, 3.4), (3.3, -3, 3.4)], .07, 5)
    p.box('Rust:teal', -4, 1.4, 3, 4, 1.55, 7)
    for i in range(9):
        x, h = -3.4 + i * .8, float(rng.uniform(.7, 1.7))
        p.box(('Rust:steel', 'Rust:dark')[i % 2], x, 1.24, 5.9 - h, x + .16, 1.4, 5.9, 'y')
        p.box('Wood:brown' if i % 3 else 'Rust:wine', x - .08, 1.2, 5.6, x + .24, 1.4, 6.2, 'y')
    p.solid(-4, -1.4, 0, 4, 1.5, 3)


@prop
def Furnace(p, rng):
    """tilting melting furnace on a brick base with a hood"""
    p.box(BR, -8, -6, 0, 8, 8, 4, 'z', True), p.box('Concrete', -8.4, -6.4, 4, 8.4, 8.4, 4.8)
    for s in (-1, 1):
        p.box('Rust:steel', s * 6.4 - .8, -1.6, 4.8, s * 6.4 + .8, 1.6, 12)
        with p.at(s * 5.4, 0, 10.4, roll=90 * s):
            p.lathe('Rust:dark', [(1.5, 0), (1.5, 1.6), (0, 1.6)], 14)
    with p.at(0, 0, 10.4, tilt=-24):
        p.lathe('Rust:steel', [(0, -5), (3.8, -4.6), (4.8, -3), (4.8, 2.6), (4.2, 4.4), (3.4, 5), (3.1, 4.4), (3.6, 2.4), (3.6, 0), (0, 0)], 20)
        for z in (-2.6, .4, 2.6):
            p.lathe('Rust:dark', [(4.82, z), (5.1, z), (5.1, z + .5), (4.82, z + .5)], 20)
    q = [(-6, -5, 19), (6, -5, 19), (6, 5, 19), (-6, 5, 19)]
    r = [(-1.8, -1.8, 26), (1.8, -1.8, 26), (1.8, 1.8, 26), (-1.8, 1.8, 26)]
    for i in range(4):
        a, b, c, d = q[i], q[(i + 1) % 4], r[(i + 1) % 4], r[i]
        n = (a[0] + b[0], a[1] + b[1], 4)
        p.poly('Rust:zinc', [a, b, c, d], n), p.poly('Rust:dark', [a, b, c, d], tuple(-v for v in n))
    p.tube('Rust:zinc', [(0, 0, 26), (0, 0, 44)], 1.8, 12, False)
    for x in (-5.6, 5.6):
        p.tube('Rust:steel', [(x, 4.6, 4.8), (x, 4.6, 19)], .25, 5, False)
    for x0, y0 in ((-5, -11), (2, -12)):                     # ladles on the floor
        with p.at(x0, y0, 0):
            p.lathe('Rust:wine', [(1.6, 0), (2.1, 3), (1.8, 3), (1.4, .5), (0, .5)], 14), p.solid(-1.8, -1.8, 0, 1.8, 1.8, 3)
    p.solid(-7.4, -4.8, 4, 7.4, 4.8, 15)


@prop
def Pallets(p, rng):
    for k in range(4):
        with p.at(rng.uniform(-.2, .2), rng.uniform(-.2, .2), k * .75, rng.uniform(-5, 5)):
            for i in range(5):
                p.box('Wood', -2, -1.75 + i * .74, .5, 2, -1.75 + i * .74 + .55, .62)
            for x in (-1.9, -.25, 1.45):
                p.box('Wood:old', x, -1.7, 0, x + .45, 1.75, .5, 'z')
    p.solid(-2, -1.8, 0, 2, 1.8, 3)


@prop
def Drums(p, rng):
    """group of oil drums, one on its side"""
    for i, (x, y, m) in enumerate(((0, 0, 'wine'), (2.2, .3, 'teal'), (1.0, 2.1, 'steel'), (-1.3, 1.9, 'teal'))):
        with p.at(x, y, 0):
            p.lathe('Rust:' + m, [(1, 0), (1, 1.05), (1.06, 1.1), (1, 1.15), (1, 2.05), (1.06, 2.1), (1, 2.15), (1, 3.1), (.9, 3.1), (.9, 3.0), (0, 3.0)], 12)
    with p.at(-3.6, -.6, 1, 30, tilt=90):
        p.lathe('Rust:cream', [(0, -1.5), (1, -1.5), (1, 1.6), (.9, 1.6), (0, 1.5)], 12)
    p.decal(9, (-2, -1.4, .05), (2.6, 0, 0), (0, 2.2, 0)), p.solid(-2.2, -1, 0, 3.2, 3, 3), p.solid(-4.8, -2, 0, -2.4, .8, 2)


@prop
def CargoBox(p, rng):
    """freight container 22 x 9 x 9.5, doors at +x, one open; walkable"""
    m = 'Rust:wine'
    for s in (-1, 1):
        corrugated(p, m, -10.8, 10.8, s * 4.35, .7, 9, .2, 1.1), p.solid(-11, s * 4.4 - .2, 0, 11, s * 4.4 + .2, 9.4)
        for z in (.2, 8.9):
            p.box(m, -11, s * 4.4 - .2, z, 11, s * 4.4 + .2, z + .6)
        for x in (-11, 10.6):
            p.box(m, x, s * 4.4 - .25, .2, x + .4, s * 4.4 + .25, 9.5, 'z')
    p.poly(m, [(-10.8, -4.4, .3), (-10.8, 4.4, .3), (-10.8, 4.4, 9.4), (-10.8, -4.4, 9.4)], (-1, 0, 0)), p.poly(m, [(-10.7, -4.4, .3), (-10.7, 4.4, .3), (-10.7, 4.4, 9.4), (-10.7, -4.4, 9.4)], (1, 0, 0)), p.solid(-11, -4.4, 0, -10.6, 4.4, 9.4)
    p.rect(m, -11, -4.4, 11, 4.4, 9.4), p.rect(m, -11, -4.4, 11, 4.4, 9.2, -1), p.solid(-11, -4.6, 9, 11, 4.6, 9.5), p.rect('Wood:old', -10.7, -4.3, 10.8, 4.3, .7), p.solid(-11, -4.4, 0, 11, 4.4, .7)
    for s, a in ((-1, 95), (1, -118)):
        with p.at(11, s * 4.4, 0, a):
            y0, y1 = (0, 4.2) if s < 0 else (-4.2, 0)
            p.box(m, -.12, y0, .8, .12, y1, 9)
            for y in (y0 + 1, y0 + 2.9):
                p.tube('Rust:steel', [(.3, y, .8), (.3, y, 9)], .09, 5)


# ---------- outdoor plant ----------
def coolingtower():
    p = Piece('CoolingTower')
    R = lambda z: 22 * math.sqrt(1 + ((z - 66) / 52) ** 2)
    n, Z = 36, [10, 20, 32, 46, 60, 74, 86, 96]
    for m, k, sg in (('Concrete', 0, 1), ('Stucco:dark', -.9, -1)):
        for a, b in zip(Z, Z[1:]):
            for i in range(n):
                t0, t1 = TAU * i / n, TAU * (i + 1) / n
                P = [((R(z) + k) * math.cos(t), (R(z) + k) * math.sin(t), z) for t, z in ((t0, a), (t1, a), (t1, b), (t0, b))]
                N = [(sg * math.cos(t), sg * math.sin(t), .2 * sg) for t in (t0, t1, t1, t0)]
                p.poly(m, P, (sg * math.cos((t0 + t1) / 2), sg * math.sin((t0 + t1) / 2), 0), nrm=N)
    for z, w in ((10, 1.2), (96, .9)):
        p.lathe('Concrete', [(R(z) - w, z - 1), (R(z) + w, z - 1), (R(z) + w, z + .8), (R(z) - w, z + .8), (R(z) - w, z - 1)], n)
    for i in range(18):                                      # slanted legs
        a = TAU * i / 18
        for d in (-1, 1):
            b = a + d * TAU / 36
            beam(p, 'Concrete', (37 * math.cos(a), 37 * math.sin(a), 0), (R(10) * math.cos(b), R(10) * math.sin(b), 9.4), .8)
    p.lathe('Concrete', [(39, 0), (39, 2.2), (38, 2.2), (38, .6)], n), p.lathe('Water', [(38, .7), (0, .7)], 24)
    for i in range(12):
        a, b = TAU * i / 12, TAU * (i + 1) / 12
        with p.at(38.4 * math.cos((a + b) / 2), 38.4 * math.sin((a + b) / 2), 0, math.degrees((a + b) / 2)):
            p.solid(-2.6, -9, 0, .8, 9, 2.2) if i % 3 == 0 else None
    p.solid(-27, -27, 0, 27, 27, .6), p.lathe('Panel:red', [(R(90) + .05, 88), (R(94) + .05, 93)], n)
    for i in range(7):
        a = i * .9
        p.decal(1, ((R(80) + .2) * math.cos(a), (R(80) + .2) * math.sin(a), 80), (-5 * math.sin(a), 5 * math.cos(a), 0), (0, 0, 8), .3)
    return p


def watertower():
    p = Piece('WaterTower')
    for i in range(6):
        a = TAU * i / 6
        c, s = math.cos(a), math.sin(a)
        beam(p, 'Rust:steel', (11 * c, 11 * s, 0), (6.4 * c, 6.4 * s, 46), .5)
        with p.at(11 * c, 11 * s, 0, math.degrees(a)):
            p.box('Concrete', -1.6, -1.6, 0, 1.6, 1.6, 1.4, 'z', True)
        b = a + TAU / 6
        for z0, z1 in ((1, 15), (15, 30), (30, 45)):
            r0, r1 = 11 - 4.6 * z0 / 46, 11 - 4.6 * z1 / 46
            beam(p, 'Rust:steel', (r1 * c, r1 * s, z1), (r1 * math.cos(b), r1 * math.sin(b), z1), .25)
            beam(p, 'Rust:steel', (r0 * c, r0 * s, z0), (r1 * math.cos(b), r1 * math.sin(b), z1), .12), beam(p, 'Rust:steel', (r1 * c, r1 * s, z1), (r0 * math.cos(b), r0 * math.sin(b), z0), .12)
    with p.at(0, 0, 45):
        p.lathe('Rust:teal', [(0, -5), (4, -4), (7.4, -1), (9, 3), (9, 16), (9.4, 16.2), (9.4, 16.8), (5, 19.6), (0, 21)], 26)
        for z in (3, 9.5):
            p.lathe('Rust:dark', [(9.02, z), (9.2, z), (9.2, z + .5), (9.02, z + .5)], 26)
        p.lathe('Rust:steel', [(9, 2), (11.4, 2), (11.4, 2.3), (9, 2.3)], 26)
        for i in range(20):
            a = TAU * i / 20
            p.tube('Rust:steel', [(11.2 * math.cos(a), 11.2 * math.sin(a), 2.3), (11.2 * math.cos(a), 11.2 * math.sin(a), 5.4)], .1, 4, False)
        p.lathe('Rust:steel', [(11.3, 5.3), (11.3, 5.5), (11.1, 5.5), (11.1, 5.3)], 26)
    p.tube('Rust:steel', [(0, 0, 0), (0, 0, 41)], 1.2, 10, False), p.solid(-1.2, -1.2, 0, 1.2, 1.2, 40)
    for x in (-.8, .8):
        p.tube('Rust:steel', [(7.2 + x * 0, -.0 + x, 47), (11.6, x, 1)], .1, 4, False)
    return p


def spheretank():
    p = Piece('SphereTank')
    r, z = 13., 18.
    prof = [(r * math.sin(math.pi * i / 14), z - r * math.cos(math.pi * i / 14)) for i in range(15)]
    p.lathe('Rust:white', prof, 26)
    for i in range(8):
        a = TAU * i / 8
        c, s, b = math.cos(a), math.sin(a), a + TAU / 8
        beam(p, 'Rust:steel', (12.6 * c, 12.6 * s, 0), (12.6 * c, 12.6 * s, z), .6)
        beam(p, 'Rust:steel', (12.6 * c, 12.6 * s, 1), (12.6 * math.cos(b), 12.6 * math.sin(b), 13), .14), beam(p, 'Rust:steel', (12.6 * c, 12.6 * s, 13), (12.6 * math.cos(b), 12.6 * math.sin(b), 1), .14)
        with p.at(12.6 * c, 12.6 * s, 0):
            p.box('Concrete', -1.2, -1.2, 0, 1.2, 1.2, 1, 'z'), p.solid(-.8, -.8, 0, .8, .8, 16)
    p.lathe('Rust:wine', [(r + .05, z - .9), (r + .3, z - .8), (r + .3, z + .8), (r + .05, z + .9)], 26)
    n, L = 22, []                                            # stairs winding round the ball
    for i in range(n):
        t = i / n
        a, zz = -1.2 + t * 3.0, .6 + t * 28
        q = max(r * math.sqrt(max(0, 1 - ((zz - z) / r) ** 2)), 5 if zz > z else 13.2) + .4
        with p.at(q * math.cos(a), q * math.sin(a), zz, math.degrees(a)):
            p.box('Rust:steel', 0, -.7, 0, 2.6, .7, .15), p.tube('Rust:steel', [(2.5, 0, 0), (2.5, 0, 3)], .07, 4, False)
        L.append([((q + d) * math.cos(a), (q + d) * math.sin(a), zz + h) for d, h in ((.15, -.05), (2.5, -.05), (2.5, 3))])
        if i % 3 == 0 and zz > 6:
            k = max(0, 1 - ((zz - 1.5 - z) / r) ** 2) ** .5 * r - .2
            p.tube('Rust:steel', [(k * math.cos(a), k * math.sin(a), zz - 1.5), L[-1][1]], .09, 4, False)
    for P, w in zip(zip(*L), (.16, .16, .08)):               # two stringers and the handrail
        p.tube('Rust:steel', P, w, 4, True)
    for x in (0, 1):                                         # they start on the ground
        p.tube('Rust:steel', [(*L[0][x][:2], 0), L[0][x]], .16, 4, True)
    p.lathe('Rust:steel', [(3.4, 30.8), (3.4, 31), (0, 31)], 14), p.solid(-8, -8, 6, 8, 8, 28)
    return p


def silo():
    p = Piece('Silo')
    p.lathe('Concrete', [(9, 0), (9, 62), (9.5, 62.2), (9.5, 63.6), (0, 64.4)], 26)
    for z in range(6, 62, 7):
        p.lathe('Rust:dark', [(9.02, z), (9.14, z), (9.14, z + .35), (9.02, z + .35)], 26)
    for x in (-.8, .8):
        p.tube('Rust:steel', [(x, -9.9, 1), (x, -9.9, 64)], .1, 4, False)
    for i in range(30):
        p.tube('Rust:steel', [(-.8, -9.9, 2 + i * 2.05), (.8, -9.9, 2 + i * 2.05)], .06, 3, False)
    p.box('Rust:teal', -2, -9.4, 0, 2, -8.6, 7.6, 'zY'), p.solid(-8, -8, 0, 8, 8, 62), p.solid(-9, -4, 0, 9, 4, 62), p.solid(-4, -9, 0, 4, 9, 62)
    for i in range(6):
        a = i * 1.1
        p.decal(1, (9.03 * math.cos(a), 9.03 * math.sin(a), 52), (-2.6 * math.sin(a), 2.6 * math.cos(a), 0), (0, 0, 8), .3)
    return p


@prop
def PipeRack(p, rng):
    """28 long along x: steel frame 18 high with three pipes"""
    for x in (-13, 1):
        for y in (-4, 4):
            p.box('Rust:steel', x - .5, y - .4, 0, x + .5, y + .4, 18, 'zZ'), p.box('Concrete', x - 1.2, y - 1.2, 0, x + 1.2, y + 1.2, .9, 'z'), p.solid(x - .8, y - .8, 0, x + .8, y + .8, 18)
        p.box('Rust:steel', x - .5, -5, 14, x + .5, 5, 15), p.box('Rust:steel', x - .5, -5, 18, x + .5, 5, 19)
        beam(p, 'Rust:steel', (x, -4, 8), (x, 4, 14), .16), beam(p, 'Rust:steel', (x, 4, 8), (x, -4, 14), .16)
    for y, z, r, m in ((-2.4, 16.4, 1.4, 'Rust:zinc'), (1.4, 16, 1.0, 'Rust:yellow'), (3.6, 15.7, .6, 'Rust:teal'), (-1, 20.1, 1.1, 'Rust:steel'), (2.6, 20.6, 1.6, 'Rust:zinc')):
        p.tube(m, [(-14, y, z), (14, y, z)], r, 12, False)
        for x in (-9, 5):
            with p.at(x, y, z, roll=90):
                p.lathe('Rust:dark', [(r + .02, 0), (r + .28, 0), (r + .28, .4), (r + .02, .4)], 12)


# ---------- railway ----------
@prop
def Track(p, rng):
    """28 long along x, top of the rails at z 1.35"""
    for s in (-1, 1):
        p.poly('Asphalt', [(-14, s * 6, .05), (14, s * 6, .05), (14, s * 4.4, .7), (-14, s * 4.4, .7)], (0, s, 2))
        p.box('Rust:steel', -14, s * 2.6 - .28, .85, 14, s * 2.6 + .28, .97, 'xX'), p.box('Rust:wine', -14, s * 2.6 - .07, .97, 14, s * 2.6 + .07, 1.2, 'xXzZ'), p.box('Rust:steel', -14, s * 2.6 - .14, 1.2, 14, s * 2.6 + .14, 1.36, 'xX')
    p.rect('Asphalt', -14, -4.4, 14, 4.4, .7)
    for i in range(14):
        x = -13 + i * 2 + rng.uniform(-.1, .1)
        p.box('Wood:old', x - .42, -4.2, .6, x + .42, 4.2, .87, 'z')
    for i in range(3):
        x, q = rng.uniform(-12, 12), 1.2
        p.card(('Leaf:dry', 'Leaf:moss')[i % 2], (x, rng.uniform(-3, 3), .7 + q * .9), (q, .3, 0), (0, -.1, q), 3, nrm=(0, -.3, 1))
    p.solid(-14, -4.4, 0, 14, 4.4, .75)


@prop
def TrackEnd(p, rng):
    """buffer stop facing -x"""
    for s in (-1, 1):
        beam(p, 'Rust:wine', (-2, s * 2.6, 1.2), (.4, s * 2.6, 5), .3), beam(p, 'Rust:wine', (2.6, s * 2.6, 1.2), (.4, s * 2.6, 5), .3)
        with p.at(-.4, s * 2.6, 4.8, roll=-90):
            p.lathe('Rust:dark', [(.35, 0), (.35, .8), (.9, .8), (.9, 1.05), (0, 1.05)], 12)
    p.box('Panel:red', -.4, -4.4, 4, .4, 4.4, 5.6), p.solid(-1, -4.4, 0, 2.5, 4.4, 5.6)


def bogie(p, x):
    p.box('Rust:dark', x - 3.8, -3.4, 2.6, x + 3.8, 3.4, 3.6)
    for s in (-1, 1):
        p.box('Rust:dark', x - 4.2, s * 3.3 - .35, 2.0, x + 4.2, s * 3.3 + .35, 3.2)
        for d in (-2.6, 2.6):
            with p.at(x + d, s * 2.6, 2.95, tilt=90 * s):
                p.lathe('Rust:steel', [(1.75, -.1), (1.6, .1), (1.6, .45), (.6, .3), (.45, .8), (0, .8)], 16)
            p.box('Rust:steel', x + d - .5, s * 3.7 - .1, 2.2, x + d + .5, s * 3.7 + .25, 3.2)


def couplers(p, L):
    for s in (-1, 1):
        for y in (-2.4, 2.4):
            with p.at(s * L, y, 4.4, roll=90 * s):
                p.lathe('Rust:steel', [(.35, 0), (.35, 1.2), (.95, 1.2), (.95, 1.45), (0, 1.5)], 10)
        p.box('Rust:dark', *sorted((s * L, s * (L + 1.6)))[:1], -.4, 3.8, sorted((s * L, s * (L + 1.6)))[1], .4, 4.8)


@prop
def WagonBox(p, rng):
    """covered goods wagon 46 long, sliding door open on both sides; walkable from a platform or a crate"""
    m, L = 'Rust:wine', 22.5
    bogie(p, -15), bogie(p, 15), couplers(p, L)
    p.box('Rust:dark', -L, -4.6, 3.8, L, 4.6, 5, ''), p.rect('Wood:old', -L + .3, -4.6, L - .3, 4.6, 5.02), p.solid(-L, -4.8, 3.6, L, 4.8, 5)
    for s in (-1, 1):
        with p.at(rot=0 if s < 0 else 180):
            for a, b in ((-L, -4.5), (4.5, L)):
                n = int((b - a) / 1.5)
                for i in range(n):                           # planks with open joints
                    x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                    y = -4.8 - rng.uniform(0, .06)
                    p.poly(m, [(x0 + .03, y, 5), (x1 - .03, y, 5), (x1 - .03, y, 15), (x0 + .03, y, 15)], (0, -1, 0))
                p.poly('Wood:old', [(a, -4.6, 5), (b, -4.6, 5), (b, -4.6, 15), (a, -4.6, 15)], (0, 1, 0)), p.solid(a, -4.9, 5, b, -4.5, 15)
                for x in (a + .2, (a + b) / 2, b - .4):
                    p.box('Rust:dark', x - .15, -5.15, 4.6, x + .25, -4.8, 15.1, 'Y')
                beam(p, 'Rust:dark', (a + .3, -5, 5), ((a + b) / 2, -5, 15), .16), beam(p, 'Rust:dark', ((a + b) / 2, -5, 15), (b - .3, -5, 5), .16)
            p.box(m, 5.2, -5.4, 5.1, 14, -5.1, 14.6), p.box('Rust:dark', -5, -5.5, 14.6, 15, -5.1, 15), p.box('Rust:dark', -5, -5.5, 4.7, 15, -5.1, 5)
            p.poly(m, [(-L, -4.8, 15), (-L, 4.8, 15), (-L, 0, 17.4)], (-1, 0, 0)), p.poly(m, [(-L, -4.8, 5), (-L, 4.8, 5), (-L, 4.8, 15), (-L, -4.8, 15)], (-1, 0, 0)), p.poly('Wood:old', [(-L + .2, -4.8, 5), (-L + .2, 4.8, 5), (-L + .2, 4.8, 15), (-L + .2, -4.8, 15)], (1, 0, 0)), p.solid(-L, -4.8, 5, -L + .4, 4.8, 15)
            Q = [(-5.3, 14.9), (-4.4, 16.2), (-2.4, 17.2), (0, 17.6)]
            for (a, b), (c, d) in zip(Q, Q[1:]):
                p.poly('Rust:zinc', [(-L - .4, a, b), (L + .4, a, b), (L + .4, c, d), (-L - .4, c, d)], (0, b - d, c - a)), p.poly('Wood:old', [(-L, a, b - .15), (L, a, b - .15), (L, c, d - .15), (-L, c, d - .15)], (0, d - b, a - c))
    p.solid(-L, -5, 15.5, L, 5, 17)


@prop
def WagonTank(p, rng):
    m, L = 'Rust:dark', 20.
    bogie(p, -13), bogie(p, 13), couplers(p, L)
    for s in (-1, 1):
        p.box('Rust:steel', -L, s * 2.6 - .4, 3.7, L, s * 2.6 + .4, 4.7)
    p.box('Rust:steel', -L, -4.4, 3.7, -L + 1, 4.4, 4.7), p.box('Rust:steel', L - 1, -4.4, 3.7, L, 4.4, 4.7)
    with p.at(-18.4, 0, 9.4, roll=90):
        p.lathe('Rust:cream', [(0, 0), (2.4, .15), (4, .8), (4.7, 2), (4.7, 34.8), (4, 36), (2.4, 36.65), (0, 36.8)], 22)
        for z in (6, 18, 30):
            p.lathe('Rust:dark', [(4.72, z), (4.86, z), (4.86, z + .7), (4.72, z + .7)], 22)
    with p.at(0, 0, 13.6):
        p.lathe('Rust:cream', [(1.7, 0), (1.7, 1.9), (1.4, 2.2), (0, 2.3)], 14)
    p.box('Rust:steel', -5, -1.6, 14.2, -1.9, 1.6, 14.4), p.box('Rust:steel', 1.9, -1.6, 14.2, 5, 1.6, 14.4)
    for y in (-4.9, 4.9):
        for x in (-2.6, -1.2):
            p.tube('Rust:steel', [(x, y, 4), (x, y, 10), (x, y * .3, 14.4)], .1, 4, False)
        for i in range(5):
            p.tube('Rust:steel', [(-2.6, y, 4.6 + i * 1.3), (-1.2, y, 4.6 + i * 1.3)], .07, 4, False)
    p.box('Panel:yellow', 6, -4.75, 8.4, 9, -4.6, 10.2, ''), p.box('Panel:yellow', 6, 4.6, 8.4, 9, 4.75, 10.2, '')
    p.solid(-L, -4.4, 1, L, 4.4, 14)


@prop
def WagonOpen(p, rng):
    """open coal wagon, half full"""
    m, L = 'Rust:teal', 20.
    bogie(p, -13), bogie(p, 13), couplers(p, L)
    p.box('Rust:dark', -L, -4.6, 3.8, L, 4.6, 5)
    for s in (-1, 1):
        p.box(m, -L, s * 4.7 - .15, 5, L, s * 4.7 + .15, 12), p.box(m, *sorted((s * L, s * (L - .3)))[:1], -4.7, 5, sorted((s * L, s * (L - .3)))[1], 4.7, 12), p.box('Rust:dark', -L - .1, s * 4.7 - .3, 11.8, L + .1, s * 4.7 + .3, 12.3)
        for i in range(9):
            x = -L + .3 + i * (2 * L - .6) / 8
            p.box('Rust:dark', x - .2, *sorted((s * 4.85, s * 5.2))[:1], 4.6, x + .2, sorted((s * 4.85, s * 5.2))[1], 12, 'z')
    n = 10
    h = [[9.4 + 1.6 * math.sin(i * 1.3 + j) * .4 + 1.2 * (1 - abs(j - 1.5) / 1.5) for j in range(4)] for i in range(n + 1)]
    for i in range(n):
        for j in range(3):
            q = [(-L + .3 + (2 * L - .6) * a / n, -4.5 + 3 * b, h[a][b]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            p.poly('Stucco:dark', q[:3], (0, 0, 1)), p.poly('Stucco:dark', [q[0], q[2], q[3]], (0, 0, 1))
    p.solid(-L, -4.8, 1, L, 4.8, 10), p.solid(-L, -5, 10, L, -4.5, 12), p.solid(-L, 4.5, 10, L, 5, 12)


@prop
def Gantry(p, rng):
    """yard crane over a track, legs 34 apart along y, 44 long"""
    for y in (-17, 17):
        for x in (-6, 6):
            beam(p, 'Rust:yellow', (x, y, 1), (x * .35, y, 32), .7)
            with p.at(x, y, 0):
                p.box('Rust:dark', -1.6, -.8, 0, 1.6, .8, 1.6), p.solid(-1.4, -.9, 0, 1.4, .9, 8)
        beam(p, 'Rust:yellow', (-6, y, 1.6), (6, y, 1.6), .45), beam(p, 'Rust:yellow', (-4.1, y, 16), (4.1, y, 16), .35)
        beam(p, 'Rust:yellow', (-6, y, 2), (3.8, y, 16), .2), beam(p, 'Rust:yellow', (6, y, 2), (-3.8, y, 16), .2)
    for x in (-2, 2):
        truss(p, x, -26, 26, 32, 4, 'Rust:yellow', 14)
    for i in range(14):
        y = -26 + 52 * i / 13
        beam(p, 'Rust:yellow', (-2, y, 32), (2, y, 32), .16), beam(p, 'Rust:yellow', (-2, y, 36), (2, y, 36), .16)
    p.box('Rust:cream', -3, -14, 26, 3, -8, 32), p.box('Glass', -3.05, -13.6, 28, 3.05, -8.4, 31, 'zZyY'), p.box('Rust:steel', -2, 2, 36, 2, 7, 38.6)
    for x in (-.4, .4):
        p.tube('Rust:dark', [(x, 4.5, 36), (x, 4.5, 20)], .08, 4, False)
    p.box('Rust:yellow', -1, 3.8, 18, 1, 5.2, 20)


@prop
def Ramp(p, rng):
    """loading platform 28 long, 10 deep, 4.2 high, steps at the left end"""
    p.box('Concrete', -14, -5, 0, 14, 5, 4.2, 'zZ', True), p.rect('Concrete', -14, -5, 14, 5, 4.2), p.box('Rust:yellow', -14, -5.05, 3.6, 14, -4.6, 4.25, 'xXyz')
    for i in range(4):
        p.box('Stucco:dark', -11 + i * 7, -5.3, 1.6, -10 + i * 7, -5, 3.4, 'Y')


@prop
def RampSteps(p, rng):
    """steps up to a loading platform, rising towards +x"""
    for i in range(7):
        p.box('Concrete', -8.4 + i * 1.2, -3, 0, 0, 3, .6 * (i + 1), 'zX')
    p.ramp(-8.4, -3, 0, 0, 3, 4.2, '+x')
    for y in (-2.9, 2.9):
        p.tube('Rust:steel', [(-8.2, y, 0), (-8.2, y, 3.4), (0, y, 7.4), (0, y, 4.2)], .12, 5)


@prop
def Forklift(p, rng):
    m = 'Rust:yellow'
    p.box(m, -1.7, -1.8, 1, 1.7, 3, 3), p.box(m, -1.7, 1.6, 3, 1.7, 3.2, 4), p.box('Rust:dark', -.9, -.2, 3, .9, 1.4, 3.6), p.box('Rust:dark', -.9, 1.1, 3.6, .9, 1.5, 5.2)
    for x in (-1.6, 1.6):
        p.tube(m, [(x, -1.6, 3), (x, -1.2, 7.2), (x, 2.4, 7.2), (x, 2.9, 4)], .13, 5), p.box('Rust:steel', x * .55 - .18, -2.3, .4, x * .55 + .18, -1.9, 9), p.box('Rust:steel', x * .5 - .25, -6, .4, x * .5 + .25, -2.3, .6)
        for y, r in ((-1.2, 1.05), (2, .8)):
            with p.at(x * 1.08, y, r, roll=90):
                p.lathe('Rust:dark', [(r * .5, -.4), (r, -.3), (r, .3), (r * .5, .4), (0, .4)], 14)
    for z in (2.4, 5.4, 8.6):
        p.box('Rust:steel', -1.1, -2.2, z, 1.1, -2, z + .35)
    p.tube('Rust:dark', [(0, -1.4, 3), (0, -.7, 4.4)], .09, 5), p.solid(-1.8, -2.3, 0, 1.8, 3.2, 7)


def bigtower(s):
    """register the tall single pieces of a plant"""
    s.add(coolingtower(), watertower(), spheretank(), silo())
