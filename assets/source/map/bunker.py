"""Bunker ceiling for Depot 7: one concrete vault per 24 stud bay between heavy beams, steel ribs, pipes, ducts, caged lamps.
roof(v) stands in the frame of depot.bay(v); strip(piece) takes the old saw-tooth roof off such a bay; shutter() closes a window."""
import math
import numpy as np
from block_north import text
from mb import Piece

SPRING, CROWN, SOFFIT, IN = 28., 33.4, 26., 10.4       # springing and crown of the vault, underside of the beams, inner edge of a beam
R = (IN ** 2 + (CROWN - SPRING) ** 2) / (2 * (CROWN - SPRING))
ZC = CROWN - R
A = math.asin(IN / R)
U = lambda r, a, b: float(r.uniform(a, b))


def on(t, d=0.):
    """point (x, z) of the vault, t = -1 .. 1 across, d studs into the room"""
    a = t * A
    return (R - d) * math.sin(a), ZC + (R - d) * math.cos(a)


def strip(p):
    for m in list(p.faces):
        F = []
        for f in p.faces[m]:
            lo, hi = f[0].min(0), f[0].max(0)
            inside = lo[1] > -47.4 and hi[1] < 47.4
            if lo[2] > 29.8 or (lo[2] > 24.4 and inside) or (inside and lo[2] > 22.96 and hi[2] > 24.1):
                continue
            F.append(f)
        if F:
            p.faces[m] = F
        else:
            del p.faces[m]
    return p


def arch(p, m, y0, y1, d0, d1, n=14, sides=True):
    """curved bar that follows the vault, from d0 to d1 studs into the room"""
    T = [-1 + 2 * i / n for i in range(n + 1)]
    for a, b in zip(T, T[1:]):
        (xa, za), (xb, zb) = on(a, d1), on(b, d1)
        (ua, wa), (ub, wb) = on(a, d0), on(b, d0)
        na, nb = (-math.sin(a * A), 0, -math.cos(a * A)), (-math.sin(b * A), 0, -math.cos(b * A))
        la, lb = a * A * R / 8, b * A * R / 8
        p.poly(m, [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], np.add(na, nb), [(la, 0), (lb, 0), (lb, (y1 - y0) / 8), (la, (y1 - y0) / 8)], [na, nb, nb, na])
        if sides:
            for y, s in ((y0, -1), (y1, 1)):
                p.poly(m, [(xa, y, za), (xb, y, zb), (ub, y, wb), (ua, y, wa)], (0, s, 0))


def lamp(p, y, lit):
    """round bulkhead lamp in a cage under the crown"""
    with p.at(0, y, CROWN - .75, 0, tilt=180):
        p.lathe('Rust:dark', [(1.15, -.35), (1.15, .1), (.95, .25)], 14), p.lathe('Glow' if lit else 'Glass', [(.85, .1), (.8, .55), (.5, .85), (.001, .95)], 12)
        for t in range(3):
            q = t * math.pi / 3
            c, s = math.cos(q), math.sin(q)
            p.tube('Rust:steel', [(1. * c, 1. * s, .2), (.95 * c, .95 * s, .75), (.5 * c, .5 * s, 1.12), (-.5 * c, -.5 * s, 1.12), (-.95 * c, -.95 * s, .75), (-1. * c, -1. * s, .2)], .06, 5, False)


