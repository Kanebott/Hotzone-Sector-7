"""Gloved hands with a jacket sleeve, one mesh per way of holding. Millimetres, same axes as the weapons. Right hands share the weapon's origin;
'Support' has its origin at the underside of the fore-end."""
import math
import numpy as np
import bpy
import openvdb
from mathutils import Vector
from kit import Kit, bake_modifiers, material, R

STEP = 1.7


def seg(P, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    t = np.clip(((P - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)


def join(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def finger(P, pts, r):
    """MCP, PIP, DIP, tip; a little thicker at the joints, like a glove"""
    d = seg(P, pts[0], pts[1], r[0] * 1.06, r[1])
    d = join(d, seg(P, pts[1], pts[2], r[1] * 1.03, r[2]), 2.2)
    d = join(d, seg(P, pts[2], pts[3], r[2] * 1.02, r[3]), 2.2)
    return d


def pose(name):
    """fingers [4 points], thumb, wrist, direction of the forearm"""
    F = []
    if name in ('Pistol', 'Fist', 'Cup'):
        a = 0. if name == 'Fist' else R(17)
        down, fwd = np.array([-math.sin(a), 0, -math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
        o = np.array([0 if name == 'Fist' else 7., 0, 0])

        def g(d, f, y):
            return tuple(o + down * d + fwd * f + np.array([0, y, 0]))
        if name == 'Fist':
            for d, s in ((-29, 1.), (-9.5, 1.04), (10, 1.), (28, .9)):
                F.append([g(d, -4, -28), g(d + 1, 25 * s, -20), g(d + 2, 26 * s, 6), g(d + 2, 10, 19)])
            return F, [(-26, -6, 6), (-15, 20, 24), (10, 28, 24), (30, 21, 16)], (-68, -20, -14), (-.86, -.18, -.48)
        if name == 'Pistol':
            F.append([(8, -31, 0), (44, -28, 1), (66, -18, -1), (74, -1, -3)])
            for d, s in ((17, 1.), (36, .98), (53, .9)):
                F.append([g(d - 1, -3, -30), g(d, 32 * s, -22), g(d + 1, 34 * s, 6), g(d + 1, 18, 23)])
            return F, [(-34, -8, -20), (-22, 20, -6), (8, 28, -7), (32, 27, -11)], (-76, -20, -42), (-.80, -.22, -.55)
        for d, s in ((21, 1.), (40, 1.03), (57, .98), (71, .88)):
            F.append([g(d, 12, 43), g(d, 46 * s, 33), g(d + 1, 53 * s, 6), g(d + 2, 47, -15)])
        return F, [(-20, 38, -36), (10, 44, -17), (42, 33, -3), (64, 25, 3)], (-50, 60, -74), (-.72, .40, -.57)
    if name == 'Stock':
        f = np.array([.42, 0, -.90])
        F.append([(24, -33, 5), (56, -31, -9), (76, -21, -21), (84, -3, -25)])
        for x, z, s in ((7, 3, 1.), (-13, 2, .98), (-31, 0, .9)):
            c = np.array([x, 0, z])
            F.append([tuple(c + f * -4 + (0, -33, 0)), tuple(c + f * 28 * s + (0, -26, 0)), tuple(c + f * 33 * s + (0, 2, 0)), tuple(c + f * 18 + (0, 23, 0))])
        return F, [(-42, -28, 8), (-24, -6, 33), (0, 19, 33), (18, 31, 18)], (-76, -46, -12), (-.80, -.32, -.50)
    for x, s in ((34, .97), (13.5, 1.), (-7, .97), (-26, .88)):
        F.append([(x, -5, -15), (x + 3, -31, -7), (x + 5, -34 * (.5 + .5 * s), 18), (x + 5, -28, 18 + 19 * s)])
    return F, [(-34, 19, -24), (-13, 33, -8), (17, 34, 11), (38, 31, 22)], (-66, 26, -46), (-.72, .40, -.57)


def build(k, name):
    F, T, W, D = pose(name)
    k.part(name)
    rad = [(10.4, 9.6, 8.8, 8.2), (10.8, 9.9, 9.0, 8.3), (10.4, 9.5, 8.7, 8.0), (9.4, 8.6, 7.8, 7.2)]
    W, D = np.array(W, float), np.array(D, float)
    D /= np.linalg.norm(D)
    A = np.array([p for f in F + [T] for p in f] + [W, W + D * 45])
    lo, hi = A.min(0) - 26, A.max(0) + 26
    n = np.ceil((hi - lo) / STEP).astype(int)
    P = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * STEP for i in range(3)], indexing='ij'), -1)
    d = None
    for f, r in zip(F, rad):
        q = finger(P, f, r)
        d = q if d is None else join(d, q, 1.2)
    knuckles = [np.array(f[0]) for f in F]
    palm = seg(P, W, knuckles[0], 18, 12.5)
    for q in knuckles[1:]:
        palm = join(palm, seg(P, W, q, 18, 12.0), 7)
    for a, b in zip(knuckles[:-1], knuckles[1:]):
        palm = join(palm, seg(P, a, b, 11.5, 11.5), 5)
    d = join(d, palm, 4)
    d = join(d, finger(P, T, (15, 11.6, 10.2, 8.8)), 5)
    d = join(d, seg(P, W, T[0], 18, 16), 10)
    d = join(d, seg(P, W, W + D * 45, 21, 25), 9)             # glove cuff
    for q in knuckles[:4]:                                   # padded knuckles
        out = q - np.mean([W, *[np.array(f[1]) for f in F]], 0)
        d = join(d, np.linalg.norm(P - q - np.array([0, math.copysign(3.5, W[1]) if name != 'Support' else 0, -3.5 if name == 'Support' else 0]), axis=-1) - 10.6, 2.5)
    g = openvdb.FloatGrid()
    g.copyFromArray(d.astype(np.float32))
    pts, tris, quads = g.convertToPolygons(isovalue=0., adaptivity=0.)
    faces = [tuple(map(int, q)) for q in quads] + [tuple(map(int, q)) for q in tris]
    o = k.put(pts * STEP + lo, faces, 'glove', smooth=180)
    m = o.modifiers.new('s', 'SMOOTH')
    m.factor, m.iterations = .5, 4
    m = o.modifiers.new('d', 'DECIMATE')
    m.ratio = 5200 / (2 * len(faces))
    bake_modifiers(o)
    # leather on the inside of the fingers
    o.data.materials.append(material('palm'))
    for p in o.data.polygons:
        c, best = np.array(p.center), None
        for f in F + [T]:
            a, b, e = np.array(f[1]), np.array(f[2]), np.array(f[3])
            inside = (np.array(f[0]) + e) / 2 - (a + b) / 2
            dist = min(np.linalg.norm(c - a), np.linalg.norm(c - b), np.linalg.norm(c - e))
            if best is None or dist < best[0]:
                best = (dist, inside)
        if best[0] < 24 and np.dot(np.array(p.normal), best[1] / (np.linalg.norm(best[1]) + 1e-6)) > .45:
            p.material_index = 1
    # sleeve: a tube with folds
    q = Vector(D).to_track_quat('Z', 'Y')

    def tube(rows, mat, n=30, fold=0., seed=0., **kw):
        v = []
        for t, r in rows:
            for j in range(n):
                a = 2 * math.pi * j / n
                w = fold * (math.sin(3 * a + t * .045 + seed) * math.sin(t * .11 + 1.3 * math.sin(a + seed)) + .6 * math.sin(t * .19 + 2 * a + seed * 2) * math.cos(a * 2 - t * .03)) if fold else 0.
                v.append(tuple(Vector(W) + q @ Vector(((r + w) * math.cos(a), (r + w) * .90 * math.sin(a), t))))
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)]
        f += [tuple(range(n)), tuple(range((len(rows) - 1) * n, len(rows) * n))]
        return k.put(v, f, mat, smooth=60, **kw)
    tube([(6, 24), (8, 26.5), (26, 28.5), (28, 26)], 'strap')
    tube([(24, 28), (25, 34), (28, 36), (33, 36.5), (40, 36), (44, 34.5), (47, 35.5)] + [(50 + i * 9.5, 37 + 21 * (i / 32) ** .8) for i in range(33)], 'cloth', fold=2.6, seed={'Pistol': 0, 'Stock': 1, 'Fist': 2, 'Support': 3, 'Cup': 4}[name])
    tube([(39, 37), (39.8, 38), (41.6, 38), (42.4, 37)], 'cloth')


POSES = ('Pistol', 'Stock', 'Fist', 'Support', 'Cup')


def hands():
    k = Kit('Hands')
    for n in POSES:
        build(k, n)
    return k
