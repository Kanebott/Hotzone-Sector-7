"""Public buildings from modules: hospital, school, station offices, barracks, factory offices. Same rule as facade.py: joints, reveals, ledges are geometry.
A wing is a row of modules along x, 52 deep: rooms at the front (y -26 .. -4), corridor (-4 .. 4), rooms at the back (4 .. 26). Storey 12, floor of the first storey at GF.
Modules: 'R' 32 wide, four rooms | 'S' 14 wide, stairwell at the front, small room at the back | 'E' 32 wide, ground floor with the main entrance | 'O' 32 wide, one open hall."""
import math
import numpy as np
import homes
from mb import Piece
from facade import OUT, U, ashlar, block, cells, cornice, door, frame, hole_edges, lamp, ledge, pane, plate, quoins, shade, surround, window, BAND, broken

H, GF, DEEP = 12., 2., 26.
WIDE = dict(R=32., S=14., E=32., O=32.)

STYLE = dict(
    hospital=dict(kind='panel', skin=('Panel:pale', 'Panel:grey', 'Panel:pale'), sill='Panel:mint', back='Stucco:dark', frame='Wood:white', cor='Stucco:mint', top='Stucco:white', floor='Tiles:sand', rooms=('Stucco:cream', 'Stucco:mint', 'Tiles:grey'), rf=('Tiles:mint', 'Tiles:sand')),
    school=dict(kind='brick', skin=('Brick:white',), sill='Stucco:cream', back='Brick:white', frame='Wood:white', cor='Stucco:green', top='Stucco:white', floor='Tiles:sand', rooms=('Stucco:cream', 'Stucco:green', 'Stucco:blue'), rf=('Parquet', 'Parquet')),
    works=dict(kind='brick', skin=('Brick:white',), sill='Brick:white', back='Brick:white', frame='Rust:steel', cor='Stucco:blue', top='Stucco:white', floor='Tiles:grey', rooms=('Stucco:cream', 'Stucco:blue'), rf=('Parquet', 'Tiles:grey')),
    grand=dict(kind='stone', skin=('Stucco:cream',), sill='Stone', back='Stucco:cream', frame='Wood:brown', cor='Stucco:cream', top='Stucco:white', floor='Tiles:sand', rooms=('Stucco:cream', 'Stucco:green'), rf=('Parquet', 'Tiles:sand')),
    barracks=dict(kind='plain', skin=('Stucco:olive',), sill='Stucco:olive', back='Stucco:olive', frame='Wood:white', cor='Stucco:green', top='Stucco:white', floor='Concrete', rooms=('Stucco:cream', 'Stucco:green'), rf=('Parquet', 'Concrete')))


def two_tone(p, ax, pos, th, u0, u1, ops, low, high, back, reveal, side=1):
    """wall with an oil-paint base 5 high on one side (side 1 = high side of the axis), a dark line on top of it"""
    for z0, z1, m in ((0, 5, low), (5, 11, high)):
        o = [(a, b, max(c, z0), min(d, z1)) for a, b, c, d in ops if c < z1 and d > z0]
        a, b = (back, m) if side > 0 else (m, back)
        p.wall(ax, pos, th, u0, u1, z0, z1, o, a, b, reveal)
    q = pos + side * (th / 2 + .02)
    for a, b, c, d in cells(u0, u1, 4.92, 5.08, ops):
        P = [(a, q, c), (b, q, c), (b, q, d), (a, q, d)]
        p.poly('Rust:dark', P if ax == 'x' else [(y, x, z) for x, y, z in P], (0, side, 0) if ax == 'x' else (side, 0, 0))


