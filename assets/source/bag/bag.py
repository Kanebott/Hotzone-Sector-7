"""The bag that dropped items lie in: a slumped canvas kit bag, top unzipped, gear showing. Same kit and units as the crates
(one unit = 4 mm, X right, Y away from the player, Z up, origin = middle of the footprint on the floor, front = -Y).
Parts: Body, Gear (what shows in the opening: the game hides it once the bag is empty), Glow (light stick, neon, not baked)."""
import math
import os
import sys
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'crates'))
import crates
from crates import kit, Kit, R

kit.KINDS.update(
    canvas=((.150, .140, .078), (.108, .104, .056), 0, .93, (.25, .23, .15), 0, .9, .55, 'cloth'),
    lining=((.040, .040, .030), (.028, .028, .022), 0, .95, (.07, .07, .06), 0, .9, .3, 'cloth'),
    webbing=((.050, .050, .042), (.036, .037, .031), 0, .85, (.13, .12, .10), 0, .8, .6, 'cloth'),
)
L, W, H = 104, 54, 82                                        # half length, half width, height
STRAPS = (-50, 50)
HOLE = (62, .60)                                             # half length of the opening, half angle
NX, NA = 104, 112


def weave():
    """the kit's weave is made for gloves; at four times the size it has to be finer"""
    for m in bpy.data.materials:
        if m.name in ('canvas', 'lining', 'webbing', 'linen') and not m.get('fine'):
            m['fine'] = True
            for n in m.node_tree.nodes:
                if n.type == 'TEX_WAVE':
                    n.inputs['Scale'].default_value *= 3.2
                    for w in n.outputs[1].links[0].to_node.outputs[0].links:      # and fainter, or the folds show rings
                        if w.to_node.type == 'MATH' and not w.to_node.inputs[1].links:
                            w.to_node.inputs[1].default_value = .2


def section(x):
    """how full the bag is along its length"""
    t = min(1, abs(x) / L)
    return (1 - max(0, (t - .90) / .10) ** 2 * .13) * (1 - .05 * t ** 2)


