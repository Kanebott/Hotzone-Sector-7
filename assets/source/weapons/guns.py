"""The weapons; the sniper rifles are in snipers.py. Each function returns its Kit; kit.at holds the points the game needs (mm):
muzzle, sight (rear notch) and front (front post), grip tilt and kind, left hand place, case ejection."""
import math
from kit import Kit, arc, R


def grip(k, st, mat, **kw):
    return k.loft(st, mat, **kw)


def guard(k, x0, x1, z, drop, w=5.5, r=1.1, mat='blue'):
    """trigger guard from the grip (x0) to the front (x1)"""
    pts = [(x0, z)] + arc(x0 + 13, z - drop + 13, 13, 180, 270, 6) + arc(x1 - 13, z - drop + 13, 13, 270, 360, 6) + [(x1, z)]
    k.wire(pts, r, mat, w=w, n=8, smooth=50)


def trigger(k, x, z, mat='steel', y=0., s=1.):
    k.wire([(x, z + 4), (x + 2.5 * s, z - 5 * s), (x + 1.5 * s, z - 12 * s), (x + 5 * s, z - 19 * s)], 1.7, mat, w=3, n=8, y=y, smooth=50)


def ak(name, heavy=False):
    k = Kit(name)
    B = 53.                                                  # height of the bore
    end = 742 if heavy else 556
    # receiver
    rec = k.side([(-32, 14, 3), (100, 11), (232, 11, 2), (232, 50), (196, 55), (-30, 55, 4)], 33, 'park', bevel=1.4)
    k.cut(rec, k.box(78, 158, 44, 90, 12, 'dark', y=-15, bevel=0))
    k.box(76, 160, 46, 66, 22, 'steel', bevel=2)             # bolt carrier behind the port
    for s in (-1, 1):
        k.box(150, 176, 19, 29, 1.6, 'park', y=s * 16.8, r=4, bevel=.5)          # dimple plates over the magazine
        for x, z in ((214, 21), (222, 42), (204, 38), (-18, 24), (-14, 42), (6, 20), (92, 20)):
            k.pin(x, z, 3.1, s * 15, s * 17.7, 'blue', n=12)
        k.pin(62, 26, 2.4, s * 15, s * 17.4, 'steel', n=12)
        k.pin(84, 27, 2.4, s * 15, s * 17.4, 'steel', n=12)
    # selector on the right
    k.side([(18, 26, 5), (34, 24, 5), (118, 38, 3), (118, 45, 3), (36, 40, 5), (20, 40, 6)], 1.6, 'blue', y=-18.2, bevel=.5)
    k.pin(27, 32, 6.5, -20.5, -16, 'blue')
    k.box(108, 116, 40, 44, 5, 'blue', y=-20, r=1.5, bevel=.6)
    # dust cover with ribs
    prof = [(-15.6, 50), (-15.6, 61, 8), (-11.5, 73, 10), (0, 78.5, 24), (11.5, 73, 10), (15.6, 61, 8), (15.6, 50)]
    cov = k.front(prof, -26, 206, 'blue', bevel=1.)
    k.cut(cov, k.box(74, 160, 40, 67, 14, 'dark', y=-15, bevel=0))
    big = [(-16.6, 52), (-16.6, 61.3, 8), (-12.2, 74, 10), (0, 79.6, 24), (12.2, 74, 10), (16.6, 61.3, 8), (16.6, 52)]
    for x in (18, 34, 50, 172, 186):
        k.front(big, x, x + 6, 'blue', bevel=1.4)
    k.box(-34, -26, 52, 70, 13, 'blue', r=3)
    # charging handle (moves)
    k.part('Bolt')
    k.box(84, 156, 53, 64, 6, 'steel', y=-12.5, r=2, bevel=1)
    k.turn([(-38, 2.5), (-36, 5), (-24, 5.2), (-19, 4), (-13, 4)], 'steel', z=58, at=148, axis='y', n=16, smooth=60)
    k.part('Body')
    # rear sight block, leaf and slider
    k.side([(206, 38), (292, 38), (292, 64, 3), (276, 82, 4), (206, 86, 2)], 26, 'park', bevel=1.4)
    k.side([(210, 82), (272, 80), (274, 87, 2), (212, 96, 2)], 16, 'blue', bevel=.7)
    leaf = k.box(206, 214, 86, 102, 18, 'blue', r=1, bevel=.6)
    k.cut(leaf, k.box(200, 220, 97.5, 110, 2.6, 'dark', bevel=0))
    k.box(236, 246, 84, 94, 21, 'blue', bevel=1)
    # wood
    lo = [(290, 58, 21, 21.5), (312, 58, 18.5, 23), (340, 58, 17, 24), (368, 58, 17.5, 23.5), (398, 57, 20.5, 21.5)]
    if heavy:
        lo = [(290, 57, 23, 21), (302, 58, 16, 27), (340, 58, 11, 30), (372, 58, 13, 28), (392, 57, 20, 22), (398, 56, 24, 20)]
    k.stock(lo, 'wood', e=3.2)
    k.stock([(291, 86.5, 59, 16.5), (345, 89, 59, 18), (397, 85.5, 59, 16.5)], 'wood', e=2.7, bevel=1.5)
    k.front([(-20, 23, 4), (20, 23, 4), (20, 60), (14, 86, 6), (-14, 86, 6), (-20, 60)], 397, 408, 'park', bevel=1.2)
    # gas tube, block, barrel
    k.rod(404, 446, 9.5, 'blue', z=74)
    for x in (418, 428, 438):
        k.rod(x, x + 3, 10.4, 'blue', z=74)
    k.side([(440, 40, 2), (474, 40, 3), (476, 60, 4), (462, 84, 6), (444, 86, 4), (438, 60)], 21, 'park', bevel=2)
    r = 9.5 if heavy else 7.6
    k.barrel(230, end, r, 4., 'blue', z=B)
    # front sight
    x = end - 58
    k.side([(x - 4, 40, 3), (x + 34, 40, 3), (x + 34, 62, 4), (x + 24, 74, 3), (x + 4, 74, 4), (x - 4, 62, 4)], 19, 'park', bevel=2)
    for s in (-1, 1):
        k.side([(x + 4, 70), (x + 26, 70), (x + 21, 101, 5), (x + 9, 101, 5)], 2.6, 'park', y=s * 8, bevel=.8)
    k.turn([(74, 3), (88, 3), (88.4, 1.1), (99.5, .95)], 'blue', at=x + 15, axis='z', n=12)
    # muzzle: slanted brake
    if heavy:
        k.turn([(end - 6, 9.5), (end - 4, 11.5), (end + 34, 11.5), (end + 36, 10), (end + 36, 6.5), (end + 10, 6)], 'park', z=B)
        tip = end + 36
    else:
        br = k.turn([(end - 4, 10), (end - 2, 12), (end + 32, 12), (end + 32, 7.5), (end + 6, 7)], 'park', z=B)
        c = k.side([(end + 12, 70), (end + 36, 34), (end + 60, 34), (end + 60, 70)], 60, 'dark', bevel=0)
        k.cut(br, c)
        tip = end + 26
    k.rod(406, end - 14, 2.4, 'steel', z=41.5 if heavy else 42, n=12)      # cleaning rod
    # grip, trigger
    k.box(-4, 34, 8, 14, 24, 'park', bevel=1)
    k.loft([(10, 13, 96, 23, 13.5, 3), (6, -2, 101, 21, 14, 2.8), (0, -24, 105, 20.5, 14.8, 2.7), (-8, -48, 106, 22, 15.3, 2.7), (-16, -72, 104, 24.5, 15.6, 2.8), (-20, -85, 100, 25, 15, 3), (-20.8, -88.5, 98, 23, 13, 3)], 'bake', smooth=60)
    k.pin(-17, -70, 3.4, -16.5, 16.5, 'steel', n=12)
    guard(k, 26, 112, 13, 32)
    trigger(k, 62, 10)
    k.wire([(112, 14), (116, 2), (112, -14), (117, -20)], 1.8, 'blue', w=6, n=8)   # magazine catch
    # buttstock
    if heavy:
        S = [(-30, 50, 17, 14.5), (-60, 49, 10, 16), (-110, 47, 2, 17), (-150, 45, -4, 18), (-185, 43, -38, 20), (-230, 40, -76, 21), (-285, 37, -88, 21)]
    else:
        S = [(-30, 50, 18, 14.5), (-60, 47, 10, 16), (-120, 42, -10, 18), (-200, 35, -38, 20), (-282, 28, -72, 21)]
    k.stock(S, 'wood', e=3)
    a, b = S[-1][1], S[-1][2]
    k.side([(-290, b - 1, 5), (-281, b - 1), (-281, a + 1), (-290, a + 2, 5)], 43, 'park', bevel=1.8)
    k.box(-291.5, -288, (a + b) / 2 - 12, (a + b) / 2 + 12, 16, 'steel', r=5, bevel=.6)
    k.front([(-15.5, 14, 2), (15.5, 14, 2), (15.5, 54, 5), (-15.5, 54, 5)], -46, -30, 'park', bevel=1)
    k.wire([(-205, -21, -44), (-205, -23, -50), (-228, -23, -58), (-232, -21, -52)], 1.8, 'blue', n=8)
    # sling loops
    k.wire(arc(468, 32, 8, -20, 200, 8), 1.6, 'steel', n=8, y=9)
    # magazine
    k.part('Magazine')
    if heavy:
        c, z = 148, -62
        k.turn([(-31, 50), (-30, 58), (-27, 61), (-10, 61), (-9, 62.5), (-6, 62.5), (-5, 61), (27, 61), (30, 58), (31, 50)], 'blue', z=z, at=c, axis='y', n=48)
        k.turn([(-34, 22), (-33, 25), (-30, 26)], 'park', z=z, at=c, axis='y', n=32)
        k.turn([(30, 40), (33, 39), (33.5, 34), (30.5, 33)], 'park', z=z, at=c, axis='y', n=40)
        for i in range(6):
            q = R(i * 60 + 20)
            k.spin(k.box(c + 28, c + 54, z - 3, z + 3, 3, 'blue', y=-31, r=2, bevel=.8), math.degrees(-q), 'Y', (c, 0, z))
        k.side([(120, 24), (186, 24), (184, -8, 4), (122, -12, 4)], 24, 'blue', bevel=1.4)
        k.wire([(c, -33, z), (c + 10, -36, z + 8), (c + 26, -37, z + 20)], 2.4, 'steel', w=4, n=8)
    else:
        cx, cz, r0, r1 = 512, 30, 326, 390                    # both faces are arcs round one centre
        a0, a1 = 178, 210
        out = arc(cx, cz, r1, a0, a1, 14) + arc(cx, cz, r0, a1, a0, 14)
        k.side([(x, min(z, 24)) for x, z in out], 25, 'park', bevel=2.2, smooth=34)
        for f in (.2, .5, .8):                                # pressed ribs
            r = r0 + (r1 - r0) * f
            for s in (-1, 1):
                k.wire([(x, s * 12.4, z) for x, z in arc(cx, cz, r, a0 + 7, a1 - 3, 12)], 1.7, 'park', w=3.2, n=8, smooth=60)
        p, q = arc(cx, cz, r1 + 2, a1, a1 + 1.6, 1), arc(cx, cz, r0 - 2, a1 + 1.6, a1, 1)
        k.side(p + q, 28, 'blue', bevel=1.2)
        k.wire([(x, z) for x, z in arc(cx, cz, r1 + .5, a0 + 6, a1 - 1, 12)], 1.8, 'park', w=6, n=8, smooth=60)
    k.part('Body')
    if heavy:                                                 # bipod, folded down
        X = end - 78
        k.rod(X - 9, X + 9, 14, 'park', z=B)
        for s in (-1, 1):
            k.wire([(X, s * 11, 44), (X + 4, s * 32, -30), (X + 14, s * 78, -196)], 4.2, 'blue', n=12)
            k.wire([(X + 4, s * 32, -30), (X + 8, s * 50, -100)], 5.4, 'park', n=12)
            k.spin(k.box(X + 2, X + 34, -200, -194, 18, 'park', y=s * 79, r=2), 0, 'X')
    k.at = dict(muzzle=(tip, 0, B), sight=(208, 0, 98.2), front=(x + 15, 0, 98.6), grip='pistol', tilt=0, left=(345, 0, 15 if heavy else 19, 'Support'), eject=(118, -18, 58))
    return k


