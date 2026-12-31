"""The eight rides to the maps (Config/Travel): one function per vehicle, returning its pieces. 1 unit = 1 stud, Z up, nose to +y (Roblox -Z),
ground at z = 0, the pivot of the ride in the origin. Everything is modelled where it stands in the ride, doors shut; only wheels are pieces round
their own middle, outer face to +x. All pictures are those of the maps (map/mb.py), so a ride only needs its grey meshes uploaded."""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'map'))
from mb import Piece, norm
from block_north import text
from mil import hull

TAU = 2 * math.pi
DK, ST, ZN = 'Rust:dark', 'Rust:steel', 'Rust:zinc'
RED, YE = 'Rust:wine', 'Rust:yellow'


# ---------- building blocks ----------
def tyre(name, r, w, rim, studs=0):
    """a wheel round the origin, axle along x, outer face to +x"""
    p = Piece(name)
    with p.at(roll=90):
        p.lathe(DK, [(r * .55, -w), (r * .93, -w), (r, -w * .7), (r, w * .7), (r * .93, w), (r * .62, w)], 18)
        p.lathe(rim, [(r * .62, w), (r * .60, w * .55), (r * .34, w * .4), (r * .30, w * .85), (r * .12, w), (0, w)], 14)
        p.lathe(DK, [(r * .55, -w), (0, -w)], 10)
        for i in range(6):                                   # wheel nuts
            a = TAU * i / 6
            with p.at(r * .45 * math.cos(a), r * .45 * math.sin(a), w * .45):
                p.lathe(ST, [(.09, 0), (.09, .12), (0, .14)], 6)
        for i in range(studs):                               # tread blocks, so that one sees it turn
            with p.at(rot=360 * i / studs):
                p.box(DK, r * .97, -.12, -w * .72, r * 1.045, .12, w * .72, 'x')
    return p


def side(p, s, W, y0, y1, hi, base, bands, holes=(), arches=(), inner=None, th=.22, extra=()):
    """one long side at x = s * W: columns between y0 and y1 up to hi(y), painted in bands [(z0, z1, material)], with rectangular holes (y0, y1, z0, z1)
    and round wheel arches (y, z, radius). `inner`: material of the inside face"""
    ys = {y0, y1, *extra} | {v for h in holes for v in h[:2]}
    for c, _, r in arches:
        ys |= {c + r * math.sin(math.pi / 2 * i / 5) for i in range(-5, 6)}
    ys = sorted(y for y in ys if y0 - 1e-6 <= y <= y1 + 1e-6)
    for a, b in zip(ys, ys[1:]):
        if b - a < 1e-4:
            continue
        m = (a + b) / 2
        low = [base, base]
        for c, z, r in arches:
            if abs(m - c) < r:
                low = [z + math.sqrt(max(0, r * r - (v - c) ** 2)) for v in (a, b)]
        top = hi(a), hi(b)
        for z0, z1, mat in bands:
            free = [(z0, z1)]
            for h in holes:
                if h[0] < m < h[1]:
                    free = [q for u, v in free for q in ((u, min(v, h[2])), (max(u, h[3]), v)) if q[1] - q[0] > 1e-6]
            for u, v in free:
                q = [max(u, low[0]), max(u, low[1])]
                r = [max(min(v, top[0]), q[0]), max(min(v, top[1]), q[1])]
                if r[0] - q[0] < 1e-4 and r[1] - q[1] < 1e-4:
                    continue
                p.poly(mat, [(s * W, a, q[0]), (s * W, b, q[1]), (s * W, b, r[1]), (s * W, a, r[0])], (s, 0, 0))
                if inner:
                    p.poly(inner, [(s * (W - th), a, q[0]), (s * (W - th), b, q[1]), (s * (W - th), b, r[1]), (s * (W - th), a, r[0])], (-s, 0, 0))
    for a, b, c, d in holes:                                 # the thickness round a hole
        for P, n in (([(a, c), (a, d)], (0, 1, 0)), ([(b, c), (b, d)], (0, -1, 0)), ([(a, c), (b, c)], (0, 0, 1)), ([(a, d), (b, d)], (0, 0, -1))):
            (u, v), (g, h) = P
            p.poly(DK, [(s * W, u, v), (s * W, g, h), (s * (W - th), g, h), (s * (W - th), u, v)], n)
    for c, z, r in arches:                                   # dark wheel house and a lip round it
        q = [(c + r * math.cos(math.pi * i / 8), z + r * math.sin(math.pi * i / 8)) for i in range(9)]
        for (a, b), (d, e) in zip(q, q[1:]):
            p.poly('Stucco:dark', [(s * W, a, b), (s * (W - 1.7), a, b), (s * (W - 1.7), d, e), (s * W, d, e)], (0, c - (a + d) / 2, z - (b + e) / 2))
        p.poly('Stucco:dark', [(s * (W - 1.7), a, b) for a, b in q], (s, 0, 0))
        p.tube(DK, [(s * (W + .03), a, b) for a, b in q], .1, 4, False)


def windows(p, s, W, L, frame=DK, bar=False, th=.1):
    """glass and rubber seals for holes (y0, y1, z0, z1) of a side"""
    x = s * (W - .08)
    for a, b, c, d in L:
        p.poly('Glass', [(x, a, c), (x, b, c), (x, b, d), (x, a, d)], (s, 0, 0))
        q = [(s * (W + .02), a, c), (s * (W + .02), b, c), (s * (W + .02), b, d), (s * (W + .02), a, d)]
        p.tube(frame, q + q[:1], .08, 4, False)
        if bar:                                              # the upper part can be slid down
            p.box(frame, min(x, x + s * .09), a, d - (d - c) * .36, max(x, x + s * .09), b, d - (d - c) * .36 + .12, 'yY')


def vault(p, m, prof, y0, y1, inner=None, drop=.15):
    """roof from a cross section [(x, z)]"""
    for (a, b), (c, d) in zip(prof, prof[1:]):
        n = (b - d, 0, c - a) if c > a else (d - b, 0, a - c)
        n = np.array(n, float) * (1 if n[2] >= 0 else -1)
        if abs(n[2]) < 1e-6:
            n = np.array((np.sign(a), 0, 0), float)
        p.poly(m, [(a, y0, b), (c, y0, d), (c, y1, d), (a, y1, b)], n)
        if inner:
            p.poly(inner, [(a, y0, b - drop), (c, y0, d - drop), (c, y1, d - drop), (a, y1, b - drop)], -n)


def headlamp(p, x, y, z, r=.6, s=1, lit=True, rim=ST):
    with p.at(x, y, z, tilt=-90 * s):
        p.lathe(rim, [(r * 1.15, -.25), (r * 1.15, .1), (r, .16), (r * .92, .06)], 14)
        p.lathe('Glow' if lit else 'Glass', [(r * .92, .07), (r * .5, .15), (0, .18)], 12)


def star(p, m, c, r, s):
    """five-pointed star on a side facing s * x"""
    P = [(c[0], c[1] + r * k * math.sin(TAU * i / 10), c[2] + r * k * math.cos(TAU * i / 10)) for i in range(10) for k in (1 if i % 2 == 0 else .4,)]
    for i in range(10):
        p.poly(m, [c, P[i], P[(i + 1) % 10]], (s, 0, 0))


def slats(p, m, x0, x1, y, z0, z1, n, s=1, d=.12):
    """horizontal grille bars on a front at y"""
    for i in range(n):
        z = z0 + (z1 - z0) * (i + .25) / n
        p.box(m, x0, min(y, y + s * d), z, x1, max(y, y + s * d), z + (z1 - z0) / n * .5, 'Y' if s < 0 else 'y')


def bench(p, x0, x1, y0, y1, z, m='Wood:brown', leg=ST, floor=0., back=None):
    """planks on legs; back = (side, height)"""
    n = 3
    for i in range(n):
        a = x0 + (x1 - x0) * i / n
        p.box(m, a + .03, y0, z - .16, a + (x1 - x0) / n - .03, y1, z)
    k = max(2, int((y1 - y0) / 4) + 1)
    for i in range(k):
        y = y0 + .3 + (y1 - y0 - .6) * i / (k - 1)
        p.box(leg, x0 + .1, y - .08, floor, x1 - .1, y + .08, z - .16, 'zZ')
    if back:
        s, h = back
        x = x1 if s > 0 else x0
        for i in range(2):
            p.box(m, min(x, x - s * .12), y0, z + .35 + i * h * .5, max(x, x - s * .12), y1, z + .35 + i * h * .5 + h * .36)


def person_seat(p, x, y, z, floor, m='Stucco:brown', w=1.0, face=1, high=2.):
    """upholstered double seat, its top at z; sits looking to face * y"""
    p.box(m, x - w, y - .75, z - .4, x + w, y + .85, z)
    a, b = sorted((y - face * .8, y - face * 1.12))
    p.box(m, x - w, a, z - .3, x + w, b, z + high), p.box(ST, x - w - .04, a - .04, z + high, x + w + .04, b + .04, z + high + .1)
    for d in (-.75, .75):
        p.box(ST, x + d * w - .07, y - .5, floor, x + d * w + .07, y + .5, z - .4, 'zZ')


def grab(p, pts, r=.07, m=ST):
    p.tube(m, pts, r, 5, False)