def skin(seed=4):
    """cloth that is a little too big for its seams and straps, let go under its own weight: real folds"""
    sc = bpy.context.scene
    V, F, pin = [], [], []
    for i in range(NX + 1):
        x = -L + 2 * L * i / NX
        f = section(x)
        tight = min(abs(x - s) for s in STRAPS) < 1.6
        for j in range(NA):
            a = 2 * math.pi * j / NA                         # 0 = top
            c, q = math.sin(a), math.cos(a)
            c, q = math.copysign(abs(c) ** .84, c), math.copysign(abs(q) ** .84, q)
            g = f * (.95 if tight else 1)
            V.append((x, W * g * c, H / 2 + H / 2 * g * q + .6))
            end = i in (0, NX)
            aa = min(a, 2 * math.pi - a)
            rim = abs(x) < HOLE[0] and abs(aa - HOLE[1] * math.sqrt(max(0, 1 - (x / HOLE[0]) ** 2))) < .05
            pin.append(1. if end or tight else .6 if rim else 0.)
    for i in range(NX):
        F += [(i * NA + j, i * NA + (j + 1) % NA, (i + 1) * NA + (j + 1) % NA, (i + 1) * NA + j) for j in range(NA)]
    rng = np.random.default_rng(seed)
    V = np.array(V) + rng.normal(0, .18, (len(V), 3)) * (1 - np.array(pin))[:, None]
    S = .01                                                  # the solver likes metres
    me = bpy.data.meshes.new('skin')
    me.from_pydata([tuple(v * S) for v in V], [], F)
    o = bpy.data.objects.new('skin', me)
    sc.collection.objects.link(o)
    g = o.vertex_groups.new(name='pin')
    for i, p in enumerate(pin):
        if p:
            g.add([i], p, 'REPLACE')
    fl = bpy.data.meshes.new('fl')
    fl.from_pydata([(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [], [(0, 1, 2, 3)])
    fo = bpy.data.objects.new('fl', fl)
    sc.collection.objects.link(fo)
    fo.modifiers.new('c', 'COLLISION')
    fo.collision.thickness_outer = .004
    m = o.modifiers.new('cloth', 'CLOTH')
    s = m.settings
    s.quality, s.mass, s.vertex_group_mass, s.pin_stiffness = 8, .25, 'pin', 12
    s.tension_stiffness = s.compression_stiffness = s.shear_stiffness = 22
    s.bending_stiffness, s.shrink_min = .12, -.085
    s.use_pressure, s.uniform_pressure_force = True, 2.2
    s.air_damping = 3
    m.collision_settings.distance_min, m.collision_settings.collision_quality = .004, 3
    m.collision_settings.use_self_collision, m.collision_settings.self_distance_min = True, .006
    m.point_cache.frame_end = 45
    for fr in range(1, 46):
        sc.frame_set(fr)
        bpy.context.view_layer.update()
    kit.bake_modifiers(o)
    sc.frame_set(1)
    P = np.array([v.co for v in o.data.vertices]) / S
    Q = P.reshape(NX + 1, NA, 3)                             # the sharpest creases fold into themselves: ironed a little
    free = 1 - np.array(pin).reshape(NX + 1, NA, 1)[1:-1]
    for _ in range(3):
        near = (Q[:-2] + Q[2:] + np.roll(Q, 1, 1)[1:-1] + np.roll(Q, -1, 1)[1:-1]) / 4
        Q[1:-1] += (near - Q[1:-1]) * .6 * free
    P = Q.reshape(-1, 3)
    P[:, 2] -= P[:, 2].min()
    bpy.data.objects.remove(o), bpy.data.objects.remove(fo)
    return P, F


def band(k, pts, nrm, w, t, mat, side=(1, 0, 0), close=False, **kw):
    """flat strip along points, lying on a surface with these normals"""
    v, f, n = [], [], len(pts)
    for i, (p, q) in enumerate(zip(pts, nrm)):
        p, q = Vector(p), Vector(q).normalized()
        a = pts[(i + 1) % n] if close else pts[min(i + 1, n - 1)]
        b = pts[i - 1] if close else pts[max(i - 1, 0)]
        sd = Vector(a).__sub__(Vector(b)).cross(q).normalized() if side is None else Vector(side)
        v += [p - sd * w, p + sd * w, p + sd * w + q * t, p - sd * w + q * t]
    for i in range(n if close else n - 1):
        a, b = i * 4, (i + 1) % n * 4
        f += [(a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j) for j in range(4)]
    if not close:
        f += [(0, 1, 2, 3), tuple(n * 4 - 4 + j for j in range(4))]
    return k.put(v, f, mat, bevel=kw.pop('bevel', 0), seg=1, **kw)


def smooth(P, n=2, close=True):
    P = np.array(P, float)
    for _ in range(n):
        Q = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
        if not close:
            Q[0], Q[-1] = P[0], P[-1]
        P = Q
    return P


def frame(x0, sign):
    """places flat drawings on an end of the bag: (a, b) -> (y, z)"""
    return lambda a, b, d: (x0 + sign * d, sign * a, b)


def plate(k, pts, at, d0, d1, mat, bevel=.4):
    n = len(pts)
    v = [at(a, b, d0) for a, b in pts] + [at(a, b, d1) for a, b in pts]
    return k.put(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat, bevel=bevel)


def outward(o, mid, s):
    """faces look away from the middle line (s = 1) or at it (-1)"""
    b = bmesh.new()
    b.from_mesh(o.data)
    b.normal_update()
    v = sum(f.normal.dot(f.calc_center_median() * Vector((0, 1, 1)) - Vector((0, 0, mid))) * f.calc_area() for f in b.faces)
    if v * s < 0:
        bmesh.ops.reverse_faces(b, faces=b.faces)
    b.to_mesh(o.data), b.free()


def drop_bag():
    k = Kit('DropBag')
    P, F = skin()
    G = P.reshape(NX + 1, NA, 3)
    tree = BVHTree.FromPolygons([tuple(p) for p in P], F)
    mid = P[:, 2].max() / 2

    def hit(x, a, lift=0.):
        d = Vector((0, math.sin(a), math.cos(a)))
        q, n, _, _ = tree.ray_cast(Vector((x, 0, mid)) + d * 200, -d)
        n = n if n.dot(d) > 0 else -n
        return q + n * lift, (n * .5 + d * .5).normalized()

    def surf(x, a):
        """where a spot of the sewn bag ended up after it settled"""
        u, w = (x + L) / (2 * L) * NX, (a % (2 * math.pi)) / (2 * math.pi) * NA
        i, j = min(int(u), NX - 1), int(w) % NA
        u, w = u - i, w - int(w)
        return Vector((G[i, j] * (1 - w) + G[i, (j + 1) % NA] * w) * (1 - u) + (G[i + 1, j] * (1 - w) + G[i + 1, (j + 1) % NA] * w) * u)
    rim = smooth([tuple(surf(HOLE[0] * math.cos(t), HOLE[1] * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 96, endpoint=False)], 8)

    # the opening: faces at the top are left out, a zip runs round it
    def inside(x, j):
        a = min(j, NA - j) * 2 * math.pi / NA
        return abs(x) < HOLE[0] and a < HOLE[1] * math.sqrt(max(0, 1 - (x / HOLE[0]) ** 2)) - .02
    keep = []
    for n, f in enumerate(F):
        i, j = divmod(n, NA)
        if not inside(-L + 2 * L * (i + .5) / NX, (j + .5) % NA):
            keep.append(f)
    used = np.zeros(len(P), int)                             # its edge follows the zip, not the squares of the cloth
    for f in keep:
        used[list(f)] += 1
    edge = np.array([0 < used[n] < 4 and 2 < n // NA < NX - 2 for n in range(len(P))])
    fine = np.concatenate([rim + (np.roll(rim, -1, 0) - rim) * t for t in (0, .25, .5, .75)])
    far = np.array([np.linalg.norm(fine - p, axis=1).min() for p in P])
    for n in np.nonzero(edge)[0]:
        P[n] = fine[np.linalg.norm(fine - P[n], axis=1).argmin()]

    def sheet(faces, pts, mat, ratio):
        o = k.put(pts, faces, mat, smooth=180)
        b = bmesh.new()
        b.from_mesh(o.data)
        bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS')
        b.to_mesh(o.data), b.free()
        m = o.modifiers.new('d', 'DECIMATE')
        m.ratio = ratio
        kit.bake_modifiers(o)
        return o
    o = sheet(keep, P, 'canvas', .21)
    outward(o, mid, 1)
    c = np.array([0, 0, mid])                                # the inside, only as far as one can look in
    Q = P - (P - c) * [0, 1, 1] * (.015 + .13 * np.clip(far / 9, 0, 1))[:, None]
    o = sheet([f for f in keep if P[list(f)][:, 2].mean() > mid - 4 and abs(P[list(f)][:, 0].mean()) < HOLE[0] + 20], Q, 'lining', .10)
    outward(o, mid, -1)

    # round ends with piping, a patch and a grab handle
    for s, i in ((-1, 0), (1, NX)):
        ring = G[i]
        x = ring[:, 0].mean()
        c = ring.mean(0)
        V, FF = [tuple(p) for p in ring], []
        for t, d in ((.92, 2.6), (.75, 4.6), (.5, 5.6), (.25, 6.)):
            wob = [1 + .012 * math.sin(7 * q * 2 * math.pi / NA + t * 9) for q in range(NA)]
            V += [(x + s * d * wob[q], *(c[1:] + (ring[q][1:] - c[1:]) * t)) for q in range(NA)]
        V.append((x + s * 6, c[1], c[2]))
        for r in range(4):
            FF += [(r * NA + q, r * NA + (q + 1) % NA, (r + 1) * NA + (q + 1) % NA, (r + 1) * NA + q) for q in range(NA)]
        FF += [(4 * NA + q, 4 * NA + (q + 1) % NA, 5 * NA) for q in range(NA)]
        e = k.put(V, FF, 'canvas', smooth=180)
        m = e.modifiers.new('d', 'DECIMATE')
        m.ratio = .22
        kit.bake_modifiers(e)
        rg = smooth(ring, 4)[::2]
        nn = [Vector(p - c).normalized() for p in rg]
        band(k, [tuple(Vector(p) - n * .8) for p, n in zip(rg, nn)], nn, 2.4, 2.6, 'leather', close=True, smooth=80)
        at = frame(x + s * 5, s)
        cz = c[2] - 4
        plate(k, [(23 * math.cos(q * math.pi / 16), cz + 23 * math.sin(q * math.pi / 16)) for q in range(32)], at, -1, 2.2, 'dark', .6)
        plate(k, [(20.5 * math.cos(q * math.pi / 16), cz + 20.5 * math.sin(q * math.pi / 16)) for q in range(32)], at, 1, 2.9, 'orange', .4)
        plate(k, [(-9, cz + 12), (-9, cz + 6.5), (3, cz + 6.5), (-5, cz - 13), (1.5, cz - 13), (10, cz + 7), (10, cz + 12)], at, 2, 3.7, 'dark', .3)
        h = [(-17, c[2] + 24), (-15, c[2] + 24.5), (-9, c[2] + 25), (0, c[2] + 25), (9, c[2] + 25), (15, c[2] + 24.5), (17, c[2] + 24)]
        band(k, [at(a, z, d) for (a, z), d in zip(h, (0, 3, 7.5, 9, 7.5, 3, 0))], [(s, 0, .15)] * 7, 3.2, 1.2, 'webbing', side=(0, 0, 1))
        for a in (-17, 17):
            plate(k, [(a - 4, c[2] + 20), (a + 4, c[2] + 20), (a + 4, c[2] + 28), (a - 4, c[2] + 28)], at, -1.5, 1.2, 'webbing', .4)

    # webbing straps, buckles and the two carrying handles
    for x in STRAPS:
        A = [q * 2 * math.pi / 48 for q in range(48)]
        a0 = HOLE[1] * math.sqrt(max(0, 1 - (x / HOLE[0]) ** 2)) + .10
        A = [q for q in A if a0 < q < 2 * math.pi - a0]
        A = [a0] + A + [2 * math.pi - a0]
        H_ = [hit(x, a, .5) for a in A]
        pts = smooth([h[0] for h in H_], 2, False)
        band(k, [tuple(p) for p in pts], [h[1] for h in H_], 5.2, 1.5, 'webbing')
        for s in (-1, 1):
            p, n = hit(x, s * 1.52, 2.2)                     # buckle on the shoulder of the bag
            buckle(k, p, n)
            p, n = hit(x, s * 2.05, 1.6)
            stitch(k, p, n)
    for s in (-1, 1):
        p0, n0 = hit(STRAPS[0], s * .98, 2.)
        p1, n1 = hit(STRAPS[1], s * .98, 2.)
        pts, nn = [], []
        for i in range(25):                                  # fallen over, hangs down the side
            t = i / 24
            q = p0.lerp(p1, t)
            out = math.sin(math.pi * t) ** .5
            base, n = hit(q.x, s * (.98 + .30 * out), 2. + 3.2 * out)
            pts.append(tuple(base)), nn.append(n)
        pts, nn = smooth(pts, 6, False), [Vector(q).normalized() for q in smooth(nn, 8, False)]
        band(k, [tuple(p) for p in pts], nn, 3.8, 1.5, 'webbing', side=None)
        g = [Vector(p) + n * .8 for p, n in zip(pts, nn)][9:16]
        k.wire([tuple(q) for q in g], 3.4, 'leather', w=5.2, n=12, bevel=0)

    # zip round the opening
    ring, nr = rim, []
    for p in rim:
        n = tree.find_nearest(Vector(p))[1]
        nr.append(tuple(n if n.z > 0 else -n))
    nr = [Vector(q).normalized() for q in smooth(nr, 14)]
    ring = np.array([Vector(p) + n * .5 for p, n in zip(ring, nr)])
    band(k, [tuple(p) for p in ring], nr, 4., 1.3, 'webbing', side=None, close=True, smooth=80)
    for q in range(0, 96):
        if q % 2 == 0:
            a, b = Vector(ring[q]), Vector(ring[(q + 1) % 96])
            d, n = (b - a).normalized(), nr[q]
            inn = (Vector((0, 0, 0)) - Vector((a.x * .5, a.y, 0))).normalized()
            inn = (inn - n * inn.dot(n)).normalized()
            slab(k, a + inn * 2.6 + n * .9, d, inn, n, 1.15, 1.7, .9, 'brass')
    p = Vector(ring[0]) + nr[0] * 1.6
    slab(k, p, Vector((1, 0, 0)), Vector((0, 1, 0)), nr[0], 4.5, 3, 1.6, 'brass', .6)
    k.wire([tuple(p + Vector(q)) for q in ((3, 0, 1.5), (9, 1.5, 1.4), (17, 4, -.6), (25, 5, -3))], 1.1, 'orange', w=2., n=6)

    pocket(k, hit)
    k.part('Gear')
    gear(k, P[:, 2].max())
    k.part('Glow')
    p, n = hit(STRAPS[1] + 25, -1.0, 3.4)
    d = Vector((1, .0, -.10)).normalized()
    a, b = p - d * 12, p + d * 12
    k.wire([tuple(a), tuple(a.lerp(b, .5)), tuple(b)], 2.5, 'glowo', n=10)
    k.part('Body')
    for e, s in ((a, -1), (b, 1)):
        k.wire([tuple(e - d * s * 1.5), tuple(e + d * s * 4)], 3.1, 'poly', n=10)
    q = p - n * 1.2
    ring = [p + (n * math.cos(t) + d.cross(n) * math.sin(t)) * 3.6 for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    k.wire([tuple(r) for r in ring], .8, 'poly', w=2.2, n=6, close=True)
    k.at = dict(light=(1, .55, .2))
    weave()
    k.top_ = float(P[:, 2].max())
    return k


def slab(k, p, d, e, n, a, b, c, mat, bevel=0.):
    """box with its own axes: half sizes a, b along d, e; thickness c along n"""
    v = [p + d * (a * i) + e * (b * j) + n * (c * m) for m in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return k.put(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, bevel=bevel, seg=1)


def buckle(k, p, n):
    x = Vector((1, 0, 0))
    e = n.cross(x).normalized()
    for s in (-1, 1):
        slab(k, p + e * s * 6, x, e, n, 8.2, 1.3, 2.4, 'steel', .6)
        slab(k, p + x * s * 7, x, e, n, 1.3, 7, 2.4, 'steel', .6)
    slab(k, p + n * .6, x, e, n, 7, 1.1, 2.6, 'steel', .5)
    slab(k, p - e * 11 * (1 if e.z > 0 else -1), x, e, n, 4.4, 8, 1., 'webbing', .3)


def stitch(k, p, n):
    x = Vector((1, 0, 0))
    e = n.cross(x).normalized()
    slab(k, p, x, e, n, 6, 6, 1.1, 'leather', .4)
    for s in (-1, 1):
        for t in (-1, 1):
            slab(k, p + x * 3.8 * s + e * 3.8 * t, x, e, n, 1.1, 1.1, 1.8, 'brass', .3)


def pocket(k, hit):
    """flat pocket on the front between the straps, with a flap"""
    def sheet(x0, x1, a0, a1, lift, edge, mat, nx=14, na=9):
        v, f = [], []
        for i in range(nx + 1):
            for j in range(na + 1):
                u, w = i / nx, j / na
                x, a = x0 + (x1 - x0) * u, a0 + (a1 - a0) * w
                full = min(1, 5 * min(u, 1 - u, w, 1 - w)) ** .5
                p, n = hit(x, a, edge + lift * full)
                v.append(p)
        v = np.array([tuple(p) for p in v]).reshape(nx + 1, na + 1, 3)
        for _ in range(2):
            v[1:-1, 1:-1] = (v[1:-1, 1:-1] * 2 + v[:-2, 1:-1] + v[2:, 1:-1] + v[1:-1, :-2] + v[1:-1, 2:]) / 6
        v = v.reshape(-1, 3)
        f = [(i * (na + 1) + j, i * (na + 1) + j + 1, (i + 1) * (na + 1) + j + 1, (i + 1) * (na + 1) + j) for i in range(nx) for j in range(na)]
        o = k.put(v, f, mat, smooth=180)
        m = o.modifiers.new('s', 'SOLIDIFY')
        m.thickness, m.offset = 2.2, 0
        m = o.modifiers.new('b', 'BEVEL')
        m.width, m.segments, m.limit_method, m.angle_limit = .7, 1, 'ANGLE', R(50)
        kit.bake_modifiers(o)
    sheet(-36, 36, -1.50, -2.20, 5.5, .6, 'canvas')
    sheet(-38, 38, -1.40, -1.74, 6.5, 2.2, 'canvas', 14, 5)
    for x in (-20, 20):
        p, n = hit(x, -1.72, 9.2)
        e = n.cross(Vector((1, 0, 0))).normalized()
        slab(k, p, Vector((1, 0, 0)), e, n, 3.4, 9, 1.1, 'leather', .4)
        slab(k, p - e * 4 * (1 if e.z > 0 else -1) + n, Vector((1, 0, 0)), e, n, 2.2, 2.2, 1.2, 'brass', .4)


def turned(k, objs, deg, axis, at):
    for o in objs:
        k.spin(o, deg, axis, at)


def gear(k, top):
    z = top - 15
    n = len(k.parts.get('Gear', []))

    def group():
        nonlocal n
        g = k.parts['Gear'][n:]
        n = len(k.parts['Gear'])
        return g
    k.box(-54, 54, z - 14, z - 6, 52, 'lining', bevel=0), group()
    # ammunition tin
    k.box(-4, 32, z - 14, z + 14, 20, 'army', y=6, r=2, bevel=1.6)
    k.box(-5, 33, z + 12, z + 17, 21.5, 'army', y=6, r=1.5, bevel=1.2)
    k.box(4, 24, z + 17, z + 18, 5, 'yellow', y=6, bevel=.3)
    k.wire([(6, 6, z + 17), (7, 6, z + 22), (21, 6, z + 22), (22, 6, z + 17)], 1.2, 'steel', n=8)
    g = group()
    turned(k, g, 14, 'Z', (14, 6, z)), turned(k, g, -11, 'Y', (14, 6, z))
    # bandage rolls
    for x, y, r, t in ((-14, -9, 9, 35), (-2, -15, 7.5, -60)):
        k.turn([(-9, r - 1), (-8, r), (8, r), (9, r - 1)], 'linen', at=0, axis='x', n=18)
        k.turn([(-9.6, 2.6), (9.6, 2.6)], 'dark', axis='x', n=10)
        k.box(-2.2, 2.2, -r - .5, r + .5, 2 * r * .5, 'crossg', bevel=.3)
        for o in group():
            k.spin(o, t, 'Z'), k.move(o, x, y, z + 9)
    # rifle stock leaning out to the left
    k.loft([(-40, 0, 0, 10.5, 4.6, 3), (-37, 0, 0, 11.5, 5.2, 3), (-12, 2, 0, 9, 4.8, 3), (10, 5, 0, 5.5, 4, 2.6), (24, 3, 0, 5, 3.8, 2.6)], 'wood', n=18)
    k.box(-42.5, -39, -10.5, 10.5, 10, 'poly', r=2, bevel=1)
    k.box(20, 60, -2, 9, 8, 'park', r=1.5, bevel=1)
    for o in group():
        k.spin(o, 27, 'Y'), k.spin(o, 14, 'Z'), k.move(o, -35, 8, z + 11)
    # banknotes
    for i, (x, y, t) in enumerate(((39, 12, 24), (37, 13, 10), (41, 11, 38))):
        k.box(-11, 11, 0, 5, 12, 'notes', r=.8, bevel=.6)
        k.box(-3, 3, -.3, 5.4, 12.5, 'white', bevel=.3)
        for o in group():
            k.spin(o, t, 'Z'), k.spin(o, 7, 'X'), k.move(o, x, y, z - 2 + i * 5.3)
    # mask filter, bottle, magazine
    k.turn([(0, 9), (1, 10.5), (12, 10.5), (13, 9), (13.5, 5), (18, 5), (18.5, 4)], 'olive', axis='z', n=22)
    k.turn([(4, 10.9), (8, 10.9)], 'yellow', axis='z', n=22)
    for o in group():
        k.spin(o, 34, 'X'), k.spin(o, -16, 'Y'), k.move(o, 40, -7, z - 1)
    k.turn([(0, 6), (1, 6.6), (18, 6.6), (22, 3.6), (26, 3.6)], 'orange', axis='z', n=16)
    k.turn([(25, 4.3), (31, 4.3), (32, 3.6)], 'white', axis='z', n=14)
    for o in group():
        k.spin(o, 20, 'X'), k.spin(o, 12, 'Y'), k.move(o, 17, -13, z - 7)
    k.side([(0, 0, 1), (9, 0, 1), (13, 24, 1), (4, 26, 1)], 6, 'park', bevel=.8)
    k.turn([(0, 1.5), (7, 1.5), (9, .6)], 'brass', y=0, z=0, axis='x', n=10)
    g = group()
    k.move(g[1], 4, 0, 27)
    for o in g:
        k.spin(o, 20, 'Y'), k.spin(o, 25, 'Z'), k.move(o, -28, -12, z - 8)


ALL = dict(DropBag=drop_bag)
SHEETS = dict(DropBag=ALL)
