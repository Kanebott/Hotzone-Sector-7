"""The operator every player wears: python survivor.py <folder> lo|hi. One size unit = half a head (as in ../icons/face.py); feet at z = SOLE.
Every part belongs to one R15 body part, so the figure can be cut at the joints for the game. The masks are the ones of ../icons/face.py."""
import bpy, math, os, sys
from mathutils import Vector, noise
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'icons'))
import face
import joints
from face import D, cord, head, lathe, mat, obj, ribbon, ring, shell, smooth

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


def band(m, pts, width, thick=.05, mid=(0, .1, -2.6), steps=14):
    """flat webbing along a smooth line, its face turned away from `mid`"""
    P = [V(lerp([tuple(p) + (0, 0) for p in pts], i / steps)[:3]) for i in range((len(pts) - 1) * steps + 1)]
    vs, fs = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        out = (p - V(mid))
        e = d.cross(out - d * out.dot(d)).normalized() * width / 2
        vs += [p - e, p, p + e]
    for i in range(len(P) - 1):
        fs += [(3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4)]
    return obj('strap', vs, fs, m, thick, 0, .01)


def pouch(m, lid, c, w, h, d, rot=0, k=None, tab=True):
    """box with a flap and a pull tab"""
    boxy(m, c, (w, d, h), (0, 0, rot), .07)
    r = math.radians(rot)
    f = V((math.sin(r), -math.cos(r), 0))
    boxy(lid, V(c) + f * .03 + V((0, 0, h * .32)), (w * 1.05, d * 1.05, h * .42), (0, 0, rot), .05)
    if tab:
        boxy(k.black, V(c) + f * (d * .55) + V((0, 0, h * .12)), (w * .26, .05, h * .26), (0, 0, rot), .015)


def magazine(k, c, rot=0, h=.62):
    boxy(k.black, c, (.40, .19, h), (0, 0, rot), .04)
    for i in (-1, 1):
        boxy(k.dark, V(c) + V((0, -.10, i * .11)), (.32, .03, .05), (0, 0, rot), .01)


def camo(name, tones, scale=1.):
    """woodland cloth in four tones: hard-edged blotches over the weave of face.mat"""
    m = mat(name, tones[0], tones[0], .92, kind='weave', scale=1.4, bump=.55, spec=.18)
    nt, L = m.node_tree, m.node_tree.links.new
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tc = next(n for n in nt.nodes if n.type == 'TEX_COORD')
    was = b.inputs['Base Color'].links[0].from_socket
    for i, (t, sc, at) in enumerate(zip(tones[1:], (1.15, 1.5, 2.6), (.52, .57, .60))):
        q = nt.nodes.new('ShaderNodeMapping')
        q.inputs['Location'].default_value, q.inputs['Scale'].default_value = (3.7 * i + 1, 9.1 * i, 5.3 * i), (sc * scale, sc * scale, sc * scale * 1.9)
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Distortion'].default_value = 1., 3., .5
        r = nt.nodes.new('ShaderNodeMapRange')
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = at, at + .025
        x = nt.nodes.new('ShaderNodeMix')
        x.data_type = 'RGBA'
        A, B, F, O = [s for s in x.inputs if s.name == 'A' and s.type == 'RGBA'][0], [s for s in x.inputs if s.name == 'B' and s.type == 'RGBA'][0], x.inputs[0], next(s for s in x.outputs if s.type == 'RGBA')
        L(tc.outputs['Object'], q.inputs['Vector']), L(q.outputs['Vector'], n.inputs['Vector']), L(n.outputs[0], r.inputs['Value']), L(r.outputs['Result'], F)
        L(was, A)
        B.default_value = face.lin(t)
        was = O
    # worn: a little lighter and darker in large clouds
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = .9, 6.
    h = nt.nodes.new('ShaderNodeHueSaturation')
    r = nt.nodes.new('ShaderNodeMapRange')
    r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = .55, 1.45
    L(tc.outputs['Object'], n.inputs['Vector']), L(n.outputs[0], r.inputs['Value']), L(r.outputs['Result'], h.inputs['Value']), L(was, h.inputs['Color']), L(h.outputs[0], b.inputs['Base Color'])
    return m


