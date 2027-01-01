"""Outdoor places between the buildings: cemetery, garden plots, scrapyard, container yard, orchard, crash site, army camp, ball court.
Every one is a small piece of cover with something to find, so the way round the middle is never an empty meadow. f(site, x, y, rot) puts it into a block; nothing here is a house."""
import math
import numpy as np
from mb import Piece
import props
import mil
import works
from props import prop

TAU = 2 * math.pi


# ---------- pieces ----------
@prop
def Hedge(p, rng):
    """overgrown hedge, 12 long, 6 high: hides a player, stops no bullet in the eye of the shooter"""
    n = 7
    for i in range(n):
        x = -6 + 12 * (i + .5) / n
        r, h = 1.5 + .4 * float(rng.uniform(0, 1)), 5.2 + float(rng.uniform(0, 1.2))
        with p.at(x, float(rng.uniform(-.2, .2)), 0, float(rng.uniform(0, 60))):
            p.lathe('Ground', [(r * .8, 0), (r * 1.05, h * .3), (r, h * .75), (r * .6, h), (0, h * 1.04)], 7)
    p.solid(-6, -1.2, 0, 6, 1.2, 5.6)


@prop
def IronFence(p, rng):
    """churchyard fence on a low wall, 12 long, 6 high"""
    p.box('Stone', -6, -.45, 0, 6, .45, 1.6, 'z'), p.box('Stone', 5.4, -.7, 0, 6.6, .7, 6.4, 'z'), p.box('Stone', 5.2, -.9, 6.4, 6.8, .9, 6.9, '')
    for i in range(12):
        x = -5.6 + i * 11 / 12
        if rng.random() > .1:
            p.tube('Rust:dark', [(x, 0, 1.6), (x, 0, 5.9)], .09, 4, False)
    for z in (2.2, 5.2):
        p.tube('Rust:dark', [(-5.8, 0, z), (5.4, 0, z)], .1, 4, False)
    p.solid(-6, -.45, 0, 6.6, .45, 6)


@prop
def PlankFence(p, rng):
    """garden fence of old boards, 12 long, 6 high, some boards missing"""
    for i in range(14):
        x = -6 + i * 12 / 14
        if rng.random() > .12:
            h = 5.6 + float(rng.uniform(-.4, .5))
            p.box('Wood:old', x + .05, -.12, .1, x + .8, .1, h, 'z')
    for z in (1.4, 4.4):
        p.box('Wood:bark', -6, .1, z, 6, .35, z + .4)
    p.box('Wood:bark', -6.2, .1, 0, -5.8, .5, 5.8, 'z'), p.solid(-6, -.15, 0, 6, .4, 5.6)


@prop
def SheetFence(p, rng):
    """scrapyard fence of corrugated sheets, 12 long, 9 high"""
    for i in range(4):
        x, h = -6 + i * 3, 8.4 + float(rng.uniform(-.5, 1))
        with p.at(x, 0, 0, 0, roll=float(rng.uniform(-2, 2))):
            p.box(('Rust:rust', 'Rust:teal', 'Rust:rust', 'Rust:zinc')[int(rng.integers(4))], 0, -.12, 0, 3.05, .08, h, 'z')
    for x in (-6, 0, 5.7):
        p.box('Wood:bark', x, .1, 0, x + .4, .6, 8.6, 'z')
    p.solid(-6, -.15, 0, 6, .5, 8.6)


