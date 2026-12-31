"""Shapes, materials and baking for the weapon models. Runs inside background Blender. Everything is in millimetres:
X = towards the muzzle, Y = left, Z = up. The origin is the middle of the right hand's grip."""
import math
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

R = math.radians


# ---------- outlines ----------
def fillet(pts, n=5):
    """[(a, b) or (a, b, radius)] -> outline with rounded corners"""
    out, k = [], len(pts)
    for i, p in enumerate(pts):
        if len(p) < 3 or p[2] <= 0:
            out.append((p[0], p[1]))
            continue
        c, a, b = Vector(p[:2]), Vector(pts[i - 1][:2]), Vector(pts[(i + 1) % k][:2])
        u, v = (a - c).normalized(), (b - c).normalized()
        half = u.angle(v) / 2
        t = min(p[2] / math.tan(half), (a - c).length * .49, (b - c).length * .49)
        r = t * math.tan(half)
        m = c + (u + v).normalized() * (r / math.sin(half))
        s, e = c + u * t - m, c + v * t - m
        w = s.angle_signed(e)
        for j in range(n + 1):
            q = -w * j / n
            out.append((m.x + s.x * math.cos(q) - s.y * math.sin(q), m.y + s.x * math.sin(q) + s.y * math.cos(q)))
    return out


