from common import *


def _trim(g):
    """narrow pieces: butt plate, ends of the handguard, muzzle"""
    return g.on(BODY, part='Body') * np.clip(g.box(-320, -290) + g.box(-60, -46, 5) + g.box(254, 264) + g.box(543, 552) + g.box(800, 890), 0, 1)


def SR_Oni(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#4c060a'), hx('#8c0d10'), sm(g.big + g.mid * .3, -.4, .6)), .15, .10)
    # waves along the lower edges
    s, n, y = scales(g, 17, 8.5)
    ring = sm(np.sin(s * 15), .1, .5)
    low = sm(-(g.z - np.where(g.x > 256, 40, np.where(g.x > -45, 12, -40)) + g.mid * 8), -4, 4)
    c.lay(b * low * .95, mix(hx('#0a0a10'), hx('#d9a441'), ring * .85), ring * .9, .18, ring * .12)
    a = art('SR_Oni')
    gold = sm(a[:, 1] - a[:, 2], .24, .42) * sm(a[:, 0], .5, .75)
    c.pic(a, b * g.flat, metal=.05 + .85 * gold, rough=.18, height=.4)
    c.lay(_trim(g), '#d9a441', 1., .18)
    c.lay(g.on('blue') * g.box(552, 800), '#0c0b0d', .2, .1)
    c.lay(g.on('blue') * g.box(560, 790) * sm(np.sin(g.x * .13), .93, .97), '#d9a441', 1., .18)
    c.lay(g.on('steel'), '#f0c766', 1., .16)
    return c.finish(wear=.08, metal=('#d9a441', 1., .2), light=.06, grime=.15, scratch=.08)


def SR_Prism(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    d, e, n = cells(g.P * (.040, .046, .052) + np.stack([g.v * .018, 0 * g.x, g.x * .009], 1))
    grad = np.sin(n * 90) * g.x * .06 + np.cos(n * 90) * g.v * .07
    h = g.x * .0042 + g.v * .007 + g.big * .25 + (n - .5) * .26 + np.sin(grad) * .05     # the rainbow runs along the gun, each facet bends it a little
    col = np.stack([.56 + .44 * np.cos(6.283 * (h + q)) for q in (0., .33, .67)], 1)
    shine = .75 + .35 * np.sin(n * 40 + grad * .8)
    col = np.clip(col * shine[:, None] + (.16 * sm(np.sin(grad * 1.3 + n * 70), .2, .95))[:, None], 0, 1)
    c.lay(b, col, .55, .05 + .12 * n, n * 1.1 + np.sin(grad) * .35)
    c.lay(sm(-e, -.030, -.004) * b * .85, mix(col, np.ones_like(col), .7), .4, .08, .4, glow=.12)
    s = perlin(g.P * .55) + perlin(g.P * 1.3 + 9)
    c.lay(sm(s, .95, 1.12) * b, '#ffffff', 0., .1, glow=.9)
    c.lay(_trim(g), '#f4f7ff', 1., .08)
    c.lay(g.on('steel'), '#ffffff', 1., .08)
    return c.finish(wear=.0, light=.08, grime=.06, shade=.35, scratch=0)


def SR_NeonDistrict(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    h = np.clip((g.v + 60 - 40 * sm(g.x, 230, 270)) / 120, 0, 1)
    c.lay(b, ramp(h + g.big * .1, [(0, '#ff6aa8'), (.35, '#d235b0'), (.7, '#5a26a0'), (1, '#1a1150')]), .1, .24)
    c.pic(art('SR_NeonDistrict'), b * g.flat, metal=.15, rough=.2, glow=0.)
    s = art('SR_NeonGlow')
    c.lay(s[:, 3] * b * g.flat, s[:, :3], 0., .25, glow=.95 * sm(s[:, :3].max(1), .25, .6))
    c.lay(_trim(g), '#ff2f8e', .3, .25, glow=.55)
    c.lay(g.on('blue') * g.box(552, 800), '#0b0820', .5, .22)
    c.lay(g.on('blue') * g.box(556, 798) * sm(np.sin(g.x * .10 + g.side * g.z * .05), .955, .975), '#22e6ff', glow=.9)
    c.lay(g.on('steel'), '#22e6ff', .9, .2)
    return c.finish(wear=.08, metal=('#8a7cff', 1., .3), light=.04, grime=.12, scratch=.08)


def SR_Thermal(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    hot = art('SR_ThermalHeat')[:, 3] * g.flat
    amb = .24 + g.big * .16 + g.mid * .12 + .10 * sm(-g.v, -30, 60)
    barrel = g.box(552, 890) * (.30 + .45 * sm(g.x, 560, 860))
    t = np.clip(np.maximum(amb + barrel, hot * (.92 + g.mid * .25)) + g.fine * .03, 0, 1)
    line = .97 + .03 * np.sin(g.v * 5)
    c.lay(b, ramp(t, [(0, '#07062a'), (.2, '#2a0a78'), (.42, '#a01488'), (.6, '#ee4a2a'), (.78, '#ffb01e'), (1, '#fffbe0')]) * line[:, None], .05, .32, glow=.55 * sm(t, .5, .9))
    a = art('SR_Thermal')
    c.lay(a[:, 3] * b * g.flat, a[:, :3], 0., .3, glow=.7)
    c.lay(g.on('steel'), '#ffb01e', .8, .25)
    return c.finish(wear=.1, metal=('#ffcf6a', .8, .3), light=.04, grime=.12, scratch=.1)


def SR_Blueprint(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#173f86'), hx('#2560b4'), sm(g.big + g.fine * .35, -.5, .7)), 0., .62)
    ln = lambda v, p, w: sm(-np.abs((v / p + .5) % 1 - .5) * p, -w, -w * .4)
    grid = np.maximum(np.maximum(ln(g.x, 5, .22), ln(g.v, 5, .22)) * .22, np.maximum(ln(g.x, 25, .4), ln(g.v, 25, .4)) * .5)
    c.lay(grid * b, '#a9cdf5')
    c.pic(art('SR_Blueprint'), b * g.flat, rough=.55)
    fold = sm(-np.abs((g.x + 40) % 190 - 95 + g.mid * 3), -1.2, 0)
    c.lay(fold * b * .5, '#8fb6e6', height=-.2)
    c.lay(_trim(g), '#e8f1fb', 0., .6)
    c.lay(g.on('steel'), '#dfe8f2', .7, .35)
    return c.finish(wear=.35, metal=('#e6eef8', 0., .7), light=.06, grime=.3, scratch=.25)
