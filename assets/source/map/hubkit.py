"""Shapes for the hub building: everything has soft edges. A bevel keeps the normals of the faces beside it, so a box looks rounded for 44 triangles."""
import math
import numpy as np

TAU = 2 * math.pi
AX = dict(x=(0, -1), X=(0, 1), y=(1, -1), Y=(1, 1), z=(2, -1), Z=(2, 1))


def bb(p, m, x0, y0, z0, x1, y1, z1, c=.07, skip='', col=False, turn=False):
    """box with bevelled edges; skip as in Piece.box, the sides beside a skipped one run through to it"""
    lo, hi = np.array((x0, y0, z0), float), np.array((x1, y1, z1), float)
    lo, hi = np.minimum(lo, hi), np.maximum(lo, hi)
    c = min(c, .32 * (hi - lo).min())
    i0 = np.array([0. if k in skip else c for k in 'xyz'])
    i1 = np.array([0. if k in skip else c for k in 'XYZ'])

    def corner(face, s):
        """corner s (signs) of a side"""
        a, d = AX[face]
        q = np.where(np.array(s) > 0, hi - i1, lo + i0)
        q[a] = hi[a] if d > 0 else lo[a]
        return q

    def n(face):
        a, d = AX[face]
        v = np.zeros(3)
        v[a] = d
        return v
    F = [f for f in AX if f not in skip]
    for f in F:
        a, d = AX[f]
        u, v = [k for k in range(3) if k != a]
        S = []
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            s = [0, 0, 0]
            s[a], s[u], s[v] = d, su, sv
            S.append(corner(f, s))
        p.poly(m, S, n(f), turn=turn)
    for i, f in enumerate(F):
        for g in F[i + 1:]:
            (a, d), (b, e) = AX[f], AX[g]
            if a == b:
                continue
            w = 3 - a - b
            s0, s1 = [0, 0, 0], [0, 0, 0]
            s0[a] = s1[a] = d
            s0[b] = s1[b] = e
            s0[w], s1[w] = -1, 1
            p.poly(m, [corner(f, s0), corner(f, s1), corner(g, s1), corner(g, s0)], n(f) + n(g), nrm=[n(f), n(f), n(g), n(g)], turn=turn)
    for sx in 'xX':
        for sy in 'yY':
            for sz in 'zZ':
                if sx in F and sy in F and sz in F:
                    s = [AX[sx][1], AX[sy][1], AX[sz][1]]
                    p.poly(m, [corner(f, s) for f in (sx, sy, sz)], s, nrm=[n(f) for f in (sx, sy, sz)], turn=turn)
    if col:
        p.solid(*lo, *hi, m)


def bolt(p, c, n, r=.12, h=.1, m='Steel:dark', k=6):
    """bolt head at c that looks along n"""
    c, n = np.asarray(c, float), np.asarray(n, float)
    n = n / np.linalg.norm(n)
    a = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0))
    a /= np.linalg.norm(a)
    b = np.cross(n, a)
    R = [math.cos(TAU * i / k + .4) * a + math.sin(TAU * i / k + .4) * b for i in range(k)]
    p.poly(m, [c + n * h + q * r * .8 for q in R], n)
    for q, w in zip(R, R[1:] + R[:1]):
        p.poly(m, [c + q * r, c + w * r, c + w * r * .8 + n * h, c + q * r * .8 + n * h], q + w + n)


def row(p, a, b, step, n, **k):
    """bolts from a to b"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    c = max(1, round(np.linalg.norm(b - a) / step))
    for i in range(c + 1):
        bolt(p, a + (b - a) * i / c, n, **k)


def ring(r, c=(0, 0, 0), n=24, a0=0., a1=TAU, ax='z'):
    """points on a circle round an axis"""
    out = []
    for t in np.linspace(a0, a1, n + 1):
        u, v = r * math.cos(t), r * math.sin(t)
        out.append(tuple(np.add(c, {'z': (u, v, 0), 'y': (u, 0, v), 'x': (0, u, v)}[ax])))
    return out


def hoop(p, m, r, c, t, n=24, k=6, ax='z'):
    p.tube(m, ring(r, c, n, ax=ax), t, k, False)


def bar(p, m, a, b, w=.3, h=.3, up=(0, 0, 1)):
    """square bar between two points, closed ends"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    s = np.cross(d, up)
    s = s / np.linalg.norm(s) * w / 2
    t = np.cross(s, d)
    t = t / np.linalg.norm(t) * h / 2
    for u, v in ((s, t), (-s, t), (t, s), (-t, s)):
        p.poly(m, [a + u - v, b + u - v, b + u + v, a + u + v], u)
    for q, e in ((a, -d), (b, d)):
        p.poly(m, [q - s - t, q + s - t, q + s + t, q - s + t], e)


def plate(p, m, pts, n, th):
    """flat plate with this outline and thickness th behind it; n = where its face looks"""
    P, n = [np.asarray(q, float) for q in pts], np.asarray(n, float)
    n = n / np.linalg.norm(n)
    B, mid = [q - n * th for q in P], sum(P) / len(P)
    p.poly(m, P, n), p.poly(m, B, -n)
    for a, b, c, d in zip(P, P[1:] + P[:1], B[1:] + B[:1], B):
        e = np.cross(b - a, n)
        p.poly(m, [a, b, c, d], e if e @ ((a + b) / 2 - mid) > 0 else -e)


