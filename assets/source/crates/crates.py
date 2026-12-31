"""The ten special crates. Built with the weapon kit so they get the same painted wear; one unit = 4 mm (SCALE), or the wear would be
too fine for things this big. X right, Y away from the player, Z up; origin = middle of the footprint on the floor. The front is -Y.
Footprint of the map's own loot crate (266 x 203 units), because the game puts them in its place. Parts: Body, Lid (moves), Glow (neon, not baked)."""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arsenal'))
import bench                                                 # adds its materials to the kit
from bench import kit
from kit import Kit, arc, R

SCALE = 4
kit.KINDS.update(
    army=((.060, .078, .038), (.085, .098, .052), 0, .58, (.33, .32, .29), 1, .42, 1.2, 'paint'),
    orange=((.62, .165, .018), (.50, .120, .012), 0, .45, (.40, .38, .35), 1, .40, 1., 'paint'),
    enamel=((.60, .60, .56), (.50, .50, .46), 0, .40, (.30, .29, .27), 1, .42, 1., 'paint'),
    navy=((.022, .040, .075), (.032, .055, .095), 0, .42, (.36, .36, .36), 1, .38, 1.1, 'paint'),
    racing=((.42, .018, .014), (.32, .012, .010), 0, .34, (.42, .40, .37), 1, .36, 1.1, 'paint'),
    yellow=((.68, .42, .030), (.55, .33, .022), 0, .48, (.36, .34, .31), 1, .40, 1.2, 'paint'),
    gold=((.83, .54, .13), (.70, .42, .08), 1, .24, (.95, .72, .30), 1, .18, .5, 'steel'),
    notes=((.21, .29, .16), (.29, .37, .23), 0, .85, (.42, .44, .36), 0, .85, .4, 'cloth'),
    crossg=((.020, .36, .12), (.016, .30, .10), 0, .45, (.30, .40, .32), 0, .5, .6, 'paint'),
    linen=((.40, .36, .28), (.32, .28, .21), 0, .92, (.45, .42, .35), 0, .9, .4, 'cloth'),
    glass=((.030, .070, .085), (.020, .050, .065), .5, .08, (.1, .1, .1), 1, .1, 0, 'none'),
    glowc=((.10, .85, 1.), (.10, .85, 1.), 0, .3, (1, 1, 1), 0, .3, 0, 'none'),
    glowo=((1., .33, .04), (1., .33, .04), 0, .3, (1, 1, 1), 0, .3, 0, 'none'),
    glowg=((.12, 1., .30), (.12, 1., .30), 0, .3, (1, 1, 1), 0, .3, 0, 'none'),
    glowy=((1., .70, .20), (1., .70, .20), 0, .3, (1, 1, 1), 0, .3, 0, 'none'),
)


def shell(k, X, Y, z0, z1, t, mat, inner='dark', floor=4, bevel=1.6):
    """an open box: four walls and a floor"""
    for s in (-1, 1):
        k.box(-X, X, z0, z1, t, mat, y=s * (Y - t / 2), bevel=bevel)
        k.box(s * X - (t if s > 0 else 0), s * X + (0 if s > 0 else t), z0, z1, 2 * (Y - t) + 1, mat, bevel=bevel)
    k.box(-X + 1, X - 1, z0, z0 + floor, 2 * Y - 2, inner, bevel=0)


def bolts(k, pts, y, mat='steel', r=2.4, d=2.4):
    for x, z in pts:
        k.pin(x, z, r, *sorted((y, y - d if y < 0 else y + d)), mat, n=6)


def latch(k, x, y, z, s=1.):
    """over-centre catch on the front"""
    k.box(x - 9 * s, x + 9 * s, z - 14 * s, z + 6 * s, 5, 'steel', y=y - 2, r=2, bevel=1)
    k.box(x - 5 * s, x + 5 * s, z - 11 * s, z + 12 * s, 4, 'blue', y=y - 5, r=2, bevel=1)
    k.pin(x, z + 8 * s, 3, y - 9, y + 1, 'steel', n=10)


def side_handle(k, X, y, z, w=26, mat='poly'):
    """drop handle on the side walls"""
    for s in (-1, 1):
        for d in (-w, w):
            k.box(*sorted((s * X, s * (X + 6))), z - 5, z + 5, 9, 'steel', y=y + d, bevel=1.2)
        k.wire([(s * (X + 4), y - w, z), (s * (X + 9), y - w + 5, z - 13), (s * (X + 9), y + w - 5, z - 13), (s * (X + 4), y + w, z)], 3, mat, n=10)


def feet(k, X, Y, h, mat='strap'):
    for a in (-1, 1):
        for b in (-1, 1):
            k.turn([(0, 9), (1.5, 11), (h, 11)], mat, at=a * X, y=b * Y, axis='z', n=16)


def rifle(k, x, y, z, s=.62, flip=False, mat='park'):
    """a gun lying flat in foam, seen from above"""
    q = [(-150, -8), (-60, -14), (-60, 6), (-40, 6), (-46, 40), (-24, 42), (-10, 8), (14, 8), (22, 46), (44, 42), (36, 6), (100, 4), (100, -2), (180, -3), (180, -9), (40, -14), (-50, -16), (-150, -30)]
    d = -1 if flip else 1
    p = [(x + d * a * s, y - b * s) for a, b in q]
    k.top(p if d > 0 else p[::-1], z, z + 9, mat, bevel=1.2)
    k.top([(x + d * a * s, y - b * s) for a, b in ((-148, -9), (-66, -15), (-66, 4), (-148, 28 - 58))][::d], z + 2, z + 10.5, 'wood', bevel=1.4)


