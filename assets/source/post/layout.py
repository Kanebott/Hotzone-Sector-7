"""Where everything stands in the trading post, in the post's own frame (studs; see post.py). Used by look.py and by place.py, so the picture and the game agree.
Rows are (thing, x, y, z, turn about z in degrees, size, own rotation)."""
import math
import numpy as np
import post

S = 3.57 / 1000                                               # millimetres to studs


def turn(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array(dict(X=[[1, 0, 0], [0, c, -s], [0, s, c]], Y=[[c, 0, s], [0, 1, 0], [-s, 0, c]], Z=[[c, -s, 0], [s, c, 0], [0, 0, 1]])[axis])


I, UP, SIDE, SIDE_, FLAT = np.eye(3), turn('X', -90), turn('Y', 90), turn('Y', -90), turn('X', 90)
c, t = post.CY, 3.44
TRADERS = [('Magpie', *post.TRADERS['magpie'], .16, 0, S, I), ('Anvil', *post.TRADERS['anvil'], .16, 0, S, I)]
# built with the weapon kit, in millimetres
KITS = [(n, x, y, z, r, k * S, R) for n, x, y, z, r, k, R in (
    ('Scale', -3.3, c - .2, 8.9, 0, 1.15, I), ('Till', -11.9, c - .2, t, 14, .95, I), ('Ledger', -9.55, c - .55, t + .02, 6, 1., I), ('Small', -4.3, c - .8, t + .01, -8, 1., I), ('Lantern', -13.2, c + .5, t + 1.27, 0, 1., I),
    ('Hubcap', -14.2, -9.9, 8.2, 0, 1., SIDE), ('Hubcap', -14.25, -12.6, 6.4, 0, .9, SIDE), ('Hubcap', -14.25, -14.8, 8.4, 0, 1.05, SIDE), ('Hubcap', -14.25, -17., 6.6, 0, .95, SIDE), ('Clock', -.35, -3.4, 7.6, 0, 1.1, SIDE_), ('Clock', -14.2, -4., 7.4, 0, 1., SIDE))]
# the game's items; size = longest side
ITEMS = [('OldBanknotes', -10.2, c + .6, t, 20, .62, I), ('OldBanknotes', -10.15, c + .62, t + .22, -8, .62, I), ('OldBanknotes', -9.5, c + .75, t, 60, .62, I), ('GoldIcon', -2., c + .5, t, -16, 1., I), ('SilverWatch', -7.9, c - .6, t + .1, 10, .55, UP),
         ('ScrapMetal', -6.7, c + .1, t + .08, 30, 1., I), ('Toolset', -7.75, c + .2, t + .07, -20, .9, I), ('ScrapMetal', -3.3, c - .2, 5.33, 0, .55, I)]
ITEMS += [(n, x, -1.5, z, r, s, I) for n, x, z, s, r in (
    ('GoldIcon', -8.6, 5.5, 1.2, 0), ('DoctorsKit', -6.6, 5.5, 1.35, 10), ('EmberCore', -4.5, 5.5, 1.1, 0), ('Can', -9.8, 5.5, .75, 20), ('Can', -9.25, 5.5, .75, -10), ('Headset', -12.7, 2.8, 1.2, 10), ('Toolset', -10.8, 2.8, 1.4, -5), ('SealedDossier', -9.2, 2.8, 1.2, 8), ('MaskT2', -7.4, 2.8, 1.2, 5),
    ('RadAway', -6., 2.8, .9, 0), ('SparkShard', -2.5, 5.5, 1.3, 0), ('BackpackT1', -12.4, 8.2, 1.7, 0), ('IronHeart', -10.2, 8.2, 1.1, 0), ('BackpackSmall', -4., 8.2, 1.5, 8), ('Cloth', -7.8, 8.2, 1.4, -5), ('MRE', -5.6, 8.2, 1., 6))]
ITEMS += [(n, x, -1., z, (x - 8) * -2, s, I) for n, x, z, s in (('VestHeavy', 8., 5.9, 2.5), ('VestLight', 8., 3.2, 2.4), ('BackpackT2', 10.7, 3.05, 2.4), ('BackpackT3', 13., 3.05, 2.9))]
ITEMS += [(n, 1.9 + i * 1.85, -.8, 9.25, 8 * (-1) ** i, s, I) for i, (n, s) in enumerate((('Helmet', 1.35), ('MaskT1', 1.05), ('MaskT2', 1.25), ('MaskT3', 1.3), ('Helmet', 1.35), ('Balaclava', 1.35), ('Ammo', 1.5)))]
ITEMS += [(n, 1.9 + i * 1.5, -1.5, 3.05, 6, s, I) for i, (n, s) in enumerate((('Ammo', 1.3), ('Medkit', 1.2), ('Filter', .8)))]
ITEMS += [(n, x, c + y, t + z, r, s, I) for n, x, y, z, s, r in (('Ammo', 2.1, .1, .06, 1.4, 12), ('Ammo', 2.2, .15, .74, 1.2, -6), ('Medkit', 3.9, .35, .06, 1.2, -12), ('RadAway', 3.2, -.8, .06, .62, 0), ('Bandage', 4.3, -.85, .06, .6, 24), ('Filter', 12.9, -.8, .1, .62, 0), ('Helmet', 12.6, .45, .1, 1.25, 24))]
# the guns that are already in the game; muzzle to the left
GUNS = [(n, x, -.35, z, 0, S, I) for n, x, z in (('AssaultRifle', 4.6, 8.), ('BoltRifle', 4.5, 7.), ('Shotgun', 4.5, 6.), ('Carbine', 4.6, 5.), ('MachinePistol', 4.1, 4.), ('LightMachineGun', 12.2, 8.1), ('DoubleBarrel', 12., 7.1))]
GUNS += [('ServicePistol', 9.2, c - .3, t + .28, 14, S, FLAT), ('Revolver', 11., c - .7, t + .28, -8, S, FLAT), ('Carbine', 10.9, c + .25, t + .28, 3, S, FLAT)]
# the rifle on Anvil's shoulder: rotation and place in Anvil's own frame, in millimetres
SHOULDER = ('AssaultRifle', np.array([[-.11957, -.99283, 0], [.61778, -.0744, -.78282], [.77721, -.0936, .62224]]), np.array([270., -294., 1497.]))
# pieces of the map, smaller
PROPS = [('Television', -11.6, -1.35, 5.5, 4, .55), ('Television', -3.6, -1.35, 2.8, -6, .5), ('Pallets', -12.2, -17.2, .15, 8, .8), ('Crate', -12.3, -17.2, 2.5, 14, .6), ('AmmoBox', 12.4, -17.4, .15, -20, .9), ('AmmoBox', 12.3, -14.6, .15, 6, .9)]
# what the player sees at each counter: eye and aim; the camera is 44 degrees high
VIEWS = dict(Sell=((-6.6, -13.4, 6.), (-7.3, -5, 5.05)), Buy=((6.7, -13.6, 6.), (6.6, -5, 5.2)))
