"""Brute: a mountain of a man with scrap iron bolted to his front. Guards one place. The back is bare: spine, boils and raw flesh, which is where to shoot."""
import math
import random
from sculpt import Sculpt

COLOURS = dict(skin='82705f', skin2='514842', vein='3a2f3a', deep='2c1a17', sore='6a2016', flesh='6a1c18', flesh2='94423a', fat='a5825c', dark='0a0605',
               tooth='a89b80', tooth2='5c4a34', claw='2c241d', claw2='6a563b', bone='a89878', bone2='5a4a38', cloth='3a3429', dirt='0f0c09', iron='56585a', iron2='6b3417', plate='56585a', plate2='6b3417', stone='77736b', stone2='4c4943')
VIEWS = dict(front=((-6.4, 16.5, 4.4), (0, .2, 3.45), 60), side=((17, 2, 4.4), (0, .2, 3.45), 60), back=((8, -15, 7), (0, 0, 3.5), 60),
             face=((-2.8, 7.6, 5.9), (0, .9, 5.6), 70, 1.))
TRIS = 7500
CAGE = .06
SOFT = .035


def make():
    S, b, R = Sculpt('Brute'), True, random.Random(31)
    B = S.bone
    B('hips', None, (0, 0, 3.10))
    B('spine', 'hips', (0, .05, 3.60))
    B('chest', 'spine', (0, .15, 4.40))
    B('neck', 'chest', (0, .62, 5.45))
    B('head', 'neck', (0, .82, 5.62))
    B('jaw', 'head', (0, .95, 5.42))
    B('arm', 'chest', (1.38, .25, 5.25), True)
    B('fore', 'arm', (1.95, .10, 3.65), True)
    B('hand', 'fore', (2.05, .55, 2.15), True)
    B('leg', 'hips', (.62, 0, 2.90), True)
    B('shin', 'leg', (.80, .18, 1.55), True)
    B('foot', 'shin', (.80, -.05, .40), True)
    # belly and barrel chest
    S.ball((0, .02, 3.08), (.86, .62, .50), 'hips', k=.2)
    S.ball((0, .26, 3.72), (.98, .82, .78), 'spine', k=.25)
    S.ball((0, .16, 4.72), (1.22, .82, .88), 'chest', (-10, 0, 0), .28)
    S.ball((.62, .52, 4.92), (.62, .40, .48), 'chest', (0, 10, 0), .16, both=b)
    S.ball((.80, .06, 5.42), (.70, .48, .36), 'chest', (0, 22, 0), .20, both=b)           # neck muscles like a bull
    # the back: raw, with the spine out and boils
    S.ball((0, -.62, 4.70), (.66, .30, .96), 'chest', (-8, 0, 0), .10, 'flesh')
    S.ball((.56, -.50, 4.96), (.44, .26, .62), 'chest', (0, -14, 0), .10, 'flesh', both=b)
    S.ball((0, -.46, 3.72), (.50, .30, .66), 'spine', k=.10, paint='flesh')
    for i in range(12):
        t = i / 11
        y, z = -.52 - .42 * math.sin(math.pi * (.12 + .72 * t)), 3.10 + 2.42 * t
        S.ball((0, y, z), (.12, .15, .10), 'hips' if t < .12 else 'spine' if t < .42 else 'chest', (16, 0, 0), .04, 'bone')
        if 1 < i < 11:
            S.spike([(0, y - .04, z), (0, y - .26, z + .03), (0, y - .40, z + .16)], .07, 'spine' if t < .42 else 'chest', 'bone', sides=5, flat=.7)
            S.chain([(.09, y + .02, z), (.36, y + .02, z - .05), (.62, y + .18, z - .16)], [.055, .050, .032], 'spine' if t < .42 else 'chest', .03, 'bone', both=b)
    for x, y, z, r in ((.52, -.80, 5.02, .20), (-.40, -.90, 4.56, .24), (.36, -.86, 4.22, .17), (-.66, -.70, 5.10, .16), (-.28, -.76, 3.80, .19), (.42, -.68, 3.62, .14), (.72, -.62, 4.62, .15), (-.62, -.70, 4.12, .13)):
        S.ball((x, y, z), r, 'chest' if z > 4.1 else 'spine', k=.05, paint='tooth')
    # head: sunk between the shoulders, welded into an iron mask
    S.cone((0, .40, 5.36), (0, .80, 5.62), .44, .38, 'neck', .20)
    S.ball((0, .86, 5.84), (.40, .42, .42), 'head', k=.12)
    S.ball((0, .96, 5.86), (.42, .42, .44), 'head', k=.02, paint='iron')
    S.ball((0, .52, 5.90), (.60, .28, .60), 'head', k=.02, paint='skin', cut=True)
    S.ball((0, .70, 5.90), (.375, .36, .40), 'head', k=.04)
    S.chain([(-.24, 1.37, 5.96), (.24, 1.37, 5.96)], .052, 'head', .015, 'dark', cut=True)  # the slit
    for x in (.145,):
        S.ball((x, 1.285, 5.96), (.050, .045, .040), 'head', k=.004, paint='eye', both=b)
    S.chain([(0, 1.25, 6.16), (0, 1.38, 5.90), (0, 1.29, 5.62)], [.035, .045, .040], 'head', .02, 'iron')
    for x, z in ((.26, 6.12), (.32, 5.72), (.12, 6.20), (.18, 5.56)):
        S.ball((x, .96 + .42 * math.sqrt(1 - (x / .42) ** 2 - ((z - 5.86) / .44) ** 2), z), .036, 'head', k=.008, paint='iron', both=b)
    for i in range(5):                                                                    # holes to breathe through
        S.ball((-.16 + .08 * i, 1.33, 5.68), (.022, .10, .040), 'head', k=.006, paint='dark', cut=True)
    S.chain([(.34, .92, 5.50), (.22, 1.18, 5.34), (0, 1.28, 5.30)], [.12, .11, .11], 'jaw', .06, both=b)
    # plates in front: a manhole lid on the belly, doors on the chest, chains over the shoulders
    S.ball((0, 1.06, 4.76), (.98, .17, .66), 'chest', (-12, 0, 0), .03, 'iron')
    S.ball((0, .98, 4.80), (.80, .16, .50), 'chest', (-12, 0, 0), .03, 'iron')
    S.ball((0, 1.10, 3.72), (.68, .15, .60), 'spine', (4, 0, 0), .02, 'iron')
    S.ball((0, 1.19, 3.72), (.50, .11, .44), 'spine', (4, 0, 0), .015, 'iron')
    for i in range(10):
        a = math.radians(36 * i)
        S.ball((.56 * math.sin(a), 1.17 - .05 * abs(math.sin(a)), 3.72 + .49 * math.cos(a)), .050, 'spine', k=.01, paint='iron')
    for x, z in ((.78, 5.10), (.84, 4.62), (.36, 5.28), (.40, 4.32)):
        S.ball((x, 1.16 - .12 * x, z), .062, 'chest', k=.01, paint='iron', both=b)
    S.chain([(.62, .92, 5.20), (.70, .50, 5.72), (.66, -.10, 5.76), (.52, -.60, 5.40)], .070, 'chest', .02, 'iron', both=b)
    for i in range(3):                                                                    # shoulder guards in three leaves
        S.ball((1.44 + .14 * i, .26, 5.62 - .30 * i), (.52 - .03 * i, .52, .13), 'arm', (0, 34 + 14 * i, 0), .02, 'iron', both=b)
    S.spike([(1.56, .26, 5.70), (1.72, .26, 6.00), (1.92, .24, 6.22)], .11, 'arm', 'iron', both=b, sides=5)
    # arms
    S.ball((1.38, .22, 5.20), (.50, .48, .50), 'arm', k=.18, both=b)
    S.cone((1.46, .20, 5.05), (1.92, .10, 3.80), .42, .30, 'arm', .16, both=b)
    S.ball((1.66, .36, 4.50), (.27, .27, .46), 'arm', (0, -20, 0), .12, both=b)
    S.ball((1.95, .04, 3.62), (.28, .29, .28), 'fore', k=.12, both=b)
    S.cone((1.96, .12, 3.50), (2.05, .50, 2.35), .35, .21, 'fore', .14, both=b)
    S.cone((1.97, .24, 3.10), (2.04, .46, 2.52), .36, .29, 'fore', .02, 'iron', both=b)
    # left: a fist like a shovel
    S.ball((-2.05, .64, 1.90), (.27, .24, .32), 'handL', (16, 0, 0), .08)
    for i, x in enumerate((-.20, -.07, .07, .20)):
        S.chain([(-2.05 + x, .76, 1.72), (-2.05 + x * 1.3, .98, 1.46), (-2.05 + x * 1.2, .90, 1.18)], [.105, .100, .080], 'handL', .05)
        S.spike([(-2.05 + x * 1.2, .91, 1.22), (-2.05 + x * 1.2, .94, 1.06), (-2.05 + x * 1.2, .86, .92)], .070, 'handL', 'claw', sides=4)
    S.chain([(-1.84, .70, 1.86), (-1.66, .92, 1.64), (-1.70, 1.00, 1.38)], [.105, .095, .075], 'handL', .05)
    # right: grown into a lump of concrete on steel bars
    S.ball((2.05, .64, 1.95), (.29, .27, .32), 'handR', (16, 0, 0), .08)
    S.ball((2.08, .80, 1.22), (.52, .56, .54), 'handR', (12, 20, 8), .05, 'stone')
    S.ball((2.34, 1.02, .98), (.32, .34, .34), 'handR', (40, 10, 30), .05, 'stone')
    S.ball((1.82, .56, .96), (.32, .30, .32), 'handR', (10, 40, 0), .05, 'stone')
    for x0, y0, z0, x1, y1, z1 in ((2.4, 1.2, 1.3, 2.9, 1.7, 1.5), (2.1, 1.25, .9, 2.2, 1.8, .6), (1.7, .4, .9, 1.35, .1, .7), (2.5, .7, .8, 2.98, .6, .6), (1.9, 1.2, 1.5, 1.7, 1.66, 1.8)):
        S.cone((x0, y0, z0), (x1, y1, z1), .040, .036, 'handR', .01, 'iron')
    S.chain([(2.30, .40, 2.40), (2.38, .84, 2.10), (2.10, 1.02, 1.80), (1.80, .82, 1.60), (1.82, .42, 1.72)], .055, 'handR', .015, 'iron')
    # legs like pillars
    S.cone((.60, 0, 2.86), (.80, .16, 1.70), .50, .34, 'leg', .16, both=b)
    S.ball((.80, .20, 1.55), (.31, .32, .30), 'shin', k=.10, both=b)
    S.cone((.80, .12, 1.45), (.80, -.03, .50), .32, .22, 'shin', .12, both=b)
    S.ball((.80, .50, 1.62), (.26, .11, .30), 'shin', (6, 0, 0), .02, 'iron', both=b)
    S.cone((.80, -.12, .22), (.84, .55, .17), .235, .200, 'foot', .10, both=b)
    for x in (-.15, 0, .15):
        S.cone((.84 + x, .55, .14), (.84 + x * 1.35, .84, .10), .105, .080, 'foot', .05, both=b)
    # trousers, chain for a belt
    S.ball((0, .02, 2.98), (.92, .68, .42), 'hips', k=.08, paint='cloth')
    S.cone((.60, 0, 2.84), (.80, .14, 1.86), .56, .44, 'leg', .12, 'cloth', both=b)
    for i in range(16):
        a = math.radians(22.5 * i)
        S.ball((.94 * math.sin(a), .04 + .72 * math.cos(a), 3.30 + .02 * (i % 2)), (.115, .115, .052 if i % 2 else .09), 'hips', (0, 0, -22.5 * i), .008, 'iron')
    for i in range(5):
        S.ball((.52, .70 + .02 * i, 3.12 - .15 * i), (.052 if i % 2 else .085, .05, .085), 'hips', k=.008, paint='iron')
    return S


def tint(P, N, C, R):
    import numpy as np
    from sculpt import fbm, step
    d = step(1.8, .1, P[:, 2] + .7 * fbm(P * 1.2, 3)) * .55
    C = C * (1 - d[:, None]) + np.array([.020, .016, .012]) * d[:, None]
    m = step(1.3, .4, np.linalg.norm(P - [2.1, 1.1, .8], axis=1) + .4 * fbm(P * 3, 3)) * .65          # the club has been used
    return C * (1 - m[:, None]) + np.array([.055, .007, .006]) * m[:, None], R - .12 * m
