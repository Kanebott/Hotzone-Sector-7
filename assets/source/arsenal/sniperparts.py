"""The attachments that came with the sniper rifles, on a sheet of their own (SniperParts), so the uploaded pictures of the first twelve stay as they are.
Same origins as in parts.py, which imports SNIPER, MOUNT and POINTS from here."""
import math
from bench import kit
from kit import Kit


def knob(k, z, r, h, axis='z', x=0., mat='dark', teeth=0, side=1, foot=9.):
    """a turret on the tube: neck, ribbed drum, cap; z = the middle of the tube"""
    p = [(foot, r * .8), (foot + 4, r * .8), (foot + 5, r), (foot + h - 2, r), (foot + h, r * .84)]
    a = dict(at=x, axis='z') if axis == 'z' else dict(at=x, z=z, axis='y')
    f = (lambda v: z + v) if axis == 'z' else (lambda v: v * side)
    prof = [(f(q), w) for q, w in p]
    k.turn(prof if prof[0][0] < prof[-1][0] else prof[::-1], mat, n=24, smooth=25, **a)
    for i in range(teeth):
        t = 2 * math.pi * i / teeth
        u, v = r * math.cos(t), r * math.sin(t)
        if axis == 'z':
            k.box(x + u - .9, x + u + .9, z + foot + 7, z + foot + h - 4, 1.8, mat, y=v, bevel=0)
        else:
            k.box(x + u - .9, x + u + .9, z + v - .9, z + v + .9, h - 11, mat, y=side * (foot + 1.5 + h / 2), bevel=0)


def ring(k, x, z, r, w=16, mat='park'):
    """one half of a scope mount with its four screws"""
    k.rod(x - w / 2, x + w / 2, r + 4, mat, z=z, c=1.4, n=28)
    for s in (-1, 1):
        k.box(x - w / 2, x + w / 2, z - 5, z + 5, 7, mat, y=s * (r + 5), r=2, bevel=1)
        for q in (-w / 4, w / 4):
            k.turn([(z + 4.6, 2.2), (z + 6.6, 2.2)], 'steel', at=x + q, y=s * (r + 5.6), axis='z', n=6)


def ribs(k, x0, x1, z, r, n, mat='dark'):
    for i in range(n):
        t = 360 * i / n
        k.spin(k.box(x0, x1, z + r - .6, z + r + 1.3, 2.4, mat, bevel=0), t, 'X', (0, 0, z))


def base(k, L, z, w=25, mat='park', nuts=(-1, 1)):
    """clamp on the rail with cross bolts, and a bridge up to height z"""
    k.side([(-L / 2, 0), (L / 2, 0), (L / 2, 9, 2), (L / 2 - 8, z, 3), (-L / 2 + 8, z, 3), (-L / 2, 9, 2)], w - 5, mat, bevel=1.4)
    k.box(-L / 2, L / 2, -5, 8, w, mat, r=2, bevel=1.4)
    for q in nuts:
        k.pin(q * (L / 2 - 14), 2, 5.4, w / 2 - 1, w / 2 + 6, 'steel', n=6), k.pin(q * (L / 2 - 14), 2, 3.4, -w / 2 - 2, -w / 2 + 1, 'steel', n=12)


def short():
    """1 to 4 times: straight tube, one-piece mount that reaches forward, throw lever"""
    k, Z = Kit('ScopeShort'), 44
    base(k, 84, 27)
    ring(k, -26, Z, 15), ring(k, 40, Z, 15)
    k.turn([(-110, 20), (-107, 22), (-86, 22), (-84, 20.5), (-60, 20.5), (-52, 15), (112, 15), (114, 13.5)], 'park', z=Z, n=36, smooth=28)
    k.turn([(-122, 18.5), (-119, 22.6), (-109, 22.6), (-107, 20)], 'dark', z=Z, n=36, smooth=25)
    ribs(k, -83, -64, Z, 20.6, 22)
    k.side([(-79, Z + 18), (-69, Z + 18), (-71, Z + 38, 3), (-77, Z + 38, 3)], 6, 'dark', y=0, bevel=1.4)              # throw lever
    knob(k, Z, 11, 20, x=7, teeth=18, foot=12), knob(k, Z, 11, 20, 'y', x=7, side=-1, foot=12, teeth=18), knob(k, Z, 10, 15, 'y', x=7, side=1, foot=12)
    k.rod(-10, 24, 17, 'park', z=Z, c=3)
    k.turn([(100, 15.2), (101, 16.6), (113, 16.6), (114, 15.2)], 'dark', z=Z, n=36), k.rod(113.6, 114.6, 12.6, 'lens', z=Z, c=.2), k.rod(-122.8, -121.6, 15, 'lens', z=Z, c=.2)
    k.turn([(20, 2.6), (21.4, 2.6)], 'ruby', at=7, z=Z, axis='y', n=12), k.turn([(27, 5), (28, 4.4)], 'ruby', at=7, z=Z, axis='y', n=16)
    return k


