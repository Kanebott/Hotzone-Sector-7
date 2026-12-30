from common import *


def CB_HuntersMoon(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    a = art('CB_HuntersMoon')
    c.lay(b, a[:, :3], .15, .3)
    lum = a[:, :3].mean(1)
    c.lay(b * g.flat * sm(lum, .82, .92), glow=.35)
    metal = g.on('blue') * np.clip(g.box(380, 700, 40, 66), 0, 1) + g.on(BODY) * g.box(-320, -291)
    c.lay(np.clip(metal, 0, 1), '#1a0c16', .8, .3)
    c.lay(g.on('steel'), '#e08a3a', 1., .22)
    return c.finish(wear=.28, metal=('#d98a42', 1., .28), light=.05, grime=.3, scratch=.25)


def CB_ProofSheet(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    # mother of pearl that turns with the surface
    t = g.S[:, 0] * .5 + g.S[:, 2] * .55 + g.x * .0035 + g.big * .55 + g.mid * .12
    pearl = np.stack([.5 + .5 * np.cos(2 * np.pi * (t + p)) for p in (0, .33, .67)], 1)
    c.lay(b, np.clip(mix(hx('#f3f2f5'), pearl, .20), 0, 1), .25, .13)
    c.pic(art('CB_ProofSheet'), b * g.flat, metal=0., rough=.3)
    k = g.on(BODY) * np.clip(g.box(-320, -293) + g.box(376, 390) + g.box(425, 480, 34, 95) * 0 + g.box(615, 670) + g.box(20, 106, -60, -9), 0, 1)
    c.lay(k, '#0c0d10', .4, .2)
    c.lay(g.on('steel'), '#0c0d10', .7, .2)
    return c.finish(wear=.1, metal=('#9a9aa2', 1., .3), light=.02, grime=.15, shade=.5, scratch=.1)


def CB_Viper(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    s, n, y = scales(g, 8, 4.6)
    c.lay(b, mix(hx('#0a0f0d'), hx('#24362c'), n * .8), .6, .2 + n * .15, (1 - s) * .8)
    c.lay(b * sm(s, .75, .95), '#3a5a46', .6, .25)
    a = art('CB_Viper')
    c.pic(a, b * g.flat, metal=.35, rough=.2, height=.7)
    c.lay(a[:, 3] * b * g.flat * sm(a[:, 0], .85, .98) * sm(-a[:, 2], -.3, -.1) * sm(a[:, 1], .7, .8) * g.box(200, 250), glow=.9)
    c.lay(g.on('steel'), '#8fe04a', .95, .2)
    return c.finish(wear=.12, metal=('#7fae6a', 1., .3), light=.06, grime=.2, scratch=.1)


def CB_Tropic(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, art('CB_Tropic')[:, :3], 0., .24, .0)
    c.lay(g.on('blue') * g.box(380, 700, 40, 66), '#ffd24a', 1., .2)
    c.lay(g.on(BODY) * np.clip(g.box(-320, -292) + g.box(376, 390), 0, 1), '#29c5c2', .5, .2)
    c.lay(g.on('steel'), '#ff6f91', .8, .2)
    return c.finish(wear=.08, light=.05, grime=.12, scratch=.08)


def CB_RoseWindow(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    a = art('CB_RoseWindow')
    glass = sm(a[:, :3].max(1), .1, .35)
    ripple = 1 + .28 * g.mid + .10 * g.fine
    c.lay(b, a[:, :3] * ripple[:, None], .1 + .5 * (1 - glass), .08 + .35 * (1 - glass), (1 - glass) * .7)
    c.lay(b * (1 - glass), '#26272b', .8, .45)
    c.lay(b * glass, glow=.32)
    c.lay(g.on('steel', 'blue') * (1 - g.on('blue') * g.box(150, 240)), '#c99a45', 1., .25)
    return c.finish(wear=0, light=.03, grime=.2, shade=.45, scratch=.05)
