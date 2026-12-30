from common import *


def burl(g, dark, mid, light, scale=1.):
    q = g.P * .02 * scale
    w = np.stack([fbm(q + 3, 3), fbm(q + 40, 3), fbm(q + 80, 3)], 1)
    f = fbm(q * (.7, 1.6, 1.6) + w * 1.3, 4)
    line = np.abs(np.sin((f * 7 + g.fine * .15) * np.pi))
    col = ramp(np.clip(.5 + f * .55, 0, 1), [(0, dark), (.5, mid), (1, light)])
    return col * (.72 + .36 * line)[:, None]


def DB_RoyalHunt(g, art):
    c = Coat(g)
    wood = g.on('wood', 'walnut')
    c.lay(wood, burl(g, '#2a0f06', '#7a3412', '#c97a34'), 0., .16)
    c.lay(g.on('walnut'), '#2a0f06', 0., .3)
    met = g.on(BODY) * 1.
    c.lay(met, mix(hx('#22262b'), hx('#3a4350'), sm(g.big, -.4, .5)), .95, .2)
    lock = g.on('steel', 'park')
    c.lay(lock, mix(hx('#c9ced2'), hx('#eef1f2'), sm(g.mid, -.4, .5)), 1., .24)
    a = art('DB_RoyalHunt')
    stipple = sm(g.fine, .0, .3)
    c.lay(lock * g.flat * (1 - a[:, 3]) * g.box(27, 113), mix(hx('#4a5056'), hx('#8a9298'), stipple), 1., .45, -.3)
    c.pic(a, g.on('blue', 'steel') * g.flat * (g.on('steel') * g.box(27, 113) + g.on('blue')), metal=1., rough=.2, height=.3)
    c.pic(art('DB_RoyalHuntGold'), wood * g.flat, metal=1., rough=.2, height=.3)
    c.lay(g.on('brass'), '#e5b04a', 1., .2)
    return c.finish(wear=.15, metal=('#e8eaec', 1., .2), light=.06, grime=.25, scratch=.12)


def DB_Marigold(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN, 'steel')
    c.lay(b, mix(hx('#1b0f2a'), hx('#2f1348'), sm(g.big, -.4, .5)), .3, .2)
    a = art('DB_Marigold')
    c.pic(a, b * g.flat, metal=0., rough=.28, height=.22)
    dots_ = sm(-np.hypot((g.x / 6 - np.round(g.x / 6)), (g.v / 6 - np.round(g.v / 6))), -.16, -.10)
    c.lay(dots_ * b * g.flat * (1 - a[:, 3]) * .8, '#18c8c0')
    c.lay(g.on('brass'), '#ffb21a', 1., .2)
    c.lay(g.on('park') * g.box(-330, -305), '#ff3d8a', .2, .2)
    return c.finish(wear=.12, metal=('#ffb21a', 1., .25), light=.05, grime=.18, scratch=.1)


def DB_Peacock(g, art):
    c = Coat(g)
    b = g.on(FURN)
    a = art('DB_Peacock')
    sheen = np.clip(.5 + g.S[:, 2] * .5 + g.mid * .3, 0, 1)
    c.lay(b, a[:, :3] * (.9 + .35 * sheen)[:, None], .55, .2, a[:, :3].mean(1) * .3)
    met = g.on(BODY)
    t = np.clip(.5 + g.S[:, 2] * .35 + g.S[:, 1] * .15 + g.big * .4 + g.x * .0004, 0, 1)
    c.lay(met, ramp(t, [(0, '#1a1f9a'), (.35, '#0f6fb8'), (.65, '#12a894'), (1, '#4ad07a')]), 1., .17)
    barb = np.sin((g.x + np.abs(g.v - 45) * 1.6) * .8)
    c.lay(met * g.box(100, 705) * sm(barb, .2, .8) * .35, '#0a2a5a', 1., .3)
    c.lay(g.on('steel', 'brass'), '#e0ac45', 1., .2)
    return c.finish(wear=.08, metal=('#e0ac45', 1., .2), light=.08, grime=.2, scratch=.1)


def DB_HighNoon(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, art('DB_HighNoon')[:, :3], 0., .4)
    grain = perlin(g.P * (.02, .7, .7))
    c.C = c.C * (1 + grain * .10 * b)[:, None]
    c.lay(g.on('blue') * sm(np.sin(g.x * .5) * np.sin(g.x * .031), .2, .5) * 0, '#1c0820')
    c.lay(g.on('steel', 'brass'), mix(hx('#b8752c'), hx('#eab65a'), sm(g.mid, -.4, .4)), 1., .28)
    c.lay(g.on('park') * g.box(-330, -305), '#1c0820', .3, .35)
    return c.finish(wear=.5, metal=('#8a4f2a', .3, .6), light=.04, grime=.4, scratch=.4)


def DB_BlueGem(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN, 'steel')
    q = g.P * .021
    w = np.stack([fbm(q + 5, 3), fbm(q + 25, 3), fbm(q + 65, 3)], 1)
    f = fbm(q * 1.1 + w * .9 + 7, 4) + .22 * fbm(q * 5 + 90, 3)
    t = np.clip(.40 + f * .62, 0, 1)
    col = ramp(t, [(0, '#0b2a9a'), (.18, '#1650e0'), (.36, '#2f8bff'), (.54, '#4f9ae8'), (.62, '#8f8fb0'), (.70, '#d8a04a'), (.82, '#f0c25a'), (1, '#e8dcc0')])
    c.lay(b, col, 1., .16 + .10 * sm(np.abs(g.fine), 0, .5))
    c.lay(g.on('walnut'), '#0b1c5a', .9, .3)
    c.lay(g.on('brass'), '#f0c25a', 1., .18)
    return c.finish(wear=.2, metal=('#e6e2d8', 1., .2), light=.08, grime=.25, scratch=.35)
