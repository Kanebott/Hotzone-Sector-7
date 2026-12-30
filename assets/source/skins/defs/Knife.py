from common import *


def parts_(g):
    blade = g.on('steel') * sm(g.z, 49, 51)
    return blade, g.on('leather'), g.on('park'), g.on('dark')


def KN_Nebula(g, art):
    c = Coat(g)
    blade, grip, guard, dark = parts_(g)
    q = g.P * (.030, .03, .018)
    w = np.stack([fbm(q + 4, 4), fbm(q + 34, 4), fbm(q + 74, 4)], 1)
    f, h = fbm(q + w * 1.1, 5), fbm(q * 1.6 + w + 20, 5)
    col = ramp(np.clip(.5 + f * .75, 0, 1), [(0, '#05030f'), (.3, '#1c0d52'), (.5, '#5a1ea8'), (.65, '#c02ac0'), (.8, '#ff6fb0'), (1, '#ffd9c0')])
    col = mix(col, ramp(np.clip(.5 + h * .7, 0, 1), [(0, '#02101f'), (.6, '#0f6fd0'), (1, '#6ff0ff')]), sm(h, .05, .55) * .85)
    c.lay(blade + dark * sm(g.z, 49, 51), col, .85, .13)
    c.lay(blade * sm(f, .25, .7), glow=.30)
    s = art('KN_Nebula')
    c.lay(s[:, 3] * blade * g.flat, '#ffffff', 0., .2, glow=1.)
    c.lay(grip, mix(hx('#0b0a18'), hx('#1c1840'), sm(g.mid, -.4, .5)), .2, .4)
    c.lay(guard, mix(hx('#5a1ea8'), hx('#1a9cd8'), sm(g.x, -12, 18)), 1., .18)
    c.lay(dark * sm(-g.z, -49, -47), '#c02ac0', .8, .2)
    return c.finish(wear=.04, metal=('#e8e8ff', 1., .15), light=.10, grime=.15, scratch=.05)


def KN_Watersteel(g, art):
    c = Coat(g)
    blade, grip, guard, dark = parts_(g)
    q = g.P * (.05, .05, .03)
    w = np.stack([fbm(q + 3, 3), fbm(q + 23, 3), fbm(q + 53, 3)], 1)
    f = fbm(q * (1, 1, .55) + w * .55, 3) + .4 * np.exp(-((g.z % 34 - 17) / 7) ** 2) * np.cos(g.x * .2)
    band = np.sin((f * 8 + g.x * .05) * 2 * np.pi)
    edge = sm(g.x, 7.5, 9)                                   # polished cutting edge with a wavy border
    edge = blade * sm(g.x + np.sin(g.z * .35) * 1.1 + g.mid * 1.5, 6.4, 7.0)
    col = mix(hx('#2a3038'), hx('#d3dae0'), sm(band, -.3, .3))
    c.lay(blade, col, 1., mix(.45, .16, sm(band, -.3, .3)), sm(band, -.3, .3) * .10)
    c.lay(edge, '#eef2f5', 1., .10)
    # cord wrapped handle with a diamond pattern over ray skin
    u, v = g.z / 13, np.arctan2(g.y, g.x) / np.pi
    d = np.abs(np.abs((u % 1) * 2 - 1) - np.abs((v * 2 + .5) % 1 * 2 - 1))
    cord = sm(-d, -.52, -.44)
    ray = cells(g.P * .9)[0]
    c.lay(grip + dark * sm(-g.z, -49, -47), mix(hx('#f0ead8'), hx('#c9c0a4'), sm(ray, .2, .6)), 0., .4, (1 - ray) * .3)
    c.lay(grip * cord, mix(hx('#14233f'), hx('#26407a'), sm(np.sin((g.z + g.y) * 3), -.5, .5)), 0., .7, .9)
    c.lay(guard, mix(hx('#2a2622'), hx('#4a4038'), sm(g.mid, -.4, .5)), .9, .35)
    c.lay(guard * g.edge, '#e0ac45', 1., .2)
    return c.finish(wear=.1, metal=('#f4f6f8', 1., .15), light=.06, grime=.2, scratch=.1)


