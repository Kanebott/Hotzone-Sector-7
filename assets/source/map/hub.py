"""The hub building of Depot 7, second version: same hall, same places, better built. depot.py puts it together.
Ceiling, columns, walls, gates, crane, lamps and the furniture that belongs to the hall. Shops, stash, arsenal, medic and event stage are not here."""
import math
import numpy as np
import bunker
import works
from block_north import text
from bunker import A, CROWN, IN, R, SOFFIT, SPRING, on
from hubkit import TAU, bar, bb, bolt, collar, cushion, hoop, pipe, plate, ring, row, shutter, wheel
from mb import TILE, Piece
from works import corrugated

X, Y = 84., 48.
GX = (-60, -20, 20, 60)
OPEN = [(-68, -52, 0, 15.5), (-32, -8, 0, 15), (13.2, 26.8, 0, 12.5, 6), (50, 70, 0, 15.5)]
MAIN = ('Steel:yellow', 'Steel:teal', 'Steel:green', 'Steel:red')
WALL = 47.2                                                # face of the back wall
U = lambda r, a, b: float(r.uniform(a, b))
TOP = CROWN - .12


# ---------- ceiling ----------
def arch(p, m, y0, y1, d0, d1, n=18, c=.05):
    """bar that follows the vault, d0 to d1 studs into the room, with a soft edge"""
    T = [-1 + 2 * i / n for i in range(n + 1)]
    for a, b in zip(T, T[1:]):
        na, nb = np.array((-math.sin(a * A), 0, -math.cos(a * A))), np.array((-math.sin(b * A), 0, -math.cos(b * A)))
        P = lambda t, d, y: (on(t, d)[0], y, on(t, d)[1])
        la, lb, t = a * A * R / 16, b * A * R / 16, (y1 - y0) / 16
        p.poly(m, [P(a, d1, y0 + c), P(b, d1, y0 + c), P(b, d1, y1 - c), P(a, d1, y1 - c)], na + nb, [(la, 0), (lb, 0), (lb, t), (la, t)], [na, nb, nb, na])
        for y, s in ((y0, -1), (y1, 1)):
            e = np.array((0., s, 0.))
            p.poly(m, [P(a, d1 - c, y), P(b, d1 - c, y), P(b, d0, y), P(a, d0, y)], e, [(la, .2), (lb, .2), (lb, .2 + (d1 - d0) / 16), (la, .2 + (d1 - d0) / 16)])
            p.poly(m, [P(a, d1, y - s * c), P(b, d1, y - s * c), P(b, d1 - c, y), P(a, d1 - c, y)], na + nb + 2 * e, [(la, 0), (lb, 0), (lb, .01), (la, .01)], [na, nb, e, e])


def bulkhead(p, y, lit):
    """round lamp in a cage under the crown"""
    with p.at(0, y, CROWN + .02, 0, tilt=180):
        p.lathe('Steel:dark', [(1.35, 0), (1.35, .22), (1.2, .34), (1.2, .62), (1.08, .74), (.98, .74)], 20)
        p.lathe('Glow' if lit else 'Glass', [(.98, .68), (.94, .95), (.72, 1.25), (.38, 1.42), (.001, 1.46)], 18)
        for t in range(4):
            a = t * math.pi / 4 + .2
            c, s = math.cos(a), math.sin(a)
            p.tube('Steel:steel', [(1.12 * c, 1.12 * s, .6), (1.08 * c, 1.08 * s, 1.05), (.8 * c, .8 * s, 1.4), (.4 * c, .4 * s, 1.58), (-.4 * c, -.4 * s, 1.58), (-.8 * c, -.8 * s, 1.4), (-1.08 * c, -1.08 * s, 1.05), (-1.12 * c, -1.12 * s, .6)], .05, 5, False)
        hoop(p, 'Steel:steel', 1.06, (0, 0, 1.08), .05, 18, 5)
        for t in range(6):
            bolt(p, (1.27 * math.cos(t * TAU / 6), 1.27 * math.sin(t * TAU / 6), .2), (0, 0, 1), .07, .1, 'Steel:steel', 5)


def roof(v=0):
    """one vault, 24 wide, in the frame of the bay"""
    p = Piece('HubRoof%d' % v)
    n = 20
    T = [-1 + 2 * i / n for i in range(n + 1)]
    nm = lambda t: np.array((-math.sin(t * A), 0, -math.cos(t * A)))
    for a, b in zip(T, T[1:]):
        (xa, za), (xb, zb) = on(a), on(b)
        p.poly('Beton:old', [(xa, -48, za), (xb, -48, zb), (xb, 48, zb), (xa, 48, za)], nm(a) + nm(b), [(-3, a * A * R / 16), (-3, b * A * R / 16), (3, b * A * R / 16), (3, a * A * R / 16)], [nm(a), nm(b), nm(b), nm(a)])
    for s in (-1, 1):                                        # beams, haunch, soffit
        q = [(IN, SPRING), (IN, SOFFIT + .55), (IN + .5, SOFFIT), (12, SOFFIT)]
        for (x0, z0), (x1, z1) in zip(q, q[1:]):
            p.poly('Beton', [(s * x0, -48, z0), (s * x0, 48, z0), (s * x1, 48, z1), (s * x1, -48, z1)], (-s * (z0 - z1), 0, -(x1 - x0)), [(-3, z0 / 16), (3, z0 / 16), (3, (z1 - (x1 - x0)) / 16), (-3, (z1 - (x1 - x0)) / 16)])
        bb(p, 'Beton', s * (IN - .28), -48, SPRING - .18, s * IN, 48, SPRING + .22, .08, 'yY' + ('X' if s > 0 else 'x'))      # string course under the vault
        for y in (-47, WALL):                                # corbels that carry the beams at both walls
            e = 1 if y < 0 else -1
            for d, z0, z1 in ((1.9, 25.1, 26.05), (1.3, 24.2, 25.15)):
                bb(p, 'Stone', s * (12.02 - .0), y, z0, s * (IN - .5 + .3 * (z0 < 25)), y + e * d, z1, .12, ('X' if s > 0 else 'x') + ('y' if e > 0 else 'Y'))
    # steel ribs on shoes
    for i in range(8):
        y = -42 + 12 * i
        arch(p, 'Steel:dark', y - .16, y + .16, 0, 1.0), arch(p, 'Steel:zinc', y - .66, y + .66, 1.0, 1.2), arch(p, 'Steel:dark', y - .5, y + .5, 0, .16, 10)
        for t in np.linspace(-.84, .84, 7):
            x, z = on(t, 1.2)
            for q in (-.42, .42):
                bolt(p, (x, y + q, z), nm(t), .12, .1, 'Steel:dark', 4)
        for s in (-1, 1):
            a, b = s * IN, s * (IN - 1.35)
            bb(p, 'Steel:steel', a, y - .95, SOFFIT + .75, s * (IN - .22), y + .95, SPRING + 1.3, .06, 'X' if s > 0 else 'x')
            bb(p, 'Steel:steel', a, y - .8, SPRING + .55, b, y + .8, SPRING + .85, .06, 'X' if s > 0 else 'x')
            for q in (-.5, .5):                              # gussets
                plate(p, 'Steel:steel', [(s * (IN - .2), y + q + .07, SPRING + .56), (b, y + q + .07, SPRING + .56), (s * (IN - .2), y + q + .07, SOFFIT + .95)], (0, 1, 0), .14)
            for q in (-.75, .75):
                for z in (SOFFIT + 1.0, SPRING + .1):
                    bolt(p, (s * (IN - .22), y + q, z), (-s, 0, 0), .12, k=5)
    for t in (-.55, .55):                                    # purlins from rib to rib
        x, z = on(t, .2)
        bar(p, 'Steel:dark', (x, -48, z), (x, 48, z), .34, .34, nm(t))
    for y, lit in ((-36, True), (-12, v == 1), (12, True), (36, v == 0)):
        bulkhead(p, y, lit)
    a = -48                                                  # conduit from lamp to lamp
    for y in (-36, -12, 12, 36, 48):
        b = y - (1.3 if y < 48 else 0)
        p.tube('Steel:dark', [(0, a, CROWN - .12), (0, b, CROWN - .12)], .11, 6, False)
        a = y + 1.3
    # pipes on the left beam, held by brackets
    P = ((-9.35, 27.25, .46, 'Steel:red'), (-9.5, 26.15, .32, 'Steel:zinc'), (-8.55, 29.2, .26, 'Steel:cream'))
    for x, z, r, m in P:
        p.tube(m, [(x, -48, z), (x, 48, z)], r, 11, False)
        for k in range(4):
            y = -36 + k * 24 + (x < -9.4) * 5 + (x > -9) * 11
            for d in (-.13, .13):
                collar(p, m, (x, y + d, z), 'y', r, .22, .17, 11)
    for k in range(8):
        y = -47 + k * 13.4
        bb(p, 'Steel:dark', -IN, y - .22, 25.95, -IN + .2, y + .22, 29.7, .04, 'x')
        for x, z, r, _ in P:
            bb(p, 'Steel:dark', -IN + .1, y - .14, z - r - .16, x + r + .1, y + .14, z - r - .01, .03)
            p.tube('Steel:dark', [(x + (r + .05) * math.cos(t), y, z + (r + .05) * math.sin(t)) for t in np.linspace(-.5 * math.pi, 1.0 * math.pi, 6)], .06, 4, False)
    if v == 0:                                              # air duct on straps
        x, z, r = 7.2, 28.5, 1.35
        p.tube('Steel:zinc', [(x, -48, z), (x, 48, z)], r, 20, False)
        for k in range(16):
            collar(p, 'Steel:steel', (x, -45 + k * 6, z), 'y', r, .2, .08, 20)
        for k in range(8):
            y = -42.9 + 12 * k
            hoop(p, 'Steel:dark', r + .1, (x, y, z), .07, 16, 4, 'y')
            for d in (-.7, .7):
                p.tube('Steel:dark', [(x + d, y, z + 1.2), (x + d, y, on(math.asin((x + d) / R) / A)[1] + .1)], .06, 5, False)
        for y in (-24, 0, 24):                              # outlets
            bb(p, 'Steel:zinc', x - .8, y - 1.5, z - 1.75, x + .8, y + 1.5, z - 1., .05, 'Z'), bb(p, 'Steel:steel', x - 1, y - 1.7, z - 1.95, x + 1, y + 1.7, z - 1.72, .06)
            bb(p, 'Steel:dark', x - .78, y - 1.46, z - 1.97, x + .78, y + 1.46, z - 1.93, .01)
            for q in range(7):
                bar(p, 'Steel:zinc', (x - .78, y - 1.25 + q * .42, z - 1.98), (x + .78, y - 1.25 + q * .42, z - 1.98), .2, .05, (0, .5, 1))
    else:                                                   # cable tray on rods
        z = 27.9
        for x, s in ((6.5, 1), (9.3, -1)):
            bb(p, 'Steel:zinc', x - .07, -48, z, x + .07, 48, z + .5, .03, 'yY'), bb(p, 'Steel:zinc', x, -48, z, x + s * .25, 48, z + .08, .02, 'yY')
        for k in range(48):
            bb(p, 'Steel:steel', 6.5, -47 + k * 2, z + .02, 9.3, -46.8 + k * 2, z + .12, .03, 'xX')
        for i in range(7):
            x = 6.95 + i * .32
            p.tube(('Steel:dark', 'Steel:red', 'Steel:dark', 'Steel:yellow', 'Steel:dark', 'Steel:teal', 'Steel:dark')[i], [(x + .07 * math.sin(k * 1.3 + i), -48 + 6 * k, z + .27 + .04 * (i % 2)) for k in range(17)], .14, 5, False)
        for k in range(8):
            y = -44.5 + 12 * k
            bb(p, 'Steel:dark', 6.1, y - .14, z - .18, 9.7, y + .14, z, .04)
            for x in (6.25, 9.55):
                p.tube('Steel:dark', [(x, y, z - .3), (x, y, on(math.asin(x / R) / A)[1] + .1)], .06, 5)
    for i, (t, y, c, k) in enumerate(((-.3, -28, 9, 3.4), (.25, 3, 14, 2.6), (-.2, 21, 3, 3), (.3, 42, 9, 2.6))):       # damp and cracks
        x, z = on(t, .05)
        a = t * A
        p.card('Decal', (x, y + v * 5, z), (k * math.cos(a), 0, -k * math.sin(a)), (0, -k, 0), c, 4, both=False)
    for s, w in ((-1, 'SHELTER D7'), (1, 'SECTOR 7')):      # stencils on the beams
        for y in (-30, 30):
            with p.at(s * (IN - .03), y, SOFFIT + .72, 90 if s < 0 else -90):
                text(p, 'Paint:white' if s < 0 else 'Paint:yellow', w, .95, 9, res=6)
    for y, s in ((-47.02, 1), (WALL - .02, -1)):            # end walls up into the vault
        q = [(on(t)[0], y, on(t)[1]) for t in T]
        p.poly('Plaster:cream', [(-12, y, 24.6), (12, y, 24.6), (12, y, SPRING), *q[::-1], (-12, y, SPRING)], (0, s, 0))
        bb(p, 'Stone', -12, y, 24.3, 12, y + s * .75, 24.75, .1, 'xX' + ('y' if s > 0 else 'Y')), bb(p, 'Stone', -12, y, 23.8, 12, y + s * .42, 24.32, .1, 'xX' + ('y' if s > 0 else 'Y'))       # cornice
    p.rect('Felt', -12, -48, 12, 48, 36)
    p.solid(-12, -48, SPRING + 3, 12, 48, 36)
    return p


