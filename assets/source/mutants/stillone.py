"""Still One: a porcelain figure in a rotten coat. No face but two dark hollows; the cracks show what is inside. Moves only while nobody looks."""
import math
import random
from sculpt import Sculpt

COLOURS = dict(skin='b9b2a4', skin2='8d877b', vein='4a4742', deep='14100e', sore='2a1412', flesh='2e0a0b', flesh2='561b17', fat='6b4a3c', dark='060404',
               tooth='b4ab98', tooth2='6c6252', claw='a39b8b', claw2='4d463c', bone='c9c2b4', bone2='6f685c', cloth='2a2622', dirt='0b0a09', glaze='c6bfb1', glaze2='948d80')
VIEWS = dict(front=((-4.4, 12, 3.6), (0, .1, 2.95), 60), side=((12, 2, 3.4), (0, .2, 2.95), 60), back=((5.5, -10.5, 5.2), (0, .1, 2.9), 60),
             face=((-1.6, 5.2, 5.5), (0, .3, 5.2), 74, 1.))
SOFT = .024


def make():
    S, b, R = Sculpt('StillOne'), True, random.Random(5)
    B = S.bone
    B('hips', None, (0, 0, 3.05))
    B('spine', 'hips', (0, 0, 3.4))
    B('chest', 'spine', (0, .02, 3.95))
    B('neck', 'chest', (0, .02, 4.75))
    B('head', 'neck', (0, .08, 5.0))
    B('arm', 'chest', (.66, 0, 4.52), True)
    B('fore', 'arm', (.84, -.05, 3.38), True)
    B('hand', 'fore', (.90, .10, 2.30), True)
    B('leg', 'hips', (.27, 0, 2.95), True)
    B('shin', 'leg', (.32, .05, 1.62), True)
    B('foot', 'shin', (.33, -.06, .28), True)
    G = 'glaze'
    # doll's body, every joint a ball in a socket
    S.ball((0, 0, 3.02), (.40, .27, .27), 'hips', k=.05, paint=G)
    S.ball((0, 0, 3.42), (.24, .19, .22), 'spine', k=.03, paint=G)
    S.ball((0, .04, 4.02), (.44, .29, .52), 'chest', (-4, 0, 0), .06, G)
    S.ball((0, .06, 4.42), (.55, .25, .26), 'chest', k=.10, paint=G)
    S.cone((0, .02, 4.60), (0, .06, 5.02), .115, .105, 'neck', .06, G)
    # head: an egg with a brow and the hint of a nose
    S.ball((0, .08, 5.32), (.30, .35, .43), 'head', (6, 0, 0), .05, G)
    S.ball((0, .22, 5.08), (.19, .20, .20), 'head', k=.10, paint=G)
    S.chain([(0, .42, 5.38), (0, .475, 5.22)], [.03, .045], 'head', .07, G)
    for x in (.125,):
        S.ball((x, .44, 5.33), (.085, .13, .062), 'head', (0, 0, -14), .03, 'dark', both=b, cut=True)
    S.chain([(.125, .40, 5.25), (.135, .40, 5.05), (.12, .36, 4.92)], [.016, .012, .006], 'head', .012, 'dark', both=b, cut=True)      # what ran out of them
    S.chain([(-.11, .43, 5.02), (0, .455, 5.005), (.11, .43, 5.035)], .013, 'head', .012, 'dark', cut=True)                          # a mouth like a scratch
    S.ball((-.20, .10, 5.62), (.20, .22, .17), 'head', (0, 25, 0), .02, 'flesh', cut=True)                                           # the skull is broken open
    S.ball((-.12, .06, 5.50), (.15, .19, .13), 'head', k=.02, paint='flesh')
    for i in range(8):                                                                    # shards still standing round the hole
        a = 6.283 * i / 8
        u, l = (math.cos(a), math.sin(a)), .05 + .07 * R.random()
        p = (-.15 + .15 * u[0], .08 + .20 * u[1], 5.53 - .10 * u[0] * -1)
        S.spike([p, (p[0] + .02 * u[0], p[1] + .02 * u[1], p[2] + .5 * l + .05), (p[0] - .02 * u[0], p[1] - .02 * u[1], p[2] + l + .07)], .060, 'head', 'bone', sides=4, flat=.4)
    # arms, a little too long, with long fingers
    S.ball((.66, 0, 4.52), .185, 'arm', k=.02, paint=G, both=b)
    S.cone((.70, 0, 4.36), (.82, -.04, 3.50), .125, .095, 'arm', .03, G, both=b)
    S.ball((.84, -.05, 3.38), .125, 'fore', k=.015, paint=G, both=b)
    S.cone((.85, -.03, 3.26), (.90, .09, 2.42), .100, .066, 'fore', .03, G, both=b)
    S.ball((.90, .10, 2.30), .085, 'hand', k=.015, paint=G, both=b)
    S.ball((.90, .13, 2.12), (.06, .12, .16), 'hand', k=.03, paint=G, both=b)
    for i, (y, l) in enumerate(((-.0, .82), (.08, 1.), (.16, .97), (.235, .84))):
        p, q, r = (.905, y + .02, 2.03), (.93, y + .05, 2.03 - .30 * l), (.90, y + .06, 2.03 - .56 * l)
        S.chain([p, q, r], [.048, .046, .042], 'hand', .008, G, both=b)
        S.ball(q, .054, 'hand', k=.008, paint=G, both=b)
        S.spike([(r[0], r[1], r[2] + .03), (r[0], r[1], r[2] - .10), (r[0] - .02, r[1] + .01, r[2] - .22)], .034, 'hand', 'claw', both=b, sides=4)
    S.chain([(.87, .22, 2.18), (.84, .33, 2.02), (.84, .37, 1.84)], [.048, .046, .042], 'hand', .010, G, both=b)
    S.spike([(.84, .365, 1.87), (.84, .38, 1.78), (.85, .37, 1.68)], .024, 'hand', 'claw', both=b, sides=4)
    # legs
    S.ball((.26, 0, 2.90), .19, 'leg', k=.02, paint=G, both=b)
    S.cone((.27, .02, 2.75), (.32, .05, 1.78), .165, .115, 'leg', .03, G, both=b)
    S.ball((.32, .06, 1.62), .135, 'shin', k=.015, paint=G, both=b)
    S.cone((.32, .03, 1.48), (.33, -.05, .42), .115, .070, 'shin', .03, G, both=b)
    S.ball((.33, -.06, .28), .09, 'foot', k=.015, paint=G, both=b)
    S.cone((.33, -.08, .11), (.35, .36, .075), .095, .070, 'foot', .06, G, both=b)
    # the coat: open in front, torn off at the knees
    S.ball((0, -.04, 4.10), (.53, .36, .62), 'chest', (-4, 0, 0), .05, 'cloth')
    S.ball((0, -.02, 4.46), (.66, .31, .24), 'chest', k=.10, paint='cloth')
    S.ball((0, -.06, 3.30), (.47, .36, .52), 'spine', k=.10, paint='cloth')
    S.ball((0, .19, 4.28), (.15, .17, .46), 'chest', (-6, 0, 0), .015, G)                 # the chest in the open collar
    for z in (3.86, 3.62, 3.38, 3.14):
        S.ball((.05, .33 if z > 3.5 else .315, z), (.035, .03, .035), 'spine', k=.006, paint='bone')
    S.chain([(.09, .34, 4.36), (.20, .22, 4.66), (.20, .0, 4.80), (.0, -.16, 4.86)], [.040, .060, .070, .07], 'chest', .05, 'cloth', both=b)
    S.cone((.68, -.01, 4.46), (.83, -.05, 3.42), .205, .165, 'arm', .05, 'cloth', both=b)
    S.cone((.84, -.04, 3.40), (.885, .05, 2.72), .160, .150, 'fore', .04, 'cloth', both=b)
    for i in range(13):                                                                   # skirts of the coat in strips
        a = math_pi(i, 13)
        x, y = .43 * a[0], -.05 + .34 * a[1]
        l = 1.05 + .75 * R.random()
        n = 'hips' if abs(x) < .16 else 'legR' if x > 0 else 'legL'
        S.cone((x, y, 3.12), (x * 1.32, y * 1.42 - .05, 3.05 - l), .115, .055, n, .07, 'cloth')
    return S


def math_pi(i, n):
    """points round the back and the sides, not in front"""
    a = math.radians(35 + 290 * i / (n - 1))
    return math.sin(a), math.cos(a)


def tint(P, N, C, R):
    import numpy as np
    from sculpt import fbm, step
    low = step(1.5, .1, P[:, 2] + .5 * fbm(P * 1.6, 3)) * .6
    hands = step(2.3, 1.6, P[:, 2]) * step(.7, .8, np.abs(P[:, 0])) * (.55 + .3 * fbm(P * 4, 3))
    C = C * (1 - low[:, None]) + np.array([.020, .016, .012]) * low[:, None]
    h = np.clip(hands, 0, .9)[:, None]
    return C * (1 - h) + np.array([.055, .007, .006]) * h, R