def arc(cx, cz, r, a0, a1, n=10):
    return [(cx + r * math.cos(R(a0 + (a1 - a0) * i / n)), cz + r * math.sin(R(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


class Kit:
    """collects the pieces of one weapon, grouped into moving parts"""

    def __init__(s, name):
        s.name, s.parts, s.now, s.at = name, {}, 'Body', {}

    def part(s, name):
        s.now = name

    def put(s, verts, faces, mat, bevel=0., seg=2, smooth=38, keep=True):
        me = bpy.data.meshes.new('m')
        me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
        o = bpy.data.objects.new(s.name + '_' + s.now, me)
        bpy.context.scene.collection.objects.link(o)
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.to_mesh(me)
        b.free()
        me.materials.append(material(mat))
        o['bevel'], o['seg'], o['smooth'] = float(bevel), seg, smooth
        if keep:
            s.parts.setdefault(s.now, []).append(o)
        return o

    # ---------- basic bodies ----------
    def _prism(s, pts, lo, hi, f, mat, **k):
        n = len(pts)
        v = [f(p, lo) for p in pts] + [f(p, hi) for p in pts]
        return s.put(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat, **k)

    def side(s, pts, w, mat, y=0., bevel=1., **k):
        """side view outline (x, z), w wide"""
        return s._prism(fillet(pts), y - w / 2, y + w / 2, lambda p, t: (p[0], t, p[1]), mat, bevel=bevel, **k)

    def front(s, pts, x0, x1, mat, bevel=1., **k):
        """front view outline (y, z), from x0 to x1"""
        return s._prism(fillet(pts), x0, x1, lambda p, t: (t, p[0], p[1]), mat, bevel=bevel, **k)

    def top(s, pts, z0, z1, mat, bevel=1., **k):
        return s._prism(fillet(pts), z0, z1, lambda p, t: (p[0], p[1], t), mat, bevel=bevel, **k)

    def box(s, x0, x1, z0, z1, w, mat, y=0., r=0., **k):
        return s.side([(x0, z0, r), (x1, z0, r), (x1, z1, r), (x0, z1, r)], w, mat, y=y, **k)

    def nub(s, x0, x1, z0, z1, w, mat, y=0., r=0., bevel=.5, **k):
        """a small box for details that repeat: as box, with a third of the triangles"""
        return s._prism(fillet([(x0, z0, r), (x1, z0, r), (x1, z1, r), (x0, z1, r)], 2), y - w / 2, y + w / 2, lambda p, t: (p[0], t, p[1]), mat, bevel=bevel, seg=1, **k)

    def turn(s, prof, mat, y=0., z=0., n=28, axis='x', at=0., **k):
        """[(position, radius)] spun round an axis; closed at both ends. axis x: centre (y, z); axis y: centre (at, z); axis z: centre (at, y)"""
        v, f = [], []
        for a, r in prof:
            for j in range(n):
                c, q = r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n)
                v.append((a, y + c, z + q) if axis == 'x' else (at + c, a, z + q) if axis == 'y' else (at + c, y + q, a))
        m = len(prof)
        for i in range(m - 1):
            f += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
        if prof[0][:2] != prof[-1][:2]:
            f += [tuple(range(n)), tuple(range((m - 1) * n, m * n))]
        else:
            f += []
        return s.put(v, f, mat, **k)

    def rod(s, x0, x1, r, mat, y=0., z=0., c=.6, **k):
        """round bar along x with small chamfers"""
        return s.turn([(x0, r - c), (x0 + c, r), (x1 - c, r), (x1, r - c)], mat, y=y, z=z, **k)

    def pin(s, x, z, r, y0, y1, mat, n=16, c=.5, **k):
        return s.turn([(y0, r - c), (y0 + c, r), (y1 - c, r), (y1, r - c)], mat, z=z, at=x, axis='y', n=n, **k)

    def barrel(s, x0, x1, r, bore, mat, y=0., z=0., deep=40, **k):
        """round bar with an open muzzle"""
        return s.turn([(x0, r), (x1 - 1, r), (x1, r - 1), (x1, bore + .8), (x1 - .8, bore), (x1 - deep, bore)], mat, y=y, z=z, **k)

    def loft(s, st, mat, n=28, y=0., cap=True, **k):
        """stations (x, z, tilt, half height, half width, squareness): cross sections along a bent axis. tilt 0 = section looks along x, 90 = up"""
        v, f = [], []
        for x, z, t, h, w, e in st:
            ux, uz = -math.sin(R(t)), math.cos(R(t))
            for j in range(n):
                a = 2 * math.pi * j / n
                c, q = math.cos(a), math.sin(a)
                c, q = math.copysign(abs(c) ** (2 / e), c), math.copysign(abs(q) ** (2 / e), q)
                v.append((x + ux * h * q, y + w * c, z + uz * h * q))
        for i in range(len(st) - 1):
            f += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
        f += [tuple(range(n)), tuple(range((len(st) - 1) * n, len(st) * n))]
        return s.put(v, f, mat, **k)

    def stock(s, st, mat, e=2.8, **k):
        """stations (x, top, bottom, half width[, squareness]) along x, refined to a smooth curve"""
        a = np.array([(*q, e)[:5] if len(q) == 4 else q for q in st], float)
        a = a[np.argsort(a[:, 0])]
        x = np.unique(np.concatenate([np.linspace(p, q, 5) for p, q in zip(a[:-1, 0], a[1:, 0])]))
        g = [monotone(a[:, 0], a[:, i], x) for i in range(1, 5)]
        return s.loft([(x[i], (g[0][i] + g[1][i]) / 2, 0, (g[0][i] - g[1][i]) / 2, g[2][i], g[3][i]) for i in range(len(x))], mat, n=32, **k)

    def wire(s, pts, r, mat, w=None, n=10, y=0., close=False, **k):
        """bar bent along points (x, z) or (x, y, z); w = half width for a flat strip"""
        P = [Vector((p[0], y, p[1])) if len(p) == 2 else Vector(p) for p in pts]
        m = len(P)
        v, f = [], []
        up = None
        for i, p in enumerate(P):
            t = (P[(i + 1) % m] - P[i - 1]) if close else (P[min(i + 1, m - 1)] - P[max(i - 1, 0)])
            t.normalize()
            side = Vector((0, 1, 0)) if abs(t.y) < .9 else (up or Vector((1, 0, 0)))
            nn = t.cross(side).normalized()
            side = nn.cross(t).normalized()
            up = nn
            for j in range(n):
                a = 2 * math.pi * (j + .5) / n
                c, q = math.cos(a), math.sin(a)
                if w:
                    c, q = math.copysign(abs(c) ** .35, c) * w, math.copysign(abs(q) ** .35, q) * r
                else:
                    c, q = c * r, q * r
                v.append(p + side * c + nn * q)
        for i in range(m if close else m - 1):
            f += [(i * n + j, i * n + (j + 1) % n, (i + 1) % m * n + (j + 1) % n, (i + 1) % m * n + j) for j in range(n)]
        if not close:
            f += [tuple(range(n)), tuple(range((m - 1) * n, m * n))]
        return s.put(v, f, mat, **k)

    # ---------- changes ----------
    def cut(s, o, *tools, op='DIFFERENCE'):
        for t in tools:
            for L in s.parts.values():
                if t in L:
                    L.remove(t)
            m = o.modifiers.new('b', 'BOOLEAN')
            m.operation, m.solver, m.object = op, 'EXACT', t
            m.material_mode = 'TRANSFER'
            bake_modifiers(o)
            bpy.data.objects.remove(t)
        return o

    def tilt(s, o, deg, x=0., z=0.):
        """turn round the y axis at (x, z); positive lifts the front"""
        o.data.transform(Matrix.Translation((x, 0, z)) @ Matrix.Rotation(-R(deg), 4, 'Y') @ Matrix.Translation((-x, 0, -z)))
        return o

    def move(s, o, x=0., y=0., z=0.):
        o.data.transform(Matrix.Translation((x, y, z)))
        return o

    def spin(s, o, deg, axis, at=(0, 0, 0)):
        o.data.transform(Matrix.Translation(at) @ Matrix.Rotation(R(deg), 4, axis) @ Matrix.Translation([-q for q in at]))
        return o

    def finish(s):
        """bevels, normals, one object per moving part"""
        out = {}
        for name, L in s.parts.items():
            for o in L:
                if o['bevel'] > 0:
                    m = o.modifiers.new('bevel', 'BEVEL')
                    m.width, m.segments, m.limit_method, m.angle_limit, m.use_clamp_overlap = o['bevel'], o['seg'], 'ANGLE', R(32), True
                    m.miter_outer = 'MITER_ARC'
                bake_modifiers(o)
                for p in o.data.polygons:
                    p.use_smooth = True
                o.data.set_sharp_from_angle(angle=R(o['smooth']))
                m = o.modifiers.new('w', 'WEIGHTED_NORMAL')
                m.keep_sharp, m.weight = True, 60
                t = o.modifiers.new('t', 'TRIANGULATE')
                t.keep_custom_normals = True
                bake_modifiers(o)
            with bpy.context.temp_override(active_object=L[0], object=L[0], selected_objects=L, selected_editable_objects=L):
                if len(L) > 1:
                    bpy.ops.object.join()
            L[0].name = s.name + '_' + name
            out[name] = L[0]
        s.done = out
        return out


def monotone(x, y, q):
    """smooth curve through points without overshooting"""
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.concatenate([[d[0]], [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d[:-1], d[1:])], [d[-1]]])
    i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(h) - 1)
    t = (q - x[i]) / h[i]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]


