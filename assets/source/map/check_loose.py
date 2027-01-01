"""Does anything hang in the air? blender -b --factory-startup --python check_loose.py -- <module> [tolerance]
Every connected bit of mesh must touch something that stands on the ground, over as many steps as it takes. Also lists wide flat parts (roofs, floors) that are held on one side only."""
import importlib
import math
import os
import sys
import time
import traceback
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SKIP = {'Leaf', 'Decal', 'Puddle', 'Water'}
STEP = .3


class Union:
    def __init__(s, n):
        s.p = list(range(n))

    def find(s, a):
        while s.p[a] != a:
            s.p[a] = s.p[s.p[a]]
            a = s.p[a]
        return a

    def join(s, a, b):
        a, b = s.find(a), s.find(b)
        if a != b:
            s.p[a] = b


def edges(P):
    E = np.roll(P, -1, 0) - P
    return np.concatenate([P[i] + E[i] * np.arange(0, 1, 1 / max(1, math.ceil(np.linalg.norm(E[i]) / STEP)))[:, None] for i in range(len(P))])


class Mesh:
    """one piece: its bits, which of them touch, and samples along all edges"""
    def __init__(s, p, tol):
        F = [(k, q[0]) for k, L in p.faces.items() if k.split(':')[0] not in SKIP for q in L]
        s.src = [(k, i) for k, L in p.faces.items() if k.split(':')[0] not in SKIP for i in range(len(L))]
        s.n = 0
        if not F:
            return
        V = np.concatenate([P for _, P in F])
        ids = np.unique(np.round(V / .004).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1)
        u, i, polys = Union(ids.max() + 1), 0, []
        for _, P in F:
            q = ids[i:i + len(P)]
            for a in q[1:]:
                u.join(q[0], a)
            polys.append(list(range(i, i + len(P))))
            i += len(P)
        root = {}
        s.of = [root.setdefault(u.find(ids[q[0]]), len(root)) for q in polys]
        s.V, s.polys = V, polys
        s.tree = BVHTree.FromPolygons([Vector(v) for v in V], polys, epsilon=0)
        n = len(root)
        s.pts, s.mat = [[] for _ in range(n)], [Counter() for _ in range(n)]
        for (k, P), c in zip(F, s.of):
            s.pts[c].append(edges(P)), s.mat[c].update([k])
        s.pts = [np.unique(np.round(np.concatenate(q), 3), axis=0) for q in s.pts]
        g = Union(n)
        for c, Q in enumerate(s.pts):
            for v in Q:
                for _, _, f, _ in s.tree.find_nearest_range(Vector(v), tol):
                    if s.of[f] != c:
                        g.join(c, s.of[f])
        root = {}
        s.cl = [root.setdefault(g.find(c), len(root)) for c in range(n)]       # bit -> cluster
        s.n = len(root)
        s.cp = [np.concatenate([s.pts[c] for c in range(n) if s.cl[c] == k]) for k in range(s.n)]
        s.cm = [sum((s.mat[c] for c in range(n) if s.cl[c] == k), Counter()) for k in range(s.n)]


