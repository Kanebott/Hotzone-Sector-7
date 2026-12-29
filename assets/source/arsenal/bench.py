"""Close-up pieces of the arsenal in the weapons' own kit (millimetres). Bench frame: X right, Y away from the player, Z up from the bench top.
The stand is built in weapon space instead (X towards the muzzle, origin = the grip), so it fits every gun."""
import math
import os
import sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'weapons'))
import kit
from kit import Kit, arc, R

kit.KINDS.update(
    mat=((.030, .040, .046), (.052, .064, .069), 0, .74, (.20, .22, .22), 0, .60, 1.1, 'grain'),
    gun=((.075, .080, .082), (.115, .120, .120), 1, .52, (.44, .42, .39), 1, .36, 1., 'steel'),
    green=((.018, .110, .040), (.012, .080, .030), 0, .50, (.10, .16, .10), 0, .5, .5, 'cloth'),
    foam=((.020, .021, .022), (.032, .033, .034), 0, .95, (.05, .05, .05), 0, .9, .3, 'grain'),
    lens=((.050, .012, .060), (.020, .030, .085), .9, .06, (.1, .1, .1), 1, .1, 0, 'none'),
    ruby=((.60, .010, .008), (.60, .010, .008), 0, .10, (.6, .1, .1), 0, .1, 0, 'none'),
    copper=((.50, .210, .100), (.36, .140, .070), 1, .32, (.70, .42, .26), 1, .25, .5, 'steel'),
    grid=((.13, .15, .15), (.09, .105, .105), 0, .7, (.2, .2, .2), 0, .7, 0, 'none'),
)


def bench(w=3700, d=1050):
    """steel bench with a rubber cutting mat; top at z = 0, the player at -y"""
    k = Kit('Bench')
    k.top([(-w / 2, 0, 8), (w / 2, 0, 8), (w / 2, d, 8), (-w / 2, d, 8)], -46, 0, 'gun', bevel=4)
    k.box(-w / 2 - 6, w / 2 + 6, -58, 4, 16, 'steel', y=-8, r=5, bevel=2)                    # front lip
    for x in np.arange(-w / 2 + 90, w / 2, 240):
        k.pin(x, -27, 9, -22, -12, 'steel', n=12)
    m = 1750
    k.top([(-m / 2 - 40, 60, 14), (m / 2 - 40, 60, 14), (m / 2 - 40, 800, 14), (-m / 2 - 40, 800, 14)], 0, 7, 'mat', bevel=2)
    for i in range(1, 14):                                                                 # printed grid
        x = -m / 2 - 40 + i * m / 14
        k.top([(x - .9, 90), (x + .9, 90), (x + .9, 770), (x - .9, 770)], 6.6, 7.25, 'grid', bevel=0)
    for i in range(1, 6):
        y = 90 + i * 680 / 6
        k.top([(-m / 2, y - .9), (m / 2 - 80, y - .9), (m / 2 - 80, y + .9), (-m / 2, y + .9)], 6.6, 7.25, 'grid', bevel=0)
    for s in (-1, 1):                                                                      # legs, drawers
        x = s * (w / 2 - 70)
        for y in (70, d - 70):
            k.box(x - 45, x + 45, -950, -46, 90, 'gun', y=y, bevel=3)
            k.box(x - 70, x + 70, -950, -935, 140, 'steel', y=y, bevel=2)
        a, b = sorted((s * (w / 2 - 130), s * (w / 2 - 830)))
        k.box(a, b, -640, -46, d - 160, 'red', y=d / 2, bevel=5)
        for i in range(4):
            z = -190 - i * 145
            k.box(a + 18, b - 18, z, z + 128, 14, 'red', y=72, r=4, bevel=2.5)
            k.box(a + 120, b - 120, z + 82, z + 100, 26, 'steel', y=58, r=6, bevel=3)
    k.box(-w / 2 + 60, w / 2 - 60, -820, -790, d - 150, 'gun', y=d / 2, bevel=3)              # lower shelf
    k.box(-w / 2, w / 2, 0, 90, 14, 'gun', y=d - 8, bevel=2)                                  # upstand
    return k


