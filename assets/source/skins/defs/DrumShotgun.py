from common import *


def TRIM(g):
    return np.clip(g.box(536, 600) + g.box(-54, -38, 0, 80) * 0, 0, 1)


def DRUM(g):
    return sm(-np.hypot(g.x - 172, g.z + 60), -67, -66) * g.box(90, 250, -140, 5)


def DS_RoadWorks(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, '#ff6a13', .1, .4)
    c.lay(b * g.box(-300, -40), '#e4560a', .1, .45)
    a = art('DS_RoadWorks')
    c.pic(a, b * g.flat, metal=.05, rough=.35, height=.08)
    # reflective sheeting
    white = a[:, 3] * b * g.flat * sm(a[:, :3].min(1), .85, .93)
    l, d = lattice(g, 3.2, 45, .09)
    c.lay(white * l, '#cfd4d6', .4, .2)
    c.lay(b * TRIM(g), '#191a1c', .5, .4)
    c.lay(g.on('steel'), '#25272a', .8, .35)
    return c.finish(wear=.5, metal=('#8b9096', 1., .32), light=.1, grime=.5, scratch=.55)


def DS_StreetTag(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, art('DS_StreetTag')[:, :3], .1, .33 + .1 * g.mid)
    c.lay(b * TRIM(g), '#19d3ff', .6, .25)
    c.lay(g.on('steel'), '#ff2f92', .7, .25)
    return c.finish(wear=.3, metal=('#8b9096', 1., .32), light=.06, grime=.3, scratch=.35)


def DS_Boombox(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    c.lay(b, '#aeb5c1', .8, .3)
    c.lay(b * np.clip(g.box(-300, -40) + g.box(-60, 40, -130, 6) + g.box(-20, 380, 77, 130) + g.box(262, 412, -30, 6), 0, 1), '#20232c', .1, .5)
    c.pic(art('DS_Boombox'), b * g.flat * (1 - g.box(-20, 380, 77, 130)), metal=.35, rough=.3, height=.2)
    c.pic(art('DS_BoomboxGlow'), b * g.flat, metal=0., rough=.2, glow=1.)
    c.lay(b * TRIM(g), '#ff2fa0', .8, .22)
    c.lay(g.on('steel'), '#d4d9e2', 1., .18)
    return c.finish(wear=.15, metal=('#c8ccd4', 1., .25), light=.05, grime=.25, scratch=.2)


def DS_Meltdown(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    d, e, n = cracks(g, .03, .3, 4.)
    c.lay(b, mix(hx('#23271f'), hx('#3a4030'), n), .6, .5, sm(e, .02, .08) * .6)
    a = art('DS_Meltdown')
    c.pic(a, b * g.flat, metal=.05, rough=.12, height=.9)
    slime = a[:, 3] * sm(a[:, 1] - np.maximum(a[:, 0] * .92, a[:, 2]), .05, .22) * b * g.flat
    c.lay(b * (1 - g.flat) * g.box(-300, 600, 44, 140), '#9cf02a', .05, .12)
    c.lay(np.clip(slime + b * (1 - g.flat) * g.box(-300, 600, 44, 140) * .8, 0, 1), glow=.55)
    c.lay(sm(-e, -.05, -.01) * b * (1 - a[:, 3] * g.flat) * sm(g.big, -.1, .3), '#8af01e', 0., .3, glow=.9)
    c.lay(b * TRIM(g), '#9cf02a', .2, .2, glow=.5)
    c.lay(g.on('steel'), '#ffd21a', .6, .3)
    return c.finish(wear=.25, metal=('#8b9096', 1., .3), light=.05, grime=.3, scratch=.3)


def DS_Jackpot(g, art):
    c = Coat(g)
    b = g.on(BODY, FURN)
    felt = np.clip(g.box(-300, -40) + g.box(192, 412, 6, 76.5), 0, 1)
    c.lay(b, mix(hx('#a80f1c'), hx('#6a0711'), sm(g.big, -.4, .5)), .45, .14)
    l, d = lattice(g, 11, 45, .035)
    c.lay(b * l * (1 - felt), '#d8a040', 1., .2, .15)
    c.lay(b * felt, mix(hx('#0d6b3c'), hx('#084a2a'), sm(g.mid + g.fine * .5, -.5, .5)), 0., .85)
    c.pic(art('DS_Jackpot'), b * g.flat, metal=.1, rough=.18, height=.35)
    a = art('DS_Jackpot')
    gold = a[:, 3] * sm(a[:, 0] - a[:, 2], .28, .45) * sm(a[:, 1], .4, .6) * b * g.flat
    c.lay(gold, metal=1., rough=.18)
    c.lay(b * np.clip(TRIM(g) + g.box(416, 426) + g.box(518, 524) + g.box(-42, -36, 0, 80), 0, 1), '#e2ab3e', 1., .17)
    c.lay(g.on('steel'), '#f0c050', 1., .15)
    return c.finish(wear=.04, metal=('#e0b050', 1., .22), light=.05, grime=.12, scratch=.05)
