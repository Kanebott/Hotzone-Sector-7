"""Depot 7, the lobby: an old factory hall with four gates. build() like a block; export.block(B, 'Depot7', folder='lobby').
Front (spawn) at y = -48, gates in the back wall at y = 48. Gate n leads to the maps of danger level n (src/shared/Config/Gates.luau)."""
import math
import os
import sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arsenal'))
import bay as bay_
import civic, homes, interior, market, mil, rail, under  # noqa: they register their props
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


def bay(v):
    """factory bay without its back wall and without the back row of columns, so every gate is in sight from the door"""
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
    p.col = [c for c in p.col if not (c[1] > 46 and c[5] < 32) and not (c[0] > 10 and c[1] > 14 and c[4] < 18 and c[2] < 20)]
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
    hi = [(x - 7, x + 7, 25, 30) for x in GX]
    p.wall('x', 48, 1.6, -X, X, 0, works.EAVE + .1, OPEN + hi, 'Stucco:cream', 'Brick:white', 'Concrete')
    for x in GX:
        with p.at(x, 48, 25):
            steel_window(p, 14, 5, rng, .8, 2.3)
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
    with p.at(0, -3.2, 2.1):
        text(p, 'Rust:white', 'RELIEF', 1.5, 6.2)
    with p.at(0, -3.2, 1.1):
        text(p, 'Rust:yellow', 'ONE A DAY, FREE', .55, 5)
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


def rifle(p, x, y, z, long=1.):
    """hangs on a wall that faces -y, muzzle up"""
    with p.at(x, y, z):
        p.box('Wood:brown', -.16, -.12, 0, .16, .06, 1.1), p.box('Wood:brown', -.12, -.12, 1.1, .1, .06, 1.7), p.box('Rust:dark', -.13, -.14, 1.6, .13, .08, 2.6)
        p.box('Wood:brown', -.11, -.13, 2.6, .11, .07, 3.4), p.tube('Rust:dark', [(0, -.03, 2.6), (0, -.03, 3.5 + 1.1 * long)], .055, 7), p.box('Rust:dark', .13, -.1, 1.85, .34, .04, 2.35)
        p.box('Rust:dark', -.03, -.1, 3.4 + long, .03, .02, 3.62 + long), p.tube('Rust:steel', [(.1, -.14, 2.4), (.32, -.18, 2.38)], .04, 5)


