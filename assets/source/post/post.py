"""The trading post in Depot 7, in studs. Same bay as the arsenal: back wall at y = 0, open side at y = -20, x from -14.6 to 14.6.
Viewer's left (x < 0): SELL, Magpie. Viewer's right: BUY, Anvil."""
import math
import os
import sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(H, '..', q) for q in ('map', 'arsenal')]
from block_north import text
from facade import corrugated
from mb import Piece

W, D, Z = 14.6, 20., 12.
CY = -8.2                                                    # middle of both counters
U = lambda r, a, b: float(r.uniform(a, b))


def shell():
    """floor, posts, beam, side walls of mesh and patched sheet iron, sign"""
    p, g = Piece('PostShell'), np.random.default_rng(4)
    p.box('Rust:dark', -W, -D - .1, -.24, W, 0, .06, 'zY', col=True), p.box('Rust:steel', -W, -D - .2, -.24, W, -D - .1, .07, 'z')
    for i in range(17):                                       # plank floor on the left, steel plates on the right
        x = -W + .15 + i * .85
        p.box('Wood:old' if i % 3 else 'Wood:brown', x, -D + .75, .05, x + .8, -.4, .16 + .03 * (i % 2), 'z')
    for i in range(4):
        for j in range(5):
            p.box('Rust:steel' if (i + j) % 3 else 'Rust:dark', .3 + i * 3.6, -D + .75 + j * 3.75, .05, .3 + i * 3.6 + 3.5, -D + .75 + j * 3.75 + 3.65, .15, 'z')
    n = 20
    for i in range(n):
        x = -W + i * 2 * W / n
        p.poly('Rust:yellow', [(x, -D, .08), (x + .75, -D, .08), (x + 1.35, -D + .6, .08), (x + .6, -D + .6, .08)], (0, 0, 1))
    for s in (-1, 1):
        x = s * W
        for y in (-D + .4, -10.2, -.3):
            p.box('Rust:dark', x - .3, y - .3, 0, x + .3, y + .3, Z + (1.6 if y < -15 else 0), 'z', col=True)
        a, b = -D + .7, -.6
        p.solid(x - .3, a, 0, x + .3, b, Z), p.box('Rust:dark', x - .25, a, Z - .4, x + .25, b, Z)
        y = a
        while y < b - .4:                                     # odd sheets, each its own colour and height
            e = min(y + U(g, 2.4, 3.8), b)
            h = U(g, 3.8, 5.6)
            with p.at(x, 0, 0, 90):
                corrugated(p, ('Rust:teal', 'Rust:rust', 'Rust:cream', 'Rust:steel')[int(g.integers(4))], y, e + .15, U(g, -.1, .1), .1, h, .13, .55)
            y = e
        for k in range(int((b - a) / .55) + 1):
            p.box('Rust:steel', x - .025, a + k * .55 - .025, 3.6, x + .025, a + k * .55 + .025, Z - .3, 'zZ')
        for k in range(16):
            p.box('Rust:steel', x - .02, a, 3.7 + k * .55, x + .02, b, 3.75 + k * .55, 'yY')
    z = Z + .2
    p.box('Rust:dark', -W - .3, -D + .1, z, W + .3, -D + .7, z + 1.1)
    p.box('Rust:dark', -9.6, -D - .35, z - .5, 9.6, -D + .1, z + 2.7)
    for a, b, c, d in ((-9.9, z - .8, 9.9, z - .5), (-9.9, z + 2.7, 9.9, z + 3), (-9.9, z - .5, -9.6, z + 2.7), (9.6, z - .5, 9.9, z + 2.7)):
        p.box('Rust:yellow', a, -D - .45, b, c, -D + .15, d)
    with p.at(0, -D - .4, z + .22):
        text(p, 'Glow', 'TRADING POST', 1.75, 17.6)
    for y in (-5.2, -13.5):                                   # cross beams
        p.box('Rust:steel', -W, y - .12, Z + 1.4, W, y + .12, Z + 1.65)
    for x in (-W, W):
        p.box('Rust:steel', x - .12, -D + .4, Z + 1.4, x + .12, -.2, Z + 1.65), p.box('Rust:dark', x - .15, -.45, Z, x + .15, -.15, Z + 1.5)
    # fence between the two traders
    for y in (-.3, -6.6):
        p.box('Rust:dark', -.2, y - .2, 0, .2, y + .2, Z, 'z', col=True)
    p.box('Rust:teal', -.12, -6.5, .1, .12, -.4, 3.4, ''), p.solid(-.2, -6.8, 0, .2, 0, Z), p.box('Rust:dark', -.18, -6.6, Z - .4, .18, -.3, Z)
    for k in range(11):
        p.box('Rust:steel', -.025, -6.4 + k * .55, 3.4, .025, -6.35 + k * .55, Z - .3, 'zZ')
    for k in range(15):
        p.box('Rust:steel', -.02, -6.5, 3.6 + k * .55, .02, -.4, 3.65 + k * .55, 'yY')
    return p


