from common import *


def AX_HotRod(g, art):
    c = Coat(g)
    head, haft = g.on('red'), g.on('ash')
    c.lay(head + haft, mix(hx('#12060a'), hx('#2c0a10'), sm(g.big, -.4, .5)), .5, .08)
    flake = cells(g.P * 1.1)[2]
    c.lay((head + haft) * (flake > .86) * .4, '#a03040', .9, .15)
    a = art('AX_HotRod')
    c.pic(a, (head + haft) * g.flat, metal=.25, rough=.08, height=.10)
    c.pic(art('AX_HotRodPins'), haft * g.flat, metal=.8, rough=.15, height=.1)
    c.lay(g.on('steel'), '#eef1f4', 1., .07)
    c.lay(g.on('strap'), mix(hx('#c01020'), hx('#e8e0d8'), sm(np.sin(g.z * .5), -.2, .2)), 0., .4, np.sin(g.z * 1.) * .2)
    return c.finish(wear=.05, metal=('#eef1f4', 1., .1), light=.07, grime=.1, scratch=.05)


def AX_Raven(g, art):
    c = Coat(g)
    head, haft = g.on('red'), g.on('ash')
    ham = cells(g.P * .10)[0]
    c.lay(head, mix(hx('#16191d'), hx('#333a42'), sm(ham, .1, .9)), 1., .42, ham * .7)
    grain = perlin(g.P * (.6, .6, .015)) + .5 * perlin(g.P * (2, 2, .04))
    c.lay(haft, mix(hx('#120d0a'), hx('#3a2a20'), sm(grain, -.4, .6)), 0., .5, grain * .15)
    c.pic(art('AX_Raven'), (head + haft) * g.flat, metal=1., rough=.2, height=.45)
    c.lay(g.on('steel'), mix(hx('#b8c2ca'), hx('#eef3f6'), sm(g.mid, -.4, .4)), 1., .16)
    x = np.sin(g.z * .62 + g.x * .3) * np.sin(g.z * .62 - g.x * .3)
    c.lay(g.on('strap'), mix(hx('#2a1a12'), hx('#7a5236'), sm(x, -.2, .4)), 0., .75, x * .5)
    return c.finish(wear=.4, metal=('#cfd8de', 1., .22), light=.10, grime=.4, scratch=.35)


def AX_Lumberjack(g, art):
    c = Coat(g)
    b = g.on('red', 'ash')
    p = 34. * np.where(g.on('ash') > 0, .6, 1)
    fu, fv = np.floor(g.x / p + 50) % 2, np.floor(g.v / p + 50) % 2
    tw = np.sin((g.x + g.v) * 2.4) * .5 + .5
    lvl = (fu + fv) / 2
    col = np.where((lvl == 0)[:, None], hx('#c8161f'), np.where((lvl == 1)[:, None], hx('#17110f'), mix(hx('#7a0f16'), hx('#2a1012'), tw)))
    line = np.maximum(sm(-np.abs((g.x / p) % 1 - .5), -.03, -.015), sm(-np.abs((g.v / p) % 1 - .5), -.03, -.015))
    fluff = perlin(g.P * 1.6)
    c.lay(b, mix(col, hx('#f2d58a'), line * .55) * (1 + fluff * .18)[:, None], 0., .92, tw * .12 + fluff * .2)
    c.pic(art('AX_Lumberjack'), g.on('red') * g.flat, metal=0., rough=.7, height=.5)
    c.lay(g.on('steel'), '#dfe4e6', 1., .2)
    c.lay(g.on('strap'), mix(hx('#5a3214'), hx('#8a5a2a'), sm(g.fine, -.4, .5)), 0., .5)
    c.lay(g.on('strap') * sm(np.sin(g.z * .8), .7, .9), '#f2d58a', 0., .8, .3)
    return c.finish(wear=.05, light=.04, grime=.25, scratch=0)


