"""Blind One: a starved man whose eyes have grown shut. Hears with huge torn ears, bites with a mouth that has split up to them."""
from sculpt import Sculpt

COLOURS = dict(skin='8f8274', skin2='565752', vein='33343f', deep='3a2a28', sore='47191a', flesh='471214', flesh2='74332d', fat='8f6f5c', dark='1c0707',
               tooth='a89b80', tooth2='5c4a34', claw='3d3128', claw2='8a7350', bone='a89878', bone2='5a4a38', cloth='303c46', dirt='0e0c0a')
VIEWS = dict(front=((-4.2, 11, 3.4), (0, .3, 2.75), 62), side=((11.5, 1.2, 3.2), (0, .5, 2.7), 60), back=((5.5, -9.5, 5.2), (0, .1, 2.7), 60),
             face=((-1.9, 5.6, 4.6), (0, 1.35, 4.15), 70, 1.))


def make():
    S = Sculpt('BlindOne')
    B = S.bone
    B('hips', None, (0, -.25, 2.75))
    B('spine', 'hips', (0, -.15, 3.15))
    B('chest', 'spine', (0, .1, 3.7))
    B('neck', 'chest', (0, .72, 4.28))
    B('head', 'neck', (0, 1.12, 4.42))
    B('jaw', 'head', (0, 1.28, 4.18))
    B('arm', 'chest', (.86, .42, 4.12), True)
    B('fore', 'arm', (1.28, .30, 2.75), True)
    B('hand', 'fore', (1.36, .82, 1.38), True)
    B('leg', 'hips', (.38, -.2, 2.65), True)
    B('shin', 'leg', (.50, .30, 1.42), True)
    B('foot', 'shin', (.48, -.18, .30), True)
    b = True

    # pelvis and the hollow belly
    S.ball((0, -.25, 2.72), (.44, .30, .30), 'hips')
    S.ball((.30, -.22, 2.88), (.10, .28, .20), 'hips', (0, 20, -15), .08, both=b)       # hip bones push through
    S.cone((0, -.22, 2.85), (0, -.05, 3.45), .27, .30, 'spine', .15)
    S.ball((0, .10, 3.22), (.26, .16, .34), 'spine', (-20, 0, 0), .12, cut=True)
    # rib cage
    S.ball((0, .14, 3.80), (.60, .52, .62), 'chest', (-28, 0, 0), .15)
    S.ball((0, .42, 4.05), (.46, .36, .34), 'chest', (-28, 0, 0), .15)
    for i in range(6):
        t = i / 5
        z, y, w = 4.06 - .72 * t, .10 - .22 * t, .56 + .05 * (1 - (2 * t - 1) ** 2) - .10 * t
        S.chain([(.08, y - .50, z + .16), (w * .8, y - .30, z + .10), (w + .05, y + .06, z - .02), (w * .82, y + .44, z - .14), (w * .30, y + .66 - .06 * t, z - .16 + .05 * t)], [.045, .058, .062, .058, .04], 'chest' if i < 4 else 'spine', .045, both=b)
    S.chain([(0, .82, 4.10), (0, .74, 3.72)], [.07, .05], 'chest', .08)                  # breast bone
    S.chain([(.06, .84, 4.22), (.45, .74, 4.36), (.84, .44, 4.30)], [.05, .055, .07], 'chest', .05, both=b)
    # spine: one knob after another
    for i in range(11):
        t = i / 10
        y, z = -.56 + .28 * t ** 1.5 + .62 * t ** 5, 2.72 + 1.78 * t ** .92
        S.ball((0, y - .02, z), (.075, .115 + .03 * t, .07), 'hips' if t < .2 else 'spine' if t < .45 else 'chest', (30, 0, 0), .06)
    S.ball((.34, -.24, 4.02), (.26, .10, .40), 'chest', (-14, 12, 12), .08, both=b)      # shoulder blades stand off
    S.ball((.42, .22, 4.34), (.34, .22, .13), 'chest', (0, 18, 0), .12, both=b)
    # neck: cords
    S.cone((0, .40, 4.22), (0, 1.02, 4.50), .22, .18, 'neck', .14)
    S.cone((.10, .80, 4.24), (.17, 1.10, 4.42), .05, .05, 'neck', .05, both=b)
    S.cone((.30, .36, 4.36), (.14, .98, 4.62), .08, .07, 'neck', .08, both=b)
    # head: long skull, skin over the eyes, no nose
    S.ball((0, 1.22, 4.64), (.36, .46, .37), 'head', (12, 0, 0), .12)
    S.ball((0, .92, 4.74), (.30, .30, .28), 'head', (0, 0, 0), .15)
    S.cone((0, 1.45, 4.50), (0, 1.76, 4.40), .24, .115, 'head', .12)
    S.chain([(.05, 1.64, 4.70), (.22, 1.55, 4.71), (.35, 1.32, 4.62)], [.06, .075, .05], 'head', .05, both=b)    # brow
    S.chain([(.17, 1.68, 4.40), (.31, 1.46, 4.40), (.37, 1.16, 4.44)], [.045, .06, .045], 'head', .05, both=b)   # cheek bone
    S.ball((.185, 1.70, 4.555), (.115, .10, .085), 'head', (0, 0, -25), .05, both=b, cut=True)                  # the sockets are only dents
    S.ball((.19, 1.585, 4.55), (.10, .07, .075), 'head', (0, 0, -25), .04, both=b)                              # with something under the skin
    S.chain([(.10, 1.695, 4.57), (.185, 1.67, 4.545), (.28, 1.58, 4.55)], .014, 'head', .02, 'flesh', both=b)      # the seam
    S.ball((.042, 1.86, 4.475), (.036, .10, .062), 'head', (10, 16, 0), .015, 'dark', both=b, cut=True)
    # mouth: open, split to the ears
    S.ball((0, 1.62, 4.18), (.215, .42, .17), 'head', (20, 0, 0), .05, 'dark', cut=True)
    S.chain([(.17, 1.62, 4.23), (.31, 1.36, 4.27), (.36, 1.10, 4.36)], [.075, .055, .03], 'head', .04, 'flesh', both=b, cut=True)
    S.chain([(.02, 1.84, 4.265), (.15, 1.74, 4.265), (.26, 1.48, 4.29)], .035, 'head', .03, 'flesh', both=b)       # gums
    S.chain([(.33, 1.12, 4.42), (.27, 1.20, 4.02)], .035, 'jaw', .04, 'flesh', both=b)                             # cheek strings
    S.chain([(.30, 1.33, 4.36), (.24, 1.33, 3.90)], .020, 'jaw', .03, 'flesh', both=b)
    # jaw
    S.chain([(.27, 1.12, 4.14), (.235, 1.34, 3.86), (.12, 1.56, 3.66), (.02, 1.62, 3.63)], [.085, .066, .058, .062], 'jaw', .05, both=b)
    S.ball((0, 1.36, 3.80), (.17, .30, .06), 'jaw', (-32, 0, 0), .06, 'flesh')
    S.chain([(0, 1.22, 3.98), (0, 1.48, 3.92), (.02, 1.74, 3.80), (.05, 1.86, 3.60)], [.09, .085, .065, .025], 'jaw', .04, 'flesh')
    # ears, thin and torn
    S.ball((.45, .86, 4.66), (.066, .17, .37), 'head', (-62, 26, -26), .05, both=b)
    S.ball((.515, .90, 4.69), (.056, .105, .28), 'head', (-62, 26, -26), .03, 'dark', both=b, cut=True)
    for t in (-.10, .02, .13):
        S.chain([(.38, 1.04, 4.58 + t * .3), (.46, .86, 4.68 + t * .8), (.54, .62, 4.80 + t)], [.024, .018, .010], 'head', .02, 'skin', both=b)
    S.ball((.60, .56, 4.90), (.07, .10, .06), 'head', (0, 30, 0), .02, 'flesh', cut=True)
    S.ball((-.55, .66, 4.76), (.12, .07, .09), 'head', (0, 30, 0), .02, 'flesh', cut=True)
    S.ball((-.58, .54, 4.86), (.10, .14, .12), 'head', (0, 30, 0), .02, 'flesh', cut=True)

    # arms: far too long
    S.ball((.86, .38, 4.14), (.21, .23, .25), 'arm', k=.12, both=b)
    S.cone((.88, .38, 4.05), (1.26, .29, 2.80), .125, .095, 'arm', .10, both=b)
    S.cone((.98, .46, 3.78), (1.20, .40, 3.12), .085, .075, 'arm', .07, both=b)
    S.cone((1.00, .24, 3.80), (1.24, .16, 3.05), .075, .065, 'arm', .07, both=b)
    S.ball((1.29, .24, 2.74), (.115, .14, .13), 'fore', k=.07, both=b)
    S.cone((1.28, .32, 2.62), (1.36, .80, 1.42), .105, .062, 'fore', .08, both=b)
    S.cone((1.38, .34, 2.52), (1.42, .66, 1.80), .072, .04, 'fore', .06, both=b)
    S.cone((1.20, .36, 2.50), (1.29, .68, 1.78), .064, .04, 'fore', .06, both=b)
    # hands
    S.ball((1.37, .90, 1.24), (.135, .10, .20), 'hand', (18, 0, 0), .06, both=b)
    for i, (x, y, l) in enumerate(((-.12, .02, .84), (-.04, .07, 1.), (.05, .06, .95), (.13, 0, .8))):
        p = (1.37 + x, .94 + y, 1.12)
        q = (1.37 + x * 1.7, 1.10 + y, 1.12 - .40 * l)
        r = (1.37 + x * 1.9, 1.10 + y * 1.5, 1.12 - .74 * l)
        S.chain([p, q, r], [.046, .044, .034], 'hand', .03, both=b)
        S.ball(q, .056, 'hand', k=.03, both=b)
        S.spike([(r[0], r[1] - .01, r[2] + .05), (r[0], r[1] + .06, r[2] - .12), (r[0], r[1] - .05, r[2] - .30)], .038, 'hand', 'claw', both=b)
    S.chain([(1.25, .92, 1.26), (1.12, 1.06, 1.06), (1.10, 1.13, .88)], [.05, .042, .032], 'hand', .03, both=b)
    S.spike([(1.10, 1.12, .92), (1.09, 1.18, .80), (1.10, 1.13, .66)], .034, 'hand', 'claw', both=b)

    # legs in torn trousers
    S.cone((.36, -.2, 2.60), (.49, .27, 1.50), .185, .125, 'leg', .12, both=b)
    S.cone((.40, .0, 2.35), (.50, .33, 1.65), .10, .08, 'leg', .08, both=b)
    S.ball((.50, .34, 1.42), (.12, .13, .14), 'shin', k=.06, both=b)
    S.cone((.50, .28, 1.36), (.48, -.16, .34), .10, .062, 'shin', .08, both=b)
    S.cone((.50, .12, 1.18), (.48, -.10, .72), .095, .05, 'shin', .08, both=b)
    S.ball((0, -.24, 2.68), (.53, .40, .29), 'hips', k=.06, paint='cloth')
    S.cone((.35, -.2, 2.60), (.48, .22, 1.62), .27, .235, 'leg', .06, 'cloth', both=b)
    for x, y, z in ((.62, .42, 1.55), (.34, .06, 1.50), (.56, .02, 1.42), (-.50, .42, 1.62), (-.66, .16, 1.75), (-.36, .02, 1.48)):
        S.ball((x, y, z), (.13, .12, .24), 'legR' if x > 0 else 'legL', (10, 0, 0), .03, 'cloth', cut=True)
    S.chain([(.50, -.02, 2.88), (.30, .14, 2.86), (0, .18, 2.84)], .035, 'hips', .02, 'rope', both=b)
    S.chain([(.50, -.02, 2.88), (.40, -.48, 2.90), (0, -.64, 2.92)], .035, 'hips', .02, 'rope', both=b)
    S.chain([(.06, .20, 2.84), (.10, .27, 2.62), (.07, .25, 2.36)], [.035, .028, .024], 'hips', .02, 'rope')
    S.ball((.04, .19, 2.84), .06, 'hips', k=.02, paint='rope')
    for x, y in ((.24, .02), (.40, .44), (.62, .36), (.70, .10), (.52, -.06), (.32, -.04)):                             # rags hang from the hem
        S.ball((x, y, 1.56), (.075, .05, .22), 'leg', (8, 0, 0), .05, 'cloth', both=b)
    # feet
    S.cone((.48, -.18, .28), (.50, .22, .13), .085, .085, 'foot', .06, both=b)
    S.ball((.48, -.26, .13), (.085, .11, .10), 'foot', k=.06, both=b)
    for x, l in ((-.10, .30), (-.04, .30), (.02, .27), (.08, .23), (.13, .18)):
        S.cone((.50 + x * .7, .22, .11), (.50 + x * 1.25, .24 + l, .055), .05, .036, 'foot', .03, both=b)
        S.spike([(.50 + x * 1.25, .22 + l, .06), (.50 + x * 1.3, .32 + l, .07), (.50 + x * 1.3, .38 + l, .01)], .026, 'foot', 'claw', both=b, sides=4)

    # teeth: needles, no two alike
    import random
    R = random.Random(4)
    for side in (1, -1):
        for i in range(8):
            t = i / 7
            x, y = side * (.03 + .235 * t ** .8), 1.845 - .40 * t ** 1.6
            l = (.17 + .10 * R.random()) * (1 - .45 * t) * (1.35 if i == 2 else 1)
            S.spike([(x, y, 4.27 + .02 * t), (x * 1.05, y + .035, 4.27 - l * .5), (x * 1.0, y - .01, 4.27 - l)], .024 + .008 * R.random(), 'head', sides=4)
            x, y = side * (.035 + .20 * t ** .8), 1.64 - .32 * t ** 1.6
            l = (.13 + .10 * R.random()) * (1 - .4 * t) * (1.4 if i == 1 else 1)
            S.spike([(x, y, 3.68 + .22 * t), (x * 1.08, y + .07, 3.70 + .22 * t + l * .5), (x * 1.05, y + .09, 3.70 + .22 * t + l)], .024 + .008 * R.random(), 'jaw', sides=4)
    return S


def tint(P, N, C, R):
    import numpy as np
    from sculpt import fbm, step
    dirt = step(1.7, .2, P[:, 2] + .5 * fbm(P * 1.5, 3)) * .65                          # hands and feet black with dirt
    blood = step(.45, .05, np.linalg.norm((P - [0, 1.70, 3.80]) * [1, 1, .55], axis=1) + .12 * fbm(P * 5, 3)) * .8
    eye = np.minimum(np.linalg.norm((P - [.19, 1.66, 4.56]) * [1, .8, 1.2], axis=1), np.linalg.norm((P - [-.19, 1.66, 4.56]) * [1, .8, 1.2], axis=1))
    C = C * (1 - .85 * step(.25, .06, eye + .05 * fbm(P * 6, 3)))[:, None]
    C = C * (1 - dirt[:, None]) + np.array([.018, .013, .010]) * dirt[:, None]
    C = C * (1 - blood[:, None] * .75) + np.array([.050, .006, .005]) * blood[:, None] * .75
    return C, R - .25 * blood