def face(p, S, u0, u1, rng, inner, first, n, op=None, blind=False):
    """outside of one bay (16 wide) written for y = -22; inner = paint of the room behind it"""
    x, w = (u0 + u1) / 2, 11.
    zw, hw = 3., 6.4
    if u1 - u0 < 15:
        w = 5.6
    ops = [] if blind else [op or (x - w / 2, x + w / 2, zw, zw + hw)]
    k, skin = S['kind'], str(rng.choice(S['skin']))
    p.wall('x', -22, 1, u0, u1, -1, 11, ops, S['back'], inner, 'Stone' if k in ('brick', 'stone') else 'Concrete', off=(0, 1))
    y = OUT
    if not op and not blind:
        m = 2 if w > 8 else 1
        for i in range(m):
            c = x - w / 2 + w * (i + .5) / m
            with p.at(c, -22, zw):
                window(p, w / m, hw, rng, S['frame'], str(rng.choice(['', 'curtain', 'boards'], p=[.62, .22, .16] if not first else [.55, .05, .40])), .5 if m == 1 else .4, None if k in ('brick', 'stone') else 'Rust:zinc')
        if m == 2:
            p.box('Concrete' if k in ('panel', 'plain') else 'Stone', x - .3, OUT - (.5 if k == 'panel' else .2), zw, x + .3, -21.6, zw + hw, 'zZ')
    if k == 'panel':
        y, off = plate(p, u0, u1, -1, 11, ops, skin, rng)
        if ops and not op:                                   # coloured field below the windows, band above
            block(p, S['sill'], x - w / 2, x + w / 2, .3, 2.5, y, y - .22, .1, off)
            shade(p, x, y - .23, 2.5, w / 2, 1.7), p.decal(int(rng.integers(2)), (x + rng.uniform(-2, 2), y - .24, 1.2), (w * .3, 0, 0), (0, 0, 1.2))
        block(p, 'Concrete', u0 - .35, u0 + .35, -1, 11, y + .1, y - 1.0, .1, U(rng), skip='bt')
        shade(p, x, y, 10.8, (u1 - u0) / 2 - .5, .8)
        if rng.random() < .12:
            broken(p, u1 - 1.4, 10, y, rng, .9)
    elif k == 'brick':
        block(p, 'Brick:white', u0 - .9, u0 + .9, -1, 11, OUT, OUT - .7, .06, (0, 1), skip='bt')
        if ops and not op:
            with p.at(x, OUT, zw):
                surround(p, w, hw, 0, rng)
            block(p, S['sill'], x - w / 2 + .4, x + w / 2 - .4, -.2, 1.0, OUT, OUT - .16, .08, U(rng)) if not first and S['sill'] != 'Brick:white' else None
        ledge(p, 'Brick:white', u0, u1, [(.25, 0), (.25, .33), (.5, .34), (.5, .67), (.25, .68), (.25, 1.)], OUT, 10.1, (0, 1), False)
    elif k == 'stone':
        if first:
            ashlar(p, u0, u1, -1, 10, ops, rng), ledge(p, 'Stone', u0, u1, [(q + .4, z) for q, z in BAND], OUT, 9.95, U(rng), False)
        else:
            block(p, 'Stone', u0 - .8, u0 + .8, -1, 11, OUT, OUT - .6, .1, U(rng), skip='bt')
        if ops and not op:
            with p.at(x, OUT - (.42 if first else 0), zw):
                surround(p, w, hw, 0 if first else 1 + n % 2, rng)
        p.decal(1, (x + rng.uniform(-4, 4), OUT - .02, 8.6), (3, 0, 0), (0, 0, 2)) if not first else None
    else:
        if ops and not op:
            block(p, 'Concrete', x - w / 2 - .5, x + w / 2 + .5, zw - .7, zw, OUT, OUT - .55, .1, U(rng)), block(p, 'Concrete', x - w / 2 - .5, x + w / 2 + .5, zw + hw, zw + hw + .9, OUT, OUT - .25, .08, U(rng))
            shade(p, x, OUT, zw - .7, w / 2, 1.7)
        p.decal(int(rng.choice([1, 6, 2])), (u0 + rng.uniform(2, 4), OUT - .02, rng.uniform(2, 9)), (1.6, 0, 0), (0, 0, 1.8))
        block(p, 'Concrete', u0, u1, 10.6, 11, OUT, OUT - .3, .08, U(rng), skip='lr')


def back(p, d=4):
    """turn round so that code for the front (y = -22) writes the back wall of a 52 deep wing"""
    return p.at(0, d, 0, 180)


def light(p, x, y, lit, turn=False):
    a, b = (.35, 2.2) if turn else (2.2, .35)
    p.box('Rust:white', x - a, y - b, 10.6, x + a, y + b, 11, 'Z')
    p.box('Glow' if lit else 'Stucco:white', x - a + .1, y - b + .1, 10.5, x + a - .1, y + b - .1, 10.6, 'Z')