# ---------- army truck ----------
def truck():
    O, C = 'Rust:olive', 'Stucco:olive'
    p, tail = Piece('TrvTruck'), Piece('TrvTruckTail')
    for s in (-1, 1):                                        # frame
        p.box(DK, min(s * .9, s * 1.5), -12.7, 1.9, max(s * .9, s * 1.5), 12.6, 2.8)
    for y in (-9.2, -5, 10):
        p.tube(DK, [(-2.6, y, 1.7), (2.6, y, 1.7)], .32, 6)
        with p.at(0, y, 1.7, roll=90):
            p.lathe(DK, [(.3, -.7), (.85, -.35), (.85, .35), (.3, .7)], 10)
    # bed
    p.box(O, -4, -13, 3.05, 4, 4.4, 3.42), p.rect('Wood:old', -3.8, -12.9, 3.8, 4.3, 3.5)
    for i in range(6):
        p.box(DK, -3.9, -12.2 + i * 3.1, 2.8, 3.9, -11.9 + i * 3.1, 3.05, 'Z')
    for s in (-1, 1):
        x0, x1 = sorted((s * 3.82, s * 4.0))
        p.box(O, x0, -13, 3.42, x1, 4.4, 5.7)
        for i in range(7):
            y = -12.8 + i * 2.82
            a, b = sorted((s * 4.0, s * 4.14))
            p.box(O, a, y, 3.1, b, y + .3, 5.7)
        for z in (3.62, 5.45):
            a, b = sorted((s * 4.0, s * 4.1))
            p.box(O, a, -13, z, b, 4.4, z + .16)
        a, b = sorted((s * 1.95, s * 3.5))
        bench(p, a, b, -12, 3.6, 4.8, floor=3.5)
        for i in range(3):                                   # back rest of slats
            q = sorted((s * 3.72, s * 3.82))
            p.box('Wood', q[0], -12, 5.95 + i * .55, q[1], 3.6, 6.3 + i * .55)
    p.box(O, -4, 4.1, 3.42, 4, 4.4, 5.7)
    # canvas on hoops, open at the back
    k = 10
    arc = [(-4.06, 5.6), (-4.02, 8.2)] + [(-3.95 * math.cos(math.pi * i / k), 8.4 + 1.9 * math.sin(math.pi * i / k)) for i in range(1, k)] + [(4.02, 8.2), (4.06, 5.6)]
    N = [norm((x, 0, max(0, z - 7.6) * 1.8)) for x, z in arc]
    rows = [-12.9 + 17.2 * i / 12 for i in range(13)]        # sags a little between the hoops
    sag = lambda j: .10 if j % 2 else 0
    for j, (y0, y1) in enumerate(zip(rows, rows[1:])):
        for i in range(len(arc) - 1):
            P = [np.array((arc[g][0], y, arc[g][1])) - N[g] * sag(e) for g, y, e in ((i, y0, j), (i + 1, y0, j), (i + 1, y1, j + 1), (i, y1, j + 1))]
            n = N[i] + N[i + 1]
            p.poly(C, P, n, nrm=[N[i], N[i + 1], N[i + 1], N[i]])
            p.poly('Stucco:dark', [v - n * .03 for v in P], -n, nrm=[-N[i], -N[i + 1], -N[i + 1], -N[i]])
    p.poly(C, [(x, 4.3, z) for x, z in arc], (0, 1, 0)), p.poly('Stucco:dark', [(x, 4.25, z) for x, z in arc], (0, -1, 0))
    for y in rows[::2]:
        p.tube(ST, [(x * .975, y, z - .06) for x, z in arc], .07, 4, False)
    p.tube(C, [(-3.7, -12.95, 9.45), (-2, -13.02, 9.95), (0, -13.05, 10.05), (2, -13.02, 9.95), (3.7, -12.95, 9.45)], .32, 7)                    # rolled up flap
    for x in (-2.4, 0, 2.4):
        p.box(DK, x - .1, -13.42, 9.4, x + .1, -12.7, 10.4)
    for s in (-1, 1):                                        # lashing
        for i in range(8):
            p.tube('Stucco:sand', [(s * 4.12, -12 + i * 2.1, 6.3), (s * 4.2, -11.6 + i * 2.1, 5.5)], .04, 3, False)
    # cab
    hi = lambda y: float(np.interp(y, (4.7, 8.6, 9.3), (8.4, 8.4, 6.0)))
    door = (5.5, 8.0, 5.9, 7.9)
    for s in (-1, 1):
        side(p, s, 3.8, 4.7, 9.3, hi, 3.0, [(2.4, 9, O)], [door], inner=DK, extra=(8.6,)), windows(p, s, 3.8, [door])
        for y in (5.2, 8.45):
            q = sorted((s * 3.8, s * 3.84))
            p.box(DK, q[0], y, 3.1, q[1], y + .05, 8.2)
        q = sorted((s * 3.8, s * 3.95))
        p.box(ST, q[0], 5.5, 5.2, q[1], 6.1, 5.32), star(p, 'Rust:cream', (s * 3.86, 6.85, 4.5), .95, s)
        q = sorted((s * 3.0, s * 4.1))
        p.box(DK, q[0], 5.0, 2.2, q[1], 7.8, 2.36), p.box(DK, q[0] + .1, 5.2, 2.36, q[0] + .2, 7.6, 3)                                          # step
        grab(p, [(s * 3.85, 8.9, 5.6), (s * 4.9, 9.2, 6.0), (s * 4.95, 9.2, 7.8), (s * 3.85, 8.6, 7.9)], .05)
        p.box(DK, min(s * 4.6, s * 5.2), 9.12, 6.2, max(s * 4.6, s * 5.2), 9.24, 7.7)                                                          # mirror
        # wings over the front wheels
        W = [(7.7, 2.9), (8.3, 3.75), (9.2, 4.15), (11.2, 4.15), (12.3, 3.6), (12.75, 2.8)]
        a, b = sorted((s * 1.9, s * 4.1))
        for (u, v), (g, h) in zip(W, W[1:]):
            n = np.array((0, v - h, g - u))
            p.poly(O, [(a, u, v), (b, u, v), (b, g, h), (a, g, h)], n), p.poly(DK, [(a, u, v - .1), (b, u, v - .1), (b, g, h - .1), (a, g, h - .1)], -n)
            p.poly(O, [(s * 4.1, u, v), (s * 4.1, g, h), (s * 4.1, g, h - .4), (s * 4.1, u, v - .4)], (s, 0, 0))
        headlamp(p, s * 3.1, 12.55, 4.3, .5), p.box(DK, s * 3.1 - .1, 11.9, 3.7, s * 3.1 + .1, 12.4, 4.2)
        p.box('Rust:amber', s * 3.8 - .2, 12.0, 4.0, s * 3.8 + .2, 12.35, 4.35)
        with p.at(s * 3.05, 3.4 if s < 0 else 1.6, 2.1, tilt=90):                                                                             # tanks
            p.lathe(O, [(0, 0), (.75, .05), (.8, .2), (.8, 2.9), (.75, 3.05), (0, 3.1)], 12)
        for i in range(2):                                   # jerrycans
            y = -2.2 + i * 1.1 if s > 0 else -1.6
            if s > 0 or i == 0:
                q = sorted((s * 3.2, s * 4.05))
                p.box(O, q[0], y, 1.6, q[1], y + .85, 2.95)
        q = sorted((s * 2.3, s * 4.0))
        p.box(DK, q[0], -11.65, .9, q[1], -11.55, 3.05), p.box(DK, q[0], -2.7, 1.3, q[1], -2.6, 3.05)                                           # mud flaps
        p.box(RED, s * 3.4 - .3, -13.1, 2.45, s * 3.4 + .3, -12.9, 2.85), p.box(YE, s * 2.7 - .2, -13.1, 2.45, s * 2.7 + .2, -12.9, 2.85)
    p.poly(O, [(-3.8, 4.7, 3), (3.8, 4.7, 3), (3.8, 4.7, 8.4), (-3.8, 4.7, 8.4)], (0, -1, 0)), p.box(DK, -1.6, 4.62, 6.3, 1.6, 4.7, 7.6, 'Y')
    p.box(O, -3.95, 4.5, 8.4, 3.95, 9.0, 8.75), p.box(O, -3.4, 5, 8.75, 3.4, 8.5, 8.9, 'z')
    p.poly(O, [(-3.8, 9.3, 3), (3.8, 9.3, 3), (3.8, 9.3, 6.0), (-3.8, 9.3, 6.0)], (0, 1, 0))
    for a, b in ((-3.55, -.12), (.12, 3.55)):                # split windscreen
        q = [(a, 9.26, 6.12), (b, 9.26, 6.12), (b, 8.66, 8.2), (a, 8.66, 8.2)]
        p.poly('Glass', q, (0, 1, .3)), p.tube(DK, q + q[:1], .1, 4, False)
        p.tube(DK, [((a + b) / 2 + .6, 9.38, 6.1), ((a + b) / 2 - .5, 9.12, 7.4)], .04, 3, False)
    for x in (-3.68, 0, 3.68):
        p.tube(O, [(x, 9.28, 6.0), (x, 8.62, 8.4)], .14, 4, False)
    p.rect('Stucco:dark', -3.6, 4.8, 3.6, 9.2, 3.2), p.box('Stucco:brown', -3.2, 5.0, 4.4, 3.2, 6.4, 4.9), p.box('Stucco:brown', -3.2, 4.85, 4.9, 3.2, 5.2, 7)
    p.box(DK, -3.6, 8.7, 5.4, 3.6, 9.2, 6.05), p.rect(DK, -3.7, 4.8, 3.7, 8.7, 8.3, -1)
    hull_y(p, O, [(9.2, 3.1), (9.2, 6.1), (11.9, 5.85), (12.45, 5.5), (12.5, 3.1)], -1.95, 1.95)                                              # bonnet
    for s in (-1, 1):
        for i in range(5):
            q = sorted((s * 1.95, s * 2.02))
            p.box(DK, q[0], 9.8 + i * .42, 4.6, q[1], 10.0 + i * .42, 5.4)
    p.box(DK, -1.6, 12.5, 3.3, 1.6, 12.55, 5.35, 'y')
    for i in range(8):
        p.box(O, -1.55 + i * .42, 12.5, 3.3, -1.4 + i * .42, 12.72, 5.35, 'y')
    p.box(ST, -4.1, 12.75, 2.0, 4.1, 13.1, 2.75)
    for x in (-2.9, 2.9):
        for a, b in (((x, 13.1, 2.6), (x, 13.15, 5.2)), ((x, 13.15, 5.2), (x * .3, 13.1, 5.2))):
            grab(p, [a, b], .08, DK)
    for x in (-1.6, 1.6):
        p.box(DK, x - .15, 13.1, 2.1, x + .15, 13.5, 2.6)
    for x in (-2.2, 2.2):                                    # lamps on the roof
        headlamp(p, x, 8.9, 9.2, .4, lit=False, rim=DK)
    p.tube(DK, [(2.6, -9, 2.4), (2.9, -13.3, 2.2)], .2, 7)
    p.box('Rust:cream', -1.1, -13.12, 2.2, 1.1, -13.0, 2.8), p.box('Glow', -.35, -10.2, 9.75, .35, -9, 9.95)
    # tailgate, hinged at (0, 3.5) on y = -13
    tail.box(O, -3.5, -13.12, 3.52, 3.5, -12.92, 5.5)
    for x in (-3.3, -1.1, 1.1, 3.3):
        tail.box(O, x - .14, -13.26, 3.56, x + .14, -13.12, 5.46, 'Y')
    tail.box(O, -3.5, -13.22, 5.3, 3.5, -13.12, 5.5, 'Y'), tail.box(DK, -.9, -13.4, 3.7, .9, -13.26, 3.85), star(tail, 'Rust:cream', (0, 0, 0), 0, 1)
    for x in (-.8, .8):
        tail.box(DK, x - .06, -13.35, 3.8, x + .06, -13.25, 4.6)
    w = tyre('TrvWheelTruck', 1.7, .62, O, 16)
    return dict(ride=[p], doors=dict(DoorTail=(tail, (0, -13, 3.5), 'x')), wheels=[(w, x, y, 1.7) for x in (-3.3, 3.3) for y in (10, -5, -9.2)])


def hull_y(p, m, sec, x0, x1):
    """body from a side outline [(y, z)] between x0 and x1"""
    n = len(sec)
    c = (sum(a for a, _ in sec) / n, sum(b for _, b in sec) / n)
    for i in range(n):
        (a, b), (d, e) = sec[i], sec[(i + 1) % n]
        nn = np.array((0, b - e, d - a), float)
        nn *= 1 if nn @ (0, (a + d) / 2 - c[0], (b + e) / 2 - c[1]) >= 0 else -1
        p.poly(m, [(x0, a, b), (x0, d, e), (x1, d, e), (x1, a, b)], nn)
    for x, s in ((x0, -1), (x1, 1)):
        p.poly(m, [(x, a, b) for a, b in sec], (s, 0, 0))