class World:
    def __init__(w, mod, tol=.16):
        m = importlib.import_module(mod)
        w.B = B = m.build()
        w.tol = tol
        for p in m.ground(B['foot']):
            B['P'][p.name] = p
            B['puts'].append((p.name, 0., 0., 0., 0., 'Ground'))
        w.use = [q for q in B['puts'] if q[5] not in ('Plants', 'Trees')]
        w.M = {n: Mesh(B['P'][n], tol) for n in {q[0] for q in w.use}}
        w.T, N = [], []                                      # N: (put, cluster)
        lo, hi = [], []
        for i, (n, x, y, z, r, g) in enumerate(w.use):
            a = math.radians(r)
            R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
            w.T.append((R, np.array((x, y, z))))
            for k in range(w.M[n].n):
                W = w.M[n].cp[k] @ R.T + w.T[i][1]
                N.append((i, k)), lo.append(W.min(0)), hi.append(W.max(0))
        w.N, w.lo, w.hi = N, np.array(lo), np.array(hi)
        w.at = {q: j for j, q in enumerate(N)}
        size = w.hi - w.lo
        ground = np.array([w.use[i][5] == 'Ground' for i, _ in N])
        w.held = ground | ((w.lo[:, 2] <= .36) & (w.hi[:, 2] >= -.5) & (size[:, :2].max(1) >= 8)) | ((w.hi[:, 2] < -.5) & (size[:, :2].min(1) >= 20))
        w.known, w.near = {}, {}
        for j in np.nonzero(~w.held)[0]:
            w.near[j] = [o for o in np.nonzero(((w.lo <= w.hi[j] + tol) & (w.hi >= w.lo[j] - tol)).all(1))[0] if N[o][0] != N[j][0]]
        w.spread()

    def onesided(w):
        """roofs and floors whose middle lies outside what carries them"""
        out = {}
        for j in w.near:
            s, (i, k) = w.hi[j] - w.lo[j], w.N[j]
            n = w.use[i][0]
            if not w.held[j] or min(s[:2]) < 7 or w.lo[j][2] < 5 or (n, k) in out:
                continue
            W = w.points(j)
            a, b = np.full(2, np.inf), np.full(2, -np.inf)
            for o in w.near[j]:
                if not w.held[o] or (w.hi[o] - w.lo[o]).max() < 1.5:
                    continue
                for A, B in ((j, o), (o, j)):
                    V = w.points(A)
                    V = V[((V >= w.lo[B] - .2) & (V <= w.hi[B] + .2)).all(1)]
                    (i2, k2) = w.N[B]
                    m2, (R, t) = w.M[w.use[i2][0]], w.T[i2]
                    for v in V:
                        if (v[:2] >= a).all() and (v[:2] <= b).all():
                            continue
                        if any(m2.cl[m2.of[f]] == k2 for _, _, f, _ in m2.tree.find_nearest_range(Vector((v - t) @ R), .2)):
                            a, b = np.minimum(a, v[:2]), np.maximum(b, v[:2])
            c, h = (w.lo[j][:2] + w.hi[j][:2]) / 2, s[:2] * .15
            out[n, k] = None if ((a <= c - h) & (b >= c + h)).all() else '%s size %s at %s carried %s..%s' % (n, np.round(s, 1), np.round(w.lo[j], 1), np.round(a - w.lo[j][:2], 1), np.round(b - w.lo[j][:2], 1))
        return [v for v in out.values() if v]

    def points(w, j):
        i, k = w.N[j]
        return w.M[w.use[i][0]].cp[k] @ w.T[i][0].T + w.T[i][1]

    def touch(w, j, o):
        k = (min(j, o), max(j, o))
        if k not in w.known:
            w.known[k] = w._touch(j, o) or w._touch(o, j)
        return w.known[k]

    def _touch(w, a, b):
        W, (i2, k2) = w.points(a), w.N[b]
        m2, (R, t) = w.M[w.use[i2][0]], w.T[i2]
        W = W[((W >= w.lo[b] - w.tol) & (W <= w.hi[b] + w.tol)).all(1)]
        return any(m2.cl[m2.of[f]] == k2 for v in (W - t) @ R for _, _, f, _ in m2.tree.find_nearest_range(Vector(v), w.tol))

    def spread(w):
        change = True
        while change:
            change = False
            for j in w.near:
                if not w.held[j] and any(w.held[o] and w.touch(j, o) for o in w.near[j]):
                    w.held[j] = change = True

    def rebuild(w, n, k=None, v=None):
        """cluster k of piece n moved by v"""
        m = w.M[n]
        for f, q in enumerate(m.polys):
            if m.cl[m.of[f]] == k:
                m.V[q] += v
        m.tree = BVHTree.FromPolygons([Vector(a) for a in m.V], m.polys, epsilon=0)
        mine = {j for j, (i, _) in enumerate(w.N) if w.use[i][0] == n}
        w.known = {a: b for a, b in w.known.items() if a[0] not in mine and a[1] not in mine}
        for j in w.near:
            if not w.held[j]:
                w.near[j] = [o for o in np.nonzero(((w.lo <= w.hi[j] + w.tol) & (w.hi >= w.lo[j] - w.tol)).all(1))[0] if w.N[o][0] != w.N[j][0]]

    def loose(w):
        return [j for j in w.near if not w.held[j]]

    def nearest(w, j, W, reach=4., same=False, ok=None):
        """per point of W: distance to the nearest held part and the place on it"""
        ok = w.held if ok is None else ok
        D, Q = np.full(len(W), np.inf), np.zeros((len(W), 3))
        for i2 in {w.N[o][0] for o in np.nonzero(ok & ((w.lo <= W.max(0) + reach) & (w.hi >= W.min(0) - reach)).all(1))[0]}:
            if same and i2 != w.N[j][0]:
                continue
            m2, (R, t) = w.M[w.use[i2][0]], w.T[i2]
            for c, v in enumerate((W - t) @ R):
                for p, _, f, d in m2.tree.find_nearest_range(Vector(v), min(reach, D[c])):
                    if d < D[c] and ok[w.at[i2, m2.cl[m2.of[f]]]]:
                        D[c], Q[c] = d, R @ np.array(p) + t
        return D, Q


def run(mod, tol=.16):
    t0 = time.time()
    w = World(mod, tol)
    bad, G = w.loose(), defaultdict(list)
    for j in bad:
        i, k = w.N[j]
        n, L = w.use[i][0], w.M[w.use[i][0]].cp[k]
        G[n, tuple(np.round(L.min(0), 1)), tuple(np.round(L.max(0), 1)), ' '.join(list(w.M[n].cm[k])[:3])].append(j)
    print(mod, 'LOOSE', len(bad), 'different', len(G), 'seconds', round(time.time() - t0))
    for l in w.onesided():
        print('  ONE', l)
    for (n, a, b, m), J in sorted(G.items()):
        W = w.points(J[0])
        D, _ = w.nearest(J[0], W[::max(1, len(W) // 200)])
        print('  %s [%.2f] %s..%s %s x%d %s %s' % (n, D.min(), *(','.join('%g' % v for v in q) for q in (a, b)), m, len(J), w.use[w.N[J[0]][0]][5], ','.join('%.1f' % v for v in w.lo[J[0]])))


if __name__ == '__main__':
    try:
        a = sys.argv[sys.argv.index('--') + 1:]
        run(a[0], *map(float, a[1:]))
    except Exception:
        traceback.print_exc()
        os._exit(1)
