"""Crier: a thin woman who is afraid of you. Her throat has swollen to a lamp; when it lights up, she calls everything that can hear."""
import math
import random
from sculpt import Sculpt

COLOURS = dict(skin='a59c93', skin2='6d6a6b', vein='4a3d52', deep='33222a', sore='5a2430', flesh='5e1a22', flesh2='8a3a3a', fat='9c7a68', dark='0b0508',
               tooth='a89b80', tooth2='5c4a34', claw='3d3128', claw2='7a6a55', bone='a89878', bone2='5a4a38', cloth='8a8478', dirt='2a241d', fur='14110f', fur2='2b2622')
VIEWS = dict(front=((-4.2, 11.4, 3.2), (0, .15, 2.6), 62), side=((11.5, 1.6, 3.2), (0, .2, 2.6), 62), back=((5.5, -10, 4.8), (0, .1, 2.6), 62),
             face=((-2.0, 5.2, 4.3), (0, .55, 4.25), 74, 1.))
SOFT = .026


def make():
    S, b, R = Sculpt('Crier'), True, random.Random(21)
    B = S.bone
    B('hips', None, (0, 0, 2.62))
    B('spine', 'hips', (0, 0, 2.95))
    B('chest', 'spine', (0, .06, 3.40))
    B('neck', 'chest', (0, .28, 4.00))
    B('head', 'neck', (0, .52, 4.32))
    B('jaw', 'head', (0, .60, 4.20))
    B('arm', 'chest', (.46, .14, 3.90), True)
    B('fore', 'arm', (.66, .02, 2.95), True)
    B('hand', 'fore', (.68, .28, 2.10), True)
    B('leg', 'hips', (.20, 0, 2.52), True)
    B('shin', 'leg', (.25, .10, 1.40), True)
    B('foot', 'shin', (.25, -.06, .24), True)
    S.ball((0, 0, 2.62), (.31, .22, .22), 'hips')
    S.cone((0, 0, 2.75), (0, .02, 3.15), .17, .18, 'spine', .12)
    S.ball((0, .06, 3.52), (.33, .25, .40), 'chest', (-10, 0, 0), .12)
    S.ball((.25, .08, 3.86), (.23, .13, .10), 'chest', (0, 8, 0), .08, both=b)
    for i in range(6):
        z = 3.74 - .11 * i
        S.chain([(.04, .30 - .012 * i, z), (.22, .24 - .01 * i, z - .02), (.325 - .01 * i, .05, z + .06)], [.022, .030, .026], 'chest', .025, both=b)
    # neck with the sac of light
    S.cone((0, .16, 3.90), (0, .46, 4.32), .115, .10, 'neck', .08)
    S.ball((0, .48, 4.04), (.215, .20, .22), 'neck', k=.06)
    S.ball((0, .555, 4.03), (.160, .160, .165), 'neck', k=.004, paint='eye')
    for a in (-60, -20, 20, 60):                                                          # veins over it
        x = .20 * math.sin(math.radians(a))
        S.chain([(x * .6, .60, 4.22), (x * 1.05, .70 - abs(x) * .5, 4.04), (x * .7, .60, 3.86)], [.022, .015, .020], 'neck', .012, 'flesh')
    # head: small, wide open mouth, weeping eyes
    S.ball((0, .60, 4.58), (.265, .30, .32), 'head', k=.10)
    S.ball((0, .76, 4.42), (.18, .16, .17), 'head', k=.10)
    S.chain([(.05, .87, 4.66), (.17, .81, 4.67), (.25, .68, 4.60)], [.036, .040, .03], 'head', .035, both=b)
    S.ball((.115, .87, 4.575), (.075, .085, .055), 'head', (0, 12, -14), .03, 'dark', both=b, cut=True)
    S.ball((.112, .815, 4.572), (.038, .038, .034), 'head', k=.01, paint='bone', both=b)
    S.chain([(.12, .865, 4.53), (.135, .87, 4.40), (.13, .80, 4.24)], [.018, .015, .008], 'head', .012, 'dark', both=b, cut=True)
    S.cone((0, .875, 4.60), (0, .925, 4.49), .024, .036, 'head', .04)
    S.ball((0, .87, 4.33), (.115, .15, .135), 'head', k=.03, paint='dark', cut=True)
    S.chain([(.19, .62, 4.30), (.15, .78, 4.16), (.05, .87, 4.10)], [.05, .042, .045], 'jaw', .04, both=b)
    for s in (1, -1):
        for i in range(5):
            t = i / 4
            x = s * (.014 + .092 * t)
            S.spike([(x, .915 - .06 * t, 4.44), (x, .92 - .06 * t, 4.41), (x, .912 - .06 * t, 4.375)], .016, 'head', sides=4)
            S.spike([(x, .885 - .05 * t, 4.145 + .02 * t), (x, .90 - .05 * t, 4.175 + .02 * t), (x, .89 - .05 * t, 4.205 + .02 * t)], .016, 'jaw', sides=4)
    # wet hair in strings, over half the face
    S.ball((0, .47, 4.69), (.290, .30, .27), 'head', (14, 0, 0), .04, 'fur')
    for i in range(17):
        a = math.radians(-150 + 300 * i / 16 + 180)
        x, y = .27 * math.sin(a), .52 + .28 * math.cos(a)
        l = .75 + .75 * R.random()
        if y > .72:
            l *= .55
        S.chain([(x * .8, y * .9 + .05, 4.78), (x * 1.12, y + (y - .52) * .25, 4.45), (x * 1.25, y - .06 + (y - .52) * .2, 4.62 - l)], [.065, .050, .014], 'head', .03, 'fur')
    # arms: hands that hide the face
    S.ball((.46, .13, 3.88), (.115, .12, .13), 'arm', k=.06, both=b)
    S.cone((.48, .12, 3.82), (.65, .03, 3.02), .074, .056, 'arm', .05, both=b)
    S.ball((.66, .01, 2.95), .066, 'fore', k=.04, both=b)
    S.cone((.66, .03, 2.90), (.68, .26, 2.18), .060, .042, 'fore', .04, both=b)
    S.ball((.68, .32, 2.02), (.070, .055, .12), 'hand', (14, 0, 0), .03, both=b)
    for x, l in ((-.090, .85), (-.030, 1.), (.032, .97), (.092, .80)):
        S.chain([(.68 + x, .35, 1.94), (.68 + x * 1.5, .42, 1.94 - .24 * l), (.68 + x * 1.6, .42, 1.94 - .46 * l)], [.038, .036, .033], 'hand', .004, both=b)
        S.spike([(.68 + x * 1.6, .42, 1.96 - .46 * l), (.68 + x * 1.6, .44, 1.90 - .46 * l), (.68 + x * 1.6, .42, 1.83 - .46 * l)], .018, 'hand', 'claw', both=b, sides=4)
    S.chain([(.62, .34, 2.02), (.55, .42, 1.88), (.55, .45, 1.74)], [.044, .042, .038], 'hand', .012, both=b)
    # legs
    S.cone((.20, 0, 2.50), (.25, .09, 1.48), .130, .078, 'leg', .08, both=b)
    S.ball((.25, .11, 1.40), .080, 'shin', k=.04, both=b)
    S.cone((.25, .08, 1.34), (.25, -.05, .30), .070, .044, 'shin', .05, both=b)
    S.ball((.25, -.06, .22), (.068, .075, .11), 'foot', k=.05, both=b)
    S.cone((.25, -.07, .13), (.27, .28, .075), .070, .062, 'foot', .05, both=b)
    for x in (-.06, -.02, .02, .06):
        S.cone((.27 + x * .7, .26, .07), (.27 + x * 1.2, .40 - abs(x) * .6, .045), .032, .024, 'foot', .02, both=b)
    # hospital gown, wet and torn
    S.ball((0, .05, 3.48), (.375, .30, .44), 'chest', (-8, 0, 0), .06, 'cloth')
    S.ball((0, .34, 3.86), (.17, .18, .17), 'chest', k=.03, paint='skin', cut=True)
    S.ball((0, .0, 2.95), (.33, .26, .42), 'spine', k=.12, paint='cloth')
    S.cone((.47, .12, 3.86), (.56, .07, 3.45), .135, .125, 'arm', .06, 'cloth', both=b)
    for i in range(14):
        a = math.radians(360 * i / 14)
        x, y = .27 * math.sin(a), .20 * math.cos(a)
        l = .85 + .55 * R.random()
        n = 'hips' if abs(x) < .09 else 'legR' if x > 0 else 'legL'
        S.cone((x, y, 2.72), (x * 1.45, y * 1.5, 2.62 - l), .115, .060, n, .07, 'cloth')
    return S


def tint(P, N, C, R):
    import numpy as np
    from sculpt import fbm, step
    n = fbm(P * 1.8, 3)
    d = step(1.6, .3, P[:, 2] + .5 * n) * .6                                              # wet and black from below
    C = C * (1 - d[:, None]) + np.array([.022, .018, .015]) * d[:, None]
    m = step(.42, .10, np.linalg.norm((P - [0, .86, 4.08]) * [1, 1, .6], axis=1) + .12 * fbm(P * 6, 3)) * .5
    return C * (1 - m[:, None]) + np.array([.055, .008, .008]) * m[:, None], R - .15 * d