def bake_modifiers(o):
    g = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(g), preserve_all_data_layers=True, depsgraph=g)
    o.modifiers.clear()
    old, o.data = o.data, me
    bpy.data.meshes.remove(old)


# ---------- materials ----------
# base colour, second colour, metal, roughness, worn colour, worn metal, worn roughness, how much wear, bump kind
KINDS = dict(
    blue=((.070, .075, .086), (.110, .114, .124), 1, .36, (.50, .49, .47), 1, .30, 1., 'steel'),
    park=((.105, .108, .108), (.155, .157, .152), 1, .56, (.46, .45, .43), 1, .36, .9, 'steel'),
    steel=((.42, .41, .39), (.30, .29, .27), 1, .34, (.60, .59, .57), 1, .25, .6, 'steel'),
    dark=((.012, .012, .013), (.02, .02, .02), .6, .6, (.10, .10, .10), 1, .5, .3, 'steel'),
    poly=((.022, .023, .024), (.036, .037, .038), 0, .58, (.085, .085, .085), 0, .46, .7, 'grain'),
    bake=((.150, .042, .018), (.230, .075, .030), 0, .34, (.32, .15, .08), 0, .45, .7, 'grain'),
    wood=((.115, .042, .016), (.250, .105, .042), 0, .42, (.38, .22, .12), 0, .62, 1., 'wood'),
    walnut=((.062, .029, .014), (.165, .080, .038), 0, .44, (.32, .19, .11), 0, .62, 1., 'wood'),
    ash=((.330, .190, .090), (.480, .310, .160), 0, .55, (.20, .12, .07), 0, .6, .5, 'wood'),
    red=((.340, .022, .014), (.250, .016, .011), 0, .42, (.42, .40, .37), 1, .38, 1.5, 'paint'),
    olive=((.085, .090, .045), (.065, .070, .036), 0, .55, (.38, .37, .35), 1, .40, 1.2, 'paint'),
    sand=((.300, .205, .115), (.235, .158, .088), 0, .56, (.13, .10, .07), 0, .48, .8, 'grain'),
    leather=((.120, .058, .026), (.070, .034, .016), 0, .55, (.25, .14, .07), 0, .5, .8, 'grain'),
    white=((.75, .74, .68), (.7, .69, .62), 0, .5, (.7, .7, .65), 0, .5, 0, 'none'),
    brass=((.55, .36, .13), (.42, .26, .09), 1, .32, (.75, .55, .25), 1, .25, .5, 'steel'),
    glove=((.030, .031, .030), (.048, .049, .046), 0, .72, (.10, .098, .09), 0, .6, .6, 'leather'),
    palm=((.115, .088, .058), (.085, .064, .042), 0, .78, (.18, .14, .10), 0, .7, .5, 'leather'),
    cloth=((.092, .098, .058), (.062, .068, .040), 0, .92, (.15, .15, .10), 0, .9, .5, 'cloth'),
    strap=((.030, .031, .028), (.044, .045, .040), 0, .85, (.09, .09, .08), 0, .8, .5, 'cloth'),
)