def corridor(p, S, x0, x1, rng, ops=((), ())):
    """walls towards the rooms on both sides, floor, lamps, a pipe"""
    for s, o in zip((-1, 1), ops):
        two_tone(p, 'x', s * 4, .8, x0, x1, o, S['cor'], S['top'], S['rooms'][0], 'Wood:white', -s)
    p.rect(S['floor'], x0, -4.4, x1, 4.4, .03)               # reaches through the doorways to the floors of the rooms
    p.tube('Rust:white', [(x0, 3.2, 10.2), (x1, 3.2, 10.2)], .22, 6, False)
    for _ in range(2):
        p.decal(int(rng.choice([14, 4, 3, 9])), (rng.uniform(x0 + 3, x1 - 3), rng.uniform(-2, 2), .06), (2.6, 0, 0), (0, 2.6, 0))


def slab(p, w, hole=False, side=None):
    for a, b, c, d in ((-w, -26, w, 26),) if not hole else ((-w, -26, -7, 26), (7, -26, w, 26), (-7, -11, 7, 26)):
        if c - a > .01:
            p.rect('Stucco:white', a, b, c, d, -1, -1), p.solid(a, b, -1, c, d, 0)
    if hole:
        p.poly('Concrete', [(-7, -11, -1), (7, -11, -1), (7, -11, 0), (-7, -11, 0)], (0, -1, 0))
        if side:
            hole_edges(p, side, -25.5, -11)


def room_doors(p, S, rng, s, xs):
    """doors in the corridor wall on side s, hinge at x"""
    for x in xs:
        with p.at(x, s * 4, 0):
            door(p, 4.4, 8, 'Wood:white' if S['kind'] != 'plain' else 'Rust:olive', s * float(rng.uniform(60, 105)) if rng.random() < .8 else None, real=True)