def variable():
    """3 to 9 times: the hunter's scope, bell in front, capped turrets, brass ring"""
    k, Z = Kit('ScopeVariable'), 46
    for x in (-42, 40):
        k.box(x - 13, x + 13, -5, 8, 25, 'blue', r=2, bevel=1.4), k.box(x - 9, x + 9, 6, 34, 20, 'blue', r=1, bevel=1.4)
        ring(k, x, Z, 13.4, 17, 'blue'), k.pin(x, 2, 5.4, 11.5, 18.5, 'steel', n=6)
    k.turn([(-166, 19), (-163, 21.6), (-118, 21.6), (-114, 19), (-100, 19), (-86, 13.4), (72, 13.4), (112, 23), (158, 25), (162, 25), (163, 23)], 'blue', z=Z, n=40, smooth=28)
    k.turn([(-177, 18), (-174, 22.4), (-158, 22.4), (-156, 20)], 'strap', z=Z, n=36, smooth=25)
    k.turn([(-116, 19.4), (-115, 20.8), (-100, 20.8), (-99, 19.2)], 'dark', z=Z, n=36), ribs(k, -114, -101, Z, 20.6, 26)
    k.turn([(151, 25.4), (152, 25.9), (155, 25.9), (156, 25.4)], 'brass', z=Z, n=40), k.turn([(-121, 21.7), (-120.4, 22.2), (-118.4, 22.2), (-118, 21.6)], 'brass', z=Z, n=40)
    k.rod(-20, 18, 16.6, 'blue', z=Z, c=4)
    for s, axis in ((1, 'z'), (-1, 'y')):
        knob(k, Z, 11.5, 17, axis, x=-1, side=s, foot=13, mat='blue')
    k.rod(161.6, 162.8, 21, 'lens', z=Z, c=.2), k.rod(-177.8, -176.6, 15, 'lens', z=Z, c=.2)
    return k


def long():
    """5 to 25 times: thick tube, big front lens under a sunshade, tall target turrets, side wheel, bubble level, sand paint"""
    k, Z = Kit('ScopeLong'), 53
    base(k, 124, 33)
    ring(k, -44, Z, 17, 18), ring(k, 46, Z, 17, 18)
    k.turn([(-172, 20), (-169, 23), (-124, 23), (-120, 21), (-100, 21), (-84, 17), (92, 17), (128, 29), (176, 30.4), (178, 29)], 'tan', z=Z, n=40, smooth=28)
    sh = k.turn([(174, 29.6), (176, 31), (232, 31), (234, 30), (234, 27.6), (180, 27.6)], 'tan', z=Z, n=40, smooth=28)
    sh['smooth'] = 28
    k.rod(181, 183, 27.4, 'lens', z=Z, c=.2)
    k.turn([(-184, 19), (-181, 24), (-166, 24), (-164, 21)], 'strap', z=Z, n=36, smooth=25), k.rod(-184.8, -183.6, 16, 'lens', z=Z, c=.2)
    k.turn([(-121, 21.4), (-120, 22.6), (-101, 22.6), (-100, 21)], 'dark', z=Z, n=36), ribs(k, -119, -102, Z, 22.4, 28)
    k.rod(-28, 28, 20.4, 'tan', z=Z, c=4)
    knob(k, Z, 14, 30, x=0, teeth=26, foot=17), knob(k, Z, 13, 26, 'y', x=0, side=-1, foot=17, teeth=24)
    k.turn([(17, 11), (22, 11), (24, 22), (31, 22), (33, 20)], 'dark', at=0, z=Z, axis='y', n=30, smooth=25)               # focus wheel
    for i in range(20):
        t = 2 * math.pi * i / 20
        k.box(22 * math.cos(t) - 1.3, 22 * math.cos(t) + 1.3, Z + 22 * math.sin(t) - 1.3, Z + 22 * math.sin(t) + 1.3, 6, 'dark', y=27.5, bevel=0)
    for z in (Z + 25, Z + 32, Z + 39):
        k.turn([(z, 14.2), (z + .4, 14.5), (z + 1, 14.5), (z + 1.4, 14.2)], 'white', at=0, axis='z', n=24)
    k.box(66, 80, Z + 14, Z + 24, 24, 'dark', r=3, bevel=1.4), k.turn([(-9, 3.2), (9, 3.2)], 'olive', at=73, z=Z + 23, axis='y', n=14)   # level
    k.turn([(140, 29.4), (141, 30.5), (146, 30.6), (147, 29.8)], 'dark', z=Z, n=40)
    return k


