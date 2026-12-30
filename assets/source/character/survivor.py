"""The survivor every player wears: python survivor.py <folder> lo|hi. One size unit = half a head (as in ../icons/face.py); feet at z = SOLE.
Every part belongs to one R15 body part, so the figure can be cut at the joints for the game. The masks are the ones of ../icons/face.py."""
import bpy, math, os, sys
from mathutils import Vector, noise
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'icons'))
import face
from face import D, cord, g, head, lathe, mat, obj, path, ribbon, ring, seam, shell, smooth, stitches

SOLE = -10.75
V = Vector


def lerp(S, t):
    """smooth station (x, y, z, rx, ry) at t = 0 .. len(S) - 1"""
    i = min(int(t), len(S) - 2)
    f = t - i
    p = [S[max(0, min(len(S) - 1, i + k))] for k in (-1, 0, 1, 2)]
    return [.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3) for a, b, c, d in zip(*p)]


class Sleeve:
    """cloth tube round a line of stations, with folds; at(a, t) gives a point of its surface (a = 0 front, 90 = +x side, degrees)"""
    def __init__(s, m, S, folds=.05, busy=(), box=2.0, seed=0., n=120, thick=0., cap=False):
        s.S, s.folds, s.busy, s.box, s.seed = S, folds, busy, box, seed
        k = (len(S) - 1) * 26
        vs = [s.at(360 * i / n, (len(S) - 1) * j / k) for j in range(k + 1) for i in range(n)]
        fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k) for i in range(n)]
        if cap:
            fs += [tuple(range(n)), tuple(range(k * n, k * n + n))]
        s.o = obj('sleeve', vs, fs, m, thick)

    def at(s, a, t, off=0.):
        x, y, z, rx, ry = lerp(s.S, max(0., min(len(s.S) - 1.0001, t)))
        a = math.radians(a)
        c, e = math.sin(a), -math.cos(a)
        q = (abs(c) ** s.box + abs(e) ** s.box) ** (-1 / s.box)
        w = s.folds * (.35 + sum(math.exp(-((t - b) / .28) ** 2) for b in s.busy))
        n1 = noise.noise(V((c * 1.1 + s.seed, e * 1.1, z * 2.6 + .7 * math.sin(a + s.seed))))
        n2 = noise.noise(V((c * 2.3, e * 2.3 + s.seed, z * 5.)))
        r = w * ((1 - 2.2 * abs(n1)) + .5 * n2) + off
        return V((x + c * (rx * q + r), y + e * (ry * q + r), z))


def patch(sl, m, thread, a0, a1, t0, t1, off=.03, sew=True, n=14):
    vs = [sl.at(a0 + (a1 - a0) * i / n + 2 * math.sin(j), t0 + (t1 - t0) * j / n + .012 * math.sin(i * 1.7), off) for j in range(n + 1) for i in range(n + 1)]
    obj('patch', vs, [((j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1, j * (n + 1) + i) for j in range(n) for i in range(n)], m, .03)
    if sew:
        edge = [(a0 + (a1 - a0) * k / 8, t0) for k in range(9)] + [(a1, t0 + (t1 - t0) * k / 8) for k in range(1, 9)] + [(a1 - (a1 - a0) * k / 8, t1) for k in range(1, 9)] + [(a0, t1 - (t1 - t0) * k / 8) for k in range(1, 9)]
        ca, ct = (a0 + a1) / 2, (t0 + t1) / 2
        for a, t in edge:
            cord(thread, [sl.at(ca + (a - ca) * k, ct + (t - ct) * k, off + .025) for k in (.88, 1.08)], .012)


def strap(sl, m, pts, width, off=.05, thick=.04, steps=20):
    """flat band over a sleeve through (angle, t) points"""
    P = [(a0 + (a1 - a0) * k / steps, t0 + (t1 - t0) * k / steps) for (a0, t0), (a1, t1) in zip(pts, pts[1:]) for k in range(steps)] + [pts[-1]]
    C = [sl.at(a, t, off) for a, t in P]
    vs, fs = [], []
    for i, (a, t) in enumerate(P):
        d = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized()
        nrm = (sl.at(a, t, off + .1) - sl.at(a, t, off)).normalized()
        e = d.cross(nrm).normalized() * width / 2
        vs += [C[i] - e, C[i], C[i] + e]
    for i in range(len(P) - 1):
        fs += [(3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4)]
    return obj('strap', vs, fs, m, thick, 0, .01)


def boxy(m, c, size, rot=(0, 0, 0), bev=.05):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=[math.radians(r) for r in rot])
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new('b', 'BEVEL')
    b.width, b.segments = bev, 3
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def pouch(k, c, w, h, d, rot=0, m=None):
    m = m or k.canvas
    boxy(m, c, (w, d, h), (0, 0, rot), .07)
    r = math.radians(rot)
    f = V((math.sin(r), -math.cos(r), 0))
    boxy(k.canvas2, V(c) + f * .03 + V((0, 0, h * .30)), (w * 1.06, d * 1.06, h * .46), (0, 0, rot), .06)
    lathe(k.brass, [(.055, 0), (.045, .03)], V(c) + f * (d * .53 + .03) + V((0, 0, h * .16)), f, 16)