# ---------- school bus ----------
def bus():
    Y, B = YE, DK
    p, leaf = Piece('TrvBus'), Piece('TrvBusDoor')
    W, L, top = 4., 17., 7.95
    arches = [(6.4, 1.7, 2.05), (-10.4, 1.7, 2.05)]
    door = (9.7, 12.3, 2.5, 8.0)
    bands = [(1.2, 3.4, Y), (3.4, 3.65, B), (3.65, 4.7, Y), (4.7, 4.9, B), (4.9, 9, Y)]
    hi = lambda y: top
    glass = [(-16 + i * 3.18, -13.2 + i * 3.18, 5.15, 7.5) for i in range(8)]
    for s in (-1, 1):
        G = glass + ([(9.9, 12.1, 5.15, 7.5), (12.9, 15.9, 4.95, 7.5)] if s < 0 else [(12.9, 15.9, 4.95, 7.5)])
        side(p, s, W, -L, L - .5, hi, 1.2, bands, G + ([door] if s > 0 else []), arches, inner='Rust:cream'), windows(p, s, W, G, bar=True)
        for z in (2.3, 4.0):                                 # rub rails
            q = sorted((s * W, s * (W + .1)))
            for a, b in ((-L, -12.5), (-8.3, 4.3), (8.5, 9.6), (12.4, 16)):
                p.box(B, q[0], a, z, q[1], b, z + .14)
        p.box(RED, s * 3.4 - .35, -L - .12, 3.7, s * 3.4 + .35, -L, 4.6, 'Y'), p.box('Rust:amber', s * 3.4 - .35, -L - .12, 2.9, s * 3.4 + .35, -L, 3.5, 'Y')
        headlamp(p, s * 3.0, L + .02, 3.0, .52), p.box('Rust:amber', s * 3.0 - .4, L, 3.8, s * 3.0 + .4, L + .1, 4.1, 'y')
        for y0 in (L - 1, -L + 1):                           # flashers on the roof
            for x, m in ((2.5, 'Rust:amber'), (1.4, RED)):
                d = 1 if y0 > 0 else -1
                with p.at(s * x, y0 + d * .35, 9.15, tilt=-90 * d):
                    p.lathe(B, [(.5, -.5), (.5, .1), (.4, .1)], 12), p.lathe(m, [(.4, .05), (.2, .16), (0, .18)], 10)
        grab(p, [(s * 4.0, 16, 6.9), (s * 5.1, 17.0, 7.2), (s * 5.1, 17.1, 6.6)], .06, B), p.box(B, s * 5.1 - .35, 17.05, 4.9, s * 5.1 + .35, 17.2, 6.6)
        for i in range(4):                                   # seats
            y = 7 - i * 4.4 if s < 0 else 7 - i * 4.
            person_seat(p, s * 2.45, {(-1, 1): 2, (1, 1): 3}.get((s, i), 7 if i == 0 else y - (1. if s < 0 else 0)), 3.9, 2.5, 'Stucco:green', 1.25)
    # front and back
    for y, s in ((L, 1), (-L, -1)):
        q = lambda x0, x1, z0, z1, m, d=0: p.poly(m, [(x0, y + d * s, z0), (x1, y + d * s, z0), (x1, y + d * s, z1), (x0, y + d * s, z1)], (0, s, 0))
        w0 = 4.95
        q(-W, W, 1.2, w0, Y), q(-W, W, 3.4, 3.65, B, .03) if s < 0 else None
        if s > 0:                                            # windscreen leans back half a stud
            for a, b in ((-3.75, -.1), (.1, 3.75)):
                g = [(a, L - .02, w0 + .1), (b, L - .02, w0 + .1), (b, L - .48, 7.7), (a, L - .48, 7.7)]
                p.poly('Glass', g, (0, 1, .1)), p.tube(B, g + g[:1], .1, 4, False)
                p.tube(B, [((a + b) / 2 + .8, L + .1, w0 + .1), ((a + b) / 2 - .4, L - .2, 6.7)], .045, 3, False)
            for x in (-3.88, 0, 3.88):
                p.tube(Y, [(x, L - .1, w0), (x, L - .55, 7.95)], .16, 4, False)
            for t in (-1, 1):                                # the sliver between side and front
                p.poly(Y, [(t * W, L - .5, 1.2), (t * W, L, 1.2), (t * W, L, w0), (t * W, L - .5, w0)], (t, 0, 0)), p.poly('Glass', [(t * W, L - .5, w0), (t * W, L, w0), (t * W, L - .5, 7.8)], (t, 0, 0))
        else:
            for a, b, c, d, m in ((-W, W, 7.6, top, Y), (-W, -3.5, w0, 7.6, Y), (3.5, W, w0, 7.6, Y), (-.3, .3, w0, 7.6, Y)):
                q(a, b, c, d, m)
            for a, b in ((-3.5, -.3), (.3, 3.5)):
                q(a, b, w0, 7.6, 'Glass', -.05), p.tube(B, [(a, y - .02, w0), (b, y - .02, w0), (b, y - .02, 7.6), (a, y - .02, 7.6), (a, y - .02, w0)], .08, 4, False)
            slats(p, B, -2.4, 2.4, y, 1.9, 3.2, 6, -1)
        p.box(B, -W - .1, min(y, y + s * .5), 1.1, W + .1, max(y, y + s * .5), 1.9)
    slats(p, ST, -2.1, 2.1, L, 2.2, 3.5, 6), p.box('Rust:cream', -.9, L + .5, 1.3, .9, L + .55, 1.75, 'y'), p.box('Rust:cream', -.9, -L - .55, 1.3, .9, -L - .5, 1.75, 'Y')
    prof = [(-W, top), (-3.7, 8.55), (-2.8, 8.95), (-1.2, 9.1), (1.2, 9.1), (2.8, 8.95), (3.7, 8.55), (W, top)]
    vault(p, Y, prof, -L, L - .5, 'Rust:cream')
    for y, s in ((L - .5, 1), (-L, -1)):
        p.poly(Y, [(x, y, z) for x, z in prof], (0, s, 0)), p.poly('Rust:cream', [(x, y - s * .06, z - .02) for x, z in prof], (0, -s, 0))
    for y in (-12.5, -4, 4.5):
        p.box(ST, -.9, y - .9, 9.05, .9, y + .9, 9.35, 'z')
    # inside
    p.rect('Rust:dark', -3.8, -16.8, 3.8, 16.4, 2.5), p.rect(DK, -3.9, -16.9, 3.9, 16.9, 1.25, -1), p.box(ST, -.9, -16, 2.5, .9, 9.6, 2.53)
    for x in (-1.25, 1.25):
        grab(p, [(x, -15.5, 8.2), (x, 13, 8.2)], .06)
        for y in (-12, -4, 4.4):
            grab(p, [(x, y, 2.5), (x, y, 8.6)], .06)
    for y in (-10, -2, 6, 12):
        p.box('Glow', -.45, y - .9, 8.72, .45, y + .9, 8.82)
    p.box(DK, -3.8, 14.9, 2.5, 3.6, 16.4, 4.9), p.box('Stucco:brown', -3.2, 11.6, 3.2, -1.2, 13.2, 3.9), p.box('Stucco:brown', -3.2, 11.3, 3.9, -1.2, 11.65, 6.4)
    with p.at(-2.2, 14.6, 5.0, tilt=40):
        p.tube(DK, [(.85 * math.cos(TAU * i / 12), .85 * math.sin(TAU * i / 12), 0) for i in range(13)], .08, 5, False), p.box(DK, -.8, -.07, -.06, .8, .07, .04)
    p.box('Rust:cream', -3.7, 11, 2.5, -.9, 11.12, 6), p.box(ST, 1.3, 9.2, 2.5, 3.7, 9.32, 5.4)
    p.box(DK, 2.7, 9.7, 1.5, 4, 12.3, 1.7, 'z'), p.tube(DK, [(-2.5, -13, 1.2), (-2.5, -17.6, 1.1)], .2, 7)
    # the door: two folding halves with glass, in a frame, sliding forward outside
    x = W + .05
    for a, b in ((9.72, 10.98), (11.02, 12.28)):
        for y0, y1, z0, z1 in ((a, b, 2.5, 3.1), (a, b, 5.2, 5.4), (a, b, 7.75, 8), (a, a + .16, 3.1, 7.75), (b - .16, b, 3.1, 7.75)):
            leaf.box(Y, x, y0, z0, x + .16, y1, z1)
        for z0, z1 in ((3.1, 5.2), (5.4, 7.75)):
            leaf.poly('Glass', [(x + .08, a + .16, z0), (x + .08, b - .16, z0), (x + .08, b - .16, z1), (x + .08, a + .16, z1)], (1, 0, 0))
    leaf.box(B, x - .02, 10.97, 2.5, x + .2, 11.03, 8)
    w = tyre('TrvWheelBus', 1.7, .55, 'Rust:cream')
    return dict(ride=[p], doors=dict(DoorFront=(leaf, (4, 11, 2.5), 'z')), wheels=[(w, x, y, 1.7) for x in (-3.4, 3.4) for y in (6.4, -10.4)], signs=[('TrvSignSchool', ['SCHOOL BUS'], 5.6, .95, YE, DK, [(0, 17.02 - .5, 8.45, 180), (0, -17.05, 8.4, 0)])])


