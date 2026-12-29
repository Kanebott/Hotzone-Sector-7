"""The two traders of the post, in millimetres. MAGPIE buys loot, ANVIL sells gear. Both look to -y.
python traders.py <out.jpg> magpie|anvil|both [w] [h] [samples] [view]"""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
import soft
from soft import Cloth, V, ball, chain, cone, folds, frame, hand, loft, ring, slab
import kit
import bench                                                    # noqa: more materials
from sculpt import noise
from kit import Kit

kit.KINDS.update(
    coat=((.105, .088, .056), (.155, .128, .078), 0, .93, (.17, .145, .10), 0, .9, .5, 'cloth'),
    coat2=((.052, .072, .076), (.080, .102, .100), 0, .93, (.13, .14, .13), 0, .9, .5, 'cloth'),
    hood=((.052, .052, .046), (.080, .076, .062), 0, .95, (.10, .095, .08), 0, .9, .5, 'cloth'),
    rag=((.36, .085, .028), (.23, .050, .020), 0, .92, (.30, .12, .06), 0, .9, .5, 'cloth'),
    patchA=((.110, .165, .170), (.080, .120, .128), 0, .93, (.18, .2, .2), 0, .9, .5, 'cloth'),
    patchB=((.200, .150, .080), (.150, .105, .052), 0, .93, (.28, .22, .14), 0, .9, .5, 'cloth'),
    sand=((.29, .215, .125), (.205, .150, .085), 0, .93, (.30, .24, .16), 0, .9, .4, 'cloth'),
    check=((.30, .27, .21), (.19, .165, .125), 0, .93, (.25, .23, .19), 0, .9, .4, 'cloth'),
    pants=((.050, .050, .044), (.070, .068, .058), 0, .93, (.12, .115, .10), 0, .9, .5, 'cloth'),
    skin=((.300, .150, .092), (.235, .105, .064), 0, .52, (.36, .19, .12), 0, .5, .2, 'leather'),
    beard=((.22, .17, .125), (.12, .085, .060), 0, .85, (.2, .19, .18), 0, .85, .4, 'cloth'),
    thread=((.42, .35, .22), (.34, .28, .17), 0, .9, (.4, .35, .25), 0, .9, 0, 'none'),
    gold=((.72, .44, .10), (.55, .32, .07), 1, .26, (.9, .65, .25), 1, .18, .5, 'steel'),
    rubber=((.018, .018, .017), (.028, .028, .026), 0, .60, (.07, .07, .065), 0, .5, .6, 'grain'),
    tyre=((.016, .016, .016), (.026, .025, .024), 0, .82, (.08, .075, .07), 0, .8, .9, 'grain'),
    plume=((.014, .017, .026), (.026, .036, .056), 0, .38, (.05, .06, .08), 0, .4, .2, 'grain'),
    plumeW=((.62, .60, .55), (.50, .48, .43), 0, .6, (.6, .6, .6), 0, .6, .1, 'grain'),
    enamel=((.60, .58, .52), (.50, .47, .40), 0, .34, (.08, .06, .05), 0, .6, 1.2, 'paint'),
    teal=((.030, .120, .125), (.022, .088, .095), 0, .48, (.32, .30, .27), 1, .4, 1.4, 'paint'),
    amberglass=((.55, .20, .03), (.45, .15, .02), 0, .05, (.5, .2, .05), 0, .1, 0, 'none'),
)


def glow(name, col, power):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Base Color'].default_value = (*col, 1)
        b.inputs['Emission Color'].default_value = (*col, 1)
        b.inputs['Emission Strength'].default_value = power
        b.inputs['Roughness'].default_value = .1
    return m


def rows(k, f):
    """run f() and give back what it added to the kit"""
    L = k.parts.setdefault(k.now, [])
    n = len(L)
    f()
    return L[n:]


def place(objs, M):
    for o in objs:
        o.data.transform(M)


