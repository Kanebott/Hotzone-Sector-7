"""Sculpting with distance fields. Units are studs, x = right, y = forward, z = up, the ground is z = 0.
A creature is a list of rounded shapes that melt into each other. Each shape belongs to a bone and has a paint.
high() gives a dense mesh with skin detail and colours; low bodies and weights are made from the same shapes."""
import math
import numpy as np

FAR = 9.


def vec(v):
    return np.asarray(v, float)


def unit(v):
    v = vec(v)
    return v / max(np.linalg.norm(v), 1e-9)


def rot(deg):
    """rotation from degrees about x, then y, then z"""
    a, b, c = np.radians(vec(deg))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


# ---------- noise ----------
_G = np.random.default_rng(7).normal(size=(4096, 3))
_G /= np.linalg.norm(_G, axis=1, keepdims=True)


def _hash(i):
    i = i.astype(np.int64)
    return ((i[:, 0] * 73856093) ^ (i[:, 1] * 19349663) ^ (i[:, 2] * 83492791)) & 4095


def noise(p):
    """gradient noise, about -1 to 1"""
    p = p.astype(np.float32)
    b = np.floor(p)
    f = p - b
    b = b.astype(np.int64)
    u = f * f * f * (f * (f * 6 - 15) + 10)
    out = 0.
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                o = np.array([x, y, z])
                g = _G[_hash(b + o)]
                w = (u[:, 0] if x else 1 - u[:, 0]) * (u[:, 1] if y else 1 - u[:, 1]) * (u[:, 2] if z else 1 - u[:, 2])
                out = out + w * ((f - o) * g).sum(1)
    return out * 1.6


def fbm(p, n=4):
    out, a = 0., 1.
    for i in range(n):
        out, a, p = out + a * noise(p + 17.3 * i), a * .5, p * 2.03
    return out


def cells(p):
    """distance to the nearest and second nearest random point"""
    b = np.floor(p).astype(np.int64)
    d1, d2 = np.full(len(p), 9.), np.full(len(p), 9.)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                c = b + np.array([x, y, z])
                q = c + .5 + .45 * _G[_hash(c)]
                d = np.linalg.norm(p - q, axis=1)
                d2 = np.where(d < d1, d1, np.minimum(d2, d))
                d1 = np.minimum(d1, d)
    return d1, d2


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------- shapes ----------
class Cone:
    """two balls and everything between them"""
    def __init__(s, a, b, ra, rb):
        s.a, s.b, s.ra, s.rb = vec(a), vec(b), ra, rb
        s.axis = unit(s.b - s.a)

    def box(s):
        return np.minimum(s.a - s.ra, s.b - s.rb), np.maximum(s.a + s.ra, s.b + s.rb)

    def dist(s, p):
        d = s.b - s.a
        q = p - s.a
        t = np.clip(q @ d / max(d @ d, 1e-9), 0, 1)
        return np.linalg.norm(q - t[..., None] * d, axis=-1) - (s.ra + (s.rb - s.ra) * t)

    def flip(s):
        m = np.array([-1, 1, 1])
        return Cone(s.a * m, s.b * m, s.ra, s.rb)


class Ball:
    """ellipsoid"""
    def __init__(s, c, r, turn=(0, 0, 0), R=None):
        s.c, s.r = vec(c), vec(r) * np.ones(3)
        s.R = rot(turn) if R is None else R
        s.axis = s.R[:, int(np.argmax(s.r))]

    def box(s):
        e = np.sqrt((s.R ** 2) @ (s.r ** 2))
        return s.c - e, s.c + e

    def dist(s, p):
        q = (p - s.c) @ s.R
        k0 = np.linalg.norm(q / s.r, axis=-1)
        k1 = np.linalg.norm(q / s.r ** 2, axis=-1)
        return np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -s.r.min())

    def flip(s):
        F = np.diag([-1., 1, 1])
        return Ball(F @ s.c, s.r, R=F @ s.R @ F)