def patch():
    """the repaired breach, once, over the middle of the hall"""
    p, rng = Piece('HubPatch'), np.random.default_rng(9)
    for i, (t, y, w, h, m) in enumerate(((-.34, 6.6, .30, 4.4, 'Steel:green'), (-.06, 3.6, .24, 3.9, 'Steel:rust'), (-.14, 8.9, .30, 2.6, 'Steel:steel'))):
        d, k = .14 + .13 * i, 6
        for j in range(k):
            a, b = t - w + 2 * w * j / k, t - w + 2 * w * (j + 1) / k
            (xa, za), (xb, zb) = on(a, d), on(b, d)
            na, nb = (-math.sin(a * A), 0, -math.cos(a * A)), (-math.sin(b * A), 0, -math.cos(b * A))
            p.poly(m, [(xa, y - h / 2, za), (xb, y - h / 2, zb), (xb, y + h / 2, zb), (xa, y + h / 2, za)], np.add(na, nb), nrm=[na, nb, nb, na])
            for e in (-1, 1):
                (ua, wa), (ub, wb) = on(a, 0), on(b, 0)
                p.poly(m, [(xa, y + e * h / 2, za), (xb, y + e * h / 2, zb), (ub, y + e * h / 2, wb), (ua, y + e * h / 2, wa)], (0, e, 0))
        for e in (-1, 1):
            a = t + e * w
            (xa, za), (ua, wa) = on(a, d), on(a, 0)
            p.poly(m, [(xa, y - h / 2, za), (xa, y + h / 2, za), (ua, y + h / 2, wa), (ua, y - h / 2, wa)], (e, 0, 0))
        for j in range(8):
            a = t - w * .92 + 2 * w * .92 * j / 7
            x, z = on(a, d)
            for e in (-1, 1):
                bolt(p, (x, y + e * (h / 2 - .32), z), (-math.sin(a * A), 0, -math.cos(a * A)), .13)
    for i in range(6):                                      # bent bars at the edge of the breach
        x, z = on(-.70 + i * .02, 0)
        y = 3.2 + i * 1.2
        p.tube('Steel:rust', [(x, y, z + .2), (x + .5, y + .1, z - .6), (x + U(rng, .7, 1.2), y + U(rng, -.4, .4), z - U(rng, 1.2, 2.0))], .08, 6)
    return p


# ---------- columns ----------
def column(num):
    """riveted column on a concrete foot, 2.2 x 2.2, under a beam line; middle at 0, 0"""
    p, t = Piece('HubColumn%d' % num), 'Steel:teal'
    bb(p, 'Beton', -1.75, -1.75, 0, 1.75, 1.75, 1.15, .16, 'z'), bb(p, 'Beton', -1.5, -1.5, 1.15, 1.5, 1.5, 1.5, .12, 'z')
    for s in (-1, 1):                                       # worn paint round the foot
        for k in range(4):
            x = -1.55 + k * .8
            q = [(x, .3), (x + .36, .3), (x + .72, .95), (x + .36, .95)]
            p.poly('Paint:yellow', [(a, s * 1.765, z) for a, z in q], (0, s, 0)), p.poly('Paint:yellow', [(s * 1.765, a, z) for a, z in q], (s, 0, 0))
    bb(p, 'Steel:dark', -1.4, -1.4, 1.5, 1.4, 1.4, 1.66, .05)
    for a in (-1.15, 1.15):
        for b in (-1.15, 1.15):
            bolt(p, (a, b, 1.66), (0, 0, 1), .17, .26, 'Steel:steel')
    z0, z1 = 1.66, SOFFIT
    for s in (-1, 1):                                       # two channels, open to each other, laced in front and behind
        bb(p, t, s * .95, -.95, z0, s * .72, .95, z1, .05, 'zZ')
        for y in (-1, 1):
            bb(p, t, s * .95, y * .95, z0, s * .42, y * .78, z1, .04, 'zZ')
            row(p, (s * .68, y * .95, 2.6), (s * .68, y * .95, 24.6), 2.2, (0, y, 0), r=.09, h=.08, m=t, k=5)
        row(p, (s * .95, -.6, 2.6), (s * .95, -.6, 24.6), 2.2, (s, 0, 0), r=.09, h=.08, m=t, k=5), row(p, (s * .95, .6, 2.6), (s * .95, .6, 24.6), 2.2, (s, 0, 0), r=.09, h=.08, m=t, k=5)
    n = 11
    for y in (-1, 1):
        for i in range(n):
            a, b = 5.6 + (22.4 - 5.6) * i / n, 5.6 + (22.4 - 5.6) * (i + 1) / n
            s = 1 if i % 2 else -1
            bar(p, t, (-s * .5, y * .86, a), (s * .5, y * .86, b), .09, .26, (0, 0, 1))
        for a, b in ((z0, 5.4), (22.6, z1)):                # batten plates
            bb(p, t, -.46, y * .72, a, .46, y * .88, b, .03, 'zZ')
        for s in (-1, 1):                                   # gussets at the foot and arms under the beam
            plate(p, t, [(s * .95, y * .62 + .06, 1.66), (s * 1.36, y * .62 + .06, 1.66), (s * .95, y * .62 + .06, 3.3)], (0, 1, 0), .12)
            plate(p, t, [(s * .3, y * .95, 1.66), (s * .3, y * 1.36, 1.66), (s * .3, y * .95, 2.9)], (1, 0, 0), .12)
    for s in (-1, 1):                                       # curved arms along the beam
        C = [(s * (.95 + 2.6 * (1 - math.cos(q))), 0, 22.6 + 3.1 * math.sin(q)) for q in np.linspace(0, math.pi / 2, 7)]
        for (x0, _, a), (x1, _, b) in zip(C, C[1:]):
            with p.at(rot=90):
                p.poly(t, [(x0, -.42, a), (x0, .42, a), (x1, .42, b), (x1, -.42, b)], (s * (b - a), 0, -abs(x1 - x0)))
                p.poly(t, [(x0, -.42, a), (x0, .42, a), (x1, .42, b), (x1, -.42, b)], (-s * (b - a), 0, abs(x1 - x0)))
                for y in (-.06, .06):
                    p.poly(t, [(x0, y, a), (x1, y, b), (x1, y, SOFFIT - .3), (x0, y, SOFFIT - .3)], (0, y, 0))
    bb(p, 'Steel:dark', -1.5, -3.8, SOFFIT - .3, 1.5, 3.8, SOFFIT + .02, .06, 'Z')
    for y in (-3.3, -2.2, 2.2, 3.3):
        for x in (-1.15, 1.15):
            bolt(p, (x, y, SOFFIT - .3), (0, 0, -1), .14)
    bb(p, 'Steel:cream', -.62, -1.06, 6.7, .62, -.86, 8.2, .05), row(p, (-.5, -1.06, 8.05), (.5, -1.06, 8.05), 1, (0, -1, 0), r=.05, h=.04)
    with p.at(0, -1.075, 7.02):
        text(p, 'Steel:dark', 'C%d' % num, .85, .95, res=6)
    p.solid(-1.1, -1.1, 0, 1.1, 1.1, SOFFIT), p.solid(-1.75, -1.75, 0, 1.75, 1.75, 1.5)
    return p


# ---------- walls ----------
def repaint(p, change):
    """the same faces under another picture, at the size of that picture"""
    for a, b in change.items():
        if a in p.faces:
            k = np.array(TILE[a.split(':')[0]]) / TILE[b.split(':')[0]]
            p.faces.setdefault(b, []).extend([(P, uv * k, n) for P, uv, n in p.faces.pop(a)])


def skirt(p, a, b, y, s, h=7.5, pan=2.9):
    """painted panelling on the lower wall from a to b; the wall stands at y, the room is on side s"""
    k = 'y' if s > 0 else 'Y'
    bb(p, 'Stone', a, y, 0, b, y + s * .42, .9, .1, 'z' + k), bb(p, 'Steel:green', a, y, .9, b, y + s * .14, h, .03, k), bb(p, 'Steel:dark', a, y, h, b, y + s * .4, h + .3, .07, k)
    n = max(1, round((b - a) / pan))
    for i in range(n):
        u, v = a + (b - a) * i / n + .22, a + (b - a) * (i + 1) / n - .22
        bb(p, 'Steel:green', u, y + s * .1, 1.35, v, y + s * .3, h - .4, .12, k)


def bay(v):
    """24 wide slice: the old outside and window, new inside of the front wall"""
    import depot
    q, p = depot.old_bay(v), Piece('HubBay%d' % v)
    for m, F in q.faces.items():
        K = [f for f in F if f[0][:, 1].max() < -46.6 and m != 'Decal' or f[0][:, 1].min() > 47.9]
        if K:
            p.faces[m] = K
    repaint(p, {'Stucco:white': 'Plaster:cream', 'Rust:steel': 'Steel:dark'})
    p.col = [c for c in q.col if not (c[0] > 10 and c[3] < 14)]      # the columns are pieces of their own
    with p.at(0, -47, 6):
        shutter(p, 17, 17, np.random.default_rng(80 + v))
    skirt(p, -11, 11, -47, 1, 3.6)
    for s in (-1, 1):                                       # half of a pilaster at each column line
        k = 'yX' if s > 0 else 'yx'
        bb(p, 'Brick:white', s * 12, -47, 1.9, s * 10.9, -46.1, 23.8, .05, k), bb(p, 'Stone', s * 12, -47, 0, s * 10.6, -45.8, 1.95, .14, 'z' + k)
        for y, e in ((-44.6, -1), (44.6, 1)):               # crane rail on brackets
            bb(p, 'Steel:dark', s * 12, e * 47.1, 19.2, s * 11.3, e * 46.0, 21, .05, 'X' if s > 0 else 'x')
            plate(p, 'Steel:steel', [(s * 11.55, e * 46.2, 21), (s * 11.55, e * 43.9, 21), (s * 11.55, e * 46.2, 18.9)], (-s, 0, 0), .2)
    for s in (-1, 1):
        y = s * 44.6
        bb(p, 'Steel:steel', -12, y - .7, 21, 12, y + .7, 21.25, .05, 'xX'), bb(p, 'Steel:steel', -12, y - .16, 21.2, 12, y + .16, 22.35, .03, 'xX'), bb(p, 'Steel:steel', -12, y - .6, 22.3, 12, y + .6, 22.55, .05, 'xX')
        bb(p, 'Steel:zinc', -12, y - .17, 22.55, 12, y + .17, 22.95, .07, 'xX')
        for x in range(-9, 12, 6):                          # stiffeners and clips
            bb(p, 'Steel:steel', x - .06, y - .58, 21.25, x + .06, y + .58, 22.3, .02, 'zZ'), bb(p, 'Steel:dark', x - .2, y - .42, 22.55, x + .2, y + .42, 22.68, .03)
    for z, r, m in ((20.1, .2, 'Steel:steel'), (19.5, .14, 'Steel:red')):          # thin pipes under the rail, front wall
        p.tube(m, [(-12, -45.9 - .05, z), (12, -45.9 - .05, z)], r, 8, False)
        for x in (-11.2, 11.2):
            bb(p, 'Steel:dark', x - .1, -46.15, z - r - .1, x + .1, -45.7, z + r + .1, .03)
    return p