def kit():
    k = face.kit()
    k.camo = camo('camo', ('6d6448', '4a5034', '493724', '8c8262'))
    k.camo2 = camo('camo2', ('6d6448', '4a5034', '493724', '8c8262'), 1.35)
    k.shirt = mat('shirt', '3a3d2c', '565a42', .92, kind='weave', scale=1.4, bump=.5, spec=.18)
    k.vest = mat('vest', '3f3b28', '5e583e', .88, kind='weave', scale=2., bump=.7, spec=.22)
    k.vest2 = mat('vest2', '2e2b1d', '4a4530', .88, kind='weave', scale=2., bump=.7, spec=.22)
    k.web = mat('web', '4c4731', '6d664a', .85, kind='weave', scale=3., bump=.8, spec=.2)
    k.black = mat('black', '121314', '2a2b2c', .55, kind='pebble', scale=3., bump=.35)
    k.guard = mat('guard', '17181a', '3a3b3a', .48, kind='scratch', scale=1.6, bump=.35)
    k.shemagh = mat('shemagh', '55503c', '7e7659', .94, kind='weave', scale=2.4, bump=.8, spec=.15)
    k.glove = mat('glove', '1b1b1a', '383631', .75, kind='weave', scale=2.4, bump=.6, spec=.25)
    k.palm = mat('palm', '3d3122', '66543a', .7, kind='pebble', scale=2.4, bump=.4)
    k.boot = mat('boot', '3a2d1d', '6d573a', .7, kind='pebble', scale=2., bump=.45)
    k.sole = mat('sole', '101011', '252422', .75, kind='pebble', scale=3, bump=.5)
    k.steel = mat('steel', '2c2e30', '6a6c6c', .35, .85, 'scratch', 3, .3)
    k.lens = mat('lens', '0c0f12', '1c2329', .10, .35, 'plain', 1.2, .02, spec=.8, coat=1.)
    k.glass = mat('glass', '071512', '0f2b24', .08, .2, 'plain', 2, .02, spec=.9, coat=1.)
    k.badge = mat('badge', '6e1d14', '8c2a1c', .85, kind='weave', scale=3, bump=.5)
    k.glow = bpy.data.materials.new('dosimeter')
    k.glow.use_nodes = True
    b = k.glow.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = (1, .42, .06, 1), 7
    return k


def cloth_head(k):
    """without a mask: balaclava, ballistic goggles and a neck cloth pulled up over the nose"""
    shell(k.wool2, .02, .015, lambda d: d.z > -.90)

    def scarf(d):
        x, y, z = d
        f = .040 * math.sin(z * 30 + x * x * 8 + 1.5 * noise.noise(d * 2.)) * smooth(-.20, -.5, z) + .025 * noise.noise(d * 4.5)
        return head(d, .075 + f + smooth(-.55, -.95, z) * .16)
    edge = lambda x: -.19 + .08 * math.exp(-(x / .18) ** 2) - .04 * x * x
    shell(k.shemagh, fn=scarf, keep=lambda d: -.95 < d.z < edge(d.x) and d.y < .45, solid=.035)
    cord(k.shemagh, [scarf(D(x, edge(x))) for x in [i / 40 * 1.7 - .85 for i in range(41)]], .024)
    # one wide lens in a soft frame
    out = lambda d: head(V((d.x, d.y, d.z)), .16 - .05 * abs(d.x))
    ox, oz, cz = .64, .27, .085

    def rim(t, q=1.):
        c, s = math.cos(t), math.sin(t)
        x, z = q * ox * math.copysign(abs(c) ** .62, c), q * oz * math.copysign(abs(s) ** .72, s)
        z += .10 * q * math.exp(-(x / .13) ** 2) * (1 if s < 0 else 0)          # room for the nose
        return x, cz + z
    n = 96
    E = [rim(math.tau * i / n) for i in range(n)]
    vs = [out(D(0, cz + .02)) + V((0, -.05, 0))] + [out(D(x * q, cz + (z - cz) * q)) + V((0, -.05 * (1 - q), 0)) for q in (.4, .75, .97) for x, z in E]
    fs = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + r * n + i, 1 + (r + 1) * n + i, 1 + (r + 1) * n + (i + 1) % n, 1 + r * n + (i + 1) % n) for r in (0, 1) for i in range(n)]
    obj('lens', vs, fs, k.lens, .02)
    ring_ = [out(D(x, z)) for x, z in E + E[:1]]
    cord(k.black, ring_, .062), cord(k.black, [head(D(x * 1.03, cz + (z - cz) * 1.05), .06) for x, z in E + E[:1]], .070)
    for s in (-1, 1):
        ribbon(k.web, [D(s * .66, .09), V((s, .05, .10)), D(s * .5, .12, True), V((0, 1, .12))], .20, .10, .04)