def assault_rifle():
    return ak('AssaultRifle')


def machine_gun():
    return ak('LightMachineGun', True)


def bolt_rifle():
    k = Kit('BoltRifle')
    B = 44.
    # one piece stock: butt, wrist, fore-end
    k.stock([(-300, 21, -98, 20), (-292, 24, -100, 22), (-230, 25, -86, 22.5), (-150, 24, -58, 21), (-80, 21, -32, 19), (-30, 20, -20, 17.5), (10, 25, -19, 17.5), (50, 33, -20, 19.5), (110, 36, -14, 21.5), (210, 36, -10, 21.5),
             (300, 38, 2, 20), (430, 42, 12, 17.5), (545, 43, 20, 15), (556, 42, 23, 13)], 'walnut', e=2.7)
    k.side([(-306, -99, 5), (-297, -99), (-297, 22), (-286, 25, 2), (-306, 26, 6)], 41, 'park', bevel=2)
    k.stock([(292, 60, 42, 12), (300, 63, 42, 15), (420, 60, 42, 14), (548, 56, 42, 12), (553, 54, 42, 10)], 'walnut', e=2.4)
    # sling slots
    for x, z in ((-205, -42), (462, 28)):
        for s in (-1, 1):
            k.side([(x - 13, z - 5, 4.5), (x + 13, z - 5, 4.5), (x + 13, z + 5, 4.5), (x - 13, z + 5, 4.5)], 2, 'steel', y=s * (21.2 if x < 0 else 16.4), bevel=.6)
            k.side([(x - 9, z - 2.4, 2), (x + 9, z - 2.4, 2), (x + 9, z + 2.4, 2), (x - 9, z + 2.4, 2)], 1, 'dark', y=s * (22.1 if x < 0 else 17.3), bevel=.2)
    # receiver
    rec = k.turn([(44, 14), (46, 17), (180, 17), (182, 18.2), (236, 18.2), (240, 16)], 'blue', z=B, n=32)
    k.cut(rec, k.box(92, 178, B - 6, B + 30, 60, 'dark', bevel=0))
    k.side([(40, 27), (238, 27), (238, 38, 2), (40, 38, 2)], 30, 'blue', bevel=1)
    k.side([(20, 26, 3), (48, 26), (48, 46, 6), (20, 36, 4)], 17, 'blue', bevel=2)
    k.box(96, 174, 36, 43, 13, 'steel', bevel=1)              # follower in the open receiver
    # barrel, stepped
    k.barrel(236, 706, 8, 3.9, 'blue', z=B)
    k.turn([(236, 15), (262, 14), (276, 11.5), (300, 10)], 'blue', z=B, n=28)
    # rear sight
    k.box(268, 372, 50, 61, 15, 'blue', r=3)
    k.side([(272, 61), (366, 61), (366, 66, 2), (276, 72, 2)], 12, 'blue', bevel=.8)
    leaf = k.box(270, 276, 64, 80, 16, 'blue', r=1, bevel=.6)
    k.cut(leaf, k.box(262, 280, 75.6, 90, 2.6, 'dark', bevel=0))
    k.box(308, 318, 62, 73, 19, 'blue', r=1.5, bevel=1)
    # barrel bands
    for x, w, a, b in ((392, 17.6, 63, 13), (532, 14.6, 59, 18)):
        k.front([(-w - 1.6, b - 2, 9), (w + 1.6, b - 2, 9), (w - 1, a, 10), (-w + 1, a, 10)], x, x + 12, 'park', bevel=1.4)
        k.pin(x + 6, b + 8, 3, w - 2, w + 5, 'steel', n=12)
        k.pin(x + 6, b + 8, 4.4, -w - 4, -w + 2, 'steel', n=12)
    k.rod(552, 676, 2.8, 'steel', z=29, n=12)
    k.rod(672, 682, 4, 'steel', z=29, n=14)
    # front sight with round hood
    k.rod(664, 690, 11, 'park', z=B)
    k.side([(664, 52), (690, 52), (686, 66), (670, 66)], 8, 'park', bevel=1)
    k.turn([(668, 9), (669, 10), (687, 10), (688, 9), (688, 7.8), (668, 7.8), (668, 9)], 'park', z=76, n=28)
    k.turn([(62, 2), (69, 1.8), (69.4, 1), (77.2, .9)], 'blue', at=678, axis='z', n=10)
    # magazine box and guard in one piece
    k.side([(100, -10), (208, -6), (208, -14, 3), (196, -20, 4), (186, -58, 5), (150, -63, 6), (116, -52, 5), (104, -20, 3)], 17, 'park', bevel=1.6)
    k.side([(26, -21), (108, -16), (108, -10), (26, -14)], 17, 'park', bevel=1)
    guard(k, 36, 112, -16, 32, w=7, r=1.5, mat='park')
    trigger(k, 74, -14)
    # bolt (moves)
    k.part('Bolt')
    k.rod(40, 178, 9.4, 'steel', z=B, c=1.5)
    k.box(74, 172, B + 6, B + 12.5, 10, 'steel', bevel=1.5)
    k.turn([(8, 6), (10, 11), (15, 11.8), (30, 11.8), (33, 9.5), (42, 9.5)], 'steel', z=B, n=28)
    for a in range(12):
        k.spin(k.box(14, 31, B + 11, B + 12.6, 2.2, 'steel', bevel=.5), a * 30, 'X', (0, 0, B))
    k.turn([(-10, 5.6), (-36, 5.2), (-44, 6), (-50, 9), (-57, 10.6), (-64, 9.4), (-68, 5)], 'steel', z=B + 1, at=84, axis='y', n=20, smooth=60)
    k.part('Body')
    k.at = dict(muzzle=(706, 0, B), sight=(271, 0, 76.6), front=(678, 0, 76.4), grip='stock', tilt=0, left=(290, 0, 1, 'Support'), eject=(135, -14, 58))
    return k


