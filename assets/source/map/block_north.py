"""Residential Block North: where everything stands. build() -> dict(pieces, puts, marks). Studs, x east, y north, z up, street at 0.
A put is (piece, x, y, z, rot, group); a mark is (folder, name, x, y, z, sx, sy, sz, rot, attributes)."""
import math
import numpy as np
import homes
import props
from mb import Piece
from homes import H, BASE

HALF = 566.
WALL = 560.


def text(p, mat, s, size, w=None, depth=.0, both=False):
    """flat English lettering in the x-z plane facing -y, centred on x = 0, standing on z = 0"""
    import bpy
    c = bpy.data.curves.new('t', 'FONT')
    c.body, c.size, c.resolution_u, c.align_x, c.extrude = s, 1, 2, 'CENTER', 0
    o = bpy.data.objects.new('t', c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V = np.array([v.co[:] for v in me.vertices])
    F = [tuple(f.vertices) for f in me.polygons]
    cap = V[:, 1].max() - max(0, V[:, 1].min())
    k = size / cap
    if w:
        k = min(k, w / (V[:, 0].max() - V[:, 0].min()))
    kx = (V[:, 0].max() + V[:, 0].min()) / 2
    P = lambda i, y: ((V[i, 0] - kx) * k, y, V[i, 1] * k)
    E = {}
    for f in F:
        p.poly(mat, [P(i, 0) for i in f], (0, -1, 0))
        if both or depth:
            p.poly(mat, [P(i, depth) for i in f], (0, 1, 0))
        for a, b in zip(f, f[1:] + f[:1]):
            E[(a, b)] = 1
    if depth:
        for a, b in E:
            if (b, a) not in E:
                A, B = V[a], V[b]
                p.poly(mat, [P(a, 0), P(b, 0), P(b, depth), P(a, depth)], (-(A[1] - B[1]), 0, A[0] - B[0]))
    o.to_mesh_clear()
    bpy.data.objects.remove(o), bpy.data.curves.remove(c)


def signs():
    out = []

    def board(name, lines, w, h, back, ink, post=0, size=None):
        p = Piece(name)
        p.box(back, -w / 2, 0, post, w / 2, .25, post + h)
        for x in (-w / 2 + 1, w / 2 - 1) if post else ():
            p.tube('Rust:steel', [(x, .4, 0), (x, .4, post + h)], .16, 5, False)
            p.solid(x - .3, 0, 0, x + .3, .6, post + h)
        n = len(lines)
        for i, s in enumerate(lines):
            with p.at(0, -.04, post + h - (i + 1) * h / n + h / n * .22):
                text(p, ink, s, (size or h / n * .56), w * .88)
        out.append(p)
    board('SignWelcome', ['SECTOR 7', 'RESIDENTIAL BLOCK NORTH'], 26, 7, 'Rust:teal', 'Rust:white', 6)
    board('SignRadiation', ['DANGER', 'RADIATION', 'NO ENTRY'], 7.5, 5.4, 'Rust:yellow', 'Rust:dark', 3.2)
    board('SignEvac', ['EVACUATION POINT'], 15, 2.6, 'Rust:white', 'Rust:wine', 6.4)
    board('SignSewer', ['CANAL ACCESS'], 8, 1.4, 'Rust:white', 'Rust:dark')
    board('SignBus', ['NORTH ESTATE'], 11, 1.5, 'Rust:white', 'Rust:dark')
    board('SignGarages', ['GARAGES'], 9, 2, 'Rust:teal', 'Rust:white', 5)
    board('SignHelipad', ['HELIPAD', 'KEEP CLEAR'], 9, 3.6, 'Rust:white', 'Rust:wine', 5)
    for i in range(1, 7):
        board('SignHouse%d' % i, ['HOUSE %d' % i], 5.4, 1.5, 'Rust:white', 'Rust:dark')
    p = Piece('SignGrocery')
    text(p, 'Rust:white', 'GROCERY', 4, 36, .5)
    out.append(p)
    p = Piece('RoofSlogan')
    text(p, 'Panel:red', 'THE ATOM SERVES US', 9, 104, .6)
    for x in range(-50, 51, 10):
        p.tube('Rust:steel', [(x, .9, -4.5), (x, .9, 9)], .16, 4, False), p.tube('Rust:steel', [(x, .9, 6), (x, 6, -4.5)], .13, 4, False)
    for z in (.4, 7.6):
        p.tube('Rust:steel', [(-52, .9, z), (52, .9, z)], .13, 4, False)
    out.append(p)
    return out


# ---------- furniture sets, one piece per flat ----------
SETS = ([('Stove', -26, -12, 90), ('Sink', -26.3, -16.2, 90), ('Fridge', -26, -7, 90), ('Table', -21, -.8, 0), ('Chair', -23.8, -1, 80), ('Bath', -8.9, -6, 90), ('Toilet', -14.8, -8.2, 90), ('Bed', -9.6, -17, 0),
         ('Television', -14.7, 18, 90), ('Sofa', -2.2, 17.2, -90), ('WallCarpet', -.42, 17.2, -90), ('Bookcase', -13.2, 7.1, 180), ('Bed', -25.1, 14.5, 0)],
        [('Stove', -26, -14, 90), ('Sink', -26.3, -9.6, 90), ('Table', -20.5, -8, 90), ('ChairDown', -19.6, -2, 40), ('Bath', -8.9, -6, 90), ('Pram', -4, 2.5, 30), ('Bookcase', -8.6, -11, 0), ('Sofa', -12.6, 19.6, 0),
         ('Table', -6.5, 14.5, 15), ('Chair', -9.6, 14, 100), ('WallCarpet', -27.4, 13, 90), ('Bed', -25.1, 13.4, 0), ('Picture', -7, 6.32, 180)],
        [('Fridge', -26, -8.6, 90), ('Sink', -26.3, -14, 90), ('ChairDown', -21, -9, 130), ('Bath', -8.9, -6, 90), ('Toilet', -14.8, -8.2, 90), ('Television', -13.8, 7.4, 180), ('Table', -9, 17.5, 80), ('ChairDown', -5, 10, 200),
         ('Campfire', -8, 12.4, 0), ('Bed', -20.4, 19.4, 90)],
        [('Stove', -26, -12, 90), ('Table', -25.6, -1, 90), ('Chair', -22.5, -1.4, -80), ('Toilet', -14.8, -8.2, 90), ('Bed', -9.6, -17, 0), ('Sofa', -2.2, 12, -90), ('Picture', -.42, 12, -90), ('Bookcase', -.95, 19.3, -90), ('Television', -14.7, 17, 90), ('Bed', -25.1, 12, 0), ('Chair', -20, 18, 200)])
# places for a container in the left flat
SLOTS = (('Wardrobe', -21.8, 5.5, 180), ('Wardrobe', -12.5, -11.4, 0), ('MedCabinet', -12, -9.66, 180), ('Toolbox', -3.2, 4.9, 170), ('Crate', -18.4, 19.8, 8), ('AmmoBox', -13.8, 4.8, 0), ('Corpse', -11, 11.4, 65), ('Safe', -17.9, 7.4, -90))


def fits():
    out = []
    lib = {}
    for i, S in enumerate(SETS):
        for side in (-1, 1):
            p = Piece('Fit%d%s' % (i, 'LR'[side > 0]))
            for n, x, y, r in S:
                # mirrored by moving and turning, so nothing is written the wrong way round
                with p.at(x * -side, y, 0, r * -side):
                    q = lib.get(n) or lib.setdefault(n, props.ALL[n]())
                    for m, F in q.faces.items():
                        for P, U, N in F:
                            R = p.M[:3, :3]
                            p.faces.setdefault(m, []).append((P @ R.T + p.M[:3, 3], U, N @ R.T))
                    for c in q.col:
                        p.solid(*c)
            out.append(p)
    return out


# ---------- ground ----------
ROADS = dict(
    asphalt=[(-HALF, -428, HALF, -372), (372, -372, 428, HALF), (-358, -290, -334, 184), (-358, 160, 372, 184), (232, -290, 256, 184), (-358, -290, 372, -266), (-144, -372, -120, -266),
             (-500, 330, -300, 384), (-358, 184, -334, 340), (428, 470, 480, 500), (-60, 300, 20, 350)],
    walk=[(-HALF, -442, HALF, -428), (-HALF, -372, 372, -356), (356, -356, 372, HALF), (428, -372, 442, HALF), (372, -372, 372, -372), (60, -356, 200, -290), (-139, -266, -125, -60), (-226, -8, -74, 4), (-156, 4, -144, 160), (-372, -230, -358, 0),
          (-230, 184, -60, 200), (30, 184, 146, 230), (256, -160, 270, 10), (150, 60, 232, 74), (-125, -140, -82, -126), (185, -140, 232, -126)])
HOLES = [(-93.5, -172, -82.5, -138), (186.5, -172, 197.5, -138)]      # canal stairs


def ground(boxes):
    """street, pavement and lawn cut into tiles; pavement .5 high with kerbs, ragged grass along every hard edge"""
    tile = 142.
    xs, ys = {-HALF, HALF}, {-HALF, HALF}
    L = [('Asphalt', 0., *r) for r in ROADS['asphalt']] + [('Walk', .5, *r) for r in ROADS['walk']]
    # roads win over pavement where they cross
    L = [l for l in L if l[0] == 'Walk'] + [l for l in L if l[0] == 'Asphalt']
    H_ = [('', 0, *r) for r in HOLES] + [('', 0, *r) for r in boxes]
    for l in L + H_:
        xs |= {l[2], l[4]}
        ys |= {l[3], l[5]}
    q = -HALF
    while q < HALF:
        xs.add(q), ys.add(q)
        q += tile
    X, Y = sorted(xs), sorted(ys)
    G = {}
    for i, (a, b) in enumerate(zip(X, X[1:])):
        for j, (c, d) in enumerate(zip(Y, Y[1:])):
            x, y = (a + b) / 2, (c + d) / 2
            k = ('Ground', .12)
            for l in L:
                if l[2] < x < l[4] and l[3] < y < l[5]:
                    k = l[:2]
            for l in H_:
                if l[2] < x < l[4] and l[3] < y < l[5]:
                    k = None
            G[i, j] = k
    P, rng = {}, np.random.default_rng(4)
    for (i, j), k in G.items():
        if not k:
            continue
        a, b, c, d = X[i], X[i + 1], Y[j], Y[j + 1]
        t = int(((a + b) / 2 + HALF) // tile), int(((c + d) / 2 + HALF) // tile)
        p = P.setdefault(t, Piece('Ground_%d_%d' % t))
        m, z = k
        p.rect(m, a, c, b, d, z)
        p.solid(a, c, -4, b, d, z, m)
        for di, dj, e, f, n in ((1, 0, (b, c), (b, d), (1, 0)), (-1, 0, (a, c), (a, d), (-1, 0)), (0, 1, (a, d), (b, d), (0, 1)), (0, -1, (a, c), (b, c), (0, -1))):
            o = G.get((i + di, j + dj))
            if not o:
                continue
            if o[1] < z - .01:
                p.poly('Stone' if m == 'Walk' else 'Ground', [(*e, o[1]), (*f, o[1]), (*f, z), (*e, z)], (*n, 0))
            if m == 'Walk' and o[0] == 'Asphalt':          # kerb stone
                w = .8
                q = [e, f, (f[0] - n[0] * w, f[1] - n[1] * w), (e[0] - n[0] * w, e[1] - n[1] * w)]
                p.poly('Stone', [(*v, z + .03) for v in q], (0, 0, 1))
            if o[0] == 'Ground' and m != 'Ground':
                len_ = math.hypot(f[0] - e[0], f[1] - e[1])
                r = max(1, round(len_ / 9))
                for s in range(r):
                    u = (s + .5) / r
                    x, y = e[0] + (f[0] - e[0]) * u, e[1] + (f[1] - e[1]) * u
                    h = 2.4 + rng.uniform(-.6, 1.2)
                    al = len_ / r / 2
                    # cell 5: soil at the lower edge, ragged towards the top; lower edge on the lawn side
                    ux, uy = -n[1] * al, n[0] * al
                    p.card('Decal', (x - n[0] * h * .9, y - n[1] * h * .9, z + .05 + .008 * (s % 3)), (ux * (1 if rng.random() < .5 else 1), uy, 0), (-n[0] * h, -n[1] * h, 0), 5, 4, nrm=(0, 0, 1), both=False)
    return list(P.values())


# ---------- the plan ----------
def build(seed=1986):
    rng = np.random.default_rng(seed)
    P, puts, marks = {}, [], []
    add = lambda *ps: [P.__setitem__(p.name, p) for p in ps]

    def put(n, x, y, z=0., r=0., g='Street'):
        if n not in P and n in props.ALL:
            add(props.ALL[n]())
        puts.append((n, float(x), float(y), float(z), float(r), g))

    def mark(f, n, x, y, z, sx, sy, sz, r=0., **kw):
        marks.append((f, n, float(x), float(y), float(z), float(sx), float(sy), float(sz), float(r), kw))

    def box(n, x, y, z=0., r=0.):                            # a container to open
        put(n, x, y, z, r, 'Containers')
    add(*signs()), add(*fits())
    for st, nm in (('panel', 'Panel'), ('brick', 'Brick')):
        add(homes.storey(nm + 'G', st, 0, True), *[homes.storey('%s%d' % (nm, i), st, i) for i in (1, 2, 3)])
        for t, e in (('', (False, False)), ('L', (True, False)), ('R', (False, True)), ('LR', (True, True))):
            add(homes.roof(nm + 'Roof' + t, st, e))
    foot = []
    boxes = 0

    def house(no, kind, x, y, rot, floors, side=(True, True), mural=0):
        """floors: storeys of every section in local +x order. x, y = middle of the first section"""
        nonlocal boxes
        a = math.radians(rot)
        g = 'House%d' % no
        T = lambda u, v: (x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v)
        n = len(floors)
        c = [T(u, v) for u in (-28, (n - 1) * 56 + 28) for v in (-22, 22)]
        foot.append((min(q[0] for q in c), min(q[1] for q in c), max(q[0] for q in c), max(q[1] for q in c)))
        for i, f in enumerate(floors):
            px, py = T(i * 56, 0)
            for k in range(f):
                v = 0 if k == 0 else 1 + (k + i + no) % 3
                put(kind + ('G' if k == 0 else str(v)), px, py, BASE + H * k, rot, g)
                for s in (-1, 1):
                    st = int(rng.integers(4))
                    if v == 2 and st in (0, 3):              # a hole in the wall between the flats needs a clear way
                        st = 2
                    if rng.random() < .9:
                        put('Fit%d%s' % (st, 'LR'[s > 0]), px, py, BASE + H * k, rot, g)
                    if rng.random() < .52:
                        busy = [(q[1], q[2]) for q in SETS[st]]
                        free = [q for q in SLOTS if all(math.hypot(q[1] - bx, q[2] - by) > 4.2 for bx, by in busy)] or [SLOTS[2]]
                        free = [q for q in free if q[0] != 'Safe' or k >= 2]
                        q = free[int(rng.integers(len(free)))]
                        cx, cy = T(i * 56 + q[1] * -s, q[2])
                        box(q[0], cx, cy, BASE + H * k, rot + q[3] * -s)
            L = i == 0 or floors[i - 1] < f
            R = i == n - 1 or floors[i + 1] < f
            L, R = L and (i > 0 or side[0]), R and (i < n - 1 or side[1])
            whole = f == max(floors)
            if whole:
                put(kind + 'Roof' + ('L' if L else '') + ('R' if R else ''), px, py, BASE + H * f, rot, g)
            for q, s in ((L, -1), (R, 1)):
                if q:
                    m = 1 if (mural and i == (0 if mural < 0 else n - 1) and s == mural) else 0
                    e = '%sEnd%d%s%s' % (kind, f, 'L' if s < 0 else 'R', 'M' if m else '')
                    if e not in P:
                        add(homes.gable(e, kind.lower(), f, s, bool(m)))
                    put(e, px, py, BASE, rot, g)
            sx, sy = T(i * 56 + (8.6 if kind == 'Panel' else 9), -23.3)
            put('SignHouse%d' % no, sx, sy, 6.4 if kind == 'Panel' else 6, rot, g)
            for _ in range(2):                               # air conditioners, ivy
                u, k = float(rng.choice([-17, -6 if 0 else 17])), int(rng.integers(1, max(2, f)))
                q = T(i * 56 + u, -22.5)
                put('ACUnit', *q, BASE + H * k + 1.2, rot, g)
            if rng.random() < .8:
                q = T(i * 56 + float(rng.choice([-26, 27])), -22.6)
                put('IvyWall', *q, 0, rot, 'Plants')
            q = T(i * 56 + float(rng.uniform(-20, 20)), 22.6)
            put('IvyWall', *q, 0, rot + 180, 'Plants')
        return T

    house(1, 'Brick', -284, -324, 0, [4, 4, 4])
    house(2, 'Brick', -92, -324, 0, [4, 4])
    # the way through between house 1 and 2 closes both ends
    puts[:] = [q for q in puts if not (q[0].startswith('BrickEnd') and abs(q[1] + (172 if q[0].endswith('R') else 92)) < 1)]
    add(homes.passage('Passage', 4))
    put('Passage', -132, -324, BASE, 0, 'House1')
    foot.append((-144, -346, -120, -302)) if 0 else None
    house(3, 'Panel', -400, -200, 90, [5, 5, 5, 5], mural=-1)
    house(4, 'Panel', -200, 230, 0, [5, 5, 3])
    house(5, 'Panel', 60, 260, 0, [9, 9])
    house(6, 'Panel', 290, -18, -90, [5, 5, 5], mural=1)
    # collapsed corner of house 4: open third storey, torn plates, rubble
    x4 = -88
    for z in (0, 1, 2):
        put('BrokenSlab', x4 - 28, 230, BASE + H * (3 + z) if z else BASE + H * 3 + .1, 0, 'House4') if z else None
    for dx, dy, s in ((-14, 6, 0), (12, -4, 60), (4, 14, 130)):
        put('Rubble', x4 + dx, 230 + dy, BASE + H * 3 - .4, s, 'House4')
    for dx, dy, s in ((40, 0, 0), (38, 22, 70), (44, -20, 120)):
        put('Rubble', x4 + dx, 230 + dy, 0, s, 'House4')
    add(topslab())
    put('TopSlab', x4, 230, BASE + H * 3, 0, 'House4')
    put('RoofSlogan', 88, 240, BASE + H * 9 + 7.6, 0, 'House5')

    put('Shop', 130, -318, .5, 0, 'Shop')
    put('SignGrocery', 130, -338.3, .5 + 15.8, 0, 'Shop')
    foot.append((98, -336, 162, -300))
    for i in range(9):
        put('Garage', -484 + i * 12.4, 402, 0, 0, 'Garages'), put('GarageDoor', -484 + i * 12.4, 402, 0, 0, 'Garages') if i % 3 else None
        put('Garage', -424 + i * 12.4, 312, 0, 180, 'Garages'), put('GarageDoor', -424 + i * 12.4, 312, 0, 180, 'Garages') if i % 4 else None
    foot.append((-490, 392, -378, 412)), foot.append((-430, 302, -318, 322))
    put('SignGarages', -330, 390, 0, 0)
    put('Substation', 190, 100, 0, 180, 'Shop')
    # canal
    for i in range(8):
        put('SewerTunnel', -46 + i * 28, -200, 0, 0, 'Canal')
    put('SewerRoom', -88, -200, 0, 0, 'Canal'), put('SewerRoom', 192, -200, 0, 180, 'Canal')
    put('SewerStairs', -88, -172, 0, 0, 'Canal')
    return dict(P=P, puts=puts, marks=marks, foot=foot, put=put, box=box, mark=mark, add=add, rng=rng)


def topslab():
    p = Piece('TopSlab')
    homes.slab(p)
    for a, b, c, d in ((-28, -22, -7, 22), (7, -22, 28, 22), (-7, -7, 7, 22)):
        p.rect('Concrete', a, b, c, d, .02)
    for a, b, h in ((-28, -22, 7), (-21, -12, 3), (8, 15, 5), (22, 28, 2)):
        p.wall('x', -22, 1, a, b, -1, h, (), 'Panel:pale', 'Paper:rose', 'Concrete', top=True)
    for a, b, h in ((-28, -17, 6), (-9, 2, 2.4), (12, 24, 8)):
        p.wall('x', 22, 1, a, b, -1, h, (), 'Paper:mint', 'Panel:pale', 'Concrete', top=True)
    for u0, u1, h in ((4, 22, 9), (-12, 4, 4)):
        p.wall('y', -16, .6, u0, u1, 0, h, (), 'Paper:rose', 'Paper:mint', 'Concrete', top=True)
    p.wall('x', 6, .6, -16, -2, 0, 5, (), 'Paper:rose', 'Paper:lemon', 'Concrete', top=True)
    return p