def grave(k):
    def make(p, rng):
        p.box('Stone', -1.6, -5.6, 0, 1.6, .4, .5, 'z'), p.rect('Ground', -1.3, -5.3, 1.3, -.6, .52)
        if k == 0:
            p.box('Stone', -1.4, -.4, .5, 1.4, .2, 3.6, 'z'), p.poly('Stone', [(-1.4, -.4, 3.6), (1.4, -.4, 3.6), (0, -.4, 4.6)], (0, -1, 0)), p.poly('Stone', [(-1.4, .2, 3.6), (1.4, .2, 3.6), (0, .2, 4.6)], (0, 1, 0))
            for q in (-1, 1):
                p.poly('Stone', [(q * 1.4, -.4, 3.6), (q * 1.4, .2, 3.6), (0, .2, 4.6), (0, -.4, 4.6)], (q, 0, 1))
        elif k == 1:
            p.box('Stone', -.35, -.3, .5, .35, .3, 5.6, 'z'), p.box('Stone', -1.5, -.3, 3.6, 1.5, .3, 4.3), p.box('Stone', -.9, -.6, .5, .9, .5, 1.4, 'z')
        else:
            p.box('Stone', -1, -1, .5, 1, .8, 1.6, 'z')
            with p.at(0, -.1, 1.6):
                p.lathe('Stone', [(.75, 0), (.55, .5), (.5, 4), (.7, 4.3), (0, 5.4)], 6)
        p.solid(-1.4, -.5, 0, 1.4, .4, 4.2), p.solid(-1.6, -5.6, 0, 1.6, .4, .5)
    make.__name__ = 'Grave%d' % k
    return make


for _k in range(3):
    prop(grave(_k))


@prop
def Crypt(p, rng):
    """family tomb 14 x 16, open door, steps down half a storey to nowhere: one room, one way in"""
    p.wall('x', -7.4, 1.2, -7, 7, 0, 11, [(-2.2, 2.2, 0, 8, 1.4)], 'Stone', 'Concrete', 'Stone'), p.wall('x', 7.4, 1.2, -7, 7, 0, 11, (), 'Concrete', 'Stone')
    for q in (-1, 1):
        p.wall('y', q * 6.4, 1.2, -6.8, 6.8, 0, 11, (), *(('Stone', 'Concrete') if q < 0 else ('Concrete', 'Stone')))
        p.poly('Rust:teal', [(q * 7.8, -8.8, 10.8), (q * 7.8, 8.8, 10.8), (0, 8.8, 15), (0, -8.8, 15)], (q, 0, 1.8)), p.poly('Concrete', [(q * 7.8, -8.8, 10.8), (q * 7.8, 8.8, 10.8), (0, 8.8, 15), (0, -8.8, 15)], (-q, 0, -1.8))
        p.poly('Stone', [(-7, q * 8, 11), (7, q * 8, 11), (0, q * 8, 14.8)], (0, q, 0))
        with p.at(q * 4.6, -9.6):
            p.box('Stone', -1.2, -1.2, 0, 1.2, 1.2, 1, 'z'), p.lathe('Stone', [(.85, 1), (.7, 1.6), (.62, 9.6), (1, 10.6)], 10), p.solid(-.9, -.9, 0, .9, .9, 10.6)
    p.box('Stone', -7.4, -11, 10.6, 7.4, -7.6, 11.6), p.solid(-7, -8, 11, 7, 8, 12), p.rect('Tiles:grey', -6, -7, 6, 7, .06), p.solid(-7, -8, -1, 7, 8, .05)
    for q in (-1, 1):
        p.box('Stone', q * 4 - 1.4, -2, 0, q * 4 + 1.4, 6, 2.6, 'z', True), p.box('Concrete', q * 4 - 1.7, -2.3, 2.6, q * 4 + 1.7, 6.3, 3, '')


@prop
def GardenBed(p, rng):
    """raised bed, 5 x 12"""
    p.box('Wood:old', -2.5, -6, 0, 2.5, 6, 1.1, 'zZ'), p.rect('Ground', -2.4, -5.9, 2.4, 5.9, 1.), p.solid(-2.5, -6, 0, 2.5, 6, 1.1)
    for i in range(6):
        for q in (-1.1, 1.1):
            if rng.random() > .25:
                with p.at(q, -5 + 2 * i, 1, float(rng.uniform(0, 90))):
                    p.lathe('Ground', [(.7, 0), (.9, .5), (0, 1.1)], 6)