def KN_MarbleBlaze(g, art):
    c = Coat(g)
    blade, grip, guard, dark = parts_(g)
    q = g.P * (.028, .028, .014)
    w = np.stack([fbm(q + 6, 3), fbm(q + 46, 3), fbm(q + 86, 3)], 1)
    t = np.clip((g.z - 45) / 185 + fbm(q + w * 1.4, 4) * .55, 0, 1)
    col = ramp(t, [(0, '#ffd80a'), (.22, '#ffb000'), (.34, '#ff4a0a'), (.5, '#e60a2a'), (.62, '#a00a6a'), (.74, '#1a2ae0'), (1, '#0a8aff')])
    vein = np.abs(np.sin((fbm(q * 1.3 + w * 1.7 + 9, 4) * 5) * np.pi))
    c.lay(blade + dark * sm(g.z, 49, 51), col * (.62 + .5 * vein)[:, None], 1., .14)
    c.lay(grip, mix(hx('#15151a'), hx('#2a2a32'), sm(g.fine, -.3, .4)), 0., .6)
    c.lay(guard, ramp(np.clip((g.x + 20) / 50, 0, 1), [(0, '#1a2ae0'), (.5, '#e60a2a'), (1, '#ffb000')]), 1., .16)
    c.lay(dark * sm(-g.z, -49, -47), '#e60a2a', .8, .25)
    return c.finish(wear=.04, metal=('#ffffff', 1., .15), light=.10, grime=.15, scratch=.08)


def KN_Goldfang(g, art):
    c = Coat(g)
    blade, grip, guard, dark = parts_(g)
    c.lay(blade + guard, mix(hx('#f2a91a'), hx('#ffd75e'), sm(g.big + g.x * .03, -.4, .5)), 1., .13)
    a = art('KN_Goldfang')
    c.lay(a[:, 3] * blade * g.flat, '#7a3608', 1., .30, -.12)
    c.lay(dark * sm(g.z, 49, 51), '#5a2a0a', 1., .3)
    ang = np.arctan2(g.y, g.x)
    st = sm(np.sin(g.z * .55 + np.sin(ang * 2 + g.z * .1) * 1.2 + g.mid * 3), .15, .45)
    c.lay(grip, mix(hx('#f08a1e'), hx('#1a0d06'), st), 0., .6, st * .1)
    c.lay(dark * sm(-g.z, -49, -47), '#f2a91a', 1., .2)
    return c.finish(wear=.06, metal=('#fff0c0', 1., .12), light=.12, grime=.2, scratch=.08)


def KN_UraniumGlass(g, art):
    c = Coat(g)
    blade, grip, guard, dark = parts_(g)
    al = blade + grip + dark
    depth = np.clip(1 - np.abs(g.x - 0) / 16, 0, 1)
    swirl = fbm(g.P * .05 + np.stack([g.mid, g.big, g.mid], 1) * .8, 4)
    col = ramp(np.clip(.35 + swirl * .5 + (1 - depth) * .5, 0, 1), [(0, '#0a5a1e'), (.4, '#2fc43a'), (.75, '#a6ff3a'), (1, '#f2ffb0')])
    c.lay(al, col, .05, .05)
    d, e, n = cells(g.P * .5)
    bub = sm(-d, -.20, -.13) * (n > .72)
    c.lay(bub * al, '#f4ffd0', 0., .05, .15, glow=.8)
    # cut facets in the handle
    fac = np.abs(((np.arctan2(g.y, g.x) / np.pi * 6 + g.z / 14) % 1) - .5) + np.abs(((np.arctan2(g.y, g.x) / np.pi * 6 - g.z / 14) % 1) - .5)
    c.lay(grip, None, None, .05, fac * 1.1)
    c.lay(grip * sm(fac, .75, .95), '#eaffb8', 0., .05)
    c.lay(al, glow=np.clip(.16 + swirl * .35 + g.edge * .7, 0, 1))
    c.lay(guard, mix(hx('#2c3030'), hx('#59605e'), sm(g.mid, -.3, .4)), 1., .3)
    return c.finish(wear=0, light=.10, grime=.05, shade=.3, scratch=.03)