# ---------- ambulance ----------
def ambulance():
    M, G = 'Rust:white', 'Rust:teal'
    p, dl, dr = Piece('TrvAmbulance'), Piece('TrvAmbulanceDoorL'), Piece('TrvAmbulanceDoorR')
    W, L = 4., 11.
    P = [(-11, 8.8), (5.0, 8.8), (5.6, 8.6), (8.0, 5.3), (10.4, 4.7), (10.9, 4.2), (11, 3.6)]                                                   # roof line, windscreen, bonnet
    hi = lambda y: float(np.interp(y, [a for a, _ in P], [b for _, b in P]))
    arches = [(7.4, 1.5, 1.85), (-6.3, 1.5, 1.85)]
    cab = [(3.4, 5.9, 5.2, 7.7)]
    G2 = [(-3.6, -.4, 5.6, 7.7)]
    for s in (-1, 1):
        side(p, s, W, -L, L, hi, 1.2, [(1.2, 3.7, M), (3.7, 4.5, G), (4.5, 9, M)], cab + G2, arches, inner='Rust:cream', extra=[a for a, _ in P]), windows(p, s, W, cab + G2)
        q = sorted((s * W, s * (W + .03)))
        for y in (2.9, 6.3):
            p.box(DK, q[0], y, 1.4, q[1], y + .05, 8.3)
        p.box(ST, q[0], 3.3, 4.55, q[1] + s * .1 if s > 0 else q[1], 3.9, 4.7) if s > 0 else p.box(ST, q[0] - .1, 3.3, 4.55, q[1], 3.9, 4.7)
        cross(p, s, W + .04, -7.6, 6.6, 1.05)
        headlamp(p, s * 2.9, 11, 3.3, .55), p.box('Rust:amber', s * 3.7 - .25, 10.95, 2.6, s * 3.7 + .25, 11.08, 3.0, 'y')
        grab(p, [(s * 4, 6.5, 5.5), (s * 5.0, 7.0, 5.8), (s * 5.0, 7.0, 6.9), (s * 4, 6.3, 7.1)], .05, DK), p.box(DK, s * 5.0 - .4, 6.95, 5.6, s * 5.0 + .4, 7.1, 7.1)
        p.box(RED, s * 3.6 - .3, -11.12, 1.75, s * 3.6 + .3, -11, 2.35, 'Y')
        # beacons
        with p.at(s * 2.4, 4, 9.5):
            p.lathe(DK, [(.85, -.05), (.85, .15), (.7, .15)], 14), p.lathe(RED if s < 0 else 'Rust:blue', [(.68, .15), (.68, .9), (.45, 1.2), (0, 1.25)], 14)
        bench(p, *sorted((s * 1.75, s * 3.4)), -10, 1.2, 3.9, 'Rust:teal', ST, 2.5, (s, 1.6))
    p.box(ST, -3.5, 3.3, 9.0, 3.5, 4.7, 9.45), p.box('Glow', -1.3, 3.5, 9.45, 1.3, 4.5, 9.8)
    prof = [(-W, 8.8), (-3.6, 9.05), (-2.4, 9.15), (2.4, 9.15), (3.6, 9.05), (W, 8.8)]
    vault(p, M, prof, -L, 5.0, 'Rust:cream')
    for y, s in ((-L, -1), (5.0, 1)):
        p.poly(M, [(x, y, z) for x, z in prof], (0, s, 0))
    for (a, b), (c, d) in zip(P[1:], P[2:]):                 # front, piece by piece
        g = (a, c) == (5.6, 8.0)
        p.poly(M if not g else DK, [(-W, a, b), (W, a, b), (W, c, d), (-W, c, d)], (0, b - d, c - a))
        if g:
            f = lambda k, x: (x, a + (c - a) * k + .04, b + (d - b) * k + .04)
            q = [f(.08, -3.6), f(.08, 3.6), f(.94, 3.75), f(.94, -3.75)]
            p.poly('Glass', q, (0, b - d, c - a)), p.tube(DK, q + q[:1], .09, 4, False), p.tube(DK, [f(.95, 1.6), f(.4, .2)], .05, 3, False), p.tube(DK, [f(.95, -1.2), f(.4, -2.4)], .05, 3, False)
    p.poly(M, [(-W, L, 1.2), (W, L, 1.2), (W, L, 3.6), (-W, L, 3.6)], (0, 1, 0)), p.box(DK, -2.1, L, 2.4, 2.1, L + .03, 4.0 - .4, 'y'), slats(p, ST, -2.1, 2.1, L, 2.4, 3.55, 5)
    p.box(ST, -W - .1, L, 1.2, W + .1, L + .45, 1.95), p.box('Rust:cream', -.9, L + .45, 1.35, .9, L + .5, 1.8, 'y')
    for x in (-1.6, 1.6):                                    # bull bar
        grab(p, [(x, 11.5, 1.6), (x, 11.6, 4.1)], .1, DK)
    grab(p, [(-2.6, 11.55, 3.9), (2.6, 11.55, 3.9)], .1, DK)
    # back: frame round the doors, step
    for a, b, c, d in ((-W, -3.8, 1.2, 8.8), (3.8, W, 1.2, 8.8), (-3.8, 3.8, 1.2, 2.5), (-3.8, 3.8, 8.5, 8.8)):
        p.poly(M, [(a, -L, c), (b, -L, c), (b, -L, d), (a, -L, d)], (0, -1, 0))
        p.poly('Rust:cream', [(a, -L + .2, c), (b, -L + .2, c), (b, -L + .2, d), (a, -L + .2, d)], (0, 1, 0))
    for a, b, c, d, n in ((-3.8, -3.8, 2.5, 8.5, (1, 0, 0)), (3.8, 3.8, 2.5, 8.5, (-1, 0, 0))):
        p.poly(M, [(a, -L, c), (a, -L + .2, c), (a, -L + .2, d), (a, -L, d)], n)
    p.box(DK, -3.4, -11.9, 1.2, 3.4, -11, 1.5), p.box('Rust:cream', -.9, -11.06, 1.6, .9, -11, 2.1, 'Y')
    # inside: bulkhead with a window, cabinets, drip, lamp
    p.rect(ZN, -3.8, -10.9, 3.8, 1.9, 2.5), p.rect(DK, -3.9, -10.9, 3.9, 10.9, 1.25, -1)
    p.poly('Rust:cream', [(-3.8, 1.9, 2.5), (3.8, 1.9, 2.5), (3.8, 1.9, 8.9), (-3.8, 1.9, 8.9)], (0, -1, 0)), p.box(DK, -1.2, 1.82, 5.6, 1.2, 1.9, 7.2, 'Y')
    p.box(G, -.95, .9, 2.5, .95, 1.9, 4.9)
    for i in range(3):
        p.box(M, -.85, .84, 2.7 + i * .7, .85, .9, 3.3 + i * .7, 'Y'), p.box(DK, -.2, .78, 3.0 + i * .7, .2, .84, 3.08 + i * .7, 'Y')
    grab(p, [(1.2, -9.5, 8.4), (1.2, 1, 8.4)], .06), grab(p, [(-1.2, -9.5, 8.4), (-1.2, 1, 8.4)], .06)
    for y in (-7, -2):
        p.box('Glow', -.5, y - 1, 8.88, .5, y + 1, 8.98)
    with p.at(-1.2, -.6, 7.0):
        p.lathe('Glass', [(0, 0), (.22, .1), (.22, .85), (.1, 1.0), (0, 1.0)], 8)
    # cab
    p.box('Stucco:brown', -3.2, 2.4, 3.2, 3.2, 4.2, 4.0), p.box('Stucco:brown', -3.2, 2.1, 4.0, 3.2, 2.5, 6.6), p.box(DK, -3.7, 6.6, 3.4, 3.7, 7.7, 5.1), p.rect(DK, -3.8, 2, 3.8, 7.8, 2.4)
    # rear doors with their hinges at x = -+3.8
    for d, s in ((dl, -1), (dr, 1)):
        a, b = sorted((s * 3.78, s * .02))
        d.box(M, a, -11.12, 2.52, b, -10.9, 3.7), d.box(G, a, -11.12, 3.7, b, -10.9, 4.5), d.box(M, a, -11.12, 4.5, b, -10.9, 5.5)
        u, v = a + .5, b - .5
        d.box(M, a, -11.12, 5.5, u, -10.9, 8.48), d.box(M, v, -11.12, 5.5, b, -10.9, 8.48), d.box(M, u, -11.12, 7.7, v, -10.9, 8.48)
        for y, n in ((-11.02, -1),):
            d.poly('Glass', [(u, y, 5.5), (v, y, 5.5), (v, y, 7.7), (u, y, 7.7)], (0, n, 0)), d.poly('Glass', [(u, y, 5.5), (v, y, 5.5), (v, y, 7.7), (u, y, 7.7)], (0, -n, 0))
        d.box(ST, *sorted((s * .3, s * .9))[:1], -11.24, 4.7, sorted((s * .3, s * .9))[1], -11.12, 4.84)
        for z in (3, 5, 7.9):
            d.box(DK, *sorted((s * 3.55, s * 3.9))[:1], -11.2, z, sorted((s * 3.55, s * 3.9))[1], -11.1, z + .4)
    w = tyre('TrvWheelVan', 1.5, .5, ZN)
    return dict(ride=[p], doors=dict(DoorLeft=(dl, (-3.8, -11, 2.5), 'z'), DoorRight=(dr, (3.8, -11, 2.5), 'z')), wheels=[(w, x, y, 1.5) for x in (-3.42, 3.42) for y in (7.4, -6.3)],
                signs=[('TrvSignAmbulance', ['AMBULANCE'], 6.2, .8, 'Rust:white', RED, [])])


def cross(p, s, x, y, z, r):
    """red cross on a side"""
    k = r / 3
    for a, b in ((r, k), (k, r)):
        if s:
            p.poly(RED, [(s * x, y - a, z - b), (s * x, y + a, z - b), (s * x, y + a, z + b), (s * x, y - a, z + b)], (s, 0, 0))


