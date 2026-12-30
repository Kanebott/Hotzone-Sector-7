from common import *
DRUM = (148, -62)


def LMG_Leviathan(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    s, n, y = scales(g, 11, 6.5)
    deep = np.clip((g.v + 90) / 180 + g.big * .25, 0, 1)
    col = ramp(deep, [(0, '#062430'), (.45, '#0b5a63'), (.75, '#128c86'), (1, '#4fd0b0')])
    col = mix(col * (.55 + .5 * n)[:, None], hx('#9ff0d8'), sm(s, .72, .95) * .55 * deep)
    c.lay(b, col, .55, .22 + .1 * n, (1 - s) * 1.1)
    c.pic(art('LMG_Leviathan'), b * g.flat, metal=.05, rough=.2, height=.6)
    c.lay(g.on('steel'), '#d79a4a', 1., .25)
    return c.finish(wear=.12, metal=('#d79a4a', 1., .25), grime=.25, scratch=.15)


def LMG_Warbird(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    brushed = perlin(g.P * (.02, 1.4, 1.4))
    c.lay(b, mix(hx('#a9b0b4'), hx('#dfe3e4'), sm(brushed + g.big * .6, -.6, .7)), .95, .27)
    # sheets and rivets
    X, Z = g.x / 62 + .3, (g.v + 6) / 44
    dx, dz = np.abs(X - np.round(X)) * 62, np.abs(Z - np.round(Z)) * 44
    seam = np.maximum(sm(-dx, -.55, -.2), sm(-dz, -.55, -.2))
    c.lay(seam * b * g.flat, '#4a5054', .6, .5, -.4)
    riv = np.minimum(np.hypot(dx - 3, (g.v / 7.33 - np.round(g.v / 7.33)) * 7.33), np.hypot(dz - 3, (g.x / 7.75 - np.round(g.x / 7.75)) * 7.75))
    c.lay(sm(-riv, -1.1, -.7) * b * g.flat, '#cfd4d6', .9, .35, .45)
    olive = sm(g.v - 24 + g.mid * 3 + 8 * np.sin(g.x * .035), -1.5, 1.5) * b
    olive = np.maximum(olive, sm(g.S[:, 2], .6, .8) * b)
    c.lay(olive * (1 - g.on(BODY, part='Magazine')), mix(hx('#4b5630'), hx('#3b4527'), sm(g.big, -.4, .4)), .0, .55, .08)
    c.pic(art('LMG_Warbird'), b * g.flat, metal=0., rough=.42, height=.06)
    c.lay(g.on('bake'), '#5a3219', 0., .5)
    return c.finish(wear=.62, metal=('#cfd4d6', 1., .25), light=.05, grime=.5, scratch=.7)


def LMG_Magma(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    d, e, n = cracks(g, .024, .45, 4.)
    d2, e2, n2 = cracks(g, .075, .3, 11.)
    rock = mix(hx('#17110f'), hx('#3a2a24'), n * .6 + .4 * n2)
    heat = np.clip(.62 - (g.v / 150) + g.big * .55 - np.abs(g.x - 150) / 900, 0, 1)
    c.lay(b, rock, .15, .62 - .3 * sm(n2, .6, .9), sm(e, 0, .16) * 2.2 + sm(e2, 0, .1) * .5 + g.fine * .12)
    pool = sm(heat + g.mid * .5, .86, 1.04)
    lava = np.maximum(sm(-e, -.10 - .10 * heat, -.015), pool * .95) * b * sm(heat, .08, .3)
    lava = np.maximum(lava, sm(-e2, -.05, -.01) * sm(heat, .55, .8) * b * .8)
    hot = np.clip(heat * .55 + lava * .35 + sm(g.mid + g.fine * .3, -.3, .7) * .4 - .1, 0, 1)
    c.lay(lava, ramp(hot, [(0, '#7a0c02'), (.35, '#e0310a'), (.6, '#ff8412'), (.85, '#ffd23a'), (1, '#fff5b0')]), 0., .45, -.5 * (1 - pool), glow=1.)
    c.lay(sm(-e, -.32, -.08) * b * heat * .7 * (1 - lava), '#8c1c04', glow=.25)
    c.lay(g.on('steel'), '#ff7a1a', .6, .35, glow=.4)
    return c.finish(wear=0, light=.04, grime=.1, shade=.6, scratch=0)


def LMG_BigTop(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    a = art('LMG_BigTop')
    c.lay(b, a[:, :3], 0., .3)
    barrel = g.on('blue') * np.clip(g.box(404, 800) + g.box(660, 800, -230, 40), 0, 1)
    c.lay(barrel, '#e0a93c', 1., .22)
    twist = sm(np.sin(g.x * .16 + np.arctan2(g.z - 53, g.y) * 1.), -.12, .12)
    c.lay(barrel * g.box(476, 662, 40, 66), mix(hx('#c3161c'), hx('#f6e8c8'), twist), 0., .25)
    c.lay(g.on('steel'), '#e0a93c', 1., .22)
    c.lay(g.on('bake'), '#174a8c', 0., .3)
    d, e, n = cracks(g, .12, .2)
    c.lay(sm(-e, -.03, 0) * .22 * b, '#6b4a22')
    L = art('LMG_BigTopLights')[:, 3] * b * g.flat
    c.lay(L, '#fff0a0', 0., .2, .5, glow=1.)
    return c.finish(wear=.4, metal=('#8a5a30', 0., .6), light=.05, grime=.45, scratch=.35)


def LMG_GoldenHoard(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#0c0a0d'), hx('#241019'), sm(g.big, -.3, .7)), .3, .14)
    a = art('LMG_GoldenHoard')
    c.pic(a, b * g.flat, metal=1., rough=.2 + g.fine * .03, height=.55)
    rim = g.on('blue') * np.clip(g.box(404, 450, 63, 90) + g.box(735, 800), 0, 1) + g.on('park') * (np.clip(g.box(397, 409) + g.box(-300, -280) + g.box(-46, -29), 0, 1))
    c.lay(np.clip(rim, 0, 1), '#e2ab45', 1., .2)
    c.lay(g.on('steel'), '#e2ab45', 1., .18)
    ring = sm(np.sin(g.x * .25), .55, .75) * g.on('blue') * g.box(476, 700, 40, 66)
    c.lay(ring, '#e2ab45', 1., .2, .2)
    return c.finish(wear=.18, metal=('#f0c465', 1., .2), light=.06, grime=.2, scratch=.15)