@prop
def GardenShed(p, rng):
    """little hut 10 x 9, door open at -y"""
    p.wall('x', -4.3, .4, -5, 5, 0, 8.4, [(-3.6, .2, 0, 7.4), (1.6, 3.8, 3.4, 6)], 'Stucco:green', 'Wood:old', 'Wood:brown'), p.wall('x', 4.3, .4, -5, 5, 0, 8.4, (), 'Wood:old', 'Stucco:green')
    for q in (-1, 1):
        p.wall('y', q * 4.8, .4, -4.1, 4.1, 0, 8.4, (), *(('Stucco:green', 'Wood:old') if q < 0 else ('Wood:old', 'Stucco:green')))
    p.poly('Felt', [(-5.8, -5.6, 9.4), (5.8, -5.6, 9.4), (5.8, 5.4, 8), (-5.8, 5.4, 8)], (0, -.13, 1)), p.poly('Wood:old', [(-5.8, -5.6, 9.2), (5.8, -5.6, 9.2), (5.8, 5.4, 7.8), (-5.8, 5.4, 7.8)], (0, .13, -1))
    p.box('Stucco:green', -5, -4.5, 8.4, 5, -4.1, 9.2), p.solid(-5.8, -5.6, 8.4, 5.8, 5.4, 9.2), p.rect('Wood:old', -4.7, -4.2, 4.7, 4.2, .08), p.solid(-4.8, -4.4, -1, 4.8, 4.4, .06)
    p.box('Wood:old', 1, 2.8, 2.6, 4.6, 4.1, 2.9, '', True)


@prop
def Greenhouse(p, rng):
    """glass house 12 x 24, open at both ends, half of the panes gone"""
    from homes import pane
    for q in (-1, 1):
        p.box('Brick:white', q * 5.7 - .3, -12, 0, q * 5.7 + .3, 12, 2, 'z', True), p.solid(q * 5.7 - .15, -12, 2, q * 5.7 + .15, 12, 7.6)
        for i in range(9):
            y = -12 + 3 * i
            p.tube('Rust:white', [(q * 5.7, y, 2), (q * 5.7, y, 7.6), (0, y, 11)], .13, 4, False)
        for z in (2, 7.6):
            p.tube('Rust:white', [(q * 5.7, -12, z), (q * 5.7, 12, z)], .13, 4, False)
        for i in range(8):
            if rng.random() > .3:
                with p.at(q * 5.7, 0, 0, 90):
                    pane(p, -12 + 3 * i + .1, 2.1, -9 + 3 * i - .1, 7.5, 0, 'whole' if rng.random() > .4 else 'shards', rng)
        p.box('Wood:old', q * 3.9 - 1.3, -10.6, 2.4, q * 3.9 + 1.3, 10.6, 2.7, '', True)
        for i in range(6):
            with p.at(q * 3.9, -9 + 3.5 * i, 2.7):
                p.lathe('Tiles:sand', [(.4, 0), (.6, 1), (.5, 1), (0, .8)], 8)
    p.tube('Rust:white', [(0, -12, 11), (0, 12, 11)], .15, 4, False)


@prop
def CarStack(p, rng):
    """three pressed cars on top of each other, 9 x 16"""
    z = 0
    for i in range(3):
        c, h = ('Rust:rust', 'Rust:teal', 'Rust:wine')[i], 2.7 - .2 * i
        with p.at(float(rng.uniform(-.4, .4)), float(rng.uniform(-.6, .6)), z, float(rng.uniform(-7, 7))):
            p.box(c, -3.7, -8, .5, 3.7, 8, 1.8), p.box(c, -3, -3.6, 1.8, 3, 4.2, h, 'z'), p.box('Rust:dark', -3.75, -7, .1, 3.75, -5, .9), p.box('Rust:dark', -3.75, 5, .1, 3.75, 7, .9)
        z += h
    p.solid(-4, -8.2, 0, 4, 8.2, z)


@prop
def TirePile(p, rng):
    for i in range(16):
        a, r = float(rng.uniform(0, TAU)), 3.2 * float(rng.random()) ** .5
        with p.at(r * math.cos(a), r * math.sin(a), max(0, 2.4 - r) * float(rng.uniform(.2, 1)), 0, tilt=float(rng.uniform(-25, 25))):
            p.lathe('Rust:dark', [(.8, .1), (1.5, 0), (1.7, .4), (1.5, .8), (.8, .7), (.8, .1)], 9)
    p.solid(-3, -3, 0, 3, 3, 1.8)