def helmet(k):
    """high-cut helmet in a cloth cover, headset, night vision folded up, lamp and battery"""
    shell(k.wool2, .03, 0, lambda d: d.y > .05 and d.z > -.93)          # back of the head
    dome = lambda d, off=0.: V((d.x * (1.03 + off), .07 + d.y * (1.17 + off), .04 + d.z * (1.27 + off)))

    def low(d):                                             # the rim: over the brow, up round the ears, down in the neck
        a = math.degrees(math.atan2(abs(d.x), -d.y))        # 0 front, 180 back
        return .36 - .02 * smooth(0, 40, a) + .06 * smooth(45, 75, a) - .60 * smooth(108, 142, a)
    shell(k.camo2, fn=lambda d: dome(d, .012 * noise.noise(d * 5.)), keep=lambda d: d.z > low(d), solid=.10, n=240)
    R = []
    for i in range(181):
        t = math.tau * i / 180
        z = 0.
        for _ in range(12):
            r = math.sqrt(max(0., 1 - z * z))
            z = low(V((math.sin(t) * r, -math.cos(t) * r, z)))
        r = math.sqrt(max(0., 1 - z * z))
        R.append(dome(V((math.sin(t) * r, -math.cos(t) * r, z)), .01))
    cord(k.black, R, .060)
    at = lambda a, z, off=0.: dome(V((math.sin(math.radians(a)) * math.sqrt(1 - z * z), -math.cos(math.radians(a)) * math.sqrt(1 - z * z), z)), off)
    # seams of the cover, loop tape on top and sides
    for a in (-32, 32):
        cord(k.vest2, [at(a, .42 + .05 * i, .015) for i in range(11)], .016)
    for s in (-1, 1):
        o = [at(s * b, z, .02) for z in (.62, .74, .84) for b in (62, 78, 94, 112)]
        obj('tape', o, [(j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4) for j in (0, 1) for i in (0, 1, 2)], k.vest2, .02, 2)
        # rail with its screws, and a lamp on the right one
        P = [at(s * a, .47 + .04 * math.sin((a - 60) / 60 * math.pi), .05) for a in range(58, 128, 6)]
        cord(k.guard, P, .085), cord(k.black, [p + V((s * .06, 0, .0)) for p in P], .045)
        for i in (1, 6, 10):
            lathe(k.steel, [(.045, 0), (.03, .03)], P[i] + V((s * .085, 0, 0)), (s, 0, 0), 12)
        # headset: cup, cushion, arm up to the rail
        c = V((s * .86, .10, -.06))
        lathe(k.black, [(.36, -.10), (.40, .0), (.38, .10)], c, (s, 0, 0), 40)
        lathe(k.shirt, [(.36, .08), (.37, .20), (.31, .31), (.16, .36), (.02, .37)], c, (s, 0, 0), 40)
        lathe(k.black, [(.13, .35), (.11, .40), (.02, .41)], c, (s, 0, 0), 24)
        cord(k.steel, [c + V((s * .20, .02, .30)), c + V((s * .26, .02, .48)), at(s * 90, .49, .08)], .035)
        # chin strap
        cord(k.web, [at(s * 66, .42, -.02), head(V((s * .80, -.42, -.10)), .10), head(V((s * .62, -.42, -.62)), .12)], .035)
    c = V((-.86, .10, -.06))
    cord(k.black, [c + V((-.22, -.30, -.12)), c + V((-.14, -.62, -.30)), V((-.52, -.98, -.52))], .030), boxy(k.black, V((-.46, -1.02, -.53)), (.20, .11, .12), (0, 0, 25), .04)
    p = at(-62, .52, .16)
    lathe(k.guard, [(.09, -.24), (.09, .10), (.12, .13), (.12, .26), (.09, .27)], p, (0, -1, .05), 20), lathe(k.glass, [(.09, .262), (.01, .27)], p, (0, -1, .05), 20)
    # shroud, arm and two tubes folded up
    f = at(0, .56, .05)
    boxy(k.guard, f, (.42, .12, .40), (-28, 0, 0), .04), boxy(k.black, f + V((0, -.09, .10)), (.22, .16, .24), (-28, 0, 0), .03)
    h = f + V((0, -.22, .30))
    cord(k.guard, [f + V((0, -.10, .10)), h], .075), lathe(k.black, [(.07, -.30), (.07, .30)], h, (1, 0, 0), 16)
    ax = V((0, -.16, .99)).normalized()
    for s in (-1, 1):
        b = h + V((s * .18, .0, .0))
        lathe(k.guard, [(.11, -.10), (.13, -.03), (.13, .20), (.11, .23), (.11, .32), (.14, .35), (.14, .47), (.12, .485)], b, ax, 28)
        lathe(k.glass, [(.12, .475), (.07, .49), (.01, .495)], b, ax, 28), lathe(k.black, [(.085, -.17), (.10, -.10)], b, ax, 24), lathe(k.glass, [(.08, -.165), (.01, -.17)], b, ax, 20)
    # battery box and strobe behind
    boxy(k.vest, at(180, .30, .10), (.62, .24, .36), (18, 0, 0), .06), boxy(k.black, at(180, .30, .23), (.18, .04, .22), (18, 0, 0), .02)
    boxy(k.black, at(170, .88, .05), (.20, .30, .10), (-20, 0, 0), .04)
    cord(k.black, [at(180, .48, .06), at(174, .75, .04), at(120, .95, .04), at(20, .86, .04), at(4, .66, .06)], .022)