def weapon_case():
    """long moulded gun case: foam with two rifles, magazines"""
    k = Kit('WeaponCase')
    X, Y, h = 131, 78, 44
    shell(k, X, Y, 6, h, 7, 'poly', 'foam')
    k.top([(-X + 7, -Y + 7), (X - 7, -Y + 7), (X - 7, Y - 7), (-X + 7, Y - 7)], 10, 27, 'foam', bevel=0)
    rifle(k, 0, 30, 25, .66), rifle(k, 6, -16, 25, .58, True, 'blue')
    for i in range(4):
        k.box(-108 + i * 17, -96 + i * 17, 25, 33, 26, 'park' if i % 2 else 'bake', y=-54, r=2, bevel=1)
    for i in range(3):
        k.turn([(25, 7), (26, 8), (31, 8), (32, 7)], 'brass', at=-20 + i * 20, y=-54, axis='z', n=14)
    k.box(48, 108, 25, 32, 30, 'olive', y=-54, r=3, bevel=1.4)
    for x in range(-105, 116, 35):                           # ribs
        for s in (-1, 1):
            k.box(x - 5, x + 5, 5, h - 5, 6, 'poly', y=s * (Y + 1.5), r=2, bevel=1.6)
    for s in (-1, 1):
        for b in (-1, 1):
            k.top([(s * (X - 14), b * (Y + 3)), (s * (X + 4), b * (Y + 3)), (s * (X + 4), b * (Y - 14)), (s * (X - 3), b * (Y - 14)), (s * (X - 3), b * (Y - 4)), (s * (X - 14), b * (Y - 4))][::s * b], 2, h - 1, 'park', bevel=1.6)
    side_handle(k, X, 0, 32)
    k.wire([(-24, -Y - 3, 22), (-20, -Y - 12, 20), (20, -Y - 12, 20), (24, -Y - 3, 22)], 3.6, 'strap', n=10)
    k.box(-X, X, h - 3, h + 1, 2.5, 'yellow', y=-Y - .4, bevel=.4)
    feet(k, 112, 58, 7)
    k.part('Lid')
    H = h + 1
    k.box(-X, X, H + 21, H + 28, 2 * Y, 'poly', r=3, bevel=2.4)
    for s in (-1, 1):
        k.box(-X, X, H, H + 24, 7, 'poly', y=s * (Y - 3.5), bevel=1.6)
        k.box(s * X - (7 if s > 0 else 0), s * X + (0 if s > 0 else 7), H, H + 24, 2 * Y - 13, 'poly', bevel=1.6)
        for x in range(-105, 116, 35):
            k.box(x - 5, x + 5, H + 2, H + 30, 6, 'poly', y=s * (Y + 1.5), r=2, bevel=1.6)
    k.box(-X + 8, X - 8, H + 12, H + 21, 2 * Y - 16, 'foam', bevel=0)
    for x in range(-105, 116, 35):
        k.box(x - 5, x + 5, H + 27, H + 31, 2 * Y - 4, 'poly', r=1.5, bevel=1.4)
    k.box(-52, 52, H + 30, H + 33, 34, 'yellow', r=1, bevel=.8)
    k.box(-48, 48, H + 32.4, H + 33.6, 28, 'dark', bevel=.3)
    for i in range(5):                                       # stencil: five rounds
        k.top([(-37 + i * 18, -9), (-31 + i * 18, -9), (-31 + i * 18, 4), (-34 + i * 18, 11), (-37 + i * 18, 4)], H + 33, H + 34.6, 'yellow', bevel=.3)
    for x in (-88, 0, 88):
        latch(k, x, -Y, H + 2)
    k.part('Glow')
    k.box(-104, -90, 12, 18, 3, 'glowo', y=-Y - 5, bevel=.8)
    k.at = dict(hinge=(0, Y, H), turn=(-105, 0, 0), light=(1, .55, .2))
    return k


def gun_safe():
    """upright safe with a wheel; rifles and shelves behind the door"""
    k = Kit('GunSafe')
    X, Y, H = 98, 84, 372
    for s in (-1, 1):
        k.box(s * X - (9 if s > 0 else 0), s * X + (0 if s > 0 else 9), 8, H, 2 * Y - 14, 'navy', y=4, bevel=2)
    k.box(-X, X, H - 9, H + 1, 2 * Y - 12, 'navy', y=4, r=2, bevel=2.4)
    k.box(-X, X, 8, 18, 2 * Y - 12, 'navy', y=4, bevel=2)
    k.box(-X + 6, X - 6, 14, H - 6, 8, 'navy', y=Y - 8, bevel=1)
    k.box(-X + 9, X - 9, 18, 22, 2 * Y - 30, 'mat', y=2, bevel=0)
    for s in (-1, 1):
        k.box(*sorted((s * (X - 9), s * (X - 13))), 20, H - 10, 2 * Y - 30, 'mat', y=2, bevel=0)
    k.box(-X + 9, X - 9, 290, 296, 2 * Y - 34, 'park', y=6, bevel=1)
    k.box(-X + 9, X - 9, 238, 246, 24, 'mat', y=46, r=2, bevel=1)
    for i, m in enumerate(('wood', 'walnut', 'poly', 'wood')):    # guns standing in the rack
        x = -66 + i * 42
        k.loft([(x, 24, 90, 13, 6, 3), (x, 90, 90, 9, 6, 3), (x, 112, 90, 6, 5.5, 2.6)], m, y=34, n=14)
        k.box(x - 7, x + 7, 108, 176, 13, 'park', y=34, r=2, bevel=1.4)
        k.turn([(174, 3.4), (282, 3), (283, 2.4)], 'blue', at=x, y=34, axis='z', n=12)
        k.box(x - 4, x + 9, 176, 214, 11, m, y=34, r=3, bevel=2)
    for i in range(3):                                       # top shelf: ammo tins, gold
        k.box(-80 + i * 34, -52 + i * 34, 296, 322, 40, 'army', y=20, r=2, bevel=1.6)
        k.box(-72 + i * 34, -60 + i * 34, 322, 326, 26, 'steel', y=20, r=1, bevel=1)
    for i in range(3):
        k.box(34, 72, 296 + i * 9, 304 + i * 9, 17, 'gold', y=6 + (i % 2) * 5, r=2, bevel=1.8)
    feet(k, 80, 62, 9)
    for s in (0, 1, 2):
        k.turn([(60 + s * 118, 6), (62 + s * 118, 7), (92 + s * 118, 7), (94 + s * 118, 6)], 'steel', at=-X - 2, y=-Y + 10, axis='z', n=14)
    k.part('Lid')                                            # the door; hinges on the left
    F = -Y
    k.box(-X + 1, X, 12, H - 3, 12, 'navy', y=F + 7, r=3, bevel=2.6)
    k.box(-X + 16, X - 14, 30, H - 22, 3, 'navy', y=F + .5, r=8, bevel=1.4)
    k.box(-X + 14, X - 12, 24, H - 16, 7, 'park', y=F + 15, r=3, bevel=1.4)
    for z in (60, 130, 200, 270, 330):                       # locking bars
        k.rod(X - 18, X - 4, 5, 'steel', y=F + 16, z=z, n=16)
    c, z = 12, 190
    k.turn([(F - 5, 27), (F - 3, 30), (F + 1, 30)], 'steel', at=c, z=z, axis='y', n=36)
    k.turn([(F - 22, 7), (F - 21, 10), (F - 14, 10), (F - 12, 7), (F - 4, 7)], 'steel', at=c, z=z, axis='y', n=20)
    k.wire([(c + 33 * math.cos(q * math.pi / 12), F - 17, z + 33 * math.sin(q * math.pi / 12)) for q in range(24)], 3.4, 'steel', n=10, close=True)
    for q in range(5):
        a = q * 72 + 18
        k.wire([(c + 6 * math.cos(R(a)), F - 17, z + 6 * math.sin(R(a))), (c + 46 * math.cos(R(a)), F - 17, z + 46 * math.sin(R(a)))], 2.8, 'steel', n=10)
        k.turn([(F - 24, 3), (F - 23, 5.4), (F - 13, 5.4), (F - 12, 3)], 'racing', at=c + 46 * math.cos(R(a)), z=z + 46 * math.sin(R(a)), axis='y', n=14)
    k.box(c - 24, c + 24, 252, 290, 5, 'park', y=F - 2, r=4, bevel=1.4)      # keypad
    for i in range(3):
        for j in range(2):
            k.box(c - 18 + i * 13, c - 8 + i * 13, 257 + j * 10, 265 + j * 10, 3, 'white', y=F - 5, r=1, bevel=.6)
    k.box(-X + 30, X - 30, 312, 332, 2.5, 'brass', y=F - 1.4, r=3, bevel=.8)
    bolts(k, [(-X + 36, 322), (X - 36, 322)], F - 2, 'steel', 2)
    for z in (44, 336):
        bolts(k, [(-X + 26, z), (X - 24, z)], F - 1, 'steel', 4)
    k.part('Glow')
    k.box(c - 18, c + 18, 279, 286, 2, 'glowg', y=F - 5, bevel=.4)
    k.glow_lid = True
    k.at = dict(hinge=(-X - 2, -Y + 6, 0), turn=(0, 0, -112), light=(.2, 1, .4))
    return k


