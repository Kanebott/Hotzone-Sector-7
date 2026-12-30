"""The arsenal bay in the lobby, in studs like the rest of the map. Frame: back wall at y = 0, open side at y = -20, x from -15 to 15."""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'map'))
from block_north import text
from mb import Piece

W, D, H = 14.6, 20., 12.
U = lambda r, a, b: float(r.uniform(a, b))


def wall():
    """punched steel wall behind the benches"""
    p = Piece('ArsenalWall')
    p.box('Rust:dark', -W, 0, 0, W, .4, H, 'yz', col=True)
    for i in range(6):
        a, b = -W + i * W / 3, -W + (i + 1) * W / 3
        p.box('Pegboard', a, -.06, 2.6, b, 0, H - .5, 'xXY')
        p.box('Rust:steel', a - .02, -.075, 2.6, a + .02, -.05, H - .5, 'Y')
        for x in (a + .25, b - .25):
            for z in (2.9, 7, H - .8):
                with p.at(x, -.06, z, tilt=90):
                    p.lathe('Rust:steel', [(.09, 0), (.09, .05), (.001, .07)], 8)
    p.box('Rust:steel', -W, -.05, 0, W, 0, 2.6, 'Y'), p.box('Rust:dark', -W, -.14, H - .5, W, 0, H, 'Y'), p.box('Rust:yellow', -W, -.16, H - .42, W, -.13, H - .26, 'Y')
    return p


def shell():
    """floor mat, side partitions with mesh, front beam with the sign, lamps"""
    p = Piece('ArsenalShell')
    p.box('Rust:dark', -W, -D - .1, -.24, W, 0, .06, 'zY', col=True), p.box('Rust:steel', -W, -D - .2, -.24, W, -D - .1, .07, 'z')
    for x in range(-14, 15, 2):                                                             # ribs of the rubber mat
        p.rect('Rust:steel', x - .03, -D + .8, x + .03, -4, .075)
    n = 20
    for i in range(n):                                                                      # hazard line along the open side
        x = -W + i * 2 * W / n
        p.poly('Rust:yellow', [(x, -D, .08), (x + .75, -D, .08), (x + 1.35, -D + .6, .08), (x + .6, -D + .6, .08)], (0, 0, 1))
    for s in (-1, 1):
        x = s * W
        for y in (-D + .4, -10.2, -.3):
            p.box('Rust:dark', x - .3, y - .3, 0, x + .3, y + .3, H + (1.6 if y < -15 else 0), 'z', col=True)
        a, b = -D + .7, -.6
        p.box('Rust:teal', x - .12, a, .2, x + .12, b, 3.4, ''), p.solid(x - .3, a, 0, x + .3, b, H)
        p.box('Rust:yellow', x - .15, a, 3.4, x + .15, b, 3.62)
        for y0, y1 in ((a, -10.5), (-9.9, b)):                                               # welded mesh
            for k in range(int((y1 - y0) / .55) + 1):
                p.box('Rust:steel', x - .025, y0 + k * .55 - .025, 3.6, x + .025, y0 + k * .55 + .025, H - .3, 'zZ')
            for k in range(16):
                p.box('Rust:steel', x - .02, y0, 3.7 + k * .55, x + .02, y1, 3.75 + k * .55, 'yY')
        p.box('Rust:dark', x - .25, a, H - .4, x + .25, b, H)
    z = H + .2                                                                              # front beam and sign
    p.box('Rust:dark', -W - .3, -D + .1, z, W + .3, -D + .7, z + 1.1)
    p.box('Rust:dark', -8, -D - .35, z - .5, 8, -D + .1, z + 2.7), p.box('Rust:red', -8.3, -D - .45, z - .8, 8.3, -D + .15, z - .5), p.box('Rust:red', -8.3, -D - .45, z + 2.7, 8.3, -D + .15, z + 3.0)
    for s in (-1, 1):
        p.box('Rust:red', s * 8.15 - .15, -D - .45, z - .5, s * 8.15 + .15, -D + .15, z + 2.7)
    with p.at(0, -D - .4, z + .15):
        text(p, 'Glow', 'ARSENAL', 1.95, 13)
    for x in (-9, 0, 9):                                                                    # strip lights
        for y in (-5.2, -13.5):
            p.tube('Rust:dark', [(x - 1.6, y, H - .1), (x - 1.6, y, H + 1.4)], .04, 4, False), p.tube('Rust:dark', [(x + 1.6, y, H - .1), (x + 1.6, y, H + 1.4)], .04, 4, False)
            p.box('Rust:dark', x - 2.3, y - .45, H - .35, x + 2.3, y + .45, H - .1), p.box('Glow', x - 2.1, y - .25, H - .45, x + 2.1, y + .25, H - .35, 'Z')
    for y in (-5.2, -13.5):
        p.box('Rust:steel', -W, y - .12, H + 1.4, W, y + .12, H + 1.65)
    for x in (-W, W):
        p.box('Rust:steel', x - .12, -D + .4, H + 1.4, x + .12, -.2, H + 1.65)
        p.box('Rust:dark', x - .15, -.45, H, x + .15, -.15, H + 1.5)
    return p