def wear_face(k, mask=None):
    face.bust, face.kit = (lambda *a: None), (lambda: k)
    getattr(face, mask)() if mask else cloth_head(k)


UP = joints.UP                                                # chest, arms and head sit this much higher than their numbers say: a longer stomach


def lift(old):
    """raises everything that was built after old = set(bpy.data.objects)"""
    for o in set(bpy.data.objects) - old:
        if not o.parent:
            o.location.z += UP
    bpy.context.view_layer.update()


def survivor(k, mask=None, done=lambda group: None):
    """done(group) is called whenever a group of objects is complete: Face, Head, Torso, then Arm and Leg of each side"""
    old = set(bpy.data.objects)
    wear_face(k, mask)
    lift(old)
    done('Face')
    old = set(bpy.data.objects)
    helmet(k)
    lift(old)
    done('Head')
    old = set(bpy.data.objects)
    # combat shirt under the vest, neck cloth, trousers
    T = Sleeve(k.shirt, [(0, .10, -1.02, .74, .74), (0, .12, -1.45, 1.02, .80), (0, .13, -1.85, 1.62, .88), (0, .10, -2.5, 1.74, .98), (0, .08, -3.4, 1.52, .92), (0, .08, -4.4, 1.38, .87), (0, .08, -4.4 - UP, 1.30, .84), (0, .08, -5.1 - UP, 1.34, .88)], .05, (1, 5), 2.3, 1., 180, .07)
    Sleeve(k.shemagh, [(0, .06, -.80, .74, .80), (0, .06, -1.02, .84, .90), (0, .07, -1.28, .92, .94), (0, .10, -1.50, 1.02, .90)], .085, (1, 2), 2., 7., 140, .1)
    # plate carrier: band round the sides, a plate in front and behind
    C = Sleeve(k.vest2, [(0, .08, -2.95, 1.60, 1.04), (0, .08, -3.3, 1.60, 1.04), (0, .08, -4.0, 1.50, 1.00), (0, .08, -4.12, 1.48, .98)], .012, (), 2.5, 2., 140, .10)
    for z in (-3.10, -3.40, -3.70, -3.98):
        for s in (-1, 1):
            strap(C, k.web, [(s * a, (-2.95 - z) / 1.17 * 3 if z > -2.95 else {-3.10: .43, -3.40: 1.14, -3.70: 1.57, -3.98: 1.97}[z]) for a in (48, 90, 132)], .13, .07, .03)
    F, B = V((0, -1.05, -2.95)), V((0, 1.18, -2.90))
    for c, s in ((F, -1), (B, 1)):
        n = 10                                              # shield-shaped plate bag, a little curved round the body
        rows = [(-1.12, .86), (-1.02, .98), (-.6, 1.02), (.35, 1.02), (.70, .90), (1.02, .66), (1.10, .58)]
        vs = [c + V((x * w, s * (.17 - .16 * x * x * w * w), z)) for z, w in rows for x in [i / n * 2 - 1 for i in range(n + 1)]]
        o = obj('plate', vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(rows) - 1) for i in range(n)], k.vest, .30, 0, .07)
        edge = [c + V((x * w, s * (.33 - .16 * x * x * w * w), z)) for x, w, z in [(1, w, z) for z, w in rows] + [(-1, w, z) for z, w in reversed(rows)]]
        cord(k.vest2, edge + edge[:1], .035)
        for i in range(6):                                  # loops for pouches
            z = -.95 + .30 * i
            w = .93 if z < .4 else .78
            band(k.web, [c + V((x * w, s * (.345 - .16 * x * x * w * w), z)) for x in (-1, -.5, 0, .5, 1)], .13, .03, c - V((0, s * 3, 0)), 5)
    for s in (-1, 1):
        band(k.vest, [(s * .52, -1.22, -1.95), (s * .66, -.98, -1.52), (s * .74, -.35, -1.20), (s * .76, .35, -1.17), (s * .70, 1.02, -1.45), (s * .54, 1.36, -1.90)], .46, .13, (s * .5, .1, -2.6))
        band(k.web, [(s * .52, -1.30, -1.95), (s * .66, -1.08, -1.46), (s * .75, -.36, -1.10), (s * .77, .35, -1.07), (s * .71, 1.10, -1.40), (s * .54, 1.46, -1.90)], .16, .03, (s * .5, .1, -2.6))
        boxy(k.black, (s * .60, -1.20, -1.62), (.34, .09, .20), (-42, 0, s * 8), .03)
    # in front: three magazines, a chest pouch with a patch, radio, dosimeter, tourniquet
    for i in (-1, 0, 1):
        p = V((i * .64, -1.58 + .05 * abs(i), -3.55))
        boxy(k.vest, p, (.56, .30, .84), (0, 0, i * 6), .06), magazine(k, p + V((0, .0, .50)), i * 6)
        band(k.black, [p + V((-.10, -.16, .22)), p + V((-.02, -.17, .55)), p + V((0, .0, .84)), p + V((.02, .14, .60))], .07, .03, p)
        boxy(k.vest2, p + V((0, -.16, -.12)), (.40, .04, .34), (0, 0, i * 6), .015)
    pouch(k.vest, k.vest2, (.12, -1.50, -2.42), .98, .54, .20, 0, k, False)
    boxy(k.shirt, (.12, -1.625, -2.34), (.62, .03, .22), bev=.01), boxy(k.badge, (-.22, -1.63, -2.55), (.24, .03, .16), bev=.01)
    p = V((-.98, -1.22, -2.45))
    boxy(k.vest2, p, (.40, .34, .62), (0, 0, -22), .05), boxy(k.black, p + V((0, 0, .32)), (.32, .24, .40), (0, 0, -22), .04)
    lathe(k.black, [(.045, 0), (.04, .1), (.022, .14), (.018, .98), (.03, 1.0)], p + V((-.08, .03, .5)), (-.10, .10, 1), 12), lathe(k.steel, [(.05, 0), (.045, .08)], p + V((.08, 0, .5)), (0, 0, 1), 14)
    cord(k.black, [p + V((.08, -.05, .5)), p + V((.30, -.18, .75)), V((-.50, -1.20, -1.50)), V((-.70, -.62, -1.08)), V((-.84, .02, -.62))], .026)
    p = V((.86, -1.40, -2.35))
    boxy(k.dark, p, (.36, .18, .52), (0, 0, 18), .05), boxy(k.glow, p + V((.03, -.095, .09)), (.24, .04, .16), (0, 0, 18), .01), lathe(k.steel, [(.05, 0), (.04, .05)], p + V((.03, -.09, -.13)), (.3, -1, 0), 14)
    boxy(k.black, (-.72, -1.42, -2.02), (.52, .10, .13), (0, 24, -8), .03), boxy(k.badge, (-.58, -1.45, -1.95), (.14, .12, .14), (0, 24, -8), .02)
    # behind: a flat assault pack on the plate
    boxy(k.camo2, (0, 1.72, -2.86), (1.72, .56, 2.02), (0, 0, 0), .20), boxy(k.vest, (0, 1.70, -1.95), (1.60, .60, .34), (-8, 0, 0), .13)
    boxy(k.camo2, (0, 2.03, -3.22), (1.40, .24, 1.05), (0, 0, 0), .11), boxy(k.camo2, (0, 2.00, -2.36), (1.24, .16, .50), (0, 0, 0), .07)
    cord(k.black, [(x, 2.155, -2.80 - .10 * x * x) for x in [i / 10 * 1.2 - .6 for i in range(11)]], .020), cord(k.black, [(x, 2.09, -2.16) for x in (-.52, 0, .52)], .020)
    for x in (-.55, .55):
        band(k.web, [(x, 1.62, -1.72), (x, 2.02, -1.95), (x, 2.17, -2.75), (x, 2.17, -3.55), (x, 1.98, -3.86)], .13, .035, (x, 1., -2.8)), boxy(k.black, (x, 2.17, -2.62), (.21, .07, .15), bev=.02)
    band(k.web, [(-.16, 1.95, -1.78), (0, 2.02, -1.60), (.16, 1.95, -1.78)], .12, .05, (0, 1., -1.9))
    lathe(k.shirt, [(.02, -.86), (.20, -.84), (.235, -.70), (.235, .70), (.20, .84), (.02, .86)], (0, 1.62, -4.12), (1, 0, 0), 32)       # rolled jacket under it
    for x in (-.5, .5):
        ring(k.web, (x, 1.62, -4.12), (1, 0, 0), .245, .035)
    lift(old)
    Sleeve(k.camo, [(0, .08, -4.80, 1.36, .90), (0, .08, -5.3, 1.46, .98), (0, .08, -5.75, 1.50, 1.00), (0, .08, -6.15, 1.30, .92), (0, .08, -6.42, .80, .62)], .05, (2,), 2.4, 4., 160, .07)
    # belt with what hangs on it
    P = Sleeve(k.vest2, [(0, .08, -4.70, 1.45, 1.00), (0, .08, -4.86, 1.47, 1.02), (0, .08, -5.02, 1.48, 1.03)], .008, (), 2.4, 3., 140, .10)
    strap(P, k.web, [(a, 1.) for a in range(0, 361, 20)], .20, .07, .04, 6)
    boxy(k.black, P.at(0, 1., .10), (.46, .10, .28), bev=.04), boxy(k.steel, P.at(0, 1., .16), (.18, .05, .16), bev=.02)
    for a, w, h, d, m in ((-34, .42, .62, .28, k.vest), (-54, .42, .62, .28, k.vest), (40, .34, .56, .26, k.black), (66, .62, .72, .34, k.vest), (128, .80, .70, .40, k.vest), (-140, .74, .62, .36, k.vest2)):
        q = P.at(a, 1.3, .10 + d / 2)
        n = P.at(a, 1.3, 1.) - P.at(a, 1.3, 0)
        pouch(m, k.vest2 if m != k.vest2 else k.vest, q, w, h, d, math.degrees(math.atan2(n.x, -n.y)), k, w > .4)
    done('Torso')
    # arms
    for s in (-1, 1):
        old = set(bpy.data.objects)
        up = Sleeve(k.camo, [(s * 1.18, .10, -1.56, .22, .34), (s * 1.50, .10, -1.72, .50, .56), (s * 1.88, .10, -2.15, .60, .62), (s * 2.12, .08, -2.95, .52, .55), (s * 2.32, .04, -3.85, .43, .46), (s * 2.41, -.06, -4.38, .42, .44)], .05, (2, 4, 5), 2., 3. + s, 90, .05, True)
        lo = Sleeve(k.camo, [(s * 2.40, -.04, -4.15, .42, .45), (s * 2.49, -.16, -4.8, .41, .44), (s * 2.58, -.32, -5.5, .33, .36), (s * 2.62, -.40, -5.95, .30, .32)], .045, (0, 1), 2., 8. + s, 90, .05, True)
        o = s * 78
        patch(up, k.vest2, k.thread, o - 34, o + 34, 2.15, 2.95, .02, False), patch(up, k.badge if s > 0 else k.shirt, k.thread, o - 20, o + 20, 2.34, 2.76, .05, False)
        # elbow guard
        G = [(b, t) for t in (.10, .35, .7, 1.0) for b in (-52, -26, 0, 26, 52)]
        obj('guard', [lo.at(180 + b, t, .09 - .05 * (abs(b) / 52) ** 2) for b, t in G], [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in range(3) for i in range(4)], k.guard, .07, 1)
        for t in (.22, .92):
            strap(lo, k.black, [(a, t) for a in range(0, 361, 30)], .11, .035, .03, 5)
        if s > 0:                                            # watch
            strap(lo, k.black, [(a, 2.45) for a in range(0, 361, 30)], .15, .04, .03, 5)
            q, n = lo.at(100, 2.45, .09), lo.at(100, 2.45, 1.) - lo.at(100, 2.45, 0)
            lathe(k.steel, [(.17, -.05), (.17, .04), (.14, .06)], q, n, 24), lathe(k.glass, [(.14, .055), (.01, .062)], q, n, 24)
        else:                                                # map case with a pen
            strap(lo, k.vest2, [(a, 1.6) for a in range(20, 161, 20)], .62, .06, .05, 5), strap(lo, k.black, [(a, 1.6) for a in range(0, 361, 30)], .10, .10, .03, 5)
        # gloves, hard knuckles
        wr = V((s * 2.62, -.40, -5.95))
        lathe(k.glove, [(.33, -.14), (.37, -.05), (.37, .12), (.32, .16)], wr, (0, 0, 1), 40), lathe(k.black, [(.385, -.02), (.385, .08)], wr, (0, 0, 1), 40)
        H = Sleeve(k.glove, [(s * 2.62, -.42, -6.0, .26, .32), (s * 2.62, -.46, -6.3, .24, .42), (s * 2.60, -.50, -6.62, .21, .42), (s * 2.58, -.52, -6.75, .15, .36)], .012, (), 2.4, s, 40, 0, True)
        obj('knuckles', [H.at(s * a, t, .06) for t in (1.35, 1.7, 2.05) for a in (52, 72, 90, 108, 128)], [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in (0, 1) for i in range(4)], k.guard, .07, 1)
        for i in range(4):
            y = -.80 + i * .205
            q = [V((s * 2.60, y, -6.62)), V((s * 2.60, y - .02, -6.88)), V((s * 2.50, y - .04, -7.12)), V((s * 2.36, y - .04, -7.24))]
            cord(k.glove, q, .108), cord(k.palm, q[2:], .114), boxy(k.guard, V((s * 2.70, y - .01, -6.80)), (.05, .13, .17), (0, 0, 0), .02)
        cord(k.glove, [V((s * 2.50, -.72, -6.15)), V((s * 2.38, -.94, -6.42)), V((s * 2.32, -1.0, -6.72))], .122)
        lift(old)
        done('Left_Arm' if s > 0 else 'Right_Arm')
    # legs: field trousers, knee pads, boots, a pistol on the right thigh
    for s in (-1, 1):
        L = Sleeve(k.camo, [(s * .80, .10, -5.55, .80, .94), (s * .87, .08, -6.3, .79, .88), (s * .95, .02, -7.3, .65, .72), (s * 1.02, -.06, -8.15, .54, .58), (s * 1.06, .06, -8.9, .53, .60), (s * 1.10, .10, -9.5, .50, .54), (s * 1.10, .10, -9.75, .44, .48)], .06, (1, 3, 5), 2.1, 5. * s, 110, .05, True)
        # knee pad: a cap with a cut across, on two straps
        for t0, t1 in ((2.52, 2.96), (3.02, 3.50)):
            G = [(b, t0 + (t1 - t0) * j / 3) for j in range(4) for b in (-48, -30, -10, 10, 30, 48)]
            obj('pad', [L.at(b, t, .13 + .05 * math.cos(math.radians(b * 1.6)) - (.07 if abs(b) > 40 else 0)) for b, t in G], [(j * 6 + i, j * 6 + i + 1, j * 6 + i + 7, j * 6 + i + 6) for j in range(3) for i in range(5)], k.guard, .10, 1)
        obj('pad', [L.at(b, t, .07) for t in (2.42, 2.8, 3.2, 3.6) for b in (-60, -30, 0, 30, 60)], [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in range(3) for i in range(4)], k.vest2, .08, 1)
        for t in (2.62, 3.40):
            strap(L, k.black, [(a, t) for a in range(0, 361, 30)], .14, .045, .03, 5)
        n = L.at(s * 90, 1.6, 1.) - L.at(s * 90, 1.6, 0)
        r = math.degrees(math.atan2(n.x, -n.y))
        if s > 0:
            pouch(k.camo2, k.camo2, L.at(88, 1.75, .11), .84, .92, .24, r, k, False)
        else:                                                # holster on a drop-leg plate
            c = L.at(-90, 1.25, .16)
            boxy(k.black, c, (.66, .10, .80), (0, 0, r), .04)
            boxy(k.guard, c + V((-.14, -.02, -.10)), (.34, .24, .92), (0, 0, r), .06), boxy(k.black, c + V((-.14, -.02, .44)), (.24, .17, .30), (0, 0, r), .03), boxy(k.black, c + V((-.15, .17, .46)), (.52, .18, .22), (62, 0, r), .04)
            band(k.web, [c + V((.02, 0, .35)), c + V((.10, 0, .75)), V((-1.52, .10, -5.0))], .20, .04, (0, .1, -5.6))
            for t in (1.05, 1.55):
                strap(L, k.black, [(a, t) for a in range(0, 361, 30)], .14, .045, .03, 5)
        x = s * 1.10
        B = Sleeve(k.boot, [(x, .12, -9.38, .54, .58), (x, .12, -9.8, .52, .56), (x, .06, -10.2, .51, .68), (x, -.14, -10.45, .53, .96), (x, -.22, -10.62, .55, 1.08)], .02, (1, 2), 2.3, 2. * s, 90, .05, True)
        lathe(k.palm, [(.55, -.07), (.60, 0), (.55, .07)], (x, .12, -9.40), (0, 0, 1), 60)
        Sleeve(k.sole, [(x, -.24, -10.56, .59, 1.13), (x, -.24, -10.66, .62, 1.16), (x, -.24, SOLE, .60, 1.13)], 0., (), 2.6, 0, 90, 0, True)
        obj('toe', [B.at(b, t, .035) for t in (2.7, 3.2, 3.7) for b in (-50, -25, 0, 25, 50)], [(j * 5 + i, j * 5 + i + 1, j * 5 + i + 6, j * 5 + i + 5) for j in (0, 1) for i in range(4)], k.palm, .04, 1)
        for i in range(5):                                   # laces
            z = .45 + i * .42
            cord(k.thread, [B.at(-16, z, .03), B.at(0, z + .12, .06), B.at(16, z + .22, .03)], .025), cord(k.thread, [B.at(16, z, .03), B.at(0, z + .12, .07), B.at(-16, z + .22, .03)], .025)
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
