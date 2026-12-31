"""Weapon attachments in millimetres. Origin = the point that touches the gun: X towards the muzzle, Y left, Z up.
Optic: middle of its foot. Muzzle: the end of the barrel on the bore line. Foregrip: middle of its clamp, hangs down. Tactical: clamp on the left side."""
import math
import numpy as np
from bench import kit
from kit import Kit, arc, R


def foot(k, L, z=0, w=24):
    k.side([(-L / 2, z), (L / 2, z), (L / 2 - 3, z + 11, 2), (-L / 2 + 3, z + 11, 2)], w, 'park', bevel=1.2)
    for x in (-L / 2 + 13, L / 2 - 13):
        k.pin(x, z + 5.5, 5, w / 2 - 1, w / 2 + 7, 'steel', n=6)


def red_dot():
    k = Kit('RedDot')
    foot(k, 60)
    k.rod(-34, 34, 22, 'poly', z=36, c=2.5), k.rod(-37, -30, 23.4, 'dark', z=36, c=1), k.rod(28, 38, 23.8, 'dark', z=36, c=1)
    for x, m in ((-37.4, 'ruby'), (37.6, 'lens')):
        k.rod(x - .7, x + .7, 18, m, z=36, c=.2)
    k.turn([(56, 9), (60, 11), (68, 11), (70, 9)], 'poly', at=0, axis='z', n=20), k.turn([(20, 9), (30, 10.5), (33, 9)], 'poly', at=0, z=36, axis='y', n=20)
    k.box(-16, 16, 9, 20, 18, 'poly', bevel=2)
    return k


def scope():
    k = Kit('Scope')
    foot(k, 96)
    Z = 44
    k.turn([(-150, 19), (-148, 21), (-104, 21), (-88, 14), (54, 14), (82, 23), (134, 23), (136, 21)], 'park', z=Z, smooth=30), k.turn([(-160, 19), (-157, 22.5), (-140, 22.5), (-138, 20)], 'dark', z=Z, smooth=25)
    for x in (-34, 30):
        k.rod(x - 9, x + 9, 18, 'blue', z=Z, c=2), k.box(x - 9, x + 9, 6, 32, 22, 'park', bevel=1.5)
    k.turn([(Z + 10, 11), (Z + 24, 11), (Z + 25, 13), (Z + 34, 13), (Z + 36, 11)], 'dark', at=-2, axis='z', n=20, smooth=25), k.turn([(10, 11), (22, 11), (23, 13), (32, 13), (34, 11)], 'dark', at=-2, z=Z, axis='y', n=20, smooth=25)
    k.rod(135.6, 136.6, 19, 'lens', z=Z, c=.2), k.rod(-161, -160, 16, 'lens', z=Z, c=.2)
    return k


def suppressor():
    k = Kit('Suppressor')
    k.turn([(-30, 12), (-28, 19), (-8, 21), (-6, 22), (164, 22), (168, 20), (168, 6), (150, 5)], 'park', n=36, smooth=30)
    for x in (4, 14, 134, 144):
        k.turn([(x, 22), (x + 1, 22.7), (x + 4, 22.7), (x + 5, 22)], 'blue', n=36)
    return k


def oilcan():
    """home-made: an oil filter, a hose clamp, tape"""
    k = Kit('OilCan')
    k.turn([(-34, 13), (-30, 16), (-2, 16), (2, 24), (6, 32), (12, 34), (112, 34), (117, 31), (118, 20), (112, 16), (112, 6)], 'red', n=36, smooth=32)
    for x in (30, 58, 86):
        k.turn([(x - 4, 34), (x, 35.6), (x + 4, 34)], 'red', n=36)
    k.turn([(-26, 17), (-26, 18), (-15, 18), (-15, 17)], 'steel'), k.box(-25, -16, 16, 26, 12, 'steel', r=2)
    k.turn([(-12, 17), (-11, 18.5), (-2, 18), (0, 17)], 'green')
    return k


def brake():
    k = Kit('Brake')
    o = k.turn([(-30, 12), (-27, 15), (58, 15), (62, 13), (62, 7), (40, 6)], 'steel', n=8, smooth=20)
    k.cut(o, *[k.box(x, x + 9, 45 - 53, 60 - 53, 60, 'dark', bevel=0) for x in (4, 22, 40)])
    return k


