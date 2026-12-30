from common import *


def SG_HazardPay(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    a = art('SG_HazardPay')
    c.lay(b, a[:, :3], 0., .45, .1)
    peel = sm(fbm(g.P * .03 + 8, 5) + g.edge * .5 - .12 * g.ao, .24, .31) * b
    c.lay(peel, mix(hx('#6e2f14'), hx('#b0592a'), sm(g.fine, -.4, .5)), .35, .85, -.35)
    c.lay(sm(fbm(g.P * .03 + 8, 5) + g.edge * .5 - .12 * g.ao, .18, .24) * (1 - peel) * b * .7, '#e8dfc8')
    c.lay(g.on('blue') * g.box(500, 690) * (1 - peel), '#25262a', .7, .4)
    c.lay(g.on('steel'), '#c9c5bb', 1., .3)
    return c.finish(wear=.6, metal=('#a39a90', 1., .35), light=.05, grime=.75, shade=.75, scratch=.8)


def SG_Loudmouth(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    a = art('SG_Loudmouth')
    c.lay(b, a[:, :3], 0., .22, .0)
    ink = np.clip(sm(-g.ao, -.55, -.2) + 0 * g.edge, 0, 1)      # inked outlines in the corners
    c.lay(ink * b, '#120f14')
    c.lay(g.on('steel'), '#120f14', .3, .3)
    c.lay(g.on('strap'), '#ff2d3a', 0., .5)
    return c.finish(wear=.05, light=.12, grime=.05, shade=.3, scratch=.05)


def SG_Widowmaker(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#d8121e'), hx('#7a0813'), sm(g.big + .5 * g.mid + np.abs(g.x - 100) / 1100, 0, 1)), .55, .16)
    c.pic(art('SG_Widowmaker'), b * g.flat, metal=.3, rough=.25, height=.3)
    c.lay(g.on('strap'), '#0b0607', 0., .6)
    c.lay(g.on('steel'), '#15151a', .9, .2)
    return c.finish(wear=.15, metal=('#d0a0a0', 1., .3), light=.07, grime=.3, scratch=.2)


def SG_TigerEye(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    hair = perlin(g.P * (.10, .9, .9) + np.stack([g.v * .05, 0 * g.x, 0 * g.x], 1)) + .5 * perlin(g.P * (.3, 2.2, 2.2))
    t = np.clip((g.v + 60) / 120 + g.big * .3, 0, 1)
    col = ramp(t, [(0, '#fff1d2'), (.3, '#ffc36a'), (.6, '#f58a1e'), (1, '#d85c0c')])
    c.lay(b, col * (1 + hair * .22)[:, None], 0., .55, hair * .28)
    a = art('SG_TigerEye')
    c.pic(a, b * g.flat, metal=0., rough=.5)
    c.lay(b * (1 - g.flat) * sm(np.sin(g.x * .42 + g.mid * 3 + g.y * .1), .35, .5), '#130b07')
    c.H = c.H + hair * .2 * a[:, 3] * b
    e = a[:, 3] * b * g.flat * g.box(60, 165, 0, 60) * sm(a[:, 0], .8, .95) * sm(a[:, 1], .55, .75)
    c.lay(e, None, 0., .08, glow=.55)
    c.lay(g.on('steel', 'brass'), '#e9b04a', 1., .22)
    c.lay(g.on('strap'), '#130b07', 0., .7)
    return c.finish(wear=.08, light=.04, grime=.2, scratch=0)


def SG_DeepDive(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    t = np.clip((g.v + 100) / 170 + g.big * .2, 0, 1)
    c.lay(b, ramp(t, [(0, '#02040f'), (.5, '#061a3e'), (1, '#0b4a7e')]), .5, .14)
    rays = sm(perlin(np.stack([g.x * .05 + g.v * .035, g.x * 0, g.x * 0 + 3], 1)), .05, .5) * sm(g.v, -30, 60)
    c.lay(rays * b * .35, '#2f9fd8')
    a = art('SG_DeepDive')
    c.lay(np.clip(a[:, 3], 0, 1) * b * g.flat, a[:, :3], 0., .15, .15, glow=.85)
    c.lay(g.on('steel', 'brass'), '#3fd8ff', .9, .15)
    return c.finish(wear=0, light=.05, grime=.05, shade=.4, scratch=.05)
