"""Skin detail: moves the points of the dense mesh and gives every point a colour (linear) and a roughness."""
import numpy as np
from sculpt import cells, fbm, noise, step


def rgb(h):
    c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def mix(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[:, None]


def streaks(P, A, across, along):
    """noise that is long in the direction A"""
    q = P - A * (P * A).sum(1, keepdims=True)
    return noise(q * across + A * (P * A).sum(1, keepdims=True) * along)


def veins(P, size, thin=.08):
    w = P + .10 * np.stack([noise(P * 4 + 9), noise(P * 4 + 31), noise(P * 4 + 77)], 1)
    n = np.abs(noise(w * size))
    m = step(-.1, .35, noise(P * 1.3 + 50))
    return (1 - step(0, thin, n)) * m


# each: (P, A muscle direction, N, hollow 0..1, colours) -> height in studs, colour, roughness
def skin(P, A, N, c):
    f, big = streaks(P, A, 15, 1.4), fbm(P * 1.7 + 3, 3)
    v, fine = veins(P, 2.4, .05), fbm(P * 24, 3)
    w = noise(P * 2.1 + 5)                                   # wrinkles only here and there
    q = P + .12 * np.stack([noise(P * 3 + 2), noise(P * 3 + 44), noise(P * 3 + 71)], 1)
    fold = (1 - step(0, .10, np.abs(streaks(q, N, 5.5, 0)))) * step(-.1, .5, w)
    h = .009 * f + .005 * fine + .016 * v - .016 * fold + .004 * noise(P * 7)
    C = mix(np.tile(rgb(c['skin']), (len(P), 1)), rgb(c['skin2']), step(-.45, .5, big))
    C = mix(C, rgb(c['vein']), .75 * v + .35 * step(.1, .6, fbm(P * 1.2 + 63, 4)))
    C = mix(C, rgb(c['deep']), .7 * fold)
    sore = step(.36, .56, fbm(P * 1.9 + 40, 4))
    rim = sore * (1 - sore) * 4
    C = mix(mix(C, rgb(c['deep']), .6 * rim), rgb(c['sore']), .85 * sore)
    h = h - .022 * sore + .014 * sore * noise(P * 26)
    C = C * (1 + .28 * f + .16 * fine)[:, None]
    return h, C, .58 - .22 * sore - .10 * f


def flesh(P, A, N, c):
    f, g = streaks(P, A, 22, 1.4), streaks(P + 5, A, 46, 3)
    b = fbm(P * 2.2 + 8, 3)
    fat = step(.25, .5, fbm(P * 3.1 + 21, 3))
    h = .024 * f + .010 * g + .010 * fat
    C = mix(np.tile(rgb(c['flesh']), (len(P), 1)), rgb(c['flesh2']), .5 + .7 * f + .3 * b)
    C = mix(C, rgb(c['fat']), .55 * fat + .35 * step(.4, .8, g))
    return h, C, .34 + .12 * g


def dark(P, A, N, c):
    f = noise(P * 9)
    return .02 * f, np.tile(rgb(c['dark']), (len(P), 1)) * (1 + .4 * f)[:, None], .5 + 0 * f


def tooth(P, A, N, c):
    f = streaks(P, A, 24, 2)
    return .006 * f, mix(np.tile(rgb(c['tooth']), (len(P), 1)), rgb(c['tooth2']), .4 + .6 * f), .38 + .1 * f


def bone(P, A, N, c):
    f, g = streaks(P, A, 16, 2), fbm(P * 7, 3)
    crack = 1 - step(0, .06, np.abs(noise(P * 3.3 + 60)))
    h = .010 * f + .010 * g - .020 * crack
    C = mix(np.tile(rgb(c['bone']), (len(P), 1)), rgb(c['bone2']), .35 + .6 * g + .5 * crack)
    return h, C, .55 + .1 * g


def cloth(P, A, N, c):
    fold = noise(P * [3.5, 3.5, 1.3] + 11)
    weave = np.sin(P[:, 0] * 130) * np.sin(P[:, 2] * 130) * .5
    dirt = fbm(P * 2.4 + 90, 4)
    h = .060 * fold + .035 * noise(P * [8, 8, 3]) + .003 * weave
    C = mix(np.tile(rgb(c['cloth']), (len(P), 1)), rgb(c['dirt']), .5 + .9 * dirt) * (1 + .15 * weave + .45 * fold)[:, None]
    return h, C, .92 + 0 * fold


def plate(P, A, N, c):
    d1, d2 = cells(P * 2.6)
    e = step(.02, .16, d2 - d1)
    g, f = fbm(P * 8, 4), fbm(P * 1.6 + 4, 3)
    h = .055 * e + .022 * g
    C = mix(np.tile(rgb(c['plate']), (len(P), 1)), rgb(c['plate2']), .5 + f + .3 * g)
    C = mix(C, rgb(c['deep']), .8 * (1 - e))
    return h, C, .72 + .1 * g


def hide(P, A, N, c):
    d1, d2 = cells(P * 7)
    fold = np.abs(noise(P * [2.2, 5.5, 2.2] + 14))
    b, fine = fbm(P * 1.5 + 70, 4), fbm(P * 18, 3)
    w = 1 - step(0, .13, fold)
    h = .012 * step(.0, .3, d2 - d1) + .008 * fine - .040 * w
    C = mix(np.tile(rgb(c['hide']), (len(P), 1)), rgb(c['hide2']), .5 + b)
    C = mix(C, rgb(c['deep']), .7 * w) * (1 + .2 * fine)[:, None]
    scab = step(.32, .5, fbm(P * 2 + 33, 4))
    return h - .02 * scab, mix(C, rgb(c['sore']), .7 * scab), .7 - .25 * scab


def fur(P, A, N, c):
    f, g = streaks(P, A, 17, 2.2), streaks(P + 3, A, 42, 4)
    b = fbm(P * 2 + 12, 3)
    h = .045 * f + .022 * g
    C = mix(np.tile(rgb(c['fur']), (len(P), 1)), rgb(c['fur2']), .5 + .7 * f + .5 * b) * (1 + .3 * g)[:, None]
    return h, C, .85 + 0 * f


def tongue(P, A, N, c):
    f = noise(P * 30)
    return .010 * f, np.tile(rgb('5a2024'), (len(P), 1)) * (1 + .3 * f)[:, None], .22 + 0 * f


def eye(P, A, N, c):
    return 0 * P[:, 0], np.tile(rgb('ffb04a'), (len(P), 1)), .08 + 0 * P[:, 0]


def rope(P, A, N, c):
    f = np.sin((P[:, 0] + P[:, 1] + P[:, 2] * 1.3) * 60)
    return .012 * f, np.tile(rgb('6a5a42'), (len(P), 1)) * (1 + .35 * f)[:, None], .9 + 0 * f


def glaze(P, A, N, c):
    """porcelain: smooth and shiny, with a net of black cracks here and there"""
    w = P + .05 * np.stack([noise(P * 6 + 9), noise(P * 6 + 31), noise(P * 6 + 77)], 1)
    d1, d2 = cells(w * 3.4)
    here = step(-.15, .25, noise(P * 1.5 + 21))
    crack = (1 - step(.0, .045, d2 - d1)) * here
    fine = (1 - step(.0, .05, np.abs(noise(w * 9 + 3)))) * here * .35
    b = fbm(P * 1.6 + 5, 4)
    C = mix(np.tile(rgb(c['glaze']), (len(P), 1)), rgb(c['glaze2']), .35 + .8 * b)
    C = mix(C, rgb(c['deep']), np.maximum(crack, fine))
    return -.016 * crack + .002 * b, C, .22 + .5 * crack + .12 * np.clip(b, 0, 1)


def iron(P, A, N, c):
    """scrap metal: bare on the edges, rust that runs down, dents"""
    r = step(-.12, .35, fbm(P * [2.2, 2.2, 1.1] + 15, 4))
    g, dent = fbm(P * 14, 3), noise(P * 3.1 + 8)
    s = streaks(P + 2, np.tile([0, 0, 1.], (len(P), 1)), 16, 1.2)
    C = mix(np.tile(rgb(c['iron']), (len(P), 1)), rgb(c['iron2']), np.clip(r + .25 * s, 0, 1)) * (1 + .35 * g)[:, None]
    return .012 * r * g + .018 * dent, C, .42 + .4 * r


def stone(P, A, N, c):
    g, b = fbm(P * 11, 4), fbm(P * 1.8 + 6, 3)
    chip = step(.1, .3, noise(P * 5 + 40))
    C = mix(np.tile(rgb(c['stone']), (len(P), 1)), rgb(c['stone2']), .4 + b + .5 * g)
    return .022 * g - .035 * chip, C, .9 + 0 * g


def wing(P, A, N, c):
    """dusty scales in rows that run out from the shoulder"""
    q = np.stack([np.hypot(P[:, 0], P[:, 2] - 4.9), np.arctan2(P[:, 2] - 4.9, np.abs(P[:, 0])) * 3, P[:, 0] * 0], 1)
    rows, dust = np.sin(q[:, 0] * 26 + 2 * noise(P * 3)), fbm(P * 13, 3)
    vein = 1 - step(0, .10, np.abs(np.sin(q[:, 1] * 3.3 + .5 * noise(P * 2))))
    C = mix(np.tile(rgb(c['wing']), (len(P), 1)), rgb(c['wing2']), .35 + .6 * fbm(P * 1.5 + 3, 3) + .22 * rows)
    C = mix(C, rgb(c['wing2']), .8 * vein) * (1 + .25 * dust)[:, None]
    return .006 * rows + .016 * vein, C, .93 + 0 * dust


KINDS = dict(glaze=glaze, iron=iron, stone=stone, wing=wing, rope=rope, tongue=tongue, eye=eye, skin=skin, flesh=flesh, dark=dark, tooth=tooth, claw=tooth, bone=bone, cloth=cloth, plate=plate, hide=hide, fur=fur)


def detail(P, N, paint, A, colours, tint=None):
    h, C, R = np.zeros(len(P)), np.zeros((len(P), 3)), np.zeros(len(P))
    for k, w in paint.items():
        i = np.flatnonzero(w > .01)
        if len(i):
            c = dict(colours, tooth=colours['claw'], tooth2=colours['claw2']) if k == 'claw' else colours
            a, b, r = KINDS[k](P[i], A[i], N[i], c)
            h[i] += w[i] * a
            C[i] += w[i, None] * b
            R[i] += w[i] * r
    if tint:
        C, R = tint(P, N, C, R)
    return h, np.clip(C, 0, 1), np.clip(R, .12, 1)