def roof(v=0):
    p, rng = Piece('BunkerRoof%d' % v), np.random.default_rng(70 + v)
    # vault, poured in lengths of 12 with a joint under every rib
    n = 12
    T = [-1 + 2 * i / n for i in range(n + 1)]
    for a, b in zip(T, T[1:]):
        (xa, za), (xb, zb) = on(a), on(b)
        na, nb = (-math.sin(a * A), 0, -math.cos(a * A)), (-math.sin(b * A), 0, -math.cos(b * A))
        for k in range(8):
            y0, y1 = -48 + 12 * k, -36 + 12 * k
            p.poly('Concrete:old', [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], np.add(na, nb), [(a * A * R / 16 + k * .37, y0 / 16), (b * A * R / 16 + k * .37, y0 / 16), (b * A * R / 16 + k * .37, y1 / 16), (a * A * R / 16 + k * .37, y1 / 16)], [na, nb, nb, na])
    for t in (-.72, -.36, .36, .72):                        # marks of the formwork
        (x, z), (x2, z2) = on(t, .07), on(t + .012, .07)
        p.poly('Concrete', [(x, -48, z), (x2, -48, z2), (x2, 48, z2), (x, 48, z)], (-x, 0, -8))
    # beams on the column lines, haunched into the vault
    for s in (-1, 1):
        p.poly('Concrete', [(s * IN, -48, SPRING), (s * IN, 48, SPRING), (s * IN, 48, SOFFIT + .5), (s * IN, -48, SOFFIT + .5)], (-s, 0, 0))
        p.poly('Concrete', [(s * IN, -48, SOFFIT + .5), (s * IN, 48, SOFFIT + .5), (s * (IN + .5), 48, SOFFIT), (s * (IN + .5), -48, SOFFIT)], (-s, 0, -1))
        p.poly('Concrete', [(s * (IN + .5), -48, SOFFIT), (s * (IN + .5), 48, SOFFIT), (s * 12, 48, SOFFIT), (s * 12, -48, SOFFIT)], (0, 0, -1))
        for y in (-16,):                                    # steel heads on the columns
            a, b = sorted((s * 9.9, s * 12))
            p.box('Rust:dark', a, y - 2.2, SOFFIT - .35, b, y + 2.2, SOFFIT + .02, 'X' if s > 0 else 'x')
    # steel ribs with bolted feet
    for i in range(8):
        y = -42 + 12 * i
        arch(p, 'Rust:dark', y - .18, y + .18, 0, .95), arch(p, 'Rust:steel', y - .62, y + .62, .95, 1.15)
        for s in (-1, 1):
            a, b = sorted((s * IN, s * (IN - 1.25)))
            p.box('Rust:steel', a, y - .75, SOFFIT + .7, b, y + .75, SPRING + 1.0)
            for q in (-.45, .45):
                p.box('Rust:dark', *sorted((s * (IN - 1.25), s * (IN - 1.4)))[:1], y + q - .13, SOFFIT + 1.1, sorted((s * (IN - 1.25), s * (IN - 1.4)))[1], y + q + .13, SOFFIT + 1.36)
    for y, lit in ((-36, True), (-12, v == 1), (12, True), (36, v == 0)):
        lamp(p, y, lit)
    p.tube('Rust:dark', [(.35, -48, CROWN - .2), (.35, 48, CROWN - .2)], .1, 5, False)          # conduit of the lamps
    # pipes on the left beam
    for x, z, r, m in ((-9.3, 27.2, .42, 'Rust:red'), (-9.45, 26.2, .3, 'Rust:steel'), (-8.5, 28.9, .24, 'Rust:cream')):
        p.tube(m, [(x, -48, z), (x, 48, z)], r, 9, False)
        for k in range(6):
            with p.at(x, -40 + k * 16, z, 0, tilt=90):
                p.lathe('Rust:dark', [(r, -.3), (r + .16, -.3), (r + .16, .3), (r, .3)], 9)
    if v == 0:                                              # air duct with grilles
        x, z = 7.3, 28.7
        p.tube('Rust:zinc', [(x, -48, z), (x, 48, z)], 1.3, 14, False)
        for k in range(12):
            with p.at(x, -44 + k * 8, z, 0, tilt=90):
                p.lathe('Rust:steel', [(1.3, -.14), (1.46, -.14), (1.46, .14), (1.3, .14)], 14)
        for y in (-24, 0, 24):
            p.box('Rust:steel', x - .9, y - 1.4, z - 1.75, x + .9, y + 1.4, z - 1.1, 'Z')
            for q in range(5):
                p.box('Rust:dark', x - .75, y - 1.15 + q * .52, z - 1.79, x + .75, y - .93 + q * .52, z - 1.74, 'Z')
    else:                                                   # cable tray with loose cables, and the repaired breach
        for x in (6.9, 9.1):
            p.box('Rust:steel', x - .08, -48, 27.6, x + .08, 48, 28.0, 'yY')
        for k in range(32):
            p.box('Rust:steel', 6.98, -47.2 + k * 3, 27.62, 9.02, -46.9 + k * 3, 27.74, 'xX')
        for i in range(5):
            x = 7.3 + i * .36
            p.tube(('Rust:dark', 'Rust:red', 'Rust:dark', 'Rust:yellow', 'Rust:dark')[i], [(x + .1 * math.sin(k + i), -48 + 8 * k, 27.86) for k in range(13)], .13, 5, False)
        for y, l in ((-6, 5), (20, 3.4)):
            p.tube('Rust:dark', [(7.2, y - 4, 27.7), (6.9, y - 2, 27.7 - l * .7), (6.8, y, 27.7 - l), (6.9, y + 2, 27.7 - l * .7), (7.2, y + 4, 27.7)], .1, 5, False)
        for i, (t, y, w, h, m) in enumerate(((-.36, 6, .30, 4.6, 'Rust:green'), (-.1, 3.4, .26, 3.9, 'Rust:rust'), (-.16, 8.6, .32, 2.6, 'Rust:steel'))):
            d, k = .1 + .1 * i, 5                            # plates that follow the vault
            for j in range(k):
                (xa, za), (xb, zb) = on(t - w + 2 * w * j / k, d), on(t - w + 2 * w * (j + 1) / k, d)
                p.poly(m, [(xa, y - h / 2, za), (xb, y - h / 2, zb), (xb, y + h / 2, zb), (xa, y + h / 2, za)], (-xa, 0, -8))
            for j in range(9):
                for e in (-1, 1):
                    x, z = on(t - w * .94 + 2 * w * .94 * j / 8, d)
                    p.box('Rust:dark', x - .12, y + e * (h / 2 - .3) - .12, z - .12, x + .12, y + e * (h / 2 - .3) + .12, z + .05)
        for i in range(7):                                  # bent bars at the edge of the breach
            x, z = on(-.72 + i * .02, .1)
            y = 2 + i * 1.3
            p.tube('Rust:rust', [(x, y, z + .3), (x + .5, y + .1, z - .5), (x + U(rng, .7, 1.4), y + U(rng, -.6, .6), z - U(rng, 1.2, 2.3))], .07, 4)
    for i in range(9):                                      # damp, cracks, rust
        t, y = U(rng, -.55, .55), -44 + i * 10.7
        x, z = on(t, .06)
        a, k = t * A, U(rng, 2.2, 3.6)
        p.card('Decal', (x, y, z), (k * math.cos(a), 0, -k * math.sin(a)), (0, -k, 0), (9, 14, 1, 9, 3, 9, 14, 9, 3)[i], 4, both=False)
    for s, w in ((-1, 'SHELTER D7'), (1, 'SECTOR 7')):       # stencils on the beams
        for y in (-29, 31):
            with p.at(s * (IN - .03), y, SOFFIT + .72, -90 * s if s < 0 else 90 * -s):
                pass
            with p.at(s * (IN - .04), y, SOFFIT + .75, 90 if s < 0 else -90):
                text(p, 'Rust:white' if s < 0 else 'Rust:yellow', w, 1.0, 9)
    # end walls up into the vault
    for y, s in ((-47.05, 1), (46.95, -1)):
        q = [(on(t)[0], y, on(t)[1]) for t in T]
        p.poly('Stucco:white', [(-12, y, 24.6), (12, y, 24.6), (12, y, SPRING), *q[::-1], (-12, y, SPRING)], (0, s, 0))
    p.rect('Felt', -12, -48, 12, 48, 36)
    p.solid(-12, -48, SPRING + 3, 12, 48, 36)
    return p


def shutter(p, w, h, rng):
    """steel blast shutter over a window x -w/2 .. w/2, z 0 .. h, bolted to the inside of the wall (faces +y)"""
    n = max(2, round(h / 2.4))
    for i in range(n):
        z0, z1 = h * i / n, h * (i + 1) / n
        k = int(rng.integers(14))
        if k == 13 and 0 < i < n - 1:                       # a plate is gone and daylight falls through
            continue
        m = 'Rust:rust' if k == 0 else 'Rust:steel' if k < 6 else 'Rust:green'
        with p.at(U(rng, -.15, .15), 0, z0, 0, roll=U(rng, -.5, .5)):
            p.box(m, -w / 2 - .5, .05, .05, w / 2 + .5, .32, z1 - z0 - .08)
            p.box(m, -w / 2 - .5, .32, (z1 - z0) / 2 - .22, w / 2 + .5, .6, (z1 - z0) / 2 + .22)
    for x in (-w / 2 - .2, 0, w / 2 + .2):
        p.box('Rust:dark', x - .35, .3, -.7, x + .35, .85, h + .7)
        for k in range(int(h // 2) + 1):
            p.box('Rust:steel', x - .14, .85, .4 + k * 2, x + .14, .97, .68 + k * 2)
