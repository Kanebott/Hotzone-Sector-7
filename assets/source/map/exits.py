"""Ways out that can be seen: the metro entrance of the sewers map and the signs and shafts of every underground exit.
References: glazed metro pavilions of the 1970s with a thick flat roof and a free-standing red M; lit extraction boards and shafts of extraction shooters."""
import math
import numpy as np
from mb import Piece
from props import prop
import block_north as north
from works import steel_window
from under import F, TOP, K, ST, rail
from facade import block

EX, WH = 'Rust:exit', 'Rust:white'
# the stairs of the metro hall in the station's own coordinates: top and bottom step, half width, hole in the vault, hole in the street
XT, XB, W, VAULT, STREET = -20., 12., 6., (-12.5, 4.), (-20., 0.)


def arrow(p, m, x, z, s, y=0.):
    """arrow down on a board that faces -y"""
    p.poly(m, [(x - s * .16, y, z), (x + s * .16, y, z), (x + s * .16, y, z + s * .5), (x - s * .16, y, z + s * .5)], (0, -1, 0)), p.poly(m, [(x - s * .45, y, z), (x, y, z - s * .5), (x + s * .45, y, z)], (0, -1, 0))


def board(p, w, h, down=True):
    """green board with EXIT, front -y at y = 0, standing on z = 0"""
    p.box(EX, -w / 2, 0, 0, w / 2, .22, h), p.box(ST, -w / 2 - .12, -.05, h, w / 2 + .12, .27, h + .12), p.box(ST, -w / 2 - .12, -.05, -.12, w / 2 + .12, .27, 0)
    with p.at(-w * .14 if down else 0, -.03, h * .24):
        north.text(p, WH, 'EXIT', h * .52, w * (.6 if down else .85))
    if down:
        arrow(p, WH, w * .34, h * .5, h * .72, -.03)


@prop
def ExitSign(p, rng):
    """board for a wall or a tunnel mouth with a lamp above it"""
    board(p, 5.6, 1.5, False)
    p.box(ST, -2.2, -.5, 1.75, 2.2, -.1, 1.95), p.box('Glow', -2.1, -.46, 1.68, 2.1, -.14, 1.75, 'Z')


@prop
def ExitPost(p, rng):
    """lit post beside a way down, readable from the front and from behind"""
    for x in (-2.3, 2.3):
        p.tube(ST, [(x, .1, 0), (x, .1, 9.8)], .16, 6)
    for r in (0, 180):
        with p.at(0, .1, 6.6, r):
            with p.at(0, -.24, 0):
                board(p, 4.3, 2.5)
    p.box(ST, -2.4, -.5, 9.7, 2.4, .7, 9.95), p.box('Glow', -2., -.25, 9.6, 2., .45, 9.7, 'Z'), p.solid(-2.5, -.1, 0, 2.5, .3, 9.9)
    for x in (-2.3, 2.3):
        p.box(K, x - .5, -.4, 0, x + .5, .6, .5, 'z')


@prop
def ExitShaft(p, rng):
    """rescue shaft: ladder in a cage up into a lit ring in the ceiling, 14.4 above the floor; the board faces -y"""
    r = 2.3
    p.lathe(K, [(r, 14.4), (r, 12.4), (r + .6, 12.4), (r + .9, 12.7), (r + .9, 14.4)], 16), p.lathe('Glow', [(0, 14.2), (r, 14.2)], 16)
    for x in (-.8, .8):
        p.tube(ST, [(x, .9, .2), (x, .9, 14)], .12, 6)
    for i in range(13):
        p.tube(ST, [(-.8, .9, 1 + i), (.8, .9, 1 + i)], .08, 5, False)
    A = [(1.5 * math.cos(a), .75 - 1.5 * math.sin(a)) for a in np.linspace(0, math.pi, 8)]
    for z in (6.6, 8.6, 10.6, 12.2):
        p.tube('Rust:yellow', [(x, y, z) for x, y in A], .09, 4, False)
    for x, y in A[1:-1:2]:
        p.tube('Rust:yellow', [(x, y, 6.6), (x, y, 12.3)], .06, 4, False)
    for i in range(12):                                      # striped edge of the base
        a, b = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
        p.poly('Rust:yellow' if i % 2 else 'Rust:dark', [(q * math.cos(t), q * math.sin(t), .32) for q, t in ((2.4, a), (3, a), (3, b), (2.4, b))], (0, 0, 1))
    p.lathe(K, [(3, 0), (3, .3), (0, .3)], 12)
    with p.at(5.4, 0, 0):                                    # the board stands beside the ladder
        for x in (-2.1, 2.1):
            p.tube(ST, [(x, .2, 0), (x, .2, 7.6)], .15, 6), p.solid(x - .15, 0, 0, x + .15, .4, 7.6)
        with p.at(0, 0, 4.9):
            board(p, 4.6, 2.4, False)
        p.box(ST, -2.3, -.7, 7.55, 2.3, .3, 7.75), p.box('Glow', -2.1, -.55, 7.45, 2.1, 0, 7.55, 'Z')
    p.solid(-.9, .7, 0, .9, 1.1, 14)


