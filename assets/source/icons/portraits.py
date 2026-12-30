"""The 40 player portraits (head and shoulders), modelled from the game's own kit: ../character/survivor.py and face.py.
python portraits.py [--draft] [n ...]   renders P01..P40 (or only the given ones) to portraits/
python portraits.py --finish [n ...]    only redoes the paint-over from the raw renders in HZ_TMP
python portraits.py --sheets [file]     packs them in the two Roblox sheets, and draws a numbered contact sheet to file
Needs: pip install bpy==4.2.0 numpy pillow (python 3.11)"""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'character')]
OUT = os.path.join(HERE, 'portraits')
SHEETS = os.path.join(HERE, '..', '..', '..', 'UPLOAD TO ROBLOX', 'Menu pictures')
W, H = 204, 256
TMP = os.environ.get('HZ_TMP', '/tmp/hz_portraits')

if '--sheets' not in sys.argv:
    import bpy
    from mathutils import Matrix, Vector as V, noise
    import survivor as sv
    import face
    from face import D, cord, g, head, lathe, lin, mat, obj, path, ribbon, ring, seam, shell, smooth
    from survivor import Sleeve, boxy, strap, patch

# ---------------------------------------------------------------- materials


def cloth(a, b, rough=.9, kind='weave', scale=2., bump=.6, **kw):
    return mat('c', a, b, rough, kind=kind, scale=scale, bump=bump, spec=kw.pop('spec', .2), **kw)


def camo(cols, scale=2.6, stretch=(1, 1, 1.6), hard=True):
    """blotched cloth in three or four colours"""
    m = cloth(cols[0], cols[1])
    nt = m.node_tree
    r = next(n for n in nt.nodes if n.type == 'VALTORGB')
    r.color_ramp.interpolation = 'CONSTANT' if hard else 'LINEAR'
    e = r.color_ramp.elements
    while len(e) < len(cols):
        e.new(.5)
    for i, c in enumerate(cols):
        e[i].position, e[i].color = (0 if i == 0 else .43 + .075 * (i - 1)), lin(c)
    src = r.inputs['Fac'].links[0].from_node
    src.inputs['Scale'].default_value, src.inputs['Detail'].default_value, src.inputs['Roughness'].default_value = scale, 3, .55
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = stretch
    nt.links.new(src.inputs['Vector'].links[0].from_socket, mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], src.inputs['Vector'])
    return m


def pattern(a, b, kind, scale):
    """stripes across (z) or a woven check"""
    m = cloth(a, b)
    nt = m.node_tree
    tc = next(n for n in nt.nodes if n.type == 'TEX_COORD')
    b_ = nt.nodes['Principled BSDF']
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value, mix.inputs[2].default_value = lin(a), lin(b)
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])

    def wave(src, s):
        n = nt.nodes.new('ShaderNodeMath')
        n.operation = 'MULTIPLY'
        n.inputs[1].default_value = s
        nt.links.new(src, n.inputs[0])
        q = nt.nodes.new('ShaderNodeMath')
        q.operation = 'SINE'
        nt.links.new(n.outputs[0], q.inputs[0])
        t = nt.nodes.new('ShaderNodeMath')
        t.operation = 'GREATER_THAN'
        t.inputs[1].default_value = .0
        nt.links.new(q.outputs[0], t.inputs[0])
        return t.outputs[0]
    f = wave(sep.outputs[2], scale)
    if kind == 'check':
        add = nt.nodes.new('ShaderNodeMath')
        add.inputs[1].default_value = 0
        nt.links.new(sep.outputs[0], add.inputs[0])
        h = wave(add.outputs[0], scale)
        mu = nt.nodes.new('ShaderNodeMath')
        mu.operation = 'ADD'
        mu.use_clamp = False
        nt.links.new(f, mu.inputs[0])
        nt.links.new(h, mu.inputs[1])
        hv = nt.nodes.new('ShaderNodeMath')
        hv.operation = 'MULTIPLY'
        hv.inputs[1].default_value = .5
        nt.links.new(mu.outputs[0], hv.inputs[0])
        f = hv.outputs[0]
    nt.links.new(f, mix.inputs[0])
    nt.links.new(mix.outputs[0], b_.inputs['Base Color'])
    return m


def painted(rough=.55, kind='pebble', bump=.25, sss=0.):
    """takes its colour from the vertices, a little blotched"""
    m = mat('painted', 'c8c8c8', 'ffffff', rough, kind=kind, scale=6, bump=bump, spec=.35)
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    src = b.inputs['Base Color'].links[0].from_socket
    a = nt.nodes.new('ShaderNodeVertexColor')
    a.layer_name = 'Col'
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1
    nt.links.new(src, mix.inputs[1]), nt.links.new(a.outputs[0], mix.inputs[2]), nt.links.new(mix.outputs[0], b.inputs['Base Color'])
    if sss:
        b.inputs['Subsurface Weight'].default_value, b.inputs['Subsurface Scale'].default_value = sss, .06
        b.inputs['Subsurface Radius'].default_value = (1, .35, .2)
    return m


def glow(c, s):
    m = mat('glow', c, c, .3)
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = lin(c), s
    return m


def rgb(h):
    return np.array(lin(h)[:3])


# ---------------------------------------------------------------- building blocks

def cap(m, fn, lim, solid=.05, n=180, rows=46, edge=None, r=.03, top=1.):
    """a cap over the head whose lower edge runs at height lim(azimuth in degrees, 0 = face, 180 = back); fn(d, t) is its surface, t = 0 at the edge"""
    vs = []
    for j in range(rows + 1):
        for i in range(n):
            a = 2 * math.pi * i / n
            deg = abs(math.degrees(math.atan2(math.sin(a), math.cos(a))))
            z0 = math.asin(lim(deg))
            t = j / rows * top
            p = z0 + (math.pi / 2 - .001 - z0) * t
            d = V((math.sin(a) * math.cos(p), -math.cos(a) * math.cos(p), math.sin(p)))
            vs.append(fn(d, t))
    o = obj('cap', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(rows) for i in range(n)], m, solid)
    if edge:
        cord(edge, vs[:n] + vs[:2], r)
    return vs[:n]


def steps(*pts):
    """smooth curve through (degrees, height) points"""
    def f(x):
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if x <= b:
                return u + (v - u) * smooth(a, b, x)
        return pts[-1][1]
    return f


def strands(m, fn, keep, count, length, grow, r=.008, wild=.3, seed=1, seg=4, box=None):
    """hair or fur: tapered strands rooted on fn(d); grow(d) is the way they lie"""
    R = random.Random(seed)
    vs, fs, made = [], [], 0
    for _ in range(count * 40):
        if made >= count:
            break
        d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        if box:
            d = V((R.uniform(box[0], box[1]), 0, R.uniform(box[2], box[3])))
            if d.x ** 2 + d.z ** 2 > .98:
                continue
            d = D(d.x, d.z)
        if not keep(d):
            continue
        made += 1
        p = fn(d)
        v = V(grow(d)) + V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))) * wild
        v.normalize()
        L = length * R.uniform(.55, 1.15)
        drop = V((0, 0, -1)) * .25 * L
        side = v.orthogonal().normalized()
        up = v.cross(side)
        b0 = len(vs)
        for k in range(seg + 1):
            t = k / seg
            c = p + v * L * t + drop * t * t
            w = r * (1 - .8 * t)
            for q in range(3):
                an = q * 2.094
                vs.append(c + (side * math.cos(an) + up * math.sin(an)) * w)
        for k in range(seg):
            for q in range(3):
                fs.append((b0 + k * 3 + q, b0 + k * 3 + (q + 1) % 3, b0 + k * 3 + 3 + (q + 1) % 3, b0 + k * 3 + 3 + q))
    return obj('strands', vs, fs, m)


def comb(m, keep, count, length, flow, off=.05, lift=0., r=.011, hang=-.9, seed=1, seg=7, wild=.18, box=None):
    """hair that lies along the head in locks and hangs straight below height hang"""
    R = random.Random(seed)
    vs, fs, made = [], [], 0
    while made < count:
        d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        if not keep(d):
            continue
        made += 1
        lock = noise.noise_vector(d * 5.) * .55
        L, o, e = length * R.uniform(.6, 1.1) / seg, off + R.uniform(-.02, .035) + .05 * noise.noise(d * 9.), V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))) * wild
        p, P = head(d, o - .03), []
        for k in range(seg + 1):
            P.append(p)
            t = (k + 1) / seg
            if p.z > hang:
                v = V(flow(d)) + lock + e
                v = (v - d * v.dot(d)).normalized()
                d = (d + v * L).normalized()
                p = head(d, o + lift * t)
            else:
                p = p + V((lock.x * .25, lock.y * .25, -1)) * L
        b0 = len(vs)
        for k, c in enumerate(P):
            w = r * (1 - .7 * k / seg)
            t = (P[min(k + 1, seg)] - P[max(k - 1, 0)]).normalized()
            side = t.cross(d).normalized()
            up = t.cross(side)
            vs += [c + side * w, c + up * w, c - side * w]
        fs += [(b0 + k * 3 + q, b0 + k * 3 + (q + 1) % 3, b0 + k * 3 + 3 + (q + 1) % 3, b0 + k * 3 + 3 + q) for k in range(seg) for q in range(3)]
    return obj('hair', vs, fs, m)


def hairmat(a, b):
    return mat('hair', a, b, .55, kind='plain', scale=7, bump=0., spec=.35)


# ---------------------------------------------------------------- bare faces

def features(d, nose=1., jaw=0., gaunt=0., age=0., brow=0.):
    """the head form of face.py with a mouth, cheeks and nostrils"""
    x, y, z = d
    p = head(d)
    if y < .3:
        f = smooth(.1, .7, -y)
        push = (nose - 1) * .16 * g(x, z, 0, -.10, .09, .16) + .05 * nose * (g(x, z, .085, -.165, .04, .04) + g(x, z, -.085, -.165, .04, .04)) \
            + .035 * g(x, z, 0, -.36, .13, .022) + .042 * g(x, z, 0, -.435, .11, .026) - .045 * g(x, z, 0, -.395, .17, .011) - .03 * g(x, z, 0, -.50, .12, .03) \
            - .012 * g(x, z, 0, -.28, .025, .04) + brow * .07 * g(x, z, 0, .19, .42, .05) \
            - (.05 + .08 * gaunt) * (g(x, z, .43, -.34, .10, .16) + g(x, z, -.43, -.34, .10, .16)) \
            - (.012 + .035 * age) * sum(g(x - s * (.17 + (-.18 - z) * .45), 0, 0, 0, .018, 1) * smooth(-.45, -.36, z) * smooth(-.12, -.2, z) for s in (-1, 1)) \
            - .022 * age * (g(x, z, 0, .33, .4, .012) + g(x, z, 0, .40, .36, .012) + g(x, z, 0, .47, .3, .012)) \
            - .02 * age * (g(x, z, .27, -.05, .12, .02) + g(x, z, -.27, -.05, .12, .02))
        p.y -= push * f
    k = smooth(-.15, -.5, z) * smooth(-1., -.72, z)
    p.x *= 1 + (.05 + jaw) * .20 * k - .13 * smooth(-.35, -.85, z) * smooth(.2, -.4, y)
    return p


def bare(k, tone='9a6a50', eye='4a5a60', stubble=0., dirt=.3, lips=.35, scar=None, ears=True, eyes_=True, brows='2a1c12', browup=0., paint=None, look=0., lid=.0, **shape):
    fn = lambda d: features(d, **shape)
    k.face = fn
    base, red, dark, soot = rgb(tone), np.array((.42, .13, .10)), np.array((.10, .08, .08)), np.array((.05, .042, .035))

    def col(d):
        x, y, z = d
        c = base * (1.12 + .16 * noise.noise(d * 3))
        f = smooth(0, .5, -y)
        c = c + (red - c) * f * (.16 * (g(x, z, .36, -.13, .17, .11) + g(x, z, -.36, -.13, .17, .11)) + .22 * g(x, z, 0, -.12, .09, .10))
        c = c + (red * .75 - c) * f * min(1, lips * 1.6 * (g(x, z, 0, -.36, .14, .024) + g(x, z, 0, -.43, .12, .03)))
        c = c * (1 - .75 * f * g(x, z, 0, -.395, .16, .010)) * (1 - .8 * f * (g(x, z, .055, -.20, .022, .016) + g(x, z, -.055, -.20, .022, .016)))
        c = c * (1 - .45 * f * (g(x, z, .25, .06, .16, .09) + g(x, z, -.25, .06, .16, .09)))
        c = c * (1 - .45 * smooth(-.60, -.84, z))
        s = stubble * smooth(-.18, -.34, z + .10 * noise.noise(d * 5) + .22 * smooth(.35, .7, abs(x)) * -1) * smooth(.35, -.1, y) * (1 - .8 * g(x, z, 0, -.40, .14, .06))
        s = max(s, stubble * .9 * f * g(x, z, 0, -.28, .16, .035))
        c = c + (dark - c) * min(.8, s * .75)
        n = noise.noise(d * 2.3 + V((9, 2, 5))) + .5 * noise.noise(d * 6.)
        c = c + (soot - c) * min(.75, max(0, n + .1) * dirt * .8)
        if scar:
            for (x0, z0), (x1, z1) in scar:
                q = max(0, min(1, ((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2)))
                e = math.hypot(x - x0 - q * (x1 - x0), z - z0 - q * (z1 - z0))
                c = c + (np.array((.55, .22, .19)) - c) * f * .9 * math.exp(-(e / .02) ** 2)
        if paint:
            c = paint(d, c, f)
        return c
    skinshell(fn, col, painted(.5, sss=.12), lambda d: d.z > -.93)
    if ears:
        for s in (-1, 1):
            m = mat('ear', tone, tone, .55, kind='pebble', bump=.2)
            c = fn(V((s, .12, -.02))) + V((s * .05, 0, 0))
            pts = []
            for i in range(25):
                a = math.radians(-70 + 300 * i / 24)
                pts.append(c + V((s * (.07 - .05 * math.cos(a)), .13 * math.cos(a) * (1 if math.sin(a) > 0 else .7) + .03, .20 * math.sin(a) + .02)))
            cord(m, pts, .032)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=c + V((0, .02, 0)), scale=(.05, .12, .19), segments=24, ring_count=16)
            bpy.context.object.data.materials.append(m), bpy.ops.object.shade_smooth()
    if eyes_:
        eyes(k, fn, tone, eye, look, lid, brows, browup)


