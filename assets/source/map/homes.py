"""Walk-in apartment sections. One section = 56 wide (x), 44 deep (y), storeys of 12, a stairwell in the middle of the front (y = -22),
two flats per landing. Floor of the first storey is 5 above the street. Styles: 'panel' (precast) and 'brick' (1950s house with stone trim)."""
import math
import numpy as np
from mb import Piece
from facade import cornice, door, foot, gable, iron, outside, pane, passage, roof, slab, window

W, D, H, BASE = 28., 22., 12., 5.


# ---------- flats ----------
def flat(p, side, v, rng, first, bay):
    """left flat of a storey, mirrored for the right one. Rooms: kitchen, small room, bath, hall, living room, bedroom"""
    pa, pb = v['paper'] if side < 0 else v['paper'][::-1]
    P, Q, T, S = 'Paper:' + pa, 'Paper:' + pb, 'Tiles:' + v['tile'], 'Stucco:' + v['stair']
    K = 'Stucco:' + v['kitchen']
    with p.at(mx=side > 0):
        w = p.wall
        w('x', -2, .6, -7, 0, 0, 11, [(-5.6, -1.4, 0, 8)], S, P, 'Wood:white')
        w('x', -2, .6, -16, -7, 0, 11, [(-13.6, -9.4, 0, 8)], T, P, 'Wood:white')
        w('y', -7, .8, -22, -10, 0, 11, (), Q, S)
        w('y', -7, .8, -10, -2, 0, 11, (), T, S)
        w('x', -10, .6, -16, -7, 0, 11, (), Q, T)
        w('y', -16, .6, -22, -10, 0, 11, [(-18.4, -14, 0, 8)], K, Q, 'Wood:white')
        w('y', -16, .6, -10, -2, 0, 11, (), K, T)
        w('y', -16, .6, -2, 4, 0, 11, [(-1.2, 3.1, 0, 8)], K, P, 'Wood:white')
        w('y', -16, .6, 4, 6, 0, 11, (), Q, P)
        w('y', -16, .6, 6, 22, 0, 11, [(10, 14.4, 0, 8)], Q, P, 'Wood:white')
        w('x', 4, .6, -28, -16, 0, 11, (), K, Q)
        w('x', 6, .6, -16, 0, 0, 11, [(-10.4, -5, 0, 8.4)], P, P, 'Wood:white')
        # tiled splash back in the kitchen
        p.box(T, -27.45, -19, 3, -27.3, 3.5, 7, 'xyY')
        # floors
        for m, a, b, c, d in (('Tiles:' + v['lino'], -27.5, -21.5, -16, 4), ('Parquet', -16, -21.5, -7, -10), ('Tiles:grey', -16, -10, -7, -2), ('Parquet', -16, -2, 0, 6), ('Parquet', -16, 6, 0, 21.5), ('Parquet', -27.5, 4, -16, 21.5)):
            p.rect(m, a, b, c, d, .02 if m != 'Parquet' else .03)
        # doors
        with p.at(-5.6, -2, 0):
            door(p, 4.2, 8, 'Rust:brown' if v['doors'][0] else 'Wood:brown', v['swing'][0], real=True)
        with p.at(-13.6, -2, 0):
            door(p, 4.2, 8, 'Wood:white', -v['swing'][1])
        with p.at(-16, 14.4, 0, -90):
            door(p, 4.4, 8, 'Wood:white', None if side < 0 else v['swing'][2])
        with p.at(-16, -14, 0, -90):
            door(p, 4.4, 8, 'Wood:white', v['swing'][3])
        # skirting and pipes
        p.box('Wood:white', -15.7, 21.2, 0, -.4, 21.45, .5, 'zY')
        p.tube('Rust:white', [(-27, -21, 0), (-27, -21, 11)], .22, 5, False)
        # radiators below the windows
        for x, y, s in ((-22, -20.9, 1), (-10, 20.9, -1), (-22, 20.9, -1)):
            if rng.random() < .75 and not (bay and y < 0):
                for i in range(6):
                    p.box('Rust:white', x - 2.1 + i * .7, y - .25, .7, x - 1.6 + i * .7, y + .25, 3, 'z')


