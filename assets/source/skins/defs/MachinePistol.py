from common import *


def MP_Vaporgrid(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    a = art('MP_Vaporgrid')
    c.lay(b, a[:, :3], .3, .18)
    hot = sm(a[:, 0], .75, .95) * b * g.flat
    c.lay(hot, glow=.4)
    l = art('MP_VaporgridLines')
    c.pic(l, b * g.flat, metal=0., glow=1.)
    c.lay(g.edge * b * .9, '#2ae8ff', glow=.7)
    c.lay(g.on('steel'), mix(hx('#ff2ad4'), hx('#2ae8ff'), sm(g.x, -230, 60)), .9, .18, glow=.2)
    return c.finish(wear=0, light=0, grime=.08, shade=.35, scratch=.05)


def MP_CandyPaint(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#b46bff'), hx('#8a4bf0'), sm(g.big, -.4, .4)), .1, .08)
    a = art('MP_CandyPaint')
    c.pic(a, b * g.flat, metal=.05, rough=.07, height=.7)
    top = b * sm(g.S[:, 2], .6, .85) * sm(g.v, 50, 54)
    c.lay(top, '#ffffff', 0., .1)
    spr = cells(np.stack([g.x * .28, g.y * .28, g.x * 0], 1))
    c.lay(top * sm(-spr[0], -.28, -.2), ramp(spr[2], [(0, '#ff3d8a'), (.3, '#5fe0ff'), (.6, '#ffd21a'), (1, '#3fd07a')]), 0., .2, .4)
    c.lay(g.on('steel'), '#fff', .7, .12)
    return c.finish(wear=0, light=.05, grime=.03, shade=.35, scratch=0)


def MP_Honeycomb(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    # six-sided cells in the side view
    p, r = 9., np.sqrt(3)
    x, y = g.x / p, g.v / p
    best, key = np.full(len(x), 9., np.float32), np.zeros(len(x), int)
    for o in (0, .5):
        i, j = np.round(x / r - o), np.round(y - o)
        dx, dy = x - (i + o) * r, y - (j + o)
        d = np.maximum(np.abs(dy), np.abs(dx) * r / 2 + np.abs(dy) * .5)
        n = d < best
        best, key = np.where(n, d, best), np.where(n, (i * 71 + j * 13 + o * 510).astype(int) % 1024, key)
    n = _r[key]
    wall = sm(best, .40, .44)
    honey = ramp(np.clip(n * .7 + g.mid * .4 + .2 + .25 * sm(-g.v, 0, 90), 0, 1), [(0, '#a84a04'), (.4, '#ec8f0c'), (.75, '#ffbf2a'), (1, '#ffe07a')])
    full = n > .22
    c.lay(b, np.where(full[:, None], honey, hx('#3a1c08')), .05, np.where(full, .07, .6), np.where(full, 0, -1.4))
    c.lay(b * full * sm(-np.hypot(best - .1, 0), -.16, -.02) * .3, '#fff3b0')
    c.lay(b * wall, mix(hx('#f0b83a'), hx('#c97f16'), sm(g.fine, -.3, .4)), .25, .4, .7)
    c.lay(b * full * (n > .8) * (1 - wall), glow=.3)
    c.pic(art('MP_Honeycomb'), b * g.flat, metal=0., rough=.35, height=.5)
    c.lay(g.on('steel'), '#2a1204', .6, .25)
    return c.finish(wear=.05, light=.05, grime=.2, shade=.5, scratch=0)


_r = np.random.RandomState(12).rand(1024)


def MP_Glitch(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    a = art('MP_Glitch')
    scan = sm(np.sin(g.v * 5.5), -.2, .2)
    c.lay(b, a[:, :3] * (.82 + .18 * scan)[:, None], .1, .28)
    lum = a[:, :3].max(1)
    c.lay(b * g.flat * sm(lum, .6, .9), glow=.5)
    c.lay(g.on('steel'), mix(hx('#00f0ff'), hx('#ff1f6a'), sm(np.sin(g.x * .3), -.2, .2)), .7, .2)
    return c.finish(wear=0, light=.05, grime=.1, shade=.45, scratch=.1)


def MP_ArcadeCarpet(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    a = art('MP_ArcadeCarpet')
    pile = perlin(g.P * 2.4) + .6 * np.sin(g.x * 6) * np.sin(g.v * 6)
    c.lay(b, a[:, :3] * (.9 + .14 * pile)[:, None], 0., .8, pile * .06)
    c.lay(b * g.flat * sm(a[:, :3].max(1), .7, .95), glow=.55)
    c.lay(g.on('blue') * np.clip(g.box(150, 245), 0, 1), '#ff2ad4', .8, .2)
    c.lay(g.on('steel'), '#19e6ff', .9, .18)
    return c.finish(wear=.05, light=.04, grime=.1, shade=.45, scratch=0)