def module(name, kind, style, n, first=False, joint=0):
    """one storey of one module as a piece. joint -1 / 1: the back / front has a passage from the corridor to the next wing instead of a partition"""
    S, rng = STYLE[style], np.random.default_rng(300 + n * 17 + sum(map(ord, kind + style)) + first + 5 * joint)
    p = Piece(name)
    w = WIDE[kind] / 2
    slab(p, w, kind == 'S', None if first else S['cor'])
    R = S['rooms']
    if kind == 'S':
        a, b = R[n % len(R)], S['rf'][1]
        with p.at(0, -4, 0):
            homes.stairs(p, dict(stair=S['cor'].split(':')[1]), to=-2.3)
            if first:                                        # below the first flight: closed store
                p.wall('x', -11, .6, -6.6, 6.6, 0, 5.2, (), 'Stucco:dark', S['cor']) if 0 else None
                p.rect(S['floor'], -6.6, -21.5, 6.6, -7, .03)
                p.solid(-7, -22, -1, 7, -7, 0)
                face(p, S, -7, 7, rng, S['cor'], first, n, blind=True)
            else:
                # window half a storey lower, between two landings
                with p.at(0, 0, -6):
                    p.wall('x', -22, 1, -7, 7, 5, 17, [(-2.6, 2.6, 9.2, 13.8)], S['back'], S['cor'], 'Concrete')
                    with p.at(0, -22, 9.2):
                        window(p, 5.2, 4.6, rng, S['frame'], split=.5, vent=False, sill=None)
                    if S['kind'] == 'panel':
                        y, off = plate(p, -7, 7, 5, 17, [(-2.6, 2.6, 9.2, 13.8)], S['sill'], rng)
                        for x in (-6, -4.6, 4.6, 6):
                            block(p, 'Concrete', x - .3, x + .3, 5.3, 16.7, y, y - .7, .1, off)
                    else:
                        with p.at(0, OUT, 9.2):
                            surround(p, 5.2, 4.6, 0, rng)
                        for s in (-1, 1):
                            block(p, S['skin'][0], *sorted((s * 5.6, s * 7)), 5, 17, OUT, OUT - .55, .06, (0, 1), skip='bt')
        for s in (-1, 1):
            p.wall('y', s * 7, .8, -26, -4, 0, 11, (), *((R[0], S['cor']) if s < 0 else (S['cor'], R[0])))
            p.wall('y', s * 7, .8, 4, 26, 0, 11, (), *((R[0], a) if s < 0 else (a, R[0])))
            p.ends(S['cor'], *((-7, -4, -6.6, -3.6) if s < 0 else (6.6, -4, 7, -3.6)), 0, 11, 'XY' if s < 0 else 'xY')
        two_tone(p, 'x', 4, .8, -7, 7, [(-2.2, 2.2, 0, 8)], S['cor'], S['top'], a, 'Wood:white', -1)
        room_doors(p, S, rng, 1, (-2.2,))
        p.rect(S['floor'], -7, -6.3, 7, 4.4, .03), p.rect(b, -6.6, 4.4, 6.6, 25.5, .03)
        with back(p):
            face(p, S, -7, 7, rng, a, first, n)
        light(p, 0, -1, n % 3 == 0)
        return p
    if kind == 'O':                                          # hall with two rows of posts
        for x in (-16, 0):
            for y in (-9, 9):
                block(p, 'Concrete', x - .8, x + .8, 0, 11, y + .8, y - .8, .1, U(rng), skip='bt') if 0 else p.box('Concrete', x - .8, y - .8, 0, x + .8, y + .8, 11, 'zZ', True)
        p.rect(S['floor'], -16, -25.5, 16, 25.5, .03)
        for a, b in ((-26, -4), (4, 26)):
            p.wall('y', -16, .6, a, b, 0, 11, (), R[0], R[0])
        for r in (0, 1):
            with (back(p) if r else p.at(0, -4, 0)):
                for a, b in ((-16, 0), (0, 16)):
                    face(p, S, a, b, rng, R[0], first, n)
        for x in (-8, 8):
            for y in (-17, 0, 17):
                light(p, x, y, (n + y) % 5 == 0)
        for _ in range(5):
            p.decal(int(rng.choice([14, 4, 9, 15])), (rng.uniform(-13, 13), rng.uniform(-20, 20), .06), (3, 0, 0), (0, 3, 0))
        return p
    ent = kind == 'E' and first
    doors = {s: [(-9.4, -5, 0, 8), (5, 9.4, 0, 8)] for s in (-1, 1)}
    if ent:
        corridor(p, S, -16, 16, rng, ([(-15.6, 15.6, 0, 9.6)], doors[1]))
        p.rect(S['floor'], -15.6, -25.5, 15.6, -4.4, .03)
        for x in (-9, 9):
            p.box('Concrete', x - .9, -15, 0, x + .9, -13.2, 11, 'zZ', True)
        # reception
        p.box('Wood:brown', 6, -12, 0, 15, -10.4, 3.4, 'z', True), p.box('Stone', 5.8, -12.3, 3.4, 15.2, -10.2, 3.6)
    else:
        for s in (-1, 1):
            if s == joint:
                doors[s] = [(-4, 4, 0, 9.5)]
        corridor(p, S, -16, 16, rng, (doors[-1], doors[1]))
    for s in (-1, 1):
        if ent and s < 0:
            continue
        f = p.at(0, -4, 0) if s < 0 else back(p)
        if s == joint:                                       # way through to the next wing between two narrow rooms
            for x in (-4, 4):
                p.wall('y', x, .8, *sorted((s * 4, s * 26)), 0, 11, [tuple(sorted((s * 12, s * 16.4))) + (0, 8)], *((R[1], S['cor']) if x < 0 else (S['cor'], R[1])), 'Wood:white')
            p.rect(S['floor'], -4, *sorted((s * 4.4, s * 26.5))[:1], 4, sorted((s * 4.4, s * 26.5))[1], .03)
        else:
            p.wall('y', 0, .6, *sorted((s * 4, s * 26)), 0, 11, (), R[n % len(R)], R[(n + 1) % len(R)])
            room_doors(p, S, rng, s, (-9.4, 5))
        for i, (a, b) in enumerate(((-16, 0), (0, 16))):
            p.rect(S['rf'][(n + i + (s > 0)) % 2], a + .3, *sorted((s * 4.4, s * 25.5))[:1], b - .3, sorted((s * 4.4, s * 25.5))[1], .03 if s != joint else .025)
        with f:
            if s == joint:
                face(p, S, -16, -5, rng, R[1], first, n), face(p, S, 5, 16, rng, R[1], first, n)
                p.wall('x', -22, 1, -5, 5, -1, 11, [(-4, 4, 0, 9.5)], S['back'], S['cor'], 'Concrete')
            else:
                for i, (a, b) in enumerate(((-16, 0), (0, 16)) if s < 0 else ((0, 16), (-16, 0))):
                    c, d = (a, b) if s < 0 else (-b, -a)
                    face(p, S, c, d, rng, R[(n + i) % len(R)], first, n)
        for x in (-8, 8):
            light(p, x, s * 15, False)
    p.wall('y', -16, .6, -26, -4 if not ent else -20, 0, 11, (), R[0], R[n % len(R)]), p.wall('y', -16, .6, 4, 26, 0, 11, (), R[0], R[n % len(R)])
    if ent:
        p.wall('y', -16, .6, -20, -4, 0, 11, (), R[0], S['cor']), p.wall('y', 16, .6, -26, -4, 0, 11, (), S['cor'], R[0])
        with p.at(0, -4, 0):
            for a, b in ((-16, -6), (6, 16)):
                face(p, S, a, b, rng, S['cor'], first, n)
            p.wall('x', -22, 1, -6, 6, -1, 11, [(-5, 5, 0, 8.6)], S['back'], S['cor'], 'Concrete')
            if S['kind'] == 'panel':
                plate(p, -6, 6, -1, 11, [(-5, 5, 0, 8.6)], S['sill'], rng)
            elif S['kind'] == 'stone':
                ashlar(p, -6, 6, -1, 10, [(-5, 5, 0, 8.6)], rng)
            else:
                block(p, 'Stone' if S['kind'] == 'brick' else 'Concrete', -6, 6, 8.7, 10, OUT, OUT - .6, .12, U(rng))
        for x, a in ((-5, 100), (0, 0)):                     # double doors of steel and glass
            with p.at(x if a else 5, -26, 0, a if a else 0):
                q = (0, 5) if a else (-5, 0)
                frame(p, 'Rust:steel', q[0], 0, q[1], 8.5, -.12, .12, .35)
                p.box('Rust:steel', q[0] + .3, -.12, 3, q[1] - .3, .12, 3.3)
                pane(p, q[0] + .35, 3.3, q[1] - .35, 8.1, 0, 'shards', rng), pane(p, q[0] + .35, .35, q[1] - .35, 3, 0, 'whole', rng)
        for x in (-6, 6):
            light(p, x, -20, x < 0)
    light(p, -8, 0, (n + first) % 2 == 1, True), light(p, 8, 0, False, True)
    return p