# ---------- commuter train ----------
def train():
    T, C = 'Rust:teal', 'Rust:cream'
    W, top = 4., 7.95
    body, nose, dl, dr = Piece('TrvTrainBody'), Piece('TrvTrainNose'), Piece('TrvTrainDoorL'), Piece('TrvTrainDoorR')
    p = body                                                 # y -20 .. 16, used twice: once more as the coupled second carriage
    D = [(-5.5, -2.5, 1.5, 7.5), (2.5, 5.5, 1.5, 7.5)]
    G = [(-19, -15.4, 4.0, 6.9), (-14.6, -10.2, 4.0, 6.9), (-9.4, -6.3, 4.0, 6.9), (-1.8, 1.8, 4.0, 6.9), (6.3, 9.4, 4.0, 6.9), (10.2, 14.6, 4.0, 6.9)]
    bands = [(-.6, .6, DK), (.6, 3.2, T), (3.2, 3.5, C), (3.5, 7.2, T), (7.2, 7.5, C), (7.5, 9, T)]
    for s in (-1, 1):
        side(p, s, W, -20, 16, lambda y: top, -.6, bands, G + (D if s > 0 else []), inner=C), windows(p, s, W, G, C, True)
        for y in (-19.9, 15.7):
            q = sorted((s * W, s * (W + .06)))
            p.box(C, q[0], y, .6, q[1], y + .2, 7.9)
        q = sorted((s * W, s * (W + .18)))
        for z in (7.62,):                                    # rail of the sliding doors
            p.box(ST, q[0], -9.2, z, q[1], 9.2, z + .16) if s > 0 else None
        for y in (-15, 11):                                  # bogies
            for d in (-2.1, 2.1):
                with p.at(s * 2.2, y + d, -1.75, roll=90 * s):
                    p.lathe(ST, [(1.35, -.1), (1.35, .1), (1.15, .15), (1.15, .5), (.4, .6), (0, .6)], 14)
            q = sorted((s * 2.9, s * 3.2))
            p.box(DK, q[0], y - 3.6, -1.95, q[1], y + 3.6, -1.35), p.box(DK, q[0] - .1, y - .9, -1.35, q[1] + .1, y + .9, -.6)
            for d in (-2.1, 2.1):
                p.box(DK, q[0] - .15, y + d - .5, -2.2, q[1] + .15, y + d + .5, -1.2)
        q = sorted((s * 2.2, s * 3.7))
        p.box(DK, q[0], -8.5, -2.0, q[1], -3.5, -.6), p.box(ST, q[0], -2, -1.9, q[1], 3.5, -.6)
    prof = [(-W, top), (-3.75, 8.5), (-2.8, 8.95), (-1.4, 9.15), (1.4, 9.15), (2.8, 8.95), (3.75, 8.5), (W, top)]
    vault(p, ZN, prof, -20, 16, C)
    p.rect('Rust:dark', -3.8, -19.8, 3.8, 15.9, 1.5), p.box(DK, -3.8, -20, -.6, 3.8, 16, .2, 'Z')
    for y, s, z0 in ((-20, -1, .6), (16, 1, .6)):            # end walls with a passage door
        sec = [(-W, z0), *prof, (W, z0)]
        p.poly(T, [(x, y, z) for x, z in sec], (0, s, 0)), p.poly(C, [(x, y - s * .15, z) for x, z in sec], (0, -s, 0))
        p.box('Rust:steel', -1.2, min(y - s * .15, y - s * .25), 1.5, 1.2, max(y - s * .15, y - s * .25), 7)
    for x, y0, n in ((0, -14, 3), (0, 8, 2)):
        for i in range(n):
            p.box(ST, x - 1.1, y0 + i * 3 - 1, 9.1, x + 1.1, y0 + i * 3 + 1, 9.5, 'z')
    bench(p, -3.6, -1.75, -15, 14.5, 2.9, 'Wood:old', ST, 1.5, (-1, 1.7))
    for a, b in ((-15, -6.6), (6.6, 14.5), (-1.7, 1.7)):
        bench(p, 1.9, 3.6, a, b, 2.9, 'Wood:old', ST, 1.5, (1, 1.7))
    for x in (-1.3, 1.3):
        grab(p, [(x, -18, 7.7), (x, 15, 7.7)], .06)
        for y in (-12, -6.2, -1.9, 1.9, 6.2, 12):
            if x > 0 or abs(y) > 5:
                grab(p, [(x, y, 1.5), (x, y, 8.8)], .07, YE)
    for y in (-14, -7, 0, 7, 13):
        p.box('Glow', -.5, y - 1.2, 8.86, .5, y + 1.2, 8.98)
    # nose: slanted front with two panes, y 16 .. 20
    p = nose
    F = [(16, .6), (20, .6), (20, 3.6), (19.2, 7.6), (18.4, 8.6), (16, 9.1)]
    hi = lambda y: float(np.interp(y, (16, 19.2, 20), (top, 7.6, 3.6)))
    for s in (-1, 1):
        side(p, s, W, 16, 20, hi, -.6, bands, [(16.7, 18.6, 4.2, 6.9)], extra=(19.2,)), windows(p, s, W, [(16.7, 18.6, 4.2, 6.9)], C)
    p.poly(T, [(-W, 20, -.6), (W, 20, -.6), (W, 20, 3.6), (-W, 20, 3.6)], (0, 1, 0)), p.poly(DK, [(-W, 20, 3.6), (W, 20, 3.6), (W, 19.2, 7.6), (-W, 19.2, 7.6)], (0, 1, .2)), p.poly(C, [(-W, 20.02, 3.2), (W, 20.02, 3.2), (W, 20.02, 3.55), (-W, 20.02, 3.55)], (0, 1, 0))
    for a, b in ((-3.6, -.25), (.25, 3.6)):
        g = lambda z: 20.05 - (z - 3.6) * .2
        q = [(a, g(4.1), 4.1), (b, g(4.1), 4.1), (b, g(7.1), 7.1), (a, g(7.1), 7.1)]
        p.poly('Glass', q, (0, 1, .2)), p.tube(C, q + q[:1], .1, 4, False), p.tube(DK, [((a + b) / 2, g(4) + .1, 4.0), ((a + b) / 2 + .5, g(6.2) + .1, 6.2)], .05, 3, False)
    R = [(19.2, 7.6, 4.0), (18.3, 8.75, 3.0), (16, 9.15, 2.0)]
    p.poly(ZN, [(-4, 19.2, 7.6), (4, 19.2, 7.6), (2.8, 18.2, 8.9), (-2.8, 18.2, 8.9)], (0, 1, .8)), p.poly(ZN, [(-2.8, 18.2, 8.9), (2.8, 18.2, 8.9), (2.8, 16, 9.0), (1.4, 16, 9.15), (-1.4, 16, 9.15), (-2.8, 16, 9.0)], (0, .1, 1))
    for s in (-1, 1):
        p.poly(ZN, [(s * 4, 19.2, 7.6), (s * 4, 16, 7.95), (s * 2.8, 16, 8.95), (s * 2.8, 18.2, 8.9)], (s, .2, 1))
        headlamp(p, s * 3.0, 20.0, 2.0, .5), headlamp(p, s * 1.9, 20.0, 2.0, .32, lit=False)
        with p.at(s * 2.4, 20, -.1, tilt=-90):               # buffers
            p.lathe(DK, [(.35, 0), (.35, .7), (.75, .75), (.75, .95), (0, 1)], 12)
        grab(p, [(s * 4.05, 16.35, 2.2), (s * 4.25, 16.35, 2.4), (s * 4.25, 16.35, 6.2), (s * 4.05, 16.35, 6.4)], .05, C)
    with p.at(0, 18.95, 8.35, tilt=-90):
        p.lathe(ST, [(.62, -.8), (.62, .1), (.5, .15)], 12), p.lathe('Glow', [(.5, .06), (0, .15)], 10)
    p.box(DK, -3.4, 19.4, -2.3, 3.4, 19.7, -.6), p.box(DK, -.35, 20, -.35, .35, 20.9, .15)
    for d, y in ((dl, 4), (dr, -4)):
        x = W + .06
        for a, b in ((y - 1.5, y - .02), (y + .02, y + 1.5)):
            for y0, y1, z0, z1, m in ((a, b, 1.5, 3.2, T), (a, b, 3.2, 3.5, C), (a, b, 3.5, 4, T), (a, b, 6.9, 7.5, T), (a, a + .25, 4, 6.9, T), (b - .25, b, 4, 6.9, T)):
                d.box(m, x, y0, z0, x + .14, y1, z1)
            d.poly('Glass', [(x + .07, a + .25, 4), (x + .07, b - .25, 4), (x + .07, b - .25, 6.9), (x + .07, a + .25, 6.9)], (1, 0, 0))
        d.box(DK, x - .01, y - .03, 1.5, x + .17, y + .03, 7.5)
    return dict(ride=[body, nose], again=[(body, 0, -37.2, 0), (dl, 0, -37.2, 0), (dr, 0, -37.2, 0)], doors=dict(DoorLeft=(dl, (4, 4, 1.5), 'z'), DoorRight=(dr, (4, -4, 1.5), 'z')), wheels=[])


# ---------- pickup ----------
def pickup():
    M = 'Rust:wine'
    p = Piece('TrvPickup')
    W = 3.9
    P = [(-10, 4.9), (1.6, 4.9), (1.8, 7.0), (4.6, 7.0), (6.2, 4.85), (9.4, 4.45), (9.9, 4.0), (10, 3.3)]
    hi = lambda y: float(np.interp(y, [a for a, _ in P], [b for _, b in P]))
    arches = [(6.9, 1.5, 1.9), (-5.6, 1.5, 1.9)]
    ww = [(2.3, 4.3, 5.0, 6.6)]
    for s in (-1, 1):
        side(p, s, W, -10, 10, hi, 1.4, [(1.4, 2.0, DK), (2.0, 9, M)], ww, arches, inner=DK, extra=[a for a, _ in P]), windows(p, s, W, ww)
        q = [(s * (W - .05), 4.45, 5.0), (s * (W - .05), 5.8, 5.0), (s * (W - .05), 4.45, 6.6)]
        p.poly('Glass', [(x + s * .08, y, z) for x, y, z in q], (s, 0, 0))
        a, b = sorted((s * W, s * (W + .04)))
        for y in (1.75, 5.0):
            p.box(DK, a, y, 2.0, b, y + .05, 4.9)
        p.box(ST, a, 2.1, 4.3, b + .08 if s > 0 else b, 2.7, 4.42) if s > 0 else p.box(ST, a - .08, 2.1, 4.3, b, 2.7, 4.42)
        p.tube(ST, [(s * (W - .1), -9.9, 4.98), (s * (W - .1), 1.4, 4.98)], .1, 5)                                                              # rail of the bed
        q = sorted((s * 1.55, s * 3.2))                      # ammunition boxes to sit on
        for y in (-2.5, -7):
            p.box('Wood', q[0], y - 1.7, 3.0, q[1], y + 1.7, 3.66), p.box('Wood:brown', q[0] - .05, y - 1.75, 3.66, q[1] + .05, y + 1.75, 3.8)
            for d in (-1.2, 1.2):
                p.box(DK, q[0] - .07, y + d - .1, 3.0, q[1] + .07, y + d + .1, 3.83, 'z')
        headlamp(p, s * 2.95, 10.0, 3.3, .5, lit=s < 0 or True), p.box('Rust:amber', s * 2.95 - .4, 10, 2.45, s * 2.95 + .4, 10.1, 2.7, 'y')
        p.box(RED, s * 3.55 - .3, -10.12, 3.2, s * 3.55 + .3, -10, 4.2, 'Y'), p.box('Rust:cream', s * 3.55 - .3, -10.12, 2.8, s * 3.55 + .3, -10, 3.15, 'Y')
        grab(p, [(s * W, 4.7, 5.0), (s * 4.8, 5.0, 5.2)], .06, DK), p.box(DK, s * 4.85 - .35, 4.95, 5.0, s * 4.85 + .35, 5.1, 5.8)
        grab(p, [(s * 3.5, 1.2, 3), (s * 3.5, 1.2, 7.6)], .12, DK)                                                                             # roll bar
        grab(p, [(s * 3.5, 1.2, 7.4), (s * 3.5, -2.2, 4.9)], .1, DK)
        p.box(DK, *sorted((s * 1.9, s * 3.7))[:1], -8.05, .7, sorted((s * 1.9, s * 3.7))[1], -7.95, 2.4)
    grab(p, [(-3.5, 1.2, 7.55), (3.5, 1.2, 7.55)], .12, DK)
    for x in (-2.4, -.8, .8, 2.4):
        headlamp(p, x, 1.35, 7.95, .38, rim=DK)
    # bed
    p.box(DK, -3.7, -10, 2.5, 3.7, 1.6, 2.98, 'Z')
    for i in range(12):
        p.box('Rust:dark' if i % 2 else ST, -3.7 + i * .617, -10, 2.96, -3.7 + (i + 1) * .617, 1.6, 3.0, 'xXyYz')
    p.poly(M, [(-W, 1.7, 2.4), (W, 1.7, 2.4), (W, 1.7, 7.0), (-W, 1.7, 7.0)], (0, -1, 0)), p.box(DK, -2.9, 1.6, 5.2, 2.9, 1.72, 6.6, 'Y'), p.poly('Glass', [(-2.8, 1.58, 5.3), (2.8, 1.58, 5.3), (2.8, 1.58, 6.5), (-2.8, 1.58, 6.5)], (0, -1, 0))
    p.box(M, -3.6, -10.1, 2.3, 3.6, -9.95, 2.95), p.box(M, -3.5, -12.0, 2.75, 3.5, -10.05, 2.95), p.box(DK, -3.3, -11.8, 2.95, 3.3, -10.2, 3.0, 'z')     # tailgate, down
    for s in (-1, 1):
        p.tube(ST, [(s * 3.6, -10, 4.6), (s * 3.45, -11.8, 3.0)], .05, 4, False)
    p.box(ST, -4, -10.5, 1.4, 4, -10.05, 2.1), p.box('Rust:cream', -.9, -10.55, 1.5, .9, -10.5, 2.0, 'Y')
    # roof, windscreen, bonnet
    p.box(M, -W, 1.7, 7.0, W, 4.65, 7.12), p.box(M, -W + .4, 2.0, 7.12, W - .4, 4.3, 7.24, 'z')
    for (a, b), (c, d) in zip(P[3:], P[4:]):
        g = a == 4.6
        p.poly(DK if g else M, [(-W, a, b), (W, a, b), (W, c, d), (-W, c, d)], (0, b - d, c - a))
        if g:
            f = lambda k, x: (x, a + (c - a) * k + .04, b + (d - b) * k + .04)
            q = [f(.06, -3.5), f(.06, 3.5), f(.92, 3.65), f(.92, -3.65)]
            p.poly('Glass', q, (0, b - d, c - a)), p.tube(DK, q + q[:1], .09, 4, False), p.tube(DK, [f(.94, 1.6), f(.4, .2)], .05, 3, False)
    p.box(DK, -1.4, 7.0, 4.62, 1.4, 8.8, 5.0), p.box(M, -1.6, 6.8, 4.55, 1.6, 9, 4.72)
    p.poly(M, [(-W, 10, 1.4), (W, 10, 1.4), (W, 10, 3.3), (-W, 10, 3.3)], (0, 1, 0)), p.poly(M, [(-W, 10, 3.3), (W, 10, 3.3), (W, 9.9, 4.0), (-W, 9.9, 4.0)], (0, 1, .1)), p.box(DK, -2.2, 10, 2.5, 2.2, 10.04, 3.85, 'y'), slats(p, ST, -2.2, 2.2, 10, 2.5, 3.85, 5)
    p.box(DK, -4.1, 10, 1.3, 4.1, 10.7, 2.15)
    for x in (-2.0, 2.0):
        grab(p, [(x, 10.6, 1.8), (x, 10.75, 4.3), (x * .9, 10.3, 4.6)], .12, DK)
    for z in (3.0, 4.2):
        grab(p, [(-2.0, 10.74, z), (2.0, 10.74, z)], .1, DK)
    p.box('Stucco:brown', -3.4, 2.0, 2.9, 3.4, 3.8, 3.8), p.box('Stucco:brown', -3.4, 1.85, 3.8, 3.4, 2.2, 5.9), p.box(DK, -3.7, 5.0, 3.6, 3.7, 6.2, 4.8), p.rect(DK, -3.8, 1.8, 3.8, 6.2, 2.2), p.rect(DK, -3.9, -10, 3.9, 10, 1.42, -1)
    with p.at(-1.9, 4.8, 4.7, tilt=62):
        p.tube(DK, [(.7 * math.cos(TAU * i / 12), .7 * math.sin(TAU * i / 12), 0) for i in range(13)], .07, 5, False)
    for x in (-1.6, 1.6):                                    # roof load: a bedroll and two cans
        p.tube(DK, [(x, 2.1, 7.3), (x, 4.2, 7.3)], .06, 4)
    with p.at(0, 3.0, 7.75, roll=90):
        p.lathe('Stucco:olive', [(0, -2.2), (.45, -2.2), (.48, 0), (.45, 2.2), (0, 2.2)], 10)
    p.tube(DK, [(2.6, -6, 1.5), (2.8, -10.7, 1.3)], .18, 7)
    w = tyre('TrvWheelPickup', 1.5, .6, 'Rust:cream', 14)
    return dict(ride=[p], doors={}, wheels=[(w, x, y, 1.5) for x in (-3.4, 3.4) for y in (6.9, -5.6)])


