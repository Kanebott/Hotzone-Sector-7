"""Army pieces: tank, wheeled carrier, helicopter, watchtower, radar, earth covered magazine, gate, camouflage nets, training ground."""
import math
import numpy as np
from mb import Piece
from props import prop
from works import beam, truss, corrugated, steel_window, TAU
from facade import U, block, frame, ledge

O, DK, ST = 'Rust:olive', 'Rust:dark', 'Rust:steel'


def hull(p, m, sec, y0, y1, k=1.):
    """body from a side outline sec = [(x, z)] between y0 and y1"""
    n = len(sec)
    c = (sum(a for a, _ in sec) / n, sum(b for _, b in sec) / n)
    for i in range(n):
        (a, b), (d, e) = sec[i], sec[(i + 1) % n]
        p.poly(m, [(a, y0, b), (d, y0, e), (d, y1, e), (a, y1, b)], ((a + d) / 2 - c[0], 0, (b + e) / 2 - c[1]))
    for y, s in ((y0, -1), (y1, 1)):
        p.poly(m, [(a, y, b) for a, b in sec], (0, s, 0))


def wheel(p, x, y, r, w, s, rim=O):
    with p.at(x, y, r, tilt=-90 * s):
        p.lathe(DK, [(r * .55, -w), (r * .96, -w), (r, -w * .6), (r, w * .6), (r * .96, w), (r * .6, w)], 16), p.lathe(rim, [(r * .6, w * .8), (r * .45, w * .5), (r * .2, w * .7), (0, w * .8)], 12)


@prop
def Tank(p, rng):
    """main battle tank, 26 long without the gun, front to +x"""
    for s in (-1, 1):
        a, b = sorted((s * 3.6, s * 5.8))
        T = [(-11.6, 3.2), (-10.4, 4.6), (10, 4.6), (12, 3.4), (11.4, 2), (8.6, .15), (-8.8, .15), (-11, 1.6)]
        for i in range(len(T)):                              # track with cleats
            (x0, z0), (x1, z1) = T[i], T[(i + 1) % len(T)]
            n = ((z0 - z1) * -1, 0, (x0 - x1) * 1) if 0 else ((x0 + x1) / 2, 0, (z0 + z1) / 2 - 2.4)
            p.poly(DK, [(x0, a, z0), (x1, a, z1), (x1, b, z1), (x0, b, z0)], n)
            L = math.hypot(x1 - x0, z1 - z0)
            for k in range(int(L / .75)):
                t = (k + .5) / int(L / .75)
                x, z = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
                e = np.array(n, float) / np.linalg.norm(n)
                u = np.array((x1 - x0, 0, z1 - z0)) / L * .2
                q = [(x - u[0] + e[0] * .14, a - .05, z - u[2] + e[2] * .14), (x + u[0] + e[0] * .14, a - .05, z + u[2] + e[2] * .14), (x + u[0] + e[0] * .14, b + .05, z + u[2] + e[2] * .14), (x - u[0] + e[0] * .14, b + .05, z - u[2] + e[2] * .14)]
                p.poly(ST, q, n)
        p.poly(DK, [(x, s * 5.3, z) for x, z in T], (0, s, 0))
        for i in range(6):
            wheel(p, -7.6 + i * 3.1, s * 5.35, 1.35, .3, s)
        wheel(p, -10.4, s * 5.35, 1.0, .3, s) if 0 else None
        for x, z in ((-10.2, 3.1), (10.6, 3.2)):
            with p.at(x, s * 5.4, z, tilt=-90 * s):
                p.lathe(O, [(1.15, -.3), (1.15, .3), (.5, .4), (0, .4)], 12)
        for i in range(5):                                   # side skirts, one gone
            if not (i == 2 and s < 0):
                p.box(O, -10.4 + i * 4.2, min(s * 5.86, s * 6.0), 3.0, -6.3 + i * 4.2, max(s * 5.86, s * 6.0), 5.0)
    hull(p, O, [(-12, 3.4), (-11.8, 5.6), (8, 5.6), (12.6, 3.6), (11, 1.4), (-11, 1.4)], -3.6, 3.6)
    p.box(O, -11.8, -5.9, 4.8, 9, 5.9, 5.6)
    for i in range(6):
        p.box(DK, -11 + i * .9, -3, 5.6, -10.5 + i * .9, 3, 5.75)
    R = [(4.6, -1.4), (4.6, 1.4), (2.6, 3.8), (-3, 4.2), (-6, 2.8), (-6, -2.8), (-3, -4.2), (2.6, -3.8)]            # cast turret
    for (x0, y0), (x1, y1) in zip(R, R[1:] + R[:1]):
        n = ((y1 - y0), -(x1 - x0), 0)
        n = n if n[0] * (x0 + x1 + 1.4) + n[1] * (y0 + y1) > 0 else (-n[0], -n[1], 0)
        k = .72
        p.poly(O, [(x0, y0, 5.6), (x1, y1, 5.6), (x1 * 1.04, y1 * 1.04, 6.8), (x0 * 1.04, y0 * 1.04, 6.8)], n), p.poly(O, [(x0 * 1.04, y0 * 1.04, 6.8), (x1 * 1.04, y1 * 1.04, 6.8), (x1 * k, y1 * k, 9), (x0 * k, y0 * k, 9)], (n[0], n[1], 4))
    p.poly(O, [(x * .72, y * .72, 9) for x, y in R], (0, 0, 1))
    for y in (-1.6, 1.6):
        with p.at(-1.4, y, 9):
            p.lathe(O, [(1.3, 0), (1.3, .5), (1, .7), (0, .75)], 12)
    p.tube(DK, [(-1.4, -1.6, 9.7), (-1.4, -1.6, 10.6), (2.8, -1.6, 10.9)], .16, 6), p.box(O, -2.2, -2.2, 10.2, -.8, -1.2, 11)
    p.tube(O, [(4, 0, 7.4), (8, 0, 7.5)], .62, 10), p.tube(O, [(8, 0, 7.5), (20.5, 0, 7.8)], .4, 10), p.tube(O, [(12.4, 0, 7.6), (14.8, 0, 7.66)], .62, 10), p.tube(DK, [(20.4, 0, 7.8), (20.6, 0, 7.8)], .28, 8)
    for x in (-11, -8):
        with p.at(-12.2, x * .28 + 2.6, 5.2, rot=0, tilt=90):
            pass
    p.tube(O, [(-12.4, -4.6, 5.2), (-12.4, 4.6, 5.2)], .8, 10), p.tube('Wood:bark', [(-11.4, -5.2, 6), (-1, -5.5, 6)], .32, 7)
    with p.at(3.4, -2.9, 8.2, roll=90):
        p.lathe(DK, [(.75, -.4), (.75, .3), (.6, .3)], 12), p.lathe('Glass', [(.6, .25), (0, .3)], 12)
    p.box('Rust:white', -2.4, -4.45, 7, -.6, -4.1, 8.3, '') if 0 else None
    p.solid(-12, -6, 0, 12, 6, 5.6), p.solid(-5, -3.6, 5.6, 4.4, 3.6, 9), p.solid(4, -.6, 6.8, 20.6, .6, 8.3)


