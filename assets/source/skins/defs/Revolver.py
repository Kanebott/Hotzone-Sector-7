from common import *


def RV_GoldRush(g, art):
    c = Coat(g)
    b = g.on(BODY)
    c.lay(b, mix(hx('#d9961f'), hx('#f7cc5a'), sm(g.big + g.mid * .3, -.5, .5)), 1., .17)
    a = art('RV_GoldRush')
    bg = b * g.flat * (g.box(-20, 95, 4, 62) + g.box(95, 206, 26, 62)) * (1 - a[:, 3])
    c.lay(np.clip(bg, 0, 1) * sm(g.fine, -.1, .2) * .55, '#8a5210', 1., .34, -.07)
    c.pic(a, b * g.flat, metal=1., rough=.14, height=.3)
    gr = g.on('walnut')
    ring = np.sin((g.x * .3 + g.big * 5) * 2)
    c.lay(gr, mix(hx('#f6ecd2'), hx('#e6d2a4'), sm(ring * .3 + g.mid, -.4, .5)), 0., .24)
    c.pic(art('RV_GoldRushGrip'), gr * g.flat, metal=0., rough=.3, height=-.12)
    c.lay(g.on('steel', 'brass'), '#fff0c0', 1., .12)
    c.lay(g.on('red'), '#c8141f', 0., .2)
    return c.finish(wear=.08, metal=('#fff0c0', 1., .15), light=.10, grime=.3, scratch=.15)


def RV_Voodoo(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#2c0f45'), hx('#4d1a72'), sm(g.big + g.mid * .5, -.4, .5)), .3, .3)
    stitch = sm(-np.abs(g.v - 21 - np.sin(g.x * .1) * 2), -.5, -.3) * sm(np.sin(g.x * 1.1), -.2, .1)
    c.lay(stitch * g.on('blue') * g.flat * g.box(-20, 92), '#1fd08a', 0., .5, .3)
    c.pic(art('RV_Voodoo'), b * g.flat, metal=0., rough=.5, height=.4)
    c.pic(art('RV_VoodooGlow'), b * g.flat, glow=1.)
    c.lay(g.on('dark') * sm(g.ao, .1, .4) * .7, '#3fff5a', 0., .4, glow=.5)
    c.lay(g.on('steel', 'brass', 'red'), '#5fe06a', .8, .25)
    return c.finish(wear=.22, metal=('#a58ac0', 1., .3), light=.06, grime=.35, scratch=.2)


def RV_Turquoise(g, art):
    c = Coat(g)
    b = g.on(BODY)
    d, e, n = cracks(g, .075, .55, 2.)
    d2, e2, n2 = cracks(g, .19, .4, 8.)
    vein = np.maximum(sm(-e, -.13, -.03), sm(-e2, -.06, -.01) * sm(g.big, -.1, .3) * .8)
    stone = mix(hx('#17a3a0'), hx('#6fe0d0'), np.clip(n * .5 + g.mid * .5 + .3, 0, 1))
    silver = np.clip(g.box(90, 104) + g.box(196, 215) + g.box(-60, -14, 40, 90) + g.box(-20, 95, 57, 90) + g.box(20, 100, -40, 2) + g.box(100, 200, 24, 40) * 0, 0, 1)
    inlay = b * (1 - silver) + g.on('walnut')
    c.lay(b, '#c9ced2', 1., .22)
    c.lay(inlay, stone, .05, .12)
    c.lay(vein * inlay, mix(hx('#7a3a14'), hx('#e09a52'), sm(g.fine, -.4, .5)), 1., .28, .12)
    c.lay(g.on('steel', 'brass'), '#e09a52', 1., .2)
    beads = sm(-np.hypot((g.x / 4.4 - np.round(g.x / 4.4)) * 4.4, g.v - 41.5), -1.5, -1.1) * g.on('blue') * g.box(104, 196) * g.flat
    c.lay(beads, '#f2f4f5', 1., .18, .5)
    return c.finish(wear=.15, metal=('#e6eaec', 1., .2), light=.08, grime=.45, scratch=.15)


def RV_LastBet(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    felt = perlin(g.P * 2.2)
    c.lay(b, mix(hx('#0d6a3c'), hx('#0a4a2c'), sm(g.big, -.4, .4)) * (1 + felt * .15)[:, None], .05, .55, felt * .04)
    # the drum is the wheel
    cyl = g.on('blue', part='Bolt')
    a = np.arctan2(g.z - 33, g.y)
    seg = np.floor((a / (2 * np.pi) + .5) * 18).astype(int)
    col = np.where((seg % 2)[:, None] > 0, hx('#c8141f'), hx('#15151a'))
    col = np.where((seg == 0)[:, None], hx('#0f8a4a'), col)
    f = (a / (2 * np.pi) + .5) * 18 % 1
    c.lay(cyl, col, .5, .18)
    c.lay(cyl * np.clip(sm(-np.minimum(f, 1 - f), -.06, -.03) + sm(np.abs(g.x - 49), 20, 21.5), 0, 1), '#e8b84a', 1., .18, .1)
    c.lay(g.on('walnut'), '#0d6a3c', 0., .6)
    c.pic(art('RV_LastBet'), b * (1 - cyl) * g.flat, metal=.15, rough=.25, height=.2)
    c.lay(g.on('steel', 'brass', 'red'), '#e8b84a', 1., .18)
    c.lay(g.on('blue') * g.box(20, 100, -40, 1), '#e8b84a', 1., .2)
    return c.finish(wear=.15, metal=('#e8b84a', 1., .2), light=.07, grime=.2, scratch=.15)


def RV_Midnight(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#0c1026'), hx('#141b3f'), sm(g.big, -.4, .5)), .5, .12)
    c.lay(g.on('blue', part='Bolt') * sm(np.sin(np.arctan2(g.z - 33, g.y) * 18), .2, .5), '#e0ac45', 1., .2, .15)
    c.pic(art('RV_Midnight'), b * (1 - g.on('blue', part='Bolt')) * g.flat, metal=1., rough=.18, height=.3)
    c.lay(g.on('steel', 'brass'), '#f0c766', 1., .16)
    c.lay(g.on('red'), '#e0ac45', 1., .2)
    c.lay(g.on('blue') * np.clip(g.box(20, 100, -40, 1) + g.box(200, 215), 0, 1), '#e0ac45', 1., .2)
    return c.finish(wear=.1, metal=('#f0c766', 1., .2), light=.07, grime=.2, scratch=.1)
