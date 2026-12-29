"""Soft shapes for clothes, skin and hands: distance fields in millimetres, turned into a mesh. X right, Y away from the customer, Z up, soles at z = 0."""
import math
import os
import sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(H, '..', q) for q in ('mutants', 'weapons', 'arsenal', 'map')]
import bpy
from skimage.measure import marching_cubes
from sculpt import fbm, noise, rot
import kit

FAR = 1e3
V = lambda *a: np.array(a, float)


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / max(k, 1e-6), 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


class Shape:
    """f(points) -> distance, with a box that holds it"""

    def __init__(s, f, lo, hi):
        s.f, s.lo, s.hi = f, V(*lo), V(*hi)


def cone(a, b, ra, rb):
    a, b = V(*a), V(*b)
    d = b - a

    def f(P):
        t = np.clip(((P - a) @ d) / max(d @ d, 1e-9), 0, 1)
        return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
    return Shape(f, np.minimum(a - ra, b - rb), np.maximum(a + ra, b + rb))


def ball(c, r, turn=(0, 0, 0)):
    c, r, M = V(*c), V(*(r if hasattr(r, '__len__') else (r,) * 3)), rot(turn)

    def f(P):
        q = (P - c) @ M
        a, b = np.linalg.norm(q / r, axis=-1), np.linalg.norm(q / r ** 2, axis=-1)
        return np.where(b > 1e-9, a * (a - 1) / np.maximum(b, 1e-9), -r.min())
    e = np.sqrt((M ** 2) @ (r ** 2))
    return Shape(f, c - e, c + e)


def slab(c, half, r=6, turn=(0, 0, 0)):
    c, h, M = V(*c), V(*half), rot(turn)

    def f(P):
        q = np.abs((P - c) @ M) - (h - r)
        return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    e = np.abs(M) @ h
    return Shape(f, c - e, c + e)


def loft(st, sq=2.):
    """stations (z, x, y, half width, half depth) from the bottom up; sq > 2 makes the section squarer"""
    a = np.array(sorted(st), float)
    z = np.linspace(a[0, 0], a[-1, 0], 160)
    g = [kit.monotone(a[:, 0], a[:, i], z) for i in range(1, 5)] if len(a) > 2 else [np.interp(z, a[:, 0], a[:, i]) for i in range(1, 5)]

    def f(P):
        Z = P[..., 2]
        cx, cy, rx, ry = (np.interp(Z, z, q) for q in g)
        k = (np.abs((P[..., 0] - cx) / rx) ** sq + np.abs((P[..., 1] - cy) / ry) ** sq) ** (1 / sq)
        side = (k - 1) * np.minimum(rx, ry)
        cap = np.maximum(a[0, 0] - Z, Z - a[-1, 0])
        q = np.maximum(np.stack([side, cap], -1) + 10, 0)
        return np.linalg.norm(q, axis=-1) - 10 + np.minimum(np.maximum(side, cap) + 10, 0)
    return Shape(f, (min(g[0] - g[2]), min(g[1] - g[3]), a[0, 0]), (max(g[0] + g[2]), max(g[1] + g[3]), a[-1, 0]))


def chain(pts, r):
    r = r if hasattr(r, '__len__') else [r] * len(pts)
    return [cone(pts[i], pts[i + 1], r[i], r[i + 1]) for i in range(len(pts) - 1)]


def ring(c, R, r, turn=(0, 0, 0), sy=1.):
    """torus; sy squeezes it front to back"""
    c, M = V(*c), rot(turn)

    def f(P):
        q = (P - c) @ M
        return np.hypot(np.hypot(q[..., 0], q[..., 1] / sy) - R, q[..., 2]) * min(sy, 1) - r
    e = R * max(1, sy) + r
    return Shape(f, c - e, c + e)