def vertical():
    k = Kit('VerticalGrip')
    k.side([(-32, -2, 2), (32, -2, 2), (28, -16, 4), (-28, -16, 4)], 36, 'poly', bevel=2)
    k.turn([(-112, 14), (-109, 17), (-94, 17.5), (-60, 15.5), (-30, 17), (-14, 20)], 'poly', axis='z', smooth=60)
    for z in range(-90, -30, 10):
        k.turn([(z, 16), (z + 1.5, 18.2), (z + 4, 18.2), (z + 5.5, 16)], 'poly', axis='z')
    k.pin(0, -9, 6, 16, 24, 'steel', n=6)
    return k


def angled():
    k = Kit('AngledGrip')
    k.side([(-66, -2, 2), (64, -2, 2), (64, -12, 4), (22, -20, 14), (-34, -58, 12), (-56, -52, 8), (-66, -12, 6)], 30, 'poly', bevel=4)
    for i in range(6):
        k.box(-34 + i * 11, -29 + i * 11, -56 + i * 7.4, -50 + i * 7.4, 25, 'dark', r=2, bevel=1)
    return k


def light():
    k = Kit('Flashlight')
    k.box(-16, 16, -9, 9, 16, 'park', y=7, bevel=2)
    k.turn([(-58, 11), (-55, 13), (18, 13), (30, 18), (52, 18), (54, 16)], 'dark', y=24, smooth=30), k.rod(53, 54.6, 15, 'white', y=24, c=.2), k.rod(-64, -58, 8, 'ruby', y=24)
    for x in (-44, -34, -24):
        k.turn([(x, 13), (x + 1, 14.2), (x + 4, 14.2), (x + 5, 13)], 'dark', y=24)
    return k


def laser():
    k = Kit('Laser')
    k.box(-40, 42, -14, 14, 24, 'olive', y=14, r=4, bevel=2.5), k.rod(40, 47, 6, 'dark', y=19), k.rod(46.5, 47.6, 3.6, 'ruby', y=19, c=.2), k.rod(40, 46, 5, 'dark', y=8, z=-3)
    k.pin(-22, 4, 5, 25, 29, 'dark'), k.box(-2, 26, -5, 5, 2, 'white', y=26.4, bevel=.3)
    return k


def longmag():
    """45 rounds: the assault rifle's curved magazine, longer"""
    k = Kit('LongMagazine')
    cx, cz, r0, r1, a0, a1 = 512, 30, 326, 390, 178, 223
    out = arc(cx, cz, r1, a0, a1, 18) + arc(cx, cz, r0, a1, a0, 18)
    k.side([(x, min(z, 24)) for x, z in out], 25, 'bake', bevel=2.2, smooth=34)
    for f in (.2, .5, .8):
        for s in (-1, 1):
            k.wire([(x, s * 12.4, z) for x, z in arc(cx, cz, r0 + (r1 - r0) * f, a0 + 7, a1 - 3, 16)], 1.7, 'bake', w=3.2, n=8, smooth=60)
    k.side(arc(cx, cz, r1 + 2, a1, a1 + 1.6, 1) + arc(cx, cz, r0 - 2, a1 + 1.6, a1, 1), 28, 'blue', bevel=1.2)
    p = arc(cx, cz, (r0 + r1) / 2, a0 + 21, a0 + 27, 4)
    k.wire(p, 35, 'green', w=14.4, n=16, smooth=30)                                            # tape
    return k


def pad():
    """rubber recoil pad and a cheek rest with four spare shells; origin = middle of the butt plate, stock towards +X"""
    k = Kit('StockPad')
    k.side([(-26, -64, 8), (3, -64, 3), (3, 64, 3), (-18, 64, 14)], 42, 'poly', bevel=4)
    for z in range(-48, 50, 16):
        k.box(-23, -9, z, z + 6, 43, 'dark', r=2, bevel=1)
    return k


def wrap():
    """field wrap: cord and green tape round the handguard"""
    k = Kit('Wrap')
    for i in range(9):
        t = np.linspace(0, 2 * math.pi, 29)[:-1]
        k.wire([(-46 + i * 6.4 + 2.2 * math.sin(q + i), 27 * math.cos(q), 5 + 40 * math.sin(q) * (1 if abs(math.sin(q)) < .9 else .985)) for q in t], 3.1, 'ash', n=7, close=True)
    k.loft([(14, 5, 0, 41, 27, 2.6), (15, 5, 0, 43, 29, 2.6), (54, 5, 0, 43, 29, 2.6), (55, 5, 0, 41, 27, 2.6)], 'green', n=32)
    return k


