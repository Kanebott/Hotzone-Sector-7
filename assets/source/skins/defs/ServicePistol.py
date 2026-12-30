from common import *


def SP_Afterglow(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    t = np.clip((g.x + 45 + (g.v + 70) * .45) / 215 + g.mid * .03, 0, 1)
    col = ramp(t, [(0, '#ffd400'), (.22, '#ff9a14'), (.42, '#ff3f6a'), (.60, '#d01fb8'), (.80, '#5a2bff'), (1, '#1a9cff')])
    c.lay(b, col, 1., .16 + .04 * np.abs(g.fine))
    brush_ = perlin(g.P * (.04, 3, 3))
    c.lay(b, None, None, .20 + brush_ * .06, brush_ * .02)
    c.lay(g.on('steel'), '#fff0c8', 1., .14)
    c.lay(g.on('white'), '#ffffff')
    return c.finish(wear=.06, metal=('#ffffff', 1., .2), light=.10, grime=.1, scratch=.12)


def SP_Motherboard(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#0b5a34'), hx('#073d26'), sm(g.big, -.4, .5)), .1, .24)
    a = art('SP_Motherboard')
    gold = sm(a[:, 0], .6, .8) * sm(-a[:, 2], -.5, -.3) * a[:, 3]
    c.pic(a, b * g.flat, metal=gold, rough=.28, height=.16)
    l = art('SP_MotherboardLed')
    c.pic(l, b * g.flat, metal=0., rough=.2, height=.2, glow=1.)
    c.lay(g.on('steel'), '#f2c14a', 1., .18)
    c.lay(b * g.box(-60, 130, 48.6, 80), '#14171a', .3, .4)
    return c.finish(wear=.08, metal=('#f2c14a', 1., .2), light=.05, grime=.12, scratch=.1)


def SP_RoyalFlush(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#0f0f12'), hx('#201014'), sm(g.big, -.3, .5)), .55, .18)
    grip_ = g.on('bake')
    c.lay(grip_, '#7a0a14', 0., .4)
    l, d = lattice(g, 7, 45, .06)
    c.lay(grip_ * l, '#e0a83c', 1., .25, .15)
    a = art('SP_RoyalFlush')
    gold = sm(a[:, 0] - a[:, 2], .25, .45) * sm(a[:, 1], .4, .6)
    c.pic(a, b * g.flat, metal=gold, rough=.3, height=.12)
    c.lay(g.on('steel'), '#e0a83c', 1., .18)
    return c.finish(wear=.2, metal=('#e0a83c', 1., .2), light=.08, grime=.2, scratch=.2)


def SP_NineLives(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#ffa6c6'), hx('#ff86b0'), sm(g.v, 10, 24)), 0., .25)
    c.lay(g.on('bake'), '#8fd8ff', 0., .3)
    c.pic(art('SP_NineLives'), b * g.flat, metal=0., rough=.22, height=.05)
    c.lay(g.on('steel'), '#ffe08a', .9, .2)
    return c.finish(wear=.02, light=.05, grime=.05, shade=.35, scratch=0)


def SP_DamascusRose(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    q = g.P * .045
    w = np.stack([fbm(q + 3, 3), fbm(q + 23, 3), fbm(q + 53, 3)], 1)
    f = fbm(q * (.5, 1, 1) + w * .5, 3)
    band = np.sin((f * 9 + g.v * .035) * 2 * np.pi)
    c.lay(b, mix(hx('#4a4e55'), hx('#cfd3d8'), sm(band, -.35, .35)), 1., mix(.42, .2, sm(band, -.3, .3)), sm(band, -.3, .3) * .10)
    c.lay(g.on('bake'), mix(hx('#17120f'), hx('#2c221c'), sm(g.fine, -.3, .4)), 0., .4)
    c.pic(art('SP_DamascusRose'), b * g.flat, metal=.1, rough=.24, height=.4)
    c.lay(g.on('steel'), '#c8182a', .8, .2)
    return c.finish(wear=.18, metal=('#eef0f2', 1., .2), light=.08, grime=.3, scratch=.2)