# ---------- freight container on a crane ----------
def corr(p, m, x, y0, y1, z0, z1, s, d=.16, pitch=1.0):
    """corrugated side at x facing s, seen from inside too"""
    n = max(1, round((y1 - y0) / pitch))
    P = []
    for i in range(n):
        a = y0 + (y1 - y0) * i / n
        h = (y1 - y0) / n
        P += [(a, 0), (a + h * .35, 0), (a + h * .5, d), (a + h * .85, d)]
    P.append((y1, 0))
    for (a, u), (b, v) in zip(P, P[1:]):
        q = [(x - s * u, a, z0), (x - s * v, b, z0), (x - s * v, b, z1), (x - s * u, a, z1)]
        n_ = np.array((b - a, s * (v - u) * s, 0)) * (s, 1, 1)
        p.poly(m, q, n_), p.poly(DK, [(c - s * .05, y, z) for c, y, z in q], -n_)


def container():
    M = 'Rust:rust'
    p, dl, dr = Piece('TrvContainer'), Piece('TrvContainerDoorL'), Piece('TrvContainerDoorR')
    W, L, H = 4., 10., 8.6
    for s in (-1, 1):
        corr(p, M, s * (W - .08), -L + .3, L - .3, .75, H - .35, s)
        for y in (-L, L - .4):                               # corner posts and castings
            a, b = sorted((s * (W - .4), s * W))
            p.box(M, a, y, .1, b, y + .4, H)
            for z in (0, H - .5):
                p.box(DK, min(a, a - .03), y - .04, z, b + .03, y + .44, z + .5)
        for z in (.12, H - .4):
            a, b = sorted((s * (W - .3), s * W))
            p.box(M, a, -L, z, b, L, z + (.63 if z < 1 else .4))
    for z0, z1 in ((.12, .6), (H - .4, H)):
        p.box(M, -W, L - .3, z0, W, L, z1)
    p.box(M, -W, -L, H - .45, W, -L + .3, H), p.box(M, -W, -L, .12, W, -L + .3, .55)
    with p.at(rot=90):                                       # closed end at the front
        corr(p, M, L - .1, -W + .3, W - .3, .6, H - .4, 1)
    p.rect('Wood:old', -W + .2, -L + .1, W - .2, L - .2, .6), p.rect(DK, -W, -L, W, L, .1, -1), p.rect(M, -W, -L, W, L, H - .1), p.rect(DK, -W + .1, -L, W - .1, L, H - .3, -1)
    for i in range(9):
        p.box(M, -W + .4, -L + 1.2 + i * 2.1, H - .1, W - .4, -L + 2.0 + i * 2.1, H, 'z')
    # inside: straps, a few crates, a lamp
    for i in range(3):
        a = 6.6 - i * .2
        p.box('Wood', -3.4 + i * 2.35, 6.9, .6, -1.3 + i * 2.35, 9.2, 2.6 + (i % 2) * 1.2)
        for y in (6.85,):
            p.box('Wood:brown', -3.45 + i * 2.35, y, .6, -3.2 + i * 2.35, y + .06, 2.6 + (i % 2) * 1.2, 'Y'), p.box('Wood:brown', -1.5 + i * 2.35, y, .6, -1.25 + i * 2.35, y + .06, 2.6 + (i % 2) * 1.2, 'Y')
    p.box('Glow', -.35, 3.2, H - .55, .35, 4.8, H - .35), p.box(DK, -.5, 3.0, H - .37, .5, 5, H - .3)
    for s in (-1, 1):                                        # ropes to hold on to
        p.tube('Stucco:sand', [(s * 3.7, -8, 5.2), (s * 3.55, -4, 4.8), (s * 3.7, 0, 5.2), (s * 3.55, 4, 4.8), (s * 3.7, 7, 5.2)], .07, 5, False)
    # sling, hook block, warning lamp
    for x in (-3.8, 3.8):
        for y in (-9.8, 9.8):
            p.tube(DK, [(x, y, H), (0, 0, 17.5)], .1, 5, False)
    p.tube(YE, [(0, 0, 17.4), (0, 0, 17.9)], .5, 8), hull_y(p, YE, [(-1.1, 18.4), (-1.1, 21), (-.5, 21.8), (.5, 21.8), (1.1, 21), (1.1, 18.4), (.5, 17.8), (-.5, 17.8)], -.6, .6)
    for x in (-.62, .62):
        with p.at(x, 0, 20.2, roll=90 if x > 0 else -90):
            p.lathe(DK, [(.8, 0), (.8, .1), (.2, .12), (0, .12)], 14)
    for x in (-.35, .35):
        p.tube(DK, [(x, 0, 21.6), (x, 0, 110)], .09, 4, False)
    with p.at(0, 0, H - .1):
        p.lathe(DK, [(.6, 0), (.6, .25), (.45, .25)], 12), p.lathe('Rust:amber', [(.42, .25), (.42, .8), (.25, 1.0), (0, 1.02)], 12)
    for d, s in ((dl, -1), (dr, 1)):
        with d.at(rot=-90):
            pass
        a, b = sorted((s * 3.78, s * .03))
        n = 4
        for i in range(n):                                   # folded sheet: shallow boxes
            u = a + .15 + (b - a - .3) * i / n
            d.box(M, u, -L - .02, .95, u + (b - a - .3) / n * .62, -L + .14, 7.85), d.box(M, u + (b - a - .3) / n * .62, -L + .04, .95, u + (b - a - .3) / n, -L + .1, 7.85, 'xX')
        for q in ((a, .62, b, .95), (a, 7.85, b, 8.12)):
            d.box(M, q[0], -L - .05, q[1], q[2], -L + .16, q[3])
        for q in ((a, a + .15), (b - .15, b)):
            d.box(M, q[0], -L - .05, .95, q[1], -L + .16, 7.85)
        for k in (.28, .72):                                 # lock bars
            x = a + (b - a) * k
            grab(d, [(x, -L - .16, .7), (x, -L - .16, 8.05)], .07, ST), d.box(ST, x - .08, -L - .3, 3.6, x + .9 * (.6), -L - .18, 3.76)
            for z in (1.4, 4.6, 7.2):
                d.box(DK, x - .16, -L - .22, z, x + .16, -L - .04, z + .3)
    return dict(ride=[p], doors=dict(DoorLeft=(dl, (-3.8, -10, .6), 'z'), DoorRight=(dr, (3.8, -10, .6), 'z')), wheels=[], signs=[('TrvSignFreight', ['HZ-07', 'SECTOR 7'], 6, 2.6, '-', 'Rust:cream', [(4.03, 0, 4.9, 90), (-4.03, 0, 4.9, -90)])])