def lockers():
    """gun lockers with barred doors along the left side; front looks to +x after placing. Built facing -y, 9 wide"""
    p = Piece('ArsenalLockers')
    for i in range(3):
        a = -4.5 + i * 3
        p.box('Rust:teal', a + .04, -1.7, .3, a + 2.96, 0, 8.6, 'y'), p.box('Rust:dark', a + .2, -.12, .5, a + 2.8, -.06, 8.3, 'Y')
        p.box('Rust:dark', a + .1, -1.6, 0, a + 2.9, -.1, .3)
        for x0, x1, z0, z1 in ((a + .08, a + .32, .4, 8.5), (a + 2.68, a + 2.92, .4, 8.5), (a + .32, a + 2.68, .4, .7), (a + .32, a + 2.68, 8.2, 8.5), (a + .32, a + 2.68, 6.4, 6.6)):
            p.box('Rust:teal', x0, -1.82, z0, x1, -1.66, z1)
        for k in range(6):
            p.box('Rust:steel', a + .62 + k * .35, -1.78, .7, a + .68 + k * .35, -1.7, 8.2, 'zZ')
        p.box('Rust:steel', a + 2.5, -1.98, 4, a + 2.85, -1.8, 4.9), p.box('Rust:yellow', a + 1.1, -1.86, 7.1, a + 1.9, -1.8, 7.6)
        for k in range(3):                                                                  # long guns standing inside
            x = a + .75 + k * .72
            p.box('Wood:brown', x - .13, -1.0, .75, x + .13, -.6, 2.0), p.box('Rust:dark', x - .1, -.95, 2.0, x + .1, -.65, 3.4), p.tube('Rust:dark', [(x, -.8, 3.4), (x, -.8, 5.3)], .06, 6)
    p.box('Rust:dark', -4.5, -1.8, 8.6, 4.5, 0, 8.9), p.solid(-4.5, -1.8, 0, 4.5, 0, 8.9, 'Rust:teal')
    rng = np.random.default_rng(2)
    for x in (-3.6, -1.5, .9, 3.2):
        w, h = U(rng, .7, 1.), U(rng, .7, 1.2)
        p.box(('Rust:olive', 'Wood', 'Rust:olive', 'Paper:sand')[int(x + 4) % 4], x - w, -1.5, 8.9, x + w, -.3, 8.9 + h)
    return p


def ammo():
    """ammunition rack, 9 wide, faces -y"""
    p, rng = Piece('ArsenalAmmo'), np.random.default_rng(8)
    for x in (-4.4, 0, 4.4):
        for y in (-1.8, -.1):
            p.box('Rust:dark', x - .1, y - .1, 0, x + .1, y + .1, 8.4)
    for z in (.6, 2.7, 4.8, 6.9):
        p.box('Rust:steel', -4.5, -1.95, z, 4.5, 0, z + .14)
        x = -4.2
        while x < 3.6:
            w, h = U(rng, .75, 1.25), U(rng, .8, 1.35)
            m = ('Rust:olive', 'Rust:olive', 'Wood', 'Rust:dark', 'Rust:red')[int(rng.integers(5))]
            p.box(m, x, -1.75, z + .14, x + w, -.3, z + .14 + h, 'z'), p.box('Rust:dark', x - .02, -1.78, z + h - .08, x + w + .02, -.28, z + h + .0)
            if m != 'Wood':
                p.box('Rust:yellow', x + w * .2, -1.77, z + .45, x + w * .8, -1.74, z + .62, 'Y'), p.tube('Rust:steel', [(x + w * .3, -1, z + h + .14), (x + w * .3, -1, z + h + .3), (x + w * .7, -1, z + h + .3), (x + w * .7, -1, z + h + .14)], .035, 4, False)
            x += w + U(rng, .06, .3)
    p.solid(-4.5, -1.95, 0, 4.5, 0, 8.4, 'Rust:olive')
    return p


def island():
    """the table in the middle of the bay where guns are customised, 9 x 3.4; mat, lamp and tool case come from place.py"""
    p = Piece('ArsenalIsland')
    p.box('Rust:red', -4.4, -1.6, .25, 4.4, 1.6, 3.0), p.box('Rust:dark', -4.2, -1.4, 0, 4.2, 1.4, .25), p.box('Rust:steel', -4.6, -1.8, 3.0, 4.6, 1.8, 3.2)
    for s in (-1, 1):
        for i in range(3):
            for j in range(2):
                x, z = -4.1 + i * 2.8, .5 + j * 1.25
                a, b = sorted((s * 1.6, s * 1.68))
                p.box('Rust:red', x, a, z, x + 2.6, b, z + 1.1)
                a, b = sorted((s * 1.68, s * 1.82))
                p.box('Rust:steel', x + .8, a, z + .72, x + 1.8, b, z + .86)
    p.box('Rust:dark', -4.45, -1.65, 3.2, 4.45, 1.65, 3.26)
    p.solid(-4.6, -1.8, 0, 4.6, 1.8, 3.2, 'Rust:red')
    return p


def stool():
    p = Piece('ArsenalStool')
    p.lathe('Rust:dark', [(.001, 2.3), (.75, 2.3), (.8, 2.1), (.7, 2.0), (.001, 2.0)][::-1], 16)
    for t in range(4):
        a = math.pi / 4 + t * math.pi / 2
        p.tube('Rust:steel', [(.45 * math.cos(a), .45 * math.sin(a), 2.0), (.8 * math.cos(a), .8 * math.sin(a), 0)], .07, 6)
    return p


TOP = 3.32                                                 # top of the mat on the island
PIECES = (wall, shell, lockers, ammo, island, stool)
# piece, x, y, rotation in the bay's frame
PUTS = (('ArsenalWall', 0, 0, 0), ('ArsenalShell', 0, 0, 0), ('ArsenalLockers', -14.2, -13.4, 90), ('ArsenalAmmo', 14.2, -13.4, -90), ('ArsenalIsland', 0, -12.6, 0), ('ArsenalStool', -4.6, -5.6, 0), ('ArsenalStool', 6.8, -6.0, 0))
AT = (82.0, -32.2, -90)                                    # the bay in the hall (x, y, rotation), next to the lockers