def skinshell(fn, col, m, keep, n=420, solid=0.):
    o = shell(m, fn=fn, keep=keep, n=n, solid=solid)
    # colours by direction, found again from the grid of shell()
    rows, seen, L = n // 2, set(), []
    for j in range(rows):
        for i in range(n):
            th, ph = (i + .5) / n * 2 * math.pi, -math.pi / 2 + math.pi * (j + .5) / rows
            if keep(V((math.sin(th) * math.cos(ph), -math.cos(th) * math.cos(ph), math.sin(ph)))):
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    if (a % n, b) not in seen:
                        seen.add((a % n, b))
                        th2, ph2 = (a % n) / n * 2 * math.pi, -math.pi / 2 + math.pi * b / rows
                        L.append(V((math.sin(th2) * math.cos(ph2), -math.cos(th2) * math.cos(ph2), math.sin(ph2))))
    at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.array([(*np.clip(col(d), 0, 1), 1) for d in L], dtype=np.float32).ravel())
    return o


def eyes(k, fn, tone, eye='4a5a60', look=0., lid=0., brows='2a1c12', browup=0., only=(-1, 1)):
    eyew, iris = mat('eyew', '8d8880', 'a9a49a', .22), mat('iris', eye, eye, .12, scale=9)
    skin = mat('lid', tone, tone, .5, kind='pebble', bump=.15)
    hm = hairmat(brows, brows) if brows else None
    for s in only:
        c = head(D(s * .25, .062), -.066)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.088, location=c, segments=32)
        bpy.context.object.data.materials.append(eyew), bpy.ops.object.shade_smooth()
        f = V((look, -1, 0)).normalized()
        lathe(iris, [(.041, 0), (.030, .008), (.004, .011)], c + f * .080, f, 32)
        lathe(k.rubber, [(.018, 0), (.002, .006)], c + f * .091, f, 24)
        for up, w in ((1, .026), (-1, .018)):
            h = (.030 - lid * .03) if up > 0 else -.043
            seam(skin, [D(s * .11, .060), D(s * .19, .066 + h), D(s * .31, .066 + h), D(s * .41, .068)], -.004, w)
            if up > 0:                                        # lashes
                seam(k.rubber, [D(s * .12, .050), D(s * .19, .045 + h), D(s * .31, .045 + h), D(s * .40, .052)], .012, .008)
        if hm:
            for i in range(60):
                q = i / 59
                x = .115 + .335 * q
                z = .165 + .035 * math.sin(q * 2.6) + browup * (q - .4) * .2 + random.uniform(-.014, .014)
                p = fn(D(s * x, z))
                cord(hm, [p, p + V((s * .05, -.012, .018 - .03 * q))], .007)


def beard(k, a, b, kind='full', length=.25, count=5000, r=.009):
    m, fn = hairmat(a, b), k.face
    mouth = lambda d: ((d.x / .17) ** 2 + ((d.z + .405) / .062) ** 2) < 1

    def full(d):
        x, y, z = d
        top = -.22 - .10 * smooth(.16, .34, abs(x)) + .36 * smooth(.58, .86, abs(x))
        return y < .25 and -.93 < z < top and not mouth(d) and not (abs(x) < .16 and z > -.235)
    keep = {'full': full, 'goatee': lambda d: d.y < 0 and abs(d.x) < .23 and -.84 < d.z < -.475,
            'moustache': lambda d: d.y < 0 and abs(d.x) < .25 and -.355 - .28 * max(0, abs(d.x) - .13) < d.z < -.235 - .12 * abs(d.x)}[kind]
    if kind == 'full':                                        # beard along the jaw, moustache over the lip
        comb(m, keep, count, length + .12, lambda d: V((d.x * .3, 0, -1)), .045, .05, r * 1.1, -.72, wild=.25)
        strands(m, fn, lambda d: d.y < 0 and abs(d.x) < .23 and -.345 - .3 * max(0, abs(d.x) - .13) < d.z < -.235 - .1 * abs(d.x), 1300, .13, lambda d: V((d.x * 6, -.5, -.7)), r, .2, 3, box=(-.3, .3, -.5, -.2))
        return
    if kind == 'goatee':
        beard(k, a, b, 'moustache', .09, 1500)
    if kind == 'moustache':
        grow = lambda d: V((d.x * 6, -.55, -.75))
    else:
        grow = lambda d: V((d.x * .5, -.35, -1.)) + d * .25
    strands(m, fn, keep, count, length, grow, r, .22, 3, box=(-.3, .3, -.9, -.2) if kind != 'full' else None)


def hair(k, a, b, style='short', count=9000):
    m, fn = hairmat(a, b), (lambda d: head(d, .01))
    line = lambda d: d.z > (.50 - .12 * smooth(.2, .5, abs(d.x)) if d.y < -.35 else .22 if d.y < -.1 else -.02 if d.y < .15 else -.45)
    burn = lambda d: line(d) or (abs(d.x) > .82 and -.12 < d.z and -.42 < d.y < -.1)
    under = lambda o: shell(m, fn=lambda d: head(d, o + .02 * noise.noise(d * 7)), keep=line, n=260, solid=.01)
    if style == 'buzz':
        strands(m, fn, burn, count * 2, .05, lambda d: d, .007, .3)
    elif style == 'short':                                    # side parting
        under(.02), comb(m, burn, 9000, .26, lambda d: V((1 if d.x > -.35 else -.6, .25, .0 if d.z > .5 else -1.)), .06, .03)
    elif style == 'messy':
        under(.04), comb(m, burn, 9000, .55, lambda d: V((d.x * .8, -.8 if d.z > .55 else .2, -.5)), .08, .10, wild=.45)
    elif style == 'back':
        under(.03), comb(m, burn, 9000, .6, lambda d: V((d.x * .1, 1, .25 if d.y < 0 else -.7)), .055, .02, wild=.08)
        strands(m, lambda d: V((0, 1.10, .22)) + d * .10, lambda d: True, 1400, .85, lambda d: V((d.x * .3, .25, -1)), .012, .1)
    elif style == 'mohawk':
        strands(hairmat('17110e', '2a201b'), fn, burn, count * 2, .04, lambda d: d, .007, .3)
        strands(m, fn, lambda d: abs(d.x) < .12 and d.z > .1 and (d.y > -.86), 5000, .55, lambda d: d + V((0, .25, .25)), .012, .10)
    elif style in ('long', 'bob'):                            # parted in the middle, falling beside the face
        q = style == 'long'
        under(.04)
        comb(m, line, 11000, 1.75 if q else 1.15, lambda d: V(((1 if d.x > 0 else -1) * (.9 if d.z > .35 else .1), .55 if d.y < .1 else .2, -.9)), .085, .02, .012, .12 if q else -.25, seg=12, wild=.08)


# ---------------------------------------------------------------- covered faces

def rag_goggles(k):
    sv.wear_face(k)


def worn(mask):
    def f(k):
        sv.wear_face(k, mask)
    return f


def scarf_up(k, m, top=-.17, lift=0.):
    """a cloth pulled over mouth and nose"""
    def s(d):
        x, y, z = d
        f = .05 * math.sin(z * 30 + x * x * 9 + 1.5 * noise.noise(d * 2. + V((lift, 0, 0)))) * smooth(-.18, -.5, z) + .035 * noise.noise(d * 4.5)
        return head(d, .09 + f + smooth(-.55, -.95, z) * .24)
    edge = lambda x: top + .07 * math.exp(-(x / .16) ** 2) - .04 * x * x + .18 * smooth(.6, .95, abs(x))
    shell(m, fn=s, keep=lambda d: -.95 < d.z < edge(d.x) and d.y < .45, solid=.035)
    cord(m, [s(D(x, edge(x))) for x in [i / 40 * 1.8 - .9 for i in range(41)]], .026)
    for q in (-1, 1):
        ribbon(m, [D(q * .88, -.12), V((q, .1, .0)), D(q * .6, .02, True), V((0, 1, .0))], .22, .07)


def balaclava(k, tone='8a5f4a', eye='5b7a86', holes=3, paint=None, mat_=None, look=0.):
    """knitted balaclava with separate eye (and mouth) holes over a real face"""
    bare(k, tone, eye, ears=False, brows=None, look=look, dirt=.1)
    m = mat_ or k.wool
    hole = lambda d: d.y < 0 and (((abs(d.x) - .25) / .175) ** 2 + ((d.z - .066) / .095) ** 2 < 1 or holes == 3 and (d.x / .20) ** 2 + ((d.z + .40) / .085) ** 2 < 1)
    fn = lambda d: features(d) + d * (.045 + .012 * noise.noise(d * 5))
    if paint:
        skinshell(fn, paint, painted(.9, 'knit', .5), lambda d: d.z > -.9 and not hole(d), 420, .02)
    else:
        shell(m, fn=fn, keep=lambda d: d.z > -.9 and not hole(d), n=420, solid=.02)
    rings = [[D(s * .25 + .175 * math.cos(t), .066 + .095 * math.sin(t)) for t in [i / 28 * 2 * math.pi for i in range(29)]] for s in (-1, 1)]
    if holes == 3:
        rings.append([D(.20 * math.cos(t), -.40 + .085 * math.sin(t)) for t in [i / 28 * 2 * math.pi for i in range(29)]])
    for r in rings:
        cord(k.wool2, [fn(d) + d * .012 for d in r], .022)


def skull(d):
    x, y, z = d
    bone, ink = np.array((.52, .49, .41)), np.array((.018, .018, .018))
    f = smooth(-.05, .3, -y)
    c = bone * (1 + .35 * noise.noise(d * 5))
    b = 0
    b = max(b, g(x, z, .25, .06, .20, .15) ** .35 if (abs(x) - .25) ** 2 / .05 + (z - .06) ** 2 / .026 < 1 else 0)
    b = max(b, 1 if abs(x) < .09 * smooth(.02, -.18, z) and z > -.21 else 0)
    if abs(x) < .40 and -.52 < z < -.27:
        b = max(b, 1 if abs(z + .395) < .013 or abs(math.sin(x * 30)) < .22 else 0)
    b = max(b, 1 if .36 + .1 * (z + .3) < abs(x) < .62 and -.5 < z < -.17 + .1 * abs(x) else 0, smooth(.62, .72, abs(x)), smooth(.62, .74, z), smooth(-.68, -.76, z))
    if (abs(x) - .25) ** 2 / .05 + (z - .06) ** 2 / .026 < 1:
        b = 1
    return ink + (c - ink) * (1 - b) * f


def halfmask(k, rubber, disc, tone_eyes=None):
    """rubber half mask with two flat round filters"""
    cup = lambda d: head(d, .05 + .20 * g(d.x, d.z, 0, -.34, .27, .24))
    lim = lambda x: .30 - .10 * abs(x)
    ins = lambda d: d.y < 0 and (d.x / .50) ** 2 + ((d.z + .34) / lim(d.x)) ** 2 < 1
    shell(rubber, fn=cup, keep=ins, solid=.04, n=420)
    rim = [D(.50 * math.cos(t), -.34 + lim(.5 * math.cos(t)) * math.sin(t)) for t in [i / 48 * 2 * math.pi for i in range(49)]]
    cord(rubber, [cup(d) for d in rim], .032)
    a = V((0, -1, -.2)).normalized()
    c = cup(D(0, -.36))
    lathe(k.dark, [(.13, -.05), (.13, .06), (.10, .09)], c, a, ribs=(20, .05))
    for s in (-1, 1):
        p, ax = cup(D(s * .30, -.38)), V((s * .75, -.62, -.18)).normalized()
        lathe(k.dark, [(.13, -.08), (.12, .10)], p, ax)
        lathe(disc, [(.27, .09), (.30, .12), (.30, .20), (.27, .23), (.01, .24)], p, ax)
        ring(k.dark, p + ax * .16, ax, .302, .014)
        ribbon(k.strap, [D(s * .45, -.25), V((s, .0, .02)), D(s * .5, .2, True), V((0, 1, .25))], .06, .06)
        ribbon(k.strap, [D(s * .45, -.45), V((s, .05, -.42)), V((0, 1, -.35))], .06, .06)


