"""Ripper: the fast one. All tendon and bone, runs on blades that were once its forearms, the lower jaw has split in two."""
import random
from sculpt import Sculpt

COLOURS = dict(skin='9b968f', skin2='5c5b5b', vein='3a3444', deep='241a1c', sore='431718', flesh='461113', flesh2='78302b', fat='92745f', dark='120404',
               tooth='aba08a', tooth2='5e4c38', claw='2a221c', claw2='8a765a', bone='a59b87', bone2='463a2e')
VIEWS = dict(front=((-5.5, 11, 3.2), (0, .5, 2.7), 60, 1.1), side=((13, 1.2, 3.2), (0, .5, 2.6), 58, 1.), back=((6, -10, 5.4), (0, .2, 2.7), 60, 1.1),
             face=((-1.9, 6.6, 4.5), (0, 2.35, 4.05), 72, 1.))


def make():
    S, b, R = Sculpt('Ripper'), True, random.Random(3)
    B = S.bone
    B('hips', None, (0, -.85, 3.05))
    B('spine', 'hips', (0, -.45, 3.30))
    B('chest', 'spine', (0, .20, 3.65))
    B('neck', 'chest', (0, 1.10, 4.02))
    B('head', 'neck', (0, 1.85, 4.22))
    B('jaw', 'head', (.12, 2.00, 3.98), True)
    B('arm', 'chest', (.62, .75, 3.70), True)
    B('fore', 'arm', (1.05, .20, 2.55), True)
    B('blade', 'fore', (1.12, 1.35, 1.75), True)
    B('leg', 'hips', (.36, -.90, 2.95), True)
    B('shin', 'leg', (.58, .10, 1.95), True)
    B('foot', 'shin', (.56, -1.05, 1.05), True)
    B('toe', 'foot', (.56, -.62, .16), True)

    S.ball((0, -.85, 3.05), (.34, .34, .26), 'hips')
    S.ball((.24, -.92, 3.20), (.08, .30, .18), 'hips', (18, 18, 0), .06, both=b)
    S.cone((0, -.75, 3.10), (0, -.05, 3.45), .19, .22, 'spine', .12)
    S.ball((0, .40, 3.60), (.40, .74, .50), 'chest', (24, 0, 0), .14)
    S.ball((0, .85, 3.78), (.34, .36, .38), 'chest', (0, 0, 0), .14)
    for i in range(8):
        t = i / 7
        y, z, w = .98 - 1.25 * t, 3.98 - .52 * t, .43 - .11 * t ** 2
        S.chain([(.06, y - .10, z + .12), (w * .85, y - .04, z - .02), (w + .04, y + .06, z - .30), (w * .8, y + .18, z - .58 + .10 * t), (.09, y + .32, z - .74 + .20 * t)],
                [.036, .048, .050, .042, .028], 'chest' if i < 6 else 'spine', .03, both=b)
    for i in range(16):                                                                   # spine with thorns that grow through
        t = i / 15
        y, z = 1.10 - 2.0 * t, 4.22 - .30 * t - .72 * t ** 3 + .10 * (1 - (2 * t - 1) ** 2)
        n = 'chest' if y > .05 else 'spine' if y > -.6 else 'hips'
        S.ball((0, y, z), (.055, .07, .07), n, (20, 0, 0), .04)
        l = .16 + .34 * (1 - (2 * t - 1) ** 2)
        S.spike([(0, y, z - .02), (0, y - .10, z + l * .6), (0, y - .28, z + l)], .050, n, 'bone', sides=4, flat=.6)
    S.ball((.30, .62, 4.02), (.09, .34, .24), 'chest', (20, 28, 0), .06, both=b)
    S.cone((0, 1.00, 3.92), (0, 1.80, 4.22), .19, .14, 'neck', .12)
    S.cone((.12, .95, 3.72), (.10, 1.80, 4.08), .06, .045, 'neck', .05, 'flesh', both=b)
    S.cone((.20, .95, 3.98), (.12, 1.78, 4.26), .06, .05, 'neck', .05, both=b)

    # head: a mask of bone with too many eyes
    S.ball((0, 1.98, 4.30), (.25, .46, .23), 'head', (-8, 0, 0), .10)
    S.ball((0, 2.18, 4.31), (.235, .42, .19), 'head', (-14, 0, 0), .05, 'bone')
    S.cone((0, 2.35, 4.20), (0, 2.80, 4.02), .15, .075, 'head', .07, 'bone')
    S.chain([(0, 1.80, 4.52), (0, 2.15, 4.53), (0, 2.50, 4.36)], [.03, .045, .03], 'head', .05, 'bone')
    S.chain([(.17, 2.58, 4.12), (.25, 2.30, 4.14), (.26, 1.95, 4.18)], [.035, .05, .04], 'head', .03, 'bone', both=b)
    for x, y, z, r in ((.155, 2.45, 4.27, .068), (.215, 2.24, 4.33, .052), (.10, 2.60, 4.19, .040)):
        S.ball((x, y + .03, z + .01), (r * 1.65, r * 1.9, r * 1.35), 'head', (0, 0, -30), .02, 'dark', both=b, cut=True)
        S.ball((x - .030, y - .035, z - .004), r * .48, 'head', k=.005, paint='eye', both=b)
    S.ball((0, 2.30, 4.00), (.13, .46, .07), 'head', (-14, 0, 0), .03, 'dark', cut=True)
    for i in range(3):                                                                    # horns grow backwards
        a = (.10 + .07 * i, 1.78 - .02 * i, 4.44 - .09 * i)
        S.spike([a, (a[0] * 1.5, 1.45, a[2] + .16 - .05 * i), (a[0] * 2.0, 1.12 + .12 * i, a[2] + .10 - .10 * i)], .058 - .008 * i, 'head', 'bone', both=b, sides=5)
    # two half jaws, spread
    S.chain([(.15, 1.96, 4.04), (.27, 2.26, 3.84), (.27, 2.58, 3.72), (.17, 2.86, 3.72)], [.06, .06, .05, .034], 'jaw', .03, 'flesh', both=b)
    S.chain([(.30, 2.24, 3.83), (.31, 2.58, 3.71), (.19, 2.90, 3.72)], [.035, .035, .028], 'jaw', .02, 'bone', both=b)
    S.cone((.18, 2.05, 3.94), (.02, 1.86, 3.96), .05, .06, 'jaw', .05, 'flesh', both=b)
    S.chain([(0, 1.95, 4.02), (0, 2.30, 3.92), (.03, 2.60, 3.74), (-.02, 2.82, 3.50), (.02, 2.90, 3.24)], [.05, .05, .04, .03, .012], 'head', .03, 'tongue')
    S.spike([(.17, 2.84, 3.72), (.10, 3.02, 3.78), (.04, 3.10, 3.92)], .04, 'jaw', both=b, sides=4)
    for i in range(7):
        t = i / 6
        l = .13 + .09 * R.random()
        x, y, z = .26 - .06 * t ** 3, 2.20 + .62 * t, 3.86 - .13 * t
        S.spike([(x - .02, y, z), (x - .09, y + .02, z + l * .5), (x - .13, y + .03, z + l)], .026, 'jaw', both=b, sides=4)
        x, y, z = .045 + .12 * (1 - t) ** .6, 2.22 + .54 * t, 4.05 - .06 * t
        S.spike([(x, y, z + .03), (x * 1.2, y + .02, z - l * .6), (x * 1.05, y - .01, z - l * 1.15)], .026, 'head', both=b, sides=4)

    # arms end in blades
    S.ball((.60, .72, 3.72), (.15, .20, .20), 'arm', k=.08, both=b)
    S.cone((.62, .70, 3.64), (1.03, .22, 2.62), .115, .080, 'arm', .08, both=b)
    S.cone((.72, .76, 3.48), (1.02, .36, 2.80), .070, .045, 'arm', .05, 'flesh', both=b)
    S.cone((.68, .52, 3.42), (1.00, .14, 2.76), .060, .045, 'arm', .05, both=b)
    S.ball((1.05, .16, 2.55), (.095, .11, .12), 'fore', k=.05, both=b)
    S.spike([(1.05, .14, 2.58), (1.08, -.12, 2.66), (1.12, -.36, 2.92)], .065, 'fore', 'bone', both=b)
    S.cone((1.05, .22, 2.50), (1.12, 1.32, 1.80), .092, .060, 'fore', .06, both=b)
    S.cone((1.06, .30, 2.34), (1.11, 1.00, 1.88), .060, .035, 'fore', .04, 'flesh', both=b)
    S.ball((1.12, 1.36, 1.76), (.085, .11, .11), 'blade', k=.05, paint='flesh', both=b)
    S.spike([(1.12, 1.26, 1.92), (1.14, 1.92, 1.30), (1.10, 1.72, .02)], .155, 'blade', 'bone', both=b, sides=6, flat=.30)
    S.spike([(1.08, 1.30, 1.70), (1.04, 1.52, 1.28), (1.00, 1.36, .86)], .055, 'blade', 'claw', both=b, sides=4, flat=.6)
    S.chain([(1.18, 1.34, 1.72), (1.27, 1.48, 1.52), (1.29, 1.46, 1.32)], [.04, .032, .024], 'blade', .03, both=b)
    S.spike([(1.29, 1.47, 1.36), (1.30, 1.50, 1.20), (1.29, 1.42, 1.06)], .026, 'blade', 'claw', both=b, sides=4)

    # legs like a jumping insect
    S.ball((.36, -.82, 2.86), (.17, .24, .24), 'leg', k=.10, both=b)
    S.cone((.37, -.85, 2.88), (.57, .06, 2.00), .155, .088, 'leg', .08, both=b)
    S.cone((.42, -.80, 2.62), (.56, -.06, 1.92), .085, .055, 'leg', .05, 'flesh', both=b)
    S.ball((.58, .12, 1.94), (.095, .11, .11), 'shin', k=.05, both=b)
    S.cone((.58, .06, 1.92), (.56, -1.02, 1.10), .092, .055, 'shin', .06, both=b)
    S.cone((.58, -.28, 1.90), (.56, -1.02, 1.22), .060, .032, 'shin', .05, both=b)
    S.ball((.56, -1.08, 1.06), (.068, .085, .09), 'foot', k=.04, both=b)
    S.spike([(.56, -1.08, 1.06), (.56, -1.26, 1.14), (.56, -1.38, 1.34)], .045, 'foot', 'bone', both=b, sides=4)
    S.cone((.56, -1.04, 1.00), (.56, -.64, .24), .062, .052, 'foot', .04, both=b)
    S.ball((.56, -.56, .14), (.10, .13, .09), 'toe', k=.05, both=b)
    for x in (-.13, 0, .13):
        S.cone((.56 + x * .6, -.52, .14), (.56 + x * 1.5, -.16 - abs(x) * .6, .12), .052, .040, 'toe', .03, both=b)
        S.spike([(.56 + x * 1.5, -.20 - abs(x) * .6, .14), (.56 + x * 1.8, .02 - abs(x) * .6, .18), (.56 + x * 1.9, .14 - abs(x) * .6, .0)], .042, 'toe', 'claw', both=b, sides=4)
    return S


def tint(P, N, C, R):
    import numpy as np
    from sculpt import fbm, step
    n = fbm(P * 1.6, 3)
    far = np.maximum(step(2.6, 1.0, P[:, 2] + .5 * n), step(.75, 1.1, np.abs(P[:, 0]) + .15 * n)) * .82   # limbs turn black
    far = far * (1 - .6 * step(.0, .5, P[:, 1] - 1.35) * step(1.9, 1.2, P[:, 2]))
    m = step(.62, .1, np.linalg.norm((P - [0, 2.75, 3.75]) * [1, .8, .8], axis=1) + .2 * fbm(P * 5, 3)) * .6
    m = np.maximum(m, step(1.0, .2, P[:, 2] + .3 * n) * step(1.2, 1.5, P[:, 1]) * .8)                      # blood on the blades
    C = C * (1 - far[:, None]) + np.array([.013, .010, .012]) * far[:, None]
    return C * (1 - m[:, None]) + np.array([.050, .006, .005]) * m[:, None], R - .22 * m - .1 * far
