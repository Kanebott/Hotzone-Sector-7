from common import *


def along(g):
    """length along the bent bar, and the angle round it (0 = outside of the bend)"""
    cx, cz, r = 50., 425., 50.
    ring = np.arctan2(g.z - cz, cx - g.x)
    arc_, down = g.z > cz, (g.z <= cz) & (g.x > cx)
    s = np.where(arc_, cz + r * np.clip(ring, 0, np.pi), np.where(down, cz + r * np.pi + (cz - g.z), g.z))
    out = np.where(arc_, np.hypot(g.x - cx, g.z - cz) - r, np.where(down, g.x - 100 - (cz - g.z) * .2, -g.x))
    return s, np.arctan2(g.y, out)


def CR_CandyCane(g, art):
    c = Coat(g)
    s, a = along(g)
    b = g.on(BODY, 'steel', 'dark')
    t = (s / 46 + a / (2 * np.pi)) % 1
    red = sm(-np.abs(t - .28), -.17, -.155)
    thin = sm(-np.abs(t - .62), -.035, -.025) + sm(-np.abs(t - .76), -.035, -.025)
    c.lay(b, '#fbf7f2', 0., .10, .0)
    c.lay(b * red, mix(hx('#e01224'), hx('#b80a1a'), sm(g.big, -.4, .5)), 0., .08, .12)
    c.lay(b * thin, '#1fa04a', 0., .08, .10)
    rib = g.on('strap')
    c.lay(rib, mix(hx('#1fa04a'), hx('#0f6a30'), sm(np.sin(s * .5), -.3, .3)), .2, .35, np.sin(s * .5) * .2)
    c.lay(rib * sm(np.sin(s * .13), .8, .9), '#ffd24a', 1., .2)
    return c.finish(wear=.05, metal=('#d8d8d8', 1., .25), light=.05, grime=.08, shade=.4, scratch=.05)


def CR_RuneIron(g, art):
    c = Coat(g)
    s, a = along(g)
    b = g.on(BODY, 'dark', 'steel')
    ham = cells(g.P * .13)[0]
    c.lay(b, mix(hx('#23262b'), hx('#4a4f57'), sm(ham + g.mid * .3, .1, .9)), 1., .38, ham * .8)
    r = art('CR_RuneIron')[:, 3] * b * g.flat * (g.x < 30)
    c.lay(r, '#bff4ff', 0., .3, -.5, glow=1.)
    halo = art('CR_RuneIron')[:, 3]
    c.lay(g.on('steel') * sm(np.abs(g.z), 150, 260), mix(hx('#9ab8c8'), hx('#e8f6ff'), sm(g.mid, -.4, .4)), 1., .2)
    cold = sm(np.sin(s * .43 - .8), .3, 1) * 0
    c.lay(b * (1 - g.flat) * sm(-np.abs(np.sin(s * .215)), -.12, -.04) * (g.z < 425), '#2ab8ff', 0., .3, -.3, glow=.8)
    c.lay(g.on('strap'), mix(hx('#3a2618'), hx('#6a4a30'), sm(np.sin(s * 1.1 + a), -.3, .4)), 0., .8, np.sin(s * 1.1 + a) * .3)
    return c.finish(wear=.45, metal=('#b8c4cc', 1., .25), light=.08, grime=.35, scratch=.4)


def CR_Rattlesnake(g, art):
    c = Coat(g)
    s, a = along(g)
    b = g.on(BODY, 'dark')
    u, w = s / 5.2, a / (2 * np.pi) * 14
    row = np.floor(u)
    x = (w + (row % 2) * .5) % 1 - .5
    y = u - row - .5
    d = np.abs(x) * 1.05 + np.abs(y) * .9
    sc = sm(-d, -.62, -.30)
    dia = np.abs((s / 44) % 1 - .5) * 2 + np.abs(a) / np.pi * 1.25    # diamonds along the back
    dia2 = np.abs(((s / 44) + .5) % 1 - .5) * 2 + (1 - np.abs(a) / np.pi) * 1.25
    dia = np.minimum(dia, dia2)
    q = np.round(dia * 9) / 9
    col = ramp(q, [(0, '#8a5a2a'), (.38, '#6a3e1a'), (.46, '#1c100a'), (.60, '#1c100a'), (.66, '#f4e2b4'), (.80, '#d8b070'), (1.2, '#b98848')])
    c.lay(b, col * (.62 + .45 * sc)[:, None], 0., .3 + (1 - sc) * .3, sc * .75)
    rattle = sm(-g.z, 140, 143) * (b + g.on('steel'))
    c.lay(rattle, mix(hx('#c9a468'), hx('#5a3a1a'), sm(np.sin(g.z * .55), .2, .9)), 0., .5, np.sin(g.z * .55) * 1.1)
    c.lay(g.on('steel') * (1 - rattle), '#e8dcc0', 1., .2)
    c.lay(g.on('strap'), mix(hx('#1c100a'), hx('#3a2414'), sm(np.sin(s * .9), -.3, .4)), 0., .7, np.sin(s * .9) * .3)
    return c.finish(wear=.08, metal=('#e8dcc0', 1., .25), light=.08, grime=.3, scratch=.05)


def CR_HeatBlue(g, art):
    c = Coat(g)
    s, a = along(g)
    b = g.on(BODY, 'dark', 'steel')
    t = (s + 200) / 880 + g.big * .05 + g.mid * .02
    st = [(0, '#c9b27a'), (.06, '#d89a2a'), (.12, '#c0501a'), (.18, '#a01a6a'), (.25, '#5a1ab8'), (.33, '#1a3ae0'), (.42, '#1a9ae8'), (.50, '#4fd8d0'), (.57, '#c8d890'), (.64, '#e8a83a'), (.71, '#d8501a'), (.78, '#b81a7a'), (.86, '#4a1ad0'), (.93, '#1a6ae8'), (1, '#6fe8ff')]
    c.lay(b, ramp(np.clip(t, 0, 1), st), 1., .15)
    ring = sm(np.sin(s * 1.9), .86, .97)
    c.lay(b * ring * .35, '#ffffff', 1., .2, -.05)
    c.lay(g.on('strap'), '#16161c', .1, .5)
    x = lattice(g, 5, 45, .1)[0]
    c.lay(g.on('strap') * x, '#5a5a6a', .8, .3, .2)
    return c.finish(wear=.05, metal=('#ffffff', 1., .15), light=.10, grime=.12, scratch=.15)


def CR_PixelQuest(g, art):
    c = Coat(g)
    s, a = along(g)
    b = g.on(BODY, 'dark')
    k = (np.floor(g.x / 4.4) + np.floor(g.z / 4.4) + np.floor(g.y / 4.4 + 50)) % 2
    up = np.clip(np.floor((s + 200) / 880 * 10) / 10, 0, 1)
    sky = ramp(up, [(0, '#2a7a3a'), (.2, '#2a7a3a'), (.21, '#3a8aff'), (.6, '#6a5aff'), (1, '#e85ad0')])
    c.lay(b, sky * (.90 + .10 * k)[:, None], 0., .3)
    c.pic(art('CR_PixelQuest'), b * g.flat, metal=0., rough=.25, height=.35)
    bl = (np.floor(g.z / 6) + np.floor(g.y / 6 + 40)) % 2
    c.lay(g.on('strap'), mix(hx('#b0602a'), hx('#7a3a14'), bl), 0., .6, bl * .2)
    c.lay(g.on('steel'), mix(hx('#ffd21a'), hx('#ffef8a'), k), .9, .2)
    return c.finish(wear=.05, light=.06, grime=.1, shade=.45, scratch=0)