def end(s):
    """end wall: old outside and windows, new inside"""
    q, p = works.hall_end(s, False), Piece('HubEnd%s' % ('L' if s < 0 else 'R'))
    p.faces, p.col = q.faces, q.col
    repaint(p, {'Stucco:white': 'Plaster:cream', 'Rust:steel': 'Steel:dark'})
    rng = np.random.default_rng(90 + s)
    with p.at(0, 0, 0, 90 * s):
        for a, b in ((-37, -26), (-21.5, -10.5), (-5.5, 5.5), (10.5, 21.5), (26, 37)):
            with p.at((a + b) / 2, 0, 7):
                shutter(p, b - a, 15, rng)
        for x in (-41.5, -23.75, -8, 8, 23.75, 41.5):        # pilasters between the windows
            bb(p, 'Brick:white', x - .9, 0, 1.9, x + .9, .8, 24.2, .05, 'y'), bb(p, 'Stone', x - 1.2, 0, 0, x + 1.2, 1.05, 1.95, .14, 'zy'), bb(p, 'Stone', x - 1.2, 0, 24.2, x + 1.2, 1.05, 24.9, .12, 'y')
        skirt(p, -47, 47, 0, 1, 3.6, 3.4)
        bb(p, 'Stone', -47.2, 0, 24.9, 47.2, .7, 25.4, .1, 'yxX')
        p.tube('Steel:zinc', [(-47, 1.25, 23.3), (47, 1.25, 23.3)], .3, 10, False)
        for x in (-41.5, -23.75, -8, 8, 23.75, 41.5):
            bb(p, 'Steel:dark', x - .15, .7, 22.85, x + .15, 1.65, 23.0, .03), collar(p, 'Steel:steel', (x + 1.6, 1.25, 23.3), 'x', .3, .3, .14, 10)
    return p


def riser(p, x, m, r, valve=True):
    """pipe from the floor into the ceiling along the back wall"""
    y = WALL - .75
    p.tube(m, [(x, y, 0), (x, y, 31)], r, 12, False), collar(p, 'Steel:dark', (x, y, .12), 'z', r, .24, .2, 12, 4)
    for z in (4.2, 10.5, 17.2, 23):
        collar(p, 'Steel:dark', (x, y, z), 'z', r, .22, .05, 12), bb(p, 'Steel:dark', x - .1, y + r, z - .1, x + .1, WALL, z + .1, .03, 'Y')
    if valve:
        with p.at(x, y, 6.2):
            p.lathe(m, [(r, -.7), (r + .2, -.62), (r + .2, -.45), (r + .1, -.4), (r + .22, 0), (r + .1, .4), (r + .2, .45), (r + .2, .62), (r, .7)], 12)
        wheel(p, 'Steel:red', (x, y - r - .75, 6.2), .62, .07, 5, 'y', .8)


def cabinet(p, x, z, w, h, m='Steel:zinc', bolt_sign=True):
    """electric cabinet on the back wall with conduits up to the cornice"""
    y = WALL
    bb(p, m, x - w / 2, y - .9, z, x + w / 2, y, z + h, .08, 'Y'), bb(p, m, x - w / 2 + .12, y - 1.0, z + .12, x + w / 2 - .12, y - .88, z + h - .12, .05, 'Y')
    for q in (.22, .78):
        p.tube('Steel:dark', [(x - w / 2 + .1, y - 1.0, z + h * q - .18), (x - w / 2 + .1, y - 1.0, z + h * q + .18)], .07, 6)
    bb(p, 'Steel:dark', x + w / 2 - .5, y - 1.14, z + h * .44, x + w / 2 - .32, y - .98, z + h * .44 + .55, .04)
    if bolt_sign:
        p.poly('Steel:yellow', [(x - .42, y - 1.012, z + h * .58), (x + .42, y - 1.012, z + h * .58), (x, y - 1.012, z + h * .58 + .75)], (0, -1, 0))
        p.poly('Steel:dark', [(x + .06, y - 1.02, z + h * .58 + .55), (x - .13, y - 1.02, z + h * .58 + .3), (x + .0, y - 1.02, z + h * .58 + .3)], (0, -1, 0)), p.poly('Steel:dark', [(x - .06, y - 1.02, z + h * .58 + .08), (x + .13, y - 1.02, z + h * .58 + .34), (x, y - 1.02, z + h * .58 + .34)], (0, -1, 0))
    for d in (-.5, 0, .5):
        p.tube('Steel:steel', [(x + d, y - .35, z + h), (x + d, y - .35, 23.9)], .12, 7, False), collar(p, 'Steel:dark', (x + d, y - .35, z + h + .1), 'z', .12, .2, .07, 7)
        for q in (11, 18):
            bb(p, 'Steel:dark', x + d - .2, y - .5, q, x + d + .2, y, q + .14, .03, 'Y')


def back():
    """the wall with the gates"""
    p = Piece('HubBack')
    p.wall('x', 48, 1.6, -X, X, 0, works.EAVE + .1, OPEN, 'Plaster:cream', 'Brick:white', 'Concrete')
    p.solid(-X, -Y, -2, X, 49, 0)
    for a, b in ((-84, -70.6), (-49.4, -34.6), (-5.4, 9.8), (30, 47.4), (72.6, 84)):
        m = (a + b) / 2
        skirt(p, a, m - 1.3, WALL, -1), skirt(p, m + 1.3, b, WALL, -1)
        bb(p, 'Brick:white', m - 1.1, 46.2, 1.9, m + 1.1, WALL, 23.8, .05, 'Y'), bb(p, 'Stone', m - 1.5, 45.9, 0, m + 1.5, WALL, 2.1, .14, 'zY')
        bb(p, 'Stone', m - 1.45, 45.95, 22.9, m + 1.45, WALL, 23.85, .12, 'Y')
    for x, m, r in ((-74.2, 'Steel:steel', .3), (-45, 'Steel:red', .34), (-38.6, 'Steel:steel', .3), (-37.5, 'Steel:cream', .24), (4.6, 'Steel:red', .34), (5.6, 'Steel:steel', .24)):
        riser(p, x, m, r, m != 'Steel:cream' and r > .25)
    cabinet(p, -47.4, 8.6, 2.6, 4.2), cabinet(p, -1.6, 8.6, 3.0, 4.6, 'Steel:green')
    return p


def radiator():
    """cast iron radiator under a window; wall at y = 0, room at +y"""
    p = Piece('HubRadiator')
    for i in range(13):
        x = -2.76 + i * .46
        cushion(p, 'Steel:cream', x - .2, .42, .55, x + .2, 1.14, 3.0, .5, 10, 6)
    for z in (.85, 2.7):
        p.tube('Steel:cream', [(-3.0, .78, z), (3.0, .78, z)], .16, 8)
    for x in (-2.3, 2.3):
        bb(p, 'Steel:cream', x - .12, .55, 0, x + .12, 1.0, .9, .05, 'z'), bb(p, 'Steel:dark', x - .08, 0, 2.3, x + .08, .8, 2.45, .03)
    pipe(p, 'Steel:steel', [(3.0, .78, .85), (3.7, .78, .85), (3.7, .78, 0)], .13, 8), pipe(p, 'Steel:steel', [(3.0, .78, 2.7), (4.3, .78, 2.7), (4.3, .78, 0)], .13, 8)
    wheel(p, 'Steel:red', (3.42, 1.25, 2.7), .24, .045, 4, 'y', -.4)
    p.solid(-3.1, 0, 0, 4.5, 1.2, 3.1)
    return p


def hose():
    """red cabinet with a fire hose, for the back wall (wall at y = 0, room at -y), and an extinguisher below"""
    p = Piece('HubHose')
    for a in ((-1.7, 0, -1.5, .22), (1.5, 0, 1.7, .22)):
        bb(p, 'Steel:red', a[0], -.95, 8, a[2], 0, 11.4, .05, 'Y')
    bb(p, 'Steel:red', -1.7, -.95, 7.85, 1.7, 0, 8.1, .05, 'Y'), bb(p, 'Steel:red', -1.7, -.95, 11.3, 1.7, 0, 11.55, .05, 'Y'), bb(p, 'Steel:wine', -1.6, -.12, 8, 1.6, 0, 11.4, .02, 'Y')
    with p.at(0, -.2, 9.75, 0, tilt=90):
        for i, r in enumerate((.5, .72, .94, 1.16)):
            hoop(p, 'Fabric:cream', r, (0, 0, .25 + .05 * (i % 2)), .13, 20, 6)
        p.lathe('Steel:red', [(.34, 0), (.34, .5), (.2, .56), (.001, .56)], 14)
    pipe(p, 'Fabric:cream', [(1.1, -.5, 9.6), (1.25, -.55, 8.6), (.7, -.55, 8.3)], .12, 6), p.tube('Steel:yellow', [(.75, -.55, 8.3), (.2, -.55, 8.22)], [.14, .08], 8)
    return p


def extinguisher():
    """on its bracket; wall or column at y = 0, room at -y"""
    p = Piece('HubExtinguisher')
    bb(p, 'Steel:dark', -.3, -.14, 3.0, .3, 0, 4.9, .04, 'Y')
    with p.at(0, -.55, 2.9):
        p.lathe('Steel:red', [(.001, 0), (.36, .02), (.42, .1), (.42, 1.6), (.36, 1.82), (.16, 1.98), (.14, 2.1)], 16), p.lathe('Steel:dark', [(.16, 2.06), (.16, 2.28), (.001, 2.3)], 10), p.lathe('Steel:cream', [(.426, .75), (.426, 1.25)], 16)
        bar(p, 'Steel:dark', (0, .05, 2.3), (0, -.42, 2.42), .12, .07), bar(p, 'Steel:dark', (0, .05, 2.42), (0, -.4, 2.62), .12, .06)
        p.tube('Steel:dark', [(.12, 0, 2.18), (.42, -.05, 2.05), (.5, -.1, 1.5), (.46, -.1, .7)], [.06, .06, .06, .1], 7)
    for z in (3.35, 4.3):
        p.tube('Steel:steel', [(.46 * math.cos(t), -.55 + .46 * math.sin(t), z) for t in np.linspace(-1.2 * math.pi, .2 * math.pi, 14)], .05, 5)
    return p


def floor():
    p = Piece('HubFloor')
    p.rect('Floor', -X, -Y, X, 47.9, .06)
    R0, R1, n = 9.6, 10.2, 40                               # ring round the relief crate
    for r0, r1, m in ((R0, R1, 'Paint:yellow'), (11.0, 11.25, 'Paint:white')):
        for i in range(n):
            if r0 > 10.5 and i % 4 == 3:
                continue
            a, b = TAU * i / n, TAU * (i + 1) / n
            p.poly(m, [(r * math.cos(t), 4 + r * math.sin(t), .085) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))], (0, 0, 1))
    w = .32                                                 # a painted line leads from the spawn to every gate
    for i, (gx, x, y) in enumerate(zip(GX, (-18.6, -17.4, 17.4, 18.6), (21.4, 22.6, 22.6, 21.4))):
        m = MAIN[i].replace('Steel', 'Paint')
        p.rect(m, x - w, -36, x + w, y + w, .09 + .002 * i)
        p.rect(m, *((gx - w, y - w, x - w) if gx < x else (x + w, y - w, gx + w)), y + w, .09 + .002 * i)
        p.rect(m, gx - w, y + w, gx + w, 31.6, .09 + .002 * i)
        p.poly(m, [(gx - 1.5, 30.9, .1), (gx + 1.5, 30.9, .1), (gx, 32.5, .1)], (0, 0, 1))
        p.rect(m, x - w * 1.0, -37.4, x + w * 1.0, -36.6, .09)
    for x, y, c, k in ((-50, -4, 9, 3), (36, -30, 9, 3), (-44, 34, 14, 2.6), (30, 18, 14, 2.6), (64, 30, 9, 3)):       # soot and cracks
        p.decal(c, (x, y, .07), (k, 0, 0), (0, k, 0), .02)
    return p


