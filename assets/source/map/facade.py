"""Outside of the houses. The quality rule for every building: joints, reveals, ledges and trims are real geometry with broken edges,
pictures only add the grain. Front of a section is y = -22; every facade part is written for a wall facing -y."""
import math
import numpy as np
from mb import Piece

W, D, H, BASE = 28., 22., 12., 5.
OUT = -22.5                                                  # face of the carrying wall
U = lambda rng: (float(rng.uniform(0, 40)), float(rng.uniform(0, 40)))


# ---------- small tools ----------
def cells(u0, u1, z0, z1, ops=()):
    """rectangle minus rectangular openings -> list of rectangles"""
    us = sorted({u0, u1} | {min(max(v, u0), u1) for o in ops for v in o[:2]})
    run = []
    for a, b in zip(us, us[1:]):
        m, free = (a + b) / 2, [(z0, z1)]
        for o in ops:
            if o[0] < m < o[1]:
                free = [q for c, d in free for q in ((c, min(d, o[2])), (max(c, o[3]), d)) if q[1] - q[0] > 1e-6]
        if run and run[-1][2] == free:
            run[-1][1] = b
        else:
            run.append([a, b, free])
    return [(a, b, c, d) for a, b, free in run for c, d in free]


def block(p, mat, u0, u1, z0, z1, y0, y1, ch=.15, off=(0, 0), sides=True, skip='', back=False):
    """stone with a broken edge, standing out from y0 to y1 (y1 < y0). sides False: the slope runs all the way back.
    skip: l r b t leaves out the left, right, bottom or top edge. back: also close the side at y0, for a cap that can be seen from behind"""
    e = {k: 0 if k in skip else ch for k in 'lrbt'}
    a, b, c, d = u0 + e['l'], u1 - e['r'], z0 + e['b'], z1 - e['t']
    p.poly(mat, [(a, y1, c), (b, y1, c), (b, y1, d), (a, y1, d)], (0, -1, 0), off=off)
    ym = y1 + ch if sides else y0
    if back:
        p.poly(mat, [(u0, y0, z0), (u1, y0, z0), (u1, y0, z1), (u0, y0, z1)], (0, 1, 0), off=off)
    for k, q, n, s in (('b', ((a, y1, c), (b, y1, c), (u1, ym, z0), (u0, ym, z0)), (0, -1, -1), ((u0, ym, z0), (u1, ym, z0), (u1, y0, z0), (u0, y0, z0))),
                       ('t', ((a, y1, d), (b, y1, d), (u1, ym, z1), (u0, ym, z1)), (0, -1, 1), ((u0, ym, z1), (u1, ym, z1), (u1, y0, z1), (u0, y0, z1))),
                       ('l', ((a, y1, c), (a, y1, d), (u0, ym, z1), (u0, ym, z0)), (-1, -1, 0), ((u0, ym, z0), (u0, ym, z1), (u0, y0, z1), (u0, y0, z0))),
                       ('r', ((b, y1, c), (b, y1, d), (u1, ym, z1), (u1, ym, z0)), (1, -1, 0), ((u1, ym, z0), (u1, ym, z1), (u1, y0, z1), (u1, y0, z0)))):
        if k not in skip:
            p.poly(mat, q, n, off=off)
            if sides:
                p.poly(mat, s, (n[0], 0, n[2]), off=off)


def ledge(p, mat, u0, u1, prof, y, z, off=(0, 0), ends=True):
    """moulding along x: prof = [(how far out, how high)] from the bottom up"""
    P = [(y, z + prof[0][1])] + [(y - a, z + b) for a, b in prof] + [(y, z + prof[-1][1])]
    cz = sum(q[1] for q in P) / len(P)
    for (a, b), (c, d) in zip(P, P[1:]):
        n = (0, b - d, c - a)
        p.poly(mat, [(u0, a, b), (u1, a, b), (u1, c, d), (u0, c, d)], n, off=off)
    if ends:
        for u, n in ((u0, -1), (u1, 1)):
            for q, r in zip(P[1:], P[2:-1]):
                p.poly(mat, [(u, y, q[1]), (u, *q), (u, *r), (u, y, r[1])], (n, 0, 0), off=off)


CROWN = [(.15, 0), (.25, .5), (.7, .62), (.8, .9), (1.3, 1.2), (1.45, 1.55), (1.45, 1.8)]
BAND = [(.18, 0), (.42, .22), (.55, .5), (.55, .8), (.12, 1.05)]


def shade(p, x, y, z, w, h):
    """soft dirt below a ledge whose lower edge is at z"""
    p.decal(12, (x, y, z - h), (w, 0, 0), (0, 0, h))


# ---------- windows and doors ----------
def pane(p, x0, z0, x1, z1, y, state, rng):
    q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    if state == 'whole':
        p.poly('Glass', [(a, y, b) for a, b in q], (0, -1, 0))
    elif state == 'shards':
        c = ((x0 + x1) / 2 + rng.uniform(-.25, .25) * (x1 - x0), (z0 + z1) / 2 + rng.uniform(-.25, .25) * (z1 - z0))
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            cut = sorted(rng.uniform(.15, .85, 2))
            for s, e in ((0, cut[0]), (cut[0], cut[1]), (cut[1], 1)):
                if rng.random() < .75:
                    A, B = (tuple(a[k] * (1 - t) + b[k] * t for k in (0, 1)) for t in (s, e))
                    r = rng.uniform(.25, .75)
                    m = (s + e) / 2
                    tip = tuple((a[k] * (1 - m) + b[k] * m) * (1 - r) + c[k] * r for k in (0, 1))
                    p.poly('Glass', [(v[0], y, v[1]) for v in (A, B, tip)], (0, -1, 0))


def frame(p, mat, x0, z0, x1, z1, y0, y1, t):
    """four bars, seen from front, inside edge and back"""
    for a, b, c, d in ((x0, z0, x0 + t, z1), (x1 - t, z0, x1, z1), (x0 + t, z0, x1 - t, z0 + t), (x0 + t, z1 - t, x1 - t, z1)):
        for y, n in ((y0, -1), (y1, 1)):
            p.poly(mat, [(a, y, b), (c, y, b), (c, y, d), (a, y, d)], (0, n, 0), turn=c - a > d - b)
    a, b, c, d = x0 + t, z0 + t, x1 - t, z1 - t
    for q, n in (([(a, b), (a, d)], (1, 0, 0)), ([(c, b), (c, d)], (-1, 0, 0)), ([(a, b), (c, b)], (0, 0, 1)), ([(a, d), (c, d)], (0, 0, -1))):
        p.poly(mat, [(q[0][0], y0, q[0][1]), (q[1][0], y0, q[1][1]), (q[1][0], y1, q[1][1]), (q[0][0], y1, q[0][1])], n, turn=q[0][1] == q[1][1])


def sash(p, mat, x0, z0, x1, z1, y, state, rng, swing=0, bars=0):
    """one wing with its own frame; swing in degrees opens it into the room"""
    t = .24
    with p.at(x0 if swing >= 0 else x1, y, 0, swing):
        a, c = (0, x1 - x0) if swing >= 0 else (x0 - x1, 0)
        frame(p, mat, a, z0, c, z1, 0, .26, t)
        if swing:
            for x, n in ((a, -1), (c, 1)):
                p.poly(mat, [(x, 0, z0), (x, .26, z0), (x, .26, z1), (x, 0, z1)], (n, 0, 0))
        zs = np.linspace(z0 + t, z1 - t, bars + 2)
        for z in zs[1:-1]:
            p.box(mat, a + t, .04, z - .08, c - t, .22, z + .08, 'xX', turn=True)
        for b, d in zip(zs, zs[1:]):
            pane(p, a + t, b, c - t, d, .13, state if state != 'mixed' else rng.choice(['whole', 'shards', 'none']), rng)


def window(p, w, h, rng, mat='Wood:white', kind='', split=.36, sill='Rust:zinc', bars=0, vent=True):
    """stands in an opening: x -w/2..w/2, z 0..h, outside is -y. Box frame, wings, a small airing pane, sill"""
    t = .26
    frame(p, mat, -w / 2, 0, w / 2, h, .15, .65, t)
    m = -w / 2 + w * split
    st = lambda: rng.choice(['whole', 'shards', 'none'], p=[.45, .33, .22])
    p.box(mat, m - .13, .12, t, m + .13, .65, h - t, 'zZ')
    top = h * .68 if vent else h - t
    opened = rng.random()
    if vent:
        p.box(mat, -w / 2 + t, .15, top, m - .13, .62, top + .2, 'xX', turn=True)
        sash(p, mat, -w / 2 + t, top + .2, m - .13, h - t, .24, st(), rng, 62 if .30 < opened < .55 else 0)
    sash(p, mat, -w / 2 + t, t, m - .13, top, .24, st(), rng, 48 if opened < .16 else 0, bars)
    sash(p, mat, m + .13, t, w / 2 - t, h - t, .24, st(), rng, -38 if opened > .88 else 0, bars)
    p.box('Rust:steel', m + .2, .1, h * .42, m + .32, .24, h * .42 + .5, 'Y')
    p.box('Wood:white', -w / 2 - .25, .65, -.12, w / 2 + .25, 1.5, .08, 'y')      # board inside
    if sill:                                                 # bent zinc sill
        p.poly(sill, [(-w / 2 - .12, .15, .10), (w / 2 + .12, .15, .10), (w / 2 + .12, -1.25, -.16), (-w / 2 - .12, -1.25, -.16)], (0, -.2, 1))
        p.poly(sill, [(-w / 2 - .12, -1.25, -.16), (w / 2 + .12, -1.25, -.16), (w / 2 + .12, -1.25, -.40), (-w / 2 - .12, -1.25, -.40)], (0, -1, 0))
        p.poly(sill, [(-w / 2 - .12, .15, .04), (w / 2 + .12, .15, .04), (w / 2 + .12, -1.25, -.20), (-w / 2 - .12, -1.25, -.20)], (0, .2, -1))
    if kind == 'boards':
        z = .2
        while z < h - .9:
            k = rng.uniform(.95, 1.3)
            with p.at(rng.uniform(-.35, .35), -.62 - rng.uniform(0, .1), z, roll=rng.uniform(-4, 4)):
                p.box('Wood:old', -w / 2 - rng.uniform(.3, .8), 0, 0, w / 2 + rng.uniform(.3, .8), .16, k, turn=True, off=U(rng))
            z += k + rng.choice([.06, .12, .55], p=[.5, .3, .2])
    if kind == 'curtain':
        for s in (-1, 1):                                    # hanging folds
            a, b = s * w / 2, s * w * rng.uniform(.16, .34)
            n = 5
            for i in range(n):
                u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                y, q = .95 + .18 * (i % 2), .95 + .18 * ((i + 1) % 2)
                lo = h * rng.uniform(.0, .12)
                uv = [(.52 + .46 * i / n, .02), (.52 + .46 * (i + 1) / n, .02), (.52 + .46 * (i + 1) / n, .46), (.52 + .46 * i / n, .46)]
                for g in (-1, 1):
                    p.poly('Sheet', [(u, y, lo), (v, q, lo), (v, q, h - .1), (u, y, h - .1)], (0, g, 0), uv)