def gp5(k, rubber, can, side=False, lens=None):
    """the pull-over rubber mask with round glasses"""
    fn = lambda d: features(d, nose=.6) + d * (.06 + .012 * noise.noise(d * 3)) + V((0, -.16 * g(d.x, d.z, 0, -.38, .24, .2) * smooth(0, .5, -d.y), 0))
    shell(rubber, fn=fn, keep=lambda d: d.z > -.93, n=360)
    for s in (-1, 1):
        a = V((s * .28, -1, .02)).normalized()
        c = fn(D(s * .31, .08))
        lathe(rubber, [(.25, -.14), (.24, .02), (.22, .05)], c, a)
        lathe(k.metal, [(.205, .02), (.215, .075), (.19, .09), (.17, .07)], c, a)
        lathe(lens or k.glass, [(.18, .055), (.16, .07), (.01, .085)], c, a, bev=0)
        seam(rubber, [D(s * .12, .30), D(s * .4, .33), D(s * .66, .18), D(s * .70, -.1), D(s * .5, -.4)], .085, .022)
    a = V((0, -1, -.30)).normalized()
    c = fn(D(0, -.42))
    lathe(rubber, [(.24, -.12), (.21, .05)], c, a)
    lathe(k.metal, [(.20, .03), (.205, .09), (.17, .11)], c, a, ribs=(30, .03))
    if side:                                                  # hose down to a bag
        pts = [c + a * .1, c + V((0, -.35, -.35)), c + V((.05, -.32, -.8)), c + V((.12, -.12, -1.3)), c + V((.2, -.05, -2.2))]
        P = [V(sv.lerp([(*p, 0, 0) for p in pts], i / 60 * 3.999)[:3]) for i in range(61)]
        cord(can, P, .13)
        for i in range(0, 60):
            q = (P[i + 1] - P[i]).normalized()
            ring(can, P[i], q, .145, .022)
    else:
        face.filter_can(k, c + a * .22, a, .29, can)


def plate(m, k, z0=-1.02, z1=.62, window=None, rust=None, wide=1.0):
    """a bent sheet in front of the face; window = (half width, z low, z high)"""
    n, r = 60, 44

    def at(u, v, o=0.):
        z = z0 + (z1 - z0) * v
        w = wide * (1 - .30 * smooth(.45, 0, v) - .04 * smooth(.8, 1, v))
        a = u * 1.25
        return V((math.sin(a) * (1.0 * w + o), -.02 - math.cos(a) * (1.18 * w ** .5 + o) - .10 * math.exp(-(u / .22) ** 2) * smooth(.7, .3, v), z))
    vs = [at(i / n * 2 - 1, j / r) for j in range(r + 1) for i in range(n + 1)]
    obj('plate', vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(r) for i in range(n)], m, .05)
    rim = [at(i / 40 * 2 - 1, 0) for i in range(41)] + [at(1, j / 40) for j in range(41)] + [at(1 - i / 40 * 2, 1) for i in range(41)] + [at(-1, 1 - j / 40) for j in range(41)]
    cord(m, rim, .035)
    if window:
        w, lo, hi = window
        q = lambda z: (z - z0) / (z1 - z0)
        G = [at(-w + 2 * w * i / 20, q(lo + (hi - lo) * j / 8), .04) for j in range(9) for i in range(21)]
        obj('window', G, [(j * 21 + i, j * 21 + i + 1, (j + 1) * 21 + i + 1, (j + 1) * 21 + i) for j in range(8) for i in range(20)], k.glass, .02)
        fr = [G[i] for i in range(21)] + [G[j * 21 + 20] for j in range(9)] + [G[8 * 21 + 20 - i] for i in range(21)] + [G[(8 - j) * 21] for j in range(9)]
        cord(k.dark, fr, .04)
    return at


def bandages(k, m, whole=True):
    if whole:
        shell(m, .03, .02, lambda d: d.z > -.9 and not (d.y < 0 and (d.x / .50) ** 2 + ((d.z - .07) / .11) ** 2 < 1), .02, 300)
        rows = [(.36, .46, .2), (.44, .36, -.1), (.58, .50, .3), (.74, .66, -.2), (-.16, -.12, .1), (-.28, -.20, -.2), (-.40, -.34, .2), (-.54, -.42, -.1), (-.66, -.60, .1)]
    else:
        rows = [(.38, .34, .1), (.48, .50, -.1), (.58, .40, .15), (.40, .54, .0)]
    for i, (a, b, c) in enumerate(rows):
        r = lambda z: math.sqrt(1 - z * z)
        ring_ = [V((math.sin(t) * r(z), -math.cos(t) * r(z), z)) for t, z in [(j / 16 * 2 * math.pi, max(-.9, min(.95, (a + b) / 2 + (a - b) / 2 * math.sin(j / 16 * 2 * math.pi) + c * .2 * math.cos(j / 16 * 2 * math.pi)))) for j in range(17)]]
        ribbon(m, ring_, .20, (.06 if whole else .15) + .012 * (i % 3), .02)


def wrap(k, m, turban=True, slot=(.72, .175)):
    """a shemagh round the whole head, only the eyes free"""
    def s(d):
        x, y, z = d
        w = .05 * (1 - 2 * abs(noise.noise(V((x * 1.5 + z * 3, y * 1.5, z * 4.5 - x * 2))))) + .035 * math.sin(z * 22 + x * 5 + 2 * noise.noise(d * 2))
        return head(d, .15 + w + .20 * smooth(-.5, -.95, z) + .10 * smooth(.3, .6, z) * turban)
    hole = lambda d: d.y < 0 and (d.x / slot[0]) ** 2 + ((d.z - .07) / slot[1]) ** 2 < 1
    shell(m, fn=s, keep=lambda d: d.z > -.95 and not hole(d), solid=.05, n=340)
    cord(m, [s(D(slot[0] * math.cos(t), .07 + slot[1] * math.sin(t))) for t in [i / 48 * 2 * math.pi for i in range(49)]], .05)
    for a, b, o in ((.42, .62, .24), (.60, .40, .26)):
        ribbon(m, [D(-.8, a), D(0, (a + b) / 2 + .05), D(.8, b), D(.3, b, True), D(-.5, a, True), D(-.8, a)], .20, o, .05)


# ---------------------------------------------------------------- eyewear and small things

def goggles(k, frame, glass, z=.10, off=.10, fn=None, strapm=None, r=1.):
    fn = fn or (lambda d: head(d, off))
    for s in (-1, 1):
        d = D(s * .31, z)
        c, a = fn(d), (V((s * .24, -1, .02 + max(0, z - .15) * 1.1))).normalized()
        lathe(k.leather, [(.30 * r, -.18), (.30 * r, -.02), (.27 * r, .02)], c, a)
        lathe(frame, [(.25 * r, -.02), (.27 * r, .10), (.235 * r, .13), (.21 * r, .11), (.21 * r, .07)], c, a)
        lathe(glass, [(.215 * r, .08), (.19 * r, .10), (.11 * r, .115), (.01, .12)], c, a, bev=0)
        q = [D(s * .58, z), V((s, .05, z)), D(s * .5, z * .9, True), V((0, 1, z * .9))]
        strapon(strapm or k.leather, q, .15, fn)
    c = fn(D(0, z)) + V((0, -.03, 0))
    cord(frame, [c + V((x, -.05 * math.cos(x * 9), .02)) for x in (-.10, -.05, 0, .05, .10)], .03)


def strapon(m, dirs, width, fn, lift=.02):
    ds = path(dirs)
    vs = []
    for i, d in enumerate(ds):
        t = (ds[min(i + 1, len(ds) - 1)] - ds[max(i - 1, 0)]).normalized()
        e = d.cross(t).normalized()
        vs += [(lambda q: fn(q) + q * lift)((d + e * (j / 4 - .5) * width).normalized()) for j in range(5)]
    obj('strap', vs, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(len(ds) - 1) for j in range(4)], m, .03, 0, .006)


def ski(k, glass, frame, strapm, z=.08):
    el = lambda d, q=1: abs(d.x / (.62 * q)) ** 3 + abs((d.z - z) / (.235 * q)) ** 3
    fn = lambda d: head(D(d.x, d.z), .16) if d.y < 0 else head(d, .16)
    shell(glass, fn=lambda d: head(d, .17 + .04 * max(0, 1 - el(d))), keep=lambda d: d.y < 0 and el(d) < 1, solid=.01, n=420)
    P = []
    for i in range(73):
        t = i / 72 * 2 * math.pi
        c, s = math.cos(t), math.sin(t)
        P.append(D(.62 * math.copysign(abs(c) ** (2 / 3), c), z + .235 * math.copysign(abs(s) ** (2 / 3), s)))
    for o, r, m in ((.05, .06, k.rubber), (.13, .055, frame), (.175, .025, frame)):
        cord(m, [head(d, o) for d in P], r)
    for s in (-1, 1):
        strapon(strapm, [D(s * .62, z), V((s, .05, z)), D(s * .5, z, True), V((0, 1, z))], .2, lambda d: head(d, .10))


def shades(k, glass, frame, z=.055, round_=False):
    for s in (-1, 1):
        rx, rz = (.15, .13) if round_ else (.19, .14)
        el = lambda d: ((d.x - s * .25) / rx) ** 2 + ((d.z - z + (0 if round_ else .02)) / rz) ** 2
        y = head(D(s * .10, .10)).y - .07
        pts = [V((s * .235 + rx * .92 * math.cos(t), y + .10 * abs(s * .235 + rx * math.cos(t)), 1.12 * z + rz * 1.1 * math.sin(t) * (1.1 if math.sin(t) < 0 and not round_ else 1))) for t in [i / 40 * 2 * math.pi for i in range(41)]]
        obj('lens', pts[:-1], [tuple(range(40))], glass, .02)
        cord(frame, pts, .016)
        cord(frame, [pts[0] if s > 0 else pts[20], V((s * .72, -.62, .10)), V((s * .86, -.1, .09)), V((s * .86, .15, .02))], .018)
    cord(frame, [V((-.07, y - .0, .09)), V((0, y - .03, .11)), V((.07, y, .09))], .016)


def eyepatch(k, s=1):
    shell(k.leather, fn=lambda d: head(d, .06 + .05 * g(d.x, d.z, s * .26, .06, .14, .12)), keep=lambda d: d.y < 0 and ((d.x - s * .26) / .20) ** 2 + ((d.z - .05) / .155) ** 2 < 1, solid=.02, n=360)
    ribbon(k.leather, [D(s * .40, .12), V((s, .1, .05)), D(s * .5, .1, True), V((0, 1, .25))], .05, .04)
    ribbon(k.leather, [D(s * .16, .15), D(-s * .2, .42), D(-s * .75, .5), D(-s * .5, .45, True), V((0, 1, .25))], .05, .04)


def headset(k, m, pad=None, off=.18, mic=True):
    top = [head(V((math.sin(a), .05, math.cos(a))), off + .05) for a in [math.radians(-88 + i * 176 / 30) for i in range(31)]]
    cord(k.dark, top, .055)
    for s in (-1, 1):
        c = head(V((s, .08, -.02)), .03)
        a = V((s, 0, .04)).normalized()
        lathe(k.rubber, [(.30, -.05), (.33, .05), (.30, .13)], c, a)
        lathe(m, [(.29, .11), (.29, .24), (.22, .31), (.01, .32)], c, a)
        ring(k.dark, c + a * .26, a, .20, .018)
    if mic:
        cord(k.dark, [V((-.98, -.1, -.15)), V((-.9, -.65, -.38)), V((-.55, -1.02, -.46)), V((-.25, -1.17, -.46))], .02)
        cord(k.rubber, [V((-.33, -1.14, -.46)), V((-.2, -1.18, -.46))], .06)


def headlamp(k, fn, z=.45):
    strapon(k.strap, [D(0, z), D(.7, z), V((1, .2, z)), D(.4, z, True), D(-.4, z, True), V((-1, .2, z)), D(-.7, z), D(0, z)], .13, fn)
    c, a = fn(D(0, z)), V((0, -1, .1)).normalized()
    boxy(k.dark, c + a * .06, (.34, .14, .22), (0, 0, 0), .04)
    lathe(k.metal, [(.12, .08), (.14, .22), (.12, .23)], c, a)
    lathe(glow('ffdf9a', 5), [(.115, .225), (.09, .25), (.01, .26)], c, a)