def carbine():
    k = Kit('Carbine')
    B = 46.
    k.stock([(-285, 16, -98, 20), (-276, 19, -100, 22), (-215, 21, -86, 22), (-140, 20, -60, 21), (-75, 18, -36, 19), (-30, 19, -23, 18), (10, 24, -20, 18), (45, 32, -20, 20), (100, 38, -16, 23), (210, 38, -8, 23), (300, 40, 8, 21),
             (372, 42, 18, 18), (380, 41, 21, 16)], 'walnut', e=2.9)
    k.side([(-291, -99, 5), (-281, -99), (-281, 17), (-270, 20, 2), (-291, 21, 6)], 41, 'park', bevel=2)
    k.box(-294, -290, -52, -28, 15, 'steel', r=5, bevel=.6)
    # receiver and cover
    rec = k.front([(-16.5, 32), (16.5, 32), (16.5, 54, 3), (12, 60, 4), (-12, 60, 4), (-16.5, 54, 3)], 22, 228, 'blue', bevel=1.2)
    k.cut(rec, k.box(100, 186, 44, 90, 60, 'dark', bevel=0))
    k.front([(-14, 54), (-14, 60, 6), (-8, 69, 8), (8, 69, 8), (14, 60, 6), (14, 54)], 18, 101, 'park', bevel=1.2)
    k.box(14, 24, 34, 60, 22, 'park', r=4)
    k.front([(-13, 40), (-13, 60, 6), (-8, 66, 6), (8, 66, 6), (13, 60, 6), (13, 40)], 184, 232, 'blue', bevel=1.2)
    k.box(180, 188, 58, 71, 19, 'blue', r=2)                  # clip guide
    k.box(100, 186, 36, 45, 20, 'steel', bevel=1)
    # rear sight
    k.box(230, 296, 40, 70, 23, 'park', r=4, bevel=1.4)
    k.side([(234, 70), (292, 69), (292, 74, 2), (236, 80, 2)], 13, 'blue', bevel=.8)
    leaf = k.box(232, 238, 72, 89, 17, 'blue', r=1, bevel=.6)
    k.cut(leaf, k.box(224, 242, 84.5, 99, 2.6, 'dark', bevel=0))
    k.box(262, 271, 70, 80, 19, 'blue', bevel=1)
    # gas tube cover, block, barrel
    k.stock([(298, 77, 46, 14), (306, 79, 46, 15.5), (366, 78, 46, 15), (376, 75, 46, 13.5)], 'walnut', e=2.5)
    k.front([(-18, 14, 6), (18, 14, 6), (17, 60, 5), (12, 80, 7), (-12, 80, 7), (-17, 60, 5)], 377, 388, 'park', bevel=1.4)
    k.rod(386, 420, 8.6, 'blue', z=67)
    k.side([(416, 34, 3), (452, 34, 3), (452, 60, 5), (440, 77, 6), (420, 77, 4), (414, 60)], 20, 'park', bevel=2)
    k.barrel(226, 655, 7.6, 4, 'blue', z=B)
    # front sight
    k.rod(610, 642, 11, 'park', z=B)
    k.side([(612, 54), (640, 54), (634, 72), (618, 72)], 8, 'park', bevel=1.2)
    k.turn([(616, 9), (617, 10.2), (635, 10.2), (636, 9), (636, 8), (616, 8), (616, 9)], 'park', z=85, n=28)
    k.turn([(70, 2), (78, 1.8), (78.4, 1), (85.6, .9)], 'blue', at=626, axis='z', n=10)
    k.side([(612, 24, 3), (636, 24, 3), (640, 38), (610, 38)], 9, 'park', bevel=1.5)
    # folded blade under the barrel
    k.side([(420, 22), (604, 26), (625, 30, 1), (604, 34), (420, 36)], 5, 'steel', bevel=2.2, seg=1)
    k.box(404, 428, 18, 38, 13, 'park', r=4, bevel=1.5)
    k.rod(388, 612, 2.4, 'steel', z=17, n=10)
    # fixed magazine, guard, trigger
    k.side([(112, -10), (200, -4), (200, -14, 3), (190, -42, 8), (172, -50, 6), (128, -34, 6), (112, -18, 3)], 24, 'park', bevel=2.4)
    k.side([(26, -22), (118, -15), (118, -8), (26, -14)], 17, 'park', bevel=1)
    guard(k, 36, 108, -17, 31, w=6, r=1.4, mat='park')
    trigger(k, 72, -14)
    # sling swivels
    k.wire([(-190, -10, -76), (-190, -11, -88), (-190, 11, -88), (-190, 10, -76)], 1.8, 'steel', n=8)
    k.wire([(384, -11, 15), (384, -12, 4), (384, 12, 4), (384, 11, 15)], 1.8, 'steel', n=8)
    k.part('Bolt')
    k.box(98, 188, 45, 64, 21, 'steel', bevel=2.5)
    k.box(112, 176, 50, 58, 4, 'dark', y=-10.5, r=3, bevel=.8)
    k.turn([(-10, 6), (-17, 6), (-20, 4.4), (-32, 4.8), (-37, 6), (-41, 4)], 'steel', z=56, at=174, axis='y', n=16, smooth=60)
    k.part('Body')
    k.at = dict(muzzle=(655, 0, B), sight=(233, 0, 85.4), front=(626, 0, 85), grip='stock', tilt=0, left=(290, 0, 6, 'Support'), eject=(140, -16, 58))
    return k