def leaf(p, w, h, mat, knob=True):
    p.box(mat, .05, -.12, .1, w - .05, .12, h - .05)
    for z in (h * .12, h * .55):
        for y in (-.17, .12):
            p.box(mat, .6, y, z, w - .6, y + .05, z + h * .34, 'Y' if y < 0 else 'y')
    if knob:
        p.box('Rust:steel', w - .65, -.35, h * .46, w - .4, .35, h * .46 + .2)


def door(p, w, h, mat='Wood:brown', swing=0, frame='Wood:white', knob=True, real=False):
    """leaf hinged at x = 0 .. w, opened by swing degrees; frame round it. real: players can open it, the leaf becomes a model of its own"""
    for x0, x1 in ((-.3, 0), (w, w + .3)):
        p.box(frame, x0, -.45, 0, x1, .45, h + .3, 'z')
    p.box(frame, 0, -.45, h, w, .45, h + .3, 'xX')
    for y0, y1, k in ((-.62, -.3, 'Y'), (.3, .62, 'y')):     # wide casing on both faces of the wall
        for x0, x1 in ((-.75, -.1), (w + .1, w + .75)):
            p.box(frame, x0, y0, 0, x1, y1, h + .1, 'z' + k)
        p.box(frame, -.75, y0, h + .1, w + .75, y1, h + .75, k)
    if swing is not None:
        if real:
            a, (ux, uy) = math.radians(swing), p.M[:2, 0]
            vx, vy = p.M[:2, :2] @ (math.cos(a), math.sin(a))
            p.doors.append((*p.M[:3, 3], math.degrees(math.atan2(uy, ux)), w, h, mat, math.degrees(math.atan2(ux * vy - uy * vx, ux * vx + uy * vy))))
            return
        with p.at(0, 0, 0, swing):
            leaf(p, w, h, mat, knob)


def iron(p, x0, x1, y, scroll=True, h=3.4):
    """wrought-iron railing with rings"""
    for z in (.3, .95, h):
        p.box('Rust:dark', x0, y - .07, z, x1, y + .07, z + .13)
    n = max(2, round((x1 - x0) / .8))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        k = .13 if i in (0, n) else .055
        p.box('Rust:dark', x - k, y - k, 0 if k > .1 else .3, x + k, y + k, h + (.35 if k > .1 else 0), 'zZ' if k < .1 else 'z')
        if scroll and i < n:
            m, r = x + (x1 - x0) / n / 2, (x1 - x0) / n * .46
            c = .66 if i % 2 else h - .5
            r = min(r, .30) if i % 2 else r
            for j in range(8):
                a, b = math.pi * j / 4, math.pi * (j + 1) / 4
                for g in (-1, 1):
                    p.poly('Rust:dark', [(m + q * math.cos(t), y + g * .05, c + q * math.sin(t)) for q, t in ((r, a), (r, b), (r * .74, b), (r * .74, a))], (0, g, 0))


# ---------- panel block ----------
def plate(p, u0, u1, z0, z1, ops, mat, rng, y1=OUT - .62, gap=.11, ch=.2, back=None):
    """one precast facade panel hung in front of the wall, with open joints round it and deep window reveals"""
    back = OUT if back is None else back
    y1 += float(rng.uniform(-.07, .07))
    off = U(rng)
    a, b, c, d = u0 + gap, u1 - gap, z0 + gap, z1 - gap
    for q in cells(a + ch, b - ch, c + ch, d - ch, ops):
        p.poly(mat, [(q[0], y1, q[2]), (q[1], y1, q[2]), (q[1], y1, q[3]), (q[0], y1, q[3])], (0, -1, 0), off=off)
    y = y1 + ch
    A, B, E, F = a + ch, b - ch, c + ch, d - ch
    for q, n in (([(A, y1, E), (B, y1, E), (b, y, c), (a, y, c)], (0, -1, -1)), ([(A, y1, F), (B, y1, F), (b, y, d), (a, y, d)], (0, -1, 1)),
                 ([(A, y1, E), (A, y1, F), (a, y, d), (a, y, c)], (-1, -1, 0)), ([(B, y1, E), (B, y1, F), (b, y, d), (b, y, c)], (1, -1, 0)),
                 ([(a, y, c), (b, y, c), (b, back, c), (a, back, c)], (0, 0, -1)), ([(a, y, d), (b, y, d), (b, back, d), (a, back, d)], (0, 0, 1)),
                 ([(a, y, c), (a, y, d), (a, back, d), (a, back, c)], (-1, 0, 0)), ([(b, y, c), (b, y, d), (b, back, d), (b, back, c)], (1, 0, 0))):
        p.poly('Concrete', q, n, off=off)
    for l, r, lo, hi in (o[:4] for o in ops):
        for q, n in (([(l, lo), (l, hi)], (1, 0, 0)), ([(r, lo), (r, hi)], (-1, 0, 0)), ([(l, lo), (r, lo)], (0, 0, 1)), ([(l, hi), (r, hi)], (0, 0, -1))):
            p.poly('Concrete', [(q[0][0], y1, q[0][1]), (q[1][0], y1, q[1][1]), (q[1][0], back, q[1][1]), (q[0][0], back, q[0][1])], n, off=off)
        k = .32                                              # raised lip round the opening
        frame_lip(p, l, r, lo, hi, y1, k)
    return y1, off


def frame_lip(p, l, r, lo, hi, y, k):
    for a, b, c, d in ((l - k, l, lo - k, hi + k), (r, r + k, lo - k, hi + k), (l, r, hi, hi + k), (l, r, lo - k, lo)):
        block(p, 'Concrete', a, b, c, d, y, y - .13, .06, sides=False)