def cigarette(k):
    p = features(D(.09, -.395))
    cord(k.white, [p, p + V((.10, -.24, -.03))], .022), cord(glow('ff5a1a', 6), [p + V((.10, -.24, -.03)), p + V((.113, -.27, -.034))], .023)


# ---------------------------------------------------------------- headgear

BROW = steps((0, .40), (55, .30), (95, .10), (180, -.25))


def beanie(k, m, tall=.10, cuff=True, line=None, pom=None, slouch=0.):
    line = line or steps((0, .36), (60, .27), (100, .12), (180, -.22))
    f = lambda d, t: head(d, .10 + tall * smooth(.2, 1, t) + .02 * noise.noise(d * 3)) + V((0, slouch * smooth(.4, 1, t), -.1 * slouch * smooth(.6, 1, t)))
    cap(m, f, line)
    if cuff:
        up = lambda deg: line(deg) + .24
        n, vs = 180, []
        for j in range(9):
            for i in range(n):
                a = 2 * math.pi * i / n
                q = abs(math.degrees(math.atan2(math.sin(a), math.cos(a))))
                z = line(q) - .02 + .26 * j / 8
                r = math.sqrt(1 - z * z)
                vs.append(head(V((math.sin(a) * r, -math.cos(a) * r, z)), .15 + .04 * math.sin(j / 8 * math.pi) + .012 * math.sin(a * 60)))
        obj('cuff', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(8) for i in range(n)], m, .07)
    if pom:
        strands(pom, lambda d: head(V((0, .1, 1)), .26) + V((0, 0, .1)) + d * .05, lambda d: True, 2500, .22, lambda d: d, .012, .15)
    return lambda d: head(d, .19)


def bill(m, edge, span=52, length=.62, droop=.16, curve=.55, lift=0.):
    """the peak of a cap; edge = first ring of cap()"""
    n, q, vs = len(edge), 14, []
    ids = [i for i in range(-int(span / 360 * n), int(span / 360 * n) + 1)]
    for j in range(q + 1):
        for i in ids:
            u = i / ids[-1]
            p = edge[i % n]
            L = length * (1 - abs(u) ** 2.4) ** .5 if abs(u) < 1 else 0
            v = j / q
            vs.append(p + V((p.x * .10 * v, -L * v, -droop * v * (L / length) - curve * p.x ** 2 * v * .5 * (L / length) + lift * v)))
    w = len(ids)
    obj('bill', vs, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(q) for i in range(w - 1)], m, .045)
    cord(m, vs[-w:], .025)


def ballcap(k, m, billm=None, back=False, patchm=None):
    s = -1 if back else 1
    f = lambda d, t: head(d, .10 + .13 * smooth(.0, .7, t) * (1 - .4 * smooth(.7, 1, t)))
    e = cap(m, f, steps((0, .40), (60, .32), (100, .16), (180, .02)) if not back else steps((0, .46), (60, .32), (100, .14), (180, -.05)), edge=m, r=.02)
    if back:
        n = len(e)
        e2 = [V((-p.x, -p.y, p.z)) for p in e[n // 2:] + e[:n // 2]]
        a = set(bpy.data.objects)
        bill(billm or m, e2)
        for o in set(bpy.data.objects) - a:
            o.matrix_world = Matrix.Rotation(math.pi, 4, 'Z')
    else:
        bill(billm or m, e)
    for a in range(0, 360, 60):
        r = math.radians(a + 30)
        cord(k.thread if back else m, [head(V((math.sin(r) * math.cos(p), -math.cos(r) * math.cos(p), math.sin(p))), .245) for p in [math.radians(28 + i * 60 / 12) for i in range(13)]], .012)
    lathe(m, [(.06, 0), (.04, .04)], head(V((0, 0, 1)), .18), (0, 0, 1), 16)
    if patchm:
        shell(patchm, fn=lambda d: head(d, .235), keep=lambda d: d.y < 0 and abs(d.x) < .19 and .54 < d.z < .74, solid=.03, n=300)
    return lambda d: head(d, .22)


def fieldcap(k, m, flat=False):
    """soft army cap with a flat top, or the wide flat cap of a worker"""
    def f(d, t):
        if flat:
            p = head(d, .10 + .30 * smooth(.05, .5, t))
            p.z = max(min(p.z, .92 + .10 * noise.noise(d * 2)) - .12 * smooth(0, 1, -d.y) * smooth(.2, .6, t), head(d, .06).z)
            p.y -= .12 * smooth(.1, .6, t)
            return p
        p = head(d, .11 + .10 * smooth(.1, .5, t) + .02 * noise.noise(d * 4))
        p.z = max(min(p.z, 1.14 + .14 * d.y), head(d, .06).z)
        return p
    e = cap(m, f, steps((0, .40), (60, .32), (100, .16), (180, .0)), edge=m, r=.025)
    bill(m, e, 50, .30 if flat else .46, .14, .4)
    if not flat:
        ribbon(k.strap, [D(-.7, .44), D(0, .47), D(.7, .44)], .05, .15)


def boonie(k, m, wide=.55, band=None, droop=.16):
    f = lambda d, t: (lambda p: V((p.x, p.y, min(p.z, 1.14 + .05 * noise.noise(d * 3)))))(head(d, .12 + .08 * smooth(0, .4, t)))
    line = steps((0, .42), (60, .38), (180, .22))
    e = cap(m, f, line)
    n, q, vs = len(e), 10, []
    for j in range(q + 1):
        for i, p in enumerate(e):
            o = V((p.x, p.y, 0)).normalized()
            a = 2 * math.pi * i / n
            v = j / q
            vs.append(p + o * wide * v + V((0, 0, -droop * v * v + (.10 * math.sin(2 * a + 1.8) + .05 * math.sin(5 * a)) * v)))
    obj('brim', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(q) for i in range(n)], m, .04)
    cord(m, vs[-n:] + vs[-n:-n + 1], .025)
    strapon(band or k.strap, [D(0, .52), D(.7, .48), V((1, .2, .42)), D(.4, .36, True), D(-.4, .36, True), V((-1, .2, .42)), D(-.7, .48), D(0, .52)], .13, lambda d: head(d, .20))


def beret(k, m, s=1, badge=None):
    def f(d, t):
        w = smooth(.03, .45, t)
        p = head(d, .08 + .26 * w * (1 - .6 * smooth(.6, 1, t)))
        p.x += s * .30 * w
        p.z = max(min(p.z, 1.16 - .50 * smooth(-.1, 1.3, p.x * s)) + .03 * noise.noise(d * 4), head(d, .06).z if t < .97 or 1 else 0)
        return p
    cap(m, f, steps((0, .42), (60, .36), (110, .22), (180, .05)), edge=k.leather, r=.045)
    if badge:
        p = head(D(-s * .22, .56), .20)
        lathe(badge, [(.10, -.02), (.09, .04), (.01, .06)], p, D(-s * .22, .5), 6)


def ushanka(k, m, furm, down=False, seed=1):
    crown = lambda d, t: (lambda p: V((p.x, p.y, min(p.z, 1.24))))(head(d, .16 + .10 * smooth(0, .5, t)))
    cap(m, crown, steps((0, .45), (60, .4), (180, .1)))
    F = lambda d: head(d, .24)
    front = lambda d: d.y < -.25 and .38 < d.z < .80 and abs(d.x) < .74
    side = (lambda d: abs(d.x) > .60 and d.y > -.55 and -.62 + .35 * smooth(.2, .8, d.y) < d.z < .5) if down else (lambda d: d.y > -.45 and .20 - .1 * d.y < d.z < .74)
    for kp in (front, side):
        shell(furm, fn=lambda d: head(d, .20), keep=kp, solid=.10, n=200)
        strands(furm, F, kp, 7000, .19, lambda d: d * .9 + V((0, 0, .5 if not down or d.y < -.25 and d.z > .38 else -.6)), .013, .45, seed)
    if down:
        for s in (-1, 1):
            cord(k.strap, [head(D(s * .93, -.45), .22), head(D(s * .6, -.74), .13), head(D(s * .1, -.9), .12)], .03)
    else:
        cord(k.strap, [V((-.09, .0, 1.27)), V((-.18, -.1, 1.29)), V((-.02, -.06, 1.31)), V((.16, -.1, 1.29)), V((.05, 0, 1.27))], .025)


def helmet(k, m, kind='ach', cover=None, net=False, strapm=None, mount=True):
    line = {'ach': steps((0, .40), (45, .38), (72, -.02), (105, -.12), (180, -.22)), 'high': steps((0, .42), (50, .40), (85, .18), (120, .14), (180, -.22)),
            'steel': steps((0, .40), (60, .33), (100, .20), (180, .10)), 'sphere': steps((0, .36), (50, .33), (75, -.25), (110, -.32), (180, -.34))}[kind]
    if kind == 'steel':
        f = lambda d, t: head(d, .20 + .05 * smooth(.2, .8, t) + .16 * (1 - smooth(0, .22, t))) + V((0, 0, .03))
    else:
        f = lambda d, t: head(d, .22 + .03 * smooth(.1, .7, t) + .05 * (1 - smooth(0, .10, t)) + (.008 * noise.noise(d * 9) if cover else 0))
    S = lambda d: head(d, .26)
    e = cap(m, f, line, solid=.07, edge=cover or m, r=.035)
    st = strapm or k.strap
    for s in (-1, 1):
        for a in (V((s * .93, -.42, .10)), V((s * .95, .35, .0))):
            ribbon(st, [a.normalized(), D(s * .80, -.50), D(s * .42, -.80)], .075, .09)
    ribbon(st, [D(-.46, -.78), D(0, -.86), D(.46, -.78)], .10, .10)
    if mount and kind in ('ach', 'high'):
        c, a = S(D(0, .60)), V((0, -1, .55)).normalized()
        boxy(k.dark, c, (.36, .16, .36), (-30, 0, 0), .04), boxy(k.metal, c + a * .09, (.18, .08, .22), (-30, 0, 0), .02)
    if kind == 'high':
        for s in (-1, 1):
            strapon(k.dark, [V((s * .9, -.55, .30)), V((s, .0, .30)), V((s * .85, .5, .22))], .13, S, .05)
    if kind == 'ach' and cover:
        strapon(cover, [D(0, .44), D(.7, .40), V((1, .2, .20)), D(.4, .05, True), D(-.4, .05, True), V((-1, .2, .20)), D(-.7, .40), D(0, .44)], .09, S)
    if net:
        for a in range(0, 180, 15):
            for q in (1, -1):
                pts = [S(V((math.sin(math.radians(a * 2 + q * p * .9)) * math.cos(math.radians(p)), -math.cos(math.radians(a * 2 + q * p * .9)) * math.cos(math.radians(p)), math.sin(math.radians(p))))) for p in range(26, 88, 6)]
                cord(k.thread, pts, .014)
    return S


def leaves(k, m, fn, count=170, seed=2, keep=lambda d: d.z > .35, size=.22):
    """strips of rag and leaf stuck in a net"""
    R = random.Random(seed)
    vs, fs = [], []
    while len(fs) < count:
        d = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        if not keep(d):
            continue
        p, a = fn(d), (d.orthogonal() * R.uniform(-1, 1) + d.cross(d.orthogonal()) * R.uniform(-1, 1) + V((0, 0, -.5)) + d * .55).normalized()
        w, L, b = a.cross(d).normalized() * .05, size * R.uniform(.6, 1.6), len(vs)
        vs += [p - w * .5, p + w * .5, p + a * L * .5 + w + d * .05, p + a * L, p + a * L * .5 - w + d * .05]
        fs.append((b, b + 1, b + 2, b + 3, b + 4))
    obj('leaves', vs, fs, m, .01)


def tanker(k, m):
    """padded tank crew helmet"""
    def f(d, t):
        r = .10 * abs(math.cos(d.x * 7.5)) ** .6 * smooth(.02, .2, t)
        return head(d, .10 + r)
    cap(m, f, steps((0, .36), (50, .34), (74, -.30), (105, -.52), (180, -.45)), n=260, edge=m, r=.045)
    strapon(m, [D(-.72, .38), D(0, .42), D(.72, .38)], .16, lambda d: head(d, .15), .02)
    for s in (-1, 1):
        c, a = head(V((s, .08, -.10)), .10), V((s, 0, 0))
        lathe(m, [(.30, -.05), (.29, .08), (.22, .14), (.01, .15)], c, a), ring(k.leather, c + a * .1, a, .26, .02)
    ribbon(k.leather, [D(-.80, -.48), D(-.4, -.82), D(0, -.88), D(.4, -.82), D(.80, -.48)], .10, .08)


def hardhat(k, m, lamp=True):
    f = lambda d, t: head(d, .20 + .05 * smooth(.1, .8, t) + .05 * math.exp(-(d.x / .09) ** 2) * smooth(.15, .3, t))
    e = cap(m, f, steps((0, .46), (60, .40), (180, .22)), edge=m, r=.03)
    bill(m, e, 75, .34, .08, .15)
    if lamp:
        c, a = head(D(0, .66), .30), V((0, -1, .25)).normalized()
        lathe(k.dark, [(.16, -.08), (.18, .10), (.16, .12)], c, a), lathe(glow('ffe2a0', 6), [(.145, .115), (.11, .14), (.01, .15)], c, a)
        cord(k.rubber, [c, head(V((.25, -.2, 1)), .30), head(V((.3, .6, .7)), .30)], .025)
    for s in (-1, 1):
        ribbon(k.strap, [D(s * .92, .30), D(s * .82, -.45), D(s * .3, -.84), D(0, -.88)], .06, .06)


def headwrap(k, m, knot=True):
    """bandana tied behind"""
    cap(m, lambda d, t: head(d, .125 + .025 * math.sin(d.z * 24 + 4 * noise.noise(d * 2)) * (1 - t)), steps((0, .36), (60, .34), (100, .20), (180, -.05)), edge=m, r=.03)
    if knot:
        for q in (-1, 1):
            strap_ = [V((.55, .95, .1)), V((.75 + .1 * q, 1.05, -.25)), V((.80 + .16 * q, .95, -.65))]
            cord(m, strap_, .07)


# ---------------------------------------------------------------- clothes

def surface(S, folds=.05, busy=(), box=2., seed=0.):
    s = Sleeve.__new__(Sleeve)
    s.S, s.folds, s.busy, s.box, s.seed = S, folds, busy, box, seed
    return s


def panel(sl, m, a0, a1, t0, t1, off=.03, thick=.04, n=40, hem=None):
    """an open part of a sleeve; a0, a1 may be functions of the height 0..1"""
    A0, A1 = (x if callable(x) else (lambda v, x=x: x) for x in (a0, a1))
    vs = [sl.at(A0(j / n) + (A1(j / n) - A0(j / n)) * i / n, t0 + (t1 - t0) * j / n, off) for j in range(n + 1) for i in range(n + 1)]
    obj('panel', vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], m, thick)
    if hem:
        cord(hem, [vs[j * (n + 1)] for j in range(n + 1)], .035), cord(hem, [vs[j * (n + 1) + n] for j in range(n + 1)], .035)
        cord(hem, vs[:n + 1], .035)