def holo():
    """holographic sight: a wide square window under a hood. It is open, so the player's own eye looks through the same model"""
    k = Kit('HoloSight')
    foot(k, 74, w=26)
    k.side([(-40, 9, 3), (40, 9, 3), (40, 17, 3), (30, 21, 4), (-34, 21, 4), (-40, 17, 3)], 36, 'park', bevel=1.8)
    for s in (-1, 1):                                        # hood: two cheeks and a roof round the window
        k.side([(-6, 18), (38, 18), (38, 56, 4), (30, 63, 6), (4, 63, 6), (-6, 50, 6)], 3.4, 'poly', y=s * 20.5, bevel=1.2)
        k.side([(4, 28, 4), (28, 28, 4), (28, 50, 4), (10, 50, 6)], 1.4, 'sand', y=s * 22.4, bevel=.5)
        k.pin(16, 23, 3.2, *sorted((s * 21, s * 24)), 'steel', n=6)
    k.box(1, 36, 60, 64, 44, 'poly', r=1, bevel=1.4), k.box(8, 30, 63, 65.4, 26, 'sand', r=1, bevel=.7)
    for x in (2, 32):                                        # frames of the front and rear glass
        for s in (-1, 1):
            k.box(x, x + 3, 21, 60, 3, 'dark', y=s * 17.8, bevel=.5)
        k.box(x, x + 3, 19, 22, 36, 'dark', bevel=.5), k.box(x, x + 3, 57.6, 60.6, 36, 'dark', bevel=.5)
    k.box(-36, -10, 19, 27, 30, 'poly', r=3, bevel=1.6)      # battery and the two buttons for the eye
    for s in (-1, 1):
        k.turn([(-37.4, 4.6), (-36.4, 5.4), (-34, 5.4)], 'ruby' if s > 0 else 'steel', y=s * 8, z=22.5, n=16)
    k.turn([(18, 7), (20, 9.4), (28, 9.4), (29.4, 8)], 'dark', at=-22, z=17, axis='y', n=20)
    return k


def choke():
    """shotgun choke: a ported tube with a castle crown"""
    k = Kit('Choke')
    o = k.turn([(-34, 14), (-31, 18), (-12, 18.6), (-9, 20.6), (52, 20.6), (60, 17.4), (84, 17.4), (88, 16), (88, 9.4), (60, 9.4)], 'park', n=36, smooth=30)
    k.cut(o, *[k.spin(k.box(x, x + 13, 12, 40, 5.4, 'dark', r=2.4, bevel=0), a * 60 + (30 if x > 10 else 0), 'X') for a in range(6) for x in (-2, 18, 36)])
    k.cut(o, *[k.spin(k.box(80, 100, 0, 40, 5, 'dark', bevel=0), a * 60, 'X') for a in range(6)])
    for x in (-28, -22, -16):
        k.turn([(x, 18), (x + .8, 19.4), (x + 3.4, 19.4), (x + 4.2, 18)], 'steel', n=36)
    k.turn([(62, 17.2), (63, 18.4), (69, 18.4), (70, 17.2)], 'copper', n=36)
    return k


def bipod():
    """folding legs with springs and rubber feet"""
    k = Kit('Bipod')
    k.side([(-24, -1, 2), (24, -1, 2), (24, -12, 4), (14, -20, 5), (-14, -20, 5), (-24, -12, 4)], 34, 'park', bevel=2)
    k.pin(0, -15, 6.5, -24, 24, 'steel', n=18), k.pin(-14, -7, 4.4, 16, 23, 'steel', n=6), k.pin(14, -7, 4.4, 16, 23, 'steel', n=6)
    for s in (-1, 1):
        a, b, c = (0, s * 19, -15), (7, s * 48, -92), (15, s * 78, -172)
        k.wire([a, b], 6.4, 'park', n=16), k.wire([tuple(p + (q - p) * .8 for p, q in zip(a, b)), c], 4.6, 'steel', n=14)
        k.wire([tuple(p + (q - p) * t for p, q in zip(a, b)) for t in (.88, 1.04)], 8, 'blue', n=18)
        k.wire([(9, s * 21, -18), (13, s * 40, -70)], 2, 'steel', n=8)
        k.wire([tuple(p + (q - p) * t for p, q in zip(b, c)) for t in (.9, 1.04)], 7.6, 'strap', n=16)
        k.wire([tuple(p + (q - p) * t for p, q in zip(b, c)) for t in (1.0, 1.06)], 9.6, 'strap', n=16)
        for t in (.25, .4, .55):
            k.wire([tuple(p + (q - p) * v for p, q in zip(b, c)) for v in (t, t + .035)], 5.4, 'blue', n=14)
    return k