def material(kind):
    if kind in bpy.data.materials:
        return bpy.data.materials[kind]
    base, second, metal, rough, wcol, wmetal, wrough, wear, bump = KINDS[kind.rstrip('^')]     # ^ = the grain runs upwards
    m = bpy.data.materials.new(kind)
    m.use_nodes = True
    t, L = m.node_tree.nodes, m.node_tree.links
    t.clear()

    def N(kind, **kw):
        n = t.new('ShaderNode' + kind)
        for k, v in kw.items():
            if k.startswith('i_'):
                n.inputs[k[2:].replace('_', ' ')].default_value = v
            else:
                setattr(n, k, v)
        return n

    def link(a, b):
        L.new(a, b)

    def math_(op, a, b=None, clamp=False):
        n = N('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if hasattr(v, 'is_output'):
                link(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[0]

    def mix(f, a, b):
        n = N('Mix', data_type='RGBA')
        for i, v in ((0, f), (6, a), (7, b)):
            if hasattr(v, 'is_output'):
                link(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v if i == 0 else (*v, 1)
        return n.outputs[2]

    def mixf(f, a, b):
        return math_('ADD', math_('MULTIPLY', f, b), math_('MULTIPLY', math_('SUBTRACT', 1., f), a))
    co = N('TexCoord').outputs['Object']
    if kind.endswith('^'):
        q = N('Mapping')
        q.inputs['Rotation'].default_value = (0, R(90), 0)
        link(co, q.inputs['Vector'])
        co = q.outputs[0]

    def noise(scale, detail=4, stretch=(1, 1, 1), dist=0., rough_=.55):
        p = N('Mapping')
        p.inputs['Scale'].default_value = stretch
        link(co, p.inputs['Vector'])
        n = N('TexNoise', i_Scale=scale, i_Detail=detail, i_Distortion=dist, i_Roughness=rough_)
        link(p.outputs[0], n.inputs['Vector'])
        return n.outputs[0]

    def ramp(v, lo, hi):
        n = N('MapRange', interpolation_type='SMOOTHSTEP')
        n.inputs[1].default_value, n.inputs[2].default_value = lo, hi
        link(v, n.inputs[0])
        return n.outputs[0]
    # edges: where a softened normal differs from the real one
    geo = N('NewGeometry')
    bev = N('Bevel', samples=8, i_Radius=1.6)
    dot = N('VectorMath', operation='DOT_PRODUCT')
    link(geo.outputs['Normal'], dot.inputs[0])
    link(bev.outputs[0], dot.inputs[1])
    ao = N('AmbientOcclusion', samples=12, i_Distance=9.)
    open_ = ao.outputs['AO']
    edge = math_('MULTIPLY', ramp(math_('SUBTRACT', 1., dot.outputs['Value']), .006, .11), ramp(open_, .45, .85))
    big, mid, fine = noise(.022, 5), noise(.11, 6), noise(.9, 4)
    worn = ramp(math_('ADD', math_('MULTIPLY', edge, .62 * min(wear, 1.4)), math_('MULTIPLY', math_('SUBTRACT', mid, .5), 1.15)), .30, .52) if wear else 0.
    # scratches: thin stretched noise lines, only in some places
    lines = [ramp(math_('ABSOLUTE', math_('SUBTRACT', noise(s, 1, st), .5)), .009, .0) for s, st in ((.16, (.05, 2.4, 2.4)), (.13, (2.2, .5, .05)))]
    scratch = math_('MULTIPLY', math_('MAXIMUM', *lines), ramp(noise(.035, 4), .54, .70), clamp=True)
    h = fine
    if bump == 'wood':
        ring = N('TexWave', wave_type='BANDS', bands_direction='Z', i_Scale=.030, i_Distortion=14., i_Detail=4., i_Detail_Scale=.35, i_Detail_Roughness=.6)
        p = N('Mapping')
        p.inputs['Scale'].default_value = (.055, .8, 1.)
        link(co, p.inputs['Vector'])
        link(p.outputs[0], ring.inputs['Vector'])
        pores = ramp(noise(.95, 3, (.045, 1.3, 1.3)), .56, .70)
        grain = noise(.32, 6, (.03, 1, 1), .3)
        col = mix(math_('ADD', math_('MULTIPLY', ring.outputs[1], .28), math_('MULTIPLY', ramp(grain, .3, .72), .72), clamp=True), base, second)
        col = mix(math_('MULTIPLY', pores, .55), col, tuple(c * .35 for c in base))
        h = math_('SUBTRACT', math_('MULTIPLY', grain, .4), math_('MULTIPLY', pores, .7))
        amp = .10
    else:
        col = mix(ramp(math_('ADD', math_('MULTIPLY', big, .6), math_('MULTIPLY', mid, .4)), .36, .64), base, second)
        amp = dict(steel=.018, grain=.10, paint=.05, leather=.22, cloth=.0, none=0.)[bump]
        if bump == 'cloth':
            a, b = (N('TexWave', wave_type='BANDS', bands_direction=d, i_Scale=.14, i_Distortion=.5) for d in ('X', 'DIAGONAL'))
            link(co, a.inputs[0]), link(co, b.inputs[0])
            weave = math_('MULTIPLY', a.outputs[1], b.outputs[1])
            col = mix(math_('MULTIPLY', weave, .5), col, tuple(c * .55 for c in base))
            h, amp = weave, .35
        elif bump in ('leather', 'grain'):
            v = N('TexVoronoi', feature='DISTANCE_TO_EDGE', i_Scale=.55 if bump == 'leather' else 1.6)
            link(co, v.inputs['Vector'])
            h = math_('MINIMUM', v.outputs[0], .25)
            amp = .5 if bump == 'leather' else .05
    r = math_('ADD', math_('MULTIPLY', math_('SUBTRACT', mid, .5), .34), rough, clamp=True)
    mt = float(metal)
    if wear:
        k = math_('MULTIPLY', scratch, .75 if bump in ('steel', 'paint') else .35)
        k = math_('MAXIMUM', k, worn)
        col, r, mt = mix(k, col, wcol), mixf(k, r, wrough), mixf(k, metal, wmetal)
    # grime in corners, thin dust on top
    g = math_('MULTIPLY', ramp(math_('SUBTRACT', 1., open_), .30, .85), .8)
    col, r, mt = mix(g, col, (.020, .017, .013)), mixf(g, r, .82), math_('MULTIPLY', mt, math_('SUBTRACT', 1., math_('MULTIPLY', g, .7)))
    dust = math_('MULTIPLY', ramp(noise(.045, 6), .55, .75), .10)
    col, r = mix(dust, col, (.26, .21, .15)), mixf(dust, r, .9)
    bp = N('Bump', i_Strength=1., i_Distance=1.)
    hh = math_('MULTIPLY', h, amp)
    if wear and bump in ('paint', 'wood'):
        hh = math_('SUBTRACT', hh, math_('MULTIPLY', worn, .12))
    link(hh, bp.inputs['Height'])
    link(bev.outputs[0], bp.inputs['Normal'])
    b = N('BsdfPrincipled')
    link(col, b.inputs['Base Color'])
    link(r, b.inputs['Roughness'])
    link(mt, b.inputs['Metallic'])
    link(bp.outputs[0], b.inputs['Normal'])
    o = N('OutputMaterial')
    link(b.outputs[0], o.inputs[0])
    # the same values as light, for baking
    for name, v in (('C', col), ('R', r), ('M', mt)):
        e = N('Emission', name='bake_' + name)
        link(v, e.inputs[0])
    b.name, o.name = 'look', 'out'
    return m


# ---------- unwrap and bake ----------
def unwrap(objs, margin=.004, shape='CONCAVE'):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UV')
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=R(60), island_margin=0., area_weight=.3)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method='FRACTION', margin=margin, shape_method=shape)
    bpy.ops.object.mode_set(mode='OBJECT')


def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'
    p.get_devices()
    for d in p.devices:
        d.use = d.type == 'OPTIX'
    s = bpy.context.scene
    s.render.engine, s.cycles.device = 'CYCLES', 'GPU'


def bake(name, objs, folder, size=2048, samples=32):
    """HZ_<name>_C/N/R/M.jpg; afterwards the objects show the baked pictures, exactly what the game gets"""
    gpu()
    s = bpy.context.scene
    s.cycles.samples, s.cycles.use_denoising = samples, False
    s.render.bake.margin, s.render.bake.margin_type = 12, 'EXTEND'
    s.render.bake.use_clear = False
    mats = {m for o in objs for m in o.data.materials}
    pics = {}
    for ch in 'CRMN':
        img = bpy.data.images.new('HZ_%s_%s' % (name, ch), size, size, alpha=False, float_buffer=False)
        img.colorspace_settings.name = 'sRGB' if ch == 'C' else 'Non-Color'
        img.generated_color = (.5, .5, 1, 1) if ch == 'N' else (.05, .05, .05, 1)
        for m in mats:
            t = m.node_tree
            n = t.nodes.get('target') or t.nodes.new('ShaderNodeTexImage')
            n.name, n.image = 'target', img
            t.nodes.active = n
            t.links.new(t.nodes['look' if ch == 'N' else 'bake_' + ch].outputs[0], t.nodes['out'].inputs[0])
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.bake(type='NORMAL' if ch == 'N' else 'EMIT')
        pics[ch] = img
        img.filepath_raw = '%s/HZ_%s_%s.jpg' % (folder, name, ch)
        img.file_format = 'JPEG'
        s.render.image_settings.quality = 94
        img.save(quality=94)
    for m in mats:
        m.node_tree.links.new(m.node_tree.nodes['look'].outputs[0], m.node_tree.nodes['out'].inputs[0])
    b = baked(name, folder)
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(b)
        o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    return b


def bake_joined(name, objs, folder, size=2048, samples=32):
    """the same for a sheet that many objects share. Baked one after another, the margin of each paints over its neighbours'
    islands; one joined copy has a single margin that stays outside of all of them."""
    C = []
    for o in objs:
        c = o.copy()
        c.data = o.data.copy()
        bpy.context.scene.collection.objects.link(c)
        o.hide_render = True                                 # or it darkens its own copy
        C.append(c)
    bpy.context.view_layer.update()
    with bpy.context.temp_override(active_object=C[0], object=C[0], selected_objects=C, selected_editable_objects=C):
        bpy.ops.object.join()
    b = bake(name, [C[0]], folder, size, samples)
    bpy.data.objects.remove(C[0])
    for o in objs:
        o.hide_render = False
        o.data.materials.clear()
        o.data.materials.append(b)
        o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    return b


def baked(name, folder):
    m = bpy.data.materials.new('baked_' + name)
    m.use_nodes = True
    t, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in t if n.type == 'BSDF_PRINCIPLED')
    for ch, slot in (('C', 'Base Color'), ('R', 'Roughness'), ('M', 'Metallic'), ('N', None)):
        n = t.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load('%s/HZ_%s_%s.jpg' % (folder, name, ch))
        n.image.colorspace_settings.name = 'sRGB' if ch == 'C' else 'Non-Color'
        if slot:
            L.new(n.outputs[0], b.inputs[slot])
        else:
            k = t.new('ShaderNodeNormalMap')
            L.new(n.outputs[0], k.inputs['Color'])
            L.new(k.outputs[0], b.inputs['Normal'])
    return m