def broken(p, x, z, y, rng, r=2.2):
    """burst concrete with bare steel, on a panel face at y"""
    n = 11
    R = [r * rng.uniform(.55, 1.1) for _ in range(n)]
    P = [(x + R[i] * math.cos(2 * math.pi * i / n), z + R[i] * .8 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    I = [(x + (a - x) * .62, z + (b - z) * .62) for a, b in P]
    for i in range(n):
        j = (i + 1) % n
        p.poly('Concrete', [(P[i][0], y - .02, P[i][1]), (P[j][0], y - .02, P[j][1]), (I[j][0], y - .07, I[j][1]), (I[i][0], y - .07, I[i][1])], ((x - P[i][0]) * .4, -1, (z - P[i][1]) * .4), off=(3, 5))
    p.poly('Stucco:dark', [(a, y - .06, b) for a, b in I], (0, -1, 0))
    for k in (-.5, .1, .6):
        p.tube('Rust:wine', [(x + k * r - .1, y - .12, z - r * .75), (x + k * r, y - .16, z), (x + k * r + rng.uniform(-.2, .2), y - rng.uniform(.12, .5), z + r * .72)], .055, 4, False)
    p.tube('Rust:wine', [(x - r * .8, y - .18, z + .3), (x + r * .8, y - .18, z + .2)], .05, 4, False)
    p.decal(10, (x, y, z - r * 1.6), (r * .8, 0, 0), (0, 0, r * 1.2))


def corrugated(p, mat, x0, x1, y, z0, z1, d=.13, pitch=.5):
    n = max(2, round((x1 - x0) / pitch * 2))
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        s, e = y + d * (i % 2), y + d * ((i + 1) % 2)
        for g in (-1, 1):
            p.poly(mat, [(a, s, z0), (b, e, z0), (b, e, z1), (a, s, z1)], ((e - s) * g * 1., g, 0))


def balcony(p, kind, rng, style):
    """behind the living room, x -5 .. 5 from its middle, hanging out over -y; y = 0 is the facade"""
    if kind == 'none':
        return
    dep = 5.
    M = 'Stone' if style == 'brick' else 'Concrete'
    off = U(rng)
    if style == 'brick':
        ledge(p, M, -5.5, 5.5, [(dep - .7, -1.0), (dep - .35, -.8), (dep - .3, -.5), (dep, -.35), (dep, 0)], 0, 0, off)
    else:
        block(p, M, -5.3, 5.3, -.85, 0, 0, -dep, .14, off)
        for s in (-1, 1):                                    # slim side walls that tie the balconies into one column
            block(p, M, s * 5.55 - .3, s * 5.55 + .3, -1, 10.95, 0, -dep + .6, .08, off)
    p.rect(M, -5.2, -dep + .1, 5.2, 0, .01), p.solid(-5.3, -dep, -.9, 5.3, 0, 0)
    shade(p, 0, 0, -.9, 5.2, 1.3)
    if kind == 'fallen':
        broken(p, -2, -.35, -dep, rng, .8)
        for x in (-4.8, 1.2, 4.8):
            p.tube('Rust:steel', [(x, -dep + .3, 0), (x + rng.uniform(-.5, .5), -dep - .3, 1.3), (x + rng.uniform(-1, 1), -dep - 1.4, 1.9)], .1, 5)
        return
    p.solid(-5.2, -dep, 0, 5.2, -dep + .4, 3.6), p.solid(-5.2, -dep, 0, -4.8, 0, 3.6), p.solid(4.8, -dep, 0, 5.2, 0, 3.6)
    if style == 'brick':
        iron(p, -5.1, 5.1, -dep + .3)
        for s in (-1, 1):
            with p.at(s * 5.1, -dep / 2 + .15, 0, 90):
                iron(p, -dep / 2 + .15, dep / 2 - .15, 0, False)
        for x in (-3.9, 3.9):                                # scrolled brackets
            q = [(0, -1.0), (-4.0, -1.0), (-4.1, -1.35), (-3.3, -1.75), (-2.1, -2.0), (-1.3, -2.8), (-.95, -3.9), (0, -4.1)]
            for g in (-1, 1):
                for a, b in zip(q[1:], q[2:]):
                    p.poly(M, [(x + g * .45, 0, -1.0), (x + g * .45, *a), (x + g * .45, *b)], (g, 0, 0), off=off)
            for a, b in zip(q[1:], q[2:]):
                p.poly(M, [(x - .45, *a), (x + .45, *a), (x + .45, *b), (x - .45, *b)], (0, b[1] - a[1], a[0] - b[0]) if b[1] < a[1] else (0, -1, 0), off=off)
    else:
        tint = str(rng.choice(['wine', 'cream', 'teal', 'white']))
        corrugated(p, 'Rust:' + tint, -5.0, 5.0, -dep + .05, .4, 3.35)
        for s in (-1, 1):
            with p.at(s * 5.05, 0, 0, 90):
                corrugated(p, 'Rust:' + tint, -dep + .1, -.7, 0, .4, 3.35) if 0 else None
        for x in np.linspace(-5, 5, 5):
            p.box('Rust:steel', x - .08, -dep + .18, 0, x + .08, -dep + .34, 3.4, 'zZ')
        for z in (.36, 3.35):
            p.box('Rust:steel', -5.2, -dep - .02, z, 5.2, -dep + .36, z + .14)
    if kind == 'glazed':
        for x in np.linspace(-5, 5, 5):
            p.box('Wood:white', x - .13, -dep + .02, 3.5, x + .13, -dep + .30, 10.9, 'zZ')
        p.box('Wood:white', -5.1, -dep, 10.7, 5.1, -dep + .32, 10.98)
        for i in range(4):
            x = -5 + i * 2.5
            sash(p, 'Wood:white', x + .13, 3.5, x + 2.37, 8.4, -dep + .05, rng.choice(['whole', 'shards', 'none']), rng, 40 if i == 2 else 0)
            sash(p, 'Wood:white', x + .13, 8.4, x + 2.37, 10.7, -dep + .05, rng.choice(['whole', 'shards', 'none']), rng)
    if kind == 'plants':
        block(p, 'Wood:old', -4.6, 4.6, 2.4, 3.3, -dep - .05, -dep - .95, .08)
        for i in range(8):
            x = -4.0 + i * 1.12 + rng.uniform(-.5, .5)
            L = rng.choice([.8, 1.3, 2.0, 3.0, 4.1]) * rng.uniform(.85, 1.15)
            p.card('Leaf:moss', (x, -dep - 1.0 - .05 * (i % 4), 3.4 - L), (.75 + .14 * L, rng.uniform(-.25, .25), 0), (rng.uniform(-.2, .2), -.15, L), 1, nrm=(rng.uniform(-.4, .4), -.8, .6), both=False)
        for i in range(7):
            a = i * 1.1
            p.card(('Leaf:amber', 'Leaf:rust')[i % 2], (-4 + i * 1.3, -dep - .4, 4.2), (1.2 * math.cos(a), 1.2 * math.sin(a), 0), (0, 0, 1.3), 0, nrm=(0, -.5, .9))
    if kind == 'laundry':
        for i, x in enumerate((-3.4, -.6, 2.8)):
            p.card('Sheet', (x, -dep + 1.2, 6.7 - .2 * i), (1.1, .12, 0), (0, .1, 1.6 + .2 * i), 3)
        p.tube('Rust:steel', [(-5.2, -dep + 1.2, 8.5), (0, -dep + 1.2, 8.35), (5.2, -dep + 1.2, 8.5)], .04, 3, False)


# ---------- brick house ----------
def surround(p, w, h, k, rng, arch=0):
    """stone frame of a window; k 0 plain, 1 straight hood, 2 pointed hood. y = 0 is the brick face, opening from z 0"""
    S, off = 'Stone', U(rng)
    for s in (-1, 1):                                        # two-step architrave
        a, b = sorted((s * w / 2, s * (w / 2 + .95)))
        block(p, S, a, b, 0, h - arch, 0, -.32, .07, off, skip='b' + ('t' if not arch else 't'))
        a, b = sorted((s * (w / 2 + .62), s * (w / 2 + 1.05)))
        block(p, S, a, b, 0, h - arch + (0 if arch else .95), -.30, -.52, .08, off, skip='b')
    ledge(p, S, -w / 2 - 1.5, w / 2 + 1.5, [(.55, -.75), (.75, -.62), (.95, -.3), (1.0, -.08), (.6, .02)], 0, 0, off)
    for x in (-w / 2 - .75, w / 2 + .75):
        block(p, S, x - .36, x + .36, -1.95, -.72, 0, -.62, .16, off)
        block(p, S, x - .26, x + .26, -2.35, -1.95, 0, -.34, .12, off)
    shade(p, 0, 0, -.75, w / 2 + 1.2, 1.5)
    if arch:
        n = 9
        r0, z0 = w / 2, h - arch
        for i in range(n):
            a, b = math.pi * (i + .06) / n, math.pi * (i + .94) / n
            big, y = (1.75, -.85) if i == n // 2 else (1.25, -.5)
            Q = lambda r, t, e=0.: (r * math.cos(t), z0 + (arch * (r / r0) if r <= r0 * 1.001 else arch + (r - r0)) * math.sin(t))
            o = [Q(r0, a), Q(r0 + big, a), Q(r0 + big, b), Q(r0, b)]
            c = np.mean(o, 0)
            q = [(c[0] + (x - c[0]) * .86, c[1] + (z - c[1]) * .86) for x, z in o]
            p.poly(S, [(x, y, z) for x, z in q], (0, -1, 0), off=(off[0] + i, off[1]))
            for j in range(4):
                (x, z), (u, v), (xx, zz), (uu, vv) = q[j], q[(j + 1) % 4], o[j], o[(j + 1) % 4]
                p.poly(S, [(x, y, z), (u, y, v), (uu, y + .14, vv), (xx, y + .14, zz)], (x + u - 2 * c[0], -.4, z + v - 2 * c[1]), off=off)
                p.poly(S, [(xx, y + .14, zz), (uu, y + .14, vv), (uu, 0, vv), (xx, 0, zz)], (x + u - 2 * c[0], 0, z + v - 2 * c[1]), off=off)
        return
    block(p, S, -w / 2 - .95, w / 2 + .95, h, h + .95, 0, -.32, .07, off, skip='b')
    x = w / 2 + 1.05
    if k == 0:                                               # flat arch of cut stones with a keystone
        for i in range(5):
            a, b = -x + 2 * x * i / 5, -x + 2 * x * (i + 1) / 5
            block(p, S, a + .02, b - .02, h + .02, h + (1.75 if i == 2 else 1.35), 0, -.72 if i == 2 else -.5, .09, off)
        return
    ledge(p, S, -x - .55, x + .55, [(.35, .95), (.5, 1.25), (.95, 1.4), (1.05, 1.7), (1.4, 1.85), (1.45, 2.15), (1.0, 2.25)], 0, h, off)
    for s in (-1, 1):
        block(p, S, s * (x - .05) - .33, s * (x - .05) + .33, h - .35, h + 1.0, -.3, -.9, .13, off)
    shade(p, 0, -.32, h + .9, x, .6)
    if k == 2:
        t, z, y = x + .55, h + 2.25, -1.45
        p.poly(S, [(-t + .9, -.45, z), (t - .9, -.45, z), (0, -.45, z + 1.35)], (0, -1, 0), off=off)
        for s in (-1, 1):
            q = [(s * t, z), (0, z + 1.85), (0, z + 1.35), (s * (t - .95), z)]
            p.poly(S, [(a, y, b) for a, b in q], (0, -1, 0), off=off)
            p.poly(S, [(s * t, y, z), (0, y, z + 1.85), (0, 0, z + 1.85), (s * t, 0, z)], (s * .5, 0, 1), off=off)
            p.poly(S, [(s * (t - .95), y, z), (0, y, z + 1.35), (0, 0, z + 1.35), (s * (t - .95), 0, z)], (-s * .5, 0, -1), off=off)
        with p.at(0, -.45, z + .55, tilt=90):
            p.lathe(S, [(.42, 0), (.42, .18), (.2, .3), (0, .3)], 10)


def lintel(p, w, h, rng):
    """yard side: standing bricks over the window and a brick sill"""
    n, off = 1, U(rng)
    x = w / 2 + .9
    y, t = -.18, 1.35
    p.poly('Brick:white', [(-x, y, h), (x, y, h), (x + .3, y, h + t), (-x - .3, y, h + t)], (0, -1, 0), [((h) / 8, (-x) / 8), (h / 8, x / 8), ((h + t) / 8, (x + .3) / 8), ((h + t) / 8, (-x - .3) / 8)])
    for q, n in (([(-x, h), (x, h)], (0, 0, -1)), ([(-x - .3, h + t), (x + .3, h + t)], (0, 0, 1)), ([(-x, h), (-x - .3, h + t)], (-1, 0, 0)), ([(x, h), (x + .3, h + t)], (1, 0, 0))):
        p.poly('Brick:white', [(q[0][0], y, q[0][1]), (q[1][0], y, q[1][1]), (q[1][0], 0, q[1][1]), (q[0][0], 0, q[0][1])], n)
    block(p, 'Stone', -w / 2 - .5, w / 2 + .5, -.7, 0, 0, -.55, .1, off)
    shade(p, 0, 0, -.7, w / 2 + .3, 1.6)


def ashlar(p, u0, u1, z0, z1, ops, rng, course=2., length=4.2, y0=OUT, dep=.42, whole=False):
    """courses of cut stone with sunk joints; ops as (a, b, lo, hi[, arch rise])"""
    n = max(1, round((z1 - z0) / course))
    ch = (z1 - z0) / n
    for k in range(n):
        a, b = z0 + k * ch, z0 + (k + 1) * ch
        cut = []
        for o in ops:
            lo, hi, rise = o[2], o[3], o[4] if len(o) > 4 else 0
            if b <= lo + .05 or a >= hi - .05:
                continue
            c, half = (o[0] + o[1]) / 2, (o[1] - o[0]) / 2
            if rise and a > hi - rise:
                half *= math.sqrt(max(0, 1 - ((a - hi + rise) / rise) ** 2))
            cut.append((c - half, c + half))
        for l, r, _, _ in cells(u0, u1, 0, 1, [(x, y, 0, 1) for x, y in cut]):
            if r - l < .15:
                continue
            m = 1 if whole else max(1, round((r - l) / length))
            shift = .5 * (k % 2) * (r - l) / m if m > 1 else 0
            cutp = sorted({l, r} | {min(max(l + (r - l) * i / m + shift, l), r) for i in range(m + 1)})
            cutp = [q for i, q in enumerate(cutp) if i == 0 or q - cutp[i - 1] > .35 or q == r]
            for c, d in zip(cutp, cutp[1:]):
                block(p, 'Stone', c, d, a, b, y0, y0 - dep - float(rng.uniform(-.05, .05)), .13, U(rng), sides=False)


def frame_block(p, a, b, c, d, t, y, off):
    for q in ((a, a + t, c, d), (b - t, b, c, d), (a + t, b - t, c, c + t), (a + t, b - t, d - t, d)):
        block(p, 'Stone', *q, 0, y, .06, off)


BAY = [(-6.0, 0.), (-3.9, -3.7), (3.9, -3.7), (6.0, 0.)]    # plan of the bay window


def bay(p, rng, v, inside):
    """three-sided bay of one storey, centred on x = 0, y = 0 the facade, storey floor at 0"""
    for i, ((ax, ay), (bx, by)) in enumerate(zip(BAY, BAY[1:])):
        L = math.hypot(bx - ax, by - ay)
        with p.at((ax + bx) / 2, (ay + by) / 2, 0, math.degrees(math.atan2(by - ay, bx - ax))):
            w = L - 1.5 if i != 1 else L - 1.7
            op = [(-w / 2, w / 2, 3.0, 9.3)]
            p.wall('x', .3, .6, -L / 2, L / 2, -1, 11, op, 'Brick:white', inside, 'Stone', off=(0, 1))
            off = U(rng)
            for s in (-1, 1):                                # corner posts
                a, b = sorted((s * w / 2 + s * .12, s * L / 2))
                block(p, 'Stone', a, b, 3.1, 9.2, 0, -.3, .08, off)
            frame_block(p, -w / 2 + .2, w / 2 - .2, .15, 2.0, .3, -.2, off)
            with p.at(0, 0, 1.08, tilt=90):
                p.lathe('Stone', [(.42, 0), (.42, .16), (.2, .28), (0, .28)], 10) if i == 1 else None
            ledge(p, 'Stone', -L / 2 - .42, L / 2 + .42, [(.3, 2.3), (.55, 2.5), (.75, 2.75), (.7, 3.0)], 0, 0, off)
            ledge(p, 'Stone', -L / 2 - .42, L / 2 + .42, [(.25, 9.4), (.35, 9.75), (.75, 9.9), (.85, 10.3), (1.05, 10.45), (1.05, 10.8), (.2, 11)], 0, 0, off)
            with p.at(0, .1, 3.0):
                window(p, w, 6.3, rng, 'Wood:brown', rng.choice(['', 'curtain']), .5 if i == 1 else .5, None, vent=i == 1)
            shade(p, 0, 0, 2.3, w / 2, 1.1)
    pts = [(x * .97, y + .3 if y else 1.2) for x, y in BAY]
    p.poly('Parquet', [(x, y, .02) for x, y in pts], (0, 0, 1)), p.poly('Stucco:white', [(x, y, 10.95) for x, y in pts], (0, 0, -1))
    p.poly('Stone', [(x, y, -1) for x, y in BAY], (0, 0, -1)), p.poly('Stone', [(x, y, 11) for x, y in BAY], (0, 0, 1))
    p.solid(-5, -3.6, -1, 5, .5, 0)


def outside(p, style, v, rng, z0, first):
    """front and back of one storey, storey floor at 0. The stairwell strip sits half a storey higher, as in real houses"""
    (outside_brick if style == 'brick' else outside_panel)(p, v, rng, first)


FRONT = ((-22, 6.4), (-11.5, 4.2), (11.5, 4.2), (22, 6.4))   # middle and width of the front windows


def rooms(v):
    return lambda x: 'Stucco:' + v['kitchen'] if abs(x) > 16 else 'Paper:' + v['paper'][1 if x < 0 else 0]


def outside_panel(p, v, rng, first):
    zw, hw = 3., 5.6
    inner = rooms(v)
    skins = ('Panel:pale', 'Panel:pale', 'Panel:grey', 'Panel:cream')
    skin = lambda: str(rng.choice(skins))
    faces = []
    for u0, u1, x, w in ((-28, -16, *FRONT[0]), (-16, -7, *FRONT[1]), (7, 16, *FRONT[2]), (16, 28, *FRONT[3])):
        op = [(x - w / 2, x + w / 2, zw, zw + hw)]
        p.wall('x', -22, 1, u0, u1, -1, 11, op, 'Stucco:dark', inner(x), 'Concrete')
        y, _ = plate(p, u0, u1, -1, 11, op, skin(), rng)
        with p.at(x, -22, zw):
            window(p, w, hw, rng, 'Wood:white', rng.choice(['', 'curtain', 'boards'], p=[.60, .25, .15]) if not first else rng.choice(['', 'boards']))
        shade(p, x, y, zw - .33, w / 2 + .2, 1.55)
        p.decal(int(rng.integers(2)), (x + rng.uniform(-1, 1), y - .01, zw - 2.2), (w * .42, 0, 0), (0, 0, 1.8))
        shade(p, (u0 + u1) / 2, y, 10.8, (u1 - u0) / 2 - .3, .7)
        faces.append((u0, u1, x, w, y))
    # stair strip 5 .. 17: small windows between concrete ribs
    op = [(-2.6, 2.6, 9.2, 13.8)]
    p.wall('x', -22, 1, -7, 7, 5, 17, op, 'Stucco:dark', 'Stucco:' + v['stair'], 'Concrete')
    y, off = plate(p, -7, 7, 5, 17, op, 'Panel:red', rng)
    for x in (-6.1, -4.9, -3.7, 3.7, 4.9, 6.1):
        block(p, 'Concrete', x - .26, x + .26, 5.35, 16.65, y, y - .62, .1, (off[0] + x, off[1]))
    with p.at(0, -22, 9.2):
        window(p, 5.2, 4.6, rng, 'Wood:white', split=.5, vent=False)
    shade(p, 0, y, 9, 2.7, 1.6)
    # one burst corner a storey
    u0, u1, x, w, y = faces[int(rng.integers(4))]
    e = u1 if abs(u1) > abs(u0) else u0
    broken(p, e - math.copysign(2.4, e), rng.choice([.9, 9.6]), y, rng, rng.uniform(1.1, 1.7))
    # back
    with p.at(rot=180):
        for s in (-1, 1):
            k = v['balcony'][0 if s < 0 else 1]
            a = [(8 * s - 3.8, 8 * s + .2, 0, 8.4), (8 * s + .2, 8 * s + 4.2, 3, 8.4)] if k != 'none' else [(8 * s - 3.8, 8 * s + 4.2, 3, 8.4)]
            u0, u1 = sorted((0, 16 * s))
            p.wall('x', -22, 1, u0, u1, -1, 11, a, 'Stucco:dark', 'Paper:' + v['paper'][0 if s > 0 else 1], 'Concrete')
            y, _ = plate(p, u0, u1, -1, 11, a if k == 'none' else [(8 * s - 3.8, 8 * s + 4.2, 0, 8.4)], skin(), rng)
            u0, u1 = sorted((16 * s, 28 * s))
            op = [(22 * s - 3.2, 22 * s + 3.2, zw, zw + hw)]
            p.wall('x', -22, 1, u0, u1, -1, 11, op, 'Stucco:dark', 'Paper:' + v['paper'][1 if s > 0 else 0], 'Concrete')
            y2, _ = plate(p, u0, u1, -1, 11, op, skin(), rng)
            with p.at(22 * s, -22, zw):
                window(p, 6.4, hw, rng, 'Wood:white', rng.choice(['', 'curtain']))
            shade(p, 22 * s, y2, zw - .33, 3.4, 1.55)
            p.decal(int(rng.integers(2)), (22 * s, y2 - .01, zw - 2.2), (2.8, 0, 0), (0, 0, 1.8))
            if k == 'none':
                with p.at(8 * s + .2, -22, 3):
                    window(p, 8, 5.4, rng, split=.5)
                continue
            block(p, 'Concrete', 8 * s + .2, 8 * s + 4.2, 0, 3, OUT, y + .1, .06)
            with p.at(8 * s + 2.2, -22, 3):
                window(p, 4, 5.4, rng, split=.5)
            with p.at(8 * s - 3.5, -22, 0):
                door(p, 3.4, 8.1, 'Wood:white', 75 if rng.random() < .6 else None)
            with p.at(8 * s, y, 0):
                balcony(p, k, rng, 'panel')


def outside_brick(p, v, rng, first):
    zw, hw = 3., 6.2
    inner = rooms(v)
    skin = 'Brick:white'
    arch = 1.6 if first else 0
    ops = []
    for u0, u1, x, w in ((-28, -16, *FRONT[0]), (-16, -7, *FRONT[1]), (7, 16, *FRONT[2]), (16, 28, *FRONT[3])):
        if abs(x) > 16 and not first:                        # bay window with a wide opening into the room
            p.wall('x', -22, 1, u0, u1, -1, 11, [(x - 4.6, x + 4.6, 0, 9.8)], skin, inner(x), 'Stucco:' + v['kitchen'], off=U(rng))
            with p.at(x, OUT, 0):
                bay(p, rng, v, inner(x))
            continue
        low = abs(x) > 16                                   # only on the ground floor: straight and lower, below the bay
        arch, hw = (0, 4.7) if low else (1.6 if first else 0, 6.2)
        op = (x - w / 2, x + w / 2, zw, zw + hw, arch) if arch else (x - w / 2, x + w / 2, zw, zw + hw)
        ops.append(op)
        p.wall('x', -22, 1, u0, u1, -1, 11, [op], 'Stucco:dark' if first else skin, inner(x), 'Stone', off=(0, 1))
        with p.at(x, -22, zw):
            window(p, w, hw, rng, 'Wood:brown', rng.choice(['', 'curtain', 'boards'], p=[.6, .3, .1]) if not first else rng.choice(['', 'boards']), sill=None)
        with p.at(x, OUT - (.42 if first else 0), zw):
            surround(p, w, hw, 0 if low else (0, 1, 2)[v['n'] % 3], rng, arch)
    hw = 6.2
    # stair strip 5 .. 17 between flat pillars
    p.wall('x', -22, 1, -7, 7, 5, 17, [(-2.6, 2.6, 9.2, 13.8)], skin, 'Stucco:' + v['stair'], 'Stone', off=(0, 0))
    with p.at(0, -22, 9.2):
        window(p, 5.2, 4.6, rng, 'Wood:brown', split=.5, vent=False, sill=None, bars=1)
    with p.at(0, OUT, 9.2):
        surround(p, 5.2, 4.6, 0, rng)
    if first:
        for a, b in ((-28, -7), (7, 28)):
            ashlar(p, a, b, -1, 10, ops, rng)
            ledge(p, 'Stone', a, b, [(q + .4, z) for q, z in BAND], OUT, 9.95, U(rng))
        for s in (-1, 1):                                    # brackets that carry the bays
            for i, (k, z) in enumerate(((1.0, 11), (.82, 10.5), (.55, 10.0), (.25, 9.5))):
                q = [(s * 22 + x * k, OUT + y * k) for x, y in BAY]
                p.poly('Stone', [(a, b, z) for a, b in q], (0, 0, -1)) if i else None
                if i < 3:
                    k2, z2 = ((1.0, 11), (.82, 10.5), (.55, 10.0), (.25, 9.5))[i + 1]
                    r = [(s * 22 + x * k2, OUT + y * k2) for x, y in BAY]
                    for a, b, c, d in zip(q, q[1:], r, r[1:]):
                        p.poly('Stone', [(*a, z), (*b, z), (*b, z - .22), (*a, z - .22)], (a[0] + b[0] - s * 44, a[1] + b[1] - 2 * OUT - .1, 0))
                        p.poly('Stone', [(*a, z - .22), (*b, z - .22), (*d, z2), (*c, z2)], (a[0] + b[0] - s * 44, a[1] + b[1] - 2 * OUT - .1, -3))
    else:
        for s in (-1, 1):
            a, b = sorted((s * 7, s * 16))
            ledge(p, 'Stone', a, b, [(.2, 0), (.3, .3), (.5, .45), (.5, .75), (.1, .9)], OUT, 10.4, U(rng))
    for s in (-1, 1):                                        # flat brick pillars
        a, b = sorted((s * 6.2, s * 8.0))
        block(p, skin, a, b, 5 if first else -1, 11 if not first else 11, OUT, OUT - .55, .05, (0, 1), skip='bt')
    # rain pipe
    with p.at(8.9, OUT - .75, 0):
        z = -5 if first else -1
        p.tube('Rust:zinc', [(0, 0, z), (0, 0, 11)], .34, 8, False)
        for q in (2, 8):
            p.lathe('Rust:zinc', [(.42, q), (.42, q + .3)], 8), p.box('Rust:zinc', -.1, .3, q, .1, .8, q + .25, 'y')
        if first:
            p.tube('Rust:zinc', [(0, 0, -4.4), (0, -.9, -5)], .36, 8)
    # yard side: brick arches, iron balconies
    with p.at(rot=180):
        for s in (-1, 1):
            k = v['balcony'][0 if s < 0 else 1]
            a = [(8 * s - 3.8, 8 * s + .2, 0, 8.4), (8 * s + .2, 8 * s + 4.2, 3, 8.4)] if k != 'none' else [(8 * s - 3.8, 8 * s + 4.2, 3, 8.4)]
            u0, u1 = sorted((0, 16 * s))
            p.wall('x', -22, 1, u0, u1, -1, 11, a, skin, 'Paper:' + v['paper'][0 if s > 0 else 1], 'Stone', off=(0, 1))
            u0, u1 = sorted((16 * s, 28 * s))
            p.wall('x', -22, 1, u0, u1, -1, 11, [(22 * s - 3.2, 22 * s + 3.2, zw, zw + hw)], skin, 'Paper:' + v['paper'][1 if s > 0 else 0], 'Stone', off=(0, 1))
            with p.at(22 * s, -22, zw):
                window(p, 6.4, hw, rng, 'Wood:brown', rng.choice(['', 'curtain']), sill=None)
            with p.at(22 * s, OUT, zw):
                lintel(p, 6.4, hw, rng)
            with p.at(8 * s + .2, OUT, 3):
                lintel(p, 8, 5.4, rng) if k == 'none' else None
            if k == 'none':
                with p.at(8 * s + .2, -22, 3):
                    window(p, 8, 5.4, rng, 'Wood:brown', split=.5, sill=None)
                continue
            with p.at(8 * s + 2.2, -22, 3):
                window(p, 4, 5.4, rng, 'Wood:brown', split=.5, sill=None)
            with p.at(8 * s - 3.5, -22, 0):
                door(p, 3.4, 8.1, 'Wood:brown', 75 if rng.random() < .6 else None, 'Wood:brown')
            with p.at(8 * s + .2, OUT, 0):
                block(p, 'Stone', -4.9, 4.9, 8.5, 9.6, 0, -.4, .1, U(rng))
            with p.at(8 * s, OUT, 0):
                balcony(p, k, rng, 'brick')
        ledge(p, 'Brick:white', -28, 28, [(.25, 0), (.25, .33), (.5, .34), (.5, .67), (.25, .68), (.25, 1.)], OUT, 10.2)


# ---------- ground floor ----------
def lamp(p, z=0):
    """porch lamp on a bracket, y = 0 the wall"""
    p.tube('Rust:dark', [(0, 0, 0), (0, -.9, .5), (0, -1.5, .3)], .08, 5)
    with p.at(0, -1.5, -1.05):
        p.lathe('Glow', [(0, .1), (.3, .15), (.36, .9), (0, .95)], 7)
        p.lathe('Rust:dark', [(.6, .9), (.3, 1.25), (0, 1.4)], 8), p.lathe('Rust:dark', [(0, 0), (.36, .0), (.36, .14)], 8)
        for a in range(0, 360, 90):
            with p.at(rot=a):
                p.box('Rust:dark', .36, -.03, .1, .42, .03, .95, 'zZ')


def foot(p, style, v, rng, entry=True):
    """from the street to the first floor: plinth, lobby, front door with canopy (panel) or stoop (brick)"""
    brick = style == 'brick'
    S = 'Stucco:' + v['stair']
    base = 'Stone' if brick else 'Concrete'
    lob = -2.4 if brick else -5.                             # height of the lobby floor
    y0 = -7 - (0 - lob) * 2                                  # steps of .5 up to the landing
    for x0, x1 in ((-28, -7), (7, 28)):
        o = (x0 + 8, x0 + 11.4, -3.3, -1.7)
        p.wall('x', -22, 1.5, x0, x1, -5, -1, [o], 'Stucco:dark', '-', 'Stucco:dark')
        p.poly('Stucco:dark', [(o[0], -21.4, o[2]), (o[1], -21.4, o[2]), (o[1], -21.4, o[3]), (o[0], -21.4, o[3])], (0, -1, 0))
        if brick:
            ashlar(p, x0, x1, -5, -1.55, [o], rng, 1.72, 5.4, -22.75, .5)
        else:
            for a, b in ((x0, x0 + 8), (x0 + 11.4, x1)):
                for i in range(max(1, round((b - a) / 3.4))):
                    n = max(1, round((b - a) / 3.4))
                    block(p, 'Concrete', a + (b - a) * i / n, a + (b - a) * (i + 1) / n, -5, -1.4, -22.75, -23.35, .12, U(rng))
            block(p, 'Concrete', o[0], o[1], -5, -3.3, -22.75, -23.35, .12, U(rng))
        ledge(p, base, x0, x1, [(.75, -.6), (.95, -.45), (.95, -.1), (.3, .12)], -22.6, -1.0, U(rng))
        for i in range(5):
            p.tube('Rust:steel', [(o[0] + .4 + i * .65, -22.9, -3.3), (o[0] + .4 + i * .65, -22.9, -1.7)], .07, 4, False)
        for i in range(3):                                   # splash and moss at the ground
            x = x0 + 3.5 + i * 7
            p.decal(12, (x, -23.37, -4.1), (-3.5, 0, 0), (0, 0, -.9))
            for j in range(4):
                a, q = rng.uniform(0, 3.1), rng.uniform(.6, 1.2)
                p.card(('Leaf:dry', 'Leaf:moss')[j % 2], (x + rng.uniform(-3, 3), -23.6 - rng.uniform(0, .5), -5 + q * .9), (q * math.cos(a), q * .5 * math.sin(a), 0), (0, -.15, q), 3, nrm=(0, -.3, 1))
    with p.at(rot=180):
        p.wall('x', -22, 1.5, -28, 28, -5, -1, (), 'Stucco:dark', '-')
        ashlar(p, -28, 28, -5, -1.4, (), rng, 1.8, 7, -22.75, .45) if brick else [block(p, 'Concrete', -28 + i * 4, -24 + i * 4, -5, -1.4, -22.75, -23.35, .12, U(rng)) for i in range(14)]
        ledge(p, base, -28, 28, [(.75, -.6), (.95, -.45), (.95, -.1), (.3, .12)], -22.6, -1.0, U(rng))
    # lobby
    top = lob + 7.7
    ht = min(top, 5)
    p.wall('x', -22, 1.0, -7, 7, -5, 5, [(-2.6, 2.6, lob, ht)], 'Stucco:dark', S, base)
    if brick:
        ashlar(p, -7, 7, -5, 5, [(-2.6, 2.6, -5, ht)], rng, 2.0, 3)
    else:
        plate(p, -7, 7, -5, 5, [(-2.6, 2.6, -5, ht)], 'Panel:red', rng)
    p.rect('Tiles:sand', -6.6, -21.5, 6.6, -7, lob + .02), p.solid(-7, -22.5, lob - 1, 7, -7, lob)
    p.rect(base, -2.6, -23.2, 2.6, -21.4, lob + .015)
    for s in (-1, 1):
        p.wall('y', s * 7, .8, -22, -7, lob, 0, (), S, S)
    p.wall('x', -7, .5, 0, 7, lob, -.5, (), S, '-')
    for i in range(round(-lob / .5)):
        a, z = y0 + i, lob + .5 * (i + 1)
        p.poly('Concrete', [(-6.6, a, z - .5), (0, a, z - .5), (0, a, z), (-6.6, a, z)], (0, -1, 0))
        p.rect('Concrete', -6.6, a, 0, a + 1, z), p.poly('Concrete', [(0, a, z - .5), (0, a, z), (0, a + 1, z)], (1, 0, 0))
    p.poly(S, [(0, y0, lob), (0, -7, lob), (0, -7, 0)], (1, 0, 0))
    p.ramp(-6.8, y0, lob, 0, -7, 0, '+y')
    for i in range(6):                                       # letter boxes
        with p.at(6.55, -19.5 + (i % 3) * 1.5, lob + 3.4 + (i // 3) * 1.3, 90):
            p.box('Rust:' + ('teal', 'cream')[i % 2], -.65, 0, 0, .65, .5, 1.15)
    dh = ht - lob
    with p.at(-2.5, -22, lob):
        door(p, 5, dh - .3, 'Wood:brown' if brick else 'Rust:teal', 105, 'Wood:brown' if brick else 'Rust:steel', real=True)
    (stoop if brick else canopy)(p, lob, rng)


def stoop(p, lob, rng):
    """stone steps with iron railings and a door case with half columns"""
    S = 'Stone'
    for i in range(5):
        z = -5 + .52 * (i + 1)
        y = -23.0 - 6 + i * 1.1
        ledge(p, S, -4.95, 4.95, [(-y - 23 - .12, -.52), (-y - 23 - .12, -.17), (-y - 23 + .12, -.13), (-y - 23 + .12, -.03), (-y - 23 + .04, 0)], -23, z, U(rng), False)
    p.rect(S, -5, -24.8, 5, -22.5, lob + .01)
    p.ramp(-5, -29, -5, 5, -24, lob, '+y'), p.solid(-5, -24, -5, 5, -22.4, lob)
    for s in (-1, 1):
        a, b = s * 5.75 - .75, s * 5.75 + .75
        for y1, y2, z in ((-29.6, -26.6, -4.1), (-26.6, -23, -2.7)):
            p.box(S, a, y1, -5, b, y2, z - .3, 'zYZ'), p.solid(a, y1, -5, b, y2, z)
            p.box(S, a - .15, y1 - .15, z - .3, b + .15, y2, z, 'z')
        for y, z in ((-28.7, -4.1), (-23.9, -2.7)):          # newel posts with balls
            with p.at(s * 5.75, y, z):
                p.box(S, -.6, -.6, 0, .6, .6, .5, 'z'), p.box(S, -.45, -.45, .5, .45, .45, 2.9, 'zZ'), p.box(S, -.65, -.65, 2.9, .65, .65, 3.25)
                p.lathe(S, [(.25, 3.25), (.3, 3.4), (.58, 3.8), (.62, 4.1), (.45, 4.5), (0, 4.7)], 12)
        for i in range(1, 6):
            t = i / 6
            y, z = -28.7 + 4.8 * t, -1.6 + 1.4 * t
            p.tube('Rust:dark', [(s * 5.75, y, -4.1 if t < .43 else -2.7), (s * 5.75, y, z)], .07, 5, False)
        p.tube('Rust:dark', [(s * 5.75, -28.3, -1.55), (s * 5.75, -24.3, -.35)], .14, 6), p.tube('Rust:dark', [(s * 5.75, -28.3, -2.9), (s * 5.75, -24.3, -1.75)], .07, 5)
    y = OUT - .42
    for s in (-1, 1):
        with p.at(s * 4.0, y - .35, lob):                    # half columns
            block(p, S, -1.0, 1.0, 0, .9, .4, -.75, .1), block(p, S, -1.0, 1.0, 6.9, 7.5, .4, -.75, .1)
            p.lathe(S, [(.85, .9), (.85, 1.1), (.68, 1.3), (.70, 3), (.60, 6.3), (.72, 6.45), (.62, 6.6), (.9, 6.9)], 12)
        with p.at(s * 6.35, OUT - .42, 2.6):
            lamp(p)
    z = lob + 7.5
    ledge(p, S, -5.3, 5.3, [(1.15, 0), (1.2, .7), (1.35, .75), (1.4, 1.0), (1.8, 1.25), (1.95, 1.6), (1.95, 1.8)], y, z, U(rng))
    t, q = 5.35, z + 1.8
    p.poly(S, [(-t + 1, y - 1.2, q), (t - 1, y - 1.2, q), (0, y - 1.2, q + 1.75)], (0, -1, 0))
    for s in (-1, 1):
        p.poly(S, [(s * t, y - 1.95, q), (0, y - 1.95, q + 2.4), (0, y - 1.95, q + 1.75), (s * (t - 1.1), y - 1.95, q)], (0, -1, 0))
        p.poly('Rust:zinc', [(s * (t + .1), y - 2.05, q - .02), (0, y - 2.05, q + 2.5), (0, OUT, q + 2.5), (s * (t + .1), OUT, q - .02)], (s * .4, 0, 1))
        p.poly(S, [(s * (t - 1.1), y - 1.95, q), (0, y - 1.95, q + 1.75), (0, y - 1.2, q + 1.75), (s * (t - 1.1), y - 1.2, q)], (-s * .4, 0, -1))
    with p.at(0, y - 1.2, q + .7, tilt=90):
        p.lathe(S, [(.5, 0), (.5, .2), (.3, .35), (0, .35)], 12)


def canopy(p, lob, rng):
    """thin concrete roof, ribbed side wall, bench"""
    block(p, 'Concrete', -7, 7, 4.1, 5, -23.1, -31.4, .15, U(rng))
    p.rect('Felt', -6.8, -31.2, 6.8, -23.1, 5.02), p.solid(-7, -31.4, 4.1, 7, -22.4, 5)
    p.box('Rust:zinc', -7.05, -31.5, 4.75, 7.05, -31.35, 5.1), shade(p, 0, -31.41, 4.75, 6.6, .4)
    p.box('Panel:red', 5.7, -30.8, -5, 6.5, -22.6, 4.1, 'YzZ', True)
    for i in range(6):
        for x, r in ((6.5, 1), (5.7, -1)):
            with p.at(x, -30.2 + i * 1.35, 0, 90 * r):
                block(p, 'Concrete', -.25, .25, -4.9, 4.1, 0, -.3, .08, U(rng), skip='bt')
    p.tube('Rust:steel', [(-6, -30.4, -5), (-6, -30.4, 4.1)], .3, 8, False), p.lathe('Rust:steel', [(.6, 0)], 3) if 0 else None
    p.box('Concrete', -7.5, -32, -5.4, 7.5, -22.4, -4.85, 'Yz')
    for i in range(4):
        p.box('Wood:brown', 3.5 + i * .5, -30.2, -3.45, 3.9 + i * .5, -24, -3.2)
    for y in (-29.6, -25):
        p.box('Concrete', 3.7, y, -5, 5.2, y + .6, -3.45, 'zZ')
    for _ in range(3):
        p.decal(3, (rng.uniform(-5, 5), rng.uniform(-30, -25), 5.03), (2, 0, 0), (0, 2, 0))
    p.decal(4, (-2, -28, 5.03), (3, 0, 0), (0, 3, 0)), p.decal(9, (0, OUT - .7, 3.1), (3.2, 0, 0), (0, 0, 1.2))
    p.box('Rust:steel', -1.2, -27.4, 3.9, 1.2, -26.6, 4.1, 'Z'), p.box('Glow', -1, -27.3, 3.8, 1, -26.7, 3.9, 'Z')
    p.box('Rust:teal', -5.2, OUT - .95, 0, -3.7, OUT - .6, 1.6)


# ---------- ends and roofs ----------
def gable(name, style, n, side, mural=False):
    """blank end wall over n storeys (from the street), on the side x = 28 (side 1) or -28"""
    p, rng = Piece(name), np.random.default_rng(n * 7 + side + 2 * mural)
    z1 = n * H - 1.
    with p.at(28 * side, 0, 0, 90 * side):                   # now the wall faces -y, u runs along the old y
        if style == 'panel':
            p.solid(-22.5, -.5, -5, 22.5, 0, z1)
            p.poly('Stucco:dark', [(-23, 0, -5), (23, 0, -5), (23, 0, z1), (-23, 0, z1)], (0, -1, 0))
            for i in range(11):
                block(p, 'Concrete', -23.3 + i * 4.236, -19.064 + i * 4.236, -5, -1.4, 0, -.85, .12, U(rng))
            ledge(p, 'Concrete', -23.3, 23.3, [(.75, -.6), (.95, -.45), (.95, -.1), (.3, .12)], 0, -1., U(rng))
            for k in range(n):
                for i in range(3):
                    a, b = -23.1 + i * 15.4, -7.7 + i * 15.4
                    plate(p, a, b, k * H - 1, k * H + 11, (), str(rng.choice(['Panel:pale', 'Panel:grey', 'Panel:pale', 'Panel:cream'])), rng, -.62, back=0)
            for _ in range(n // 2):
                broken(p, rng.uniform(-18, 18), rng.uniform(4, z1 - 4), -.69, rng, 1.6) if not mural else None
            if mural:
                zc, h = n * H * .5 + 1, n * H * .5 - 4
                p.card('Mural', (0, -.86, zc), (20, 0, 0), (0, 0, h), both=False)
                for a, b, c, d in ((-20.6, -20, zc - h, zc + h), (20, 20.6, zc - h, zc + h), (-20.6, 20.6, zc + h, zc + h + .6), (-20.6, 20.6, zc - h - .6, zc - h)):
                    block(p, 'Concrete', a, b, c, d, -.6, -1.15, .1, U(rng))
        else:
            q = -23.2
            p.poly('Brick:white', [(-22.5, -.0, -1), (22.5, -.0, -1), (22.5, -.0, z1), (-22.5, -.0, z1)], (0, -1, 0), off=(0, 1))
            p.solid(-22.5, -.4, -5, 22.5, 0, z1), p.poly('Stucco:dark', [(-23, -.3, -5), (23, -.3, -5), (23, -.3, -1), (-23, -.3, -1)], (0, -1, 0))
            ashlar(p, -23.2, 23.2, -5, -1.55, (), rng, 1.72, 6, -.25, .5)
            ledge(p, 'Stone', -23.4, 23.4, [(.85, -.6), (1.05, -.45), (1.05, -.1), (.3, .12)], 0, -1., U(rng))
            for k in range(n):
                ledge(p, 'Stone' if k == 0 else 'Brick:white', -22.5, 22.5, BAND if k == 0 else [(.25, 0), (.25, .33), (.5, .34), (.5, .67), (.25, .68), (.25, 1.)], 0, k * H + (9.95 if k == 0 else 10.2), U(rng) if k == 0 else (0, 1), False)
            for x, z in ((-9, z1 - 14), (10, z1 - 26)):      # old painted advert scars, vents
                block(p, 'Stone', x - 1, x + 1, z, z + 1.6, 0, -.25, .08)
                p.box('Rust:dark', x - .7, -.28, z + .3, x + .7, -.25, z + 1.3, 'Y')
        for x in (-12, 9):
            p.decal(1, (x, -.9 if style == 'panel' and not mural else -.05, z1 - 5), (5, 0, 0), (0, 0, 5)) if not mural else None
        shade(p, 0, -.02 if style == 'brick' else -.72, z1, 21, 2.4) if not mural else None
    if style == 'brick':
        for y in (-1, 1):
            quoins(p, side, y, n, rng)
    return p


def quoins(p, side, end, n, rng):
    """corner stones that wrap round the corner"""
    for i in range(round((n * H - .6) / 1.96)):
        A, B = ((3.6, 2.2), (2.2, 3.6))[i % 2]
        z, off, d, c = -1 + .15 + i * 1.96, U(rng), .42, .1
        X, Y = 28. + d, 22.5 + d
        lo, hi = z + .04, z + 1.92
        q = lambda x, y, h: (side * x, end * y, h)
        M = 'Stone'
        p.poly(M, [q(28 - A, Y, lo + c), q(X - c, Y, lo + c), q(X - c, Y, hi - c), q(28 - A, Y, hi - c)], (0, end, 0), off=off)
        p.poly(M, [q(X, 22.5 - B, lo + c), q(X, Y - c, lo + c), q(X, Y - c, hi - c), q(X, 22.5 - B, hi - c)], (side, 0, 0), off=off)
        p.poly(M, [q(X - c, Y, lo + c), q(X, Y - c, lo + c), q(X, Y - c, hi - c), q(X - c, Y, hi - c)], (side, end, 0), off=off)
        for a, b, s in ((lo + c, lo, -1), (hi - c, hi, 1)):
            p.poly(M, [q(28 - A, Y, a), q(X - c, Y, a), q(X - c, 22.5, b), q(28 - A, 22.5, b)], (0, end * .3, s), off=off)
            p.poly(M, [q(X, 22.5 - B, a), q(X, Y - c, a), q(28, Y - c, b), q(28, 22.5 - B, b)], (side * .3, 0, s), off=off)
        p.poly(M, [q(28 - A, Y, lo + c), q(28 - A, Y, hi - c), q(28 - A, 22.5, hi - c), q(28 - A, 22.5, lo + c)], (-side, 0, 0), off=off)
        p.poly(M, [q(X, 22.5 - B, lo + c), q(X, 22.5 - B, hi - c), q(28, 22.5 - B, hi - c), q(28, 22.5 - B, lo + c)], (0, -end, 0), off=off)


def slab(p, side=None):
    """floor plate with the stair hole; its underside is the ceiling of the storey below.
    side = paint of the stairwell: closes the edges of the hole, level with the walls above and below"""
    for a, b, c, d in ((-28, -22, -7, 22), (7, -22, 28, 22), (-7, -7, 7, 22)):
        p.rect('Stucco:white', a, b, c, d, -1, -1)
        p.solid(a, b, -1, c, d, 0)
    p.poly('Concrete', [(-7, -7, -1), (7, -7, -1), (7, -7, 0), (-7, -7, 0)], (0, -1, 0))
    if side:
        hole_edges(p, side, -21.5, -7)


def hole_edges(p, m, y0, y1, x=6.6):
    for s in (-1, 1):
        p.poly(m, [(s * x, y0, -1), (s * x, y1, -1), (s * x, y1, 0), (s * x, y0, 0)], (-s, 0, 0))


def cornice(p, x0, x1, y, z, rng, ends=True):
    """main cornice: frieze, tooth course, brackets, moulded gutter; 4.4 high, 3.4 deep, bottom at z"""
    S, off = 'Stone', U(rng)
    ledge(p, S, x0, x1, [(.35, 0), (.55, .2), (.35, .4), (.35, 1.5), (.7, 1.6), (.7, 2.3), (.95, 2.35), (.95, 2.6)], y, z, off, ends)
    n = max(1, round((x1 - x0) / .95))
    for i in range(n):                                       # teeth
        a = x0 + (x1 - x0) * i / n
        p.box(S, a + .12, y - 1.0, z + 1.75, a + .62, y - .7, z + 2.3, 'YZ')
    ledge(p, S, x0, x1, [(2.7, 3.2), (2.7, 3.55), (2.9, 3.65), (3.1, 3.95), (3.4, 4.2), (3.4, 4.4)], y, z, off, ends)
    p.poly(S, [(x0, y - .9, z + 2.6), (x1, y - .9, z + 2.6), (x1, y - .9, z + 3.2), (x0, y - .9, z + 3.2)], (0, -1, 0))
    n = max(1, round((x1 - x0) / 2.8))
    for i in range(n):                                       # brackets
        x = x0 + (i + .5) * (x1 - x0) / n
        q = [(-.9, 3.2), (-2.5, 3.2), (-2.5, 2.95), (-2.0, 2.65), (-1.4, 2.5), (-.9, 1.9)]
        for g in (-1, 1):
            for a, b in zip(q[1:], q[2:]):
                p.poly(S, [(x + g * .36, y + q[0][0], z + q[0][1]), (x + g * .36, y + a[0], z + a[1]), (x + g * .36, y + b[0], z + b[1])], (g, 0, 0), off=off)
        for a, b in zip(q[1:], q[2:]):
            p.poly(S, [(x - .36, y + a[0], z + a[1]), (x + .36, y + a[0], z + a[1]), (x + .36, y + b[0], z + b[1]), (x - .36, y + b[0], z + b[1])], (0, -1, -.8), off=off)
    p.box('Rust:zinc', x0, y - 3.55, z + 4.4, x1, y + .5, z + 4.55, 'xXz')


def mansard(p, x0, x1, dormers, rng, z=3.4, h=9.5, dep=5.):
    """steep zinc roof with standing seams towards -y, on top of the cornice; walkable roof lies behind it"""
    y0, y1 = -23.2, -23.2 + dep
    M = 'Rust:zinc'
    p.poly(M, [(x0, y0, z), (x1, y0, z), (x1, y1, z + h), (x0, y1, z + h)], (0, -h, dep), off=U(rng))
    L = math.hypot(h, dep)
    n = max(1, round((x1 - x0) / 2.2))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        if any(abs(x - d) < 2.9 for d in dormers):
            continue
        a, b = (x, y0 - .12, z + .06), (x, y1 - .12, z + h + .06)
        for s in (-1, 1):
            p.poly(M, [(x + s * .07, y0, z), a, b, (x + s * .07, y1, z + h)], (s, -.3, .2))
    ledge(p, 'Rust:zinc', x0, x1, [(.2, 0), (.45, .1), (.45, .5), (.1, .7)], y1, z + h - .3, (0, 0))
    p.poly('Brick:white', [(x0, y1 + .8, 0), (x1, y1 + .8, 0), (x1, y1 + .8, z + h), (x0, y1 + .8, z + h)], (0, 1, 0))
    p.rect(M, x0, y1 - .1, x1, y1 + .9, z + h + .35)
    p.poly(M, [(x0, y1 + .9, z + h + .35), (x1, y1 + .9, z + h + .35), (x1, y1 + .9, z + h - .2), (x0, y1 + .9, z + h - .2)], (0, 1, 0))
    p.solid(x0, y0, 0, x1, y1 + .8, z + h)
    for d in dormers:
        with p.at(d, y0 - .1, z + .9):
            w, hh = 3.6, 5.2
            for s in (-1, 1):
                a, b = sorted((s * w / 2, s * (w / 2 + .75)))
                block(p, 'Stone', a, b, -.3, hh, 1.2, 0, .08, U(rng))
                p.poly(M, [(s * (w / 2 + .75), .6, -.3), (s * (w / 2 + .75), 4., hh + .2), (s * (w / 2 + .75), .6, hh + .2)], (s, 0, 0))
                block(p, 'Stone', s * (w / 2 + 1.0) - .45, s * (w / 2 + 1.0) + .45, -.3, 1.3, .9, .15, .15, U(rng))
            ledge(p, 'Stone', -w / 2 - 1.1, w / 2 + 1.1, [(.1, -.9), (.35, -.7), (.35, -.3)], .3, 0, U(rng))
            ledge(p, 'Stone', -w / 2 - 1, w / 2 + 1, [(.1, 0), (.3, .4), (.7, .6), (.75, .95)], .3, hh, U(rng))
            q, t = hh + .95, w / 2 + 1.05
            p.poly('Stone', [(-t, -.4, q), (t, -.4, q), (0, -.4, q + 1.7)], (0, -1, 0))
            for s in (-1, 1):
                p.poly(M, [(s * (t + .15), -.6, q - .05), (0, -.6, q + 1.8), (0, 5.2, q + 1.8), (s * (t + .15), 4.6, q - .05)], (s * .5, 0, 1))
            with p.at(0, .25, 0):
                window(p, w, hh, rng, 'Wood:brown', '', .5, None, 1, False)
            p.poly('Stucco:dark', [(-w / 2, 1.1, 0), (w / 2, 1.1, 0), (w / 2, 1.1, hh), (-w / 2, 1.1, hh)], (0, -1, 0))


def chimney(p, x, y, h, rng):
    B = 'Brick:white'
    p.box(B, x - 1.7, y - 2.6, 0, x + 1.7, y + 2.6, h, 'z', True)
    for a, z, t in ((.2, h - 1.4, .33), (.4, h - 1.07, .33), (.6, h - .74, .74)):
        p.box(B, x - 1.7 - a, y - 2.6 - a, z, x + 1.7 + a, y + 2.6 + a, z + t)
    for k in (-1.6, 0, 1.6):
        with p.at(x, y + k, h):
            p.lathe('Panel:red', [(.55, 0), (.45, 1.6), (.58, 1.7), (.58, 1.9), (.35, 1.9), (.35, 1.2)], 9)


def roof(name, style, ends=(False, False)):
    """top of a section, z 0 = top floor plate; the stairs come out in a small house on the roof"""
    p, rng = Piece(name), np.random.default_rng(5)
    slab(p, 'Stucco:white')
    brick = style == 'brick'
    for a, b, c, d in ((-28, -22, -7, 22), (7, -22, 28, 22), (-7, -2, 7, 22)):
        p.rect('Felt', a, b, c, d, .05)
    S, wall = 'Stucco:white', 'Brick:white' if brick else 'Panel:grey'
    p.wall('x', -2, .8, -7, 7, 0, 9, [(-5.2, -.8, 0, 7.8)], S, wall, 'Wood:brown')
    p.wall('x', -22, 1, -7, 7, 5, 9, (), wall if brick else 'Stucco:dark', S)
    for s in (-1, 1):
        p.wall('y', s * 7, .8, -22, -2, 0, 9, (), wall if s < 0 else S, S if s < 0 else wall)
        p.ends(wall, *((-7.4, -2, -7, -1.6) if s < 0 else (7, -2, 7.4, -1.6)), 0, 9, 'xY' if s < 0 else 'XY')
    p.rect('Concrete', -6.6, -7, 6.6, -2.4, .04)
    with p.at(-5.1, -2, 0):
        door(p, 4.2, 7.6, 'Rust:brown', 120, 'Rust:brown')
    if brick:
        for r in (0, 180):
            with p.at(rot=r):
                for a, b, d in ((-28, -8, (-22, -13)), (8, 28, (13, 22))) if r == 0 else ((-28, 28, (-22, -8, 8, 22)),):
                    p.wall('x', -22, 1, a, b, -1, 3.4, (), 'Brick:white', 'Brick:white', off=(0, 1))
                    cornice(p, a, b, OUT, -1, rng), mansard(p, a, b, d, rng)
        # middle: attic with a round window, higher than the roof
        cornice(p, -8, 8, OUT, 9, rng), p.box('Brick:white', -8, -22.6, 9, 8, -1.2, 13.4, '', True), p.box('Rust:zinc', -8.6, -26.2, 13.4, 8.6, -.8, 13.7)
        for s in (-1, 1):
            a, b = sorted((s * 6.2, s * 8))
            block(p, 'Brick:white', a, b, -1, 9, OUT, OUT - .55, .05, (0, 1), skip='bt')
            p.box('Brick:white', min(s * 7, s * 8), -23, -1, max(s * 7, s * 8), -17, 13.4, 'zZ' + ('X' if s < 0 else 'x'))
        with p.at(0, OUT, 7., tilt=90):
            p.lathe('Stone', [(1.45, 0), (1.45, .5), (1.0, .55), (.95, .1)], 16), p.lathe('Glass', [(.98, .12), (0, .12)], 16), p.lathe('Stucco:dark', [(.98, .04), (0, .04)], 16)
        for a in range(4):
            with p.at(0, OUT - .3, 7.):
                with p.at(roll=45 * a):
                    p.box('Wood:brown', -1., -.05, -.06, 1., .1, .06, 'xX') if a % 2 == 0 else None
        for s in (-1, 1):                                    # bays end in a zinc cap
            q = [(s * 22 + x * 1.04, OUT + y * 1.04) for x, y in BAY]
            for a, b in zip(q, q[1:]):
                p.poly('Rust:zinc', [(*a, -1.), (*b, -1.), (b[0] * .85 + s * 3.3, OUT - .3, .0), (a[0] * .85 + s * 3.3, OUT - .3, .0)], (a[0] + b[0] - s * 44, a[1] + b[1] - 2 * OUT, 3))
        for x in (-18, 18):
            chimney(p, x, 4, 17, rng)
    else:
        block(p, 'Concrete', -8, 8, 9, 9.8, -1.2, -24.6, .15, U(rng), back=True), p.solid(-8, -23, 9, 8, -1.2, 9.8), p.rect('Felt', -7.9, -24.5, 7.9, -1.2, 9.83)
        plate(p, -7, 7, 5, 9, (), 'Panel:red', rng)
        # low attic with air slots, overhanging edge
        for r in (0, 180):
            with p.at(rot=r):
                for a, b in ((-28, -7), (7, 28)) if r == 0 else ((-28, 0), (0, 28)):
                    n = 3 if r == 0 else 4
                    p.wall('x', -22, 1, a, b, -1, 3.4, (), 'Stucco:dark', 'Concrete')
                    for i in range(n):
                        c, d = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                        m = (c + d) / 2
                        plate(p, c, d, -1, 3.4, [(m - 1.6, m - .3, .7, 1.7), (m + .3, m + 1.6, .7, 1.7)], 'Panel:grey', rng)
                    block(p, 'Concrete', a, b, 3.4, 4.0, -21.3, -24.1, .12, U(rng), back=True)
                    p.box('Rust:zinc', a, -24.2, 3.95, b, -21.2, 4.1, 'z'), shade(p, (a + b) / 2, OUT - .7, 3.4, (b - a) / 2, .9)
    for s, e in zip((-1, 1), ends):
        if e:
            with p.at(28 * s, 0, 0, 90 * s):
                if brick:                                    # stepped fire wall
                    for a, b, h in ((-22.5, -17.5, 9), (-17.5, -8, 13), (-8, 8, 16), (8, 17.5, 13), (17.5, 22.5, 9)):
                        p.box('Brick:white', a, -.45, -1, b, 1., h, 'z', True), p.box('Stone', a - .15, -.7, h, b + .15, 1.2, h + .45)
                else:
                    p.wall('x', .5, 1, -21.5, 21.5, -1, 3.4, (), 'Stucco:dark', 'Concrete')
                    for i in range(3):
                        plate(p, -23.1 + i * 15.4, -7.7 + i * 15.4, -1, 3.4, (), 'Panel:grey', rng, -.62, back=0)
                    block(p, 'Concrete', -24, 24, 3.4, 4., 1.2, -1.6, .12, U(rng), back=True), p.box('Rust:zinc', -24, -1.7, 3.95, 24, 1.3, 4.1, 'z')
    for x in (-18, 18) if not brick else ():                 # vents
        p.box('Brick:white', x - 1.6, 4, 0, x + 1.6, 9, 5, 'z', True)
        p.box('Concrete', x - 2.1, 3.5, 5.6, x + 2.1, 9.5, 6.1)
        for y in (4.4, 8.2):
            p.box('Concrete', x - 1.5, y, 5, x + 1.5, y + .5, 5.6, 'zZ')
    for x, y in ((-12, 12), (14, -9)):
        p.tube('Rust:steel', [(x, y, 0), (x + .3, y, 15 if brick else 12)], .12, 5)
        for i, L in enumerate((3, 2.4, 1.8)):
            p.tube('Rust:steel', [(x - L, y, 9.4 + i), (x + L, y, 9.5 + i)], .06, 4)
    for _ in range(5):
        x, y = rng.uniform(-25, 25), rng.uniform(0, 15)
        p.decal(3, (x, y, .08), (3.5, 0, 0), (0, 3.5, 0))
    return p


def passage(name, n):
    """archway from the street to the yard between two sections of the brick house, 24 wide, n storeys"""
    p, rng = Piece(name), np.random.default_rng(3)
    top = n * H - 1
    for r in (0, 180):
        with p.at(rot=r):
            y = -22
            p.wall('x', y, 1, -12, 12, -5, 11, [(-7.5, 7.5, -5, 9, 7.5)], 'Stone', '-', 'Stone', col=False)
            ashlar(p, -12, 12, -5, 9.95, [(-7.5, 7.5, -5, 9, 7.5)], rng)
            ledge(p, 'Stone', -12, 12, [(q + .4, z) for q, z in BAND], OUT, 9.95, U(rng))
            p.solid(-12, y - .5, 6, 12, y + .5, top)
            with p.at(0, OUT - .42, 0):                      # ring of wedge stones
                for i in range(13):
                    a, b = math.pi * (i + .04) / 13, math.pi * (i + .96) / 13
                    R, d = (10.1, -.9) if i == 6 else (9.4, -.45)
                    o = [(q * math.cos(t), 1.5 + q * math.sin(t)) for q, t in ((7.5, a), (R, a), (R, b), (7.5, b))]
                    c = np.mean(o, 0)
                    q = [(c[0] + (x - c[0]) * .9, c[1] + (z - c[1]) * .9) for x, z in o]
                    p.poly('Stone', [(x, d, z) for x, z in q], (0, -1, 0), off=(i, 0))
                    for j in range(4):
                        k = (j + 1) % 4
                        p.poly('Stone', [(q[j][0], d, q[j][1]), (q[k][0], d, q[k][1]), (o[k][0], 0, o[k][1]), (o[j][0], 0, o[j][1])], (q[j][0] + q[k][0] - 2 * c[0], -.4, q[j][1] + q[k][1] - 2 * c[1]))
            for k in range(1, n):
                ops = [(-8.2, -4.2, k * H + 3, k * H + 9.2), (4.2, 8.2, k * H + 3, k * H + 9.2)]
                p.wall('x', y, 1, -12, 12, k * H - 1, k * H + 11, ops, 'Brick:white', '-', 'Stone', col=False, off=(0, 1))
                for x in (-6.2, 6.2):
                    with p.at(x, y, k * H + 3):
                        window(p, 4, 6.2, rng, 'Wood:brown', 'curtain' if k % 2 else 'boards', sill=None)
                        p.poly('Stucco:dark', [(-2, 1.2, 0), (2, 1.2, 0), (2, 1.2, 6.2), (-2, 1.2, 6.2)], (0, -1, 0))
                    with p.at(x, OUT, k * H + 3):
                        surround(p, 4, 6.2, (0, 1, 2)[k % 3], rng)
                ledge(p, 'Stone', -12, 12, [(.2, 0), (.3, .3), (.5, .45), (.5, .75), (.1, .9)], OUT, k * H + 10.4 + (1 if k % 3 == 2 else 0), U(rng)) if k < n - 1 else None
            p.wall('x', y, 1, -12, 12, n * H - 1, n * H + 3.4, (), 'Brick:white', 'Brick:white', col=False)
            cornice(p, -12, 12, OUT, n * H - 1, rng)
            with p.at(0, 0, n * H):
                mansard(p, -12, 12, (0,), rng)
    k = 10                                                   # vault and side walls of the way through
    for s in (-1, 1):
        p.poly('Stucco:sand', [(s * 7.5, -21.5, -5), (s * 7.5, 21.5, -5), (s * 7.5, 21.5, 1.5), (s * 7.5, -21.5, 1.5)], (-s, 0, 0))
        p.decal(13 if s < 0 else 6, (s * 7.45, -4 * s, 0), (0, -s * 3.4, 0), (0, 0, 3.4))
        p.solid(min(s * 7.5, s * 12), -22.5, -5, max(s * 7.5, s * 12), 22.5, 11)
    for i in range(k):
        a, b = math.pi * i / k, math.pi * (i + 1) / k
        A, B = (7.5 * math.cos(a), 1.5 + 7.5 * math.sin(a)), (7.5 * math.cos(b), 1.5 + 7.5 * math.sin(b))
        p.poly('Stucco:sand', [(A[0], -21.5, A[1]), (B[0], -21.5, B[1]), (B[0], 21.5, B[1]), (A[0], 21.5, A[1])], (-(A[0] + B[0]), 0, 3 - A[1] - B[1]))
    p.rect('Felt', -12, -22, 12, 22, n * H + .05)
    p.solid(-12, -22, n * H - 1, 12, 22, n * H), p.solid(-12, -21.5, 9, 12, 21.5, 11)
    return p