def pipe(p, m, pts, r, n=12, bend=None, k=4):
    """pipe with round elbows through the corner points"""
    P = [np.asarray(q, float) for q in pts]
    bend = bend or r * 2.2
    out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        e = min(bend, np.linalg.norm(a - b) * .49, np.linalg.norm(c - b) * .49)
        out += [(1 - t) ** 2 * (b + u * e) + 2 * t * (1 - t) * b + t * t * (b + v * e) for t in np.linspace(0, 1, k + 1)]
    p.tube(m, out + [P[-1]], r, n, False)


def collar(p, m, c, ax, r, w=.3, t=.16, n=12, bolts=0):
    """flange round a pipe at c; ax = 'x', 'y' or 'z'"""
    with p.at(*c, 0, tilt=90 if ax == 'y' else 0, roll=90 if ax == 'x' else 0):
        p.lathe(m, [(r, -w / 2), (r + t, -w / 2 + .03), (r + t, w / 2 - .03), (r, w / 2)], n)
        for i in range(bolts):
            a = TAU * i / bolts
            bolt(p, ((r + t * .55) * math.cos(a), (r + t * .55) * math.sin(a), w / 2 - .02), (0, 0, 1), .06, .07, 'Steel:steel', 4)


def wheel(p, m, c, r, t=.07, spokes=5, ax='y', stem=.4):
    """hand wheel; its stem goes from c to +ax"""
    with p.at(*c, 0, tilt=-90 if ax == 'y' else 0, roll=90 if ax == 'x' else 0):
        hoop(p, m, r, (0, 0, 0), t, 22, 7), p.lathe(m, [(.001, -t * 1.6), (r * .22, -t * 1.5), (r * .22, t * 1.5), (.001, t * 1.5)], 10)
        for i in range(spokes):
            a = TAU * i / spokes
            p.tube(m, [(r * .15 * math.cos(a), r * .15 * math.sin(a), 0), (r * math.cos(a), r * math.sin(a), 0)], t * .7, 5, False)
        p.tube('Steel:steel', [(0, 0, 0), (0, 0, stem)], t * .9, 7, False)


def cushion(p, m, x0, y0, z0, x1, y1, z1, e=.38, n=20, k=8):
    """upholstery: a box that is blown up a little"""
    c, h = (np.array((x0, y0, z0), float) + (x1, y1, z1)) / 2, (np.array((x1, y1, z1), float) - (x0, y0, z0)) / 2
    f = lambda v: np.sign(v) * abs(v) ** e

    def pt(i, j):
        a, b = TAU * i / n, -math.pi / 2 + math.pi * j / k
        d = np.array((f(math.cos(a)) * f(math.cos(b)), f(math.sin(a)) * f(math.cos(b)), f(math.sin(b))))
        q = np.sign(d) * abs(d) ** (2 / e - 1) / h
        L = np.linalg.norm(q)
        return c + d * h, q / L if L > 1e-9 else np.array((0, 0, math.copysign(1, b)))
    G = [[pt(i, j) for i in range(n + 1)] for j in range(k + 1)]
    for j in range(k):
        for i in range(n):
            q = [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]
            if j == 0:
                q = q[1:]
                q[0] = (c - (0, 0, h[2]), np.array((0, 0, -1.)))
                q = [q[0], G[1][i + 1], G[1][i]]
            elif j == k - 1:
                q = [G[j][i], G[j][i + 1], (c + (0, 0, h[2]), np.array((0, 0, 1.)))]
            g = sum(v[1] for v in q)
            p.poly(m, [v[0] for v in q], g, nrm=[v[1] for v in q])


def shutter(p, w, h, rng, side=1):
    """steel blast shutter over a window x -w/2 .. w/2, z 0 .. h, on the inside of the wall (wall at y = 0, room at +y)"""
    n = max(4, round(h / 1.55))
    s = h / n
    odd = {int(v) for v in rng.choice(np.arange(1, n - 1), 3, False)}
    rusty = int(rng.integers(2, n - 2))
    for i in range(n):
        m = 'Steel:rust' if i == rusty else 'Steel:zinc' if i in odd else 'Steel:green'
        bent = i == rusty + 1
        with p.at(0, .1, s * i, 0, tilt=-7 if bent else 0, roll=.5 * (i % 3 - 1) if not bent else 1.3):
            bb(p, m, -w / 2 - .35, 0, .04, w / 2 + .35, .24, s - .05, .05, 'y')
            bb(p, m, -w / 2 - .35, .22, s * .36, w / 2 + .35, .42, s * .62, .07, 'y')
    for x in (-w / 2 - .3, 0, w / 2 + .3):                   # U-rails the plates run in
        bb(p, 'Steel:dark', x - .42, 0, -.75, x + .42, .68, h + .75, .07, 'y')
        bb(p, 'Steel:steel', x - .2, .62, -.3, x + .2, .8, h + .3, .05, 'y')
        row(p, (x - .31, .68, 0), (x - .31, .68, h), 2.2, (0, 1, 0), r=.09), row(p, (x + .31, .68, 0), (x + .31, .68, h), 2.2, (0, 1, 0), r=.09)
        for z in (-.55, h + .55):
            bb(p, 'Steel:dark', x - .7, 0, z - .28, x + .7, .3, z + .28, .05, 'y')
            for q in (-.55, .55):
                bolt(p, (x + q, .3, z), (0, 1, 0), .1)
    bb(p, 'Stone', -w / 2 - 1, 0, -1.35, w / 2 + 1, .85, -.82, .1, 'y')      # window sill
