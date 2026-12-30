from common import *


def AR_Heirloom(g, art):
    c = Coat(g)
    skin = g.on(BODY, FURN)
    mag = np.maximum(g.on(BODY, FURN, part='Magazine'), g.on('bake'))
    metal = g.on('blue') * (1 - mag) * np.maximum(g.box(404, 600), np.maximum(g.box(0, 118, -25, 13), g.box(108, 118, -30, 13)))
    white = mix(hx('#e9eef6'), hx('#c9d6ee'), sm(g.big, -.5, .7) * .6)
    c.lay(skin, white, 0., .16)
    c.lay(mag, mix(hx('#1b3c98'), hx('#12276b'), sm(g.big, -.4, .5)), 0., .14)
    c.lay(metal, '#17307f', .75, .2)
    c.pic(art('AR_Heirloom'), skin * (1 - mag) * (1 - metal) * g.flat, rough=.13, height=.10)
    c.lay(skin * (1 - mag) * (1 - metal) * np.clip(g.box(289, 293) + g.box(395, 412) + g.box(-300, -281) + g.box(-48, -30), 0, 1), '#17307f', .3, .15)
    c.pic(art('AR_HeirloomDark'), mag * g.flat, rough=.12, height=.10)
    c.lay(g.on('steel'), '#dba63c', 1., .2)
    d, e, n = cracks(g, .017, .5, 3.)
    line = sm(-e, -.022, -.008) * sm(g.big, -.15, .15) * skin
    c.lay(line, mix(hx('#e2a838'), hx('#ffe9a0'), sm(g.fine, -.3, .5)), 1., .18, .35)
    # crackle in the glaze
    d, e, n = cracks(g, .16, .2)
    c.lay(sm(-e, -.03, 0) * .16 * skin * (1 - line), '#8ea3c9')
    return c.finish(wear=.05, light=.05, grime=.12, shade=.5, scratch=.05)


def AR_Ronin(g, art):
    c = Coat(g)
    red = g.on(BODY, FURN)
    c.lay(red, mix(hx('#a3130f'), hx('#6d0a0c'), sm(g.big + g.mid * .5, -.4, .6)), .55, .22)
    # black guard pieces with a fan pattern
    black = np.maximum(g.on('wood'), np.maximum(g.on('blue') * g.box(-40, 210, 48, 90), g.on('bake')))
    s, n, y = scales(g, 13, 6.5)
    rings = sm(np.abs((s * 3.5) % 1 - .5), .28, .36)
    c.lay(black, mix(hx('#17171b'), hx('#6c6f78'), rings * .75), .7, .3, rings * .12)
    mag = g.on(BODY, part='Magazine') * g.box(100, 260, -170, 26)
    l, d = lattice(g, 13, 45, .07)
    l2, _ = lattice(g, 13, 45, .02)
    c.lay(mag, mix(hx('#1a1a1f'), hx('#7f8790'), l * .8), .7, .3, l * .25)
    c.lay(mag * sm(-np.abs(np.hypot(g.x - 180, g.z + 88) - 40), -3, -2), '#e0a83c', 1., .2, .25)
    c.lay(mag * sm(-np.hypot(g.x - 180, g.z + 88), -38.5, -37.5), '#8d1410', .5, .22)
    c.lay(g.on('blue', part='Magazine'), '#a3130f', .55, .22)
    c.pic(art('AR_Ronin'), g.flat * g.on(BODY, FURN), metal=.95, rough=.24, height=.45)
    c.lay(g.on('steel'), '#e0a83c', 1., .2)
    # the cloth
    n = g.mid * 3
    stock = g.on('wood') * np.clip(sm(g.x + g.z * .35 + n, -262, -260) * sm(-g.x - g.z * .2 - n, 182, 184) + sm(g.x + n, -112, -110) * sm(-g.x - g.z * .3 - n, 40, 42), 0, 1)
    wraps(g, c, stock, (.95, .31), 13)
    wraps(g, c, g.on('bake') * sm(g.z + g.x * .2 + n, -62, -60) * sm(-g.z + n, 6, 8), (-.28, .96), 11)
    wraps(g, c, g.on('wood') * np.clip(g.box(296 + n * 0, 330) + g.box(368, 388), 0, 1), (1, 0), 11)
    wraps(g, c, g.on(BODY) * np.clip(g.box(412, 434, 60, 90) + g.box(484, 496, 40, 66), 0, 1), (1, 0), 7)
    return c.finish(wear=.32, metal=('#d8a24a', 1., .25), light=.10, grime=.35, scratch=.4)


