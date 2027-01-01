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


def run(mod, tol=.16):
    t0 = time.time()
    B = importlib.import_module(mod).build()
    use = [q for q in B['puts'] if q[5] not in ('Plants', 'Trees', 'Ground')]
    M = {n: Mesh(B['P'][n], tol) for n in {q[0] for q in use}}
    print(mod, 'pieces', len(M), 'placed', len(use), 'seconds', round(time.time() - t0))
    N = []                                                   # (put, cluster, lo, hi)
    T = []
    for i, (n, x, y, z, r, g) in enumerate(use):
        a = math.radians(r)
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        T.append((R, np.array((x, y, z))))
        for k in range(M[n].n):
            W = M[n].cp[k] @ R.T + T[i][1]
            N.append((i, k, W.min(0), W.max(0)))
    lo, hi = np.array([q[2] for q in N]), np.array([q[3] for q in N])
    size = hi - lo
    held = ((lo[:, 2] <= .36) & (hi[:, 2] >= -.5)) | ((hi[:, 2] < -.5) & (size[:, :2].min(1) >= 20))
    at = {(q[0], q[1]): j for j, q in enumerate(N)}
    where = defaultdict(list)
    for j in range(len(N)):
        where[N[j][0]].append(j)

    def touch(j, o):
        """does cluster j touch cluster o"""
        for a, b in ((j, o), (o, j)):
            (i, k, *_), (i2, k2, *_) = N[a], N[b]
            m, m2 = M[use[i][0]], M[use[i2][0]]
            W = m.cp[k] @ T[i][0].T + T[i][1]
            W = W[((W >= lo[b] - tol) & (W <= hi[b] + tol)).all(1)]
            for v in (W - T[i2][1]) @ T[i2][0]:
                for _, _, f, _ in m2.tree.find_nearest_range(Vector(v), tol):
                    if m2.cl[m2.of[f]] == k2:
                        return True
        return False

    near = {}
    for j in np.nonzero(~held)[0]:
        near[j] = [o for o in np.nonzero(((lo <= hi[j] + tol) & (hi >= lo[j] - tol)).all(1))[0] if N[o][0] != N[j][0]]
    known = {}
    change = True
    while change:
        change = False
        for j in near:
            if held[j]:
                continue
            for o in near[j]:
                if held[o]:
                    k = (min(j, o), max(j, o))
                    if k not in known:
                        known[k] = touch(j, o)
                    if known[k]:
                        held[j] = change = True
                        break
    bad = [j for j in near if not held[j]]

    def gap(j):
        """how far to the next part that is held, and on which side"""
        i, k = N[j][:2]
        W = M[use[i][0]].cp[k] @ T[i][0].T + T[i][1]
        W, best = W[:: max(1, len(W) // 300)], (9., '')
        for i2 in {N[o][0] for o in np.nonzero(held & ((lo <= hi[j] + 4) & (hi >= lo[j] - 4)).all(1))[0]}:
            m2 = M[use[i2][0]]
            for v in (W - T[i2][1]) @ T[i2][0]:
                for p, _, f, d in m2.tree.find_nearest_range(Vector(v), min(4., best[0])):
                    if d < best[0] and held[at[i2, m2.cl[m2.of[f]]]]:
                        q = np.array(p) - v
                        best = (d, 'below' if q[2] < -.7 * d else 'above' if q[2] > .7 * d else 'side')
        return '%.2f %s' % best
    groups, seen = defaultdict(list), {}
    for j in bad:
        i, k = N[j][:2]
        L = M[use[i][0]].cp[k]
        G = gap(j) if (use[i][0], k) not in seen else seen[use[i][0], k]
        seen[use[i][0], k] = G
        groups[G, use[i][0], tuple(np.round(L.min(0), 1)), tuple(np.round(L.max(0), 1)), ' '.join(list(M[use[i][0]].cm[k])[:3])].append((use[i][5], tuple(float(v) for v in np.round(lo[j], 1))))
    print(mod, 'LOOSE', len(bad), 'different', len(groups), 'seconds', round(time.time() - t0))
    for (G, n, a, b, m), w in sorted(groups.items(), key=lambda q: q[0][1:]):
        print('  %s [%s] %s..%s %s x%d %s %s' % (n, G, *(','.join('%g' % v for v in q) for q in (a, b)), m, len(w), w[0][0], ','.join('%g' % v for v in w[0][1])))


if __name__ == '__main__':
    try:
        a = sys.argv[sys.argv.index('--') + 1:]
        run(a[0], *map(float, a[1:]))
    except Exception:
        traceback.print_exc()
        os._exit(1)