class Sculpt:
    def __init__(s, name):
        s.name, s.bones, s.shapes, s.spikes = name, [], [], []

    def bone(s, name, parent, at, both=False):
        """both: makes <name>R on the right and <name>L on the left; a parent that exists on both sides follows"""
        if not both:
            s.bones.append((name, parent, vec(at)))
            return
        names = {b[0] for b in s.bones}
        for side, k in (('R', 1), ('L', -1)):
            p = parent + side if parent and parent + side in names else parent
            s.bones.append((name + side, p, vec(at) * [k, 1, 1]))

    def joint(s, name):
        return next(b[2] for b in s.bones if b[0] == name)

    def _add(s, shape, bone, k, paint, both, cut):
        names = {b[0] for b in s.bones}
        for side, one in (('R', shape), ('L', shape.flip())) if both else (('', shape),):
            b = bone + side if bone + side in names else bone
            assert b in names, b
            s.shapes.append(dict(shape=one, bone=b, k=k, paint=paint, cut=cut))

    def cone(s, a, b, ra, rb, bone, k=.12, paint='skin', both=False, cut=False):
        s._add(Cone(a, b, ra, rb), bone, k, paint, both, cut)

    def ball(s, c, r, bone, turn=(0, 0, 0), k=.12, paint='skin', both=False, cut=False):
        s._add(Ball(c, r, turn), bone, k, paint, both, cut)

    def chain(s, pts, r, bone, k=.06, paint='skin', both=False, cut=False):
        r = r if hasattr(r, '__len__') else [r] * len(pts)
        for i in range(len(pts) - 1):
            s.cone(pts[i], pts[i + 1], r[i], r[i + 1], bone, k, paint, both, cut)

    def spike(s, pts, r, bone, paint='tooth', both=False, sides=5, flat=1.):
        """tooth, claw or thorn along a curve, a mesh of its own; flat < 1 makes a blade"""
        names = {b[0] for b in s.bones}
        for side, k in (('R', 1), ('L', -1)) if both else (('', 1),):
            b = bone + side if bone + side in names else bone
            assert b in names, b
            s.spikes.append(dict(pts=[vec(p) * [k, 1, 1] for p in pts], r=r, bone=b, paint=paint, sides=sides, flat=flat))

    # ---------- the field ----------
    def field(s, h):
        lo = np.min([q['shape'].box()[0] for q in s.shapes if not q['cut']], 0) - .3
        hi = np.max([q['shape'].box()[1] for q in s.shapes if not q['cut']], 0) + .3
        n = np.ceil((hi - lo) / h).astype(int) + 1
        ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
        D = np.full(n, FAR, np.float32)
        for q in s.shapes:
            a, b = q['shape'].box()
            m = q['k'] + 3 * h
            i0 = np.clip(((a - m - lo) / h).astype(int), 0, n)
            i1 = np.clip(((b + m - lo) / h).astype(int) + 2, 0, n)
            if (i1 <= i0).any():
                continue
            w = tuple(slice(x, y) for x, y in zip(i0, i1))
            P = np.stack(np.meshgrid(*[ax[i][w[i]] for i in range(3)], indexing='ij'), -1)
            D[w] = blend(D[w], q['shape'].dist(P), q['k'], q['cut'])
        return D, lo

    def surface(s, h):
        import openvdb
        D, lo = s.field(h)
        g = openvdb.FloatGrid(FAR)
        g.copyFromArray(np.clip(D, -4 * h, 4 * h).astype(np.float32))
        g.background = 4 * h
        P, T, Q = g.convertToPolygons(0., 0.)
        return P.astype(float) * h + lo, T.astype(int), Q.astype(int)

    # ---------- what belongs where ----------
    def near(s, P, soft):
        """per shape: how strongly each point belongs to it"""
        for q in s.shapes:
            a, b = q['shape'].box()
            m = 3 * soft
            i = np.flatnonzero(((P > a - m) & (P < b + m)).all(1))
            if len(i):
                d = np.abs(q['shape'].dist(P[i])) if q['cut'] else np.maximum(q['shape'].dist(P[i]), 0)
                yield q, i, np.exp(-(d / soft) ** 2)

    def paints(s, P, soft=.05):
        """{paint: 0..1}, and the direction of the muscles"""
        W, A = {}, np.zeros((len(P), 3))
        tot = np.full(len(P), 1e-9)
        for q, i, w in s.near(P, soft):
            if q['cut']:
                w = w * 9                                    # a carved face shows the paint of the cut
            W.setdefault(q['paint'], np.zeros(len(P)))[i] += w
            tot[i] += w
            ax = q['shape'].axis
            sg = np.sign(A[i] @ ax)
            A[i] += (w * np.where(sg == 0, 1, sg))[:, None] * ax
        W.pop('eye', None)
        out = {k: v / tot for k, v in W.items()}
        ball = np.full(len(P), FAR)                          # eyes have a hard edge
        for q in s.shapes:
            if q['paint'] == 'eye':
                ball = np.minimum(ball, q['shape'].dist(P))
        if ball.min() < .012:
            on = ball < .012
            for v in out.values():
                v[on] = 0
            out['eye'] = on.astype(float)
        return out, A / np.maximum(np.linalg.norm(A, axis=1, keepdims=True), 1e-9)

    def weights(s, P, soft=.22):
        names = [b[0] for b in s.bones]
        W = np.zeros((len(P), len(names)))
        for q, i, w in s.near(P, soft):
            if not q['cut']:
                j = names.index(q['bone'])
                W[i, j] = np.maximum(W[i, j], w)
        return W