# ---------- helicopter ----------
def helicopter():
    O, I = 'Rust:olive', ZN
    p, leaf, rotor, tail = Piece('TrvHeli'), Piece('TrvHeliDoor'), Piece('TrvHeliRotor'), Piece('TrvHeliTail')
    half = [(0, 1.55), (2.6, 1.65), (3.7, 2.5), (4.0, 3.9), (4.0, 6.3), (3.75, 7.5), (2.9, 8.5), (1.5, 9.0), (0, 9.1)]
    sec = half + [(-x, z) for x, z in half[-2:0:-1]]
    n = len(sec)

    def ring(y, kx=1., kz=1., zc=5., k=1.):
        return [(x * kx * k, y, zc + (z - 5.3) * kz * k) for x, z in sec]
    S = [(-13.5, .42, .30, 7.3), (-10.5, .80, .72, 6.2), (-8.5, 1, 1, 5.3), (-3, 1, 1, 5.3), (3, 1, 1, 5.3), (6.5, 1, 1, 5.3), (9.5, .95, .93, 5.05), (12.2, .80, .74, 4.5), (14, .55, .48, 3.95), (15, .25, .2, 3.7)]
    for j, (A, B) in enumerate(zip(S, S[1:])):
        a, b = ring(*A), ring(*B)
        ia, ib = ring(*A, .955), ring(*B, .955)
        for i in range(n):
            k = (i + 1) % n
            m = np.mean([a[i], a[k], b[i], b[k]], 0)
            out = np.array((m[0], (m[1] - 6) * .25 if m[1] > 7 else (m[1] + 9) * .3 if m[1] < -9 else 0, m[2] - (A[3] + B[3]) / 2))
            if A[0] == -3 and i in (2, 3, 4):                # the way in on the right, z 2.5 .. 7.5
                continue
            glass = 6.4 < A[0] < 13 and m[2] > 4.55 and i not in (7, 8) and not (A[0] < 9 and m[2] > 7.6) or A[0] == 9.5 and i in (7, 8)
            sm = lambda q, c: [np.array((v[0], 0 if -9 < v[1] < 7 else (v[1] - 6) * .2 if v[1] > 0 else (v[1] + 9) * .2, v[2] - c[3])) for v in q]
            na, nb = sm(a, A), sm(b, B)
            p.poly('Glass' if glass else O, [a[i], b[i], b[k], a[k]], out, nrm=[na[i], nb[i], nb[k], na[k]])
            if glass:
                p.tube(O, [a[i], b[i]], .1, 4, False), p.tube(O, [b[i], b[k]], .1, 4, False)
            elif -9 < A[0] < 6:
                p.poly(I, [ia[i], ib[i], ib[k], ia[k]], -out)
    p.poly(O, ring(*S[-1]), (0, 1, 0)), p.poly(O, ring(*S[0]), (0, -1, 0))
    p.poly(I, ring(-8.4, 1, 1, 5.3, .96), (0, 1, 0)), p.poly(I, ring(6.4, 1, 1, 5.3, .96), (0, -1, 0)), p.poly(DK, ring(6.6, 1, 1, 5.3, .95), (0, 1, 0))
    p.box(DK, -1.1, 6.28, 2.5, 1.1, 6.36, 7.4)
    for y in (-3, 3):                                        # door frame
        p.tube(O, [(3.72, y, 2.5), (4.0, y, 3.9), (4.0, y, 6.3), (3.75, y, 7.5)], .16, 5, False)
    for z, x in ((7.62, 3.86), (2.42, 3.86)):
        p.box(DK, x, -9.2, z - .08, x + .3, 3.2, z + .08)
    p.rect(DK, -3.6, -8.4, 3.6, 6.4, 2.5), p.box(ST, 3.4, -2.9, 2.3, 4.15, 2.9, 2.5), p.box(DK, 4.0, -2.2, 1.2, 4.9, 2.2, 1.35)
    for y in (-2, 2):
        p.tube(DK, [(3.6, y, 2.2), (4.7, y, 1.3)], .08, 4, False)
    # round windows
    for s, ys in ((-1, (-6.2, -2.1, 2.1, 5.0)), (1, (4.8,))):
        for y in ys:
            with p.at(s * 4.0, y, 5.4, roll=90 * s):
                p.lathe(DK, [(.95, -.1), (.95, .1), (.78, .12)], 14), p.lathe('Glass', [(.78, .06), (0, .06)], 14)
    bench(p, -3.1, -1.4, -6, 6, 3.9, 'Stucco:brown', ST, 2.5)
    for a, b in ((3.1, 6.1), (-6, -3.1)):
        bench(p, 1.4, 3.1, a, b, 3.9, 'Stucco:brown', ST, 2.5)
    for y in np.arange(-5.4, 6, 1.1):                        # webbing behind the seats
        p.box(RED, -3.62, y - .06, 3.9, -3.56, y + .06, 7)
    p.box(RED, -3.63, -6, 5.5, -3.57, 6, 5.65), p.box('Glow', -.4, -1, 8.55, .4, 1, 8.65)
    grab(p, [(-1.2, -7, 8.1), (-1.2, 5.5, 8.1)], .06), grab(p, [(1.2, -7, 8.1), (1.2, 5.5, 8.1)], .06)
    # cockpit
    for s in (-1, 1):
        p.box('Stucco:dark', s * 1.7 - .8, 7.4, 3.2, s * 1.7 + .8, 9, 4), p.box('Stucco:dark', s * 1.7 - .8, 7.1, 4, s * 1.7 + .8, 7.5, 6.6)
    hull_y(p, DK, [(10.2, 3), (10.4, 5.0), (11.3, 5.0), (11.8, 3)], -2.6, 2.6), p.rect(DK, -3, 6.6, 3, 11, 2.9)
    # engines, mast
    hull_y(p, O, [(-7.5, 8.6), (-6.6, 10.2), (-3, 11.0), (2.4, 11.0), (4.6, 10.2), (5.6, 8.6)], -1.9, 1.9)
    for s in (-1, 1):
        with p.at(s * 1.2, 4.7, 9.75, tilt=-90):
            p.lathe(DK, [(.95, -.6), (.95, .5), (.75, .6), (.65, .1), (0, -.1)], 14)
        with p.at(s * 1.8, -4.6, 10.0, roll=62 * s):
            p.lathe(DK, [(.6, 0), (.75, 1.2), (.6, 1.25), (.5, .5), (0, .4)], 12)
        # wheels on struts, wing tanks
        p.tube(ST, [(s * 3.5, 5.6, 2.4), (s * 4.5, 5.2, 1.1)], .2, 6), p.tube(ST, [(s * 3.7, 6.8, 3.2), (s * 4.4, 5.3, 1.2)], .1, 5)
        with p.at(s * 4.7, 5.2, 1.0, roll=90 * s):
            p.lathe(DK, [(.5, -.35), (.9, -.35), (1.0, -.2), (1.0, .2), (.9, .35), (.6, .35)], 14), p.lathe(ST, [(.6, .3), (.2, .2), (0, .3)], 10)
        star(p, 'Rust:cream', (s * 1.42, -16, 7.35), .0, s)
        p.box(O, min(s * .8, s * 5.2), -23.4, 7.9, max(s * .8, s * 5.2), -21.6, 8.08), p.box(O, s * 5.2 - .08, -23.8, 7.2, s * 5.2 + .08, -21.4, 9)
        a, b = sorted((s * 3.9, s * 5.6))
        with p.at(s * 4.9, 0, 0):
            pass
        star(p, 'Rust:cream', (s * 4.04, -6.9 if s > 0 else 0 - 4.2, 4.6), .9, s) if s < 0 else None
    p.tube(ST, [(0, -.6, 10.6), (0, -.6, 12.2)], .4, 10)
    # boom, fin, tail wheel
    p.tube(O, [(0, -11, 6.9), (0, -16, 7.35), (0, -23.5, 7.9)], [1.75, 1.2, .62], 12), hull_y(p, O, [(-21.8, 8.2), (-24.6, 12.6), (-26, 12.8), (-24.8, 7.9), (-23.4, 7.3)], -.28, .28)
    p.tube(ST, [(0, -14.5, 6.6), (0, -15.4, 1.0)], .14, 5), p.tube(ST, [(0, -12.5, 5.9), (0, -15.2, 1.4)], .09, 5)
    with p.at(0, -15.4, .7, roll=90):
        p.lathe(DK, [(0, -.25), (.6, -.25), (.7, -.12), (.7, .12), (.6, .25), (0, .25)], 12)
    p.tube('Rust:cream', [(0, -17.4, 7.45), (0, -18.2, 7.51)], 1.11, 12, False)
    with p.at(0, 12, 1.75):
        p.lathe(DK, [(0, -.5), (.45, -.45), (.55, 0), (.5, .4)], 12)
    headlamp(p, 0, 12.55, 1.7, .42), p.tube(DK, [(1.2, 14.2, 3.9), (1.2, 16.6, 4.0)], .07, 5)
    with p.at(0, -8, 9.05):
        p.lathe(RED, [(.35, 0), (.35, .4), (0, .6)], 8)
    for s in (-1, 1):                                        # sensor and rocket pods on short wings
        a, b = sorted((s * 3.8, s * 6.6))
        if s < 0:
            p.box(O, a, -6.6, 5.2, b, -4.2, 5.45)
            with p.at(s * 6.0, -8, 4.3, tilt=-90):
                p.lathe(O, [(0, 0), (.6, .15), (.85, .8), (.85, 4.6), (.7, 5), (0, 5)], 12)
    # sliding door over the opening, y -3 .. 3
    P = [(3.72, 2.5), (4.02, 3.9), (4.02, 6.3), (3.77, 7.5)]
    q = [(x + .16, z) for x, z in P]
    for i, ((a, b), (c, d)) in enumerate(zip(q, q[1:])):
        nn = (d - b, 0, a - c)
        if i == 1:                                           # with two square windows
            for y0, y1 in ((-3, -2.5), (-.35, .35), (2.5, 3)):
                leaf.poly(O, [(a, y0, b), (a, y1, b), (c, y1, d), (c, y0, d)], (1, 0, 0)), leaf.poly(I, [(a - .1, y0, b), (a - .1, y1, b), (c - .1, y1, d), (c - .1, y0, d)], (-1, 0, 0))
            for y0, y1 in ((-2.5, -.35), (.35, 2.5)):
                for z0, z1 in ((b, 4.3), (6.0, d)):
                    leaf.poly(O, [(a, y0, z0), (a, y1, z0), (a, y1, z1), (a, y0, z1)], (1, 0, 0)), leaf.poly(I, [(a - .1, y0, z0), (a - .1, y1, z0), (a - .1, y1, z1), (a - .1, y0, z1)], (-1, 0, 0))
                leaf.poly('Glass', [(a - .04, y0, 4.3), (a - .04, y1, 4.3), (a - .04, y1, 6.0), (a - .04, y0, 6.0)], (1, 0, 0))
                g = [(a, y0, 4.3), (a, y1, 4.3), (a, y1, 6.0), (a, y0, 6.0)]
                leaf.tube(DK, g + g[:1], .07, 4, False)
        else:
            leaf.poly(O, [(a, -3, b), (a, 3, b), (c, 3, d), (c, -3, d)], nn), leaf.poly(I, [(a - .1, -3, b), (a - .1, 3, b), (c - .1, 3, d), (c - .1, -3, d)], tuple(-v for v in nn))
    leaf.box(ST, 4.18, 2.55, 4.6, 4.32, 2.7, 5.4)
    # rotors
    r = rotor
    with r.at(0, -.6, 12.2):
        r.lathe(DK, [(.9, -.35), (1.05, 0), (.8, .35), (.3, .6), (0, .65)], 14)
        for i in range(4):
            with r.at(rot=i * 90 + 20):
                r.tube(ST, [(.7, 0, 0), (2.6, 0, .02)], .2, 6)
                L = 14.5
                for a in range(6):
                    x0, x1 = 2.4 + L * a / 6, 2.4 + L * (a + 1) / 6
                    z0, z1 = -.9 * (a / 6) ** 2, -.9 * ((a + 1) / 6) ** 2
                    m = YE if a == 5 else DK
                    r.poly(m, [(x0, -.5, z0 + .02), (x1, -.5, z1 + .02), (x1, .5, z1 + .14), (x0, .5, z0 + .14)], (0, 0, 1)), r.poly(m, [(x0, -.5, z0 - .02), (x1, -.5, z1 - .02), (x1, .5, z1 + .06), (x0, .5, z0 + .06)], (0, 0, -1))
                    r.poly(m, [(x0, .5, z0 + .06), (x1, .5, z1 + .06), (x1, .5, z1 + .14), (x0, .5, z0 + .14)], (0, 1, 0))
    t = tail
    with t.at(.5, -25.2, 12.1, roll=90):
        t.lathe(ST, [(.35, -.3), (.35, .3), (0, .4)], 10)
        for i in range(4):
            with t.at(rot=i * 90):
                t.box(DK, .3, -.22, -.04, 2.5, .22, .04), t.box(YE, 2.5, -.22, -.04, 2.9, .22, .04)
    return dict(ride=[p], doors=dict(DoorSide=(leaf, (4, 0, 2.5), 'z')), wheels=[], spins=dict(SpinRotor=(rotor, (0, -.6, 12.2), 'z'), SpinTail=(tail, (.5, -25.2, 12.1), 'x')))


