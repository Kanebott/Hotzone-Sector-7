"""Pack Hunter: once a dog. The skin has slipped off its muzzle and flanks, the shoulders stand higher than the head."""
import random
from sculpt import Sculpt

COLOURS = dict(skin='6a5850', skin2='3c3532', vein='2a2228', deep='1c1210', sore='3c1413', flesh='43100f', flesh2='742a24', fat='8c6a54', dark='160505',
               tooth='a99c82', tooth2='5a4832', claw='1d1814', claw2='5c4a34', bone='a59574', bone2='4d3c2a', fur='2b2622', fur2='100e0d')
VIEWS = dict(front=((-5.2, 9.5, 3.0), (0, .4, 2.0), 58, .95), side=((12, .6, 2.8), (0, .3, 1.9), 56, .85), back=((6, -9.5, 4.8), (0, 0, 1.9), 58, .95),
             face=((-2.3, 6.1, 3.4), (0, 2.25, 2.75), 66, 1.))


def make():
    S, b, R = Sculpt('PackHunter'), True, random.Random(9)
    B = S.bone
    B('hips', None, (0, -1.05, 2.45))
    B('chest', 'hips', (0, .10, 2.55))
    B('neck', 'chest', (0, 1.15, 2.95))
    B('head', 'neck', (0, 1.90, 3.10))
    B('jaw', 'head', (0, 2.02, 2.90))
    B('tail', 'hips', (0, -1.50, 2.55))
    B('tail2', 'tail', (0, -2.15, 2.15))
    B('front', 'chest', (.40, .92, 2.50), True)
    B('frontLow', 'front', (.46, .62, 1.52), True)
    B('frontPaw', 'frontLow', (.46, .82, .36), True)
    B('hind', 'hips', (.36, -1.15, 2.35), True)
    B('hindLow', 'hind', (.44, -.86, 1.42), True)
    B('hindPaw', 'hindLow', (.44, -1.42, .78), True)

    # trunk
    S.ball((0, .55, 2.42), (.50, .86, .74), 'chest', (8, 0, 0), .15)
    S.ball((0, .98, 2.55), (.42, .44, .60), 'chest', (0, 0, 0), .15)
    S.cone((0, -.15, 2.52), (0, -1.15, 2.48), .34, .30, 'hips', .20)
    S.ball((0, -.45, 2.02), (.32, .55, .22), 'hips', (12, 0, 0), .12, cut=True)          # tucked belly
    S.ball((.16, -1.18, 2.42), (.22, .36, .30), 'hips', k=.12, both=b)
    for i in range(7):                                                                    # ribs, bare on the flanks
        y = .95 - .24 * i
        w = .50 - .010 * (i - 2) ** 2
        S.chain([(.07, y - .02, 2.98 - .03 * i), (w * .85, y - .10, 2.76 - .02 * i), (w + .03, y - .13, 2.38), (w * .74, y - .06, 2.00 + .035 * i), (.12, y + .06, 1.80 + .06 * i)],
                [.04, .055, .058, .05, .035], 'chest', .035, 'flesh' if 1 <= i <= 5 else 'skin', both=b)
    S.ball((.47, .10, 2.35), (.10, .50, .34), 'chest', (6, 0, 0), .06, 'flesh', both=b)
    for i in range(6):
        y = .90 - .24 * i
        S.chain([(.545 - .012 * (i - 2) ** 2, y - .12, 2.60), (.55 - .012 * (i - 2) ** 2, y - .14, 2.32), (.44, y - .09, 2.06)], [.042, .045, .035], 'chest', .02, 'bone' if i in (1, 2, 3) else 'flesh', both=b)
    # spine and mane
    for i in range(15):
        t = i / 14
        y, z = 1.15 - 2.65 * t, 3.18 - .42 * t ** .7 - .10 * t ** 3
        S.ball((0, y, z), (.06, .085, .10 - .03 * t), 'chest' if y > -.35 else 'hips', (25, 0, 0), .05, 'fur' if i < 7 else 'skin')
    S.cone((0, .95, 3.08), (0, 1.62, 3.26), .20, .18, 'neck', .12, 'fur')
    for i in range(30):
        t = R.random()
        x = R.uniform(-.24, .24)
        y, z = 1.95 - 2.3 * t, 3.32 - .34 * t - abs(x) * .55
        l = (.40 + .30 * R.random()) * (1 - .45 * t)
        S.spike([(x, y, z - .10), (x * 1.3, y - .16, z + .55 * l), (x * 1.7, y - .30 - .5 * l, z + .72 * l)], .055, 'neck' if y > 1.15 else 'chest' if y > -.35 else 'hips', 'fur', sides=3, flat=.45)
    # neck
    S.cone((0, 1.02, 2.72), (0, 1.80, 3.02), .37, .24, 'neck', .15)
    S.cone((.16, 1.00, 2.50), (.12, 1.86, 2.90), .14, .09, 'neck', .06, 'flesh', both=b)
    S.cone((0, 1.02, 2.40), (0, 1.86, 2.82), .13, .09, 'neck', .06)
    # shoulders, higher than the head
    S.ball((.36, .72, 2.86), (.17, .30, .46), 'chest', (-22, 10, 0), .10, 'fur', both=b)
    S.ball((.44, .88, 2.44), (.20, .28, .36), 'front', (-12, 0, 0), .10, both=b)
    # front legs
    S.cone((.42, .92, 2.40), (.46, .62, 1.58), .19, .125, 'front', .10, both=b)
    S.cone((.50, .62, 2.35), (.48, .52, 1.62), .13, .08, 'front', .06, 'flesh', both=b)
    S.ball((.46, .56, 1.52), (.11, .13, .13), 'frontLow', k=.05, both=b)
    S.cone((.46, .64, 1.48), (.46, .86, .22), .115, .085, 'frontLow', .07, both=b)
    S.cone((.50, .56, 1.42), (.48, .78, .62), .07, .04, 'frontLow', .05, both=b)
    # hind legs
    S.ball((.37, -1.08, 2.18), (.20, .36, .46), 'hind', (18, 0, 0), .10, both=b)
    S.cone((.38, -1.15, 2.25), (.44, -.84, 1.46), .22, .12, 'hind', .10, both=b)
    S.cone((.44, -1.28, 2.10), (.44, -1.12, 1.45), .13, .07, 'hind', .06, 'flesh', both=b)
    S.cone((.44, -.88, 1.42), (.44, -1.42, .82), .115, .062, 'hindLow', .07, both=b)
    S.cone((.44, -1.10, 1.38), (.44, -1.46, .90), .055, .035, 'hindLow', .05, both=b)
    S.ball((.44, -1.46, .80), (.07, .09, .09), 'hindPaw', k=.05, both=b)
    S.cone((.44, -1.42, .74), (.44, -1.24, .20), .07, .062, 'hindPaw', .05, both=b)
    for y, n in ((.90, 'frontPaw'), (-1.14, 'hindPaw')):
        S.ball((.455, y, .17), (.14, .17, .11), n, k=.06, both=b)
        for x, l in ((-.11, .22), (-.04, .29), (.05, .29), (.12, .21)):
            S.cone((.455 + x * .8, y + .06, .17), (.455 + x * 1.2, y + .06 + l * .8, .10), .062, .050, n, .03, both=b)
            S.spike([(.455 + x * 1.2, y + .03 + l * .8, .13), (.455 + x * 1.3, y + .17 + l * .8, .15), (.455 + x * 1.35, y + .27 + l * .8, .01)], .036, n, 'claw', both=b, sides=4)
    # tail: bare, like a rat
    S.chain([(0, -1.45, 2.55), (0, -1.80, 2.42), (0, -2.15, 2.15)], [.14, .09, .07], 'tail', .10)
    S.chain([(0, -2.15, 2.15), (.03, -2.45, 1.85), (-.02, -2.75, 1.70), (.02, -3.05, 1.68)], [.07, .055, .04, .02], 'tail2', .04)

    # head: the front half is bare skull
    S.ball((0, 1.98, 3.16), (.30, .38, .27), 'head', k=.12)
    S.ball((.23, 1.98, 3.04), (.12, .22, .17), 'head', k=.06, paint='flesh', both=b)
    S.cone((0, 2.18, 3.10), (0, 2.86, 2.93), .20, .115, 'head', .08, 'bone')
    S.cone((.09, 2.30, 3.02), (.065, 2.84, 2.90), .10, .07, 'head', .05, 'bone', both=b)
    S.chain([(.08, 2.20, 3.30), (.20, 2.14, 3.28), (.285, 2.00, 3.20)], [.05, .06, .04], 'head', .04, both=b)
    S.chain([(.19, 2.40, 3.00), (.29, 2.20, 3.00), (.30, 1.96, 3.02)], [.035, .045, .04], 'head', .03, 'bone', both=b)
    S.ball((.20, 2.29, 3.155), (.105, .12, .085), 'head', (0, 0, -30), .03, 'dark', both=b, cut=True)
    S.ball((.190, 2.225, 3.15), (.036, .036, .034), 'head', k=.01, paint='eye', both=b)
    S.ball((.035, 2.95, 2.99), (.030, .075, .045), 'head', (0, 0, 8), .02, 'dark', both=b, cut=True)
    S.ball((0, 2.42, 2.80), (.125, .50, .055), 'head', (-10, 0, 0), .03, 'dark', cut=True)
    # ears: one torn off
    S.ball((.25, 1.74, 3.40), (.085, .035, .25), 'head', (-52, 22, -20), .06, 'fur')
    S.ball((.265, 1.765, 3.425), (.05, .028, .19), 'head', (-52, 22, -20), .02, 'dark', cut=True)
    S.ball((-.25, 1.80, 3.34), (.08, .04, .11), 'head', (-52, -22, 20), .05, 'fur')
    # jaw hangs open, tongue
    S.chain([(.23, 1.98, 2.88), (.17, 2.26, 2.68), (.085, 2.66, 2.47), (.03, 2.76, 2.44)], [.075, .07, .058, .055], 'jaw', .04, 'flesh', both=b)
    S.cone((.12, 2.42, 2.56), (.05, 2.74, 2.42), .05, .05, 'jaw', .03, 'bone', both=b)
    S.ball((0, 2.36, 2.62), (.10, .34, .04), 'jaw', (-27, 0, 0), .04, 'flesh')
    S.chain([(0, 2.15, 2.76), (.02, 2.46, 2.68), (.06, 2.74, 2.55), (.13, 2.90, 2.33), (.15, 2.90, 2.14)], [.07, .07, .06, .05, .025], 'jaw', .03, 'tongue')
    S.chain([(.235, 2.02, 2.96), (.20, 2.18, 2.76)], [.04, .035], 'jaw', .04, 'flesh', both=b)
    for i in range(8):
        t = i / 7
        x, y, z = .035 + .11 * t ** .7, 2.92 - .60 * t, 2.84 + .04 * t
        l = (.30 if i == 1 else .13 + .05 * R.random()) * (1 - .2 * t)
        S.spike([(x, y, z + .05), (x * 1.12, y + .03, z - l * .45), (x * 1.06, y - .02, z - l)], .038 if i == 1 else .028, 'head', both=b, sides=4)
        x, y, z = .035 + .10 * t ** .7, 2.76 - .50 * t, 2.46 + .24 * t
        l = (.26 if i == 1 else .11 + .05 * R.random()) * (1 - .2 * t)
        S.spike([(x, y, z), (x * 1.12, y + .05, z + l * .5), (x * 1.06, y + .03, z + l)], .036 if i == 1 else .026, 'jaw', both=b, sides=4)
    return S


def tint(P, N, C, R):
    import numpy as np
    from sculpt import fbm, step
    d = step(1.1, .1, P[:, 2] + .4 * fbm(P * 1.8, 3)) * .7
    m = step(.75, .15, np.linalg.norm((P - [0, 2.8, 2.6]) * [1, .8, .8], axis=1) + .2 * fbm(P * 5, 3)) * .6
    C = C * (1 - d[:, None]) + np.array([.012, .010, .008]) * d[:, None]
    return C * (1 - m[:, None]) + np.array([.050, .006, .005]) * m[:, None], R - .22 * m
