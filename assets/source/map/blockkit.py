"""What every city block shares: streets, wall, lamps, plants, canal, furnished wings, markers. A block module makes a Site, places its own things and returns site.done()."""
import math
import numpy as np
import block_north as north
import civic
import fixes
import homes
import interior
import works
import props
from mb import Piece
from block_north import HALF, WALL, text


class Site:
    def __init__(s, pre, seed, whole=()):
        s.pre, s.rng, s.P, s.puts, s.marks, s.foot, s.holes, s.lids, s.cuts, s.clear, s.solid, s.whole = pre, np.random.default_rng(seed), {}, [], [], [], [], [], [], [], [], set(whole)
        s.asphalt, s.walk, s.paint, s.wet, s.loot = [], [], [], [], 0
        s.U = lambda a, b: float(s.rng.uniform(a, b))

    # ---------- placing ----------
    def add(s, *ps):
        for p in ps:
            s.P[p.name] = p

    def put(s, n, x, y, z=0., r=0., g='Street', clear=None):
        if n not in s.P and n in props.ALL:
            s.add(props.ALL[n]())
        assert n in s.P, n
        s.puts.append((n, float(x), float(y), float(z), float(r), g))
        if clear is not None:
            s.solid.append((x, y, clear))

    def box(s, n, x, y, z=0., r=0.):
        s.put(n, x, y, z, r, 'Containers')

    def mark(s, f, n, x, y, z, sx, sy, sz, r=0., **kw):
        s.marks.append((f, n, *map(float, (x, y, z, sx, sy, sz, r)), kw))

    def sign(s, name, lines, w, h, back='Rust:white', ink='Rust:dark', post=0, size=None):
        p = Piece(name)
        p.box(back, -w / 2, 0, post, w / 2, .25, post + h)
        for x in (-w / 2 + 1, w / 2 - 1) if post else ():
            p.tube('Rust:steel', [(x, .4, 0), (x, .4, post + h)], .16, 5, False), p.solid(x - .3, 0, 0, x + .3, .6, post + h)
        for i, t in enumerate(lines):
            n = len(lines)
            with p.at(0, -.04, post + h - (i + 1) * h / n + h / n * .22):
                text(p, ink, t, size or h / n * .56, w * .88)
        s.add(p)
        return name

    def letters(s, name, t, size, w, mat='Rust:white', depth=.5, legs=0):
        p = Piece(name)
        if legs:                                             # steel frame that holds the letters up on a roof
            for i in range(int(w // 11) + 1):
                x = -w / 2 + w * i / int(w // 11)
                p.tube('Rust:steel', [(x, .9, -legs), (x, .9, size)], .16, 4, False), p.tube('Rust:steel', [(x, .9, size * .7), (x, 7, -legs)], .13, 4, False)
            for z in (.3, size * .8):
                p.tube('Rust:steel', [(-w / 2, .9, z), (w / 2, .9, z)], .13, 4, False)
        text(p, mat, t, size, w, depth)
        s.add(p)
        return name

    # ---------- buildings ----------
    def wing(s, *a, **k):
        r = civic.wing(s, *a, **k)
        return r

    def furnish(s, T, mids, floors, rot, rule, joints=None, p=.27, z0=civic.GF):
        """rule(module, floor, side, half) -> room type or None. side -1 front, 1 back; half -1 / 1; the small room behind the stairs has half 0"""
        J = joints or {}
        for i, (k, c) in enumerate(mids):
            for f in range(floors):
                for side in (-1, 1):
                    if i in J and J[i][0] == side and f < J[i][1] or k == 'O' or (k == 'E' and f == 0 and side < 0) or (k == 'S' and side < 0):
                        continue
                    for h in ((-1, 1) if k != 'S' else (0,)):
                        t = rule(k, f, side, h)
                        if not t:
                            continue
                        v = int(s.rng.integers(len(interior.ROOMS[t])))
                        n = 'Room_%s%d' % (t, v)
                        if n not in s.P:
                            s.add(interior.compose(n, interior.ROOMS[t][v]))
                        r = 0 if side < 0 else 180
                        if k == 'S':                         # narrower room: only things without furniture on both sides
                            t, v, n = 'store', 0, None
                        x, y = T(c + 8 * h, 15 * side)
                        if n and s.P[n].faces:
                            s.put(n, x, y, z0 + 12 * f, rot + r, s.group)
                        if s.rng.random() < p:
                            L = interior.slots(t, v) if n else [('Crate', -3.5, -7, 0), ('Toolbox', 3.5, -7, 0)]
                            if L:
                                q = L[int(s.rng.integers(len(L)))]
                                g = 1 if side < 0 else -1
                                s.box(q[0], *T(c + 8 * h + g * q[1], 15 * side + g * q[2]), z0 + 12 * f, rot + r + q[3])
                                s.loot += 1

    def house(s, no, kind, x, y, rot, floors, side=(True, True), p=.5):
        """row of the approved apartment houses; floors = storeys of every 56 wide section in local +x order, x, y = middle of the first"""
        nm, B, H = kind.capitalize(), north.BASE, north.H
        if nm + 'G' not in s.P:
            s.add(homes.storey(nm + 'G', kind, 0, True), *[homes.storey('%s%d' % (nm, i), kind, i) for i in (1, 2, 3)])
            for t, e in (('', (False, False)), ('L', (True, False)), ('R', (False, True)), ('LR', (True, True))):
                s.add(homes.roof(nm + 'Roof' + t, kind, e))
        if 'Fit0L' not in s.P:
            s.add(*north.fits())
        a, g, n, r = math.radians(rot), 'House%d' % no, len(floors), s.rng
        T = lambda u, v: (x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v)
        c = [T(u, v) for u in (-28, (n - 1) * 56 + 28) for v in (-22, 22)]
        s.foot.append((min(q[0] for q in c), min(q[1] for q in c), max(q[0] for q in c), max(q[1] for q in c)))
        for i, f in enumerate(floors):
            px, py = T(i * 56, 0)
            for k in range(f):
                v = 0 if k == 0 else 1 + (k + i + no) % 3
                s.put(nm + ('G' if k == 0 else str(v)), px, py, B + H * k, rot, g)
                for q in (-1, 1):
                    st = int(r.integers(4))
                    st = 2 if v == 2 and st in (0, 3) else st
                    s.put('Fit%d%s' % (st, 'LR'[q > 0]), px, py, B + H * k, rot, g)
                    if r.random() < p:
                        free = [w for w in north.SLOTS if all(math.hypot(w[1] - b[1], w[2] - b[2]) > 4.2 for b in north.SETS[st]) and (w[0] != 'Safe' or k >= 2)] or [north.SLOTS[2]]
                        w = free[int(r.integers(len(free)))]
                        s.box(w[0], *T(i * 56 + w[1] * -q, w[2]), B + H * k, rot + w[3] * -q)
            L, R = (i == 0 and side[0]) or (i > 0 and floors[i - 1] < f), (i == n - 1 and side[1]) or (i < n - 1 and floors[i + 1] < f)
            s.put(nm + 'Roof' + 'L' * bool(L) + 'R' * bool(R), px, py, B + H * f, rot, g)
            for q, w in ((L, -1), (R, 1)):
                if q:
                    e = '%sEnd%d%s' % (nm, f, 'L' if w < 0 else 'R')
                    if e not in s.P:
                        s.add(homes.gable(e, kind, f, w, False))
                    s.put(e, px, py, B, rot, g)
            s.put('IvyWall', *T(i * 56 + float(r.uniform(-20, 20)), 22.6), 0, rot + 180, 'Plants')
        return T

    def canal(s, x, y, n):
        """two chambers with stairs to the street, n tunnel pieces of 28 between them; the west stairs go north, the east ones south"""
        e = x + 56 + 28 * n
        for i in range(n):
            s.put('SewerTunnel', x + 42 + i * 28, y, 0, 0, 'Canal')
        s.put('SewerRoom', x, y, 0, 0, 'Canal'), s.put('SewerRoom', e, y, 0, 180, 'Canal')
        s.put('SewerStairs', x, y + 28, 0, 0, 'Canal'), s.put('SewerStairs', e, y - 28, 0, 180, 'Canal')
        s.holes += [(x - 5.5, y + 28, x + 5.5, y + 62), (e - 5.5, y - 62, e + 5.5, y - 28)]
        s.lids += [(x - 5.5, y + 28, x + 5.5, y + 36), (e - 5.5, y - 36, e + 5.5, y - 28)]
        s.sign('SignSewer', ['CANAL ACCESS'], 8, 1.4)
        s.put('SignSewer', x, y + 64.1, 8.5, 180, 'Canal'), s.put('SignSewer', e, y - 64.1, 8.5, 0, 'Canal')
        s.solid += [(x, y + 48, 20), (e, y - 48, 20)]
        s.clear += north.canal_exits(s.put, x, e, y)
        for k, a in (('CanalWest', x), ('CanalEast', e)):
            s.mark('Extractions', k, a, y, -12.5, 24, 40, 13, 0, Kind='Sewer')
        s.mark('Entrances', 'Stairs', x, y + 66, 3, 4, 4, 6), s.mark('Entrances', 'Stairs', e, y - 66, 3, 4, 4, 6)
        s.mark('RadZones', 'Canal', (x + e) / 2, y, -12, e - x + 56, 60, 20, 0, Bias='Hot')
        m = (x + e) / 2
        s.mark('MutantSpawns', 'Tunnel', m, y + 4.8, -18, 4, 4, 1)
        for t, a, b, r in (('Crate', x - 12, y + 14, 10), ('Corpse', x + 22, y - 12, 70), ('AmmoBox', e + 8, y + 16, 0), ('Toolbox', e - 16, y - 14, 30), ('Corpse', m + 14, y - 4.6, 90)):
            s.box(t, a, b, -19, r)

    # ---------- street ----------
    def lamps(s, x0, y0, x1, y1, r, every=85., pole=4):
        n = max(1, round(math.hypot(x1 - x0, y1 - y0) / every))
        for i in range(n + 1):
            u = i / n
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            if any(a < x < c and b < y < d for a, b, c, d in s.asphalt):
                continue
            s.put('PowerPole' if pole and i % pole == 2 else 'Lamp', x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, .5, r + (90 if pole and i % pole == 2 else 0), 'Street', 5)

    def zebra(s, x, y, across):
        """crossing; across = 'x' when people walk along x"""
        for i in range(9):
            s.paint.append((8, (x, y - 24 + i * 6, .045), (0, 1.3, 0), (8, 0, 0)) if across == 'y' else (8, (x - 24 + i * 6, y, .045), (1.3, 0, 0), (0, 8, 0)))

    def middle(s, x0, y0, x1, y1):
        L = math.hypot(x1 - x0, y1 - y0)
        d = ((x1 - x0) / L, (y1 - y0) / L)
        for i in range(int(L // 26)):
            q = 13 + i * 26
            s.paint.append((8, (x0 + d[0] * q, y0 + d[1] * q, .04), (-d[1] * .5, d[0] * .5, 0), (d[0] * 6, d[1] * 6, 0)))

    def ring(s):
        """wall round the block with road blocks where a street leaves it"""
        gate = {'S': [], 'N': [], 'W': [], 'E': []}
        for a, b, c, d in s.asphalt:
            for k, hit, u, v in (('S', b <= -HALF, a, c), ('N', d >= HALF, a, c), ('W', a <= -HALF, b, d), ('E', c >= HALF, b, d)):
                if hit:
                    gate[k].append((u, v))
        n = int(2 * WALL // 14)
        for k in range(n):
            t = -WALL + 7 + k * 14 + (2 * WALL - n * 14) / 2
            for q, x, y, r in (('S', t, -WALL, 0), ('N', t, WALL, 180), ('W', -WALL, t, -90), ('E', WALL, t, 90)):
                if any(u - 2 < t < v + 2 for u, v in gate[q]):
                    continue
                s.put('Fence', x, y, 0, r, 'Wall')
                if (k // 4) % 2:
                    s.put('BarbedWire', x, y, 0, r, 'Wall')
        for q, G in gate.items():
            for u, v in G:
                m = max(1, round((v - u) / 11.5))
                for i in range(m):
                    t, w = u + (v - u) * (i + .5) / m, -WALL + 8 + s.U(-.6, .6)
                    x, y, r = dict(S=(t, w, 0), N=(t, -w, 0), W=(w, t, 90), E=(-w, t, 90))[q]
                    s.put('Barrier', x, y, 0, r + s.U(-3, 3), 'Army', 5)
                t, w = (u + v) / 2 + s.U(-9, 9), -WALL + 23
                x, y = dict(S=(t, w), N=(t, -w), W=(w, t), E=(-w, t))[q]
                s.put('Hedgehog', x, y, 0, s.U(0, 90), 'Army', 5)
        for i in range(13):                                  # towers of the next blocks
            a = 2 * math.pi * (i + s.U(-.25, .25)) / 13
            m = max(abs(math.cos(a)), abs(math.sin(a)))
            r = s.U(690, 790) / m
            s.put('FarBlock', r * math.cos(a), r * math.sin(a), 0, s.U(-25, 25) + 90 * (i % 2), 'Far')

    def free(s, x, y, r, road=3.):
        return all(not (a - road < x < c + road and b - road < y < d + road) for a, b, c, d in s.asphalt + s.walk) and all(not (a - r < x < c + r and b - r < y < d + r) for a, b, c, d in s.foot + s.holes) and all(math.hypot(x - a, y - b) > c + r * .4 for a, b, c in s.solid)

    def plants(s, trees=170, park=(), bare=1.):
        """trees, bushes and grass where nothing else is; bare < 1 leaves more open ground. park = circles without trees"""
        T, r = [], s.rng
        for _ in range(7000):
            x, y = s.U(-548, 548), s.U(-548, 548)
            edge = max(abs(x), abs(y)) > 442
            if len(T) >= trees:
                break
            if not s.free(x, y, 17) or any(math.hypot(x - a, y - b) < (27 if edge else 38) for a, b in T) or any(math.hypot(x - a, y - b) < c for a, b, c in park):
                continue
            T.append((x, y))
            s.put(str(r.choice(['Fir', 'BirchB', 'Poplar', 'Maple', 'BirchA'], p=[.42, .16, .16, .10, .16] if edge else [.05, .25, .10, .30, .30])), x, y, 0, s.U(0, 360), 'Trees')
        s.solid.extend((x, y, 1.5) for x, y in T)
        for kind, n, q in (('BirchC', 40, 9), ('Shrub', 110, 4), ('GrassA', 190, 4), ('GrassB', 130, 4), ('LeafPile', 60, 5)):
            k = t = 0
            while k < n * bare and t < 9000:
                t += 1
                x, y = s.U(-545, 545), s.U(-545, 545)
                if s.free(x, y, q, 1.):
                    s.put(kind, x, y, .13, s.U(0, 360), 'Plants')
                    k += 1
        for a, b, c, d in s.foot:
            for _ in range(int((c - a + d - b) / 22)):
                x, y = (s.U(a, c), b - 3 if r.random() < .5 else d + 3) if r.random() < .5 else (a - 3 if r.random() < .5 else c + 3, s.U(b, d))
                if s.free(x, y, 1.5, 1.):
                    s.put(str(r.choice(['GrassB', 'GrassA', 'Shrub'])), x, y, .13, s.U(0, 360), 'Plants')

    def scatter(s, n, cars=('CarA', 'CarB', 'CarC', 'Carcass')):
        """puddles on the streets"""
        for _ in range(n):
            a, b, c, d = s.asphalt[int(s.rng.integers(len(s.asphalt)))]
            r = min(s.U(5, 8), (c - a) / 5, (d - b) / 3)
            if c - a > r * 5 and d - b > r * 2.4:
                s.wet.append((s.U(a + r * 2.4, c - r * 2.4), s.U(b + r * 1.2, d - r * 1.2), r))

    # ---------- markers ----------
    def zones(s, L):
        for n, x, y, z, sx, sy, sz, b in L:
            s.mark('RadZones', n, x, y, z, sx, sy, sz, 0, **({'Bias': b} if b else {}))

    def spawns(s, L):
        for i, (x, y) in enumerate(L):
            s.mark('PlayerSpawns', 'Spawn%d' % (i + 1), x, y, .7, 4, 4, 1, math.degrees(math.atan2(x, -y)))
            s.solid.append((x, y, 7))

    def anomalies(s, L):
        for i, (x, y, t) in enumerate(L):
            s.mark('Anomalies', 'Anomaly%d' % (i + 1), x, y, 3, 4, 4, 4, 0, **({'Type': t} if t else {}))
            s.solid.append((x, y, 13))

    def mutants(s, L):
        for i, q in enumerate(L):
            x, y, t = q[:3]
            s.mark('MutantSpawns', 'Mutant%d' % (i + 1), x, y, (q[3] if len(q) > 3 else 0) + 1, 4, 4, 1, 0, **({'Type': t} if t else {}))
            s.solid.append((x, y, 7)) if len(q) < 4 else None

    def crates(s, share=.9, least=60):
        """more crates in the open: at the foot of house walls, away from doors, far apart. Last in the list, so no other container gets a new name"""
        r, old = np.random.default_rng(97), [(q[1], q[2]) for q in s.puts if q[0] == 'Crate']
        B, D = [], []
        for n, x, y, z, a, *_ in s.puts:
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            for q in s.P[n].col + [v[0] for v in s.P[n].ramps]:
                u, v, w, h = (q[0] + q[3]) / 2, (q[1] + q[4]) / 2, (q[3] - q[0]) / 2, (q[4] - q[1]) / 2
                B.append((x + c * u - d * v, y + d * u + c * v, abs(c) * w + abs(d) * h, abs(d) * w + abs(c) * h, z + q[2], z + q[5]))
            D += [(x + c * q[0] - d * q[1], y + d * q[0] + c * q[1]) for q in s.P[n].doors if z + q[2] < 4]
        B, D = np.array(B), np.array(D or [(9e3, 9e3)])
        A, B = B[(B[:, 5] > 3) & (B[:, 4] < 62)], B[(B[:, 4] < 5) & (B[:, 5] > .4)]
        want, got = max(least - len(old), round(share * len(old))), []
        for t in range(24000):
            if len(got) == want:
                break
            a, b, c, d = s.foot[int(r.integers(len(s.foot)))]
            side, u, v = int(r.integers(4)), float(r.uniform(a + 3, max(a + 3.1, c - 3))), float(r.uniform(b + 3, max(b + 3.1, d - 3)))
            g = 3.4 + 2 * (t > 3000) + 3 * (t > 9000)
            x, y = ((u, b - g), (u, d + g), (a - g, v), (c + g, v))[side]
            if t > 14000:                                    # no wall left: in the open, by yards and roads
                x, y = float(r.uniform(-500, 500)), float(r.uniform(-500, 500))
            if max(abs(x), abs(y)) > 540 or (x > 380 and y > 380) or any(p < x < q and w < y < h for p, w, q, h in s.foot + s.holes + s.asphalt + s.walk):
                continue
            if ((abs(B[:, 0] - x) < B[:, 2] + 2.1) & (abs(B[:, 1] - y) < B[:, 3] + 2.1)).any():
                continue
            if np.hypot(D[:, 0] - x, D[:, 1] - y).min() < 9 or any(math.hypot(x - p, y - q) < max(24, 70 - t / 200) for p, q in got) or any(math.hypot(x - p, y - q) < 25 for p, q in old) or any(math.hypot(x - m[2], y - m[3]) < 9 for m in s.marks if m[0] in ('PlayerSpawns', 'MutantSpawns', 'Anomalies')):
                continue
            got.append((x, y)), s.clear.append((x, y, 5)), s.box('Crate', x, y, .1, 90 * (side > 1) + float(r.uniform(-12, 12)))
        T = np.array([(q[1], q[2]) for q in s.puts if q[5] == 'Trees'] or [(9e3, 9e3)])
        sky = sum(np.hypot(T[:, 0] - x, T[:, 1] - y).min() > 13 and not ((abs(A[:, 0] - x) < A[:, 2] + 3) & (abs(A[:, 1] - y) < A[:, 3] + 3)).any() for x, y in got)
        print('crates', len(old), '+', len(got), 'under open sky', sky)
        assert len(old) + len(got) >= least and sky >= 4, 'two air drops need open sky'

    # ---------- result ----------
    def done(s):
        s.crates()
        s.puts = [q for q in s.puts if q[5] not in ('Plants', 'Trees') or all(math.hypot(q[1] - x, q[2] - y) > r for x, y, r in s.clear)]
        p = Piece(s.pre + 'RoadPaint')
        for c, a, u, v in s.paint:
            p.decal(c, a, u, v)
        s.add(p), s.put(p.name, 0, 0, 0, 0, 'Ground')
        old = north.PRE
        north.PRE = s.pre
        s.add(north.puddles(s.wet))
        north.PRE = old
        s.put(s.pre + 'Puddles', 0, 0, 0, 0, 'Ground')
        fixes.apply(s)
        return dict(P=s.P, puts=s.puts, marks=s.marks, foot=s.foot, whole=s.whole, site=s)

    def ground(s, foot):
        keep = north.ROADS, north.HOLES, north.LIDS, north.CUTS, north.PRE, north.OUTER
        F, out = 960., []
        for a, b, c, d in s.asphalt:
            out += [(a, -F, c, -HALF)] * (b <= -HALF) + [(a, HALF, c, F)] * (d >= HALF) + [(-F, b, -HALF, d)] * (a <= -HALF) + [(HALF, b, F, d)] * (c >= HALF)
        north.ROADS, north.HOLES, north.LIDS, north.CUTS, north.PRE, north.OUTER = dict(asphalt=s.asphalt, walk=s.walk), s.holes, s.lids, s.cuts, s.pre, out
        try:
            return north.ground(foot)
        finally:
            north.ROADS, north.HOLES, north.LIDS, north.CUTS, north.PRE, north.OUTER = keep
