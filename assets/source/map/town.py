"""School, sports, amusement park and market pieces."""
import math
import numpy as np
import props
import interior
import civic
from mb import Piece
from props import prop
from works import beam, steel_window, truss, TAU
from facade import U, block, frame, ledge, shade, window, door

BR = 'Brick:white'


# ---------- class rooms ----------
@prop
def SchoolDesk(p, rng):
    """double desk with a bench, pupils look to -y"""
    p.poly('Wood', [(-2, -1.1, 2.75), (2, -1.1, 2.75), (2, .3, 2.45), (-2, .3, 2.45)], (0, .2, 1)), p.poly('Wood', [(-2, -1.1, 2.6), (2, -1.1, 2.6), (2, .3, 2.3), (-2, .3, 2.3)], (0, -.2, -1)), p.poly('Wood', [(-2, .3, 2.3), (2, .3, 2.3), (2, .3, 2.45), (-2, .3, 2.45)], (0, 1, 0))
    p.box('Wood:brown', -1.9, .9, 1.45, 1.9, 1.8, 1.58), p.box('Wood:brown', -1.9, 1.8, 2.2, 1.9, 1.92, 3.1)
    for x in (-1.8, 1.8):
        p.tube('Rust:teal', [(x, -.9, 2.6), (x, -.9, .1), (x, 1.9, .1), (x, 1.8, 3)], .08, 5), p.tube('Rust:teal', [(x, 1.1, .1), (x, 1.1, 1.45)], .07, 4, False)
        p.poly('Wood:brown', [(x, -1.05, 2.6), (x, .2, 2.35), (x, .2, 1.7), (x, -1.05, 1.7)], (x, 0, 0)), p.poly('Wood:brown', [(x, -1.05, 2.6), (x, .2, 2.35), (x, .2, 1.7), (x, -1.05, 1.7)], (-x, 0, 0))
    p.solid(-2, -1.1, 0, 2, .3, 2.6)


@prop
def DeskDown(p, rng):
    with p.at(0, 0, 1.9, 0, roll=90):
        SchoolDesk.__wrapped__(p, rng) if hasattr(SchoolDesk, '__wrapped__') else SchoolDesk(p, rng)


@prop
def Blackboard(p, rng):
    """hangs at y = 0 looking to -y"""
    p.box('Wood:brown', -4.2, -.18, 3, 4.2, 0, 7.4, 'y'), p.box('Panel:mint', -3.95, -.22, 3.25, 3.95, -.18, 7.15, 'Y'), p.box('Wood:brown', -4, -.5, 2.85, 4, -.1, 3.0)
    for i, (x, z, w) in enumerate(((-2.6, 6.3, 1.1), (-2.4, 5.5, 1.3), (-2.8, 4.7, .9), (1.6, 6.1, 1.5), (1.9, 5.2, 1.1))):
        for k in range(int(w * 5)):
            p.box('Rust:white', x - w + k * .4, -.235, z, x - w + k * .4 + rng.uniform(.14, .3), -.22, z + rng.uniform(.08, .34), 'xXyzZ')
    p.box('Rust:white', 1, -.42, 3, 1.4, -.3, 3.1)


@prop
def LabTable(p, rng):
    p.box('Tiles:grey', -3.6, -1.3, 2.7, 3.6, 1.3, 2.9), p.box('Wood:brown', -3.4, -1.1, 0, -1.8, 1.1, 2.7, 'zZ'), p.box('Wood:brown', 1.8, -1.1, 0, 3.4, 1.1, 2.7, 'zZ')
    p.tube('Rust:steel', [(0, .4, 2.9), (0, .4, 4.2), (0, -.2, 4.4), (0, -.4, 4.1)], .08, 5)
    for x, m, r, h in ((-2.6, 'Tiles:mint', .3, .9), (-1.7, 'Glass', .24, 1.2), (1.4, 'Glass', .34, .8), (2.3, 'Rust:wine', .22, .8), (3, 'Tiles:mint', .2, 1.1)):
        with p.at(x, rng.uniform(-.7, .5), 2.9):
            p.lathe(m, [(r, 0), (r, h * .4), (r * .4, h * .7), (r * .4, h), (0, h)], 9)
    p.solid(-3.6, -1.3, 0, 3.6, 1.3, 2.9)


@prop
def Cot(p, rng):
    """child's bed"""
    for y in (-2.3, 2.3):
        p.tube('Rust:teal', [(-1.2, y, 0), (-1.2, y, 2.6), (1.2, y, 2.6), (1.2, y, 0)], .1, 6)
        for i in range(5):
            p.tube('Rust:teal', [(-.8 + i * .4, y, 1), (-.8 + i * .4, y, 2.6)], .05, 4, False)
    p.box('Sheet', -1.1, -2.2, .9, 1.1, 2.2, 1.4, '', uv=[(.52, .02), (.98, .02), (.98, .46), (.52, .46)]), p.box('Stucco:white', -.8, 1.2, 1.4, .8, 2, 1.7, 'z')
    p.solid(-1.2, -2.3, 0, 1.2, 2.3, 1.6)