def kit():
    k = face.kit()
    k.jacket = mat('jacket', '453c28', '78694a', .88, kind='weave', scale=1.3, bump=.6, spec=.2)
    k.jacket2 = mat('jacket2', '332d20', '5c5038', .9, kind='weave', scale=1.6, bump=.6, spec=.2)
    k.trousers = mat('trousers', '35362f', '66655a', .92, kind='weave', scale=1.2, bump=.7, spec=.2)
    k.denim = mat('denim', '24354a', '4a627a', .92, kind='weave', scale=3, bump=.8, spec=.2)
    k.rag = mat('rag', '5a1f16', '8a3a28', .94, kind='weave', scale=2.5, bump=.8, spec=.15)
    k.canvas = mat('canvas', '3b4027', '626742', .92, kind='weave', scale=2.2, bump=.7, spec=.2)
    k.canvas2 = mat('canvas2', '2b2f1d', '4c5133', .92, kind='weave', scale=2.2, bump=.7, spec=.2)
    k.leather = mat('leather', '2a180d', '5a3820', .55, kind='pebble', scale=2.4, bump=.5)
    k.boot = mat('boot', '221a13', '59472f', .62, kind='pebble', scale=2., bump=.5)
    k.tape = mat('tape', '7c7d7a', 'a3a39d', .42, .25, kind='weave', scale=3, bump=.25)
    k.sign = mat('sign', '6b3d16', 'd99a16', .5, .3, 'scratch', 1.1, .4)
    k.tyre = mat('tyre', '101011', '252422', .75, kind='pebble', scale=3, bump=.5)
    k.brass = mat('brass', '4a3a1a', 'a07f3c', .35, .9, 'scratch', 5, .3)
    k.bandage = mat('bandage', '8d8168', 'c4b794', .95, kind='weave', scale=2., bump=.7, spec=.15)
    k.glow = bpy.data.materials.new('dosimeter')
    k.glow.use_nodes = True
    b = k.glow.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (1, .42, .06, 1), 7
    return k


def cloth_head(k):
    """without a mask: goggles over the eyes and a rag over mouth and nose, so all survivors look alike"""
    shell(k.wool2, .02, .02, lambda d: d.z > -.86)

    def scarf(d):
        x, y, z = d
        f = .05 * math.sin(z * 34 + x * x * 9 + 1.5 * noise.noise(d * 2.)) * smooth(-.18, -.5, z) + .035 * noise.noise(d * 4.5)
        return head(d, .10 + f + smooth(-.55, -.95, z) * .24)
    edge = lambda x: -.17 + .07 * math.exp(-(x / .16) ** 2) - .04 * x * x
    shell(k.rag, fn=scarf, keep=lambda d: -.95 < d.z < edge(d.x) and d.y < .45, solid=.035)
    cord(k.rag, [scarf(D(x, edge(x))) for x in [i / 40 * 1.7 - .85 for i in range(41)]], .026)
    for s in (-1, 1):
        a = V((s * .24, -1, .02)).normalized()
        c = head(D(s * .33, .10), .10)
        lathe(k.leather, [(.33, -.22), (.32, -.02), (.28, .02)], c, a)
        lathe(k.metal, [(.27, -.02), (.285, .10), (.25, .13), (.22, .11), (.22, .07)], c, a)
        lathe(k.amber, [(.225, .08), (.20, .10), (.12, .115), (.01, .12)], c, a, bev=0)
        ribbon(k.leather, [D(s * .62, .10), V((s, .05, .10)), D(s * .5, .12, True), V((0, 1, .12))], .17, .13, .04)
    c = head(D(0, .10), .13)
    cord(k.metal, [c + V((x, -.03 - .06 * math.cos(x * 9), .02)) for x in (-.10, -.05, 0, .05, .10)], .035)


