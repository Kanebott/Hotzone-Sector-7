"""The three sniper rifles, in the same way as the weapons in guns.py (which loads this file at its end)."""
import math
from kit import Kit, arc, bake_modifiers, R
from guns import guard, trigger


def slot(x0, x1, z0, z1):
    """long hole with cut corners"""
    c = (z1 - z0) * .32
    return [(x0, z0 + c), (x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c)]


def rail(k, x0, x1, z, w=21, base=None):
    """toothed rail; z = its top"""
    k.front([(-w / 2 + 3, z - 10), (w / 2 - 3, z - 10), (w / 2 - 3, z - 7), (w / 2, z - 5), (w / 2 - 2.6, z - 2.9), (-w / 2 + 2.6, z - 2.9), (-w / 2, z - 5), (-w / 2 + 3, z - 7)], x0, x1, 'park', bevel=.5, seg=1)
    n = int((x1 - x0) // 10)
    for i in range(n):
        x = x0 + (x1 - x0 - n * 10) / 2 + i * 10
        k.front([(-w / 2 + 2.6, z - 3.2), (w / 2 - 2.6, z - 3.2), (w / 2 - 3.2, z), (-w / 2 + 3.2, z)], x + 2.4, x + 7.6, 'park', bevel=0)


def flip(k, x, z, front):
    """low folding sight on a rail of height z; returns the point it aims with"""
    k.box(x - 11, x + 11, z - 5, z + 6, 24, 'poly', r=2, bevel=1)
    k.pin(x, z + 3, 2.6, -14, 14, 'steel', n=12)
    if front:
        for s in (-1, 1):
            k.side([(x - 5, z + 4), (x + 5, z + 4), (x + 3, z + 24, 3), (x - 3, z + 24, 3)], 2.4, 'poly', y=s * 8, bevel=.6)
        k.turn([(z + 4, 2.2), (z + 13, 2), (z + 13.4, 1), (z + 21, .9)], 'blue', at=x, axis='z', n=10)
        return x, 0, z + 21
    b = k.box(x - 3, x + 3, z + 4, z + 25, 19, 'poly', r=1.5, bevel=.7)
    k.cut(b, k.box(x - 9, x + 9, z + 21, z + 40, 3, 'dark', bevel=0), k.box(x - 9, x + 9, z + 9, z + 15, 9, 'dark', bevel=0))
    return x, 0, z + 21.2


def pistol_grip(k, mat, dx=0., dz=0., w=1.):
    st = [(10, 13, 96, 23, 13.5, 3), (6, -2, 101, 21, 14, 2.8), (0, -24, 105, 20.5, 14.8, 2.7), (-8, -48, 106, 22, 15.3, 2.7), (-16, -72, 104, 24.5, 15.6, 2.8), (-20, -85, 100, 25, 15, 3), (-20.8, -88.5, 98, 23, 13, 3)]
    k.loft([(x + dx, z + dz, t, h, q * w, e) for x, z, t, h, q, e in st], mat, smooth=60)


def fluted(k, x0, x1, r, bore, z, mat='blue', f0=None, f1=None, n=6, deep=60):
    b = k.barrel(x0, x1, r, bore, mat, z=z, deep=deep, n=36)
    cuts = [k.spin(k.turn([(f0, .4), (f0 + 14, r * .27), (f1 - 14, r * .27), (f1, .4)], mat, z=z + r + r * .06, n=10, bevel=0), a * 360 / n + 30, 'X', (0, 0, z)) for a in range(n)]
    return k.cut(b, *cuts)


def pad(k, x, z0, z1, w):
    """ribbed rubber butt pad, its front at x"""
    k.side([(x - 24, z0 + 2, 9), (x, z0, 2), (x, z1, 2), (x - 20, z1 - 1, 9)], w, 'strap', bevel=4, seg=3)
    n = int((z1 - z0 - 24) // 13)
    for i in range(n):
        k.box(x - 25.6, x - 20, z0 + 14 + i * 13, z0 + 20 + i * 13, w - 10, 'dark', bevel=.8, seg=1)


# ---------- semi-automatic, long wooden handguard, open thumbhole stock ----------
def marksman():
    k = Kit('MarksmanRifle')
    B = 53.
    rec = k.side([(-30, 14, 3), (92, 10), (104, 6, 2), (196, 6, 2), (206, 12), (252, 14, 2), (252, 50), (212, 55), (-30, 55, 4)], 34, 'park', bevel=1.6)
    k.cut(rec, k.box(84, 176, 44, 90, 12, 'dark', y=-15.5, bevel=0))
    k.box(82, 178, 45, 67, 23, 'steel', bevel=2)
    for s in (-1, 1):
        k.side([(108, 15, 5), (192, 15, 5), (188, 32, 5), (112, 32, 5)], 1.6, 'park', y=s * 17.3, bevel=.6)
        for x, z in ((236, 24), (242, 42), (222, 34), (-20, 26), (-14, 44), (8, 20), (60, 24), (88, 26)):
            k.pin(x, z, 3.1, s * 15, s * 18.2, 'blue', n=12)
    # safety lever
    k.side([(20, 26, 5), (36, 24, 5), (124, 36, 3), (124, 43, 3), (38, 40, 5), (22, 40, 6)], 1.6, 'blue', y=-18.8, bevel=.5)
    k.pin(29, 32, 6.5, -21, -16, 'blue')
    k.box(114, 122, 37.5, 42, 5, 'blue', y=-20.6, r=1.5, bevel=.6)
    # smooth cover, stepped at the back, with a low rail for optics
    prof = [(-16, 50), (-16, 62, 8), (-11.5, 73, 10), (0, 77, 24), (11.5, 73, 10), (16, 62, 8), (16, 50)]
    cov = k.front(prof, -24, 208, 'blue', bevel=1.)
    k.cut(cov, k.box(80, 178, 40, 67, 14, 'dark', y=-15.4, bevel=0))
    big = [(-17, 52), (-17, 62.4, 8), (-12.2, 74, 10), (0, 78.2, 24), (12.2, 74, 10), (17, 62.4, 8), (17, 52)]
    for x in (10, 24, 188):
        k.front(big, x, x + 6, 'blue', bevel=1.4)
    k.box(-33, -23, 50, 71, 15, 'blue', r=3)
    rail(k, 44, 174, 87)
    # side rail on the left
    k.side([(24, 22), (120, 22), (112, 34), (32, 34)], 5, 'park', y=19, bevel=1)
    for x in (44, 72, 100):
        k.pin(x, 28, 2.6, 20, 22.6, 'steel', n=12)
    k.side([(246, 24, 4), (290, 26), (290, 60), (246, 60)], 30, 'park', bevel=1.4)
    # rear sight, higher than the rail
    k.side([(212, 40), (292, 40), (292, 72, 3), (276, 84, 4), (212, 88, 2)], 26, 'park', bevel=1.4)
    k.side([(214, 86), (276, 82), (278, 90, 2), (216, 103, 2)], 16, 'blue', bevel=.7)
    leaf = k.box(211, 219, 88, 110, 18, 'blue', r=1, bevel=.6)
    k.cut(leaf, k.box(200, 230, 105, 120, 2.6, 'dark', bevel=0))
    k.box(240, 250, 87, 98, 21, 'blue', bevel=1)
    # handguard: two halves with cooling slots
    lo = k.stock([(290, 57.6, 22, 21), (320, 57.6, 18.5, 23.5), (400, 57.6, 21, 22.5), (480, 57.6, 27, 19.5), (536, 57.6, 32, 17)], 'wood', e=3.2)
    up = k.stock([(291, 87, 58.4, 17.5), (330, 89, 58.4, 19.5), (420, 86, 58.4, 18.5), (535, 79, 58.4, 15.5)], 'wood', e=2.8)
    for i in range(6):
        x = 312 + i * 36
        k.cut(up, k.side([(x, 64, 3), (x + 23, 64, 3), (x + 23, 70.6, 3), (x, 70.6, 3)], 80, 'dark', bevel=0))
    for i in range(4):
        x = 366 + i * 36
        k.cut(lo, k.side([(x, 42, 3), (x + 22, 42, 3), (x + 22, 48, 3), (x, 48, 3)], 80, 'dark', bevel=0))
    k.rod(300, 530, 11, 'dark', z=64)
    k.front([(-19, 24, 5), (19, 24, 5), (19, 60), (14, 88, 7), (-14, 88, 7), (-19, 60)], 286, 295, 'park', bevel=1.2)
    k.front([(-16, 30, 5), (16, 30, 5), (16, 60), (12, 81, 7), (-12, 81, 7), (-16, 60)], 534, 546, 'park', bevel=1.4)
    # barrel, gas block, front sight, long slotted flash hider
    k.barrel(240, 770, 8.4, 4., 'blue', z=B)
    k.turn([(540, 12.4), (560, 12), (566, 9)], 'blue', z=B)
    k.rod(540, 588, 8, 'blue', z=74)
    k.side([(572, 38, 3), (606, 38, 3), (608, 60, 4), (598, 84, 5), (576, 84, 4), (570, 60)], 20, 'park', bevel=2)
    k.pin(590, 76, 3.4, -13, 13, 'steel', n=12)
    x = 676
    k.side([(x - 10, 40, 3), (x + 32, 40, 3), (x + 32, 62, 4), (x + 22, 80, 3), (x + 2, 80, 4), (x - 10, 62, 4)], 19, 'park', bevel=2)
    for s in (-1, 1):
        k.side([(x + 1, 76), (x + 25, 76), (x + 20, 110, 5), (x + 7, 110, 5)], 2.6, 'park', y=s * 8, bevel=.8)
    k.turn([(78, 3), (94, 2.6), (94.4, 1.1), (107.4, .95)], 'blue', at=x + 13, axis='z', n=12)
    fh = k.turn([(738, 10.6), (741, 12.6), (752, 12.6), (756, 11), (806, 11.4), (808, 10.4), (808, 7), (758, 6.4)], 'park', z=B, n=30)
    k.cut(fh, *[k.spin(k.box(764, 798, B + 4, B + 20, 4.6, 'dark', bevel=0), a * 72, 'X', (0, 0, B)) for a in range(5)])
    # grip, guard
    pistol_grip(k, 'wood^')
    guard(k, 26, 106, 12, 32)
    trigger(k, 60, 10)
    k.wire([(106, 12), (110, 0), (105, -15), (110, -21)], 1.8, 'blue', w=6, n=8)
    # stock: one wooden frame with a big opening behind the grip
    st = k.side([(-24, 51, 4), (-14, 8, 6), (-22, -52, 8), (-60, -58, 16), (-190, -80, 60), (-288, -96, 6), (-288, 42, 6), (-190, 45, 60), (-90, 49, 60)], 31, 'wood', bevel=0)
    k.cut(st, k.side([(-53, 28, 13), (-58, -28, 16), (-150, -45, 60), (-252, -62, 14), (-256, 20, 14), (-150, 24, 80)], 80, 'wood', bevel=0))
    st['bevel'], st['seg'], st['smooth'] = 8., 4, 50
    k.side([(-298, -97, 5), (-286, -97), (-286, 43), (-298, 41, 6)], 34, 'park', bevel=2)
    k.box(-299.6, -296, -44, -14, 16, 'steel', r=5, bevel=.6)
    # cheek rest with two clamps
    k.stock([(-262, 50, 36, 14), (-256, 58, 32, 17.6), (-190, 62, 32, 18.4), (-112, 60, 36, 17.6), (-100, 54, 40, 14)], 'leather', e=3.6)
    for x in (-222, -146):
        k.front([(-19.4, 26, 4), (19.4, 26, 4), (19.6, 56, 6), (14, 63.4, 6), (-14, 63.4, 6), (-19.6, 56, 6)], x, x + 9, 'park', bevel=1.2)
    k.wire([(-262, -9, -90), (-262, -9, -101), (-262, 9, -101), (-262, 9, -90)], 1.8, 'steel', n=8)
    k.wire(arc(560, 36, 8, -200, 20, 8), 1.6, 'steel', n=8, y=8)
    # charging handle
    k.part('Bolt')
    k.box(92, 174, 54, 65, 6, 'steel', y=-13, r=2, bevel=1)
    k.turn([(-40, 2.5), (-38, 5.2), (-26, 5.4), (-20, 4), (-13, 4)], 'steel', z=59, at=164, axis='y', n=16, smooth=60)
    # ten rounds: short, wide, ribbed
    k.part('Magazine')
    k.side([(110, 20), (192, 20), (184, -52, 5), (178, -58, 3), (98, -50, 4), (100, -40, 3)], 25, 'blue', bevel=2.2)
    for s in (-1, 1):
        for i in range(4):
            x = 118 + i * 17
            k.wire([(x + 1, s * 12.4, 2), (x - 4, s * 12.4, -41)], 1.7, 'blue', w=3.4, n=8, smooth=60)
        k.wire([(108, s * 12.4, -8), (184, s * 12.4, -13)], 1.5, 'blue', w=2.6, n=8, smooth=60)
    k.side([(94, -48, 3), (180, -56, 3), (179, -63, 3), (93, -55, 3)], 28, 'park', bevel=1.3)
    k.part('Body')
    k.at = dict(muzzle=(808, 0, B), sight=(213, 0, 105.8), front=(x_front(676), 0, 106.6), grip='pistol', tilt=0, left=(372, 0, 20, 'Support'), eject=(130, -18, 58))
    return k


def x_front(x):
    return x + 13


# ---------- modern bolt action in a metal chassis ----------
def sniper():
    k = Kit('SniperRifle')
    B, top = 57., 86.
    # action
    rec = k.turn([(22, 14), (24, 17), (246, 17), (250, 15)], 'blue', z=B, n=32)
    k.cut(rec, k.box(96, 190, B - 6, B + 14, 40, 'dark', y=-16, bevel=0))
    k.box(94, 192, 42, 52, 14, 'steel', bevel=1)
    k.box(26, 248, 66, 77, 16, 'blue', bevel=1.2)
    rail(k, 24, 548, top)
    # chassis
    ch = k.side([(-34, 52), (-34, 20, 5), (-6, 11, 8), (102, 9), (108, -2, 3), (200, -2, 3), (212, 16, 8), (262, 24), (262, 52)], 38, 'tan', bevel=2.4, seg=3)
    for s in (-1, 1):
        k.cut(ch, k.side([(-20, 30, 4), (64, 24, 4), (70, 40, 4), (-20, 42, 4)], 4, 'tan', y=s * 19, bevel=0))
        k.cut(ch, k.side([(116, 8, 4), (190, 8, 4), (196, 24, 4), (116, 24, 4)], 4, 'tan', y=s * 19, bevel=0))
        for x, z in ((-26, 28), (84, 20), (84, 42), (208, 32), (244, 34), (244, 46)):
            k.pin(x, z, 3.4, s * 17, s * 20, 'dark', n=6)
    k.pin(20, 34, 5, 17, 24, 'park', n=18)                   # safety
    k.box(18, 34, 32, 37, 3, 'park', y=22, r=2, bevel=.8)
    # eight sided handguard, open at the front, slots all round
    g = [(-14, 25, 2), (14, 25, 2), (23.5, 36, 2), (23.5, 62, 2), (15, 77, 2), (-15, 77, 2), (-23.5, 62, 2), (-23.5, 36, 2)]
    hg = k.front(g, 256, 550, 'tan', bevel=0)
    m = hg.modifiers.new('bevel', 'BEVEL')                    # before the holes: afterwards it tears the mesh
    m.width, m.segments, m.limit_method, m.angle_limit = 1.4, 2, 'ANGLE', R(32)
    bake_modifiers(hg)
    k.cut(hg, k.turn([(300, 16.5), (580, 16.5)], 'dark', z=B - 4, n=32, bevel=0))
    for i in range(6):
        x = 272 + i * 45
        k.cut(hg, k.side(slot(x, x + 33, 45, 53), 80, 'dark', bevel=0))
        k.cut(hg, k.top(slot(x, x + 33, -4, 4), 10, 36, 'dark', bevel=0))
        for s in (-1, 1):                                     # on the slanted sides
            t = k.side(slot(x + 6, x + 27, -3, 3), 14, 'dark', bevel=0)
            k.spin(t, -s * 30, 'X')
            k.cut(hg, k.move(t, y=s * 20, z=70))
    k.front([(-15, 23.6, 2), (15, 23.6, 2), (25, 35.4, 2), (25, 62.6, 2), (16, 78.4, 2), (-16, 78.4, 2), (-25, 62.6, 2), (-25, 35.4, 2)], 254, 264, 'park', bevel=1.2)
    # barrel with flutes, slim brake
    k.turn([(246, 16), (300, 15.6), (330, 12.6)], 'blue', z=B, n=32)
    fluted(k, 300, 812, 11.4, 4.6, B, 'blue', 566, 750)
    br = k.turn([(796, 12), (798, 14), (868, 14), (871, 12.4), (871, 6), (802, 5.4)], 'park', z=B, n=32)
    k.cut(br, *[k.side([(x, B - 7, 2), (x + 11, B - 7, 2), (x + 17, B + 7, 2), (x + 6, B + 7, 2)], 60, 'dark', bevel=0) for x in (806, 828)], k.box(850, 860, B + 5, B + 20, 6, 'dark', bevel=0))
    # grip, guard, trigger
    pistol_grip(k, 'poly')
    for i in range(6):
        z = -8 - i * 11
        x = 2 + (z + 8) * .28
        for s in (-1, 1):
            k.wire([(x - 11, s * 15.2, z), (x + 10, s * 15.2, z)], .9, 'poly', n=6)
    k.wire([(22, 11)] + arc(41, -8, 15, 180, 270, 6) + arc(88, -8, 15, 270, 350, 6) + [(105, 2)], 2, 'tan', w=7, n=8, smooth=50)
    trigger(k, 60, 9)
    k.box(103, 109, -14, 0, 14, 'park', r=2, bevel=1)         # magazine catch
    # folding stock: hinge, frame, cheek piece, pad
    k.box(-52, -30, 18, 52, 32, 'park', r=4, bevel=2)
    k.turn([(16, 5), (18, 7), (52, 7), (54, 5)], 'steel', at=-46, y=15, axis='z', n=20)
    fr = k.side([(-50, 50, 4), (-50, 20, 4), (-92, 14, 20), (-168, 2, 24), (-196, -62, 10), (-276, -70, 5), (-276, 50, 5)], 30, 'tan', bevel=0)
    k.cut(fr, k.side([(-104, 32, 7), (-104, 25, 7), (-178, 14, 14), (-186, 32, 7)], 80, 'dark', bevel=0), k.side([(-206, 32, 7), (-200, 6, 14), (-210, -46, 8), (-258, -52, 7), (-258, 32, 7)], 80, 'dark', bevel=0))
    fr['bevel'], fr['seg'] = 3., 3
    for x in (-128, -222):
        k.turn([(44, 4.4), (70, 4.4)], 'steel', at=x, axis='z', n=14)
    k.stock([(-256, 68, 57, 11), (-248, 78, 56, 16), (-180, 81, 56, 17.5), (-104, 78, 56, 16), (-96, 68, 58, 11)], 'poly', e=2.6)
    k.pin(-222, 42, 7, -21, -14, 'dark', n=10), k.pin(-240, -30, 6, -20, -14, 'dark', n=10)
    k.box(-284, -274, -72, 52, 33, 'park', r=4, bevel=2)
    pad(k, -284, -80, 60, 37)
    for s in (-1, 1):                                         # sling sockets
        k.pin(-190, 41, 7, s * 13, s * 16.2, 'steel', n=18), k.pin(-190, 41, 4.4, s * 15, s * 16.6, 'dark', n=14)
    # folding sights
    a, b = flip(k, 42, top, False), flip(k, 530, top, True)
    # bolt
    k.part('Bolt')
    k.rod(26, 196, 9.6, 'steel', z=B, c=1.5)
    for q in range(4):                                        # spiral grooves
        k.spin(k.box(100, 188, B + 8.8, B + 10.6, 2.4, 'steel', bevel=.4), q * 90 + 20, 'X', (0, 0, B))
    k.turn([(-20, 8), (-17, 11.6), (16, 12.6), (20, 11), (26, 9.6)], 'park', z=B, n=28)
    for q in range(12):
        k.spin(k.box(-15, 2, B + 11, B + 12.8, 2.2, 'park', bevel=.5), q * 30, 'X', (0, 0, B))
    for prof, m in (([(-60, 4), (-59, 4.6), (-9, 5.4)], 'steel'), ([(-92, 4.6), (-90, 8), (-82, 10.4), (-68, 10.4), (-60, 8.4), (-56, 5.4)], 'poly')):
        k.move(k.spin(k.turn(prof, m, at=76, axis='y', n=20, smooth=60), 24, 'X'), z=B)
    k.part('Magazine')
    k.side([(114, 10), (192, 10), (188, -58, 5), (108, -52, 5)], 26, 'poly', bevel=2.4)
    for s in (-1, 1):
        for i in range(3):
            k.wire([(122, s * 13, -8 - i * 13), (180, s * 13, -11 - i * 13)], 1.3, 'poly', w=2.6, n=8, smooth=60)
    k.side([(104, -50, 3), (190, -57, 3), (189, -65, 4), (103, -58, 4)], 30, 'strap', bevel=1.6)
    k.part('Body')
    k.at = dict(muzzle=(871, 0, B), sight=a, front=b, grip='pistol', tilt=0, left=(372, 0, 25, 'Support'), eject=(146, -19, 60))
    return k


# ---------- .50 against vehicles, and everything else ----------
def heavy_sniper():
    k = Kit('HeavySniper')
    B, top = 62., 102.
    # upper: one long folded steel housing
    body = [(-22, 34, 3), (22, 34, 3), (25, 44, 3), (25, 78, 5), (16, 92, 5), (-16, 92, 5), (-25, 78, 5), (-25, 44, 3)]
    up = k.front(body, -262, 300, 'park', bevel=1.8)
    k.cut(up, k.side([(110, 52, 4), (214, 52, 4), (214, 78, 4), (110, 78, 4)], 20, 'dark', y=-24, bevel=0))
    k.box(108, 216, 50, 80, 32, 'steel', r=3, bevel=2)
    k.pin(196, 70, 4, -19, -15.5, 'blue', n=14)
    # guard round the barrel with slots
    hg = k.front([(-20, 33, 3), (20, 33, 3), (24, 42, 3), (24, 78, 5), (15, 91, 5), (-15, 91, 5), (-24, 78, 5), (-24, 42, 3)], 296, 500, 'park', bevel=1.1, seg=1)
    k.cut(hg, k.turn([(330, 17.5), (520, 17.5)], 'dark', z=B, n=32, bevel=0))
    for i in range(6):
        x = 314 + i * 30
        k.cut(hg, k.side(slot(x, x + 20, 65, 75), 80, 'dark', bevel=0))
        if i < 5:
            k.cut(hg, k.side(slot(x + 15, x + 35, 47, 56), 80, 'dark', bevel=0))
    k.front([(-21, 31.6, 3), (21, 31.6, 3), (26.4, 42, 3), (26.4, 78.6, 5), (16.6, 93, 5), (-16.6, 93, 5), (-26.4, 78.6, 5), (-26.4, 42, 3)], 292, 304, 'blue', bevel=1.4)
    rail(k, -30, 486, top)
    for s in (-1, 1):
        for x in (-236, -190, -120, -60, 0, 60, 250, 280):
            k.pin(x, 84 if x < 100 else 42, 3.2, s * (20 if x < 100 else 23), s * (24.4 if x < 100 else 26.6), 'blue', n=8)
        k.box(-226, 92, 57, 62, 2.4, 'park', y=s * 25, bevel=.8, seg=1)     # pressed rib
    # lower with the deep magazine well
    k.side([(-70, 38), (-70, 22, 6), (-34, 10, 8), (96, 8, 3), (102, -14, 4), (222, -14, 5), (262, 24, 10), (300, 32), (300, 38)], 42, 'blue', bevel=2.6, seg=3)
    for s in (-1, 1):
        k.side([(116, -4, 5), (208, -4, 5), (232, 22, 6), (116, 22, 5)], 2.4, 'blue', y=s * 21.4, bevel=.9, seg=1)
        for x, z in ((-52, 28), (76, 18), (14, 26), (270, 34)):
            k.pin(x, z, 4.2, s * 20, s * 23.4, 'steel', n=16)
    k.pin(34, 24, 6, 20, 26, 'park', n=18), k.box(30, 50, 21, 27, 3, 'park', y=25, r=2.4, bevel=.8)
    # barrel and arrow head brake
    k.turn([(494, 18), (514, 18), (524, 15.6)], 'blue', z=B, n=36)
    fluted(k, 480, 872, 14.6, 7, B, 'blue', 548, 800, 8, 56)
    out = [(858, -17), (866, -17), (858, -37, 2), (876, -37, 2), (894, -19), (888, -37, 2), (908, -37, 2), (932, -20, 2), (948, -18, 3)]
    a = k.top(out + [(x, -y, *r) for x, y, *r in out[::-1]], B - 18, B + 18, 'park', bevel=0)
    k.cut(a, k.turn([(850, 8), (960, 8)], 'dark', z=B, n=28, bevel=0))
    a['bevel'], a['seg'] = 1.6, 1
    for z in (B - 18, B + 18):
        for x in (872, 902):
            k.turn([(z - 1.6, 4), (z + 1.6, 4)], 'steel', at=x, axis='z', n=6)
    k.rod(840, 860, 17.4, 'park', z=B, c=2)
    # grip, guard, trigger
    pistol_grip(k, 'poly', -4, -1, 1.03)
    guard(k, 22, 100, 10, 33, w=7, r=1.6)
    trigger(k, 58, 8)
    # butt: the housing ends in a rear grip with an opening
    bt = k.side([(-258, 88, 4), (-150, 40), (-150, 34, 8), (-206, 18, 16), (-232, -46, 9), (-292, -56, 6), (-292, 88, 6)], 34, 'park', bevel=0)
    k.cut(bt, k.side([(-222, 24, 8), (-244, -30, 8), (-272, -34, 7), (-272, 24, 8)], 80, 'dark', bevel=0))
    bt['bevel'] = 3.
    k.stock([(-244, 96, 84, 12), (-236, 103, 82, 19), (-160, 104, 82, 20), (-84, 103, 82, 19), (-76, 96, 84, 12)], 'poly', e=2.8)
    pad(k, -290, -62, 92, 44)
    k.wire([(-120, 12, 34), (-120, 14, 22), (-120, -14, 22), (-120, -12, 34)], 2, 'steel', n=8)
    # bipod folded to the front
    k.box(448, 482, 16, 35, 34, 'park', r=4, bevel=2)
    k.pin(464, 24, 6, -27, 27, 'steel', n=12)
    for s in (-1, 1):
        k.wire([(462, s * 23, 24), (560, s * 23, 21), (600, s * 23, 20)], 7, 'blue', n=9)
        k.wire([(596, s * 23, 20), (720, s * 23, 16.4)], 4.6, 'steel', n=9)
        for x in (610, 626, 642, 658, 674):
            k.rod(x, x + 4, 5.8, 'steel', y=s * 23, z=20 - (x - 596) * .029, n=9)
        k.rod(588, 606, 8.6, 'park', y=s * 23, z=20, n=12)
        k.side([(714, 24, 3), (730, 26, 3), (744, 6, 3), (738, 2, 2), (716, 8, 4)], 13, 'strap', y=s * 23, bevel=2, seg=1)
    # sights
    a, b = flip(k, -12, top, False), flip(k, 466, top, True)
    k.part('Bolt')
    k.box(150, 204, 60, 70, 9, 'steel', y=-20, r=2, bevel=1.4)
    k.turn([(-52, 3.6), (-50, 7), (-36, 7.6), (-30, 5.4), (-20, 5.4)], 'steel', z=65, at=186, axis='y', n=18, smooth=60)
    k.part('Magazine')
    k.side([(110, 4), (212, 4), (206, -84, 5), (102, -76, 5)], 34, 'park', bevel=2.6)
    for s in (-1, 1):
        for i in range(3):
            x = 128 + i * 28
            k.wire([(x, s * 16.8, -20), (x - 4, s * 16.8, -68)], 1.8, 'park', w=4.4, n=8, smooth=60)
    k.side([(98, -74, 3), (208, -83, 3), (207, -92, 4), (97, -83, 4)], 38, 'blue', bevel=1.8)
    k.part('Body')
    k.at = dict(muzzle=(948, 0, B), sight=a, front=b, grip='pistol', tilt=0, left=(372, 0, 33, 'Support'), eject=(162, -26, 66))
    return k