def AR_Overdrive(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    t = np.clip((g.x + 292) / 880 + g.S[:, 2] * .12 + g.mid * .05, 0, 1)
    c.lay(b, ramp(t, [(0, '#38085c'), (.3, '#5a0c86'), (.5, '#7a0b7e'), (.75, '#4a10a0'), (1, '#1d1b9a')]), .85, .24)
    c.lay(b * sm(-g.S[:, 2], .3, .9), '#c0167f', .85, .25)
    c.lay(b * sm(g.S[:, 2], .35, .95), '#3a1fd0', .85, .22)
    c.pic(art('AR_Overdrive'), g.flat * b, metal=.1, rough=.3, glow=.35)
    e = sm(1 - np.clip(g.edge * 1.6 + g.fine * .1, 0, 1), .75, .25)
    c.lay(e * b, ramp(np.clip(t + g.S[:, 2] * .25, 0, 1), [(0, '#38e0ff'), (.45, '#4aa8ff'), (.7, '#ff4fd0'), (1, '#4fe8ff')]), .2, .3, glow=.9)
    c.lay(g.on('steel'), '#2ad4ff', .9, .18)
    c.lay(g.on('dark'), '#1a0630', .6, .4)
    return c.finish(wear=0, light=0, grime=.1, shade=.45, scratch=.1)


def AR_Cherenkov(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    d, e, n = cracks(g, .019, .3, 9.)
    c.lay(b, mix(hx('#1d2328'), hx('#343d44'), n), .35, .48 + n * .12, sm(e, .02, .09) * 1.1)
    # brushed plates
    c.lay(b * .5, mix(hx('#1a1f24'), hx('#434e57'), sm(perlin(g.P * (.03, 1.2, 1.2)), -.5, .5)))
    heat = np.clip(sm(-np.hypot((g.x - 130) * .8, g.z - 10), -300, -40) + g.big * .5, 0, 1)
    c.pic(art('AR_Cherenkov'), g.flat * b * .92, metal=0., rough=.5)
    glow = sm(-e, -.085, -.02) * b
    c.lay(glow * sm(heat, .1, .35), ramp(heat, [(0, '#0a3fae'), (.5, '#0f8bff'), (.8, '#4fd4ff'), (1, '#e2fbff')]), 0., .3, glow=1.)
    c.lay(sm(-e, -.20, -.05) * (1 - glow) * heat * b * .55, '#0b57c8', glow=.35)
    c.lay(g.on('steel'), '#56c8ff', .9, .2)
    return c.finish(wear=.35, metal=('#9fb0ba', 1., .3), light=.08, grime=.2, scratch=.35)


def AR_Unit07(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    a = art('AR_Unit07')
    c.lay(b, a[:, :3], 0., .34 + g.mid * .06)
    c.lay(g.on('steel'), '#2b2f33', .8, .35)
    c.lay(g.on('blue') * np.clip(g.box(0, 118, -30, 13) + g.box(404, 600, 45, 62) * (1 - g.on('park')), 0, 1), '#1b1e22', .6, .35)
    lum = a[:, :3].mean(1)
    c.H = c.H + b * (lum > .8) * .12
    return c.finish(wear=.38, metal=('#7d8285', 1., .35), light=.03, grime=.4, shade=.6, scratch=.5)
