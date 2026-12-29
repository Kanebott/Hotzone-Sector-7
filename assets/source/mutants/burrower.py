"""Burrower: a mole the size of a car. No face, only a round mouth with rings of teeth and feelers; plates on its back, shovels for hands."""
import math
import random
from sculpt import Sculpt

COLOURS = dict(skin='7a5c52', skin2='4a3a36', vein='33262c', deep='140e0b', sore='431614', flesh='451212', flesh2='76302a', fat='8c6856', dark='120404',
               tooth='a59a80', tooth2='54432e', claw='4a3d30', claw2='a08a66', bone='9a8a6c', bone2='4a3a28', hide='4a3d34', hide2='28211c', plate='5c5144', plate2='2e2822')
VIEWS = dict(front=((-6.5, 11, 4.4), (0, .5, 1.75), 52, .85), side=((14.5, 1.0, 4.0), (0, .2, 1.7), 54, .7), back=((7, -11, 6.4), (0, 0, 1.6), 52, .85),
             face=((-1.6, 8.0, 3.0), (0, 2.6, 1.75), 58, 1.))

CAGE = .13


def make():
    S, b, R = Sculpt('Burrower'), True, random.Random(5)
    B = S.bone
    B('body', None, (0, -.9, 1.75))
    B('chest', 'body', (0, .35, 1.85))
    B('head', 'chest', (0, 1.65, 1.80))
    B('jaw', 'head', (0, 1.95, 1.45))
    B('arm', 'chest', (1.15, .85, 1.75), True)
    B('fore', 'arm', (2.00, .95, 1.45), True)
    B('claw', 'fore', (2.20, 1.85, .85), True)
    B('leg', 'body', (.85, -1.55, 1.30), True)
    B('foot', 'leg', (1.20, -1.35, .45), True)
    B('tail', 'body', (0, -2.35, 1.35))

    S.ball((0, -.75, 1.70), (1.32, 1.65, 1.18), 'body', k=.3, paint='hide')
    S.ball((0, .55, 1.85), (1.36, 1.30, 1.22), 'chest', k=.3, paint='hide')
    S.ball((0, -.2, 1.00), (1.05, 1.90, .62), 'body', k=.25)
    S.cone((0, 1.0, 1.85), (0, 1.95, 1.80), 1.02, .74, 'head', .25, 'hide')
    for i, y in enumerate((1.42, 1.62)):                                                  # folds of the neck
        S.chain([(-.92 + .1 * i, y, 1.4), (-.70 + .08 * i, y, 2.28), (0, y, 2.66 - .1 * i), (.70 - .08 * i, y, 2.28), (.92 - .1 * i, y, 1.4)], .12, 'head', .08, 'hide')
    # plates lie over each other like tiles
    for i in range(7):
        t = i / 6
        y = 1.18 - .56 * i
        w = 1.16 + .28 * math.sin(math.pi * min(1, t * .9 + .1)) - .28 * t ** 2
        top = 2.92 + .22 * math.sin(math.pi * (t * .8 + .1)) - .55 * t ** 2
        n = 'chest' if y > -.3 else 'body'
        pts = [(w * 1.10 * math.sin(a), y - .10 * math.cos(a), 1.62 + (top - 1.62) * math.cos(a)) for a in [math.radians(v) for v in (-84, -56, -28, 0, 28, 56, 84)]]
        for j in range(6):
            m = [(p + q) / 2 for p, q in zip(pts[j], pts[j + 1])]
            a = math.degrees(math.atan2(pts[j + 1][2] - pts[j][2], pts[j + 1][0] - pts[j][0]))
            l = math.dist(pts[j], pts[j + 1])
            S.ball(m, (l * .60, .40, .12), n, (13, -a, 0), .05, 'plate')
        for x in (-.62, -.22, .22, .62):
            a = x * 1.05
            p = (w * 1.10 * math.sin(a), y - .34, 1.62 + (top - 1.62) * math.cos(a))
            l = (.42 + .22 * R.random()) * (1 - .35 * abs(x)) * (.7 + .5 * math.sin(math.pi * t))
            S.spike([(p[0], p[1] + .12, p[2] - .04), (p[0] * 1.12, p[1] - .08, p[2] + l * .6), (p[0] * 1.22, p[1] - .34, p[2] + l)], .115, n, 'bone', sides=5)
    S.ball((0, 1.70, 2.42), (.66, .42, .16), 'head', (-24, 0, 0), .06, 'plate')
    S.ball((.55, 1.70, 2.20), (.38, .36, .13), 'head', (-20, 42, 0), .06, 'plate', both=b)

    # the mouth: a round hole
    c = (0, 2.32, 1.76)
    for i in range(18):
        a, d = 2 * math.pi * i / 18, 2 * math.pi * (i + 1) / 18
        S.cone((.63 * math.cos(a), 2.42, c[2] + .63 * math.sin(a)), (.63 * math.cos(d), 2.42, c[2] + .63 * math.sin(d)), .17, .17, 'jaw' if math.sin((a + d) / 2) < -.35 else 'head', .08, 'flesh')
    S.ball((0, 2.45, c[2]), (.52, .95, .52), 'head', k=.08, paint='flesh', cut=True)
    S.ball((0, 1.95, c[2]), (.38, .80, .38), 'head', k=.05, paint='dark', cut=True)
    for ring, (n, r, y, l, w) in enumerate(((15, .60, 2.50, .42, .070), (13, .50, 2.24, .34, .058), (11, .41, 1.96, .26, .048))):
        for i in range(n):
            a = 2 * math.pi * (i + .5 * ring) / n
            u, v = math.cos(a), math.sin(a)
            k = l * (.8 + .4 * R.random())
            S.spike([(r * 1.08 * u, y - .04, c[2] + r * 1.08 * v), ((r - .4 * k) * u, y + .16, c[2] + (r - .4 * k) * v), ((r - k) * u, y + .10, c[2] + (r - k) * v)], w, 'jaw' if v < -.35 else 'head', sides=4)
    for i in range(14):                                                                   # feelers
        a = 2 * math.pi * (i + .5) / 14
        u, v = math.cos(a), math.sin(a)
        l = .55 + .30 * R.random()
        q = 'jaw' if v < -.35 else 'head'
        w = R.uniform(-.12, .12)
        S.chain([(.72 * u, 2.38, c[2] + .72 * v), (.92 * u, 2.38 + .40 * l, c[2] + .92 * v), ((.98 + w) * u, 2.38 + .85 * l, c[2] + (.98 + w) * v - .05), ((.88 + 2 * w) * u, 2.42 + 1.25 * l, c[2] + (.88 + 2 * w) * v - .10)],
                [.115, .085, .062, .030], q, .06, 'flesh' if i % 2 else 'skin')

    # arms: all shoulder
    S.ball((1.18, .80, 1.78), (.52, .62, .60), 'arm', (0, 0, 0), .18, 'hide', both=b)
    S.cone((1.20, .85, 1.75), (1.95, .92, 1.48), .50, .36, 'arm', .15, 'hide', both=b)
    S.cone((1.35, 1.15, 1.75), (1.95, 1.15, 1.45), .24, .18, 'arm', .10, 'flesh', both=b)
    S.cone((2.00, .92, 1.45), (2.20, 1.80, .92), .37, .27, 'fore', .12, 'hide', both=b)
    S.ball((2.22, .72, 1.60), (.18, .24, .22), 'fore', k=.08, paint='plate', both=b)
    S.ball((2.30, 1.30, 1.42), (.22, .46, .12), 'fore', (-30, 25, 8), .06, 'plate', both=b)
    S.ball((2.22, 1.98, .80), (.42, .34, .24), 'claw', (-14, 0, 0), .10, 'hide', both=b)
    for i, (x, l) in enumerate(((-.34, .85), (-.12, 1.10), (.12, 1.10), (.34, .88))):
        S.cone((2.22 + x * .8, 2.05, .82), (2.22 + x * 1.05, 2.34, .74), .13, .125, 'claw', .04, 'hide', both=b)
        S.spike([(2.22 + x * 1.0, 2.22, .78), (2.22 + x * 1.25, 2.24 + .62 * l, .74), (2.22 + x * 1.35, 2.22 + l, .10)], .150, 'claw', 'claw', both=b, sides=6, flat=.55)
    # hind legs, short
    S.ball((.92, -1.50, 1.25), (.42, .55, .52), 'leg', k=.15, paint='hide', both=b)
    S.cone((1.00, -1.50, 1.10), (1.22, -1.32, .45), .32, .19, 'leg', .10, 'hide', both=b)
    S.ball((1.24, -1.18, .24), (.25, .36, .17), 'foot', k=.08, paint='hide', both=b)
    for x in (-.16, 0, .16):
        S.spike([(1.24 + x, -.94, .24), (1.24 + x * 1.2, -.68, .28), (1.24 + x * 1.3, -.50, .02)], .075, 'foot', 'claw', both=b, sides=5, flat=.7)
    S.chain([(0, -2.2, 1.45), (0, -2.7, 1.05), (0, -3.15, .70), (.08, -3.5, .55)], [.50, .32, .19, .07], 'tail', .15, 'skin')
    return S


def tint(P, N, C, R):
    import numpy as np
    from sculpt import fbm, step
    n = fbm(P * 1.4, 4)
    d = np.maximum(step(1.5, .1, P[:, 2] + .7 * n), .6 * step(.55, .95, N[:, 2] + .35 * n)) * .75                # soil sticks to it
    d = d * (1 - step(.95, .6, np.linalg.norm((P - [0, 2.4, 1.76]) * [1, .5, 1], axis=1)))
    return C * (1 - d[:, None]) + np.array([.040, .027, .017]) * d[:, None], R + .25 * d