def T(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


def Rm(deg, ax):
    return Matrix.Rotation(math.radians(deg), 4, ax)


def look(d, up=(0, 0, 1)):
    """turns +z into d"""
    return Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()


def strap(k, pts, w, t, mat='leather'):
    k.wire(pts, t, mat, w=w, n=8)


def buckle(k, at, d, w=26, h=34, mat='steel'):
    def f():
        P = [(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)]
        k.wire([(x, y, z) for x, y, z in P], 4, mat, close=True, n=8), k.wire([(0, -h, 0), (0, h, 3)], 3, mat, n=6)
    place(rows(k, f), T(*at) @ look(d))


def disc(k, at, d, r, t, mat, n=24, prof=None):
    """round thing whose axis is d"""
    place(rows(k, lambda: k.turn(prof or [(0, r * .96), (t * .2, r), (t * .8, r), (t, r * .94)], mat, axis='z', n=n)), T(*at) @ look(d))


def pocket_watch(k, at, d, r=24, mat='gold'):
    def f():
        k.turn([(-6, r * .7), (-4, r * .94), (0, r), (4, r * .97), (5, r * .86)], mat, axis='z', n=28)
        k.turn([(4.4, r * .84), (5.2, r * .84)], 'white', axis='z', n=28)
        for a, l in ((35, .55), (-60, .72)):
            q = math.radians(a)
            k.wire([(0, 0, 5.8), (r * l * math.sin(q), r * l * math.cos(q), 5.8)], .9, 'dark', n=5)
        for i in range(12):
            q = i * math.pi / 6
            k.wire([(r * .68 * math.sin(q), r * .68 * math.cos(q), 5.5), (r * .79 * math.sin(q), r * .79 * math.cos(q), 5.5)], .8, 'dark', n=4)
        k.wire([(0, r - 1, 0), (0, r + 7, 0)], 3.4, mat, n=8)
        k.wire([(7 * math.cos(t), r + 12 + 7 * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 13)[:-1]], 1.3, mat, close=True, n=6)
    place(rows(k, f), T(*at) @ look(d))


def links(k, pts, mat='gold', step=9, r=1.5):
    """chain along points"""
    P = np.array(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.arange(0, s[-1], step)
    C = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1)
    for i in range(len(C) - 1):
        d = C[i + 1] - C[i]
        m, u = (C[i] + C[i + 1]) / 2, d / np.linalg.norm(d)
        v = np.cross(u, (0, 1, 0) if i % 2 else (1, 0, .3))
        v /= np.linalg.norm(v)
        k.wire([m + u * step * .72 * math.cos(a) + v * step * .36 * math.sin(a) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], r, mat, close=True, n=5)


def sag(a, b, drop, n=9):
    a, b = V(*a), V(*b)
    return [tuple(a + (b - a) * t - V(0, 0, drop * 4 * t * (1 - t))) for t in np.linspace(0, 1, n)]


def feather(k, at, d, up, L=150, w=17, white=False):
    """one long feather along d; up = the way its face looks"""
    d, up = V(*d) / np.linalg.norm(d), V(*up)
    s = np.cross(d, up)
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    C = [V(*at) + d * L * t - V(0, 0, L * .22 * t * t) for t in np.linspace(0, 1, 9)]
    W = [w * q for q in (.12, .55, .85, 1., 1., .92, .75, .48, .05)]
    v, f = [], []
    for c, q in zip(C, W):
        v += [c - s * q - u * q * .25, c + u * 1.2, c + s * q - u * q * .25, c - u * 1.4]
    for i in range(8):
        for j in range(4):
            f.append((i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j))
    f += [(3, 2, 1, 0), (32, 33, 34, 35)]
    k.put(v, f, 'plumeW' if white else 'plume', smooth=60)
    k.wire([tuple(c + u * 1.6) for c in C[:8]], 1.3, 'plumeW' if not white else 'plume', n=5)


def boots(name, x, y, mat='leather', turn=8, k=1.):
    out = []
    for s in (-1, 1):
        c = Cloth(folds(2.5, (1, 1, 2.2), .016, 1.))
        c.add(cone((s * x, y + 18, 60), (s * (x - 4), y + 14, 300), 58 * k, 66 * k), cone((s * x, y + 20, 48), (s * (x + turn), y - 120, 40), 50 * k, 44 * k), ball((s * (x + turn), y - 135, 40), (52 * k, 62 * k, 42)), k=26)
        c.keep(slab((s * x, y - 30, 170), (160, 260, 148), 2))
        out.append(c.mesh(name + 'Boot%d' % s, mat, 6))
        sole = Cloth().add(cone((s * x, y + 26, 12), (s * (x + turn), y - 135, 12), 60 * k, 62 * k), k=5).keep(slab((s * x, y - 50, 12), (200, 300, 13), 3))
        out.append(sole.mesh(name + 'Sole%d' % s, 'tyre', 6))
    return out


# ------------------------------------------------------------------ MAGPIE
def magpie():
    """thin, hooded, beaked mask made of tin, coat full of patches and other people's watches, a mountain of junk on the back"""
    k, out = Kit('Magpie'), []
    A = lambda c, n, m, h=6., **q: out.append(c.mesh('Magpie' + n, m, h, **q))
    shR, elR, wrR = V(-196, 34, 1345), V(-300, -70, 1120), V(-170, -262, 1262)      # viewer's left: lifts the watch to the loupe
    shL, elL, wrL = V(196, 30, 1345), V(322, -50, 1080), V(270, -296, 962)         # viewer's right: rests on the counter
    legs = Cloth(folds(9, (1, 1, .9), .013, 2.5, 5))
    for s in (-1, 1):
        legs.add(chain([(s * 88, 40, 860), (s * 104, 10, 520), (s * 108, 36, 240)], [104, 78, 74]), k=30)
    A(legs, 'Legs', 'pants', 8)
    out += boots('Magpie', 108, 30)
    # coat
    F = folds(9., (1, 1, .22), .0115, 2.4, 2., [(elR, 90, 8), (elL, 90, 8), ((0, 0, 960), 190, 6)])
    body = [(330, 0, 40, 300, 236), (520, 0, 36, 268, 208), (760, 0, 30, 226, 172), (930, 0, 24, 190, 146), (1010, 0, 22, 182, 140), (1180, 0, 26, 204, 150), (1330, 0, 34, 205, 138), (1420, 0, 30, 132, 104), (1450, 0, 26, 104, 90)]
    coat = Cloth(F).add(loft(body), k=10)
    arms = [chain([shR, elR, wrR + (wrR - elR) * .02], [86, 74, 60]), chain([shL, elL, wrL], [86, 74, 60])]
    coat.add(*arms, k=34)
    inner = loft([(z - 6 if i == 0 else z, x, y, a - 14, b - 14) for i, (z, x, y, a, b) in enumerate(body[:4])] + [(985, 0, 23, 40, 40)])
    solid = Cloth(F)
    solid.L = list(coat.L)
    gap = Cloth().add(loft([(300, 0, -190, 118, 190), (700, 0, -160, 62, 160), (930, 0, -120, 14, 90)]), k=2).shape()
    coat.cut(inner, k=4).cut(gap, k=6)
    for w, d in ((wrR, wrR - elR), (wrL, wrL - elL)):                                  # sleeves are hollow at the wrist
        u = d / np.linalg.norm(d)
        coat.cut(cone(w - u * 30, w + u * 90, 47, 47), k=5)
        coat.cut(slab(w + u * 100, (100, 100, 100), 2, np.degrees([0, 0, 0])), k=4) if False else None
    A(coat, 'Coat', 'coat', 6)
    A(Cloth(folds(5, (1, 1, .4), .012)).add(loft([(560, 0, 26, 180, 130), (930, 0, 22, 176, 128), (1000, 0, 20, 170, 126)]), k=8), 'Under', 'coat2', 8)

    def on(name, mat, box, up=5., thick=16, h=4.5, src=solid, fold=F):                 # sewn on: follows the coat and its folds
        c = Cloth(fold).add(src.shell(thick, up), k=1).keep(box, 4)
        A(c, name, mat, h, smooth=1)
    on('PatchA', 'patchA', slab((-120, -150, 760), (62, 130, 74), 8, (0, 14, 0)))
    on('PatchB', 'patchB', slab((150, -150, 600), (70, 150, 60), 8, (0, -9, 0)))
    on('PatchC', 'rag', slab((168, -130, 850), (40, 120, 46), 8, (0, 20, 0)))
    on('PatchD', 'patchB', slab((-250, -10, 1225), (90, 90, 46), 8, (0, 40, 0)))
    on('PatchE', 'patchA', slab((290, -30, 1170), (90, 90, 40), 8, (0, -30, 0)))
    on('PatchF', 'coat2', slab((-190, -110, 520), (70, 140, 50), 8, (0, -12, 0)))
    on('Hem', 'coat2', slab((0, 40, 352), (400, 400, 17), 4), 4)
    on('Belt', 'leather', slab((0, 0, 968), (400, 400, 25), 4), 9, 20)
    on('Belt2', 'leather', slab((10, 0, 900), (400, 400, 18), 4, (0, 9, 0)), 11, 20)
    on('Sash', 'leather', slab((0, -190, 1190), (330, 160, 24), 4, (0, 47, 0)), 8, 18)
    for q in ((-105, -152, 1150), (105, -152, 1130)):
        on('Pocket%d' % q[0], 'coat2', slab(q, (56, 90, 60), 10, (0, 0, 0)), 9, 22), on('Flap%d' % q[0], 'coat', slab((q[0], q[1], q[2] + 48), (60, 90, 20), 8), 14, 18)
    buckle(k, (6, -146, 968), (0, -1, 0), 30, 24, 'brass'), buckle(k, (-40, -160, 906), (0, -1, .1), 24, 20)
    # scarf and hood
    sc = Cloth(folds(8, (.6, .6, 1.4), .020, 2.5, 8))
    sc.add(ring((0, -2, 1416), 128, 46, (12, 0, 0), .95), ring((4, -10, 1462), 116, 42, (17, 7, 0), .98), chain([(-70, -92, 1420), (-96, -150, 1330), (-88, -168, 1210), (-104, -168, 1110)], [36, 34, 38, 40]), k=20)
    A(sc, 'Scarf', 'rag', 5)
    hd = V(0, -22, 1590)
    hood = Cloth(folds(6, (1, .8, .5), .013, 2., 14))
    hood.add(ball(hd + (0, 14, 6), (124, 142, 146)), ball(hd + (0, 96, 40), (78, 88, 84), (-30, 0, 0)), cone(hd + (0, 24, -90), hd + (0, 30, -140), 118, 122), k=40)
    hood.cut(ball(hd + (0, -8, -4), (103, 128, 124)), ball(hd + (0, -140, -14), (84, 110, 112)), cone(hd + (0, 10, -110), hd + (0, 10, -260), 104, 110), k=12)
    A(hood, 'Hood', 'hood', 5)
    lip = Cloth(hood.folds).add(ring(hd + (0, -92, -8), 99, 13, (84, 0, 0), 1.), k=8)
    A(lip, 'HoodEdge', 'leather', 4)
    # mask: rubber face, tin beak
    A(Cloth().add(ball(hd + (0, -30, -8), (88, 100, 108)), ball(hd + (0, -80, -46), (56, 56, 50)), k=30), 'Face', 'rubber', 4.5)
    bk = [hd + V(0, -104, -34), hd + V(0, -170, -44), hd + V(0, -240, -72), hd + V(0, -300, -118)]
    beak = Cloth().add(chain([tuple(p) for p in bk], [56, 42, 24, 5]), k=16)
    out.append(beak.mesh('MagpieBeak', 'park', 3.5))
    for t, r in ((.08, 57), (.36, 48.5), (.62, 37)):                                    # seams of the tin
        q = t * 3
        i = min(int(q), 2)
        c = bk[i] + (bk[i + 1] - bk[i]) * (q - i)
        d = bk[i + 1] - bk[i]
        disc(k, c, d, r, 7, 'copper' if t > .1 else 'dark', 30, [(-3, r - 4), (-3, r), (3, r - .6), (3, r - 5)])
    for j in range(9):
        a = math.radians(-160 + 40 * j)
        for t, r in ((.17, 53), (.47, 43)):
            q = t * 3
            i = min(int(q), 2)
            c, d = bk[i] + (bk[i + 1] - bk[i]) * (q - i), bk[i + 1] - bk[i]
            u = V(math.cos(a), 0, math.sin(a)) * r
            disc(k, c + u, u, 3.4, 3.4, 'steel', 8)
    for s in (-1, 1):                                                                   # breathing holes
        for j in range(4):
            c = bk[0] + (bk[1] - bk[0]) * (.55 + .16 * j) + V(s * (43 - 4 * j), 0, -9)
            disc(k, c, (s, -.25, -.1), 4.2, 3.5, 'dark', 10)
        with_ = hd + V(s * 74, -88, -52)
        disc(k, with_, (s * .8, -.55, -.12), 33, 34, 'olive', 28, [(0, 27), (4, 33), (26, 33), (30, 30), (30, 24), (26, 22)])
        for r in (8, 16):
            disc(k, with_ + V(s * .8, -.55, -.12) * 27, (s * .8, -.55, -.12), r, 2.4, 'steel', 20)
    eye = [hd + V(-41, -118, 22), hd + V(41, -118, 22)]
    n0, n1 = V(-.24, -1, .02), V(.24, -1, .02)
    disc(k, eye[1], n1, 35, 16, 'brass', 32, [(-10, 34), (0, 38), (8, 38), (13, 33), (13, 28), (6, 27), (-10, 34)])
    L = [(0, 40, 14), (13, 34, 18), (30, 28, 18), (47, 22, 12)]                          # the loupe: rings that slide into each other
    for z, r, h in L:
        disc(k, eye[0] + n0 / np.linalg.norm(n0) * z, n0, r, h, 'brass', 32, [(-6, r - 3), (-4, r), (h - 3, r), (h, r - 2), (h, r - 7), (h - 5, r - 8), (-6, r - 3)])
    k.wire([eye[0] + V(-34, -26, 14), eye[0] + V(-62, -34, 40), eye[0] + V(-66, -60, 58)], 2.6, 'steel', n=8)
    disc(k, eye[0] + V(-66, -64, 62), (.2, -1, .1), 21, 5, 'brass', 26, [(-2, 21), (2, 21), (2, 17), (-2, 17), (-2, 21)])
    for c, d, r, h in ((eye[1], n1, 28, 8), (eye[0], n0, 17, 52)):
        o = rows(k, lambda: k.turn([(0, r), (2, r * .92), (4, r * .6), (5, r * .1)], 'lens', axis='z', n=28))
        place(o, T(*(c + d / np.linalg.norm(d) * h)) @ look(d))
        for q in o:
            q.data.materials[0] = glow('EyeGlow', (1., .34, .02), .55)
    # hands
    R_, P_ = (V(.62, -.52, .58), V(.35, -.55, -.75))
    A(Cloth(folds(1.2, (1, 1, 1), .05, .6)).add(*hand(wrR, (.55, -.45, .72), (.55, .75, .05), (.62, .72, .85, .95), .75, -1, .98), k=7), 'HandR', 'glove', 3)
    A(Cloth(folds(1.2, (1, 1, 1), .05, .6)).add(*hand(wrL + V(-4, -8, -4), (-.28, -.94, -.16), (0, .10, -1), (.10, .06, .10, .16), .1, 1, .98, spread=.22), k=7), 'HandL', 'glove', 3)
    for w, e in ((wrR, elR), (wrL, elL)):
        u = (w - e) / np.linalg.norm(w - e)
        A(Cloth(folds(3, (1, 1, 1), .03, 1.5, 3)).add(cone(w - u * 22, w + u * 6, 60, 60), k=8).cut(cone(w - u * 80, w + u * 80, 40, 40), k=4), 'Cuff%d' % w[0], 'hood', 4)
    # the watch under the loupe
    W = wrR + V(60, -92, 92)
    pocket_watch(k, W, (-.05, .55, .35), 34)
    links(k, sag(W + V(0, 4, 40), wrR + V(-6, -60, -60), 26) + sag(wrR + V(-6, -60, -60), wrR + V(30, -40, -170), 0, 4), step=10, r=1.6)
    # loot worn on the coat
    links(k, sag((-150, -150, 1232), (60, -172, 1210), 70), step=11, r=1.7), links(k, sag((-140, -160, 1090), (20, -165, 975), 36), step=11, r=1.7)
    for x, z, r, m in ((-150, 1010, 21, 'steel'), (-58, 1122, 23, 'gold'), (44, 1150, 19, 'steel'), (150, 1012, 22, 'brass'), (92, 1000, 18, 'steel')):
        pocket_watch(k, (x, -182 + abs(x) * .14, z), (x * .002, -1, .05), r, m)
    for i in range(5):                                                                  # dog tags
        a = (-6 + i * 13, -186 - i * 2, 1052 - (i % 3) * 13)
        o = rows(k, lambda: k.side([(-11, -20, 9), (11, -20, 9), (11, 20, 9), (-11, 20, 9)], 2, 'steel', bevel=.5))
        place(o, T(*a) @ Rm(-20 + 11 * i, 'Y') @ Rm(10 * (i % 2), 'X')), k.wire([a, (10 + i * 4, -170, 1120)], 1, 'steel', n=5)
    for i, (x, z) in enumerate(((-205, 800), (-190, 820), (212, 790))):                   # keys, spoon
        k.wire([(x, -120, z + 120), (x - 4, -168, z)], 1.6, 'steel', n=5), k.wire([(x - 4, -168, z), (x - 6, -174, z - 70)], 4, 'brass' if i else 'steel', n=8)
        k.wire([(x - 4 + 13 * math.cos(t), -168, z + 13 * math.sin(t)) for t in np.linspace(0, 6.28, 12)[:-1]], 3, 'brass' if i else 'steel', close=True, n=6)
    # feathers on the shoulder
    g = np.random.default_rng(4)
    for s in (-1, 1):
        for row in range(3):
            for i in range(9):
                t = i / 8
                a = math.radians(-50 + 125 * t)
                d = V(s * math.cos(a) * .9, math.sin(a) * .9, -.62 - .22 * row) + g.normal(0, .06, 3)
                c = V(s * (96 + 40 * math.cos(a)), 6 + 96 * math.sin(a), 1462 - 26 * row)
                feather(k, c, d, (s * .75, -.75, .75), 128 + 30 * row + g.uniform(-12, 14), 25, white=row == 1 and i % 3 != 1)
    pack(k, A)
    k.finish()
    return out + list(k.done.values())


def pack(k, A):
    """frame with everything that was worth carrying"""
    y0 = 190
    for s in (-1, 1):
        k.wire([(s * 165, y0, 780), (s * 168, y0, 1500), (s * 150, y0 + 6, 1660), (s * 110, y0 + 40, 1735)], 11, 'steel', n=12)
    for z in (800, 1080, 1400, 1640):
        k.wire([(-168, y0, z), (168, y0, z)], 9, 'steel', n=10)
    A(Cloth(folds(9, (1, 1, .7), .014, 3, 30)).add(slab((0, y0 + 120, 1130), (188, 118, 300), 80), slab((0, y0 + 235, 1010), (130, 50, 150), 44), k=30), 'Bag', 'cloth', 7)
    A(Cloth(folds(5, (1, 1, 1), .02, 2, 31)).add(slab((0, y0 + 132, 1400), (196, 128, 52), 40), k=20), 'BagLid', 'coat', 7)
    roll = Cloth(folds(4, (.4, 1, 1), .03, 2, 33)).add(cone((-235, y0 + 70, 1520), (235, y0 + 70, 1520), 78, 78), k=10).keep(slab((0, y0 + 70, 1520), (238, 120, 120), 14), 8)
    A(roll, 'Roll', 'check', 6)
    for x in (-140, 140):
        k.wire([(x, y0 + 70 + 82 * math.cos(t), 1520 + 82 * math.sin(t)) for t in np.linspace(0, 6.28, 25)[:-1]], 4, 'leather', w=13, close=True, n=8)
        k.wire([(x, y0 + 250, 1400), (x, y0 + 262, 1300), (x, y0 + 292, 1150)], 4, 'leather', w=12, n=8)
    for s in (-1, 1):                                                                   # shoulder straps
        k.wire([(s * 120, y0 - 6, 1430), (s * 135, 70, 1462), (s * 138, -60, 1420), (s * 142, -124, 1300), (s * 166, -120, 1160), (s * 196, -10, 1040), (s * 180, y0, 980)], 5, 'leather', w=20, n=8, smooth=70)
    # rolled maps, umbrella, pickaxe handle, aerial
    for x, y, z, r, L, m, a in ((-190, 260, 1420, 24, 420, 'sand', -9), (-150, 330, 1420, 19, 380, 'white', -4), (-215, 200, 1420, 17, 350, 'patchB', -14)):
        place(rows(k, lambda: k.turn([(0, r), (L, r), (L, r * .55), (L - 40, r * .5)], m, axis='z', n=20)), T(x, y, z) @ Rm(a, 'Y'))
    place(rows(k, lambda: (k.turn([(-300, 5), (0, 34), (260, 26), (330, 7), (400, 4)], 'rag', axis='z', n=9, smooth=20), k.wire([(0, 0, 390), (0, 0, 470), (0, -20, 500), (0, -44, 494), (0, -50, 470)], 8, 'walnut', n=10))), T(205, 250, 1420) @ Rm(12, 'Y'))
    k.wire([(120, 300, 1400), (190, 330, 1900), (240, 350, 2130)], 2.4, 'steel', n=6), disc(k, (240, 350, 2130), (0, 0, 1), 6, 9, 'red', 10)
    # frying pan, pot, clock, lantern
    place(rows(k, lambda: (k.turn([(0, 96), (4, 104), (26, 120), (30, 120), (30, 116), (8, 100), (6, 10)], 'dark', axis='z', n=36), k.wire([(0, 112, 26), (0, 180, 36), (0, 300, 40)], 7, 'dark', w=13, n=8))), T(272, 300, 1080) @ Rm(90, 'Y') @ Rm(6, 'Z'))
    place(rows(k, lambda: (k.turn([(0, 62), (3, 68), (92, 70), (95, 73), (95, 68), (8, 62)], 'enamel', axis='z', n=32), k.wire([(66, 0, 84), (100, 0, 78), (100, 0, 38), (66, 0, 32)], 5, 'enamel', n=8))), T(-262, 330, 1130) @ Rm(-80, 'Y') @ Rm(20, 'Z'))
    place(rows(k, lambda: (k.turn([(-30, 60), (-26, 68), (24, 70), (30, 66), (30, 60), (24, 58)], 'red', axis='z', n=32), k.turn([(22, 60), (25, 60)], 'white', axis='z', n=32), k.wire([(0, 0, 27), (0, 40, 27)], 2.6, 'dark', n=5), k.wire([(0, 0, 27), (27, -10, 27)], 2.6, 'dark', n=5),
                           [k.turn([(0, 26), (14, 24), (22, 8)], 'brass', axis='z', n=18, at=s * 36, y=66) for s in (-1, 1)])), T(-250, 150, 1330) @ Rm(-100, 'Z') @ Rm(90, 'X') @ Rm(10, 'Z'))
    lantern(k, (262, 90, 1330))


def lantern(k, at, s=1.):
    """oil lantern hanging from its handle, at = the hook"""
    def f():
        k.turn([(-232, 50), (-228, 56), (-190, 56), (-180, 40)], 'teal', axis='z', n=28), k.turn([(-66, 40), (-56, 46), (-40, 34), (-26, 20), (-18, 22), (-10, 10)], 'teal', axis='z', n=28)
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            k.wire([(44 * math.cos(a), 44 * math.sin(a), -184), (50 * math.cos(a), 50 * math.sin(a), -124), (38 * math.cos(a), 38 * math.sin(a), -62)], 3, 'steel', n=7)
        k.wire([(-46, 0, -60), (-52, 0, -20), (0, 0, 4), (52, 0, -20), (46, 0, -60)], 2.6, 'steel', n=7)
        o = k.turn([(-180, 26), (-150, 38), (-110, 36), (-66, 22)], 'lens', axis='z', n=24)
        o.data.materials[0] = glow('Flame', (1., .50, .14), 7.)
    place(rows(k, f), T(*at) @ Matrix.Scale(s, 4))


# ------------------------------------------------------------------ ANVIL
def anvil():
    """wide, armoured, welded face plate pushed up over goggles, tyre-tread shoulder, leather apron"""
    k, out = Kit('Anvil'), []
    A = lambda c, n, m, h=6., **q: out.append(c.mesh('Anvil' + n, m, h, **q))
    shR, elR, wrR = V(-262, 20, 1500), V(-408, -20, 1205), V(-300, -262, 1000)          # viewer's left: fist on the counter
    shL, elL, wrL = V(262, 20, 1500), V(392, -66, 1262), V(300, -236, 1405)             # viewer's right: rifle on the shoulder
    legs = Cloth(folds(9, (1, 1, .8), .012, 2.5, 5))
    for s in (-1, 1):
        legs.add(chain([(s * 104, 20, 930), (s * 128, 0, 540), (s * 134, 26, 260)], [128, 96, 86]), k=30)
    legs.add(loft([(860, 0, 14, 212, 150), (1010, 0, 10, 214, 150)]), k=30)
    A(legs, 'Legs', 'pants', 8)
    out += boots('Anvil', 134, 20, 'dark', 12, 1.12)
    for s in (-1, 1):
        A(Cloth().add(ball((s * 128, -82, 560), (70, 40, 88)), k=5).keep(slab((s * 128, -120, 560), (90, 70, 96), 20), 10), 'Knee%d' % s, 'tyre', 6)
    F = folds(8., (1, 1, .5), .012, 2.4, 6., [(elR, 100, 9), (elL, 100, 9)])
    j = Cloth(F).add(loft([(930, 0, 12, 214, 158), (1060, 0, 8, 222, 168), (1240, 0, 10, 244, 170), (1420, 0, 14, 258, 160), (1530, 0, 18, 200, 130), (1590, 0, 16, 118, 104)], 2.3), k=10)
    j.add(chain([shR, elR, wrR], [112, 94, 66]), chain([shL, elL, wrL], [112, 94, 66]), k=40)
    solid = Cloth(F)
    solid.L = list(j.L)
    A(j, 'Jacket', 'sand', 6)

    def on(name, mat, box, up=6., thick=18, h=4.5, fold=F):
        A(Cloth(fold).add(solid.shell(thick, up), k=1).keep(box, 4), name, mat, h, smooth=1)
    on('SleeveR', 'patchA', slab(elR + V(10, -40, -10), (110, 120, 46), 10, (0, 25, 0)), 6), on('Hem', 'strap', slab((0, 0, 946), (400, 300, 22), 5), 7)
    # plate vest
    torso = Cloth().add(loft([(1050, 0, 6, 232, 178), (1240, 0, 8, 254, 184), (1420, 0, 12, 262, 176), (1500, 0, 16, 240, 160)], 2.6), k=10)
    v = Cloth(folds(2, (1, 1, 1), .02, 1)).add(torso.shell(34, 14), k=1).keep(slab((0, 0, 1280), (230, 260, 212), 24), 14)
    v.cut(cone((0, -300, 1500), (0, 300, 1500), 92, 92), k=16)
    A(v, 'Vest', 'olive2' if 'olive2' in kit.KINDS else 'cloth', 5)
    for s in (-1, 1):
        A(Cloth(folds(2, (1, 1, 1), .02, 1)).add(chain([(s * 150, -178, 1440), (s * 150, -120, 1560), (s * 146, 20, 1600), (s * 150, 150, 1560), (s * 150, 186, 1450)], 30), k=20).keep(slab((s * 150, 0, 1520), (46, 260, 130), 14), 10), 'VestStrap%d' % s, 'cloth', 5)
    k.front([(-128, 1240, 34), (128, 1240, 34), (150, 1400, 40), (96, 1472, 30), (-96, 1472, 30), (-150, 1400, 40)], 0, 16, 'gun', bevel=5)            # the plate he welded himself
    pl = k.parts['Body'][-1]
    place([pl], T(0, -196, 0) @ Rm(-90, 'Z') @ T(0, 0, 0))
    for x, z in ((-118, 1262), (118, 1262), (-128, 1390), (128, 1390), (-84, 1452), (84, 1452)):
        disc(k, (x, -210, z), (0, -1, 0), 10, 8, 'steel', 12)
    k.wire([(-120, -214, 1300), (-40, -217, 1322), (30, -215, 1306), (124, -213, 1332)], 4.5, 'park', n=8)
    for i, x in enumerate((-156, -52, 52, 156)):                                        # magazine pouches
        o = rows(k, lambda: (k.box(-42, 42, 0, 128, 56, 'cloth', r=10, bevel=8), k.box(-45, 45, 84, 136, 64, 'olive' if False else 'cloth', r=10, bevel=8), k.box(-9, 9, 66, 104, 70, 'strap', r=3, bevel=2)))
        place(o, T(x, -206 + abs(x) * .16, 1072) @ Rm(-x * .10, 'Z') @ Rm(180, 'Z'))
    # leather apron
    ap = Cloth(folds(7, (1, 1, .16), .012, 1.5, 9)).add(loft([(520, 0, -20, 262, 208), (800, 0, -8, 236, 190), (1040, 0, 4, 224, 172)]), k=5)
    ap.cut(loft([(480, 0, -14, 250, 196), (800, 0, -2, 224, 178), (1070, 0, 10, 212, 160)]), k=3).keep(slab((0, -190, 780), (206, 170, 252), 40), 8)
    A(ap, 'Apron', 'leather', 5)
    A(Cloth(F).add(loft([(1016, 0, 10, 236, 184), (1064, 0, 10, 236, 184)]), k=2).cut(loft([(1000, 0, 10, 222, 170), (1080, 0, 10, 222, 170)]), k=2), 'Belt', 'leather', 5)
    buckle(k, (0, -182, 1040), (0, -1, 0), 40, 28, 'brass')
    # tools in the apron, holster
    for x, m, L in ((-96, 'red', 150), (-66, 'red', 120), (92, 'ash', 170)):
        k.wire([(x, -226, 1000 - L * .4), (x + 2, -232, 1000)], 6, 'steel', n=8), k.turn([(1000, 9), (1010, 14), (1000 + L * .5, 14), (1006 + L * .5, 9)], m, at=x + 2, y=-233, axis='z', n=12)
    A(Cloth(folds(4, (1, 1, .3), .02, 1, 3)).add(slab((0, -222, 940), (140, 16, 58), 12), k=4), 'ApronPocket', 'leather', 5)
    # bandolier of big shells
    P = [V(-222, -120, 1478), V(-140, -206, 1392), V(-20, -226, 1290), V(110, -222, 1190), V(224, -150, 1108)]
    k.wire(P, 7, 'leather', w=30, n=8, smooth=70)
    s = np.r_[0, np.cumsum([np.linalg.norm(b - a) for a, b in zip(P, P[1:])])]
    for q in np.arange(24, s[-1] - 10, 29):
        c = V(*[np.interp(q, s, [p[i] for p in P]) for i in range(3)])
        u = V(*[np.interp(q + 8, s, [p[i] for p in P]) for i in range(3)]) - c
        u /= np.linalg.norm(u)
        n = V(c[0] * .0025, -1, 0)
        up = np.cross(u, n) * -1
        up /= np.linalg.norm(up)
        up = up if up[2] > 0 else -up
        disc(k, c - up * 32 + V(0, -14, 0), up, 11, 64, 'red', 14, [(0, 11), (46, 11), (64, 10.6)]), disc(k, c - up * 34 + V(0, -14, 0), up, 12, 18, 'brass', 14)
    # tyre shoulder guard on the viewer's left, strapped
    for i in range(5):
        a = math.radians(-6 + 27 * i)
        c = shR + V(-126 * math.cos(a), 0, 118 * math.sin(a) - 4)
        o = rows(k, lambda: (k.box(-30, 30, -10, 12, 230 - 8 * abs(i - 2), 'tyre', r=5, bevel=4), [k.box(-23 + 23 * q, -11 + 23 * q, 10, 22, 200, 'tyre', r=2, bevel=2) for q in range(3)]))
        place(o, T(*c) @ Rm(-90 + math.degrees(a), 'Y'))
        for y in (-86, 86):
            disc(k, c + V(-math.cos(a), 0, math.sin(a)) * 20 + V(0, y, 0), (-math.cos(a), 0, math.sin(a)), 9, 8, 'steel', 10)
    # head
    hd = V(0, -26, 1716)
    A(Cloth().add(ball(hd, (90, 108, 122)), cone(hd + (0, 20, -80), hd + (0, 34, -180), 78, 90), ball(hd + (0, -92, -18), (20, 34, 26)), ball(hd + (0, -80, 30), (72, 34, 20)), k=22), 'Head', 'skin', 4)
    A(Cloth(lambda P: 7 * noise(P * [.05, .05, .012]) + 4 * noise(P * [.12, .12, .03])).add(ball(hd + (0, -58, -80), (86, 68, 62)), cone(hd + (0, -84, -110), hd + (0, -124, -236), 70, 20), chain([hd + (-10, -128, -44), hd + (-52, -116, -56), hd + (-84, -80, -92)], [17, 18, 9]), chain([hd + (10, -128, -44), hd + (52, -116, -56), hd + (84, -80, -92)], [17, 18, 9]), k=30), 'Beard', 'beard', 4)
    sm = Cloth(folds(8, (.6, .6, 1.4), .022, 2.5, 4)).add(ring((0, 6, 1592), 122, 42, (14, 0, 0), .92), ring((2, 2, 1632), 108, 34, (17, -6, 0), .95), chain([(60, -110, 1580), (76, -186, 1500), (66, -208, 1420)], [40, 38, 24]), k=20)
    A(sm, 'Shemagh', 'check', 5)
    cap = Cloth(folds(3, (1, 1, 1), .02, 1.5, 12)).add(ball(hd + (0, 10, 24), (101, 120, 112)), k=5).keep(slab(hd + (0, 10, 118), (150, 170, 92), 4), 6)
    A(cap, 'Cap', 'hood', 5)
    # goggles
    g0 = hd + V(0, -104, 26)
    for q in (-1, 1):
        d = V(q * .22, -1, 0)
        disc(k, g0 + V(q * 39, 0, 0), d, 36, 26, 'dark', 30, [(-14, 31), (0, 35), (18, 35), (24, 31), (24, 27), (14, 26), (-14, 31)]), disc(k, g0 + V(q * 39, 0, 0) + d * 17, d, 37, 6, 'brass', 30, [(0, 36), (0, 38), (6, 38), (6, 30), (0, 36)])
        o = rows(k, lambda: k.turn([(0, 28), (2, 26), (4, 16), (5, 2)], 'lens', axis='z', n=28))
        place(o, T(*(g0 + V(q * 39, 0, 0) + d * 17)) @ look(d))
        k.wire([g0 + V(q * 68, 8, 0), hd + V(q * 100, -30, 28), hd + V(q * 104, 40, 32), hd + V(q * 60, 122, 36)], 5, 'leather', w=15, n=8, smooth=60)
    k.wire([g0 + V(-10, -10, 4), g0 + V(10, -10, 4)], 5, 'brass', n=8)
    # welding plate pushed up on the forehead
    M = T(*(hd + V(0, -26, 74))) @ Rm(-64, 'X')
    n = 16
    vv, ff = [], []
    for r_, z_ in ((1., -92), (1.03, -40), (1.02, 30), (.94, 84), (.80, 112), (.55, 130), (.22, 137), (.02, 138)):
        for t in (0, 1):
            for i in range(n + 1):
                a = math.radians(-98 + 196 * i / n)
                R0 = max(122 * r_ - 7 * t, .5 + .5 * t)
                vv.append((R0 * math.sin(a), -R0 * 1.04 * math.cos(a), z_ - 7 * t * (z_ > 100)))
    m_ = 2 * (n + 1)
    for q in range(7):
        for i in range(n):
            a = q * m_ + i
            ff += [(a, a + 1, a + 1 + m_, a + m_), (a + n + 1, a + n + 1 + m_, a + n + 2 + m_, a + n + 2)]
        for e in (0, n):
            a = q * m_ + e
            ff.append((a, a + m_, a + m_ + n + 1, a + n + 1))
    for q in (0, 7):
        for i in range(n):
            a = q * m_ + i
            ff.append((a, a + n + 1, a + n + 2, a + 1))
    o = rows(k, lambda: (k.put(vv, ff, 'teal', bevel=0, smooth=35), k.box(-58, 58, 4, 52, 26, 'dark', y=-122, r=6, bevel=4), k.box(-48, 48, 12, 44, 6, 'lens', y=-137, r=3, bevel=1),
                         k.box(-66, 66, -4, 2, 34, 'steel', y=-122, bevel=1.5), k.box(-66, 66, 54, 60, 34, 'steel', y=-122, bevel=1.5),
                         [k.pin(q * 112, 14, 20, q * 0 - 34, -10, 'brass', n=16) for q in ()]))
    place(o, M)
    for q in (-1, 1):
        disc(k, hd + V(q * 112, -6, 60), (q, 0, 0), 20, 16, 'brass', 12)
    # hands
    A(Cloth(folds(1.5, (1, 1, 1), .05, .6)).add(*hand(wrR + V(20, -30, -16), (.45, -.86, -.22), (-.05, .1, -1), (.92, .95, .98, 1.), .7, -1, 1.12), k=8), 'HandR', 'glove', 3.5)
    A(Cloth(folds(1.5, (1, 1, 1), .05, .6)).add(*hand(wrL + V(-6, -12, 14), (-.30, -.50, .80), (-.15, .86, .50), (.80, .85, .88, .92), .7, 1, 1.10), k=8), 'HandL', 'glove', 3.5)
    for w, e in ((wrR, elR), (wrL, elL)):
        u = (w - e) / np.linalg.norm(w - e)
        A(Cloth(folds(2, (1, 1, 1), .03, 1.5, 3)).add(cone(w - u * 62, w + u * 26, 92, 68), k=8), 'Gauntlet%d' % w[0], 'leather', 4)
        for q in (-44, -8):
            c = w + u * q
            v0 = np.cross(u, (0, 0, 1))
            v0 /= np.linalg.norm(v0)
            v1 = np.cross(u, v0)
            k.wire([c + (v0 * math.cos(t) + v1 * math.sin(t)) * (90 - (q + 60) * .27) for t in np.linspace(0, 6.283, 25)[:-1]], 3.5, 'dark', w=9, close=True, n=8)
    k.finish()
    out += list(k.done.values())
    # the rifle on the shoulder: grip in the hand, muzzle up and back
    import close
    d, up = V(-.12, .62, .78), V(0, -.78, .62)
    d /= np.linalg.norm(d)
    s_ = np.cross(up, d)
    s_ /= np.linalg.norm(s_)
    up = np.cross(d, s_)
    G = wrL + V(-30, -58, 92)
    M = Matrix([(d[i], s_[i], up[i], G[i]) for i in range(3)] + [(0, 0, 0, 1)])
    out.append(close.gun('AssaultRifle', M))
    return out


kit.KINDS['olive2'] = ((.080, .098, .050), (.112, .130, .070), 0, .92, (.15, .15, .10), 0, .9, .5, 'cloth')


def guns():
    """take the finished guns out of the arsenal's scene file"""
    import close
    f = os.environ.get('HZ_GUNS', '/tmp/w/Arsenal_Workbench.blend')
    with bpy.data.libraries.load(f) as (s, d):
        want = {}
        for o in s.objects:
            q = o.split('.')[0]
            if '_' in q and q.split('_')[0] in ('AssaultRifle', 'BoltRifle', 'Carbine', 'DoubleBarrel', 'LightMachineGun', 'MachinePistol', 'Revolver', 'ServicePistol', 'Shotgun'):
                want.setdefault(q, o)
        d.objects = list(want.values())
    for q, o in zip(want, d.objects):
        o.parent = None
        o.matrix_world = Matrix()
        o.name = q
        close.STOCK.setdefault(q.split('_')[0], []).append(o)
    g = close.gun

    def gun(name, M=Matrix(), skip=()):
        out = [o.copy() for o in close.STOCK[name] if o.name.split('.')[0].split('_')[1] not in skip]
        for o in out:
            bpy.context.scene.collection.objects.link(o)
        return close.group(name, out, M)
    close.gun = gun


def stage(a):
    import close
    s = bpy.context.scene
    s.world = bpy.data.worlds.new('w')
    s.world.use_nodes = True
    b = s.world.node_tree.nodes['Background']
    b.inputs[0].default_value, b.inputs[1].default_value = (.05, .06, .075, 1), .55
    n = Kit('Floor')
    n.top([(-6e3, -6e3), (6e3, -6e3), (6e3, 6e3), (-6e3, 6e3)], -20, 0, 'gun', bevel=0)
    n.finish()
    c = (0, 0, 1050)
    close.area((-1900, -2300, 2700), c, 900, 1.35e8, (1, .80, .58)), close.area((2300, -900, 1700), c, 1200, 3.6e7, (.48, .70, 1.))
    close.area((1500, 2000, 2600), c, 700, 1.7e8, (.62, .80, 1.)), close.area((-1800, 1700, 1900), c, 700, 1.3e8, (1, .56, .26))


VIEW = dict(full=((-900, -4600, 1500), (0, 40, 1010), 62), bust=((-620, -2050, 1560), (0, -20, 1420), 62), back=((2300, 3700, 1900), (0, 100, 1050), 62), side=((-4300, -1300, 1500), (0, 60, 1010), 62))

if __name__ == '__main__':
    import close
    a = sys.argv[1:] + [''] * 6
    bpy.ops.wm.read_factory_settings(use_empty=True)
    guns()
    stage(a)
    who = {'magpie': [(magpie, 0)], 'anvil': [(anvil, 0)], 'both': [(magpie, -520), (anvil, 520)]}[a[1]]
    for f, x in who:
        close.group(f.__name__, f(), T(x))
    close.cpu(int(a[4] or 16))
    if a[1] == 'both':
        close.cam((-300, -5200, 1500), (0, 40, 1020), 56, (int(a[2] or 900), int(a[3] or 900)), .1)
    else:
        e, to, l = VIEW[a[5] or 'full']
        close.cam(e, to, l, (int(a[2] or 600), int(a[3] or 900)), .1)
    bpy.context.scene.render.filepath = os.path.abspath(a[0])
    bpy.ops.render.render(write_still=True)