def hood(k):
    rim = lambda d: d.y < 0 and (d.x / .84) ** 2 + ((d.z + .16) / .88) ** 2 < 1

    def f(d):
        w = .045 * noise.noise(d * 2.6 + V((3, 0, 0))) + .03 * noise.noise(V((d.x * 2, d.y * 8, d.z * 3)))
        p = head(V((d.x, max(d.y, -.99), d.z)), .22 + w + .12 * smooth(.3, 1, d.z) + .16 * smooth(-.4, -.95, d.z))
        p.y += .16 * smooth(0, .9, d.y)
        return p
    shell(k.jacket, fn=f, keep=lambda d: d.z > -.93 and not rim(d), solid=.06, n=240)
    e = [D(.84 * math.sin(t), -.16 + .88 * math.cos(t)) for t in [math.radians(-142 + i * 284 / 48) for i in range(49)] if (.84 * math.sin(t)) ** 2 + (-.16 + .88 * math.cos(t)) ** 2 < .995]
    cord(k.jacket2, [f(d) for d in e], .075)
    top = [V((0, -.35, 1)), V((0, .4, 1)), V((0, 1, .5)), V((0, 1, -.2)), V((0, .7, -.8))]
    for i in range(0, 150, 6):
        P = path(top, 40)
        cord(k.thread, [f(P[i]) + P[i] * .04, f(P[i + 3]) + P[i + 3] * .04], .012)
    for a in (-.35, .35):                                    # draw cords
        cord(k.thread, [V((a, -1.13, -1.2)), V((a * 1.1, -1.2, -1.7)), V((a * 1.0, -1.16, -2.3))], .03)


def wear_face(k, mask=None):
    face.bust, face.kit = (lambda *a: None), (lambda: k)
    getattr(face, mask)() if mask else cloth_head(k)


