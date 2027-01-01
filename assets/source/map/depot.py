"""Depot 7, the lobby: an old factory hall with four gates. build() like a block; export.block(B, 'Depot7', folder='lobby').
Front (spawn) at y = -48, gates in the back wall at y = 48. Gate n leads to the maps of danger level n (src/shared/Config/Gates.luau)."""
import importlib.util
import math
import os
import sys
import numpy as np
sys.path += [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('arsenal', 'post')]
import bay as bay_
import bunker
import hub
import civic, event, homes, interior, market, mil, rail, under  # noqa: they register their props
import layout as layout_
import post as post_
import props
import works
from block_north import text
from blockkit import Site
from mb import Piece
from works import corrugated, steel_window

X, Y = 84., 48.
GX = (-60, -20, 20, 60)
OPEN = [(-68, -52, 0, 15.5), (-32, -8, 0, 15), (13.2, 26.8, 0, 12.5, 6), (50, 70, 0, 15.5)]      # arch rise as 5th number
MAIN = ('Rust:yellow', 'Rust:teal', 'Rust:green', 'Rust:red')
GLOW = ((1., .74, .40), (.62, .92, 1.), (.62, 1., .55), (1., .22, .14))
U = lambda r, a, b: float(r.uniform(a, b))


def old_bay(v):
    """factory bay under the bunker ceiling, windows behind steel shutters, without its back wall and without the back row of columns, so every gate is in sight from the door"""
    p = works.hall_bay(v)
    p.name = 'DepotBay%d' % v
    for m in list(p.faces):
        F = []
        for f in p.faces[m]:
            lo, hi = f[0].min(0), f[0].max(0)
            wall = lo[1] > 46.3 and hi[2] < 31.5
            post = 10.4 < lo[0] and hi[0] < 13.6 and 14 < lo[1] and hi[1] < 18 and lo[2] < 20
            if not wall and not post:
                F.append(f)
        p.faces[m] = F
        if not F:
            del p.faces[m]
    bunker.strip(p)
    with p.at(0, -47, 6):
        bunker.shutter(p, 17, 17, np.random.default_rng(80 + v))
    p.col = [c for c in p.col if c[2] < 32 and not (c[1] > 46 and c[5] < 32) and not (c[0] > 10 and c[1] > 14 and c[4] < 18 and c[2] < 20)]
    return p


def chevrons(p, a, b, y, z0, z1, n):
    """hazard stripes on a beam that faces the hall"""
    w, k = (b - a) / n, z1 - z0
    for i in range(n):
        x = a + i * w
        q = [(x, y, z0), (x + w / 2, y, z0), (min(x + w / 2 + k, b), y, z1), (min(x + k, b), y, z1)]
        p.poly('Rust:dark', q, (0, -1, 0))


def lamp(p, x, y, z, m):
    """caged signal lamp"""
    with p.at(x, y, z):
        p.lathe(m, [(.75, -.2), (.75, .25), (.55, .4)], 12), p.lathe('Glow', [(.42, .35), (.45, 1.0), (.28, 1.35), (.001, 1.45)], 10)
        for t in range(4):
            a = t * math.pi / 2
            p.tube('Rust:steel', [(.6 * math.cos(a), .6 * math.sin(a), .3), (.62 * math.cos(a), .62 * math.sin(a), 1.2), (.05 * math.cos(a), .05 * math.sin(a), 1.7)], .05, 4, False)