@prop
def Carrier(p, rng):
    """eight wheeled armoured carrier, 26 long, front to +x, rear doors open"""
    for s in (-1, 1):
        for x in (-8.6, -3.2, 3, 8.4):
            wheel(p, x, s * 4.1, 1.9, .75, s)
    sec = [(-12, 3), (-12, 7.6), (6.4, 7.8), (9.4, 6.6), (13, 5), (12.4, 3.2), (9.6, 1.8), (-10, 1.8)]
    k = [(x, z) for x, z in sec]
    lo, hi = 3.3, 4.4
    y = lambda z: 3.2 if z < 2.4 else hi if 2.9 < z < 5.2 else 3.4                                                       # sides lean in above the middle
    n = len(k)
    for i in range(n):
        (a, b), (c, d) = k[i], k[(i + 1) % n]
        if i == 0:
            continue
        p.poly(O, [(a, -y(b), b), (c, -y(d), d), (c, y(d), d), (a, y(b), b)], ((a + c) / 2, 0, (b + d) / 2 - 4.6))
    for s in (-1, 1):
        low = [(-12, 3), (12.4, 3.2), (9.6, 1.8), (-10, 1.8)]
        p.poly(O, [(x, s * y(z), z) for x, z in low], (0, s, -.5))
        p.poly(O, [(-12, s * hi, 3), (13, s * hi, 5), (12.4, s * hi, 3.2)], (0, s, 0)), p.poly(O, [(-12, s * hi, 3), (-12, s * hi, 5), (13, s * hi, 5)], (0, s, 0))
        p.poly(O, [(-12, s * hi, 5), (13, s * hi, 5), (9.4, s * 3.4, 6.6), (6.4, s * 3.4, 7.8), (-12, s * 3.4, 7.6)], (0, s, .4))
        for x in (-9, -5, -1, 3):
            with p.at(x, s * 4.0, 6.0, tilt=-70 * s):
                p.lathe(ST, [(.45, 0), (.45, .16), (0, .2)], 9)
        p.tube(ST, [(-11, s * 3.6, 7.8), (2, s * 3.6, 7.8)], .1, 4, False), p.box(O, -7, min(s * 4.4, s * 4.8), 4.9, 4, max(s * 4.4, s * 4.8), 5.1)
        with p.at(11.6, s * 2.7, 5.9, roll=80):
            p.lathe(DK, [(.6, -.3), (.6, .3), (.5, .3)], 10), p.lathe('Glass', [(.5, .25), (0, .3)], 10)
        with p.at(-12, s * 3.3, 0, 180 + s * -112 if 0 else 0):
            pass
        with p.at(-12, s * 3.2, 3.2, 180 - s * 62):          # rear door leaf
            p.box(O, 0, -.12, 0, 3, .12, 4)
    p.box('Stucco:dark', -11.9, -3.2, 3, -11.8, 3.2, 7.4, 'X'), p.box(DK, -12.2, -4.3, 2.4, -12, 4.3, 3.1)
    with p.at(1, 0, 7.7):                                    # small turret
        p.lathe(O, [(2.3, 0), (2.1, 1.1), (1.2, 1.9), (0, 2)], 14), p.tube(DK, [(1.6, 0, 1), (7.6, 0, 1.5)], .2, 7), p.tube(DK, [(1.6, .6, 1), (5, .6, 1.2)], .1, 5)
    for x, yy in ((-5, -1.6), (-5, 1.6), (6, -1.5), (6, 1.5)):
        with p.at(x, yy, 7.72):
            p.lathe(O, [(1, 0), (1, .25), (0, .3)], 10)
    for yy in (-1.6, 1.6):
        p.poly('Glass', [(8.2, yy - 1, 7.15), (8.2, yy + 1, 7.15), (9.3, yy + 1, 6.7), (9.3, yy - 1, 6.7)], (.4, 0, 1))
    p.solid(-12, -4.8, 0, 12.6, 4.8, 7.7), p.solid(-1.6, -2, 7.7, 3.2, 2, 9.6)


