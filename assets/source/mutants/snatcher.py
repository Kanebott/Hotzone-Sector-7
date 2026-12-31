"""Snatcher: small, quick and greedy. Wears a stolen gas mask, carries what it took in a sack on its back, and grins with too many teeth."""
import math
import random
from sculpt import Sculpt

COLOURS = dict(skin='7c7a55', skin2='4c4f37', vein='2f3a30', deep='2a2016', sore='5a2a18', flesh='5a1a18', flesh2='7d352b', fat='8f7a50', dark='0c0906',
               tooth='b7a368', tooth2='5c4720', claw='2a2118', claw2='7a6339', bone='a89878', bone2='5a4a38', cloth='5a4630', dirt='120d08', iron='4a4d4a', iron2='5c3017')
VIEWS = dict(front=((-4, 9.6, 2.9), (0, .25, 1.95), 62, 1.05), side=((10.4, 1.4, 2.8), (0, -.1, 1.95), 62, 1.05), back=((5, -8.6, 4.4), (0, -.2, 1.95), 62, 1.05),
             face=((-1.9, 5.3, 3.1), (0, .95, 2.75), 72, 1.))
TRIS = 5000
SOFT = .03


def make():
    S, b, R = Sculpt('Snatcher'), True, random.Random(12)
    B = S.bone
    B('hips', None, (0, -.18, 1.55))
    B('chest', 'hips', (0, .10, 2.05))
    B('neck', 'chest', (0, .52, 2.52))
    B('head', 'neck', (0, .72, 2.68))
    B('jaw', 'head', (0, .82, 2.46))
    B('sack', 'chest', (0, -.22, 2.30))
    B('arm', 'chest', (.50, .30, 2.46), True)
    B('fore', 'arm', (.82, .10, 1.60), True)
    B('hand', 'fore', (.88, .62, .92), True)
    B('leg', 'hips', (.26, -.16, 1.50), True)
    B('shin', 'leg', (.42, .30, .92), True)
    B('foot', 'shin', (.40, -.14, .26), True)
    # pot belly, bent back
    S.ball((0, -.16, 1.56), (.32, .27, .24), 'hips')
    S.ball((0, .10, 1.78), (.32, .30, .30), 'hips', k=.12)
    S.ball((0, .20, 2.18), (.40, .36, .38), 'chest', (-30, 0, 0), .14)
    S.ball((.30, .24, 2.44), (.24, .20, .15), 'chest', (0, 15, 0), .10, both=b)
    for i in range(6):
        S.ball((0, -.34 + .15 * i, 1.80 + .15 * i), (.05, .07, .055), 'hips' if i < 2 else 'chest', k=.05)
    # head: wide, long ears, pushed forward
    S.cone((0, .40, 2.42), (0, .70, 2.66), .17, .16, 'neck', .10)
    S.ball((0, .82, 2.84), (.36, .36, .29), 'head', (-6, 0, 0), .10)
    S.ball((0, .98, 2.70), (.30, .27, .20), 'head', k=.10)
    S.cone((.30, .74, 2.88), (.66, .52, 3.10), .10, .045, 'head', .05, both=b)
    S.cone((.60, .56, 3.07), (1.02, .30, 3.20), .055, .018, 'head', .05, both=b)
    S.chain([(.34, .80, 2.90), (.62, .60, 3.09), (.86, .44, 3.16)], [.055, .036, .012], 'head', .02, 'flesh', both=b, cut=True)
    # goggles of a gas mask pushed onto its eyes, a cracked glass
    S.ball((.155, 1.10, 2.93), (.165, .11, .165), 'head', (0, 0, -16), .02, 'iron', both=b)
    S.ball((.165, 1.185, 2.93), (.112, .07, .112), 'head', (0, 0, -16), .010, 'dark', both=b, cut=True)
    S.ball((.162, 1.125, 2.93), (.078, .055, .078), 'head', k=.004, paint='eye', both=b)
    S.chain([(.30, 1.00, 2.94), (.38, .78, 2.96), (.30, .50, 2.98), (0, .42, 3.0)], .038, 'head', .015, 'rope', both=b)
    S.ball((0, 1.20, 2.78), (.055, .08, .055), 'head', k=.05)
    S.ball((.03, 1.25, 2.755), (.018, .05, .022), 'head', k=.01, paint='dark', both=b, cut=True)
    # a grin from ear to ear
    S.chain([(0, 1.24, 2.56), (.17, 1.17, 2.57), (.30, .98, 2.66), (.35, .80, 2.76)], [.085, .080, .055, .030], 'head', .03, 'dark', both=b, cut=True)
    S.chain([(0, .98, 2.42), (.18, .92, 2.44), (.29, .76, 2.54)], [.085, .075, .06], 'jaw', .06, both=b)
    S.ball((0, .84, 2.42), (.21, .24, .08), 'jaw', k=.05)
    for s in (1, -1):
        for i in range(7):
            t = i / 6
            x, y, z = s * (.025 + .285 * t), 1.225 - .30 * t ** 2, 2.625 + .075 * t ** 2
            l = .10 + .05 * R.random()
            S.spike([(x, y, z + .02), (x, y + .02, z - l * .5), (x * .98, y, z - l)], .028, 'head', sides=4)
            x, y, z = s * (.045 + .26 * t), 1.045 - .22 * t ** 2, 2.475 + .09 * t ** 2
            S.spike([(x, y, z - .02), (x, y + .04, z + l * .5), (x, y + .03, z + l)], .028, 'jaw', sides=4)
    # long arms, hands far too big
    S.ball((.50, .28, 2.46), (.16, .17, .17), 'arm', k=.08, both=b)
    S.cone((.53, .27, 2.40), (.81, .11, 1.66), .105, .072, 'arm', .07, both=b)
    S.ball((.82, .08, 1.60), .085, 'fore', k=.05, both=b)
    S.cone((.82, .11, 1.56), (.88, .60, .98), .080, .060, 'fore', .06, both=b)
    for t in (.55, .72, .88):                                                             # stolen watches
        p = [.82 + .06 * t, .11 + .49 * t, 1.56 - .58 * t]
        S.ball(p, (.092, .092, .032), 'fore', (-40, 0, 0), .008, 'iron', both=b)
    S.ball((.88, .70, .86), (.13, .11, .15), 'hand', (30, 0, 0), .05, both=b)
    for i, (x, l) in enumerate(((-.12, .85), (-.04, 1.), (.045, .97), (.125, .82))):
        p, q, r = (.88 + x, .77, .76), (.88 + x * 1.7, .98 + .05 * l, .74 - .20 * l), (.88 + x * 1.9, .98 + .06 * l, .74 - .42 * l)
        S.chain([p, q, r], [.046, .042, .032], 'hand', .025, both=b)
        S.spike([(r[0], r[1], r[2] + .04), (r[0], r[1] + .06, r[2] - .06), (r[0], r[1] + .02, r[2] - .18)], .032, 'hand', 'claw', both=b, sides=4)
    S.chain([(.76, .72, .86), (.64, .86, .72), (.64, .92, .56)], [.048, .042, .030], 'hand', .03, both=b)
    # legs of a frog
    S.cone((.27, -.12, 1.50), (.42, .28, .98), .165, .105, 'leg', .10, both=b)
    S.ball((.42, .32, .92), .105, 'shin', k=.05, both=b)
    S.cone((.42, .27, .88), (.40, -.12, .30), .088, .056, 'shin', .06, both=b)
    S.cone((.40, -.14, .22), (.42, .24, .10), .075, .080, 'foot', .06, both=b)
    for x in (-.11, 0, .11):
        S.cone((.42 + x * .6, .22, .09), (.42 + x * 1.5, .50 - abs(x), .055), .046, .034, 'foot', .03, both=b)
        S.spike([(.42 + x * 1.5, .48 - abs(x), .06), (.42 + x * 1.6, .58 - abs(x), .07), (.42 + x * 1.6, .66 - abs(x), .01)], .028, 'foot', 'claw', both=b, sides=4)
    # the sack: patched, bulging with corners, tied with rope across the chest
    S.ball((0, -.68, 2.42), (.56, .46, .60), 'sack', (14, 0, 0), .10, 'cloth')
    S.ball((-.24, -.90, 2.22), (.32, .28, .30), 'sack', k=.10, paint='cloth')
    S.ball((.30, -.84, 2.70), (.28, .24, .28), 'sack', (0, 30, 20), .08, 'cloth')
    S.ball((.05, -.98, 2.55), (.20, .14, .22), 'sack', (0, 45, 0), .06, 'cloth')
    S.cone((0, -.52, 2.86), (.02, -.46, 3.02), .17, .08, 'sack', .08, 'cloth')
    for x, y in ((-.10, .02), (.02, .09), (.12, -.02), (.0, -.09)):
        S.cone((.02, -.46, 3.0), (.02 + x, -.46 + y, 3.17), .045, .040, 'sack', .02, 'cloth')
    S.ball((.02, -.46, 3.03), (.095, .095, .030), 'sack', k=.01, paint='rope')
    S.chain([(-.20, -.34, 2.92), (-.34, .16, 2.66), (-.12, .54, 2.34), (.26, .50, 1.98), (.38, .10, 1.80), (.30, -.30, 1.92)], .036, 'chest', .012, 'rope')
    # what sticks out: the neck of a bottle, a pipe, a medal
    S.cone((.26, -.62, 2.90), (.40, -.70, 3.34), .055, .045, 'sack', .01, 'iron')
    S.cone((-.28, -.58, 2.86), (-.44, -.62, 3.18), .035, .035, 'sack', .01, 'bone')
    # loincloth
    S.ball((0, -.16, 1.50), (.35, .30, .15), 'hips', k=.04, paint='cloth')
    for a in range(0, 360, 40):
        x, y = .30 * math.sin(math.radians(a)), -.14 + .25 * math.cos(math.radians(a))
        S.cone((x, y, 1.46), (x * 1.15, y * 1.1, 1.14 - .1 * R.random()), .075, .035, 'hips' if abs(x) < .12 else 'legR' if x > 0 else 'legL', .05, 'cloth')
    return S


def tint(P, N, C, R):
    import numpy as np
    from sculpt import fbm, step
    d = step(.9, .1, P[:, 2] + .4 * fbm(P * 2, 3)) * .6
    return C * (1 - d[:, None]) + np.array([.018, .013, .009]) * d[:, None], R