def bipod():
    """clamped under the front of the handguard, the legs folded forward"""
    k = Kit('Bipod')
    k.side([(-26, 0, 2), (26, 0, 2), (22, -14, 4), (-22, -14, 4)], 30, 'park', bevel=2)
    k.pin(0, -7, 8, 14, 21, 'steel', n=18), k.turn([(-20, 7), (-11, 8)], 'steel', at=-4, axis='z', n=18)
    k.box(-14, 20, -31, -14, 44, 'park', r=5, bevel=2.4)
    for s in (-1, 1):
        a, b = (6, s * 20, -23), (210, s * 38, -29)
        at = lambda t: tuple(p + (q - p) * t for p, q in zip(a, b))
        k.pin(6, -23, 9, s * 20 - 5, s * 20 + 5, 'steel', n=20)
        k.wire([a, at(.55)], 7.4, 'blue', n=16), k.wire([at(.5), at(.95)], 4.9, 'steel', n=14)
        for t in (.60, .67, .74, .81):
            k.wire([at(t), at(t + .018)], 5.9, 'park', n=14)
        k.wire([at(.5), at(.565)], 9.2, 'park', n=18)
        k.wire([at(.93), at(1.03)], 9.4, 'strap', w=15, n=14)
        k.wire([(2, s * 13, -20), (60, s * 17, -20), tuple(v + d for v, d in zip(at(.42), (0, 0, 7)))], 1.5, 'steel', n=7)      # spring
    return k


def longsup():
    """long can with a woven heat cover and a ribbed front"""
    k = Kit('LongSuppressor')
    k.turn([(-34, 14), (-32, 20), (-8, 21.5), (-5, 23.6), (206, 23.6), (210, 21.6), (210, 6), (194, 5)], 'park', n=40, smooth=30)
    k.turn([(12, 24), (14, 26.4), (136, 26.4), (138, 24)], 'strap', n=40, smooth=30)
    for x in (30, 74, 118):
        k.turn([(x, 26.6), (x + .6, 27.4), (x + 7, 27.4), (x + 7.6, 26.6)], 'olive', n=36), k.box(x - 1, x + 9, 25, 30, 11, 'steel', r=2, bevel=1)
    for x in (150, 162, 174, 186):
        k.turn([(x, 23.6), (x + 1.4, 24.8), (x + 5, 24.8), (x + 6.4, 23.6)], 'blue', n=40)
    for i in range(10):
        k.spin(k.box(-30, -11, 19.4, 22, 3, 'park', bevel=.6), i * 36, 'X')
    return k


def heavybrake():
    """three big chambers that blow the gas back and to the sides"""
    k = Kit('HeavyBrake')
    o = k.front([(-23, -15, 5), (23, -15, 5), (25, 0, 6), (23, 15, 5), (-23, 15, 5), (-25, 0, 6)], -36, 78, 'steel', bevel=1.6)
    k.cut(o, *[k.top([(x, -40), (x + 15, -40), (x + 24, -9, 3), (x + 24, 9, 3), (x + 15, 40), (x, 40), (x + 9, 9, 3), (x + 9, -9, 3)], -10, 10, 'dark', bevel=0) for x in (-18, 8, 34)])
    k.cut(o, k.turn([(20, 6.5), (90, 6.5)], 'dark', n=24, bevel=0))
    k.turn([(-44, 15), (-42, 18), (-32, 18), (-30, 15)], 'blue', n=8)
    for x in (-26, 70):
        k.turn([(-16.6, 3.4), (16.6, 3.4)], 'dark', at=x, axis='z', n=6)
    return k