def container(c):
    def make(p, rng):
        p.box(c, -4, -10, .3, 4, 10, 9, 'z', False), p.box('Rust:dark', -4.05, -10.05, 0, 4.05, 10.05, .4, 'z')
        for q in (-1, 1):
            for i in range(9):
                p.box(c, min(q * 4, q * 4.15), -9.4 + i * 2.15, .8, max(q * 4, q * 4.15), -8.4 + i * 2.15, 8.6)
        for x in (-2.4, -1, 1, 2.4):
            p.tube('Rust:steel', [(x, -10.15, .8), (x, -10.15, 8.6)], .1, 4, False)
        p.solid(-4, -10, 0, 4, 10, 9)
    make.__name__ = 'Container' + c.split(':')[1].title()
    return make


for _c in ('Rust:rust', 'Rust:teal', 'Rust:zinc'):
    prop(container(_c))


@prop
def PlankRamp(p, rng):
    """boards up to the roof of a container, 9 high, foot at y = 0"""
    p.poly('Wood:old', [(-1.8, 0, 0), (1.8, 0, 0), (1.8, 11, 9), (-1.8, 11, 9)], (0, -9, 11)), p.poly('Wood:old', [(-1.8, 0, -.4), (1.8, 0, -.4), (1.8, 11, 8.6), (-1.8, 11, 8.6)], (0, 9, -11))
    for q in (-1, 1):
        p.poly('Wood:old', [(q * 1.8, 0, 0), (q * 1.8, 11, 9), (q * 1.8, 11, 8.6), (q * 1.8, 0, -.4)], (q, 0, 0)), p.tube('Wood:bark', [(q * 1.6, 10.6, 0), (q * 1.6, 10.6, 8.6)], .3, 5)
    for i in range(10):
        p.box('Wood:bark', -1.8, 1 + i, .82 + i * .818, 1.8, 1.2 + i, 1.1 + i * .818)
    p.ramp(-1.8, 0, 0, 1.8, 11, 9, '+y')


@prop
def HayBale(p, rng):
    with p.at(0, 0, 2.3, 0, tilt=90):
        p.lathe('Ground', [(0, -2.4), (2.3, -2.4), (2.3, 2.4), (0, 2.4)], 14)
    p.solid(-2.1, -2.4, 0, 2.1, 2.4, 4.4)


@prop
def LogPile(p, rng):
    """logs 14 long, 5 high"""
    for r, n in enumerate((4, 3, 2)):
        for i in range(n):
            y, z = (i - (n - 1) / 2) * 2, .95 + r * 1.7
            p.tube('Wood:bark', [(-7 + float(rng.uniform(-.5, .5)), y, z), (7, y, z)], .97, 9)
    p.solid(-7, -3.6, 0, 7, 3.6, 1.9), p.solid(-7, -2, 1.9, 7, 2, 5.2)


@prop
def FieldWall(p, rng):
    """low dry stone wall, 12 long, 3.4 high: crouch behind it, vault over"""
    for i in range(10):
        x = -6 + 1.2 * i
        h = 3.1 + float(rng.uniform(-.3, .4))
        p.box('Stone', x, -.8, 0, x + 1.2, .8, h, 'z')
    p.solid(-6, -.8, 0, 6, .8, 3.2)


@prop
def Well(p, rng):
    p.lathe('Stone', [(3, 0), (3, 3), (2.2, 3), (2.2, .2), (0, .2)], 14, False), p.solid(-2.8, -2.8, 0, 2.8, 2.8, 3)
    for q in (-1, 1):
        p.box('Wood:bark', q * 2.8 - .3, -.3, 0, q * 2.8 + .3, .3, 8, 'z')
        p.poly('Wood:old', [(-4, q * 3, 7.4), (4, q * 3, 7.4), (4, 0, 9.6), (-4, 0, 9.6)], (0, q, 1.3)), p.poly('Wood:old', [(-4, q * 3, 7.3), (4, q * 3, 7.3), (4, 0, 9.5), (-4, 0, 9.5)], (0, -q, -1.3))
    p.tube('Wood:bark', [(-3, 0, 6), (3, 0, 6)], .4, 8)