# ---------- motorboat ----------
def boat():
    M, I = 'Rust:teal', 'Wood:old'
    p, prop = Piece('TrvBoat'), Piece('TrvBoatProp')
    # half width at gunwale and at the chine, height of gunwale and keel along y
    S = [(-10.5, 3.7, 3.1, .55, -2.6), (-4, 4.0, 3.3, .5, -2.7), (3, 3.8, 3.0, .6, -2.7), (7, 2.9, 1.9, .85, -2.5), (9.6, 1.4, .8, 1.15, -2.0), (11, .12, .06, 1.35, -.9)]
    for A, B in zip(S, S[1:]):
        for s in (-1, 1):
            P = lambda q, k=0.: [(s * (q[1] - k), q[0], q[3]), (s * (q[2] - k), q[0], -1.5), (0, q[0], q[4] + k)]
            a, b = P(A), P(B)
            for i, m in ((0, M), (1, DK)):
                n = (s, .25 if A[0] > 3 else 0, -.3 if i == 0 else -2)
                p.poly(m, [a[i], a[i + 1], b[i + 1]], n), p.poly(m, [a[i], b[i + 1], b[i]], n)
            a, b = P(A, .18), P(B, .18 if B[1] > .5 else .05)
            p.poly(I, [a[0], a[1], b[1]], (-s, 0, .2)), p.poly(I, [a[0], b[1], b[0]], (-s, 0, .2))
            p.tube('Wood:brown', [(s * A[1], A[0], A[3]), (s * B[1], B[0], B[3])], .16, 5)
            q = [(s * (A[1] * .72 + A[2] * .28 + .03), A[0], A[3] * .72 - 1.5 * .28), (s * (B[1] * .72 + B[2] * .28 + .03), B[0], B[3] * .72 - 1.5 * .28)]
            p.tube('Rust:cream', q, .07, 4, False)
    a = S[0]
    p.poly(M, [(-a[1], a[0], a[3]), (a[1], a[0], a[3]), (a[2], a[0], -1.5), (0, a[0], a[4]), (-a[2], a[0], -1.5)], (0, -1, 0)), p.poly(I, [(-3.5, a[0] + .15, .5), (3.5, a[0] + .15, .5), (3, a[0] + .15, -1.4), (-3, a[0] + .15, -1.4)], (0, 1, 0)), p.box('Wood:brown', -3.7, -10.65, .4, 3.7, -10.3, .65)
    p.poly('Wood:old', [(-2.95, -10.4, -1.2), (2.95, -10.4, -1.2), (3.15, -4, -1.2), (2.85, 3, -1.2), (1.75, 7, -1.2), (.6, 9.6, -1.2), (-.6, 9.6, -1.2), (-1.75, 7, -1.2), (-2.85, 3, -1.2), (-3.15, -4, -1.2)], (0, 0, 1))
    p.poly('Wood', [(-2.75, 7, .86), (2.75, 7, .86), (1.3, 9.6, 1.16), (.1, 10.9, 1.32), (-.1, 10.9, 1.32), (-1.3, 9.6, 1.16)], (0, 0, 1)), p.poly(I, [(-2.7, 7, .84), (2.7, 7, .84), (1.8, 7, -1.2), (-1.8, 7, -1.2)], (0, -1, 0))
    for x, y in ((-1.8, 4), (1.8, 2), (-1.8, -2), (1.8, -4)):                                                                                # a thwart for each
        w = 1.45
        x0, x1 = x - w, x + w
        p.box('Wood:brown', x0, y - .8, -.18, x1, y + .8, 0)
        for q in (x0 + .15, x1 - .3):
            p.box('Wood', q, y - .6, -1.2, q + .15, y + .6, -.18, 'zZ')
    for y in (-8.6, 6):                                      # ribs
        w = 3.3 if y < 0 else 2.3
        p.tube('Wood:brown', [(-w, y, .3), (-w * .82, y, -1.15), (w * .82, y, -1.15), (w, y, .3)], .1, 4, False)
    # bow lamp on a bracket, stern light, rope, cans, oars, tyres as fenders
    p.tube(DK, [(0, 9.4, 1.1), (0, 9.7, 2.3), (0, 10, 2.5)], .08, 5), headlamp(p, 0, 10.2, 2.5, .5, rim=DK)
    p.tube(DK, [(-2.6, -10.3, .6), (-2.6, -10.3, 2.4)], .06, 5)
    with p.at(-2.6, -10.3, 2.35):
        p.lathe(RED, [(.22, 0), (.22, .4), (0, .5)], 8)
    with p.at(0, 8.2, 1.05):
        for i in range(3):
            p.tube('Stucco:sand', [((.75 - i * .06) * math.cos(TAU * j / 12), (.75 - i * .06) * math.sin(TAU * j / 12), .1 + i * .15) for j in range(13)], .09, 5, False)
    for x, m in ((1.3, RED), (2.2, 'Rust:olive')):
        p.box(m, x - .4, -8.6, -1.2, x + .4, -7.4, .3), p.box(DK, x - .12, -8.2, .3, x + .12, -7.8, .45)
    for s in (-1, 1):
        p.tube('Wood', [(s * 2.95, -7, -.7), (s * 2.55, 5.4, -.5)], .09, 5)
        for y in (-6.5, .5, 4.6):
            x = s * float(np.interp(y, [q[0] for q in S], [q[1] for q in S])) + s * .22
            with p.at(x, y, -.55, roll=90 * s):
                p.lathe(DK, [(.42, -.16), (.8, -.16), (.86, 0), (.8, .18), (.42, .18), (.38, 0), (.42, -.16)], 12)
            p.tube('Stucco:sand', [(x, y, .15), (x - s * .15, y, .65)], .05, 4, False)
    # outboard motor
    p.box(DK, -.7, -10.95, -.2, .7, -10.45, .95), hull_y(p, 'Rust:cream', [(-12.5, 1.1), (-12.3, 2.6), (-11.7, 3.0), (-10.9, 2.7), (-10.7, 1.1)], -.62, .62), p.box(DK, -.66, -12.52, 1.75, .66, -10.7, 1.95)
    p.tube(DK, [(0, -11.6, 1.1), (0, -11.7, -2.9)], .28, 8), p.box(DK, -.55, -12.4, -1.9, .55, -11.1, -1.8), hull_y(p, DK, [(-11.2, -2.2), (-12.2, -2.2), (-12.0, -3.7), (-11.6, -3.7)], -.07, .07)
    with p.at(0, -12.25, -2.9, tilt=-90):
        p.lathe(DK, [(0, -.1), (.3, .1), (.34, .8), (0, 1.5)], 10)
    grab(p, [(0, -10.8, 1.5), (.5, -9.2, 1.9)], .1, DK)
    with prop.at(0, -12.45, -2.9, tilt=90):
        prop.lathe(ST, [(.2, -.15), (.2, .2), (0, .3)], 8)
        for i in range(3):
            with prop.at(rot=i * 120, tilt=0):
                prop.poly(ST, [(.1, -.12, -.1), (.8, -.3, -.12), (.85, .22, .12), (.1, .12, .1)], (0, 0, 1)), prop.poly(ST, [(.1, -.12, -.1), (.8, -.3, -.12), (.85, .22, .12), (.1, .12, .1)], (0, 0, -1))
    return dict(ride=[p], doors={}, wheels=[], spins=dict(SpinPropeller=(prop, (0, -12.45, -2.9), 'y')))


def placed(R):
    """[(part of the ride or None, piece, x, y, z, turn)] and {part: (place of its axis, axis)}: signs and wheels included"""
    out = [(None, p, 0, 0, 0, 0) for p in R['ride']] + [(None, p, x, y, 0, r) for p, x, y, r in R.get('again', ())]
    axes = {n: (at, ax) for n, (_, at, ax) in [*R['doors'].items(), *R.get('spins', {}).items()]}
    out += [(n, q[0], 0, 0, 0, 0) for n, q in [*R['doors'].items(), *R.get('spins', {}).items()]]
    for i, (p, x, y, z) in enumerate(R['wheels']):
        n = 'SpinWheel%d' % (i + 1)
        out.append((n, p, x, y, z, 180 if x < 0 else 0))
        axes[n] = ((x, y, z), 'x')
    for name, lines, w, h, back, ink, spots in R.get('signs', ()):
        p = Piece(name)
        if back != '-':
            p.box(back, -w / 2, 0, 0, w / 2, .1, h)
        for i, t in enumerate(lines):
            with p.at(0, -.03, h - (i + 1) * h / len(lines) + h / len(lines) * .2):
                text(p, ink, t, h / len(lines) * .6, w * .9)
        out += [(None, p, *q) for q in spots]
    return out, axes


RIDES = dict(ResidentialNorth=truck, School=bus, Hospital=ambulance, Station=train, Market=pickup, Factory=container, Military=helicopter, Sewers=boat)
