"""Kit for buildings that are one of a kind: free floor plans instead of rows of the same module.
An Arch is drawn in its own coordinates: front towards -y, ground floor at z = 0, 1 unit = 1 stud. One function makes one building (places_*.py).
Rule for every building: its rooms are what its name says, two ways in or more, and a way round inside, so that nobody is trapped behind one door."""
import math
import numpy as np
import props
import interior, market, mil, rail, town, under, works, exits, fittings, yards  # noqa: E401,F401  they add their furniture to props.ALL
from mb import Piece
from blockkit import Site
from block_north import text
from facade import U, ashlar, block, cells, cornice, frame, ledge, pane, shade, surround, window, corrugated, BAND, CROWN
from works import steel_window

TAU = 2 * math.pi
ROT = {('x', -1): 0, ('x', 1): 180, ('y', -1): -90, ('y', 1): 90, ('x', 0): 0, ('y', 0): 90}
# kind -> (width, bottom, top) when an opening does not say it
SIZE = dict(win=(5, 3, 9.2), tall=(5, 1.2, 10), shop=(12, .8, 9), door=(4.4, 0, 8), dbl=(8, 0, 8.6), gap=(6, 0, 8.6), gate=(14, 0, 11), arch=(5, 2.6, 10), bars=(4, 4, 9), slit=(5, 6.4, 9), steel=(10, 3, 10), hatch=(8, 3.4, 8), glass=(8, 0, 9), hole=(6, 0, 8))
MAXTRI = 18000