@prop
def QuarterPipe(p, rng):
    """skate ramp 12 wide, 5.4 high: the curve faces -y, a deck to stand on behind it"""
    P = [(-4 + 7 * math.sin(a), 5.4 - 5.4 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 7)]
    for (a, c), (d, e) in zip(P, P[1:]):
        p.poly('Wood:old', [(-6, a, c), (6, a, c), (6, d, e), (-6, d, e)], (0, c - e, d - a))
        for q in (-1, 1):
            p.poly('Panel:blue', [(q * 6, a, 0), (q * 6, d, 0), (q * 6, d, e), (q * 6, a, c)], (q, 0, 0))
    p.box('Wood:old', -6, 3, 0, 6, 7, 5.4, 'z', True), p.tube('Rust:zinc', [(-6, 3, 5.4), (6, 3, 5.4)], .16, 6)
    p.ramp(-6, -3.4, 0, 6, 3, 5.4, '+y')


@prop
def FunBox(p, rng):
    """low table with a slope on two sides and a rail over it"""
    p.box('Panel:red', -4, -3, 0, 4, 3, 2.6, 'z', True)
    for q in (-1, 1):
        p.poly('Wood:old', [(-4, q * 9, 0), (4, q * 9, 0), (4, q * 3, 2.6), (-4, q * 3, 2.6)], (0, q * 2.6, 6))
        for x in (-4, 4):
            p.poly('Panel:red', [(x, q * 9, 0), (x, q * 3, 0), (x, q * 3, 2.6)], (x, 0, 0))
    p.ramp(-4, -9, 0, 4, -3, 2.6, '+y'), p.ramp(-4, 3, 0, 4, 9, 2.6, '-y')
    p.tube('Rust:zinc', [(3.4, -3, 2.6), (3.4, -3, 4.4), (3.4, 3, 4.4), (3.4, 3, 2.6)], .14, 5)


# ---------- places ----------
class Yard:
    """local frame of one place; ring() closes it with a fence and leaves gaps as gates"""
    def __init__(s, site, x, y, rot, w, d, group='Yard'):
        a = math.radians(rot)
        s.site, s.r, s.g, s.w, s.d = site, rot, group, w, d
        s.T = lambda u, v: (x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v)
        s.at = x, y
        for i in range(max(1, round(w / 26))):
            for j in range(max(1, round(d / 26))):
                k, l = max(1, round(w / 26)), max(1, round(d / 26))
                site.solid.append((*s.T(-w / 2 + (i + .5) * w / k, -d / 2 + (j + .5) * d / l), 15))

    def put(s, n, u, v, r=0., z=0.):
        s.site.put(n, *s.T(u, v), z, s.r + r, 'Containers' if n in props.CONTAINER else s.g)

    box = put

    def ring(s, kind, gates=()):
        """gates: (side s n w e, position along the side) leaves out the panel there"""
        for side, L, D, r in (('s', s.w, -s.d / 2, 0), ('n', s.w, s.d / 2, 180), ('w', s.d, -s.w / 2, -90), ('e', s.d, s.w / 2, 90)):
            n = round(L / 12)
            for i in range(n):
                q = (i - (n - 1) / 2) * 12
                if any(g == side and abs(q - p) <= 6 for g, p in gates):
                    continue
                s.put(kind, *((q, D) if side in 'sn' else (D, q)), r)