def body(k, m, m2=None, wide=1., arms=None, seed=1., folds=.075):
    T = Sleeve(m, [(0, .10, -1.02, .70, .70), (0, .12, -1.45, 1.02 * wide, .84), (0, .13, -1.85, 1.68 * wide, .92), (0, .10, -2.5, 1.86 * wide, 1.05), (0, .08, -3.4, 1.72 * wide, 1.02), (0, .08, -4.2, 1.6 * wide, 1.)], folds, (1, 3), 2.35, seed, 200, .07)
    k.neck = Sleeve(k.neckm, [(0, .14, -.55, .54, .52), (0, .14, -1.0, .55, .53), (0, .12, -1.4, .66, .60)], .015, (), 2., 3., 90)
    for s in (-1, 1):
        w = s * wide
        Sleeve(arms or m, [(w * 1.20, .10, -1.58, .22, .34), (w * 1.52, .10, -1.74, .50, .58), (w * 1.90, .10, -2.15, .62, .66), (w * 2.14, .08, -2.95, .55, .58), (w * 2.34, .04, -3.85, .48, .52)], .05, (2,), 2., seed + 3 + s, 90, .05, True)
        cord(m2 or m, [T.at(s * a, t, .03) for a, t in ((62, 1.55), (72, 1.9), (80, 2.4), (84, 3.0))], .03)
    return T


HIGH = [(0, .06, -.84, 1.02, 1.04), (0, .08, -1.12, 1.16, 1.12), (0, .10, -1.42, 1.26, 1.10), (0, .12, -1.72, 1.40, 1.02)]
LOW = [(0, .12, -.98, .78, .74), (0, .12, -1.18, .80, .78), (0, .12, -1.42, 1.0, .88), (0, .12, -1.60, 1.24, .94)]


def zipper(k, T, m, t0=1.):
    cord(m, [T.at(1.5 * math.sin(t * 2), t, .03) for t in [t0 + i * .15 for i in range(25)]], .045)


def jacket(k, m, m2, high=False, closed=True, wide=1., zipm=None, seed=1., arms=None):
    """field jacket with a tall storm collar or a folded one"""
    T = body(k, m, m2, wide, arms, seed)
    if high:
        Sleeve(m2, HIGH, .07, (1,), 2.1, 7. + seed, 160, .1)
    else:
        c = surface(LOW, .04, (1,), 2., seed)
        panel(c, m2, lambda v: 14 + 14 * v, lambda v: 346 - 14 * v, 0, 2.6, .02, .08, hem=m2)
    zipper(k, T, zipm or m2)
    return T


def vee(T, k, shirt, t1=2.9, w=30, lapel=None, lw=20):
    """open front: the shirt shows between two lapels"""
    panel(T, shirt, lambda v: -w * (1 - v) - 1, lambda v: w * (1 - v) + 1, .1, t1, .075, .02)
    if lapel:
        for s in (-1, 1):
            f0, f1 = (lambda v: s * w * (1 - v)), (lambda v: s * (w * (1 - v) + lw * (.75 + 1.1 * v * (v < .62) + (.3 if v >= .62 else 0)) * (1 - .75 * smooth(.62, 1, v))))
            panel(T, lapel, f0, f1, .35, t1, .12, .06, hem=lapel)


def turtleneck(k, m, high=-.72):
    Sleeve(m, [(0, .10, high, .56, .56), (0, .11, -.95, .60, .60), (0, .12, -1.2, .66, .66), (0, .12, -1.5, .9, .8)], .05, (0, 1, 2), 2., 4., 120, .06)


def neckscarf(k, m, tail=True, big=1.):
    S = Sleeve(m, [(0, .06, -.78, .74 * big, .74 * big), (0, .04, -.92, .92 * big, .92 * big), (0, .04, -1.12, .98 * big, .98 * big), (0, .06, -1.34, .94 * big, .94 * big), (0, .08, -1.5, .80 * big, .78 * big)], .16, (0, 1, 2, 3, 4), 2., 11., 200, .06)
    if tail:
        T = surface([(0, .10, -1.02, .74, .74), (0, .12, -1.45, 1.05, .84), (0, .13, -1.85, 1.72, .92), (0, .10, -2.5, 1.88, 1.05), (0, .08, -3.4, 1.72, 1.02)], .03)
        strap(T, m, [(16, .75), (20, 1.5), (17, 2.3), (18, 3.4)], .48, .17, .08)


def furcollar(k, m, r=1.0):
    S = surface([(0, .10, -.88, .86 * r, .86 * r), (0, .10, -1.10, 1.02 * r, .98 * r), (0, .10, -1.40, 1.16 * r, 1.0 * r)], .03)
    panel(S, m, 12, 348, 0, 2, 0, .14)
    R, P = random.Random(4), []
    base = {}

    def fn(d):
        return base['p']
    vs = []
    for i in range(9000):
        a, t = R.uniform(8, 352), R.uniform(0, 2)
        p = S.at(a, t, .07)
        n = (S.at(a, t, .5) - p).normalized()
        v = (n + V((R.gauss(0, .5), R.gauss(0, .5), R.gauss(-.15, .5)))).normalized() * R.uniform(.10, .22)
        e = v.orthogonal().normalized() * .013
        vs += [p - e, p + e, p + v]
    obj('fur', vs, [(i, i + 1, i + 2) for i in range(0, len(vs), 3)], m)


def hoodie(k, m, cords=None):
    """the hood lies on the back of the neck"""
    S = surface([(0, .22, -.80, .92, .92), (0, .26, -.98, 1.14, 1.14), (0, .22, -1.28, 1.22, 1.12), (0, .14, -1.56, 1.02, .92)], .10, (0, 1, 2), 2., 6.)
    panel(S, m, lambda v: 22 - 12 * v, lambda v: 338 + 12 * v, 0, 3, 0, .10, hem=m)
    for s in (-1, 1):
        cord(cords or k.white, [V((s * .30, -.78, -1.25)), V((s * .33, -.93, -1.6)), V((s * .36, -1.04, -2.1 - .1 * s))], .028)


def carrier(k, T, m, m2, pouches=True, tall=2.35):
    """plate carrier over the jacket"""
    for s in (-1, 1):
        strap(T, m, [(s * 30, tall + .2), (s * 38, 1.6), (s * 52, 1.12), (s * 110, 1.1), (s * 140, 1.7), (s * 145, 2.6)], .50, .09, .10)
        boxy(k.dark, T.at(s * 33, 2.0, .17), (.34, .07, .22), (-20, 0, s * 14), .03)
    panel(T, m, -46, 46, tall, 4.5, .13, .16, hem=m2)
    for i in range(4):
        strap(T, m2, [(a, tall + .32 + i * .28) for a in (-40, -20, 0, 20, 40)], .10, .24, .02)


def straps(k, T, m, at=40):
    for s in (-1, 1):
        strap(T, m, [(s * (at + 6), 3.6), (s * at, 2.4), (s * (at + 2), 1.6), (s * (at + 14), 1.15), (s * 120, 1.1), (s * 150, 1.8)], .34, .13, .10)
        boxy(k.metal, T.at(s * at, 2.45, .21), (.40, .06, .14), (0, 0, s * 18), .02)


def ammo_belt(k, T, s=1):
    strap(T, k.leather, [(s * -62, 1.35), (s * -40, 1.9), (s * -10, 2.8), (s * 22, 3.6)], .30, .08)
    for a, t in ((-46, 1.75), (-37, 2.0), (-28, 2.27), (-19, 2.54), (-10, 2.8), (0, 3.05)):
        lathe(k.brass, [(.07, -.22), (.07, .13), (.045, .19)], T.at(s * a, t, .15), (s * .55, 0, .8), 16)


def radio(k, T, s=1, m=None):
    p = T.at(s * 40, 2.35, .16)
    boxy(m or k.dark, p, (.36, .22, .62), (0, 0, s * 22), .05), cord(k.rubber, [p + V((-.1, 0, .28)), p + V((-.1, .02, 1.05))], .035)
    lathe(k.metal, [(.05, 0), (.04, .08)], p + V((.10, 0, .30)), (0, 0, 1), 16), boxy(k.rubber, p + V((s * .04, -.12, -.05)), (.24, .03, .26), (0, 0, s * 22), .01)


def dosimeter(k, T, s=1):
    p = T.at(s * 33, 2.2, .11)
    boxy(k.dark, p, (.42, .17, .56), (0, 0, s * 22), .05), boxy(k.glow, p + V((s * .04, -.10, .10)), (.27, .04, .16), (0, 0, s * 22), .01)


def shoulder(k, m, s=1, wide=1.):
    """a beaten plate over one shoulder"""
    n, vs = 18, []
    for j in range(n + 1):
        for i in range(n + 1):
            a, b = math.radians(-66 + 132 * i / n), math.radians(-8 + 84 * j / n)
            r = .035 * noise.noise(V((i * .35, j * .35, 2)))
            vs.append(V((s * wide * (1.62 + (.98 + r) * math.cos(b) * math.cos(a)), .10 + (1.0 + r) * math.sin(a) * (math.cos(b) * .4 + .6), -2.36 + (.98 + r) * math.sin(b))))
    obj('plate', vs, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], m, .06)
    for e in ([vs[i] for i in range(n + 1)], [vs[j * (n + 1)] for j in range(n + 1)], [vs[j * (n + 1) + n] for j in range(n + 1)]):
        cord(k.dark, e, .045)
    for i, j in ((2, 2), (n - 2, 2), (2, n - 3), (n - 2, n - 3)):
        lathe(k.metal, [(.075, 0), (.05, .05)], vs[j * (n + 1) + i], (s, 0, .3), 14)


def stripes3(k, T, m):
    for s in (-1, 1):
        for i in range(3):
            strap(T, m, [(s * (70 + 7 * i), 1.35), (s * (70 + 7 * i), 1.7), (s * (72 + 7 * i), 2.2), (s * (74 + 6 * i), 3.4)], .055, .10, .02)


def cape(k, m, net=None):
    """a rain cape or camouflage sheet over the shoulders"""
    S = Sleeve(m, [(0, .08, -.92, .84, .84), (0, .10, -1.2, 1.12, 1.0), (0, .12, -1.62, 1.78, 1.12), (0, .10, -2.15, 2.42, 1.26), (0, .10, -3.0, 2.72, 1.40), (0, .10, -4.0, 2.9, 1.5)], .13, (0, 1, 2, 3, 4), 2.1, 5., 220, .06)
    cord(m, [S.at(a, 0, .02) for a in range(0, 361, 6)], .06)
    return S