def blend(d, e, k, cut):
    if cut:
        h = np.clip(.5 - .5 * (d + e) / k, 0, 1)
        return d * (1 - h) - e * h + k * h * (1 - h)
    h = np.clip(.5 + .5 * (d - e) / k, 0, 1)
    return d * (1 - h) + e * h - k * h * (1 - h)


def spike_mesh(q, sides, rings=None):
    """curved cone along the points of a spike -> points, triangles, u along it"""
    C = np.array(q['pts'])
    n = rings or (len(C) if len(C) > 2 else 2)
    t = np.linspace(0, 1, n)
    k = np.linspace(0, 1, len(C))
    if len(C) == 3:                                          # smooth curve through three points
        a, b, c = C
        m = 2 * b - (a + c) / 2
        C2 = np.outer((1 - t) ** 2, a) + np.outer(2 * t * (1 - t), m) + np.outer(t * t, c)
    else:
        C2 = np.stack([np.interp(t, k, C[:, i]) for i in range(3)], 1)
    d0 = unit(C2[-1] - C2[0])
    side = unit(np.cross(d0, (0, 0, 1) if abs(d0[2]) < .9 else (0, 1, 0)))
    if len(C) == 3 and np.linalg.norm(np.cross(C[1] - C[0], C[2] - C[1])) > 1e-6:
        side = unit(np.cross(C[1] - C[0], C[2] - C[1]))      # a blade is thin across its curve
    P, T, U = [], [], []
    for i in range(n - 1):
        d = unit(C2[min(i + 1, n - 1)] - C2[max(i - 1, 0)])
        x = unit(side - d * (side @ d))
        y = np.cross(d, x)
        r = q['r'] * (1 - t[i] ** 1.5)
        for j in range(sides):
            a = 2 * math.pi * j / sides
            P.append(C2[i] + r * (math.cos(a) * q['flat'] * x + math.sin(a) * y))
            U.append(t[i])
    P.append(C2[-1])
    U.append(1.)
    for i in range(n - 2):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            T += [(a, b, b + sides), (a, b + sides, a + sides)]
    top = (n - 2) * sides
    T += [(top + j, top + (j + 1) % sides, len(P) - 1) for j in range(sides)]
    return np.array(P), np.array(T), np.array(U)