def cemetery(site, x, y, rot=0, w=96, d=72):
    Y, r = Yard(site, x, y, rot, w, d), site.rng
    Y.ring('IronFence', (('s', 6), ('n', -30), ('e', 6)))
    for j in range(3):
        for i in range(9):
            u = -w / 2 + 9 + i * 9.6
            if abs(u - 6) < 5 or r.random() < .15 or (j == 2 and u > 14):
                continue
            Y.put('Grave%d' % int(r.integers(3)), u, -d / 2 + 14 + j * 20, float(r.uniform(-5, 5)))
    Y.put('Crypt', w / 2 - 18, d / 2 - 16), Y.put('Bench', -10, -4, 90), Y.put('Well', -w / 2 + 12, d / 2 - 9)
    Y.box('Safe', w / 2 - 18, d / 2 - 11.6, 0, .08), Y.box('Corpse', w / 2 - 18, d / 2 - 20, 60, .08), Y.box('Corpse', -20, -26, 90), Y.box('Toolbox', -w / 2 + 20, d / 2 - 6)
    for u, v in ((-w / 2 + 6, -d / 2 + 6), (w / 2 - 6, -d / 2 + 6), (-6, 24)):
        Y.put('Fir', u, v, 40 * u)


def gardens(site, x, y, rot=0, plots=3):
    w, d = 36 * plots, 60
    Y, r = Yard(site, x, y, rot, w, d), site.rng
    Y.ring('PlankFence', [('s', -w / 2 + 18 + 36 * i) for i in range(plots)] + [('n', -w / 2 + 18), ('w', 0), ('e', 12)])
    for i in range(plots):
        u = -w / 2 + 18 + 36 * i
        if i:
            for v in (-24, 0, 24):
                if (v != 0) or i % 2 == 0:
                    Y.put('Hedge', u - 18, v, 90)
        if i % 3 == 1:
            Y.put('Greenhouse', u + 6, 6), Y.box('Crate', u + 6, 12, 10), Y.put('GardenBed', u - 9, 8)
        else:
            Y.put('GardenShed', u + 9, 20), Y.box(('Toolbox', 'AmmoBox')[i % 2], u + 11.6, 23.4, 0, .08) if i % 2 else Y.box('Crate', u + 12, 21, 0, .08)
            Y.put('GardenBed', u - 8, 10), Y.put('GardenBed', u, 6 if i else 4)
        Y.put('GardenBed', u + 8, -18, 90)
    Y.put('BarrelRad', -w / 2 + 6, -24), Y.box('Corpse', w / 2 - 12, -8, 120), Y.put('HayBale', w / 2 - 7, -24)


def scrapyard(site, x, y, rot=0, w=96, d=84):
    Y, r = Yard(site, x, y, rot, w, d), site.rng
    Y.ring('SheetFence', (('s', -6), ('n', 30), ('w', 18)))
    for u, v, a in ((-36, -26, 0), (-24, -26, 4), (-36, 30, 0), (-12, 28, 90), (12, -28, 2), (24, -26, -3), (36, 4, 90), (4, 6, 90), (-18, 8, 0)):
        Y.put('CarStack', u, v, a)
    for u, v in ((-38, 4), (14, 26), (38, -30)):
        Y.put('TirePile', u, v)
    Y.put('GuardHouse', 34, 30, 0), Y.put('Carcass', 20, -8, 30), Y.put('Dumpster', -4, -14, 90), Y.put('Drums', 26, 16)
    for t, u, v, a in (('Toolbox', 37, 32, 0), ('Safe', 30.4, 32.6, 90), ('Crate', -28, 6, 20), ('Crate', 12, 14, 0), ('Corpse', 24, -18, 70), ('Toolbox', -4, -34, 0)):
        Y.box(t, u, v, a, .06 if v > 30 else 0)