def foot(name, kind, style, ent=False):
    """plinth of a module between street (-GF) and the ground floor (0); with entrance: steps, ramp, canopy"""
    S, rng = STYLE[style], np.random.default_rng(len(name) * 3)
    p, w = Piece(name), WIDE[kind] / 2
    m = 'Stone' if S['kind'] in ('brick', 'stone') else 'Concrete'
    for r in (0, 1):
        with (back(p) if r else p.at(0, -4, 0)):
            p.solid(-w, -22.6, -GF - 1, w, -21, 0)
            for a, b in [(-w, w)] if r or not ent else [(-w, -6), (6, w)]:
                k = max(1, round((b - a) / 4))
                for i in range(k):
                    block(p, m, a + (b - a) * i / k, a + (b - a) * (i + 1) / k, -GF - .3, -.6, OUT + .3, OUT - .95, .1, U(rng))
                ledge(p, m, a, b, [(.95, -.6), (1.15, -.5), (1.15, -.15), (.3, .05)], OUT, 0, U(rng), False)
                for i in range(3):
                    x, q = rng.uniform(a, b), rng.uniform(.6, 1.3)
                    p.card(('Leaf:dry', 'Leaf:moss')[i % 2], (x, OUT - 1.4, -GF + q * .9), (q, .3, 0), (0, -.15, q), 3, nrm=(0, -.3, 1))
    if ent:
        n = 4
        for i in range(n):
            ledge(p, m, -7, 7, [(9.5 - i * 1.1, -.5), (9.5 - i * 1.1, -.06), (9.4 - i * 1.1, 0)], -26.5, -GF + .5 * (i + 1), U(rng))
        p.rect(m, -7, -32.6, 7, -25.6, .01), p.solid(-7, -32.8, -GF - 1, 7, -25.5, 0), p.ramp(-7, -36.4, -GF, 7, -32.8, 0, '+y')
        # wheelchair ramp to the side
        p.poly('Concrete', [(7, -32.4, 0), (19, -32.4, -GF), (19, -28, -GF), (7, -28, 0)], (.2, 0, 1)), p.poly('Concrete', [(7, -32.4, 0), (19, -32.4, -GF), (7, -32.4, -GF)], (0, -1, 0)), p.poly('Concrete', [(7, -28, 0), (19, -28, -GF), (7, -28, -GF)], (0, 1, 0))
        p.ramp(7, -32.4, -GF, 19, -28, 0, '-x')
        for y in (-32.2, -28.2):
            p.tube('Rust:steel', [(7, y, 0), (7, y, 3.2), (19, y, 1.2), (19, y, -GF)], .12, 6), p.tube('Rust:steel', [(13, y, -1), (13, y, 2.2)], .1, 5, False)
        # canopy on round columns
        block(p, 'Concrete', -11, 11, 9.4, 10.6, -26.6, -38, .2, U(rng)), p.rect('Felt', -10.8, -37.8, 10.8, -26.6, 10.62), p.solid(-11, -38, 9.4, 11, -26.4, 10.6)
        p.box('Rust:zinc', -11.05, -38.1, 10.4, 11.05, -37.9, 10.75), shade(p, 0, -38.01, 10.4, 10.5, .8)
        for x in (-9.4, 9.4):
            with p.at(x, -36.4, -GF):
                p.lathe('Concrete', [(1.15, 0), (1.15, .6), (.8, .9), (.72, 10.4), (1.0, 11), (1.1, 11.4)], 12), p.solid(-.8, -.8, 0, .8, .8, 11.4)
        p.box('Rust:white', -2, -33, 9.2, 2, -32.2, 9.4, 'Z'), p.box('Glow', -1.8, -32.9, 9.1, 1.8, -32.3, 9.2, 'Z')
        p.decal(4, (2, -30, .03), (3, 0, 0), (0, 2.4, 0))
    return p


