from common import *


def TRIM(g):
    return np.clip(g.box(-44, -31, 0, 60) + g.box(491, 505) + g.box(538, 580) + g.box(120, 215, -80, -56), 0, 1)


def MR_Contour(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    h = fbm(np.stack([g.x, g.z * 1.15, g.y * .4], 1) * .0085 + 4, 4)
    c.lay(b, ramp(np.clip(h * .5 + .5, 0, 1), [(0, '#8fc4d8'), (.24, '#9fd0dc'), (.27, '#cfe0a8'), (.5, '#e9e2b8'), (.7, '#e6c692'), (.9, '#d9a878'), (1, '#f6efe4')]), 0., .5)
    k = h * 11
    f = np.abs(k - np.round(k))
    wide = np.mod(np.round(k), 5) == 0
    grad = .055
    c.lay(b * sm(-f, -grad * np.where(wide, 2.0, 1.1), -grad * .35), '#8a5a2c')
    c.pic(art('MR_Contour'), b * g.flat, metal=0., rough=.5)
    c.lay(b * TRIM(g), '#7a4a26', .1, .5)
    c.lay(g.on('steel'), '#b03a22', .6, .35)
    return c.finish(wear=.25, metal=('#9a9a92', 1., .32), light=.08, grime=.3, scratch=.3)


def MR_Autumn(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, '#7c1420', .1, .4)
    c.pic(art('MR_Autumn'), b, metal=.1, rough=.32, height=.4)
    c.lay(b * np.clip(TRIM(g) + g.box(570, 860), 0, 1), '#4a1a12', .6, .3)
    c.lay(g.on('steel'), '#e8a83a', 1., .22)
    return c.finish(wear=.18, metal=('#c99a5a', 1., .28), light=.07, grime=.25, scratch=.2)


def MR_Clockwork(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#2a190e'), hx('#4a2c16'), sm(g.big, -.4, .5)), .7, .4)
    a = art('MR_Clockwork')
    c.pic(a, b * g.flat, metal=.95, rough=.24, height=.9)
    face = g.flat * sm(-np.hypot(g.x - 88, g.z - 40), -25.6, -24.9) * b
    c.lay(face, metal=.0, rough=.12)
    c.lay(b * np.clip(TRIM(g) + g.box(570, 860), 0, 1), '#c08a34', 1., .25)
    c.lay(g.on('steel'), '#e0b050', 1., .2)
    return c.finish(wear=.1, metal=('#f0c878', 1., .2), light=.08, grime=.5, shade=.6, scratch=.2)


def MR_Constellation(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, ramp(np.clip(g.big * .5 + g.mid * .2 + .5, 0, 1), [(0, '#060a22'), (.5, '#0d1b4a'), (.8, '#1d3a80'), (1, '#34529c')]), .35, .2)
    c.pic(art('MR_Constellation'), b * g.flat, metal=.2, rough=.25)
    c.pic(art('MR_ConstellationGlow'), b * g.flat, metal=0., rough=.2, glow=1.)
    c.lay(b * np.clip(TRIM(g) + g.box(570, 860), 0, 1), '#d8b060', 1., .2)
    c.lay(g.on('steel'), '#e8c878', 1., .18)
    return c.finish(wear=.05, metal=('#c8ccd8', 1., .25), light=.04, grime=.12, scratch=.06)


def MR_Stag(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    q = np.hypot(g.x - 104, g.z - 46)
    guil = np.sin(np.arctan2(g.z - 46, g.x - 104) * 36 + np.sin(q * .22) * 2.4) * .5 + .5
    c.lay(b, mix(hx('#0a5a3c'), hx('#04301f'), guil * .6 + sm(g.big, -.4, .6) * .4), .55, .13, guil * .06)
    a = art('MR_Stag')
    c.pic(a, b * g.flat, metal=.15, rough=.22, height=.6)
    gold = a[:, 3] * sm(a[:, 0] - a[:, 2], .22, .42) * sm(a[:, 1], .28, .5) * (1 - g.box(80, 128, 8, 48))
    c.lay(gold * b * g.flat, metal=1., rough=.18)
    c.lay(b * np.clip(TRIM(g) + g.box(246, 292, 0, 90) * 0 + g.box(570, 860), 0, 1), '#dca13a', 1., .18)
    c.lay(g.on('steel'), '#f0c050', 1., .16)
    return c.finish(wear=.04, metal=('#e0b050', 1., .22), light=.05, grime=.18, shade=.5, scratch=.05)