def wall_l():
    """Magpie's back wall: patched sheet iron, shelves"""
    p, g = Piece('PostWallSell'), np.random.default_rng(11)
    p.box('Rust:dark', -W, 0, 0, 0, .4, Z, 'yz', col=True)
    x = -W
    while x < -.3:
        e = min(x + U(g, 2.2, 3.6), 0)
        q = 0
        while q < Z - .2:
            h = min(U(g, 3.4, 6.), Z - q)
            corrugated(p, ('Rust:rust', 'Rust:teal', 'Rust:cream', 'Rust:rust', 'Rust:steel')[int(g.integers(5))], x - .1, min(e + .1, 0), -.2 - U(g, 0, .12), q, min(q + h + .3, Z), .14, .5)
            q += h
        x = e
    for z in (2.6, 5.3, 8.):
        p.box('Wood:brown', -13.8, -2.3, z, -1., -.35, z + .2), p.box('Rust:dark', -13.8, -2.4, z - .02, -1, -2.3, z + .24)
    for x in (-13.7, -9.5, -5.3, -1.1):
        for y in (-2.25, -.5):
            p.box('Rust:dark', x - .1, y - .1, 0, x + .1, y + .1, 9.6)
    p.solid(-13.9, -2.4, 0, -1, 0, 9.6, 'Wood')
    # boxes and bundles between the finds
    for z in (.1, 2.8, 5.5, 8.2):
        x = -13.4
        while x < -2:
            w = U(g, .8, 1.7)
            if g.random() < (.8 if z < 1 else .34):
                h = U(g, .7, 1.8)
                m = ('Paper:sand', 'Wood', 'Rust:cream', 'Rust:teal', 'Wood:brown', 'Rust:wine')[int(g.integers(6))]
                p.box(m, x, -2.1, z, x + w, -.6, z + h, 'z')
                p.box('Rust:dark', x - .01, -1.5, z, x + w + .01, -1.35, z + h + .01, 'z')
            x += w + U(g, .1, .5)
    return p


def wall_r():
    """Anvil's back wall: punched steel board and a low locker"""
    p = Piece('PostWallBuy')
    p.box('Rust:dark', 0, 0, 0, W, .4, Z, 'yz', col=True)
    for i in range(4):
        a, b = .2 + i * 3.6, .2 + (i + 1) * 3.6
        p.box('Pegboard', a, -.06, 2.9, b, 0, Z - .5, 'xXY'), p.box('Rust:steel', a - .03, -.08, 2.9, a + .03, -.05, Z - .5, 'Y')
    p.box('Rust:yellow', 0, -.16, Z - .42, W, -.1, Z - .26, 'Y'), p.box('Rust:steel', 0, -.05, 0, W, 0, 2.9, 'Y')
    for i in range(5):                                        # drawers under the board
        a = .9 + i * 2.66
        p.box('Rust:olive', a, -2.1, .1, a + 2.56, -.1, 2.9, 'z'), p.box('Rust:dark', a + .1, -2.13, 1.45, a + 2.46, -2.1, 1.55, 'Y')
        for z in (.75, 2.1):
            p.box('Rust:steel', a + .9, -2.25, z, a + 1.66, -2.1, z + .14), p.box('Rust:yellow', a + .3, -2.13, z + .25, a + .75, -2.1, z + .45, 'Y')
    p.box('Rust:steel', .8, -2.25, 2.9, 14.2, -.05, 3.05), p.solid(.8, -2.25, 0, 14.2, 0, 3.05, 'Rust:olive')
    p.box('Rust:dark', .8, -1.5, 9.1, 14.2, -.06, 9.25)
    for x in (1.2, 5.4, 9.6, 13.8):
        p.poly('Rust:dark', [(x, -1.4, 9.1), (x, -.06, 9.1), (x, -.06, 8.2)], (1, 0, 0)), p.poly('Rust:dark', [(x, -1.4, 9.1), (x, -.06, 9.1), (x, -.06, 8.2)], (-1, 0, 0))
    return p


