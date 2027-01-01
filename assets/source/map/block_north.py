"""Residential Block North: where everything stands. build() -> dict(pieces, puts, marks). Studs, x east, y north, z up, street at 0.
A put is (piece, x, y, z, rot, group); a mark is (folder, name, x, y, z, sx, sy, sz, rot, attributes)."""
import math
import numpy as np
import homes
import exits                                                 # noqa: F401  adds its pieces to props.ALL
import props
from mb import Piece
from homes import H, BASE

HALF = 566.
PRE = 'North'
OUTER = [(-960., -428, -566., -372), (566., -428, 960., -372), (372, 566., 428, 960.)]     # roads that go on behind the wall
WALL = 560.


def text(p, mat, s, size, w=None, depth=.0, both=False, res=2):
    """flat English lettering in the x-z plane facing -y, centred on x = 0, standing on z = 0"""
    import bpy
    c = bpy.data.curves.new('t', 'FONT')
    c.body, c.size, c.resolution_u, c.align_x, c.extrude = s, 1, res, 'CENTER', 0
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
        p.tube('Rust:steel', [(x, .9, -13), (x, .9, 9)], .16, 4, False), p.tube('Rust:steel', [(x, .9, 6), (x, 9, -13)], .13, 4, False)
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
          (-230, 184, -60, 200), (30, 184, 146, 230), (256, -160, 270, 10), (150, 60, 232, 74), (-125, -140, -82, -126), (-74, -8, 110, 4), (-20, 4, -12, 84), (104, 4, 112, 60)])
HOLES = [(-93.5, -172, -82.5, -138), (186.5, -262, 197.5, -228)]      # canal stairs


CUTS = []                                                    # holes that only their own tile knows about, so the other tiles stay as they are
LIDS = [(-93.5, -172, -82.5, -164), (186.5, -236, 197.5, -228)]      # part of a hole between the chamber below and the stair house: lawn again