def containers(site, x, y, rot=0, w=108, d=84):
    """maze of containers: walk between them or go up and jump from roof to roof"""
    Y = Yard(site, x, y, rot, w, d)
    for u, v, a, z, c in ((-42, -20, 0, 0, 'Rust'), (-33, -20, 0, 0, 'Teal'), (-42, 12, 0, 0, 'Zinc'), (-20, 26, 90, 0, 'Rust'), (-14, -24, 90, 0, 'Teal'), (-14, -4, 90, 0, 'Zinc'), (8, 12, 0, 0, 'Teal'), (17, 12, 0, 0, 'Rust'), (12, -24, 0, 0, 'Zinc'), (32, -28, 90, 0, 'Rust'), (38, -2, 0, 0, 'Teal'), (36, 26, 90, 0, 'Zinc'),
                          (-42, -20, 0, 9, 'Zinc'), (17, 12, 0, 9, 'Teal'), (38, -2, 0, 9, 'Rust')):
        Y.put('Container' + c, u, v, a, z)
    Y.put('PlankRamp', 8, -9, 0), Y.put('PlankRamp', -14, 11, 180), Y.put('CargoBox', -6, 30, 60), Y.put('CargoBox', 26, 6, 10), Y.put('Forklift', -26, 6, 40), Y.put('Pallets', 0, -10), Y.put('Pallets', 24, -14, 30), Y.put('Drums', -4, 16), Y.put('Sandbags', 50, -18, 90), Y.put('Sandbags', -28, 40)
    for t, u, v, a, z in (('AmmoBox', 8, 18, 0, 9), ('Crate', -18, -4, 0, 9), ('Crate', 27, 18, 40, 0), ('Corpse', -28, -8, 30, 0), ('Toolbox', 44, 16, 0, 0), ('Crate', -30, 20, 0, 0)):
        Y.box(t, u, v, a, z)


def orchard(site, x, y, rot=0, w=108, d=84):
    """rows of trees with dry stone walls, hay and a hut"""
    Y, r = Yard(site, x, y, rot, w, d), site.rng
    Y.ring('FieldWall', (('s', -30), ('s', 30), ('n', 6), ('w', -6), ('e', 18)))
    for i in range(4):
        for j in range(3):
            if (i, j) != (2, 1):
                Y.put('BirchC', -39 + 26 * i, -26 + 26 * j, float(r.uniform(0, 360)))
    Y.put('GardenShed', 14, 6), Y.box('Crate', 16.6, 7.6, 0, .08), Y.put('HayBale', -26, -12, 20), Y.put('HayBale', -21.6, -13, 8), Y.put('HayBale', 28, 14, 70), Y.put('LogPile', -14, 14, 20), Y.put('LogPile', 38, -14, 90), Y.put('FieldWall', -30, 0, 90), Y.put('FieldWall', 6, -14, 0), Y.put('Well', 42, 26)
    Y.box('Corpse', -26, -6, 0), Y.box('Toolbox', 40, -24, 0), Y.box('AmmoBox', -12, 19, 20)


def crash(site, x, y, rot=0):
    """the helicopter that came down: open ground, best loot, no roof"""
    Y = Yard(site, x, y, rot, 84, 72)
    Y.put('Helicopter', 0, 0, 24), Y.put('Mound', -30, 20, 30), Y.put('Mound', 32, -18, 200)
    for u, v, a in ((-24, -14, 60), (22, 18, 120), (0, -30, 0), (30, 6, 90)):
        Y.put('Sandbags', u, v, a)
    for t, u, v, a in (('AmmoBox', 12, -14, 20), ('AmmoBox', -14, 12, 80), ('Corpse', 16, -10, 0), ('Corpse', -12, -16, 140), ('Crate', -18, 6, 10), ('MedCabinet', 20, 12, 90)):
        Y.box(t, u, v, a)
    for u, v in ((-26, 4), (26, -4)):
        Y.put('Barrier', u, v, 70)


def camp(site, x, y, rot=0):
    """last army post: tents, a watch tower with a view, sandbags all round"""
    Y = Yard(site, x, y, rot, 96, 80, 'Army')
    Y.put('WatchTower', 34, 22, 0), Y.put('Tent', -30, 24), Y.put('Tent', -4, 26), Y.put('Tent', -30, -22, 180), Y.put('Campfire', -8, 0), Y.put('ArmyTruck', 26, -24, 80), Y.put('Mast', 14, 30)
    for u, v, a in ((-46, 0, 90), (-46, 12, 90), (0, -38, 0), (12, -38, 0), (48, 0, 90), (48, -12, 90), (-14, -30, 20), (10, 8, 0)):
        Y.put('Sandbags', u, v, a)
    for t, u, v, a in (('AmmoBox', -34, 28, 0), ('AmmoBox', -2, 30, 0), ('Crate', -26, 28, 0), ('Corpse', -30, -24, 0), ('MedCabinet', -8, 32.4, 0), ('Crate', 4, 10, 30), ('Toolbox', 16, -30, 0)):
        Y.box(t, u, v, a)


