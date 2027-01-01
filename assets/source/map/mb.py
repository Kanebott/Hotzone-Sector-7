"""Mesh builder: a Piece collects faces per material and collision boxes. 1 unit = 1 stud, Z up, street at z = 0.
Material key = "<Picture>" or "<Picture>:<tint>"; one mesh per key. Everything ends as one MeshPart per key in Roblox."""
import math
from contextlib import contextmanager
import numpy as np

# studs one picture covers (u, v)
TILE = dict(Panel=(14, 12), Concrete=(16, 16), Brick=(8, 8), Stone=(10, 10), Stucco=(16, 16), Asphalt=(40, 40), Walk=(16, 16), Ground=(40, 40),
            Rust=(8, 8), Wood=(8, 8), Parquet=(8, 8), Paper=(12, 12), Tiles=(8, 8), Felt=(24, 24), Glass=(6, 6), Leaf=(1, 1), Decal=(1, 1), Sheet=(1, 1), Mural=(1, 1), Puddle=(1, 1), Water=(20, 20), Glow=(1, 1), Pegboard=(4, 4),
            Floor=(24, 24), Plaster=(24, 24), Steel=(16, 16), Beton=(16, 16), Fabric=(4, 4), Oak=(5, 5), Paint=(8, 8))
TINT = dict(cream=(.86, .80, .68), grey=(.72, .72, .70), red=(.46, .17, .12), ochre=(.80, .60, .32), white=(.88, .87, .83), green=(.38, .46, .36), mint=(.56, .68, .60),
            blue=(.33, .43, .52), sky=(.55, .66, .72), rose=(.78, .58, .52), brown=(.40, .27, .18), dark=(.17, .16, .155), yellow=(.86, .62, .14), steel=(.46, .48, .49),
            olive=(.34, .36, .24), birch=(.90, .88, .82), bark=(.36, .29, .23), amber=(.88, .62, .24), rust=(.66, .37, .17), gold=(1., .82, .34), moss=(.47, .50, .25),
            fir=(.42, .48, .37), dry=(.74, .66, .44), teal=(.20, .40, .42), lemon=(.90, .80, .50), wine=(.36, .10, .10), pale=(.86, .83, .77), old=(.62, .60, .57), zinc=(.60, .64, .66), glow=(1, 1, 1), sand=(.74, .64, .48), exit=(.13, .55, .30))


# few tints per picture keep the draw calls low
ALIAS = {'Rust:brown': 'Rust:wine', 'Rust:blue': 'Rust:teal', 'Rust:ochre': 'Rust:cream', 'Rust:grey': 'Rust:white', 'Wood:wine': 'Wood:brown', 'Wood:white': 'Stucco:white', 'Stucco:sand': 'Stucco:cream', 'Stucco:ochre': 'Stucco:cream',
         'Stucco:sky': 'Stucco:blue', 'Stucco:teal': 'Stucco:green', 'Tiles:white': 'Tiles:grey', 'Tiles:ochre': 'Tiles:sand', 'Tiles:rose': 'Tiles:sand', 'Tiles:sky': 'Tiles:mint', 'Brick:grey': 'Brick:white', 'Brick': 'Brick:white',
         'Paper:cream': 'Paper:lemon', 'Paper:ochre': 'Paper:sand', 'Paper:sky': 'Paper:mint', 'Leaf:gold': 'Leaf:amber'}