def without(r, cuts):
    """rectangle minus the cuts, as rectangles"""
    L = [r]
    for u, v, w, h in cuts:
        N = []
        for a, b, c, d in L:
            if w <= a or c <= u or h <= b or d <= v:
                N.append((a, b, c, d))
                continue
            x0, x1 = max(a, u), min(c, w)
            N += [q for q in ((a, b, x0, d), (x1, b, c, d), (x0, b, x1, max(b, v)), (x0, min(d, h), x1, d)) if q[2] - q[0] > 1e-6 and q[3] - q[1] > 1e-6]
        L = N
    return L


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
        p = P.setdefault(t, Piece(PRE + 'Ground_%d_%d' % t))
        m, z = k
        for q in without((a, c, b, d), CUTS):
            p.rect(m, *q, z)
            p.solid(q[0], q[1], -4, q[2], q[3], z, m)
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
    for a, b, c, d in LIDS:                                  # after the tiles, so that nothing else changes
        t = int(((a + c) / 2 + HALF) // tile), int(((b + d) / 2 + HALF) // tile)
        p = P.setdefault(t, Piece(PRE + 'Ground_%d_%d' % t))
        p.rect('Ground', a, b, c, d, .12), p.solid(a, b, -4, c, d, .12, 'Ground')
    p = P['Outside'] = Piece(PRE + 'Ground_Outside')               # what one sees over the wall, nobody gets there
    F = 960.
    for a, b, c, d in ((-F, -F, F, -HALF), (-F, HALF, F, F), (-F, -HALF, -HALF, HALF), (HALF, -HALF, F, HALF)):
        p.rect('Ground', a, b, c, d, .1)
    for a, b, c, d in OUTER:
        p.rect('Asphalt', a, b, c, d, .16)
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
            sx, sy = T(i * 56 + (11.2 if kind == 'Panel' else 9), -23.3)
            put('SignHouse%d' % no, sx, sy, 6.4 if kind == 'Panel' else 6, rot, g)
            for _ in range(2):                               # air conditioners, ivy
                u, k = float(rng.choice([-17, -6 if 0 else 17])), int(rng.integers(1, max(2, f)))
                q = T(i * 56 + u, -22.5)
                put('ACUnit', *q, BASE + H * k + 1.2, rot, g)
            if rng.random() < .8:
                q = T(i * 56 + float(rng.choice([-18, 18])), -22.6)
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
    put('RoofSlogan', 88, 261, BASE + H * 9 + 13, 0, 'House5')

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
    put('SewerStairs', -88, -172, 0, 0, 'Canal'), put('SewerStairs', 192, -228, 0, 180, 'Canal')
    dress(put, box, mark, add, foot, rng)
    clear = canal_exits(put, -88, 192, -200)
    puts[:] = [q for q in puts if q[5] not in ('Plants', 'Trees') or all(math.hypot(q[1] - x, q[2] - y) > r for x, y, r in clear)]
    return dict(P=P, puts=puts, marks=marks, foot=foot, put=put, box=box, mark=mark, add=add, rng=rng)


def puddles(spots):
    """shallow water in the hollows of the road, ragged outline"""
    p, rng = Piece(PRE + 'Puddles'), np.random.default_rng(12)
    for x, y, r in spots:
        with p.at(x, y, .05, float(rng.uniform(-25, 25))):
            w = r * float(rng.uniform(1.5, 2.3))
            p.rect('Puddle', -w, -r, w, r, 0, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    return p


def markings():
    """worn paint: middle line, zebra crossings, parking bays"""
    p = Piece(PRE + 'RoadPaint')
    for x in range(-540, 560, 26):
        if not 350 < x < 450:
            p.decal(8, (x, -400, .04), (0, .5, 0), (6, 0, 0))
    for y in range(-340, 560, 26):
        p.decal(8, (400, y, .04), (.5, 0, 0), (0, 6, 0))
    for i in range(9):
        p.decal(8, (-172 + i * 6 - 24, -400, .045), (1.4, 0, 0), (0, 25, 0)) if 0 else p.decal(8, (60, -424 + i * 6, .045), (0, 1.3, 0), (8, 0, 0))
        p.decal(8, (376 + i * 6, -352, .045), (1.3, 0, 0), (0, 8, 0))
    for i in range(8):
        p.decal(8, (-52 + i * 10, 336, .04), (.4, 0, 0), (0, 10, 0))
    return p


def dress(put, box, mark, add, foot, rng):
    """street furniture, yard, trees, wall, landmarks, and the invisible markers of docs/BLOCKS.md"""
    U = lambda a, b: float(rng.uniform(a, b))
    solid = []                                               # circles that stay free of trees: x, y, r

    def P(n, x, y, r=0., g='Street', z=0., clear=0.):
        put(n, x, y, z, r, g)
        solid.append((x, y, clear or 5))
    # ---- two streets
    for i, x in enumerate(range(-520, 330, 85)):
        P('Lamp', x, -366, 0, z=.5) if i % 4 != 2 else P('PowerPole', x, -366, 90, z=.5)
    for i, x in enumerate(range(-480, 560, 85)):
        P('PowerPole', x, -436, 90, z=.5) if i % 2 else P('Lamp', x, -434, 180, z=.5)
    for i, y in enumerate(range(-300, 540, 85)):
        P('Lamp', 366, y, 90, z=.5) if i % 3 != 1 else P('PowerPole', 366, y, 0, z=.5)
        P('Lamp', 434, y + 40, -90, z=.5) if i % 2 else None
    for n, x, y, r in (('CarA', -430, -379, 88), ('CarB', -232, -380, -91), ('Carcass', -30, -414, 60), ('CarC', 40, -379, 92), ('CarB', 235, -421, 84), ('Carcass', 300, -392, 20), ('CarA', 379, -120, 2), ('CarC', 421, 90, 178), ('Carcass', 404, 250, 130), ('CarB', 379, 330, -3),
                       ('CarC', -46, 338, 4), ('Carcass', -27, 337, -3), ('CarA', 3, 339, 181), ('CarA', -346, -120, 1), ('Carcass', -345, 60, -8), ('CarB', 245, -60, 182), ('CarC', 120, 172, 90), ('Carcass', -420, 356, 70), ('CarB', -365, 350, 15), ('CarA', 60, -278, 88)):
        P(n, x, y, r, 'Cars', clear=9)
    P('BusStop', -20, -363, 0, z=.5), put('SignBus', -20, -366.4, 8.7, 0, 'Street')
    for x, y in ((-330, -362), (-60, -362), (90, -345), (180, -345), (362, -200), (362, 60), (362, 260), (100, 196), (-170, 192), (-364, -60)):
        P('TrashCan', x, y, U(0, 90), z=.5), P('Bench', x + (9 if y < -300 or y > 150 else 0), y + (0 if y < -300 or y > 150 else 9), 180 if y < -300 else 0 if y > 150 else 90 if x > 0 else -90, z=.5)
    for x, y in ((-250, -361), (150, -352), (361, 160), (-225, 188)):
        P('Hydrant', x, y, 0, z=.5)
    for x, y in ((-300, -400), (120, -410), (400, 20), (-346, -20), (244, 60), (-60, 172), (100, -278)):
        put('Manhole', x, y, .02, 0, 'Street')
    P('OpenManhole', -190, -408, 0)
    # ---- checkpoint of the army at the east end of the street, road blocks at every other end
    P('ArmyTruck', 500, -388, 96, 'Army', clear=16), P('Tent', 492, -462, 90, 'Army', clear=16), P('Mast', 466, -470, 0, 'Army')
    P('SignEvac', 520, -366, 0, 'Army')
    for x, y, r in ((452, -424, 90), (452, -412, 88), (455, -388, 70), (448, -376, 95), (-552, -422, 90), (-552, -410, 90), (-552, -398, 92), (-552, -386, 90), (-552, -375, 88), (378, 552, 0), (390, 552, 0), (402, 551, 3), (414, 552, 0), (424, 552, -2)):
        P('Barrier', x, y, r, 'Army')
    for x, y in ((-538, -414), (-537, -394), (392, 536), (412, 534), (440, -400)):
        P('Hedgehog', x, y, U(0, 90), 'Army')
    for x, y, r in ((470, -440, 0), (481, -440, 4), (459, -448, 80), (470, 460, 90)):
        P('Sandbags', x, y, r, 'Army')
    for x, y in ((478, -452), (483, -449), (150, 112), (156, 109)):
        P('BarrelRad', x, y, 0, 'Army')
    P('Helipad', 514, 485, 0, 'Army', clear=40), P('Windsock', 474, 515, 0, 'Army'), P('SignHelipad', 476, 466, -90, 'Army')
    P('SignWelcome', -505, -350, -25, clear=14)
    for x, y, r in ((-300, -358, 0), (150, 122, 0), (-128, -262, 180), (300, -352, 0), (346, -20, 90), (180, -130, 0)):
        P('SignRadiation', x, y, r)
    put('SignSewer', -88, -135.9, 8.5, 180, 'Canal'), put('SignSewer', 192, -264.1, 8.5, 0, 'Canal')
    # ---- the yard in the middle
    for n, x, y, r in (('RocketClimber', 60, 62, 20), ('Swings', 20, 40, 8), ('Swings', 34, 86, -80), ('Carousel', 86, 34, 0), ('Sandbox', 40, 22, 12), ('TireRow', 76, 92, 5), ('CarpetRack', -180, 60, 0), ('CarpetRack', 150, -40, 90),
                       ('ClothesLine', -200, 100, 10), ('ClothesLine', -200, 122, 6), ('ClothesLine', 170, -80, 80), ('Mound', -250, 60, 0), ('Mound', -40, -90, 0), ('Dumpster', -318, 130, 90), ('Dumpster', -318, 118, 90), ('Dumpster', 214, 140, 0), ('Dumpster', 224, -250, 180), ('Rubble', -90, 280, 40)):
        P(n, x, y, r, 'Yard', clear=15 if n in ('RocketClimber', 'Mound') else 9)
    for x, y, r in ((-28, 24, -90), (-28, 60, -90), (10, -13, 0), (64, -13, 0), (-160, 60, 90), (-120, -40, 90), (-190, -14, 0), (-144, -160, -90)):
        P('Bench', x, y, r, 'Yard')
    for x, y in ((-9, 12), (-9, 76), (100, 10), (-160, 12), (-122, -70), (-122, -200), (-141, 130), (-225, 12)):
        P('YardLamp', x, y, 0, 'Yard')
    for i in range(9):                                       # heating pipe on stilts along the west yard
        P('HeatPipe', -300, -240 + 14 + i * 28, 90, 'Yard') if i not in (4,) else None
    P('Tent', 130, -20, 15, 'Yard', clear=14), P('Pram', 70, 14, 40, 'Yard'), P('Campfire', 118, -48, 0, 'Yard')
    # ---- wall round the block; the streets stay shut by the road blocks
    n = int(2 * WALL // 14)
    for k in range(n):
        t = -WALL + 7 + k * 14 + (2 * WALL - n * 14) / 2
        for x, y, r in ((t, -WALL, 0), (t, WALL, 180), (-WALL, t, -90), (WALL, t, 90)):
            if (abs(x) == WALL and -430 < y < -370) or (y == WALL and 370 < x < 430):
                continue
            put('Fence', x, y, 0, r, 'Wall')
            if (k // 4) % 2:
                put('BarbedWire', x, y, 0, r, 'Wall')
    for x, y, r in ((-700, -640, 20), (-760, -250, 90), (-730, 160, 75), (-690, 560, 30), (-300, 760, 0), (60, 720, 8), (420, 770, -5), (740, 540, 100), (720, 120, 90), (770, -260, 80), (690, -680, 40), (180, -740, 0), (-250, -730, 5)):
        put('FarBlock', x, y, 0, r, 'Far')
    # ---- plants
    roads = [r for v in ROADS.values() for r in v]

    def free(x, y, r, road=3.):
        return all(not (a - road < x < c + road and b - road < y < d + road) for a, b, c, d in roads) and all(not (a - r < x < c + r and b - r < y < d + r) for a, b, c, d in [*foot, *HOLES]) and all(math.hypot(x - a, y - b) > c + r * .4 for a, b, c in solid)
    trees = []
    for _ in range(6000):
        x, y = U(-548, 548), U(-548, 548)
        edge = max(abs(x), abs(y)) > 442
        gap = 27 if edge else 38
        if len(trees) >= 185 or not free(x, y, 17) or any(math.hypot(x - a, y - b) < gap for a, b in trees) or math.hypot(x - 45, y - 50) < 70:
            continue
        trees.append((x, y))
        put(str(rng.choice(['Fir', 'BirchB', 'Poplar', 'Maple', 'BirchA'], p=[.42, .16, .16, .10, .16] if edge else [.05, .25, .10, .30, .30])), x, y, 0, U(0, 360), 'Trees')
    solid.extend((x, y, 1.5) for x, y in trees)
    for kind, n, r in (('BirchC', 40, 9), ('Shrub', 110, 4), ('GrassA', 190, 4), ('GrassB', 130, 4), ('LeafPile', 60, 5)):
        k = 0
        while k < n:
            x, y = U(-545, 545), U(-545, 545)
            if free(x, y, r, 1.):
                put(kind, x, y, .13, U(0, 360), 'Plants')
                k += 1
    for a, b, c, d in foot:                                  # weeds and leaves along the walls
        for _ in range(int((c - a + d - b) / 22)):
            if rng.random() < .5:
                x, y = U(a, c), b - 3 if rng.random() < .5 else d + 3
            else:
                x, y = a - 3 if rng.random() < .5 else c + 3, U(b, d)
            put(str(rng.choice(['GrassB', 'GrassA', 'Shrub'])), x, y, .13, U(0, 360), 'Plants')
    # ---- loot outside of the flats
    for t, x, y, z, r in (('AmmoBox', 488, -455, 0, 10), ('Crate', 494, -468, 0, 80), ('AmmoBox', 511, -379, 0, 40), ('Corpse', 462, -396, 0, 30), ('Crate', 505, 455, 0, 0), ('AmmoBox', 484, 500, 0, 60), ('MedCabinet', 129, -25.5, 0, 15) if 0 else ('Crate', 128, -22, 0, 15),
                          ('Corpse', 108, -36, 0, 200), ('Toolbox', -471, 398, 0, 20), ('Toolbox', -447, 400, 0, 200), ('Crate', -410, 403, 0, 0), ('Toolbox', -422, 316, 0, 90), ('Crate', -374, 314, 0, 10), ('Corpse', -196, -394, 0, 100), ('Crate', 120, -310, .5, 0), ('Crate', 150, -312, .5, 80), ('Corpse', 108, -322, .5, 20),
                          ('Toolbox', 184, 122, 0, 0), ('Crate', -100, -186, -19, 10), ('Corpse', -66, -212, -19, 70), ('AmmoBox', 200, -184, -19, 0), ('Toolbox', 176, -214, -19, 30), ('Corpse', 56, -204.6, -19, 90), ('Corpse', 70, 40, 0, 10)):
        box(t, x, y, z, r)
    # ---- markers: x, y, z = middle of the part
    for i, (x, y) in enumerate(((-535, -330), (-535, -120), (-535, 120), (-520, 300), (-535, 500), (-300, 530), (-80, 530), (180, 530), (330, 520), (535, 330), (535, 60), (535, -180), (330, -500), (60, -510), (-240, -510), (-480, -500))):
        mark('PlayerSpawns', 'Spawn%d' % (i + 1), x, y, .7, 4, 4, 1, math.degrees(math.atan2(x, -y)))
    for n, x, y, z, sx, sy, sz, b in (('House1', -228, -324, 30, 176, 60, 76, ''), ('House2', -64, -324, 30, 116, 60, 76, 'Cold'), ('House3South', -400, -172, 34, 60, 116, 84, ''), ('House3North', -400, -60, 34, 60, 116, 84, ''), ('House4', -144, 230, 32, 176, 60, 80, 'Hot'), ('House5Low', 88, 260, 30, 120, 60, 70, ''), ('House5High', 88, 260, 92, 120, 60, 54, 'Hot'),
                                      ('House6', 290, -74, 34, 60, 176, 84, ''), ('Playground', 45, 50, 14, 130, 110, 34, ''), ('Garages', -404, 357, 8, 190, 120, 24, 'Cold'), ('Canal', 52, -200, -12, 340, 60, 20, 'Hot'), ('Shop', 130, -318, 10, 72, 52, 26, 'Cold'), ('Crossing', 400, -400, 14, 110, 100, 36, ''), ('Substation', 190, 100, 10, 60, 60, 30, 'Hot')):
        mark('RadZones', n, x, y, z, sx, sy, sz, 0, **({'Bias': b} if b else {}))
    for i, (x, y, t) in enumerate(((0, -60, 'Gravity'), (190, 72, 'Electric'), (-230, 60, 'Thermal'), (-40, -400, 'Chemical'), (400, 180, 'Gravity'), (-400, 357, 'Electric'), (300, -400, ''), (130, 176, 'Thermal'), (-346, -240, 'Chemical'), (-90, 172, ''))):
        mark('Anomalies', 'Anomaly%d' % (i + 1), x, y, 3, 4, 4, 4, 0, **({'Type': t} if t else {}))
    for n, x, y, z, sx, sy, sz, k in (('Truck', 524, -400, 7, 26, 40, 14, 'Truck'), ('Helipad', 514, 485, 9, 56, 56, 18, 'Helipad'), ('CanalWest', -88, -200, -12.5, 24, 40, 13, 'Sewer'), ('CanalEast', 192, -200, -12.5, 24, 40, 13, 'Sewer')):
        mark('Extractions', n, x, y, z, sx, sy, sz, 0, Kind=k)
    mark('Entrances', 'Stairs', -88, -134, 3, 4, 4, 6), mark('Entrances', 'Stairs', 192, -266, 3, 4, 4, 6)
    for i, (x, y, t) in enumerate(((-460, -60, ''), (-480, 200, ''), (-200, 420, ''), (60, 440, ''), (480, 20, ''), (200, -80, ''), (-60, 20, ''), (-300, -400, ''), (150, -480, ''), (10, -200, ''), (0, 120, 'PackHunter'), (-250, -60, 'PackHunter'), (460, 250, 'PackHunter'), (150, 40, 'Burrower'), (-200, -500, 'Burrower'), (300, 350, 'BlindOne'), (-400, 230, 'BlindOne'), (0, -240, 'BlindOne'))):
        mark('MutantSpawns', 'Mutant%d' % (i + 1), x, y, -18 if (x, y) == (10, -200) else 1, 4, 4, 1, 0, **({'Type': t} if t else {}))
    add(markings(), puddles([(-380, -412, 6), (-160, -386, 7), (90, -396, 5), (200, -384, 8), (340, -416, 7), (408, -260, 7), (392, 60, 6), (414, 300, 8), (-346, -180, 5), (-344, 100, 5), (20, 172, 5), (245, -160, 5), (-430, 360, 8), (-20, -278, 5), (-20, 318, 6)]))
    put(PRE + 'RoadPaint', 0, 0, 0, 0, 'Ground'), put(PRE + 'Puddles', 0, 0, 0, 0, 'Ground')


def canal_exits(put, x, e, y):
    """rescue shaft in both chambers, lit post at both ways down. Returns circles without plants"""
    put('ExitShaft', x, y - 17, -19, 180, 'Canal'), put('ExitShaft', e, y + 17, -19, 0, 'Canal')
    put('ExitPost', x + 8.6, y + 65, 0, 180, 'Canal'), put('ExitPost', e - 8.6, y - 65, 0, 0, 'Canal')
    return [(x + 8.6, y + 65, 5), (e - 8.6, y - 65, 5)]


def topslab():
    p = Piece('TopSlab')
    homes.slab(p, 'Stucco:white')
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
