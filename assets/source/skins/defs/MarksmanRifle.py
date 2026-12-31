from common import *


def _trim(g):
    """the narrow metal pieces: butt plate, bands, sights, muzzle"""
    return g.on(BODY, part='Body') * np.clip(g.box(-300, -285) + g.box(-224, -211, 20) + g.box(-148, -135, 20) + g.box(284, 297) + g.box(533, 548) + g.box(736, 820) + g.box(206, 296, 86, 120), 0, 1)


def MR_Firebird(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#0b0708'), hx('#200a0c'), sm(g.big, -.3, .7)), .1, .13)
    a = art('MR_Firebird')
    gold = sm(a[:, 1] - a[:, 2], .30, .5) * sm(a[:, 0], .5, .8)
    c.pic(a, b * g.flat, metal=.15 + .75 * gold, rough=.17, height=.35)
    ring = sm(np.sin(g.x * .42), .5, .8) * g.on('blue') * g.box(610, 740, 40, 66)
    c.lay(np.clip(_trim(g) + ring, 0, 1), '#d99a32', 1., .2)
    c.lay(g.on('blue') * g.box(-30, 212, 48, 90) * sm(np.abs(np.sin(g.x * .09 + g.y * .1)) - .93, 0, .04), '#d99a32', 1., .22, .1)
    c.lay(g.on('steel'), '#f0c45a', 1., .16)
    return c.finish(wear=.1, metal=('#d99a32', 1., .22), light=.06, grime=.15, scratch=.1)


def MR_StarChart(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    cloud = sm(fbm(g.P * .011 + 4, 5), -.1, .8)
    c.lay(b, mix(mix(hx('#060b22'), hx('#13265c'), sm(g.big, -.5, .6)), hx('#3a4fa0'), cloud * .45), .35, .2)
    c.pic(art('MR_StarChart'), b * g.flat, metal=.9, rough=.24, height=.25)
    s = art('MR_StarGlow')
    c.lay(s[:, 3] * b * g.flat, s[:, :3], 0., .3, glow=.95)
    c.lay(_trim(g), '#c79a4a', 1., .22)
    c.lay(g.on('steel'), '#e6c477', 1., .18)
    return c.finish(wear=.12, metal=('#c79a4a', 1., .25), light=.05, grime=.15, scratch=.12)


def MR_NightOwl(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    s, n, y = scales(g, 13, 8, 180)
    c.lay(b, mix(hx('#4b3526'), hx('#9a7850'), n) * (.62 + .38 * sm(-s, -1, -.3))[:, None], 0., .62, (1 - s) * .8)
    c.lay(b * sm(np.sin(g.x * .5 + n * 9), .5, .8) * .4, '#2b1b12')
    c.pic(art('MR_NightOwl'), b * g.flat, metal=0., rough=.55, height=.35)
    e = art('MR_NightOwlEyes')[:, 3] * b * g.flat
    c.lay(e, rough=.08, glow=.55)
    c.lay(g.on(BODY) * np.clip(_trim(g) + g.box(548, 740), 0, 1), mix(hx('#1b1310'), hx('#35251a'), n), .3, .4)
    c.lay(g.on('steel'), '#d7a03a', 1., .22)
    return c.finish(wear=.2, metal=('#c9a673', .4, .4), light=.08, grime=.3, scratch=.15)


def MR_Foxfire(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    h = np.clip((g.v - 5 + 70 * sm(-g.x, 40, 200)) / 85, 0, 1)
    c.lay(b, ramp(h + g.mid * .08, [(0, '#0b3444'), (.45, '#1c6f7f'), (.8, '#3a9fa3'), (1, '#8fd6c2')]), .1, .3)
    a = art('MR_Foxfire')
    c.pic(a, b * g.flat, metal=.05, rough=.35, height=.15)
    f = art('MR_FoxfireGlow')
    c.lay(f[:, 3] * b * g.flat, f[:, :3], 0., .3, glow=1.)
    c.lay(_trim(g), '#0a2a38', .6, .3)
    c.lay(g.on('steel'), '#ff8a2c', .9, .22)
    return c.finish(wear=.15, metal=('#7fc9c4', 1., .3), light=.05, grime=.2, scratch=.15)


def MR_Bamboo(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    a = art('MR_Bamboo')
    c.lay(b, a[:, :3], 0., .36)
    fibre = perlin(g.P * (.03, 1.1, 1.1))
    c.lay(b * sm(fibre, .15, .5) * .10, '#20401a')
    cord = sm(np.sin(g.x * 1.6 + g.side * g.v * .12), -.2, .4)
    c.lay(_trim(g) * (1 - g.box(-300, -285)), mix(hx('#7a5326'), hx('#d9b06a'), cord), 0., .8, cord * .5)
    c.lay(g.on('steel'), '#23262a', .6, .3)
    return c.finish(wear=.22, metal=('#d9c48a', 0., .6), light=.05, grime=.35, scratch=.2)