def trauma_case():
    """white field hospital chest, green cross"""
    k = Kit('TraumaCase')
    X, Y, h = 112, 78, 78
    shell(k, X, Y, 8, h, 6, 'enamel', 'mat')
    k.box(-X + 6, X - 6, 34, 38, 2 * Y - 12, 'mat', bevel=0)
    rng = np.random.default_rng(3)
    for i in range(5):                                       # bandage rolls, bottles, packs
        k.turn([(38, 11), (39, 13), (58, 13), (59, 11)], 'linen', at=-88 + i * 29, y=46, axis='z', n=20)
        k.turn([(58.4, 4), (59.4, 4), (59.6, 3)], 'white', at=-88 + i * 29, y=46, axis='z', n=12)
    for i in range(6):
        x = -90 + i * 19
        k.turn([(38, 7), (39, 7.6), (60, 7.6), (64, 4), (70, 4), (70.6, 3.4)], ('orange', 'glass', 'crossg')[i % 3], at=x, y=8, axis='z', n=16)
        k.turn([(68, 4.8), (75, 4.8), (76, 4)], 'white', at=x, y=8, axis='z', n=14)
    k.box(34, 98, 38, 62, 44, 'racing', y=8, r=4, bevel=2.6), k.box(58, 74, 61, 64, 8, 'white', y=8, bevel=.6), k.box(62, 70, 61, 64.4, 26, 'white', y=8, bevel=.6)
    for i in range(3):
        k.box(-94 + i * 44, -56 + i * 44, 38, 52 + 4 * (i % 2), 36, ('white', 'olive', 'linen')[i], y=-44, r=3, bevel=2)
        k.box(-80 + i * 44, -70 + i * 44, 50, 53.4 + 4 * (i % 2), 37, 'crossg', y=-44, bevel=.4)
    for i in range(4):                                       # syringes
        k.rod(42, 88, 3, 'white', y=-30 - i * 10, z=42, n=12), k.rod(86, 100, 1, 'steel', y=-30 - i * 10, z=42, n=6)
    for s in (-1, 1):
        k.box(-X - 1, X + 1, h - 8, h, 3, 'steel', y=s * (Y + .8), bevel=.8)
        k.box(-X - 1, X + 1, 6, 16, 4, 'steel', y=s * (Y + 1), bevel=1)
        k.box(-X - 1.5, X + 1.5, 46, 56, 1.6, 'orange', y=s * (Y + .4), bevel=.3)
        for b in (-1, 1):
            k.top([(s * (X - 12), b * (Y + 2.6)), (s * (X + 3), b * (Y + 2.6)), (s * (X + 3), b * (Y - 12)), (s * (X - 2), b * (Y - 12)), (s * (X - 2), b * (Y - 2)), (s * (X - 12), b * (Y - 2))][::s * b], 5, h - 7, 'steel', bevel=1.2)
    k.turn([(-Y - 3, 25), (-Y - 2, 26), (-Y + 1, 26)], 'white', at=0, z=36, axis='y', n=36)
    k.box(-6, 6, 18, 54, 3, 'crossg', y=-Y - 3.4, bevel=.5), k.box(-18, 18, 30, 42, 3, 'crossg', y=-Y - 3.5, bevel=.5)
    side_handle(k, X, 0, 60)
    feet(k, 94, 60, 9)
    k.part('Lid')
    H = h + 1
    k.box(-X, X, H + 17, H + 24, 2 * Y, 'enamel', r=3, bevel=2.6)
    for s in (-1, 1):
        k.box(-X, X, H, H + 19, 6, 'enamel', y=s * (Y - 3), bevel=1.4)
        k.box(s * X - (6 if s > 0 else 0), s * X + (0 if s > 0 else 6), H, H + 19, 2 * Y - 11, 'enamel', bevel=1.4)
        k.box(-X - 1, X + 1, H, H + 7, 3, 'steel', y=s * (Y + .8), bevel=.8)
        k.box(s * 78 - 7, s * 78 + 7, H + 22, H + 27, 2 * Y + 3, 'orange', r=1, bevel=1.4)
    k.turn([(H + 22, 41), (H + 26, 41), (H + 27, 40)], 'white', at=0, y=0, axis='z', n=48)
    k.box(-10, 10, H + 26, H + 29, 60, 'crossg', bevel=.6), k.box(-30, 30, H + 26, H + 29.2, 20, 'crossg', bevel=.6)
    for x in (-62, 62):
        latch(k, x, -Y, H + 2)
    k.part('Glow')
    k.box(70, 86, 24, 30, 3, 'glowg', y=-Y - 2, bevel=.8)
    k.at = dict(hinge=(0, Y, H), turn=(-105, 0, 0), light=(.3, 1, .5))
    return k