def shotgun():
    k = Kit('Shotgun')
    B = 50.
    k.stock([(-298, 18, -106, 20), (-288, 21, -108, 21.5), (-220, 23, -92, 21.5), (-150, 23, -70, 20.5), (-90, 21, -48, 19), (-40, 22, -31, 18), (0, 30, -20, 18), (20, 44, -8, 19), (24, 48, -4, 19)], 'poly', e=2.8)
    k.stock([(-318, 16, -106, 19), (-314, 20, -110, 21), (-298, 21, -109, 21)], 'strap', e=2.8)
    for z in (-86, -70, -54, -38, -22, -6):
        k.box(-319, -316, z, z + 5, 26, 'dark', r=2, bevel=.6)
    # receiver
    rec = k.side([(22, 2, 5), (58, -4, 4), (214, -4, 5), (214, 62, 5), (52, 66, 10), (22, 50, 8)], 38, 'park', bevel=3.5, seg=3)
    k.cut(rec, k.box(112, 188, 34, 58, 16, 'dark', y=-18, r=5, bevel=0))
    k.cut(rec, k.box(104, 196, -20, 6, 24, 'dark', r=0, bevel=0))
    k.box(108, 192, 30, 60, 22, 'steel', r=3, bevel=1.5)
    k.box(150, 172, 42, 50, 4, 'steel', y=-12, r=3, bevel=1)
    k.box(106, 194, 2, 7, 22, 'steel', r=1)                   # shell lifter
    for s in (-1, 1):
        for x, z in ((66, 8), (86, 12)):
            k.pin(x, z, 3.4, s * 17, s * 19.6, 'steel', n=14)
        k.box(60, 200, 24, 26, .8, 'dark', y=s * 19, bevel=.2)
    for x in range(64, 206, 8):                               # grooved top against glare
        k.box(x, x + 5, 63, 66.4, 12, 'park', bevel=.7)
    # tubes
    k.barrel(210, 690, 11.6, 9.4, 'blue', z=B, n=36)
    k.rod(210, 640, 12.6, 'blue', z=22, c=1)
    k.turn([(628, 13), (630, 14.6), (656, 14.6), (662, 12), (664, 8)], 'park', z=22, n=32)
    for a in range(10):
        k.spin(k.box(634, 654, 22 + 13.6, 22 + 15.4, 2.6, 'park', bevel=.6), a * 36, 'X', (0, 0, 22))
    k.front([(-15, 8, 13), (15, 8, 13), (15, 64, 13), (-15, 64, 13)], 602, 616, 'park', bevel=1.6)
    # sights: rear notch on the receiver, ramp with bead
    leaf = k.side([(50, 62), (64, 62), (62, 75.5, 1), (54, 75.5, 1)], 17, 'blue', bevel=.8)
    k.cut(leaf, k.box(40, 80, 70, 90, 3.6, 'dark', bevel=0))
    k.side([(640, 60), (686, 60), (680, 68, 2), (662, 70, 2)], 9, 'park', bevel=1.2)
    k.turn([(66, 1.8), (69, 1.8), (69.5, 2.2), (71, 2.6), (72.6, 2.4), (73.8, 1.2)], 'brass', at=674, axis='z', n=14, smooth=70)
    # guard, trigger
    k.side([(40, -4), (150, -4), (150, -10, 2), (40, -12, 3)], 22, 'poly', bevel=2)
    guard(k, 46, 116, -9, 33, w=7, r=2.2, mat='poly')
    trigger(k, 82, -9)
    k.pin(52, -8, 4.4, -13, 13, 'steel', n=16)
    k.wire(arc(-214, -92, 9, 180, 360, 8), 2, 'steel', n=8)
    # pump (moves)
    k.part('Bolt')
    k.stock([(322, 40, 2, 18), (328, 42, -1, 20.5), (400, 42, -2, 21.5), (478, 42, -1, 20.5), (486, 40, 2, 18)], 'poly', e=2.8)
    for x in range(338, 474, 10):
        k.front([(-22.6, 34), (-22.6, 8, 14), (-12, -4, 10), (12, -4, 10), (22.6, 8, 14), (22.6, 34), (17, 34), (17, 4), (-17, 4), (-17, 34)], x, x + 5.5, 'poly', bevel=1.2)
    for s in (-1, 1):
        k.box(200, 330, 17, 25, 2.4, 'steel', y=s * 13.8, bevel=.6)
    k.part('Body')
    k.at = dict(muzzle=(690, 0, B), sight=(56, 0, 72.6), front=(674, 0, 73), grip='stock', tilt=0, left=(405, 0, 0, 'Support'), eject=(150, -20, 48))
    return k


