"""The loot crate of the maps: a small sister of the Relief Crate in the lobby. Same footprint as the old wooden box.
build() gives [body, lid]; hinge of the lid at y = 1.42, z = 2.16. The lamp and the seam are Glow, so they shine in the game."""
import math
import numpy as np
from block_north import text
from mb import Piece

HINGE = (0, 1.42, 2.16)


def build(loot=True):
    p, q = Piece('LootCrate'), Piece('LootCrateLid')
    m = 'Rust:olive'
    X, Y, Z0, Z1 = 1.85, 1.36, .3, 2.1
    for a, b, c, d in ((-X, X, -Y, -Y + .14), (-X, X, Y - .14, Y), (-X, -X + .14, -Y + .14, Y - .14), (X - .14, X, -Y + .14, Y - .14)):
        p.box(m, a, c, Z0, b, d, Z1, 'zZ'), p.box('Rust:steel', a - .04 * (a < 0) * (a == -X), c - .04 * (c == -Y), Z1 - .1, b + .04 * (b == X), d + .04 * (d == Y), Z1 + .02, 'z')
    p.rect('Rust:dark', -X + .1, -Y + .1, X - .1, Y - .1, Z0 + .12), p.solid(-1.9, -1.45, 0, 1.9, 1.45, 2.6, m)
    for x in (-1.25, 0, 1.25):                              # skids
        p.box('Wood', x - .24, -Y - .05, 0, x + .24, Y + .05, Z0)
    for x in (-.86, .7):                                    # ribs
        for y in (-1, 1):
            a, b = sorted((y * Y, y * (Y + .08)))
            p.box('Rust:dark', x, a, Z0, x + .16, b, Z1 - .1)
    for s in (-1, 1):
        for y in (-1, 1):                                   # dark corner posts with steel castings
            a, b = sorted((s * (X + .07), s * (X - .13)))
            c, d = sorted((y * (Y + .07), y * (Y - .13)))
            p.box('Rust:dark', a, c, Z0, b, d, Z1 - .05)
            for z in (Z0 - .02, Z1 - .33):
                a, b = sorted((s * (X + .12), s * (X - .24)))
                c, d = sorted((y * (Y + .12), y * (Y - .24)))
                p.box('Rust:steel', a, c, z, b, d, z + .32)
        for y in (-.5, .5):
            p.box('Rust:steel', *sorted((s * X, s * (X + .12)))[:1], y - .13, 1.3, sorted((s * X, s * (X + .12)))[1], y + .13, 1.58)
        p.tube('Wood:old', [(s * (X + .1), -.5, 1.42), (s * (X + .2), -.42, 1.12), (s * (X + .22), 0, .98), (s * (X + .2), .42, 1.12), (s * (X + .1), .5, 1.42)], .075, 7)
    for y in (-1, 1):                                       # yellow band
        a, b = sorted((y * Y, y * (Y + .025)))
        p.box('Rust:yellow', -X, a, 1.62, X, b, 1.8, 'zZ')
    with p.at(0, -Y - .03, .93):
        text(p, 'Rust:white', 'SECTOR 7', .42, 1.42)
    with p.at(0, -Y - .03, .62):
        text(p, 'Rust:yellow', 'SUPPLY DROP', .17, 1.42)
    for x in (-1.32, 1.3):                                  # hazard chevrons in the outer panels
        for k in range(3):
            z = .62 + k * .27
            for s in (-1, 1):
                p.poly('Rust:yellow', [(x, -Y - .02, z + .2), (x + s * .27, -Y - .02, z), (x + s * .27, -Y - .02, z + .13), (x, -Y - .02, z + .33)], (0, -1, 0))
    # light that leaks out under the lid: this is what players see from afar
    for a, b, c, d in ((-X + .05, X - .05, -Y + .01, -Y + .05), (-X + .01, -X + .05, -Y + .05, Y - .05), (X - .05, X - .01, -Y + .05, Y - .05)):
        p.box('Glow', a, c, Z1 + .02, b, d, Z1 + .08, 'z')
    if loot:
        rng = np.random.default_rng(4)
        p.rect('Glow', -X + .3, -Y + .3, X - .3, Y - .3, .46)
        for i, (x, y, r, w, h, k, c) in enumerate(((-1.1, .45, 8, .5, .34, 1.35, 'Rust:green'), (-.2, .55, -5, .38, .4, 1.0, 'Rust:white'), (.9, .4, 12, .62, .42, 1.2, 'Wood'), (-1.05, -.55, -12, .52, .4, .95, 'Wood'), (.05, -.5, 6, .5, .36, 1.2, 'Rust:dark'), (1.1, -.55, -8, .4, .36, 1.05, 'Rust:rust'))):
            with p.at(x, y, .44, r):
                p.box(c, -w, -h, 0, w, h, k, 'z'), p.box('Rust:dark', -w - .01, -.06, 0, w + .01, .06, k + .015, 'z'), p.box('Rust:steel', -.1, -h - .03, k - .3, .1, -h, k - .1)
    # lid
    q.box(m, -X - .06, -Y - .06, 2.16, X + .06, Y + .06, 2.42), q.box(m, -X + .1, -Y + .1, 2.42, X - .1, Y - .1, 2.54, 'z')
    for x in (-1.72, -.86, .7, 1.56):
        q.box('Rust:dark', x, -Y - .1, 2.14, x + .16, Y + .1, 2.6)
    for x in (-1.12, .96):                                  # latches
        q.box('Rust:steel', x, -Y - .17, 1.84, x + .26, -Y - .06, 2.36), q.box('Rust:yellow', x + .05, -Y - .2, 1.9, x + .21, -Y - .16, 2.12)
        q.box('Rust:steel', x - .04, Y, 2.05, x + .3, Y + .12, 2.45)
    with q.at(0, 0, 2.56, 0, tilt=-90):
        with q.at(0, 0, -.36):
            text(q, 'Rust:white', 'S7', .72, 1.2)
    with q.at(1.32, -.78, 2.54):                            # caged beacon
        q.lathe('Rust:dark', [(.24, 0), (.24, .08), (.17, .12)], 12), q.lathe('Glow', [(.15, .1), (.15, .28), (.09, .37), (.001, .39)], 10)
        for t in range(4):
            a = t * math.pi / 2
            q.tube('Rust:steel', [(.2 * math.cos(a), .2 * math.sin(a), .08), (.2 * math.cos(a), .2 * math.sin(a), .34), (.02 * math.cos(a), .02 * math.sin(a), .47)], .022, 4, False)
    q.solid(-1.9, -1.45, 2.16, 1.9, 1.45, 2.6, m)
    return [p, q]