def stand(front=(458, 38), rear=(-150, -8), floor=-250, wide=52):
    """red gun stand: long base, a fork under the handguard and a cradle under the stock. front, rear = (x, z) of the gun's underside"""
    k = Kit('Stand')
    F, (fx, fz), (rx, rz) = floor, front, rear
    a, b = rx - 130, fx + 120
    for s in (-1, 1):                                                                      # two rails with slots
        rail = k.side([(a, F + 14, 10), (b, F + 14, 10), (b, F + 62, 16), (a, F + 62, 16)], 18, 'red', y=s * 66, bevel=2.5)
        holes = [k.side([(x, F + 28, 9), (x + 66, F + 28, 9), (x + 66, F + 48, 9), (x, F + 48, 9)], 60, 'dark', y=s * 66, bevel=0) for x in np.arange(a + 34, b - 90, 104)]
        k.cut(rail, *holes)
        for x in (a + 24, b - 24):
            k.turn([(F, 21), (F + 4, 24), (F + 14, 22), (F + 20, 12)], 'dark', at=x, y=s * 66, axis='z', n=18)
    k.box(a + 30, a + 150, F + 18, F + 30, 134, 'red', bevel=2), k.box(b - 150, b - 30, F + 18, F + 30, 134, 'red', bevel=2)
    k.top([(a + 170, -56, 6), (b - 170, -56, 6), (b - 170, 56, 6), (a + 170, 56, 6)], F + 20, F + 26, 'red', bevel=1.5)       # parts tray
    for x in (a + 175, b - 175):
        k.box(x - 4, x + 4, F + 20, F + 44, 112, 'red', bevel=1.5)

    def post(x, z, long, fork):
        k.box(x - long / 2 - 16, x + long / 2 + 16, F + 50, F + 66, 150, 'red', bevel=3)      # foot across the rails
        k.front([(-46, F + 60, 4), (46, F + 60, 4), (30, z - 60, 14), (-30, z - 60, 14)], x - long / 2, x + long / 2, 'red', bevel=3)
        k.turn([(z - 80, 15), (z - 44, 15)], 'steel', at=x, axis='z', n=20)
        h = 34 if fork else 26
        w = wide / 2 + 9
        U = [(-w - 9, z - 46, 8), (w + 9, z - 46, 8), (w + 9, z + h, 6), (w, z + h, 3), (w, z - 14, 10), (-w, z - 14, 10), (-w, z + h, 3), (-w - 9, z + h, 6)]
        k.front(U, x - long / 2, x + long / 2, 'red', bevel=2)
        V = [(-w + 1, z - 13, 8), (w - 1, z - 13, 8), (w - 1, z + h - 4, 2), (w - 9, z + h - 4, 2), (w - 9, z - 3, 8), (-w + 9, z - 3, 8), (-w + 9, z + h - 4, 2), (-w + 1, z + h - 4, 2)]
        k.front(V, x - long / 2 + 4, x + long / 2 - 4, 'foam', bevel=1)
        k.pin(x, F + 92, 9, -62, 62, 'steel', n=16)                                           # clamp screw with a knob
        k.turn([(62, 10), (66, 21), (84, 22), (90, 17)], 'dark', z=F + 92, at=x, axis='y', n=10, smooth=20)
    post(fx, fz, 40, True), post(rx, rz, 62, False)
    return k