class Arch:
    def __init__(s, name, seed=1, wood='Wood:white', trim=None, skin='Brick:white', inn='Stucco:cream'):
        s.name, s.rng, s.wood, s.trim, s.skin, s.inn = name, np.random.default_rng(seed), wood, trim, skin, inn
        s.parts, s.things, s.foot, s.copies, s.keep, s.g = [], [], [], [], [], .55          # foot: the lawn is cut out there; keep: lawn stays, only no trees
        s.part('A')

    def part(s, tag):
        """what follows goes to a mesh of its own: one for each storey keeps the meshes small"""
        s.p = Piece(s.name + tag)
        s.parts.append(s.p)
        return s.p

    def again(s, piece, dz):
        """the same storey once more, dz higher: costs no new mesh"""
        s.copies.append((piece.name, dz))

    # ---------- walls ----------
    def on(s, ax, pos, out, u=0, z=0):
        """local frame of a wall face: x along the wall, -y to the outside, y = 0 at pos"""
        return s.p.at(*((u, pos) if ax == 'x' else (pos, u)), z, ROT[(ax, out)])

    def wall(s, ax, pos, a, b, z, h=12, ops=(), out=0, skin=None, inn=None, trim=None, wood=None, th=None, low=None):
        """a wall with middle line at pos from a to b; storey floor at z, storey height h. out: -1 / 1 side that is outside, 0 inner wall (skin = low side, inn = high side).
        ops: (kind, middle[, width[, bottom, top]]) or with a dict at the end (kind options)"""
        p, rng = s.p, s.rng
        skin, inn = skin or (s.skin if out else s.inn), inn or s.inn
        th = th or (1 if out else .7)
        trim = trim if trim is not None else s.trim if out else None
        O, L = [], []
        for o in ops:
            o, kw = (o[:-1], o[-1]) if isinstance(o[-1], dict) else (o, {})
            w, lo, hi = SIZE[o[0]]
            w = o[2] if len(o) > 2 else w
            lo, hi = (o[3], o[4]) if len(o) > 4 else (lo, hi)
            hi = min(hi, h - 1.4) if o[0] not in ('hole', 'gap') else min(hi, h - 1)
            q = (o[1] - w / 2, o[1] + w / 2, z + lo, z + hi) + ((min(w / 2, 3),) if o[0] == 'arch' else ())
            O.append(q), L.append((o[0], o[1], w, lo, hi, kw))
        base = low if low is not None else z - 1 if out else z
        stone = 'Stone' if skin.split(':')[0] in ('Brick', 'Stone', 'Stucco') else 'Concrete'
        p.wall(ax, pos, th, a, b, base, z + h - 1, O, *((skin, inn) if out <= 0 else (inn, skin)), stone if out else 'Wood:white' if s.wood != 'Rust:steel' else 'Concrete', off=(0, 1))
        for k, u, w, lo, hi, kw in L:
            s.opening(ax, pos, th, out, k, u, w, lo, hi, z, trim, wood or s.wood, kw)

    def opening(s, ax, pos, th, out, k, u, w, lo, hi, z, trim, wood, kw):
        p, rng, h = s.p, s.rng, hi - lo
        with s.on(ax, pos, out, u, z + lo):
            if k in ('win', 'tall', 'bars', 'arch', 'slit'):
                m = max(1, round(w / 5.4))
                hh = h - (min(w / 2, 3) * .55 if k == 'arch' else 0)
                for i in range(m):
                    with p.at(-w / 2 + w * (i + .5) / m):
                        window(p, w / m, hh, rng, wood, kw.get('look') or str(rng.choice(['', 'curtain', 'boards'], p=[.72, .14, .14])) if k in ('win', 'tall') else '', .5 if m > 1 or w < 5 else .4, 'Rust:zinc' if not trim else None, vent=k in ('win', 'tall'))
                if k == 'arch':
                    pane(p, -w / 2 * .7, hh, w / 2 * .7, h - .3, .3, 'whole', rng)
                if k == 'bars':
                    for i in range(int(w / .8) + 1):
                        x = -w / 2 + .2 + (w - .4) * i / int(w / .8)
                        p.box('Rust:dark', x - .08, -.45, 0, x + .08, -.3, h, 'zZ')
                    for q in (h * .3, h * .7):
                        p.box('Rust:dark', -w / 2, -.47, q, w / 2, -.3, q + .14, 'xX')
                    p.solid(-w / 2, -.5, 0, w / 2, -.3, h)
            elif k == 'steel':
                steel_window(p, w, h, rng, kw.get('whole', .6), 2.2)
            elif k in ('shop', 'glass'):
                f, m = kw.get('frame', 'Rust:dark'), max(1, round(w / 5.5))
                frame(p, f, -w / 2, 0, w / 2, h, -.2, .2, .3)
                t = h * .76 if h > 6 else h
                for i in range(m):
                    a, b = -w / 2 + w * i / m, -w / 2 + w * (i + 1) / m
                    if i:
                        p.box(f, a - .14, -.2, 0, a + .14, .2, h, 'zZ')
                    q = str(rng.choice(['whole', 'shards', 'none'], p=[.42, .38, .2])) if k == 'shop' else 'whole'
                    pane(p, a + .14, .3, b - .14, t, 0, q, rng), pane(p, a + .14, t + .25, b - .14, h - .3, 0, 'whole', rng) if h > 6 else None
                    if k == 'glass' or q == 'whole':
                        p.solid(a, -.1, 0, b, .1, t, 'Glass')
                if h > 6:
                    p.box(f, -w / 2, -.2, t, w / 2, .2, t + .25, 'xX')
            elif k in ('door', 'dbl'):
                s.leaves(w, h, kw.get('mat', 'Wood:brown'), 2 if k == 'dbl' else 1, wood if not wood.startswith('Rust') else 'Rust:steel', kw.get('turn', 1), kw.get('open'), th)
            elif k == 'gate':                                # roller shutter, stuck half open or all the way up
                up = kw.get('up', h - 2.5)
                corrugated(p, kw.get('mat', 'Rust:zinc'), -w / 2, w / 2, 0, up, h, .13, .7), p.box('Rust:steel', -w / 2, -.25, up - .3, w / 2, .25, up)
                p.solid(-w / 2, -.2, up, w / 2, .2, h)
                for x in (-w / 2, w / 2):
                    p.box('Rust:yellow', x - .25, -th / 2 - .3, 0, x + .25, th / 2 + .3, h, 'z')
            elif k == 'gap':
                for x in (-w / 2, w / 2):
                    p.box(wood, x - .22, -th / 2 - .1, 0, x + .22, th / 2 + .1, h, 'z')
                p.box(wood, -w / 2 - .22, -th / 2 - .1, h, w / 2 + .22, th / 2 + .1, h + .35)
        if out and trim and k not in ('gate', 'hole'):
            with s.on(ax, pos + out * th / 2, out, u, z + lo):
                off = U(rng)
                if trim.startswith('stone') and k not in ('shop', 'door', 'dbl', 'gap', 'glass'):
                    surround(p, w, h, int(trim[5:] or 0) if k != 'arch' else 0, rng, min(w / 2, 3) if k == 'arch' else 0)
                else:
                    m = 'Concrete' if trim == 'plain' else 'Stone' if trim.startswith('stone') else trim
                    t = .55 if trim == 'plain' else .8
                    for a, b in ((-w / 2 - t, -w / 2), (w / 2, w / 2 + t)):
                        block(p, m, a, b, 0, h, 0, -.28, .07, off)
                    block(p, m, -w / 2 - t - .2, w / 2 + t + .2, h, h + t + .1, 0, -.42, .09, off)
                    if lo > .5:
                        block(p, m, -w / 2 - t, w / 2 + t, -.7, 0, 0, -.7, .1, off)
                if lo > 1:
                    shade(p, 0, 0, -.75, w / 2, 1.5)

    def leaves(s, w, h, mat, n, wood, turn, stay, th=1):
        """door frame at the current place with leaves that players open; stay: swing of a leaf that stands open for good"""
        p, t = s.p, th / 2 + .12
        for a, b in ((-w / 2 - .3, -w / 2), (w / 2, w / 2 + .3)):
            p.box(wood, a, -t, 0, b, t, h + .3, 'z')
        p.box(wood, -w / 2, -t, h, w / 2, t, h + .3, 'xX')
        for i in range(n):
            with p.at(-w / 2 if i == 0 else w / 2, 0, 0, 0 if i == 0 else 180):
                R, a = p.M[:3, :3], 95 * turn * (1 if i == 0 else -1)
                if stay is None:
                    p.doors.append((*p.M[:3, 3], math.degrees(math.atan2(R[1, 0], R[0, 0])), w / n, h, mat, a))
                else:
                    from facade import leaf
                    with p.at(rot=a * stay):
                        leaf(p, w / n, h, mat)

    def shell(s, x0, y0, x1, y1, z, h=12, S=(), N=(), W=(), E=(), **k):
        """four outer walls of one storey, outer faces on the given lines"""
        s.wall('x', y0 + .5, x0, x1, z, h, S, -1, **k), s.wall('x', y1 - .5, x0, x1, z, h, N, 1, **k)
        s.wall('y', x0 + .5, y0, y1, z, h, W, -1, **k), s.wall('y', x1 - .5, y0, y1, z, h, E, 1, **k)

    # ---------- floors and roofs ----------
    def slab(s, x0, y0, x1, y1, z, floor='Parquet', ceil='Stucco:white', holes=(), th=1.):
        for a, b, c, d in cells(x0, x1, y0, y1, holes):
            s.p.rect(floor, a, c, b, d, z + .02), s.p.solid(a, c, z - th, b, d, z)
            if ceil:
                s.p.rect(ceil, a, c, b, d, z - th, -1)
        for a, b, c, d in holes:
            for q, n in (([(a, c), (b, c)], (0, 1, 0)), ([(a, d), (b, d)], (0, -1, 0)), ([(a, c), (a, d)], (1, 0, 0)), ([(b, c), (b, d)], (-1, 0, 0))):
                s.p.poly('Concrete', [(*q[0], z - th), (*q[1], z - th), (*q[1], z + .02), (*q[0], z + .02)], n)

    def floor(s, x0, y0, x1, y1, mat, z=0):
        """other covering for one room, a hair above the slab"""
        s.p.rect(mat, x0, y0, x1, y1, z + .035)

    def ground(s, x0, y0, x1, y1, mat='Tiles:sand', plinth='Stone', g=2.6):
        """ground floor plate and plinth; also the area where the block leaves out the grass"""
        s.p.rect(mat, x0, y0, x1, y1, .02), s.p.solid(x0, y0, -g, x1, y1, 0)
        s.foot.append((x0, y0, x1, y1))
        for ax, pos, a, b, o in (('x', y0, x0, x1, -1), ('x', y1, x0, x1, 1), ('y', x0, y0, y1, -1), ('y', x1, y0, y1, 1)):
            with s.on(ax, pos, o, (a + b) / 2):
                block(s.p, plinth, -(b - a) / 2 - .5, (b - a) / 2 + .5, -g, 0, 0, -.5, .12, U(s.rng))

    def ring(s, x0, y0, x1, y1, z, prof=BAND, mat='Stone'):
        """moulding round the building"""
        d = max(q for q, _ in prof)
        for ax, pos, a, b, o in (('x', y0, x0, x1, -1), ('x', y1, x0, x1, 1), ('y', x0, y0, y1, -1), ('y', x1, y0, y1, 1)):
            with s.on(ax, pos, o, (a + b) / 2):
                ledge(s.p, mat, -(b - a) / 2 - d, (b - a) / 2 + d, prof, 0, z, U(s.rng))

    def cornice(s, x0, y0, x1, y1, z, sides='SNWE'):
        for k, ax, pos, a, b, o in (('S', 'x', y0, x0, x1, -1), ('N', 'x', y1, x0, x1, 1), ('W', 'y', x0, y0, y1, -1), ('E', 'y', x1, y0, y1, 1)):
            if k in sides:
                with s.on(ax, pos, o, (a + b) / 2):
                    cornice(s.p, -(b - a) / 2 - 3.4, (b - a) / 2 + 3.4, 0, z, s.rng)

    def flat(s, x0, y0, x1, y1, z, par=2.6, skin=None, holes=(), ceil='Stucco:white', cap='Concrete', gaps=(), felt='Felt'):
        """flat roof you can walk on, with a parapet; gaps: (side, middle, width) left open for ladders and stairs"""
        s.slab(x0, y0, x1, y1, z, felt, ceil, holes)
        skin = skin or s.skin
        if not par:
            return
        for k, ax, pos, a, b, o in (('S', 'x', y0 + .5, x0, x1, -1), ('N', 'x', y1 - .5, x0, x1, 1), ('W', 'y', x0 + .5, y0, y1, -1), ('E', 'y', x1 - .5, y0, y1, 1)):
            G = sorted((m - w / 2, m + w / 2) for q, m, w in gaps if q == k)
            e = a
            for g0, g1 in G + [(b, b)]:
                if g0 - e > .3:
                    s.p.wall(ax, pos, 1, e, g0, z - 1, z + par, (), *((skin, 'Concrete') if o < 0 else ('Concrete', skin)), 'Concrete', off=(0, 1))
                    with s.on(ax, pos + o * .5, o, (e + g0) / 2):
                        block(s.p, cap, -(g0 - e) / 2 - .3, (g0 - e) / 2 + .3, z + par, z + par + .55, 1.3, -.4, .1, U(s.rng), back=True)
                e = g1
        for _ in range(3):
            s.p.decal(int(s.rng.choice([3, 4, 9])), (float(s.rng.uniform(x0 + 5, x1 - 5)), float(s.rng.uniform(y0 + 5, y1 - 5)), z + .05), (3.5, 0, 0), (0, 3.5, 0)) if not holes and min(x1 - x0, y1 - y0) > 11 else None

    def gable(s, x0, y0, x1, y1, z, h, ax='x', mat='Rust:wine', over=2., skin=None, inn='Wood:old', hip=0., seams=True):
        """pitched roof, ridge along ax, walls end at z; hip: how far the ridge ends are pulled in"""
        p, skin, z = s.p, skin or s.skin, z + .5
        m, L, W = ((x0 + x1) / 2, (y0 + y1) / 2), ((x1 - x0), (y1 - y0))[ax == 'y'] / 2, ((y1 - y0), (x1 - x0))[ax == 'y'] / 2
        with p.at(*m, z, 0 if ax == 'x' else 90):
            e, k = W + over, h / W                           # eaves lie lower than the wall top
            lo, X, r = -over * k, L + (over if not hip else over), L - hip + (0 if hip else over)
            for q in (-1, 1):
                P = [(-X, q * e, lo), (X, q * e, lo), (r, 0, h), (-r, 0, h)]
                p.poly(mat, [(a, b, c + .35) for a, b, c in P], (0, q * h, W)), p.poly(inn, P, (0, -q * h, -W))
                p.poly('Wood:brown', [(-X, q * e, lo), (X, q * e, lo), (X, q * e, lo + .35), (-X, q * e, lo + .35)], (0, q, 0))
                p.ramps.append(s._wedge(-r, 0 if q > 0 else -W, r, W if q > 0 else 0, 0, h, -q))
                if seams:
                    n = max(2, round(2 * X / 3.2))
                    for i in range(n + 1):
                        x = -X + 2 * X * i / n
                        t = 1 if abs(x) <= r else max(0, (X - abs(x)) / max(X - r, 1e-6))
                        a, b = np.array((x, q * e, lo + .35)), np.array((x, q * e * (1 - t), lo + .35 + (h - lo) * t))
                        for g in (-1, 1) if t > .02 else ():
                            p.poly(mat, [a + (g * .1, 0, 0), b + (g * .1, 0, 0), b + (0, 0, .28), a + (0, 0, .28)], (g, 0, .4))
                if hip:
                    P = [(q * X, -e, lo), (q * X, e, lo), (q * r, 0, h)]
                    p.poly(mat, [(a, b, c + .35) for a, b, c in P], (q * h, 0, max(hip, .1))), p.poly(inn, P, (-q * h, 0, -hip))
                    p.poly('Wood:brown', [(q * X, -e, lo), (q * X, e, lo), (q * X, e, lo + .35), (q * X, -e, lo + .35)], (q, 0, 0))
                else:
                    for x, n, mm in ((q * L, q, skin), (q * (L - 1), -q, 'Stucco:cream')):
                        p.poly(mm, [(x, -W, 0), (x, W, 0), (x, 0, h)], (n, 0, 0)), p.poly(mm, [(x, -W, -1.6), (x, W, -1.6), (x, W, 0), (x, -W, 0)], (n, 0, 0))
                    for g in (-1, 1):                        # barge boards
                        p.poly('Wood:white', [(q * X, g * e, lo - .5), (q * X, g * e, lo + .4), (q * X, 0, h + .4), (q * X, 0, h - .5)], (q, 0, 0))
                        p.poly('Wood:white', [(q * X, g * e, lo - .5), (q * X, g * e, lo + .4), (q * X, 0, h + .4), (q * X, 0, h - .5)], (-q, 0, 0))
                    a, b = sorted((q * L, q * (L - 1)))
                    for i in range(4):
                        p.solid(a, -W * (1 - i / 4), h * i / 4, b, W * (1 - i / 4), h * (i + 1) / 4)
            p.box(mat, -r, -.35, h + .1, r, .35, h + .75, 'z')
            for q in (-1, 1):                                # wall plate: walls end a slab lower, the roof has to lie on something
                p.box('Wood:brown', -L - .04, *sorted((q * (W + .04), q * (W - 1)))[:1], -1.65, L + .04, sorted((q * (W + .04), q * (W - 1)))[1], .02)
                if hip:
                    p.box('Wood:brown', *sorted((q * (L + .04), q * (L - 1)))[:1], -W, -1.65, sorted((q * (L + .04), q * (L - 1)))[1], W, .02)

    def _wedge(s, x0, y0, x1, y1, z0, z1, up):
        q = Piece('_')
        q.M = s.p.M
        q.ramp(x0, y0, z0, x1, y1, z1, '+y' if up > 0 else '-y')
        return q.ramps[0]

    def shed(s, x0, y0, x1, y1, zs, zn, mat='Rust:zinc', over=1., inn='Wood:old'):
        """roof with one slope from height zs at y0 to zn at y1"""
        k = (zn - zs) / (y1 - y0)
        P = [(x0 - over, y0 - over, zs - over * k), (x1 + over, y0 - over, zs - over * k), (x1 + over, y1 + over, zn + over * k), (x0 - over, y1 + over, zn + over * k)]
        s.p.poly(mat, [(a, b, c + .4) for a, b, c in P], (0, -k, 1)), s.p.poly(inn, P, (0, k, -1))
        for a, b in zip(P, P[1:] + P[:1]):
            s.p.poly('Wood:brown', [a, b, (b[0], b[1], b[2] + .4), (a[0], a[1], a[2] + .4)], np.cross(np.subtract(b, a), (0, 0, 1)))
        s.p.solid(x0, y0, min(zs, zn) - .1, x1, y1, min(zs, zn) + .3)

    # ---------- stairs ----------
    def rail(s, a, b, solid=True, m='Rust:dark', h=3.2):
        p, a, b = s.p, np.array(a, float), np.array(b, float)
        n = max(1, round(np.linalg.norm(b - a) / 3))
        for i in range(n + 1):
            q = a + (b - a) * i / n
            p.box(m, q[0] - .09, q[1] - .09, q[2], q[0] + .09, q[1] + .09, q[2] + h, 'zZ')
        for k in (h, h * .55):
            p.tube(m, [a + (0, 0, k), b + (0, 0, k)], .11 if k == h else .07, 5, False)
        if solid and abs(a[2] - b[2]) < .1:
            lo, hi = np.minimum(a, b) - .1, np.maximum(a, b) + .1
            p.solid(*lo[:2], a[2], *hi[:2], a[2] + h)

    def flight(s, x, y, rot, w, z0, z1, run, mat='Concrete', rails='LR', solid=False):
        """straight stairs from (x, y) up along local +y, middle at x"""
        p = s.p
        n = max(2, round((z1 - z0) / .75))
        with p.at(x, y, z0, rot):
            H, a, b = z1 - z0, run / n, (z1 - z0) / n
            for i in range(n):
                p.rect(mat, -w / 2, i * a, w / 2, (i + 1) * a, (i + 1) * b)
                p.poly(mat, [(-w / 2, i * a, i * b), (w / 2, i * a, i * b), (w / 2, i * a, (i + 1) * b), (-w / 2, i * a, (i + 1) * b)], (0, -1, 0))
            t = -1. if not solid else None
            for q in (-1, 1):
                p.poly(mat, [(q * w / 2, 0, 0), (q * w / 2, run, H), (q * w / 2, run, H - 1.2), (q * w / 2, 1.2 * run / H, 0)] if not solid else [(q * w / 2, 0, 0), (q * w / 2, run, H), (q * w / 2, run, 0)], (q, 0, 0))
                for i in range(n):
                    p.poly(mat, [(q * w / 2, i * a, i * b), (q * w / 2, i * a, (i + 1) * b), (q * w / 2, (i + 1) * a, (i + 1) * b)], (q, 0, 0))
            if not solid:
                p.poly(mat, [(-w / 2, 1.2 * run / H, 0), (w / 2, 1.2 * run / H, 0), (w / 2, run, H - 1.2), (-w / 2, run, H - 1.2)], (0, H, -run))
            p.ramp(-w / 2, 0, 0, w / 2, run, H, '+y'), p.solid(-w / 2, -.1, -.8, w / 2, 1.4, 0)            # flat start, so the walk check sees no gap at the foot
            for k, q in (('L', -1), ('R', 1)):
                if k in rails:
                    s.rail((q * (w / 2 - .15), 0, b), (q * (w / 2 - .15), run, H))

    def ustair(s, x, y, rot, w, z0, z1, run=8., land=4.6, mat='Concrete', rails=True):
        """two flights with a landing; starts at local x < 0, y = 0, goes away along +y and comes back at x > 0. Returns the hole for the floor above: (x0, x1, y0, y1)"""
        p, m = s.p, (z0 + z1) / 2
        with p.at(x, y, 0, rot):
            s.flight(-w / 2 - .25, 0, 0, w, z0, m, run, mat, 'R'), s.flight(w / 2 + .25, run, 180, w, m, z1, run, mat, 'R')
            p.box(mat, -w - .25, run, m - .8, w + .25, run + land, m, '', True)
            if rails:
                s.rail((w + .25, 0, z1), (w + .25, run + land, z1)) if rails == 'E' else None
                s.rail((-w - .25, 0, z1), (-w - .25, run + land, z1)) if rails == 'W' else None
        a = math.radians(rot)
        c = [(x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v) for u in (-w - .25, w + .25) for v in (0, run + land)]
        return min(q[0] for q in c), max(q[0] for q in c), min(q[1] for q in c), max(q[1] for q in c)

    def ladder(s, x, y, rot, z0, z1):
        """steep service stairs outside a building, 45 degrees, up along local +y"""
        s.flight(x, y, rot, 3.4, z0, z1, z1 - z0, 'Rust:steel')

    def fire(s, x, y, z1, side=1, z0=0., run=-1):
        """fire stairs along a wall whose outer face is at x (side: 1 east, -1 west), foot at y, up towards run * y. Ends on a platform at z1; returns the middle of the platform for a door or a gap in the parapet"""
        L, u = z1 - z0, x + side * 2.9
        e = y + run * L
        s.ladder(u, y, 180 if run < 0 else 0, z0, z1)
        a, b = sorted((e, e + run * 4.4))
        q = sorted((x - side * .3, x + side * 4.7))
        s.p.box('Rust:steel', q[0], a, z1 - 1.1, q[1], b, z1, '', True), s.rail((x + side * 4.6, a, z1), (x + side * 4.6, b, z1)), s.rail((x, e + run * 4.3, z1), (x + side * 4.6, e + run * 4.3, z1))
        return e + run * 2.2

    def barrel(s, x0, y0, x1, y1, z, h, mat='Rust:zinc', inn='Stucco:white', n=10, ends=None):
        """round vault, ridge along y; ends: picture of the closed gable ends"""
        m, w = (x0 + x1) / 2, (x1 - x0) / 2
        P = [(m - w * math.cos(math.pi * i / n), z + h * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for (a, c), (d, e) in zip(P, P[1:]):
            s.p.poly(mat, [(a, y0, c + .3), (d, y0, e + .3), (d, y1, e + .3), (a, y1, c + .3)], (c - e, 0, d - a)), s.p.poly(inn, [(a, y0, c), (d, y0, e), (d, y1, e), (a, y1, c)], (e - c, 0, a - d))
            s.p.solid(a, y0, min(c, e) - .2, d, y1, max(c, e))
            for y, g in ((y0, -1), (y1, 1)):
                s.p.poly(mat, [(a, y, c), (d, y, e), (d, y, e + .3), (a, y, c + .3)], (0, g, 0))
                if ends:
                    s.p.poly(ends, [(a, y - g * .4, c), (d, y - g * .4, e), (m, y - g * .4, z)], (0, g, 0)), s.p.poly(ends, [(a, y - g * .6, c), (d, y - g * .6, e), (m, y - g * .6, z)], (0, -g, 0))
        t = 'Rust:white' if mat == 'Glass' else 'Concrete'   # wall plate under the vault, and under its ends
        for a, d in ((x0 - .04, x0 + 1), (x1 - 1, x1 + .04)):
            s.p.box(t, a, y0, z - 1.1, d, y1, z + .05)
        for a, d in ((y0 - .04, y0 + 1), (y1 - 1, y1 + .04)) if ends else ():
            s.p.box(t, x0, a, z - 1.1, x1, d, z + .05)

    def drum(s, x, y, r, z, h, skin, inn, n=24, gaps=(), wins=(), top=9., sill=3.):
        """round wall of n flat pieces, piece 0 starts at east and they go round against the clock; gaps: pieces that are open up to top, wins: pieces with a pane from sill to top"""
        for i in range(n):
            t0, t1 = TAU * i / n, TAU * (i + 1) / n
            c, d = math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2)
            for a, b in ((top, h),) if i in gaps else ((0, sill), (top, h)) if i in wins else ((0, h),):
                for m, k, g in ((skin, 0, 1), (inn, -1, -1)):
                    P = [(x + (r + k) * math.cos(t), y + (r + k) * math.sin(t)) for t in (t0, t1)]
                    s.p.poly(m, [(*P[0], z + a), (*P[1], z + a), (*P[1], z + b), (*P[0], z + b)], (g * c, g * d, 0))
                for q, g in ((z + a, -1), (z + b, 1)):
                    s.p.poly('Concrete', [(x + k * math.cos(t), y + k * math.sin(t), q) for k, t in ((r - 1, t0), (r, t0), (r, t1), (r - 1, t1))], (0, 0, g))
                for j in range(4):
                    t = t0 + (t1 - t0) * (j + .5) / 4
                    u, v = x + (r - .5) * math.cos(t), y + (r - .5) * math.sin(t)
                    s.p.solid(u - .8, v - .8, z + a, u + .8, v + .8, z + b)
            if i in wins:
                P = [(x + (r - .5) * math.cos(t), y + (r - .5) * math.sin(t)) for t in (t0, t1)]
                s.p.poly('Glass', [(*P[0], z + sill), (*P[1], z + sill), (*P[1], z + top), (*P[0], z + top)], (c, d, 0))
            for t in (t0, t1) if i in gaps else ():
                for k in (-1.02, .02):
                    s.p.box('Rust:white', x + (r + k) * math.cos(t) - .2, y + (r + k) * math.sin(t) - .2, z, x + (r + k) * math.cos(t) + .2, y + (r + k) * math.sin(t) + .2, z + top, '')

    def disc(s, x, y, r, z, mat, under='Concrete', hole=0., th=1.1, n=24, foot=False):
        """round floor, with a round hole if wanted"""
        for i in range(n):
            t0, t1 = TAU * i / n, TAU * (i + 1) / n
            for m, q, g in ((mat, z + .02, 1), (under, z - th, -1)):
                s.p.poly(m, [(x + k * math.cos(t), y + k * math.sin(t), q) for k, t in (((hole, t0), (r, t0), (r, t1), (hole, t1)) if hole else ((0, t0), (r, t0), (r, t1)))], (0, 0, g))
            for k, g in ((r, 1), (hole, -1)) if hole else ((r, 1),):
                s.p.poly('Concrete', [(x + k * math.cos(t), y + k * math.sin(t), q) for t, q in ((t0, z - th), (t1, z - th), (t1, z), (t0, z))], (g * math.cos(t0), g * math.sin(t0), 0))
        d = 2. if not foot else 3.
        for i in range(math.ceil(2 * r / d)):
            v = -r + (i + .5) * d
            w, k = math.sqrt(max(0, r * r - v * v)), math.sqrt(max(0, hole * hole - v * v))
            if w < .5:
                continue
            for a, b in ((-w, -k), (k, w)) if k else ((-w, w),):
                s.p.solid(x + a, y + v - d / 2, z - th, x + b, y + v + d / 2, z)
            if foot:
                s.foot.append((x - w + .5, y + v - d / 2, x + w - .5, y + v + d / 2))

    def dome(s, x, y, r, z, k, skin, inn, n=24, m=8, gone=lambda i, j: False, solid=True):
        """half ball, k = height / radius"""
        prof = [(r * math.cos(a), r * k * math.sin(a)) for a in np.linspace(0, math.pi / 2 - .03, m + 1)]
        for j, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])):
            for i in range(n):
                if gone(i, j):
                    continue
                t0, t1 = TAU * i / n, TAU * (i + 1) / n
                c, d, h = math.cos((t0 + t1) / 2), math.sin((t0 + t1) / 2), z1 - z0
                for q, mt, g in ((0, skin, 1), (-.7, inn, -1)):
                    s.p.poly(mt, [(x + (a + q) * math.cos(t), y + (a + q) * math.sin(t), z + b) for a, b, t in ((r0, z0, t0), (r0, z0, t1), (r1, z1, t1), (r1, z1, t0))], (g * c * h, g * d * h, g * (r0 - r1)))
        for j, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])) if solid else ():
            for i in range(n):
                if gone(i, j):
                    continue
                t = TAU * (i + .5) / n
                q = max(TAU / n * r0 * .55, (r0 - r1) / 2)
                a, b = x + ((r0 + r1) / 2 - q * .7) * math.cos(t), y + ((r0 + r1) / 2 - q * .7) * math.sin(t)
                s.p.solid(a - q, b - q, z + z0, a + q, b + q, z + z1)

    def steps(s, ax, pos, out, u, w, g, mat='Stone', side=True):
        """outside steps from the street (-g) to the door"""
        n, p = max(1, round(g / .6)), s.p
        with s.on(ax, pos, out, u):
            for i in range(n):
                z = -g + g * (i + 1) / n
                ledge(p, mat, -w / 2 - (n - i) * .4, w / 2 + (n - i) * .4, [(4 + (n - i) * 1.3, -g / n), (4 + (n - i) * 1.3, 0)], 0, z, U(s.rng))
            p.rect(mat, -w / 2 - .4, -5.3, w / 2 + .4, 0, .01)
            p.solid(-w / 2 - .4, -5.3, -g - 1, w / 2 + .4, .2, 0), p.ramp(-w / 2 - .4, -5.3 - n * 1.3, -g, w / 2 + .4, -5.3, 0, '+y')

    # ---------- parts of rooms ----------
    def column(s, x, y, z0, z1, r=1., mat='Stone', plain=False, n=14):
        p, h = s.p, z1 - z0
        with p.at(x, y, z0):
            if plain:
                p.box(mat, -r, -r, 0, r, r, h, 'zZ', True)
                return
            p.box(mat, -r * 1.45, -r * 1.45, 0, r * 1.45, r * 1.45, r * .6, 'z')
            p.lathe(mat, [(r * 1.35, r * .6), (r * 1.35, r * .9), (r * 1.05, r * 1.2), (r, r * 1.5), (r * .84, h - r * 1.7), (r * 1.0, h - r * 1.5), (r * 1.4, h - r * .7)], n)
            p.box(mat, -r * 1.5, -r * 1.5, h - r * .7, r * 1.5, r * 1.5, h, 'Z')
            p.solid(-r, -r, 0, r, r, h, mat)

    def lamp(s, x, y, z, lit=True, w=2.2, d=.35, mat='Rust:white'):
        """ceiling lamp, z = height of the ceiling"""
        s.p.box(mat, x - w, y - d, z - .4, x + w, y + d, z, 'Z'), s.p.box('Glow' if lit else 'Stucco:white', x - w + .1, y - d + .1, z - .5, x + w - .1, y + d - .1, z - .4, 'Z')

    def chandelier(s, x, y, z, r=3., drop=5., lit=True):
        p = s.p
        with p.at(x, y, z - drop):
            p.tube('Rust:dark', [(0, 0, 0), (0, 0, drop)], .08, 4, False)
            p.tube('Rust:yellow', [(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, TAU, 17)], .16, 5, False)
            for i in range(6):
                a = TAU * i / 6
                p.tube('Rust:yellow', [(r * math.cos(a), r * math.sin(a), 0), (0, 0, 1.6)], .06, 4, False)
                with p.at(r * math.cos(a), r * math.sin(a), .1):
                    p.lathe('Glow' if lit and i % 2 == 0 else 'Stucco:cream', [(.24, 0), (.18, .8), (0, 1)], 6)

    def counter(s, x0, y0, x1, y1, z=0, h=3.5, mat='Wood:brown', top='Stone'):
        s.p.box(mat, x0, y0, z, x1, y1, z + h, 'z', True), s.p.box(top, x0 - .25, y0 - .25, z + h, x1 + .25, y1 + .25, z + h + .22)

    def sign(s, ax, pos, out, u, z, t, w, h=1.8, back='Rust:dark', ink='Rust:cream', d=.3):
        """board with raised lettering on a wall face"""
        with s.on(ax, pos, out, u, z):
            if back:
                block(s.p, back, -w / 2, w / 2, 0, h, 0, -d, .08)
            with s.p.at(0, -(d if back else 0) - .16, h * .22):
                text(s.p, ink, t, h * .56, w * .9, .16)

    def awning(s, ax, pos, out, u, z, w, d=5., cloth=('Stucco:rose', 'Stucco:cream')):
        n, p = max(2, round(w / 1.6)), s.p
        with s.on(ax, pos, out, u, z):
            for i in range(n):
                a, b, m = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n, cloth[i % 2]
                P = [(a, 0, 0), (b, 0, 0), (b, -d, -2.2), (a, -d, -2.2)]
                p.poly(m, P, (0, -2.2, d)), p.poly(m, P, (0, 2.2, -d))
                for g in (-1, 1):
                    p.poly(m, [(a, -d, -2.2), (b, -d, -2.2), (b, -d, -2.9), ((a + b) / 2, -d, -3.2), (a, -d, -2.9)], (0, g, 0))
            for x in (-w / 2 + .1, w / 2 - .1):
                p.tube('Rust:steel', [(x, 0, -3), (x, -d, -2.25)], .07, 4, False)

    def cage(s, x0, y0, x1, y1, z=0, h=8.6, gap=None, m='Rust:dark'):
        """row of bars from (x0, y0) to (x1, y1); gap = (from, width) left open along it"""
        p, L = s.p, math.hypot(x1 - x0, y1 - y0)
        dx, dy = (x1 - x0) / L, (y1 - y0) / L
        n = round(L / 1.)
        free = lambda t: gap and gap[0] - 1e-3 < t < gap[0] + gap[1] + 1e-3
        for i in range(n + 1):
            t = L * i / n
            if not free(t):
                p.box(m, x0 + dx * t - .09, y0 + dy * t - .09, z, x0 + dx * t + .09, y0 + dy * t + .09, z + h, 'zZ')
        R = [(0, L)] if not gap else [(0, gap[0]), (gap[0] + gap[1], L)]
        for a, b in R:
            if b - a < .2:
                continue
            A, B = (x0 + dx * a, y0 + dy * a), (x0 + dx * b, y0 + dy * b)
            for q in (.3, h * .5, h - .3):
                p.box(m, min(A[0], B[0]) - .1, min(A[1], B[1]) - .1, z + q, max(A[0], B[0]) + .1, max(A[1], B[1]) + .1, z + q + .22)
            p.solid(min(A[0], B[0]) - .1, min(A[1], B[1]) - .1, z, max(A[0], B[0]) + .1, max(A[1], B[1]) + .1, z + h)
        if gap:
            a, b = gap[0], gap[0] + gap[1]
            X, Y = (x0 + dx * a, x0 + dx * b), (y0 + dy * a, y0 + dy * b)
            p.box(m, min(X) - .1, min(Y) - .1, z + 7.9, max(X) + .1, max(Y) + .1, z + h)

    def dirt(s, x0, y0, x1, y1, z=0, n=3):
        for _ in range(n):
            s.p.decal(int(s.rng.choice([14, 4, 3, 9, 15])), (float(s.rng.uniform(x0 + 2, x1 - 2)), float(s.rng.uniform(y0 + 2, y1 - 2)), z + .05), (2.6, 0, 0), (0, 2.6, 0))

    # ---------- things ----------
    def put(s, n, x, y, z=0, rot=0):
        """furniture. The back of a piece is +y at rot 0: against the north wall 0, west 90, south 180, east -90"""
        s.things.append((n, x, y, z + .03, rot, ''))

    def row(s, n, x, y, dx, dy, k, z=0, rot=0, skip=0.):
        for i in range(k):
            if s.rng.random() >= skip:
                s.put(n, x + dx * i, y + dy * i, z, rot)

    def loot(s, n, x, y, z=0, rot=0):
        s.things.append((n, x, y, z + .03, rot, 'Containers'))

    def tris(s):
        return {p.name: p.tris() for p in s.parts}


def place(site, b, x, y, rot=0, z=None, group=None):
    """put a building into a block. Returns the function local -> world"""
    g, z = group or b.name, b.g if z is None else z
    a = math.radians(rot)
    T = lambda u, v: (x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v)
    for p in b.parts:
        if not p.faces:
            continue
        if not getattr(p, 'closed', False):
            p.close()
            p.closed = True
        site.add(p), site.put(p.name, x, y, z, rot, g)
    for n, dz in b.copies:
        site.put(n, x, y, z + dz, rot, g)
    for n, u, v, h, r, k in b.things:
        site.put(n, *T(u, v), z + h, rot + r, k or g)
    for q in b.foot:
        c = [T(u, v) for u in q[::2] for v in q[1::2]]
        site.foot.append((min(t[0] for t in c), min(t[1] for t in c), max(t[0] for t in c), max(t[1] for t in c)))
    for x0, y0, x1, y1 in b.keep:
        n, m = max(1, round((x1 - x0) / 9)), max(1, round((y1 - y0) / 9))
        site.solid += [(*T(x0 + (i + .5) * (x1 - x0) / n, y0 + (j + .5) * (y1 - y0) / m), 7) for i in range(n) for j in range(m)]
    site.whole.add(g)
    return T