def court(site, x, y, rot=0):
    """ball court with a high wall of concrete panels, open on two corners"""
    Y = Yard(site, x, y, rot, 84, 56)
    for q in (-1, 1):
        for i in (-1, 0, 1):
            Y.put('FieldWall', i * 14, q * 27, 0), Y.put('FieldWall', q * 41, i * 14, 90) if i != q else 0
        Y.put('Goal', q * 32, 0, 90 * q), Y.put('Bench', q * 14, 22, 0)
    Y.put('Carcass', 6, 4, 50), Y.put('Dumpster', -20, -20, 20), Y.put('Sandbags', -8, -6, 70), Y.box('Crate', 8, 14, 20), Y.box('Corpse', -14, 8, 0), Y.box('Toolbox', 30, -14, 0)


def maze(site, x, y, rot=0, nx=7, ny=6, seed=5):
    """hedge maze with four ways in, the best thing stands in the middle"""
    Y, r = Yard(site, x, y, rot, nx * 12, ny * 12), np.random.default_rng(seed)
    seen, open_, st = {(nx // 2, ny // 2)}, set(), [(nx // 2, ny // 2)]
    while st:
        i, j = st[-1]
        N = [(i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + a < nx and 0 <= j + b < ny and (i + a, j + b) not in seen]
        if not N:
            st.pop()
            continue
        k = N[int(r.integers(len(N)))]
        seen.add(k), open_.add(frozenset(((i, j), k))), st.append(k)
    P = lambda i, j: (-nx * 6 + 12 * i, -ny * 6 + 12 * j)
    for i in range(nx):
        for j in range(ny):
            u, v = P(i, j)
            if i + 1 < nx and frozenset(((i, j), (i + 1, j))) not in open_ and r.random() > .2:      # some hedges are trampled down: loops, no dead trap
                Y.put('Hedge', u + 12, v + 6, 90)
            if j + 1 < ny and frozenset(((i, j), (i, j + 1))) not in open_ and r.random() > .2:
                Y.put('Hedge', u + 6, v + 12, 0)
    Y.ring('Hedge', (('s', -24), ('n', 24), ('w', 6), ('e', -18)))
    c = P(nx // 2, ny // 2)
    Y.put('Bench', c[0] + 6, c[1] + 9, 0), Y.box('Safe', c[0] + 8.6, c[1] + 4, -90)
    for t, i, j in (('Corpse', 0, 0), ('Crate', nx - 1, ny - 1), ('AmmoBox', 0, ny - 1), ('Toolbox', nx - 1, 0), ('Corpse', 2, 3)):
        Y.box(t, P(i, j)[0] + 6, P(i, j)[1] + 6, 50 * i)


def skatepark(site, x, y, rot=0):
    """ramps on a concrete field: low cover on open ground"""
    Y = Yard(site, x, y, rot, 96, 64)
    c = [Y.T(u, v) for u in (-46, 46) for v in (-30, 30)]
    site.asphalt.append((min(t[0] for t in c), min(t[1] for t in c), max(t[0] for t in c), max(t[1] for t in c)))
    for u, v, a in ((-30, 24, 0), (-18, 24, 0), (20, -24, 180), (32, -24, 180), (40, 8, -90), (-40, -10, 90)):
        Y.put('QuarterPipe', u, v, a)
    Y.put('FunBox', -8, -2, 90), Y.put('FunBox', 16, 8, 0), Y.put('Bench', 8, 27, 0), Y.put('Dumpster', -26, -24, 180), Y.put('Carcass', 24, 22, 70)
    for t, u, v, a in (('Crate', -24, 27.6, 0), ('Corpse', -8, 8, 40), ('Toolbox', 26, -28, 0), ('AmmoBox', 34, 20, 10)):
        Y.box(t, u, v, a, 5.45 if t in ('Crate', 'Toolbox') else 0)