# ---------- gates ----------
def caged(p, x, z, y=-.8):
    """signal lamp on a bracket; the wall is at y"""
    bb(p, 'Steel:dark', x - .55, y - .16, z - .75, x + .55, y, z + .1, .05, 'Y'), bb(p, 'Steel:dark', x - .3, y - 1.35, z - .3, x + .3, y, z - .1, .05, 'Y')
    plate(p, 'Steel:dark', [(x + .07, y, z - .3), (x + .07, y - 1.1, z - .3), (x + .07, y, z - .75)], (1, 0, 0), .14)
    with p.at(x, y - .95, z - .1):
        p.lathe('Steel:dark', [(.62, 0), (.62, .2), (.5, .32), (.42, .32)], 16), p.lathe('Glow', [(.42, .3), (.44, .95), (.34, 1.25), (.16, 1.38), (.001, 1.4)], 14)
        for t in range(6):
            a = t * TAU / 6
            c, s = math.cos(a), math.sin(a)
            p.tube('Steel:steel', [(.55 * c, .55 * s, .28), (.56 * c, .56 * s, 1.05), (.36 * c, .36 * s, 1.42), (.0, .0, 1.56)], .04, 5, False)
        hoop(p, 'Steel:steel', .56, (0, 0, .75), .04, 16, 5), p.lathe('Steel:dark', [(.16, 1.5), (.12, 1.66), (.001, 1.7)], 8)


def chevrons(p, m, a, b, y, z0, z1, n):
    w, k = (b - a) / n, z1 - z0
    for i in range(n):
        x = a + i * w
        p.poly(m, [(x, y, z0), (x + w / 2, y, z0), (min(x + w / 2 + k, b), y, z1), (min(x + k, b), y, z1)], (0, -1, 0))