def double_barrel():
    k = Kit('DoubleBarrel')
    B = 42.
    k.stock([(-312, 12, -112, 20), (-302, 15, -114, 22), (-230, 19, -92, 22), (-150, 20, -62, 20.5), (-80, 19, -34, 18.5), (-30, 21, -22, 17), (10, 28, -18, 18), (34, 36, -14, 21)], 'wood', e=2.5)
    k.side([(-318, -113, 5), (-308, -113), (-308, 13), (-296, 16, 2), (-318, 17, 6)], 40, 'park', bevel=2)
    # chequered panels on the wrist
    for s in (-1, 1):
        for i in range(9):
            k.wire([(-52 + i * 8, s * 17.9, -12), (-40 + i * 8, s * 18.1, 10)], .8, 'walnut', n=6)
            k.wire([(-40 + i * 8, s * 17.9, -12), (-52 + i * 8, s * 18.1, 10)], .8, 'walnut', n=6)
    # action body with side plates
    k.side([(26, -16, 4), (112, -12, 4), (112, 30), (74, 30), (74, 56, 8), (58, 60, 8), (26, 40, 8)], 44, 'steel', bevel=4, seg=3)
    for s in (-1, 1):
        k.side([(-16, 6, 8), (30, -10, 8), (76, -8, 6), (78, 24, 8), (30, 30, 10), (-8, 16, 6)], 3, 'steel', y=s * 22, bevel=1.2)
        for x, z in ((-2, 9), (66, 0), (62, 18)):
            k.pin(x, z, 3.2, s * 22, s * 24.6, 'blue', n=12)
        # hammers
        k.side([(38, 10, 5), (50, 10, 5), (53, 34, 6), (58, 46, 4), (54, 52, 2), (44, 50, 3), (30, 60, 3), (27, 56, 2), (40, 38, 8)], 6, 'steel', y=s * 26, bevel=1.4)
        k.pin(44, 15, 5, s * 24, s * 31, 'blue', n=16)
        k.turn([(94, 0.8 * 9), (96, 13), (98, 13.6), (700, 11.2), (701, 10), (701, 9.2), (660, 9)], 'blue', y=s * 11.6, z=B, n=36)
        k.turn([(74, 14.6), (76, 15.4), (128, 15), (140, 13.4)], 'blue', y=s * 11.4, z=B, n=36)
    # rib with bead, lever, triggers
    k.side([(76, 50), (694, 47), (694, 55), (76, 59)], 8, 'blue', bevel=.8)
    k.side([(100, 30), (694, 32), (694, 38), (100, 38)], 5, 'blue', bevel=.5)
    k.turn([(54, 1.6), (56.4, 1.6), (57, 2.3), (59, 2.6), (60.8, 2), (61.6, .8)], 'brass', at=686, axis='z', n=14, smooth=70)
    leaf = k.side([(92, 56), (104, 56), (102, 63.6, 1), (94, 63.6, 1)], 13, 'blue', bevel=.7)
    k.cut(leaf, k.box(80, 120, 59.4, 80, 3.2, 'dark', bevel=0))
    k.top([(10, -5, 4), (10, 5, 4), (40, 8, 5), (66, 7, 4), (66, -7, 4), (40, -8, 5)], 46, 58, 'steel', bevel=3)
    guard(k, 14, 98, -15, 34, w=6.5, r=1.6, mat='blue')
    k.side([(-30, -24), (20, -19), (20, -14), (-30, -19)], 12, 'blue', bevel=1.5)
    trigger(k, 50, -14)
    trigger(k, 72, -14)
    # fore-end
    k.stock([(114, 34, -6, 20), (124, 36, -10, 23), (200, 38, -10, 24), (290, 38, 2, 21), (324, 37, 12, 17), (332, 35, 17, 13)], 'wood', e=2.6)
    k.side([(196, -13, 2), (226, -11, 2), (224, -6), (198, -6)], 13, 'blue', bevel=1.2)
    k.at = dict(muzzle=(701, 0, B), sight=(98, 0, 61.4), front=(686, 0, 61), grip='stock', tilt=0, left=(230, 0, -10, 'Support'), eject=(80, 0, 60))
    return k