def survivor(k, mask=None, done=lambda group: None):
    """done(group) is called whenever a group of objects is complete: Face, Head, Torso, then Arm and Leg of each side"""
    wear_face(k, mask)
    done('Face')
    hood(k)
    done('Head')
    # upper and lower torso: patched field jacket, collar wide enough for the hood
    T = Sleeve(k.jacket, [(0, .10, -1.02, .74, .74), (0, .12, -1.45, 1.05, .84), (0, .13, -1.85, 1.72, .92), (0, .10, -2.5, 1.88, 1.05), (0, .08, -3.4, 1.72, 1.02), (0, .08, -4.4, 1.55, .96), (0, .08, -5.2, 1.66, 1.02), (0, .08, -6.15, 1.92, 1.16)], .075, (1, 4.2, 5, 6), 2.35, 1., 200, .07)
    Sleeve(k.jacket2, [(0, .06, -.84, 1.02, 1.04), (0, .08, -1.12, 1.16, 1.12), (0, .10, -1.42, 1.26, 1.10), (0, .12, -1.72, 1.40, 1.02)], .07, (1,), 2.1, 7., 160, .1)
    cord(k.jacket2, [T.at(3 + 1.5 * math.sin(t * 2), t, .03) for t in [1.6 + i * .15 for i in range(37)]], .05)          # button flap
    for t in (2.3, 3.0, 3.7, 5.3, 5.9):
        p = T.at(9, t, .02)
        lathe(k.brass, [(.09, 0), (.08, .04), (.03, .05)], p, (0, -1, 0), 20)
    cord(k.jacket2, [T.at(a, 6.98, .02) for a in range(0, 361, 5)], .055)
    patch(T, k.denim, k.thread, 28, 60, 5.45, 6.3), patch(T, k.rag, k.thread, 168, 200, 4.0, 4.6), patch(T, k.canvas, k.thread, 130, 158, 5.5, 6.4), patch(T, k.canvas2, k.thread, -62, -40, 5.6, 6.5)
    # belt of rope and leather, chest strap with pouches
    strap(T, k.leather, [(a, 4.72) for a in range(0, 361, 30)], .34, .07, .06)
    boxy(k.brass, T.at(0, 4.72, .12), (.42, .08, .40), bev=.03), boxy(k.leather, T.at(0, 4.72, .15), (.22, .06, .22), bev=.02)
    strap(T, k.leather, [(-52, 1.55), (-20, 2.5), (22, 3.5), (52, 4.72)], .30, .07), strap(T, k.leather, [(232, 1.55), (200, 2.5), (160, 3.5), (128, 4.72)], .30, .07)
    for i, (a, t) in enumerate(((-33, 2.1), (-20, 2.5), (-7, 2.87), (6, 3.17), (22, 3.5))):            # cartridges on the strap
        p = T.at(a, t, .13)
        lathe(k.brass if i != 2 else k.rag, [(.075, -.2), (.075, .15), (.05, .2)], p, (.55, 0, .8), 16)
    for a, w, m in ((-38, .72, None), (38, .72, None), (74, .6, k.leather), (-78, .66, None)):
        p, n = T.at(a, 5.12, .22), T.at(a, 5.12, 1.2) - T.at(a, 5.12, .2)
        pouch(k, p, w, .82, .42, math.degrees(math.atan2(n.x, -n.y)), m)
    # dosimeter with its amber lamp on the chest
    p = T.at(33, 2.15, .10)
    boxy(k.dark, p, (.42, .17, .56), (0, 0, 22), .05), boxy(k.glow, p + V((.04, -.09, .10)), (.27, .04, .16), (0, 0, 22), .01)
    lathe(k.metal, [(.06, 0), (.05, .05)], p + V((.04, -.08, -.13)), (.3, -1, 0), 16)
    # bedroll across the small of the back
    lathe(k.canvas, [(.30, -1.45), (.42, -1.4), (.44, -1.0), (.40, -.75), (.45, -.4), (.45, .4), (.40, .75), (.44, 1.0), (.42, 1.4), (.30, 1.45)], (0, 1.52, -4.05), (1, 0, 0), 48)
    for x in (-.75, .75):
        ring(k.leather, (x, 1.52, -4.05), (1, 0, 0), .44, .06), strap(T, k.leather, [(180 - 27 * (1 if x > 0 else -1), t) for t in (3.7, 2.8, 1.9)], .18, .06)
    strap(T, k.leather, [(66, 2.0), (30, 2.05), (0, 2.2), (-40, 2.6), (-84, 3.0)], .2, .06)
    done('Torso')
    # arms
    for s in (-1, 1):
        up = Sleeve(k.jacket, [(s * 1.20, .10, -1.58, .22, .34), (s * 1.52, .10, -1.74, .50, .58), (s * 1.90, .10, -2.15, .62, .66), (s * 2.14, .08, -2.95, .55, .58), (s * 2.34, .04, -3.85, .48, .52), (s * 2.42, -.06, -4.35, .47, .50)], .05, (2, 4, 5), 2., 3. + s, 90, .05, True)
        lo = Sleeve(k.jacket2, [(s * 2.41, -.04, -4.2, .47, .50), (s * 2.50, -.16, -4.8, .45, .47), (s * 2.58, -.32, -5.5, .38, .40), (s * 2.62, -.40, -5.95, .36, .37)], .055, (0, 1), 2., 8. + s, 90, .05, True)
        patch(up, k.leather, k.thread, s * 90 - 42 + 60 * s, s * 90 + 42 + 60 * s, 4.05, 4.9)
        if s < 0:                                            # bandaged, taped forearm
            for i in range(6):
                strap(lo, k.bandage, [(a, .75 + i * .32 + .1 * math.sin(a / 57 + i)) for a in range(0, 361, 30)], .25, .035 + .012 * (i % 2), .03, 5)
            strap(lo, k.tape, [(a, 1.55) for a in range(0, 361, 30)], .2, .085, .02, 5)
            strap(up, k.rag, [(a, 3.35 + .06 * math.sin(a / 40)) for a in range(0, 361, 30)], .42, .05, .05, 5)            # armband
            cord(k.rag, [up.at(-100, 3.4, .1), up.at(-104, 3.7, .2), up.at(-98, 4.0, .12)], .07)
        else:                                                # forearm guard cut from a tyre
            for a in range(30, 151, 20):
                strap(lo, k.tyre, [(a, .6), (a, 2.3)], .27, .09, .09)
            for t in (.85, 2.0):
                strap(lo, k.leather, [(a, t) for a in range(0, 361, 30)], .15, .16, .03, 5)
        # gloves with open fingers
        wr = V((s * 2.62, -.40, -5.95))
        lathe(k.leather, [(.36, -.16), (.40, -.06), (.40, .10), (.35, .14)], wr, (0, 0, 1), 40)
        Sleeve(k.leather, [(s * 2.62, -.42, -6.0, .26, .32), (s * 2.62, -.46, -6.3, .24, .42), (s * 2.60, -.50, -6.62, .21, .42), (s * 2.58, -.52, -6.75, .15, .36)], .02, (), 2.4, s, 40, 0, True)
        for i in range(4):
            y = -.80 + i * .205
            q = [V((s * 2.60, y, -6.62)), V((s * 2.60, y - .02, -6.88)), V((s * 2.50, y - .04, -7.12)), V((s * 2.36, y - .04, -7.24))]
            cord(k.leather, q[:2], .115), cord(k.skin, q[1:], .088)
        cord(k.leather, [V((s * 2.50, -.72, -6.15)), V((s * 2.38, -.94, -6.42))], .13), cord(k.skin, [V((s * 2.38, -.94, -6.42)), V((s * 2.32, -1.0, -6.72))], .10)
        if s > 0:                                            # shoulder plate beaten from a road sign, on two straps
            n, vs, fs = 18, [], []
            for j in range(n + 1):
                for i in range(n + 1):
                    a, b = math.radians(-62 + 124 * i / n), math.radians(-8 + 78 * j / n)
                    dent = .035 * noise.noise(V((i * .35, j * .35, 2)))
                    vs.append(V((1.80 + (.92 + dent) * math.cos(b) * math.cos(a), .10 + (.98 + dent) * math.sin(a) * (math.cos(b) * .4 + .6), -2.42 + (.92 + dent) * math.sin(b) * 1.0)))
            for j in range(n):
                for i in range(n):
                    fs.append((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))
            obj('plate', vs, fs, k.sign, .06)
            cord(k.dark, [vs[i] for i in range(n + 1)], .045), cord(k.dark, [vs[j * (n + 1)] for j in range(n + 1)], .045), cord(k.dark, [vs[j * (n + 1) + n] for j in range(n + 1)], .045)
            for j in (6, 9):                                 # the black stripes of the sign
                obj('stripe', [vs[j * (n + 1) + i] * 1. + V((.045, 0, .02)) for i in range(n + 1)] + [vs[(j + 1) * (n + 1) + i] + V((.045, 0, .02)) for i in range(n + 1)], [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], k.tyre, .01)
            for i, j in ((2, 2), (n - 2, 2), (2, n - 3), (n - 2, n - 3)):
                lathe(k.metal, [(.075, 0), (.05, .05)], vs[j * (n + 1) + i] + V((.03, 0, .01)), (1, 0, .3), 14)
            strap(up, k.leather, [(a, 3.35) for a in range(0, 361, 30)], .2, .06, .03, 5)
        done('Left_Arm' if s > 0 else 'Right_Arm')
    # legs: cargo trousers, knee pads of different make, boots with wraps
    for s in (-1, 1):
        L = Sleeve(k.trousers, [(s * .80, .10, -5.55, .84, .96), (s * .88, .08, -6.3, .86, .92), (s * .96, .02, -7.3, .72, .78), (s * 1.02, -.06, -8.15, .60, .64), (s * 1.06, .06, -8.9, .60, .66), (s * 1.10, .10, -9.7, .52, .56), (s * 1.10, .10, -10.0, .50, .54)], .075, (1, 3, 5), 2.1, 5. * s, 110, .05, True)
        patch(L, k.denim if s < 0 else k.canvas, k.thread, -38 if s > 0 else -20, 5 if s > 0 else 34, 1.55, 2.25)
        p = L.at(s * 88, 1.75, .12)
        pouch(k, p, .85, .95, .32, s * 88, k.trousers)
        strap(L, k.leather, [(a, 2.62) for a in range(0, 361, 30)], .15, .05, .03, 5), strap(L, k.leather, [(a, 3.38) for a in range(0, 361, 30)], .15, .05, .03, 5)
        if s > 0:                                            # steel cup on the right knee, tyre rubber on the left
            c = L.at(0, 3.0, .0)
            lathe(k.metal, [(.52, -.04), (.52, .06), (.42, .15), (.20, .20), (.02, .21)], c, (0, -1, .08), 40), lathe(k.dark, [(.07, .17), (.06, .25)], c, (0, -1, .08), 14)
        else:
            for t in (2.62, 2.87, 3.12, 3.37):
                strap(L, k.tyre, [(-52, t), (0, t), (52, t)], .30, .10, .11)
            strap(L, k.tape, [(a, 3.0) for a in range(0, 361, 30)], .16, .19, .015, 5)
        x = s * 1.10
        B = Sleeve(k.boot, [(x, .12, -9.35, .60, .64), (x, .12, -9.8, .56, .60), (x, .06, -10.2, .54, .70), (x, -.14, -10.45, .55, .98), (x, -.22, -10.62, .57, 1.10)], .035, (1, 2), 2.3, 2. * s, 90, .05, True)
        lathe(k.leather, [(.62, -.08), (.66, 0), (.62, .08)], (x, .12, -9.38), (0, 0, 1), 60)
        Sleeve(k.tyre, [(x, -.24, -10.58, .62, 1.16), (x, -.24, -10.66, .64, 1.18), (x, -.24, SOLE, .62, 1.16)], 0., (), 2.6, 0, 90, 0, True)
        for i in range(5):                                   # laces
            z, y = .55 + i * .42, 0
            cord(k.thread, [B.at(-16, z, .03), B.at(0, z + .12, .06), B.at(16, z + .22, .03)], .025), cord(k.thread, [B.at(16, z, .03), B.at(0, z + .12, .07), B.at(-16, z + .22, .03)], .025)
        if s < 0:
            for i in range(4):
                strap(B, k.bandage, [(a, .35 + i * .24 + .07 * math.sin(a / 57 + i)) for a in range(0, 361, 30)], .22, .05, .03, 5)
        done('Left_Leg' if s > 0 else 'Right_Leg')