def metrohall():
    """glazed pavilion on the street and the stairs down to the middle platform. Front (-x) towards the road; stairs go down towards +x"""
    p, rng = Piece('MetroHall'), np.random.default_rng(77)
    n, rise, zb = 32, 19 / 32, -7.33                          # zb = lower edge of the shaft walls where they meet the vault
    zs = lambda x: F + (XB - x) * rise
    T, S = 'Tiles:grey', 'Stone'
    for i in range(n):
        x, z = XB - i, F + rise * (i + 1)
        p.poly(K, [(x, -W, z - rise), (x, W, z - rise), (x, W, z), (x, -W, z)], (1, 0, 0)), p.rect(K, x - 1, -W, x, W, z)
        if i % 4 == 0:
            p.rect('Rust:yellow', x - .25, -W + .1, x, W - .1, z + .02)
    cut = VAULT[0]
    xz = XB - (zb - F) / rise
    p.ramp(cut, -W, F, XB, W, zs(cut), '-x'), p.ramp(XT, -W, zs(cut), cut, W, 0, '-x'), p.solid(XT, -W, zs(cut) - .6, cut, W, zs(cut))
    for s in (-1, 1):
        y, q = s * W, (0, -s, 0)
        p.poly(S, [(XB, y, F), (cut, y, F), (cut, y, zb), (xz, y, zb)], (0, s, 0))
        # parapet beside the lower steps
        a = y - s * .5
        p.poly(S, [(XB, y, F), (XB, y, F + 3), (xz, y, zb + 3), (xz, y, zb)], (0, s, 0)), p.poly(T, [(XB, a, F), (XB, a, F + 3), (xz, a, zb + 3), (xz, a, zb)], q)
        p.poly(S, [(XB, y, F + 3), (XB, a, F + 3), (xz, a, zb + 3), (xz, y, zb + 3)], (.5, 0, 1)), p.poly(S, [(XB, y, F), (XB, a, F), (XB, a, F + 3), (XB, y, F + 3)], (1, 0, 0))
        for i in range(8):
            x0, x1 = XB - (XB - xz) * (i + 1) / 8, XB - (XB - xz) * i / 8
            p.solid(x0, min(a, y), zs(x1) - .5, x1, max(a, y), zs(x0) + 3)
        # shaft walls, lower strip towards the vault, handrail
        p.poly(T, [(VAULT[1], y, zb), (VAULT[1], y, .3), (XT, y, .3), (XT, y, 0), (xz, y, zb)], q)
        p.solid(XT, min(y, y + s), -4.6, STREET[1], max(y, y + s), .3), p.solid(cut, min(y, y + s), zb, VAULT[1], max(y, y + s), -4.6)
        p.rect(S, cut, min(y, s * 7.08), VAULT[1], max(y, s * 7.08), zb, -1)
        for x, d in ((cut, -1), (VAULT[1], 1)):
            p.poly(S, [(x, y, zb), (x, s * 7.08, zb), (x, y, -6.55)], (d, 0, 0))
        p.tube(ST, [(XB, y - s * .8, F + 3.4), (XT, y - s * .8, 3.4)], .13, 6)
        for i in range(6):
            x = XB - 2 - i * 5.8
            p.tube(ST, [(x, y - s * .8, zs(x) + .1), (x, y - s * .8, zs(x) + 3.4)], .08, 5, False)
    p.rect(S, cut - .01, -W, cut, W, F) if 0 else p.poly(S, [(cut, -W, F), (cut, W, F), (cut, W, -6.55), (cut, 0, -5.3), (cut, -W, -6.55)], (-1, 0, 0))
    Y = [-W, -3.83, 0, 3.83, W]
    arc = lambda y: -12 + 6.6 * math.sqrt(max(0, 1 - (y / 10) ** 2)) + .02
    for a, b in zip(Y, Y[1:]):
        p.poly(T, [(VAULT[1], a, arc(a)), (VAULT[1], b, arc(b)), (VAULT[1], b, TOP), (VAULT[1], a, TOP)], (-1, 0, 0))
    p.rect(K, STREET[1], -W, VAULT[1], W, TOP, -1), p.poly(T, [(STREET[1], -W, TOP), (STREET[1], W, TOP), (STREET[1], W, .3), (STREET[1], -W, .3)], (-1, 0, 0)), p.solid(STREET[1], -W, TOP, VAULT[1], W, 0)
    for x in (-15, -6):                                      # lamps on the shaft walls
        for s in (-1, 1):
            p.box(ST, x - 1.2, min(s * 5.7, s * 6), -1.6 if x < -10 else -3.4, x + 1.2, max(s * 5.7, s * 6), -1.2 if x < -10 else -3), p.box('Glow', x - 1, min(s * 5.62, s * 5.7), -1.55 if x < -10 else -3.35, x + 1, max(s * 5.62, s * 5.7), -1.25 if x < -10 else -3.05)
    # ---------- the pavilion: 46 x 24, floor .3
    X0, X1, Y1, H = -32., 14., 12., 11.
    for a, b, c, d in ((X0, -Y1, XT, Y1), (STREET[1], -Y1, X1, Y1), (XT, -Y1, STREET[1], -W), (XT, W, STREET[1], Y1)):
        p.rect('Tiles:sand', a, b, c, d, .3), p.solid(a, b, -.6, c, d, .3)
    p.poly(K, [(XT, -W, 0), (XT, W, 0), (XT, W, .3), (XT, -W, .3)], (1, 0, 0))
    for q in ((X0, -Y1, X1, -Y1, 0, -1), (X0, Y1, X1, Y1, 0, 1), (X0, -Y1, X0, Y1, -1, 0), (X1, -Y1, X1, Y1, 1, 0)):
        p.poly(K, [(q[0], q[1], 0), (q[2], q[3], 0), (q[2], q[3], .3), (q[0], q[1], .3)], (q[4], q[5], 0))
    for s in (-1, 1):
        for y in (s * W,):
            rail(p, (XT, y), (STREET[1], y), .3)
        with p.at(0, 0, .3, 0 if s < 0 else 180):            # glazed sides on a low wall
            L, R = (X0, X1) if s < 0 else (-X1, -X0)
            B = [L + (R - L) * i / 4 for i in range(5)]
            ops = [(a + .8, b - .8, 2.4, 9.8) for a, b in zip(B, B[1:])]
            p.wall('x', -Y1 + .5, 1, L, R, 0, H, ops, S, T, K)
            for a, b, c, d in ops:
                with p.at((a + b) / 2, -Y1 + .5, c):
                    steel_window(p, b - a, d - c, rng, .62, 2.4)
    rail(p, (STREET[1], -W), (STREET[1], W), .3)
    with p.at(0, 0, .3):
        p.wall('y', X1 - .5, 1, -Y1 + 1, Y1 - 1, 0, H, (), T, S, K)
        p.wall('y', X0 + .5, 1, -Y1 + 1, Y1 - 1, 0, H, [(-9, -3.6, 0, 8.6), (-2.7, 2.7, 0, 8.6), (3.6, 9, 0, 8.6)], S, T, K)
        for y in (-6.3, 0, 6.3):                             # glass above the ways in; one leaf still hangs open
            p.box(ST, X0 + .2, y - 2.7, 8.2, X0 + .8, y + 2.7, 8.6)
        with p.at(X0 + .5, 3.6, 0, 200):
            for a, b, c, d in ((0, .25, 0, 8.1), (2.45, 2.7, 0, 8.1), (.25, 2.45, 0, 1.2), (.25, 2.45, 7.8, 8.1), (.25, 2.45, 3.6, 3.9)):
                p.box(ST, a, -.12, c, b, .12, d)
            p.poly('Glass', [(.25, 0, 3.9), (2.45, 0, 3.9), (2.45, 0, 7.8), (.25, 0, 7.8)], (0, -1, 0))
    # roof: thick slab far out over the front, edge with a groove
    a, b, c, d, z = X0 - 7, -Y1 - 3, X1 + 2, Y1 + 3, H + .3
    p.box(K, a, b, z, c, d, z + 1, 'Z', True), p.box(S, a + .5, b + .5, z + 1, c - .5, d - .5, z + 1.4, 'zZ'), p.box(K, a - .4, b - .4, z + 1.4, c + .4, d + .4, z + 2.6, '', True), p.rect('Felt', a - .3, b - .3, c + .3, d + .3, z + 2.63)
    for x in (a + 1.6,):
        for y in (-Y1 + .5, Y1 - .5):
            p.box(S, x - .7, y - .7, 0, x + .7, y + .7, z, 'zZ', True)
    for x, y, lit in ((-26, -5, 1), (-26, 5, 1), (-10, -9, 0), (-10, 9, 1), (7, 0, 1)):
        p.box(ST, x - 2, y - .5, z - .25, x + 2, y + .5, z), p.box('Glow' if lit else 'Glass', x - 1.8, y - .35, z - .32, x + 1.8, y + .35, z - .25, 'Z')
    with p.at(a - .42, 0, z + 1.55, -90):
        north.text(p, 'Rust:wine', 'METRO', 1.9 * .95, 16, .25)
    with p.at(a - .45, 0, z - 2.1, -90):
        board(p, 7, 1.8)
    for y in (-3, 3):
        p.tube(ST, [(a - .3, y, z - .3), (a - .3, y, z + .1)], .1, 4)
    with p.at(X1 - 1.02, 0, 6.2, -90):
        north.text(p, 'Rust:wine', 'WORKERS SQUARE', 1.5, 17)
    # turnstiles, a fallen ceiling panel, dirt
    for y in (-3.2, 0, 3.2):
        p.box('Rust:teal', -25.4, y - .4, .3, -22.4, y + .4, 3.6, 'z', True), p.box(ST, -25.5, y - .5, 3.6, -22.3, y + .5, 3.8)
        p.tube(ST, [(-24, y + .4, 2.9), (-24.2, y + 1.9, 2.8)], .1, 5) if y != 0 else None
    with p.at(8, 6.5, .35, 25, tilt=9):
        p.box('Rust:white', -2.2, -1.5, 0, 2.2, 1.5, .15)
    for i in range(9):
        p.decal((14, 4, 9, 3)[i % 4], (rng.uniform(X0 + 3, X1 - 3), rng.choice((-1, 1)) * rng.uniform(7.6, 10), .34), (1.9, 0, 0), (0, 1.9, 0))
    # the red M beside the way in
    with p.at(X0 - 9, -Y1 - 5, 0):
        p.box(K, -1.2, -1.2, 0, 1.2, 1.2, 1, 'z', True), p.box(ST, -.35, -.35, 1, .35, .35, 17, 'z', True)
        with p.at(0, 0, 17, -90):
            with p.at(0, -.4, 0):
                north.text(p, 'Rust:wine', 'M', 5.4, 6.4, .8, True)
        p.box('Glow', -.6, -2.6, 16.85, .6, 2.6, 17)
    p.close()
    return p