def drummag():
    """75 rounds: a flat drum on a short neck. Origin = the top of the neck in the magazine well"""
    k = Kit('DrumMagazine')
    c, z = 6, -98
    k.side([(-31, 0), (31, 0), (34, -40, 3), (-25, -40, 3)], 24, 'park', bevel=2)
    k.turn([(-36, 48), (-35, 57), (-30, 62), (-13, 62), (-12, 64), (-8, 64), (-7, 62), (7, 62), (8, 64), (12, 64), (13, 62), (30, 62), (35, 57), (36, 48)], 'park', z=z, at=c, axis='y', n=56)
    for s in (-1, 1):
        k.turn(sorted([(s * 35, 24), (s * 39, 23), (s * 41, 18)]), 'steel', z=z, at=c, axis='y', n=32)
        k.turn(sorted([(s * 40, 9), (s * 44, 8), (s * 45, 6)]), 'blue', z=z, at=c, axis='y', n=20)
        for i in range(10):
            k.spin(k.nub(c + 29, c + 54, z - 3, z + 3, 2.6, 'park', y=s * 36, r=2.4, bevel=.8), i * 36, 'Y', (c, 0, z))
    k.side([(c - 14, z + 57), (c + 14, z + 57), (c + 11, z + 68, 2), (c - 11, z + 68, 2)], 66, 'park', bevel=1.4)
    k.box(c - 16, c + 16, z - 46, z - 34, 2, 'white', y=-37, r=2, bevel=.4), k.box(c - 13, c + 13, z - 43, z - 37, 2, 'red', y=-37.6, r=1, bevel=.3)
    return k


def cheek():
    """raised cheek rest on two straps, with a pouch for a cleaning rod; origin = the top line of the stock"""
    k = Kit('CheekRest')
    k.loft([(-62, -3, 0, 8, 17, 2.8), (-55, -1, 0, 14, 22.5, 2.8), (0, 1, 0, 17, 24, 2.8), (50, -1, 0, 14, 23, 2.8), (58, -4, 0, 8, 18, 2.8)], 'leather', smooth=60)
    for y in (-13, 13):                                      # seams
        k.wire([(-50, y, 12.4), (0, y, 17), (46, y, 12.4)], .9, 'linen' if 'linen' in kit.KINDS else 'ash', n=6)
    for x in (-34, 24):
        k.front([(-23, -34, 5), (23, -34, 5), (25.4, 8, 10), (15, 19.4, 9), (-15, 19.4, 9), (-25.4, 8, 10)], x, x + 11, 'strap', bevel=1.4)
        k.box(x - 2, x + 13, -14, 4, 4, 'steel', y=-25, r=2, bevel=1), k.box(x + 2, x + 9, -11, 1, 5, 'dark', y=-25.4, r=1, bevel=.4)
    for i in range(3):                                       # spare rounds on the far side
        k.turn([(-26, 5.4), (4, 5.4), (8, 3.6), (18, 3), (24, .6)], 'brass', at=-14 + i * 13, y=25, axis='z', n=16)
    k.box(-22, 20, -12, 2, 9, 'leather', y=27, r=2, bevel=1.4)
    return k


# id: (builder, slot, name)
ALL = dict(RedDot=(red_dot, 'Optic', 'Red Dot Sight'), Scope=(scope, 'Optic', 'Marksman Scope 4x'), Suppressor=(suppressor, 'Muzzle', 'Suppressor'), OilCan=(oilcan, 'Muzzle', 'Oil-Can Suppressor'), Brake=(brake, 'Muzzle', 'Muzzle Brake'),
           VerticalGrip=(vertical, 'Foregrip', 'Vertical Grip'), AngledGrip=(angled, 'Foregrip', 'Angled Grip'), Flashlight=(light, 'Tactical', 'Flashlight'), Laser=(laser, 'Tactical', 'Laser Pointer'),
           LongMagazine=(longmag, 'Magazine', 'Extended Magazine'), StockPad=(pad, 'Stock', 'Recoil Pad'), Wrap=(wrap, 'Stock', 'Cord and Tape Wrap'))
# the second five have a sheet of their own: the first one is uploaded and may not change
MORE = dict(HoloSight=(holo, 'Optic', 'Holographic Sight'), Choke=(choke, 'Muzzle', 'Shotgun Choke'), Bipod=(bipod, 'Foregrip', 'Bipod'), DrumMagazine=(drummag, 'Magazine', 'Drum Magazine'), CheekRest=(cheek, 'Stock', 'Cheek Rest'))
ALL.update(MORE)