def counter():
    """trader's counter: plank bar with steel top, goods on it, weapon wall behind, tarpaulin over it. Customers stand at -y"""
    p, rng = Piece('DepotCounter'), np.random.default_rng(9)
    for i in range(18):
        x = -8 + i * .89
        p.box(('Wood', 'Wood:old', 'Wood:brown')[int(rng.integers(3))], x, -1.1 - U(rng, 0, .06), .2, x + .85, -.95, 3.3, 'zY')
    p.box('Rust:dark', -8, -.95, 0, 8, .9, 3.2, 'z'), p.box('Rust:steel', -8.3, -1.4, 3.3, 8.3, 1.2, 3.55), p.box('Rust:yellow', -8.32, -1.42, 3.36, 8.32, -1.39, 3.48, 'Y'), p.solid(-8.3, -1.4, 0, 8.3, 1.2, 3.55, 'Wood')
    for x in (-6.8, -5.6, -4.4):                         # ammunition boxes, one open
        p.box('Rust:olive', x, -.9, 3.55, x + 1.0, .1, 4.25, 'z'), p.box('Rust:dark', x - .03, -.93, 4.12, x + 1.03, .13, 4.2), p.tube('Rust:steel', [(x + .25, -.4, 4.25), (x + .3, -.4, 4.42), (x + .7, -.4, 4.42), (x + .75, -.4, 4.25)], .04, 4, False)
    for i in range(14):                                  # loose rounds
        with p.at(-2.9 + U(rng, 0, 1.2), -.8 + U(rng, 0, .9), 3.6, U(rng, 0, 360), tilt=90):
            p.lathe('Rust:yellow', [(.045, 0), (.045, .26), (.02, .36), (.001, .38)], 6)
    p.box('Paper:sand', -.9, -.8, 3.55, .9, .4, 3.62, 'z'), p.box('Rust:dark', 1.6, -.7, 3.55, 3.0, .5, 3.7, 'z'), p.box('Rust:steel', 1.75, -.55, 3.7, 2.85, .35, 4.5, 'z'), p.box('Rust:dark', 1.9, -.6, 4.05, 2.7, -.55, 4.4, 'Y')          # ledger, till
    for i in range(3):                                   # medicine
        with p.at(4 + i * .55, -.3 - .25 * (i % 2), 3.55):
            p.lathe('Stucco:white', [(.2, 0), (.2, .5), (.1, .6)], 10), p.lathe('Rust:red', [(.12, .58), (.12, .78), (.001, .78)], 10)
    p.box('Stucco:green', 5.8, -.9, 3.55, 7.4, .5, 4.0, 'z'), p.box('Rust:olive', 5.9, -.8, 4.0, 7.3, .4, 4.3, 'z')              # folded vests
    # weapon wall
    p.box('Wood:old', -8, 6.6, 0, 8, 6.9, 10.4, 'z', col=True), p.box('Rust:dark', -8, 6.45, 4.2, 8, 6.6, 4.5), p.box('Rust:dark', -8, 6.45, 7.2, 8, 6.6, 7.4)
    for i in range(7):
        rifle(p, -6.9 + i * 1.15, 6.42, 4.5, (1., .6, 1.2, .8)[i % 4])
    for z in (3.4, 5.6, 7.8):                            # shelves with goods
        p.box('Wood', 1.4, 5.3, z, 7.8, 6.6, z + .18)
        x = 1.6
        while x < 7:
            w, h = U(rng, .6, 1.3), U(rng, .6, 1.6)
            p.box(('Rust:olive', 'Paper:sand', 'Stucco:green', 'Wood', 'Rust:wine')[int(rng.integers(5))], x, 5.5, z + .18, x + w, 6.4, z + .18 + h, 'z')
            x += w + U(rng, .08, .3)
    # posts and tarpaulin
    for x in (-8.2, 8.2):
        for y, z in ((-1.8, 9.2), (6.7, 11)):
            p.tube('Rust:steel', [(x, y, 0), (x, y, z)], .16, 6, False)
    N = 8
    top = lambda i, j: (-8.6 + 17.2 * i / N, -2.6 + 9.7 * j / 4, 9.0 + 2.1 * j / 4 - .5 * math.sin(math.pi * i / N) * math.sin(math.pi * j / 4) - .22 * (i % 2))
    for i in range(N):
        for j in range(4):
            q = [top(i, j), top(i + 1, j), top(i + 1, j + 1), top(i, j + 1)]
            for up in (1, -1):
                p.poly('Stucco:green', [(a, b, c + .03 * up) for a, b, c in q], (0, 0, up))
        a, b = top(i, 0), top(i + 1, 0)
        p.poly('Stucco:green', [a, b, (b[0], b[1] - .1, b[2] - .9), (a[0], a[1] - .1, a[2] - .9)], (0, -1, 0)), p.poly('Stucco:green', [a, b, (b[0], b[1] - .1, b[2] - .9), (a[0], a[1] - .1, a[2] - .9)], (0, 1, 0))
    for x in (-5, 0, 5):                                 # work lights
        p.tube('Rust:dark', [(x, 2.4, 9.6), (x, 2.4, 8.3)], .04, 4, False)
        with p.at(x, 2.4, 8.3):
            p.lathe('Rust:dark', [(.7, -.45), (.2, 0), (.001, .1)], 12), p.lathe('Glow', [(.001, -.55), (.22, -.4), (.18, -.1)], 10)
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
    p.tube('Rust:dark', [(0, 0, 0), (0, 0, 14)], .07, 4), p.lathe('Rust:teal', [(2, -1.2), (1.5, -.5), (.6, 0), (.4, .5), (.001, .6)], 18), p.lathe('Rust:cream', [(.5, -.1), (1.45, -.6), (1.92, -1.18)], 18), p.lathe('Glow', [(.001, -1.6), (.5, -1.4), (.62, -1), (.4, -.3)], 12)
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