@prop
def Toys(p, rng):
    """small table with blocks, ball, a doll left behind"""
    with p.at(0, 0, 0):
        p.lathe('Wood', [(1.5, 1.45), (1.6, 1.5), (1.6, 1.62), (0, 1.62)], 16)
        for a in range(4):
            p.tube('Rust:teal', [(.9 * math.cos(a * 1.57), .9 * math.sin(a * 1.57), 1.5), (1.3 * math.cos(a * 1.57), 1.3 * math.sin(a * 1.57), 0)], .09, 5)
    for i in range(7):
        x, y, m = rng.uniform(-2.8, 2.8), rng.uniform(-2.4, 2.4), ('Panel:red', 'Panel:yellow', 'Rust:teal')[i % 3]
        z = 1.62 if math.hypot(x, y) < 1.2 else 0 if math.hypot(x, y) > 1.8 else None
        if z is not None:
            with p.at(x, y, z, rng.uniform(0, 90)):
                p.box(m, -.25, -.25, 0, .25, .25, .5, 'z')
    with p.at(2.2, -1.4, .55):
        p.lathe('Panel:red', [(.55 * math.sin(math.pi * i / 8), -.55 * math.cos(math.pi * i / 8)) for i in range(9)], 12), p.lathe('Panel:yellow', [(.56, -.08), (.56, .08)], 12)
    with p.at(-.3, .2, 1.62, 40):                            # doll
        p.lathe('Sheet', [(.42, 0), (.2, .75), (0, .8)], 8)
        with p.at(0, 0, 1.02):
            p.lathe('Stucco:cream', [(.24 * math.sin(math.pi * i / 6), -.24 * math.cos(math.pi * i / 6)) for i in range(7)], 9), p.lathe('Wood:brown', [(.26, .02), (.2, .2), (0, .28)], 9)
    p.solid(-1.4, -1.4, 0, 1.4, 1.4, 1.6)


D4 = [('SchoolDesk', x, y, 0) for x in (-4.6, 4.6) for y in (-3.4, 1.2)]
interior.ROOMS.update(
    klass=[[('Blackboard', 0, -10.2, 180)][:0] + [('Blackboard', -7.3, -1, 90)] + [('SchoolDesk', x, y, 90) for x in (-1.2, 2.8) for y in (-6.6, -1.6, 3.4)] + [('Desk', -4.6, -7, 90), ('Bookcase', 6.7, -5, -90)],
           [('Blackboard', 7.3, -1, -90)] + [('SchoolDesk', x, y, -90) for x in (1.2, -2.8) for y in (-6.6, -1.6)] + [('DeskDown', -3, 4, 30), ('Desk', 5, -7.4, -90), ('Files', -6.2, -8.6, 90)]],
    lab=[[('LabTable', -2.8, -6.5, 90), ('LabTable', 2.4, -6.5, 90), ('LabTable', 2.6, 2.2, 90), ('MedShelf', -6.6, 1.5, 90), ('Blackboard', 7.3, -3, -90)]],
    library=[[('Bookcase', x, y, r) for x, y, r in ((-6.6, -7, 90), (-6.6, -2, 90), (-6.6, 3, 90), (6.6, -7, -90), (6.6, -2, -90), (1.2, -5, 90), (-.4, -5, -90))] + [('Table', 3.6, 3, 90), ('Chair', 5.8, 3, -80)]],
    nap=[[('Cot', x, y, r) for x, y, r in ((-5.8, -8, 0), (-2.8, -8, 0), (2.8, -8, 4), (5.8, -8, 0), (-5.8, -2.6, 0), (5.8, -2.6, 0), (2.6, -2.4, 12), (-5.8, 2.8, 0))]],
    play=[[('Toys', -3, -4, 0), ('Toys', 3.6, -6, 120), ('Bookcase', 6.7, 1, -90), ('Carpet', 0, 0, 0)], [('Toys', 3, -3, 40), ('Cot', -5.8, -7, 0), ('Pram', -4, 1, 30), ('Bookcase', -6.7, 5, 90)]])
interior.WANT.update(klass=('Wardrobe', 'Corpse', 'Toolbox', 'Safe'), lab=('MedCabinet', 'Corpse', 'Safe'), library=('Safe', 'Corpse', 'Crate'), nap=('Wardrobe', 'MedCabinet', 'Corpse'), play=('Wardrobe', 'Toolbox', 'MedCabinet'))