def stairs(p, v, up=True, to=-2.):
    """from the landing at 0 (y -7) over the half landing at 6 (y -17) to 12"""
    S = 'Stucco:' + v['stair']
    p.rect('Concrete', -6.6, -7, 6.6, to, .03)               # as far as the floors of the flats, also in the doorways
    if not up:
        return
    for x0, x1, y0, dy, z0 in ((.3, 6.6, -7, -1, 0), (-6.6, -.3, -17, 1, 6)):
        for i in range(10):
            a, b, z = y0 + dy * i, y0 + dy * (i + 1), z0 + .6 * (i + 1)
            p.poly('Concrete', [(x0, a, z - .6), (x1, a, z - .6), (x1, a, z), (x0, a, z)], (0, -dy, 0))
            p.rect('Concrete', x0, min(a, b), x1, max(a, b), z)
        e = y0 + dy * 10
        p.poly('Stucco:white', [(x0, y0, z0 - 1.1), (x1, y0, z0 - 1.1), (x1, e, z0 + 4.9), (x0, e, z0 + 4.9)], (0, dy * .5, -1))
        for y, z, q in ((y0, z0 - 1.1, -dy), (e, z0 + 4.9, dy)):      # both ends of the flight, seen under the landings
            p.poly('Stucco:white', [(x0, y, z), (x1, y, z), (x1, y, z + 1.1), (x0, y, z + 1.1)], (0, q, 0))
        for x, n in ((x0, -1), (x1, 1)):
            if abs(x) < 1:
                for i in range(10):                          # ends of the steps
                    a, z = y0 + dy * i, z0 + .6 * i
                    p.poly('Concrete', [(x, a, z), (x, a, z + .6), (x, a + dy, z + .6)], (n, 0, 0))
                p.poly('Concrete', [(x, y0, z0 - 1.1), (x, y0, z0), (x, e, z0 + 6), (x, e, z0 + 4.9)], (n, 0, 0))
        p.ramp(x0 - .3, min(y0, e), z0, x1, max(y0, e), z0 + 6, '-y' if dy < 0 else '+y')
        # rail beside the well
        x = .55 * (1 if x0 > 0 else -1)
        for i in range(0, 11, 2):
            p.tube('Rust:steel', [(x, y0 + dy * i, z0 + .6 * i), (x, y0 + dy * i, z0 + .6 * i + 3)], .09, 4, False)
        p.tube('Rust:steel', [(x, y0, z0 + 1.6), (x, e, z0 + 7.6)], .07, 4, False)
        p.tube('Wood:wine', [(x, y0, z0 + 3.1), (x, e, z0 + 9.1)], .18, 5)
    p.box('Concrete', -6.6, -21.4, 5.2, 6.6, -17, 6, 'xXy', True)


def variant(n, style):
    rng = np.random.default_rng(100 + n)
    c = lambda *a: str(rng.choice(a))
    return dict(n=n, skin='pale' if style == 'panel' else 'white', stair=('blue', 'green', 'teal', 'ochre')[n % 4], paper=((c('rose', 'sand'), c('mint', 'sky')), (c('lemon', 'cream'), c('rose', 'ochre')))[n % 2],
                tile=c('sky', 'mint', 'white'), lino=c('ochre', 'rose', 'mint'), kitchen=c('mint', 'cream', 'sky'), doors=(n % 2, 0), swing=[float(v) for v in rng.uniform(55, 115, 4)],
                balcony=[(('open', 'glazed'), ('plants', 'laundry'), ('glazed', 'open'), ('fallen', 'plants'))[n % 4], ('none', 'none')][0 if n else 1])


def storey(name, style, n, first=False):
    """one storey of a section as a piece; first = ground floor with lobby and entrance"""
    p, v, rng = Piece(name), variant(n, style), np.random.default_rng(7 + n * 13 + first)
    slab(p, None if first else 'Stucco:' + v['stair'])
    for s in (-1, 1):
        flat(p, s, v, rng, first, style == 'brick' and not first)
        q = 'Paper:' + v['paper'][0 if s < 0 else 1]
        k = 'Stucco:' + v['kitchen']
        b = 'Paper:' + v['paper'][1 if s < 0 else 0]
        for u0, u1, m in ((-21.5, 4, k), (4, 21.5, b)):      # inside face of the section wall
            p.wall('y', s * 27.75, .5, u0, u1, 0, 11, (), '-' if s < 0 else m, m if s < 0 else '-')
    left, right = 'Paper:' + v['paper'][0], 'Paper:' + v['paper'][1]
    p.wall('y', 0, .8, -2, 6, 0, 11, (), left, right)
    p.wall('y', 0, .8, 6, 22, 0, 11, [(12, 16.5, 0, 7.4)] if v['n'] % 4 == 2 else (), left, right, 'Brick')
    if v['n'] % 4 == 2:
        for s in (-1, 1):
            p.decal(6, (s * .4, 14.2, 5.5), (0, -s * 5.2, 0), (0, 0, 5.2))
    stairs(p, v)
    outside(p, style, v, rng, 0, first)
    if first:
        foot(p, style, v, rng)
    # stains and scraps inside
    for _ in range(4):
        x, y = rng.uniform(-26, -2) * rng.choice([-1, 1]), rng.uniform(8, 20)
        p.decal(int(rng.choice([14, 4, 9])), (x, y, .04), (2.6, 0, 0), (0, 2.6, 0))
    return p
