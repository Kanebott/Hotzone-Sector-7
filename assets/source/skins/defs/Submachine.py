from common import *


def SM_Hornet(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, mix(hx('#ffc40f'), hx('#f79a00'), sm(g.big + g.mid * .4, -.3, .6)), .1, .3)
    c.pic(art('SM_Hornet'), b * g.flat, metal=.1, rough=.34, height=.06)
    c.lay(b * np.clip(g.box(-60, 270, 61, 90) + g.box(236, 262) + g.box(262, 320) + g.box(110, 190, -200, -168), 0, 1), '#17130b', .5, .35)
    c.lay(g.on('steel'), '#2a2416', .9, .3)
    return c.finish(wear=.5, metal=('#8f9298', 1., .3), light=.1, grime=.45, scratch=.6)


def SM_GummyPop(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    t = np.clip((g.x + 240) / 540 + g.S[:, 2] * .08 + g.big * .12, 0, 1)
    c.lay(b, ramp(t, [(0, '#8fe8ff'), (.35, '#c4a5ff'), (.6, '#ff9ad0'), (.85, '#ffc77a'), (1, '#fff08a')]), 0., .1)
    c.lay(b * sm(1 - np.abs(g.S[:, 1]), .3, .9) * .45, '#ffffff', 0., .06)
    c.pic(art('SM_GummyPop'), b * g.flat, metal=0., rough=.07, height=.55)
    c.lay(g.on('steel'), '#ff5fa8', .7, .18)
    return c.finish(wear=.03, light=.05, grime=.05, shade=.35, scratch=.04)


def SM_PixelQuest(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, art('SM_PixelQuest')[:, :3], 0., .38)
    c.pic(art('SM_PixelQuestGlow'), b * g.flat, metal=0., rough=.3, glow=.8)
    c.lay(b * np.clip(g.box(-60, 320, 61, 90) + g.box(236, 262), 0, 1), '#1a1430', .2, .4)
    c.lay(g.on('steel'), '#ffc91a', .8, .25)
    return c.finish(wear=.12, light=.04, grime=.15, scratch=.12)


def SM_GoldVein(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    q = g.P * .012
    cloud = fbm(q + fbm(q * 1.6 + 9, 3)[:, None] * .8, 5)
    dark = np.maximum(g.box(-70, 40, -120, 8), np.maximum(g.box(-260, -52), g.box(105, 200, -52, 4)))
    white = mix(hx('#f4f1ec'), hx('#b9b6b4'), sm(cloud, -.1, .75))
    black = mix(hx('#121317'), hx('#3a3d46'), sm(cloud, 0, .8))
    c.lay(b, mix(white, black, dark), 0., .09)
    thin = np.abs(fbm(q * 2.1 + 40 + cloud[:, None] * .5, 4))
    c.lay(b * sm(-thin, -.035, -.004) * .6, mix(hx('#77747a'), hx('#c9ccd6'), dark))
    d, e, n = cracks(g, .021, .55, 6.)
    gold = sm(-e, -.05, -.022) * sm(g.big + g.mid * .4, -.35, -.1)
    c.lay(gold * b, mix(hx('#c98a20'), hx('#ffe08a'), sm(g.mid + g.fine * .4, -.5, .5)), 1., .16, .5)
    rim = np.clip(g.box(-60, 270, 61.5, 90) + g.box(236, 262) + g.box(262, 320) + g.box(110, 190, -200, -168) + g.box(-70, -44, 0, 60), 0, 1)
    c.lay(b * rim, '#e2ab3e', 1., .18)
    c.lay(g.on('steel'), '#f0c050', 1., .16)
    return c.finish(wear=.02, light=.04, grime=.1, shade=.4, scratch=.04)


def SM_Oni(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    s, n, y = scales(g, 15, 7.5)
    ring = sm(np.abs((s * 3) % 1 - .5), .3, .4)
    c.lay(b, mix(hx('#15080c'), hx('#4a1016'), ring * .8), .45, .2, ring * .12)
    red = np.maximum(g.box(-260, -55), g.box(-60, 40, -120, 4))
    c.lay(b * red, mix(hx('#b01219'), hx('#6c0a10'), sm(g.big, -.4, .5)), .4, .16)
    a = art('SM_Oni')
    c.pic(a, b * g.flat, metal=.35, rough=.2, height=.7)
    gold = a[:, 3] * sm(a[:, 0] - a[:, 2], .25, .5) * sm(a[:, 1], .4, .62)
    c.lay(gold * b * g.flat, metal=1., rough=.2)
    eye = a[:, 3] * sm(a[:, 1], .74, .82) * sm(-a[:, 2], -.25, -.12) * np.clip(g.box(120, 148, 10, 23) + g.box(162, 190, 10, 23), 0, 1)
    c.lay(eye * g.flat, '#ffd42a', 0., .3, glow=.9)
    c.lay(b * np.clip(g.box(-60, 270, 61.5, 90) + g.box(236, 262) + g.box(262, 320) + g.box(110, 190, -200, -168) + g.box(-70, -44, 0, 60), 0, 1), '#dca13a', 1., .2)
    c.lay(g.on('steel'), '#e8b04a', 1., .18)
    return c.finish(wear=.14, metal=('#d8a24a', 1., .25), light=.06, grime=.25, scratch=.15)