def portal(p, m, a, b, d):
    """riveted steel frame of a gate, wall at y = -.8"""
    for s, u in ((-1, a), (1, b)):
        o = u + s * 1.7
        bb(p, m, u, -1.75, .5, o, -.8, d + 1.9, .09, 'zY'), bb(p, m, u + s * .35, -2.05, .5, o - s * .35, -1.7, d + .1, .07, 'zY')
        bb(p, 'Steel:dark', u - s * .02, -2.3, 0, o + s * .12, -.8, .55, .07, 'zY')
        for x in (u + s * .17, o - s * .17):
            row(p, (x, -1.75, 1.2), (x, -1.75, d + 1.5), 1.5, (0, -1, 0), r=.1, m=m)
        bb(p, m, u, -1.2, .5, u - s * .22, 1.7 - .8, d, .05, 'z')       # lining of the opening
        # concrete block in front of the leg
        x0, x1 = sorted((u - s * .15, u + s * 2.75))
        bb(p, 'Beton', x0, -3.95, 0, x1, -2.1, 2.9, .22, 'z'), bb(p, m, x0 - .03, -3.98, 1.55, x1 + .03, -2.07, 2.25, .06, 'Z')
        for k in range(4):
            q = x0 + .1 + k * .72
            p.poly('Steel:dark', [(q, -3.99, 1.64), (q + .3, -3.99, 1.64), (q + .62, -3.99, 2.17), (q + .32, -3.99, 2.17)], (0, -1, 0))
        p.solid(x0, -3.95, 0, x1, -.8, 2.9), p.solid(min(u, o), -1.75, 0, max(u, o), -.8, d + 1.5, m)
    # lintel: box girder with stripes
    bb(p, m, a - 1.7, -1.75, d, b + 1.7, -.8, d + 1.9, .09, 'Y'), bb(p, m, a - 1.9, -2.0, d + 1.85, b + 1.9, -.8, d + 2.2, .08, 'Y'), bb(p, m, a, -2.0, d - .05, b, -1.7, d + .25, .06, 'Y')
    bb(p, m, a, -1.2, d - .22, b, .9, d, .05, 'Z')
    chevrons(p, 'Steel:dark', a + .25, b - .25, -1.765, d + .42, d + 1.5, int((b - a) // 1.7))
    row(p, (a + .2, -1.75, d + 1.68), (b - .2, -1.75, d + 1.68), 1.5, (0, -1, 0), r=.1, m=m)
    for s, u in ((-1, a), (1, b)):                          # corner plates
        plate(p, m, [(u, -1.9, d), (u - s * 1.9, -1.9, d), (u, -1.9, d - 1.9)], (0, -1, 0), .2)
        for q in ((.3, .35), (1.1, .3), (.3, 1.1)):
            bolt(p, (u - s * q[0], -1.9, d - q[1]), (0, -1, 0), .11, m=m)
    sill(p, m, a, b)


def sill(p, m, a, b):
    """steel threshold with a drain"""
    bb(p, 'Steel:dark', a, -1.0, .0, b, .9, .13, .04, 'z')
    for k in range(int((b - a) / .6)):
        bb(p, 'Steel:steel', a + .15 + k * .6, -.75, .12, a + .5 + k * .6, .6, .17, .02, 'z')


def signboard(p, m):
    """the game writes on its face (Markers/Signs); hangs on arms from the wall, clear of the crane rail"""
    w, z, y = 9.6, 18.2, -5.6
    bb(p, 'Steel:dark', -w, y, z, w, y + .5, z + 5.2, .03)
    for q in ((-w - .5, z - .5, w + .5, z), (-w - .5, z + 5.2, w + .5, z + 5.7), (-w - .5, z, -w, z + 5.2), (w, z, w + .5, z + 5.2)):
        bb(p, m, q[0], y - .28, q[1], q[2], y + .7, q[3], .09)
    for sx in (-1, 1):
        for sz in (z - .25, z + 5.45):
            bolt(p, (sx * (w + .25), y - .28, sz), (0, -1, 0), .15)
    for x in (-6.4, 6.4):                                   # arms: one over, one under the rail, a plate on the wall
        bb(p, 'Steel:dark', x - .16, y + .4, z + 5.25, x + .16, -.8, z + 5.55, .04), bb(p, 'Steel:dark', x - .16, y + .4, z + .35, x + .16, -.8, z + .65, .04)
        bb(p, 'Steel:dark', x - .2, y + .45, z + .2, x + .2, y + .75, z + 5.6, .04)
        for q in (z + .5, z + 5.4):
            bb(p, 'Steel:steel', x - .5, -1.0, q - .5, x + .5, -.8, q + .5, .04, 'Y')
            for d in (-.33, .33):
                bolt(p, (x + d, -1.0, q + .33), (0, -1, 0), .08), bolt(p, (x + d, -1.0, q - .33), (0, -1, 0), .08)
    for x in (-5, 0, 5):                                    # reflector lamps over the face
        pipe(p, 'Steel:dark', [(x, y + .3, z + 5.65), (x, y + .3, z + 6.5), (x, y - 1.6, z + 6.5), (x, y - 1.9, z + 6.15)], .08, 6, .5)
        with p.at(x, y - 1.95, z + 6.1, 0, tilt=-28):
            p.lathe(m, [(.95, -.5), (.62, -.12), (.3, .05), (.2, .25), (.001, .28)], 18), p.lathe('Steel:cream', [(.28, 0), (.6, -.16), (.92, -.5)], 18), p.lathe('Glow', [(.001, -.5), (.2, -.42), (.24, -.2), (.1, .0)], 10)


def pad(p, m):
    m = m.replace('Steel', 'Paint')
    for x0, x1, y0, y1 in ((-8.4, 8.4, -15.2, -14.6), (-8.4, 8.4, -4.0, -3.6), (-8.4, -7.8, -14.6, -4.0), (7.8, 8.4, -14.6, -4.0)):
        p.rect(m, x0, y0, x1, y1, .09)
    for s in (-1, 1):                                       # corners and hatching
        for k in range(4):
            x = s * (7.2 - k * .9)
            p.poly(m, [(x, -14.2, .09), (x - s * .4, -14.2, .09), (x - s * 1.2, -13.2, .09), (x - s * .8, -13.2, .09)], (0, 0, 1))
    for q in range(3):
        for s in (-1, 1):
            p.poly(m, [(0, -11.4 + q * 2.2, .095), (s * 2.2, -13 + q * 2.2, .095), (s * 2.2, -12.2 + q * 2.2, .095), (0, -10.6 + q * 2.2, .095)], (0, 0, 1))


def gate_truck():
    """rolling shutter, pulled up"""
    p, m = Piece('HubGate1'), MAIN[0]
    a, b, d = -8, 8, 15.5
    portal(p, m, a, b, d)
    bb(p, 'Steel:dark', a + .2, -.7, d - 2.6, b - .2, 1.0, d - .2, .25)         # housing of the drum
    for s in (-1, 1):
        bb(p, 'Steel:steel', s * 7.75, -.5, .15, s * 7.4, .3, d - .2, .05)       # guide rails
    for turn in (0, 180):                                   # the end of the sheet, seen from both sides
        with p.at(0, -.1, 0, turn):
            corrugated(p, 'Steel:zinc', a + .5, b - .5, 0, d - 4.1, d - 2.3, .12, .7)
    bb(p, m, a + .45, -.35, d - 4.55, b - .45, .2, d - 4.05, .08)
    row(p, (a + 1, -.35, d - 4.3), (b - 1, -.35, d - 4.3), 2, (0, -1, 0), r=.09)
    x = b + .55                                             # chain hoist beside the gate
    with p.at(x, -2.3, d - 1.6, 0, tilt=90):
        p.lathe('Steel:dark', [(.55, -.3), (.55, 0), (.4, .1), (.4, .2), (.55, .3), (.001, .32)], 16)
    for q in (-.42, .42):
        for k in range(24):
            hoop(p, 'Steel:steel', .13, (x + q, -2.5, d - 1.8 - k * .42), .035, 6, 4, 'y' if k % 2 else 'x')
    caged(p, a - 2.6, 13.2), caged(p, b + 2.6, 13.2), signboard(p, m), pad(p, m)
    return p


def gate_metro():
    """entrance of the underground: clock, turnstiles"""
    p, m = Piece('HubGate2'), MAIN[1]
    a, b, d = -12, 12, 15
    portal(p, m, a, b, d)
    for x0 in (-6, 0, 6):
        bb(p, m, x0 - .55, -4.5, 0, x0 + .55, -1.3, 3.0, .12, 'z'), bb(p, 'Steel:zinc', x0 - .62, -4.58, 3.0, x0 + .62, -1.22, 3.35, .1), p.solid(x0 - .55, -4.5, 0, x0 + .55, -1.3, 3.35)
        bb(p, 'Steel:dark', x0 - .6, -4.55, 0, x0 + .6, -1.25, .35, .06, 'z'), bb(p, 'Steel:dark', x0 - .3, -4.56, 1.9, x0 + .3, -4.48, 2.6, .03, 'Y'), bb(p, 'Glow', x0 - .18, -4.6, 2.12, x0 + .18, -4.55, 2.4, .02, 'Y')
        with p.at(x0 + .55, -2.9, 2.35, 0, roll=90):        # hub and three arms
            p.lathe('Steel:dark', [(.42, 0), (.42, .2), (.28, .34), (.001, .36)], 14)
        for t in range(3):
            q = math.radians(90 + 120 * t)
            p.tube('Steel:zinc', [(x0 + .78, -2.9, 2.35), (x0 + 1.05, -2.9 + .4 * math.cos(q), 2.35 + .4 * math.sin(q)), (x0 + 2.3, -2.9 + .95 * math.cos(q), 2.35 + .75 * math.sin(q))], .1, 8)
    z = d - 1.9                                             # clock hanging from the lintel
    bb(p, 'Steel:dark', -.18, -1.75, z + 1.5, .18, -1.4, d + .1, .05), bb(p, 'Steel:dark', -.9, -2.0, d - .3, .9, -1.2, d - .05, .05)
    with p.at(0, -1.58, z, 0, tilt=90):
        p.lathe('Steel:dark', [(.001, -.38), (1.5, -.38), (1.66, -.25), (1.66, .25), (1.5, .4), (1.38, .4), (1.36, .28)], 32), p.lathe('Glow', [(1.38, .26), (.001, .26)], 32)
    for t in range(12):
        q = TAU * t / 12
        p.poly('Steel:dark', [(math.sin(q + e) * r, -1.865, z + math.cos(q + e) * r) for r, e in ((1.0, -.05), (1.27, -.05), (1.27, .05), (1.0, .05))], (0, -1, 0))
    for q, k, w in ((.4, .75, .09), (2.4, 1.1, .06)):
        c, s = math.cos(q), math.sin(q)
        p.poly('Steel:dark', [(-w * c - .15 * s, -1.875, z + w * s - .15 * c), (w * c - .15 * s, -1.875, z - w * s - .15 * c), (k * s, -1.875, z + k * c)], (0, -1, 0))
    caged(p, a - 2.6, 13.2), caged(p, b + 2.6, 13.2), signboard(p, m), pad(p, m)
    return p


def gate_sewer():
    """round vault hatch, its door swung open on two hinge arms"""
    p, m = Piece('HubGate3'), MAIN[2]
    zc = 6.5
    path = lambda r, y, k=.876, n=28: [(r, y, 0)] + [(r * math.cos(t), y, zc + r * k * math.sin(t)) for t in np.linspace(0, math.pi, n)] + [(-r, y, 0)]
    # ring from a turned section: outer collar, face, inner lip
    sec = [(8.9, -.8), (8.9, -1.5), (8.72, -1.72), (8.3, -1.8), (8.2, -2.25), (8.0, -2.45), (7.35, -2.45), (7.15, -2.25), (7.05, -1.6), (6.66, -1.5), (6.66, .9)]
    P = [path(r, y) for r, y in sec]
    for (A_, B_) in zip(P, P[1:]):
        for i in range(len(A_) - 1):
            q = [A_[i], A_[i + 1], B_[i + 1], B_[i]]
            mid = np.mean(q, 0)
            out = np.array((mid[0], 0, max(mid[2] - zc, 0)))
            out /= np.linalg.norm(out)
            e1, e2 = np.subtract(A_[i + 1], A_[i]), np.subtract(B_[i], A_[i])
            g = np.cross(e1, e2)
            g = g / max(np.linalg.norm(g), 1e-9)
            want = np.array((0, -1., 0)) + (out if A_ is P[0] else -out if (A_ is P[-2] or A_ is P[-3] or A_ is P[-4]) else out * .8)
            g = g if g @ want > 0 else -g

            def nr(pt):                                     # smooth round the ring, sharp across it
                o = np.array((pt[0], 0, max(pt[2] - zc, 0)))
                o /= np.linalg.norm(o)
                v = o * (g @ out) + np.array((0, g[1], 0))
                return v / np.linalg.norm(v)
            p.poly(m if A_ not in (P[-2], P[-3]) else 'Steel:dark', q, g, nrm=[nr(v) for v in q])
    for t in np.linspace(.06, math.pi - .06, 15):           # bolts on the face
        bolt(p, (7.68 * math.cos(t), -2.45, zc + 7.68 * .876 * math.sin(t)), (0, -1, 0), .26, .22, 'Steel:steel')
    for s in (-1, 1):
        for z in (1.2, 3.1, 5):
            bolt(p, (s * 7.68, -2.45, z), (0, -1, 0), .26, .22, 'Steel:steel')
        bb(p, 'Steel:dark', s * 6.7, -2.6, 0, s * 9.1, -.8, .6, .08, 'zY'), p.solid(s * 7.9 - 1, -2.45, 0, s * 7.9 + 1, 0, 7)
    sill(p, m, -6.8, 6.8)
    # hinge post on the ring, door leaf
    hx, hy = 9.35, -2.6
    bb(p, 'Steel:dark', 8.6, -2.3, 2.4, 10.2, -.8, 11.6, .1, 'Y')
    p.tube('Steel:steel', [(hx, hy, 2.9), (hx, hy, 11.1)], .32, 14)
    for z in (3.6, 10.4):
        bb(p, 'Steel:dark', hx - .55, hy - .5, z - .75, hx + .55, -2.2, z + .75, .12)
    with p.at(hx, hy, 7, -48):
        for z in (-3.0, 3.0):                               # arms from the post over the back of the leaf
            p.tube('Steel:dark', [(0, 0, z - .5), (0, 0, z + .5)], .62, 14), bb(p, 'Steel:dark', .2, -.35, z - .42, 8.8, .28 + .55, z + .42, .1)
        with p.at(7.1, 0, 0, 0, tilt=90):
            p.lathe(m, [(.001, .75), (4.4, .75), (4.6, .95), (5.3, .95), (5.5, .75), (5.8, .55), (6.3, .5), (6.45, .35), (6.45, -.35), (6.3, -.5), (5.6, -.55), (5.45, -.8), (.001, -.8)], 40)
            p.lathe('Steel:dark', [(6.0, .5), (6.0, .6), (5.86, .62)], 40)                       # rubber seal
            p.lathe('Steel:steel', [(1.55, .7), (1.55, 1.15), (1.35, 1.3), (.75, 1.35), (.6, 1.75), (.001, 1.8)], 24)
            for t in range(8):                              # locking bars that reach over the rim
                q = t * TAU / 8 + TAU / 16
                c, s = math.cos(q), math.sin(q)
                p.tube('Steel:steel', [(1.3 * c, 1.3 * s, 1.1), (6.2 * c, 6.2 * s, 1.1)], .2, 9)
                for r in (3.2, 5.0):
                    with p.at(r * c, r * s, 0, math.degrees(q)):
                        bb(p, 'Steel:dark', -.28, -.42, .7, .28, .42, 1.38, .08)
                bolt(p, (4.95 * math.cos(q + TAU / 16), 4.95 * math.sin(q + TAU / 16), .95), (0, 0, 1), .2, .16, 'Steel:steel')
            hoop(p, 'Steel:yellow', 2.55, (0, 0, 2.05), .2, 36, 10)
            for t in range(5):
                q = t * TAU / 5
                p.tube('Steel:yellow', [(.3 * math.cos(q), .3 * math.sin(q), 1.7), (1.6 * math.cos(q), 1.6 * math.sin(q), 1.9), (2.55 * math.cos(q), 2.55 * math.sin(q), 2.05)], .14, 8, False)
        p.solid(.5, -.8, -7, 13.5, .8, 7)
    caged(p, -9.9, 14.2), caged(p, 9.9, 14.2), signboard(p, m), pad(p, m)
    return p


def gate_heli():
    """two sliding leaves on a track, pushed aside"""
    p, m = Piece('HubGate4'), MAIN[3]
    a, b, d = -10, 10, 15.5
    portal(p, m, a, b, d)
    bb(p, 'Steel:steel', a - 7.9, -2.75, d + 2.25, b + 7.9, -2.45, d + 2.95, .06), bb(p, 'Steel:steel', a - 7.9, -3.0, d + 2.2, b + 7.9, -2.2, d + 2.4, .05)       # track
    for x in np.linspace(a - 7.3, b + 7.3, 8):
        bb(p, 'Steel:dark', x - .18, -2.5, d + 2.5, x + .18, -.8, d + 2.85, .05, 'Y'), bb(p, 'Steel:dark', x - .4, -1.0, d + 2.2, x + .4, -.8, d + 3.2, .04, 'Y')
    for s, u in ((-1, a), (1, b)):
        x0, x1 = sorted((u + s * 1.9, u + s * 7.2))
        y = -2.55
        for q in ((x0, .35, x0 + .45, d + 1.4), (x1 - .45, .35, x1, d + 1.4), (x0, .35, x1, .8), (x0, d + .95, x1, d + 1.4), (x0, 7.4, x1, 7.85)):
            bb(p, m, q[0], y - .28, q[1], q[2], y + .28, q[3], .07)
        with p.at(0, y, 0):
            corrugated(p, m, x0 + .3, x1 - .3, 0, .6, d + 1.2, .12, .75)
            p.poly(m, [(x0 + .3, .14, .6), (x1 - .3, .14, .6), (x1 - .3, .14, d + 1.2), (x0 + .3, .14, d + 1.2)], (0, 1, 0))
        for g, h in ((.8, 7.4), (7.85, d + .95)):           # braces
            bar(p, m, (x0 + .4, y - .2, g + .1), (x1 - .4, y - .2, h - .1), .16, .36, (0, 1, 0)) if s > 0 else bar(p, m, (x1 - .4, y - .2, g + .1), (x0 + .4, y - .2, h - .1), .16, .36, (0, 1, 0))
        for x in (x0 + 1, x1 - 1):                          # rollers on the track
            bb(p, 'Steel:dark', x - .2, y - .5, d + 1.2, x + .2, y - .3, d + 3.1, .04)
            with p.at(x, y - .28, d + 3.12, 0, tilt=90):
                p.lathe('Steel:dark', [(.001, -.25), (.34, -.25), (.34, .1), (.001, .12)], 14)
        bb(p, 'Steel:dark', x0 - .2, y - .32, 0, x1 + .2, y + .32, .36, .06, 'z')               # floor guide
        h = x1 - .9 if s < 0 else x0 + .9
        p.tube('Steel:yellow', [(h, y, 4.2), (h, y - .6, 4.3), (h, y - .6, 6.1), (h, y, 6.2)], .09, 7), bb(p, 'Steel:dark', h - .25, y - .2, 3.9, h + .25, y + .1, 6.5, .04)
        p.solid(x0, y - .3, 0, x1, y + .3, d)
    caged(p, a - .85, 18.9 + .55), caged(p, b + .85, 18.9 + .55), signboard(p, m), pad(p, m)
    return p


# ---------- crane, lamps ----------
def crane():
    """travelling crane on the two rails (head at z 22.95, y +-44.6)"""
    p, m = Piece('HubCrane'), 'Steel:yellow'
    for s in (-1, 1):
        x = s * 2.6
        bb(p, m, x - .55, -44, 23.9, x + .55, 44, 26.9, .04, 'yY'), bb(p, m, x - .8, -44, 26.85, x + .8, 44, 27.1, .05, 'yY'), bb(p, m, x - .8, -44, 23.7, x + .8, 44, 23.95, .05, 'yY')
        for i in range(15):
            y = -42 + i * 6
            bb(p, m, x - .72, y - .1, 23.95, x + .72, y + .1, 26.85, .03, 'zZ')
        for e in (-1, 1):
            row(p, (x + e * .55, -43, 24.3), (x + e * .55, 43, 24.3), 3, (e, 0, 0), m=m, r=.1, k=5), row(p, (x + e * .55, -43, 26.5), (x + e * .55, 43, 26.5), 3, (e, 0, 0), m=m, r=.1, k=5)
        bb(p, 'Steel:steel', x - .14, -42, 27.1, x + .14, 42, 27.35, .05)
        bb(p, 'Steel:cream', s * 3.1, -18.2, 24.35, s * 3.42, -9.8, 26.45, .05)
        with p.at(s * 3.435, -14, 24.75, 90 * s):
            text(p, 'Steel:dark', '15 TON', 1.35, 7.4, res=6)
    for s in (-1, 1):                                       # end trucks
        y = s * 44.6
        bb(p, m, -5.2, y - .75, 23.35, 5.2, y + .75, 24.9, .12), bb(p, m, -3.5, y - .9, 24.8, 3.5, y + .9, 26.4, .12)
        for x in (-4, 4):
            with p.at(x, y, 23.66, 0, tilt=90):
                p.lathe('Steel:dark', [(.001, -.34), (.72, -.34), (.72, .34), (.001, .34)], 20)
            for e in (-1, 1):
                with p.at(x, y + e * .75, 23.95, 0, tilt=-90 * e):
                    p.lathe('Steel:dark', [(.42, 0), (.42, .12), (.2, .2), (.001, .2)], 14)
            bb(p, 'Steel:dark', x + math.copysign(1.2, x), y - .4, 23.5, x + math.copysign(1.55, x), y + .4, 24.3, .1)
    # trolley
    bb(p, 'Steel:dark', -3.3, 6.2, 27.75, 3.3, 13, 28.1, .08)
    for x in (-2.6, 2.6):
        for y in (7.1, 12.1):
            with p.at(x, y, 27.72, 0, roll=90):
                p.lathe('Steel:steel', [(.001, -.24), (.38, -.24), (.38, .24), (.001, .24)], 14)
    with p.at(-1.9, 9.6, 29.0, 0, roll=90):
        p.lathe('Steel:steel', [(.001, 0), (1.05, 0), (1.05, .15), (.82, .2), (.82, 3.3), (1.05, 3.35), (1.05, 3.5), (.001, 3.5)], 20)
        for k in range(10):
            hoop(p, 'Steel:dark', .86, (0, 0, .4 + k * .3), .08, 14, 4)
    bb(p, 'Steel:teal', 1.7, 8.7, 28.1, 3.0, 10.5, 30, .15)
    for x in (-2.05, 1.65):
        bb(p, m, x - .12, 8.9, 28.1, x + .12, 10.3, 29.3, .05)
    for x in (-.55, -.2, .2, .55):
        p.tube('Steel:dark', [(x, 9.6 + .75, 28.9), (x * .9, 9.75, 15.4)], .055, 5, False)
    # hook block
    for s in (-1, 1):
        plate(p, m, [(s * .62 + .08, 8.95, 13.7), (s * .62 + .08, 10.55, 13.7), (s * .62 + .08, 10.75, 15.0), (s * .62 + .08, 10.3, 15.9), (s * .62 + .08, 9.2, 15.9), (s * .62 + .08, 8.75, 15.0)], (1, 0, 0), .16)
    for x in (-.28, .28):
        with p.at(x, 9.75, 14.95, 0, roll=90):
            p.lathe('Steel:steel', [(.001, -.2), (.95, -.2), (.82, -.05), (.82, .05), (.95, .2), (.001, .2)], 20)
    p.tube('Steel:dark', [(-.85, 9.75, 14.95), (.85, 9.75, 14.95)], .2, 10), bb(p, 'Steel:dark', -.7, 9.3, 13.35, .7, 10.2, 13.85, .1)
    H = [(0, 9.75, 13.5), (0, 9.75, 12.7), (0, 9.95, 12.3), (0, 10.25, 11.9), (0, 10.28, 11.4), (0, 10.0, 10.98), (0, 9.55, 10.9), (0, 9.15, 11.15), (0, 9.02, 11.55), (0, 9.1, 11.8)]
    p.tube('Steel:dark', H, [.24, .24, .27, .31, .34, .34, .32, .26, .17, .07], 10)
    # cab under the girders at the front end
    for x in (-2.2, 2.2):
        for y in (-39.8, -36.2):
            bb(p, m, x - .16, y - .16, 21.9, x + .16, y + .16, 23.75, .04)
    bb(p, m, -2.5, -40.2, 21.7, 2.5, -35.8, 22.0, .08), bb(p, m, -2.4, -40.1, 16.9, 2.4, -35.9, 17.2, .08)
    bb(p, 'Steel:cream', -2.3, -40, 17.2, 2.3, -36, 18.9, .06, 'zZ')
    for x in (-2.2, 0, 2.2):
        for y in (-39.9, -36.1):
            bb(p, m, x - .11, y - .11, 18.8, x + .11, y + .11, 21.75, .03)
    for x in (-2.2, 2.2):
        bb(p, m, x - .11, -38.1, 18.8, x + .11, -37.9, 21.75, .03)
    for y in (-39.9, -36.1):
        bb(p, m, -2.3, y - .12, 18.8, 2.3, y + .12, 19, .04), p.poly('Glass', [(-2.2, y, 19), (2.2, y, 19), (2.2, y, 21.7), (-2.2, y, 21.7)], (0, y + 38, 0))
    for x in (-2.2, 2.2):
        bb(p, m, x - .12, -40, 18.8, x + .12, -36, 19, .04), p.poly('Glass', [(x, -40, 19), (x, -36, 19), (x, -36, 21.7), (x, -40, 21.7)], (x, 0, 0))
    bb(p, 'Steel:dark', -.7, -38.9, 17.2, .7, -38.2, 19.6, .15), bb(p, 'Steel:dark', -1.2, -37, 17.2, 1.2, -36.4, 19.3, .08)
    return p


def lamp(z, off=0, tag=''):
    """enamel lamp on a rod; origin as before at the neck, z studs above the floor, rod up to a rose at the vault, off studs beside its middle"""
    p, L = Piece('HubLamp%d%s' % (z, tag)), on(math.asin(off / R) / A)[1] - .12 - z
    p.tube('Steel:dark', [(0, 0, .9), (0, 0, L)], .09, 8, False), p.lathe('Steel:dark', [(.1, L - .9), (.3, L - .75), (.62, L - .25), (.62, L + .2)], 14)
    p.lathe('Steel:teal', [(2.12, -1.3), (2.16, -1.22), (2.1, -1.15), (1.9, -.78), (1.5, -.38), (.95, -.1), (.62, .05), (.52, .3), (.48, .75), (.3, .92), (.001, .95)], 28)
    p.lathe('Steel:white', [(.3, -.12), (.9, -.2), (1.44, -.48), (1.84, -.86), (2.03, -1.2), (2.12, -1.3)], 28)
    p.lathe('Steel:dark', [(.42, -.1), (.42, -.4), (.3, -.5)], 12), p.lathe('Glow', [(.001, -1.5), (.34, -1.42), (.56, -1.15), (.52, -.85), (.3, -.45)], 16)
    for t in range(4):
        q = t * math.pi / 4
        c, s = math.cos(q), math.sin(q)
        p.tube('Steel:steel', [(2.06 * c, 2.06 * s, -1.25), (1.5 * c, 1.5 * s, -1.68), (.6 * c, .6 * s, -1.9), (-.6 * c, -.6 * s, -1.9), (-1.5 * c, -1.5 * s, -1.68), (-2.06 * c, -2.06 * s, -1.25)], .035, 4, False)
    return p


# ---------- things that belong to the hall ----------
W = 'Oak:brown'


def sofa():
    p, f = Piece('HubSofa'), 'Fabric:olive'
    for x in (-3.5, 3.5):
        for y in (-1.3, 1.5):
            bb(p, W, x - .18, y - .18, 0, x + .18, y + .18, .5, .05, 'z')
    bb(p, W, -3.9, -1.55, .45, 3.9, 1.75, .95, .08)
    bb(p, f, -3.75, -1.45, .9, 3.75, 1.65, 1.35, .12)
    for i, x in enumerate((-3.2, 0)):
        cushion(p, f, x, -1.6, 1.15, x + 3.2, 1.0, 2.15, .34, 24, 10)
        with p.at(0, 1.05, 1.75, 0, tilt=-12):
            cushion(p, f, x + .03, -.5, 0, x + 3.17, .42, 2.35, .36, 24, 10)
    bb(p, f, -3.7, 1.1, 1.0, 3.7, 1.8, 3.9, .25)
    for s in (-1, 1):
        cushion(p, f, s * 3.15 if s > 0 else -4.05, -1.6, .8, 4.05 if s > 0 else -3.15, 1.75, 2.75, .3, 20, 8)
        bb(p, W, s * 3.25, -1.62, 2.62, s * 3.95, 1.3, 2.85, .09)
    with p.at(-2.4, .35, 2.1, 24, tilt=-22):
        cushion(p, 'Fabric:rust', -.75, -.28, 0, .75, .28, 1.45, .55, 20, 10)
    T = [(-1.66, 1.5), (-1.72, 1.9), (-1.4, 2.16), (-.3, 2.2), (.55, 2.25), (.8, 2.75), (1.0, 3.75), (1.2, 4.32), (1.75, 4.3), (1.98, 3.6), (1.98, 2.4)]       # blanket over the right half
    for i, ((y0, z0), (y1, z1)) in enumerate(zip(T, T[1:])):
        for k in range(5):
            x = .9 + k * .42
            e = .05
            p.poly('Fabric:wine' if k % 2 == 0 else 'Fabric:cream', [(x, y0, z0 + e), (x + .42, y0, z0 + e), (x + .42, y1, z1 + e), (x, y1, z1 + e)], (0, -(z1 - z0), y1 - y0) if y1 != y0 else (0, 1, 0))
    p.solid(-4.05, -1.6, 0, 4.05, 1.9, 2.2), p.solid(-4.05, 1.0, 2.2, 4.05, 1.9, 4)
    return p


def table():
    p, rng = Piece('HubTable'), np.random.default_rng(4)
    for i in range(5):
        y = -1.72 + i * .69
        bb(p, W, -2.6, y, 2.68, 2.6, y + .67, 2.95, .05, turn=True)
    for s in (-1, 1):
        bb(p, W, -2.2, s * 1.42 - .07, 2.1, 2.2, s * 1.42 + .07, 2.68, .03, 'Z', turn=True), bb(p, W, s * 2.2 - .07, -1.4, 2.1, s * 2.2 + .07, 1.4, 2.68, .03, 'Z')
        for y in (-1.38, 1.38):
            bb(p, W, s * 2.18 - .17, y - .17, 0, s * 2.18 + .17, y + .17, 2.68, .05, 'zZ')
        bb(p, W, s * 2.18 - .08, -1.3, .55, s * 2.18 + .08, 1.3, .85, .03)
    bb(p, W, -2.15, -.1, .6, 2.15, .1, .82, .03, turn=True)
    t = 2.95
    for i, (x, y, r, w, h, m) in enumerate(((-1.5, -.8, 12, .62, .44, 'Paper:lemon'), (-1.0, -.95, -18, .5, .38, 'Paper:mint'), (1.35, -.85, 8, .85, .6, 'Paper:sand'))):
        with p.at(x, y, t, r):
            bb(p, m, -w, -h, 0, w, h, .03 + .012 * i, .01, 'z')
            for k in range(4):
                p.rect('Steel:dark', -w * .75, h * (.5 - .36 * k), w * (.7 - .25 * (k % 2)), h * (.5 - .36 * k) + .05, .033 + .012 * i)
    for x, y, m in ((1.9, .6, 'Steel:teal'), (1.75, 1.25, 'Steel:cream')):       # enamel mugs
        with p.at(x, y, t):
            p.lathe(m, [(.001, 0), (.24, 0), (.26, .04), (.26, .5), (.28, .53), (.23, .53), (.22, .08), (.001, .08)], 16), p.tube(m, [(.25, 0, .42), (.44, 0, .38), (.44, 0, .18), (.25, 0, .12)], .04, 6, False)
            p.lathe('Oak:bark', [(.225, .4), (.001, .4)], 14)
    with p.at(-1.95, .85, t):                               # paraffin lantern
        p.lathe('Steel:red', [(.001, 0), (.42, 0), (.45, .08), (.42, .32), (.24, .42)], 18), p.lathe('Glass', [(.24, .42), (.33, .68), (.3, 1.0), (.2, 1.16)], 16), p.lathe('Glow', [(.24, .4), (.09, .46), (.1, .55), (.06, .8), (.001, .92)], 8)
        p.lathe('Steel:red', [(.3, 1.12), (.3, 1.2), (.16, 1.36), (.14, 1.5), (.001, 1.52)], 16)
        for s in (-1, 1):
            p.tube('Steel:steel', [(s * .38, 0, .25), (s * .42, 0, .8), (s * .34, 0, 1.28), (s * .2, 0, 1.3)], .035, 6, False)
        p.tube('Steel:steel', [(.34 * math.cos(q), 0, 1.25 + .62 * math.sin(q)) for q in np.linspace(0, math.pi, 12)], .03, 5, False)
    p.solid(-2.6, -1.75, 0, 2.6, 1.75, t)
    return p


def chair():
    p = Piece('HubChair')
    bb(p, W, -.85, -.85, 1.62, .85, .8, 1.82, .07)
    for s in (-1, 1):
        bb(p, W, s * .74 - .1, -.76, 0, s * .74 + .1, -.56, 1.62, .03, 'zZ')
        bar(p, W, (s * .74, .68, 0), (s * .74, .68, 1.9), .2, .2, (0, 1, 0)), bar(p, W, (s * .74, .68, 1.85), (s * .74, 1.0, 4.0), .2, .2, (0, 1, 0))
        bb(p, W, s * .74 - .05, -.6, .7, s * .74 + .05, .6, .85, .02), bb(p, W, s * .74 - .05, -.7, 1.35, s * .74 + .05, .6, 1.62, .02)
    bb(p, W, -.68, -.72, 1.35, .68, -.62, 1.62, .02, turn=True), bb(p, W, -.68, -.7, .5, .68, -.62, .64, .02, turn=True)
    for z0, z1 in ((2.35, 2.62), (2.85, 3.12), (3.4, 3.95)):
        y = .68 + (((z0 + z1) / 2) - 1.85) * .149
        with p.at(0, y, (z0 + z1) / 2, 0, tilt=-8.5):
            bb(p, W, -.66, -.06, -(z1 - z0) / 2, .66, .06, (z1 - z0) / 2, .03, turn=True)
    p.solid(-.85, -.85, 0, .85, .85, 1.82)
    return p


def radio():
    """valve radio; stands on z = 0, face to -y"""
    p = Piece('HubRadio')
    for x in (-.95, .95):
        for y in (-.3, .3):
            with p.at(x, y, 0):
                p.lathe('Steel:dark', [(.09, 0), (.1, .09)], 8)
    # cabinet with round upper corners
    w, h, r, d = 1.25, 1.5, .42, .5
    out = [(-w, .08), (w, .08)] + [(w - r + r * math.cos(t), h - r + r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 7)] + [(-w + r + r * math.cos(t), h - r + r * math.sin(t)) for t in np.linspace(math.pi / 2, math.pi, 7)]
    p.poly(W, [(x, -d, z) for x, z in out], (0, -1, 0)), p.poly(W, [(x, d, z) for x, z in out], (0, 1, 0))
    for (x0, z0), (x1, z1) in zip(out, out[1:] + out[:1]):
        f = lambda x, z: np.array((np.sign(x) * max(0, abs(x) - w + r), 0, max(0, z - h + r))) if z > h - r - 1e-6 else np.array((0, 0, -1.) if abs(z - .08) < 1e-6 and abs(z0 - z1) < 1e-6 else (np.sign(x), 0, 0))
        g = np.array((z1 - z0, 0, -(x1 - x0)))
        n0, n1 = f(x0, z0), f(x1, z1)
        p.poly(W, [(x0, -d, z0), (x1, -d, z1), (x1, d, z1), (x0, d, z0)], g, [(0, 0), (.1, 0), (.1, .2), (0, .2)], [n0 if n0.any() else g, n1 if n1.any() else g, n1 if n1.any() else g, n0 if n0.any() else g])
    bb(p, 'Steel:cream', -1.1, -d - .05, .2, 1.1, -d + .02, 1.34, .04, 'Y')                      # frame, cloth, scale
    bb(p, 'Fabric:ochre', -1.02, -d - .07, .55, .2, -d, 1.26, .02, 'Y')
    for i in range(5):
        bb(p, W, -.96 + i * .26, -d - .1, .55, -.9 + i * .26, -d - .05, 1.26, .015, 'Y')
    bb(p, 'Steel:dark', .28, -d - .08, .62, 1.02, -d, 1.26, .03, 'Y'), bb(p, 'Glow', .34, -d - .095, .72, .96, -d - .07, 1.16, .01, 'Y')
    for k in range(6):
        p.poly('Steel:dark', [(.4 + k * .1, -d - .1, .78), (.415 + k * .1, -d - .1, .78), (.415 + k * .1, -d - .1, 1.0), (.4 + k * .1, -d - .1, 1.0)], (0, -1, 0))
    p.poly('Steel:red', [(.68, -d - .102, .74), (.7, -d - .102, .74), (.7, -d - .102, 1.14), (.68, -d - .102, 1.14)], (0, -1, 0))
    for x, r in ((-.8, .13), (-.4, .1), (0, .1), (.65, .16)):
        with p.at(x, -d - .04, .37, 0, tilt=90):
            p.lathe('Steel:dark', [(r, 0), (r, .1), (r * .8, .16), (.001, .17)], 14), p.lathe('Steel:yellow', [(r + .03, 0), (r + .03, .03), (r, .035)], 14)
    p.tube('Steel:dark', [(-.5, 0, 1.48), (-.46, 0, 1.68), (-.2, 0, 1.76), (.2, 0, 1.76), (.46, 0, 1.68), (.5, 0, 1.48)], .06, 8, False)
    p.tube('Steel:steel', [(1.0, .32, 1.3), (1.0, .32, 1.62), (1.5, .32, 3.5)], .025, 6)
    with p.at(1.0, .32, 1.42):
        p.lathe('Steel:dark', [(.09, 0), (.09, .14), (.03, .2)], 8)
    with p.at(1.5, .32, 3.5):
        p.lathe('Steel:steel', [(.001, -.05), (.05, 0), (.001, .05)], 6)
    return p


def fire():
    """camp fire in half an oil drum, on a bed of bricks, with a kettle on a tripod"""
    p, rng = Piece('HubFire'), np.random.default_rng(6)
    for r, n in ((2.55, 15), (1.95, 12), (1.3, 8)):
        for i in range(n):
            with p.at(0, 0, 0, 360 * i / n + r * 40):
                bb(p, 'Stone' if (i * 5 + n) % 7 == 0 else 'Beton', r - .28, -.42, 0, r + .28, .42, .3 + U(rng, -.03, .03), .06, 'z')
    with p.at(0, 0, .3):
        p.lathe('Steel:rust', [(1.3, 0), (1.34, .06), (1.3, .12), (1.3, .5), (1.37, .55), (1.3, .6), (1.3, 1.05), (1.38, 1.12), (1.3, 1.16), (1.22, 1.1), (1.22, .1), (.001, .1)], 28)
        p.lathe('Glow', [(1.2, .55), (.9, .66), (.4, .74), (.001, .76)], 14)
        for i in range(9):                                  # draught holes
            a = TAU * i / 9
            with p.at(1.305 * math.cos(a), 1.305 * math.sin(a), .31, math.degrees(a) + 90, tilt=90):
                p.lathe('Glow', [(.12, 0), (.001, .01)], 10), p.lathe('Steel:dark', [(.16, -.02), (.16, .03), (.12, .03)], 10)
    for i, (a, z, l) in enumerate(((10, 1.35, 1.5), (75, 1.45, 1.45), (130, 1.6, 1.5), (40, 1.75, 1.2))):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p.tube('Oak:dark' if i % 2 else 'Oak:bark', [(-l * c, -l * s, z - .12), (0, 0, z + .03), (l * c, l * s, z + .14)], [.2, .22, .18], 9)
    for i in range(3):                                      # tripod, chain, kettle
        a = TAU * i / 3 + .4
        p.tube('Steel:dark', [(2.3 * math.cos(a), 2.3 * math.sin(a), .25), (-.12 * math.cos(a), -.12 * math.sin(a), 5.1)], .08, 7)
    hoop(p, 'Steel:steel', .2, (0, 0, 4.75), .05, 12, 5)
    for k in range(6):
        hoop(p, 'Steel:steel', .11, (0, 0, 4.5 - k * .18), .03, 8, 4, 'y' if k % 2 else 'x')
    with p.at(0, 0, 2.45):
        p.lathe('Steel:teal', [(.001, 0), (.5, 0), (.62, .12), (.6, .5), (.42, .78), (.3, .84), (.28, .9), (.1, .96), (.08, 1.04), (.001, 1.06)], 20)
        p.tube('Steel:teal', [(.5, 0, .3), (.8, 0, .5), (.95, 0, .82)], [.13, .09, .07], 9), p.tube('Steel:dark', [(-.42, 0, .7), (-.46, 0, 1.0), (0, 0, 1.2), (.46, 0, 1.0), (.42, 0, .7)], .045, 7, False)
    p.solid(-2.2, -2.2, 0, 2.2, 2.2, 1.5)
    return p


def bench():
    p = Piece('HubBench')
    for x in (-3.2, 3.2):
        p.tube('Steel:dark', [(x, -1.1, 0), (x, -.9, .6), (x, -.95, 1.45), (x, 0, 1.55), (x, .62, 1.5), (x, .8, 2.4), (x, 1.15, 3.7)], .13, 8), p.tube('Steel:dark', [(x, .95, 0), (x, .62, .7), (x, .62, 1.5)], .13, 8), p.tube('Steel:dark', [(x, -.9, .6), (x, .64, .6)], .08, 6)
        p.tube('Steel:dark', [(x, .82, 2.5), (x, .2, 2.65), (x, -.85, 2.55), (x, -1.0, 2.2), (x, -.93, 1.5)], .1, 7, False)
    for i in range(4):
        bb(p, W, -4, -1.0 + i * .44, 1.6, 4, -.62 + i * .44, 1.8, .05, turn=True)
    for z, y in ((2.15, .6), (2.75, .76), (3.3, .92)):
        with p.at(0, y, z, 0, tilt=-15):
            bb(p, W, -4, -.09, 0, 4, .09, .45, .05, turn=True)
    p.solid(-4, -1, 0, 4, 1, 1.8)
    return p


def barrier():
    """concrete barrier with a worn stripe"""
    p = Piece('HubBarrier')
    P = [(-1.05, 0), (-1.05, .35), (-.62, 1.0), (-.36, 2.75), (-.26, 2.95), (.26, 2.95), (.36, 2.75), (.62, 1.0), (1.05, .35), (1.05, 0)]
    L = 4.1
    for a, b in zip(P, P[1:]):
        g = np.array((0, -(b[1] - a[1]), b[0] - a[0]))
        p.poly('Beton', [(-L, *a), (L, *a), (L, *b), (-L, *b)], g)
    for s in (-1, 1):
        p.poly('Beton', [(s * L, *q) for q in P], (s, 0, 0)), p.poly('Steel:dark', [(s * (L + .01), y, z) for y, z in ((-.14, .9), (.14, .9), (.14, 2.3), (-.14, 2.3))], (s, 0, 0))
        for k in range(6):
            x = -3.8 + k * 1.3
            q = lambda z: s * (.62 - .26 * (z - 1.0) / 1.75 + .012)
            p.poly('Paint:red', [(x, q(1.35), 1.35), (x + .62, q(1.35), 1.35), (x + 1.1, q(2.35), 2.35), (x + .48, q(2.35), 2.35)], (0, s, 0))
    for x in (-2.2, 2.2):
        p.tube('Steel:rust', [(x, -.1, 2.9), (x - .2, -.1, 3.2), (x + .2, -.1, 3.2), (x, -.1, 2.9)][:4], .05, 6)
    p.solid(-L, -1, 0, L, 1, 2.95)
    return p


def generator():
    """diesel set; its exhaust leaves through the front wall (at y = -5 in its frame)"""
    p, m = Piece('HubGenerator'), 'Steel:yellow'
    for y in (-1.5, 1.5):
        bb(p, 'Steel:dark', -4.2, y - .25, 0, 4.2, y + .25, .55, .08, 'z')
    for x in (-3.6, 0, 3.6):
        bb(p, 'Steel:dark', x - .25, -1.5, .1, x + .25, 1.5, .5, .05)
    bb(p, m, -4, -1.75, .55, .5, 1.75, 3.7, .18), bb(p, m, -4.1, -1.85, 3.6, .6, 1.85, 3.85, .1), p.solid(-4.2, -1.85, 0, 4.2, 1.85, 3.85)
    for s in (-1, 1):                                       # doors with louvres
        for x0, x1 in ((-3.8, -1.9), (-1.75, .3)):
            bb(p, m, x0, s * 1.72, .8, x1, s * 1.84, 3.4, .06, 'Y' if s < 0 else 'y')
            if x0 < -2:
                for k in range(8):
                    bar(p, 'Steel:dark', (x0 + .2, s * 1.86, 1.15 + k * .26), (x1 - .2, s * 1.86, 1.15 + k * .26), .1, .07, (0, s, .6))
            bolt(p, (x1 - .15, s * 1.84, 2.1), (0, s, 0), .1, .12, 'Steel:steel')
        bb(p, 'Steel:dark', -1.5, s * 1.84, 2.0, .1, s * 1.92, 3.2, .04)
        for i in range(2):
            with p.at(-1.1 + i * .75, s * 1.92, 2.8, 0, tilt=90 if s < 0 else -90):
                p.lathe('Steel:steel', [(.3, 0), (.3, .06), (.25, .08)], 16), p.lathe('Steel:cream', [(.25, .04), (.001, .04)], 16), p.poly('Steel:red', [(-.02, 0, .05), (.02, 0, .05), (.12, .2, .05)], (0, 0, 1))
        for i in range(4):
            bb(p, 'Glow' if i == 1 else ('Steel:red', '', 'Steel:green', 'Steel:steel')[i], -1.35 + i * .36, s * 1.92, 2.12, -1.13 + i * .36, s * 2.0, 2.32, .03)
    bb(p, 'Steel:steel', .5, -1.15, .5, 1.7, 1.15, 2.9, .15)     # coupling and alternator
    with p.at(1.6, 0, 1.85, 0, roll=90):
        p.lathe('Steel:teal', [(.001, 0), (1.3, 0), (1.38, .12), (1.38, .3), (1.28, .36), (1.28, 1.9), (1.38, 1.96), (1.38, 2.14), (1.1, 2.3), (.5, 2.45), (.001, 2.45)], 24)
        for k in range(12):
            with p.at(0, 0, 0, 30 * k):
                bb(p, 'Steel:teal', 1.25, -.05, .45, 1.36, .05, 1.8, .02)
    for s in (-1, 1):
        bb(p, 'Steel:dark', 1.9, s * .8 - .2, .45, 3.5, s * .8 + .2, .95, .05)
    pipe(p, 'Steel:steel', [(-3, -.9, 3.8), (-3, -.9, 7.4), (-3, -5.1, 7.4)], .3, 14, 1.1, 6), collar(p, 'Steel:dark', (-3, -.9, 3.95), 'z', .3, .24, .18, 14, 6), collar(p, 'Steel:dark', (-3, -4.95, 7.4), 'y', .3, .2, .4, 16, 6)
    with p.at(-3, -.9, 5.0):
        p.lathe('Steel:rust', [(.3, -.3), (.62, -.1), (.62, 1.3), (.3, 1.5)], 18)
    bb(p, 'Steel:red', -1.9, .2, 3.85, .2, 1.4, 4.6, .2)
    with p.at(-.9, .8, 4.58):
        p.lathe('Steel:dark', [(.18, 0), (.18, .14), (.001, .15)], 10)
    for k, (m2, d) in enumerate((('Steel:dark', 0), ('Steel:red', .35))):         # cables to the wall
        p.tube(m2, [(3.9, -.6 - d, 1.5), (4.5, -1.2 - d, .5), (5.0, -2.2 - d, .2), (5.3 + d, -3.5, .2), (5.3 + d, -4.3, .25), (5.3 + d, -4.44, .8), (5.3 + d, -4.44, 2.75)], .13, 8, False)
    bb(p, 'Steel:zinc', 4.7, -5.0, 2.6, 6.3, -4.3, 4.45, .08), bb(p, 'Steel:dark', 5.3, -4.3, 3.2, 5.7, -3.95, 3.9, .06)
    return p


def drums():
    """three oil drums"""
    p = Piece('HubDrums')
    for i, (x, y, m) in enumerate(((-1.3, 0, 'Steel:teal'), (1.35, .3, 'Steel:rust'), (.1, 2.35, 'Steel:teal'))):
        with p.at(x, y, 0, 40 * i):
            p.lathe(m, [(1.14, 0), (1.18, .06), (1.18, .14), (1.12, .2), (1.12, 1.05), (1.19, 1.14), (1.12, 1.23), (1.12, 2.15), (1.19, 2.24), (1.12, 2.33), (1.12, 3.2), (1.18, 3.26), (1.18, 3.36), (1.1, 3.38), (1.08, 3.28), (.001, 3.28)], 26)
            for a, r in ((.6, .2), (3.4, .12)):
                with p.at(.78 * math.cos(a), .78 * math.sin(a), 3.28):
                    p.lathe('Steel:steel', [(r, 0), (r, .09), (r * .6, .11), (.001, .11)], 12)
            p.solid(-1.15, -1.15, 0, 1.15, 1.15, 3.4)
    return p


def pallets():
    """a stack of four pallets, slightly askew"""
    p = Piece('HubPallets')
    for k in range(4):
        with p.at((-.06, .1, -.02, .12)[k], (.05, -.08, .06, 0)[k], k * .66, (1, -3, 2, -5)[k]):
            for y in (-1.95, 0, 1.95):
                bb(p, 'Oak:old', -2.4, y - .22, 0, 2.4, y + .22, .1, .03, turn=True)
                for x in (-2.1, 0, 2.1):
                    bb(p, 'Oak:old', x - .3, y - .22, .1, x + .3, y + .22, .44, .03, 'zZ')
            for x in (-2.1, 0, 2.1):
                bb(p, 'Oak:old', x - .28, -2.2, .44, x + .28, 2.2, .53, .03)
            for i in range(7):
                if (i, k) not in ((3, 3), (5, 1)):
                    bb(p, 'Oak:old', -2.4, -2.2 + i * .66, .53, 2.4, -1.76 + i * .66, .64, .03, turn=True)
    p.solid(-2.4, -2.2, 0, 2.4, 2.2, 2.64)
    return p


def board():
    """notice board; its back stands on the wall plates 1.5 studs behind it"""
    p, rng = Piece('HubBoard'), np.random.default_rng(5)
    bb(p, 'Oak', -6.2, -.14, 3, 6.2, .14, 9.4, .04), bb(p, 'Fabric:ochre', -5.85, -.2, 3.35, 5.85, -.1, 9.05, .02, 'Y')
    for q in ((-6.35, 2.85, 6.35, 3.3), (-6.35, 9.1, 6.35, 9.55), (-6.35, 3.3, -5.9, 9.1), (5.9, 3.3, 6.35, 9.1)):
        bb(p, W, q[0], -.32, q[1], q[2], .2, q[3], .07, turn=q[3] - q[1] < 1)
    for x in (-5, 5):
        for z in (3.6, 8.6):
            bb(p, 'Steel:dark', x - .2, .1, z - .2, x + .2, 1.9, z + .2, .04)
    for i in range(16):
        with p.at(-5 + (i % 6) * 2 + U(rng, -.2, .2), -.21, 4.1 + (i // 6) * 1.75 + U(rng, -.15, .15), 0, roll=U(rng, -7, 7)):
            w, h = U(rng, .55, .85), U(rng, .6, .8)
            bb(p, ('Paper:lemon', 'Fabric:cream', 'Paper:mint', 'Fabric:white')[i % 4], -w, -.025, -h, w, .02, h, .008, 'Y')
            for k in range(4):
                p.poly('Steel:dark', [(-w * .7, -.03, h * (.45 - .32 * k)), (w * (.7 - .3 * (k == 3)), -.03, h * (.45 - .32 * k)), (w * (.7 - .3 * (k == 3)), -.03, h * (.45 - .32 * k) + .06), (-w * .7, -.03, h * (.45 - .32 * k) + .06)], (0, -1, 0))
            with p.at(0, -.02, h * .86, 0, tilt=90):
                p.lathe('Steel:red', [(.08, 0), (.09, .05), (.05, .09), (.001, .1)], 8)
    bb(p, W, -4.7, -.25, 9.85, 4.7, .2, 11.75, .08, turn=True), bb(p, 'Steel:dark', -4.5, -.3, 10.0, 4.5, -.2, 11.6, .03, 'Y')
    for x in (-3.6, 3.6):
        bb(p, 'Steel:dark', x - .12, .05, 9.3, x + .12, .25, 11.5, .03)
    with p.at(0, -.315, 10.35):
        text(p, 'Steel:yellow', 'NOTICES', 1.05, 7.6, res=6)
    return p


def medic_sign():
    """as before, now on two brackets that reach the wall 1.6 studs behind it"""
    p = Piece('HubSignMedic')
    bb(p, 'Steel:white', -5, 0, 0, 5, .3, 2.5, .08)
    for q in ((-5.15, -.15, 5.15, .1), (-5.15, 2.4, 5.15, 2.65), (-5.15, .1, -4.9, 2.4), (4.9, .1, 5.15, 2.4)):
        bb(p, 'Steel:red', q[0], -.1, q[1], q[2], .38, q[3], .05)
    for x in (-3.6, 3.6):
        bb(p, 'Steel:dark', x - .14, .25, .5, x + .14, 1.75, .78, .04), bb(p, 'Steel:dark', x - .14, .25, 1.75, x + .14, 1.75, 2.03, .04)
    with p.at(.9, -.04, .55):
        text(p, 'Steel:red', 'MEDIC', 1.45, 6.6, res=6)
    p.box('Steel:red', -4.2, -.05, .95, -2.8, 0, 1.45, 'Y'), p.box('Steel:red', -3.75, -.05, .5, -3.25, 0, 1.9, 'Y')
    return p


def odds(name='HubOdds'):
    """board beside the relief crate; the game writes on it"""
    p = Piece(name)
    bb(p, 'Steel:dark', -4.2, 0, 1.2, 4.2, .25, 6.2, .03)
    for q in ((-4.45, .95, 4.45, 1.25), (-4.45, 6.15, 4.45, 6.45), (-4.45, 1.25, -4.15, 6.15), (4.15, 1.25, 4.45, 6.15)):
        bb(p, 'Steel:yellow', q[0], -.1, q[1], q[2], .35, q[3], .06)
    for x in (-3.2, 3.2):
        bb(p, 'Steel:steel', x - .16, .25, .1, x + .16, .55, 6.3, .05), bb(p, 'Steel:steel', x - .5, -.9, 0, x + .5, 1.6, .14, .05, 'z'), bar(p, 'Steel:steel', (x, .45, 2.2), (x, 1.5, .1), .16, .16, (1, 0, 0))
        p.solid(x - .3, 0, 0, x + .3, .6, 6.2)
    return p



def invite():
    """sister of the odds board on the other side of the crate: squads find each other here"""
    p = odds('HubInvite')
    bb(p, 'Steel:green', -3.3, -.06, 6.4, 3.3, .24, 7.8, .07)
    with p.at(0, -.07, 6.7):
        text(p, 'Steel:white', 'SQUAD BOARD', .75, 5.8, res=6)
    for s in (-1, 1):
        with p.at(s * 3.85, .12, 6.43):
            p.lathe('Steel:dark', [(.32, 0), (.32, .18), (.22, .24)], 12), p.lathe('Glow', [(.19, .2), (.21, .5), (.1, .68), (.001, .7)], 10)
            for t in range(4):
                a = TAU * t / 4 + .4
                p.tube('Steel:steel', [(.28 * math.cos(a), .28 * math.sin(a), .15), (.28 * math.cos(a), .28 * math.sin(a), .55), (0, 0, .82)], .025, 4, False)
    return p


ALL = (floor, back, lambda: bay(0), lambda: bay(1), lambda: end(-1), lambda: end(1), lambda: roof(0), lambda: roof(1), patch, *[(lambda i: lambda: column(i))(i) for i in range(1, 7)], radiator, hose, extinguisher,
       gate_truck, gate_metro, gate_sewer, gate_heli, crane, lambda: lamp(15), lambda: lamp(17), lambda: lamp(17, -8, 'b'), sofa, table, chair, radio, fire, bench, barrier, generator, drums, pallets, board, medic_sign, odds, invite)