def pistol():
    k = Kit('ServicePistol')
    B = 34.
    # frame
    k.side([(-32, 14, 2), (-36, 20, 2), (60, 20), (112, 20, 2), (112, 12, 3), (70, 8, 4), (24, 6), (16, -2, 3), (4, -66, 3), (-34, -66, 3), (-24, -10, 6), (-40, 6, 5)], 19, 'park', bevel=1.4)
    k.side([(-46, 11, 3), (-22, 2, 8), (-22, 18), (-44, 16, 2)], 13, 'park', bevel=2.5)
    # plastic grip, wraps round the back
    k.loft([(-6, 9, 96, 20, 14, 3.4), (-8, -8, 99, 19.5, 15, 3), (-11, -30, 100, 20, 15.5, 2.9), (-16, -52, 100, 21, 15.5, 2.9), (-19, -66, 98, 21.5, 15, 3), (-19.8, -70, 98, 20, 13, 3)], 'bake', smooth=60)
    for s in (-1, 1):
        k.pin(-13, -36, 4.4, s * 12, s * 16.4, 'steel', n=16)
        for i in range(8):
            z = 0 - i * 8.2
            if abs(z + 36) > 7:
                x = -9 + z * .13
                k.wire([(x - 13, s * 14.9, z), (x + 13, s * 14.9, z)], .9, 'bake', n=6)
    # guard and trigger
    k.wire([(17, -2)] + arc(30, -9, 13, 200, 270, 5) + arc(64, -9, 13, 270, 350, 5) + [(80, 12)], 2.2, 'park', w=5, n=8, smooth=50)
    trigger(k, 57, 7, 'blue', s=.85)
    k.box(-4, 26, 13, 18, 3, 'blue', y=10.4, r=2, bevel=.7)   # slide catch
    k.barrel(60, 122, 7, 4.6, 'steel', z=B, deep=30)
    # hammer
    k.side([(-46, 18, 2), (-36, 18), (-36, 34), (-43, 44, 4), (-52, 42, 4), (-50, 36, 3)], 7, 'blue', bevel=1.2)
    k.part('Magazine')
    k.side([(-39, -74, 3), (9, -74, 5), (9, -69), (-39, -69)], 25, 'poly', bevel=1.6)
    k.box(-27, 0, -70, -10, 14, 'steel', bevel=1)
    k.part('Bolt')
    sl = k.front([(-12.5, 20.6), (12.5, 20.6), (12.5, 39, 4), (8, 47.5, 5), (-8, 47.5, 5), (-12.5, 39, 4)], -38, 118, 'blue', bevel=1.1)
    k.cut(sl, k.box(30, 62, 33, 60, 14, 'dark', y=-8, bevel=0))
    k.cut(sl, k.turn([(100, 7.6), (140, 7.6)], 'dark', z=B, bevel=0))
    k.box(28, 64, 27, 44, 15, 'steel', bevel=2)
    for s in (-1, 1):
        for i in range(8):
            k.tilt(k.box(-33 + i * 4.4, -31 + i * 4.4, 23, 41, 1.4, 'blue', y=s * 12.6, bevel=.5), -8, -32 + i * 4.4, 32)
    k.box(-8, 26, 33, 36, 1.2, 'steel', y=-12.7, r=1, bevel=.4)
    k.box(-30, 106, 46.6, 48.3, 6, 'park', bevel=.5)
    rs = k.side([(-34, 46), (-22, 46), (-24, 54, 1), (-33, 54, 1)], 15, 'blue', bevel=.7)
    k.cut(rs, k.box(-50, 0, 50, 70, 3.2, 'dark', bevel=0))
    k.side([(94, 46), (110, 46), (108, 53.6, 1), (103, 53.8, 1)], 2.8, 'blue', bevel=.4)
    for y in (-4.2, 4.2):
        k.turn([(-34.4, .9), (-33.4, 1.1)], 'white', y=y, z=51, n=10)
    k.turn([(101.5, .9), (104, 1.1)], 'white', z=51.6, n=10)
    k.part('Body')
    k.at = dict(muzzle=(122, 0, B), sight=(-33, 0, 53.2), front=(104, 0, 53.4), grip='pistol', tilt=0, left=(0, 0, 0, 'Cup'), eject=(45, -12, 44))
    return k


def revolver():
    k = Kit('Revolver')
    B = 50.
    fr = k.side([(-22, 14, 4), (18, 2, 3), (82, 2, 5), (92, 12, 4), (92, 62, 4), (0, 62, 5), (-10, 56, 6), (-26, 34, 8)], 16, 'blue', bevel=2)
    k.cut(fr, k.box(22, 74, 12, 55, 60, 'dark', bevel=0))
    k.side([(-24, 30, 3), (-8, 40), (20, 14), (6, -6), (-16, 2, 4)], 15, 'blue', bevel=1.6)

    k.barrel(88, 206, 9.6, 4.8, 'blue', z=B, n=32, deep=50)
    k.side([(90, 54), (204, 54), (204, 63, 1), (90, 63, 1)], 8, 'blue', bevel=.8)
    k.side([(90, 24, 5), (178, 26, 8), (190, 44, 3), (90, 46)], 12, 'blue', bevel=3)       # rod housing
    for x in range(98, 180, 16):
        for s in (-1, 1):
            k.box(x, x + 8, 57, 60, 1, 'dark', y=s * 4, r=1.4, bevel=.2)
    # sights
    rs = k.box(-4, 8, 61, 68.6, 15, 'blue', r=1, bevel=.7)
    k.cut(rs, k.box(-20, 20, 65, 80, 3.2, 'dark', bevel=0))
    k.side([(172, 62), (203, 62), (199, 68, 1), (194, 69, 1)], 3, 'park', bevel=.5)
    k.box(193, 199, 65.4, 68.6, 3.3, 'red', bevel=.4)
    # hammer, guard, trigger
    k.side([(-24, 36, 3), (-10, 36), (-8, 56, 3), (-18, 66, 4), (-34, 68, 3), (-32, 60, 5), (-20, 54, 5)], 7, 'steel', bevel=1.4)
    k.wire([(8, 0)] + arc(24, -14, 14, 190, 270, 6) + arc(64, -12, 16, 270, 350, 6) + [(84, 5)], 2.2, 'blue', w=5, n=8, smooth=50)
    trigger(k, 57, 5, 'steel', s=1.05)
    k.box(-16, -2, 28, 38, 4, 'steel', y=10, r=3, bevel=1.2)
    k.pin(4, 22, 2.6, -8.8, 8.8, 'steel', n=12)
    k.pin(80, 9, 2.6, -8.8, 8.8, 'steel', n=12)
    # wood grip
    k.loft([(-10, 24, 122, 13, 12, 2.6), (-8, 10, 112, 17, 14.5, 2.5), (-9, -10, 103, 18, 15.5, 2.4), (-14, -34, 101, 18.5, 15.5, 2.4), (-20, -58, 101, 21.5, 16.5, 2.4), (-25, -78, 100, 24.5, 17, 2.5), (-27, -88, 98, 23, 15, 2.6), (-27.6, -91, 98, 20, 12, 2.6)], 'walnut^', smooth=60)
    for s in (-1, 1):
        k.pin(-13, -30, 4, s * 14, s * 16.6, 'brass', n=16)
    # cylinder (turns)
    k.part('Bolt')
    c = k.turn([(26, 19), (28, 21.4), (68, 21.4), (71, 20)], 'blue', z=33, n=48)
    cuts = []
    for a in range(6):
        cuts.append(k.spin(k.turn([(44, .5), (50, 5), (90, 5)], 'dark', z=33 + 24, n=14, bevel=0), a * 60 + 30, 'X', (0, 0, 33)))
        cuts.append(k.spin(k.turn([(60, 5), (90, 5)], 'dark', z=33 + 14, n=16, bevel=0), a * 60, 'X', (0, 0, 33)))
    k.cut(c, *cuts)
    for a in range(6):
        k.spin(k.turn([(24.4, 5.6), (26.2, 5.8), (26.8, 5)], 'brass', z=33 + 14, n=16), a * 60, 'X', (0, 0, 33))
        k.spin(k.turn([(62, 4.8), (64, 4), (66, 2)], 'brass', z=33 + 14, n=14), a * 60, 'X', (0, 0, 33))
    k.turn([(22, 5), (76, 5)], 'steel', z=33, n=14)
    k.part('Body')
    k.at = dict(muzzle=(206, 0, B), sight=(-3, 0, 68), front=(196, 0, 68.4), grip='pistol', tilt=0, left=(0, 0, 0, 'Cup'), eject=(40, -18, 40), axis=(0, 0, 33))
    return k