@prop
def Helicopter(p, rng):
    """transport helicopter 62 long, nose to +x, floor at 3.4, side door open on -y; walkable"""
    n = 18
    S = [(-14, 2.6, 8.2, 0), (-11, 3.9, 7.6, 0), (-6, 4.5, 7.2, 1), (9, 4.5, 7.2, 1), (13, 4.2, 6.9, 0), (16.4, 3, 6.3, 0), (18, 1.2, 5.8, 0)]     # x, radius, middle z
    def ring(s, k=1.):
        x, r, z = s[:3]
        return [(x, r * k * math.sin(TAU * i / n), z - r * k * math.cos(TAU * i / n)) for i in range(n + 1)]
    for A, B_ in zip(S, S[1:]):
        a, b = ring(A), ring(B_)
        ia, ib = ring(A, .95), ring(B_, .95)
        for i in range(n):
            t = TAU * (i + .5) / n
            out = (0, math.sin(t), -math.cos(t))
            z = A[2] - A[1] * math.cos(t)
            long_ = A[0] == -6
            door = long_ and math.sin(t) < -.8
            if door:                                         # opening between x 2 and 8, small round windows besides
                for u, v in ((-6, 2), (8, 9)):
                    p.poly(O, [(u, *a[i][1:]), (v, *a[i][1:]), (v, *a[i + 1][1:]), (u, *a[i + 1][1:])], out), p.poly(O, [(u, *ia[i][1:]), (v, *ia[i][1:]), (v, *ia[i + 1][1:]), (u, *ia[i + 1][1:])], tuple(-q for q in out))
                continue
            glass = A[0] >= 13 and z > 5.4 or A[0] == 9 and .1 < math.cos(t + math.pi) < .7
            p.poly('Glass' if glass else O, [a[i], b[i], b[i + 1], a[i + 1]], ((B_[1] - A[1]) * -.3, *out[1:]))
            if not glass:
                p.poly(O, [ia[i], ib[i], ib[i + 1], ia[i + 1]], tuple(-q for q in out))
            elif i % 2:
                p.tube(O, [a[i], b[i]], .12, 4, False)
    p.poly(O, ring(S[-1])[:-1], (1, 0, 0)), p.poly(O, ring(S[0])[:-1], (-1, 0, 0)), p.poly('Stucco:olive', [(-10.4, y, z) for _, y, z in ring(S[1], .97)[:-1]], (1, 0, 0))
    for x in (2, 8):
        p.box(O, x - .15, -4.7, 4.2, x + .15, -4.2, 10.2)
    for s in (-1, 1):
        for i in range(5):
            x = -9.6 + i * 2.5 if s < 0 else -8 + i * 3.6
            if s < 0 and x > .8:
                continue
            with p.at(x, s * 4.5, 8, tilt=-90 * s):
                p.lathe(DK, [(.95, -.1), (.95, .12), (.75, .12)], 12), p.lathe('Glass', [(.75, .1), (0, .1)], 12)
        for x in (-8.6, 12.6):                               # wheels
            p.tube(ST, [(x, s * 3.4, 4.6), (x - .8, s * 5.4 if x < 0 else s * 1, 1.2)], .22, 6), wheel(p, x - .8, s * (5.7 if x < 0 else 1.3), 1.15, .35, s, ST)
        with p.at(-4, s * 5.4, 6.2, roll=90):                # outer tank
            p.lathe(O, [(0, 0), (1.1, .6), (1.3, 1.6), (1.3, 5) if s < 0 else (1.3, 9), (1.1, 6 if s < 0 else 10), (0, 6.6 if s < 0 else 10.6)], 12)
    p.rect(ST, -10, -3.2, 12.8, 3.2, 3.95), p.solid(-10, -3.4, 2.8, 13, 3.4, 3.95)
    p.solid(-11, 3.4, 3, 13, 4.5, 11), p.solid(-11, -4.5, 3, 2, -3.4, 11), p.solid(8, -4.5, 3, 13, -3.4, 11), p.solid(-11, -4, 11, 13, 4, 12), p.solid(13, -3, 3, 18, 3, 9.6), p.solid(-14, -3.4, 5, -10, 3.4, 11.6)
    for s in (-1, 1):                                        # folding benches
        for a, b in ((-9, 1.4),) if s < 0 else ((-9, 9),):
            p.box('Rust:cream', a, min(s * 3.9, s * 2.4), 5.5, b, max(s * 3.9, s * 2.4), 5.7), p.solid(a, min(s * 3.9, s * 2.6), 4, b, max(s * 3.9, s * 2.6), 5.7)
    for i in range(3):
        p.box(ST, 2.4, -5.6 + i * .5, 1.2 + i * .9, 7.6, -4.4, 1.35 + i * .9)
    p.ramp(2.4, -8.6, 0, 7.6, -4.4, 3.95, '+y')
    hull(p, O, [(-9, 11.2), (-8, 13.6), (-2, 14.6), (7, 14.2), (10.6, 12.6), (11, 11)], -2.2, 2.2)                           # engines
    for s in (-1, 1):
        with p.at(8.6, s * 1.2, 12.9, roll=90):
            p.lathe(DK, [(.9, 1.4), (1, 2.2), (.75, 2.2), (.6, 1.4)], 12)
        with p.at(-3.6, s * 2, 13, tilt=-78 * s):
            p.lathe(DK, [(.7, 0), (.8, 1.2), (.6, 1.2)], 10)
    p.tube(ST, [(0, 0, 14.4), (0, 0, 17)], .55, 8)
    with p.at(0, 0, 16.8):
        p.lathe(DK, [(1.3, -.4), (1.3, .4), (0, .6)], 12)
        for i in range(5):                                   # drooping blades, one broken off
            with p.at(rot=i * 72 + 17):
                L = 34 if i != 3 else 12
                for a, b in zip(range(0, 6), range(1, 7)):
                    x0, x1, z0, z1 = 1 + L * a / 6, 1 + L * b / 6, -2.8 * (a / 6) ** 2, -2.8 * (b / 6) ** 2
                    p.poly(DK, [(x0, -.7, z0), (x1, -.7, z1), (x1, .7, z1), (x0, .7, z0)], (0, 0, 1)), p.poly(DK, [(x0, -.7, z0 - .15), (x1, -.7, z1 - .15), (x1, .7, z1 - .15), (x0, .7, z0 - .15)], (0, 0, -1))
    p.tube(O, [(-12.6, 0, 9), (-24, 0, 10.4), (-38, 0, 11.6)], [2.6, 1.7, .9], 12)
    hull(p, O, [(-37, 11), (-43.4, 19), (-41, 19.4), (-34.6, 12.4)], -.5, .5), p.box(O, -39, -6, 11.4, -36.6, 6, 11.7), p.solid(-42, -1, 9, -14, 1, 12), p.box('Rust:yellow', -34, -1.32, 10, -33, 1.32, 12.6, 'zZxX') if 0 else None
    with p.at(-42.4, -.9, 18.2, tilt=90):
        p.lathe(ST, [(.6, -.4), (.6, .4), (0, .5)], 10)
        for i in range(3):
            with p.at(rot=i * 120 + 20):
                p.box(DK, 0, -.35, 0, 6, .35, .14)
    p.lathe(DK, [(0, 0), (0, 0)], 3) if 0 else None
    p.decal(9, (-2, -7, .05), (4, 0, 0), (0, 3, 0))