def cheek():
    """padded saddle over the comb with a strap, a buckle and three spare rounds; origin = the middle of the comb's top"""
    k = Kit('CheekRest')
    k.stock([(-76, 15, -26, 19), (-68, 21, -30, 22.4), (0, 24, -32, 23.4), (62, 20, -30, 22.4), (70, 14, -26, 19)], 'leather', e=3.4)
    k.stock([(-52, 25, 6, 13), (-44, 30, 6, 17), (0, 32, 6, 17.6), (40, 29, 6, 17), (48, 24, 6, 13)], 'cloth', e=3.)
    for x in (-60, 50):
        k.front([(-25, -36, 5), (25, -36, 5), (25.6, 8, 9), (17, 25.6, 9), (-17, 25.6, 9), (-25.6, 8, 9)], x - 5, x + 5, 'strap', bevel=1), k.box(x - 7, x + 7, -14, 0, 3, 'steel', y=-26.4, r=2, bevel=.8)
    for x in (-26, -4, 18):                                   # rounds on the right side
        k.turn([(-31, 5.6), (-29, 6.2), (-26, 6.2), (6, 6), (12, 3.8), (20, 3.6)], 'brass', at=x, y=-28, axis='z', n=16, smooth=30), k.turn([(20, 3.5), (28, 2.4), (33, .8)], 'dark', at=x, y=-28, axis='z', n=14)
    k.box(-36, 28, -22, -8, 4, 'strap', y=-33.4, r=2, bevel=1), k.box(-36, 28, -24, -6, 6, 'leather', y=-24, r=2, bevel=1)
    return k


SNIPER = dict(ScopeShort=(short, 'Optic', 'Short Scope 1-4x'), ScopeVariable=(variable, 'Optic', 'Hunting Scope 3-9x'), ScopeLong=(long, 'Optic', 'Long Range Scope 5-25x'), Bipod=(bipod, 'Foregrip', 'Bipod'),
              LongSuppressor=(longsup, 'Muzzle', 'Long Suppressor'), HeavyBrake=(heavybrake, 'Muzzle', 'Heavy Brake'), CheekRest=(cheek, 'Stock', 'Cheek Rest'))
MOUNT = dict(
    MarksmanRifle=dict(Optic=(109, 0, 87), Muzzle=(768, 0, 53), HeavyBrake=(778, 0, 53), Foregrip=(400, 0, 21), Bipod=(505, 0, 28), Tactical=(470, 20, 48), Magazine=[2, 0, -26], Stock=(-298, 0, -27), Wrap=(455, 0, 51, .96), CheekRest=(-186, 0, 58)),
    SniperRifle=dict(Optic=(120, 0, 86), Muzzle=(826, 0, 57), HeavyBrake=(838, 0, 57), Foregrip=(400, 0, 25), Bipod=(516, 0, 25), Tactical=(480, 22, 58), Magazine=[2, 0, -26], Stock=(-306, 0, -10, 1.02), Wrap=(440, 0, 52), CheekRest=(-176, 0, 78)),
    HeavySniper=dict(Optic=(120, 0, 102), Muzzle=(914, 0, 62, 1.7), Suppressor=(920, 0, 62, 1.9), OilCan=(914, 0, 62, 1.3), Foregrip=(400, 0, 33), Tactical=(470, 23, 62), Magazine=[2, 0, -32], Stock=(-312, 0, 15, 1.12), Wrap=(396, 0, 65, 1.06), CheekRest=(-160, 0, 101)),
)
POINTS = dict(ScopeShort=dict(eye=(0, 0, 44)), ScopeVariable=dict(eye=(0, 0, 46)), ScopeLong=dict(eye=(0, 0, 53)), LongSuppressor=dict(tip=(210, 0, 0)), HeavyBrake=dict(tip=(78, 0, 0)))