# ---------- gym and pool ----------
def bighall(name, w, d, h, skin, inner, floor, style, ways=(), door_x=0, through=False, seed=3, blind=False, plain=False):
    """one-room hall w x d, h high inside; floor at 0 (stands on GF), front -y with entrance, ways = sides (-1, 1) with a passage on the x ends"""
    p, rng = Piece(name), np.random.default_rng(seed)
    W2, D2 = w / 2, d / 2
    n = int(w // 14)
    bays = [(-W2 + w * i / n, -W2 + w * (i + 1) / n) for i in range(n)]
    m = 'Stone' if skin.startswith('Brick') else 'Concrete'
    for rot in (0, 180):
        with p.at(rot=rot):
            ops = []
            for i, (a, b) in enumerate(bays):
                gate = (rot == 0 or through) and a <= door_x < b
                ops.append((door_x - 4, door_x + 4, 0, 8.4) if gate else ((a + b) / 2 - 2.2, (a + b) / 2 + 2.2, 6, 21, 2.2) if plain else (a + 2, b - 2, 5, h - 3))
            ops = [o for o in ops if o[2] == 0 or not blind]
            p.wall('x', -D2 + .5, 1, -W2, W2, -1, h, ops, skin, inner, 'Concrete', off=(0, 1))
            p.ends(skin, -W2, -D2, W2, -D2 + 1, -1, h, 'xX')
            for a, b, c, e, *r in ops:
                if r:                                        # narrow arched window
                    x, z = (a + b) / 2, e - r[0]
                    with p.at(x, -D2 + .5, c):
                        steel_window(p, b - a, z - c, rng, .7, 1.5)
                    p.poly('Glass', [(x - 2.2 * math.cos(math.pi * i / 8), -D2 + .5, z + 2.2 * math.sin(math.pi * i / 8)) for i in range(9)], (0, -1, 0))
                    block(p, m, a - .9, b + .9, c - 1, c, -D2, -D2 - 1, .12, U(rng))
                    for q in (a - .5, b + .5):
                        block(p, m, q - .45, q + .45, c, z, -D2, -D2 - .55, .08, U(rng))
                    p.tube('Stone', [(x + 2.75 * math.cos(math.pi * i / 10), -D2 - .15, z + 2.75 * math.sin(math.pi * i / 10)) for i in range(11)], .5, 6, False)
                elif c:
                    with p.at((a + b) / 2, -D2 + .5, c):
                        steel_window(p, b - a, e - c, rng, .6, 2.6)
                    block(p, m, a - .5, b + .5, c - .8, c, -D2, -D2 - .8, .12, U(rng)), shade(p, (a + b) / 2, -D2 - .03, c - .8, (b - a) / 2, 2.4)
                else:
                    with p.at((a + b) / 2, -D2 + .5, e + 2):
                        pass
                    for x, a_ in ((a, 100), (b, -12)):
                        with p.at(x, -D2 + .2, 0, a_):
                            x0, x1 = (0, 3.9) if x == a else (-3.9, 0)
                            frame(p, 'Rust:steel', x0, 0, x1, 8.2, -.12, .12, .3), p.box('Rust:steel', x0 + .3, -.1, 2.6, x1 - .3, .1, 2.9), p.poly('Glass', [(x0 + .3, 0, 2.9), (x1 - .3, 0, 2.9), (x1 - .3, 0, 7.9), (x0 + .3, 0, 7.9)], (0, -1, 0)), p.box('Wood:brown', x0 + .3, -.06, .3, x1 - .3, .06, 2.6)
            for a, b in bays + [(W2, W2)]:
                block(p, skin if skin.startswith('Brick') else m, max(a - .8, -W2), min(a + .8, W2), -1, h, -D2, -D2 - .8, .08, (0, 1), skip='bt')
            ledge(p, m, -W2 - .6, W2 + .6, [(.3, -.4), (.9, 0), (1.3, .6), (1.3, 1.6), (.2, 1.9)], -D2, h - 1.2, U(rng))
            for a, b in ((-W2, W2),) if rot and not through else ((-W2, door_x - 5), (door_x + 5, W2)):
                k = max(1, round((b - a) / 5))
                for i in range(k):
                    block(p, m, a + (b - a) * i / k, a + (b - a) * (i + 1) / k, -civic.GF - .3, 0, -D2, -D2 - 1, .1, U(rng), skip='b')
    for s in (-1, 1):
        o = [(-3.4, 3.4, 0, 9.4)] if s in ways else []
        p.wall('y', s * (W2 - .5), 1, -D2 + 1, D2 - 1, -1, h, o, *((skin, inner) if s < 0 else (inner, skin)), 'Concrete', off=(0, 1))
        with p.at(s * W2, 0, 0, 90 * s):
            ledge(p, m, -D2 - .6, D2 + .6, [(.3, -.4), (.9, 0), (1.3, .6), (1.3, 1.6), (.2, 1.9)], 0, h - 1.2, U(rng))
            for i in range(4):
                a = -D2 + d * i / 4
                block(p, m, a, a + d / 4, -civic.GF - .3, 0, 0, -.9, .1, U(rng), skip='b') if s not in ways else None
            p.solid(-D2, .1, -civic.GF - 1, D2, 1, 0)
            for q in (-D2 + 6, D2 - 9):
                p.decal(1, (q, -.05, h - 6), (4, 0, 0), (0, 0, 5))
    p.rect('Felt', -W2, -D2, W2, D2, h + .7), p.rect('Stucco:white', -W2 + 1, -D2 + 1, W2 - 1, D2 - 1, h - .3, -1), p.solid(-W2, -D2, h - .3, W2, D2, h + .7)
    for i in range(1, 1 if plain else n):
        truss(p, -W2 + w * i / n, -D2 + 1, D2 - 1, h - 3.4, 2.8, 'Rust:steel', 8)
    p.solid(-W2, -D2, -civic.GF - 1, W2, -D2 + 1, 0), p.solid(-W2, D2 - 1, -civic.GF - 1, W2, D2, 0)
    # steps at the entrance
    for r_ in (0, 180) if through else (0,):
        with p.at(rot=r_):
            for i in range(4):
                ledge(p, m, door_x - 6, door_x + 6, [(6.4 - i * 1.1, -.5), (6.4 - i * 1.1, -.06), (6.3 - i * 1.1, 0)], -D2, -civic.GF + .5 * (i + 1), U(rng))
            p.rect(m, door_x - 6, -D2 - 3, door_x + 6, -D2 + 1, .01), p.solid(door_x - 6, -D2 - 3.2, -civic.GF - 1, door_x + 6, -D2 + 1, 0), p.ramp(door_x - 6, -D2 - 7, -civic.GF, door_x + 6, -D2 - 3.2, 0, '+y')
            block(p, 'Concrete', door_x - 7, door_x + 7, 9.4, 10.2, -D2 + .1, -D2 - 7, .15), p.solid(door_x - 7, -D2 - 7, 9.4, door_x + 7, -D2, 10.2)
    for i in () if plain else (1, n // 2, n - 1):                             # lamps on rods below the trusses
        x = -W2 + w * i / n
        with p.at(x, 0, h - 3.4 - 1.6 - 10.6):
            civic.light(p, 0, 0, i == n // 2)
        for q in (-1.2, 1.2):
            p.tube('Rust:dark', [(x + q, 0, h - 5), (x + q * .2, 0, h - 3.4)], .05, 4, False)
    return p, rng


def gym(ways=(-1,)):
    p, rng = bighall('Gym', 84, 52, 22, BR, 'Stucco:cream', 'Parquet', 'school', ways, 21)
    p.rect('Parquet', -41, -25, 41, 25, .03), p.solid(-42, -26, -1, 42, 26, 0)
    for x0, y0, x1, y1 in ((-36, -20, 36, -19.7), (-36, 19.7, 36, 20), (-36, -20, -35.7, 20), (35.7, -20, 36, 20), (-.15, -20, .15, 20), (-36, -6, -24, -5.7), (-36, 5.7, -24, 6), (-24.3, -6, -24, 6), (24, -6, 36, -5.7), (24, 5.7, 36, 6), (24, -6, 24.3, 6)):
        p.rect('Rust:white', x0, y0, x1, y1, .045)
    for i in range(20):
        a, b = TAU * i / 20, TAU * (i + 1) / 20
        p.poly('Rust:white', [(r * math.cos(t), r * math.sin(t), .045) for r, t in ((6, a), (6.3, a), (6.3, b), (6, b))], (0, 0, 1))
    for s in (-1, 1):                                        # basketball hoops
        p.box('Wood', s * 38 - .15, -3.2, 11, s * 38 + .15, 3.2, 15.4), p.tube('Rust:steel', [(s * 41, -2, 14), (s * 38, -1.6, 13)], .12, 4, False), p.tube('Rust:steel', [(s * 41, 2, 14), (s * 38, 1.6, 13)], .12, 4, False)
        for i in range(12):
            a, b = TAU * i / 12, TAU * (i + 1) / 12
            p.tube('Rust:wine', [(s * 36.6 + math.cos(a), math.sin(a), 11.6), (s * 36.6 + math.cos(b), math.sin(b), 11.6)], .07, 4, False)
            p.tube('Stucco:white', [(s * 36.6 + math.cos(a), math.sin(a), 11.6), (s * 36.6 + .55 * math.cos(a + .3), .55 * math.sin(a + .3), 10.2)], .03, 3, False) if s < 0 or i % 3 else None
    for k in range(5):                                       # wall bars
        x = -32 + k * 7
        for i in range(12):
            p.tube('Wood', [(x, 24.4, 1 + i * .8), (x + 6, 24.4, 1 + i * .8)], .11, 5, False)
        for q in (x, x + 3, x + 6):
            p.box('Wood:brown', q - .12, 24.3, .2, q + .12, 25, 10.4)
    for x, y, r in ((8, 21.5, 0), (-6, -22, 180), (-22, -22, 180)):
        with p.at(x, y, 0, r):                               # long low benches
            p.box('Wood', -5, -.6, 1.3, 5, .6, 1.5), p.box('Wood:brown', -4.2, -.5, 0, -3.8, .5, 1.3), p.box('Wood:brown', 3.8, -.5, 0, 4.2, .5, 1.3), p.solid(-5, -.6, 0, 5, .6, 1.5)
    with p.at(-14, 6, 0, 20):                                # vaulting box
        for i in range(5):
            w = 2.4 - i * .15
            p.box('Wood', -w, -1.1 + i * .06, i * .8, w, 1.1 - i * .06, i * .8 + .74)
        p.box('Wood:brown', -1.8, -.9, 4, 1.8, .9, 4.4, 'z'), p.solid(-2.4, -1.1, 0, 2.4, 1.1, 4.4)
    for x, y, a in ((10, 8, 10), (13, 3, -30)):
        with p.at(x, y, 0, a):
            p.box('Rust:teal', -3.4, -1.7, .03, 3.4, 1.7, .5, 'z')
    for i in range(6):
        p.decal((14, 9, 4)[i % 3], (rng.uniform(-34, 34), rng.uniform(-20, 20), .06), (3.4, 0, 0), (0, 3.4, 0))
    return p


def pool():
    """swimming hall: empty tiled basin, spring boards, clock without hands"""
    p, rng = bighall('SwimmingPool', 98, 60, 24, 'Panel:pale', 'Tiles:grey', 'Tiles:mint', 'hospital', (), -35, seed=9)
    X, Y = 34, 14                                            # basin half sizes, middle at x = 6
    c, F = 8, 'Tiles:grey'
    for a, b, e, f in ((-48, -29, c - X, 29), (c + X, -29, 48, 29), (c - X, -29, c + X, -Y), (c - X, Y, c + X, 29)):
        p.rect(F, a, b, e, f, .03), p.solid(a, b, -1, e, f, 0)
    prof = [(c - X, -2.6), (c - 6, -4.4), (c + 8, -10), (c + X, -10)]
    for (a, z0), (b, z1) in zip(prof, prof[1:]):
        p.poly('Tiles:mint', [(a, -Y, z0), (b, -Y, z1), (b, Y, z1), (a, Y, z0)], (z0 - z1, 0, b - a))
        for s in (-1, 1):
            p.poly('Tiles:mint', [(a, s * Y, z0), (b, s * Y, z1), (b, s * Y, 0), (a, s * Y, 0)], (0, -s, 0))
        for y in (-7, 0, 7):                                 # lane lines
            p.poly('Tiles:dark' if 0 else 'Rust:teal', [(a, y - .4, z0 + .03), (b, y - .4, z1 + .03), (b, y + .4, z1 + .03), (a, y + .4, z0 + .03)], (z0 - z1, 0, b - a))
    p.poly('Tiles:mint', [(c - X, -Y, -2.6), (c - X, Y, -2.6), (c - X, Y, 0), (c - X, -Y, 0)], (1, 0, 0)), p.poly('Tiles:mint', [(c + X, -Y, -10), (c + X, Y, -10), (c + X, Y, 0), (c + X, -Y, 0)], (-1, 0, 0))
    p.ramp(c - 6, -Y, -10, c + 8, Y, -4.4, '-x'), p.ramp(c - X, -Y, -4.4, c - 6, Y, -2.6, '-x')
    p.solid(c - X, -Y, -11, c + X, Y, -10), p.solid(c - X, -Y, -10, c - 6, Y, -4.4)
    for s in (-1, 1):
        p.solid(c - X, *sorted((s * Y, s * (Y + 1)))[:1], -11, c + X, sorted((s * Y, s * (Y + 1)))[1], 0)
    p.solid(c + X, -Y, -11, c + X + 1, Y, 0), p.solid(c - X - 1, -Y, -11, c - X, Y, 0)
    for i in range(3):                                       # wide steps at the shallow end
        p.box('Tiles:grey', c - X, -4, -2.6, c - X + 3 - i, 4, -2.6 + .87 * (i + 1), 'zx')
    p.ramp(c - X, -4, -2.7, c - X + 4, 4, 0, '-x')
    p.box('Tiles:grey', c - X - 1, -Y - 1, 0, c - X, Y + 1, .5, 'z'), p.box('Tiles:grey', c + X, -Y - 1, 0, c + X + 1, Y + 1, .5, 'z')
    for s in (-1, 1):
        p.box('Tiles:grey', c - X, *sorted((s * Y, s * (Y + 1)))[:1], 0, c + X, sorted((s * Y, s * (Y + 1)))[1], .5, 'zxX')
        for x in (c - 20, c + 26):                           # ladders
            for d in (-.8, .8):
                p.tube('Rust:steel', [(x + d, s * (Y + 1.6), .4), (x + d, s * (Y + 1.4), 2.8), (x + d, s * (Y - .4), 2.8), (x + d, s * (Y - .4), -4)], .1, 6, False)
            for i in range(4):
                p.box('Rust:steel', x - .8, s * (Y - .4) - .2, -1 - i, x + .8, s * (Y - .4) + .2, -.9 - i)
    for y, h in ((-7, 3.6), (0, 10.6), (7, 3.6)):            # spring boards
        x = c + X + 2
        p.box('Concrete', x - .8, y - 1.2, 0, x + 2.2, y + 1.2, h, 'z', True), p.box('Rust:cream', x - 9, y - .9, h, x + 2.4, y + .9, h + .22), p.solid(x - 9, y - .9, h - .2, x + 2.4, y + .9, h + .2)
        for s in (-1, 1):
            p.tube('Rust:steel', [(x + 2, y + s * 1.1, h), (x + 2, y + s * 1.1, h + 3), (x - 3, y + s * 1.1, h + 3), (x - 3, y + s * 1.1, h)], .1, 5)
        for i in range(int(h / .9)):
            p.box('Rust:steel', x + 2.2, y - .7, .6 + i * .9, x + 2.6, y + .7, .7 + i * .9)
    with p.at(47.9, 0, 17, 90, tilt=90):                     # the big clock on the end wall
        pass
    with p.at(47.4, 0, 17, -90, tilt=90):
        p.lathe('Rust:white', [(3, 0), (3, .4), (0, .4)], 24), p.lathe('Rust:dark', [(3.2, 0), (3.2, .5), (3, .5), (3, .4)], 24)
        for i in range(12):
            a = TAU * i / 12
            with p.at(0, 0, .42, math.degrees(a)):
                p.box('Rust:dark', 2.1, -.12, 0, 2.7, .12, .03, 'z')
        for a, L in ((20, 1.5), (-115, 2.2)):
            with p.at(0, 0, .46, a):
                p.box('Rust:dark', -.2, -.09, 0, L, .09, .04, 'z')
    for i in range(3):                                       # stands along the back wall
        p.box('Concrete', c - 26, 20 + i * 3, 0, c + 26, 29, 1.6 * (i + 1), 'zY', False), p.poly('Concrete', [(c - 26, 20 + i * 3, 1.6 * i), (c + 26, 20 + i * 3, 1.6 * i), (c + 26, 20 + i * 3, 1.6 * i + 1.6), (c - 26, 20 + i * 3, 1.6 * i + 1.6)], (0, -1, 0)), p.box('Wood', c - 25.6, 20.6 + i * 3, 1.6 * i + 1.6, c + 25.6, 21.8 + i * 3, 1.6 * i + 1.8), p.solid(c - 26, 20 + i * 3, 0, c + 26, 29, 1.6 * (i + 1))
    for x, y in ((-40, 12), (-40, 0)):
        with p.at(x, y, 0):
            p.box('Tiles:grey', -3, -1, 0, 3, 1, 8, 'z', True)
    for i in range(8):
        p.decal((14, 4, 9, 3)[i % 4], (rng.uniform(-40, 40), rng.choice([-22, -18, 18]), .06), (3, 0, 0), (0, 3, 0))
    for i in range(3):
        p.decal((4, 14, 3)[i], (c + 14 + i * 7, rng.uniform(-8, 8), -9.96), (4, 0, 0), (0, 4, 0))
    return p


# ---------- sports ground ----------
@prop
def Stand(p, rng):
    """open stand, 28 long, five rows, looks to -y"""
    for i in range(5):
        p.poly('Concrete', [(-14, i * 2.6, i * 1.3), (14, i * 2.6, i * 1.3), (14, i * 2.6, i * 1.3 + 1.3), (-14, i * 2.6, i * 1.3 + 1.3)], (0, -1, 0)), p.rect('Concrete', -14, i * 2.6, 14, i * 2.6 + 2.6, i * 1.3 + 1.3), p.solid(-14, i * 2.6, 0, 14, 13, i * 1.3 + 1.3)
        for k in range(4):
            if rng.random() < .85:
                p.box('Wood' if k % 2 else 'Wood:old', -13.4 + k * 6.8, i * 2.6 + 1, i * 1.3 + 1.7, -7.4 + k * 6.8, i * 2.6 + 2, i * 1.3 + 1.85)
        for x in (-13, -7.2, -.6, 6.2, 13):
            p.box('Concrete', x - .2, i * 2.6 + 1.1, i * 1.3 + 1.3, x + .2, i * 2.6 + 1.9, i * 1.3 + 1.7, 'zZ')
    p.poly('Concrete', [(-14, 13, 0), (14, 13, 0), (14, 13, 6.5), (-14, 13, 6.5)], (0, 1, 0))
    for s in (-1, 1):
        for i in range(5):
            p.poly('Concrete', [(s * 14, i * 2.6, 0), (s * 14, i * 2.6 + 2.6, 0), (s * 14, i * 2.6 + 2.6, i * 1.3 + 1.3), (s * 14, i * 2.6, i * 1.3 + 1.3)], (s, 0, 0))
    for x in (-13.6, 0, 13.6):
        p.tube('Rust:steel', [(x, 12.8, 6.5), (x, 12.8, 9.8)], .1, 5, False)
    p.tube('Rust:steel', [(-14, 12.8, 9.8), (14, 12.8, 9.8)], .1, 5, False)


@prop
def Goal(p, rng):
    """football goal, opens to -y"""
    for x in (-10, 10):
        p.tube('Rust:white', [(x, 0, 0), (x, 0, 7.6)], .2, 7), p.tube('Rust:steel', [(x, 0, 7.6), (x, 2.4, 7.2), (x, 4, 0)], .1, 5), p.solid(x - .3, -.3, 0, x + .3, .3, 7.6)
    p.tube('Rust:white', [(-10.2, 0, 7.6), (10.2, 0, 7.6)], .2, 7)
    for i in range(11):                                      # torn net
        x = -10 + i * 2
        if i not in (3, 4, 8):
            p.tube('Stucco:white', [(x, 0, 7.5), (x, 2.4, 7.1), (x, 4, .1)], .035, 3, False)
    for z, y in ((7.1, 2.4), (5, 2.9), (3, 3.35), (1.2, 3.8)):
        p.tube('Stucco:white', [(-10, y, z), (-4.2 if z < 6 else 10, y, z)], .035, 3, False), p.tube('Stucco:white', [(-1, y, z), (5, y, z)], .035, 3, False)


@prop
def Hoop(p, rng):
    p.tube('Rust:teal', [(0, 1.5, 0), (0, 1.5, 10.5), (0, -1.2, 11.6)], .28, 8), p.box('Wood', -3, -1.4, 10.4, 3, -1.2, 14.4), p.solid(-.4, 1.1, 0, .4, 1.9, 11)
    for i in range(12):
        a, b = TAU * i / 12, TAU * (i + 1) / 12
        p.tube('Rust:wine', [(math.cos(a), -2.6 + math.sin(a), 11), (math.cos(b), -2.6 + math.sin(b), 11)], .07, 4, False)


# ---------- amusement park ----------
def ferriswheel():
    """26 m wheel with 16 yellow cabins, as in the empty city everyone knows"""
    p, R, z = Piece('FerrisWheel'), 44., 52.
    p.box('Concrete', -30, -9, 0, 30, 9, 1, 'z', True)
    for s in (-1, 1):
        for x in (-22, 22):
            beam(p, 'Rust:white', (x, s * 7, 1), (0, s * 5, z), .8)
            p.box('Rust:steel', x - 2, s * 7 - 1.4, 1, x + 2, s * 7 + 1.4, 1.8, 'z'), p.solid(x - 1.4, s * 7 - 1, 0, x + 1.4, s * 7 + 1, 10)
        beam(p, 'Rust:white', (-13, s * 6.2, 22), (13, s * 6.2, 22), .4), beam(p, 'Rust:white', (-17.5, s * 6.6, 12), (13, s * 6.2, 22), .22), beam(p, 'Rust:white', (17.5, s * 6.6, 12), (-13, s * 6.2, 22), .22)
    with p.at(0, 0, z, tilt=90):
        p.lathe('Rust:steel', [(2.2, -6.4), (2.2, 6.4), (0, 6.4)], 14), p.lathe('Rust:dark', [(3.6, -3.4), (3.6, -2.4), (2.2, -2.4)], 16), p.lathe('Rust:dark', [(3.6, 2.4), (3.6, 3.4), (2.2, 3.4)], 16)
    n = 16
    for i in range(n):
        a, b = TAU * (i + .5) / n, TAU * (i + 1.5) / n
        P = lambda r, t, y: (r * math.cos(t), y, z + r * math.sin(t))
        for s in (-1, 1):
            p.tube('Rust:white', [P(3.4, a, s * 2.9), P(R, a, s * 2.4)], .2, 5, False)
            for r, w in ((R, .3), (R * .8, .2), (R * .42, .15)):
                p.tube('Rust:white', [P(r, a, s * 2.4), P(r, b, s * 2.4)], w, 5, False)
            p.tube('Rust:white', [P(R * .8, a, s * 2.4), P(R, b, s * 2.4)], .1, 4, False), p.tube('Rust:white', [P(R * .8, b, s * 2.4), P(R, a, s * 2.4)], .1, 4, False)
        p.tube('Rust:steel', [P(R, a, -2.8), P(R, a, 2.8)], .2, 6)
        x, _, h = P(R, a, 0)
        with p.at(x, 0, h):                                  # cabin
            p.tube('Rust:steel', [(0, 0, 0), (0, 0, -8.6)], .16, 5, False)
            p.lathe('Rust:yellow', [(3.9, -3.2), (3.2, -2.2), (0, -1.5)], 10), p.lathe('Rust:yellow', [(0, -3.0), (3.8, -3.3)], 10)
            p.lathe('Rust:yellow', [(0, -10.4), (2.6, -10.2), (3.1, -9.4), (3.1, -7.2), (3.25, -7.2), (3.25, -6.9), (2.95, -6.9), (2.95, -9.3), (0, -9.9)], 10)
            for k in range(5):
                t = k * TAU / 5
                p.tube('Rust:yellow', [(3.05 * math.cos(t), 3.05 * math.sin(t), -7), (3.05 * math.cos(t), 3.05 * math.sin(t), -3.2)], .1, 4, False)
    for i in range(3):
        p.box('Concrete', -5, -12 - 0 + i * 1, 0, 5, -9, .33 * (i + 1), 'z')
    p.box('Rust:teal', 8, -8.5, 1, 13, -4.5, 9, 'z', True), p.box('Glass', 8.6, -8.56, 4.6, 12.4, -8.5, 7.6, 'Y'), p.box('Rust:steel', 7.5, -9, 9, 13.5, -4, 9.4)
    for x0, x1 in ((-30, -5), (14, 30)):
        for z0 in (2.6, 4.2):
            p.tube('Rust:steel', [(x0, -8.7, z0), (x1, -8.7, z0)], .1, 5, False)
        for i in range(6):
            x = x0 + (x1 - x0) * i / 5
            p.tube('Rust:steel', [(x, -8.7, 1), (x, -8.7, 4.2)], .1, 5, False)
    return p


def bumpercar(p, m):
    q = [(-2, -2.6), (2, -2.6), (2.5, -1.8), (2.5, 2), (1.9, 2.8), (-1.9, 2.8), (-2.5, 2), (-2.5, -1.8)]
    cx = lambda k: [(x * k, y * k) for x, y in q]
    A, B_, C = cx(1.1), cx(1.0), cx(.86)
    for i in range(8):
        j = (i + 1) % 8
        n = (q[i][0] + q[j][0], q[i][1] + q[j][1], 0)
        p.poly('Rust:dark', [(*A[i], .3), (*A[j], .3), (*A[j], .9), (*A[i], .9)], n), p.poly('Rust:dark', [(*A[i], .9), (*A[j], .9), (*B_[j], 1), (*B_[i], 1)], (*n[:2], 9))
        zi, zj = (2.0 if v[1] < 0 else 2.6 for v in (q[i], q[j]))
        p.poly(m, [(*B_[i], 1), (*B_[j], 1), (*C[j], zj), (*C[i], zi)], (*n[:2], 1)), p.poly(m, [(*C[i], zi), (*C[j], zj), (C[j][0] * .8, C[j][1] * .8, 1), (C[i][0] * .8, C[i][1] * .8, 1)], (-n[0], -n[1], .6))
    p.poly('Rust:dark', [(x * .7, y * .7, .95) for x, y in q], (0, 0, 1)), p.poly(m, [(*C[0], 2.0), (*C[1], 2.0), (*C[2], 2.0), (1.6, -.7, 2.2), (-1.6, -.7, 2.2), (*C[7], 2.0)], (0, 0, 1))
    p.box('Wood:brown', -1.4, .6, 1, 1.4, 1.7, 1.7), p.box('Wood:brown', -1.4, 1.6, 1.5, 1.4, 2, 3)
    with p.at(0, -.6, 2.4, 0, tilt=-55):
        for i in range(10):
            a, b = TAU * i / 10, TAU * (i + 1) / 10
            p.tube('Rust:dark', [(.6 * math.cos(a), .6 * math.sin(a), 0), (.6 * math.cos(b), .6 * math.sin(b), 0)], .08, 4, False)
    p.tube('Rust:steel', [(0, 2.3, 2.4), (0, 2.5, 9.6)], .07, 5, False), p.solid(-2.6, -2.8, 0, 2.6, 2.9, 2.2)


@prop
def BumperCars(p, rng):
    """open pavilion 56 x 36 with seven cars, half of the roof gone"""
    p.box('Concrete', -28, -18, 0, 28, 18, 1, 'z', True), p.rect('Rust:steel', -27, -17, 27, 17, 1.02)
    for s in (-1, 1):
        for a, b, x0 in ((-28, 28, 's'),):
            p.box('Rust:wine', -27.5, s * 17.4 - .3, 1, 27.5 if s > 0 else 12, s * 17.4 + .3, 2.6), p.solid(-27.5, s * 17.4 - .3, 1, 27.5 if s > 0 else 12, s * 17.4 + .3, 2.6)
        p.box('Rust:wine', s * 27.2 - .3, -17, 1, s * 27.2 + .3, 17, 2.6, '', True)
        for x in (-27, -9, 9, 27):
            p.tube('Rust:teal', [(x, s * 17.4, 1), (x, s * 17.4, 12)], .4, 8, False), p.solid(x - .4, s * 17.4 - .4, 1, x + .4, s * 17.4 + .4, 12)
            beam(p, 'Rust:teal', (x, s * 17.4, 12), (x, 0, 16), .3)
        for y, z in ((17.4, 12), (9, 13.9), (0, 16)):
            beam(p, 'Rust:teal', (-28, s * y, z), (28, s * y, z), .2)
    for i in range(8):
        a, b = -28 + i * 7, -21 + i * 7
        for s in (-1, 1):
            if (i + s) % 3 and i < 7:
                p.poly('Rust:zinc', [(a, s * 18.4, 12), (b, s * 18.4, 12), (b, 0, 16.4), (a, 0, 16.4)], (0, s * .24, 1)), p.poly('Rust:zinc', [(a, s * 18.4, 11.9), (b, s * 18.4, 11.9), (b, 0, 16.3), (a, 0, 16.3)], (0, -s * .24, -1))
    for i, (x, y, a) in enumerate(((-20, -9, 20), (-13, 6, 150), (-3, -4, 80), (4, 9, 200), (11, -6, -35), (20, 6, 100), (22, -10, 15))):
        with p.at(x, y, 1, a):
            bumpercar(p, ('Rust:wine', 'Rust:yellow', 'Rust:teal', 'Rust:cream')[i % 4])
    for i in range(3):
        p.box('Concrete', 14, -21 + i, 0, 26, -18, .33 * (i + 1), 'z')
    for i in range(5):
        p.decal((4, 14, 9)[i % 3], (rng.uniform(-24, 24), rng.uniform(-14, 14), 1.05), (3, 0, 0), (0, 3, 0))


@prop
def SwingBoats(p, rng):
    """two swing boats in one frame"""
    for x in (-9, 0, 9):
        for s in (-1, 1):
            beam(p, 'Rust:teal', (x, s * 6, 0), (x, 0, 15), .35), p.solid(x - .5, s * 6 - .8, 0, x + .5, s * 6 + .8, 5)
    beam(p, 'Rust:teal', (-9.5, 0, 15), (9.5, 0, 15), .4)
    for x, a, m in ((-4.5, 14, 'Rust:wine'), (4.5, -4, 'Rust:yellow')):
        with p.at(x, 0, 15, tilt=a):
            for sx in (-1.6, 1.6):
                for s in (-1, 1):
                    p.tube('Rust:steel', [(sx, 0, 0), (sx, s * 3.6, -11)], .09, 4, False)
            Q = [(-5, -9.6), (-4.4, -11.4), (-2.4, -12.8), (0, -13.2), (2.4, -12.8), (4.4, -11.4), (5, -9.6)]
            for (c, d), (e, f) in zip(Q, Q[1:]):
                for g in (-1, 1):
                    p.poly(m, [(-1.6, c, d), (1.6, c, d), (1.6, e, f), (-1.6, e, f)], (0, (d - f) * -g if 0 else g * (f - d) * -1, -g * abs(e - c)) if g > 0 else (0, d - f, e - c))
                    p.poly(m, [(g * 1.6, c, d), (g * 1.6, e, f), (g * 1.6, e, -10), (g * 1.6, c, -10)], (g, 0, 0)), p.poly(m, [(g * 1.55, c, d), (g * 1.55, e, f), (g * 1.55, e, -10), (g * 1.55, c, -10)], (-g, 0, 0))
            for y in (-2.6, 2.6):
                p.box('Wood', -1.5, y - .6, -11.2, 1.5, y + .6, -11)


@prop
def TicketBooth(p, rng):
    for s, r in ((0, 0), (1, 90), (2, 180), (3, 270)):
        with p.at(rot=r):
            p.wall('x', -3.8, .4, -4, 4, 0, 9, [(-2.4, 2.4, 3.4, 7)] if s == 0 else [(-1.8, 1.8, 0, 7.6)] if s == 2 else [], 'Rust:yellow', 'Stucco:white', 'Wood:white')
    p.box('Wood', -3, -5, 3.2, 3, -3.6, 3.4), p.box('Rust:wine', -5, -5.2, 9, 5, 5, 10), p.box('Rust:zinc', -5.2, -5.4, 10, 5.2, 5.2, 10.2), p.rect('Wood:old', -3.6, -3.6, 3.6, 3.6, .1), p.solid(-3.6, -3.6, -.5, 3.6, 3.6, .1), p.solid(-5, -5.2, 9, 5, 5, 10)
    with p.at(1.8, 3.8, 0, 65):
        p.box('Rust:wine', -3.5, -.1, .1, 0, .1, 7.5)