# ---------- photo studio ----------
def studio(floor=None, power=1.):
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new('w')
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.055, .060, .068, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.
    for loc, size, col, p in (((200, -900, 900), 700, (1, .90, .78), 9e6), ((-700, -500, 250), 500, (.65, .80, 1), 4e6), ((900, 500, 500), 600, (1, .70, .45), 7e6), ((0, -300, 1300), 1600, (.9, .95, 1), 5e6)):
        d = bpy.data.lights.new('l', 'AREA')
        d.size, d.energy, d.color = size, p * power, col
        o = bpy.data.objects.new('l', d)
        o.location = loc
        o.rotation_euler = (Vector((150, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        s.collection.objects.link(o)


def shot(path, eye, to, lens=60, size=(1920, 1080), samples=128, exposure=0., clip=5.):
    gpu()
    s = bpy.context.scene
    c = bpy.data.objects.get('Cam') or bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    if c.name not in s.collection.objects:
        s.collection.objects.link(c)
    c.location = eye
    c.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    c.data.lens, c.data.clip_start, c.data.clip_end = lens, clip, 1e6
    s.camera = c
    s.render.resolution_x, s.render.resolution_y = size
    s.cycles.samples, s.cycles.use_denoising = samples, True
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = exposure
    s.render.image_settings.file_format = 'JPEG'
    s.render.image_settings.quality = 92
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
