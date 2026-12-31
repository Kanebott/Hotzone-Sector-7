from common import *


def TRIM(g):
    return np.clip(g.box(408, 420, 30, 95) + g.box(846, 852) + g.box(944, 960) + g.box(110, 236, -115, -95), 0, 1)


def BARREL(g):
    return g.box(420, 850, 30, 95)


def HS_Splinter(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.pic(art('HS_Splinter'), b, metal=.05, rough=.6)
    c.lay(g.on('steel'), '#23291f', .7, .4)
    return c.finish(wear=.45, metal=('#8b9096', 1., .35), light=.12, grime=.45, scratch=.5)


def HS_NoseArt(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    brushed = perlin(g.P * (.04, 1.1, 1.1))
    c.lay(b, mix(hx('#c4cacf'), hx('#98a1a9'), sm(brushed * .5 + g.big * .5, -.5, .5)), 1., .27 + .06 * g.mid)
    # panel seams and rivets
    u, v = g.x / 57., (g.v - 35) / 25.
    du, dv = np.abs(u - np.round(u)) * 57, np.abs(v - np.round(v)) * 25
    seam = sm(-np.minimum(du, dv), -.7, -.25) * g.flat * b * (1 - BARREL(g))
    c.lay(seam, '#3a4046', .7, .5, -.5)
    r = np.minimum(np.hypot(du - 2.6, (g.v / 6 - np.round(g.v / 6)) * 6), np.hypot(dv - 2.6, (g.x / 6 - np.round(g.x / 6)) * 6))
    c.lay(sm(-r, -1.05, -.7) * g.flat * b * (1 - BARREL(g)), '#a9b1b8', 1., .3, .5)
    c.lay(b * sm(g.S[:, 2], .5, .8), '#3f4a2c', .1, .6)
    c.lay(b * np.clip(g.box(-50, 30, -100, 4), 0, 1), '#4a2c18', 0., .6)
    a = art('HS_NoseArt')
    c.pic(a, b * np.maximum(g.flat, BARREL(g) + g.box(828, 970)), metal=.05, rough=.35, height=.08)
    c.lay(g.on('steel'), '#8d959c', 1., .3)
    return c.finish(wear=.35, metal=('#c9d0d6', 1., .25), light=.08, grime=.45, scratch=.45)


def HS_Terracotta(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#dd7a3e'), hx('#b9552a'), sm(g.big + g.mid * .5, -.5, .6)), 0., .38)
    black = np.clip(g.box(-52, 34, -100, 4) + g.box(846, 960), 0, 1)
    c.pic(art('HS_Terracotta'), b * np.maximum(g.flat, BARREL(g)), metal=0., rough=.2)
    c.lay(b * np.clip(TRIM(g), 0, 1), '#17100e', 0., .18)
    d, e, n = cracks(g, .05, .3, 2.)
    c.lay(b * sm(-e, -.022, -.006) * sm(g.big, 0, .3) * .8, '#3a1a10', 0., .7, -.4)
    c.lay(g.on('steel'), '#17100e', .3, .2)
    return c.finish(wear=.3, metal=('#e3a77c', 0., .7), light=.07, grime=.3, scratch=.2)


def HS_Voltage(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    q = g.P * .011
    n = fbm(q + fbm(q * 1.4 + 9, 4)[:, None] * .9, 5)
    c.lay(b, ramp(np.clip(n * .5 + .5, 0, 1), [(0, '#05061a'), (.45, '#131549'), (.7, '#2b2a8c'), (1, '#5a4fd0')]), .7, .22)
    a = art('HS_Voltage')
    c.pic(a, b, metal=0., rough=.2, glow=1.)
    c.lay(b * a[:, 3] * .5, glow=.6)
    coil = sm(np.sin(g.x * 2 * np.pi / 13.), .35, .6) * BARREL(g) * b
    c.lay(coil * (1 - a[:, 3]), '#d08a3a', 1., .2, .4)
    c.lay(b * TRIM(g), '#5ad0ff', .9, .2, glow=.5)
    c.lay(g.on('steel'), '#8adcff', 1., .16)
    return c.finish(wear=0, light=.03, grime=.1, shade=.4, scratch=.04)


def HS_Skyserpent(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, ramp(np.clip((g.x + 300) / 1260 + g.big * .1, 0, 1), [(0, '#123a5c'), (.4, '#2f7fb0'), (.75, '#8fc9e4'), (1, '#e8f6fb')]), .1, .18)
    a = art('HS_Skyserpent')
    c.pic(a, b * np.maximum(g.flat, BARREL(g)), metal=.1, rough=.18, height=.6)
    gold = a[:, 3] * sm(a[:, 0] - a[:, 2], .3, .45) * sm(a[:, 1], .42, .6) * b * g.flat
    c.lay(gold, metal=1., rough=.18)
    pearl = b * g.flat * sm(-np.hypot(g.x - 388, g.z - 62), -13, -11)
    c.lay(pearl, glow=.8)
    c.lay(b * np.clip(TRIM(g) + g.box(846, 960) + g.box(-262, -224, 30, 90), 0, 1), '#e2ab3e', 1., .17)
    c.lay(g.on('steel'), '#f0c050', 1., .15)
    return c.finish(wear=.03, metal=('#e0b050', 1., .22), light=.05, grime=.12, scratch=.04)
