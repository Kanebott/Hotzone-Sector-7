from common import *


def BR_KoiPond(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    q = g.P * .035
    w = q + np.stack([fbm(q * .8 + 3, 3), fbm(q * .8 + 21, 3), fbm(q * .8 + 55, 3)], 1) * .5
    d, e, n = cells(w)
    net = sm(-e, -.16, 0)
    col = ramp(np.clip((g.v + 95) / 150 + g.big * .3, 0, 1), [(0, '#052b3a'), (.5, '#0a5f6e'), (1, '#1b9a97')])
    c.lay(b, mix(col, hx('#a8f3e4'), net * .5), .25, .10, net * .12)
    r = art('BR_KoiRipples')[:, 3] * b * g.flat
    c.lay(r * .55, '#d8fff4', height=.2)
    c.pic(art('BR_KoiPond'), b * g.flat, metal=.05, rough=.16, height=.25)
    c.lay(g.on('blue', 'park') * np.clip(g.box(-320, -292) + g.box(555, 720) + g.box(385, 402) + g.box(525, 545) + g.box(10, 115, -60, -10) * (1 - g.on('park') * g.box(103, 210)), 0, 1), '#e3b04b', 1., .2)
    c.lay(g.on('steel'), '#f0c766', 1., .16)
    return c.finish(wear=.1, metal=('#e3b04b', 1., .2), light=.05, grime=.12, scratch=.05)


def BR_Aurora(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    h = np.clip((g.v + 100 - np.clip(g.x + 306, 0, 260) * .3) / 95, 0, 1.4)
    c.lay(b, ramp(h, [(0, '#061225'), (.5, '#0a1f45'), (1, '#0d1130'), (1.4, '#070a1c')]), .35, .22)
    # curtains of light
    q = np.stack([g.x * .013, g.v * .004 + g.y * .01, g.x * 0], 1)
    f = fbm(q + 3, 4)
    base = 14 - 38 * sm(-g.x, 60, 300) + f * 34
    up = g.v - base
    ray = .6 + .4 * perlin(np.stack([g.x * .22 + f * 4, g.v * .01, g.y * .02], 1)) * 1.6
    curtain = sm(up, -4, 3) * np.exp(-np.clip(up, 0, 99) / 26) * ray
    f2 = fbm(q * 1.6 + 40, 4)
    up2 = g.v - (24 - 30 * sm(-g.x, 60, 300) + f2 * 30)
    c2 = sm(up2, -3, 4) * np.exp(-np.clip(up2, 0, 99) / 18) * ray * .8
    col = ramp(np.clip(up / 42, 0, 1), [(0, '#5dffb0'), (.35, '#1fe0a0'), (.7, '#4a7bff'), (1, '#b04bff')])
    c.lay(np.clip(curtain * 1.25, 0, 1) * b, col, .2, .22, glow=np.clip(curtain, 0, 1) * .85)
    c.lay(np.clip(c2, 0, 1) * b * .8, ramp(np.clip(up2 / 34, 0, 1), [(0, '#ff6ad5'), (.5, '#9a5bff'), (1, '#3a59ff')]), glow=np.clip(c2, 0, 1) * .6)
    s = art('BR_AuroraStars')[:, 3] * b * g.flat
    c.lay(s, '#ffffff', 0., .3, glow=1.)
    a = art('BR_Aurora')
    c.pic(a, b * g.flat, metal=.1, rough=.4, glow=0.)
    c.lay(a[:, 3] * b * g.flat * sm(a[:, 0], .9, .98) * sm(-a[:, 2], -.5, -.35), '#ffc34d', glow=1.)
    snow = sm(g.S[:, 2] + g.fine * .2, .75, .95) * g.on(FURN) * .0
    c.lay(snow, '#e8f2ff')
    c.lay(g.on('steel'), '#9adcf0', .95, .2)
    return c.finish(wear=.05, light=.05, grime=.1, scratch=.08)


def BR_Wyrmgold(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#1d3a2c'), hx('#0d2019'), sm(g.big, -.5, .6)), .2, .32)
    # knotwork ground
    x, y = g.x / 15, g.v / 15
    k1 = np.abs(np.sin(np.pi * (x + y) / 2)), np.abs(np.sin(np.pi * (x - y) / 2))
    band = np.maximum(sm(-np.abs(k1[0] - .5), -.16, -.10), sm(-np.abs(k1[1] - .5), -.16, -.10))
    c.lay(band * b * .75, '#7d7a35', .6, .35, .22)
    c.pic(art('BR_Wyrmgold'), b * g.flat, metal=.35, rough=.26, height=.5)
    metal = g.on(BODY) * (1 - g.box(103, 205, -70, -5))
    x2 = sm(np.sin(g.x * .22 + np.sin(g.v * .4)), .3, .6)
    c.lay(metal, mix(hx('#b87a2a'), hx('#f0c766'), x2 * .6 + .2), 1., .24, x2 * .1)
    c.lay(g.on('steel'), '#f5dc9a', 1., .18)
    return c.finish(wear=.3, metal=('#f0c766', 1., .22), light=.08, grime=.35, scratch=.3)


def BR_Frostbite(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    d, e, n = cells(g.P * (.022, .03, .034) + np.stack([g.v * .012, 0 * g.x, g.x * .006], 1))
    d2, e2, n2 = cells(g.P * (.06, .075, .09) + 9)
    facet = perlin(g.P * .02 + n[:, None] * 40)
    col = ramp(np.clip(n * .55 + facet * .35 + .25, 0, 1), [(0, '#0f4f8a'), (.35, '#2f8fd0'), (.65, '#8fd3f5'), (1, '#f2fcff')])
    c.lay(b, col, .3, .07 + n2 * .1, n * 1.1 + facet * 1.2)
    c.lay(sm(-e, -.05, -.01) * b, '#f4fdff', .0, .3, .5)
    c.lay(sm(-e2, -.03, 0) * b * .5, '#d8f3ff', 0., .3, -.2)
    # hoarfrost growing from the ends and on top
    fr = sm(g.S[:, 2] * .55 + g.mid * .8 + g.fine * .55 + .5 * sm(np.abs(g.x - 200), 330, 500), .55, .8) * b
    c.lay(fr, '#f7fdff', 0., .85, .45 + g.fine * .5)
    c.lay(g.on('steel'), '#1d3550', .9, .15)
    c.lay(sm(n, .82, .84) * b * (1 - fr) * .8, '#7fe0ff', glow=.25)
    return c.finish(wear=0, light=.05, grime=.03, shade=.4, scratch=0)


def BR_Tsunami(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    paper = mix(hx('#f1e4c4'), hx('#dfc99b'), sm(g.big + g.fine * .3, -.4, .7))
    c.lay(b, paper, 0., .42)
    c.lay(b * sm(g.v, 40, 64) * .8 * (1 - sm(g.x, 100, 130) * sm(-g.x, -200, -170)), '#c9d8cf')
    c.pic(art('BR_Tsunami'), b * g.flat, metal=0., rough=.4, height=.12)
    ind = g.on(BODY) * np.clip(g.box(-320, -292) + g.box(405, 720, 40, 66) * g.on('blue') + g.box(550, 720) + g.box(385, 402) + g.box(525, 545) + g.box(15, 104, -60, -9), 0, 1)
    c.lay(ind, '#15325c', .5, .25)
    c.lay(g.on('steel'), '#d8321f', .6, .25)
    grain = perlin(g.P * (.02, .9, .9))
    c.lay(sm(grain, .25, .5) * b * .10, '#6e5326')
    return c.finish(wear=.22, metal=('#8a5b31', 0., .6), light=.03, grime=.3, scratch=.1)