class Cloth:
    """add shapes that melt together, cut others out, then mesh() it. folds(P) -> how far the surface moves outwards"""

    def __init__(s, folds=None):
        s.L, s.folds = [], folds

    def add(s, *shapes, k=25):
        for q in shapes:
            for one in (q if isinstance(q, list) else [q]):
                s.L.append(('+', one, k))
        return s

    def cut(s, *shapes, k=6):
        for q in shapes:
            for one in (q if isinstance(q, list) else [q]):
                s.L.append(('-', one, k))
        return s

    def keep(s, shape, k=3):
        s.L.append(('*', shape, k))
        return s

    def bounds(s):
        A = [q for o, q, _ in s.L if o == '+']
        lo, hi = np.min([q.lo for q in A], 0), np.max([q.hi for q in A], 0)
        for o, q, _ in s.L:
            if o == '*':
                lo, hi = np.maximum(lo, q.lo), np.minimum(hi, q.hi)
        return lo, hi

    def eval(s, P):
        D = np.full(P.shape[:-1], FAR)
        for o, q, k in s.L:
            e = q.f(P)
            D = smin(D, e, k) if o == '+' else -smin(-D, e, k) if o == '-' else -smin(-D, -e, k)
        return D

    def shape(s, grow=0.):
        lo, hi = s.bounds()
        return Shape(lambda P: s.eval(P) - grow, lo - grow - 30, hi + grow + 30)

    def shell(s, thick, out=0.):
        """only the skin of the garment: from out - thick to out"""
        lo, hi = s.bounds()

        def f(P):
            d = s.eval(P)
            return np.maximum(d - out, out - thick - d)
        return Shape(f, lo - out, hi + out)

    def arrays(s, h=6.):
        lo, hi = s.bounds()
        lo, hi = lo - 4 * h - 15, hi + 4 * h + 15
        n = np.ceil((hi - lo) / h).astype(int) + 1
        ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
        D = np.full(n, FAR, 'f4')
        for o, q, k in s.L:
            m = k + 3 * h
            i0 = np.clip(((q.lo - m - lo) / h).astype(int), 0, n)
            i1 = np.clip(((q.hi + m - lo) / h).astype(int) + 2, 0, n)
            if (i1 <= i0).any():
                continue
            w = tuple(slice(a, b) for a, b in zip(i0, i1))
            P = np.stack(np.meshgrid(*[ax[i][w[i]] for i in range(3)], indexing='ij'), -1)
            e = q.f(P)
            if o == '*':
                full = np.full(n, FAR, 'f4')
                full[w] = e
                D = -smin(-D, -full, k)
            else:
                D[w] = smin(D[w], e, k) if o == '+' else -smin(-D[w], e, k)
        P, F, N, _ = marching_cubes(np.clip(D, -4 * h, 4 * h), 0.)
        P = P * h + lo
        if s.folds:
            g = np.gradient(np.clip(D, -4 * h, 4 * h))
            i = np.clip(np.round((P - lo) / h).astype(int), 0, n - 1)
            G = np.stack([q[i[:, 0], i[:, 1], i[:, 2]] for q in g], 1)
            P = P + G / np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-6) * s.folds(P)[:, None]
        return P, F[:, ::-1]

    def mesh(s, name, mat, h=6., smooth=2):
        P, F = s.arrays(h)
        me = bpy.data.meshes.new(name)
        me.from_pydata(P.tolist(), [], F.tolist())
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        me.materials.append(kit.material(mat))
        if smooth:
            m = o.modifiers.new('s', 'SMOOTH')
            m.factor, m.iterations = .5, smooth
            kit.bake_modifiers(o)
        me = o.data
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        # outward faces: the volume must be positive
        v = np.array([q.co[:] for q in me.vertices])
        t = np.array([q.vertices[:] for q in me.polygons])
        if (np.einsum('ij,ij->i', v[t[:, 0]], np.cross(v[t[:, 1]], v[t[:, 2]]))).sum() < 0:
            me.flip_normals()
        return o


def folds(big=7., long=(1, 1, .28), size=.011, fine=2.2, seed=0., bunch=()):
    """drapery: long soft folds plus small creases. bunch = [(point, radius, amount)] where cloth gathers (elbows, belt)"""
    L = np.array(long)

    def f(P):
        q = P * L * size + seed
        w = np.stack([noise(q * .7 + 3), noise(q * .7 + 9), noise(q * .7 + 21)], 1) * .5
        a = 1 - 2 * np.abs(noise(q + w))
        d = big * (a - .35) + fine * noise(P * L * size * 3.7 + 40 + seed)
        for c, r, amt in bunch:
            u = (P - V(*c)) / r
            g = np.exp(-(u ** 2).sum(1))
            d = d + g * amt * np.sin(P[:, 2] * .16 + 2.5 * noise(P * .012 + seed)) * .8
        return d
    return f


def hand(wrist, way, palm, curl=(.5, .5, .5, .5), thumb=.4, side=1, k=1., r=1., spread=.10):
    """glove or skin hand as shapes. way = direction of the fingers, palm = direction the palm looks at, side = 1 when the thumb lies towards way x palm.
    curl per finger 0 (straight) .. 1 (fist)"""
    W, d = V(*wrist), V(*way) / np.linalg.norm(way)
    p = V(*palm) - d * (V(*palm) @ d)
    p /= np.linalg.norm(p)
    t = np.cross(d, p) * side                                   # towards the thumb
    out = []
    A = lambda a, b, c: W + (d * a + t * b + p * c) * k
    out += [cone(A(5, 0, 0), A(30, 0, 0), 27 * k * r, 27 * k * r)]
    base = [(88, 31), (93, 10), (89, -11), (80, -31)]
    for b, q in zip(base, (15.5, 16, 15.5, 14.5)):
        out.append(cone(A(28, b[1] * .62, 0), A(b[0] - 4, b[1], 0), 17 * k * r, q * k * r))
    for (a, b), c, L, i in zip(base, curl, (1., 1.1, 1.03, .82), range(4)):
        o, ang, sp = A(a, b, 0), 0., (1.5 - i) * spread * (1 - c)
        for l, q, turn in ((44, 11.6, 75), (28, 10.6, 95), (23, 9.6, 70)):
            ang += math.radians(turn) * c + .06
            e = o + (d * math.cos(ang) + p * math.sin(ang) + t * sp) * l * L * k
            out.append(cone(o, e, q * k * r * 1.06, q * k * r * .94))
            o = e
    o = A(28, 30, 8)
    for l, q, a, b, c in ((38, 14.5, .62, .75, .25 + .5 * thumb), (32, 12.6, .90 - .3 * thumb, .30 - .5 * thumb, .2 + .9 * thumb), (27, 11.2, .95 - .4 * thumb, .0 - .7 * thumb, .2 + .8 * thumb)):
        v = d * a + t * b + p * c
        e = o + v / np.linalg.norm(v) * l * k
        out.append(cone(o, e, q * k * r * 1.05, q * k * r * .95))
        o = e
    return out


def frame(wrist, way, palm):
    """matrix of the grip: x = fingers, y = way x palm, z = palm"""
    from mathutils import Matrix
    d = V(*way) / np.linalg.norm(way)
    p = V(*palm) - d * (V(*palm) @ d)
    p /= np.linalg.norm(p)
    t = np.cross(d, p)
    return Matrix([(d[i], t[i], p[i], wrist[i]) for i in range(3)] + [(0, 0, 0, 1)])