# ---------------------------------------------------------------- the forty

SKIN = dict(pale='b88670', fair='a87860', ruddy='a5654c', tan='8c5c40', olive='85603f', brown='5e3a26', dark='3c2418', grey='94786a')
P = {}


def who(n, turn=20, yaw=0, pitch=0, roll=0, bg='4a5048', wall=0, key=1, warm=1., zoom=1., up=.0, x=0.):
    """turn: camera round the figure; yaw, pitch, roll: how the head is held"""
    def d(f):
        P[n] = (f, dict(turn=turn, yaw=yaw, pitch=pitch, roll=roll, bg=bg, wall=wall, key=key, warm=warm, zoom=zoom, up=up, x=x))
        return f
    return d


# each function first builds what is on the head, yields, then the clothes
@who(1, 22, bg='4c5146', wall=0)
def hooded_goggles(k):                                        # the survivor of the game
    rag_goggles(k), sv.hood(k)
    yield
    T = jacket(k, k.jacket, k.jacket2, True)
    ammo_belt(k, T, -1), dosimeter(k, T, 1)


@who(2, -24, yaw=8, bg='5a4a38', wall=2, key=-1)
def old_trapper(k):
    bare(k, SKIN['ruddy'], '5a7a8a', age=1, nose=1.25, dirt=.25, brows='8a857a', brow=.6)
    beard(k, '6e6a62', 'aaa59a', 'full', .42, 7000)
    ushanka(k, cloth('3a3d2a', '55573c'), hairmat('3a2a1c', '6b5138'))
    yield
    T = jacket(k, cloth('4a3524', '6b4d33', .8, 'pebble'), cloth('4a3524', '6b4d33'), wide=1.05)
    furcollar(k, hairmat('7a6a50', 'a89878')), straps(k, T, k.strap, 46)


@who(3, 32, bg='3d4a52', wall=1)
def rubber_mask(k):
    gp5(k, mat('gp', '77776a', '9b998a', .5, kind='pebble', bump=.3), k.rust)
    yield
    m = cloth('2c3a2c', '47553c', .55, 'pebble', 1.6)
    T = jacket(k, m, m, True)
    straps(k, T, k.canvas2)


@who(4, -18, yaw=-10, roll=4, bg='57534a', wall=3, warm=.7)
def track_suit(k):
    bare(k, SKIN['fair'], '6a7a70', stubble=.8, brow=1., jaw=.3, scar=[((.30, -.12), (.44, -.40))], browup=-.4)
    hair(k, '2a2018', '4a3a28', 'buzz'), fieldcap(k, cloth('1a1b1d', '303236'), flat=True), cigarette(k)
    yield
    m = cloth('1c2c4a', '2e4468', .6, 'plain')
    T = jacket(k, m, m, zipm=k.metal)
    stripes3(k, T, cloth('c4c0b2', 'dedacb'))


@who(5, 14, yaw=-12, bg='454238', wall=4)
def trooper(k):
    k.wool = cloth('17181a', '2a2b2c', .95, 'knit')
    m = camo(('3a3f2a', '565a3a', '2a2418', '6f6a48'))
    sv.wear_face(k, 'balaclava'), helmet(k, m, 'ach', m), ski(k, k.amber, k.dark, k.strap)
    yield
    T = jacket(k, m, m, True)
    carrier(k, T, cloth('3b4027', '585c3c'), k.canvas2), radio(k, T, 1)


@who(6, -30, yaw=-10, bg='4d3a34', wall=5, key=-1, up=-.05)
def bandit(k):
    balaclava(k, SKIN['fair'], '6d8a94', 3, mat_=cloth('141416', '26262a', .95, 'knit'))
    yield
    m = cloth('19130f', '35281f', .42, 'pebble', 1.5)
    T = body(k, m)
    vee(T, k, pattern('1d2636', 'b8b4a6', 'stripe', 38), 2.9, 30, m)


@who(7, 26, yaw=-8, pitch=-3, bg='506058', wall=6, warm=.5)
def scientist(k):
    k.jacket = k.jacket2 = cloth('b06a1a', 'd08a2c', .5, 'pebble', 1.2, bump=.3)
    k.rubber = mat('r', '17191a', '2c2e2e', .45, kind='pebble')
    sv.wear_face(k, 'mask2'), sv.hood(k)
    yield
    T = jacket(k, k.jacket, k.jacket, True, zipm=k.dark)
    strap(T, k.strap, [(-60, 1.5), (0, 2.6), (60, 3.4)], .22, .11), dosimeter(k, T, 1)


@who(8, -20, yaw=-8, pitch=2, bg='46505a', wall=7, warm=.6)
def scout_girl(k):
    bare(k, SKIN['pale'], '4f7a5c', nose=.75, jaw=-.45, dirt=.35, lips=.6, brows='3a1c10', lid=.1)
    hair(k, '4a2010', '7a3a1c', 'bob')
    yield
    T = jacket(k, k.canvas, k.canvas2, wide=.88)
    neckscarf(k, cloth('4a4c50', '6c6e70'), False, .92), straps(k, T, k.leather, 44)


@who(9, 18, yaw=-6, bg='5c5136', wall=0, warm=1.3)
def desert_wrap(k):
    m = pattern('a3936c', '3a3126', 'check', 26)
    shell(k.skin, -.012, 0, lambda d: d.z > -.9)
    eyes(k, head, '7a5238', '5a3a1c', brows='1a120c'), wrap(k, m)
    yield
    T = jacket(k, cloth('7a6c4a', '9a8a62'), cloth('6a5c3e', '8a7a56'))
    neckscarf(k, m, True, 1.02), straps(k, T, k.leather)


@who(10, -14, bg='3c4148', wall=1, key=-1, warm=.6)
def welder(k):
    shell(k.wool2, .02, .02, lambda d: d.z > -.86)
    m = mat('weld', '26282a', '5c3b22', .5, .6, 'scratch', 2.4, .5)
    plate(m, k, -.92, .85, (.42, .0, .32)), headwrap(k, cloth('5a1f16', '7a3324'))
    yield
    m = cloth('4a3420', '70502f', .6, 'pebble')
    T = jacket(k, m, m, True)
    shoulder(k, k.metal, -1)


@who(11, 30, yaw=10, bg='524a42', wall=2)
def bald_brawler(k):
    bare(k, SKIN['tan'], '3a2a1c', stubble=.35, jaw=.6, brow=1.4, nose=1.3, scar=[((-.34, .30), (-.18, -.16))], browup=-.6, dirt=.4)
    beard(k, '1c1410', '32261c', 'goatee', .15, 2600)
    yield
    T = body(k, cloth('2e3226', '474b36'), wide=1.1)
    vee(T, k, pattern('22304a', 'b4b0a4', 'stripe', 30), 3.0, 34, cloth('24281e', '3a3e2c'))
    ring(k.metal, (0, -.12, -1.28), (0, -.5, 1), .62, .018)


@who(12, -28, yaw=6, bg='3f4a3c', wall=8)
def sniper(k):
    m = camo(('4a4a2a', '2c3320', '6b6238', '1e2416'), 4)
    bare(k, SKIN['olive'], '6a7a4a', dirt=.2, paint=lambda d, c, f: np.array((.05, .07, .035)) if noise.noise(V((d.x * 2.2 + d.z * 3, d.z * 2, 4))) > .08 else np.array((.16, .17, .08)) if noise.noise(d * 3) > .1 else c * .8)
    boonie(k, m), leaves(k, cloth('4a4c22', '77703a'), lambda d: head(d, .22), 170, keep=lambda d: .42 < d.z < .95)
    yield
    S = cape(k, m)
    R = random.Random(5)
    mm = cloth('3a4020', '6b6a34')
    leaves(k, mm, lambda d: S.at(math.degrees(math.atan2(d.x, -d.y)), 1.2 + 2.6 * abs(d.z), .02), 420, 6, lambda d: True, .32)


@who(13, 20, bg='5b4438', wall=5, warm=1.2)
def raider_skull(k):
    k.wool2 = cloth('101010', '1c1c1c', .95, 'knit')
    balaclava(k, SKIN['pale'], '7a8a8c', 1, paint=skull), helmet(k, cloth('1c1d1e', '313232', .7), 'high')
    yield
    T = jacket(k, cloth('1e2022', '35383a'), cloth('17181a', '2a2c2e'))
    carrier(k, T, cloth('151617', '29292a'), k.metal), neckscarf(k, cloth('1b1b1c', '303031'), False, .9)


@who(14, -30, yaw=4, pitch=-2, bg='4a4640', wall=3)
def smuggler(k):
    bare(k, SKIN['olive'], '3a2414', stubble=.55, nose=1.2, dirt=.15, brows='120c08')
    beard(k, '140e0a', '2a1e16', 'moustache', .20, 1800), hair(k, '120d0a', '2c221a', 'back')
    shades(k, mat('sg', '0a0705', '2a1a0a', .05, .6, coat=1., bump=0.), k.brass)
    yield
    m = cloth('3a1d12', '64351f', .42, 'pebble', 1.4)
    T = body(k, m)
    vee(T, k, cloth('8a7f66', 'aca084'), 2.7, 32, m), ring(k.brass, (0, -.20, -1.30), (0, -.6, 1), .60, .022)


@who(15, 24, bg='384640', wall=6, warm=.7)
def heavy_visor(k):
    sv.wear_face(k, 'mask3')
    k.steel = mat('st', '3b4030', '5a5c46', .5, .5, 'scratch', 2.5, .4)
    helmet(k, k.steel, 'sphere', mount=False)
    yield
    m = cloth('343829', '50543d')
    T = jacket(k, m, m, True, wide=1.12)
    carrier(k, T, k.canvas2, k.strap), shoulder(k, k.steel, 1, 1.12), shoulder(k, k.steel, -1, 1.12)


@who(16, -16, yaw=-8, roll=-4, bg='565a5c', wall=7, warm=.5)
def medic(k):
    bare(k, SKIN['brown'], '2a1a10', nose=1.1, dirt=.15, brows='0c0806', lips=.2)
    beanie(k, cloth('6a221c', '8c3a30', .95, 'knit'), .12)
    shell(k.white, fn=lambda d: head(d, .06 + .10 * g(d.x, d.z, 0, -.30, .3, .2) + .012 * math.sin(d.z * 50)), keep=lambda d: d.y < .02 and -.72 < d.z < -.10 - .08 * d.x ** 2, solid=.02, n=300)
    for s in (-1, 1):
        cord(k.white, [head(D(s * .97, -.16), .05), head(V((s, .25, .08)), .05)], .018), cord(k.white, [head(D(s * .9, -.42), .05), head(V((s, .3, -.12)), .05)], .018)
    yield
    m = cloth('74787a', '9a9d9c')
    T = jacket(k, m, cloth('5c6062', '7e8282'))
    straps(k, T, k.red, 42), patch(T, k.white, k.thread, -64, -44, 2.2, 2.75, sew=False)


@who(17, 28, yaw=-2, bg='5a5234', wall=4, warm=1.3)
def miner(k):
    bare(k, SKIN['fair'], '6a8a9a', dirt=1.1, stubble=.4, age=.6, nose=1.1, gaunt=.4)
    hardhat(k, mat('hh', '8a6414', 'c08e22', .5, .1, 'scratch', 2, .4))
    yield
    T = jacket(k, cloth('2b2e33', '484c50'), cloth('22252a', '3a3e42'))
    for s in (-1, 1):
        strap(T, cloth('b07a18', 'd89c2a', .5), [(s * 36, 3.6), (s * 36, 2.4), (s * 42, 1.6), (s * 60, 1.15)], .30, .11, .06)


@who(18, -22, bg='423c48', wall=1, key=-1)
def punk(k):
    bare(k, SKIN['pale'], '8a9a9c', nose=.85, jaw=-.2, dirt=.4, lips=.4, brows='1a1210', gaunt=.6, eyes_=True)
    hair(k, '5a1a14', '8c3020', 'mohawk'), halfmask(k, mat('hm', '22262a', '3a4046', .5, kind='pebble'), mat('dc', '8a4a5a', 'a8687a', .8))
    yield
    m = cloth('141415', '2b2a2b', .4, 'pebble', 1.5)
    T = body(k, m)
    vee(T, k, cloth('5a5a52', '77776c'), 2.8, 28, m)
    for s in (-1, 1):
        for i in range(4):
            lathe(k.metal, [(.07, 0), (.045, .06), (.004, .20)], T.at(s * (64 + 7 * i), 1.75 + .05 * i, .06), T.at(s * (64 + 7 * i), 1.75, 1) - T.at(s * (64 + 7 * i), 1.75), 14)