# where each slot sits on each gun in mm: (x, y, z[, scale[, roll in degrees round the barrel]]). An id instead of a slot is for that part alone.
# A gun with a list for Magazine keeps its own: a second one is pushed out of it by that much, which makes it look longer.
MOUNT = dict(
    AssaultRifle=dict(Optic=(96, 0, 78), Muzzle=(560, 0, 53), Foregrip=(350, 0, 19), Tactical=(425, 8, 74), Magazine=(0, 0, 0), Stock=(-290, 0, -26), Wrap=(345, 0, 48), Bipod=(470, 0, 40), DrumMagazine=(152, 0, 24), CheekRest=(-172, 0, 36)),
    LightMachineGun=dict(Optic=(96, 0, 78), Muzzle=(778, 0, 53), Foregrip=(350, 0, 14), Tactical=(425, 8, 74), Stock=(-291, 0, -26), Wrap=(345, 0, 45, 1.13), CheekRest=(-178, 0, 41.5)),
    BoltRifle=dict(Optic=(100, 0, 61), Muzzle=(706, 0, 44), Tactical=(490, 13, 36), Stock=(-305, 0, -37, .96), Wrap=(450, 0, 32, .66), Bipod=(500, 0, 17), CheekRest=(-178, 0, 23)),
    Carbine=dict(Optic=(120, 0, 69), Muzzle=(655, 0, 46), Tactical=(440, 9, 46), Magazine=(0, 0, -8), Stock=(-291, 0, -40, .95), Wrap=(370, 0, 43.5, .8), Bipod=(470, 0, 15.5), CheekRest=(-178, 0, 19)),
    Shotgun=dict(Optic=(110, 0, 65), Muzzle=(690, 0, 50), Tactical=(560, 11, 38), Stock=(-318, 0, -45, .97), CheekRest=(-180, 0, 21.5), Choke=(690, 0, 50)),
    DoubleBarrel=dict(Stock=(-317, 0, -48, .99), CheekRest=(-178, 0, 18)),
    ServicePistol=dict(Muzzle=(138, 0, 34, .62), Tactical=(108, 0, 9, .6, -90), Magazine=[-6, 0, -22]),
    MachinePistol=dict(Optic=(50, 0, 64, .85), Muzzle=(232, 0, 50, .7), Tactical=(70, 13, 45, .7), Magazine=[8, 0, -40]),
    Revolver=dict(Optic=(40, 0, 62, .8)),
    Submachine=dict(Optic=(94, 0, 68), Muzzle=(307, 0, 34, .9), VerticalGrip=(205, 0, -1, .8), Tactical=(196, 17, 36, .8), Magazine=[4.4, 0, -50], DrumMagazine=(144, 0, -44, .86), Stock=(-235, 0, -8, .9)),
    Whisper=dict(Optic=(92, 0, 81), Foregrip=(270, 0, 18), Tactical=(290, 23, 46, .9), Magazine=[7, 0, -34], DrumMagazine=(141, 0, 24), Stock=(-262, 0, -15, .97)),
    MarksmanRifle=dict(Optic=(120, 0, 76), Muzzle=(840, 0, 52), Bipod=(498, 0, 25), Tactical=(450, 18, 50, .9), Magazine=[4, 0, -30], Stock=(-302, 0, -28), Wrap=(380, 0, 48, .92)),
    DrumShotgun=dict(Optic=(170, 0, 117), Muzzle=(582, 0, 46), VerticalGrip=(338, 0, -12), Tactical=(380, 23, 44), Stock=(-293, 0, -10)),
    HeavySniper=dict(Optic=(70, 0, 90), Tactical=(300, 23, 40), Magazine=[-1.6, 0, -40], Stock=(-291, 0, 2, 1.1)),
)

# points of the parts themselves in mm: `eye` = the line of sight through an optic, `tip` = where shots come out, `beam` = where light comes out
POINTS = dict(RedDot=dict(eye=(0, 0, 36)), Scope=dict(eye=(0, 0, 44)), HoloSight=dict(eye=(0, 0, 40)), Choke=dict(tip=(88, 0, 0)), Suppressor=dict(tip=(168, 0, 0)), OilCan=dict(tip=(118, 0, 0)), Brake=dict(tip=(62, 0, 0)), Flashlight=dict(beam=(55, 24, 0)), Laser=dict(beam=(48, 19, 0)))