def roof(name, kind, style):
    """flat roof of a module; the stairwell comes out in a small house"""
    S, rng = STYLE[style], np.random.default_rng(len(name) * 5)
    p, w = Piece(name), WIDE[kind] / 2
    slab(p, w, kind == 'S', S['cor'])
    wall = S['skin'][0]
    if kind == 'S':
        p.rect('Felt', -7, -5, 7, 26, .05)
        with p.at(0, -4, 0):
            homes.stairs(p, dict(stair=S['cor'].split(':')[1]), False, -1.)
            p.wall('x', -2, .8, -7, 7, 0, 9, [(-5.2, -.8, 0, 7.8)], S['cor'], wall, 'Concrete')
            p.wall('x', -22, 1, -7, 7, -1, 9, [(-2.6, 2.6, 3.2, 7.4)], S['back'], S['cor'], 'Concrete')
            if S['kind'] == 'panel':
                plate(p, -7, 7, -1, 9, [(-2.6, 2.6, 3.2, 7.4)], S['sill'], rng)
            with p.at(0, -22, 3.2):
                window(p, 5.2, 4.2, rng, S['frame'], split=.5, vent=False)
            for s in (-1, 1):
                p.wall('y', s * 7, .8, -22, -2, 0, 9, (), *((wall, S['cor']) if s < 0 else (S['cor'], wall)))
                p.ends(wall, *((-7.4, -2, -7, -1.6) if s < 0 else (7, -2, 7.4, -1.6)), 0, 9, 'xY' if s < 0 else 'XY')
            with p.at(-5.1, -2, 0):
                door(p, 4.2, 7.6, 'Rust:wine', 115, 'Rust:steel')
            block(p, 'Concrete', -8, 8, 9, 9.8, -1.2, -24.2, .15, U(rng), back=True), p.solid(-8, -23, 9, 8, -1.2, 9.8), p.rect('Felt', -7.9, -24.1, 7.9, -1.2, 9.83)
    else:
        p.rect('Felt', -w, -26, w, 26, .05)
        for x in (-9, 9):
            p.box('Brick:white', x - 1.6, 8, 0, x + 1.6, 12, 4.6, 'z', True), p.box('Concrete', x - 2.1, 7.5, 5.2, x + 2.1, 12.5, 5.7)
            for y in (8.3, 11.2):
                p.box('Concrete', x - 1.5, y, 4.6, x + 1.5, y + .5, 5.2, 'zZ')
        for _ in range(4):
            p.decal(int(rng.choice([3, 4, 9])), (rng.uniform(-13, 13), rng.uniform(-20, 5), .08), (3.5, 0, 0), (0, 3.5, 0))
    for r in (0, 1):
        if kind == 'S' and not r:
            continue
        with (back(p) if r else p.at(0, -4, 0)):
            if S['kind'] == 'stone':
                p.wall('x', -22, 1, -w, w, -1, 3.4, (), S['back'], 'Concrete', 'Concrete', top=True), cornice(p, -w, w, OUT, -1, rng, False)
            else:
                p.wall('x', -22, 1, -w, w, -1, 2.6, (), S['back'], 'Concrete')
                if S['kind'] == 'panel':
                    for i in range(int(w // 8) or 1):
                        k = int(w // 8) or 1
                        plate(p, -w + 2 * w * i / k, -w + 2 * w * (i + 1) / k, -1, 2.6, (), 'Panel:grey', rng)
                else:
                    ledge(p, 'Stone' if S['kind'] == 'brick' else 'Concrete', -w, w, [(.3, .4), (.5, .8), (.9, 1.0), (.9, 1.5), (.3, 1.6)], OUT, 0, U(rng), False)
                block(p, 'Concrete', -w, w, 2.6, 3.1, -21.3, -23.6, .1, U(rng), skip='lr', back=True), p.box('Rust:zinc', -w, -23.7, 3.05, w, -21.2, 3.2, 'z')
    return p


def end(name, style, n, side, way=0):
    """end wall over n storeys with a corridor window on each; stands at the end line of a wing, looking to side * x"""
    S, rng = STYLE[style], np.random.default_rng(n * 7 + side)
    p = Piece(name)
    with p.at(0, 0, 0, 90 * side):
        for k in range(n):
            z = k * H
            go = k < way                                     # a passage to the next building instead of a window
            op = [(-3.4, 3.4, z, z + 9.4)] if go else [(-3, 3, z + 3, z + 9.4)]
            for i, (a, b) in enumerate(((-26.5, -4), (-4, 4), (4, 26.5))):
                p.wall('x', .1, 1, a, b, z - 1, z + 11, op if i == 1 else (), S['back'], S['rooms'][k % len(S['rooms'])] if i != 1 else S['cor'], 'Concrete', off=(0, 1))
            if not go:
                with p.at(0, .1, z + 3):
                    window(p, 6, 6.4, rng, S['frame'], str(rng.choice(['', 'boards'])), .5)
            if S['kind'] == 'panel':
                for a, b in ((-27.1, -13.6), (-13.6, 0), (0, 13.6), (13.6, 27.1)):
                    o = [(max(a, op[0][0]), min(b, op[0][1]), *op[0][2:])] if abs(a) < 1 or abs(b) < 1 else ()
                    y, _ = plate(p, a, b, z - 1, z + 11, o, str(rng.choice(S['skin'])), rng, -1.0, back=-.4)
            else:
                if not go:
                    with p.at(0, -.4, z + 3):
                        surround(p, 6, 6.4, 0, rng)
                ledge(p, 'Brick:white' if S['kind'] == 'brick' else 'Concrete', -26.5, 26.5, [(.25, 0), (.3, .5), (.25, 1.)], -.4, z + 10.1, (0, 1))
            shade(p, 0, -1.05 if S['kind'] == 'panel' else -.45, z + 2.6, 3, 1.8)
        z = n * H
        p.wall('x', .1, 1, -26.5, 26.5, z - 1, z + 2.6, (), S['back'], 'Concrete')
        if S['kind'] == 'panel':
            for a, b in ((-27.1, -13.6), (-13.6, 0), (0, 13.6), (13.6, 27.1)):
                plate(p, a, b, z - 1, z + 2.6, (), 'Panel:grey', rng, -1.0, back=-.4)
        for q in (-27, 27):                                  # closed corner strip
            p.box('Concrete' if S['kind'] in ('panel', 'plain') else 'Stone', q - .45, -.95, -GF, q + .45, .7, z + 2.6, 'zZ')
        block(p, 'Concrete', -27.2, 27.2, z + 2.6, z + 3.1, .7, -1.2, .1, U(rng), back=True), p.box('Rust:zinc', -27.2, -1.3, z + 3.05, 27.2, .8, z + 3.2, 'z')
        m = 'Stone' if S['kind'] in ('brick', 'stone') else 'Concrete'
        for i in range(10):
            block(p, m, -27.2 + i * 5.44, -21.76 + i * 5.44, -GF - .3, -.6, .2, -1.3, .1, U(rng))
        ledge(p, m, -27.2, 27.2, [(.95, -.6), (1.15, -.5), (1.15, -.15), (.3, .05)], -.4, 0, U(rng)), p.solid(-26.5, -.4, -GF - 1, 26.5, .6, 0)
        for x in (-15, 13):
            p.decal(1, (x, -1.06 if S['kind'] == 'panel' else -.42, z - 6), (5, 0, 0), (0, 0, 5))
    return p


def wing(site, style, plan, n, x, y, rot, group, joints=(), ends=(1, 1), way=(0, 0), feet=True):
    """place a row of modules; plan like 'RSER', x, y = middle of the row. joints: {index: (side, floors)}, way = floors with a passage at the two ends. Returns the function local -> world and the module middles"""
    a = math.radians(rot)
    T = lambda u, v: (x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v)
    L = sum(WIDE[k] for k in plan)
    u, mids = -L / 2, []
    J = dict(joints)
    key = style.capitalize()
    P = site.P

    def need(name, make):
        if name not in P:
            P[name] = make()
        return name
    for i, k in enumerate(plan):
        c = u + WIDE[k] / 2
        u += WIDE[k]
        mids.append((k, c))
        j, jn = J.get(i, (0, 0))
        px, py = T(c, 0)
        site.put(need('%sFoot%s' % (key, k), lambda: foot('%sFoot%s' % (key, k), k, style, k == 'E')), px, py, GF, rot, group)
        for f in range(n):
            q = 'R' if k == 'E' and f else k
            v = 0 if f == 0 else 1 + (f + i) % 2
            nm = '%s%s%d%s' % (key, q, v, {0: '', 1: 'B', -1: 'F'}[j if f < jn else 0])
            site.put(need(nm, lambda: module(nm, q, style, v, f == 0, j if f < jn else 0)), px, py, GF + H * f, rot, group)
        site.put(need('%sRoof%s' % (key, k if k == 'S' else 'R'), lambda: roof('%sRoof%s' % (key, k if k == 'S' else 'R'), k if k == 'S' else 'R', style)), px, py, GF + H * n, rot, group)
    for s, e, w in zip((-1, 1), ends, way):
        if e:
            nm = '%sEnd%d%s%s' % (key, n, 'L' if s < 0 else 'R', 'W%d' % w if w else '')
            site.put(need(nm, lambda: end(nm, style, n, s, w)), *T(s * L / 2, 0), GF, rot, group)
    c = [T(q, v) for q in (-L / 2, L / 2) for v in (-26, 26)]
    site.foot.append((min(q[0] for q in c), min(q[1] for q in c), max(q[0] for q in c), max(q[1] for q in c)))
    return T, mids


def link(name, style, n, L=24., legs=False):
    """glazed passage between two buildings, L long along y, n storeys, floor of the first at 0"""
    S, rng = STYLE[style], np.random.default_rng(len(name))
    p = Piece(name)
    m = 'Concrete' if S['kind'] in ('panel', 'plain') else 'Stone'
    for k in range(n):
        z = k * H
        p.rect(S['floor'], -4.2, -L / 2, 4.2, L / 2, z + .03), p.rect('Stucco:white', -4.2, -L / 2, 4.2, L / 2, z - 1, -1), p.solid(-5, -L / 2, z - 1, 5, L / 2, z)
        for s in (-1, 1):
            with p.at(0, 0, z, 90 * s):                      # wall facing outwards, u along the passage
                q = int(L // 8)
                op = [(-L / 2 + L * i / q + .7, -L / 2 + L * (i + 1) / q - .7, 3, 9.4) for i in range(q)]
                p.wall('x', -4.5, .8, -L / 2, L / 2, -1, 11, op, S['skin'][0], S['cor'], 'Concrete', off=(0, 1))
                for a, b, c, d in op:
                    with p.at((a + b) / 2, -4.5, c):
                        window(p, b - a, d - c, rng, S['frame'], '', .5)
                for i in range(q + 1):
                    x = min(max(-L / 2 + L * i / q, -L / 2 + .4), L / 2 - .4)
                    block(p, m, x - .4, x + .4, -1, 11, -4.9, -5.6, .1, U(rng), skip='bt')
                ledge(p, m, -L / 2, L / 2, [(.25, 0), (.5, .3), (.5, .9), (.2, 1)], -4.9, 10, U(rng), False)
                shade(p, 0, -4.92, 3, L / 2, 1.8)
        light(p, 0, 0, k == 0)
    z = n * H
    p.rect('Stucco:white', -4.2, -L / 2, 4.2, L / 2, z - 1, -1), p.box('Concrete', -5.4, -L / 2, z - 1, 5.4, L / 2, z + .3, '', True), p.rect('Felt', -5.2, -L / 2, 5.2, L / 2, z + .33)
    for s in (-1, 1):
        with p.at(rot=90 * s):
            block(p, m, -L / 2, L / 2, -GF - .3, -1, -4.2, -5.3, .1, U(rng))
            p.solid(-L / 2, -5, -GF - 1, L / 2, 5, -1) if s > 0 else None
    return p