@who(19, 16, yaw=10, bg='4c5648', wall=8)
def tank_driver(k):
    bare(k, SKIN['ruddy'], '5a6a4a', stubble=.4, dirt=.7, nose=1.15, jaw=.3)
    beard(k, '5a3a1e', '8a5c30', 'moustache', .17, 1700)
    tanker(k, cloth('201e1b', '3b372f', .75))
    yield
    m = cloth('3c3a30', '58553f')
    T = jacket(k, m, m)
    furcollar(k, hairmat('4a3a28', '75603f'), .96), radio(k, T, -1)


@who(20, -22, yaw=-2, pitch=-2, bg='38424c', wall=0, warm=.5, key=-1)
def ghost(k):
    k.jacket, k.jacket2 = cloth('202329', '383c44'), cloth('191b20', '2c2f36')
    skinshell(lambda d: head(d, -.0), lambda d: np.array((.012, .012, .014)), painted(.9), lambda d: d.z > -.9, 200)
    e = glow('9ab4b8', .5)
    scarf_up(k, cloth('2e3238', '4a4f57'), -.12), eyes(k, head, '6a4a3a', '90a8b0', lid=.5, brows=None), sv.hood(k)
    yield
    T = cape(k, k.jacket)


@who(21, 24, yaw=-6, bg='50483a', wall=2)
def partisan(k):
    bare(k, SKIN['tan'], '4a5a3a', gaunt=.8, age=.7, dirt=.5, brows='2a2018')
    beard(k, '2a1d14', '4c3826', 'full', .22, 6500)
    m = cloth('4b4a33', '67643f')
    fieldcap(k, m)
    yield
    T = jacket(k, m, m)
    neckscarf(k, cloth('5a1c16', '82332a'), True, .88), ammo_belt(k, T, 1)


@who(22, -20, yaw=-12, bg='5a5a4e', wall=3, warm=.8)
def bandaged(k):
    shell(k.skin, -.012, 0, lambda d: d.z > -.9)
    eyes(k, head, '8a5a48', '7a8a90', brows=None, lid=.3)
    bandages(k, cloth('8d8168', 'bdb090', .95))
    yield
    m = cloth('3c4a52', '5a6a70')
    T = body(k, m)
    vee(T, k, k.bandage, 2.6, 30, m), dosimeter(k, T, -1)


@who(23, 30, yaw=-12, bg='3c4632', wall=6)
def gasmask_hose(k):
    gp5(k, mat('gp', '17191a', '303331', .42, kind='pebble', bump=.3), k.canvas2, True, k.amber)
    helmet(k, mat('sh', '3e4a2c', '5c6040', .55, .4, 'scratch', 2.2, .5), 'steel')
    yield
    m = cloth('54503a', '726c4c')
    T = jacket(k, m, m)
    straps(k, T, k.leather)


@who(24, -26, yaw=-4, roll=3, bg='584a46', wall=5)
def pirate_eye(k):
    bare(k, SKIN['brown'], '1e120a', nose=1.2, jaw=.35, dirt=.1, brows='080504', brow=.8, lips=.12, scar=[((-.18, .36), (-.38, -.30))])
    beard(k, '0a0706', '1c1511', 'full', .07, 8000, .007), eyepatch(k, -1), headwrap(k, cloth('2c4a4e', '47696a'))
    yield
    T = jacket(k, cloth('6a5a3c', '8c7a54'), cloth('5a4c32', '7a6a48'))
    straps(k, T, k.strap)


@who(25, 12, bg='4a5562', wall=7, warm=.4)
def winter_soldier(k):
    m = camo(('9a9c98', 'b8bab4', '6c7274', 'c6c8c2'), 2.4)
    k.wool, k.wool2 = cloth('8f918c', 'b2b4ae', .95, 'knit'), cloth('6e706c', '8e908c', .95, 'knit')
    k.jacket, k.jacket2 = m, m
    shell(k.wool, .02, .02, lambda d: d.z > -.86)
    scarf_up(k, k.wool), ski(k, mat('blue', '0c2030', '1c4a60', .06, .6, coat=1., bump=0.), k.white, k.strap), sv.hood(k)
    yield
    T = jacket(k, m, m, True)
    straps(k, T, k.canvas2)


@who(26, -12, yaw=-16, pitch=2, bg='4e4a36', wall=4)
def officer(k):
    bare(k, SKIN['fair'], '6a7a86', age=.5, brow=.7, jaw=.2, dirt=.05, stubble=.15, brows='4a3a2a', gaunt=.3)
    hair(k, '4a3a28', '6a5438', 'buzz'), beret(k, cloth('4a1614', '6e2622'), 1, k.brass)
    yield
    m = camo(('4a4c30', '30351f', '6a6442', '24201a'), 2.2)
    T = body(k, m)
    vee(T, k, pattern('2a3a54', 'c0bcb0', 'stripe', 34), 2.2, 28, m), straps(k, T, k.leather, 48)


@who(27, 26, bg='51402e', wall=1, warm=1.3)
def scrap_knight(k):
    shell(k.wool2, .02, .02, lambda d: d.z > -.86)
    m = mat('scrap', '4a4a46', '7a4a26', .5, .7, 'scratch', 2.0, .6)
    at = plate(m, k, -.98, .62)
    q = lambda z: (z + .98) / 1.6
    for s in (-1, 1):
        cord(k.rubber, [at(s * u, q(.13 - .06 * u), .035) for u in (.10, .2, .3, .4)], .055)
        for z in (-.8, -.4, .0, .45):
            lathe(k.metal, [(.05, 0), (.035, .04)], at(s * .82, q(z), .03), (s * .9, -.5, 0), 12)
    for i in range(5):
        cord(k.rubber, [at(-.14, q(-.35 - i * .10), .035), at(.14, q(-.35 - i * .10), .035)], .020)
    cord(k.sign, [at(-.62, q(.5), .03), at(-.3, q(.1), .03), at(-.5, q(-.4), .03)], .03)
    beanie(k, cloth('4a4438', '6a6250', .95, 'knit'), .10, line=steps((0, .50), (60, .40), (100, .1), (180, -.2)))
    yield
    m2 = cloth('4c3826', '6e5338')
    T = jacket(k, m2, m2, True)
    shoulder(k, k.sign, 1), shoulder(k, m, -1)


@who(28, -26, yaw=-6, bg='445048', wall=8, warm=.8)
def wanderer(k):
    bare(k, SKIN['grey'], '7a9aa4', gaunt=1., age=1., dirt=.4, brows='76726a', nose=1.15)
    hair(k, '6c685e', 'a39e92', 'long'), beard(k, '6e6a60', 'a8a498', 'full', .75, 8000)
    yield
    cape(k, cloth('4a4636', '66604a'))


@who(29, 18, yaw=8, bg='4f5a5e', wall=0, warm=.6)
def contractor(k):
    bare(k, SKIN['fair'], '5a7a8a', stubble=.3, jaw=.25, dirt=.05, brows='5a3a1e')
    beard(k, '5c3818', '8c5a2c', 'full', .16, 7500), ballcap(k, cloth('6e6248', '8c7f5e'), None, False, k.canvas2)
    shades(k, mat('sg', '050607', '10181c', .04, .5, coat=1., bump=0.), k.dark), headset(k, cloth('4a4c38', '62644a', .6, 'plain'))
    yield
    T = jacket(k, pattern('54382c', '78604a', 'check', 14), cloth('54382c', '6a4a3a'))
    carrier(k, T, cloth('6a5d42', '877a58'), cloth('54492f', '6f6446'))


@who(30, -22, yaw=-4, bg='4a3c30', wall=2, warm=1.4)
def mechanic(k):
    bare(k, SKIN['brown'], '2c1a0e', nose=.85, jaw=-.35, dirt=.6, lips=.35, brows='0e0806')
    hair(k, '0e0a08', '241a14', 'back'), headwrap(k, cloth('a07020', 'c4923a'), False)
    goggles(k, k.brass, k.glass, .55, .12)
    yield
    m = cloth('2c4258', '46607a')
    T = jacket(k, m, m, wide=.9)
    strap(T, k.leather, [(-50, 1.5), (0, 2.6), (50, 3.5)], .26, .11)


@who(31, 30, yaw=6, bg='465044', wall=6)
def beekeeper_boonie(k):                                      # wide hat, scarf and small round glasses
    bare(k, SKIN['tan'], '4a3a20', dirt=.3, brows='3a2c1c', age=.4)
    scarf_up(k, cloth('4c5a34', '6c7a48'), -.17), boonie(k, cloth('3a2a1a', '5a432a', .65, 'pebble'), .70, k.strap, .05)
    shades(k, mat('rg', '1a0a06', '4a1a10', .05, .5, coat=1., bump=0.), k.metal, round_=True)
    yield
    m = cloth('3a3228', '564b3a', .6, 'pebble')
    T = body(k, m, wide=.98)
    vee(T, k, cloth('6b6654', '8a8570'), 2.8, 26, m), ammo_belt(k, T, -1)


@who(32, -14, bg='523834', wall=5, key=-1)
def red_hood(k):
    k.jacket, k.jacket2 = cloth('5a1a16', '86302a'), cloth('471410', '6a241f')
    k.wool = cloth('1d1d1f', '333336', .95, 'knit')
    k.white = cloth('3c3e40', '5a5c5e', .9)
    sv.wear_face(k, 'mask1'), sv.hood(k)
    yield
    T = jacket(k, k.jacket, k.jacket2, False)
    carrier(k, T, cloth('1c1c1d', '323233'), k.strap, tall=2.6)


@who(33, 22, yaw=-10, roll=-3, bg='485058', wall=7, warm=.6)
def ice_fisher(k):
    bare(k, SKIN['pale'], '6a94a8', stubble=.5, nose=1.35, jaw=.15, dirt=.1, brows='a07a48', age=.3)
    ushanka(k, cloth('4a4e54', '686c70', .6, 'pebble'), hairmat('8a8880', 'c2beb2'), True, 7)
    yield
    m = cloth('28404a', '436068')
    T = jacket(k, m, m)
    furcollar(k, hairmat('8a8880', 'bcb8ac'), .98)


@who(34, -28, yaw=10, bg='3a3e36', wall=1, up=.14, zoom=.92)
def night_operator(k):
    k.wool, k.cloth = cloth('3a3c2e', '54563f', .95, 'knit'), cloth('2a2c22', '43453a')
    sv.wear_face(k, 'balaclava')
    S = helmet(k, cloth('6a624a', '887e5e', .7), 'high')
    c, a = S(D(0, .60)), V((0, -1, .55)).normalized()
    cord(k.dark, [c + a * .1, c + a * .36, c + V((0, -.44, .0))], .05)
    for s in (-1, 1):                                         # night glasses turned up
        ax = V((s * .10, -.75, .66)).normalized()
        p = c + a * .30 + V((s * .17, 0, .06))
        lathe(k.dark, [(.12, -.10), (.14, .0), (.14, .34), (.17, .40), (.17, .50)], p, ax), lathe(mat('nv', '0c3a20', '1f6a3c', .05, .4, bump=0.), [(.15, .48), (.01, .51)], p, ax)
    headset(k, cloth('3a3c2e', '54563f', .6, 'plain'), off=.02, mic=True)
    yield
    m = camo(('6e664a', '4c4a32', '857a58', '3a3222'), 2.8)
    T = jacket(k, m, m)
    carrier(k, T, cloth('5e553c', '7c7152'), k.canvas2), radio(k, T, -1)


@who(35, 20, yaw=14, pitch=3, bg='5a544a', wall=3)
def boxer(k):
    bare(k, SKIN['pale'], '5a6a72', stubble=.25, nose=1.2, jaw=.45, dirt=.25, brows='8a6a3a', brow=.6, scar=[((.05, -.30), (.12, -.48)), ((-.42, .24), (-.30, .10))])
    hair(k, '8a6a3c', 'b8965c', 'short'), bandages(k, k.bandage, False)
    yield
    m = cloth('4a4d52', '6a6d70', .95)
    T = body(k, m)
    hoodie(k, m), zipper(k, T, k.metal)


@who(36, -18, bg='4c5a3a', wall=4, warm=.9)
def hazmat_yellow(k):
    y = mat('hz', '8a8422', 'b8ae3c', .42, kind='pebble', scale=1.2, bump=.25)
    k.jacket = k.jacket2 = y
    gp5(k, mat('gp', '2c332c', '465044', .45, kind='pebble', bump=.3), mat('cn', '6a6c68', '90928c', .5, .4, 'scratch'))
    sv.hood(k)
    yield
    T = jacket(k, y, y, True, zipm=k.dark)
    strap(T, k.tape, [(-75, 2.3), (-30, 2.35), (0, 2.4), (30, 2.35), (75, 2.3)], .24), radio(k, T, 1, k.red)


@who(37, 30, yaw=-4, bg='54463c', wall=2, warm=1.1)
def deserter(k):
    bare(k, SKIN['olive'], '5a4a2a', gaunt=.9, stubble=.7, dirt=.55, nose=1.1, brows='1e140e', lid=.3)
    hair(k, '1c140e', '3c2c20', 'messy')
    yield
    m = cloth('6a624e', '8a8168')
    T = body(k, m)
    hoodie(k, cloth('3c4a3a', '58684e'), k.thread), vee(T, k, cloth('3c4a3a', '58684e'), 3.0, 22, None), straps(k, T, k.canvas2, 46)