ARSENAL_LAMPS = [(*_bay(x, y, 11.1), (1., .82, .58), 1.6, 20) for x in (-9, 0, 9) for y in (-5.2, -13.5)] + [(*_bay(x, -2.6, 10.6), (1., .88, .70), 1.1, 12) for x in (-8, 0, 8)] + [(*_bay(-3., -1.6, 5.4), (1., .62, .30), .9, 7)]


def arsenal(S):
    """the bay where guns are customised, next to the lockers; the bench itself comes from assets/source/arsenal/place.py"""
    S.add(*[f() for f in bay_.PIECES])
    for n, x, y, r in bay_.PUTS:
        S.put(n, *_bay(x, y), bay_.AT[2] + r)
    S.mark('Arsenal', 'Bench', *_bay(0, -5.2, 3.2), 3, 9, 4)
    S.mark('ArsenalGun', 'Grip', *_bay(-.0714, -2.358, 4.307), .2, .2, .2)      # where a gun lies in the stand; it points along -Z


def bench_set(X):
    import place
    place.write(X, _bay(0, 0), bay_.AT[2])


def build():
    S = Site('Depot', 7, whole=('Hall', 'CrateLid', 'Outside'))
    P = S.put
    S.add(*[bay(v) for v in range(2)], *[works.hall_end(s, False) for s in (-1, 1)], shell(), *gates(), *yards(), *crate())
    S.add(person('DepotTrader', 'Stucco:green', 'Stucco:dark', 'Rust:olive', (70, 35)), person('DepotMedic', 'Stucco:white', 'Stucco:white', 'Rust:wine', (55, 55)))
    S.add(generator(), radio(), hang_lamp(), board(), counter())
    for i in range(7):
        P('DepotBay%d' % (i % 2), -72 + 24 * i, 0, g='Hall')
    for s, n in ((-1, 'HallEndL'), (1, 'HallEndR')):
        P(n, s * X, 0, g='Hall')
    P('DepotShell', 0, 0, g='Hall')
    for i, x in enumerate(GX):
        P('DepotGate%d' % (i + 1), x, 48, g='Hall')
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
    O('Helipad', 66, 92), O('Helicopter', 70, 90, 1.6, 115), O('Windsock', 44, 70), O('FarBlock', 130, 250, 0, -15), O('Drums', 47, 57), O('Maple', 112, 140), O('Maple', 30, 175)
    # middle: relief crate, stove, seats
    P('DepotCrate', 0, 4), P('DepotCrateLid', 0, 4, g='CrateLid')
    S.mark('Crate', 'Crate', 0, 4, 3, 9, 6, 6), S.mark('CrateHinge', 'Hinge', 0, 7.1, 5.6, 1, 1, 1)
    S.sign('DepotOdds', [], 8.4, 5, 'Rust:dark', post=1.2)
    P('DepotOdds', 9.6, 3, 0, 12), S.mark('CrateSign', 'Odds', 9.6 + .02, 3 - .1, 3.7, 8, .1, 4.6, 192)
    P('Campfire', -24, -8), P('Sofa', -24, -16, 0, 180), P('Sofa', -32.5, -8, 0, 90), P('Table', -14, -9), P('Chair', -14, -12.5, 0, 180), P('Chair', -10.5, -8, 0, -90)
    P('DepotRadio', -14, -9, S.P['Table'].faces and max(f[0][:, 2].max() for F in S.P['Table'].faces.values() for f in F), 160)
    P('Bench', 24, -14), P('Suitcases', 31, -13), P('Pallets', 34, 8), P('Barrier', 40, 26, 0, 90), P('Barrier', -40, 26, 0, 86), P('Sandbags', 0, 30)
    P('CraneBridge', 60, 0, g='Hall')
    # left: trader and medic
    P('DepotCounter', -70, 14, 0, 90), P('DepotTrader', -73.2, 13, 0, 90)
    P('AmmoBox', -64, 24, 0, 60), P('Crate', -65, 28, 0, 20), P('Crate', -65, 28, 2.6, 35)
    S.sign('DepotSignTrader', ['TRADER'], 11, 2.4, 'Rust:wine', 'Rust:cream', size=1.5), P('DepotSignTrader', -67.5, 14, 9.6, 90)
    S.mark('Trader', 'Trader', -67, 14, 3, 6, 10, 5)
    for i, y in enumerate((-10, -18, -26)):
        P('WardBed', -77, y, 0, 90), S.mark('Beds', 'Bed', -69.5, y + 1, .5, 3, 3, 1, -90)
    P('IVStand', -74, -14), P('MedShelf', -81, -4, 0, 90), P('Screen', -70, -4.4), P('Desk', -70, -33, 0, 180), P('DepotMedic', -70, -36.2, 0, 180)
    S.sign('DepotSignMedic', ['MEDIC'], 10, 2.4, 'Rust:white', 'Rust:red', size=1.5), P('DepotSignMedic', -82.4, -18, 8.6, 90)
    S.mark('Medic', 'Medic', -70, -33, 3, 6, 4, 5)
    # right: lockers, notice board, arsenal; generator at the back wall
    for y in (4, 10.2, 16.4, 22.6):
        P('Lockers', 80.5, y, 0, -90)
    S.sign('DepotSignLockers', ['LOCKERS'], 14, 2.6, 'Rust:teal', 'Rust:white', size=1.6), P('DepotSignLockers', 81.8, 13.5, 8.4, -90)
    S.mark('Lockers', 'Lockers', 78, 13.3, 3, 4, 22, 5)
    P('DepotBoard', 82.4, -7.5, 0, -90), P('DepotGenerator', 44, -42, 0, 0), P('Drums', 54, -44)
    arsenal(S)
    S.sign('DepotSignBoard', ['NOTICES'], 9, 1.8, 'Rust:dark', 'Rust:yellow', size=1.1), P('DepotSignBoard', 82.0, -7.5, 9.6, -90)
    for q in [(-66, 14, 15), (-72, -18, 15), (70, 14, 15), (70, -18, 15), (0, 2, 17), (-24, -10, 16), (24, -12, 16), (-40, 28, 17), (0, 30, 17), (40, 28, 17)]:
        P('DepotLamp', *q, g='Hall')
    for i in range(8):
        S.mark('Spawns', 'Spawn', -14 + (i % 4) * 9.3, -40 + (i // 4) * 6, .5, 3, 3, 1)
    # invisible walls where a gate leads out of the building
    for a, b, y in ((-84, -41, 62), (12, 28, 60), (41, 84, 62)):
        S.mark('Walls', 'Wall', (a + b) / 2, y, 10, b - a, 1, 24)
    for x in (-84, -41, 41, 84):
        S.mark('Walls', 'Wall', x, 55, 10, 1, 13, 24)
    S.mark('Walls', 'Wall', -20, 55.6, 10, 40, 1, 24)
    for k, x, y, z in (('Generator', 44, -42, 2), ('Stove', -24, -8, 2), ('Radio', -14, -9, 3), ('Drip', 20, 66, 5), ('Wind', -60, 66, 8), ('Wind', 60, 66, 8)):
        S.mark('Sound' + k, k, x, y, z, 1, 1, 1)
    return dict(P=S.P, puts=S.puts, marks=S.marks, foot=[], whole=S.whole, site=S, reach=dict(DepotLamp=34, DepotCounter=16, DepotGenerator=7, DepotRadio=6, Campfire=20, DepotMetro=24), tint=dict(DepotMetro=GLOW[1], **{'DepotGate%d' % (i + 1): c for i, c in enumerate(GLOW)}),
                extra=bench_set, lamps=ARSENAL_LAMPS + [(-20, 58, 12, GLOW[1], 2.2, 34), (20, 58, 8, GLOW[2], 2, 30), (20, 88, 8, GLOW[2], 1.6, 34), (60, 53, 12, GLOW[3], 1.6, 26), (-60, 53, 12, GLOW[0], 1.6, 28)],
                lighting=dict(ClockTime=17.35, GeographicLatitude=48., Brightness=2.2, Ambient=(.20, .18, .18), OutdoorAmbient=(.36, .32, .32), ColorShift_Top=(1., .80, .56), EnvironmentDiffuseScale=.55, EnvironmentSpecularScale=1., ExposureCompensation=.15, ShadowSoftness=.2))