def AX_Geode(g, art):
    c = Coat(g)
    head, haft = g.on('red'), g.on('ash')
    d0 = (g.x - 55) / 62 + 0 * g.z
    r = np.hypot((g.x - 62) / 70, (g.z - 458) / 46) + fbm(g.P * .035 + 5, 4) * .22
    r2 = np.hypot((g.x + 60) / 50, (g.z - 462) / 14) + fbm(g.P * .06 + 15, 3) * .25
    r = np.minimum(r, r2)
    d, e, n = cells(g.P * (.13, .13, .13))
    cry = ramp(np.clip(.25 + n * .7 + g.mid * .2 - r * .15, 0, 1), [(0, '#2a0a5a'), (.35, '#6a1fc0'), (.7, '#b46bff'), (1, '#f0d8ff')])
    stone = mix(hx('#4a4650'), hx('#6f6a74'), sm(g.mid + g.fine * .4, -.5, .5))
    c.lay(head + haft, stone, 0., .85, fbm(g.P * .15, 3) * .9)
    band = sm(-np.abs(((r - .70) * 16) % 1 - .5), -.42, -.2) * sm(r, .68, .70) * sm(-r, -.98, -.95)
    zone = sm(r, .66, .70) * sm(-r, -1.0, -.97)
    c.lay(head * zone, mix(hx('#e8dcf4'), hx('#8a5ac0'), band), .05, .1)
    c.lay(head * sm(-r, -.70, -.68), cry, .15, .06, n * 2.2 + (1 - d) * .8)
    c.lay(head * sm(-r, -.70, -.68) * sm(-e, -.05, 0) * .6, '#f4e6ff', 0., .1)
    c.lay(head * sm(-r, -.70, -.68) * (n > .7), glow=.45)
    c.lay(head * sm(-np.abs(r - 1.0), -.035, -.02), '#f0b83a', 1., .16, .5)
    vein = sm(-np.abs(fbm(g.P * (.05, .05, .02) + 30, 4)), -.035, -.012)
    c.lay((haft + head * sm(r, 1.03, 1.06)) * vein, '#f0b83a', 1., .2, .3)
    sp = sm(fbm(g.P * .05 + 60, 4), .30, .38)
    c.lay(haft * sp, cry, .1, .08, n * 1.6)
    c.lay(haft * sp * (n > .7), glow=.45)
    c.lay(g.on('steel'), '#c79bff', .9, .1)
    c.lay(g.on('strap'), '#f0b83a', 1., .25, np.sin(g.z * .8) * .3)
    return c.finish(wear=.05, metal=('#f0b83a', 1., .2), light=.06, grime=.2, scratch=0)


def AX_Slime(g, art):
    c = Coat(g)
    b = g.on('red', 'ash')
    c.lay(g.on('red'), mix(hx('#3b2f4a'), hx('#5a4a72'), sm(g.mid, -.4, .5)), .7, .4)
    grain = perlin(g.P * (.6, .6, .015))
    c.lay(g.on('ash'), mix(hx('#241a30'), hx('#3e2f52'), sm(grain, -.4, .5)), 0., .6, grain * .15)
    al = b + g.on('steel') + g.on('strap')
    c.lay(g.on('steel'), '#a89ac0', 1., .25)
    c.lay(g.on('strap'), '#6a2fb0', 0., .6, np.sin(g.z * .8) * .3)
    a = art('AX_Slime')[:, 3] * al
    a = np.clip(a * (sm(np.abs(g.S[:, 1]), .05, .2) + sm(g.S[:, 2], .3, .6)), 0, 1)
    sl = ramp(np.clip(.5 + g.mid * .6 + g.big * .3 + g.S[:, 2] * .3, 0, 1), [(0, '#1f8a0a'), (.45, '#5fe01a'), (.8, '#b8ff3a'), (1, '#f4ffb0')])
    d, e, n = cells(g.P * .16)
    sl = mix(sl, hx('#e8ff9a'), sm(-np.abs(d - .22), -.05, -.01) * (n > .6) * .8)
    c.lay(a, sl, 0., .05, 1.5, glow=.42)
    c.pic(art('AX_SlimeEyes'), al * g.flat, metal=0., rough=.05, height=.6, glow=.15)
    return c.finish(wear=.1, light=.05, grime=.2, shade=.45, scratch=0)