@who(38, -24, yaw=-6, bg='3e4854', wall=8, warm=.5)
def stalker_blue(k):
    sv.wear_face(k, 'mask3')
    f = beanie(k, cloth('22384a', '3a5870', .95, 'knit'), .16, line=steps((0, .60), (60, .48), (100, .14), (180, -.2)))
    headlamp(k, lambda d: head(d, .22), .70)
    yield
    m = cloth('2e3c48', '4a5c68')
    T = jacket(k, m, cloth('22303a', '3a4a54'))
    neckscarf(k, cloth('8a7a4a', 'a89a66'), False, .92), straps(k, T, k.strap)


@who(39, 20, yaw=-8, bg='56493c', wall=0, warm=1.2)
def veteran_cap(k):
    bare(k, SKIN['brown'], '22140c', age=.8, stubble=.0, nose=1.15, dirt=.15, brows='4a4642', jaw=.2)
    beard(k, '4a4744', '8a8680', 'goatee', .12, 2600), hair(k, '2c2a28', '5a5753', 'buzz')
    ballcap(k, cloth('22301e', '3c4a30'), None, True)
    yield
    T = jacket(k, k.denim, cloth('1e2c3e', '3a4e64'), wide=1.04)
    turtleneck(k, cloth('6a5638', '8a7450', .95, 'knit')), shoulder(k, k.tyre, 1, 1.04)


@who(40, -28, yaw=0, bg='4a4a50', wall=7)
def biker(k):
    bare(k, SKIN['ruddy'], '4a6a7a', jaw=.4, nose=1.3, dirt=.3, brows='3a2616', brow=.5, stubble=.3)
    beard(k, '3a2414', '6a4426', 'full', .55, 8000)
    f = lambda d, t: head(d, .15 + .02 * smooth(0, .3, t))
    cap(cloth('4a2a16', '74452a', .45, 'pebble'), f, steps((0, .38), (50, .36), (72, -.30), (105, -.50), (180, -.45)), edge=k.leather, r=.04)
    goggles(k, k.metal, k.amber, .54, .20)
    for a in (-.30, .30):
        seam(k.thread, [D(a, .45), V((a, -.2, 1)), V((a, .6, .7))], .18, .014)
    yield
    m = cloth('4a4238', '6a5f50', .5, 'pebble', 1.5)
    T = body(k, m, wide=1.05)
    vee(T, k, cloth('26282a', '3c3e40'), 2.6, 30, m), furcollar(k, hairmat('b0a68c', 'd4cab0'), 1.02)


# ---------------------------------------------------------------- picture

def build(n):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(n)
    f, o = P[n]
    k = sv.kit()
    k.neckm = k.skin
    src = f(k)
    next(src)
    bpy.context.view_layer.update()
    R = Matrix.Translation((0, .1, -.75)) @ Matrix.Rotation(math.radians(o['yaw']), 4, 'Z') @ Matrix.Rotation(math.radians(o['pitch']), 4, 'X') @ Matrix.Rotation(math.radians(o['roll']), 4, 'Y') @ Matrix.Translation((0, -.1, .75))
    for ob in bpy.data.objects:
        ob.matrix_world = R @ ob.matrix_world
    if hasattr(k, 'face'):                                    # a bare neck has the colour of the face
        fm = [m for m in bpy.data.materials if m.name.startswith('lid')]
        if fm:
            k.neckm = fm[0]
    for _ in src:
        pass
    return o


def light(o):
    s = bpy.context.scene
    M = Matrix.Rotation(math.radians(o['turn']), 3, 'Z')
    q, w = o['key'], o['warm']
    warm = (1, .90 - .08 * w, .82 - .22 * w)
    for at, e, col, sz in (((-6 * q, -9, 5.5), 1500, warm, 2.5), ((8 * q, -8, 0), 330, (.62, .78, 1.), 6), ((6.5 * q, 6, 5), 2100, (1., .80, .60), 2.5), ((-8 * q, 6, 3), 1100, (.62, .80, 1.), 3)):
        L = bpy.data.lights.new('L', 'AREA')
        L.energy, L.color, L.size = e, col, sz
        ob = bpy.data.objects.new('L', L)
        ob.location = M @ V(at)
        ob.rotation_euler = (V((0, 0, -.6)) - ob.location).to_track_quat('-Z', 'Y').to_euler()
        s.collection.objects.link(ob)


def render(n, draft=False):
    o = build(n)
    light(o)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.device, c.samples, c.use_denoising, c.denoiser, c.max_bounces = 'CPU', 12 if draft else 40, True, 'OPENIMAGEDENOISE', 4
    s.world = bpy.data.worlds.new('W')
    s.world.use_nodes = True
    s.world.node_tree.nodes['Background'].inputs[0].default_value = (.05, .056, .062, 1)
    s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y = (W * 2, H * 2) if draft else (W * 3, H * 3)
    s.view_settings.view_transform, s.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
    cam = bpy.data.cameras.new('C')
    cam.lens, cam.sensor_fit, cam.sensor_height = 85, 'VERTICAL', 36
    ob = bpy.data.objects.new('C', cam)
    s.collection.objects.link(ob)
    to = V((0, 0, -.42 + o['up']))
    M = Matrix.Rotation(math.radians(o['turn']), 3, 'Z')
    to += M @ V((o['x'], 0, 0))
    ob.location = to + M @ V((0, -9.6 / o['zoom'], .35))
    ob.rotation_euler = (to - ob.location).to_track_quat('-Z', 'Y').to_euler()
    s.camera = ob
    os.makedirs(TMP, exist_ok=True)
    s.render.filepath = os.path.join(TMP, 'raw%02d.png' % n)
    s.render.image_settings.file_format, s.render.image_settings.color_mode = 'PNG', 'RGBA'
    bpy.ops.render.render(write_still=True)
    finish(n, o)


def cloud(R, w, h, cell, oct_=4):
    """soft noise 0..1"""
    out, amp, tot = np.zeros((h, w)), 1., 0.
    for i in range(oct_):
        q = max(1, int(cell / 2 ** i))
        a = R.random((h // q + 3, w // q + 3)) * 255
        im = Image.fromarray(a.astype(np.uint8)).resize(((w // q + 3) * q, (h // q + 3) * q), Image.BICUBIC)
        out += np.asarray(im, float)[:h, :w] / 255 * amp
        tot += amp
        amp *= .55
    return out / tot


def backdrop(R, w, h, tint, wall):
    """a blurred painted place behind the figure"""
    im = Image.new('L', (w, h), 128)
    d = ImageDraw.Draw(im)
    r = lambda a, b: float(R.uniform(a, b))
    if wall == 1:                                             # corrugated sheet
        for x in range(0, w, 22):
            d.rectangle((x, 0, x + 9, h), fill=95), d.rectangle((x + 10, 0, x + 13, h), fill=165)
    elif wall == 2:                                           # planks
        for y in range(0, h, 58):
            d.rectangle((0, y, w, y + 5), fill=50), d.rectangle((0, y + 6, w, y + 9), fill=165)
    elif wall == 3:                                           # window with a pale sky
        x = r(.02, .12) * w if R.random() < .5 else r(.55, .66) * w
        d.rectangle((x, h * .06, x + w * .34, h * .62), fill=225), d.rectangle((x + w * .16, 0, x + w * .185, h * .62), fill=80), d.rectangle((x, h * .32, x + w * .34, h * .345), fill=80)
    elif wall == 4:                                           # concrete slabs
        d.rectangle((0, h * .30, w, h * .315), fill=60), d.rectangle((w * .70, 0, w * .715, h), fill=62), d.rectangle((0, h * .32, w * .7, h * .33), fill=165)
    elif wall == 5:                                           # bricks
        for j, y in enumerate(range(0, h, 26)):
            d.rectangle((0, y, w, y + 3), fill=75)
            for x in range(-(j % 2) * 30, w, 60):
                d.rectangle((x, y, x + 3, y + 26), fill=75)
    elif wall == 6:                                           # pipes
        for x, q in ((.05, .09), (.18, .05), (.84, .10)):
            for i in range(20):
                d.rectangle((w * (x + q * i / 20), 0, w * (x + q * (i + 1) / 20), h), fill=int(70 + 130 * math.sin(i / 20 * math.pi) ** 2))
    elif wall == 7:                                           # fog, far roofs
        d.rectangle((0, 0, w, h * .45), fill=175)
        for i in range(5):
            x = i * w / 5
            d.rectangle((x, h * r(.22, .42), x + w * .17, h), fill=100)
    elif wall == 8:                                           # bare trees
        d.rectangle((0, 0, w, h), fill=155)
        for i in range(9):
            x = r(0, w)
            d.line((x, h, x + r(-25, 25), 0), fill=70, width=int(r(3, 13)))
            for _ in range(4):
                y = r(0, h * .6)
                d.line((x, y + 50, x + r(-70, 70), y), fill=80, width=2)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(3.2)), float) / 255
    a = .55 * a + .45 * cloud(R, w, h, 130) * 1.1
    a *= .72 + .5 * cloud(R, w, h, 40)
    yy, xx = np.mgrid[0:h, 0:w]
    a *= 1.25 - .85 * (((xx / w - .5) / .75) ** 2 + ((yy / h - .42) / .85) ** 2)
    t = np.array([int(tint[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.clip(a, 0, 1)[..., None] * t * 1.45


def finish(n, o):
    """lay the figure on its backdrop and give it the worn, painted look of the menu picture"""
    R = np.random.default_rng(n * 77)
    im = Image.open(os.path.join(TMP, 'raw%02d.png' % n)).convert('RGBA').resize((W * 2, H * 2), Image.LANCZOS)
    a = np.asarray(im, float) / 255
    w, h = W * 2, H * 2
    al = a[..., 3:]
    bg = backdrop(R, w, h, o['bg'], o['wall'])
    sh = np.asarray(Image.fromarray((al[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26)), float)[..., None] / 255
    c = a[..., :3] * al + bg * (1 - .45 * sh) * (1 - al)
    p = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))      # brush
    p = p.filter(ImageFilter.UnsharpMask(5, 90, 2)).filter(ImageFilter.UnsharpMask(28, 40, 0))
    c = np.asarray(p, float) / 255
    y = (c @ [.30, .59, .11])[..., None]
    c = y + (c - y) * .72                                                  # muted colour
    c = np.clip(c, 0, 1) ** .86
    c *= (.88 + .24 * cloud(R, w, h, 26))[..., None]                        # uneven paint
    yy, xx = np.mgrid[0:h, 0:w]
    c *= np.clip(1.12 - .55 * (((xx / w - .5) / .62) ** 2 + ((yy / h - .42) / .68) ** 2) ** 1.4, .35, 1.1)[..., None]
    s = Image.new('L', (w, h), 0)                                          # scratches
    d = ImageDraw.Draw(s)
    for _ in range(16):
        x, y0, t, L = R.uniform(0, w), R.uniform(0, h), R.uniform(0, 3.1), R.uniform(10, 70)
        d.line((x, y0, x + L * math.cos(t), y0 + L * math.sin(t)), fill=int(R.uniform(25, 70)), width=1)
    c += np.asarray(s, float)[..., None] / 255 * .22
    out = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    c = np.asarray(out, float) / 255
    c += R.normal(0, .020, (H, W, 1)) + R.normal(0, .006, (H, W, 3))
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 'P%02d.png' % n))


def contact(file, ids, cols=8):
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default()
    rows = -(-len(ids) // cols)
    s = Image.new('RGB', (cols * (W + 8) + 8, rows * (H + 34) + 8), (20, 20, 20))
    d = ImageDraw.Draw(s)
    for i, n in enumerate(ids):
        x, y = 8 + i % cols * (W + 8), 8 + i // cols * (H + 34)
        s.paste(Image.open(os.path.join(OUT, 'P%02d.png' % n)).convert('RGB'), (x, y)), d.text((x + 4, y + H + 2), str(n), (215, 210, 190), f)
    s.save(file)


def sheets():
    for q in (0, 1):
        s = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
        for i in range(20):
            s.paste(Image.open(os.path.join(OUT, 'P%02d.png' % (q * 20 + i + 1))).convert('RGBA'), (i % 5 * W, i // 5 * H))
        s.save(os.path.join(SHEETS, 'HZ_Portraits_%d.png' % (q + 1)))


if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--sheets' in sys.argv:
        sheets()
        if A:
            contact(A[0], list(range(1, 41)))
    elif '--finish' in sys.argv:                              # only the paint-over, from the raw renders
        for n in map(int, A or P):
            finish(n, P[n][1])
    else:
        for n in map(int, A or P):
            render(n, '--draft' in sys.argv)
            print('DONE', n, flush=True)