def shell():
    p, rng = Piece('DepotShell'), np.random.default_rng(3)
    p.wall('x', 48, 1.6, -X, X, 0, works.EAVE + .1, OPEN, 'Stucco:cream', 'Brick:white', 'Concrete')
    p.rect('Concrete', -X, -Y, X, 49, 0), p.solid(-X, -Y, -2, X, 49, 0)
    p.rect('Tiles:sand', -20, -24, 20, 14, .03)
    for a, b, c, d in ((-20.6, 20.6, -24.6, -24), (-20.6, 20.6, 14, 14.6), (-20.6, -20, -24, 14), (20, 20.6, -24, 14)):
        p.rect('Stone', a, c, b, d, .04)
    # painted lower wall, pilasters and pipes between the gates
    for a, b in ((-84, -70.6), (-49.4, -34.6), (-5.4, 10.6), (29.4, 47.4), (72.6, 84)):
        p.box('Stucco:green', a, 46.95, 0, b, 47.2, 7.5, 'zY'), p.box('Rust:dark', a, 46.85, 7.5, b, 47.2, 7.8, 'Y')
        m = (a + b) / 2
        p.box('Brick:white', m - 1.1, 46.3, 0, m + 1.1, 47.2, 30, 'zZY'), p.box('Stone', m - 1.5, 46.0, 0, m + 1.5, 47.2, 1.8, 'zY')
        p.box('Stone', m - 1.5, 46.0, 29.4, m + 1.5, 47.2, 30.6, 'Y')
        for q in (-3, 3):
            if a < m + q < b:
                p.tube('Rust:steel', [(m + q, 46.6, 8), (m + q, 46.6, 31)], .22, 6, False)
        p.decal(int(rng.integers(16)), (m + 3.4, 46.93, 3.4), (2.2, 0, 0), (0, 0, 2.2))
    for z in (23.4, 24.1):
        p.tube('Rust:steel', [(-X + 1, 46.5, z), (X - 1, 46.5, z)], .26, 6, False)
    for i, x in enumerate(range(-72, 73, 18)):           # stains, cracks and litter
        p.decal((9, 14, 3, 4)[i % 4], (x + 5, -14 + (i * 7) % 23, .06), (4, 0, 0), (0, 4, 0))
    for x0, x1, y in ((-46, -28, 20), (28, 46, 20)):      # walkways
        for k in range(int(x1 - x0) // 3):
            p.rect('Rust:yellow', x0 + 3 * k, y, x0 + 3 * k + 1.8, y + .5, .05)
    return p


def gates():
    out = []
    for i, ((a, b, _, d, *r), m) in enumerate(zip(OPEN, MAIN)):
        p, x = Piece('DepotGate%d' % (i + 1)), GX[i]
        a, b = a - x, b - x
        if r:                                            # ring of the sewer hatch
            A = [(7.9 * math.cos(t), -1.3, 6.5 + 7.2 * math.sin(t)) for t in np.linspace(0, math.pi, 21)]
            p.tube(m, [(7.9, -1.3, 0)] + A + [(-7.9, -1.3, 0)], 1.0, 10), p.tube('Rust:steel', [(7.0, -1.2, 0)] + [(q[0] * .885, -1.2, 6.5 + (q[2] - 6.5) * .885) for q in A] + [(-7.0, -1.2, 0)], .28, 6, False)
            for q in A[::2]:
                p.box('Rust:steel', q[0] - .22, -2.45, q[2] - .22, q[0] + .22, -2.15, q[2] + .22, 'Y')
            for s in (-1, 1):
                p.solid(s * 7.9 - 1, -2.3, 0, s * 7.9 + 1, 0, 7)
            # the open hatch: a thick round steel door on two hinges
            with p.at(9.1, -2.2, 7, -48):
                with p.at(6.6, 0, 0, 0, tilt=90):
                    p.lathe('Rust:green', [(.001, .55), (5.4, .55), (5.7, .3), (6.4, .3), (6.4, -.5), (.001, -.5)], 28)
                    p.lathe('Rust:steel', [(1.3, .55), (1.3, .95), (.001, 1.05)], 12)
                    for t in range(8):
                        q = t * math.pi / 4
                        p.tube('Rust:steel', [(1.2 * math.cos(q), 1.2 * math.sin(q), .75), (5.9 * math.cos(q), 5.9 * math.sin(q), .75)], .16, 5)
                    W = [(2.6 * math.cos(t), 2.6 * math.sin(t), 1.5) for t in np.linspace(0, 2 * math.pi, 19)]
                    p.tube('Rust:yellow', W, .17, 6, False)
                    for t in range(3):
                        q = t * math.pi / 3
                        p.tube('Rust:yellow', [(-2.6 * math.cos(q), -2.6 * math.sin(q), 1.5), (2.6 * math.cos(q), 2.6 * math.sin(q), 1.5)], .13, 5, False)
                p.solid(0, -.8, -7, 13, .8, 7)
        else:
            for s, u in ((-1, a), (1, b)):
                lo, hi = (u - 1.5, u) if s < 0 else (u, u + 1.5)
                p.box(m, lo, -1.5, 0, hi, -.8, d + 1.5, 'z', col=True), p.box('Rust:steel', lo - .1, -1.65, 0, hi + .1, -.8, .5, 'z')
                for z in range(2, int(d), 3):
                    p.box('Rust:steel', (lo + hi) / 2 - .16, -1.62, z, (lo + hi) / 2 + .16, -1.5, z + .32, 'Y')
                p.box('Concrete', lo - 1.2 * (s < 0) - .1, -3.4, 0, hi + 1.2 * (s > 0) + .1, -1.7, 3, 'z', col=True)       # bollard blocks
                p.box('Rust:yellow', lo - 1.2 * (s < 0) - .12, -3.42, 1.6, hi + 1.2 * (s > 0) + .12, -1.68, 2.3, 'zZ')
            p.box(m, a, -1.5, d, b, -.8, d + 1.5, '')
            chevrons(p, a + .2, b - .2, -1.53, d + .15, d + 1.35, int((b - a) // 1.8))
        if i == 0:                                       # rolled up shutter and its drum
            p.box('Rust:dark', a, -2.8, d - 1.5, b, -.9, d - .1, '')
            with p.at(0, .3, 0):
                corrugated(p, 'Rust:white', a + .1, b - .1, d - 3.4, 0, d - .6, .14, .7)
        if i == 1:                                       # clock and turnstiles
            for x0 in (-6, 0, 6):
                p.box('Rust:teal', x0 - .5, -4.4, 0, x0 + .5, -1.4, 3.3, 'z', col=True), p.box('Rust:steel', x0 - .55, -4.45, 3.3, x0 + .55, -1.35, 3.5)
                for t in range(3):
                    q = math.radians(30 + 120 * t)
                    p.tube('Rust:steel', [(x0 + .5, -2.9, 2.6), (x0 + 2.4, -2.9 + .4 * math.cos(q), 2.6 + .9 * math.sin(q))], .1, 5)
            with p.at(0, -1.7, d - 1.7, 0, tilt=90):
                p.lathe('Rust:dark', [(.001, -.3), (1.5, -.3), (1.5, .3), (1.25, .35)], 20), p.lathe('Glow', [(1.25, .28), (.001, .28)], 20)
            for q, k in ((.4, .75), (2.4, 1.0)):
                p.tube('Rust:dark', [(0, -2.05, d - 1.7), (k * math.sin(q), -2.05, d - 1.7 + k * math.cos(q))], .06, 4, False)
        if i == 3:                                       # sliding leaves pushed aside
            for s in (-1, 1):
                x0, x1 = (a - 6.6, a - 1.7) if s < 0 else (b + 1.7, b + 6.6)
                with p.at(0, -1.1, 0):
                    corrugated(p, 'Rust:red', x0, x1, 0, .5, d - .3, .16, .8)
                p.solid(x0, -1.5, 0, x1, -.7, d)
            p.box('Rust:steel', a - 7.5, -1.9, d + 1.6, b + 7.5, -1.2, d + 2.1)
        for s, u in ((-1, a), (1, b)):
            lamp(p, u + s * (.75 if not r else 1.9), -1.9, (d + 1.5) if not r else 14.6, 'Rust:dark')
        # sign board: the game writes on it (Markers/Signs)
        w, z = 9.6, 18.2
        with p.at(0, -3.4):                              # in front of the crane rail, which would hide it
            p.box('Rust:dark', -w, -2.2, z, w, -1.7, z + 5.2), p.box(m, -w - .35, -2.35, z - .35, w + .35, -1.6, z, ''), p.box(m, -w - .35, -2.35, z + 5.2, w + .35, -1.6, z + 5.55, '')
            p.box(m, -w - .35, -2.35, z, -w, -1.6, z + 5.2, 'zZ'), p.box(m, w, -2.35, z, w + .35, -1.6, z + 5.2, 'zZ')
            for s in (-6, 6):
                p.tube('Rust:steel', [(s, -1.7, z + 5.2), (s, 1.2, z + 5.2)], .12, 5, False)
                p.tube('Rust:steel', [(s, -2, z + 5.4), (s, -3.6, z + 6.4), (s, -4, z + 6.1)], .1, 5, False), p.box('Rust:dark', s - .8, -4.3, z + 5.8, s + .8, -3.6, z + 6.15)
        # pad on the floor
        for x0, x1, y0, y1 in ((-8.4, 8.4, -15.2, -14.5), (-8.4, 8.4, -3.9, -3.5), (-8.4, -7.7, -14.5, -3.9), (7.7, 8.4, -14.5, -3.9)):
            p.rect(m, x0, y0, x1, y1, .05)
        for q in range(3):                               # arrows towards the gate
            for s in (-1, 1):
                p.poly(m, [(0, -11.4 + q * 2.2, .055), (s * 2.2, -13 + q * 2.2, .055), (s * 2.2, -12.2 + q * 2.2, .055), (0, -10.6 + q * 2.2, .055)], (0, 0, 1))
        out.append(p)
    return out


def yards():
    g = Piece('DepotYard')
    g.rect('Asphalt', -84, 48.8, -40.5, 170, -.02), g.rect('Ground', -260, 48.8, -84, 400, -.05), g.rect('Ground', -84, 170, 260, 400, -.05)
    g.rect('Concrete', 41, 48.8, 130, 170, -.02), g.rect('Ground', 130, 48.8, 260, 170, -.05)
    g.solid(-84, 48.8, -2, -40.5, 72, 0), g.solid(41, 48.8, -2, 84, 72, 0)
    t = Piece('DepotMetro')
    t.rect('Tiles:sand', -40, 48.8, 0, 55, .02), t.rect('Rust:yellow', -40, 53.4, 0, 54, .05), t.box('Stone', -40, 55, -4.5, 0, 55.4, 0), t.solid(-40, 48.8, -2, 0, 55.4, 0)
    t.rect('Concrete', -40, 55, 0, 67, -4.5), t.wall('x', 67, 1, -40, 0, -4.5, 16, (), 'Tiles:mint', col=False), t.rect('Stucco:cream', -40, 48.8, 0, 67, 16, -1)
    for x in (-40, 0):
        t.wall('y', x, 1, 48.8, 67, -4.5, 16, (), 'Tiles:grey')
    for x in range(-36, 0, 8):
        t.box('Rust:cream', x - .25, 49, 15.4, x + .25, 66.4, 16, 'Z')
    for x in (-32, -20, -8):
        t.box('Rust:dark', x - 3, 51.3, 14.2, x + 3, 52.1, 14.5), t.box('Glow', x - 2.8, 51.4, 13.95, x + 2.8, 52.0, 14.2, 'Z')
        for u in (-2.2, 2.2):
            t.tube('Rust:steel', [(x + u, 51.7, 14.4), (x + u, 51.7, 16)], .08, 6, False)
    for z0, z1 in ((6.2, 6.9), (11, 11.5)):
        t.box('Rust:teal', -39.5, 66.3, z0, -.5, 66.5, z1, 'Y')
    e = Piece('DepotTunnelEnd')
    e.wall('x', 131, 1, 8, 32, -4, 16, (), 'Stucco:dark'), e.solid(8, 48.8, -2, 32, 62, 0)
    return [g, t, e]


def crate():
    """Relief Crate: steel body with a real inside; the lid is a piece of its own because the game opens it"""
    p, q = Piece('DepotCrate'), Piece('DepotCrateLid')
    m = 'Rust:olive'
    for x0, x1, y0, y1 in ((-4.5, 4.5, -3, -2.75), (-4.5, 4.5, 2.75, 3), (-4.5, -4.25, -2.75, 2.75), (4.25, 4.5, -2.75, 2.75)):
        p.box(m, x0, y0, .7, x1, y1, 5.6, 'zZ')
    p.rect('Rust:dark', -4.3, -2.8, 4.3, 2.8, .95), p.solid(-4.6, -3.1, 0, 4.6, 3.1, 5.6, m)
    for x0, x1, y0, y1 in ((-4.6, 4.6, -3.1, -2.7), (-4.6, 4.6, 2.7, 3.1), (-4.6, -4.2, -2.7, 2.7), (4.2, 4.6, -2.7, 2.7)):
        p.box('Rust:steel', x0, y0, 5.35, x1, y1, 5.62, '')
    for x in (-4.62, -1.7, 1.3, 4.22):                    # ribs
        p.box('Rust:dark', x, -3.16, .7, x + .4, -2.98, 5.4), p.box('Rust:dark', x, 2.98, .7, x + .4, 3.16, 5.4)
    for s in (-1, 1):                                    # corner castings, rope handles, lashing eyes
        for y in (-1, 1):
            for z in (.7, 4.9):
                p.box('Rust:steel', s * 4.62 - .42 * (s > 0), y * 3.18 - .42 * (y > 0), z, s * 4.62 + .42 * (s < 0), y * 3.18 + .42 * (y < 0), z + .7)
        p.tube('Wood:old', [(s * 4.6, -1.3, 3.6), (s * 5.0, -1.1, 3.0), (s * 5.05, 0, 2.7), (s * 5.0, 1.1, 3.0), (s * 4.6, 1.3, 3.6)], .16, 6)
        for y in (-1.3, 1.3):
            p.box('Rust:steel', s * 4.62 - .12, y - .3, 3.4, s * 4.62 + .12, y + .3, 4)
    p.box('Rust:yellow', -4.55, -3.05, 4.35, 4.55, -2.99, 4.75, 'Y'), p.box('Rust:yellow', -4.55, 2.99, 4.35, 4.55, 3.05, 4.75, 'y')
    for x in (-3.6, 0, 3.6):
        p.box('Wood', x - .5, -3.1, 0, x + .5, 3.1, .7)
    p.box(m, -3.6, -3.19, .95, 3.6, -2.99, 3.85, 'Y')       # the plate under the lettering
    with p.at(0, -3.2, 2.1):
        text(p, 'Steel:white', 'RELIEF', 1.5, 6.2, res=6)
    with p.at(0, -3.2, 1.1):
        text(p, 'Steel:yellow', 'ONE A DAY, FREE', .55, 5, res=4)
    rng = np.random.default_rng(12)
    for i in range(12):                                  # supplies inside
        with p.at(-3.3 + 2.2 * (i % 4), -1.7 + 1.7 * (i // 4), .95, U(rng, -14, 14)):
            h = U(rng, 2.2, 3.7)
            p.box(('Paper:sand', 'Wood', 'Rust:white', 'Stucco:green')[i * 7 % 4], -.95, -.7, 0, .95, .7, h, 'z')
            p.box('Rust:dark', -.97, -.12, 0, .97, .12, h + .02, 'z')
    # lid, closed position; hinge line at y = 3.1, z = 5.62
    q.box(m, -4.7, -3.2, 5.62, 4.7, 3.2, 6.1), q.box(m, -4.4, -2.9, 6.1, 4.4, 2.9, 6.28, 'z')
    q.solid(-4.7, -3.2, 5.62, 4.7, 3.2, 6.28, m)
    for x in (-4.0, -1.35, 1.0, 3.6):
        q.box('Rust:dark', x, -3.26, 5.6, x + .4, 3.26, 6.38)
    for x in (-2.6, 2.2):
        q.box('Rust:steel', x, -3.42, 4.9, x + .5, -3.2, 6.0), q.box('Rust:steel', x - .1, 3.0, 5.5, x + .6, 3.35, 6.2)
    with q.at(0, 0, 6.3, 0, tilt=-90):
        with q.at(0, 0, -1):
            text(q, 'Rust:white', 'D7', 2, 3)
    return [p, q]


STASH = (81.6, 13.3, -90)                                  # x, y, rotation in the hall
STASH_LAMPS = [(78.4, 13.3 + d, 7.9, (1., .80, .52), 1.5, 13) for d in (-7.6, 0, 7.6)]
STASH_HINGE = (0, -1.05, 4.15)                             # of the chest lid, in the stash's frame; it has room to open 55 degrees


def rifle(p, x, y, z, k, wood):
    """a long gun standing on its stock against the rack"""
    b = 'Wood:brown' if wood else 'Rust:dark'
    with p.at(x, y, z, 0, tilt=-5):
        p.box(b, -.13, -.32, 0, .13, .3, .5 * k), p.box(b, -.12, -.2, .5 * k, .12, .24, 1.35 * k), p.box('Rust:dark', -.15, -.3, 1.35 * k, .15, .2, 2.5 * k)
        p.box(b, -.13, -.22, 2.5 * k, .13, .16, 3.4 * k), p.tube('Rust:dark', [(0, -.05, 3.4 * k), (0, -.05, 4.7 * k)], .07, 6)
        p.box('Rust:dark', -.09, -.85, 1.75 * k, .09, -.3, 2.05 * k), p.box('Rust:dark', -.08, -.62, 1.05 * k, .08, -.2, 1.3 * k)
        if not wood:
            p.tube('Rust:steel', [(0, .32, 1.7 * k), (0, .32, 2.5 * k)], .11, 7)


def backpack(p, x, y, z, m, k=1.):
    with p.at(x, y, z, 0, k=k):
        p.box(m, -.8, -.75, 0, .8, 0, 2.1), p.box(m, -.62, -1.1, .15, .62, -.75, 1.1), p.box(m, -.86, -.82, 1.75, .86, .02, 2.25)
        p.tube('Rust:olive' if m != 'Rust:olive' else 'Paper:sand', [(-1., -.4, 2.52), (1., -.4, 2.52)], .3, 9)
        for s in (-.45, .45):
            p.box('Rust:dark', s - .07, -.86, .1, s + .07, -.75, 2.3), p.box('Rust:steel', s - .1, -1.14, .8, s + .1, -1.08, 1.0)


def stash():
    """the players' stash: a lit steel bay with a gun rack, a big chest and full shelves. Faces -y, back at y = 0, 22 wide.
    The chest lid is a piece of its own, closed, because the game can open it"""
    p, q, rng = Piece('DepotStash'), Piece('DepotStashLid'), np.random.default_rng(21)
    W, D, H = 11., 4.2, 9.0
    # shell
    p.poly('Rust:olive', [(-W, -.1, 0), (W, -.1, 0), (W, -.1, H), (-W, -.1, H)], (0, -1, 0)), p.box('Rust:dark', -W, -D, 0, W, -.1, .22, 'z')
    for x in np.arange(-10.2, 10.3, 1.7):                    # ribs of the back wall
        p.box('Rust:olive', x - .1, -.26, .22, x + .1, -.1, H, 'zY')
    for x in (-W, -4.3, 4.3, W):                             # posts
        p.box('Rust:dark', x - .28, -D, 0, x + .28, -D + .56, H, 'z'), p.box('Rust:dark', x - .2, -.6, 0, x + .2, -.1, H, 'zY')
        p.box('Rust:yellow', x - .32, -D - .05, .22, x + .32, -D + .6, 1.3), p.box('Rust:steel', x - .42, -D - .14, 0, x + .42, -D + .7, .22, 'z')
        for z in (3.2, 5.4, 7.6):
            p.box('Rust:steel', x - .09, -D - .06, z, x + .09, -D, z + .18, 'Y')
    for x in (-W, -4.3, 4.3, W):                             # wire mesh between the bays
        for y in np.arange(-3.4, -.6, .4):
            p.tube('Rust:steel', [(x, y, .25), (x, y, H)], .035, 3, False)
        for z in np.arange(1., H, .8):
            p.tube('Rust:steel', [(x, -3.7, z), (x, -.5, z)], .035, 3, False)
    # roof and lit sign
    p.box('Rust:dark', -W - .3, -D - .1, H, W + .3, 0, H + .3, 'Y'), p.box('Rust:olive', -W - .3, -D - .45, H + .1, W + .3, -D - .1, H + 2.5)
    p.box('Rust:yellow', -W - .4, -D - .55, H - .05, W + .4, -D - .05, H + .15), p.box('Rust:yellow', -W - .4, -D - .55, H + 2.45, W + .4, -D - .05, H + 2.65)
    for s in (-1, 1):
        p.box('Rust:yellow', s * 7.7 - 3.3, -D - .46, H + .35, s * 7.7 + 3.3, -D - .44, H + 2.25, 'Y')
        chevrons(p, s * 7.7 - 3.1, s * 7.7 + 3.1, -D - .47, H + .45, H + 2.15, 5)
    p.box('Rust:dark', -4.3, -D - .6, H + .3, 4.3, -D - .45, H + 2.3, 'Y')
    with p.at(0, -D - .66, H + .62):
        text(p, 'Glow', 'STASH', 1.35, 7)
    for x in (-7.65, 0, 7.65):                               # strip lights under the roof
        p.box('Rust:steel', x - 2.4, -3.5, H - .3, x + 2.4, -2.9, H), p.box('Glow', x - 2.2, -3.4, H - .38, x + 2.2, -3.0, H - .3, 'Z')
    # left: guns over drawers
    p.box('Rust:olive', -10.6, -3.1, .22, -4.7, -.3, 2.6, 'z'), p.box('Rust:steel', -10.7, -3.2, 2.6, -4.6, -.3, 2.78)
    for i in range(3):
        for j in range(2):
            x, z = -10.45 + i * 1.95, .4 + j * 1.1
            p.box('Rust:dark', x, -3.18, z, x + 1.75, -3.1, z + .95, 'Y'), p.box('Rust:steel', x + .5, -3.32, z + .55, x + 1.25, -3.18, z + .7)
            p.box('Rust:yellow', x + .1, -3.2, z + .72, x + .4, -3.18, z + .86, 'Y')
    p.box('Wood:brown', -10.5, -1.0, 6.0, -4.8, -.5, 6.25)
    for i, (k, w) in enumerate(((1.12, 1), (.86, 0), (1.0, 0), (.92, 1), (1.12, 0), (.8, 0))):
        rifle(p, -10.05 + i * .96, -1.35, 2.78, k, w)
    # right: shelves
    for z in (.22, 2.6, 4.9, 7.0):
        if z > 1:
            p.box('Rust:steel', 4.6, -3.0, z - .14, 10.7, -.3, z)
        x = 4.85
        while x < 9.4:
            w, h, n = U(rng, 1., 1.6), U(rng, 1., 1.55), int(rng.integers(5))
            with p.at(x + w / 2, -1.7, z, U(rng, -5, 5)):
                if n == 0:                                   # jerrycan
                    p.box('Rust:red', -w / 2, -.45, 0, w / 2, .45, 1.45, 'z'), p.tube('Rust:dark', [(-.3, 0, 1.45), (-.3, 0, 1.68), (.3, 0, 1.68), (.3, 0, 1.45)], .06, 5, False)
                    p.box('Rust:dark', -w * .3, -.48, .3, w * .3, -.45, .4, 'Y'), p.box('Rust:dark', -w * .3, -.48, .95, w * .3, -.45, 1.05, 'Y')
                elif n == 1:                                 # medical case
                    p.box('Rust:white', -w / 2, -.7, 0, w / 2, .7, h, 'z'), p.box('Rust:red', -.1, -.73, h * .5 - .34, .1, -.7, h * .5 + .34, 'Y'), p.box('Rust:red', -.34, -.73, h * .5 - .1, .34, -.7, h * .5 + .1, 'Y')
                elif n == 2:                                 # ammunition tin
                    p.box('Rust:olive', -w / 2, -.7, 0, w / 2, .7, h, 'z'), p.box('Rust:dark', -w / 2 - .04, -.74, h - .22, w / 2 + .04, .74, h), p.box('Rust:yellow', -w * .3, -.72, h * .35, w * .3, -.7, h * .52, 'Y')
                    p.tube('Rust:steel', [(-.3, 0, h), (-.3, 0, h + .18), (.3, 0, h + .18), (.3, 0, h)], .04, 4, False)
                elif n == 3:                                 # wooden box
                    p.box('Wood', -w / 2, -.8, 0, w / 2, .8, h, 'z')
                    for e in (-w / 2 + .08, w / 2 - .24):
                        p.box('Wood:brown', e, -.86, 0, e + .16, -.8, h, 'zY')
                else:                                        # tins
                    for a in (-.32, .32):
                        with p.at(a, -.2, 0):
                            p.lathe(('Rust:steel', 'Rust:yellow')[a > 0], [(.28, 0), (.28, .8), (.001, .8)], 10)
            x += w + U(rng, .12, .3)
    # middle: what hangs on the wall, and the chest
    p.box('Wood:brown', -3.8, -.5, 7.75, 3.8, -.26, 8.1)
    for x in (-2.5, 0, 2.5):
        p.tube('Rust:steel', [(x, -.5, 7.9), (x, -.95, 7.85), (x, -1.0, 8.05)], .06, 5)
    backpack(p, -2.5, -.5, 6.05, 'Paper:sand', .8), backpack(p, 2.5, -.5, 6.05, 'Rust:olive', .8)
    with p.at(0, -.95, 7.2):                                # gas mask on its strap
        p.lathe('Rust:dark', [(.62, -.55), (.7, 0), (.5, .5), (.001, .66)], 14)
        for s in (-1, 1):
            with p.at(s * .27, -.55, .08, 0, tilt=90):
                p.lathe('Rust:steel', [(.24, 0), (.24, .16), (.18, .18)], 12), p.lathe('Glow', [(.18, .13), (.001, .13)], 12)
        with p.at(0, -.55, -.38, 0, tilt=90):
            p.lathe('Rust:olive', [(.27, 0), (.27, .42), (.001, .44)], 12)
        p.tube('Rust:dark', [(-.45, .1, .4), (0, 0, .8), (.45, .1, .4)], .05, 5, False)
    a, b, y0, y1, z0, z1 = -3.4, 3.4, -3.75, -1.05, .85, 4.05
    for x in (-2.8, 0, 2.8):
        p.box('Wood', x - .4, y0 - .1, .22, x + .4, y1 + .1, z0, 'z')
    for x, X_, y, Y_ in ((a, b, y0, y0 + .15), (a, b, y1 - .15, y1), (a, a + .15, y0 + .15, y1 - .15), (b - .15, b, y0 + .15, y1 - .15)):
        p.box('Rust:olive', x, y, z0, X_, Y_, z1, 'Z'), p.box('Rust:steel', x - .06 * (x == a), y - .06 * (y == y0), z1 - .2, X_ + .06 * (X_ == b), Y_ + .06 * (Y_ == y1), z1)
    p.rect('Rust:dark', a + .1, y0 + .1, b - .1, y1 - .1, z1 - 1.3), p.rect('Rust:olive', a, y0, b, y1, z0, -1)
    for x in (a, b):                                         # corners and handles
        s = -1 if x < 0 else 1
        for y in (y0, y1):
            p.box('Rust:steel', x - .5 * (s > 0) - .07 * (s < 0), y - .4 * (y == y1) - .07 * (y == y0), z0, x + .5 * (s < 0) + .07 * (s > 0), y + .4 * (y == y0) + .07 * (y == y1), z0 + .6)
        p.tube('Rust:steel', [(x, -2.9, 2.9), (x + s * .3, -2.8, 2.6), (x + s * .3, -2.0, 2.6), (x, -1.9, 2.9)], .08, 6)
    for x in (-2.35, 2.35):
        p.box('Rust:dark', x - .16, y0 - .08, z0, x + .16, y0, z1 - .2, 'Y')
    p.box('Rust:yellow', a + .6, y0 - .03, 1.2, b - .6, y0, 1.36, 'Y')
    with p.at(0, y0 - .04, 1.75):
        text(p, 'Rust:yellow', 'SECTOR 7', .85, 4)
    for i, (m, w, h) in enumerate((('Rust:olive', 1.1, .8), ('Rust:white', 1.2, .9), ('Paper:sand', 1.2, .75), ('Rust:dark', 1., .95), ('Wood', 1.05, .85))):
        with p.at(-2.6 + i * 1.3, -2.4 + .25 * (-1) ** i, z1 - 1.3, U(rng, -9, 9)):       # what lies in it
            p.box(m, -w / 2, -.8, 0, w / 2, .8, h, 'z'), p.box('Rust:yellow' if i % 2 == 0 else 'Rust:red', -.12, -.82, 0, .12, .82, h + .03, 'z')
    # lid, closed
    q.box('Rust:olive', a - .1, y0 - .1, z1, b + .1, y1 + .02, z1 + .55), q.box('Rust:olive', a + .15, y0 + .15, z1 + .55, b - .15, y1 - .2, z1 + .75, 'z')
    q.box('Rust:steel', a - .15, y0 - .15, z1 + .02, b + .15, y1 + .03, z1 + .17)
    for x in (-2.35, 2.35):
        q.box('Rust:dark', x - .2, y0 - .14, z1 + .04, x + .2, y1 + .03, z1 + .82), q.box('Rust:steel', x - .22, y0 - .26, z1 - .5, x + .22, y0 - .1, z1 + .3)
        q.box('Rust:yellow', x - .1, y0 - .3, z1 - .4, x + .1, y0 - .26, z1 - .05, 'Y')
    with q.at(0, (y0 + y1) / 2, z1 + .77, 0, tilt=-90):
        with q.at(0, 0, -.55):
            text(q, 'Rust:yellow', '7', 1.1, 2)
    p.solid(-W - .3, -.5, 0, W + .3, 0, H + 2.6, 'Rust:dark'), p.solid(a, y0, 0, b, 0, z1 + .7, 'Rust:olive'), p.solid(-10.7, -3.2, 0, -4.6, 0, H, 'Rust:olive'), p.solid(4.6, -3.1, 0, 10.7, 0, H, 'Rust:steel')
    for x in (-W, -4.3, 4.3, W):
        p.solid(x - .3, -D, 0, x + .3, 0, H, 'Rust:dark')
    return [p, q]


def person(name, coat, hood, pack, pose):
    """a survivor in a long coat, hood up and gas mask on; stands on z = 0 and looks to -y. pose: angle of both forearms"""
    p = Piece(name)
    for s in (-1, 1):
        with p.at(s * .42, 0, 0):
            p.box('Rust:dark', -.3, -.62, 0, .3, .34, .3, 'z'), p.lathe('Rust:dark', [(.34, .28), (.3, .9), (.36, 1.0)], 10), p.lathe('Stucco:dark', [(.3, .95), (.33, 1.7), (.38, 2.4)], 10)
    p.lathe(coat, [(.98, 1.05), (.9, 1.9), (.74, 2.75), (.78, 3.4), (.86, 3.85), (.7, 4.12), (.3, 4.3)], 16)
    p.lathe('Rust:dark', [(.79, 2.62), (.81, 2.66), (.80, 2.88), (.77, 2.92)], 16)       # belt
    p.box('Rust:steel', -.18, -.86, 2.62, .18, -.76, 2.92, 'Y')
    for x in (-.52, .5):                                  # pouches
        p.box(pack, x - .22, -.98, 2.2, x + .22, -.7, 2.62), p.box(pack, x - .25, -1.0, 2.5, x + .25, -.7, 2.68)
    p.poly('Rust:dark', [(-.05, -.93, 1.1), (.05, -.93, 1.1), (.05, -.80, 2.6), (-.05, -.80, 2.6)], (0, -1, 0))
    for s, bend in zip((-1, 1), pose):
        el = (s * 1.08, -.12, 2.85)
        b = math.radians(bend)
        ha = (s * (1.08 - .3 * math.sin(b)), -.12 - 1.05 * math.sin(b), 2.85 - 1.05 * math.cos(b))
        p.tube(coat, [(s * .66, .02, 3.88), (s * .92, -.02, 3.6), el, tuple(np.array(el) * .15 + np.array(ha) * .85)], [.34, .33, .27, .25], 10)
        p.tube('Rust:dark', [tuple(np.array(el) * .2 + np.array(ha) * .8), ha, tuple(np.array(ha) + (np.array(ha) - np.array(el)) * .26)], [.25, .2, .13], 8)
    # hood, mask
    p.tube(hood, [(0, .1, 4.15), (0, .16, 4.55), (0, .16, 5.0), (0, .1, 5.32), (0, .02, 5.5)], [.62, .60, .56, .38, .1], 14)
    p.tube(hood, [(0, -.34, 4.38), (-.38, -.36, 4.55), (-.44, -.36, 4.95), (-.22, -.34, 5.28), (0, -.32, 5.34), (.22, -.34, 5.28), (.44, -.36, 4.95), (.38, -.36, 4.55), (0, -.34, 4.38)], .11, 7, False)
    p.tube('Rust:dark', [(0, -.2, 4.8), (0, -.47, 4.78), (0, -.56, 4.76)], [.42, .38, .2], 12)
    for s in (-1, 1):
        with p.at(s * .19, -.5, 4.93, 0, tilt=90):
            p.lathe('Rust:steel', [(.17, -.02), (.17, .09), (.125, .1)], 12), p.lathe('Glass', [(.13, .08), (.001, .11)], 12)
    with p.at(.12, -.55, 4.6, 0, tilt=105):
        p.lathe('Rust:steel', [(.17, 0), (.17, .1), (.21, .12), (.21, .42), (.001, .44)], 12)
    p.box(pack, -.62, .62, 2.9, .62, 1.2, 4.1), p.box(pack, -.5, 1.2, 3.0, .5, 1.4, 3.6)
    for s in (-1, 1):
        p.tube('Rust:dark', [(s * .42, .7, 4.05), (s * .42, .1, 4.28), (s * .44, -.62, 3.8), (s * .5, -.74, 3.1)], .07, 5, False)
    p.solid(-.9, -.8, 0, .9, 1.2, 5.4)
    return p


def generator():
    p = Piece('DepotGenerator')
    p.box('Rust:dark', -4, -1.9, 0, 4, 1.9, .5, 'z'), p.box('Rust:yellow', -3.8, -1.7, .5, .6, 1.7, 3.6, 'z'), p.box('Rust:yellow', -3.9, -1.8, 3.6, .7, 1.8, 3.8), p.solid(-4, -1.9, 0, 4, 1.9, 3.8)
    for i in range(8):
        p.box('Rust:dark', -3.4 + i * .42, -1.76, 1.1, -3.2 + i * .42, -1.7, 3.1, 'Y')
    p.box('Rust:steel', .6, -1.2, .5, 2.2, 1.2, 3.2, 'z')
    with p.at(2.2, 0, 1.9, 0, roll=90):
        p.lathe('Rust:dark', [(1.3, 0), (1.3, 1.3), (1.0, 1.5), (.001, 1.5)], 18)
    p.tube('Rust:steel', [(-3, 1, 3.7), (-3, 1, 7), (-3, 1.4, 8), (-3, 5, 9.4)], .3, 8), p.box('Rust:dark', -.7, -1.78, 1.6, .4, -1.68, 3.0, 'Y')
    for i in range(3):
        p.box('Glow' if i == 1 else 'Rust:steel', -.55 + i * .32, -1.84, 2.5, -.35 + i * .32, -1.76, 2.7, 'Y')
    p.tube('Rust:dark', [(3.6, -1, .6), (5, -2, .12), (8, -2.4, .12), (11, -1, .12)], .14, 5)
    return p


def radio():
    p = Piece('DepotRadio')
    p.box('Wood', -1, -.45, 0, 1, .45, 1.2), p.box('Paper:sand', -.9, -.5, .15, .3, -.44, 1.05, 'Y'), p.box('Glow', .42, -.5, .75, .9, -.44, 1.0, 'Y')
    for z in (.2, .48):
        with p.at(.66, -.45, z + .08, 0, tilt=90):
            p.lathe('Rust:dark', [(.12, 0), (.12, .14), (.001, .15)], 10)
    p.tube('Rust:steel', [(-.8, .2, 1.2), (-1.5, .2, 3)], .03, 4)
    return p


def hang_lamp():
    p = Piece('DepotLamp')
    p.tube('Rust:dark', [(0, 0, 0), (0, 0, 18.6)], .07, 4), p.lathe('Rust:teal', [(2, -1.2), (1.5, -.5), (.6, 0), (.4, .5), (.001, .6)], 18), p.lathe('Rust:cream', [(.5, -.1), (1.45, -.6), (1.92, -1.18)], 18), p.lathe('Glow', [(.001, -1.6), (.5, -1.4), (.62, -1), (.4, -.3)], 12)
    return p


def shutters(side):
    """steel plates over the windows of an end wall; the wall itself is shared with the factory map"""
    p, rng = Piece('DepotShutters%s' % ('L' if side < 0 else 'R')), np.random.default_rng(90 + side)
    with p.at(0, 0, 0, 90 * side):
        for a, b in ((-37, -26), (-21.5, -10.5), (-5.5, 5.5), (10.5, 21.5), (26, 37)):
            with p.at((a + b) / 2, 0, 7):
                bunker.shutter(p, b - a, 15, rng)
    return p


def board():
    p, rng = Piece('DepotBoard'), np.random.default_rng(5)
    p.box('Wood', -6.2, -.3, 3, 6.2, .3, 9.4), p.box('Wood:old', -5.8, -.36, 3.4, 5.8, -.3, 9.0, 'Y')
    for i in range(16):
        with p.at(-5 + (i % 6) * 2 + U(rng, -.2, .2), -.4, 4 + (i // 6) * 1.75 + U(rng, -.2, .2), 0, roll=U(rng, -7, 7)):
            w, h = U(rng, .55, .85), U(rng, .6, .8)
            p.box(('Paper:lemon', 'Stucco:cream', 'Paper:mint', 'Stucco:white')[i % 4], -w, -.02, -h, w, .02, h, 'Y')
            for k in range(3):
                p.box('Rust:dark', -w * .7, -.035, h * (.45 - .4 * k), w * (.7 - .3 * (k == 2)), -.02, h * (.45 - .4 * k) + .07, 'Y')
            p.box('Rust:red', -.07, -.09, h * .82, .07, -.02, h * .82 + .14, 'Y')
    return p


def _bay(x, y, z=0.):
    """from the frame of the arsenal bay into the hall"""
    a = math.radians(bay_.AT[2])
    return bay_.AT[0] + math.cos(a) * x - math.sin(a) * y, bay_.AT[1] + math.sin(a) * x + math.cos(a) * y, z + .24


ARSENAL_LAMPS = [(*_bay(x, y, 11.1), (1., .82, .58), 1.6, 20) for x in (-9, 0, 9) for y in (-5.2, -13.5)] + [(*_bay(x, -2.6, 10.6), (1., .88, .70), 1.1, 12) for x in (-8, 0, 8)] + [(*_bay(-3., -1.6, 5.4), (1., .62, .30), .9, 7), (*_bay(-1.5, -12., 6.2), (1., .80, .58), 1.2, 9)]


def arsenal(S):
    """the bay where guns are customised, next to the lockers; the bench itself comes from assets/source/arsenal/place.py"""
    S.add(*[f() for f in bay_.PIECES])
    for n, x, y, r in bay_.PUTS:
        S.put(n, *_bay(x, y), bay_.AT[2] + r)
    S.mark('Arsenal', 'Bench', *_bay(0, -12.6, 3.2), 3, 9, 4)                     # the table in the middle: guns are customised there
    S.mark('ArsenalGun', 'Grip', *_bay(0, -12.6, bay_.TOP), .2, .2, .2)          # middle of its mat; a gun lies there with the muzzle to -Z, +X is the far edge


def _post(x, y, z=0.):
    """from the frame of the trading post into the hall"""
    a = math.radians(post_.AT[2])
    return post_.AT[0] + math.cos(a) * x - math.sin(a) * y, post_.AT[1] + math.sin(a) * x + math.cos(a) * y, z + .24


WARM, COOL = (1., .62, .30), (.76, .90, 1.)
POST_LAMPS = [(*_post(*q[:3]), *q[3:]) for q in ((-7.3, -11.6, 10.2, (1., .76, .50), 1.6, 19), (-7.4, -3., 10.6, WARM, 1., 15), (-13., -7.6, 5.2, (1., .52, .20), .8, 7), (6.6, -11.6, 10.2, (1., .90, .76), 1.6, 19), (4., -3., 10.6, COOL, .8, 13), (10.8, -3., 10.6, COOL, .8, 13), (-7.3, -18.6, 10.4, WARM, .9, 15), (7.3, -18.6, 10.4, WARM, .9, 15))]
POST_DARK = ('DepotStash', 'PostShell', 'PostBulbs', 'PostSignSell', 'PostSignBuy')      # they shine, POST_LAMPS light the place


def smaller(source, k):
    """a piece of the map at another size"""
    q, p = props.ALL['WoodCrate' if source == 'Crate' else source](), Piece('Post%s%d' % (source, round(k * 100)))
    p.faces = {m: [(P * k, U, N) for P, U, N in F] for m, F in q.faces.items()}
    p.col = [(*(v * k for v in c[:6]), *c[6:]) for c in q.col]
    return p


def trading_post(S):
    """Magpie buys what players carry, Anvil sells equipment; the two, their goods and the guns come from assets/source/post/place.py"""
    S.add(*[f() for f in post_.PIECES])
    for n, x, y, z, r in post_.PUTS:
        S.put(n, *_post(x, y, z - .24), post_.AT[2] + r)
    for n, x, y, z, r, k in layout_.PROPS + [('Drums', -17.2, -17.5, 0, 0, .9), ('Sandbags', 18.4, -18.6, 0, 0, .7)]:
        p = smaller(n, k)
        if p.name not in S.P:
            S.add(p)
        S.put(p.name, *_post(x, y, z - .24), post_.AT[2] + r)
    for n, x in (('Sell', -7.3), ('Buy', 7.3)):
        S.mark(n, 'Counter', *_post(x, -10.6, 3.2), 2, 10, 4)
        for k, q in zip(('Eye', 'Aim'), layout_.VIEWS[n]):
            S.mark(n + 'View', k, *_post(q[0], q[1], q[2] - .24), .2, .2, .2)


def _from(folder):
    """place.py of a folder; two of them have that name"""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', folder, 'place.py')
    s = importlib.util.spec_from_file_location(folder + '_place', f)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def furnish(X):
    _from('arsenal').write(X, _bay(0, 0), bay_.AT[2])
    _from('post').write(X)


def build():
    S = Site('Depot', 7, whole=('Hall', 'CrateLid', 'StashLid', 'Outside'))
    P = S.put
    S.add(*[f() for f in hub.ALL], *yards(), *crate(), *stash())
    S.add(person('DepotMedic', 'Stucco:white', 'Stucco:white', 'Rust:wine', (55, 55)))
    H = lambda *a: P(*a, g='Hall')
    for i in range(7):
        x = -72 + 24 * i
        H('HubBay%d' % (i % 2), x, 0), H('HubRoof%d' % (i % 2), x, 0)
        if i < 6:
            H('HubColumn%d' % (i + 1), x + 12, -16)
    H('HubEndL', -X, 0), H('HubEndR', X, 0), H('HubBack', 0, 0), H('HubFloor', 0, 0), H('HubPatch', 0, 0)
    for x in (-48, 0, 24):
        H('HubRadiator', x, -47)
    H('HubHose', 8.4, hub.WALL)
    for x in (-36, 12, 60):
        H('HubExtinguisher', x, -16.88)
    for i, x in enumerate(GX):
        H('HubGate%d' % (i + 1), x, 48)
        S.mark('Gates', str(i + 1), x, 38.8, .5, 15.4, 10.6, 1)
        S.mark('Signs', str(i + 1), x, 42.3, 20.8, 18.8, .1, 5, 180)
    for n in ('DepotYard', 'DepotMetro', 'DepotTunnelEnd'):
        P(n, 0, 0, g='Outside')
    O = lambda *a: P(*a, g='Outside')
    # behind the gates
    O('ArmyTruck', -60, 71, 0, 180), O('Barrier', -76, 88, 0, 20), O('Barrier', -48, 98, 0, -10), O('Maple', -84, 125), O('Fir', -46, 150), O('Maple', -58, 165), O('FarBlock', -90, 260, 0, 10), O('LeafPile', -56, 53, .02)
    O('MetroCar', -20, 60.4)
    for y in (63, 91, 119):
        O('SewerTunnel', 20, y, 19, 90)
    O('Helipad', 66, 92), O('Helicopter', 70, 90, .6, 115), O('Windsock', 44, 70), O('FarBlock', 130, 250, 0, -15), O('Drums', 47, 57), O('Maple', 112, 140), O('Maple', 30, 175)
    # middle: relief crate, stove, seats
    P('DepotCrate', 0, 4), P('DepotCrateLid', 0, 4, g='CrateLid')
    S.mark('Crate', 'Crate', 0, 4, 3, 9, 6, 6), S.mark('CrateHinge', 'Hinge', 0, 7.1, 5.6, 1, 1, 1)
    P('HubOdds', 9.6, 3, 0, 12), S.mark('CrateSign', 'Odds', 9.6 + .02, 3 - .1, 3.7, 8, .1, 4.6, 192)
    event.invite_board(S)
    # the wall behind the campfire: the event
    event.place(S)
    P('HubFire', -24, -8), P('HubSofa', -24, -16, 0, 180), P('HubSofa', -32.5, -8, 0, 90), P('HubTable', -14, -9), P('HubChair', -14, -12.5, 0, 176), P('HubChair', -10.3, -8.4, 0, -94)
    P('HubRadio', -13.8, -8.9, 2.95, -62)
    P('HubBench', 24, -14), P('Suitcases', 31, -13), P('HubPallets', 34, 8), P('HubBarrier', 40, 26, 0, 90), P('HubBarrier', -40, 26, 0, 86), P('Sandbags', 0, 30)
    H('HubCrane', 48, 0)
    # left: trading post and medic
    trading_post(S)
    for i, y in enumerate((-10, -18, -26)):
        P('WardBed', -77, y, 0, 90), S.mark('Beds', 'Bed', -69.5, y + 1, .5, 3, 3, 1, -90)
    P('IVStand', -74, -14), P('MedShelf', -81, -4, 0, 90), P('Screen', -70, -4.4), P('Desk', -70, -33, 0, 180), P('DepotMedic', -70, -36.2, 0, 180)
    P('HubSignMedic', -82.25, -18, 8.6, 90)
    S.mark('Medic', 'Medic', -70, -33, 3, 6, 4, 5)
    # right: stash, notice board, arsenal; generator at the back wall
    x, y, r = STASH
    P('DepotStash', x, y, 0, r), P('DepotStashLid', x, y, 0, r, g='StashLid')
    S.mark('StashHinge', 'Hinge', x + STASH_HINGE[1], y, STASH_HINGE[2], 1, 1, 1, r)
    S.mark('Lockers', 'Lockers', 78, 13.3, 3, 4, 22, 5)
    P('HubBoard', 82.1, -7.5, 0, -90), P('HubGenerator', 41.3, -42), P('HubDrums', 53, -44)
    arsenal(S)
    for n, x, y, z in (('15', -70, 14, 15), ('15', -70, -18, 15), ('15', 70, 14, 15), ('15', 70, -18, 15), ('17', 0, 2, 17), ('15', -24, -10, 15), ('15', 24, -12, 15), ('17', -48, 28, 17), ('17', 0, 30, 17), ('17b', 40, 28, 17)):
        H('HubLamp' + n, x, y, z)
    for i in range(8):
        S.mark('Spawns', 'Spawn', -2 + (i % 4) * 8.4, -40 + (i // 4) * 6, .5, 3, 3, 1)
    # invisible walls where a gate leads out of the building
    for a, b, y in ((-84, -41, 62), (12, 28, 60), (41, 84, 62)):
        S.mark('Walls', 'Wall', (a + b) / 2, y, 10, b - a, 1, 24)
    for x in (-84, -41, 41, 84):
        S.mark('Walls', 'Wall', x, 55, 10, 1, 13, 24)
    S.mark('Walls', 'Wall', -20, 55.6, 10, 40, 1, 24)
    for k, x, y, z in (('Generator', 44, -42, 2), ('Stove', -24, -8, 2), ('Radio', -14, -9, 3), ('Drip', 20, 66, 5), ('Wind', -60, 66, 8), ('Wind', 60, 66, 8)):
        S.mark('Sound' + k, k, x, y, z, 1, 1, 1)
    return dict(P=S.P, puts=S.puts, marks=S.marks, foot=[], whole=S.whole, site=S, unlit={'HubGate%d' % i: lambda c: c[1] < 4 or c[1] > 22 and abs(c[0]) > 2 for i in (1, 2, 3, 4)},
                reach=dict(HubTable=8, HubRoof0=26, HubRoof1=26, HubLamp15=34, HubLamp17=34, HubLamp17b=34, HubGenerator=7, HubRadio=6, HubInvite=6, HubFire=20, DepotMetro=24), tint=dict(DepotMetro=GLOW[1], **{'HubGate%d' % (i + 1): c for i, c in enumerate(GLOW)}),
                extra=furnish, dark=POST_DARK + ('DepotSignal',), lamps=STASH_LAMPS + ARSENAL_LAMPS + POST_LAMPS + event.LAMPS + [(-20, 58, 12, GLOW[1], 2.2, 34), (20, 58, 8, GLOW[2], 2, 30), (20, 88, 8, GLOW[2], 1.6, 34), (60, 53, 12, GLOW[3], 1.6, 26), (-60, 53, 12, GLOW[0], 1.6, 28)],
                lighting=dict(ClockTime=17.35, GeographicLatitude=48., Brightness=2.2, Ambient=(.20, .18, .18), OutdoorAmbient=(.36, .32, .32), ColorShift_Top=(1., .80, .56), EnvironmentDiffuseScale=.55, EnvironmentSpecularScale=1., ExposureCompensation=.15, ShadowSoftness=.2))