@prop
def WatchTower(p, rng):
    """wooden cabin on a steel frame, floor at 24, outside zigzag stairs on +y"""
    for x in (-5, 5):
        for y in (-5, 5):
            beam(p, 'Rust:teal' if 0 else ST, (x * 1.15, y * 1.15, 0), (x, y, 24), .45), p.box('Concrete', x * 1.15 - 1, y * 1.15 - 1, 0, x * 1.15 + 1, y * 1.15 + 1, .8, 'z'), p.solid(x * 1.1 - .5, y * 1.1 - .5, 0, x * 1.1 + .5, y * 1.1 + .5, 23)
    for s in (-1, 1):
        for z in (0, 12):
            q = 5.5
            for a, b in (((-q, s * q), (q, s * q)),) + ((((s * q, -q), (s * q, q)),)):
                beam(p, ST, (*a, z + .6), (*b, z + 12), .16), beam(p, ST, (*b, z + .6), (*a, z + 12), .16), beam(p, ST, (*a, z + 12), (*b, z + 12), .22)
    p.box('Wood:old', -8, -8, 23.4, 8, 8, 24, '', True)
    for r in range(4):
        with p.at(rot=90 * r):
            o = [(-5.4, 5.4, 28.4, 33)] + ([(-2, 2, 24, 32)] if 0 else [])
            if r == 2:
                o = [(-5.4, -2.2, 28.4, 33), (.6, 4.8, 24, 33)] if 0 else [(-4.8, -.6, 24, 33), (1.4, 5.4, 28.4, 33)]
            p.wall('x', -6, .4, -6.2, 6.2, 24, 34.4, o, 'Wood', 'Wood:old', 'Wood')
            for a, b, c, d in o:
                if c > 25:
                    with p.at((a + b) / 2, -6, c):
                        frame(p, 'Wood', -(b - a) / 2, 0, (b - a) / 2, d - c, -.3, .3, .25)
            p.poly('Rust:zinc', [(-8.4, -8.4, 34.2), (8.4, -8.4, 34.2), (0, 0, 39)], (0, -1, 1.4)), p.poly('Wood:old', [(-8.4, -8.4, 34), (8.4, -8.4, 34), (0, 0, 38.8)], (0, 1, -1.4))
            for h in (26, 27.6):
                if r != 2:
                    p.tube(ST, [(-8, -7.9, h), (8, -7.9, h)], .09, 4, False)
            p.solid(-8, -8, 24, 8, -7.8, 27.6) if r != 2 else p.solid(-8 + 8.4, -8, 24, 8, -7.8, 27.6)
    p.solid(-8, -8, 34, 8, 8, 36)
    with p.at(-6.8, -6.8, 27.6, -135, tilt=0):               # searchlight
        p.tube(ST, [(0, 0, -3.6), (0, 0, .4)], .15, 5), p.box(ST, -.9, -.2, .3, .9, .2, .6)
        with p.at(0, 0, 1.4, tilt=78):
            p.lathe(DK, [(0, -1), (.9, -.8), (1.1, .5), (.95, .5)], 12), p.lathe('Glass', [(.95, .4), (0, .5)], 12)
    # two flights on the +y side: lower one towards -x, upper one towards +x ending at the door side
    for z0, xa, xb, y in ((0, 12, -8, 14), (12, -8, 12, 10.4)):
        n = 16
        for i in range(n):
            t = (i + .5) / n
            x, z = xa + (xb - xa) * t, z0 + 12 * (i + 1) / n
            p.box('Wood:old', x - .75, y - 1.7, z - .15, x + .75, y + 1.7, z)
        p.ramp(min(xa, xb), y - 1.8, z0, max(xa, xb), y + 1.8, z0 + 12, '-x' if xb < xa else '+x')
        for d in (-1.75, 1.75):
            beam(p, ST, (xa, y + d, z0), (xb, y + d, z0 + 12), .2), beam(p, ST, (xa, y + d, z0 + 3.6), (xb, y + d, z0 + 15.6), .1)
    p.box('Wood:old', -12.4, 8.6, 11.5, -8, 15.8, 12, '', True), p.box('Wood:old', 12, 8.6, 23.5, 16, 12.2, 24, '', True) if 0 else None
    # upper flight ends at x 12, y 8.7..12.1, z 24: walkway back to the cabin
    p.box('Wood:old', 0, 7.9, 23.5, 12, 8.7, 24, '', False)
    p.box('Wood:old', 11.8, 4.2, 23.5, 16, 12.2, 24, '', True), p.box('Wood:old', 7.8, 4.2, 23.5, 12, 8, 24, '', True)
    for x, y in ((-12, 9), (-12, 15.4), (15.6, 11.8), (15.6, 4.6)):
        p.tube(ST, [(x, y, 0), (x, y, 11.6 if x < 0 else 23.6)], .25, 6, False), p.solid(x - .3, y - .3, 0, x + .3, y + .3, 11 if x < 0 else 23)
    p.tube(ST, [(16, 12.2, 27.6), (16, 4.2, 27.6), (8, 4.2, 27.6)], .1, 4, False), p.solid(15.9, 4.2, 24, 16.1, 12.2, 27.6), p.solid(8, 4, 24, 16, 4.2, 27.6) if 0 else None