def counter_l():
    """SELL counter: oil drums, a car door, planks on top and a tray where the loot goes"""
    p = Piece('PostCounterSell')
    y = CY
    for i, (x, m) in enumerate(((-12.3, 'wine'), (-9.9, 'teal'), (-4.6, 'cream'), (-2.2, 'rust'))):
        with p.at(x, y, 0, 20 * i):
            p.lathe('Rust:' + m, [(1, 0), (1, 1.0), (1.06, 1.05), (1, 1.1), (1, 2.0), (1.06, 2.05), (1, 2.1), (1, 3.1), (.9, 3.1), (.9, 3.0), (0, 3.0)], 18)
    corrugated(p, 'Rust:cream', -8.7, -5.8, y - 1.0, .1, 3.15, .12, .5)
    for i, (a, b) in enumerate(((-13.6, -9.9), (-9.86, -5.2), (-5.16, -1.1))):
        for j in range(4):
            p.box(('Wood', 'Wood:old', 'Wood:brown')[(i + j) % 3], a, y - 1.45 + j * .74, 3.1, b, y - 1.45 + j * .74 + .7, 3.42 + .02 * ((i + j) % 2))
    p.box('Rust:dark', -13.7, y - 1.6, 3.02, -1, y - 1.44, 3.5)
    p.box('Rust:rust', -8.6, y - 1.35, 3.44, -5.8, y + .75, 3.5)                              # the tray
    for a, b, c, d in ((-8.6, y - 1.35, -5.8, y - 1.25), (-8.6, y + .65, -5.8, y + .75), (-8.6, y - 1.25, -8.5, y + .65), (-5.9, y - 1.25, -5.8, y + .65)):
        p.box('Rust:yellow', a, b, 3.44, c, d, 3.74)
    p.solid(-13.7, y - 1.6, 0, -1, y + 1.5, 3.5, 'Wood')
    # painted by hand on a board
    with p.at(-7.25, y - 1.22, 1.62, 0, roll=-2):
        p.box('Wood:old', -2.5, -.12, -1.05, 2.5, 0, 1.05)
        with p.at(0, -.15, .12):
            text(p, 'Rust:yellow', 'I BUY', .68, 2.9)
        with p.at(0, -.15, -.78):
            text(p, 'Rust:white', 'ANYTHING', .62, 4.2)
    return p


def counter_r():
    """BUY counter: ammunition crates under a steel top, glass case on it"""
    p, g = Piece('PostCounterBuy'), np.random.default_rng(6)
    y = CY
    for j, z in enumerate((.1, 1.72)):
        x = 1.2 + .4 * j
        while x < 12.6:
            w = U(g, 2.2, 2.9)
            b = min(x + w, 13.5)
            m = ('Rust:olive', 'Wood', 'Rust:olive', 'Rust:teal')[int(g.integers(4))]
            q = U(g, -.08, .08)
            p.box(m, x, y - 1.2 + q, z, b, y + 1.1, z + 1.56)
            for c in (x + .12, b - .42):
                p.box('Rust:dark' if m != 'Wood' else 'Wood:brown', c, y - 1.28 + q, z + .02, c + .3, y + 1.15, z + 1.58)
            p.box('Rust:steel', (x + b) / 2 - .3, y - 1.34 + q, z + 1.02, (x + b) / 2 + .3, y - 1.18 + q, z + 1.34), p.box('Rust:yellow', x + .6, y - 1.215 + q, z + .4, x + 1.25, y - 1.2 + q, z + .62, 'Y')
            x = b + .05
    p.box('Rust:steel', 1.0, y - 1.6, 3.34, 13.7, y + 1.45, 3.5), p.box('Rust:yellow', .98, y - 1.63, 3.32, 13.72, y - 1.58, 3.52), p.solid(1, y - 1.6, 0, 13.7, y + 1.45, 3.5, 'Rust:olive')
    p.box('Rust:dark', 7.9, y - 1.3, 3.5, 13.2, y + .6, 3.6)                                 # rubber mat for guns
    return p


def hang(name, word, m):
    """lit word on a chain above each counter, with an arrow down to it"""
    p = Piece(name)
    p.box('Rust:dark', -2.9, -.2, 0, 2.9, .2, 2.4), p.box(m, -3.1, -.28, -.2, 3.1, .28, 0), p.box(m, -3.1, -.28, 2.4, 3.1, .28, 2.6), p.box(m, -3.1, -.28, 0, -2.9, .28, 2.4), p.box(m, 2.9, -.28, 0, 3.1, .28, 2.4)
    with p.at(0, -.24, .52):
        text(p, 'Glow', word, 1.4, 4.9)
    for s in (-1, 1):
        p.poly(m, [(-1.0, s * .27, -.2), (1.0, s * .27, -.2), (0, s * .27, -1.1)], (0, s, 0))
        p.tube('Rust:steel', [(s * 2.4, 0, 2.6), (s * 2.4, 0, 5.2)], .05, 5, False)
    p.poly(m, [(-1, -.27, -.2), (-1, .27, -.2), (0, .27, -1.1), (0, -.27, -1.1)], (-1, 0, -1)), p.poly(m, [(1, -.27, -.2), (1, .27, -.2), (0, .27, -1.1), (0, -.27, -1.1)], (1, 0, -1))
    return p


