from common import *


def TRIM(g):
    return np.clip(g.box(-60, -30.5) * g.box(-60, -30, 0, 90) + g.box(343, 352) + g.box(540, 552) + g.box(330, 336) + g.box(566, 580), 0, 1)


def WH_Blueprint(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#1c55b8'), hx('#123c8c'), sm(g.big + g.mid * .4, -.4, .6)), .05, .42)
    c.pic(art('WH_Blueprint'), b * g.flat, metal=0., rough=.45)
    c.lay(g.on('steel'), '#dfe8f4', .5, .3)
    return c.finish(wear=.22, metal=('#aeb9c9', 1., .3), light=.08, grime=.2, scratch=.3)


def WH_Moth(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, '#0c3a3a', .15, .4)
    c.pic(art('WH_Moth'), b * g.flat, metal=.15, rough=.3, height=.25)
    c.pic(art('WH_MothGlow'), b * g.flat, metal=0., rough=.3, glow=.9)
    c.lay(b * TRIM(g), '#8af0cc', .9, .25)
    c.lay(g.on('steel'), '#b8ffe4', .9, .22)
    return c.finish(wear=.1, metal=('#7fc8b0', 1., .3), light=.05, grime=.2, scratch=.1)


def WH_Sakura(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    t = np.clip((g.x + 270) / 840 + g.big * .1, 0, 1)
    c.lay(b, ramp(t, [(0, '#1d2140'), (.3, '#3b2f5e'), (.6, '#a05a8c'), (.85, '#f2b6c8'), (1, '#fdeef2')]), .2, .2)
    c.pic(art('WH_Sakura'), b * g.flat, metal=0., rough=.26, height=.35)
    c.lay(b * TRIM(g), '#e0ac50', 1., .2)
    c.lay(g.on('steel'), '#e8bb62', 1., .2)
    return c.finish(wear=.06, metal=('#d8b070', 1., .25), light=.05, grime=.12, scratch=.06)


def WH_Nebula(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    q = g.P * .0085
    w = np.stack([fbm(q * 1.3 + 3, 4), fbm(q * 1.3 + 21, 4), fbm(q * 1.3 + 57, 4)], 1)
    n = fbm(q + w * .9, 6)
    m = fbm(q * 1.4 + w * 1.2 + 80, 5)
    dust = fbm(q * 2.6 + w * 1.5 + 140, 5)
    col = ramp(np.clip(n * .5 + .5, 0, 1), [(0, '#04041a'), (.36, '#120a44'), (.52, '#5a1a9a'), (.66, '#d0389c'), (.8, '#ff9a6a'), (1, '#fff0c0')])
    col = mix(col, hx('#1fb8e0'), sm(m, .12, .8) * .85)
    col = col * (1 - .75 * sm(dust, .05, .6))[:, None]
    c.lay(b, col, .3, .14)
    lum = col.max(1)
    c.lay(b * sm(lum, .45, .95), glow=.55)
    c.pic(art('WH_NebulaPlanets'), b * g.flat, metal=0., rough=.2)
    c.pic(art('WH_NebulaStars'), b * g.flat, metal=0., rough=.2, glow=1.)
    c.lay(b * TRIM(g), '#c9b8ff', 1., .18)
    c.lay(g.on('steel'), '#c9b8ff', 1., .16)
    return c.finish(wear=0, light=.02, grime=.05, shade=.3, scratch=.03)


def WH_NightOwl(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, '#5a3a24', .05, .5)
    night = np.clip(g.box(205, 342) + g.box(352, 540), 0, 1) * b
    c.lay(night, ramp(np.clip((g.z - 25) / 50 + g.big * .15, 0, 1), [(0, '#5a3a5e'), (.5, '#2a2350'), (1, '#0c0f2c')]), .2, .25, .3)
    c.pic(art('WH_NightOwl'), b * g.flat, metal=.05, rough=.28, height=.5)
    for x in (45, 99):
        c.lay(b * g.flat * sm(-np.hypot(g.x - x, g.z - 41), -13.6, -12.4) * sm(np.hypot(g.x - x, g.z - 41), 7.6, 8.6), glow=.6)
    c.lay(b * TRIM(g), '#e0a83c', 1., .2)
    c.lay(g.on('steel'), '#e8b04a', 1., .18)
    return c.finish(wear=.08, metal=('#c8a060', 1., .28), light=.05, grime=.2, scratch=.08)