def radar():
    """turning radar on a concrete house, dish 34 wide"""
    p, rng = Piece('RadarStation'), np.random.default_rng(8)
    for r in range(4):
        with p.at(rot=90 * r):
            p.wall('x', -12, 1, -12.5, 12.5, 0, 14, [(-2.2, 2.2, 0, 8.4)] if r == 0 else [(-7, -3.4, 5, 9), (3.4, 7, 5, 9)], 'Stucco:olive', 'Stucco:green', 'Concrete')
            block(p, 'Concrete', -13.2, 13.2, 14, 15.4, -12.4, -13.4, .15, U(rng)), block(p, 'Concrete', -12.5, -2.6 if r == 0 else 12.5, 0, 1.4, -12.5, -13, .1, U(rng)), block(p, 'Concrete', 2.6, 12.5, 0, 1.4, -12.5, -13, .1, U(rng)) if r == 0 else None
            for x in () if r == 0 else (-5.2, 5.2):
                with p.at(x, -12, 5):
                    steel_window(p, 3.6, 4, rng, .6, 1.4)
    p.rect('Felt', -13, -13, 13, 13, 15.42), p.rect('Stucco:white', -12, -12, 12, 12, 13.8, -1), p.solid(-13, -13, 13.8, 13, 13, 15.4), p.rect('Concrete', -11.8, -11.8, 11.8, 11.8, .06), p.solid(-12, -12, -1, 12, 12, .06)
    for x in (-6, 0, 6):                                     # electronics racks with dead screens
        p.box('Rust:teal', x - 2.6, 8, 0, x + 2.6, 11.4, 7, 'z', True)
        with p.at(x - .8, 7.98, 5, tilt=90):
            p.lathe('Stucco:dark', [(1.1, 0), (1, .2), (0, .3)], 14)
        for i in range(8):
            p.box(('Rust:yellow', 'Rust:wine', 'Rust:cream')[i % 3], x - 2.2 + (i % 4) * .5, 7.9, 1.6 + (i // 4) * .7, x - 1.9 + (i % 4) * .5, 8, 1.95 + (i // 4) * .7, 'Y')
    with p.at(0, 0, 15.4):
        p.lathe('Concrete', [(4, 0), (4, 2.4), (0, 2.4)], 16), p.lathe(O, [(2.2, 2.4), (1.6, 9), (2.4, 9.4), (2.4, 11), (0, 11)], 14), p.solid(-4, -4, 0, 4, 4, 11)
        with p.at(0, 0, 13, 200, tilt=8):
            m, k = 12, 5                                     # lattice reflector, curved
            P = lambda i, j: (-17 + 34 * i / m, 3 - 4.5 * (1 - (abs(i - m / 2) / (m / 2)) ** 2) - 0 * j, -5 + 10 * j / k * (1 - .25 * (abs(i - m / 2) / (m / 2)) ** 2) + 1.2 * (abs(i - m / 2) / (m / 2)) ** 2)
            for i in range(m + 1):
                for j in range(k + 1):
                    if i < m:
                        beam(p, ST if j % 5 else O, P(i, j), P(i + 1, j), .12 if j % 5 else .22)
                    if j < k:
                        beam(p, ST, P(i, j), P(i, j + 1), .12)
            for i in (2, 5, 7, 10):
                beam(p, O, P(i, 0), (0, 4, -3.5), .16), beam(p, O, P(i, k), (0, 4, -2), .16)
            beam(p, O, (0, 3.6, -3.4), (0, -9, -4.4), .3), p.box(O, -1, -10, -4.6, 1, -8.6, -2.6)
    p.solid(-4, -4, 26, 4, 4, 34)
    return p


def messhall():
    import town
    p, _ = town.bighall('MessHall', 84, 56, 20, 'Stucco:olive', 'Tiles:grey', 'Tiles:grey', 'works', (), 0, True, 41)
    p.rect('Tiles:sand', -41, -27, 41, 27, .03), p.solid(-42, -28, -1, 42, 28, 0)
    for x, y, c in ((-22, 6, 14), (14, -12, 4), (28, 16, 9)):
        p.decal(c, (x, y, .06), (3, 0, 0), (0, 3, 0))
    return p


def magazine():
    """earth covered ammunition store, 44 wide, 40 deep, front -y; vault 24 wide inside"""
    p, rng = Piece('Magazine'), np.random.default_rng(15)
    w, h, k = 11., 13., 10
    arc = [(w * math.cos(math.pi * i / k), 3 + (h - 3) * math.sin(math.pi * i / k)) for i in range(k + 1)]
    pts = [(w, 0)] + arc + [(-w, 0)]
    for (a, b), (c, d) in zip(pts, pts[1:]):
        p.poly('Concrete', [(a, -19, b), (c, -19, d), (c, 19, d), (a, 19, b)], (-(a + c), 0, 8 - b - d))
    p.poly('Concrete', [(a, 19, b) for a, b in pts], (0, -1, 0)), p.rect('Concrete', -w, -19, w, 19, .06), p.solid(-w, -20, -1, w, 20, .06), p.solid(-w, -18, 11.4, w, 20, 15)
    for s in (-1, 1):
        p.solid(min(s * w, s * (w + 3)), -20, 0, max(s * w, s * (w + 3)), 20, 13), p.solid(min(s * 8.6, s * w), -19, 8.4, max(s * 8.6, s * w), 19, 12)
    p.solid(-w, 19, 0, w, 22, 13)
    p.wall('x', -19.6, 1.2, -16, 16, 0, 16, [(-4, 4, 0, 10)], 'Concrete', 'Concrete', 'Concrete')                          # front with wing walls
    for s in (-1, 1):
        p.poly('Concrete', [(s * 16, -20.2, 0), (s * 26, -26, 0), (s * 26, -26, 3), (s * 16, -20.2, 16)], (-s * .5, -1, 0)), p.poly('Concrete', [(s * 16, -20.2, 16), (s * 26, -26, 3), (s * 26, -25, 3), (s * 16, -19, 16)], (s, 0, 1)), p.solid(min(s * 16, s * 26), -26, 0, max(s * 16, s * 26), -19, 6)
        with p.at(s * 4, -20.3, 0, 100 * s):                 # steel doors
            x0, x1 = (-3.9, 0) if s > 0 else (0, 3.9)
            p.box(O, x0, -.2, .2, x1, .2, 9.8)
            for z in (1.4, 5, 8.4):
                p.box(DK, x0 + .2, -.35, z, x1 - .2, .35, z + .5)
    # grown over hill
    X, Y = [-30, -23, -16, -8, 0, 8, 16, 23, 30], [-19.6, -8, 4, 16, 24, 33]
    H = lambda i, j: 0. if i in (0, 8) or j == 5 else [0, 6.6, 13.6, 16, 17, 16, 13.6, 6.6, 0][i] * (1, 1.04, 1.02, .98, .55, 0)[j] + (.5 * math.sin(i * 2.1 + j * 1.7) if j else 0)
    for i in range(8):
        for j in range(5):
            q = [(X[a], Y[b], H(a, b)) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            p.poly('Ground', q[:3], (0, 0, 1)), p.poly('Ground', [q[0], q[2], q[3]], (0, 0, 1))
    for i in range(8):
        a, b = (X[i], H(i, 0)), (X[i + 1], H(i + 1, 0))
        p.poly('Concrete' if 0 else 'Ground', [(a[0], -19.6, 0 if abs(a[0]) > 16 or abs(b[0]) > 16 else 15.9), (b[0], -19.6, 0 if abs(a[0]) > 16 or abs(b[0]) > 16 else 15.9), (b[0], -19.6, b[1]), (a[0], -19.6, a[1])], (0, -1, 0))
    for s in (-1, 1):
        p.solid(min(s * 14, s * 20), -19, 0, max(s * 14, s * 20), 26, 12), p.solid(min(s * 20, s * 26), -19, 0, max(s * 20, s * 26), 26, 5)
    p.solid(-14, 22, 0, 14, 26, 10)
    for i in range(16):
        x, y, q = rng.uniform(-18, 18), rng.uniform(-16, 20), rng.uniform(1, 1.8)
        p.card('Leaf:dry', (x, y, 17 - abs(x) * .2 + q * .7), (q, .2, 0), (0, -.1, q), 3, nrm=(0, -.3, 1))
    with p.at(6, 6, 16):
        p.tube(DK, [(0, 0, -2), (0, 0, 3), (.8, 0, 3.6)], .5, 8)
    # racks of long boxes
    for s in (-1, 1):
        for y in (-10, 2, 12):
            for z in (.06, 2.2, 4.3) if (y, s) != (2, 1) else (.06,):
                p.box(O, min(s * 6.4, s * 9.6), y - 3.6, z, max(s * 6.4, s * 9.6), y + 3.6, z + 1.9)
                for d in (-2.6, 2.4):
                    p.box(DK, min(s * 6.35, s * 6.4), y + d, z, max(s * 6.35, s * 6.4), y + d + .25, z + 1.9, 'Y' if 0 else '')
            p.solid(min(s * 6.4, s * 9.6), y - 3.6, 0, max(s * 6.4, s * 9.6), y + 3.6, 6)
    for y in (-8, 8):
        p.box('Rust:white', -.4, y - 2, 12.4, .4, y + 2, 12.8), p.box('Glow' if y > 0 else 'Stucco:white', -.3, y - 1.9, 12.3, .3, y + 1.9, 12.4, 'Z')
    return p


@prop
def GuardHouse(p, rng):
    """small guard room 14 x 12 with a big window, front -y"""
    m = 'Stucco:olive'
    p.wall('x', -5.6, .8, -7, 7, 0, 10, [(-5.6, .4, 3.4, 8), (2.2, 6, 0, 8.2)], m, 'Stucco:green', 'Concrete'), p.wall('x', 5.6, .8, -7, 7, 0, 10, [(-3, 1, 4, 8)], 'Stucco:green', m, 'Concrete')
    for s in (-1, 1):
        p.wall('y', s * 6.6, .8, -5.2, 5.2, 0, 10, [(-3, 2, 3.4, 8)], *((m, 'Stucco:green') if s < 0 else ('Stucco:green', m)), 'Concrete')
        with p.at(s * 6.6, -.5, 3.4, 90):
            steel_window(p, 5, 4.6, rng, .6, 1.7)
    with p.at(-2.6, -5.6, 3.4):
        steel_window(p, 6, 4.6, rng, .6, 2)
    with p.at(-1, 5.6, 4):
        steel_window(p, 4, 4, rng, .6, 1.4)
    p.box('Concrete', -8.4, -8.4, 10, 8.4, 6.8, 11, '', True), p.rect('Felt', -8.3, -8.3, 8.3, 6.7, 11.03), p.rect('Concrete', -6.6, -5.4, 6.6, 5.4, .06), p.solid(-7, -6, -1, 7, 6, .06)
    for i in range(6):
        block(p, 'Concrete', -7 + i * 2.33, -7 + (i + 1) * 2.33, 0, 1.2, -6, -6.4, .08, U(rng)) if not 2 < -7 + (i + .5) * 2.33 < 6.4 else None


@prop
def GateBar(p, rng):
    """red and white bar, half raised, 22 long towards +x"""
    p.box('Concrete', -1.2, -1.2, 0, 1.2, 1.2, 1, 'z'), p.box('Rust:yellow', -.8, -.8, 1, .8, .8, 4.4), p.solid(-1, -1, 0, 1, 1, 5)
    with p.at(0, 0, 4, roll=-38):
        for i in range(10):
            p.box(('Rust:white', 'Rust:wine')[i % 2], -2 + i * 2.4, -.2, -.25, .4 + i * 2.4, .2, .25, 'xX' if 0 < i < 9 else '')
        p.box(DK, -4, -.7, -.9, -2, .7, .9)


@prop
def CamoNet(p, rng):
    """net on poles 30 x 24, open below"""
    n, m = 8, 6
    H = [[8.5 + 2.4 * math.sin(math.pi * i / n) * math.sin(math.pi * j / m) + rng.uniform(-.4, .4) - (2.4 if i in (0, n) or j in (0, m) else 0) for j in range(m + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(m):
            if rng.random() < .1:
                continue
            c = ('Stucco:olive', 'Stucco:green', 'Stucco:dark', 'Stucco:olive')[int(rng.integers(4))]
            q = [(-15 + 30 * a / n, -12 + 24 * b / m, H[a][b]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            for t in (q[:3], [q[0], q[2], q[3]]):
                p.poly(c, t, (0, 0, 1)), p.poly(c, t, (0, 0, -1))
    for i in range(0, n + 1, 4):
        for j in (0, m):
            x, y = -15 + 30 * i / n, -12 + 24 * j / m
            p.tube('Wood:bark', [(x, y, 0), (x, y, H[i][j] + .3)], .2, 6), p.solid(x - .3, y - .3, 0, x + .3, y + .3, 8)
            p.tube(DK, [(x, y, H[i][j]), (x * 1.2, y * 1.3, 0)], .05, 3, False)
    p.tube('Wood:bark', [(0, 0, 0), (0, 0, H[4][3])], .25, 6), p.solid(-.3, -.3, 0, .3, .3, 9)


@prop
def ClimbWall(p, rng):
    """assault course: board wall with ropes, 16 wide"""
    for i in range(16):
        p.box('Wood:old', -8 + i, -.25, 0, -7.05 + i, .25, 9.6 + rng.uniform(-.3, .3), 'z')
    for x in (-7, 0, 7):
        beam(p, 'Wood:bark', (x, .4, 8), (x, 5, 0), .35)
    for x in (-5, -1.6, 1.8, 5.2):
        p.tube('Wood', [(x, -.3, 9.6), (x + .1, -.45, 5), (x, -.4, .4)], .1, 5)
    p.solid(-8, -.3, 0, 8, .3, 9.6)


@prop
def BarFrame(p, rng):
    """monkey bars 24 long"""
    for x in (-12, -4, 4, 12):
        for y in (-2, 2):
            p.tube('Rust:teal', [(x, y, 0), (x, y, 8.6)], .2, 6), p.solid(x - .25, y - .25, 0, x + .25, y + .25, 8.6)
    for y in (-2, 2):
        p.tube('Rust:teal', [(-12, y, 8.6), (12, y, 8.6)], .18, 6)
    for i in range(17):
        p.tube('Rust:steel', [(-12 + i * 1.5, -2, 8.6), (-12 + i * 1.5, 2, 8.6)], .1, 5, False)


@prop
def Target(p, rng):
    """shooting target: figure board on a post"""
    for x in (-.9, .9):
        p.box('Wood', x - .1, -.1, 0, x + .1, .1, 6)
    q = [(-1.6, 1.8), (1.6, 1.8), (1.6, 4.4), (.7, 5), (.7, 6.4), (-.7, 6.4), (-.7, 5), (-1.6, 4.4)]
    for s in (-1, 1):
        p.poly('Stucco:olive' if s < 0 else 'Wood', [(x, s * .15, z) for x, z in q], (0, s, 0))
    for r, m in ((1.05, 'Rust:white'), (.7, DK), (.35, 'Rust:white')):
        with p.at(0, -.16 - (1.05 - r) * .02, 3.3, tilt=90):
            p.lathe(m, [(r, 0), (0, .01)], 14)
    for _ in range(6):
        with p.at(rng.uniform(-1.1, 1.1), -.2, rng.uniform(2.2, 4.6), tilt=90):
            p.lathe(DK, [(.09, 0), (0, .01)], 6)
    p.solid(-1.6, -.2, 0, 1.6, .2, 6)


@prop
def MessTable(p, rng):
    p.box('Wood', -5, -1.4, 2.7, 5, 1.4, 2.95), p.solid(-5, -2.8, 0, 5, 2.8, 2.9)
    for x in (-4, 4):
        beam(p, ST, (x, -1.2, 0), (x, 0, 2.7), .14), beam(p, ST, (x, 1.2, 0), (x, 0, 2.7), .14)
    for s in (-1, 1):
        p.box('Wood', -5, min(s * 1.9, s * 2.8), 1.5, 5, max(s * 1.9, s * 2.8), 1.7), p.box(ST, -4, s * 2.35 - .1, 0, -3.8, s * 2.35 + .1, 1.5, 'zZ'), p.box(ST, 3.8, s * 2.35 - .1, 0, 4, s * 2.35 + .1, 1.5, 'zZ')
    for i in range(5):
        with p.at(-4 + i * 2, rng.uniform(-.9, .9), 2.95):
            p.lathe('Rust:white', [(.3, 0), (.55, .16), (.5, .16), (0, .05)], 10) if i % 2 else p.lathe('Rust:teal', [(.24, 0), (.24, .5), (0, .1)], 8)


@prop
def BunkBed(p, rng):
    """two beds one above the other, 7 long"""
    for x in (-1.6, 1.6):
        for y in (-3.4, 3.4):
            p.tube(ST, [(x, y, 0), (x, y, 6.4)], .12, 5)
    for z in (1.5, 4.8):
        p.box('Sheet', -1.5, -3.3, z, 1.5, 3.3, z + .5, '', uv=[(.52, .02), (.98, .02), (.98, .46), (.52, .46)]), p.box('Stucco:white', -1.1, 2.1, z + .5, 1.1, 3.1, z + .85, 'z')
        for y in (-3.4, 3.4):
            p.tube(ST, [(-1.6, y, z + 1.4), (1.6, y, z + 1.4)], .08, 4, False)
    if rng.random() < .8:
        p.box('Stucco:olive', -1.55, -3.35, 2.0, 1.55, .4, 2.12)
    p.solid(-1.6, -3.4, 0, 1.6, 3.4, 5.4)