def machine_pistol():
    k = Kit('MachinePistol')
    B = 50.
    rec = k.front([(-14.5, 13, 2), (14.5, 13, 2), (15.5, 44, 3), (13, 64, 8), (-13, 64, 8), (-15.5, 44, 3)], -40, 150, 'park', bevel=1.4)
    k.cut(rec, k.box(78, 116, 46, 80, 16, 'dark', y=-12, bevel=0))
    k.box(74, 120, 38, 60, 20, 'steel', bevel=2)
    k.box(-46, -38, 14, 62, 27, 'blue', r=4)
    for s in (-1, 1):
        k.box(-30, 146, 38, 41, 1, 'blue', y=s * 15.4, r=1, bevel=.3)
        for x, z in ((-28, 24), (30, 20), (66, 28), (132, 24)):
            k.pin(x, z, 3, s * 13, s * 16.4, 'steel', n=12)
    k.box(2, 20, 26, 32, 3, 'steel', y=16, r=2.5, bevel=.8)
    k.pin(4, 29, 5, 14, 19, 'steel', n=16)
    # magazine well and front grip area
    k.side([(80, 16), (126, 16), (126, -10, 3), (82, -10, 3)], 27, 'park', bevel=1.6)
    # barrel with sleeve
    k.front([(-11, 34, 3), (11, 34, 3), (11, 60, 6), (-11, 60, 6)], 148, 162, 'blue', bevel=1.4)
    k.barrel(150, 232, 7, 4, 'blue', z=B, deep=40)
    k.turn([(214, 8), (216, 9.6), (230, 9.6), (232.6, 8.6), (232.6, 5), (222, 4.6)], 'park', z=B)
    # sights
    k.side([(-34, 62), (-8, 62), (-12, 70, 1), (-32, 70, 1)], 17, 'park', bevel=.8)
    rs = k.box(-30, -22, 68, 78, 14, 'blue', r=1, bevel=.7)
    k.cut(rs, k.box(-60, 0, 73.6, 90, 3, 'dark', bevel=0))
    for s in (-1, 1):
        k.side([(134, 62), (156, 60), (151, 79, 4), (141, 79, 4)], 2.4, 'park', y=s * 7, bevel=.8)
    k.side([(138, 60), (152, 60), (150, 64), (140, 64)], 15, 'park', bevel=.8)
    k.turn([(62, 2), (70, 1.8), (70.4, 1), (77.4, .9)], 'blue', at=146, axis='z', n=10)
    # grip, guard
    k.loft([(-6, 16, 96, 19, 13, 3), (-9, 0, 101, 18.5, 14.5, 2.7), (-14, -24, 103, 19, 15.5, 2.6), (-20, -50, 103, 20.5, 16, 2.6), (-25, -72, 101, 22.5, 16, 2.7), (-27, -84, 99, 22, 14.5, 2.8), (-27.6, -87, 98, 20, 12.5, 2.8)], 'wood^', smooth=60)
    guard(k, 14, 84, 12, 31, w=5.5, r=1.4)
    trigger(k, 60, 9)
    # wire stock, folded out to the rear
    for s in (-1, 1):
        k.wire([(-40, s * 17, 30), (-70, s * 17, 28), (-190, s * 17, 20), (-214, s * 17, 8), (-219, s * 17, -26)], 3, 'steel', n=10)
        k.pin(-30, 30, 7, s * 14, s * 20.5, 'park', n=18)
    k.wire([(-219, -17, -26), (-221, -13, -33), (-221, 13, -33), (-219, 17, -26)], 3, 'steel', n=10)
    k.box(-223, -210, 2, 12, 34, 'park', r=2, bevel=1)
    k.part('Magazine')
    cx, cz, r0, r1 = 348, 8, 229, 261
    out = arc(cx, cz, r1, 176, 206, 12) + arc(cx, cz, r0, 206, 176, 12)
    k.side(out, 20, 'blue', bevel=2)
    for f in (.3, .7):
        for s in (-1, 1):
            k.wire([(x, s * 9.8, z) for x, z in arc(cx, cz, r0 + (r1 - r0) * f, 187, 203, 10)], 1.4, 'blue', w=2.6, n=8, smooth=60)
    k.side(arc(cx, cz, r1 + 2, 206, 207.4, 1) + arc(cx, cz, r0 - 2, 207.4, 206, 1), 23, 'park', bevel=1)
    k.part('Bolt')
    for s in (-1, 1):
        k.turn([(s * 13, 3.4), (s * 19, 3.6), (s * 20, 5.4), (s * 25, 5.4), (s * 26.4, 4.2)], 'steel', z=57, at=124, axis='y', n=16, smooth=60)
    k.part('Body')
    k.at = dict(muzzle=(232, 0, B), sight=(-29, 0, 77), front=(146, 0, 77), grip='pistol', tilt=0, left=(0, 0, 0, 'Cup'), eject=(97, -14, 58))
    return k