def studio(size, samples):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.device, c.samples, c.use_denoising, c.denoiser, c.max_bounces, c.use_adaptive_sampling = 'CPU', samples, True, 'OPENIMAGEDENOISE', 4, True
    w = s.world or bpy.data.worlds.new('W')
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .115, .13, 1)
    m = bpy.data.materials.new('floor')
    m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.055, .055, .05, 1)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, SOLE)), bpy.context.object.data.materials.append(m)
    s.render.resolution_x, s.render.resolution_y = size
    s.view_settings.view_transform, s.view_settings.look = 'AgX', 'AgX - Medium High Contrast'


def lights(turn):
    """key, fill and rim light that keep their place to the camera"""
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']:
        bpy.data.objects.remove(o)
    from mathutils import Matrix
    M = Matrix.Rotation(math.radians(turn), 3, 'Z')
    for at, e, col, sz in (((-9, -13, 6), 6200, (1., .84, .66), 5), ((11, -9, -1), 2200, (.62, .78, 1.), 7), ((8, 11, 7), 5200, (1., .62, .32), 4), ((-10, 9, 4), 1800, (.6, .8, 1.), 4)):
        L = bpy.data.lights.new('L', 'AREA')
        L.energy, L.color, L.size = e, col, sz
        o = bpy.data.objects.new('L', L)
        o.location = M @ V(at)
        o.rotation_euler = (V((0, 0, -4.5)) - o.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.scene.collection.objects.link(o)


def shoot(path_, turn, to=(0, 0, -4.75), dist=30, lens=70, up=1.5):
    from mathutils import Matrix
    lights(turn)
    s = bpy.context.scene
    c = bpy.data.cameras.new('C')
    c.lens = lens
    o = bpy.data.objects.new('C', c)
    s.collection.objects.link(o)
    o.location = Matrix.Rotation(math.radians(turn), 3, 'Z') @ V((0, -dist, 0)) + V((to[0], to[1], to[2] + up))
    o.rotation_euler = (V(to) - o.location).to_track_quat('-Z', 'Y').to_euler()
    s.camera, s.render.filepath = o, path_
    s.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    folder, q, which = sys.argv[1], sys.argv[2], sys.argv[3]
    bpy.data.batch_remove(list(bpy.data.objects))
    survivor(kit(), 'mask2' if which == 'mask' else None)
    k = 1 if q == 'lo' else 2
    studio((480 * k, 800 * k), 16 if k == 1 else 28)
    n = os.path.join(folder, 'outfit_')
    if which == 'mask':
        shoot(n + 'mask.png', -24)
    else:
        shoot(n + 'front.png', -24), shoot(n + 'back.png', 152)
        bpy.context.scene.render.resolution_x = 800 * k
        shoot(n + 'close.png', 22, (0, 0, -1.5), 14, 70, .3)
