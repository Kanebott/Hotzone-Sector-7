"""Moth: a starved body hung between two pairs of wings, all eyes. It sees light and nothing else. Hovers, so it is sculpted above the ground."""
import random
from sculpt import Sculpt

COLOURS = dict(skin='7d7263', skin2='4c443b', vein='2f2a2c', deep='1d1512', sore='4a2418', flesh='4a1a14', flesh2='74382a', fat='8c6b4c', dark='0b0706',
               tooth='8f8063', tooth2='43361f', claw='1f1914', claw2='5a482f', bone='9b8c70', bone2='4c3f2c', fur='a5957a', fur2='55493a', cloth='6d5d49', dirt='241c15', wing='8a7758', wing2='3d3226', hide='6a5c48', hide2='3a3024')
VIEWS = dict(front=((-4.2, 13, 5.2), (0, 0, 4.4), 52, 1.), side=((12.5, 3, 5), (0, -.2, 4.3), 56, 1.05), back=((5, -12.5, 7), (0, -.2, 4.4), 52, 1.),
             face=((-2.2, 5.6, 6.0), (0, .55, 5.55), 74, 1.))
TRIS = 5200


def make():
    S, b, R = Sculpt('Moth'), True, random.Random(8)
    B = S.bone
    B('hips', None, (0, -.10, 3.95))
    B('chest', 'hips', (0, 0, 4.45))
    B('neck', 'chest', (0, .28, 5.05))
    B('head', 'neck', (0, .42, 5.28))
    B('tail', 'hips', (0, -.20, 3.75))
    B('arm', 'chest', (.44, .22, 4.86), True)
    B('fore', 'arm', (.70, .30, 4.05), True)
    B('leg', 'hips', (.20, -.05, 3.80), True)
    B('shin', 'leg', (.30, .30, 2.90), True)
    B('wing', 'chest', (.24, -.22, 4.95), True)
    B('wingLow', 'chest', (.20, -.24, 4.50), True)
    # body
    S.ball((0, .02, 4.72), (.40, .32, .44), 'chest', (-10, 0, 0), .10)
    S.ball((0, .02, 4.96), (.46, .36, .26), 'chest', (-10, 0, 0), .10, 'fur')
    for i in range(9):                                                                    # collar of matted fur
        import math
        a = math.radians(40 * i)
        x, y = .34 * math.sin(a), .10 + .30 * math.cos(a)
        S.cone((x * .7, y * .8, 5.10), (x * 1.35, y * 1.35 - .03, 4.84 - .07 * R.random()), .13, .045, 'chest', .06, 'fur')
    for i in range(5):
        z = 4.72 - .13 * i
        S.chain([(.03, .30 - .02 * i, z + .02), (.26 - .012 * i, .22 - .02 * i, z), (.35 - .02 * i, -.03, z + .06)], [.026, .034, .028], 'chest', .03, both=b)
    S.cone((0, -.02, 4.40), (0, -.10, 3.95), .19, .17, 'hips', .10)
    S.ball((0, -.10, 3.92), (.24, .20, .18), 'hips', k=.08)
    # abdomen of an insect, in rings
    for i in range(7):
        t = i / 6
        S.ball((0, -.22 - .52 * t, 3.76 - .98 * t), (.235 - .135 * t ** 1.4, .235 - .135 * t ** 1.4, .115), 'tail', (28, 0, 0), .035, 'plate' if i % 2 == 9 else 'hide')
    S.spike([(0, -.74, 2.80), (0, -.80, 2.58), (0, -.76, 2.36)], .05, 'tail', 'claw')
    # head: two huge lamps of eyes, feelers, a coiled tongue
    S.cone((0, .16, 5.04), (0, .40, 5.28), .14, .13, 'neck', .10, 'fur')
    S.ball((0, .46, 5.44), (.22, .25, .24), 'head', k=.08, paint='fur')
    S.ball((.215, .60, 5.50), (.165, .165, .20), 'head', (0, 0, -30), .012, 'dark', both=b)
    S.ball((.235, .635, 5.505), (.140, .145, .172), 'head', (0, 0, -30), .004, 'eye', both=b)
    S.cone((0, .60, 5.30), (0, .74, 5.18), .09, .055, 'head', .05)
    S.chain([(0, .74, 5.17), (0, .84, 5.02), (0, .80, 4.86), (0, .69, 4.86), (0, .68, 4.95)], [.034, .030, .024, .020, .014], 'head', .012, 'tongue')
    for s, k in ((1, 1.), ):
        S.chain([(.10, .52, 5.64), (.24, .70, 5.98), (.50, .80, 6.26), (.80, .74, 6.36)], [.032, .026, .022, .012], 'head', .012, 'fur', both=b)
        for i in range(8):
            t = (i + 1) / 9
            x, y, z = .10 + .70 * t, .52 + .55 * t - .33 * t * t, 5.64 + 1.25 * t - .53 * t * t
            l = .20 * (1 - (2 * t - 1) ** 2) + .07
            S.spike([(x, y, z), (x + l * .5, y + .02, z - l * .35), (x + l * .8, y + .02, z - l)], .020, 'head', 'fur', both=b, sides=3)
            S.spike([(x, y, z), (x - l * .25, y + .02, z + l * .5), (x - l * .1, y + .02, z + l)], .020, 'head', 'fur', both=b, sides=3)
    # arms: thin, folded forward, hooks for hands
    S.ball((.44, .22, 4.86), .115, 'arm', k=.05, both=b)
    S.cone((.46, .22, 4.80), (.70, .28, 4.10), .070, .050, 'arm', .05, both=b)
    S.ball((.70, .30, 4.05), .062, 'fore', k=.03, both=b)
    S.cone((.70, .32, 4.03), (.62, .96, 3.72), .056, .036, 'fore', .04, both=b)
    for x, z in ((-.05, .0), (.02, .03), (.08, -.01)):
        S.spike([(.62 + x * .4, .92, 3.73 + z), (.62 + x * 1.5, 1.16, 3.70 + z), (.62 + x * 1.8, 1.24, 3.46 + z)], .036, 'fore', 'claw', both=b, sides=4)
    # legs hang and trail
    S.cone((.20, -.04, 3.84), (.30, .28, 2.95), .095, .056, 'leg', .06, both=b)
    S.ball((.30, .30, 2.90), .066, 'shin', k=.03, both=b)
    S.cone((.30, .29, 2.88), (.30, -.22, 2.02), .056, .032, 'shin', .04, both=b)
    for x in (-.05, .06):
        S.spike([(.30 + x * .3, -.20, 2.06), (.30 + x, -.24, 1.86), (.30 + x * 1.3, -.12, 1.68)], .030, 'shin', 'claw', both=b, sides=4)
    # wings: flat plates over ribs. Upper pair high and wide, lower pair hanging, all frayed
    S.ball((1.28, -.30, 5.42), (1.12, .062, .62), 'wing', (0, -24, 6), .05, 'wing', both=b)
    S.ball((1.75, -.27, 5.38), (.70, .058, .62), 'wing', (0, 14, 6), .06, 'wing', both=b)
    S.ball((1.02, -.33, 4.00), (.62, .058, .92), 'wingLow', (0, -26, 6), .06, 'wing', both=b)
    for x, z, n in ((2.30, 6.12, 'wing'), (2.42, 5.22, 'wing'), (1.85, 4.86, 'wing'), (1.05, 4.98, 'wing'), (1.55, 3.42, 'wingLow'), (.96, 3.05, 'wingLow'), (1.32, 4.60, 'wingLow')):
        S.chain([(.22, -.20, 4.92 if n == 'wing' else 4.52), (x * .55 + .05, -.25, (z + 4.95) / 2 + (.12 if n == 'wing' else -.05)), (x, -.27, z)], [.052, .040, .020], n, .025, 'hide', both=b)
    for x, z, r, n in ((2.42, 5.60, .15, 'wing'), (2.18, 4.92, .13, 'wing'), (1.45, 4.84, .11, 'wing'), (1.56, 3.76, .13, 'wingLow'), (1.24, 3.18, .15, 'wingLow'), (.72, 3.26, .12, 'wingLow'), (-1.62, 5.05, .20, 'wing'), (-.98, 3.72, .16, 'wingLow'), (1.92, 5.72, .10, 'wing')):
        if x < 0:
            S.ball((x, -.28, z), (r, .3, r * 1.2), n + 'L', k=.015, paint='wing', cut=True)
        else:
            S.ball((x, -.28, z), (r, .3, r * 1.3), n, k=.015, paint='wing', both=b, cut=True)
    return S


def tint(P, N, C, R):
    """an eye on every wing, dark hems"""
    import numpy as np
    from sculpt import fbm, step
    x = np.abs(P[:, 0])
    on = step(.45, .65, x) * step(.0, -.12, P[:, 1])
    for cx, cz, r in ((1.62, 5.52, .34), (1.10, 3.86, .26)):
        d = np.hypot(x - cx, P[:, 2] - cz) / r + .10 * fbm(P * 5, 3)
        for a, c in ((1.0, (.020, .013, .010)), (.78, (.42, .17, .035)), (.52, (.010, .007, .006))):
            w = (on * step(a + .06, a - .06, d))[:, None]
            C = C * (1 - w) + np.array(c) * w
    e = on * step(2.0, 2.5, x + .2 * fbm(P * 3, 3)) * .7
    return C * (1 - e[:, None]), R