def cloth_roof():
    """sewn tarpaulin on Magpie's side, camouflage net on Anvil's"""
    p, g = Piece('PostRoof'), np.random.default_rng(8)
    N, M = 9, 5
    for s, cols in ((-1, ('Stucco:rose', 'Paper:sand', 'Stucco:green', 'Rust:rust', 'Stucco:cream')), (1, ('Stucco:green',))):
        x0, x1 = (-W + .2, -.3) if s < 0 else (.3, W - .2)
        y0, y1 = -11.6, -.8
        q = [[(x0 + (x1 - x0) * i / N, y0 + (y1 - y0) * j / M, Z + .5 + .4 * (j / M) - 1.1 * math.sin(math.pi * i / N) * (.35 + .65 * math.sin(math.pi * j / M)) + U(g, -.12, .12)) for j in range(M + 1)] for i in range(N + 1)]
        for i in range(N):
            for j in range(M):
                if s > 0 and g.random() < .22:
                    continue
                m = cols[(i // 2 + j * 2) % len(cols)]
                P = [q[i][j], q[i + 1][j], q[i + 1][j + 1], q[i][j + 1]]
                for up in (1, -1):
                    for t in (P[:3], [P[0], P[2], P[3]]):
                        p.poly(m, [(a, b, c + .03 * up) for a, b, c in t], (0, 0, up))
        for i in range(N):                                    # ragged edge
            a, b = q[i][0], q[i + 1][0]
            h = [U(g, .3, .8) for _ in range(3)]
            for k in range(3):
                u, v = [tuple(np.array(a) + (np.array(b) - np.array(a)) * t) for t in (k / 3, (k + 1) / 3)]
                m = cols[(i // 2) % len(cols)]
                for f in (1, -1):
                    p.poly(m, [u, v, (v[0], v[1] - .05, v[2] - h[k]), (u[0], u[1] - .05, u[2] - h[k] * .8)], (0, f, 0))
    return p


def bulbs():
    """string of bulbs along the front and between the posts; returns the piece and where they hang"""
    p, at = Piece('PostBulbs'), []
    for a, b, drop in (((-W, -18.9, 11.8), (0, -18.9, 11.9), 1.5), ((0, -18.9, 11.9), (W, -18.9, 11.8), 1.5), ((-W, -11.9, 11.2), (0, -11.9, 11.4), 1.3), ((0, -11.9, 11.4), (W, -11.9, 11.2), 1.3)):
        P = [tuple(np.array(a) + (np.array(b) - np.array(a)) * t - np.array((0, 0, drop * 4 * t * (1 - t)))) for t in np.linspace(0, 1, 15)]
        p.tube('Rust:dark', P, .035, 4, False)
        for q in P[1:-1:2]:
            with p.at(*q):
                p.lathe('Rust:dark', [(.07, -.22), (.09, 0), (.001, .04)], 8), p.lathe('Glow', [(.001, -.62), (.12, -.52), (.15, -.38), (.07, -.22)], 9)
            at.append((q[0], q[1], q[2] - .4))
    p.at_ = at
    return p


def rug():
    p = Piece('PostRug')
    p.box('Rust:wine', -11.2, -16.2, .17, -3.4, -11.4, .23, 'z')
    for i, m in enumerate(('Paper:sand', 'Stucco:rose', 'Rust:wine')):
        p.rect(m, -10.8 + i * .5, -15.8 + i * .5, -3.8 - i * .5, -11.8 - i * .5, .235 + .004 * i)
    return p


PIECES = (shell, wall_l, wall_r, counter_l, counter_r, cloth_roof, bulbs, rug, lambda: hang('PostSignSell', 'SELL', 'Rust:red'), lambda: hang('PostSignBuy', 'BUY', 'Rust:green'))
PUTS = tuple((n, 0, 0, 0, 0) for n in ('PostShell', 'PostWallSell', 'PostWallBuy', 'PostCounterSell', 'PostCounterBuy', 'PostRoof', 'PostBulbs', 'PostRug')) + (('PostSignSell', -7.3, -13.4, 8.1, 0), ('PostSignBuy', 7.3, -13.4, 8.1, 0))
AT = (-81.8, 14.6, 90)                                       # in the hall; takes the place of the old trader counter
TRADERS = dict(magpie=(-7.3, -6.0), anvil=(6.4, -6.2))