# ---------- hand weapons: the handle stands upright in the fist, the cutting side looks to the front ----------
def knife():
    k = Kit('Knife')
    k.loft([(0, 44, 90, 14, 11, 2.4), (0, 40, 90, 14.5, 11.5, 2.4), (0, 22, 90, 13.5, 11, 2.3), (0, 0, 90, 15, 12, 2.3), (0, -22, 90, 13.6, 11.4, 2.3), (0, -44, 90, 14.6, 12, 2.4), (0, -52, 90, 14, 11.6, 2.4)], 'leather', smooth=60)
    for i in range(13):                                       # stacked leather rings
        z = 38 - i * 7
        h = 14.6 + .9 * math.cos((z) / 44 * math.pi * 2)
        k.loft([(0, z, 90, h - .4, 12, 2.4), (0, z + .8, 90, h + .35, 12.5, 2.4), (0, z + 1.6, 90, h - .4, 12, 2.4)], 'dark' if i % 4 == 0 else 'leather', smooth=60)
    k.loft([(0, -52, 90, 15, 12.5, 2.6), (0, -55, 90, 17, 13.5, 2.6), (0, -64, 90, 16, 13, 2.6), (0, -67, 90, 12, 10, 2.6)], 'park', smooth=60)
    k.top([(-20, -9, 7), (-20, 9, 7), (30, 8, 7), (30, -8, 7)], 44, 50, 'park', bevel=1.6)
    # clip point blade, ground on both sides: the edge is at the front (+x)
    n, V, F = 26, [], []
    for i in range(n + 1):
        z = 50 + 178 * i / n
        t = i / n
        back = -13 + (0 if t < .62 else 25.5 * ((t - .62) / .38) ** 1.5)
        front = 15.5 - 3 * max(0, t - .1) * 0 - (0 if t < .55 else 3.2 * ((t - .55) / .45) ** 2.4)
        front = max(front, back + .2)
        w = 2.5 * (1 - .75 * max(0, t - .6) / .4)
        mid = back + (front - back) * .52
        V += [(back, w * .75, z), (mid, w, z), (front, .12, z), (front, -.12, z), (mid, -w, z), (back, -w * .75, z)]
    for i in range(n):
        F += [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for j in range(6)]
    F += [tuple(range(6)), tuple(range(n * 6, n * 6 + 6))]
    b = k.put(V, F, 'steel', smooth=12)
    tool = [k.box(-8, -2.5, 62, 150, 1.6, 'dark', y=s * 3, r=2.6, bevel=0) for s in (-1, 1)]
    k.cut(b, *tool)
    for i in range(9):                                        # saw back
        k.side([(-13.6, 60 + i * 6), (-15.8, 61 + i * 6), (-13, 65.6 + i * 6), (-11, 63 + i * 6)], 3, 'steel', bevel=.3, seg=1)
    k.at = dict(muzzle=(0, 0, 228), grip='fist', tilt=0, left=None)
    return k


def crowbar():
    k = Kit('Crowbar')
    r = 9.4
    hook = [(0, -120), (0, 0), (0, 200), (0, 420)] + arc(46, 420, 46, 180, 20, 14) + [(92, 420), (97, 400)]
    k.wire(hook, r, 'red', n=6, smooth=30, bevel=1.6)
    # claw: flat, split
    c = k.side([(86, 414, 4), (104, 412, 3), (116, 376, 2), (118, 352), (114, 352), (99, 380, 8)], 27, 'red', bevel=1.4)
    k.cut(c, k.spin(k.top([(80, 0), (124, 5), (124, -5)], 300, 392, 'dark', bevel=0), 0, 'Z'))
    k.side([(110, 370), (117.6, 370), (118.6, 348), (116, 348)], 27.6, 'steel', bevel=.4)
    # chisel end
    k.side([(-9, -112, 3), (9, -112, 3), (4, -160, 4), (-8, -196), (-11, -196), (-12, -150, 5)], 21, 'red', bevel=1.6)
    k.side([(-11.8, -180), (-4.4, -180), (-8.4, -198), (-11, -198)], 21.6, 'steel', bevel=.4)
    for i in range(7):                                        # tape where the hand goes
        k.wire([(0, 0, -46 + i * 14), (0, 0, -33.5 + i * 14)], 10.9, 'strap', n=6, bevel=1)
    k.at = dict(muzzle=(60, 0, 460), grip='fist', tilt=0, left=None)
    return k


def axe():
    k = Kit('Axe')
    st = [(-8, -176, 90, 17, 13, 2.4), (-9, -170, 90, 20, 14, 2.4), (-6, -140, 88, 18, 13.5, 2.3), (0, -80, 88, 16, 13, 2.3), (0, 0, 90, 15.5, 12.8, 2.3), (-2, 120, 91, 16, 12.6, 2.3), (-2, 300, 90, 17, 12, 2.4), (0, 430, 90, 19, 11.5, 2.6), (0, 512, 90, 18.5, 11, 2.8)]
    k.loft(st, 'ash^', smooth=60)
    # head: eye, blade to the front, pick to the back
    k.side([(-26, 418, 6), (26, 416, 5), (28, 498, 5), (-26, 498, 6)], 34, 'red', bevel=4, seg=3)
    blade = []
    for x, lo, hi, w in ((22, 418, 498, 15), (50, 414, 500, 10), (86, 402, 508, 5.4), (112, 390, 516, 3), (124, 384, 520, 1.8)):
        blade.append((x, (lo + hi) / 2, 0, (hi - lo) / 2, w, 6))
    k.loft(blade, 'red', n=36, smooth=34)
    k.loft([(119, 452, 0, 67.6, 2.2, 7), (136, 452, 0, 71, .25, 7)], 'steel', n=36, smooth=30)
    k.loft([(-22, 460, 0, 24, 13, 4), (-60, 456, 0, 15, 8.5, 4), (-104, 446, 4, 7, 4.5, 4), (-126, 440, 6, 2, 1.6, 3)], 'red', n=24, smooth=34)
    k.loft([(-108, 445, 4, 6.7, 4.4, 4), (-130, 439, 6, 1.2, 1, 3)], 'steel', n=20)
    k.top([(-14, -3), (14, -3), (14, 3), (-14, 3)], 508, 516, 'steel', bevel=1)
    for i in range(9):
        k.loft([(-1, -44 + i * 11, 90, 16.4, 13.8, 2.3), (-1, -42 + i * 11, 90, 17.4, 14.8, 2.3), (-1, -35 + i * 11, 90, 17.4, 14.8, 2.3), (-1, -33.5 + i * 11, 90, 16.4, 13.8, 2.3)], 'strap', smooth=60)
    k.at = dict(muzzle=(60, 0, 500), grip='fist', tilt=0, left=None)
    return k


from snipers import heavy_sniper, marksman, sniper  # noqa: E402  (they use the helpers above)