def case():
    """open tool case; origin = middle of its base"""
    k = Kit('Case')
    W, D, H = 520, 380, 120
    o = k.top([(-W / 2, -D / 2, 34), (W / 2, -D / 2, 34), (W / 2, D / 2, 34), (-W / 2, D / 2, 34)], 0, H, 'poly', bevel=6)
    k.cut(o, k.top([(-W / 2 + 22, -D / 2 + 22, 20), (W / 2 - 22, -D / 2 + 22, 20), (W / 2 - 22, D / 2 - 22, 20), (-W / 2 + 22, D / 2 - 22, 20)], 26, H + 20, 'foam', bevel=0))
    k.top([(-W / 2 + 24, -D / 2 + 24, 18), (W / 2 - 24, -D / 2 + 24, 18), (W / 2 - 24, D / 2 - 24, 18), (-W / 2 + 24, D / 2 - 24, 18)], 24, 62, 'foam', bevel=2)
    k.top([(-W / 2 - 9, -D / 2 - 9, 40), (W / 2 + 9, -D / 2 - 9, 40), (W / 2 + 9, -D / 2 + 1, 30), (-W / 2 - 9, -D / 2 + 1, 30)], H - 26, H - 8, 'poly', bevel=3)
    for x in np.arange(-W / 2 + 60, W / 2 - 30, 70):
        k.box(x, x + 26, 12, H - 30, 14, 'poly', y=-D / 2 - 3, r=4, bevel=3)
    for x in (-150, 150):
        k.box(x - 28, x + 28, H - 60, H - 4, 16, 'dark', y=-D / 2 - 14, r=5, bevel=3)
    # lid, leaning back
    n = len(k.parts['Body'])
    o = k.top([(-W / 2, D / 2, 34), (W / 2, D / 2, 34), (W / 2, D / 2 + D, 34), (-W / 2, D / 2 + D, 34)], H - 2, H + 78, 'poly', bevel=6)
    k.cut(o, k.top([(-W / 2 + 20, D / 2 + 20, 20), (W / 2 - 20, D / 2 + 20, 20), (W / 2 - 20, D / 2 + D - 20, 20), (-W / 2 + 20, D / 2 + D - 20, 20)], H + 26, H + 90, 'foam', bevel=0))
    k.top([(-W / 2 + 22, D / 2 + 22, 18), (W / 2 - 22, D / 2 + 22, 18), (W / 2 - 22, D / 2 + D - 22, 18), (-W / 2 + 22, D / 2 + D - 22, 18)], H + 24, H + 42, 'foam', bevel=2)
    for o in k.parts['Body'][n:]:
        k.spin(o, 72, 'X', (0, D / 2, H))
    for x in (-170, 170):
        k.pin(x, H, 9, D / 2 - 14, D / 2 + 14, 'steel')

    def driver(x, y, a, r=15, L=108, blade=130):
        m = len(k.parts['Body'])
        k.turn([(0, r * .6), (6, r * .95), (24, r), (60, r * .82), (84, r), (L - 6, r * .8), (L, r * .5)], 'red', z=76, n=10, smooth=24, bevel=1)
        k.turn([(L - 2, r * .62), (L + 12, r * .5)], 'dark', z=76, n=14)
        k.rod(L + 8, L + blade, 3.6, 'steel', z=76, n=12)
        k.box(L + blade - 8, L + blade + 6, 73.6, 78.4, 8, 'steel', bevel=.8)
        for o in k.parts['Body'][m:]:
            k.spin(o, a, 'Z'), k.move(o, x, y)
    driver(-190, -96, 14), driver(-196, -40, 9, 13, 96, 110), driver(-186, 12, 4, 17, 118, 150), driver(-190, 72, -4, 12, 90, 90)
    for i in range(6):                                                                     # sockets
        k.turn([(62, 11 + i), (88, 11 + i), (89, 10 + i), (89, 6.5 + i * .7), (70, 6 + i * .7)], 'steel', at=130 + (i % 2) * 56, y=-110 + (i // 2) * 52, axis='z', n=18)
    k.wire([(120, 78, 92), (150, 84, 92), (210, 96, 92)], 7, 'steel', w=11), k.turn([(76, 19), (94, 20), (98, 17)], 'steel', at=118, y=77, axis='z', n=24)
    return k


def round_(k, x, y, a, z=0, s=1., up=False, tip='copper'):
    """one cartridge, lying or standing"""
    m = len(k.parts[k.now]) if k.now in k.parts else 0
    r = 5.6 * s
    k.turn([(0, r), (1.4, r), (2, r * .84), (3.4, r * .84), (4, r), (28 * s, r * .93), (33 * s, r * .62), (39 * s, r * .60)], 'brass', n=14)
    k.turn([(38 * s, r * .55), (46 * s, r * .5), (52 * s, r * .3), (56 * s, r * .08)], tip, n=14)
    for o in k.parts[k.now][m:]:
        k.spin(o, -90, 'Y') if up else k.spin(o, a, 'Z')
        k.move(o, x, y, z + (0 if up else r))


def clutter(seed=4):
    """rounds, rag, oil, tape, wire, brushes and a tray"""
    k, g = Kit('Clutter'), np.random.default_rng(seed)
    Z = 7
    for i in range(11):
        round_(k, g.uniform(-60, 90) + 250, g.uniform(120, 260), g.uniform(0, 360), Z)
    for i in range(15):                                                                    # block of rounds
        round_(k, -640 + (i % 5) * 17, 330 + (i // 5) * 17, 0, Z + 9, up=True)
    k.box(-658, -552, Z, Z + 22, 58, 'walnut', y=347, r=3, bevel=2)
    # oil bottle, tins
    k.turn([(Z, 24), (Z + 4, 27), (Z + 78, 27), (Z + 90, 18), (Z + 96, 10), (Z + 110, 9)], 'olive', at=-770, y=430, axis='z', smooth=50), k.turn([(Z + 108, 7), (Z + 122, 5), (Z + 150, 1.6)], 'red', at=-770, y=430, axis='z', n=16)
    k.turn([(Z, 40), (Z + 2, 42), (Z + 30, 42), (Z + 32, 40)], 'steel', at=-700, y=520, axis='z', smooth=30), k.turn([(Z + 30, 43.5), (Z + 44, 43.5), (Z + 46, 41)], 'red', at=-700, y=520, axis='z', smooth=30)
    # roll of green tape, spool of copper wire
    k.turn([(Z, 27), (Z, 46), (Z + 24, 46), (Z + 24, 27), (Z, 27)], 'green', at=430, y=560, axis='z', n=36, smooth=30)
    k.turn([(Z, 30), (Z + 5, 30), (Z + 5, 14), (Z + 45, 14), (Z + 45, 30), (Z + 50, 30)], 'ash', at=-560, y=610, axis='z', n=28, smooth=30)
    for i in range(9):
        t = np.linspace(0, 2 * math.pi, 25)[:-1]
        k.wire([(-560 + 23 * math.cos(q), 610 + 23 * math.sin(q), Z + 8.5 + i * 4.2) for q in t], 2.1, 'copper', n=6, close=True)
    # cleaning rod and brushes
    k.wire([(-460, 150, Z + 5), (60, 112, Z + 5)], 3.4, 'steel'), k.wire([(-540, 156, Z + 11), (-455, 150, Z + 11)], 11, 'red', n=12)
    for j, y in enumerate((225, 262)):
        k.wire([(-520, y, Z + 9), (-420, y + 12, Z + 9)], 2, 'steel'), k.wire([(-505, y + 2, Z + 9), (-462, y + 7, Z + 9)], 8.5, 'brass' if j else 'white', n=9)
    # rag with folds
    n = 26
    P = [[(-860 + 250 * i / n + 14 * math.sin(j * .5), 120 + 200 * j / n + 12 * math.sin(i * .45), Z + 3 + 10 * (1 + math.sin(i * .62 + j * .31)) * (.5 + .5 * math.sin(j * .47 - i * .2)) ) for j in range(n + 1)] for i in range(n + 1)]
    v = [p for q in P for p in q]
    f = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)]
    k.put(v + [(x, y, z - 2.4) for x, y, z in v], f + [tuple(q + len(v) for q in reversed(p)) for p in f], 'cloth', smooth=80)
    return k


def lamp():
    """bent-arm work lamp with a warm bulb; clamps on the back edge"""
    k = Kit('Lamp')
    k.box(-26, 26, 0, 30, 60, 'dark', r=4, bevel=3), k.turn([(28, 10), (60, 10)], 'steel', axis='z')
    k.wire([(0, 0, 50), (-60, 20, 380)], 8, 'steel'), k.wire([(-60, 20, 380), (90, -190, 640)], 8, 'steel')
    for p in ((0, 0, 52), (-60, 20, 380), (90, -190, 640)):
        k.pin(p[0], p[2], 17, p[1] - 14, p[1] + 14, 'dark', n=18)
    m = len(k.parts['Body'])
    k.turn([(0, 20), (20, 32), (50, 40), (130, 96), (134, 96), (128, 90), (52, 34), (20, 24)], 'red', axis='z', n=36, smooth=40)
    for o in k.parts['Body'][m:]:
        k.spin(o, 180, 'X'), k.spin(o, 24, 'X'), k.spin(o, 14, 'Y'), k.move(o, 100, -200, 640)
    return k


def tools():
    """hand tools hanging on the board: x along the board, z up, the board at y = 0 (tools at -y)"""
    k = Kit('Tools')
    Y = -14

    def spanner(x, z, L, r):
        k.box(x - r * .45, x + r * .45, z - L, z, 6, 'steel', y=Y, r=2, bevel=1.5)
        for q, up in ((z, 1), (z - L, -1)):
            o = k.pin(x, q, r, Y - 4, Y + 4, 'steel', n=24)
            k.cut(o, k.side([(x - r * .42, q), (x + r * .42, q), (x + r * .42, q + up * r * 1.6), (x - r * .42, q + up * r * 1.6)], 40, 'dark', y=Y, bevel=0) if up > 0 else k.pin(x, q, r * .55, Y - 20, Y + 20, 'dark', n=6, c=0))
        k.wire([(x, 0, z + 4), (x, Y - 12, z + 4)], 2.4, 'steel')
    for i in range(6):
        spanner(i * 62, 0, 230 - i * 22, 19 - i * 1.6)
    x = 440                                                                                # hammer
    k.box(x - 11, x + 11, -290, 0, 20, 'ash', y=Y, r=6, bevel=5), k.side([(x - 52, -12, 4), (x + 30, -14, 4), (x + 62, -4, 2), (x + 30, 16, 6), (x - 52, 16, 4)], 26, 'park', y=Y, bevel=3)
    x = 560                                                                                # saw
    k.wire([(x, 0), (x, 30), (x + 250, 30), (x + 250, 0)], 5, 'steel', y=Y), k.box(x - 6, x + 256, -10, 2, 1.6, 'steel', y=Y), k.side([(x - 10, 12, 8), (x - 40, 6, 10), (x - 66, -80, 10), (x - 30, -80, 10), (x - 8, -14, 6)], 24, 'red', y=Y, bevel=4)
    for i in range(5):                                                                     # files
        x = 560 + i * 48
        k.box(x - 7, x + 7, -270, -140, 5, 'park', y=Y, bevel=.6), k.turn([(-144, 9), (-130, 12), (-80, 13), (-60, 8)], 'red' if i % 2 else 'ash', at=x, y=Y, axis='z', n=16, smooth=50)
    x = 850                                                                                # pliers
    for s in (-1, 1):
        k.wire([(x + s * 5, -50), (x + s * 24, -100), (x + s * 20, -190)], 8, 'red', y=Y), k.side([(x, -52), (x + s * 13, -40, 3), (x + s * 9, 0, 3), (x, 14)], 12, 'park', y=Y, bevel=2)
    k.pin(x, -44, 12, Y - 9, Y + 9, 'steel')
    return k


# guns on the punched wall behind the bench: x, z in the bench frame, gun
RACK = [(100, 545, 'Carbine'), (-790, 600, 'MachinePistol'), (130, 960, 'Shotgun'), (-1000, 1000, 'LightMachineGun'), (100, 1270, 'BoltRifle'), (-1000, 1330, 'AssaultRifle'), (100, 1560, 'DoubleBarrel'), (-1000, 1600, 'Carbine'),
        (-1750, 640, 'Revolver'), (-2250, 640, 'ServicePistol'), (1250, 1330, 'BoltRifle'), (1250, 1600, 'AssaultRifle'), (-2250, 1150, 'Shotgun'), (2450, 1150, 'Carbine')]
TOOLS = (760, 1040, 1000)


def hooks():
    """the pegs that hold the guns of RACK"""
    k = Kit('Hooks')
    for x, z, n in RACK:
        for q in ((-120, 60) if n in ('Revolver', 'ServicePistol') else (-330, 110)):
            k.wire([(x + q, 1048, z + 2), (x + q, 985, z + 2), (x + q, 978, z + 14)], 4, 'red', n=8)
    return k