def norm(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def faces(P, Q, d, x):
    """does the flat convex face P with normal Q look along d and cover the point x?"""
    if Q @ d < .99 or abs((x - P[0]) @ Q) > .02:
        return False
    e = np.roll(P, -1, 0) - P
    c = np.cross(e, x - P) @ Q
    return (c > -1e-6).all() or (c < 1e-6).all()


class Piece:
    def __init__(s, name):
        s.name, s.faces, s.col, s.ramps, s.doors, s.walls, s.M = name, {}, [], [], [], [], np.eye(4)

    # ---------- transform ----------
    @contextmanager
    def at(s, x=0, y=0, z=0, rot=0, mx=False, tilt=0, roll=0, k=1.):
        """rot about z, tilt about x, roll about y in degrees; mx mirrors x"""
        old = s.M
        a, b, c = (math.radians(v) for v in (rot, tilt, roll))
        Z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
        Y = np.array([[math.cos(c), 0, math.sin(c)], [0, 1, 0], [-math.sin(c), 0, math.cos(c)]])
        T = np.eye(4)
        T[:3, :3] = Z @ X @ Y @ np.diag([-k if mx else k, k, k])
        T[:3, 3] = x, y, z
        s.M = old @ T
        try:
            yield s
        finally:
            s.M = old

    # ---------- faces ----------
    def poly(s, mat, pts, n=None, uv=None, nrm=None, off=(0, 0), turn=False):
        """convex polygon; n = direction it should face; uv defaults to flat mapping at the picture's real size"""
        if mat == '-':
            return
        mat = ALIAS.get(mat, mat)
        P = np.asarray(pts, float)
        g = np.zeros(3)
        for i in range(1, len(P) - 1):
            g += np.cross(P[i] - P[0], P[i + 1] - P[0])
        if np.linalg.norm(g) < 1e-7:
            return
        g = norm(g)
        order = slice(None)
        if n is not None and np.dot(g, n) < 0:
            order, g = slice(None, None, -1), -g
        if uv is None:
            tu, tv = TILE[mat.split(':')[0]]
            a = abs(g)
            if a[2] > .8:
                uv = P[:, :2]
            elif a[0] > a[1]:
                uv = P[:, [1, 2]]
            else:
                uv = P[:, [0, 2]]
            uv = uv[:, ::-1] if turn else uv
            uv = (uv + np.array(off)) / (tu, tv)
        P, uv = P[order], np.asarray(uv, float)[order]
        R = s.M[:3, :3]
        det = np.linalg.det(R)
        Q = P @ R.T + s.M[:3, 3]
        q = (np.tile(g, (len(P), 1)) if nrm is None else np.asarray(nrm, float)[order]) @ R.T
        q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
        if det < 0:
            Q, uv, q = Q[::-1], uv[::-1], q[::-1]
        s.faces.setdefault(mat, []).append((Q, uv, q))

    def rect(s, mat, x0, y0, x1, y1, z, up=1, **k):
        s.poly(mat, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, up), **k)

    def box(s, mat, x0, y0, z0, x1, y1, z1, skip='', col=False, **k):
        """skip: letters of sides to leave out, small = low side (x y z), capital = high side (X Y Z)"""
        F = dict(x=((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)), X=((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
                 y=((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), Y=((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)),
                 z=((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)), Z=((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)))
        N = dict(x=(-1, 0, 0), X=(1, 0, 0), y=(0, -1, 0), Y=(0, 1, 0), z=(0, 0, -1), Z=(0, 0, 1))
        for f in F:
            if f not in skip:
                s.poly(mat, F[f], N[f], **k)
        if col:
            s.solid(x0, y0, z0, x1, y1, z1, mat)

    def tube(s, mat, pts, r, n=6, cap=True, uvk=None):
        """round bar along points; r a number or one radius per point"""
        P = [np.asarray(p, float) for p in pts]
        r = [r] * len(P) if np.ndim(r) == 0 else r
        tu, tv = TILE[mat.split(':')[0]]
        rings, L = [], 0.
        d = norm(P[1] - P[0])
        a = norm(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)))
        for i, p in enumerate(P):
            d = norm(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
            a = norm(a - d * np.dot(a, d))
            b = np.cross(d, a)
            L += np.linalg.norm(p - P[i - 1]) if i else 0
            rings.append([(p + r[i] * (math.cos(t) * a + math.sin(t) * b), math.cos(t) * a + math.sin(t) * b, L) for t in (2 * math.pi * j / n for j in range(n + 1))])
        around = max(1, round(2 * math.pi * max(r) / tu)) if uvk is None else uvk
        for A, B in zip(rings, rings[1:]):
            for j in range(n):
                q = (A[j], A[j + 1], B[j + 1], B[j])
                s.poly(mat, [v[0] for v in q], A[j][1] + A[j + 1][1], [((j + (k in (1, 2))) / n * around, v[2] / tv) for k, v in enumerate(q)], [v[1] for v in q])
        if cap:
            s.poly(mat, [v[0] for v in rings[0][:n]], P[0] - P[1])
            s.poly(mat, [v[0] for v in rings[-1][:n]], P[-1] - P[-2])

    def lathe(s, mat, prof, n=12, flat=False):
        """turned shape about z from (radius, z) points, outside faces outward"""
        tu, tv = TILE[mat.split(':')[0]]
        L = 0
        R = max(r for r, _ in prof)
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            l = math.hypot(r1 - r0, z1 - z0)
            nr, nz = (z1 - z0) / max(l, 1e-9), -(r1 - r0) / max(l, 1e-9)
            for j in range(n):
                a, b = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
                q = [(r0, a, z0, L), (r0, b, z0, L), (r1, b, z1, L + l), (r1, a, z1, L + l)]
                q = [v for i, v in enumerate(q) if not (v[0] < 1e-6 and i in (1, 2))] if min(r0, r1) < 1e-6 else q
                pts = [(v[0] * math.cos(v[1]), v[0] * math.sin(v[1]), v[2]) for v in q]
                m = (a + b) / 2
                s.poly(mat, pts, (nr * math.cos(m), nr * math.sin(m), nz), [(v[1] * R / tu, v[3] / tv) for v in q],
                       None if flat else [(nr * math.cos(v[1]), nr * math.sin(v[1]), nz) for v in q])
            L += l

    def card(s, mat, c, u, v, cell=None, n=2, nrm=None, both=True):
        """flat picture: centre c, half vectors u and v; cell of an n x n picture. both = seen from both sides"""
        c, u, v = (np.asarray(a, float) for a in (c, u, v))
        if cell is None:
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        else:
            x, y, e = cell % n / n, 1 - (cell // n + 1) / n, .004
            uv = [(x + e, y + e), (x + 1 / n - e, y + e), (x + 1 / n - e, y + 1 / n - e), (x + e, y + 1 / n - e)]
        P = [c - u - v, c + u - v, c + u + v, c - u + v]
        g = norm(np.cross(u, v))
        s.poly(mat, P, g, uv, None if nrm is None else [nrm] * 4 if np.ndim(nrm) == 1 else nrm)
        if both:
            s.poly(mat, P, -g, uv, None if nrm is None else [nrm] * 4 if np.ndim(nrm) == 1 else nrm)

    def decal(s, cell, c, u, v, lift=.05):
        """one picture of the Decal sheet lying on a surface"""
        g = norm(np.cross(u, v)) * lift
        s.card('Decal', np.asarray(c, float) + g, u, v, cell, 4, both=False)

    # ---------- collision ----------
    def solid(s, x0, y0, z0, x1, y1, z1, mat='Concrete'):
        c = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float) @ s.M[:3, :3].T + s.M[:3, 3]
        s.col.append(tuple(np.round(c.min(0), 3).tolist()) + tuple(np.round(c.max(0), 3).tolist()) + (ALIAS.get(mat, mat),))

    def ramp(s, x0, y0, z0, x1, y1, z1, up):
        """wedge in the box, rising towards up: '+y' '-y' '+x' '-x'"""
        v = np.array({'+y': (0, 1, 0), '-y': (0, -1, 0), '+x': (1, 0, 0), '-x': (-1, 0, 0)}[up], float) @ s.M[:3, :3].T
        c = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float) @ s.M[:3, :3].T + s.M[:3, 3]
        s.ramps.append((tuple(np.round(c.min(0), 3).tolist()) + tuple(np.round(c.max(0), 3).tolist()), float(round(math.degrees(math.atan2(v[1], v[0]))))))

    # ---------- walls ----------
    def wall(s, ax, pos, th, u0, u1, z0, z1, ops=(), mn='Stucco', mp=None, reveal=None, col=True, off=(0, 0), top=False):
        """straight wall along ax ('x' or 'y') with rectangular openings (a, b, c, d[, arch rise]).
        mn = picture on the low side, mp on the high side"""
        mp, reveal = mp or mn, reveal or mn
        s.walls.append((s.M, ax, pos, th, u0, u1, z0, z1, tuple(ops), mn, mp, off))
        w0, w1 = pos - th / 2, pos + th / 2
        pt = (lambda u, w, z: (u, w, z)) if ax == 'x' else (lambda u, w, z: (w, u, z))
        nn = np.array((0, -1, 0) if ax == 'x' else (-1, 0, 0))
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
        for a, b, free in run:
            for c, d in free:
                for w, m, q in ((w0, mn, nn), (w1, mp, -nn)):
                    if m != '-':
                        s.poly(m, [pt(a, w, c), pt(b, w, c), pt(b, w, d), pt(a, w, d)], q, off=off)
                        if m.startswith('Paper') and b - a > .3:    # skirting board and ceiling moulding of the living rooms
                            f = lambda e: w + e * (-1 if q is nn else 1)
                            for e, z2, z3, at in ((.14, c, c + .75, c == z0), (.10, d - .3, d, d == z1)):
                                if at:
                                    s.poly('Wood:white', [pt(a, f(e), z2), pt(b, f(e), z2), pt(b, f(e), z3), pt(a, f(e), z3)], q)
                                    top = z2 != c
                                    k = z2 if top else z3
                                    s.poly('Wood:white', [pt(a, f(0), k), pt(b, f(0), k), pt(b, f(e), k), pt(a, f(e), k)], (0, 0, -1 if top else 1))
                if col:
                    s.solid(*[f(p, q) for f in (min, max) for p, q in zip(pt(a, w0, c), pt(b, w1, d))], mn if mn != '-' else mp if mp != '-' else 'Concrete')
        along = np.array(pt(1, 0, 0), float)
        for o in ops:
            a, b, c, d = o[:4]
            rise = o[4] if len(o) > 4 else 0
            e = d - rise
            for u, q in ((a, along), (b, -along)):
                if u0 < u < u1:
                    s.poly(reveal, [pt(u, w0, c), pt(u, w1, c), pt(u, w1, e), pt(u, w0, e)], q)
            if c > z0:
                s.poly(reveal, [pt(a, w0, c), pt(b, w0, c), pt(b, w1, c), pt(a, w1, c)], (0, 0, 1))
            if not rise:
                if d < z1:
                    s.poly(reveal, [pt(a, w0, d), pt(b, w0, d), pt(b, w1, d), pt(a, w1, d)], (0, 0, -1))
                continue
            k, mid, half = 8, (a + b) / 2, (b - a) / 2
            arc = [(mid - half * math.cos(math.pi * i / k), e + rise * math.sin(math.pi * i / k)) for i in range(k + 1)]
            for (p, zp), (q, zq) in zip(arc, arc[1:]):
                s.poly(reveal, [pt(p, w0, zp), pt(q, w0, zq), pt(q, w1, zq), pt(p, w1, zp)], np.array(pt(mid, 0, 0)) + (0, 0, e) - np.array(pt((p + q) / 2, 0, (zp + zq) / 2)))
                side = a if (p + q) / 2 < mid else b
                for w, m, g in ((w0, mn, nn), (w1, mp, -nn)):
                    s.poly(m, [pt(p, w, zp), pt(q, w, zq), pt(side, w, d)], g, off=off)
            for w, m, g in ((w0, mn, nn), (w1, mp, -nn)):      # the two slivers above the middle of the arch
                s.poly(m, [pt(a, w, d), pt(mid, w, d), pt(mid, w, e + rise)], g, off=off)
        if top:
            s.poly(reveal, [pt(u0, w0, z1), pt(u1, w0, z1), pt(u1, w1, z1), pt(u0, w1, z1)], (0, 0, 1))

    def close(s, skip=()):
        """closes every end of a wall that no other wall covers; without it one looks into the hollow wall and out below the ground. Call it last.
        Returns the closed ends"""
        n, keep = [], s.M
        old = [(np.asarray(P, float), np.asarray(Q[0], float)) for F in s.faces.values() for P, _, Q in F]
        for i, (M, ax, pos, th, u0, u1, z0, z1, ops, mn, mp, off) in enumerate(s.walls):
            if i in skip or th < .2 or u1 - u0 < .1:
                continue
            m = next((q for q in (mn, mp) if q.split(':')[0] in ('Brick', 'Stone', 'Panel')), mp if mn == '-' else mn)
            pt = (lambda u, w, z: (u, w, z)) if ax == 'x' else (lambda u, w, z: (w, u, z))
            for u, q in ((u0, -1), (u1, 1)):
                cut = sorted({z0, z1} | {z for o in ops if min(o[0], o[1]) < u + 1e-6 < max(o[0], o[1]) + 2e-6 for z in o[2:4] if z0 < z < z1})
                for a, b in zip(cut, cut[1:]):
                    if any(o[0] - 1e-6 < u < o[1] + 1e-6 and o[2] < (a + b) / 2 < o[3] for o in ops):
                        continue
                    P = [M[:3, :3] @ np.array(pt(u + q * .06, pos + th * f, a + (b - a) * g)) + M[:3, 3] for f in (-.3, .3) for g in (.1, .35, .65, .9)]
                    if np.mean([any((np.array(c[:3]) < p).all() and (p < np.array(c[3:6])).all() for c in s.col) for p in P]) > .5:
                        continue
                    s.M = M
                    d = M[:3, :3] @ np.array(pt(q, 0, 0), float)
                    if np.mean([any(faces(P, Q, d, M[:3, :3] @ np.array(pt(u, pos + th * f, a + (b - a) * g)) + M[:3, 3]) for P, Q in old) for f in (-.3, .3) for g in (.1, .5, .9)]) > .5:
                        continue                              # somebody closed it by hand (ends)
                    s.poly(m, [pt(u, pos - th / 2, a), pt(u, pos + th / 2, a), pt(u, pos + th / 2, b), pt(u, pos - th / 2, b)], pt(q, 0, 0), off=off)
                    n.append((m, ax, pos, u, a, b))
        s.M = keep
        return n

    def ends(s, m, x0, y0, x1, y1, z0, z1, show):
        """closes the open ends where two walls meet: an upright block with only the sides named in show (x X y Y)"""
        s.box(m, x0, y0, z0, x1, y1, z1, ''.join(k for k in 'xXyYzZ' if k not in show))

    # ---------- result ----------
    def tris(s):
        return sum(len(f[0]) - 2 for F in s.faces.values() for f in F)

    def arrays(s):
        """{material: dict(pos, nrm, uv, idx)} with shared corners welded"""
        out = {}
        for m, F in s.faces.items():
            seen, pos, nrm, uv, idx = {}, [], [], [], []
            for P, U, Q in F:
                base = math.floor(float(U[:, 0].min())), math.floor(float(U[:, 1].min()))
                ids = []
                for p, t, q in zip(P, U, Q):
                    t = (t[0], t[1]) if m.split(':')[0] in TILE and TILE[m.split(':')[0]] == (1, 1) else (t[0] - base[0] * 0, t[1])
                    k = tuple(np.round(np.r_[p, q, t], 4))
                    if k not in seen:
                        seen[k] = len(pos)
                        pos.append(p), nrm.append(q), uv.append(t)
                    ids.append(seen[k])
                idx += [q for q in ((ids[0], ids[i], ids[i + 1]) for i in range(1, len(ids) - 1)) if len(set(q)) == 3]
            out[m] = dict(pos=np.array(pos, 'f4'), nrm=np.array(nrm, 'f4'), uv=np.array(uv, 'f4'), idx=np.array(idx, 'u4'))
        return out


def merge(boxes, tol=1e-3):
    """glue touching boxes that share two extents, until nothing more fits"""
    B = [tuple(b) for b in boxes if min(b[3] - b[0], b[4] - b[1], b[5] - b[2]) > .01]
    again = True
    while again:
        again = False
        for ax in (2, 0, 1):
            o = [i for i in range(3) if i != ax]
            G = {}
            for b in B:
                G.setdefault(tuple(round(b[i + k], 2) for i in o for k in (0, 3)), []).append(b)
            B = []
            for g in G.values():
                g.sort(key=lambda b: b[ax])
                cur = list(g[0])
                for b in g[1:]:
                    if b[ax] <= cur[ax + 3] + tol + .01:
                        cur[ax + 3] = max(cur[ax + 3], b[ax + 3])
                        again = True
                    else:
                        B.append(tuple(cur))
                        cur = list(b)
                B.append(tuple(cur))
    return B