def server_rack():
    """computer cabinet with blinking units, mesh door"""
    k = Kit('ServerRack')
    X, Y, H = 92, 92, 392
    for s in (-1, 1):
        k.box(s * X - (6 if s > 0 else 0), s * X + (0 if s > 0 else 6), 10, H, 2 * Y - 8, 'park', y=4, bevel=1.6)
        for z in range(40, 380, 14):
            if (z // 14) % 6 < 4:
                k.box(*sorted((s * (X + .2), s * (X + 1.4))), z, z + 5, 90, 'dark', y=6, bevel=0)
    k.box(-X, X, H - 6, H + 2, 2 * Y - 6, 'park', y=4, r=2, bevel=2), k.box(-X, X, 8, 18, 2 * Y - 6, 'park', y=4, bevel=2)
    k.box(-X + 5, X - 5, 12, H - 4, 4, 'park', y=Y - 4, bevel=.6)
    for s in (-1, 1):
        k.box(*sorted((s * (X - 7), s * (X - 17))), 18, H - 6, 6, 'steel', y=-Y + 22, bevel=.8)
    rng = np.random.default_rng(5)
    z, i, lamps = 24, 0, []
    while z < H - 40:                                        # units: discs, blades, blank plates, one pulled out
        h = (22, 32, 22, 44)[i % 4]
        out = 26 if i == 4 else 0
        m = ('poly', 'park', 'dark', 'navy')[i % 4]
        k.box(-X + 14, X - 14, z, z + h - 3, 120, m, y=-Y + 82 - out, r=0, bevel=1.4)
        f = -Y + 22 - out
        if i % 4 in (0, 2):
            for j in range(5):
                k.box(-68 + j * 23, -49 + j * 23, z + 3, z + h - 7, 3, 'steel' if i % 4 == 0 else 'gun', y=f - 1, bevel=.8, seg=1)
                lamps.append((-52 + j * 23, f - 3, z + h - 9, rng.random() < .7))
        elif i % 4 == 1:
            for j in range(11):
                k.box(-70 + j * 9, -65 + j * 9, z + 4, z + h - 8, 2, 'dark', y=f - .8, bevel=0)
            k.turn([(f - 4, 7), (f - 3, 9), (f, 9)], 'steel', at=58, z=z + h / 2 - 1, axis='y', n=20)
            lamps.append((42, f - 2, z + h / 2, True))
        else:
            for j in range(8):
                k.box(-72 + j * 15, -60 + j * 15, z + 3, z + h - 7, 3, 'blue', y=f - 1, bevel=.8, seg=1)
                lamps.append((-66 + j * 15, f - 3, z + h - 11, rng.random() < .8))
        for s in (-1, 1):
            k.wire([(s * 74, f, z + 5), (s * 74, f - 7, z + 6), (s * 74, f - 7, z + h - 9), (s * 74, f, z + h - 8)], 1.6, 'steel', n=6)
        z += h
        i += 1
    for j, c in enumerate(('racing', 'yellow', 'navy', 'crossg', 'orange')):  # cables
        y0 = -Y + 14
        k.wire([(-60 + j * 9, y0 + 6, 340 - j * 6), (-66 + j * 12, y0 - 3, 300), (-40 + j * 18, y0 - 5, 238 - j * 14), (-20 + j * 14, y0 - 2, 170 - j * 20), (-10 + j * 9, y0 + 6, 130 - j * 16)], 2, c, n=8)
    feet(k, 74, 68, 10)
    k.part('Lid')
    F = -Y - 2
    for s in (-1, 1):
        k.box(*sorted((s * X, s * (X - 13))), 14, H - 3, 7, 'park', y=F + 4, bevel=1.4)
    k.box(-X, X, H - 18, H - 3, 7, 'park', y=F + 4, bevel=1.4), k.box(-X, X, 14, 30, 7, 'park', y=F + 4, bevel=1.4), k.box(-X + 8, X - 8, 196, 206, 6, 'park', y=F + 4, bevel=1.2)
    for x in range(-70, 72, 14):
        k.box(x - 1.6, x + 1.6, 28, H - 16, 3, 'gun', y=F + 4, bevel=.4)
    for z in range(44, 372, 20):
        k.box(-X + 10, X - 10, z - 1.3, z + 1.3, 2.4, 'gun', y=F + 5, bevel=.3)
    k.box(62, 74, 182, 222, 6, 'steel', y=F - 1, r=3, bevel=1.4), k.wire([(68, F - 2, 188), (68, F - 10, 192), (68, F - 10, 212), (68, F - 2, 216)], 2.6, 'steel', n=10)
    k.box(-50, 40, H - 16, H - 5, 2, 'yellow', y=F, r=1, bevel=.4)
    k.part('Glow')
    for x, y, z, on in lamps:
        if on:
            k.box(x - 2.4, x + 2.4, z - 1.5, z + 1.5, 2.2, 'glowc', y=y, bevel=0)
    k.at = dict(hinge=(-X, -Y, 0), turn=(0, 0, -115), light=(.2, .8, 1))
    return k


def deposit_boxes():
    """bank deposit boxes: brass doors, the big one swings"""
    k = Kit('DepositBoxes')
    X, Y, H = 124, 74, 296
    k.box(-X, X, 0, 16, 2 * Y, 'gun', r=1, bevel=2.4), k.box(-X, X, H - 14, H, 2 * Y, 'gun', r=1, bevel=2.4), k.box(-X + 6, X - 6, 8, H - 6, 6, 'gun', y=Y - 6, bevel=.6)
    for s in (-1, 1):
        k.box(s * X - (10 if s > 0 else 0), s * X + (0 if s > 0 else 10), 10, H - 8, 2 * Y - 5, 'gun', bevel=2)
    x0, z0, w, h, F = -X + 13, 20, 37, 31, -Y + 9
    big = lambda i, j: i in (2, 3) and 2 <= j <= 5
    n = 0
    k.box(-X + 10, X - 10, 16, H - 14, 8, 'dark', y=F + 90, bevel=0)
    for i in range(6):
        for j in range(8):
            if big(i, j):
                continue
            a, b = x0 + i * w, z0 + j * h
            m = 'brass' if (i * 7 + j * 3) % 5 else 'steel'
            k.box(a, a + w - 3, b, b + h - 3, 12, m, y=F, r=0, bevel=1.6, seg=1)
            k.box(a + 4, a + w - 7, b + 4, b + h - 7, 2, m, y=F - 6.4, bevel=.7, seg=1)
            k.pin(a + 10, b + 14, 3.6, F - 9.5, F - 6, 'steel', n=12), k.pin(a + 24, b + 14, 3.6, F - 9.5, F - 6, 'steel', n=12)
            n += 1
    a, b, W2, H2 = x0 + 2 * w, z0 + 2 * h, 2 * w - 3, 4 * h - 3    # the open one: drawers of gold and notes inside
    k.box(a - 1, a + W2 + 1, b - 1, b + 2, 70, 'steel', y=F + 34, bevel=.6), k.box(a - 1, a + W2 + 1, b + 58, b + 61, 66, 'steel', y=F + 36, bevel=.6)
    k.box(a - 2, a + W2 + 2, b - 2, b + H2 + 2, 4, 'gun', y=F + 70, bevel=.4)
    for q in range(3):
        for r in range(3 - q):
            k.box(a + 6 + r * 21 + q * 10, a + 25 + r * 21 + q * 10, b + 2 + q * 10, b + 11.5 + q * 10, 40, 'gold', y=F + 32, r=2.4, bevel=2)
    for q in range(3):
        for r in range(3):
            k.box(a + 5 + r * 22, a + 24 + r * 22, b + 61 + q * 8, b + 68.6 + q * 8, 38, 'notes', y=F + 32 + (q + r) % 2 * 4, bevel=.8)
            k.box(a + 11 + r * 22, a + 18 + r * 22, b + 60.8 + q * 8, b + 69 + q * 8, 38.6, 'white', y=F + 32 + (q + r) % 2 * 4, bevel=.2)
    k.part('Lid')
    k.box(a, a + W2, b, b + H2, 12, 'gold', y=F, r=2, bevel=2.2), k.box(a + 7, a + W2 - 7, b + 7, b + H2 - 7, 3, 'brass', y=F - 7, r=3, bevel=1.2)
    k.turn([(F - 14, 17), (F - 12, 19), (F - 6, 19)], 'steel', at=a + W2 / 2, z=b + 64, axis='y', n=32), k.turn([(F - 24, 5), (F - 22, 7), (F - 12, 7)], 'steel', at=a + W2 / 2, z=b + 64, axis='y', n=16)
    for q in range(3):
        k.spin(k.box(a + W2 / 2 - 2.4, a + W2 / 2 + 2.4, b + 64, b + 64 + 25, 5, 'steel', y=F - 20, r=2, bevel=1.4), q * 120, 'Y', (a + W2 / 2, 0, b + 64))
    k.box(a + 18, a + W2 - 18, b + 18, b + 32, 2, 'steel', y=F - 9, r=2, bevel=.6)
    k.part('Glow')
    for s in (-1, 1):
        k.box(s * 60 - 34, s * 60 + 34, H - 11, H - 6, 2, 'glowy', y=-Y - .6, bevel=.3)
    k.at = dict(hinge=(a, F - 6, 0), turn=(0, 0, -118), light=(1, .8, .4))
    return k


def cash_cart():
    """heist trolley: a cage of notes and gold on wheels"""
    k = Kit('CashCart')
    X, Y = 120, 72
    k.box(-X, X, 34, 42, 2 * Y, 'racing', r=3, bevel=2.4), k.box(-X + 8, X - 8, 28, 35, 2 * Y - 24, 'park', bevel=1.4)
    for a in (-1, 1):
        for b in (-1, 1):
            x, y = a * 94, b * 52
            k.turn(sorted([(y - 6, 13), (y - 5, 15.5), (y + 5, 15.5), (y + 6, 13)]), 'strap', at=x, z=15.5, axis='y', n=28)
            k.turn([(y - 7, 6), (y + 7, 6)], 'steel', at=x, z=15.5, axis='y', n=14)
            k.box(x - 6, x + 6, 14, 32, 3, 'steel', y=y - 8.6, r=3, bevel=1), k.box(x - 6, x + 6, 14, 32, 3, 'steel', y=y + 8.6, r=3, bevel=1)
            k.wire([(a * (X - 5), b * (Y - 5), 40), (a * (X - 5), b * (Y - 5), 178)], 4, 'steel', n=12)
    rng = np.random.default_rng(8)
    nx, ny = 5, 3
    for i in range(nx):                                      # bricks of notes, one unit per bundle
        for j in range(ny):
            t = [7, 6, 8, 6, 5][i] - (j == 0) * 2 - (i == 4 and j == 0) * 1
            x, y = -86 + i * 35, -42 + j * 42
            if i >= 3 and j == 0:
                continue
            for q in range(t):
                dx, dy = rng.uniform(-1.6, 1.6, 2)
                k.box(x - 16 + dx, x + 16 + dx, 42 + q * 12, 53.4 + q * 12, 38, 'notes', y=y + dy, bevel=1.2, seg=1)
                k.box(x - 5 + dx, x + 5 + dx, 41.8 + q * 12, 53.8 + q * 12, 38.8, 'white', y=y + dy, bevel=0)
    for q in range(4):                                       # gold bars in the corner
        for r in range(4 - q):
            k.box(24 + r * 20 + q * 10, 42 + r * 20 + q * 10, 42 + q * 10, 51.6 + q * 10, 40, 'gold', y=-42, r=2.4, bevel=2)
    for z in (74, 108, 142, 178):                            # cage
        for s in (-1, 1):
            k.wire([(s * (X - 5), -Y + 5, z), (s * (X - 5), Y - 5, z)], 2.4 if z < 178 else 4, 'steel', n=8)
        k.wire([(-X + 5, Y - 5, z), (X - 5, Y - 5, z)], 2.4 if z < 178 else 4, 'steel', n=8)
    k.wire([(-X + 5, -Y + 5, 178), (X - 5, -Y + 5, 178)], 4, 'steel', n=8)
    for v in np.linspace(-88, 88, 9):
        k.wire([(v, Y - 5, 42), (v, Y - 5, 178)], 1.8, 'steel', n=6)
    for s in (-1, 1):
        for v in np.linspace(-44, 44, 5):
            k.wire([(s * (X - 5), v, 42), (s * (X - 5), v, 178)], 1.8, 'steel', n=6)
    k.wire([(X - 5, -Y + 12, 160), (X + 12, -Y + 12, 184), (X + 12, Y - 12, 184), (X - 5, Y - 12, 160)], 4.4, 'strap', n=10)
    k.part('Lid')                                            # cage door in front, hinged on the left
    F = -Y + 1
    k.wire([(-X + 8, F, 46), (X - 8, F, 46), (X - 8, F, 172), (-X + 8, F, 172)], 3.2, 'steel', n=10, close=True)
    for v in np.linspace(-88, 88, 9):
        k.wire([(v, F, 48), (v, F, 170)], 1.8, 'steel', n=6)
    for z in (78, 110, 142):
        k.wire([(-X + 10, F, z), (X - 10, F, z)], 2, 'steel', n=6)
    k.box(X - 38, X - 6, 92, 126, 8, 'yellow', y=F - 3, r=3, bevel=1.8), k.turn([(F - 12, 7), (F - 10, 8.5), (F - 6, 8.5)], 'steel', at=X - 22, z=109, axis='y', n=20)
    k.box(-40, 40, 98, 124, 3, 'white', y=F - 3, r=2, bevel=.8), k.box(-34, 34, 103, 119, 3, 'racing', y=F - 4, r=1, bevel=.5)
    k.part('Glow')
    k.box(X - 34, X - 28, 116, 121, 2, 'glowo', y=F - 8, bevel=.4)
    k.at = dict(hinge=(-X + 8, F, 0), turn=(0, 0, -120), light=(1, .75, .3))
    return k


def air_drop():
    """airdrop pod: armoured, orange straps, beacon and a rolled parachute"""
    k = Kit('AirDrop')
    X, Y, h = 126, 92, 128
    ring = lambda q, z0, z1, m, **o: k.top([(-X + q, -Y + 22 + q), (-X + 22 + q, -Y + q), (X - 22 - q, -Y + q), (X - q, -Y + 22 + q), (X - q, Y - 22 - q), (X - 22 - q, Y - q), (-X + 22 + q, Y - q), (-X + q, Y - 22 - q)], z0, z1, m, **o)
    body = ring(0, 18, h, 'army', bevel=3, seg=3)
    k.cut(body, ring(11, 34, h + 30, 'dark', bevel=0))
    ring(12, 32, 36, 'mat', bevel=0)
    ring(-3, 12, 26, 'park', bevel=2.4), ring(-2, h - 12, h - 2, 'park', bevel=1.8) if False else None
    for s in (-1, 1):                                        # skids and shock pads
        k.side([(-X + 6, 10, 6), (-X + 18, 0, 5), (X - 18, 0, 5), (X - 6, 10, 6), (X - 14, 16), (-X + 14, 16)], 24, 'strap', y=s * 58, bevel=2.4)
    for x in (-62, 62):                                      # orange straps round the body
        for s in (-1, 1):
            k.box(x - 9, x + 9, 16, h, 4, 'orange', y=s * (Y + 1), bevel=1.2)
            k.box(x - 13, x + 13, 62, 84, 7, 'steel', y=s * (Y + 2), r=3, bevel=1.4), k.box(x - 6, x + 6, 66, 80, 8, 'dark', y=s * (Y + 2.4), r=2, bevel=.6)
    for s in (-1, 1):
        k.box(-44, 44, 40, 108, 4, 'army', y=s * (Y + .5), r=8, bevel=1.6)
        for i in range(4):
            k.side([(-38 + i * 20, 46), (-28 + i * 20, 46), (-16 + i * 20, 60), (-26 + i * 20, 60)], 2, 'yellow', y=s * (Y + 3), bevel=.3)
        k.top([(s * (X - .5), -40), (s * (X + 3), -40), (s * (X + 3), 40), (s * (X - .5), 40)][::s], 44, 104, 'park', bevel=1.4)
        for z in range(52, 98, 9):
            k.top([(s * (X + 2), -32), (s * (X + 5), -32), (s * (X + 5), 32), (s * (X + 2), 32)][::s], z, z + 4, 'dark', bevel=.6)
    star = [(math.sin(R(i * 36)) * (19 if i % 2 == 0 else 8), 84 + math.cos(R(i * 36)) * (19 if i % 2 == 0 else 8)) for i in range(10)]
    k.side(star, 2.4, 'white', y=-Y - 3, bevel=.4)
    ring(12, 56, 61, 'mat', bevel=0)
    # inside: rifle case, vest, tins, gold
    k.box(-96, 26, 62, 96, 44, 'poly', y=44, r=4, bevel=2.4), k.box(-90, 20, 95, 99, 6, 'yellow', y=30, bevel=.6)
    k.stock([(46, 112, 40, 16), (56, 117, 40, 24), (84, 117, 40, 25), (96, 110, 40, 18)], 'olive', e=3, y=38)
    for i in range(3):
        k.box(-98 + i * 34, -68 + i * 34, 60, 90, 40, ('racing', 'army', 'enamel')[i], y=-34, r=3, bevel=2), k.box(-90 + i * 34, -76 + i * 34, 90, 94, 18, 'steel', y=-34, r=1, bevel=1)
    for q in range(3):
        for r in range(3 - q):
            k.box(14 + r * 24 + q * 12, 36 + r * 24 + q * 12, 60 + q * 11, 70.6 + q * 11, 44, 'gold', y=-36, r=2.6, bevel=2)
    k.part('Lid')
    H = h + 1
    ring(-2, H, H + 12, 'park', bevel=2), ring(4, H + 10, H + 24, 'army', bevel=4, seg=3)
    for x in (-62, 62):
        k.box(x - 9, x + 9, H + 22, H + 27, 2 * Y - 10, 'orange', bevel=1.2)
        k.box(x - 9, x + 9, H - 2, H + 14, 4, 'orange', y=-Y - 2, bevel=1)
        latch(k, x, -Y - 3, H - 2, 1.2)
    k.turn([(-46, 10), (-42, 17), (-30, 20), (30, 20), (42, 17), (46, 10)], 'linen', z=H + 40, n=24, smooth=60)      # rolled chute
    for x in (-28, 0, 28):
        k.turn([(x - 5, 20.4), (x - 4, 22), (x + 4, 22), (x + 5, 20.4)], 'orange', z=H + 40, n=24)
    for a in (-1, 1):
        for b in (-1, 1):
            k.turn([(H + 22, 7), (H + 28, 7), (H + 30, 4)], 'steel', at=a * 100, y=b * 60, axis='z', n=14)
            k.wire([(a * 100, b * 60, H + 28), (a * 70, b * 34, H + 44), (a * 40, b * 8, H + 52)], 1.8, 'linen', n=6)
    k.turn([(H + 22, 12), (H + 30, 12), (H + 32, 9)], 'park', at=0, y=-58, axis='z', n=24)
    for q in range(4):
        a = q * 90 + 45
        k.wire([(10 * math.cos(R(a)), -58 + 10 * math.sin(R(a)), H + 28), (10 * math.cos(R(a)), -58 + 10 * math.sin(R(a)), H + 46), (0, -58, H + 52)], 1.4, 'steel', n=6)
    k.part('Glow')
    k.turn([(H + 31, 6.6), (H + 42, 6.6), (H + 46, 3)], 'glowo', at=0, y=-58, axis='z', n=16)
    k.glow_lid = True
    k.at = dict(hinge=(0, Y, H), turn=(-100, 0, 0), light=(1, .4, .1))
    return k


def cryo_case():
    """laboratory cold box: three glowing cylinders under a hood"""
    k = Kit('CryoCase')
    X, Y, h = 104, 80, 92
    k.side([(-X, 10, 10), (X, 10, 10), (X, h, 4), (-X, h, 4)], 2 * Y, 'enamel', bevel=4, seg=3)
    k.box(-X + 6, X - 6, 2, 12, 2 * Y - 14, 'dark', r=2, bevel=2)
    k.box(-X - 2, X + 2, h - 12, h, 2 * Y + 4, 'gun', r=2, bevel=2)
    k.box(-X + 12, X - 12, 28, 66, 3, 'gun', y=-Y - 1, r=8, bevel=1.4)
    k.box(-78, -14, 36, 60, 3, 'glass', y=-Y - 3, r=3, bevel=.8)
    for i in range(3):
        k.turn([(-Y - 7, 6), (-Y - 5, 7.4), (-Y - 1, 7.4)], ('racing', 'steel', 'crossg')[i], at=8 + i * 22, z=48, axis='y', n=20)
    for x in range(-88, 90, 11):
        for s in (-1, 1):
            k.box(x, x + 5, 14, 24, 2, 'dark', y=s * (Y + .3), r=1, bevel=.3)
    for s in (-1, 1):                                        # pressure bottles on the sides
        k.turn([(-58, 4), (-54, 10), (-46, 12), (44, 12), (52, 10), (56, 5), (64, 5)], 'yellow' if s > 0 else 'navy', z=46, at=s * (X + 13), axis='y', n=24, smooth=50)
        for y in (-30, 30):
            k.turn([(y - 4, 13), (y + 4, 13)], 'steel', z=46, at=s * (X + 13), axis='y', n=24)
        k.wire([(s * (X + 13), 62, 46), (s * (X + 13), 70, 56), (s * (X + 4), 72, 76), (s * (X - 4), 66, 88)], 2.6, 'copper', n=8)
    # wells with caps
    k.box(-X + 8, X - 8, h - 1, h + 6, 2 * Y - 18, 'park', r=2, bevel=1.4)
    for x in (-58, 0, 58):
        k.turn([(h + 4, 26), (h + 12, 26), (h + 13, 24.6), (h + 13, 21), (h + 4, 21), (h + 4, 26)], 'steel', at=x, y=0, axis='z', n=36)
        k.turn([(h + 62, 21), (h + 64, 23), (h + 72, 23), (h + 74, 20)], 'steel', at=x, y=0, axis='z', n=32)
        for q in range(3):
            a = q * 120 + 30
            k.wire([(x + 21 * math.cos(R(a)), 21 * math.sin(R(a)), h + 8), (x + 21 * math.cos(R(a)), 21 * math.sin(R(a)), h + 66)], 1.9, 'steel', n=8)
        k.wire([(x - 8, 0, h + 73), (x - 8, 0, h + 82), (x + 8, 0, h + 82), (x + 8, 0, h + 73)], 2, 'steel', n=8)
        for y in (-52, 50):
            k.pin(x, h + 5, .1, 0, .2, 'steel') if False else k.turn([(h + 4, 5), (h + 8, 5), (h + 8.6, 4)], 'steel', at=x, y=y, axis='z', n=6)
    feet(k, 84, 58, 4)
    k.part('Lid')                                            # glazed hood
    H, T = h + 7, 88
    for s in (-1, 1):
        k.side([(-X + 4, H), (X - 4, H), (X - 4, H + 10), (-X + 4, H + 10)], 7, 'enamel', y=s * (Y - 6), bevel=1.6)
        k.box(-X + 4, X - 4, H + T - 10, H + T, 7, 'enamel', y=s * (Y - 16), bevel=1.6)
        for x in (-X + 9, -29, 29, X - 9):
            k.wire([(x, s * (Y - 6), H + 4), (x, s * (Y - 8), H + 50), (x, s * (Y - 16), H + T - 5)], 4, 'enamel', w=4.4, n=8)
        k.box(*sorted((s * (X - 4), s * (X - 11))), H, H + 12, 2 * Y - 14, 'enamel', bevel=1.6)
        k.box(*sorted((s * (X - 4), s * (X - 11))), H + T - 12, H + T, 2 * Y - 30, 'enamel', bevel=1.6)
    k.box(-X + 2, X - 2, H + T - 2, H + T + 9, 2 * Y - 22, 'enamel', r=3, bevel=3)
    k.box(-60, 60, H + T + 8, H + T + 11, 60, 'navy', r=2, bevel=1)
    tri = [(0, 24), (-22, -14), (22, -14)]
    k.top(tri, H + T + 10, H + T + 12.4, 'yellow', bevel=.8), k.top([(-2.6, 12), (2.6, 12), (1.6, -3), (-1.6, -3)][::-1], H + T + 12, H + T + 13.4, 'dark', bevel=.2), k.turn([(H + T + 12, 2.6), (H + T + 13.4, 2.6)], 'dark', at=0, y=-8, axis='z', n=10)
    k.wire([(-26, -Y + 2, H + 5), (-22, -Y - 9, H + 5), (22, -Y - 9, H + 5), (26, -Y + 2, H + 5)], 3.4, 'steel', n=10)
    k.part('Glow')
    for x in (-58, 0, 58):
        k.turn([(h + 13, 17.4), (h + 61, 17.4)], 'glowc', at=x, y=0, axis='z', n=24)
    for i in range(6):
        k.box(-72 + i * 9, -67 + i * 9, 41, 44 + (i * 5) % 13, 1.6, 'glowc', y=-Y - 5, bevel=0)
    k.at = dict(hinge=(0, Y - 6, H), turn=(-85, 0, 0), light=(.2, .85, 1))
    return k


def smuggler_trunk():
    """old wooden trunk with a round lid, brass and leather"""
    k = Kit('SmugglerTrunk')
    X, Y, h = 118, 76, 88
    for i in range(5):                                       # planks
        z = 8 + i * 16
        for s in (-1, 1):
            k.box(-X + 2, X - 2, z, z + 15.2, 9, 'wood' if (i + s) % 3 else 'walnut', y=s * (Y - 5), bevel=1.4, seg=1)
            k.box(*sorted((s * (X - 1), s * (X - 10))), z, z + 15.2, 2 * Y - 18, 'walnut' if i % 2 else 'wood', bevel=1.4, seg=1)
    k.box(-X + 8, X - 8, 6, 14, 2 * Y - 16, 'walnut', bevel=.6)
    for s in (-1, 1):
        for b in (-1, 1):
            k.top([(s * (X - 16), b * (Y + 1.6)), (s * (X + 2), b * (Y + 1.6)), (s * (X + 2), b * (Y - 16)), (s * (X - 2.4), b * (Y - 16)), (s * (X - 2.4), b * (Y - 2)), (s * (X - 16), b * (Y - 2))][::s * b], 5, h + 1, 'brass', bevel=1)
        k.box(-X, X, h - 7, h, 4, 'brass', y=s * Y, bevel=1), k.box(-X, X, 5, 13, 4, 'brass', y=s * Y, bevel=1)
        for x in (-104, -40, 40, 104):
            bolts(k, [(x, h - 3.5), (x, 9)], s * (Y + 1), 'gold', 2.2)
        for x in (-66, 66):
            k.box(x - 9, x + 9, 6, h - 1, 4, 'leather', y=s * (Y + 1), bevel=1.2)
    side_handle(k, X, 0, 58, 22, 'leather')
    # treasure: coins, bars, a dossier, an icon, candlestick
    k.box(-X + 10, X - 10, 14, 48, 2 * Y - 20, 'cloth', bevel=2)
    rng = np.random.default_rng(12)
    for i in range(46):
        x, y = rng.uniform(-94, 20), rng.uniform(-54, 52)
        o = k.turn([(0, 7), (.8, 7.8), (2.2, 7.8), (3, 7)], 'gold' if rng.random() < .75 else 'steel', axis='z', n=12)
        k.spin(o, rng.uniform(-28, 28), 'X'), k.spin(o, rng.uniform(-28, 28), 'Y'), k.move(o, x, y, 48 + rng.uniform(0, 14) * math.exp(-((x + 36) / 50) ** 2 - (y / 40) ** 2))
    for i in range(3):
        k.spin(k.box(40, 98, 48 + i * 10, 57.6 + i * 10, 24, 'gold', y=-28, r=2.4, bevel=2), (-8, 6, -14)[i], 'Z', (70, -28, 0))
    k.spin(k.box(38, 92, 48, 53, 46, 'linen', y=32, bevel=1), 14, 'Z', (65, 32, 0)), k.spin(k.box(60, 70, 48, 54, 47, 'racing', y=32, bevel=.4), 14, 'Z', (65, 32, 0))
    k.turn([(48, 15), (50, 16), (54, 6), (66, 4), (70, 7), (74, 4), (92, 4), (96, 10), (100, 11), (101, 7)], 'gold', at=-62, y=24, axis='z', n=24, smooth=50)
    k.part('Lid')
    H = h + 1
    a0 = lambda q: (math.cos(R(q)) * (Y + 1), H + math.sin(R(q)) * 46)
    for i in range(7):                                       # staves of the round lid
        p, q = a0(180 - i * 180 / 7), a0(180 - (i + 1) * 180 / 7 + 1)
        c = (0, H)
        inn = lambda v: (c[0] + (v[0] - c[0]) * .88, c[1] + (v[1] - c[1]) * .85)
        k.front([p, q, inn(q), inn(p)], -X + 3, X - 3, 'wood' if i % 2 else 'walnut', bevel=1.2, seg=1)
    for s in (-1, 1):
        k.front([(math.cos(R(q)) * (Y - 3), H + math.sin(R(q)) * 42) for q in range(0, 181, 15)], *sorted((s * (X - 3), s * (X - 11))), 'wood', bevel=1)
        k.front([(math.cos(R(q)) * (Y + 3), H + math.sin(R(q)) * 48.5) for q in range(0, 181, 12)] + [(math.cos(R(q)) * (Y - 6), H + math.sin(R(q)) * 40) for q in range(180, -1, -12)], *sorted((s * (X + 1), s * (X - 9))), 'brass', bevel=1)
        k.front([(math.cos(R(q)) * (Y + 4), H + math.sin(R(q)) * 49) for q in range(0, 181, 12)] + [(math.cos(R(q)) * (Y - 2), H + math.sin(R(q)) * 44) for q in range(180, -1, -12)], s * 66 - 9, s * 66 + 9, 'leather', bevel=1)
        k.box(s * 66 - 13, s * 66 + 13, H - 20, H + 2, 5, 'brass', y=-Y - 4, r=3, bevel=1.4)
    k.box(-19, 19, H - 26, H + 10, 6, 'brass', y=-Y - 3, r=8, bevel=1.8)
    k.turn([(-Y - 9, 6), (-Y - 8, 7), (-Y - 5, 7)], 'gold', at=0, z=H - 6, axis='y', n=18), k.side([(-1.8, H - 14), (1.8, H - 14), (1.4, H - 6), (-1.4, H - 6)], 2, 'dark', y=-Y - 9, bevel=.2)
    k.part('Glow')
    k.box(-X + 14, X - 14, h - 9.4, h - 8.6, 2 * Y - 28, 'glowy', bevel=0) if False else k.turn([(100, 5), (102, 6), (108, 3.6), (116, .8)], 'glowy', at=-62, y=24, axis='z', n=12)
    k.at = dict(hinge=(0, Y, H), turn=(-105, 0, 0), light=(1, .7, .25))
    return k


def tool_chest():
    """red mechanic's chest on castors: drawers below, open top"""
    k = Kit('ToolChest')
    X, Y, h = 116, 72, 186
    for a in (-1, 1):
        for b in (-1, 1):
            k.turn([(b * 50 - 6, 10), (b * 50 - 5, 12.5), (b * 50 + 5, 12.5), (b * 50 + 6, 10)], 'strap', at=a * 94, z=12.5, axis='y', n=24)
            k.box(a * 94 - 9, a * 94 + 9, 12, 27, 18, 'steel', y=b * 50, r=2, bevel=1.4)
    k.box(-X, X, 26, h - 30, 2 * Y, 'racing', r=3, bevel=2.6)
    shell(k, X, Y, h - 32, h, 6, 'racing', 'mat')
    F = -Y
    z = 34
    for i, t in enumerate((34, 26, 22, 20)):                 # drawers with steel lips; the third stands open
        o = 34 if i == 2 else 0
        for s in ((-1, 1) if i in (1, 3) else (0,)):
            a, b = (-X + 10, X - 10) if s == 0 else sorted((s * 3, s * (X - 10)))
            k.box(a, b, z, z + t - 3, 6 + o, 'racing', y=F - o / 2, r=2, bevel=1.4)
            k.box(a + 3, b - 3, z + t - 9, z + t - 4, 6, 'steel', y=F - o - 5, r=1.5, bevel=1.4)
            if o:
                k.box(a + 4, b - 4, z + t - 7, z + t - 3, o - 6, 'mat', y=F - o / 2 - 1, bevel=0)
                for q in range(8):
                    k.rod(a + 12 + q * 24, a + 30 + q * 24, 2.6 + q % 3, 'steel', y=F - o / 2 - 2, z=z + t - 1, n=10)
        z += t
    for s in (-1, 1):
        k.wire([(s * (X + 1), -34, 128), (s * (X + 14), -32, 128), (s * (X + 14), 32, 128), (s * (X + 1), 34, 128)], 4, 'steel', n=12)
        for b in (-1, 1):
            k.top([(s * (X - 9), b * (Y + 1.8)), (s * (X + 2), b * (Y + 1.8)), (s * (X + 2), b * (Y - 9)), (s * (X - 2), b * (Y - 9)), (s * (X - 2), b * (Y - 2)), (s * (X - 9), b * (Y - 2))][::s * b], 24, h - 2, 'park', bevel=1)
    k.box(-30, 30, h - 26, h - 9, 3, 'steel', y=F - 1, r=3, bevel=1), k.box(-25, 25, h - 22, h - 13, 3, 'racing', y=F - 2, r=2, bevel=.6)
    # tray on top: sockets, spanners, a suppressor and a sight
    k.box(-X + 7, X - 7, h - 20, h - 14, 2 * Y - 14, 'foam', bevel=0)
    for i in range(9):
        r = 4 + i * .8
        k.turn([(h - 15, r), (h - 14, r + .8), (h - 2, r + .8), (h - 1, r), (h - 1, r - 1.6), (h - 8, r - 1.8)], 'steel', at=-98 + i * 17, y=50, axis='z', n=16)
    for i in range(5):
        L = 34 + i * 7
        k.box(-98 + i * 15, -92 + i * 15, h - 14, h - 10, L, 'steel', y=6, r=0, bevel=1)
        for s in (-1, 1):
            k.turn([(h - 14.6, 6), (h - 9.4, 6)], 'steel', at=-95 + i * 15, y=6 + s * L / 2, axis='z', n=12)
    k.rod(4, 74, 9, 'park', y=14, z=h - 8, n=24, c=1.4), k.rod(8, 12, 9.6, 'blue', y=14, z=h - 8, n=24), k.rod(66, 70, 9.6, 'blue', y=14, z=h - 8, n=24)
    k.rod(4, 46, 9, 'poly', y=-22, z=h - 5, n=20, c=1.4), k.rod(45.6, 46.6, 7.4, 'lens', y=-22, z=h - 5, n=20, c=.2), k.box(14, 36, h - 14, h - 8, 14, 'park', y=-22, bevel=1)
    k.wire([(60, -50, h - 12), (80, -44, h - 11), (100, -20, h - 12), (102, 10, h - 12)], 4, 'orange', n=10)
    k.part('Lid')
    H = h + 1
    k.box(-X, X, H + 14, H + 20, 2 * Y, 'racing', r=3, bevel=2.4)
    for s in (-1, 1):
        k.box(-X, X, H, H + 16, 5, 'racing', y=s * (Y - 2.5), bevel=1.2), k.box(*sorted((s * X, s * (X - 5))), H, H + 16, 2 * Y - 9, 'racing', bevel=1.2)
    k.box(-70, 70, H + 19, H + 22, 66, 'park', r=3, bevel=1.2)
    for q in range(4):                                       # stripes
        k.top([(-58 + q * 30, -26), (-44 + q * 30, -26), (-26 + q * 30, 26), (-40 + q * 30, 26)], H + 21.6, H + 23, 'yellow', bevel=.3)
    for x in (-72, 72):
        latch(k, x, F, H + 1)
    k.part('Glow')
    k.box(84, 98, h - 24, h - 18, 3, 'glowo', y=F - 1.4, bevel=.6)
    k.at = dict(hinge=(0, Y, H), turn=(-100, 0, 0), light=(1, .45, .2))
    return k


# id: builder. Two sheets of pictures, five crates each.
SHEETS = dict(
    CratesA=dict(WeaponCase=weapon_case, GunSafe=gun_safe, TraumaCase=trauma_case, ServerRack=server_rack, DepositBoxes=deposit_boxes),
    CratesB=dict(CashCart=cash_cart, AirDrop=air_drop, CryoCase=cryo_case, SmugglerTrunk=smuggler_trunk, ToolChest=tool_chest),
)
ALL = {n: f for s in SHEETS.values() for n, f in s.items()}
